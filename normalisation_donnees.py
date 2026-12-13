"""
=============================================================
  normalisation_donnees.py  —  FORMAT LONG POUR POWER BI
=============================================================

Transforme les données horizontales en format vertical (long)
pour faciliter les tableaux croisés dynamiques et graphiques.

Avant (horizontal) :
  id;frequence;c1_couleur;c1_x;c1_y;c2_couleur;c2_x;c2_y;...
  
Après (vertical/long) :
  id_echange;rang_coup;couleur;position_sgf;x;y;frequence
=============================================================
"""

import os
import pandas as pd
import re


def normaliser_echanges(chemin_echanges_csv, dossier_sortie):
    """
    Transforme le fichier des échanges (horizontal) en format long (vertical).
    
    Paramètres :
        chemin_echanges_csv : chemin vers echanges_6_coups.csv
        dossier_sortie : dossier où sauvegarder le nouveau fichier
    
    Retourne :
        DataFrame normalisé
    """
    print("\n  Normalisation des données d'échanges...")
    
    # Lire le fichier
    df = pd.read_csv(chemin_echanges_csv, sep=';')
    
    print(f"    Fichier lu : {len(df)} échanges")
    
    # Liste pour stocker les lignes normalisées
    lignes_normalisees = []
    
    # Parcourir chaque échange
    for idx, row in df.iterrows():
        id_echange = row['id_echange']
        frequence = row['frequence']
        longueur = row['longueur']
        
        # Extraire tous les coups
        for i in range(1, longueur + 1):
            couleur = row.get(f'c{i}_couleur', '')
            position = row.get(f'c{i}_position', '')
            x = row.get(f'c{i}_x', -1)
            y = row.get(f'c{i}_y', -1)
            
            # Ajouter une ligne par coup
            lignes_normalisees.append({
                'id_echange': id_echange,
                'rang_coup': i,
                'couleur': couleur,
                'position_sgf': position,
                'x': x,
                'y': y,
                'frequence_echange': frequence,
                'longueur_echange': longueur
            })
    
    # Créer le DataFrame normalisé
    df_normalise = pd.DataFrame(lignes_normalisees)
    
    # Sauvegarder
    chemin_sortie = os.path.join(dossier_sortie, 'echanges_normalises.csv')
    df_normalise.to_csv(chemin_sortie, sep=';', index=False, encoding='utf-8-sig')
    
    print(f"    ✅ Normalisé : {len(df_normalise)} lignes (coups individuels)")
    print(f"    📁 Sauvegardé : {chemin_sortie}")
    
    return df_normalise


def normaliser_matrices(dossier_sortie):
    """
    Transforme les matrices 19x19 en format long pour heatmaps.
    
    Avant (matrice 19x19) :
         ;0;1;2;3;...
       0;0;1;0;2;...
       1;0;0;5;0;...
       
    Après (format long) :
        x;y;nb_coups_noir;nb_coups_blanc
        0;0;12;8
        0;1;3;5
        ...
    """
    print("\n  Normalisation des matrices de coups...")
    
    # Lire matrice Noir
    chemin_noir = os.path.join(dossier_sortie, 'matrice_noir.csv')
    chemin_blanc = os.path.join(dossier_sortie, 'matrice_blanc.csv')
    
    if not os.path.exists(chemin_noir) or not os.path.exists(chemin_blanc):
        print("    ⚠️ Matrices non trouvées, normalisation ignorée")
        return None
    
    df_noir = pd.read_csv(chemin_noir, sep=';')
    df_blanc = pd.read_csv(chemin_blanc, sep=';')
    
    # Nettoyer les noms de colonnes
    df_noir.columns = ['y'] + list(range(19))
    df_blanc.columns = ['y'] + list(range(19))
    
    # Passer en format long
    valeurs_noir = []
    valeurs_blanc = []
    
    for _, row in df_noir.iterrows():
        y = row['y']
        for x in range(19):
            nb_noir = row[x]
            if pd.notna(nb_noir) and nb_noir > 0:
                valeurs_noir.append({'x': x, 'y': y, 'nb_coups_noir': nb_noir})
    
    for _, row in df_blanc.iterrows():
        y = row['y']
        for x in range(19):
            nb_blanc = row[x]
            if pd.notna(nb_blanc) and nb_blanc > 0:
                valeurs_blanc.append({'x': x, 'y': y, 'nb_coups_blanc': nb_blanc})
    
    # Fusionner
    df_noir_long = pd.DataFrame(valeurs_noir)
    df_blanc_long = pd.DataFrame(valeurs_blanc)
    
    df_heatmap = pd.merge(df_noir_long, df_blanc_long, on=['x', 'y'], how='outer').fillna(0)
    df_heatmap['nb_coups_noir'] = df_heatmap['nb_coups_noir'].astype(int)
    df_heatmap['nb_coups_blanc'] = df_heatmap['nb_coups_blanc'].astype(int)
    df_heatmap['total_coups'] = df_heatmap['nb_coups_noir'] + df_heatmap['nb_coups_blanc']
    
    # Sauvegarder
    chemin_sortie = os.path.join(dossier_sortie, 'heatmap_long.csv')
    df_heatmap.to_csv(chemin_sortie, sep=';', index=False, encoding='utf-8-sig')
    
    print(f"    ✅ Matrice normalisée : {len(df_heatmap)} cases occupées")
    print(f"    📁 Sauvegardé : {chemin_sortie}")
    
    return df_heatmap


