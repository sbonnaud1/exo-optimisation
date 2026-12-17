# Exercices d'Optimisation

Exemples de résolution de problèmes d'optimisation en Python :
**MIP** (Programmation Linéaire en Nombres Entiers) et **CP** (Programmation par Contraintes),
avec des solveurs open source et IBM CPLEX.

---

## Lancement rapide

| Script | Commande | Description |
|---|---|---|
| `run_pulp.bat` | double-clic | MIP avec PuLP/CBC (open source) |
| `start.bat` | double-clic | App Flask CPLEX sur http://localhost:5001 |

---

## Fichiers

### Scripts autonomes (résultat console)

#### `optimisation_profit.py` — MIP avec PuLP + CBC
Maximiser le profit d'une entreprise fabriquant deux produits sous contraintes de ressources.

- **Solveur** : CBC (COIN-OR, open source, embarqué dans PuLP)
- **Type** : MIP — Programmation Linéaire en Nombres Entiers
- **Lancement** : `run_pulp.bat` ou `python optimisation_profit.py`

```
Produire 0.0 unités de Produit A
Produire 10.0 unités de Produit B
Profit Maximum = 400.0 €
```

#### `ortools_example.py` — CP avec OR-Tools CP-SAT
Trouver toutes les affectations entières de variables satisfaisant des contraintes logiques.

- **Solveur** : CP-SAT (Google OR-Tools, open source)
- **Type** : CP — Programmation par Contraintes
- **Lancement** : `python ortools_example.py`

```
Solution trouvée :
X = 3
Y = 1
Z = 2
```
(Plusieurs solutions sont valides ; le solveur en renvoie une.)

#### `_test_cplex.py` — MIP avec IBM CPLEX (docplex)
Même problème que PuLP mais résolu avec le solveur IBM CPLEX.

- **Solveur** : IBM CPLEX 22.2 (Community Edition)
- **Lancement** : `python _test_cplex.py`

#### `_test_cp_enum.py` — CP énumération avec IBM CPLEX
Énumération de toutes les solutions CP via coupes d'exclusion itératives sur CPLEX MIP.

- **Solveur** : IBM CPLEX 22.2 (Community Edition)
- **Lancement** : `python _test_cp_enum.py`

---

### App web Flask (`start.bat` → http://localhost:5001)

#### `app_cplex.py` — Flask + IBM CPLEX

![Page d'accueil de l'app](docs/screenshots/00-accueil.png)

Interface web avec 3 onglets :

| Onglet | Route | Description |
|---|---|---|
| 📊 MIP | `POST /solve` | Maximiser profit (Produit A/B) avec N contraintes dynamiques |
| 🧩 CP | `POST /solve-cp` | Énumérer toutes les solutions CP (AllDifferent, ordre) |
| 🚚 Transport | `POST /solve-transport` | Minimiser coût de transport sources → destinations |

Aperçu des résultats (exemples intégrés à l'interface) :

| MIP — Usine classique | CP — 4 variables | Transport — Cas équilibré |
|---|---|---|
| ![MIP](docs/screenshots/01-mip-usine-resultats.png) | ![CP](docs/screenshots/05-cp-4vars-resultats.png) | ![Transport](docs/screenshots/06-transport-equilibre-resultats.png) |

📖 **[Guide illustré avec exemples commentés](docs/GUIDE.md)** : paramètres, résultats et
lecture pas à pas de chaque onglet.

#### Validation des entrées

Les entrées de chaque route sont validées côté serveur. En cas d'entrée invalide,
la réponse est un `400` avec un message en français (`{"error": "..."}`), affiché
dans l'interface.

| Route | Limites |
|---|---|
| `/solve` | 20 contraintes max ; nombres finis, \|valeur\| ≤ 1 000 000 |
| `/solve-cp` | min ≤ max, intervalle ≤ 1000 valeurs, entiers, 30 paires d'ordre max |
| `/solve-transport` | 1 à 10 sources et destinations, offres/demandes ≥ 0, matrice des coûts de dimension sources × destinations |

> L'app écoute sur `127.0.0.1:5001` uniquement et démarre en `debug=True` :
> à désactiver avant tout déploiement.

---

## Prérequis

Python 3.10+ recommandé.

```bat
pip install -r requirements.txt
```

> **docplex** fonctionne sans licence CPLEX complète grâce à la
> [Community Edition](https://www.ibm.com/products/ilog-cplex-optimization-studio/cplex-optimizer)
> (limite : 1000 variables × 1000 contraintes — suffisant pour tous ces exemples).

---

## Comparaison des solveurs

| Solveur | Type | Licence | Fichier |
|---|---|---|---|
| PuLP + CBC | MIP | Open source | `optimisation_profit.py` |
| OR-Tools CP-SAT | CP + MIP | Open source (Google) | `ortools_example.py` |
| IBM CPLEX (docplex) | MIP + CP | Commercial / Community | `app_cplex.py`, `_test_*.py` |
