"""
=============================================================
  conversion_csv_v2.py  —  EXPORT AVEC DISTINCTION DES JOUEURS
=============================================================

Version améliorée qui :
  1. Distingue clairement les coups Noirs et Blancs
  2. Identifie les "échanges" (paires N→B, B→N)
  3. Ajoute des colonnes relationnelles (coup_precedent, distance_precedent)
  4. Exporte les séries de 6 coups comme des échanges complets
=============================================================
"""

import csv
import os
import re
from geometrie import sgf_vers_coordonnees, distance_chebyshev


def exporter_coups_relationnel(sequences_avec_metadonnees, chemin_sortie):
    """
    Export CSV avec relations entre coups.
    
    Colonnes supplémentaires :
      - couleur_precedent : couleur du coup d'avant
      - x_precedent, y_precedent : position du coup d'avant
      - distance_precedent : distance au coup précédent (Chebyshev)
      - est_reponse : bool (True si distance ≤ 3 → réponse directe)
      - numero_dans_echange : position dans l'échange (1 à 6)
      - id_echange : identifiant de l'échange local
    """
    if not sequences_avec_metadonnees:
        return
    
    # Trier par partie et numéro de coup
    sequences_avec_metadonnees.sort(key=lambda x: (x['partie_id'], x['coup_numero']))
    
    # Ajouter les champs relationnels
    for i, coup in enumerate(sequences_avec_metadonnees):
        if i > 0 and sequences_avec_metadonnees[i-1]['partie_id'] == coup['partie_id']:
            precedent = sequences_avec_metadonnees[i-1]
            coup['couleur_precedent'] = precedent['couleur']
            coup['x_precedent'] = precedent['x']
            coup['y_precedent'] = precedent['y']
            coup['distance_precedent'] = max(
                abs(coup['x'] - precedent['x']),
                abs(coup['y'] - precedent['y'])
            )
            coup['est_reponse'] = coup['distance_precedent'] <= 3
        else:
            coup['couleur_precedent'] = ''
            coup['x_precedent'] = -1
            coup['y_precedent'] = -1
            coup['distance_precedent'] = -1
            coup['est_reponse'] = False
    
    # Détection des échanges (groupes de coups alternés et proches)
    id_echange = 1
    for i, coup in enumerate(sequences_avec_metadonnees):
        if coup['coup_numero'] == 1 or coup['est_reponse'] == False:
            # Nouvel échange potentiel
            echange_courant = [coup]
            
            # Regarder les 5 coups suivants
            for j in range(1, 6):
                if i+j < len(sequences_avec_metadonnees):
                    suivant = sequences_avec_metadonnees[i+j]
                    if (suivant['partie_id'] == coup['partie_id'] and
                        suivant['distance_precedent'] <= 7):
                        echange_courant.append(suivant)
                    else:
                        break
            
            if len(echange_courant) >= 2:
                for idx, c in enumerate(echange_courant, 1):
                    c['id_echange'] = id_echange
                    c['numero_dans_echange'] = idx
                id_echange += 1
    
    # Colonnes finales
    colonnes = [
        'partie_id', 'nom_fichier', 'coup_numero',
        'couleur', 'position_sgf', 'x', 'y',
        'couleur_precedent', 'x_precedent', 'y_precedent',
        'distance_precedent', 'est_reponse',
        'id_echange', 'numero_dans_echange',
        'coup_sgf'
    ]
    
    with open(chemin_sortie, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=colonnes, delimiter=';')
        writer.writeheader()
        writer.writerows(sequences_avec_metadonnees)
    
    print(f"  Export relationnel : {len(sequences_avec_metadonnees)} coups")


