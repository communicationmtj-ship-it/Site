"""Pages Nîmes : emplacement pour la réponse de Théo (référencement, n° 337 et n° 347, 22/12/2026).

Consigne du pilote (22/12/2026) : « Pages Nîmes : je demande à Théo les villes du Gard et les types de sites.
Prépare la structure en attendant, sans inventer de ville ni de référence. » Avant cela : « seulement des faits
présents dans le logiciel ou confirmés par Théo, aucun client nommé, aucun délai de mobilisation ».

Ces essais gardent :
- une seule source pour les deux pages de Nîmes (« Sécurité privée à Nîmes » et « Maître-chien à Nîmes ») :
  frontend/src/data/interventions-confirmees.json ;
- rien ne s'affiche sans la réponse de Théo recopiée avec ses mots et sa date (vide = page d'aujourd'hui) ;
- ni chiffre, ni adresse, ni client, ni délai dans ce qui sera affiché.
"""
import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "frontend" / "src"
DONNEES = SRC / "data" / "interventions-confirmees.json"
PAGE_LOCALE = SRC / "pages" / "seo" / "pageLocale.js"
PAGE_NIMES = SRC / "pages" / "seo" / "NimesPage.jsx"
MAITRE_CHIEN = SRC / "pages" / "seo" / "maitreChien.js"

INTERDITS = ["client", "délai", "sous 24", "minutes", "heures", "@", "http", "certifi", "iso", "avis", "agence",
             "let's go", "shen yun", "unité", "équipe cynodex"]


def _donnees():
    return json.loads(DONNEES.read_text(encoding="utf-8"))


def test_emplacement_nimes_present_et_bien_forme():
    d = _donnees()
    assert "_regle" in d and "Théo" in d["_regle"]
    n = d["nimes"]
    assert set(n) == {"villes", "typesDeSites", "confirmePar", "date"}
    assert isinstance(n["villes"], list) and isinstance(n["typesDeSites"], list)


def test_rien_sans_la_reponse_datee_de_theo():
    """Une ville ou un type de site n'entre qu'avec les mots de Théo et la date."""
    for cle, c in _donnees().items():
        if cle.startswith("_"):
            continue
        if c["villes"] or c["typesDeSites"]:
            assert c["confirmePar"].strip(), f"{cle} : villes ou sites sans les mots de Théo"
            assert re.fullmatch(r"\d{2}/\d{2}/\d{4}", c["date"]), f"{cle} : date absente ou mal écrite"


def test_rien_d_invente_dans_ce_qui_sera_affiche():
    for cle, c in _donnees().items():
        if cle.startswith("_"):
            continue
        for item in c["villes"] + c["typesDeSites"]:
            assert not re.search(r"\d", item), f"{cle} : chiffre dans « {item} »"
            bas = item.lower()
            assert not any(m in bas for m in INTERDITS), f"{cle} : mot interdit dans « {item} »"


def test_les_faits_ne_sortent_qu_avec_la_reponse():
    s = PAGE_LOCALE.read_text(encoding="utf-8")
    garde = re.search(r"export const reponseDeTheo = \(c\) =>(.*?);\n", s, flags=re.S)
    assert garde, "garde reponseDeTheo introuvable"
    assert "c.confirmePar" in garde.group(1) and "c.date" in garde.group(1)
    assert "if (!reponseDeTheo(c)) return '';" in s
    # Le texte d'aujourd'hui est gardé tel quel ; les faits de Théo s'ajoutent seulement après lui.
    assert ("disponibilité 24h/24 et 7j/7.` + (faits ? `\\n\\n${faits}` : '')," in s)
    # Le texte ajouté : les villes et les sites de Théo dans deux phrases du site, rien d'autre.
    bloc = s[s.index("export function phrasesConfirmees"):s.index("/**\n * Données d'une page de ville")]
    phrases = re.findall(r"phrases\.push\(`([^`]*)`\)", bloc)
    # 22/12/2026 (pilote local_9d67e24f, correction d'exactitude) : au passé, car aucune mission en cours n'est
    # prouvée dans ces communes. Tournures demandées par le pilote.
    assert phrases == ["MTJ Sécurité Privée a déjà travaillé ${listeEt(c.villes.map(aLaVille))}.",
                       "MTJ Sécurité Privée a protégé ${listeEt(c.typesDeSites)}."]


def test_les_deux_pages_de_nimes_lisent_la_meme_source():
    nimes = PAGE_NIMES.read_text(encoding="utf-8")
    assert "import confirmees from '../../data/interventions-confirmees.json';" in nimes
    assert "confirme: confirmees.nimes," in nimes
    mc = MAITRE_CHIEN.read_text(encoding="utf-8")
    assert "import confirmees from '../../data/interventions-confirmees.json';" in mc
    assert "const CONFIRMES_PAR_SLUG = { '/maitre-chien-nimes': confirmees.nimes };" in mc
    assert "const faits = faitsConfirmes(p);" in mc and "if (faits) phrases.push(faits);" in mc


def test_les_villes_de_nimes_viennent_du_releve_du_logiciel():
    """Décision de Théo du 22/12/2026 (relayée par le pilote) : les faits de Nîmes sont choisis d'après des données
    prouvées. Une ville n'entre que si elle est dans le relevé des sites du logiciel (photo du 09/10/2026), le même
    qui fonde « a déjà travaillé à » sur les pages régions et départements."""
    from test_site_territoires_21_12 import RELEVE

    for cle, c in _donnees().items():
        if cle.startswith("_"):
            continue
        hors = [v for v in c["villes"] if v not in RELEVE]
        assert not hors, f"{cle} : villes hors du relevé du logiciel : {hors}"
