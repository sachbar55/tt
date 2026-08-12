"""
utils/model_loader.py
=====================
Chargement du modèle de détection de fraude (model_rf_fraud.pkl).

Le fichier .pkl est un dict contenant :
  - model         : RandomForestClassifier entraîné
  - imputer       : SimpleImputer (stratégie median)
  - le_mappings   : dict des mappings LabelEncoder (col -> {valeur: code})
  - feature_cols  : liste ordonnée des colonnes attendues
  - metrics       : métriques de validation (ROC AUC, recall, etc.)
  - threshold     : seuil de décision (défaut 0.5)
  - categorical_options : valeurs autorisées pour chaque liste déroulante

Placez votre fichier dans :  models/model_rf_fraud.pkl
"""

import pickle
from pathlib import Path

import pandas as pd
import streamlit as st

MODEL_PATH = Path(__file__).parent.parent / "models" / "model_rf_fraud.pkl"


@st.cache_resource(show_spinner=False)
def load_artifact():
    """Charge et met en cache l'artefact modèle."""
    if not MODEL_PATH.exists():
        return None
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


def model_ready() -> bool:
    return load_artifact() is not None


def score_dossier(payload: dict) -> dict:
    """
    Score un dossier sinistre.

    Paramètres : dict avec les clés métier (voir utils/preprocessing.py).
    Retourne   : dict avec score (0-1), niveau_risque, seuil, decision.
    """
    from utils.preprocessing import build_feature_vector

    artifact = load_artifact()
    if artifact is None:
        raise RuntimeError(
            "Modèle introuvable. Placez votre fichier model_rf_fraud.pkl "
            "dans le dossier models/ puis relancez l'application."
        )

    X      = build_feature_vector(payload, artifact)
    X_imp  = pd.DataFrame(artifact["imputer"].transform(X), columns=artifact["feature_cols"])
    proba  = float(artifact["model"].predict_proba(X_imp)[0, 1])
    seuil  = float(artifact.get("threshold", 0.5))

    if proba < 0.30:
        niveau = "faible"
    elif proba < 0.60:
        niveau = "moyen"
    else:
        niveau = "eleve"

    return {
        "score":         proba,
        "niveau_risque": niveau,
        "seuil":         seuil,
        "decision":      "Fraude probable" if proba >= seuil else "Normal",
    }
