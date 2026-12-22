"""Plan de 2 mois du référencement, travaux en branche (22/12/2026, n° 347).

Demande du pilote (22/12/2026, d'après Théo) : faire seul, en branche, ce qui aide les moteurs et les IA à mener
vers MTJ, sans page en masse ni page copiée :
1. une seule fiche « établissement » (Toulon) : relevé du 22/12/2026, l'IA de Google écrivait « basée à Nîmes »,
   alors que les pages des villes publiaient une seconde fiche au même identifiant, avec la description de la page ;
2. liens de la page cynophile vers les pages maître-chien des villes visées, et de la page CYNODEX vers le Var ;
3. page CYNODEX : sources officielles (texte existant inchangé ; CYNODEX jamais une « unité » ni une « équipe ») ;
4. une page sécurité incendie (SSIAP) à Toulon et dans le Var, avec ses sources officielles.
"""
import itertools
import json
import re
from pathlib import Path
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parents[2]
FRONT = REPO / "frontend"
SEO = FRONT / "src" / "pages" / "seo"
SLUG = "/securite-incendie-ssiap-toulon"

DOMAINES_OFFICIELS = (
    "legifrance.gouv.fr", "cnaps.interieur.gouv.fr", "interieur.gouv.fr", "masecurite.interieur.gouv.fr",
    "francecompetences.fr", "service-public.fr", "travail-emploi.gouv.fr",
)
INTERDITS = [
    "iso", "certifié", "certifiée", "certifiés", "leader", "numéro 1", "n°1", "meilleur", "meilleure", "nos clients",
    "nos références", "avis", "étoiles", "garanti", "garantie", "let's go", "shen yun", "nous formons",
    "nos formations", "notre centre de formation", "embauche", "sous 24", "notre effectif", "nos effectifs",
    "agence de nîmes",
]


def _lire(nom: str) -> str:
    return (SEO / nom).read_text(encoding="utf-8")


def _chaines(code: str) -> list:
    """Textes JS entre apostrophes ou accents graves (apostrophes échappées comprises)."""
    simples = [m.replace("\\'", "'") for m in re.findall(r"'((?:[^'\\]|\\.)*)'", code)]
    graves = re.findall(r"`([^`]*)`", code)
    return simples + graves


def _routes() -> set:
    return set(re.findall(r'<Route path="(/[^"]*)"', (FRONT / "src" / "App.js").read_text(encoding="utf-8")))


# 1. Une seule fiche « établissement »
def test_une_seule_fiche_etablissement_a_toulon():
    index = (FRONT / "public" / "index.html").read_text(encoding="utf-8")
    assert index.count('"@id": "https://mtj-securite-privee.fr/#localbusiness"') == 1
    assert '"postalCode": "83000"' in index and '"addressLocality": "Toulon"' in index
    layout = _lire("SeoPageLayout.jsx")
    bloc = layout.split("{/* LocalBusiness Schema.org")[1].split("{/* Une page guide est un article")[0]
    assert "{!estSocieteDefaut ? (" in bloc and ") : null}" in bloc
    assert "#localbusiness" not in bloc, "la page ne doit plus republier l'établissement de l'accueil"
    # La zone desservie reste publiée par le bloc Service de chaque page.
    assert '"areaServed": data.areaServed || ZONE_DESSERVIE' in layout.split('"@type": "Service"')[1]


# 2. Liens
def test_liens_cynophile_et_cynodex():
    liens = _lire("liensMaitreChien.js")
    ligne = re.search(r"'/securite-cynophile-maitre-chien': \[([^\]]*)\]", liens).group(1)
    for ville in ("toulon", "nimes", "marseille", "montpellier"):
        assert f"'/maitre-chien-{ville}'" in ligne, ville
    cynodex = _lire("CynodexPage.jsx")
    assert "href: '/securite-privee-var'" in cynodex
    routes = _routes()
    for h in re.findall(r"href: '(/[^']+)'", cynodex) + re.findall(r"'(/maitre-chien-[^']+)'", ligne):
        assert h in routes, h


