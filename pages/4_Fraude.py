"""Page 4 — Tableau de bord Anti-Fraude."""

from pathlib import Path
import pandas as pd
import streamlit as st

from utils.auth import require_auth
from utils.data_loader import init_data, get_client_name, risk_badge
from utils.model_loader import model_ready, load_artifact
from utils.visualization import gauge_score, bar_importance, pie_risque, scatter_montant_score

st.set_page_config(page_title="Anti-fraude — AtlantaSanad", page_icon="️", layout="wide")
css = (Path(__file__).parent.parent / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
require_auth()
init_data()

st.title("️ Tableau de bord Anti-Fraude")

if not model_ready():
    st.warning("️ Modèle non chargé. Placez `model_rf_fraud.pkl` dans le dossier `models/`.")

df = st.session_state.sinistres.copy()
df["Client"] = df["client_id"].apply(get_client_name)
df["Risque"] = df["niveau_risque"].apply(risk_badge)

# ── KPIs ──────────────────────────────────────────────────────────
c1,c2,c3,c4 = st.columns(4)
c1.metric("Dossiers analysés",    len(df))
c2.metric("Risque élevé",     int((df["niveau_risque"]=="eleve").sum()))
c3.metric("Risque moyen",     int((df["niveau_risque"]=="moyen").sum()))
c4.metric("Montant à risque élevé (DH)",
          f"{df[df['niveau_risque']=='eleve']['montant_dommage'].sum():,.0f}")

st.divider()

# ── Graphiques ────────────────────────────────────────────────────
col_g1, col_g2 = st.columns(2)
with col_g1:
    st.plotly_chart(pie_risque(df), use_container_width=True)
with col_g2:
    st.plotly_chart(scatter_montant_score(df), use_container_width=True)

st.divider()

# ── Liste triée par score ─────────────────────────────────────────
st.subheader("Dossiers triés par score de fraude décroissant")

df_sorted = df.sort_values("score_fraude", ascending=False)
st.dataframe(
    df_sorted[["id","Client","marque","garantie","montant_dommage","score_fraude","Risque","statut"]].rename(columns={
        "id":"N° dossier","marque":"Marque","garantie":"Garantie",
        "montant_dommage":"Montant (DH)","score_fraude":"Score fraude","statut":"Statut"}),
    use_container_width=True, hide_index=True,
    column_config={"Score fraude": st.column_config.ProgressColumn(
        "Score fraude", min_value=0, max_value=1, format="%.2f")},
)

st.divider()

# ── Investigation d'un dossier ────────────────────────────────────
st.subheader("Investigation d'un dossier")

did     = st.selectbox("Choisir un dossier", df_sorted["id"])
dossier = df[df["id"]==did].iloc[0]
idx     = st.session_state.sinistres[st.session_state.sinistres["id"]==did].index[0]

col1, col2 = st.columns([1,1])

with col1:
    score  = float(dossier["score_fraude"])
    st.plotly_chart(gauge_score(score), use_container_width=True)

    st.markdown("#### Récapitulatif")
    st.write(f"- **Client :** {dossier['Client']}")
    st.write(f"- **Montant dommage :** {dossier['montant_dommage']:,.0f} DH")
    st.write(f"- **Marque assuré / adverse :** {dossier['marque']} / {dossier['marque2']}")
    st.write(f"- **Garantie :** {dossier['garantie']} — **Responsabilité :** {dossier['responsabilite']}")

    artifact = load_artifact()
    if artifact:
        st.plotly_chart(
            bar_importance(artifact["feature_cols"],
                           artifact["model"].feature_importances_),
            use_container_width=True,
        )

with col2:
    st.markdown("#### ✍️ Décision de l'analyste")
    decision = st.radio("Conclusion", [
        "En attente d'investigation",
        "Non fraude — dossier levé",
        "Fraude confirmée — rejet",
        "Demander expertise complémentaire",
    ])
    commentaire = st.text_area("Justification / commentaire de l'analyste")

    if st.button("Enregistrer la décision", use_container_width=True):
        if "Fraude confirmée" in decision:
            st.session_state.sinistres.loc[idx,"statut"] = "Rejeté"
            st.error(f"Dossier {did} — fraude confirmée, rejeté.")
        elif "Non fraude" in decision:
            st.session_state.sinistres.loc[idx,"statut"] = "En expertise"
            st.success(f"Dossier {did} levé → circuit expertise standard.")
        elif "expertise complémentaire" in decision:
            st.session_state.sinistres.loc[idx,"statut"] = "En expertise"
            st.info(f"Expertise complémentaire demandée pour {did}.")
        else:
            st.info("Décision enregistrée comme en attente.")

        if commentaire:
            st.session_state.sinistres.loc[idx,"commentaire"] = commentaire

    st.markdown("---")
    st.markdown("#### 📊 Dossiers similaires (même marque + garantie)")
    similaires = df[
        (df["marque"]==dossier["marque"]) &
        (df["garantie"]==dossier["garantie"]) &
        (df["id"]!=dossier["id"])
    ]
    if similaires.empty:
        st.info("Aucun dossier similaire dans la base de démo.")
    else:
        st.dataframe(similaires[["id","Client","montant_dommage","score_fraude","Risque","statut"]],
                     use_container_width=True, hide_index=True)
