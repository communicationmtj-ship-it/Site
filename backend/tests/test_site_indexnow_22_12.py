"""IndexNow (22/12/2026, référencement n° 342, gain n° 4, demande du pilote : « prévenir Bing et les autres
moteurs à chaque mise en ligne »). Tout se joue en local : un faux site et une fausse adresse IndexNow tournent
dans l'essai ; rien ne part vers api.indexnow.org."""
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
PUBLIC = REPO / "frontend" / "public"
SCRIPT = REPO / "deploy" / "indexnow.py"
EN_LIGNE = REPO / "deploy" / "en-ligne-site.sh"


def _module():
    spec = importlib.util.spec_from_file_location("indexnow_essai", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CLE = _module().lire_cle()


# ---------------------------------------------------------------------------------------------- faux site
class FauxSite:
    """Sert des pages (chemin -> (code, corps)) et reçoit les envois IndexNow sur /indexnow."""

    def __init__(self):
        self.pages = {}
        self.envois = []
        self.code_indexnow = 202
        site = self

        class Gestion(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                code, corps = site.pages.get(self.path, (404, ""))
                donnees = corps.encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Length", str(len(donnees)))
                self.end_headers()
                self.wfile.write(donnees)

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                site.envois.append(json.loads(self.rfile.read(n).decode("utf-8")))
                self.send_response(site.code_indexnow)
                self.send_header("Content-Length", "0")
                self.end_headers()

        self.serveur = ThreadingHTTPServer(("127.0.0.1", 0), Gestion)
        self.base = f"http://127.0.0.1:{self.serveur.server_address[1]}"
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()

    def remplir(self, chemins, cle=True):
        self.pages = {"/sitemap.xml": (200, "<urlset>" + "".join(
            f"<url><loc>{self.base}{c}</loc></url>" for c in chemins) + "</urlset>")}
        for c in chemins:
            self.pages[c] = (200, f'<html><script src="/static/js/main.1a2b3c4d.js"></script><h1>{c}</h1></html>')
        if cle:
            self.pages[f"/{CLE}.txt"] = (200, CLE + "\n")
        self.pages.update({"/": (200, "<html>accueil</html>"), "/robots.txt": (200, "User-agent: *")})


@pytest.fixture
def site():
    s = FauxSite()
    yield s
    s.serveur.shutdown()


def _lancer(site, etat, *args):
    env = dict(os.environ, MTJ_SITE=site.base, MTJ_INDEXNOW_API=site.base + "/indexnow",
               MTJ_INDEXNOW_ETAT=str(etat))
    r = subprocess.run([sys.executable, str(SCRIPT), *args], env=env, capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout + r.stderr


# ---------------------------------------------------------------------------------------------- la clé
def test_une_seule_cle_publiee_a_la_racine_et_hors_du_plan():
    assert re.fullmatch(r"[0-9a-f]{32}", CLE)
    assert (PUBLIC / f"{CLE}.txt").read_text(encoding="utf-8").strip() == CLE
    # nginx sert les fichiers de public/ tels quels (dernière règle), pas comme une page
    conf = (REPO / "nginx-site.conf").read_text(encoding="utf-8")
    assert re.search(r"location / \{\s*try_files \$uri =404;", conf)
    assert CLE not in (PUBLIC / "sitemap.xml").read_text(encoding="utf-8")
    assert CLE not in (REPO / "frontend" / "scripts" / "pages-publiques.js").read_text(encoding="utf-8")
    assert ".indexnow-etat.json" in (REPO / ".gitignore").read_text(encoding="utf-8")


def test_empreinte_sans_les_noms_des_fichiers_de_code():
    m = _module()
    a = '<script defer src="/static/js/main.22c87214.js"></script><link href="/static/css/main.d7dc3aea.css">x'
    b = '<script defer src="/static/js/main.99999999.js"></script><link href="/static/css/main.0000aaaa.css">x'
    assert m.empreinte(a) == m.empreinte(b)
    assert m.empreinte(a) != m.empreinte(a.replace(">x", ">y"))


def test_comparer():
    m = _module()
    assert m.comparer({"a": "1", "b": "2", "c": "3"}, {"a": "1", "b": "9", "d": "4"}) == (["d"], ["b"], ["c"])


# ---------------------------------------------------------------------------------------------- de bout en bout
def test_rapport_seul_puis_envoi_puis_rien(site, tmp_path):
    etat = tmp_path / "etat.json"
    site.remplir(["/p1", "/p2", "/p3"])

    code, sortie = _lancer(site, etat)
    assert code == 0, sortie
    assert "RAPPORT SEUL" in sortie and site.envois == [] and not etat.exists()

    code, sortie = _lancer(site, etat, "--envoyer")
    assert code == 0, sortie
    assert "ENVOYÉ À INDEXNOW : 3 adresses (3 nouvelles" in sortie
    envoi = site.envois[0]
    assert envoi["host"] == site.base.split("//")[1] and envoi["key"] == CLE
    assert envoi["keyLocation"] == f"{site.base}/{CLE}.txt"
    assert sorted(envoi["urlList"]) == [site.base + c for c in ("/p1", "/p2", "/p3")]
    assert etat.exists()

    code, sortie = _lancer(site, etat, "--envoyer")
    assert code == 0 and "RIEN À ENVOYER" in sortie and len(site.envois) == 1

    # une nouvelle construction (autres noms de fichiers de code) ne compte pas comme un changement
    for c in ("/p1", "/p2", "/p3"):
        site.pages[c] = (200, site.pages[c][1].replace("1a2b3c4d", "5e6f7a8b"))
    code, sortie = _lancer(site, etat, "--envoyer")
    assert code == 0 and "RIEN À ENVOYER" in sortie and len(site.envois) == 1


def test_seules_les_pages_changees_partent(site, tmp_path):
    etat = tmp_path / "etat.json"
    site.remplir(["/p1", "/p2", "/p3"])
    assert _lancer(site, etat, "--envoyer")[0] == 0
    site.remplir(["/p1", "/p2", "/p4"])  # p3 retirée, p4 nouvelle
    site.pages["/p2"] = (200, "<html><h1>texte changé</h1></html>")
    code, sortie = _lancer(site, etat, "--envoyer")
    assert code == 0, sortie
    assert sorted(site.envois[-1]["urlList"]) == [site.base + c for c in ("/p2", "/p3", "/p4")]
    assert "1 nouvelles, 1 modifiées, 1 retirées" in sortie


def test_un_refus_se_voit_et_rien_n_est_enregistre(site, tmp_path):
    etat = tmp_path / "etat.json"
    site.remplir(["/p1"])
    site.code_indexnow = 422
    code, sortie = _lancer(site, etat, "--envoyer")
    assert code == 1 and "ARRÊT IndexNow" in sortie and "422" in sortie
    assert not etat.exists()  # les mêmes pages repartiront au passage suivant


def test_sans_cle_en_ligne_rien_ne_part(site, tmp_path):
    site.remplir(["/p1"], cle=False)
    code, sortie = _lancer(site, tmp_path / "etat.json", "--envoyer")
    assert code == 1 and "le fichier de clé n'est pas en ligne" in sortie and site.envois == []


def test_une_page_en_erreur_se_voit_et_n_est_pas_oubliee(site, tmp_path):
    etat = tmp_path / "etat.json"
    site.remplir(["/p1", "/p2"])
    assert _lancer(site, etat, "--envoyer")[0] == 0
    site.pages["/p2"] = (500, "")
    code, sortie = _lancer(site, etat, "--envoyer")
    assert code == 1 and "PAGES EN ERREUR : 1" in sortie and len(site.envois) == 1
    assert site.base + "/p2" in json.loads(etat.read_text(encoding="utf-8"))["pages"]


# ---------------------------------------------------------------------------------------------- mise en ligne
def _depot(tmp_path):
    """Un faux dépôt du serveur sur main, à jour de son origine, avec les deux scripts et la clé."""
    origine, depot = tmp_path / "origine.git", tmp_path / "site"
    run = lambda *a, **k: subprocess.run(a, check=True, capture_output=True, text=True, **k)  # noqa: E731
    run("git", "init", "-q", "--bare", "-b", "main", str(origine))
    run("git", "init", "-q", "-b", "main", str(depot))
    (depot / "deploy").mkdir()
    (depot / "frontend" / "public").mkdir(parents=True)
    for f in (SCRIPT, EN_LIGNE):
        (depot / "deploy" / f.name).write_text(f.read_text(encoding="utf-8"), encoding="utf-8")
    (depot / "frontend" / "public" / f"{CLE}.txt").write_text(CLE + "\n", encoding="utf-8")
    (depot / ".gitignore").write_text(".indexnow-etat.json\n", encoding="utf-8")
    ident = ["-c", "user.name=essai", "-c", "user.email=essai"]
    run("git", "add", ".", cwd=depot)
    run("git", *ident, "commit", "-q", "-m", "essai", cwd=depot)
    run("git", "remote", "add", "origin", str(origine), cwd=depot)
    run("git", "push", "-q", "origin", "main", cwd=depot)
    run("git", "branch", "-q", "--set-upstream-to=origin/main", cwd=depot)
    return depot


def _mettre_en_ligne(site, depot, tmp_path):
    journal = tmp_path / "compose.txt"
    faux = tmp_path / "faux_compose.sh"
    faux.write_text(f'echo "$@" >> "{journal}"\n', encoding="utf-8")
    env = dict(os.environ, MTJ_RACINE=str(depot), MTJ_SITE=site.base, MTJ_COMPOSE=f"bash {faux}",
               MTJ_ATTENTE="0", MTJ_PYTHON=sys.executable, MTJ_INDEXNOW_API=site.base + "/indexnow")
    r = subprocess.run(["bash", str(depot / "deploy" / "en-ligne-site.sh")], env=env, capture_output=True,
                       text=True, timeout=120)
    lignes = journal.read_text(encoding="utf-8").splitlines() if journal.exists() else []
    return r.returncode, r.stdout + r.stderr, lignes


def test_la_mise_en_ligne_previent_indexnow(site, tmp_path):
    depot = _depot(tmp_path)
    site.remplir(["/maitre-chien-france", "/securite-cynophile-maitre-chien"])
    code, sortie, compose = _mettre_en_ligne(site, depot, tmp_path)
    assert code == 0, sortie
    assert compose == ["build site-backend site-frontend", "up -d --no-deps site-backend site-frontend"]
    assert "EN LIGNE : site commit" in sortie and "ENVOYÉ À INDEXNOW" in sortie and len(site.envois) == 1
    assert (depot / ".indexnow-etat.json").exists()
    assert subprocess.run(["git", "status", "--porcelain"], cwd=depot, capture_output=True,
                          text=True).stdout == ""


def test_une_page_en_panne_bloque_indexnow(site, tmp_path):
    depot = _depot(tmp_path)
    site.remplir(["/maitre-chien-france", "/securite-cynophile-maitre-chien"])
    site.pages["/maitre-chien-france"] = (500, "")
    code, sortie, _ = _mettre_en_ligne(site, depot, tmp_path)
    assert code == 1 and "IndexNow n'est pas prévenu" in sortie and site.envois == []


def test_un_depot_touche_a_la_main_n_est_pas_construit(site, tmp_path):
    depot = _depot(tmp_path)
    (depot / "deploy" / "indexnow.py").write_text("# modifié à la main\n", encoding="utf-8")
    code, sortie, compose = _mettre_en_ligne(site, depot, tmp_path)
    assert code == 1 and "fichiers modifiés à la main" in sortie and compose == []
