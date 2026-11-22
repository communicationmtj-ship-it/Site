# -*- coding: utf-8 -*-
"""Une demande envoyée plusieurs fois de suite ne part qu'une fois (22/11/2026).

Constat du 22/11/2026 à 18:53 : une même demande de devis reçue 5 fois en 2 minutes. Le bouton « Envoyer »
restait cliquable pendant l'envoi du mail (quelques secondes) et chaque clic renvoyait la demande.
Correctif : le bouton est bloqué pendant l'envoi (Quote.jsx, ContactPage.jsx, Recrutement.jsx) et le serveur
ne garde et n'envoie qu'une fois une demande identique (même formulaire, mêmes champs, moins de
FENETRE_DOUBLON_MINUTES, mail parti ou en cours). Si le mail de la première n'est pas parti, la nouvelle passe.
Le visiteur reçoit la même réponse ; les textes affichés restent ceux du site en ligne, mot pour mot.
Données d'essai fictives (domaine example.com), aucune donnée de visiteur réel.
"""
import asyncio
import logging
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

# database.py lit ces deux variables à l'import du serveur : posées ici aussi (relecture adverse du 22/11/2026 : ce
# fichier ne devait pas dépendre de l'ordre de la suite). Aucune base n'est jointe : la base est simulée.
os.environ.setdefault("MONGO_URL", "mongodb://127.0.0.1:1")
os.environ.setdefault("DB_NAME", "essai_site_double_envoi_22_11")

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "frontend" / "src" / "components"
MAIL = "visiteur.fictif@example.com"


class _FausseCollection:
    def __init__(self):
        self.docs = []

    async def insert_one(self, doc):
        self.docs.append(dict(doc))

    async def update_one(self, filtre, maj):
        for doc in self.docs:
            if all(doc.get(k) == v for k, v in filtre.items()):
                doc.update(maj.get("$set", {}))

    async def find_one(self, filtre, projection=None):
        from fausse_base_formulaires import correspond
        for doc in reversed(self.docs):
            if correspond(doc, filtre):
                return dict(doc)
        return None


class _FausseBase:
    def __init__(self):
        self.quotes = _FausseCollection()
        self.contacts = _FausseCollection()
        self.recruitments = _FausseCollection()


