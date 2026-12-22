#!/usr/bin/env python3
"""deploy/indexnow.py : prévenir Bing et les autres moteurs IndexNow des pages du site qui ont changé.

22/12/2026 (référencement, n° 342, gain n° 4, demande du pilote : « prévenir Bing et les autres moteurs
à chaque mise en ligne »). IndexNow est un protocole ouvert, sans compte : on envoie la liste des
adresses changées à api.indexnow.org, qui la partage entre Bing, Yandex, Seznam, Naver et Yep.
Google ne s'en sert pas : pour Google, la Search Console reste le seul moyen.

Lancé sur le serveur, après la mise en ligne (deploy/en-ligne-site.sh le fait tout seul) :
    python3 deploy/indexnow.py             rapport seul : quelles pages ont changé, rien n'est envoyé
    python3 deploy/indexnow.py --envoyer   envoie ces pages à IndexNow

Comment il sait ce qui a changé :
- il lit le plan du site EN LIGNE (sitemap.xml), puis chaque page EN LIGNE (contrôle au passage que
  toutes répondent 200) ;
- il garde l'empreinte de chaque page (son HTML, sans les noms des fichiers de code, qui changent à
  chaque construction) dans .indexnow-etat.json, à la racine du dépôt (hors de git) ;
- il envoie les pages nouvelles, modifiées, et celles retirées du plan du site (les moteurs voient
  alors qu'elles n'existent plus). Le premier envoi contient toutes les pages.
L'état n'est enregistré qu'après un envoi accepté : un échec se voit à l'écran (code de sortie 1) et
les mêmes pages repartent au passage suivant.

La clé (fichier frontend/public/<clé>.txt, publié à la racine du site) prouve que le site est à nous :
ce n'est pas un secret, les moteurs la lisent en ligne. Aucun compte, aucune donnée personnelle.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:  # Python 3.9 et plus
    from zoneinfo import ZoneInfo
    PARIS = ZoneInfo("Europe/Paris")
except Exception:  # pragma: no cover - heure UTC si le fuseau manque
    PARIS = timezone.utc

RACINE = Path(__file__).resolve().parent.parent
PUBLIC = RACINE / "frontend" / "public"
SITE = os.environ.get("MTJ_SITE", "https://mtj-securite-privee.fr").rstrip("/")
API = os.environ.get("MTJ_INDEXNOW_API", "https://api.indexnow.org/indexnow")
ETAT = Path(os.environ.get("MTJ_INDEXNOW_ETAT", str(RACINE / ".indexnow-etat.json")))
AGENT = "MTJ-site-indexnow/1.0"
PAR_ENVOI = 10000  # limite du protocole par envoi
MONTRES = 15  # adresses affichées par catégorie


class Arret(Exception):
    """Arrêt visible : rien n'est envoyé."""


def heure(dt=None):
    return (dt or datetime.now(timezone.utc)).astimezone(PARIS).strftime("%d/%m/%Y %H:%M")


def lire_cle(dossier=None):
    """La clé : le seul fichier <32 caractères hexadécimaux>.txt de public/ qui contient son propre nom."""
    dossier = dossier or PUBLIC
    cles = []
    for f in sorted(dossier.glob("*.txt")):
        if re.fullmatch(r"[0-9a-f]{32}", f.stem) and f.read_text(encoding="utf-8").strip() == f.stem:
            cles.append(f.stem)
    if len(cles) != 1:
        raise Arret(f"il faut une seule clé IndexNow dans {dossier} (trouvé : {len(cles)})")
    return cles[0]


def telecharger(url, delai=20):
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    try:
        with urllib.request.urlopen(req, timeout=delai) as rep:
            return rep.status, rep.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, OSError) as e:
        return 0, str(e)


def empreinte(html):
    """Empreinte du contenu d'une page, sans les noms des fichiers de code (main.<hachage>.js/.css)."""
    propre = re.sub(r"/static/(js|css)/([\w.-]+?)\.[0-9a-f]{8}(\.chunk)?\.(js|css)", r"/static/\1/\2.\4", html)
    return hashlib.sha256(propre.encode("utf-8")).hexdigest()


