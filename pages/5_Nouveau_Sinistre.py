"""Page 5 — Déclarer un sinistre + scoring fraude en temps réel."""

import datetime as dt
from pathlib import Path
import pandas as pd
import streamlit as st

from utils.auth import require_auth
from utils.data_loader import init_data, get_client_name
from utils.model_loader import model_ready, score_dossier, load_artifact
from utils.visualization import gauge_score

st.set_page_config(page_title="Nouveau sinistre — AtlantaSanad", page_icon="", layout="wide")
css = (Path(__file__).parent.parent / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
require_auth()
init_data()

st.title("Déclaration d'un nouveau sinistre")
st.caption("Le scoring de fraude est calculé automatiquement par le modèle IA dès la soumission.")

if not model_ready():
    st.warning("Le modèle de détection de fraude n'est pas disponible. "
               "Placez model_rf_fraud.pkl dans models/. "
               "Le sinistre sera quand même enregistré sans score.")

artifact = load_artifact()
if artifact:
    cat_opts   = artifact.get("categorical_options", {})
    VILLES     = sorted(cat_opts.get("Ville", []))
    MARQUES    = sorted(cat_opts.get("Marque", []))
    MARQUES2   = sorted(cat_opts.get("Marque2", []))
    COMPAGNIES = sorted(cat_opts.get("Compagnie", []))
    GARANTIES  = sorted(cat_opts.get("Garantie", []))
    RESPS      = sorted(cat_opts.get("Responsabilité", []))
else:
    VILLES     = ["CASABLANCA","RABAT","FES","MARRAKECH","TANGER","AGADIR","OUJDA","MEKNES","KENITRA","SAFI"]
    MARQUES    = ["DACIA","RENAULT","PEUGEOT","TOYOTA","BMW","MERCEDES","AUDI","VOLKSWAGEN","HYUNDAI"]
    MARQUES2   = MARQUES
    COMPAGNIES = ["AXA","SAHAM","ALLIANZ","RMA","WAFA ASSURANCES","ATLANTA","SANAD","CNIA"]
    GARANTIES  = ["RC","DTA","TC","TI","VOL","BG","AT","ACC","INC","DC"]
    RESPS      = ["0%","50%","100%"]

clients_df  = st.session_state.clients
contrats_df = st.session_state.contrats

# ── Sélection Client / Contrat HORS FORMULAIRE ─────────────────────
# Important : à l'intérieur d'un st.form, Streamlit ne relance le script
# qu'au clic sur le bouton submit. Si le selectbox Contrat était dans le
# form, il ne se mettait donc pas à jour immédiatement quand on changeait
# de client. En le sortant du form, le changement de client déclenche un
# rerun instantané et la liste des contrats se filtre correctement.
st.markdown("### 1. Identification du client et du contrat")
c1, c2 = st.columns(2)
with c1:
    client_id = st.selectbox(
        "Client *",
        clients_df["id"],
        format_func=lambda x: f"{x} — {clients_df[clients_df['id']==x].iloc[0]['nom']}",
        key="sinistre_client_id",
    )
with c2:
    # Filtre les contrats du client selectionne EN TEMPS REEL depuis session_state
    contrats_client = st.session_state.contrats[
        st.session_state.contrats["client_id"] == client_id
    ]
    if contrats_client.empty:
        st.warning("Ce client n'a pas de contrat.")
        contrat_id = ""
    else:
        contrat_id = st.selectbox(
            "Contrat *",
            contrats_client["id"].tolist(),
            format_func=lambda x: (
                f"{x} — "
                f"{contrats_client[contrats_client['id']==x].iloc[0]['marque']} "
                f"({contrats_client[contrats_client['id']==x].iloc[0]['immatriculation']})"
            ),
            key="sinistre_contrat_id",
        )

with st.form("form_sinistre", clear_on_submit=False):
    st.markdown("### 2. Circonstances du sinistre")
    c1, c2, c3 = st.columns(3)
    with c1:
        date_sinistre    = st.date_input("Date du sinistre *",    value=dt.date.today())
        ville            = st.selectbox("Ville du sinistre *",    VILLES)
    with c2:
        date_declaration = st.date_input("Date de déclaration *", value=dt.date.today())
        garantie         = st.selectbox("Garantie concernée *",   GARANTIES)
    with c3:
        responsabilite   = st.selectbox("Responsabilité *",       RESPS)
        periode          = st.selectbox("Période de garantie (mois) *", [3, 6, 9, 12], index=1)

    st.markdown("### 3. Véhicules impliqués")
    c1, c2, c3 = st.columns(3)
    with c1:
        marque    = st.selectbox("Marque véhicule assuré *",  MARQUES)
    with c2:
        marque2   = st.selectbox("Marque véhicule adverse",   MARQUES2)
        compagnie = st.selectbox("Compagnie adverse *",       COMPAGNIES)
    with c3:
        montant = st.number_input(
            "Montant du dommage (DH) *",
            min_value=0.0, step=500.0, value=10000.0,
        )

    st.markdown("### 4. Description")
    description = st.text_area(
        "Description des circonstances",
        placeholder="Décrivez brièvement les circonstances de l'accident...",
    )

    submitted = st.form_submit_button("Enregistrer et scorer", use_container_width=True)

# ── Traitement après soumission ───────────────────────────────────
if submitted:
    if montant <= 0:
        st.error("Le montant du dommage doit être supérieur à 0.")
    else:
        score_result = None
        if model_ready():
            try:
                payload = {
                    "ville": ville, "marque": marque, "marque2": marque2,
                    "compagnie": compagnie, "garantie": garantie,
                    "responsabilite": responsabilite, "montant_dommage": montant,
                    "periode": periode, "date_sinistre": date_sinistre,
                }
                score_result = score_dossier(payload)
            except Exception as e:
                st.error(f"Erreur de scoring : {e}")

        score_val = score_result["score"]         if score_result else 0.0
        niveau    = score_result["niveau_risque"] if score_result else "faible"
        decision  = score_result["decision"]      if score_result else "N/A"

        statut_auto = "Investigation fraude" if niveau == "eleve" else "Ouvert"

        n   = st.session_state.get("next_sin_id", len(st.session_state.sinistres) + 1001)
        nid = f"SIN-2026-{n}"
        st.session_state["next_sin_id"] = n + 1

        st.session_state.sinistres = pd.concat([
            st.session_state.sinistres,
            pd.DataFrame([{
                "id": nid, "client_id": client_id, "contrat_id": contrat_id,
                "date_declaration": str(date_declaration), "date_sinistre": str(date_sinistre),
                "ville": ville, "marque": marque, "marque2": marque2,
                "compagnie": compagnie, "garantie": garantie, "responsabilite": responsabilite,
                "montant_dommage": montant, "periode": periode,
                "statut": statut_auto, "score_fraude": score_val, "niveau_risque": niveau,
                "commentaire": description,
            }])
        ], ignore_index=True)

        st.divider()
        st.markdown(f"## Dossier **{nid}** enregistré")

        res_c1, res_c2 = st.columns([1, 1])
        with res_c1:
            st.markdown("#### Récapitulatif")
            st.write(f"- **Client :** {get_client_name(client_id)}")
            st.write(f"- **Contrat :** {contrat_id}")
            st.write(f"- **Véhicule assuré :** {marque} / adverse : {marque2}")
            st.write(f"- **Montant dommage :** {montant:,.0f} DH")
            st.write(f"- **Garantie :** {garantie} — **Responsabilité :** {responsabilite}")
            st.write(f"- **Ville :** {ville} — **Date sinistre :** {date_sinistre}")
            st.write(f"- **Statut initial :** {statut_auto}")

            if score_result:
                labels = {"faible": "Faible", "moyen": "Moyen", "eleve": "Elevé"}
                st.markdown(f"#### Score fraude : **{score_val:.1%}** — Risque {labels.get(niveau)}")
                st.markdown(f"**Décision modèle :** {decision}")
                if niveau == "eleve":
                    st.error("Dossier automatiquement envoyé à la cellule anti-fraude.")
                elif niveau == "moyen":
                    st.warning("Dossier à surveiller — vérification recommandée.")
                else:
                    st.success("Dossier dans le circuit d'expertise standard.")
            else:
                st.info("Scoring non disponible (modèle absent).")

        with res_c2:
            if score_result:
                st.plotly_chart(gauge_score(score_val), use_container_width=True)