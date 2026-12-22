from fastapi import FastAPI, APIRouter
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List
import uuid
from datetime import datetime, timezone
import asyncio

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
from database import db

# Create the main app
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ── Security Middlewares (order matters: last added = first executed) ──
from middleware import SecurityHeadersMiddleware, RateLimitMiddleware, SuspiciousRequestLogger
app.add_middleware(SuspiciousRequestLogger)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(SecurityHeadersMiddleware)


# Base models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str


@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    return status_checks


# Include routers
from routers.forms import router as forms_router
from routers.analytics import router as analytics_router

api_router.include_router(forms_router)
api_router.include_router(analytics_router)


# ── Dashboard Auth Endpoints ──────────────────────────────────────
from typing import Optional
from fastapi import Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel as PydanticBaseModel
from security import (
    dashboard_login, verify_dashboard_token, token_from_authorization, LoginLocked,
    LogicielBloque, LogicielIndisponible, MESSAGE_IDENTIFIANTS_REFUSES, message_trop_d_essais,
)
from middleware import _get_client_ip

class DashboardLoginRequest(PydanticBaseModel):
    # 13/11/2026 (décision de Théo) : identifiant = adresse e-mail du compte FONDATEUR du
    # logiciel MTJ, mot de passe = celui du logiciel ; le site ne garde ni l'un ni l'autre.
    password: str = Field(..., max_length=1024)
    username: Optional[str] = Field("", max_length=254)

@api_router.post("/dashboard/login")
async def login_dashboard(req: DashboardLoginRequest, request: Request):
    try:
        token = await dashboard_login(req.password, _get_client_ip(request), req.username or "")
    except LoginLocked as locked:
        return JSONResponse(
            status_code=429,
            headers={"Retry-After": str(locked.retry_after)},
            content={"status": "error", "message": message_trop_d_essais(locked.retry_after)},
        )
    except LogicielBloque as bloque:
        return JSONResponse(
            status_code=429,
            headers={"Retry-After": str(bloque.retry_after)},
            content={"status": "error", "message": bloque.message},
        )
    except LogicielIndisponible as indisponible:
        # Jamais d'ouverture par défaut : le logiciel n'a pas pu vérifier, on refuse.
        return JSONResponse(status_code=503, content={"status": "error", "message": indisponible.message})
    if not token:
        return {"status": "error", "message": MESSAGE_IDENTIFIANTS_REFUSES}
    return {"status": "success", "token": token}

@api_router.get("/dashboard/verify")
async def verify_dashboard(request: Request, authorization: Optional[str] = Header(None)):
    # Le jeton ne passe plus par l'adresse (?token=) : elle finit dans les journaux
    # et l'historique. Cet ancien mode est refusé.
    if "token" in request.query_params:
        return JSONResponse(status_code=400, content={"status": "error", "message": "Jeton dans l'URL refusé : utilisez l'en-tête Authorization."})
    if verify_dashboard_token(token_from_authorization(authorization)):
        return {"status": "ok"}
    return {"status": "error", "message": "Session expirée."}


# Include the api router in the main app
app.include_router(api_router)

# Serve instagram images as static files
app.mount("/api/instagram", StaticFiles(directory=str(ROOT_DIR / "uploads" / "instagram")), name="instagram")

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    from database import client
    client.close()


async def monthly_report_scheduler():
    from routers.analytics import generate_monthly_report
    while True:
        now = datetime.now(timezone.utc)
        if now.day == 1 and now.hour == 8:
            try:
                already_sent = await db.report_logs.find_one({"month": now.strftime("%Y-%m")})
                if not already_sent:
                    success = await generate_monthly_report()
                    await db.report_logs.insert_one({
                        "month": now.strftime("%Y-%m"),
                        "sent_at": now.isoformat(),
                        "success": success
                    })
                    logger.info(f"Monthly report sent: {success}")
            except Exception as e:
                logger.error(f"Monthly report error: {e}")
        await asyncio.sleep(3600)


@app.on_event("startup")
async def start_scheduler():
    asyncio.create_task(monthly_report_scheduler())


# Date de modification du plan du site : variable d'environnement SITEMAP_LASTMOD
# (AAAA-MM-JJ) si elle est posée, sinon date du fichier serveur déployé.
SITEMAP_LASTMOD = os.environ.get("SITEMAP_LASTMOD") or datetime.fromtimestamp(
    Path(__file__).stat().st_mtime, tz=timezone.utc
).strftime("%Y-%m-%d")


