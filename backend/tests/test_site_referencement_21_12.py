"""Pages locales des secteurs Monaco, Cannes et Saint-Tropez (lot 1 du référencement, 21/12/2026).

Décision de Théo du 19/12/2026 vers 23:10 (n° 245) : « Je veux que tu mettes le paquet en référencement
que ce soit sur Monaco, Cannes, Saint-Tropez et toutes les villes dans un secteur de 20 kilomètres autour
de ces villes. » Ces essais gardent les règles de contenu :
- chaque page est branchée partout (application, serveur web, plans du site) ;
- titres, descriptions et titres de page uniques, de bonne longueur ;
- aucun texte copié d'une page à l'autre, assez de texte propre à chaque page ;
- rien sur MTJ qui ne soit prouvé : aucun chiffre, aucune agence locale, aucun « leader », aucune
  certification ; Monaco : « nous intervenons à Monaco » (Théo, 21/12/2026 vers 01:20, « On est agréé pour
  travailler en France et la loi nous permet de travailler à Monaco »), sans rien inventer autour ;
- les phrases qui attendent Théo (champ « aValider ») portent la mention et ne sont jamais affichées.
"""
import itertools
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FRONT = REPO / "frontend"
SECTEURS = FRONT / "src" / "data" / "secteurs"
FICHIERS = ["secteur-monaco.json", "secteur-cannes.json", "secteur-saint-tropez.json", "secteur-var.json"]


def _pages():
    pages = []
    for f in FICHIERS:
        pages += json.loads((SECTEURS / f).read_text(encoding="utf-8"))["pages"]
    return pages


def _textes(p) -> list:
    """Textes affichés propres à la page (hors titres de navigation et hors « aValider »)."""
    t = list(p["intro"]) + [p["lieux"]["h2"], p["lieux"]["intro"], p["cyno"]["h2"], p["cyno"]["texte"], p["conclusion"]]
    for i in p["lieux"]["items"] + p["cyno"].get("items", []):
        t += [i["h3"], i["texte"]] + list(i.get("liste") or [])
    for c in p.get("communes", []):
        t += [c["nom"], c["texte"]]
    t += [p.get("communesTitre", ""), p.get("communesIntro", "")]
    for q in p["faq"]:
        t += [q["q"], q["r"]]
    return [x for x in t if x]


def _tout_affiche(p) -> str:
    return " ".join(_textes(p) + [p["titre"], p["description"], p["h1"], p["fil"]])


def test_quarante_et_une_pages_et_quatre_secteurs():
    pages = _pages()
    assert len(pages) == 41
    assert sorted(p["slug"] for p in pages if p["role"] == "secteur") == [
        "/securite-privee-cannes", "/securite-privee-monaco", "/securite-privee-saint-tropez", "/securite-privee-var"]
    assert len({p["slug"] for p in pages}) == len(pages)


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
        assert f'<Route path="{s}" element={{<SecteurLocalPage slug="{s}" />}} />' in app, s
        assert s[1:] in regle, s
        assert f'["{s}", ' in plan, s
        assert f'{{"loc": "{s}", ' in serveur, s
        assert s in routes, s
        assert f"<loc>https://mtj-securite-privee.fr{s}</loc>" in sitemap, s


def test_liens_vers_des_pages_qui_existent():
    slugs = {p["slug"] for p in _pages()}
    for p in _pages():
        for v in p.get("voisines", []):
            assert v in slugs, (p["slug"], v)


def test_titres_descriptions_uniques_et_de_bonne_longueur():
    pages = _pages()
    for cle in ("titre", "description", "h1", "fil"):
        valeurs = [p[cle] for p in pages]
        assert len(set(valeurs)) == len(valeurs), f"{cle} en double"
    for p in pages:
        assert len(p["titre"]) <= 65, (p["slug"], len(p["titre"]))
        assert p["titre"].endswith("| MTJ Sécurité Privée") or p["titre"].endswith("| MTJ Sécurité"), p["slug"]
        assert 70 <= len(p["description"]) <= 165, (p["slug"], len(p["description"]))
        assert "cynophile" in p["h1"].lower() or "cynophile" in p["titre"].lower(), p["slug"]


