"""Page 1 — Gestion des clients (CRM)."""

from pathlib import Path
import pandas as pd
import streamlit as st

from utils.auth import require_auth, get_role
from utils.data_loader import init_data, get_client_name, risk_badge

st.set_page_config(page_title="Clients — AtlantaSanad", page_icon="", layout="wide")
css = (Path(__file__).parent.parent / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
require_auth()
init_data()

st.title("Gestion des clients (CRM)")

tab_liste, tab_fiche, tab_ajout = st.tabs(["Liste des clients", "Fiche 360°", "Nouveau client"])

# ──────────────────────────────────────────────────────────────────
with tab_liste:
    df = st.session_state.clients.copy()

    col1, col2 = st.columns([2, 1])
    with col1:
        q = st.text_input("Rechercher (nom, CIN, ville, email…)")
    with col2:
        seg = st.multiselect("Segment", df["segment"].unique().tolist(),
                             default=df["segment"].unique().tolist())

    if q:
        mask = df.apply(lambda r: q.lower() in " ".join(str(v).lower() for v in r), axis=1)
        df = df[mask]
    df = df[df["segment"].isin(seg)]

    st.dataframe(
        df.rename(columns={"id":"ID","nom":"Nom","cin":"CIN","ville":"Ville",
                            "telephone":"Téléphone","email":"Email",
                            "segment":"Segment","date_creation":"Date création"}),
        use_container_width=True, hide_index=True,
    )
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Total clients", len(st.session_state.clients))
    col_b.metric("Particuliers", int((st.session_state.clients["segment"] == "Particulier").sum()))
    col_c.metric("Entreprises", int((st.session_state.clients["segment"] != "Particulier").sum()))

# ──────────────────────────────────────────────────────────────────
with tab_fiche:
    clients_df = st.session_state.clients
    cid = st.selectbox("Sélectionner un client", clients_df["id"],
                       format_func=lambda x: f"{x} — {clients_df[clients_df['id']==x].iloc[0]['nom']}")
    client = clients_df[clients_df["id"] == cid].iloc[0]

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 🪪 Identité")
        st.write(f"**Nom / Raison sociale :** {client['nom']}")
        st.write(f"**CIN / RC :** {client['cin']}")
        st.write(f"**Segment :** {client['segment']}")
        st.write(f"**Client depuis :** {client['date_creation']}")
    with col2:
        st.markdown("#### 📍 Coordonnées")
        st.write(f"**Ville :** {client['ville']}")
        st.write(f"**Téléphone :** {client['telephone']}")
        st.write(f"**Email :** {client['email']}")

    st.divider()

    # Contrats du client
    st.markdown("#### 📋 Contrats")
    contrats_c = st.session_state.contrats[st.session_state.contrats["client_id"] == cid]
    if contrats_c.empty:
        st.info("Aucun contrat pour ce client.")
    else:
        st.dataframe(contrats_c[["id","marque","modele","immatriculation",
                                  "garanties","prime_annuelle","statut"]],
                     use_container_width=True, hide_index=True)

    # Sinistres du client
    st.markdown("#### 🧾 Historique sinistres")
    sins_c = st.session_state.sinistres[st.session_state.sinistres["client_id"] == cid].copy()
    if sins_c.empty:
        st.info("Aucun sinistre pour ce client.")
    else:
        sins_c["risque"] = sins_c["niveau_risque"].apply(risk_badge)
        st.dataframe(sins_c[["id","date_sinistre","garantie","montant_dommage","statut","risque"]],
                     use_container_width=True, hide_index=True)
        n_eleve = int((sins_c["niveau_risque"] == "eleve").sum())
        if n_eleve:
            st.warning(f"️ {n_eleve} sinistre(s) à risque de fraude élevé pour ce client.")

# ──────────────────────────────────────────────────────────────────
with tab_ajout:
    if get_role() not in ["Administrateur", "Agent commercial"]:
        st.warning("Vous n'avez pas la permission de créer un client.")
        st.stop()

    st.markdown("#### Créer un nouveau client")
    with st.form("form_client"):
        col1, col2 = st.columns(2)
        with col1:
            nom       = st.text_input("Nom complet / Raison sociale *")
            cin       = st.text_input("CIN / RC *")
            ville     = st.text_input("Ville")
        with col2:
            telephone = st.text_input("Téléphone")
            email     = st.text_input("Email")
            segment   = st.selectbox("Segment", ["Particulier","Professionnel","Flotte entreprise"])

        ok = st.form_submit_button("Créer le client", use_container_width=True)
        if ok:
            if not nom or not cin:
                st.error("Le nom et le CIN/RC sont obligatoires.")
            else:
                n   = len(st.session_state.clients) + 1
                nid = f"CLI-{n:04d}"
                st.session_state.clients = pd.concat([
                    st.session_state.clients,
                    pd.DataFrame([{"id": nid, "nom": nom, "cin": cin, "ville": ville,
                                   "telephone": telephone, "email": email, "segment": segment,
                                   "date_creation": str(pd.Timestamp.today().date())}])
                ], ignore_index=True)
                st.success(f"Client **{nid}** créé avec succès.")