def exporter_echanges_csv(compteur_echanges, chemin_sortie):
    """
    Exporte les échanges (séries alternées N/B) en CSV.
    
    Pour un échange de 6 coups (3N + 3B) :
      id;frequence;N1_x;N1_y;B1_x;B1_y;N2_x;N2_y;B2_x;B2_y;N3_x;N3_y;B3_x;B3_y
    """
    if not compteur_echanges:
        return
    
    # Analyser la structure du premier échange pour connaître la longueur
    premier_echange = next(iter(compteur_echanges.keys()))
    longueur = len(premier_echange)
    
    # Construction des noms de colonnes
    colonnes = ['id_echange', 'frequence', 'longueur']
    for i in range(1, longueur + 1):
        # Extraire la couleur du coup
        coup_str = premier_echange[i-1]
        match = re.match(r';([BW])\[([a-z]{2})\]', coup_str)
        couleur = match.group(1) if match else '?'
        colonnes.extend([
            f'c{i}_couleur',
            f'c{i}_position',
            f'c{i}_x',
            f'c{i}_y'
        ])
    
    # Ajouter des métriques d'échange
    colonnes.extend([
        'premier_coup_x', 'premier_coup_y',
        'dernier_coup_x', 'dernier_coup_y',
        'distance_premier_dernier',
        'etendue_x', 'etendue_y',
        'alternance_valide'
    ])
    
    with open(chemin_sortie, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=colonnes, delimiter=';')
        writer.writeheader()
        
        for idx, (echange, freq) in enumerate(compteur_echanges.most_common(), 1):
            ligne = {
                'id_echange': idx,
                'frequence': freq,
                'longueur': len(echange)
            }
            
            positions = []
            couleurs = []
            
            for i, coup_sgf in enumerate(echange, 1):
                match = re.match(r';([BW])\[([a-z]{2})\]', coup_sgf)
                if match:
                    couleur, position = match.groups()
                    x, y = sgf_vers_coordonnees(position) or (-1, -1)
                    
                    ligne[f'c{i}_couleur'] = couleur
                    ligne[f'c{i}_position'] = position
                    ligne[f'c{i}_x'] = x
                    ligne[f'c{i}_y'] = y
                    
                    positions.append((x, y))
                    couleurs.append(couleur)
            
            # Métriques si on a des positions valides
            positions_valides = [(x,y) for (x,y) in positions if x >= 0]
            if len(positions_valides) >= 2:
                premiere = positions_valides[0]
                derniere = positions_valides[-1]
                ligne['premier_coup_x'] = premiere[0]
                ligne['premier_coup_y'] = premiere[1]
                ligne['dernier_coup_x'] = derniere[0]
                ligne['dernier_coup_y'] = derniere[1]
                ligne['distance_premier_dernier'] = max(
                    abs(premiere[0] - derniere[0]),
                    abs(premiere[1] - derniere[1])
                )
                
                xs = [p[0] for p in positions_valides]
                ys = [p[1] for p in positions_valides]
                ligne['etendue_x'] = max(xs) - min(xs)
                ligne['etendue_y'] = max(ys) - min(ys)
            
            # Vérifier l'alternance
            alternance_valide = True
            for i in range(1, len(couleurs)):
                if couleurs[i] == couleurs[i-1]:
                    alternance_valide = False
                    break
            ligne['alternance_valide'] = alternance_valide
            
            writer.writerow(ligne)
    
    print(f"  Exporté {len(compteur_echanges)} échanges vers {chemin_sortie}")


def exporter_par_couleur_et_ordre(sequences_avec_metadonnees, dossier_sortie):
    """
    Exporte des fichiers séparés par :
      - rôle : Noir vs Blanc
      - ordre : coups impairs (Noir) vs pairs (Blanc)
    
    Utile pour analyser les STYLES de jeu distincts.
    """
    # Filtrer par couleur
    coups_noir = [c for c in sequences_avec_metadonnees if c['couleur'] == 'B']
    coups_blanc = [c for c in sequences_avec_metadonnees if c['couleur'] == 'W']
    
    # Export Noir
    chemin_noir = os.path.join(dossier_sortie, 'coups_noir.csv')
    with open(chemin_noir, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['partie_id', 'coup_numero', 'x', 'y', 'position_sgf'], delimiter=';')
        writer.writeheader()
        for c in coups_noir:
            writer.writerow({
                'partie_id': c['partie_id'],
                'coup_numero': c['coup_numero'],
                'x': c['x'],
                'y': c['y'],
                'position_sgf': c['position_sgf']
            })
    
    # Export Blanc
    chemin_blanc = os.path.join(dossier_sortie, 'coups_blanc.csv')
    with open(chemin_blanc, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['partie_id', 'coup_numero', 'x', 'y', 'position_sgf'], delimiter=';')
        writer.writeheader()
        for c in coups_blanc:
            writer.writerow({
                'partie_id': c['partie_id'],
                'coup_numero': c['coup_numero'],
                'x': c['x'],
                'y': c['y'],
                'position_sgf': c['position_sgf']
            })
    
    print(f"  Export Noir : {len(coups_noir)} coups")
    print(f"  Export Blanc : {len(coups_blanc)} coups")