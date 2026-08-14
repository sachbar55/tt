#  AtlantaSanad Assurance — Plateforme de gestion

Application web Streamlit multi-pages pour la gestion d'assurance automobile avec module de détection de fraude par IA.

Développée dans le cadre d'un Projet de Fin d'Études — Promotion 2025/2026.
Lien  d'application  :  https://atlanta-dev.streamlit.app/

lien git :  https://github.com/sachbar55/tt.git
---

##  Structure du projet

```
atlantasanad/
├── app.py                         # Point d'entrée principal
├── pages/
│   ├── 1_Clients.py               # CRM clients
│   ├── 2_Contrats.py              # Gestion des contrats
│   ├── 3_Sinistres.py             # Gestion des sinistres
│   ├── 4_Fraude.py                # Dashboard anti-fraude
│   ├── 5_Nouveau_Sinistre.py      # Déclaration + scoring IA temps réel
│   ├── 6_Pilotage_Modele.py       # Métriques & pilotage du modèle ML
│   └── 7_Administration.py        # Admin (utilisateurs, KPIs, audit)
├── .streamlit/
│   ├── config.toml                # Thème & configuration
│   └── secrets.toml               # Identifiants utilisateurs
├── data/
│   ├── raw/                       # Données brutes
│   └── processed/                 # Données prétraitées
├── models/
│   └── model_rf_fraud.pkl         # ← PLACEZ VOTRE MODÈLE ICI
├── utils/
│   ├── __init__.py
│   ├── auth.py                    # Authentification & RBAC
│   ├── data_loader.py             # Données de démo en session
│   ├── model_loader.py            # Chargement du .pkl & scoring
│   ├── preprocessing.py           # Pipeline de prétraitement
│   └── visualization.py           # Graphiques Plotly réutilisables
├── assets/
│   └── style.css                  # Thème CSS personnalisé
├── tests/
│   └── test_utils.py              # Tests unitaires
├── requirements.txt
├── .gitignore
└── README.md
```

---

##  Installation et lancement

### 1. Prérequis
```bash
Python 3.9+
```

### 2. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 3. Ajouter votre modèle
Placez votre fichier `model_rf_fraud.pkl` dans le dossier `models/`.

Le `.pkl` doit être un dictionnaire Python contenant :
```python
{
    "model":               RandomForestClassifier,   # modèle entraîné
    "imputer":             SimpleImputer,             # imputer median
    "le_mappings":         dict,                      # mappings LabelEncoder par colonne
    "feature_cols":        list,                      # ordre exact des colonnes
    "categorical_options": dict,                      # valeurs autorisées pour les listes
    "metrics":             dict,                      # roc_auc, recall_fraud, n_rows…
    "threshold":           float,                     # seuil de décision (ex: 0.5)
}
```

### 4. Lancer l'application
```bash
streamlit run app.py
```

---

##  Comptes de démonstration

| Identifiant    | Mot de passe | Rôle                    | Accès                                  |
|----------------|--------------|-------------------------|----------------------------------------|
| `admin`        | `admin123`   | Administrateur          | Tout                                   |
| `gestionnaire` | `gest123`    | Gestionnaire sinistres  | Clients, Contrats, Sinistres, Fraude   |
| `analyste`     | `fraude123`  | Analyste anti-fraude    | Sinistres, Fraude, Nouveau sinistre    |
| `agent`        | `agent123`   | Agent commercial        | Clients, Contrats, Nouveau sinistre    |

Les identifiants sont dans `.streamlit/secrets.toml` (modifiable librement).

---

##  Lancer les tests
```bash
python -m pytest tests/ -v
```

---

##  Notes
- Les données affichées sont des données de démonstration en mémoire (session Streamlit).
- En production, remplacer `utils/data_loader.py` par des appels à une vraie base de données.
- Le fichier `.streamlit/secrets.toml` est exclu du `.gitignore` pour la démo mais **ne doit jamais être commité** en production.

