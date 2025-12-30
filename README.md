# 📊 Outil de Priorisation - Accompagnement des Élèves

Un tableau de bord interactif développé avec Streamlit pour aider les conseillers pédagogiques à identifier et prioriser les élèves nécessitant un accompagnement personnalisé.

## 🎯 Objectif

Cet outil analyse les données académiques et comportementales des élèves pour générer un score de risque et établir des priorités d'intervention basées sur des données objectives.

## ✨ Fonctionnalités

### 📈 Vue d'ensemble
- Métriques clés en temps réel (nombre d'élèves, cas critiques, notes moyennes)
- Identification rapide des élèves en difficulté

### 🎯 Matrice de Priorisation
- Visualisation interactive croisant score de risque et notes
- 4 niveaux de priorité :
  - 🔴 **CRITIQUE** : Note < 10 et score risque ≥ 3
  - 🟠 **HAUTE** : Note < 12 et score risque ≥ 2
  - 🟡 **MOYENNE** : Note < 14 ou score risque ≥ 4
  - 🟢 **FAIBLE** : Élèves autonomes

### 📊 Analyses détaillées
- **Facteurs de risque** : Absences, temps d'étude, échecs antérieurs, alcool
- **Distribution des notes** : Histogramme avec moyenne
- **Effet du soutien** : Impact du soutien scolaire et familial
- **Comportements & contexte** : Santé, activités, relations familiales, éducation parentale

### 🔍 Filtres avancés
- Plage de notes
- Score de risque minimum
- Niveaux de priorité

### 💾 Export de données
- Liste complète des élèves (CSV)
- Rapport des cas critiques (TXT)

## 🛠️ Installation

### Prérequis
- Python 3.8+
- pip

### Étapes d'installation

1. Cloner le dépôt :
```bash
git clone https://github.com/votre-username/outil-priorisation-eleves.git
cd outil-priorisation-eleves
```

2. Créer un environnement virtuel (recommandé) :
```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

3. Installer les dépendances :
```bash
pip install -r requirements.txt
```

## 🚀 Utilisation

### Lancer l'application
```bash
streamlit run visualisation.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse `http://localhost:8501`

### Utiliser vos propres données

1. Préparez un fichier CSV avec les colonnes suivantes :
   - `StudentID` : Identifiant unique de l'élève
   - `sex` : Genre (M/F)
   - `age` : Âge
   - `absences` : Nombre d'absences
   - `studytime` : Temps d'étude hebdomadaire (1-4)
   - `Walc` : Consommation d'alcool weekend (1-5)
   - `Dalc` : Consommation d'alcool quotidienne (1-5)
   - `failures` : Nombre d'échecs antérieurs
   - `health` : État de santé (1-5)
   - `schoolsup` : Soutien scolaire (yes/no)
   - `famsup` : Soutien familial (yes/no)
   - `paid` : Cours payants (yes/no)
   - `activities` : Activités extrascolaires (yes/no)
   - `famrel` : Qualité relations familiales (1-5)
   - `Medu` : Éducation de la mère (0-4)
   - `romantic` : En relation (yes/no)
   - `FinalGrade` : Note finale (/20)

2. Chargez votre fichier via le bouton "Charger un fichier CSV" dans la barre latérale

### Mode démo

Si aucun fichier n'est chargé, l'application génère automatiquement un jeu de données de démonstration avec 200 élèves fictifs.

## 📊 Calcul du Score de Risque

Le score de risque (0-5) est calculé en fonction de 5 facteurs :

1. **Absences élevées** (+1 point) : Au-dessus du 75e percentile
2. **Temps d'étude insuffisant** (+1 point) : ≤ 1h/semaine
3. **Consommation d'alcool élevée** (+1 point) : Score ≥ 4
4. **Échecs antérieurs** (+1 point) : Au moins 1 échec
5. **Santé faible** (+1 point) : Score ≤ 2

## 📦 Dépendances

- `streamlit` : Interface web interactive
- `pandas` : Manipulation de données
- `numpy` : Calculs numériques
- `plotly` : Visualisations interactives

Voir `requirements.txt` pour les versions spécifiques.

## 🤝 Contribution

Les contributions sont les bienvenues ! N'hésitez pas à :

1. Fork le projet
2. Créer une branche (`git checkout -b feature/amelioration`)
3. Commit vos changements (`git commit -m 'Ajout d'une fonctionnalité'`)
4. Push vers la branche (`git push origin feature/amelioration`)
5. Ouvrir une Pull Request

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 👥 Auteurs

Développé pour le Ministério da Educação

## 📧 Contact

Pour toute question ou suggestion, n'hésitez pas à ouvrir une issue sur GitHub.

---

**Note** : Cet outil est conçu comme aide à la décision. Les décisions finales concernant l'accompagnement des élèves doivent toujours être prises par des professionnels qualifiés en tenant compte du contexte individuel de chaque élève.
