"""
=============================================================
  geometrie.py  —  MODULE 4 : GEOMETRIE DU GOBAN
=============================================================

Ce module gère tout ce qui touche aux positions sur le goban :
  - convertir une position SGF ("pd") en coordonnées (x, y)
  - calculer la distance entre deux positions

Il ne lit aucun fichier et ne fait aucune regex.
C'est un module de calcul pur, utilisé par paires.py.

LE SYSTÈME DE COORDONNÉES SGF :
  Dans le format SGF, chaque case est codée par 2 lettres.
  La 1ère lettre = colonne (axe horizontal, de gauche à droite)
  La 2ème lettre = ligne   (axe vertical,   de haut en bas)

  'a' = 0,  'b' = 1,  'c' = 2,  ...  's' = 18

  Exemples :
    'aa' -> coin supérieur gauche  (0, 0)
    'ss' -> coin inférieur droit   (18, 18)
    'pd' -> (15, 3)   (position courante pour le 1er coup noir)

Fonctions exposées :
  - sgf_vers_coordonnees(position_sgf)    -> tuple | None
  - distance_chebyshev(position1, position2) -> int | None
=============================================================
"""

from config import TAILLE_GOBAN  # taille du goban importée depuis config.py


def sgf_vers_coordonnees(position_sgf):
    """
    Convertit une position SGF (2 lettres) en coordonnées (x, y).

    PRINCIPE DE LA CONVERSION :
      ord() retourne le code ASCII d'un caractère.
        ord('a') = 97
        ord('b') = 98
        ord('p') = 112
      En soustrayant ord('a'), on obtient la position à partir de 0 :
        ord('a') - ord('a') = 0
        ord('b') - ord('a') = 1
        ord('p') - ord('a') = 15

    Exemple complet pour 'pd' :
      x = ord('p') - ord('a') = 112 - 97 = 15  (colonne 15)
      y = ord('d') - ord('a') = 100 - 97 = 3   (ligne 3)
      Résultat : (15, 3)

    Paramètre :
        position_sgf (str) : position à 2 lettres, ex: 'pd', 'dp', 'qq'

    Retourne :
        tuple (x, y) : coordonnées entières sur le goban
        None         : si la position est invalide ou hors goban
    """
    # Vérification : une position SGF a toujours exactement 2 caractères
    if len(position_sgf) != 2:
        return None

    x = ord(position_sgf[0]) - ord('a')  # colonne (axe horizontal)
    y = ord(position_sgf[1]) - ord('a')  # ligne   (axe vertical)

    # Vérification que la case est bien sur le goban
    # Les coordonnées valides vont de 0 à TAILLE_GOBAN-1 (soit 0 à 18)
    if 0 <= x < TAILLE_GOBAN and 0 <= y < TAILLE_GOBAN:
        return (x, y)

    return None  # position hors goban (ex: 'tt' = passe, valeur 19)


def distance_chebyshev(position1, position2):
    """
    Calcule la distance de Chebyshev entre deux positions SGF.

    QU'EST-CE QUE LA DISTANCE DE CHEBYSHEV ?
      C'est le nombre minimum de déplacements de "roi" (aux échecs)
      pour aller d'une case à une autre.
      Formule : max( |x1-x2| , |y1-y2| )

      Elle vaut 1 pour toutes les cases adjacentes (y compris diagonales).
      Elle couvre donc les 3 types de proximité sur le goban :
        - horizontal  (même ligne)
        - vertical    (même colonne)
        - diagonal

    Exemple :
      position1 = 'pd' -> (15, 3)
      position2 = 'qe' -> (16, 4)
      dx = |15 - 16| = 1
      dy = |3  - 4 | = 1
      distance = max(1, 1) = 1  -> cases adjacentes en diagonale

    Autre exemple :
      position1 = 'de' -> (3, 4)
      position2 = 'ce' -> (2, 4)
      dx = |3 - 2| = 1
      dy = |4 - 4| = 0
      distance = max(1, 0) = 1  -> cases adjacentes horizontalement

    Paramètres :
        position1 (str) : 1ère position SGF, ex: 'pd'
        position2 (str) : 2ème position SGF, ex: 'qe'

    Retourne :
        int  : distance de Chebyshev entre les deux cases
        None : si une des positions est invalide
    """
    coord1 = sgf_vers_coordonnees(position1)
    coord2 = sgf_vers_coordonnees(position2)

    # Si une des conversions a échoué, on ne peut pas calculer
    if coord1 is None or coord2 is None:
        return None

    dx = abs(coord1[0] - coord2[0])  # écart horizontal  (abs = valeur absolue)
    dy = abs(coord1[1] - coord2[1])  # écart vertical

    return max(dx, dy)
