"""
tests/test_utils.py
===================
Tests unitaires basiques pour les fonctions utilitaires.
Lancement : python -m pytest tests/ -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.preprocessing import get_type_ville, get_type_marque, get_type_montant, encode


def test_type_ville_grande():
    assert get_type_ville("CASABLANCA") == "grande"
    assert get_type_ville("RABAT")      == "grande"
    assert get_type_ville("IFRANE")     == "petite"


def test_type_marque():
    assert get_type_marque("BMW")     == "luxe"
    assert get_type_marque("MERCEDES")== "luxe"
    assert get_type_marque("DACIA")   == "non luxe"
    assert get_type_marque("RENAULT") == "non luxe"


def test_type_montant():
    assert get_type_montant(15000) == "grand"
    assert get_type_montant(9999)  == "petit"
    assert get_type_montant(10000) == "grand"


def test_encode_unknown():
    le_mappings = {"Ville": {"CASABLANCA": 3, "RABAT": 15}}
    assert encode(le_mappings, "Ville", "CASABLANCA") == 3
    assert encode(le_mappings, "Ville", "INCONNU")    == 0   # repli


if __name__ == "__main__":
    test_type_ville_grande()
    test_type_marque()
    test_type_montant()
    test_encode_unknown()
    print("✅ Tous les tests passent.")
