"""Liens du Var vers les pages maître-chien de Hyères, Draguignan et La Seyne-sur-Mer (n° 334, 22/12/2026 soir).

Relevé sur la construction du 22/12/2026 (lot bbaab02) : ces trois pages ne recevaient que 4 à 6 liens du site,
alors que le Var est le secteur où MTJ sort le mieux. Les pages du secteur de Saint-Tropez y mènent désormais,
et la page Toulon mène aux deux pages voisines. Aucun texte n'est touché : seuls les « Pages associées » changent.
"""
import json
import re
from pathlib import Path

FRONT = Path(__file__).resolve().parents[2] / "frontend"
LIENS = FRONT / "src" / "pages" / "seo" / "liensMaitreChien.js"
SECTEURS = FRONT / "src" / "data" / "secteurs"


def _code():
    return LIENS.read_text(encoding="utf-8")


def _liste(nom):
    m = re.search(r"const " + nom + r" = \[(.*?)\];", _code(), re.S)
    assert m, nom
    return re.findall(r"'(/[^']+)'", m.group(1))


def test_le_secteur_de_saint_tropez_entier_et_rien_que_le_var():
    pages = json.loads((SECTEURS / "secteur-saint-tropez.json").read_text(encoding="utf-8"))["pages"]
    attendues = {p["slug"] for p in pages if p.get("departement") == "Var"}
    assert attendues and set(_liste("PAGES_VAR_LOT1")) == attendues
    for fichier in ("secteur-cannes.json", "secteur-monaco.json"):
        autres = {p["slug"] for p in json.loads((SECTEURS / fichier).read_text(encoding="utf-8"))["pages"]}
        assert not autres & set(_liste("PAGES_VAR_LOT1")), fichier


def test_les_cibles_existent_et_ont_un_libelle():
    code = _code()
    libelles = set(re.findall(r"^\s*'(/maitre-chien-[^']+)':\s*['\"]", code, re.M))
    for cible in _liste("LIENS_VAR") + ["/maitre-chien-la-seyne-sur-mer"]:
        assert cible in libelles, cible
        assert (FRONT / "public" / "sitemap.xml").read_text(encoding="utf-8").count(cible + "<") == 1, cible


def test_toulon_et_saint_tropez_gardent_leurs_liens_d_avant():
    code = _code()
    toulon = re.search(r"'/securite-privee-toulon': \[(.*?)\]", code).group(1)
    assert toulon.startswith("'/maitre-chien-toulon', '/maitre-chien-france'")
    assert "'/maitre-chien-la-seyne-sur-mer'" in toulon and "'/maitre-chien-hyeres'" in toulon
    st = re.search(r"'/securite-privee-saint-tropez': \[(.*?)\]", code).group(1)
    assert st.startswith("'/maitre-chien-france', '/maitre-chien-villa-residence'")
    # Le défaut des autres communes reste la page nationale.
    assert "const PAR_DEFAUT_COMMUNES = ['/maitre-chien-france'];" in code
