from fastapi import APIRouter, UploadFile, File, Form
from typing import List, Optional
from pathlib import Path
from datetime import datetime, timedelta, timezone
import asyncio
import uuid
import logging
from contextlib import asynccontextmanager

from email_service import send_quote_email, send_contact_email, send_recruitment_email
from security import (
    validate_field, validate_email, validate_phone,
    validate_upload, validate_upload_size,
    check_honeypot, FORM_EXPIRED, FORM_EXPIRED_MESSAGE,
    ALLOWED_UPLOAD_EXTENSIONS, MAX_TOTAL_UPLOAD_SIZE,
)

logger = logging.getLogger(__name__)

router = APIRouter()

UPLOAD_DIR = Path(__file__).parent.parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# 15/11/2026 (règle de Théo : « soit tu met pas soit tu laisse ce qui etait ») : les messages affichés au
# visiteur après un envoi sont ceux du site en ligne, mot pour mot.
GENERIC_ERROR = "Une erreur est survenue. Veuillez reessayer."
MESSAGE_DEVIS_ENVOYE = "Votre demande de devis a ete envoyee avec succes. Nous vous contacterons dans les plus brefs delais."
MESSAGE_CONTACT_ENVOYE = "Votre message a ete envoye avec succes. Nous vous repondrons dans les plus brefs delais."
MESSAGE_CANDIDATURE_ENVOYEE = ("Votre candidature a ete envoyee avec succes. Nous examinerons votre profil et vous "
                               "contacterons rapidement.")


def _get_db():
    from database import db
    return db


# ─── Shared helpers ──────────────────────────────────────────────

def _check_spam(hp: Optional[str], ts: Optional[str], elapsed: Optional[str], fake_msg: str) -> dict | None:
    # « elapsed » : durée de saisie mesurée par le navigateur du visiteur (15/11/2026, security.check_honeypot).
    try:
        check_honeypot(hp, ts, elapsed)
    except ValueError as e:
        if str(e) == "SPAM_DETECTED":
            return {"status": "success", "message": fake_msg}
        if str(e) == FORM_EXPIRED:
            # Onglet resté ouvert plus de 24 h : le visiteur doit le savoir (13/11/2026).
            return {"status": "error", "message": FORM_EXPIRED_MESSAGE}
        raise
    return None


def _save_single_upload(file: UploadFile) -> tuple[str, str]:
    validate_upload(file)
    content = file.file.read()
    validate_upload_size(content)
    file.file.seek(0)
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        raise ValueError("Extension non autorisee.")
    unique_name = f"{uuid.uuid4()}{ext}"
    path = UPLOAD_DIR / unique_name
    with open(path, "wb") as f:
        f.write(content)
    return str(path), file.filename


CONSENT_REQUIRED_MESSAGE = "Veuillez accepter le traitement de vos données (case de consentement) pour envoyer ce formulaire."


def _consent_given(consent: Optional[str]) -> bool:
    return str(consent or "").strip().lower() in ("true", "1", "on", "yes", "oui")


def _consent_record(consent: Optional[str]) -> dict:
    """Preuve de consentement enregistree avec la demande (booleen + date)."""
    given = _consent_given(consent)
    return {
        "consent": given,
        "consent_at": datetime.now(timezone.utc).isoformat() if given else None,
    }


def _validate_base_contact(name: str, email: str, message: str, phone: str | None = None) -> dict:
    return {
        "name": validate_field("name", name),
        "email": validate_email(email),
        "message": validate_field("message", message),
        "phone": validate_phone(phone) if phone else None,
    }


# ─── Demande envoyée plusieurs fois de suite (22/11/2026) ─────────
# Le 22/11/2026 à 18:53, une même demande de devis est arrivée 5 fois : le bouton restait cliquable pendant
# l'envoi du mail (quelques secondes) et chaque clic envoyait la demande. Le bouton est désormais bloqué
# pendant l'envoi (frontend) ; le serveur, lui, ne garde et n'envoie qu'UNE fois une demande identique :
# même formulaire, mêmes champs saisis, reçue il y a moins de FENETRE_DOUBLON_MINUTES, dont le mail est
# parti ou en cours d'envoi. Si le mail de la première n'est PAS parti (email_sent False), la nouvelle
# passe : l'équipe doit être prévenue. Le visiteur reçoit la même réponse que pour la première.

