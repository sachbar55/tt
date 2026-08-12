"""Page 7 — Administration (réservée à l'Administrateur)."""

from pathlib import Path
import pandas as pd
import streamlit as st

from utils.auth import require_auth, get_role
from utils.data_loader import init_data, risk_badge

st.set_page_config(page_title="Administration — AtlantaSanad", page_icon="️", layout="wide")
css = (Path(__file__).parent.parent / "assets" / "style.css").read_text()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
require_auth()
init_data()

if get_role() != "Administrateur":
    st.error("Accès réservé à l'Administrateur système.")
    st.stop()

st.title("️ Administration système")

tab_users, tab_kpi, tab_audit, tab_param = st.tabs([
    "Utilisateurs & rôles",
    "Reporting & KPIs",
    "Journal d'audit",
    "Paramètres",
])

# ──────────────────────────────────────────────────────────────────
with tab_users:
    st.markdown("### Comptes utilisateurs")
    users = pd.DataFrame([
        {"Identifiant":"admin",        "Nom":"Admin Système",     "Rôle":"Administrateur",        "Statut":"Actif"},
        {"Identifiant":"gestionnaire", "Nom":"Ahmed Alami",       "Rôle":"Gestionnaire sinistres","Statut":"Actif"},
        {"Identifiant":"analyste",     "Nom":"Samira Benkirane",  "Rôle":"Analyste anti-fraude",  "Statut":"Actif"},
        {"Identifiant":"agent",        "Nom":"Youssef Tazi",      "Rôle":"Agent commercial",      "Statut":"Actif"},
    ])
    st.dataframe(users, use_container_width=True, hide_index=True)

    st.markdown("### Permissions par rôle")
    perms = pd.DataFrame([
        {"Module":"Clients (CRM)",         "Administrateur":"","Gestionnaire":"","Analyste":"","Agent":""},
        {"Module":"Contrats",               "Administrateur":"","Gestionnaire":"","Analyste":"","Agent":""},
        {"Module":"Sinistres",              "Administrateur":"","Gestionnaire":"","Analyste":"","Agent":""},
        {"Module":"Dashboard anti-fraude",  "Administrateur":"","Gestionnaire":"","Analyste":"","Agent":""},
        {"Module":"Déclarer un sinistre",   "Administrateur":"","Gestionnaire":"","Analyste":"","Agent":""},
        {"Module":"Pilotage modèle ML",     "Administrateur":"","Gestionnaire":"","Analyste":"","Agent":""},
        {"Module":"Administration",         "Administrateur":"","Gestionnaire":"","Analyste":"","Agent":""},
    ])
    st.dataframe(perms, use_container_width=True, hide_index=True)

    st.caption("Pour modifier les mots de passe, éditez le fichier `.streamlit/secrets.toml`.")

# ──────────────────────────────────────────────────────────────────
with tab_kpi:
    st.markdown("### 📊 Tableaux de bord de direction")

    contrats = st.session_state.contrats
    sinistres = st.session_state.sinistres
    clients   = st.session_state.clients

    st.markdown("#### 💼 Direction commerciale")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Clients total",        len(clients))
    c2.metric("Contrats actifs",      int((contrats["statut"]=="Actif").sum()))
    c3.metric("Contrats résiliés",    int((contrats["statut"]=="Résilié").sum()))
    c4.metric("Primes émises (DH)",   f"{contrats['prime_annuelle'].sum():,.0f}")

    st.markdown("#### 🧾 Direction sinistres")
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Sinistres déclarés",   len(sinistres))
    c2.metric("En cours",             int((~sinistres["statut"].isin(["Indemnisé","Rejeté"])).sum()))
    c3.metric("Indemnisés",           int((sinistres["statut"]=="Indemnisé").sum()))
    c4.metric("Montant indemnisé (DH)",
              f"{sinistres[sinistres['statut']=='Indemnisé']['montant_dommage'].sum():,.0f}")

    loss_ratio = (sinistres["montant_dommage"].sum() / contrats["prime_annuelle"].sum() * 100) if contrats["prime_annuelle"].sum() > 0 else 0
    st.metric("Loss Ratio (Sinistres réclamés / Primes émises)", f"{loss_ratio:.1f}%")

    st.markdown("#### 🛡️ Cellule anti-fraude")
    c1,c2,c3 = st.columns(3)
    c1.metric("Dossiers risque élevé",  int((sinistres["niveau_risque"]=="eleve").sum()))
    c2.metric("Fraudes confirmées (Rejetés)", int((sinistres["statut"]=="Rejeté").sum()))
    montant_evite = sinistres[sinistres["statut"]=="Rejeté"]["montant_dommage"].sum()
    c3.metric("Montant fraudes évité (DH)", f"{montant_evite:,.0f}")

