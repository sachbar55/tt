"""
utils/visualization.py
=======================
Fonctions de visualisation réutilisables dans toutes les pages.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


COLORS = {
    "faible": "#1D9E75",
    "moyen":  "#D8A52E",
    "eleve":  "#D85A30",
    "primary": "#1B4F72",
    "light":   "#AED6F1",
}


def gauge_score(score: float, title: str = "Score de fraude") -> go.Figure:
    """Jauge de 0 à 100% pour le score de fraude."""
    couleur = COLORS["faible"] if score < 0.3 else COLORS["moyen"] if score < 0.6 else COLORS["eleve"]
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=round(score * 100, 1),
        number={"suffix": "%", "font": {"size": 36}},
        title={"text": title, "font": {"size": 16}},
        gauge={
            "axis":  {"range": [0, 100], "tickwidth": 1},
            "bar":   {"color": couleur},
            "steps": [
                {"range": [0,  30],  "color": "#D5F5E3"},
                {"range": [30, 60],  "color": "#FCF3CF"},
                {"range": [60, 100], "color": "#FADBD8"},
            ],
            "threshold": {
                "line":  {"color": "#1B4F72", "width": 3},
                "thickness": 0.75,
                "value": 50,
            },
        },
    ))
    fig.update_layout(height=260, margin=dict(t=40, b=0, l=20, r=20))
    return fig


def bar_importance(feature_cols: list, importances: list) -> go.Figure:
    """Barres horizontales de l'importance des variables du modèle."""
    pairs = sorted(zip(feature_cols, importances), key=lambda x: x[1])
    labels = [p[0] for p in pairs]
    vals   = [round(p[1] * 100, 2) for p in pairs]

    fig = go.Figure(go.Bar(
        x=vals, y=labels, orientation="h",
        marker_color=COLORS["primary"],
    ))
    fig.update_layout(
        title="Importance des variables (modèle Random Forest)",
        xaxis_title="Importance (%)",
        height=340,
        margin=dict(l=10, r=10, t=40, b=10),
    )
    return fig


def pie_risque(df: pd.DataFrame) -> go.Figure:
    """Camembert de la répartition des niveaux de risque."""
    counts = df["niveau_risque"].value_counts()
    labels_map = {"faible": "Faible", "moyen": "Moyen", "eleve": "Élevé"}
    labels = [labels_map.get(k, k) for k in counts.index]
    fig = go.Figure(go.Pie(
        labels=labels, values=counts.values,
        marker_colors=[COLORS.get(k, "#ccc") for k in counts.index],
        hole=0.4,
    ))
    fig.update_layout(title="Répartition des niveaux de risque", height=300,
                      margin=dict(t=40, b=0))
    return fig


def scatter_montant_score(df: pd.DataFrame) -> go.Figure:
    """Scatter : montant dommage vs score fraude, coloré par niveau de risque."""
    color_map = {"faible": COLORS["faible"], "moyen": COLORS["moyen"], "eleve": COLORS["eleve"]}
    fig = px.scatter(
        df, x="montant_dommage", y="score_fraude",
        color="niveau_risque",
        color_discrete_map=color_map,
        hover_data=["id", "marque", "garantie"],
        labels={"montant_dommage": "Montant dommage (DH)", "score_fraude": "Score de fraude"},
        title="Score de fraude vs Montant du dommage",
    )
    fig.add_hline(y=0.5, line_dash="dash", line_color="#888",
                  annotation_text="Seuil de décision (0.5)")
    fig.update_layout(height=340, margin=dict(t=40, b=10))
    return fig