# 3. Page CYNODEX
def test_cynodex_sources_officielles_sans_unite():
    code = _lire("CynodexPage.jsx")
    assert "verifie: '22/12/2026'" in code
    sources = re.findall(r"url: [\"']([^\"']+)[\"']", code.split("sources: [")[1].split("],")[0])
    assert len(sources) >= 2
    for url in sources:
        hote = urlparse(url).hostname or ""
        assert url.startswith("https://") and any(hote == d or hote.endswith("." + d) for d in DOMAINES_OFFICIELS), url
    ajout = code.split("le cadre à connaître")[1].split("verifie:")[0].lower()
    for mot in ("unité", "équipe", "certifié", "garanti", "iso"):
        assert mot not in ajout, mot
    # Le texte existant ne bouge pas (première phrase de l'introduction et de la conclusion).
    assert "MTJ Sécurité Privée vous offre cette expertise de pointe" in code


# 4. Page sécurité incendie à Toulon
def test_page_incendie_branchee_partout():
    assert SLUG in _routes()
    assert f'"{SLUG}"' in (FRONT / "scripts" / "pages-publiques.js").read_text(encoding="utf-8")
    assert f'"loc": "{SLUG}"' in (REPO / "backend" / "server.py").read_text(encoding="utf-8")
    nginx = (REPO / "nginx-site.conf").read_text(encoding="utf-8")
    assert re.search(r"location ~\* \^/\([^)]*\b" + SLUG.strip("/") + r"\b[^)]*\)/\?\$", nginx)
    assert SLUG in json.loads((FRONT / "public" / "routes.json").read_text(encoding="utf-8"))["routes"]
    assert f"<loc>https://mtj-securite-privee.fr{SLUG}</loc>" in (FRONT / "public" / "sitemap.xml").read_text(encoding="utf-8")
    for page in ("SsiapPage.jsx", "ToulonPage.jsx"):
        assert f"href: '{SLUG}'" in _lire(page), page


def test_page_incendie_contenu():
    code = _lire("SsiapToulonPage.jsx")
    titre = re.search(r"metaTitle: '((?:[^'\\]|\\.)*)'", code).group(1)
    desc = re.search(r"metaDescription: '((?:[^'\\]|\\.)*)'", code).group(1)
    assert len(titre) <= 65 and titre.endswith("| MTJ Sécurité Privée"), titre
    assert 70 <= len(desc) <= 165, len(desc)
    assert "verifie: '22/12/2026'" in code
    sources = re.findall(r"url: '([^']+)'", code.split("sources: [")[1].split("],")[0])
    assert len(sources) >= 2
    for url in sources:
        hote = urlparse(url).hostname or ""
        assert any(hote == d or hote.endswith("." + d) for d in DOMAINES_OFFICIELS), url
    texte = " " + " ".join(_chaines(code)).lower() + " "
    for mot in INTERDITS:
        assert not re.search(r"(?<![a-zà-ÿ])" + re.escape(mot) + r"(?![a-zà-ÿ])", texte), mot
    assert not re.findall(r"0\d(?:[ .]?\d{2}){4}", texte), "aucun numéro dans le texte : la mise en page affiche la permanence"
    assert code.count("question:") >= 3
    assert sum(len(t.split()) for t in _chaines(code)) >= 600
    for h in re.findall(r"href: '(/[^']+)'", code):
        assert h in _routes(), h


def _quadrigrammes(code: str) -> set:
    mots = re.findall(r"[a-zà-ÿ']+", " ".join(_chaines(code)).lower())
    return {tuple(mots[i:i + 4]) for i in range(len(mots) - 3)}


def test_page_incendie_ne_recopie_aucune_page():
    neuve = _quadrigrammes(_lire("SsiapToulonPage.jsx"))
    for autre in ("SsiapPage.jsx", "ToulonPage.jsx", "ErpPage.jsx", "EvenementielPage.jsx", "AgentSecuritePage.jsx"):
        g = _quadrigrammes(_lire(autre))
        commun = len(neuve & g) / max(1, len(neuve | g))
        assert commun < 0.10, (autre, round(commun, 3))