# ──────────────────────────────────────────────────────────────────
with tab_audit:
    st.markdown("### 📋 Journal d'audit (exemple)")
    audit = pd.DataFrame([
        {"Date/Heure":"2026-06-16 09:12","Utilisateur":"gestionnaire","Action":"Ouverture dossier SIN-2026-1004","Module":"Sinistres"},
        {"Date/Heure":"2026-06-16 09:45","Utilisateur":"analyste",    "Action":"Investigation fraude SIN-2026-1002 → Fraude confirmée","Module":"Anti-fraude"},
        {"Date/Heure":"2026-06-16 10:02","Utilisateur":"agent",       "Action":"Création contrat POL-2026-0007","Module":"Contrats"},
        {"Date/Heure":"2026-06-16 10:30","Utilisateur":"gestionnaire","Action":"Statut SIN-2026-1003 → Indemnisé","Module":"Sinistres"},
        {"Date/Heure":"2026-06-16 11:00","Utilisateur":"admin",       "Action":"Connexion administration","Module":"Admin"},
    ])
    st.dataframe(audit, use_container_width=True, hide_index=True)
    st.caption("En production, le journal d'audit est alimenté en temps réel à chaque action utilisateur et stocké en base de données.")

# ──────────────────────────────────────────────────────────────────
with tab_param:
    st.markdown("### 🔧 Paramètres de l'application")

    st.markdown("#### Seuils d'alerte fraude")
    c1,c2 = st.columns(2)
    with c1:
        seuil_moyen = st.slider("Seuil risque moyen", 0.10, 0.50, 0.30, 0.05)
        seuil_eleve = st.slider("Seuil risque élevé", 0.50, 0.95, 0.60, 0.05)
        st.info(f"**Faible** : < {seuil_moyen:.0%} | **Moyen** : {seuil_moyen:.0%}–{seuil_eleve:.0%} | **Élevé** : > {seuil_eleve:.0%}")

    with c2:
        st.markdown("#### Notifications")
        st.checkbox("Alerter par email lors d'un dossier à risque élevé", value=True)
        st.checkbox("Notifier le gestionnaire lors d'un changement de statut", value=True)
        st.checkbox("Rapport hebdomadaire anti-fraude automatique", value=False)

    st.markdown("#### Informations sur le modèle déployé")
    from utils.model_loader import model_ready, load_artifact
    if model_ready():
        a = load_artifact()
        m = a.get("metrics", {})
        st.write(f"- **Algorithme :** Random Forest Classifier")
        st.write(f"- **N° features :** {len(a['feature_cols'])}")
        st.write(f"- **ROC AUC :** {m.get('roc_auc',0):.4f}")
        st.write(f"- **Entraîné sur :** {m.get('n_rows',0):,} dossiers")
        st.write(f"- **Seuil de décision :** {a.get('threshold',0.5):.0%}")
    else:
        st.warning("Modèle non chargé.")

    if st.button("Sauvegarder les paramètres"):
        st.success("Paramètres sauvegardés (simulation démo).")