FENETRE_DOUBLON_MINUTES = 10
# Mail sans état noté (envoi en cours, ou serveur arrêté avant de noter l'état) : « en cours » pendant ce délai
# seulement ; au-delà, la demande suivante passe (relecture adverse du 22/11/2026 : un état jamais noté ne doit pas
# faire jeter la nouvelle demande pendant 10 minutes).
FENETRE_EN_COURS_MINUTES = 2
ATTENTE_EN_COURS_SECONDES = 60
_en_cours: set = set()


def _cle(kind: str, champs: dict) -> tuple:
    return (kind,) + tuple(sorted((k, tuple(v) if isinstance(v, list) else v) for k, v in champs.items()))


@asynccontextmanager
async def _une_demande_a_la_fois(kind: str, champs: dict):
    """Deux demandes identiques presque simultanées passent l'une après l'autre : la seconde attend que la première
    soit enregistrée (ou refusée), puis cherche en base. Elle ne répond jamais « envoyée » avant de savoir
    (relecture adverse du 22/11/2026). Pas de await entre le test et la marque ; attente bornée."""
    cle = _cle(kind, champs)
    attendu = 0.0
    while cle in _en_cours and attendu < ATTENTE_EN_COURS_SECONDES:
        await asyncio.sleep(0.05)
        attendu += 0.05
    _en_cours.add(cle)
    try:
        yield
    finally:
        _en_cours.discard(cle)


async def _demande_deja_recue(collection, champs: dict) -> Optional[str]:
    """L'identifiant de la même demande (mêmes champs saisis, mêmes pièces jointes) reçue il y a moins de
    FENETRE_DOUBLON_MINUTES dont le mail est parti, ou sans état noté depuis moins de FENETRE_EN_COURS_MINUTES ;
    sinon None. Un mail noté « pas parti » ne retient jamais la nouvelle demande."""
    maintenant = datetime.now(timezone.utc)
    depuis = (maintenant - timedelta(minutes=FENETRE_DOUBLON_MINUTES)).isoformat()
    depuis_en_cours = (maintenant - timedelta(minutes=FENETRE_EN_COURS_MINUTES)).isoformat()
    doc = await collection.find_one(
        {**champs, "timestamp": {"$gte": depuis}, "$or": [
            {"email_sent": True},
            {"email_sent": {"$exists": False}, "timestamp": {"$gte": depuis_en_cours}},
        ]},
        {"_id": 0, "id": 1},
    )
    return (doc or {}).get("id") or None


def _signaler_doublon(kind: str, premier: str) -> None:
    """Au journal, sans donnée du visiteur : la nature de la demande et l'identifiant de la première."""
    logger.info(f"Demande de {kind} reçue une nouvelle fois (même contenu, moins de {FENETRE_DOUBLON_MINUTES} min) : "
                f"ni enregistrée ni envoyée une seconde fois (première demande : id {premier}).")


async def _mark_email_sent(collection, record_id: str, sent: bool, kind: str) -> None:
    """Le mail est le seul moyen de prévenir l'équipe (13/11/2026, règle « échec visible ») :
    l'état d'envoi est gardé avec la demande (email_sent), compté par le tableau
    d'administration, et un mail qui ne part pas laisse une erreur au journal, sans donnée
    personnelle du visiteur."""
    try:
        await collection.update_one({"id": record_id}, {"$set": {"email_sent": bool(sent)}})
    except Exception as e:
        logger.error(f"État d'envoi du mail non enregistré ({kind}, id {record_id}) : {e}")
    if not sent:
        logger.error(f"Mail NON envoyé pour une demande de {kind} (id {record_id}) : demande gardée en base, à traiter à la main.")


# ─── Quote ────────────────────────────────────────────────────────

