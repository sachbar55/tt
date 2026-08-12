"""Page 6 — Pilotage du modèle ML (performance en production)."""

from pathlib import Path
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st

from utils.auth import require_auth
from utils.data_loader import init_data
from utils.model_loader import model_ready, load_artifact
from utils.visualization import bar_importance

st.set_page_config(page_title="Pilotage modèle — AtlantaSanad", page_icon="", layout="wide")
css = (Path(__file__).parent.parent / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
require_auth()
init_data()

st.title("Pilotage du modèle de détection de fraude")

if not model_ready():
    st.error(
        "Modèle introuvable. Placez `model_rf_fraud.pkl` dans le dossier `models/`."
    )
    st.stop()

artifact = load_artifact()
metrics  = artifact.get("metrics", {})
feature_cols   = artifact["feature_cols"]
importances    = artifact["model"].feature_importances_
threshold      = artifact.get("threshold", 0.5)

# ── Métriques de référence ─────────────────────────────────────────
st.markdown("### 📊 Métriques de validation (entraînement)")

c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("ROC AUC",         f"{metrics.get('roc_auc',0):.3f}")
c2.metric("PR AUC",          f"{metrics.get('pr_auc',0):.3f}")
c3.metric("Balanced Acc.",   f"{metrics.get('balanced_accuracy',0):.3f}")
c4.metric("Recall fraude",   f"{metrics.get('recall_fraud',0):.0%}")
c5.metric("Précision fraude",f"{metrics.get('precision_fraud',0):.0%}")

st.divider()

# ── Dataset d'entraînement ─────────────────────────────────────────
st.markdown("### 🗄️ Dataset d'entraînement")
c1,c2,c3 = st.columns(3)
c1.metric("Dossiers total",  f"{metrics.get('n_rows',0):,}")
c2.metric("Fraudes (classe 1)", f"{metrics.get('n_fraud',0):,}")
c3.metric("Normaux (classe 0)", f"{metrics.get('n_normal',0):,}")

n_fraud  = metrics.get("n_fraud", 213)
n_normal = metrics.get("n_normal", 5567)
fig_ds = go.Figure(go.Pie(
    labels=["Normaux (Rejet)","Fraudes (Réel)"],
    values=[n_normal, n_fraud],
    hole=0.45,
    marker_colors=["#1D9E75","#D85A30"],
))
fig_ds.update_layout(title="Répartition des classes dans le dataset", height=300, margin=dict(t=40,b=0))
st.plotly_chart(fig_ds, use_container_width=True)

st.divider()

# ── Importance des variables ───────────────────────────────────────
st.markdown("### 🔍 Importance des variables (Random Forest)")
st.plotly_chart(bar_importance(feature_cols, importances.tolist()), use_container_width=True)

# Tableau détaillé
imp_df = pd.DataFrame({
    "Variable":   feature_cols,
    "Importance": [round(v*100,2) for v in importances],
}).sort_values("Importance", ascending=False).reset_index(drop=True)
imp_df["Importance (%)"] = imp_df["Importance"].apply(lambda x: f"{x:.2f}%")
with st.expander("Voir le tableau complet"):
    st.dataframe(imp_df[["Variable","Importance (%)"]], use_container_width=True, hide_index=True)

st.divider()

# ── Seuil de décision ─────────────────────────────────────────────
st.markdown("### ⚙️ Paramétrage du seuil de décision")

col_seuil, col_info = st.columns([1,2])
with col_seuil:
    new_threshold = st.slider(
        "Seuil de score fraude (actuellement : {:.0%})".format(threshold),
        min_value=0.1, max_value=0.9, value=float(threshold), step=0.05,
        format="%.2f",
    )
    if new_threshold != threshold:
        if st.button("Appliquer le nouveau seuil"):
            artifact["threshold"] = new_threshold
            st.success(f"Seuil mis à jour : {new_threshold:.0%}")

with col_info:
    st.info(
        f"""
**Seuil actuel : {threshold:.0%}**

- Score **≥ {threshold:.0%}** → Fraude probable (dossier envoyé à la cellule anti-fraude)
- Score **< {threshold:.0%}** → Normal (circuit expertise standard)

Un seuil plus bas détecte plus de fraudes (recall ↑) mais génère plus de faux positifs.
Un seuil plus haut réduit les faux positifs mais risque de manquer des fraudes réelles.
        """
    )

st.divider()

# ── Suivi en production ────────────────────────────────────────────
st.markdown("### 📡 Suivi en production (dossiers de la session)")

sins = st.session_state.sinistres.copy()
if len(sins) > 0:
    c1, c2 = st.columns(2)

    with c1:
        fig_scores = px.histogram(
            sins, x="score_fraude", nbins=10,
            color_discrete_sequence=["#1B4F72"],
            title="Distribution des scores de fraude (session)",
            labels={"score_fraude":"Score de fraude"},
        )
        fig_scores.add_vline(x=threshold, line_dash="dash", line_color="#D85A30",
                             annotation_text=f"Seuil {threshold:.0%}")
        fig_scores.update_layout(height=300, margin=dict(t=40,b=0))
        st.plotly_chart(fig_scores, use_container_width=True)

    with c2:
        decisions = sins.apply(
            lambda r: "Fraude probable" if r["score_fraude"] >= threshold else "Normal", axis=1
        ).value_counts()
        fig_dec = go.Figure(go.Bar(
            x=decisions.index, y=decisions.values,
            marker_color=["#D85A30" if d=="Fraude probable" else "#1D9E75" for d in decisions.index],
        ))
        fig_dec.update_layout(title="Décisions du modèle (session)", height=300,
                               margin=dict(t=40,b=0), showlegend=False)
        st.plotly_chart(fig_dec, use_container_width=True)

    pct_fraude = (sins["score_fraude"] >= threshold).mean()
    st.metric("Taux de dossiers signalés comme fraude probable", f"{pct_fraude:.0%}")
else:
    st.info("Aucun dossier scoré dans la session en cours.")

st.divider()

# ── Réentraînement ────────────────────────────────────────────────
st.markdown("### 🔄 Réentraînement du modèle")
st.info(
    "En production, les décisions des analystes (fraude confirmée / levée) "
    "alimenteraient un jeu de données annoté pour réentraîner périodiquement le modèle. "
    "Relancez `python train_model.py` avec les nouvelles données pour générer un modèle mis à jour."
)
confirmed = sins[(sins["statut"]=="Rejeté") | (sins["statut"]=="Indemnisé")]
st.metric("Dossiers avec décision finale (disponibles pour réentraînement)",
          len(confirmed))
