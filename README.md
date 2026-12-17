# Exercices d'Optimisation

Exemples de résolution de problèmes d'optimisation en Python :
**MIP** (Programmation Linéaire en Nombres Entiers), **CP en satisfaction**
(Programmation par Contraintes, sans objectif) et **CP en optimisation**
(contraintes + `minimize`/`maximize`), avec des solveurs open source et IBM CPLEX.

> **À retenir** : la CP « pure » ne maximise ni ne minimise rien : elle cherche les
> solutions qui respectent les contraintes. Dès qu'on ajoute un objectif
> (`minimize` / `maximize`), elle devient un problème d'optimisation.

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

#### `_test_cp_enum.py` — CP satisfaction avec IBM CP Optimizer
Énumération de toutes les solutions CP (`docplex.cp`, `all_diff`, `V0 > V1`), **sans objectif** :
3 solutions pour 3 variables dans [1..3].

- **Solveur** : IBM CP Optimizer (via `docplex.cp`)
- **Lancement** : `python _test_cp_enum.py`

#### `zoocpo_bus.py` — CP optimisation (problème des bus)
Modèle inspiré de [`zoocpo.py`](https://github.com/AlexFleischerParis/zoodocplex/blob/master/zoocpo.py) d'AlexFleischerParis : transporter 300 passagers avec des bus
de 40 places (500 €) et de 30 places (400 €), en **minimisant** le coût.

- **Solveur** : IBM CP Optimizer (via `docplex.cp`)
- **Lancement** : `python zoocpo_bus.py`

```
6 bus de 40 places, 2 bus de 30 places, coût = 3800 €
```

#### `solve_transport.py` — Transport (MIP)
Problème de transport en **MIP** : 3 entrepôts (offres 30, 40, 50), 3 clients (demandes 25, 35, 40),
matrice de coûts unitaires, coût total **minimisé**. C'est le même cas que l'onglet Transport
(cas équilibré), sans Flask.

- **Solveur** : IBM CPLEX (via `docplex.mp`)
- **Lancement** : `python solve_transport.py`

```
Statut : OPTIMAL_SOLUTION
Coût total minimum : 375 EUR
Routes actives : 5
```

#### `cpo_setup.py` — configuration automatique de CP Optimizer
`pip install cplex` installe `cpoptimizer.exe` dans le dossier `Scripts` de Python, qui n'est
pas toujours dans le `PATH`. Ce module le localise et le déclare à `docplex.cp` à l'import.

---

### App web Flask (`start.bat` → http://localhost:5001)

#### `app_cplex.py` — Flask + IBM CPLEX

![Page d'accueil de l'app](docs/screenshots/00-accueil.png)

Interface web avec 4 onglets :

| Onglet | Route | Description |
|---|---|---|
| 📊 MIP | `POST /solve` | Maximiser profit (Produit A/B) avec N contraintes dynamiques |
| 🧩 CP satisfaction | `POST /solve-cp` | Énumérer toutes les solutions CP (AllDifferent, ordre), sans objectif |
| 🚌 CP optimisation | `POST /solve-cp-opt` | Minimiser le coût d'une flotte de bus (CP Optimizer) |
| 🚚 Transport | `POST /solve-transport` | Minimiser coût de transport sources → destinations |

Résultats de référence (exemples intégrés à l'interface) :

| Onglet | Exemple | Résultat |
|---|---|---|
| MIP | Usine classique (50 € / 40 €) | A = 0, B = 10, profit 400 € |
| MIP | Boulangerie (30 € / 45 €) | A = 2, B = 8, profit 420 € |
| MIP | Électronique (120 € / 80 €) | A = 6, B = 5, profit 1120 € |
| CP satisfaction | 3 variables [1..3], ordre V0 < V1 | 3 solutions |
| CP satisfaction | 4 variables [1..4], deux paires d'ordre | 6 solutions |
| CP satisfaction | 4 variables [0..3], une paire d'ordre | 12 solutions |
| CP optimisation | Bus 40 / 30 places, 300 passagers | 6 A + 2 B, 3800 € |
| CP optimisation | Petit groupe, 130 passagers | 1 A + 4 B, 1700 € |
| CP optimisation | Grand événement, 1000 passagers | 0 A + 40 B, 12000 € |
| Transport | Cas équilibré | 375 € |
| Transport | Livraison express | 160 € |
| Transport | Distribution régionale | 610 € |

Aperçu des résultats :

| MIP — Usine classique | CP — 4 variables | Transport — Cas équilibré |
|---|---|---|
| ![MIP](docs/screenshots/01-mip-usine-resultats.png) | ![CP](docs/screenshots/05-cp-4vars-resultats.png) | ![Transport](docs/screenshots/06-transport-equilibre-resultats.png) |

📖 **[Guide illustré avec exemples commentés](docs/GUIDE.md)** : paramètres, résultats et
lecture pas à pas de chaque onglet.

📊 **[Présentation PowerPoint](docs/Presentation_exo-optimisation.pptx)** : 10 diapositives qui
expliquent l'application (régénérable avec `python docs\build_presentation.py`).

📄 Une documentation Word (`documentation_solveurs.docx`, 4 problèmes, formulations, exemples
et glossaire) est maintenue à part, hors dépôt, et reste alignée sur ces résultats.

#### Validation des entrées

Les entrées de chaque route sont validées côté serveur. En cas d'entrée invalide,
la réponse est un `400` avec un message en français (`{"error": "..."}`), affiché
dans l'interface.

| Route | Limites |
|---|---|
| `/solve` | 20 contraintes max ; nombres finis, \|valeur\| ≤ 1 000 000 |
| `/solve-cp` | min ≤ max, intervalle ≤ 1000 valeurs, entiers, 30 paires d'ordre max |
| `/solve-cp-opt` | capacités et coûts ≥ 1, passagers ≥ 0 |
| `/solve-transport` | 1 à 10 sources et destinations, offres/demandes ≥ 0, matrice des coûts de dimension sources × destinations |

> L'app écoute sur `127.0.0.1:5001` uniquement et démarre en `debug=True` :
> à désactiver avant tout déploiement. Il n'y a qu'une seule application (port 5001) ;
> l'ancienne version open source sur le port 5000 n'existe plus.

---

## Prérequis

Python 3.10+ recommandé.

```bat
pip install -r requirements.txt
```

> **docplex** fonctionne sans licence CPLEX complète grâce à la
> [Community Edition](https://www.ibm.com/products/ilog-cplex-optimization-studio/cplex-optimizer)
> (limite : 1000 variables × 1000 contraintes — suffisant pour tous ces exemples).
>
> **CP Optimizer** est lancé via `cpoptimizer.exe`, installé par `pip install cplex` et
> repéré automatiquement par `cpo_setup.py`. En Community Edition, CP Optimizer est limité
> aux petits modèles, ce qui suffit ici.

---

## Comparaison des solveurs

| Solveur | Type | Licence | Fichier |
|---|---|---|---|
| PuLP + CBC | MIP | Open source | `optimisation_profit.py` |
| OR-Tools CP-SAT | CP + MIP | Open source (Google) | `ortools_example.py` |
| IBM CPLEX (docplex) | MIP (CPLEX) + CP (CP Optimizer) | Commercial / Community | `app_cplex.py`, `_test_*.py`, `zoocpo_bus.py`, `solve_transport.py` |
