"""Pages « maître-chien » (lot 2 du référencement, 21/12/2026).

GO de Théo (appel du 21/12/2026 vers 01:20, relayé par le pilote) : « laisser les pages qu'on a et d'en recréer
des nouvelles pour la partie maître chien. Ça nous fera encore plus de pages… il faut du volume… il faut qu'on soit
partout. Faut qu'on ressorte dans toutes les premières pages dans la France entière. Si tu veux, on peut négliger
un peu le Nord ». Ces essais gardent les règles données avec ce GO :
- de nouvelles pages (nationale, missions, villes), branchées partout, reliées entre elles et aux pages existantes ;
- du volume sans pages clonées : chaque page a assez de texte propre, et aucune ne recopie une autre, ni une page
  du lot 1 ;
- rien d'inventé : aucun avis, aucun client, aucun chiffre ni délai chiffré, aucune agence, aucune certification ;
  les références sont celles données par Théo, mot pour mot.
"""
import itertools
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FRONT = REPO / "frontend"
DONNEES = FRONT / "src" / "data" / "maitre-chien"
FICHIERS = ["national.json", "missions.json", "villes-sud.json", "villes-centre.json", "villes-ouest.json",
            "villes-est.json", "villes-nord.json"]
SECTEURS_LOT_1 = FRONT / "src" / "data" / "secteurs"


def _pages():
    pages = []
    for f in FICHIERS:
        pages += json.loads((DONNEES / f).read_text(encoding="utf-8"))["pages"]
    return pages


def _textes(p) -> list:
    """Textes affichés propres à la page (les blocs communs écrits dans maitreChien.js n'en font pas partie)."""
    t = list(p["intro"]) + [p["conclusion"]]
    blocs = []
    if p["role"] == "ville":
        t += [p["sites"]["h2"], p["sites"]["intro"], p["missions"]["h2"], p["missions"]["texte"]] + p["missions"]["liste"]
        blocs = p["sites"]["items"]
    else:
        for partie in p["parties"]:
            t += [partie["h2"], partie["intro"]]
            blocs += partie["items"]
    for b in blocs:
        t += [b["h3"], b.get("texte", "")] + list(b.get("liste") or [])
    for q in p["faq"]:
        t += [q["q"], q["r"]]
    return [x for x in t if x]


def _tout_affiche(p) -> str:
    return " ".join(_textes(p) + [p["titre"], p["description"], p["h1"], p["fil"]])


def test_une_page_nationale_six_missions_et_les_villes():
    pages = _pages()
    roles = [p["role"] for p in pages]
    assert roles.count("nationale") == 1
    assert roles.count("mission") == 6
    assert roles.count("ville") >= 40
    assert len({p["slug"] for p in pages}) == len(pages)
    assert all(p["slug"].startswith("/maitre-chien-") for p in pages)


def test_le_nord_en_dernier_et_plus_leger():
    """« Si tu veux, on peut négliger un peu le Nord » : le Nord a moins de pages que chaque autre région."""
    par_region = {}
    for p in _pages():
        if p["role"] == "ville":
            par_region[p["region"]] = par_region.get(p["region"], 0) + 1
    assert set(par_region) == {"sud", "centre", "ouest", "est", "nord"}
    assert all(par_region["nord"] < n for r, n in par_region.items() if r != "nord"), par_region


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
        assert f'<Route path="{s}" element={{<MaitreChienPage slug="{s}" />}} />' in app, s
        assert s[1:] in regle, s
        assert f'["{s}", ' in plan, s
        assert f'{{"loc": "{s}", ' in serveur, s
        assert s in routes, s
        assert f"<loc>https://mtj-securite-privee.fr{s}</loc>" in sitemap, s


def _routes_de_l_application() -> set:
    app = (FRONT / "src" / "App.js").read_text(encoding="utf-8")
    return set(re.findall(r'<Route path="(/[^"]*)"', app))


def test_liens_vers_des_pages_qui_existent():
    slugs = {p["slug"] for p in _pages()}
    routes = _routes_de_l_application()
    for p in _pages():
        for cle in ("proches", "missionsLiees", "villes"):
            for s in p.get(cle, []):
                assert s in slugs, (p["slug"], cle, s)
        for lien in p.get("existantes", []):
            assert lien["href"] in routes, (p["slug"], lien["href"])
        if p["role"] == "ville":
            assert len(p["proches"]) >= 2 and p["missionsLiees"], p["slug"]


def test_les_pages_existantes_menent_aux_nouvelles():
    """Les pages en ligne et celles du lot 1 gardent leur titre ; elles reçoivent seulement des liens."""
    code = (FRONT / "src" / "pages" / "seo" / "liensMaitreChien.js").read_text(encoding="utf-8")
    slugs = {p["slug"] for p in _pages()}
    routes = _routes_de_l_application()
    paires = re.findall(r"'(/[^']+)': \[([^\]]*)\]", code)
    assert len(paires) >= 20
    for source, cibles in paires:
        assert source in routes, source
        for cible in re.findall(r"'(/maitre-chien-[^']+)'", cibles):
            assert cible in slugs, (source, cible)
    assert "liensMaitreChien(data.slug)" in (FRONT / "src" / "pages" / "seo" / "SeoPageLayout.jsx").read_text(encoding="utf-8")
    assert 'to="/maitre-chien-france"' in (FRONT / "src" / "components" / "Footer.jsx").read_text(encoding="utf-8")


