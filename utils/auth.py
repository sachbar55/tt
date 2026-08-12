"""
utils/auth.py
=============
Gestion de l'authentification : login, logout, vérification de session,
contrôle d'accès par rôle.
"""

import streamlit as st


ROLE_PERMISSIONS = {
    "Administrateur":        ["home", "clients", "contrats", "sinistres", "fraude", "nouveau_sinistre", "pilotage", "admin"],
    "Gestionnaire sinistres":["home", "clients", "contrats", "sinistres", "fraude", "nouveau_sinistre"],
    "Analyste anti-fraude":  ["home", "sinistres", "fraude", "nouveau_sinistre"],
    "Agent commercial":      ["home", "clients", "contrats", "nouveau_sinistre"],
}


def check_credentials(username: str, password: str) -> bool:
    """Vérifie identifiant + mot de passe dans st.secrets."""
    try:
        user_secrets = st.secrets["users"].get(username)
        if user_secrets and user_secrets["password"] == password:
            st.session_state["authenticated"] = True
            st.session_state["username"]      = username
            st.session_state["user_role"]     = user_secrets["role"]
            st.session_state["user_nom"]      = user_secrets["nom"]
            return True
    except Exception:
        pass
    return False


def is_authenticated() -> bool:
    return st.session_state.get("authenticated", False)


def get_role() -> str:
    return st.session_state.get("user_role", "")


def get_nom() -> str:
    return st.session_state.get("user_nom", "")


def logout():
    for key in ["authenticated", "username", "user_role", "user_nom"]:
        st.session_state.pop(key, None)


def require_auth():
    """À appeler en tête de chaque page : redirige vers login si non connecté."""
    if not is_authenticated():
        st.error("🔒 Accès refusé. Veuillez vous connecter depuis la page d'accueil.")
        st.stop()


def has_permission(page: str) -> bool:
    role = get_role()
    return page in ROLE_PERMISSIONS.get(role, [])


def show_login_form():
    """Affiche le formulaire de connexion centré."""
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown(
            """
            <div style='text-align:center; padding: 2rem 0 1rem 0;'>
                <span style='font-size:3rem;'></span>
                <h2 style='color:#1B4F72; margin:0.5rem 0 0.2rem 0;'>AtlantaSanad Assurance</h2>
                <p style='color:#666; margin:0;'>Plateforme de gestion automobile</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.form("login_form", clear_on_submit=False):
            st.markdown("#### Connexion")
            username = st.text_input("Identifiant", placeholder="ex: admin")
            password = st.text_input("Mot de passe", type="password")
            submitted = st.form_submit_button("Se connecter", use_container_width=True)

            if submitted:
                if check_credentials(username, password):
                    st.success(f"Bienvenue, {get_nom()} !")
                    st.rerun()
                else:
                    st.error("Identifiant ou mot de passe incorrect.")

       