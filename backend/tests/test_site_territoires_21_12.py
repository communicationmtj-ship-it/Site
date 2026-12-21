"""Pages « sécurité privée » par région, par département et pour quelques grandes villes (n° 311, 21/12/2026).
Théo, appel du 21/12/2026 vers 12:10 (relayé par le pilote) : « une page par région, une page par département pour
toutes les catégories de ce qu'on peut proposer […] cyno, France entière […] en sécurité cyno, on doit être
indétrônable. » GO vers 13:10 : « go pour tes recos » (un vrai texte local, les métiers réunis sur la page).
Ces essais gardent les règles de ce GO : aucune page clonée, assez de texte propre, rien d'inventé, aucun client
(« a déjà travaillé à » ne nomme que des villes du relevé des sites du logiciel), tout branché.
"""
import itertools
import json
import re
from pathlib import Path

from test_site_maitre_chien_21_12 import INTERDITS, _pages as _pages_lot_2, _quadrigrammes, _textes as _textes_lot_2

REPO = Path(__file__).resolve().parents[2]
FRONT = REPO / "frontend"
DONNEES = FRONT / "src" / "data" / "territoires"

# Villes où MTJ a déjà travaillé : relevé des sites du logiciel (photo du 09/10/2026, ville et code postal seulement)
# et villes dites par Théo le 21/12/2026. Jamais un client.
RELEVE = {
    "Gex", "Orcières", "Antibes", "Cannes", "Nice", "Haulmé", "Sévérac-d'Aveyron", "Eyguières", "Marseille",
    "Peyrolles-en-Provence", "Chevigny-Saint-Sauveur", "Dijon", "Beauvoisin", "Bourdic", "Brouzet-lès-Quissac", "Nîmes",
    "Toulouse", "Gimont", "L'Isle-Jourdain", "Monferran-Savès", "Bordeaux", "Ferrières-les-Verreries", "Montpellier",
    "Argentré-du-Plessis", "La Chapelle-Blanche-Saint-Martin", "Tours", "Chamrousse", "Le Sappey-en-Chartreuse",
    "Reventin-Vaugris", "Vienne", "Capbreton", "Le Penon", "Nantes", "Gignac", "Amnéville", "Strasbourg", "Ampuis",
    "Condrieu", "Lyon", "Fontcouverte-la-Toussuire", "Annecy", "Chamonix-Mont-Blanc", "Magland", "Paris", "Rouen",
    "Versailles", "Amiens", "Bessines-sur-Gartempe", "Limoges", "Pont-sur-Yonne", "Vémars", "Le Mans", "Poitiers",
}
# Texte propre minimum (mots différents, hors blocs communs et listes générées) : chaque page a en plus
# ses blocs communs, la liste de ses métiers et de ses départements ou villes.
MINIMUM = {"region": 120, "departement": 110, "ville": 120}


def _regions():
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted(DONNEES.glob("*.json"))]


def _pages():
    pages = []
    for d in _regions():
        pages.append({**d["region"], "role": "region"})
        pages += [{**p, "role": "departement"} for p in d.get("departements", [])]
        pages += [{**p, "role": "ville"} for p in d.get("villes", [])]
    return pages


def _titre(p):
    if p.get("titre"):
        return p["titre"]
    if p["role"] == "region":
        return f"Sécurité privée {p['dans']} | MTJ Sécurité Privée"
    return f"Sécurité privée {p['dans']} ({p['code']}) | MTJ Sécurité Privée"


def _textes(p) -> list:
    t = list(p["intro"]) + [p.get("sitesIntro", "")]
    for h3, texte in p["sites"]:
        t += [h3, texte]
    t += list(p["metiers"].values()) + list(p.get("villes", []))
    for q, r in p["faq"]:
        t += [q, r]
    return [x for x in t if x]


def test_toute_la_metropole_est_couverte():
    pages = _pages()
    regions = [p for p in pages if p["role"] == "region"]
    departements = [p for p in pages if p["role"] == "departement"]
    villes = {p["nom"] for p in pages if p["role"] == "ville"}
    assert len(regions) == 13
    assert len(departements) == 95
    codes = [p["code"] for p in departements]
    assert len(codes) == len(set(codes)) and "83" not in codes  # le Var a déjà sa page (lot 1)
    assert villes == {"Nantes", "Strasbourg"}


