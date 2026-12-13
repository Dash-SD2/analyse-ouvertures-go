================================================================================
RAPPORT DES MODIFICATIONS V.1
================================================================================
AUTEUR : Corantin
DATE : Juin 2026
PROJET : Analyse de parties de Go
AIDE ASSISTE PAR I.A 

================================================================================
LISTE DES MODIFICATIONS APPORTEES
================================================================================

--------------------------------------------------------------------------------
1. PASSAGE DU FORMAT TXT AU FORMAT CSV
--------------------------------------------------------------------------------

MODIFICATION :
Les resultats qui etaient generes en .txt sont desormais produits en .csv.

RAISON :
Le format txt n'est pas exploitable par Excel et Power BI. Le format CSV
permet une ouverture directe dans ces outils avec une structure en colonnes.

IMPACT :
Tous les fichiers de sortie sont maintenant au format CSV, lisibles par
n'importe quel tableur.

--------------------------------------------------------------------------------
2. AJOUT D'UN SCRIPT D'INSTALLATION (CLIQUEZ-MOI.bat)
--------------------------------------------------------------------------------

MODIFICATION :
Creation d'un fichier CLIQUEZ-MOI.bat a la racine du projet.

RAISON :
L'utilisateur ne doit pas avoir a installer manuellement les dependances.
Le script se charge de tout.

FONCTIONNEMENT :
- Verifie la presence de Python
- Installe pandas, openpyxl et matplotlib
- Lance le programme principal

IMPACT :
L'installation est desormais automatique et sans intervention.

--------------------------------------------------------------------------------
3. REORGANISATION DES DONNEES GEOGRAPHIQUES
--------------------------------------------------------------------------------

MODIFICATION :
Ajout d'un systeme de coordonnees pour chaque coup et d'une classification
par zones sur le goban.

DETAILS :
- Conversion des positions SGF (ex: "pd") en coordonnees numeriques (x,y)
- Decoupage du goban en 9 zones :
  * Haut Gauche, Haut Centre, Haut Droit
  * Centre Gauche, Centre, Centre Droit
  * Bas Gauche, Bas Centre, Bas Droit
- Stockage des coordonnees x,y pour chacun des 6 coups de chaque echange

RAISON :
Les positions en format SGF ne sont pas exploitables pour des calculs
geometriques ou des visualisations (heatmaps, trajectoires).

IMPACT :
Les donnees sont maintenant pretes pour :
- Des heatmaps des zones les plus jouees
- Des analyses de trajectoire des coups
- Du filtrage par zone dans Power BI
- Des calculs de distance entre coups

--------------------------------------------------------------------------------
4. SUPPRESSION DES FICHIERS INTERMEDIAIRES
--------------------------------------------------------------------------------

MODIFICATION :
Le programme ne genere plus qu'un seul fichier Excel final.

RAISON :
Auparavant, une dizaine de fichiers CSV etaient crees, ce qui rendait
l'exploitation des resultats confuse.

IMPACT :
Un seul fichier "analyse_go.xlsx" contenant tous les resultats.

--------------------------------------------------------------------------------
5. AJOUT D'UNE COLONNE ZONE DANS LE CLASSEMENT
--------------------------------------------------------------------------------

MODIFICATION :
Ajout d'une colonne "Zone" dans l'onglet TOP_ECHANGES.

RAISON :
Savoir rapidement dans quelle region du goban se joue chaque sequence.

IMPACT :
Filtrage possible par zone directement dans Excel ou Power BI.

--------------------------------------------------------------------------------
6. CORRECTION DE L'AUTO-INSTALLATION (ENVIRONNEMENT UV)
--------------------------------------------------------------------------------

MODIFICATION :
Ajout de l'option --break-system-packages dans la commande pip.

RAISON :
L'environnement Python "uv" bloquait l'installation avec l'erreur
"externally-managed-environment".

IMPACT :
L'installation fonctionne quel que soit l'environnement Python.

================================================================================
RAPPORT DES MODIFICATIONS V.2
================================================================================
AUTEUR : Corantin
DATE : Juin 2026
PROJET : Analyse de parties de Go
Aide assisté par I.A

================================================================================
LISTE DES MODIFICATIONS APPORTEES
================================================================================

--------------------------------------------------------------------------------
1. REFONTE COMPLETE DE L'ARCHITECTURE DU CLASSEUR EXCEL
--------------------------------------------------------------------------------

MODIFICATION :
Refonte totale de la structure du fichier de sortie. L'ancien tableur était
bien construit mais sa structure biaisait les résultats obtenus, ce que j'ai
découvert lors de la phase de visualisation.

