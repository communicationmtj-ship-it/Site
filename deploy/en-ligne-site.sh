#!/usr/bin/env bash
# deploy/en-ligne-site.sh : construire et redémarrer le site vitrine, le contrôler, puis prévenir IndexNow.
#
# 22/12/2026 (référencement, n° 342, gain n° 4 : « prévenir Bing et les autres moteurs à chaque mise en
# ligne »). Ce script fait ce que faisaient les lignes SERVEUR du site collées à la main le 21/12/2026
# (contrôles du dépôt, construction, redémarrage, pages en 200), puis lance deploy/indexnow.py --envoyer.
#
# À lancer sur le serveur APRÈS l'avance rapide du dépôt (le script ne fusionne rien) :
#     cd /opt/mtj-site && git fetch -q origin && git merge --ff-only <commit> && bash deploy/en-ligne-site.sh
#
# - Une construction refusée laisse l'ancien site en ligne (gardes du Dockerfile) : « ARRÊT », rien de redémarré.
# - IndexNow n'est prévenu que si les pages contrôlées répondent 200.
# - Un échec d'IndexNow ne défait rien : il se voit à l'écran (code de sortie 1), et les mêmes pages repartent
#   à la mise en ligne suivante (deploy/indexnow.py n'enregistre son état qu'après un envoi accepté).
# Aucun retour arrière, aucune fusion, aucun envoi forcé.
set -euo pipefail

RACINE="${MTJ_RACINE:-/opt/mtj-site}"
SITE="${MTJ_SITE:-https://mtj-securite-privee.fr}"
# (les réglages ci-dessous ne servent qu'aux essais : ils remplacent les vraies commandes par des fausses)
read -r -a COMPOSE <<< "${MTJ_COMPOSE:-sudo docker compose}"
ATTENTE="${MTJ_ATTENTE:-15}"
PYTHON="${MTJ_PYTHON:-python3}"
cd "$RACINE"

arret() { echo "ARRÊT : $1"; exit 1; }

[ "$(git branch --show-current)" = main ] || arret "le dépôt du site n'est pas sur main : rien construit"
[ -z "$(git status --porcelain --untracked-files=no)" ] || arret "fichiers modifiés à la main dans $RACINE : rien construit"
git fetch -q origin || arret "lecture de GitHub impossible : rien construit"
[ -z "$(git log --oneline origin/main..HEAD)" ] || arret "le dépôt du serveur a des commits absents de main : rien construit"
COMMIT="$(git rev-parse --short HEAD)"
echo "Site : commit $COMMIT · $(git log -1 --format=%s)"

"${COMPOSE[@]}" build site-backend site-frontend || arret "construction refusée : l'ancien site reste en ligne"
"${COMPOSE[@]}" up -d --no-deps site-backend site-frontend || arret "redémarrage refusé"
sleep "$ATTENTE"

KO=0
for p in / /maitre-chien-france /securite-cynophile-maitre-chien /sitemap.xml /robots.txt; do
  c="$(curl -s -o /dev/null -w '%{http_code}' "$SITE$p" || true)"
  echo "site $p : $c"
  [ "$c" = 200 ] || KO=1
done
[ "$KO" = 0 ] || arret "une page du site ne répond pas 200 : IndexNow n'est pas prévenu"
echo "EN LIGNE : site commit $COMMIT"

export MTJ_SITE="$SITE"
"$PYTHON" deploy/indexnow.py --envoyer \
  || { echo "IndexNow : échec ci-dessus ; le site reste en ligne, les pages repartiront à la prochaine mise en ligne"; exit 1; }
echo "FIN : site commit $COMMIT en ligne ; IndexNow : voir la ligne au-dessus"
