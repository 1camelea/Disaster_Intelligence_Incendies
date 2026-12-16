# DISASTER INTELLIGENCE : risque de détection de feux de forêt au Maroc

**Module :** Intelligence artificielle et machine learning — Master MSD, FST Settat  
**Équipe :** Camelea et Ihssane  
**🌐 Interface interactive en ligne :** [Accéder au tableau de bord](https://1camelea.github.io/Disaster_Intelligence_Incendies/)

---

## OBJECTIF

Estimer, pour chaque province et chaque mois, le risque de détection de feux à partir des données météorologiques (NASA FIRMS + Open-Meteo/ERA5), comparer plusieurs approches de modélisation avec une évaluation rigoureuse et proposer une carte interactive. Il s'agit d'une estimation de risque, et non d'une prévision de la date ou du lieu exact d'un incendie.

---

## RÉSULTATS PRINCIPAUX (test 2024–2025, PR-AUC)

* **Cible y1 (≥ 1 détection) :** Hasard `0,484` | Fréquence par province `0,698` | Régression logistique `0,701` | Forêt aléatoire `0,685` | **Boosting `0,714`**
* **Cible y3 (≥ 3 détections) :** Hasard `0,158` | Fréquence par province `0,408` | **Régression logistique `0,429`** | Forêt aléatoire `0,384` | Boosting `0,403`
* **Cible y5 (≥ 5 détections) :** Hasard `0,065` | Fréquence par province `0,295` | **Régression logistique `0,343`** | Forêt aléatoire `0,294` | Boosting `0,342`

**Synthèse :**
* Le Boosting obtient la meilleure PR-AUC sur `y1`, mais l'écart avec la régression logistique (localisation et mois uniquement) n'est que de `0,013`.
* Au seuil fixé sur 2023, le Boosting ne dépasse pas les modèles de référence en score F1 sur l'ensemble des cibles.
* La localisation et la saisonnalité expliquent l'essentiel du risque ; la météo mensuelle n'apporte qu'un gain marginal.
* Détails complets (précision, rappel, F1) disponibles dans `5_Cartes_et_figures/comparaison_detail_complet.csv`.

---

## STRUCTURE DU DOSSIER

* `0_Cadrage/` : Cahier des charges (PDF) et décisions initiales.
* `1_Bibliographie/` : Documentation FIRMS, références météo et articles scientifiques.
* `2_Donnees/` : `brutes/` (non modifiées, exclues de Git), `meteo/`, `nettoyees/` (sorties des scripts) et `fond_de_carte/`.
* `3_Notebooks/` : Notebooks d'analyse et de modélisation à exécuter dans l'ordre.
* `4_Modeles_sauvegardes/` : Métriques, hyperparamètres retenus et prédictions.
* `5_Cartes_et_figures/` : Cartes, graphiques et tableaux destinés au rapport et à la soutenance.
* `6_Rapport/` : Rapport final et support de présentation.
* `7_Comptes_rendus/` : Suivi quotidien de l'avancement.
* `8_Interface/` : Script de génération (`build_interface.py`) et page HTML autonome de l'interface.
* `index.html` : Page d'accueil déployée sur GitHub Pages.
* `Suivi_avancement.csv` : Suivi des tâches, responsables, durées et statuts.

---

## ORDRE D'EXÉCUTION DES NOTEBOOKS

1. `01_FIRMS_nettoyage` : Nettoyage FIRMS, jointure spatiale par province, création des cibles et baselines *(Camelea)*.
2. `02_meteo_ihssane` : Collecte météo journalière par province et agrégation mensuelle *(Ihssane)*.
3. `03_fusion_variables` : Fusion météo/cible et ingénierie des variables explicatives *(Ihssane)*.
4. `04_modeles` : Entraînement (forêt aléatoire, boosting), choix du seuil et prédictions 2023–2025 *(Ihssane)*.
5. `05_modeles_evaluation` : Protocole d'évaluation et analyse des performances *(Camelea)*.
6. `06_carte_risque` : Cartographie des risques par province/mois et profils saisonniers *(Camelea)*.
7. `07_analyse_erreurs` : Étude des fausses alertes et des événements manqués *(Camelea)*.
8. `08_comparaison_modeles` : Synthèse comparative finale *(Camelea)*.

*(Note : les notebooks `02_meteo_collecte`, `03_cible_fusion_variables` et `04_exploration` correspondent à des pistes exploratoires non retenues dans le pipeline final).*

---

## INSTALLATION ET GÉNÉRATION DE L'INTERFACE

```bash
conda create -n feu_maroc python=3.11
conda activate feu_maroc
pip install -r requirements.txt

# Régénérer l'interface interactive :
python 8_Interface/build_interface.py
cp 8_Interface/index.html index.html
```

---

## DONNÉES ET SOURCES

* **NASA FIRMS :** Détections de points chauds satellitaires (à télécharger avec un compte Earthdata sur le portail [NASA FIRMS Download](https://firms.modaps.eosdis.nasa.gov/download/) et à placer dans `2_Donnees/brutes/`).
* **Open-Meteo (réanalyse ERA5) :** Historique météorologique au centroïde de chaque province (novembre 2011 à décembre 2025).
* **Fond de carte :** Découpage administratif de niveau 2 du Maroc (69 provinces).

---

## MÉTHODE EN BREF

* **Granularité :** Une observation par province et par mois (69 provinces, février 2012 à décembre 2025).
* **Cibles :** `y1` (≥ 1 détection), `y3` (≥ 3 détections) et `y5` (≥ 5 détections) après filtrage.
* **Variables (13) :** Météo mensuelle, cumuls de précipitations décalés, anomalie thermique, saison, latitude et longitude.
* **Validation temporelle :** Entraînement jusqu'en 2022, validation en 2023, test final sur 2024–2025.
* **Métriques :** PR-AUC, rappel, précision et score F1 (seuil calibré sur 2023 par maximisation du F1).

---

## LIMITES

* Évaluation basée sur un unique entraînement et 24 mois de test : les écarts restent indicatifs.
* Une détection thermique satellite ne correspond pas systématiquement à un incendie de forêt confirmé.
* La réanalyse ERA5 est extraite uniquement au centroïde géographique de chaque province.
* Le filtrage des sources industrielles porte sur l'ensemble de la série historique (légère fuite de données).
* Le modèle évalue un risque conditionnel à la météo observée et ne constitue pas un outil de prévision opérationnelle.

---

## RÈGLES DE TRAVAIL

* **Intégrité des données :** Ne jamais modifier `2_Donnees/brutes/` ; exporter tous les traitements dans `2_Donnees/nettoyees/`.
* **Collaboration Git :** Toujours dupliquer le notebook d'un binôme avant d'y apporter des modifications.
* **Suivi :** Actualiser `Suivi_avancement.csv` et rédiger un point court dans `7_Comptes_rendus/` à chaque séance.
* **Citations :** Mentionner systématiquement les sources (FIRMS, ERA5, limites administratives) dans le rapport.
