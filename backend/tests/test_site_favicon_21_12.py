"""Favicon du site (n° 324, Théo, appel du 21/12/2026 vers 15:57 : « le favicon du site internet, il bug, ça
dépend les navigateurs »). Cause : le logo entier, très large, blanc sur fond transparent, réduit dans un
carré : illisible à 16-48 px et invisible sur un onglet clair. Remède : le trident du logo, blanc sur fond noir,
en plusieurs tailles déclarées, un manifeste, et nginx qui les sert avec le bon type et un cache court."""
import json
import re
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[2]
PUBLIC = REPO / "frontend" / "public"


def test_les_icones_ont_leurs_tailles_et_un_fond():
    ico = Image.open(PUBLIC / "favicon.ico")
    assert {(16, 16), (32, 32), (48, 48)} <= set(ico.info["sizes"])
    attendu = {"favicon-32x32.png": 32, "favicon-48x48.png": 48, "favicon.png": 48,
               "apple-touch-icon.png": 180, "icon-192.png": 192, "icon-512.png": 512}
    for nom, n in attendu.items():
        im = Image.open(PUBLIC / nom).convert("RGBA")
        assert im.size == (n, n), nom
        pixels = list(im.getdata())
        noirs = sum(1 for p in pixels if p[3] == 255 and max(p[:3]) < 40)
        assert noirs > 0.3 * len(pixels), (nom, "fond noir opaque attendu")
        # Version B (logo entier) : le texte est plus fin qu'un pixel aux petites tailles ; mesuré le 21/12/2026,
        # le point le plus clair n'est qu'un gris (177 à 32 px, 116 à 16 px). On exige seulement un motif visible.
        assert any(p[0] > 100 and p[3] > 200 for p in pixels), (nom, "motif visible attendu")
    assert Image.open(PUBLIC / "apple-touch-icon.png").mode == "RGB"


def test_les_icones_sont_declarees():
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    for morceau in ('href="%PUBLIC_URL%/favicon.ico?v=3" sizes="16x16 32x32 48x48"',
                    'sizes="32x32" href="%PUBLIC_URL%/favicon-32x32.png?v=3"',
                    'sizes="48x48" href="%PUBLIC_URL%/favicon-48x48.png?v=3"',
                    'sizes="192x192" href="%PUBLIC_URL%/icon-192.png?v=3"',
                    'rel="apple-touch-icon" sizes="180x180" href="%PUBLIC_URL%/apple-touch-icon.png?v=3"',
                    'rel="manifest" href="%PUBLIC_URL%/site.webmanifest?v=3"'):
        assert morceau in html, morceau
    manifeste = json.loads((PUBLIC / "site.webmanifest").read_text(encoding="utf-8"))
    assert manifeste["name"] == "MTJ Sécurité Privée"
    tailles = {i["sizes"] for i in manifeste["icons"]}
    assert {"192x192", "512x512"} <= tailles
    for i in manifeste["icons"]:
        assert (PUBLIC / i["src"].lstrip("/")).exists(), i["src"]


def test_nginx_sert_les_icones_avant_la_regle_des_fichiers_statiques():
    conf = (REPO / "nginx-site.conf").read_text(encoding="utf-8")
    manifeste = re.search(r"location = /site\.webmanifest \{([^}]*\}[^}]*)\}", conf)
    assert manifeste and "default_type application/manifest+json;" in manifeste.group(1)
    icones = conf.index("location ~* ^/(favicon\\.ico|")
    statiques = conf.index("location ~* \\.(js|css|png|")
    assert icones < statiques, "les regex nginx se lisent dans l'ordre : la règle des icônes doit passer avant"
    bloc = conf[icones:conf.index("}", icones)]
    assert "expires 7d;" in bloc and "immutable" not in bloc
    for nom in ("favicon.ico", "favicon.png", "favicon-32x32.png", "favicon-48x48.png",
                "apple-touch-icon.png", "icon-192.png", "icon-512.png"):
        assert (PUBLIC / nom).exists(), nom
        motif = re.search(r"location ~\* (\S+) \{", conf[icones:]).group(1)
        assert re.match(motif, "/" + nom, re.I), nom