def test_chaque_page_est_branchee_partout():
    app = (FRONT / "src" / "App.js").read_text(encoding="utf-8")
    nginx = (REPO / "nginx-site.conf").read_text(encoding="utf-8")
    plan = (FRONT / "scripts" / "pages-publiques.js").read_text(encoding="utf-8")
    serveur = (REPO / "backend" / "server.py").read_text(encoding="utf-8")
    routes = json.loads((FRONT / "public" / "routes.json").read_text(encoding="utf-8"))
    routes = routes["routes"] if isinstance(routes, dict) else routes
    sitemap = (FRONT / "public" / "sitemap.xml").read_text(encoding="utf-8")
    regle = [p for g in re.findall(r"location ~\*? \^/\(([^)]*)\)/\?\$", nginx) for p in g.split("|")]
    for p in _pages():
        s = p["slug"]
        assert f'<Route path="{s}" element={{<TerritoirePage slug="{s}" />}} />' in app, s
        assert s[1:] in regle and f'["{s}", ' in plan and f'{{"loc": "{s}", ' in serveur, s
        assert s in routes and f"<loc>https://mtj-securite-privee.fr{s}</loc>" in sitemap, s


def test_liens_vers_des_pages_qui_existent():
    app = (FRONT / "src" / "App.js").read_text(encoding="utf-8")
    routes = set(re.findall(r'<Route path="(/[^"]*)"', app))
    for p in _pages():
        for href, _ in p.get("liens", []):
            assert href in routes, (p["slug"], href)


def test_titres_descriptions_uniques_et_de_bonne_longueur():
    pages = _pages()
    titres = [_titre(p) for p in pages]
    autres = {p["titre"] for p in _pages_lot_2()}
    assert len(titres) == len(set(titres)) and not set(titres) & autres
    descriptions = [p["description"] for p in pages]
    assert len(descriptions) == len(set(descriptions))
    for p, t in zip(pages, titres):
        assert len(t) <= 65 and t.endswith(" | MTJ Sécurité Privée"), (p["slug"], len(t))
        assert 70 <= len(p["description"]) <= 165, (p["slug"], len(p["description"]))


def test_aucune_promesse_non_prouvee():
    for p in _pages():
        texte = " " + " ".join(_textes(p) + [p["description"], p["dans"]]).lower() + " "
        for mot in INTERDITS:
            assert not re.search(r"(?<![a-zà-ÿ])" + re.escape(mot) + r"(?![a-zà-ÿ])", texte), (p["slug"], mot)


def test_aucun_chiffre_dans_les_textes():
    for p in _pages():
        texte = " ".join(_textes(p) + [p["description"]])
        assert not re.search(r"\d", texte), (p["slug"], re.findall(r".{20}\d.{20}", texte)[:3])


def test_a_deja_travaille_ne_cite_que_des_villes_du_releve():
    for p in _pages():
        assert set(p.get("deja", [])) <= RELEVE, (p["slug"], set(p.get("deja", [])) - RELEVE)


def test_aucune_page_clonee():
    pages = _pages()
    grammes = {p["slug"]: _quadrigrammes(_textes(p)) for p in pages}
    for a, b in itertools.combinations(grammes, 2):
        commun = len(grammes[a] & grammes[b]) / max(1, len(grammes[a] | grammes[b]))
        assert commun < 0.15, (a, b, round(commun, 3))
    lot_2 = {p["slug"]: _quadrigrammes(_textes_lot_2(p)) for p in _pages_lot_2()}
    for s, g in grammes.items():
        for s2, h in lot_2.items():
            assert len(g & h) / max(1, len(g | h)) < 0.15, (s, s2)


def test_assez_de_texte_propre_a_chaque_page():
    for p in _pages():
        mots = set(re.findall(r"[a-zà-ÿ']+", " ".join(_textes(p)).lower()))
        assert len(mots) >= MINIMUM[p["role"]], (p["slug"], len(mots))


def test_blocs_communs_sans_invention():
    code = (FRONT / "src" / "pages" / "seo" / "territoires.js").read_text(encoding="utf-8")
    assert "${companyInfo.phone}" in code and "07 60" not in code
    assert "${cnapsCompanies.privee.authorization}" in code
    assert "Intervention rapide ; permanence joignable 24 h/24" in code
    sans_commentaires = "\n".join(l for l in code.splitlines() if not l.strip().startswith("//"))
    for mot in ("avis", "certifi", "leader", "garanti", "minutes", "nos clients"):
        assert mot not in sans_commentaires.lower(), mot


