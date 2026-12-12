# Simulation d'un environement économique

## Variable : 
    - personnes (besoins de Maslow se chevauchant)
    - foyers
    - entreprises
    - États

## Lancement
```bash
pip install -r requirements.txt

python main.py # Lancement de la simulation dans une fenêtre en temps réel

python main.py --headless --months 120 --csv out_data/out.csv # Creation de données de simulation dans out_data/out.csv
```
    

## Données
`data/default.json` : fichier à éditer pour ajuster vos données de simulation:
     - États
     - entreprises
     - types de foyers
     - personnes extra

- Lancer avec ses propres données: 
```bash
python main.py --config votre_fichier.json
```
Les champs inconnus sont conservés dans `extra` de chaque entité.

## Structure
    sim
    |__models.py      entités (Person, Household, Firm, State)
    |__needs.py modèle des besoins (Peut être remplacer par un autre modèle que celui defini de base)
    |__engine.py boucle mensuelle des revenus, consommation, ventes, emploi, prix, finances publiques.
    |__viz.py affichage de la simulation avec matplotlib


- Données de simulation: `out_data` fichier `.cvs` de sortie
