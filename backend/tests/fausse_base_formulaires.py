# -*- coding: utf-8 -*-
"""Filtre de recherche d'une fausse base, comme MongoDB, pour les essais des formulaires (22/11/2026).

Sert au contrôle des demandes reçues deux fois (backend/routers/forms.py, _demande_deja_recue) : égalité (None
trouve aussi un champ absent ; une liste ne trouve que la même liste), « $gte », « $ne », « $exists », « $or ».
Un opérateur inconnu fait échouer l'essai au lieu d'être ignoré.
"""

_ABSENT = object()


def _condition(valeur, condition) -> bool:
    if isinstance(condition, dict) and condition and all(str(k).startswith("$") for k in condition):
        inconnus = set(condition) - {"$gte", "$ne", "$exists"}
        assert not inconnus, f"opérateur non simulé : {inconnus}"
        present = valeur is not _ABSENT
        v = None if valeur is _ABSENT else valeur
        if "$exists" in condition and present != bool(condition["$exists"]):
            return False
        if "$gte" in condition and (v is None or v < condition["$gte"]):
            return False
        if "$ne" in condition and v == condition["$ne"] and not (condition["$ne"] is not None and not present):
            return False
        return True
    v = None if valeur is _ABSENT else valeur
    return v == condition


def correspond(doc: dict, filtre: dict) -> bool:
    for cle, condition in filtre.items():
        if cle == "$or":
            if not any(correspond(doc, f) for f in condition):
                return False
            continue
        assert not str(cle).startswith("$"), f"opérateur non simulé : {cle}"
        if not _condition(doc.get(cle, _ABSENT), condition):
            return False
    return True
