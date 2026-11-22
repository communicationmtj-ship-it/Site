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
import logging
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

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
        def correspond(valeur, condition):
            if isinstance(condition, dict):
                inconnus = set(condition) - {"$gte", "$ne"}
                assert not inconnus, f"opérateur non simulé : {inconnus}"
                if "$gte" in condition and (valeur is None or valeur < condition["$gte"]):
                    return False
                if "$ne" in condition and valeur == condition["$ne"]:
                    return False
                return True
            return valeur == condition
        for doc in reversed(self.docs):
            if all(correspond(doc.get(k), v) for k, v in filtre.items()):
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


def test_deux_requetes_simultanees_une_seule_passe():
    """Deux clics presque simultanés : la seconde arrive pendant que la première est enregistrée."""
    from routers import forms
    champs = {"email": MAIL, "message": "Besoin fictif"}
    with forms._demande_en_cours("devis", champs) as premiere:
        with forms._demande_en_cours("devis", dict(champs)) as seconde:
            assert premiere is False and seconde is True
        with forms._demande_en_cours("contact", champs) as autre_formulaire:
            assert autre_formulaire is False
    assert not forms._en_cours                     # rien ne reste marqué après la fin
    with pytest.raises(RuntimeError):
        with forms._demande_en_cours("devis", champs):
            raise RuntimeError("panne pendant l'enregistrement")
    assert not forms._en_cours                     # une panne ne bloque pas les demandes suivantes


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
    # le drapeau est posé juste avant l'appel au serveur, après les refus locaux (consentement)
    assert texte.index("envoiRef.current = true;") < texte.index("axios.post(")
