"""
utils/preprocessing.py
=======================
Pipeline de prétraitement d'un dossier sinistre avant scoring par le modèle RF.
"""

import datetime as dt
import pandas as pd


VILLES_GRANDES = [
    "CASABLANCA","TANGER","SALE","RABAT","OUJDA",
    "MARRAKECH","MEKNES","MOHAMEDIA","FES","SAFI",
    "AGADIR","EL JADIDA","KENITRA",
]

MARQUES_LUXE = [
    "AUDI","BMW","MERCEDES","LANDROVER","VOLVO","JEEP","ALFA ROMEO",
]


def get_type_ville(ville: str) -> str:
    return "grande" if str(ville).upper() in VILLES_GRANDES else "petite"


def get_type_marque(marque: str) -> str:
    return "luxe" if str(marque).upper() in MARQUES_LUXE else "non luxe"


def get_type_montant(montant: float) -> str:
    return "grand" if montant >= 10000 else "petit"


def encode(le_mappings: dict, col: str, val: str) -> int:
    """Encode val selon le mapping LabelEncoder sauvegardé. Retourne 0 si inconnu."""
    return int(le_mappings.get(col, {}).get(str(val), 0))


def build_feature_vector(payload: dict, artifact: dict) -> pd.DataFrame:
    """
    Construit un DataFrame à une ligne prêt pour model.predict_proba().

    payload (dict) :
        ville, marque, marque2, compagnie, garantie, responsabilite,
        montant_dommage (float), periode (int), date_sinistre (date)
    """
    le   = artifact["le_mappings"]
    cols = artifact["feature_cols"]

    montant   = float(payload["montant_dommage"])
    marque    = str(payload.get("marque",  "")).upper()
    marque2   = str(payload.get("marque2", "")).upper()
    ville     = str(payload.get("ville",   "")).upper()
    date_sin  = payload.get("date_sinistre", dt.date.today())

    row = {
        "Ville":          encode(le, "Ville",          ville),
        "Marque":         encode(le, "Marque",         marque),
        "Marque2":        encode(le, "Marque2",        marque2),
        "Compagnie":      encode(le, "Compagnie",      payload.get("compagnie", "")),
        "Garantie":       encode(le, "Garantie",       payload.get("garantie",  "")),
        "Responsabilité": encode(le, "Responsabilité", payload.get("responsabilite", "0%")),
        "Montant dommage": montant,
        "Période":         float(payload.get("periode", 6)),
        "Type ville":      encode(le, "Type ville",   get_type_ville(ville)),
        "Type montant":    encode(le, "Type montant", get_type_montant(montant)),
        "Type marque":     encode(le, "Type marque",  get_type_marque(marque)),
        "Type marque2":    encode(le, "Type marque2", get_type_marque(marque2)),
        "mois":            date_sin.month,
        "annee":           date_sin.year,
    }

    # Ne garder que les colonnes dans l'ordre exact attendu par le modele
    return pd.DataFrame([row])[[c for c in cols if c in row]]

