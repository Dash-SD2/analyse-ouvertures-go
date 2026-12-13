"""
=============================================================
  statistiques_corpus.py  —  STATISTIQUES AVEC NETTOYAGE
=============================================================
"""

import re
import os
from collections import Counter


def nettoyer_niveau(niveau_brut):
    """
    Nettoie et standardise un niveau de joueur.
    
    Exemples :
        "9p"       → "9p"
        "9p, Okan" → "9p"
        "Okan"     → "inconnu"
        "Tengen"   → "titre"
        "7p, Okan" → "7p"
        ""         → "inconnu"
    
    Retourne :
        str : niveau standardisé
    """
    if not niveau_brut or niveau_brut == "":
        return "inconnu"
    
    niveau_brut = niveau_brut.strip()
    
    # Pattern pour reconnaître un niveau Go standard
    # Exemples : 9p, 7p, 5d, 3d, 1k, 2k, 30k, 1d
    # p = professionnel (pro), d = dan, k = kyu
    match = re.match(r'^(\d+)(p|d|k)(?:\s*[,;]|$)', niveau_brut, re.IGNORECASE)
    if match:
        niveau = match.group(1) + match.group(2).lower()
        return niveau
    
    # Reconnaissance des titres (ex: Tengen, Meijin, Okan, Kisei, Honinbo, etc.)
    titres = ['tengen', 'meijin', 'okan', 'kisei', 'honinbo', 'gosei', 'jūdan']
    if niveau_brut.lower() in titres:
        return "titre"
    
    # Si c'est juste un nom (lettres uniquement)
    if re.match(r'^[A-Za-z]+$', niveau_brut):
        return "inconnu"
    
    # Autres cas
    return "autre"


def extraire_metadonnees_sgf(contenu_texte):
    """
    Extrait les métadonnées d'un fichier SGF avec nettoyage des niveaux.
    """
    metadonnees = {
        'resultat': None,
        'vainqueur': None,
        'niveau_noir_brut': None,
        'niveau_noir_propre': None,
        'niveau_blanc_brut': None,
        'niveau_blanc_propre': None,
        'komi': None,
        'date': None,
        'joueur_noir': None,
        'joueur_blanc': None,
        'nb_coups': 0
    }
    
    # Extraction du résultat
    result_match = re.search(r'RE\[([^\]]+)\]', contenu_texte)
    if result_match:
        resultat_brut = result_match.group(1).lower()
        metadonnees['resultat'] = resultat_brut
        
        if 'black' in resultat_brut or 'b+' in resultat_brut or 'b wins' in resultat_brut:
            metadonnees['vainqueur'] = 'B'
        elif 'white' in resultat_brut or 'w+' in resultat_brut or 'w wins' in resultat_brut:
            metadonnees['vainqueur'] = 'W'
    
    # Niveau des joueurs (BR = Black Rank, WR = White Rank)
    br_match = re.search(r'BR\[([^\]]+)\]', contenu_texte)
    if br_match:
        niveau_brut = br_match.group(1)
        metadonnees['niveau_noir_brut'] = niveau_brut
        metadonnees['niveau_noir_propre'] = nettoyer_niveau(niveau_brut)
    
    wr_match = re.search(r'WR\[([^\]]+)\]', contenu_texte)
    if wr_match:
        niveau_brut = wr_match.group(1)
        metadonnees['niveau_blanc_brut'] = niveau_brut
        metadonnees['niveau_blanc_propre'] = nettoyer_niveau(niveau_brut)
    
    # Komi
    km_match = re.search(r'KM\[([^\]]+)\]', contenu_texte)
    if km_match:
        try:
            metadonnees['komi'] = float(km_match.group(1))
        except ValueError:
            metadonnees['komi'] = km_match.group(1)
    
    # Date
    dt_match = re.search(r'DT\[([^\]]+)\]', contenu_texte)
    if dt_match:
        metadonnees['date'] = dt_match.group(1)
    
    # Noms des joueurs
    pb_match = re.search(r'PB\[([^\]]+)\]', contenu_texte)
    if pb_match:
        metadonnees['joueur_noir'] = pb_match.group(1)
    
    pw_match = re.search(r'PW\[([^\]]+)\]', contenu_texte)
    if pw_match:
        metadonnees['joueur_blanc'] = pw_match.group(1)
    
    # Nombre de coups
    coups = re.findall(r';[BW]\[[a-z]{2}\]', contenu_texte)
    metadonnees['nb_coups'] = len(coups)
    
    return metadonnees


