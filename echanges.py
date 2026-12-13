"""
=============================================================
  echanges.py  —  EXTRACTION DES ÉCHANGES AVEC CHEVAUCHEMENT
=============================================================
"""

import re
from collections import Counter
from geometrie import sgf_vers_coordonnees, distance_chebyshev


def verifier_alternance(serie_couleurs):
    """Vérifie si les couleurs alternent correctement."""
    if len(serie_couleurs) < 2:
        return True
    for i in range(1, len(serie_couleurs)):
        if serie_couleurs[i] == serie_couleurs[i-1]:
            return False
    return True


def est_echange_local(positions, rayon_max):
    """Vérifie si tous les coups sont dans une zone locale."""
    coords = []
    for pos in positions:
        c = sgf_vers_coordonnees(pos)
        if c is None:
            return False
        coords.append(c)
    
    if not coords:
        return False
    
    cx = sum(x for x, y in coords) / len(coords)
    cy = sum(y for x, y in coords) / len(coords)
    
    rayon = max(max(abs(x - cx), abs(y - cy)) for x, y in coords)
    return rayon <= rayon_max


def est_connecte_strategiquement(positions, couleurs):
    """Vérifie que l'échange a un sens stratégique."""
    if len(positions) < 2:
        return True
    
    pos_noir1 = positions[0]
    pos_blanc1 = positions[1]
    dist1 = distance_chebyshev(pos_noir1, pos_blanc1)
    if dist1 is None or dist1 > 4:
        return False
    
    positions_noir = [positions[i] for i, c in enumerate(couleurs) if c == 'B']
    for i in range(1, len(positions_noir)):
        dist = distance_chebyshev(positions_noir[i-1], positions_noir[i])
        if dist is None or dist > 6:
            return False
    
    return True


def calculer_metriques_echange(positions, couleurs):
    """Calcule des métriques géométriques pour un échange."""
    coords = [sgf_vers_coordonnees(pos) for pos in positions]
    coords = [c for c in coords if c is not None]
    
    if len(coords) < 2:
        return {}
    
    vecteurs = []
    for i in range(1, len(coords)):
        dx = coords[i][0] - coords[i-1][0]
        dy = coords[i][1] - coords[i-1][1]
        vecteurs.append((dx, dy))
    
    distances_nb = []
    for i in range(0, len(coords)-1, 2):
        if i+1 < len(coords):
            dist = max(abs(coords[i][0] - coords[i+1][0]), abs(coords[i][1] - coords[i+1][1]))
            distances_nb.append(dist)
    
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    
    return {
        'distance_moyenne_noir_blanc': sum(distances_nb) / len(distances_nb) if distances_nb else 0,
        'etendue_x': max(xs) - min(xs),
        'etendue_y': max(ys) - min(ys),
        'centre_x': sum(xs) / len(xs),
        'centre_y': sum(ys) / len(ys),
        'vecteurs_deplacement': vecteurs,
        'nb_coups': len(coords)
    }


def extraire_echanges_locaux(
    liste_sequences_sgf,
    longueur_echange=6,
    rayon_max=4,
    nb_premiers_coups=100,
    chevauchement=True
):
    """
    Extrait les échanges locaux.
    
    Paramètres :
        chevauchement (bool) : 
            - True  : fenêtre glissante (début 1,2,3,4...)
            - False : pas de chevauchement (début 1, puis début 1+longueur, etc.)
    """
    compteur_echanges = Counter()
    echanges_uniques = set()
    echanges_avec_contexte = []
    
    for partie_id, sequence in enumerate(liste_sequences_sgf, start=1):
        # Extraction des coups
        coups = re.findall(r';([BW])\[([a-z]{2})\]', sequence)
        coups = coups[:nb_premiers_coups]
        
        if len(coups) < longueur_echange:
            continue
        
        if chevauchement:
            # Fenêtre glissante (avec chevauchement)
            idx = 0
            while idx <= len(coups) - longueur_echange:
                fenetre = coups[idx : idx + longueur_echange]
                
                couleurs = [c for c, pos in fenetre]
                positions = [pos for c, pos in fenetre]
                
                if verifier_alternance(couleurs) and est_echange_local(positions, rayon_max):
                    echange_tuple = tuple(f";{c}[{p}]" for c, p in fenetre)
                    compteur_echanges[echange_tuple] += 1
                    echanges_uniques.add(echange_tuple)
                    
                    echanges_avec_contexte.append({
                        'partie_id': partie_id,
                        'coup_debut': idx + 1,
                        'echange': echange_tuple,
                        'couleurs': couleurs,
                        'positions': positions
                    })
                
                idx += 1
        else:
            # Sans chevauchement (saut de longueur_echange)
            idx = 0
            while idx <= len(coups) - longueur_echange:
                fenetre = coups[idx : idx + longueur_echange]
                
                couleurs = [c for c, pos in fenetre]
                positions = [pos for c, pos in fenetre]
                
                if verifier_alternance(couleurs) and est_echange_local(positions, rayon_max):
                    echange_tuple = tuple(f";{c}[{p}]" for c, p in fenetre)
                    compteur_echanges[echange_tuple] += 1
                    echanges_uniques.add(echange_tuple)
                    
                    echanges_avec_contexte.append({
                        'partie_id': partie_id,
                        'coup_debut': idx + 1,
                        'echange': echange_tuple,
                        'couleurs': couleurs,
                        'positions': positions
                    })
                
                # Sauter la longueur de l'échange pour éviter le chevauchement
                idx += longueur_echange
    
    return compteur_echanges, list(echanges_uniques), echanges_avec_contexte


def classer_echanges_par_type(compteur_echanges, seuil_frequence=10):
    """Classe les échanges par type (approche, extension, invasion, defense)."""
    types_echanges = {
        'approche': [],
        'extension': [],
        'invasion': [],
        'defense': [],
        'tenuki': []
    }
    return types_echanges