@pytest.fixture()
def site(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    import server
    from routers import forms

    base = _FausseBase()
    envois = {"devis": [], "contact": [], "recrutement": []}
    etat = {"reponse": True}

    def envoi(nature):
        def _f(**kwargs):
            envois[nature].append(kwargs)
            return etat["reponse"]
        return _f

    monkeypatch.setattr(forms, "_get_db", lambda: base)
    monkeypatch.setattr(forms, "UPLOAD_DIR", tmp_path)
    monkeypatch.setattr(forms, "send_quote_email", envoi("devis"))
    monkeypatch.setattr(forms, "send_contact_email", envoi("contact"))
    monkeypatch.setattr(forms, "send_recruitment_email", envoi("recrutement"))
    return TestClient(server.app), base, envois, etat, forms, tmp_path


def _devis(**extra):
    data = {
        "name": "Visiteur Fictif", "email": MAIL, "phone": "00 00 00 00 00",
        "serviceType": "Agent de prévention et sécurité", "message": "Besoin fictif de surveillance",
        "consent": "true", "ts": str(time.time() - 30), "elapsed": "30",
    }
    data.update(extra)
    return data


def _contact(**extra):
    data = {"name": "Visiteur Fictif", "email": MAIL, "subject": "Sujet fictif", "message": "Message fictif",
            "consent": "true", "ts": str(time.time() - 30), "elapsed": "30"}
    data.update(extra)
    return data


def _candidature(**extra):
    data = {"firstName": "Visiteur", "lastName": "Fictif", "email": MAIL, "phone": "0000000000",
            "message": "Candidature fictive", "consent": "true", "ts": str(time.time() - 30), "elapsed": "30"}
    data.update(extra)
    return data


def _ip(n):
    return {"X-Forwarded-For": f"10.22.11.{n}"}


# ─── Serveur ─────────────────────────────────────────────────────────────────────

def test_cinq_clics_une_seule_demande_et_un_seul_mail(site):
    client, base, envois, _etat, forms, _tmp = site
    reponses = [client.post("/api/quote", data=_devis(), headers=_ip(1)).json() for _ in range(5)]
    assert all(r == {"status": "success", "message": forms.MESSAGE_DEVIS_ENVOYE} for r in reponses)
    assert len(base.quotes.docs) == 1 and len(envois["devis"]) == 1
    assert base.quotes.docs[0]["email_sent"] is True


def test_premier_mail_pas_parti_la_demande_suivante_passe(site):
    client, base, envois, etat, _forms, _tmp = site
    etat["reponse"] = False
    client.post("/api/quote", data=_devis(), headers=_ip(2))
    etat["reponse"] = True
    r = client.post("/api/quote", data=_devis(), headers=_ip(2)).json()
    assert r["status"] == "success"
    assert [d["email_sent"] for d in base.quotes.docs] == [False, True]
    assert len(envois["devis"]) == 2


def test_mail_en_cours_d_envoi_compte_comme_parti(site):
    client, base, envois, _etat, _forms, _tmp = site
    client.post("/api/quote", data=_devis(), headers=_ip(3))
    base.quotes.docs[0].pop("email_sent")      # le premier mail n'a pas encore répondu
    client.post("/api/quote", data=_devis(), headers=_ip(3))
    assert len(base.quotes.docs) == 1 and len(envois["devis"]) == 1


def test_etat_du_mail_jamais_note_ne_retient_pas_au_dela_du_delai_court(site):
    """Serveur arrêté entre l'enregistrement et l'état du mail : passé FENETRE_EN_COURS_MINUTES, la demande passe."""
    client, base, envois, _etat, forms, _tmp = site
    client.post("/api/quote", data=_devis(), headers=_ip(10))
    base.quotes.docs[0].pop("email_sent")
    vieux = datetime.now(timezone.utc) - timedelta(minutes=forms.FENETRE_EN_COURS_MINUTES + 1)
    base.quotes.docs[0]["timestamp"] = vieux.isoformat()
    client.post("/api/quote", data=_devis(), headers=_ip(10))
    assert len(base.quotes.docs) == 2 and len(envois["devis"]) == 2
    assert forms.FENETRE_EN_COURS_MINUTES < forms.FENETRE_DOUBLON_MINUTES


def test_autre_message_ou_autre_service_ce_n_est_pas_un_doublon(site):
    client, base, envois, _etat, _forms, _tmp = site
    client.post("/api/quote", data=_devis(), headers=_ip(4))
    client.post("/api/quote", data=_devis(message="Autre besoin fictif"), headers=_ip(4))
    client.post("/api/quote", data=_devis(serviceType="SSIAP"), headers=_ip(4))
    client.post("/api/quote", data=_devis(company="Société fictive"), headers=_ip(4))
    assert len(base.quotes.docs) == 4 and len(envois["devis"]) == 4


def test_meme_demande_apres_la_fenetre_repart(site):
    client, base, envois, _etat, forms, _tmp = site
    client.post("/api/quote", data=_devis(), headers=_ip(5))
    vieux = datetime.now(timezone.utc) - timedelta(minutes=forms.FENETRE_DOUBLON_MINUTES + 1)
    base.quotes.docs[0]["timestamp"] = vieux.isoformat()
    client.post("/api/quote", data=_devis(), headers=_ip(5))
    assert len(base.quotes.docs) == 2 and len(envois["devis"]) == 2


def test_autre_piece_jointe_ou_piece_ajoutee_ce_n_est_pas_un_doublon(site):
    """Relecture adverse du 22/11/2026 : une demande complétée d'une pièce n'est jamais jetée."""
    client, base, envois, _etat, _forms, tmp = site
    client.post("/api/quote", data=_devis(), headers=_ip(11))
    client.post("/api/quote", data=_devis(), files={"attachment": ("cahier.pdf", b"%PDF-1.4 a", "application/pdf")},
                headers=_ip(11))
    client.post("/api/quote", data=_devis(), files={"attachment": ("plan.pdf", b"%PDF-1.4 b", "application/pdf")},
                headers=_ip(11))
    assert len(base.quotes.docs) == 3 and len(envois["devis"]) == 3
    cv = {"attachments": ("cv.pdf", b"%PDF-1.4 cv", "application/pdf")}
    carte = {"attachments": ("carte.pdf", b"%PDF-1.4 carte", "application/pdf")}
    client.post("/api/recrutement", data=_candidature(), files=cv, headers=_ip(12))
    client.post("/api/recrutement", data=_candidature(), files=carte, headers=_ip(12))
    assert len(base.recruitments.docs) == 2 and len(envois["recrutement"]) == 2


def test_piece_refusee_reste_refusee_meme_apres_une_demande_identique(site):
    client, base, _envois, _etat, _forms, _tmp = site
    client.post("/api/contact", data=_contact(), headers=_ip(13))
    r = client.post("/api/contact", data=_contact(), files={"attachment": ("outil.exe", b"MZ", "application/octet-stream")},
                    headers=_ip(13)).json()
    assert r["status"] == "error" and len(base.contacts.docs) == 1


def test_la_piece_jointe_du_doublon_n_est_pas_gardee(site):
    client, base, _envois, _etat, _forms, tmp = site
    fichier = {"attachment": ("cahier.pdf", b"%PDF-1.4 essai", "application/pdf")}
    client.post("/api/quote", data=_devis(), files=fichier, headers=_ip(6))
    client.post("/api/quote", data=_devis(), files=fichier, headers=_ip(6))
    assert len(base.quotes.docs) == 1
    assert len(list(Path(tmp).iterdir())) == 1


def test_contact_et_candidature_une_seule_fois(site):
    client, base, envois, _etat, forms, tmp = site
    for _ in range(3):
        r = client.post("/api/contact", data=_contact(), headers=_ip(7)).json()
        assert r == {"status": "success", "message": forms.MESSAGE_CONTACT_ENVOYE}
    fichier = {"attachments": ("cv.pdf", b"%PDF-1.4 essai", "application/pdf")}
    for _ in range(3):
        r = client.post("/api/recrutement", data=_candidature(), files=fichier, headers=_ip(8)).json()
        assert r == {"status": "success", "message": forms.MESSAGE_CANDIDATURE_ENVOYEE}
    assert len(base.contacts.docs) == 1 and len(envois["contact"]) == 1
    assert len(base.recruitments.docs) == 1 and len(envois["recrutement"]) == 1
    assert len(list(Path(tmp).iterdir())) == 1


def test_deux_requetes_simultanees_la_seconde_attend_la_premiere():
    """Deux clics presque simultanés : la seconde attend que la première soit enregistrée ou refusée, puis cherche
    en base ; elle ne répond jamais « envoyée » avant de savoir (relecture adverse du 22/11/2026)."""
    from routers import forms
    champs = {"email": MAIL, "message": "Besoin fictif", "attachment_filenames": ["cv.pdf"]}
    ordre = []

    async def premiere(echoue):
        async with forms._une_demande_a_la_fois("devis", champs):
            ordre.append("premiere entre")
            await asyncio.sleep(0.2)
            ordre.append("premiere sort")
            if echoue:
                raise ValueError("pièce refusée")

    async def seconde():
        await asyncio.sleep(0.05)
        async with forms._une_demande_a_la_fois("devis", dict(champs)):
            ordre.append("seconde entre")

    async def scene(echoue):
        ordre.clear()
        r = await asyncio.gather(premiere(echoue), seconde(), return_exceptions=True)
        return r

    asyncio.run(scene(False))
    assert ordre == ["premiere entre", "premiere sort", "seconde entre"]
    r = asyncio.run(scene(True))                   # la première échoue : la seconde passe quand même ensuite
    assert isinstance(r[0], ValueError) and ordre == ["premiere entre", "premiere sort", "seconde entre"]
    assert not forms._en_cours                     # rien ne reste marqué, même après une panne


def test_journal_du_doublon_sans_donnee_du_visiteur(site, caplog):
    client, _base, _envois, _etat, _forms, _tmp = site
    with caplog.at_level(logging.INFO):
        client.post("/api/quote", data=_devis(), headers=_ip(9))
        client.post("/api/quote", data=_devis(), headers=_ip(9))
    assert "reçue une nouvelle fois" in caplog.text
    assert MAIL not in caplog.text and "Fictif" not in caplog.text and "Besoin fictif" not in caplog.text


def test_messages_au_visiteur_mot_pour_mot():
    from routers import forms
    assert forms.MESSAGE_DEVIS_ENVOYE == ("Votre demande de devis a ete envoyee avec succes. Nous vous contacterons "
                                          "dans les plus brefs delais.")
    assert forms.MESSAGE_CONTACT_ENVOYE == ("Votre message a ete envoye avec succes. Nous vous repondrons dans les "
                                            "plus brefs delais.")
    assert forms.MESSAGE_CANDIDATURE_ENVOYEE == ("Votre candidature a ete envoyee avec succes. Nous examinerons "
                                                 "votre profil et vous contacterons rapidement.")


# ─── Navigateur ──────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("nom, libelle", [
    ("Quote.jsx", "Envoyer la demande"),
    ("ContactPage.jsx", "Envoyer le message"),
    ("Recrutement.jsx", "Envoyer ma candidature"),
])
def test_bouton_bloque_pendant_l_envoi(nom, libelle):
    texte = (SRC / nom).read_text(encoding="utf-8")
    assert "if (envoiRef.current) return;" in texte
    assert "envoiRef.current = true;" in texte and "setEnvoiEnCours(true);" in texte
    assert ".finally(() => {\n        envoiRef.current = false;\n        setEnvoiEnCours(false);" in texte
    assert "disabled={envoiEnCours}" in texte and "aria-busy={envoiEnCours}" in texte
    assert libelle in texte                        # le texte du bouton ne change pas
    # le drapeau est posé juste avant l'appel au serveur, après les refus locaux (consentement), qui ne bloquent rien
    pose = texte.index("envoiRef.current = true;")
    assert texte.index("if (envoiRef.current) return;") < pose < texte.index("axios.post(")
    if "Consentement requis" in texte:
        assert texte.index("Consentement requis") < pose