def analyser_corpus(chemins_sgf, lecture_fonction):
    """
    Analyse l'ensemble du corpus avec nettoyage des données.
    """
    stats = {
        'total_fichiers': len(chemins_sgf),
        'fichiers_analysables': 0,
        'victoires_noir': 0,
        'victoires_blanc': 0,
        'resultats_inconnus': 0,
        'niveaux_noir_brut': Counter(),      # valeurs brutes (pour debug)
        'niveaux_noir_propre': Counter(),    # valeurs nettoyées
        'niveaux_blanc_brut': Counter(),
        'niveaux_blanc_propre': Counter(),
        'komi_moyen': 0,
        'komi_liste': [],
        'coups_moyen': 0,
        'coups_par_partie': [],
        'joueurs_noir': Counter(),
        'joueurs_blanc': Counter(),
        'parties_par_date': Counter(),
        'doublons_potentiels': []
    }
    
    komi_total = 0
    nb_komi = 0
    coups_total = 0
    
    empreintes_vues = {}
    
    for chemin in chemins_sgf:
        contenu = lecture_fonction(chemin)
        if contenu is None:
            continue
        
        stats['fichiers_analysables'] += 1
        metadonnees = extraire_metadonnees_sgf(contenu)
        
        # Détection des doublons
        import hashlib
        empreinte = hashlib.md5(contenu.encode('utf-8')).hexdigest()
        if empreinte in empreintes_vues:
            stats['doublons_potentiels'].append({
                'original': empreintes_vues[empreinte],
                'doublon': chemin
            })
        else:
            empreintes_vues[empreinte] = chemin
        
        # Victoires
        if metadonnees['vainqueur'] == 'B':
            stats['victoires_noir'] += 1
        elif metadonnees['vainqueur'] == 'W':
            stats['victoires_blanc'] += 1
        else:
            stats['resultats_inconnus'] += 1
        
        # Niveaux (bruts et propres)
        if metadonnees['niveau_noir_brut']:
            stats['niveaux_noir_brut'][metadonnees['niveau_noir_brut']] += 1
        if metadonnees['niveau_noir_propre']:
            stats['niveaux_noir_propre'][metadonnees['niveau_noir_propre']] += 1
        if metadonnees['niveau_blanc_brut']:
            stats['niveaux_blanc_brut'][metadonnees['niveau_blanc_brut']] += 1
        if metadonnees['niveau_blanc_propre']:
            stats['niveaux_blanc_propre'][metadonnees['niveau_blanc_propre']] += 1
        
        # Komi
        if metadonnees['komi'] is not None and isinstance(metadonnees['komi'], (int, float)):
            komi_total += metadonnees['komi']
            nb_komi += 1
            stats['komi_liste'].append(metadonnees['komi'])
        
        # Nombre de coups
        if metadonnees['nb_coups'] > 0:
            coups_total += metadonnees['nb_coups']
            stats['coups_par_partie'].append(metadonnees['nb_coups'])
        
        # Joueurs
        if metadonnees['joueur_noir']:
            stats['joueurs_noir'][metadonnees['joueur_noir']] += 1
        if metadonnees['joueur_blanc']:
            stats['joueurs_blanc'][metadonnees['joueur_blanc']] += 1
        
        # Date
        if metadonnees['date']:
            annee_match = re.search(r'(\d{4})', metadonnees['date'])
            if annee_match:
                stats['parties_par_date'][annee_match.group(1)] += 1
    
    if nb_komi > 0:
        stats['komi_moyen'] = komi_total / nb_komi
    
    if stats['fichiers_analysables'] > 0:
        stats['coups_moyen'] = coups_total / stats['fichiers_analysables']
    
    return stats


