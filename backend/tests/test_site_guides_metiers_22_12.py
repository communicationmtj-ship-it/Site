"""Pages « guide » et « métiers » du site (n° 342, 22/12/2026).

Demande de Théo (appel du 22/12/2026 au matin, relayée par le pilote) : « faire des pages […] qui expliquent
comment on se forme en tant que maître chien, comment on devient maître chien en sécurité privée, comment on
devient agent de sécurité […] comment on passe tel diplôme. Ça aide aussi au référencement. »
Règles données avec la demande, gardées ici :
- chaque règle vient d'une source officielle lue ce jour, citée sur la page avec la date de vérification ;
- MTJ n'est pas présentée comme un organisme de formation ; aucune promesse d'embauche (lien recrutement) ;
- aucun client, jamais « certifiée ISO 9001 », aucun nom d'agent, seul numéro : celui de la permanence ;
- pages utiles et différentes entre elles, reliées au guide, aux métiers, aux territoires et au recrutement.
"""
import itertools
import json
import re
from pathlib import Path
from urllib.parse import urlparse

REPO = Path(__file__).resolve().parents[2]
FRONT = REPO / "frontend"
DONNEES = json.loads((FRONT / "src" / "data" / "guides" / "guides.json").read_text(encoding="utf-8"))
PAGES = DONNEES["pages"]
SEO = FRONT / "src" / "pages" / "seo"

DOMAINES_OFFICIELS = (
    "legifrance.gouv.fr", "cnaps.interieur.gouv.fr", "interieur.gouv.fr", "masecurite.interieur.gouv.fr",
    "francecompetences.fr", "service-public.fr", "entreprendre.service-public.fr", "travail-emploi.gouv.fr",
    "francetravail.fr", "senat.fr", "assemblee-nationale.fr", "service-public.gouv.fr",
)


def _textes(p) -> list:
    t = list(p["intro"]) + [p["conclusion"]]
    for partie in p["parties"]:
        t += [partie["h2"], partie.get("intro", "")]
        for b in partie["items"]:
            t += [b["h3"], b.get("texte", "")] + list(b.get("liste") or [])
    for q in p["faq"]:
        t += [q["q"], q["r"]]
    return [x for x in t if x]


def _tout(p) -> str:
    return " ".join(_textes(p) + [p["titre"], p["description"], p["h1"], p["fil"]])


def test_pages_attendues():
    slugs = [p["slug"] for p in PAGES]
    assert len(slugs) == len(set(slugs))
    for s in ("/guide-choisir-societe-maitre-chien", "/reglementation-maitre-chien-securite-privee",
              "/devenir-maitre-chien-securite-privee", "/devenir-agent-de-securite",
              "/metiers-et-diplomes-securite-privee"):
        assert s in slugs, s
    assert {p["role"] for p in PAGES} <= {"guide", "metier"}


def test_chaque_page_est_branchee_partout():
    app = (FRONT / "src" / "App.js").read_text(encoding="utf-8")
    nginx = (REPO / "nginx-site.conf").read_text(encoding="utf-8")
    plan = (FRONT / "scripts" / "pages-publiques.js").read_text(encoding="utf-8")
    serveur = (REPO / "backend" / "server.py").read_text(encoding="utf-8")
    routes = json.loads((FRONT / "public" / "routes.json").read_text(encoding="utf-8"))
    routes = routes["routes"] if isinstance(routes, dict) else routes
    sitemap = (FRONT / "public" / "sitemap.xml").read_text(encoding="utf-8")
    regle = [p for g in re.findall(r"location ~\*? \^/\(([^)]*)\)/\?\$", nginx) for p in g.split("|")]
    for p in PAGES:
        s = p["slug"]
        assert f'<Route path="{s}" element={{<GuidePage slug="{s}" />}} />' in app, s
        assert s[1:] in regle, s
        assert f'["{s}", ' in plan, s
        assert f'{{"loc": "{s}", ' in serveur, s
        assert s in routes, s
        assert f"<loc>https://mtj-securite-privee.fr{s}</loc>" in sitemap, s
    # Les règles nginx restent courtes (refus de construction du 21/12/2026 : « too long parameter »).
    for ligne in nginx.splitlines():
        if ligne.strip().startswith("location ~"):
            assert len(ligne) < 3000, len(ligne)


def test_sources_officielles_et_date_sur_chaque_page():
    assert re.fullmatch(r"\d{2}/\d{2}/20\d{2}", DONNEES["verifie"]), DONNEES["verifie"]
    assert re.fullmatch(r"20\d{2}-\d{2}-\d{2}", DONNEES["publie"])
    assert re.fullmatch(r"20\d{2}-\d{2}-\d{2}", DONNEES["modifie"])
    for p in PAGES:
        assert len(p["sources"]) >= 2, p["slug"]
        for src in p["sources"]:
            hote = urlparse(src["url"]).hostname or ""
            assert src["url"].startswith("https://"), src["url"]
            assert any(hote == d or hote.endswith("." + d) for d in DOMAINES_OFFICIELS), (p["slug"], hote)
            assert src["titre"].strip(), src
    layout = (SEO / "SeoPageLayout.jsx").read_text(encoding="utf-8")
    assert "Sources officielles" in layout and "vérifiés le {data.verifie}" in layout
    assert '"@type": "Article"' in layout