@router.post("/quote")
async def submit_quote(
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    serviceType: str = Form(...),
    message: str = Form(...),
    company: Optional[str] = Form(None),
    attachment: Optional[UploadFile] = File(None),
    consent: Optional[str] = Form(None),
    startDate: Optional[str] = Form(None),
    urgency: Optional[str] = Form(None),
    hp: Optional[str] = Form(None),
    ts: Optional[str] = Form(None),
    elapsed: Optional[str] = Form(None),
):
    spam = _check_spam(hp, ts, elapsed, "Merci pour votre demande.")
    if spam:
        return spam
    # 12/11/2026 (audit du site de Mathilde, site-006) : le formulaire de devis envoie la case
    # de consentement ; comme le contact et le recrutement, il ne part pas sans elle.
    if not _consent_given(consent):
        return {"status": "error", "message": CONSENT_REQUIRED_MESSAGE}

    try:
        fields = _validate_base_contact(name, email, message, phone)
        fields["serviceType"] = validate_field("serviceType", serviceType)
        fields["company"] = validate_field("company", company) if company else None

        db = _get_db()
        record_id = str(uuid.uuid4())
        # Date de début et urgence (site-104), facultatives, texte court gardé tel quel.
        start_date = (startDate or "").strip()[:40] or None
        urgency_value = (urgency or "").strip()[:40] or None
        # tout ce que le visiteur a saisi, pièce jointe comprise (nom du fichier) : une demande corrigée ou
        # complétée n'est jamais prise pour un doublon (relecture adverse du 22/11/2026)
        champs = {
            "name": fields["name"], "email": fields["email"], "phone": fields["phone"],
            "serviceType": fields["serviceType"], "company": fields["company"], "message": fields["message"],
            "start_date": start_date, "urgency": urgency_value,
            "attachment_filename": attachment.filename if attachment and attachment.filename else None,
        }
        async with _une_demande_a_la_fois("devis", champs):
            premier = await _demande_deja_recue(db.quotes, champs)
            if premier:
                _signaler_doublon("devis", premier)
                return {"status": "success", "message": MESSAGE_DEVIS_ENVOYE}

            att_path, att_name = (None, None)
            if attachment and attachment.filename:
                att_path, att_name = _save_single_upload(attachment)

            await db.quotes.insert_one({
                "id": record_id,
                **fields,
                "attachment_filename": att_name,
                "attachment_path": att_path,
                "start_date": start_date,
                "urgency": urgency_value,
                **_consent_record(consent),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "pending",
            })

        sent = send_quote_email(
            name=fields["name"], company=fields["company"], email=fields["email"],
            phone=fields["phone"], service_type=fields["serviceType"],
            message=fields["message"], attachment_path=att_path,
            start_date=start_date, urgency=urgency_value,
        )
        await _mark_email_sent(db.quotes, record_id, sent, "devis")

        return {"status": "success", "message": MESSAGE_DEVIS_ENVOYE}

    except ValueError as e:
        logger.warning(f"Validation error (quote): {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Error submitting quote: {e}")
        return {"status": "error", "message": GENERIC_ERROR}


# ─── Contact ─────────────────────────────────────────────────────

@router.post("/contact")
async def submit_contact(
    name: str = Form(...),
    email: str = Form(...),
    subject: str = Form(...),
    message: str = Form(...),
    phone: Optional[str] = Form(None),
    attachment: Optional[UploadFile] = File(None),
    consent: Optional[str] = Form(None),
    hp: Optional[str] = Form(None),
    ts: Optional[str] = Form(None),
    elapsed: Optional[str] = Form(None),
):
    spam = _check_spam(hp, ts, elapsed, "Merci pour votre message.")
    if spam:
        return spam

    if not _consent_given(consent):
        return {"status": "error", "message": CONSENT_REQUIRED_MESSAGE}

    try:
        fields = _validate_base_contact(name, email, message, phone)
        fields["subject"] = validate_field("subject", subject)

        db = _get_db()
        record_id = str(uuid.uuid4())
        champs = {
            "name": fields["name"], "email": fields["email"], "phone": fields["phone"],
            "subject": fields["subject"], "message": fields["message"],
            "attachment_filename": attachment.filename if attachment and attachment.filename else None,
        }
        async with _une_demande_a_la_fois("contact", champs):
            premier = await _demande_deja_recue(db.contacts, champs)
            if premier:
                _signaler_doublon("contact", premier)
                return {"status": "success", "message": MESSAGE_CONTACT_ENVOYE}

            att_path, att_name = (None, None)
            if attachment and attachment.filename:
                att_path, att_name = _save_single_upload(attachment)

            await db.contacts.insert_one({
                "id": record_id,
                **fields,
                "subject": fields["subject"],
                "attachment_filename": att_name,
                "attachment_path": att_path,
                **_consent_record(consent),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "pending",
            })

        sent = send_contact_email(
            name=fields["name"], email=fields["email"], phone=fields["phone"],
            subject=fields["subject"], message=fields["message"], attachment_path=att_path,
        )
        await _mark_email_sent(db.contacts, record_id, sent, "contact")

        return {"status": "success", "message": MESSAGE_CONTACT_ENVOYE}

    except ValueError as e:
        logger.warning(f"Validation error (contact): {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Error submitting contact: {e}")
        return {"status": "error", "message": GENERIC_ERROR}


