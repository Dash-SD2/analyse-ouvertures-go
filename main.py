"""
=============================================================
  main.py  —  PROGRAMME PRINCIPAL (DEUX VERSIONS)
=============================================================
"""

import os
import sys
import subprocess
import pandas as pd

DEPENDANCES = ['pandas', 'openpyxl', 'matplotlib']

def installer_dependances():
    print("=" * 60)
    print("  VERIFICATION DES DEPENDANCES")
    print("=" * 60)
    
    a_installer = []
    for dep in DEPENDANCES:
        try:
            __import__(dep)
            print(f"  ✅ {dep}")
        except ImportError:
            print(f"  ❌ {dep}")
            a_installer.append(dep)
    
    if a_installer:
        print("\n  Installation en cours...")
        try:
            cmd = [sys.executable, "-m", "pip", "install", "--break-system-packages"] + a_installer
            subprocess.check_call(cmd)
            print("\n  ✅ Installation reussie")
        except:
            print("\n  ❌ Erreur d'installation")
            sys.exit(1)
    else:
        print("\n  ✅ Toutes les dependances sont disponibles")

installer_dependances()

from config import DOSSIER_SGF, DOSSIER_RESULTATS
from lecture import lister_sgf_uniques, lire_contenu_sgf
from extraction import extraire_coups_sgf, extraire_liste_coups
from echanges import extraire_echanges_locaux
from statistiques_corpus import analyser_corpus, afficher_resume_corpus
from export_complet import exporter_resultats


def demander_parametres():
    """Demande à l'utilisateur les paramètres d'analyse."""
    print("\n" + "=" * 60)
    print("  PARAMETRES DE L'ANALYSE")
    print("=" * 60)
    
    # Nombre de coups à analyser
    while True:
        try:
            nb_coups = input("\n  Nombre de premiers coups à analyser [100] : ")
            if nb_coups == "":
                nb_coups = 100
            else:
                nb_coups = int(nb_coups)
            if nb_coups >= 6:
                break
            else:
                print("  ❌ Minimum 6 coups pour un échange")
        except ValueError:
            print("  ❌ Veuillez entrer un nombre valide")
    
    # Longueur de l'échange
    while True:
        try:
            longueur = input("  Longueur de l'échange (4, 5 ou 6) [6] : ")
            if longueur == "":
                longueur = 6
            else:
                longueur = int(longueur)
            if longueur in [4, 5, 6]:
                break
            else:
                print("  ❌ Longueur doit être 4, 5 ou 6")
        except ValueError:
            print("  ❌ Veuillez entrer un nombre valide")
    
    # Rayon max
    while True:
        try:
            rayon = input("  Rayon max (distance de Chebyshev) [5] : ")
            if rayon == "":
                rayon = 5
            else:
                rayon = int(rayon)
            if rayon >= 1:
                break
            else:
                print("  ❌ Le rayon doit être au moins 1")
        except ValueError:
            print("  ❌ Veuillez entrer un nombre valide")
    
    print("\n" + "-" * 40)
    print("  Récapitulatif des paramètres :")
    print(f"    - Coups analysés par partie : {nb_coups}")
    print(f"    - Longueur de l'échange     : {longueur}")
    print(f"    - Rayon max                 : {rayon}")
    print("-" * 40)
    
    return nb_coups, longueur, rayon


