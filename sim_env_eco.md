# Simulation d'un environement économique

## Architecture
	//
	|---py version | Version python du projet
	|---data
	|   |---default.json   | données par defaut
	|---out_data           
	|   |---donnes_de_simulation_generer.csv  | données de simulation generé en sortie
	|---sim
	|   |---engine.py | moteur de simulation incluant une boucle mensuelle
	|   |---models.py | entités (Person, Household, Firm, State)
	|   |---needs.py  | modèle des besoins
	|   |---viz.py     | Rendu Graphique
	|---main.py  | Programme principale
	|---README.md | Instruction et documentation pour la version Py
	|---requirements.txt | requis
	|---web_version | Version web du projet
	|   |---sim_env_eco.html # fichier web
	|___sim_env_eco.md



## General

### Categories: (modifiez les données JSON ou les curseurs puis observer l'évolution des états)
- Personnes
- foyers
- entreprises
- États interconnectés.
- 1 ticks = 1 mois
- Vitesse 8/s Impôt revenu Impôt société Allocations
#### Variables:
	- Production et revenus des ménages
	- Chômage et pauvreté
	- Prix par secteur
	- Finances de l'État
	- Inégalités (Gini des revenus)
	- Inspecteur d'entités
	- Données (JSON extensible)

#### Details:
	- Barre pleine : niveau atteint 
	- Barre pâle : poids du besoin dans la satisfaction.


### A noter:
	Le modèle pour cette simulation prends en compte les besoins(dit de Maslow) primaires , cependant contrairement à la théorie de base qui classent les besoins de façon pyramidale (de haut en bas), ici nous considererons que les besoins se chevauchent (une personne n'attends pas d'avoir un besoin pleinement complet avant de chercher à en satisfaire un autre.

	Exemple: on attends pas d'avoir totalement satisfait Nos bésoins physiologique avant d'essayer de satisfaire le besoin de sécurité)


# Versions:

## Version WEB:

- Tout tient en un seul fichier html à ouvrir dans un navigateur
- Ajustez les valeurs de vitesse, impôt revenu, impot société, Allocations
- Ajoutez(modifier) des valeurs dans la section donnée en bas de page


## Version Py

### Lancement
```bash
pip install -r requirements.txt
python main.py
python main.py --headless --months 120 --csv out.csv
```

### Données
	...
*NB*: Pour plus de details consulter les fichiers `Readme.md` de chaque dossier

