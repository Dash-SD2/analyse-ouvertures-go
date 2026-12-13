"""
=============================================================
  extraction.py  —  MODULE 3 : EXTRACTION DES COUPS
=============================================================

Ce module transforme le texte brut d'un fichier SGF en une
séquence de coups propre et limitée aux N premiers coups.

Un fichier SGF complet contient énormément d'informations :
  - métadonnées (joueurs, date, niveau, commentaires...)
  - tous les coups de la partie (parfois 200+)
  - des variations, des annotations...

On ne veut garder QUE les coups joués, et seulement les N premiers.

FORMAT D'UN COUP SGF :
  ;B[pd]  ->  noir (B=Black) joue à la position "pd"
  ;W[dp]  ->  blanc (W=White) joue à la position "dp"

Fonctions exposées :
  - extraire_coups_sgf(contenu_texte, nb_coups) -> str | None
=============================================================
"""

import re  # module d'expressions régulières (recherche de motifs dans du texte)

from config import NB_COUPS  # valeur par défaut importée depuis config.py


def extraire_coups_sgf(contenu_texte, nb_coups=NB_COUPS):
    """
    Extrait les N premiers coups d'un texte SGF et les
    reformate en une séquence SGF minimale.

    FONCTIONNEMENT DE LA REGEX :
      On utilise re.findall() avec le motif r';[BW]\[[a-z]{2}\]'
      Ce motif cherche exactement la structure d'un coup :

        ;         le début d'un coup SGF
        [BW]      une lettre : B (noir) ou W (blanc)
        \[        un crochet ouvrant  (le \ est obligatoire car [ est
                  un caractère spécial en regex)
        [a-z]{2}  exactement 2 lettres minuscules (la case du goban)
        \]        un crochet fermant

      Exemples de correspondances : ;B[pd]  ;W[dp]  ;B[pp]
      Ce que la regex REJETTE : ;B[]  ;B[tt] (passe)  ;AE[pd] (autre)

    Paramètres :
        contenu_texte (str) : texte brut du fichier SGF
        nb_coups      (int) : nombre de coups à conserver (défaut : NB_COUPS)

    Retourne :
        str  : séquence SGF compacte, ex: "(;;B[pd];W[dp];B[pp]...)"
        None : si aucun coup valide n'a été trouvé dans le texte
    """
    # re.findall() retourne une liste de tous les morceaux correspondant au motif
    # Exemple de résultat : [';B[pd]', ';W[dp]', ';B[pp]', ';W[dd]', ...]
    tous_les_coups = re.findall(r';[BW]\[[a-z]{2}\]', contenu_texte)

    if not tous_les_coups:
        return None  # fichier sans coups reconnaissables

    # On ne garde que les nb_coups premiers éléments de la liste
    # La notation [:nb_coups] s'appelle un "slice" (découpe de liste)
    coups_selectionnes = tous_les_coups[:nb_coups]

    # "".join(liste) colle tous les éléments d'une liste sans séparateur
    # Résultat : "(;;B[pd];W[dp];B[pp]...)"
    return "(;" + "".join(coups_selectionnes) + ")"
def extraire_liste_coups(contenu_texte, nb_coups=100):
    """
    Extrait les N premiers coups d'un fichier SGF et retourne une liste.
    
    Paramètres :
        contenu_texte (str) : texte brut du fichier SGF
        nb_coups (int) : nombre de coups à extraire
    
    Retourne :
        list : liste des coups au format 'B[pd]' ou 'W[dp]'
    """
    tous_les_coups = re.findall(r';[BW]\[[a-z]{2}\]', contenu_texte)
    return tous_les_coups[:nb_coups]