NOUVELLE STRUCTURE :
- Un seul classeur Excel avec 3 onglets : SYNTHESE, TOP_ECHANGES, LONGUEURS
- Onglet SYNTHESE : indicateurs clés, paramètres utilisateur, fréquences des zones
- Onglet TOP_ECHANGES : classement détaillé des séquences avec ID_Partie,
  initiateur, coups constitutifs, coordonnées, fréquences individuelles
- Onglet LONGUEURS : distribution des longueurs de parties

--------------------------------------------------------------------------------
2. AJOUT D'UN IDENTIFIANT DE PARTIE ET DE COUPS CONSTITUTIFS
--------------------------------------------------------------------------------

MODIFICATION :
Chaque échange est désormais associé à un ID_Partie (numéro de la partie)
et à la liste des coups constitutifs (ex: c12 → c13 → ... → c17).

--------------------------------------------------------------------------------
3. AJOUT DES FREQUENCES INDIVIDUELLES PAR POSITION
--------------------------------------------------------------------------------

MODIFICATION :
Ajout des colonnes Freq_C1 à Freq_C6 indiquant combien de fois chaque
position (x,y) apparaît pour chaque numéro de coup dans l'ensemble du corpus.

--------------------------------------------------------------------------------
4. AJOUT DE LA SOMME DES FREQUENCES PAR ZONE
--------------------------------------------------------------------------------

MODIFICATION :
Ajout d'un récapitulatif des zones dans l'onglet SYNTHESE avec leur
fréquence d'apparition (ex: Zone: Haut Droit → 308, Zone: Haut Gauche → 265).

--------------------------------------------------------------------------------
5. PARAMETRES INTERACTIFS A L'EXECUTION
--------------------------------------------------------------------------------

MODIFICATION :
Le programme demande désormais à l'utilisateur le nombre de coups à analyser,
la longueur de l'échange et le rayon max. Ces paramètres sont enregistrés
dans l'onglet SYNTHESE.

--------------------------------------------------------------------------------
6. GENERATION DE DEUX VERSIONS D'EXCEL
--------------------------------------------------------------------------------

MODIFICATION :
Le programme génère deux fichiers Excel en une seule exécution :
- analyse_go_chvmt.xlsx (avec chevauchement)
- analyse_go_sans_chvmt.xlsx (sans chevauchement)

--------------------------------------------------------------------------------
7. MISE EN FORME PROFESSIONNELLE DE L'EXCEL
--------------------------------------------------------------------------------

MODIFICATION :
- Coloration différenciée des en-têtes
- Ajustement automatique des largeurs de colonnes
- Ajout d'autofiltres (menus déroulants) sur toutes les colonnes
- Bordures sur toutes les cellules

--------------------------------------------------------------------------------
8. RENOMMAGE DE LA COLONNE "PREMIER_JOUEUR" EN "INITIATEUR"
--------------------------------------------------------------------------------

MODIFICATION :
La colonne indiquant qui commence l'échange s'appelle désormais "Initiateur".

--------------------------------------------------------------------------------
9. REFONTE DE L'EXTRACTION DES DONNEES
--------------------------------------------------------------------------------

MODIFICATION :
- Ajout de la fonction extraire_liste_coups dans extraction.py
- Modification de echanges.py pour gérer le paramètre chevauchement
- Ajout des métadonnées (partie_id, coup_debut, initiateur) dans le contexte
  des échanges

--------------------------------------------------------------------------------
10. AJOUT D'UN SCRIPT D'INSTALLATION AUTOMATIQUE
--------------------------------------------------------------------------------

MODIFICATION :
Création d'un fichier CLIQUEZ-MOI.bat à la racine du projet.

--------------------------------------------------------------------------------
11. CORRECTION DE L'AUTO-INSTALLATION (ENVIRONNEMENT UV)
--------------------------------------------------------------------------------

MODIFICATION :
Ajout de l'option --break-system-packages dans la commande pip pour
contourner l'environnement Python "uv".

================================================================================
RESUME DES FICHIERS CONCERNES
================================================================================

FICHIERS MODIFIES :
- main.py
- export_complet.py
- echanges.py
- extraction.py
- config.py

FICHIERS CREES :
- CLIQUEZ-MOI.bat
- RAPPORT-DE-MODIF.md

FICHIERS GENERES :
- analyse_go_chvmt.xlsx
- analyse_go_sans_chvmt.xlsx

================================================================================
CORANTIN - Juin 2026
================================================================================