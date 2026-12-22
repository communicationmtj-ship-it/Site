"""Pages régions et départements : la longueur promise (référencement, n° 311, reprise du 22/12/2026).

La note du 21/12/2026 promettait « un vrai texte local […] au moins 230 mots propres » par page ; sous le plafond de
40 % de la semaine, le contrôle s'était arrêté à 110 mots différents (département) et 120 (région). Le pilote, le
22/12/2026 : « Le plafond de 40 % de la semaine n'existe plus […] peut reprendre en branche. » Chaque page sous
240 mots a reçu un paragraphe local de plus, à la fin de son introduction, sans toucher au texte existant.

Les autres règles (aucun chiffre, aucune page clonée, aucune promesse, « a déjà travaillé à » limité au relevé)
restent gardées par test_site_territoires_21_12.py.
"""
import re

from test_site_territoires_21_12 import _pages, _textes

MOTS_PROPRES_MIN = 230


def _mots(p):
    return re.findall(r"[\wÀ-ÿ'-]+", " ".join(_textes(p)))


def test_chaque_page_a_au_moins_230_mots_propres():
    courtes = [(p["slug"], len(_mots(p))) for p in _pages() if len(_mots(p)) < MOTS_PROPRES_MIN]
    assert not courtes, courtes


def test_chaque_introduction_a_au_moins_deux_paragraphes():
    for p in _pages():
        assert len(p["intro"]) >= 2, p["slug"]