def creer_tableau_coups_par_position(dossier_sortie):
    """
    Crée un tableau de tous les coups individuels avec leur contexte.
    Utile pour analyse détaillée.
    """
    print("\n  Création du tableau des coups individuels...")
    
    # Essayer de lire tous les coups (si disponible)
    # Sinon, utiliser les échanges normalisés
    
    chemin_echanges_norm = os.path.join(dossier_sortie, 'echanges_normalises.csv')
    
    if os.path.exists(chemin_echanges_norm):
        df = pd.read_csv(chemin_echanges_norm, sep=';')
        
        # Créer des statistiques par position (x,y)
        stats_par_case = df.groupby(['x', 'y', 'couleur']).size().reset_index(name='nb_coups')
        
        # Pivoter pour avoir Noir et Blanc en colonnes
        stats_pivot = stats_par_case.pivot_table(
            index=['x', 'y'], 
            columns='couleur', 
            values='nb_coups', 
            fill_value=0
        ).reset_index()
        
        stats_pivot.columns = ['x', 'y', 'nb_blanc', 'nb_noir']
        stats_pivot['total'] = stats_pivot['nb_noir'] + stats_pivot['nb_blanc']
        
        # Sauvegarder
        chemin_sortie = os.path.join(dossier_sortie, 'coups_par_case.csv')
        stats_pivot.to_csv(chemin_sortie, sep=';', index=False, encoding='utf-8-sig')
        
        print(f"    ✅ Coups par case : {len(stats_pivot)} cases")
        print(f"    📁 Sauvegardé : {chemin_sortie}")
        
        return stats_pivot
    
    return None


def creer_tableau_coups_par_echange(dossier_sortie):
    """
    Crée un tableau où chaque ligne = un coup individuel + contexte d'échange.
    C'est le format idéal pour Power BI.
    """
    print("\n  Création du tableau complet (format Power BI)...")
    
    chemin_echanges_norm = os.path.join(dossier_sortie, 'echanges_normalises.csv')
    
    if not os.path.exists(chemin_echanges_norm):
        print("    ⚠️ Fichier normalisé non trouvé")
        return None
    
    df = pd.read_csv(chemin_echanges_norm, sep=';')
    
    # Ajouter des colonnes utiles pour l'analyse
    df['est_premier_coup'] = (df['rang_coup'] == 1).astype(int)
    df['est_dernier_coup'] = (df['rang_coup'] == df['longueur_echange']).astype(int)
    df['est_coup_noir'] = (df['couleur'] == 'B').astype(int)
    df['est_coup_blanc'] = (df['couleur'] == 'W').astype(int)
    
    # Zone sur le goban (pour analyse régionale)
    df['zone'] = df.apply(lambda row: 
        'coin_haut_gauche' if row['x'] < 6 and row['y'] < 6 else
        'coin_haut_droit' if row['x'] > 12 and row['y'] < 6 else
        'coin_bas_gauche' if row['x'] < 6 and row['y'] > 12 else
        'coin_bas_droit' if row['x'] > 12 and row['y'] > 12 else
        'centre' if 6 <= row['x'] <= 12 and 6 <= row['y'] <= 12 else
        'cote_haut' if row['y'] < 6 else
        'cote_bas' if row['y'] > 12 else
        'cote_gauche' if row['x'] < 6 else
        'cote_droit' if row['x'] > 12 else
        'ailleurs', axis=1
    )
    
    # Sauvegarder
    chemin_sortie = os.path.join(dossier_sortie, 'tableau_powerbi.csv')
    df.to_csv(chemin_sortie, sep=';', index=False, encoding='utf-8-sig')
    
    print(f"    ✅ Tableau Power BI : {len(df)} lignes")
    print(f"    📁 Sauvegardé : {chemin_sortie}")
    
    return df


def tout_normaliser(dossier_sortie):
    """
    Exécute toutes les normalisations.
    """
    print("=" * 60)
    print("  NORMALISATION DES DONNÉES POUR POWER BI")
    print("=" * 60)
    
    # Vérifier que le dossier existe
    if not os.path.exists(dossier_sortie):
        print(f"  ❌ Dossier {dossier_sortie} introuvable")
        return
    
    # Fichiers attendus
    chemin_echanges = os.path.join(dossier_sortie, 'echanges_6_coups.csv')
    
    if os.path.exists(chemin_echanges):
        normaliser_echanges(chemin_echanges, dossier_sortie)
    else:
        print("  ⚠️ echanges_6_coups.csv non trouvé")
    
    normaliser_matrices(dossier_sortie)
    creer_tableau_coups_par_position(dossier_sortie)
    creer_tableau_coups_par_echange(dossier_sortie)
    
    print("\n" + "=" * 60)
    print("  ✅ NORMALISATION TERMINÉE")
    print("=" * 60)
    print("\n  Fichiers générés dans 'resultats/' :")
    print("    📄 echanges_normalises.csv     - chaque ligne = un coup")
    print("    📄 heatmap_long.csv            - heatmap au format long")
    print("    📄 coups_par_case.csv          - stats par case du goban")
    print("    📄 tableau_powerbi.csv         - fichier PRINCIPAL pour Power BI")
    print("\n  Pour Power BI : importez 'tableau_powerbi.csv'")


if __name__ == "__main__":
    tout_normaliser("resultats")