def exporter_statistiques_csv(stats, chemin_sortie):
    """
    Exporte les statistiques nettoyées en CSV.
    """
    import csv
    
    # Fichier 1 : Statistiques globales
    chemin_global = os.path.join(chemin_sortie, 'corpus_stats.csv')
    with open(chemin_global, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['metrique', 'valeur'])
        writer.writerow(['total_fichiers', stats['total_fichiers']])
        writer.writerow(['fichiers_analysables', stats['fichiers_analysables']])
        writer.writerow(['victoires_noir', stats['victoires_noir']])
        writer.writerow(['victoires_blanc', stats['victoires_blanc']])
        writer.writerow(['resultats_inconnus', stats['resultats_inconnus']])
        writer.writerow(['pourcentage_victoire_noir', f"{stats['victoires_noir']/max(1,stats['fichiers_analysables'])*100:.1f}%"])
        writer.writerow(['komi_moyen', f"{stats['komi_moyen']:.1f}"])
        writer.writerow(['coups_moyen', f"{stats['coups_moyen']:.0f}"])
        writer.writerow(['nb_doublons_detectes', len(stats['doublons_potentiels'])])
    
    # Fichier 2 : Niveaux Noir (PROPRES = nettoyés)
    chemin_niveaux_noir = os.path.join(chemin_sortie, 'repartition_niveaux_noir.csv')
    with open(chemin_niveaux_noir, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['niveau', 'nb_parties', 'pourcentage'])
        total = stats['fichiers_analysables']
        for niveau, count in stats['niveaux_noir_propre'].most_common():
            pct = count / total * 100
            writer.writerow([niveau, count, f"{pct:.1f}%"])
    
    # Fichier 2b : Niveaux Noir (BRUTS - pour voir les anomalies)
    chemin_niveaux_noir_brut = os.path.join(chemin_sortie, 'repartition_niveaux_noir_bruts.csv')
    with open(chemin_niveaux_noir_brut, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['niveau_brut', 'nb_parties', 'apres_nettoyage'])
        for niveau, count in stats['niveaux_noir_brut'].most_common():
            propre = nettoyer_niveau(niveau)
            writer.writerow([niveau, count, propre])
    
    # Fichier 3 : Niveaux Blanc (PROPRES)
    chemin_niveaux_blanc = os.path.join(chemin_sortie, 'repartition_niveaux_blanc.csv')
    with open(chemin_niveaux_blanc, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['niveau', 'nb_parties', 'pourcentage'])
        total = stats['fichiers_analysables']
        for niveau, count in stats['niveaux_blanc_propre'].most_common():
            pct = count / total * 100
            writer.writerow([niveau, count, f"{pct:.1f}%"])
    
    # Fichier 4 : Distribution des longueurs
    chemin_longueurs = os.path.join(chemin_sortie, 'distribution_longueurs.csv')
    with open(chemin_longueurs, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(['nb_coups', 'nb_parties'])
        longueur_counts = Counter(stats['coups_par_partie'])
        for nb_coups in sorted(longueur_counts.keys()):
            writer.writerow([nb_coups, longueur_counts[nb_coups]])
    
    print(f"\n  Statistiques corpus exportées :")
    print(f"    - {stats['fichiers_analysables']} parties analysables")
    print(f"    - Niveaux uniques après nettoyage : {len(stats['niveaux_noir_propre'])}")


def afficher_resume_corpus(stats):
    """
    Affiche un résumé dans la console avec les données nettoyées.
    """
    print("\n" + "=" * 60)
    print("  STATISTIQUES DU CORPUS (APRÈS NETTOYAGE)")
    print("=" * 60)
    print(f"\n  Fichiers trouvés      : {stats['total_fichiers']}")
    print(f"  Parties analysables   : {stats['fichiers_analysables']}")
    
    if stats['fichiers_analysables'] > 0:
        print(f"\n  Victoires Noir        : {stats['victoires_noir']} ({stats['victoires_noir']/stats['fichiers_analysables']*100:.1f}%)")
        print(f"  Victoires Blanc       : {stats['victoires_blanc']} ({stats['victoires_blanc']/stats['fichiers_analysables']*100:.1f}%)")
        print(f"  Résultats inconnus    : {stats['resultats_inconnus']}")
        
        print(f"\n  Niveaux Noir (après nettoyage) :")
        for niveau, count in stats['niveaux_noir_propre'].most_common(5):
            print(f"    - {niveau} : {count} parties")
        
        # Avertissement si des niveaux bruts suspects existent
        bruts_suspects = [k for k in stats['niveaux_noir_brut'].keys() 
                          if nettoyer_niveau(k) not in ['inconnu', 'titre', 'autre'] 
                          and k != nettoyer_niveau(k)]
        if bruts_suspects:
            print(f"\n  ⚠️  Données brutes non standardisées détectées :")
            for brut in bruts_suspects[:3]:
                print(f"      - '{brut}' → nettoyé en '{nettoyer_niveau(brut)}'")
        
        if stats['doublons_potentiels']:
            print(f"\n  ⚠️  {len(stats['doublons_potentiels'])} doublons détectés")