if __name__ == "__main__":

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    print("\n" + "=" * 70)
    print("  ANALYSE DES PARTIES DE GO (DEUX VERSIONS)")
    print("=" * 70)
    print(f"\n  Dossier source    : {DOSSIER_SGF}")
    print(f"  Dossier resultats : {DOSSIER_RESULTATS}")

    if not os.path.isdir(DOSSIER_SGF):
        print(f"\n  ERREUR : dossier '{DOSSIER_SGF}' introuvable")
        print("  Creez un dossier 'data' et placez-y vos fichiers .sgf")
        input("\n  Appuyez sur Entree pour quitter...")
        sys.exit(1)

    # Demander les paramètres à l'utilisateur
    NB_COUPS_ANALYSE, LONGUEUR_ECHANGE, RAYON_MAX = demander_parametres()

    print("\n" + "-" * 70)
    print("  COLLECTE DES FICHIERS SGF")
    print("-" * 70)
    
    chemins_sgf = lister_sgf_uniques(DOSSIER_SGF)
    print(f"\n  Fichiers trouves : {len(chemins_sgf)}")

    if not chemins_sgf:
        input("\n  Appuyez sur Entree pour quitter...")
        sys.exit(1)

    print("\n" + "-" * 70)
    print("  ANALYSE DU CORPUS")
    print("-" * 70)
    
    stats_corpus = analyser_corpus(chemins_sgf, lire_contenu_sgf)
    afficher_resume_corpus(stats_corpus)
    os.makedirs(DOSSIER_RESULTATS, exist_ok=True)

    print("\n" + "-" * 70)
    print("  EXTRACTION DES SEQUENCES")
    print("-" * 70)
    
    sequences_avec_rep = []
    for chemin in chemins_sgf:
        contenu = lire_contenu_sgf(chemin)
        if contenu:
            sequence = extraire_coups_sgf(contenu, nb_coups=NB_COUPS_ANALYSE)
            if sequence:
                sequences_avec_rep.append(sequence)
    
    print(f"\n  Parties analysees : {len(sequences_avec_rep)}")

    # ========== VERSION 1 : AVEC CHEVAUCHEMENT ==========
    print("\n" + "=" * 70)
    print(f"  VERSION 1 : AVEC CHEVAUCHEMENT (fenêtre glissante)")
    print("=" * 70)
    print(f"  Extraction des échanges (longueur {LONGUEUR_ECHANGE}, rayon {RAYON_MAX})")
    
    compteur_echanges_chvmt, echanges_uniques_chvmt, echanges_contexte_chvmt = extraire_echanges_locaux(
        sequences_avec_rep,
        longueur_echange=LONGUEUR_ECHANGE,
        rayon_max=RAYON_MAX,
        nb_premiers_coups=NB_COUPS_ANALYSE,
        chevauchement=True
    )

    total_occ_chvmt = sum(compteur_echanges_chvmt.values())
    print(f"\n  Occurrences : {total_occ_chvmt}")
    print(f"  Echanges uniques : {len(echanges_uniques_chvmt)}")
    
    if compteur_echanges_chvmt:
        print("\n  Top 5 des echanges (avec chevauchement) :")
        for i, (echange, freq) in enumerate(compteur_echanges_chvmt.most_common(5), 1):
            coups_aff = "  ".join(echange[:3])
            if len(echange) > 3:
                coups_aff += "  ..."
            print(f"    {i}. [{freq}] {coups_aff}")

    # ========== VERSION 2 : SANS CHEVAUCHEMENT ==========
    print("\n" + "=" * 70)
    print(f"  VERSION 2 : SANS CHEVAUCHEMENT (sauts de {LONGUEUR_ECHANGE} coups)")
    print("=" * 70)
    print(f"  Extraction des échanges (longueur {LONGUEUR_ECHANGE}, rayon {RAYON_MAX})")
    
    compteur_echanges_sans, echanges_uniques_sans, echanges_contexte_sans = extraire_echanges_locaux(
        sequences_avec_rep,
        longueur_echange=LONGUEUR_ECHANGE,
        rayon_max=RAYON_MAX,
        nb_premiers_coups=NB_COUPS_ANALYSE,
        chevauchement=False
    )

    total_occ_sans = sum(compteur_echanges_sans.values())
    print(f"\n  Occurrences : {total_occ_sans}")
    print(f"  Echanges uniques : {len(echanges_uniques_sans)}")
    
    if compteur_echanges_sans:
        print("\n  Top 5 des echanges (sans chevauchement) :")
        for i, (echange, freq) in enumerate(compteur_echanges_sans.most_common(5), 1):
            coups_aff = "  ".join(echange[:3])
            if len(echange) > 3:
                coups_aff += "  ..."
            print(f"    {i}. [{freq}] {coups_aff}")

    # ========== PREPARATION DES DONNEES ==========
    print("\n" + "-" * 70)
    print("  PREPARATION DES DONNEES")
    print("-" * 70)
    
    if stats_corpus.get('coups_par_partie'):
        df_longueurs = pd.DataFrame(stats_corpus['coups_par_partie'], columns=['nb_coups'])
        df_longueurs = df_longueurs.groupby('nb_coups').size().reset_index(name='nb_parties')
        df_longueurs = df_longueurs.sort_values('nb_coups')
    else:
        df_longueurs = None

    # ========== EXPORT DES DEUX VERSIONS ==========
    print("\n" + "-" * 70)
    print("  EXPORT EXCEL")
    print("-" * 70)
    
    # Version avec chevauchement
    exporter_resultats(
        compteur_echanges_chvmt, 
        stats_corpus, 
        df_longueurs, 
        DOSSIER_RESULTATS, 
        echanges_contexte_chvmt, 
        "analyse_go_chvmt.xlsx",
        params={
            'nb_coups': NB_COUPS_ANALYSE,
            'longueur': LONGUEUR_ECHANGE,
            'rayon': RAYON_MAX,
            'chevauchement': True
        }
    )
    
    # Version sans chevauchement
    exporter_resultats(
        compteur_echanges_sans, 
        stats_corpus, 
        df_longueurs, 
        DOSSIER_RESULTATS, 
        echanges_contexte_sans, 
        "analyse_go_sans_chvmt.xlsx",
        params={
            'nb_coups': NB_COUPS_ANALYSE,
            'longueur': LONGUEUR_ECHANGE,
            'rayon': RAYON_MAX,
            'chevauchement': False
        }
    )

    print("\n" + "=" * 70)
    print("  ANALYSE TERMINEE")
    print("=" * 70)
    
    print(f"\n  Resume :")
    print(f"    - Parties analysees : {stats_corpus.get('fichiers_analysables', 0)}")
    print(f"    - Victoires Noir    : {stats_corpus.get('victoires_noir', 0)}")
    print(f"    - Victoires Blanc   : {stats_corpus.get('victoires_blanc', 0)}")
    print(f"\n  Fichiers generes :")
    print(f"    - {DOSSIER_RESULTATS}\\analyse_go_chvmt.xlsx (avec chevauchement)")
    print(f"    - {DOSSIER_RESULTATS}\\analyse_go_sans_chvmt.xlsx (sans chevauchement)")
    
    input("\n  Appuyez sur Entree pour fermer...")