"""
=============================================================
  config.py  —  MODULE 1 : CONFIGURATION
=============================================================

Ce fichier contient TOUS les paramètres du projet.
C'est le SEUL fichier à modifier si on veut changer :
  - le dossier des fichiers SGF
  - le nombre de coups à analyser
  - les paramètres des séries tactiques

Les autres modules importent ces constantes avec :
    from config import DOSSIER_SGF, NB_COUPS, ...
=============================================================
"""

import os  # pour construire les chemins de manière portable


#Correction : CY - Remplacement du chemin absolu par un chemin relatif.
DOSSIER_PROJET = os.path.dirname(os.path.abspath(__file__))
DOSSIER_SGF = os.path.join(DOSSIER_PROJET, "data")

DOSSIER_RESULTATS = os.path.join(DOSSIER_PROJET, "resultats")

# --- Nombre de coups analysés par partie ---
# On regarde les 50 premiers coups (ouverture = fuseki).
NB_COUPS = 50

# --- Paramètres des séries tactiques (series.py) ---

# Taille minimale d'une série (en nombre de coups).
LONGUEUR_ECHANGE = 6


# Rayon maximum (distance de Chebyshev) de la zone couverte
# par les coups d'une série. 7 capture les ouvertures en
# étoile (4 coins, rayon ~6) tout en excluant les séries
# vraiment dispersées.
RAYON_MAX = 4

# --- Taille du goban ---
# Un goban standard fait 19x19 cases.
# Les coordonnées valides vont de 0 à TAILLE_GOBAN - 1 (0 à 18).
TAILLE_GOBAN = 19