INTERDITS = [
    "iso", "certifié", "certifiée", "leader", "numéro 1", "n°1", "meilleur", "meilleure", "nos clients",
    "nos références", "avis", "étoiles", "garanti", "garantie", "let's go", "shen yun",
    # MTJ n'est pas un organisme de formation, et ne promet aucun poste.
    "nous formons", "nos formations", "notre formation", "notre centre de formation", "notre école",
    "formez-vous chez", "nous vous formons", "embauche assurée", "emploi assuré", "poste assuré",
    "nous embauchons", "nous recrutons tous",
]


def test_aucune_promesse_ni_mention_interdite():
    for p in PAGES:
        texte = " " + _tout(p).lower() + " "
        for mot in INTERDITS:
            assert not re.search(r"(?<![a-zà-ÿ])" + re.escape(mot) + r"(?![a-zà-ÿ])", texte), (p["slug"], mot)


def test_seul_numero_celui_de_la_permanence():
    # Le numéro de permanence est lu dans la source unique du site (data/mock.js), jamais recopié ici.
    m = re.search(r'phone:\s*"([^"]+)"', (FRONT / "src" / "data" / "mock.js").read_text(encoding="utf-8"))
    assert m, "numéro de permanence introuvable dans data/mock.js"
    for p in PAGES:
        numeros = re.findall(r"0\d(?:[ .]?\d{2}){4}", _tout(p))
        assert set(numeros) <= {m.group(1)}, (p["slug"], numeros)


def test_titres_et_descriptions():
    for cle in ("titre", "description", "h1", "fil"):
        valeurs = [p[cle] for p in PAGES]
        assert len(set(valeurs)) == len(valeurs), cle
    for p in PAGES:
        assert len(p["titre"]) <= 65 and p["titre"].endswith("| MTJ Sécurité Privée"), (p["slug"], len(p["titre"]))
        assert 70 <= len(p["description"]) <= 165, (p["slug"], len(p["description"]))
        assert len(p["faq"]) >= 3, p["slug"]
        assert sum(len(t.split()) for t in _textes(p)) >= 500, p["slug"]


def _routes() -> set:
    return set(re.findall(r'<Route path="(/[^"]*)"', (FRONT / "src" / "App.js").read_text(encoding="utf-8")))


def test_liens_vers_des_pages_qui_existent():
    routes = _routes()
    slugs = {p["slug"] for p in PAGES}
    for p in PAGES:
        if p.get("parent"):
            assert p["parent"] in routes, p["slug"]
        hrefs = [l["href"] for l in p["liens"]]
        assert len(hrefs) >= 4, p["slug"]
        for h in hrefs:
            assert h in routes, (p["slug"], h)
        if p["role"] == "metier":
            assert "/recrutement" in hrefs, p["slug"]
    code = (SEO / "liensGuides.js").read_text(encoding="utf-8")
    for source, cibles in re.findall(r"'(/[^']+)': \[([^\]]*)\]", code):
        assert source in routes, source
    for cible in re.findall(r"'(/(?:guide|reglementation|metiers|devenir)-[^']+)'", code):
        assert cible in slugs, cible
    assert "liensGuides(data.slug)" in (SEO / "SeoPageLayout.jsx").read_text(encoding="utf-8")
    assert "'/recrutement'" in (SEO / "guides.js").read_text(encoding="utf-8")
    assert 'to="/guide-choisir-societe-maitre-chien"' in (FRONT / "src" / "components" / "Footer.jsx").read_text(encoding="utf-8")


def _quadrigrammes(textes) -> set:
    mots = re.findall(r"[a-zà-ÿ']+", " ".join(textes).lower())
    return {tuple(mots[i:i + 4]) for i in range(len(mots) - 3)}


def test_aucune_page_clonee():
    grammes = {p["slug"]: _quadrigrammes(_textes(p)) for p in PAGES}
    for a, b in itertools.combinations(grammes, 2):
        commun = len(grammes[a] & grammes[b]) / max(1, len(grammes[a] | grammes[b]))
        assert commun < 0.15, (a, b, round(commun, 3))


def test_aucune_page_ne_recopie_les_pages_maitre_chien():
    dossier = FRONT / "src" / "data" / "maitre-chien"
    autres = []
    for f in ("national.json", "missions.json"):
        for p in json.loads((dossier / f).read_text(encoding="utf-8"))["pages"]:
            t = list(p["intro"]) + [p["conclusion"]]
            for partie in p.get("parties", []):
                t += [partie["intro"]] + [i.get("texte", "") for i in partie["items"]]
            t += [q["r"] for q in p["faq"]]
            autres.append((p["slug"], _quadrigrammes([x for x in t if x])))
    for p in PAGES:
        g = _quadrigrammes(_textes(p))
        for slug, h in autres:
            commun = len(g & h) / max(1, len(g | h))
            assert commun < 0.10, (p["slug"], slug, round(commun, 3))
