"""
=============================================================
  export_complet.py  —  EXPORT EXCEL AVEC FREQUENCE ZONE
=============================================================
"""

import os
import pandas as pd
from collections import Counter

from geometrie import sgf_vers_coordonnees

try:
    from openpyxl import load_workbook
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False


def get_zone(x, y):
    if x < 0 or y < 0:
        return "Inconnue"
    if y < 6:
        ligne = "Haut"
    elif y > 12:
        ligne = "Bas"
    else:
        ligne = "Centre"
    if x < 6:
        colonne = "Gauche"
    elif x > 12:
        colonne = "Droit"
    else:
        colonne = "Centre"
    if ligne == "Centre" and colonne == "Centre":
        return "Centre"
    return f"{ligne} {colonne}"


def extraire_coordonnees(echange_tuple):
    coords = []
    for coup in echange_tuple:
        if len(coup) >= 5:
            position = coup[3:5]
            if len(position) == 2:
                x = ord(position[0]) - ord('a')
                y = ord(position[1]) - ord('a')
                coords.append((x, y))
            else:
                coords.append((-1, -1))
        else:
            coords.append((-1, -1))
    return coords


def calculer_frequences_positions(echanges_contexte):
    compteur = Counter()
    for info in echanges_contexte:
        coords = extraire_coordonnees(info['echange'])
        for i, (x, y) in enumerate(coords, start=1):
            if x >= 0 and y >= 0:
                compteur[(i, x, y)] += 1
    return compteur


def calculer_frequence_zone(echanges_contexte):
    """Calcule la fréquence d'apparition de chaque zone."""
    compteur_zone = Counter()
    for info in echanges_contexte:
        coords = extraire_coordonnees(info['echange'])
        if coords and coords[0][0] >= 0:
            zone = get_zone(coords[0][0], coords[0][1])
            compteur_zone[zone] += 1
    return compteur_zone


def ajuster_largeurs_colonnes(ws):
    """Ajuste automatiquement la largeur des colonnes en fonction du contenu + marge pour le filtre."""
    for col in ws.columns:
        max_length = 0
        col_letter = col[0].column_letter
        col_name = str(ws.cell(row=1, column=col[0].column).value) if ws.cell(row=1, column=col[0].column).value else ""
        
        for cell in col:
            try:
                if cell.value:
                    length = len(str(cell.value))
                    if length > max_length:
                        max_length = min(length, 50)
            except:
                pass
        
        # Largeur de base avec marge augmentée pour l'icône du filtre
        adjusted_width = max_length + 4
        
        # Forcer une largeur minimale pour certaines colonnes
        if col_name.startswith("Freq_") or col_name == "Frequence_echange":
            adjusted_width = max(adjusted_width, 12)  # Au moins 12 pour les fréquences
        elif col_name.startswith("C") and ("_X" in col_name or "_Y" in col_name):
            adjusted_width = max(adjusted_width, 10)  # Au moins 10 pour les coordonnées
        elif col_name == "Sequence_SGF":
            adjusted_width = max(adjusted_width, 60)  # Plus large pour la séquence
        elif col_name == "Coups_constitues":
            adjusted_width = max(adjusted_width, 35)  # Pour les coups constitues
        elif adjusted_width < 8:
            adjusted_width = 8
        
        ws.column_dimensions[col_letter].width = adjusted_width


def appliquer_couleurs_en_tete(ws):
    """Applique des couleurs aux intitulés des colonnes."""
    if not OPENPYXL_AVAILABLE:
        return
    
    # Définition des couleurs
    bleu = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    rouge = PatternFill(start_color="FF0000", end_color="FF0000", fill_type="solid")  # Rouge vif
    vert = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
    jaune = PatternFill(start_color="FFC000", end_color="FFC000", fill_type="solid")
    orange = PatternFill(start_color="FF9933", end_color="FF9933", fill_type="solid")
    violet = PatternFill(start_color="9B59B6", end_color="9B59B6", fill_type="solid")
    police_blanche = Font(bold=True, color="FFFFFF", size=11)
    
    for col in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=col)
        valeur = str(cell.value) if cell.value else ""
        
        if valeur == "ID_Partie":
            cell.fill = bleu
            cell.font = police_blanche
        elif valeur.startswith("Freq_") or valeur == "Frequence_echange":
            cell.fill = rouge  # Rouge vif pour toutes les fréquences
            cell.font = police_blanche
        elif valeur.startswith("C") and ("_X" in valeur or "_Y" in valeur):
            cell.fill = vert
            cell.font = police_blanche
        elif valeur == "Sequence_SGF":
            cell.fill = jaune
            cell.font = police_blanche
        elif valeur == "Coups_constitues":
            cell.fill = orange
            cell.font = police_blanche
        elif valeur == "Zone":
            cell.fill = violet
            cell.font = police_blanche
        elif valeur == "Initiateur":
            cell.fill = bleu
            cell.font = police_blanche