def test_chaque_fichier_de_region_est_importe():
    """Le pré-rendu ne connaît pas require.context : chaque fichier de région est importé à la main."""
    code = (FRONT / "src" / "pages" / "seo" / "territoires.js").read_text(encoding="utf-8")
    assert "require.context" not in code
    for f in DONNEES.glob("*.json"):
        assert f"from '../../data/territoires/{f.name}'" in code, f.name


def test_avis_google_relies_sans_note_ecrite():
    """Avis Google réels de la fiche de Toulon (Théo, 21/12/2026 : « Mais on en a plein des avis Google ») :
    le site relie la fiche (données structurées, pied de page, bloc devis) sans jamais écrire de note ni de nombre."""
    import json as _json
    mock = (FRONT / "src" / "data" / "mock.js").read_text(encoding="utf-8")
    assert 'googleProfileUrl: "https://g.page/r/CfH9UNk_UCGBEBQ"' in mock
    assert 'googleReviewUrl: "https://g.page/r/CfH9UNk_UCGBEBM/review"' in mock
    page = (FRONT / "src" / "pages" / "seo" / "SeoPageLayout.jsx").read_text(encoding="utf-8")
    assert "Lire nos avis Google" in page and "Laisser un avis" in page
    assert "url: companyInfo.googleProfileUrl," in (FRONT / "src" / "components" / "Footer.jsx").read_text(encoding="utf-8")
    html = (FRONT / "public" / "index.html").read_text(encoding="utf-8")
    blocs = [_json.loads(b) for b in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
    assert any("https://g.page/r/CfH9UNk_UCGBEBQ" in b.get("sameAs", []) for b in blocs)
    assert any(b.get("hasMap") == "https://www.google.com/maps?cid=9304806540283280881" for b in blocs)
    for f in [FRONT / "public" / "index.html", FRONT / "src" / "App.js", FRONT / "src" / "pages" / "seo" / "SeoPageLayout.jsx"]:
        texte = f.read_text(encoding="utf-8")
        assert "aggregateRating" not in texte and "reviewCount" not in texte and "ratingValue" not in texte, f.name


def test_fiche_google_de_clarensac_retiree():
    """Théo, 21/12/2026 vers 15:15 : « elle est supprimée, la fiche de Nîmes / Clarensac ». Plus aucun lien vers elle ;
    les fiches de Toulon et de MTJ Sécurité Rapprochée restent."""
    footer = (FRONT / "src" / "components" / "Footer.jsx").read_text(encoding="utf-8")
    assert "MTJ Sécurité Privée — Toulon" in footer and "MTJ Sécurité Rapprochée" in footer
    for f in list((FRONT / "src").rglob("*.js*")) + [FRONT / "public" / "index.html", FRONT / "public" / "llms.txt"]:
        texte = f.read_text(encoding="utf-8")
        assert "11x18fs_43" not in texte and "Sécurité Privée — Nîmes" not in texte, f.name


def test_nginx_aucun_parametre_trop_long():
    """Construction du 21/12/2026 : « nginx: [emerg] too long parameter » (ligne de 7 416 caractères).
    nginx lit chaque paramètre dans une mémoire de 4 Ko : chaque mot de la configuration reste sous 4 000
    caractères, et les règles des pages connues sont identiques et sans doublon."""
    conf = (REPO / "nginx-site.conf").read_text(encoding="utf-8")
    sans_commentaires = "\n".join(l.split("#", 1)[0] for l in conf.splitlines())
    trop_longs = [m[:60] for m in re.split(r"[\s;{}]+", sans_commentaires) if len(m) >= 4000]
    assert not trop_longs, trop_longs
    blocs = re.findall(r"location ~\* \^/\(([^)]*)\)/\?\$ \{([^}]*)\}", conf)
    assert len(blocs) >= 2 and all(len(g) < 2600 for g, _ in blocs), [len(g) for g, _ in blocs]
    assert len({corps for _, corps in blocs}) == 1, "les règles des pages connues doivent être identiques"
    pages = [p for g, _ in blocs for p in g.split("|")]
    assert len(pages) == len(set(pages)), "une page en double dans nginx"
    assert "maitre-chien-france" in pages
