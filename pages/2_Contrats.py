"""Page 2 — Gestion des contrats."""

import datetime as dt
from pathlib import Path
import pandas as pd
import streamlit as st

from utils.auth import require_auth
from utils.data_loader import init_data, get_client_name

st.set_page_config(page_title="Contrats — AtlantaSanad", page_icon="", layout="wide")
css = (Path(__file__).parent.parent / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
require_auth()
init_data()

st.title("Gestion des contrats")

GARANTIES = ["RC", "DTA", "Vol", "Incendie", "Bris de glace", "Assistance"]
MARQUES   = ["DACIA","RENAULT","PEUGEOT","TOYOTA","VOLKSWAGEN","BMW","MERCEDES",
             "AUDI","HYUNDAI","KIA","FORD","OPEL","CITROEN","FIAT","NISSAN","HONDA"]

tab_liste, tab_nouveau, tab_detail = st.tabs(["Portefeuille", "Nouveau contrat", "Détail & gestion"])

# ──────────────────────────────────────────────────────────────────
with tab_liste:
    df = st.session_state.contrats.copy()
    df["Client"] = df["client_id"].apply(get_client_name)

    c1, c2 = st.columns(2)
    with c1:
        statuts = st.multiselect("Statut", df["statut"].unique().tolist(),
                                  default=df["statut"].unique().tolist())
    with c2:
        q = st.text_input("Rechercher (marque, immat, client…)")

    df = df[df["statut"].isin(statuts)]
    if q:
        mask = df.apply(lambda r: q.lower() in " ".join(str(v).lower() for v in r), axis=1)
        df = df[mask]

    st.dataframe(
        df[["id","Client","marque","modele","immatriculation","garanties","prime_annuelle","date_effet","date_echeance","statut"]].rename(columns={
            "id":"N° Police","marque":"Marque","modele":"Modèle","immatriculation":"Immatriculation",
            "garanties":"Garanties","prime_annuelle":"Prime (DH)","date_effet":"Effet","date_echeance":"Échéance","statut":"Statut"}),
        use_container_width=True, hide_index=True,
    )

    c1,c2,c3 = st.columns(3)
    c1.metric("Contrats actifs", int((st.session_state.contrats["statut"]=="Actif").sum()))
    c2.metric("Expirés / Résiliés",  int((st.session_state.contrats["statut"]!="Actif").sum()))
    c3.metric("Primes totales (DH)", f"{st.session_state.contrats['prime_annuelle'].sum():,.0f}")

# ──────────────────────────────────────────────────────────────────
with tab_nouveau:
    st.markdown("#### Créer un nouveau contrat")
    clients_df = st.session_state.clients

    with st.form("form_contrat"):
        cid = st.selectbox("Client *", clients_df["id"],
                           format_func=lambda x: f"{x} — {clients_df[clients_df['id']==x].iloc[0]['nom']}")

        c1, c2 = st.columns(2)
        with c1:
            marque  = st.selectbox("Marque du véhicule *", MARQUES)
            modele  = st.text_input("Modèle")
            immat   = st.text_input("Immatriculation *")
            annee   = st.number_input("Année", 1990, 2026, 2020)
        with c2:
            valeur  = st.number_input("Valeur du véhicule (DH) *", 0, 5_000_000, 100_000, step=5000)
            usage   = st.selectbox("Usage", ["Personnel","Professionnel","Transport marchandises"])
            garanties = st.multiselect("Garanties *", GARANTIES, default=["RC"])
            duree   = st.selectbox("Durée", ["6 mois","12 mois"], index=1)

        date_effet = st.date_input("Date d'effet *", value=dt.date.today())

        # Prime estimée
        prime = 1800.0
        extras = {"DTA":0.015,"Vol":0.005,"Incendie":0.004,"Bris de glace":300,"Assistance":250}
        for g in garanties:
            if g in extras:
                t = extras[g]
                prime += t * valeur if t < 1 else t
        if duree == "6 mois":
            prime *= 0.55

        st.info(f"Prime estimée : **{prime:,.0f} DH** / {duree}")

        submitted = st.form_submit_button("Créer le contrat", use_container_width=True)
        if submitted:
            if not immat or not garanties:
                st.error("Immatriculation et au moins une garantie sont obligatoires.")
            else:
                n   = len(st.session_state.contrats) + 1
                nid = f"POL-2026-{n:04d}"
                ech = date_effet.replace(year=date_effet.year+1) if duree=="12 mois" else date_effet+dt.timedelta(days=183)
                st.session_state.contrats = pd.concat([
                    st.session_state.contrats,
                    pd.DataFrame([{"id":nid,"client_id":cid,"marque":marque,"modele":modele,
                                   "immatriculation":immat,"garanties":", ".join(garanties),
                                   "prime_annuelle":round(prime,2),"date_effet":str(date_effet),
                                   "date_echeance":str(ech),"statut":"Actif"}])
                ], ignore_index=True)
                st.success(f"Contrat **{nid}** créé pour {get_client_name(cid)}.")

# ──────────────────────────────────────────────────────────────────
with tab_detail:
    contrats_df = st.session_state.contrats
    cid2 = st.selectbox("Sélectionner un contrat", contrats_df["id"])
    c    = contrats_df[contrats_df["id"]==cid2].iloc[0]
    idx  = contrats_df[contrats_df["id"]==cid2].index[0]

    c1, c2 = st.columns(2)
    with c1:
        st.write(f"**Client :** {get_client_name(c['client_id'])}")
        st.write(f"**Véhicule :** {c['marque']} {c['modele']} ({c['immatriculation']})")
        st.write(f"**Garanties :** {c['garanties']}")
    with c2:
        st.write(f"**Prime annuelle :** {c['prime_annuelle']:,.0f} DH")
        st.write(f"**Date d'effet :** {c['date_effet']}")
        st.write(f"**Date d'échéance :** {c['date_echeance']}")
        st.write(f"**Statut :** {c['statut']}")

    st.divider()
    ca, cb, cc = st.columns(3)
    with ca:
        if st.button("Renouveler (12 mois)"):
            old = dt.date.fromisoformat(c["date_echeance"])
            st.session_state.contrats.loc[idx,"date_effet"]    = str(old)
            st.session_state.contrats.loc[idx,"date_echeance"] = str(old.replace(year=old.year+1))
            st.session_state.contrats.loc[idx,"statut"]        = "Actif"
            st.success(f"Contrat {cid2} renouvelé.")
    with cb:
        if st.button("Résilier"):
            st.session_state.contrats.loc[idx,"statut"] = "Résilié"
            st.warning(f"Contrat {cid2} résilié.")
    with cc:
        st.download_button(
            "Attestation",
            data=f"ATTESTATION D'ASSURANCE\n\nN° Police : {cid2}\nClient : {get_client_name(c['client_id'])}\nVéhicule : {c['marque']} {c['modele']} — {c['immatriculation']}\nGaranties : {c['garanties']}\nValable du {c['date_effet']} au {c['date_echeance']}\nStatut : {c['statut']}\n",
            file_name=f"attestation_{cid2}.txt",
            mime="text/plain",
        )