def exporter_resultats(compteur_echanges, stats_corpus, df_longueurs, dossier, echanges_contexte, nom="analyse_go.xlsx", params=None):
    """
    Exporte les résultats dans un fichier Excel.
    """
    print("  Generation du fichier Excel...")
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, nom)
    
    freq_positions = calculer_frequences_positions(echanges_contexte)
    freq_zone = calculer_frequence_zone(echanges_contexte)
    
    # ========== FEUILLE SYNTHESE ==========
    synthese = []
    total_parties = stats_corpus.get('fichiers_analysables', 0)
    victoires_noir = stats_corpus.get('victoires_noir', 0)
    victoires_blanc = stats_corpus.get('victoires_blanc', 0)
    
    synthese.append({'Indicateur': 'Total parties analysees', 'Valeur': total_parties})
    synthese.append({'Indicateur': 'Victoires Noir', 'Valeur': f"{victoires_noir} ({victoires_noir/max(1,total_parties)*100:.1f}%)"})
    synthese.append({'Indicateur': 'Victoires Blanc', 'Valeur': f"{victoires_blanc} ({victoires_blanc/max(1,total_parties)*100:.1f}%)"})
    synthese.append({'Indicateur': 'Komi moyen', 'Valeur': stats_corpus.get('komi_moyen', '?')})
    synthese.append({'Indicateur': 'Coups moyen par partie', 'Valeur': stats_corpus.get('coups_moyen', '?')})
    
    if params:
        synthese.append({'Indicateur': 'Coups analyses par partie', 'Valeur': params.get('nb_coups', '?')})
        synthese.append({'Indicateur': 'Longueur de l\'echange', 'Valeur': params.get('longueur', '?')})
        synthese.append({'Indicateur': 'Rayon max (Chebyshev)', 'Valeur': params.get('rayon', '?')})
        synthese.append({'Indicateur': 'Chevauchement autorise', 'Valeur': 'Oui' if params.get('chevauchement') else 'Non'})
    
    synthese.append({'Indicateur': 'Total echanges detectes', 'Valeur': sum(compteur_echanges.values())})
    synthese.append({'Indicateur': 'Echanges uniques', 'Valeur': len(compteur_echanges)})
    
    for zone, freq in freq_zone.most_common():
        synthese.append({'Indicateur': f'Zone: {zone}', 'Valeur': freq})
    
    df_synthese = pd.DataFrame(synthese)
    
    # ========== FEUILLE TOP_ECHANGES ==========
    lignes_echanges = []
    
    echange_occurrences = {}
    for info in echanges_contexte:
        echange = info['echange']
        if echange not in echange_occurrences:
            echange_occurrences[echange] = []
        echange_occurrences[echange].append({
            'partie_id': info['partie_id'],
            'coup_debut': info['coup_debut'],
            'initiateur': info['couleurs'][0]
        })
    
    for echange, occs in echange_occurrences.items():
        freq = compteur_echanges[echange]
        
        for occ in occs:
            partie_id = occ['partie_id']
            initiateur = occ['initiateur']
            coup_debut = occ['coup_debut']
            
            longueur = len(echange)
            coups_constitues = " → ".join([f"c{coup_debut + i}" for i in range(longueur)])
            coups_sgf = [c[1:] for c in echange]
            sequence_sgf = " → ".join(coups_sgf)
            coords = extraire_coordonnees(echange)
            
            ligne = {
                'ID_Partie': partie_id,
                'Initiateur': initiateur,
                'Coups_constitues': coups_constitues,
                'Sequence_SGF': sequence_sgf,
                'Frequence_echange': freq
            }
            
            for i in range(1, longueur + 1):
                if i <= len(coords):
                    x, y = coords[i-1]
                    ligne[f'C{i}_X'] = x if x >= 0 else ""
                    ligne[f'C{i}_Y'] = y if y >= 0 else ""
                    if x >= 0 and y >= 0:
                        ligne[f'Freq_C{i}'] = freq_positions.get((i, x, y), 0)
                    else:
                        ligne[f'Freq_C{i}'] = ""
                else:
                    ligne[f'C{i}_X'] = ""
                    ligne[f'C{i}_Y'] = ""
                    ligne[f'Freq_C{i}'] = ""
            
            zone = get_zone(coords[0][0], coords[0][1]) if coords and coords[0][0] >= 0 else "?"
            ligne['Zone'] = zone
            
            lignes_echanges.append(ligne)
    
    df_echanges = pd.DataFrame(lignes_echanges) if lignes_echanges else None
    
    # ========== CREATION DE L'EXCEL ==========
    try:
        with pd.ExcelWriter(chemin, engine='openpyxl') as writer:
            df_synthese.to_excel(writer, sheet_name='SYNTHESE', index=False)
            if df_echanges is not None and len(df_echanges) > 0:
                df_echanges.to_excel(writer, sheet_name='TOP_ECHANGES', index=False)
            if df_longueurs is not None and len(df_longueurs) > 0:
                df_longueurs.to_excel(writer, sheet_name='LONGUEURS', index=False)
        
        if OPENPYXL_AVAILABLE:
            wb = load_workbook(chemin)
            entete = PatternFill(start_color="2E7D32", end_color="2E7D32", fill_type="solid")
            police = Font(bold=True, color="FFFFFF", size=11)
            bordure = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
            
            if 'TOP_ECHANGES' in wb.sheetnames:
                ws = wb['TOP_ECHANGES']
                
                appliquer_couleurs_en_tete(ws)
                
                for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=ws.max_column):
                    for cell in row:
                        cell.border = bordure
                
                ajuster_largeurs_colonnes(ws)
                ws.auto_filter.ref = ws.dimensions
            
            for sheet in ['SYNTHESE', 'LONGUEURS']:
                if sheet in wb.sheetnames:
                    ws = wb[sheet]
                    for cell in ws[1]:
                        cell.fill = entete
                        cell.font = police
                        cell.alignment = Alignment(horizontal='center')
                        cell.border = bordure
                    ajuster_largeurs_colonnes(ws)
                    ws.auto_filter.ref = ws.dimensions
            
            wb.save(chemin)
        
        print(f"\n  Fichier Excel : {chemin}")
        return chemin
        
    except Exception as e:
        print(f"\n  Erreur : {e}")
        return None


if __name__ == "__main__":
    print("Ce module est utilise par main.py")