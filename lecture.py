"""
=============================================================
  lecture.py  —  MODULE 2 : LECTURE DES FICHIERS SGF
=============================================================

Ce module s'occupe de tout ce qui touche au disque dur :
  - lister les fichiers .sgf d'un dossier (sans doublons)
  - lire le contenu texte d'un fichier SGF

Il ne fait aucun calcul sur le contenu des parties.
C'est le module suivant (extraction.py) qui s'en charge.

Fonctions exposées :
  - lister_sgf_uniques(dossier)  -> list[str]
  - lire_contenu_sgf(chemin)     -> str | None
=============================================================
"""

import os       # pour naviguer dans les dossiers et construire les chemins
import hashlib  # pour calculer les empreintes MD5 des fichiers


def lister_sgf_uniques(dossier):
    """
    Parcourt un dossier (et ses sous-dossiers) pour trouver
    tous les fichiers .sgf, en ignorant les doublons.

    DÉTECTION DES DOUBLONS :
      On calcule l'empreinte MD5 de chaque fichier (une sorte
      d'empreinte digitale du contenu). Si deux fichiers ont
      la même empreinte, ils sont identiques : on ignore le second.

      On utilise hashlib.md5() et non hash() de Python, car
      hash() donne un résultat différent à chaque lancement
      du programme (ce qui ferait croire que tout est unique).

    EXPLORATION RÉCURSIVE :
      os.walk() descend dans tous les sous-dossiers automatiquement.
      À chaque niveau, il fournit un tuple :
        (repertoire, sous_dossiers, fichiers)
      On n'utilise que le 1er et le 3e élément.

    Paramètre :
        dossier (str) : chemin absolu du dossier à explorer

    Retourne :
        list[str] : chemins absolus des fichiers .sgf uniques
    """
    empreintes_vues = set()  # MD5 déjà rencontrés (set = pas de doublons)
    chemins_uniques = []     # chemins des fichiers retenus

    # Vérification préalable : le dossier existe-t-il ?
    if not os.path.isdir(dossier):
        print(f"  ERREUR : dossier introuvable")
        print(f"  Chemin vérifié : {dossier}")
        print(f"  Modifiez DOSSIER_SGF dans config.py")
        return []

    for repertoire, _, fichiers in os.walk(dossier):
        for nom_fichier in fichiers:

            # On ignore tout ce qui n'est pas un .sgf
            # .lower() gère les extensions en majuscules (.SGF)
            if not nom_fichier.lower().endswith(".sgf"):
                continue

            # os.path.join() construit le chemin complet de façon portable
            # (gère automatiquement les \ sur Windows et / sur Linux)
            chemin_complet = os.path.join(repertoire, nom_fichier)

            # Lecture binaire ("rb") pour calculer l'empreinte exacte
            # sans risque de problème d'encodage
            try:
                with open(chemin_complet, "rb") as f:
                    contenu_binaire = f.read()
            except Exception as erreur:
                print(f"  Impossible de lire {nom_fichier} : {erreur}")
                continue

            # Calcul de l'empreinte MD5 du contenu
            empreinte = hashlib.md5(contenu_binaire).hexdigest()

            if empreinte in empreintes_vues:
                print(f"  Doublon ignore : {nom_fichier}")
                continue

            # Nouveau fichier : on l'enregistre
            empreintes_vues.add(empreinte)
            chemins_uniques.append(chemin_complet)
            print(f"  Retenu : {nom_fichier}")

    return chemins_uniques


def lire_contenu_sgf(chemin_fichier):
    """
    Lit et retourne le contenu texte d'un fichier SGF.

    GESTION DE L'ENCODAGE :
      Les fichiers texte peuvent être encodés de différentes façons.
      On essaie d'abord UTF-8 (le plus courant aujourd'hui),
      puis latin-1 (utilisé par les anciens logiciels de Go).
      Si les deux échouent, on retourne None.

    Paramètre :
        chemin_fichier (str) : chemin absolu du fichier à lire

    Retourne :
        str  : contenu texte du fichier si la lecture réussit
        None : si le fichier est illisible
    """
    for encodage in ("utf-8", "latin-1"):
        try:
            with open(chemin_fichier, "r", encoding=encodage) as f:
                return f.read()
        except UnicodeDecodeError:
            # Cet encodage ne fonctionne pas, on essaie le suivant
            continue
        except Exception as erreur:
            print(f"  Erreur de lecture : {erreur}")
            return None

    # Si on arrive ici, aucun encodage n'a fonctionné
    print(f"  Impossible de décoder : {os.path.basename(chemin_fichier)}")
    return None