def adresses_du_plan(xml):
    return [u.strip() for u in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", xml)]


def lire_etat(chemin=None):
    chemin = chemin or ETAT
    if not chemin.exists():
        return {"pages": {}, "dernier_envoi": None}
    try:
        etat = json.loads(chemin.read_text(encoding="utf-8"))
    except ValueError:
        raise Arret(f"état illisible : {chemin} (le renommer pour repartir d'un premier envoi complet)")
    etat.setdefault("pages", {})
    etat.setdefault("dernier_envoi", None)
    return etat


def comparer(anciennes, actuelles):
    """anciennes, actuelles : {adresse: empreinte}. Rend (nouvelles, modifiees, retirees), triées."""
    nouvelles = sorted(u for u in actuelles if u not in anciennes)
    modifiees = sorted(u for u in actuelles if u in anciennes and anciennes[u] != actuelles[u])
    retirees = sorted(u for u in anciennes if u not in actuelles)
    return nouvelles, modifiees, retirees


def envoyer(cle, adresses, hote):
    """Envoie à IndexNow par paquets ; rend la liste des codes de réponse. Lève Arret si un paquet est refusé."""
    codes = []
    for i in range(0, len(adresses), PAR_ENVOI):
        corps = json.dumps({
            "host": hote,
            "key": cle,
            "keyLocation": f"{SITE}/{cle}.txt",
            "urlList": adresses[i:i + PAR_ENVOI],
        }).encode("utf-8")
        req = urllib.request.Request(API, data=corps, method="POST", headers={
            "Content-Type": "application/json; charset=utf-8", "User-Agent": AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as rep:
                code = rep.status
        except urllib.error.HTTPError as e:
            raise Arret(f"IndexNow a refusé l'envoi : code {e.code} ({e.reason})")
        except (urllib.error.URLError, OSError) as e:
            raise Arret(f"IndexNow injoignable : {e}")
        if code not in (200, 202):
            raise Arret(f"IndexNow a répondu {code}")
        codes.append(code)
    return codes


def montrer(titre, adresses):
    print(f"  {titre} : {len(adresses)}")
    for u in adresses[:MONTRES]:
        print(f"    {u}")
    if len(adresses) > MONTRES:
        print(f"    … et {len(adresses) - MONTRES} autres")


def principal(argv=None):
    p = argparse.ArgumentParser(description="Prévenir IndexNow (Bing et autres) des pages changées du site.")
    p.add_argument("--envoyer", action="store_true", help="envoyer pour de bon (sans : rapport seul)")
    args = p.parse_args(argv)

    hote = urllib.parse.urlparse(SITE).netloc
    cle = lire_cle()
    etat = lire_etat()
    dernier = etat.get("dernier_envoi")
    print(f"IndexNow · site {SITE} · dernier envoi accepté : {dernier or 'jamais'}")

    code, texte = telecharger(f"{SITE}/{cle}.txt")
    if code != 200 or texte.strip() != cle:
        raise Arret(f"le fichier de clé n'est pas en ligne ({SITE}/{cle}.txt répond {code}) : "
                    "les moteurs refuseraient l'envoi")

    code, xml = telecharger(f"{SITE}/sitemap.xml")
    plan = adresses_du_plan(xml) if code == 200 else []
    if not plan:
        raise Arret(f"plan du site illisible ({SITE}/sitemap.xml répond {code})")
    etrangeres = [u for u in plan if urllib.parse.urlparse(u).netloc != hote]
    if etrangeres:
        raise Arret(f"{len(etrangeres)} adresse(s) du plan ne sont pas sur {hote}, par exemple {etrangeres[0]}")

    actuelles, erreurs = {}, []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for u, (c, html) in zip(plan, pool.map(telecharger, plan)):
            if c == 200 and html:
                actuelles[u] = empreinte(html)
            else:
                erreurs.append(f"{u} ({c})")
    # une page en erreur garde son ancienne empreinte : elle n'est ni envoyée ni oubliée
    for e in erreurs:
        u = e.rsplit(" (", 1)[0]
        if u in etat["pages"]:
            actuelles[u] = etat["pages"][u]

    nouvelles, modifiees, retirees = comparer(etat["pages"], actuelles)
    a_envoyer = nouvelles + modifiees + retirees
    print(f"Plan du site : {len(plan)} pages · lues en ligne : {len(plan) - len(erreurs)}")
    montrer("nouvelles", nouvelles)
    montrer("modifiées", modifiees)
    montrer("retirées du plan", retirees)
    if erreurs:
        print(f"PAGES EN ERREUR : {len(erreurs)} (ni envoyées ni oubliées, à regarder)")
        for e in erreurs[:MONTRES]:
            print(f"    {e}")

    if not a_envoyer:
        print(f"RIEN À ENVOYER : aucune page changée depuis le dernier envoi ({dernier or 'jamais'}).")
        return 1 if erreurs else 0
    if not args.envoyer:
        print(f"RAPPORT SEUL : rien envoyé ({len(a_envoyer)} adresses prêtes). "
              "Pour envoyer : python3 deploy/indexnow.py --envoyer")
        return 1 if erreurs else 0

    codes = envoyer(cle, a_envoyer, hote)
    etat = {"pages": actuelles, "dernier_envoi": heure(), "envoyees": len(a_envoyer)}
    ETAT.write_text(json.dumps(etat, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    print(f"ENVOYÉ À INDEXNOW : {len(a_envoyer)} adresses ({len(nouvelles)} nouvelles, {len(modifiees)} "
          f"modifiées, {len(retirees)} retirées), réponse {', '.join(map(str, codes))}, le {etat['dernier_envoi']}.")
    return 1 if erreurs else 0


if __name__ == "__main__":
    try:
        sys.exit(principal())
    except Arret as e:
        print(f"ARRÊT IndexNow : {e}. Rien envoyé.")
        sys.exit(1)