def _pages_lot_1():
    pages = []
    for f in sorted(SECTEURS_LOT_1.glob("secteur-*.json")):
        pages += json.loads(f.read_text(encoding="utf-8"))["pages"]
    return pages


def test_titres_descriptions_uniques_et_de_bonne_longueur():
    pages = _pages()
    lot_1 = _pages_lot_1()
    for cle, cle_lot_1 in (("titre", "titre"), ("description", "description"), ("h1", "h1"), ("fil", "fil")):
        valeurs = [p[cle] for p in pages]
        assert len(set(valeurs)) == len(valeurs), f"{cle} en double"
        assert not set(valeurs) & {p[cle_lot_1] for p in lot_1}, f"{cle} déjà pris par le lot 1"
    for p in pages:
        assert len(p["titre"]) <= 65, (p["slug"], len(p["titre"]))
        assert p["titre"].endswith("| MTJ Sécurité Privée"), p["slug"]
        assert 70 <= len(p["description"]) <= 165, (p["slug"], len(p["description"]))
        assert "maître-chien" in p["titre"].lower() and "maître-chien" in p["h1"].lower(), p["slug"]


INTERDITS = [
    "leader", "numéro 1", "n°1", "n° 1", "meilleur", "meilleure", "certifié", "certifiée", "iso 9001", "iso",
    "notre agence", "nos agences", "agence locale", "ans d'expérience", "accords transfrontaliers",
    "nos clients", "nos références", "depuis 20", "depuis 19", "garanti", "garantie", "en moins de", "minutes",
    "avis", "étoiles", "sous 48", "client satisfait", "transfrontali",
]


def test_aucune_promesse_non_prouvee():
    for p in _pages():
        texte = " " + _tout_affiche(p).lower().replace("24 heures du mans", "") + " "
        for mot in INTERDITS:
            assert not re.search(r"(?<![a-zà-ÿ])" + re.escape(mot) + r"(?![a-zà-ÿ])", texte), (p["slug"], mot)


# Références données par Théo (appel du 21/12/2026 vers 01:15, relayé par le pilote), sans année.
REFERENCES = "Références : Grand Prix de Monaco, gala de l'amfAR pendant le Festival de Cannes, 24 Heures du Mans."
CHIFFRES_PERMIS = ["24 Heures du Mans"]


def test_aucun_chiffre_dans_les_textes():
    for p in _pages():
        texte = " ".join(_textes(p) + [p["h1"], p["fil"]])
        for permis in CHIFFRES_PERMIS:
            texte = texte.replace(permis, "")
        assert not re.search(r"\d", texte), (p["slug"], re.findall(r".{20}\d.{20}", texte)[:3])


def test_references_mot_pour_mot():
    for p in _pages():
        texte = _tout_affiche(p)
        if "Références" in texte or "Grand Prix de Monaco" in texte or "amfAR" in texte:
            assert REFERENCES in texte, p["slug"]


def _quadrigrammes(textes) -> set:
    mots = re.findall(r"[a-zà-ÿ']+", " ".join(textes).lower())
    return {tuple(mots[i:i + 4]) for i in range(len(mots) - 3)}


def test_aucune_page_clonee():
    grammes = {p["slug"]: _quadrigrammes(_textes(p)) for p in _pages()}
    for a, b in itertools.combinations(grammes, 2):
        commun = len(grammes[a] & grammes[b]) / max(1, len(grammes[a] | grammes[b]))
        assert commun < 0.15, (a, b, round(commun, 3))


def test_aucune_page_ne_recopie_le_lot_1():
    def textes_lot_1(p):
        t = list(p["intro"]) + [p["lieux"]["intro"], p["cyno"]["texte"], p["conclusion"]]
        t += [i["texte"] for i in p["lieux"]["items"]] + [q["r"] for q in p["faq"]]
        return t
    lot_1 = {p["slug"]: _quadrigrammes(textes_lot_1(p)) for p in _pages_lot_1()}
    for p in _pages():
        g = _quadrigrammes(_textes(p))
        for s, h in lot_1.items():
            commun = len(g & h) / max(1, len(g | h))
            assert commun < 0.1, (p["slug"], s, round(commun, 3))


def test_assez_de_texte_propre_a_chaque_page():
    minimum = {"ville": 230, "mission": 300, "nationale": 450}  # comme les communes du lot 1
    for p in _pages():
        mots = re.findall(r"[a-zà-ÿ']+", " ".join(_textes(p)).lower())
        assert len(mots) >= minimum[p["role"]], (p["slug"], len(mots))


def test_blocs_communs_sans_invention():
    """Les blocs communs ne citent que ce qui est validé : TFP, CNAPS et numéro lu sur la pièce, CYNODEX dans les
    données, races du site en ligne, permanence au numéro du site (jamais écrit en dur)."""
    code = (FRONT / "src" / "pages" / "seo" / "maitreChien.js").read_text(encoding="utf-8")
    assert "${companyInfo.phone}" in code and "07 60" not in code
    assert "${cnapsCompanies.privee.authorization}" in code
    assert "TFP Agent de Sécurité Cynophile" in code
    assert "Intervention rapide ; permanence joignable 24 h/24" in code
    for mot in ("avis", "certifi", "leader", "agence", "minutes", "garanti"):
        assert mot not in re.sub(r"//.*", "", code).lower(), mot