INTERDITS = [
    "leader", "numéro 1", "n°1", "n° 1", "meilleur", "certifié", "certifiée", "iso 9001", "iso",
    "notre agence", "nos agences", "agence locale", "ans d'expérience", "accords transfrontaliers",
    "nos clients", "nos références", "depuis 20", "garanti", "en moins de", "minutes",
]


def test_aucune_promesse_non_prouvee():
    for p in _pages():
        texte = " " + _tout_affiche(p).lower() + " "
        for mot in INTERDITS:
            assert not re.search(r"(?<![a-zà-ÿ])" + re.escape(mot) + r"(?![a-zà-ÿ])", texte), (p["slug"], mot)


# Noms propres et qualifications qui contiennent des chiffres (pas des affirmations sur MTJ).
# 21/12/2026 : références données par Théo (appel vers 01:15, relayé par le pilote) : « 24 Heures du Mans ».
CHIFFRES_PERMIS = ["SSIAP 1, 2 et 3", "Cap 3000", "E-1027", "24 Heures du Mans"]


def test_aucun_chiffre_dans_les_textes_locaux():
    for p in _pages():
        texte = " ".join(_textes(p) + [p["h1"], p["fil"]])
        for permis in CHIFFRES_PERMIS:
            texte = texte.replace(permis, "")
        assert not re.search(r"\d", texte), (p["slug"], re.findall(r".{20}\d.{20}", texte)[:3])


def _quadrigrammes(p) -> set:
    mots = re.findall(r"[a-zà-ÿ']+", " ".join(_textes(p)).lower())
    return {tuple(mots[i:i + 4]) for i in range(len(mots) - 3)}


def test_aucun_copier_coller_entre_pages():
    grammes = {p["slug"]: _quadrigrammes(p) for p in _pages()}
    for a, b in itertools.combinations(grammes, 2):
        commun = len(grammes[a] & grammes[b]) / max(1, len(grammes[a] | grammes[b]))
        assert commun < 0.15, (a, b, round(commun, 3))


def test_assez_de_texte_propre_a_chaque_page():
    minimum = {"commune": 230, "groupe": 330, "secteur": 400}
    for p in _pages():
        mots = re.findall(r"[a-zà-ÿ']+", " ".join(_textes(p)).lower())
        assert len(mots) >= minimum[p["role"]], (p["slug"], len(mots))


def test_monaco_la_phrase_decidee_par_theo_et_rien_de_plus():
    """Théo, 21/12/2026 vers 01:20 (relayé par le pilote) : « On est agréé pour travailler en France et la loi
    nous permet de travailler à Monaco ». La page le dit, sans numéro d'autorisation ni nom de loi inventés."""
    page = next(p for p in _pages() if p["slug"] == "/securite-privee-monaco")
    texte = _tout_affiche(page)
    assert "nous intervenons à Monaco" in texte
    assert "Monaco" in page["zone"]
    for p in _pages():
        bas = _tout_affiche(p).lower()
        for phrase in ["autorisation monégasque", "ordonnance souveraine", "loi n", "agrément monégasque",
                       "transfrontali"]:
            assert phrase not in bas, (p["slug"], phrase)


def test_phrases_a_valider_marquees_et_jamais_affichees():
    for p in _pages():
        for phrase in p.get("aValider", []):
            assert "À VALIDER PAR THÉO" in phrase, p["slug"]
    code = (FRONT / "src" / "pages" / "seo" / "secteurLocal.js").read_text(encoding="utf-8")
    sans_commentaires = re.sub(r"//.*", "", code)
    assert "aValider" not in sans_commentaires
    assert "VALIDER" not in sans_commentaires


def test_numero_d_autorisation_lu_sur_la_piece():
    """Le numéro affiché vient de data/mock.js ; lu sur la décision du CNAPS du 23/05/2024 le 21/12/2026."""
    mock = (FRONT / "src" / "data" / "mock.js").read_text(encoding="utf-8")
    assert "AUT-083-2123-05-23-20240933884" in mock
    assert "AUT-083-2123-05-23-20240933884" in (FRONT / "public" / "llms.txt").read_text(encoding="utf-8")
