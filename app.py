"""
app.py — Point d'entrée de la plateforme AtlantaSanad Assurance.

Lancement :
    streamlit run app.py
"""

from pathlib import Path

import streamlit as st

from utils.auth import is_authenticated, show_login_form, logout, get_role, get_nom
from utils.data_loader import init_data
from utils.model_loader import model_ready, load_artifact

# ------------------------------------------------------------------
# Config globale
# ------------------------------------------------------------------
st.set_page_config(
    page_title="AtlantaSanad Assurance",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# CSS global
css_path = Path(__file__).parent / "assets" / "style.css"
if css_path.exists():
    st.markdown(f"<style>{css_path.read_text()}</style>", unsafe_allow_html=True)

# ------------------------------------------------------------------
# Auth : si non connecté, afficher uniquement le login
# ------------------------------------------------------------------
if not is_authenticated():
    show_login_form()
    st.stop()

# Données de démo
init_data()

# ------------------------------------------------------------------
# Sidebar : logo + infos utilisateur + navigation
# ------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div style='text-align:center; padding:1rem 0 0.5rem 0;'>
            <span style='font-size:2.5rem;'></span><br/>
            <strong style='font-size:1.1rem;'>AtlantaSanad</strong><br/>
            <small>Assurance Automobile</small>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown(f"**{get_nom()}**")
    st.markdown(f"*{get_role()}*")
    st.divider()
    if st.button("Déconnexion", use_container_width=True):
        logout()
        st.rerun()

# ------------------------------------------------------------------
# Page d'accueil (Home)
# ------------------------------------------------------------------
st.title("AtlantaSanad Assurance — Plateforme de gestion")

# Bannière entreprise
st.markdown(
    """
    <div style="
        background: linear-gradient(135deg, #1B4F72 0%, #2980B9 100%);
        border-radius: 14px;
        padding: 2.2rem 2.5rem;
        color: white;
        margin-bottom: 1.5rem;
    ">
        <h2 style="color:white; margin:0 0 0.5rem 0;">
            Bienvenue sur la plateforme de gestion intégrée
        </h2>
        
    </div>
    """,
    unsafe_allow_html=True,
)

# Statut du modèle
if model_ready():
    artifact = load_artifact()
    m = artifact.get("metrics", {})
    st.success(
        f"Modèle de détection de fraude opérationnel — "
        f"ROC AUC : **{m.get('roc_auc', 0):.3f}** | "
        f"Recall fraude : **{m.get('recall_fraud', 0):.0%}** | "
        f"Entraîné sur **{m.get('n_rows', 0):,}** dossiers"
    )
else:
    st.warning(
        "️ Modèle non trouvé. Placez votre fichier **model_rf_fraud.pkl** dans le dossier `models/` "
        "pour activer le scoring de fraude automatique."
    )

st.divider()

# KPIs généraux
col1, col2, col3, col4 = st.columns(4)
contrats = st.session_state.contrats
sinistres = st.session_state.sinistres
clients   = st.session_state.clients

col1.metric("Clients", len(clients))
col2.metric("Contrats actifs", int((contrats["statut"] == "Actif").sum()))
col3.metric("Sinistres ouverts", int((~sinistres["statut"].isin(["Indemnisé","Rejeté"])).sum()))
col4.metric("Dossiers à risque élevé", int((sinistres["niveau_risque"] == "eleve").sum()))

st.divider()

# Présentation des modules
st.markdown("### Modules de la plateforme")

r1c1, r1c2, r1c3 = st.columns(3)
r2c1, r2c2, r2c3 = st.columns(3)

def _card(col, icon, title, desc, link_label, link):
    with col:
        st.markdown(
            f"""
            <div class="info-card">
                <div style="font-size:2rem;">{icon}</div>
                <h4 style="margin:0.4rem 0 0.3rem 0; color:#1B4F72;">{title}</h4>
                <p style="margin:0; color:#555; font-size:0.92rem;">{desc}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.page_link(link, label=link_label)

_card(r1c1, "", "Clients (CRM)",
      "Fiche 360°, historique contrats & sinistres, segmentation.",
      "→ Gérer les clients", "pages/1_Clients.py")

_card(r1c2, "", "Contrats",
      "Souscription, avenants, renouvellement, génération d'attestations.",
      "→ Gérer les contrats", "pages/2_Contrats.py")

_card(r1c3, "", "Sinistres",
      "Déclaration, workflow expertise, décision d'indemnisation.",
      "→ Gérer les sinistres", "pages/3_Sinistres.py")

_card(r2c1, "️", "Détection de fraude",
      "Dashboard anti-fraude, dossiers scorés par l'IA, investigation.",
      "→ Tableau de bord fraude", "pages/4_Fraude.py")

_card(r2c2, "", "Nouveau sinistre",
      "Formulaire de déclaration avec scoring IA automatique en temps réel.",
      "→ Déclarer un sinistre", "pages/5_Nouveau_Sinistre.py")

_card(r2c3, "", "Pilotage du modèle",
      "Métriques du modèle en production, importance des variables, réentraînement.",
      "→ Piloter le modèle ML", "pages/6_Pilotage_Modele.py")

st.divider()
st.markdown(
    "<small style='color:#888;'>AtlantaSanad Assurance · Plateforme PFE · 2025-2026</small>",
    unsafe_allow_html=True,
)