# ─── Recrutement ─────────────────────────────────────────────────

def _save_multiple_uploads(attachments: List[UploadFile]) -> tuple[list[str], list[str]]:
    paths, names = [], []
    total_size = 0
    for att in attachments:
        if not att.filename:
            continue
        validate_upload(att)
        content = att.file.read()
        total_size += len(content)
        if total_size > MAX_TOTAL_UPLOAD_SIZE:
            raise ValueError(f"Taille totale des fichiers trop importante. Maximum : {MAX_TOTAL_UPLOAD_SIZE // (1024*1024)} Mo.")
        validate_upload_size(content)
        att.file.seek(0)
        ext = Path(att.filename).suffix.lower()
        if ext not in ALLOWED_UPLOAD_EXTENSIONS:
            raise ValueError(f"Extension non autorisee: {ext}")
        unique_name = f"{uuid.uuid4()}{ext}"
        path = UPLOAD_DIR / unique_name
        with open(path, "wb") as f:
            f.write(content)
        paths.append(str(path))
        names.append(att.filename)
    return paths, names


@router.post("/recrutement")
async def submit_recruitment(
    firstName: str = Form(...),
    lastName: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    message: str = Form(...),
    attachments: List[UploadFile] = File(...),
    consent: Optional[str] = Form(None),
    hp: Optional[str] = Form(None),
    ts: Optional[str] = Form(None),
    elapsed: Optional[str] = Form(None),
):
    spam = _check_spam(hp, ts, elapsed, "Merci pour votre candidature.")
    if spam:
        return spam

    if not _consent_given(consent):
        return {"status": "error", "message": CONSENT_REQUIRED_MESSAGE}

    try:
        firstName = validate_field("firstName", firstName)
        lastName = validate_field("lastName", lastName)
        email = validate_email(email)
        phone = validate_phone(phone)
        message = validate_field("message", message)

        db = _get_db()
        record_id = str(uuid.uuid4())
        champs = {
            "firstName": firstName, "lastName": lastName, "email": email, "phone": phone, "message": message,
            "attachment_filenames": [a.filename for a in attachments if a.filename],
        }
        async with _une_demande_a_la_fois("recrutement", champs):
            premier = await _demande_deja_recue(db.recruitments, champs)
            if premier:
                _signaler_doublon("recrutement", premier)
                return {"status": "success", "message": MESSAGE_CANDIDATURE_ENVOYEE}

            att_paths, att_names = _save_multiple_uploads(attachments)

            await db.recruitments.insert_one({
                "id": record_id,
                "firstName": firstName, "lastName": lastName,
                "email": email, "phone": phone, "message": message,
                "attachment_filenames": att_names,
                "attachment_paths": att_paths,
                **_consent_record(consent),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "status": "pending",
            })

        sent = send_recruitment_email(
            first_name=firstName, last_name=lastName, email=email,
            phone=phone, message=message, attachment_paths=att_paths,
        )
        await _mark_email_sent(db.recruitments, record_id, sent, "recrutement")

        return {"status": "success", "message": MESSAGE_CANDIDATURE_ENVOYEE}

    except ValueError as e:
        logger.warning(f"Validation error (recruitment): {e}")
        return {"status": "error", "message": str(e)}
    except Exception as e:
        logger.error(f"Error submitting recruitment application: {e}")
        return {"status": "error", "message": GENERIC_ERROR}
