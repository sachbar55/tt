"""
utils/data_loader.py
====================
Initialisation et accès aux données en mémoire (démo).
En production, remplacer par des appels base de données / API.
"""

import datetime as dt
import pandas as pd
import streamlit as st


def init_data():
    """Initialise les données de démo dans st.session_state (une seule fois par session)."""
    if "data_initialized" in st.session_state:
        return

    st.session_state.clients = pd.DataFrame([
        {"id": "CLI-0001", "nom": "Karim Benali",           "cin": "BE48522",  "ville": "CASABLANCA", "telephone": "0661-223344", "email": "k.benali@email.ma",     "segment": "Particulier",       "date_creation": "2023-03-10"},
        {"id": "CLI-0002", "nom": "Fatima Zahra El Idrissi","cin": "AB12345",  "ville": "RABAT",       "telephone": "0662-334455", "email": "fz.elidrissi@email.ma", "segment": "Particulier",       "date_creation": "2022-07-22"},
        {"id": "CLI-0003", "nom": "Transport Atlas SARL",   "cin": "RC-77410", "ville": "TANGER",      "telephone": "0539-445566", "email": "contact@atlas-trs.ma",  "segment": "Flotte entreprise", "date_creation": "2021-01-15"},
        {"id": "CLI-0004", "nom": "Youssef Cherkaoui",      "cin": "J55102",   "ville": "MARRAKECH",   "telephone": "0663-556677", "email": "y.cherkaoui@email.ma",  "segment": "Particulier",       "date_creation": "2024-01-05"},
        {"id": "CLI-0005", "nom": "Nadia Berrada",           "cin": "X88231",   "ville": "AGADIR",      "telephone": "0664-667788", "email": "n.berrada@email.ma",    "segment": "Particulier",       "date_creation": "2023-11-30"},
        {"id": "CLI-0006", "nom": "Société Auto Plus SARL", "cin": "RC-12098", "ville": "FES",         "telephone": "0535-778899", "email": "info@autoplus.ma",      "segment": "Professionnel",     "date_creation": "2022-05-18"},
    ])

    st.session_state.contrats = pd.DataFrame([
        {"id": "POL-2026-0001", "client_id": "CLI-0001", "marque": "DACIA",    "modele": "Logan",    "immatriculation": "12345-A-01", "garanties": "RC, DTA, Vol",           "prime_annuelle": 3200,  "date_effet": "2026-01-15", "date_echeance": "2027-01-15", "statut": "Actif"},
        {"id": "POL-2026-0002", "client_id": "CLI-0002", "marque": "RENAULT",  "modele": "Clio",     "immatriculation": "67890-B-06", "garanties": "RC, Bris de glace",      "prime_annuelle": 2400,  "date_effet": "2026-03-01", "date_echeance": "2027-03-01", "statut": "Actif"},
        {"id": "POL-2026-0003", "client_id": "CLI-0003", "marque": "MERCEDES", "modele": "Sprinter", "immatriculation": "11223-D-37", "garanties": "RC, DTA, Vol, Incendie", "prime_annuelle": 9800,  "date_effet": "2025-11-01", "date_echeance": "2026-11-01", "statut": "Actif"},
        {"id": "POL-2026-0004", "client_id": "CLI-0004", "marque": "BMW",      "modele": "Série 3",  "immatriculation": "44556-H-40", "garanties": "RC, DTA, Vol, BG",       "prime_annuelle": 7600,  "date_effet": "2026-02-10", "date_echeance": "2027-02-10", "statut": "Actif"},
        {"id": "POL-2026-0005", "client_id": "CLI-0005", "marque": "PEUGEOT",  "modele": "208",      "immatriculation": "99887-A-80", "garanties": "RC",                     "prime_annuelle": 1800,  "date_effet": "2025-09-20", "date_echeance": "2026-09-20", "statut": "Expiré"},
        {"id": "POL-2026-0006", "client_id": "CLI-0006", "marque": "TOYOTA",   "modele": "Corolla",  "immatriculation": "33210-C-30", "garanties": "RC, DTA",                "prime_annuelle": 4100,  "date_effet": "2026-04-01", "date_echeance": "2027-04-01", "statut": "Actif"},
    ])

    st.session_state.sinistres = pd.DataFrame([
        {"id": "SIN-2026-1001", "client_id": "CLI-0001", "contrat_id": "POL-2026-0001",
         "date_declaration": "2026-05-02", "date_sinistre": "2026-04-28",
         "ville": "CASABLANCA", "marque": "DACIA",    "marque2": "MERCEDES",
         "compagnie": "AXA",   "garantie": "RC",  "responsabilite": "0%",
         "montant_dommage": 18500.0, "periode": 6,
         "statut": "En expertise",       "score_fraude": 0.12, "niveau_risque": "faible",
         "commentaire": ""},
        {"id": "SIN-2026-1002", "client_id": "CLI-0004", "contrat_id": "POL-2026-0004",
         "date_declaration": "2026-05-20", "date_sinistre": "2026-05-18",
         "ville": "MARRAKECH","marque": "BMW",      "marque2": "AUDI",
         "compagnie": "SAHAM", "garantie": "DTA", "responsabilite": "100%",
         "montant_dommage": 62300.0, "periode": 12,
         "statut": "Investigation fraude","score_fraude": 0.81, "niveau_risque": "eleve",
         "commentaire": ""},
        {"id": "SIN-2026-1003", "client_id": "CLI-0003", "contrat_id": "POL-2026-0003",
         "date_declaration": "2026-06-01", "date_sinistre": "2026-05-30",
         "ville": "TANGER",   "marque": "MERCEDES","marque2": "RENAULT",
         "compagnie": "RMA",   "garantie": "DTA", "responsabilite": "50%",
         "montant_dommage": 9800.0,  "periode": 3,
         "statut": "Indemnisé",          "score_fraude": 0.07, "niveau_risque": "faible",
         "commentaire": "Dossier clôturé."},
        {"id": "SIN-2026-1004", "client_id": "CLI-0002", "contrat_id": "POL-2026-0002",
         "date_declaration": "2026-06-10", "date_sinistre": "2026-06-09",
         "ville": "RABAT",    "marque": "RENAULT", "marque2": "DACIA",
         "compagnie": "WAFA ASSURANCES","garantie": "BG","responsabilite": "0%",
         "montant_dommage": 4200.0,  "periode": 3,
         "statut": "Ouvert",             "score_fraude": 0.35, "niveau_risque": "moyen",
         "commentaire": ""},
        {"id": "SIN-2026-1005", "client_id": "CLI-0006", "contrat_id": "POL-2026-0006",
         "date_declaration": "2026-06-12", "date_sinistre": "2026-06-11",
         "ville": "FES",      "marque": "TOYOTA",  "marque2": "BMW",
         "compagnie": "ALLIANZ","garantie": "RC",  "responsabilite": "50%",
         "montant_dommage": 31000.0, "periode": 6,
         "statut": "Investigation fraude","score_fraude": 0.73, "niveau_risque": "eleve",
         "commentaire": ""},
    ])

    st.session_state.data_initialized = True


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def get_client_name(client_id: str) -> str:
    df = st.session_state.clients
    m = df[df["id"] == client_id]
    return m.iloc[0]["nom"] if not m.empty else client_id


def risk_badge(niveau: str) -> str:
    return {"faible": "🟢 Faible", "moyen": "🟡 Moyen", "eleve": "🔴 Élevé"}.get(niveau, niveau)


def risk_color(niveau: str) -> str:
    return {"faible": "#1D9E75", "moyen": "#D8A52E", "eleve": "#D85A30"}.get(niveau, "#888")
