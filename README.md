# ⚫⚪ Analyse des ouvertures au jeu de go

> Faire émerger automatiquement, **par la donnée**, les séquences tactiques que les joueurs professionnels répètent en début de partie.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.x-150458?logo=pandas)
![Power BI](https://img.shields.io/badge/Power%20BI-ready-F2C811?logo=powerbi&logoColor=black)
![Projet](https://img.shields.io/badge/SAE%202.06-BUT%20SD-informational)

Projet tutoré (SAE 2.06) du BUT Science des Données, IUT Clermont Auvergne, site d'Aurillac, 2025-2026.

---

## 🎯 Le problème

Les parties de go professionnelles sont enregistrées au format **SGF** (Smart Game Format). Sur un corpus de plusieurs dizaines de parties, peut-on **détecter les enchaînements de coups qui reviennent** dans l'ouverture (*fuseki*) et savoir **où ils se jouent** sur le plateau ?

## 💡 Ce que fait l'outil

1. **Collecte** les fichiers `.sgf` et élimine les doublons grâce à une **empreinte MD5**.
2. **Analyse le corpus** : résultat de chaque partie, niveau des joueurs, komi et longueur des parties.
3. **Extrait les N premiers coups** de chaque partie (50 par défaut, valeur paramétrable).
4. **Détecte les « échanges »**, c'est-à-dire des séquences de 4 à 6 coups qui remplissent trois conditions :
   - alternance stricte Noir / Blanc ;
   - proximité spatiale : tous les coups tiennent dans un rayon donné, mesuré par la **distance de Chebyshev** ;
   - connexion stratégique entre les coups.
5. Compare **deux méthodes de comptage** : une fenêtre glissante qui autorise le chevauchement des séquences, et des blocs disjoints qui l'interdisent.
6. **Exporte deux classeurs Excel mis en forme** (filtres automatiques, couleurs, colonnes ajustées) avec les zones du plateau (Haut Gauche, Centre, etc.), directement exploitables dans **Power BI**.

## 🧱 Architecture

```
analyse-ouvertures-go/
├── main.py                  # Orchestration + saisie interactive des paramètres
├── config.py                # Tous les paramètres au même endroit
├── lecture.py               # Lecture des SGF + déduplication MD5
├── extraction.py            # Extraction des coups
├── geometrie.py             # Coordonnées SGF → grille, distance de Chebyshev, zones du goban
├── echanges.py              # Détection des séquences locales (fenêtre glissante)
├── statistiques_corpus.py   # Statistiques globales du corpus
├── export_complet.py        # Export Excel formaté (openpyxl)
├── normalisation_donnees.py # Préparation des données pour la visualisation
├── conversion_csv_v2.py     # Conversion CSV (version précédente de l'export)
├── CLICK-ME-FOR-DEPENDANCIES.bat  # Installation automatique des dépendances + lancement
├── RAPPORT-DE-MODIF.md      # Journal des évolutions du code
└── requirements.txt
```

## ▶️ Lancer le projet

```bash
pip install -r requirements.txt
# placer les fichiers .sgf dans un dossier data/
python main.py
```

Sous Windows, il suffit de double-cliquer sur `CLICK-ME-FOR-DEPENDANCIES.bat`.

**Exemple de résultat :**

| Rang | Fréquence | Zone | Séquence |
|---|---|---|---|
| 1 | 4 / 99 parties | Haut Droit | B[pc] → W[pb] → B[ob] → W[qb] → B[oc] → W[re] |

## 🔁 Ce que j'ai appris, et ce que je referais autrement

- **Rendre un outil utilisable par d'autres** : documentation, script d'installation, paramètres configurables et sortie prête à analyser.
- **Repérer soi-même un biais** : en visualisant les résultats dans Power BI, j'ai constaté que la première structure du classeur faussait l'interprétation. J'ai donc **refait l'architecture** (voir `RAPPORT-DE-MODIF.md`).
- **À refaire** : je validerais le format de sortie sur des données réelles avant de construire tout le pipeline, et j'ajouterais une **carte de chaleur du goban** générée directement en Python.

## 🛠️ Stack

Python · pandas · openpyxl · matplotlib · Power BI · hachage MD5 · fenêtre glissante · distance de Chebyshev

---

👤 **Jean-Cédric Lallé** · Étudiant en BUT Science des Données · [LinkedIn](https://www.linkedin.com/in/[ton-identifiant])
