"""Page 3 — Gestion des sinistres."""

from pathlib import Path
import pandas as pd
import streamlit as st

from utils.auth import require_auth
from utils.data_loader import init_data, get_client_name, risk_badge

st.set_page_config(page_title="Sinistres — AtlantaSanad", page_icon="", layout="wide")
css = (Path(__file__).parent.parent / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
require_auth()
init_data()

st.title("Gestion des sinistres")

STATUTS = ["Ouvert","En expertise","Investigation fraude","Indemnisé","Rejeté"]

tab_liste, tab_detail = st.tabs(["Liste des dossiers", "Détail & traitement"])

# ──────────────────────────────────────────────────────────────────
with tab_liste:
    df = st.session_state.sinistres.copy()
    df["Client"] = df["client_id"].apply(get_client_name)
    df["Risque"] = df["niveau_risque"].apply(risk_badge)
    df = df.sort_values("score_fraude", ascending=False)

    c1, c2 = st.columns(2)
    with c1:
        sf = st.multiselect("Filtrer statut", STATUTS, default=STATUTS)
    with c2:
        rf = st.multiselect("Filtrer risque", ["faible","moyen","eleve"],
                             default=["faible","moyen","eleve"],
                             format_func=lambda x: {"faible":"Faible","moyen":"Moyen","eleve":"Élevé"}.get(x))

    df = df[df["statut"].isin(sf) & df["niveau_risque"].isin(rf)]

    st.dataframe(
        df[["id","Client","date_sinistre","garantie","montant_dommage","statut","score_fraude","Risque"]].rename(columns={
            "id":"N° dossier","date_sinistre":"Date sinistre","garantie":"Garantie",
            "montant_dommage":"Montant (DH)","statut":"Statut","score_fraude":"Score fraude"}),
        use_container_width=True, hide_index=True,
        column_config={"Score fraude": st.column_config.ProgressColumn(
            "Score fraude", min_value=0, max_value=1, format="%.2f")},
    )

    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total dossiers", len(st.session_state.sinistres))
    c2.metric("Montant total réclamé (DH)", f"{st.session_state.sinistres['montant_dommage'].sum():,.0f}")
    c3.metric("Risque élevé", int((st.session_state.sinistres["niveau_risque"]=="eleve").sum()))
    c4.metric("Indemnisés", int((st.session_state.sinistres["statut"]=="Indemnisé").sum()))

# ──────────────────────────────────────────────────────────────────
with tab_detail:
    sins_df  = st.session_state.sinistres
    did      = st.selectbox("Sélectionner un dossier", sins_df["id"])
    dossier  = sins_df[sins_df["id"]==did].iloc[0]
    idx      = sins_df[sins_df["id"]==did].index[0]

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 📌 Informations générales")
        st.write(f"**Client :** {get_client_name(dossier['client_id'])}")
        st.write(f"**Contrat :** {dossier['contrat_id']}")
        st.write(f"**Date déclaration :** {dossier['date_declaration']}")
        st.write(f"**Date sinistre :** {dossier['date_sinistre']}")
        st.write(f"**Ville :** {dossier['ville']}")
    with c2:
        st.markdown("#### 🚗 Détails du dommage")
        st.write(f"**Marque assuré :** {dossier['marque']}")
        st.write(f"**Marque adverse :** {dossier['marque2']}")
        st.write(f"**Compagnie adverse :** {dossier['compagnie']}")
        st.write(f"**Garantie :** {dossier['garantie']}")
        st.write(f"**Responsabilité :** {dossier['responsabilite']}")
        st.write(f"**Montant dommage :** {dossier['montant_dommage']:,.0f} DH")

    st.divider()
    score  = dossier["score_fraude"]
    niveau = dossier["niveau_risque"]
    icones = {"faible":"","moyen":"","eleve":""}
    st.markdown(f"### {icones.get(niveau,'')} Score de fraude : **{score:.0%}** — Risque {risk_badge(niveau)}")
    st.progress(min(max(float(score), 0.0), 1.0))

    if niveau == "eleve":
        st.error("️ Dossier à risque élevé — routé vers la cellule anti-fraude.")
    elif niveau == "moyen":
        st.warning("️ Dossier à risque modéré — vérification recommandée.")

    st.divider()
    st.markdown("#### 🔄 Mise à jour du statut")
    c1, c2 = st.columns([2,1])
    with c1:
        nouveau_statut = st.selectbox("Statut", STATUTS,
                                       index=STATUTS.index(dossier["statut"]) if dossier["statut"] in STATUTS else 0)
    with c2:
        st.write("")
        st.write("")
        if st.button("Enregistrer le statut"):
            st.session_state.sinistres.loc[idx,"statut"] = nouveau_statut
            st.success(f"Statut mis à jour : {nouveau_statut}")

    st.markdown("#### 📝 Notes du gestionnaire")
    note = st.text_area("Commentaire interne", value=str(dossier.get("commentaire","")))
    if st.button("Sauvegarder le commentaire"):
        st.session_state.sinistres.loc[idx,"commentaire"] = note
        st.success("Commentaire enregistré.")

    st.divider()
    st.download_button(
        "Télécharger le courrier de décision",
        data=(f"AtlantaSanad Assurance — Décision\n\nDossier : {did}\n"
              f"Client : {get_client_name(dossier['client_id'])}\n"
              f"Montant : {dossier['montant_dommage']:,.0f} DH\n"
              f"Statut : {nouveau_statut}\n"
              f"Score fraude : {score:.0%} — Risque {risk_badge(niveau)}\n"),
        file_name=f"decision_{did}.txt", mime="text/plain",
    )