@app.get("/api/sitemap.xml")
async def sitemap():
    base_url = os.environ.get('APP_URL', 'https://mtj-securite-privee.fr')
    pages = [
        {"loc": "/", "priority": "1.0", "changefreq": "weekly"},
        {"loc": "/contact", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/mentions-legales", "priority": "0.3", "changefreq": "yearly"},
        {"loc": "/politique-de-confidentialite", "priority": "0.3", "changefreq": "yearly"},
        {"loc": "/recrutement", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/agent-securite-prevention", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-cynophile-maitre-chien", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/detection-explosifs-cynodex", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/ssiap-securite-incendie", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-incendie-ssiap-toulon", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-evenementielle", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/surveillance-chantier-site", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-sites-industriels-commerciaux", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-residentielle", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-erp-etablissements-public", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/protection-rapprochee", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-privee-toulon", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-privee-toulouse", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-nice-monaco", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-sud-france", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-bordeaux", "priority": "0.8", "changefreq": "monthly"},
        # 15/11/2026 : pages locales d'intervention du secteur (choix de Théo du 13/11/2026).
        {"loc": "/securite-privee-montpellier", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-nimes", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-perpignan", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-marseille", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-avignon", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-lyon", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-grenoble", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-annecy", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/grand-deplacement-securite-france", "priority": "0.8", "changefreq": "monthly"},
        # 21/12/2026 : secteurs Monaco, Cannes, Saint-Tropez (lot 1 du référencement).
        {"loc": "/securite-privee-monaco", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-privee-menton", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-roquebrune-cap-martin", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-beausoleil", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-cap-d-ail", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-eze", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-la-turbie", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-beaulieu-sur-mer", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-villefranche-sur-mer", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-saint-jean-cap-ferrat", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-nice", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-carros", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-haut-pays-mentonnais", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-vallee-des-paillons", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-collines-nicoises", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-cannes", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-privee-le-cannet", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-vallauris-golfe-juan", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-mougins", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-mandelieu-la-napoule", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-antibes-juan-les-pins", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-valbonne-sophia-antipolis", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-biot", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-villeneuve-loubet", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-cagnes-sur-mer", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-grasse", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-saint-laurent-du-var", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-esterel-siagne", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-pays-de-grasse", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-pays-de-vence-vallee-du-loup", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-saint-tropez", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-privee-sainte-maxime", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-cogolin", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-grimaud-port-grimaud", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-ramatuelle", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-la-croix-valmer", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-cavalaire-sur-mer", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-roquebrune-sur-argens", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-golfe-de-saint-tropez-arriere-pays", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-frejus-saint-raphael", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-var", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/maitre-chien-france", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/guide-choisir-societe-maitre-chien", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/reglementation-maitre-chien-securite-privee", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/metiers-et-diplomes-securite-privee", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/devenir-maitre-chien-securite-privee", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/devenir-agent-de-securite", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/maitre-chien-chantier", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-evenementiel", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-site-industriel", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-entrepot-logistique", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-villa-residence", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-detection-explosifs", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-toulon", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-hyeres", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-la-seyne-sur-mer", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-draguignan", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-brignoles", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-marseille", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-aix-en-provence", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-martigues-fos", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-avignon", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-nimes", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-montpellier", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-beziers", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-perpignan", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-narbonne", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-toulouse", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-lyon", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-grenoble", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-annecy", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-chambery", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-saint-etienne", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-valence", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-clermont-ferrand", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-orleans", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-tours", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-limoges", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-bordeaux", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-bayonne-biarritz", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-pau", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-la-rochelle", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-poitiers", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/maitre-chien-nantes", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/maitre-chien-angers", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-rennes", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-brest", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-le-mans", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/maitre-chien-strasbourg", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-metz", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/maitre-chien-nancy", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-mulhouse", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-reims", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-dijon", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/maitre-chien-besancon", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-paris", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/maitre-chien-lille", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-rouen", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-le-havre", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/maitre-chien-amiens", "priority": "0.9", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-auvergne-rhone-alpes", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-ain", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-allier", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-ardeche", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-cantal", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-drome", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-isere", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-loire", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haute-loire", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-puy-de-dome", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-rhone", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-savoie", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haute-savoie", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-bourgogne-franche-comte", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-cote-d-or", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-doubs", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-jura", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-nievre", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haute-saone", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-saone-et-loire", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-yonne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-territoire-de-belfort", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-bretagne", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-cotes-d-armor", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-finistere", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-ille-et-vilaine", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-morbihan", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-centre-val-de-loire", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-cher", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-eure-et-loir", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-indre", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-indre-et-loire", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-loir-et-cher", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-loiret", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-corse", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-corse-du-sud", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haute-corse", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-grand-est", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-ardennes", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-aube", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-marne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haute-marne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-meurthe-et-moselle", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-meuse", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-moselle", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-bas-rhin", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haut-rhin", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-vosges", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-strasbourg", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-hauts-de-france", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-aisne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-nord", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-oise", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-pas-de-calais", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-somme", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-ile-de-france", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-paris", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-seine-et-marne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-yvelines", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-essonne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-hauts-de-seine", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-seine-saint-denis", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-val-de-marne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-val-d-oise", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-normandie", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-calvados", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-eure", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-manche", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-orne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-seine-maritime", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-nouvelle-aquitaine", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-charente", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-charente-maritime", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-correze", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-creuse", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-dordogne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-gironde", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-landes", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-lot-et-garonne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-pyrenees-atlantiques", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-deux-sevres", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-vienne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haute-vienne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-occitanie", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-ariege", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-aude", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-aveyron", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-gard", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-haute-garonne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-gers", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-herault", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-lot", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-lozere", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-hautes-pyrenees", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-pyrenees-orientales", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-tarn", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-tarn-et-garonne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-pays-de-la-loire", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-loire-atlantique", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-maine-et-loire", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-mayenne", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-sarthe", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-vendee", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-nantes", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-region-provence-alpes-cote-d-azur", "priority": "0.8", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-alpes-de-haute-provence", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-hautes-alpes", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-alpes-maritimes", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-bouches-du-rhone", "priority": "0.7", "changefreq": "monthly"},
        {"loc": "/securite-privee-departement-vaucluse", "priority": "0.7", "changefreq": "monthly"},
    ]
    # 13/11/2026 : la date venait d'un nom inexistant (« lastmod ») et faisait tomber la
    # page en erreur ; la liste suit celle du plan du site public (frontend/scripts/pages-publiques.js,
    # même essai du dépôt : backend/tests/test_site_retours_13_11.py).
    urls = "\n".join([
        f'  <url><loc>{base_url}{p["loc"]}</loc><lastmod>{SITEMAP_LASTMOD}</lastmod><changefreq>{p["changefreq"]}</changefreq><priority>{p["priority"]}</priority></url>'
        for p in pages
    ])
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>'
    return Response(content=xml, media_type="application/xml")
