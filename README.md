# DISASTER INTELLIGENCE : risque de détection de feux de forêt au Maroc

Module : Intelligence artificielle et machine learning, Master MSD, FST Settat
Équipe : Camelea et Ihssane

## OBJECTIF
Estimer, pour chaque province et chaque mois, le risque de détection de feux à partir de la météo (NASA FIRMS + Open-Meteo/ERA5), comparer plusieurs modèles avec une évaluation rigoureuse et présenter une carte de risque. Il s'agit d'une estimation de risque, pas d'une prévision de la date ou du lieu d'un incendie.

## RÉSULTATS PRINCIPAUX (test 2024-2025, PR-AUC)

| Cible | Hasard | Fréquence par province | Régression logistique | Forêt aléatoire | Boosting |
|---|---|---|---|---|---|
| y1 (au moins 1 détection) | 0,484 | 0,698 | 0,701 | 0,685 | 0,714 |
| y3 (au moins 3) | 0,158 | 0,408 | 0,429 | 0,384 | 0,403 |
| y5 (au moins 5) | 0,065 | 0,295 | 0,343 | 0,294 | 0,342 |

- Le boosting a la meilleure PR-AUC sur y1, mais l'écart avec la régression logistique (province + mois, sans météo) n'est que de 0,013.
- Au seuil choisi sur 2023, le boosting ne dépasse les références en F1 sur aucune cible.
- Savoir où et quand explique l'essentiel du risque ; la météo du mois ajoute peu.
- Détail (précision, rappel, F1) : `5_Cartes_et_figures/comparaison_detail_complet.csv`.

## STRUCTURE DU DOSSIER
- 0_Cadrage : Cahier des charges (PDF) et décisions de départ
- 1_Bibliographie : Documentation FIRMS, sources météo, articles utiles
- 2_Donnees : brutes/ (jamais modifiées, non versionnées), meteo/, nettoyees/ (résultats de nos scripts), fond_de_carte/
- 3_Notebooks : Un notebook par étape, à exécuter dans l'ordre ci-dessous
- 4_Modeles_sauvegardes : Métriques, paramètres retenus et prédictions
- 5_Cartes_et_figures : Cartes, graphiques et tableaux pour le rapport et la présentation
- 6_Rapport : Rapport et présentation
- 7_Comptes_rendus : Point rapide quotidien (modèle fourni)
- Suivi_avancement.csv : Tâches, responsables, durées prévues, statut

## ORDRE D'EXÉCUTION DES NOTEBOOKS
1. 01_FIRMS_nettoyage : nettoyage FIRMS, rattachement aux provinces, cible, modèles de référence (Camelea)
2. 02_meteo_ihssane : météo journalière par province, agrégation mensuelle (Ihssane)
3. 03_fusion_variables : fusion météo et cible, variables explicatives (Ihssane)
4. 04_modeles : forêt aléatoire, boosting, seuil, prédictions 2023-2025 (Ihssane)
5. 05_modeles_evaluation : cadre d'évaluation et résultats (Camelea)
6. 06_carte_risque : carte de risque par province et par mois, courbe saisonnière (Camelea)
7. 07_analyse_erreurs : fausses alertes et feux manqués (Camelea)
8. 08_comparaison_modeles : tableau de comparaison final (Camelea)

Les notebooks 02_meteo_collecte, 03_cible_fusion_variables et 04_exploration sont des modèles de départ non utilisés.

## INSTALLATION
    conda create -n feu_maroc python=3.11
    conda activate feu_maroc
    pip install -r requirements.txt

## DONNÉES ET SOURCES
- NASA FIRMS : détections de points chauds. Archive à télécharger sur https://firms.modaps.eosdis.nasa.gov/download/ (compte Earthdata), à placer dans 2_Donnees/brutes/ (fichier non versionné car lourd).
- Open-Meteo, API historique (réanalyse ERA5) : météo au centroïde de chaque province, novembre 2011 à décembre 2025.
- Fond de carte : limites administratives de niveau 2 du Maroc. Source : à compléter.

## MÉTHODE EN BREF
- Une ligne par province et par mois (69 provinces, février 2012 à décembre 2025).
- Cible y1 : au moins une détection FIRMS (après filtrage) dans la province pendant le mois. y3 et y5 : au moins 3 et 5 détections.
- 13 variables : météo du mois, précipitations décalées, anomalie de température, saison, latitude et longitude.
- Découpage temporel strict : entraînement jusqu'en 2022, validation en 2023, test en 2024-2025.
- Métriques pour événements rares : PR-AUC, rappel, précision, F1. Seuil choisi sur 2023 (F1 maximal), appliqué tel quel au test.

## LIMITES
- Un seul entraînement par modèle et 24 mois de test : écarts indicatifs.
- Une détection satellite est un point chaud, pas forcément un feu de forêt confirmé.
- ERA5 est une réanalyse ; la météo est prise au centroïde de la province.
- Le filtre des sources industrielles utilise toute la période, test compris : fuite légère.
- Estimation à partir de la météo observée, pas une prévision.

## RÈGLES DE TRAVAIL
- Données brutes : on ne les modifie jamais. Tout nettoyage se fait par un notebook, et le résultat va dans 2_Donnees/nettoyees.
- Ne pas écraser le travail de l'autre : si on modifie un notebook de l'autre, on en fait d'abord une copie.
- Mettre à jour Suivi_avancement.csv à la fin de chaque session (statut et heures réelles).
- Point de 10 minutes chaque jour, noté dans 7_Comptes_rendus.
- Citer les sources des données (NASA FIRMS, source météo, fond de carte) dans le rapport.