# Guide de l'application web — captures d'écran et exemples commentés

Ce guide présente les quatre onglets de l'app Flask (`start.bat` → http://localhost:5001)
avec, pour chacun, les paramètres saisis, le résultat obtenu et une lecture commentée.

![Page d'accueil](screenshots/00-accueil.png)

| Onglet | Problème résolu | Route |
|---|---|---|
| [MIP](#1-onglet-mip--maximiser-un-profit) | Maximiser un profit sous contraintes de ressources | `POST /solve` |
| [CP satisfaction](#2-onglet-cp-satisfaction--énumérer-les-solutions-sans-objectif) | Énumérer toutes les solutions d'un problème de contraintes (sans objectif) | `POST /solve-cp` |
| [CP optimisation](#3-onglet-cp-optimisation--minimiser-le-coût-dune-flotte-de-bus) | Minimiser le coût d'une flotte de bus avec CP Optimizer | `POST /solve-cp-opt` |
| [Transport](#4-onglet-transport--minimiser-un-coût) | Minimiser le coût d'acheminement sources → destinations | `POST /solve-transport` |

Chaque onglet propose des boutons **exemples** qui pré-remplissent le formulaire : cliquez sur
un exemple, puis sur le bouton de résolution.

---

## 1. Onglet MIP — maximiser un profit

On fabrique deux produits A et B en **quantités entières**. Chaque produit rapporte un profit
unitaire et consomme des ressources limitées. Le solveur CPLEX cherche les quantités qui
maximisent le profit total sans dépasser aucune ressource.

### Exemple 1 : « Usine classique »

**Paramètres**

![MIP — paramètres de l'usine classique](screenshots/01-mip-usine-parametres.png)

| Élément | Valeur |
|---|---|
| Profit unitaire | A = 50 €, B = 40 € |
| Contrainte « Main d'œuvre » | 3A + 2B ≤ 20 |
| Contrainte « Matières premières » | 4A + 1B ≤ 15 |

Modèle résolu :

```
maximiser    50·A + 40·B
sous         3·A + 2·B ≤ 20     (main d'œuvre)
             4·A + 1·B ≤ 15     (matières premières)
             A, B ≥ 0 entiers
```

**Résultat**

![MIP — résultat de l'usine classique](screenshots/01-mip-usine-resultats.png)

**Lecture commentée**

- **Optimum : A = 0, B = 10, profit = 400 €.** L'usine ne fabrique que B : il rapporte
  40 € pour 2 unités de main d'œuvre (20 €/unité), contre 50 € pour 3 unités (≈ 16,7 €/unité) pour A.
- **Barres de consommation** : la main d'œuvre est utilisée à **20/20** (barre rouge, 100 %) : la
  contrainte est *saturée*, c'est elle qui limite le profit. Les matières premières sont utilisées à
  10/15 (barre bleue) : il reste 5 unités de marge, la contrainte n'est pas active.
- **Graphique de la région admissible** : chaque point entier est une production possible. Le
  point ★ (0, 10) est l'optimum, situé sur la droite de la main d'œuvre.
- **Pourquoi pas le croisement des deux droites ?** Il donne A = 2, B = 7, soit
  50·2 + 40·7 = **380 €** < 400 €. Un point d'angle n'est pas toujours le meilleur.
- **Indicateurs** : temps de résolution ≈ 29 ms, écart (gap) 0 % et 0 nœud explorés : la
  relaxation linéaire donnait déjà une solution entière, CPLEX n'a pas eu à brancher.

### Exemple 2 : « Boulangerie »

Trois contraintes au lieu de deux : on peut en ajouter dynamiquement (jusqu'à 20).

![MIP — résultat de la boulangerie](screenshots/02-mip-boulangerie-resultats.png)

| Élément | Valeur |
|---|---|
| Profit unitaire | A = 30 €, B = 45 € |
| Contrainte « Farine » | 2A + 4B ≤ 36 |
| Contrainte « Four » | 3A + 2B ≤ 24 |
| Contrainte « Personnel » | 1A + 2B ≤ 18 |

**Lecture commentée**

- **Optimum : A = 2, B = 8, profit = 30·2 + 45·8 = 420 €.**
- **Deux contraintes saturées** : Farine **36/36** et Personnel **18/18** (barres rouges).
  Le four est utilisé à 22/24 : il n'est pas limitant.
- Pour augmenter le profit, il faudrait donc agir sur la farine ou le personnel, pas sur
  la capacité du four. C'est l'intérêt de lire les barres : elles désignent les **goulots
  d'étranglement**.

---

## 2. Onglet CP satisfaction — énumérer les solutions (sans objectif)

La programmation par contraintes « pure » ne maximise ni ne minimise rien : il n'y a **aucun
objectif**. Le solveur (IBM CP Optimizer, via `docplex.cp`) cherche **toutes les affectations**
de variables entières qui respectent des contraintes logiques. On choisit le nombre de
variables, leur intervalle de valeurs, une contrainte **AllDifferent** (valeurs toutes
distinctes) et des contraintes d'ordre `Vi > Vj`.

Une solution n'est donc ni meilleure ni moins bonne qu'une autre : elles sont toutes valides.
Pour désigner « la meilleure », il faut ajouter un objectif (voir l'onglet suivant).

### Exemple 1 : « 3 vars [1..3] »

**Paramètres**

![CP — paramètres, 3 variables](screenshots/04-cp-3vars-parametres.png)

- Variables V0, V1, V2 dans [1, 3]
- AllDifferent activé
- Ordre : V0 > V1

**Résultat**

![CP — résultat, 3 variables](screenshots/04-cp-3vars-resultats.png)

**Lecture commentée**

- **3 solutions** : `[3,1,2]`, `[2,1,3]`, `[3,2,1]` (l'ordre de listing peut varier).
- Vérification à la main : AllDifferent sur [1..3] donne 3! = 6 permutations ; la contrainte
  V0 > V1 en garde exactement la moitié, soit **3**.
- Chaque solution est un triplet (V0, V1, V2) : par exemple `[3,1,2]` signifie V0 = 3,
  V1 = 1, V2 = 2.

### Exemple 2 : « 4 vars [1..4] »

**Paramètres**

![CP — paramètres, 4 variables](screenshots/05-cp-4vars-parametres.png)

- Variables V0 à V3 dans [1, 4]
- AllDifferent activé
- Ordre : V0 > V1 et V2 > V3

**Résultat**

![CP — résultat, 4 variables](screenshots/05-cp-4vars-resultats.png)

**Lecture commentée**

- **6 solutions** : `[4,1,3,2]`, `[3,1,4,2]`, `[2,1,4,3]`, `[3,2,4,1]`, `[4,2,3,1]`, `[4,3,2,1]`.
- Vérification : 4! = 24 permutations, chaque contrainte d'ordre divise par 2, donc
  24 / 2 / 2 = **6**.
- **Plus on ajoute de contraintes, moins il reste de solutions.** À l'inverse, supprimer
  une contrainte fait grimper le nombre de solutions.
- **Aucun « meilleur » choix** : les 6 lignes sont équivalentes, le solveur les énumère
  simplement (recherche en profondeur, limitée à 100 solutions).

---

## 3. Onglet CP optimisation — minimiser le coût d'une flotte de bus

Ici la programmation par contraintes reçoit un **objectif** (`minimize`) : c'est ce qui la
transforme en problème d'optimisation. Le modèle est inspiré de `zoocpo.py` d'AlexFleischerParis
(voir [`zoocpo_bus.py`](../zoocpo_bus.py)) : on transporte des passagers avec deux types de bus
de capacités et de coûts différents, au moindre coût.

### Exemple : « Bus 40 / 30 places »

**Paramètres**

![CP optimisation — paramètres](screenshots/08-cpo-bus-parametres.png)

| Élément | Valeur |
|---|---|
| Bus A | 40 places, 500 € |
| Bus B | 30 places, 400 € |
| Passagers à transporter | 300 |

Modèle résolu :

```
minimiser    500·nbA + 400·nbB
sous         40·nbA + 30·nbB ≥ 300
             nbA, nbB entiers dans [0, 1000]
```

**Résultat**

![CP optimisation — résultat](screenshots/08-cpo-bus-resultats.png)

**Lecture commentée**

- **Optimum : 6 bus de 40 places et 2 bus de 30 places, coût minimum = 3 800 €.**
- Vérification : 6·40 + 2·30 = **300 places**, pile le nombre de passagers ; coût
  6·500 + 2·400 = 3 000 + 800 = **3 800 €**.
- Pourquoi pas uniquement des bus de 40 ? Il en faudrait 8 (320 places) pour 4 000 €, soit
  plus cher. Le bus de 40 places coûte 12,5 €/place contre 13,33 €/place pour celui de 30 :
  le solveur privilégie donc le premier et complète avec le second pour éviter les places vides.
- Statut **Optimal** : CP Optimizer a prouvé qu'aucune flotte moins chère n'existe.

---

## 4. Onglet Transport — minimiser un coût

On dispose de **sources** (entrepôts) avec une offre, et de **destinations** avec une demande.
Une matrice donne le coût unitaire de chaque trajet. Le solveur choisit les quantités à
acheminer sur chaque route pour satisfaire les demandes au coût total minimum.

C'est un modèle **MIP** (CPLEX, `docplex.mp`) : variables entières, objectif `minimize`.
Le cas équilibré existe aussi en script autonome : [`solve_transport.py`](../solve_transport.py).

### Exemple 1 : « Cas équilibré »

**Paramètres**

![Transport — paramètres, cas équilibré](screenshots/06-transport-equilibre-parametres.png)

| | Dest. X | Dest. Y | Dest. Z | Offre |
|---|---|---|---|---|
| **Entrepôt A** | 2 | 3 | 1 | 30 |
| **Entrepôt B** | 5 | 4 | 8 | 40 |
| **Entrepôt C** | 5 | 6 | 8 | 50 |
| **Demande** | 25 | 35 | 40 | |

**Résultat**

![Transport — résultat, cas équilibré](screenshots/06-transport-equilibre-resultats.png)

**Lecture commentée**

- **Coût minimum : 375 €, avec 5 routes actives.**
- Plan d'acheminement : A→Z 30, B→X 5, B→Y 35, C→X 20, C→Z 10.
- Vérification du coût : 30·1 + 5·5 + 35·4 + 20·5 + 10·8 = 30 + 25 + 140 + 100 + 80 = **375 €**.
- **Logique du plan** : la route A→Z est la moins chère (1 €), elle est donc utilisée à fond
  (30, toute l'offre de A). Y est servi par B (4 €) plutôt que par C (6 €).
- L'offre totale (120) dépasse la demande totale (100) : l'entrepôt C n'expédie que
  30 sur 50, c'est le plus cher, donc le moins sollicité.

### Exemple 2 : « Distribution régionale »

![Transport — résultat, distribution régionale](screenshots/07-transport-regional-resultats.png)

| | Dest. X | Dest. Y | Dest. Z | Offre |
|---|---|---|---|---|
| **Entrepôt A** | 4 | 8 | 5 | 60 |
| **Entrepôt B** | 6 | 3 | 7 | 60 |
| **Entrepôt C** | 9 | 5 | 3 | 80 |
| **Demande** | 50 | 70 | 60 | |

**Lecture commentée**

- **Coût minimum : 610 €, avec 4 routes.**
- Plan : A→X 50, B→Y 60, C→Y 10, C→Z 60.
- Vérification : 50·4 + 60·3 + 10·5 + 60·3 = 200 + 180 + 50 + 180 = **610 €**.
- **Chaque destination est servie par la source la moins chère** : X par A (4 €), Z par C (3 €),
  Y par B (3 €), complété par C (5 €) car B est épuisé (60/60).
- L'offre totale (200) dépasse la demande (180) : il reste **20 unités en stock** (A 50/60, C 70/80).
  Les barres d'utilisation des entrepôts montrent ce surplus ; B, entièrement utilisé, est saturé.

---

## Valider les entrées

Un formulaire invalide (par exemple min > max en CP, ou une matrice de coûts mal dimensionnée)
renvoie une erreur `400` affichée dans l'interface. Les limites sont détaillées dans le
[README](../README.md#validation-des-entrées).

## Régénérer les captures d'écran

Les images de `docs/screenshots/` sont produites automatiquement par
[`generate_screenshots.py`](generate_screenshots.py) (Playwright pilotant Microsoft Edge).

```bat
pip install playwright
start.bat                              :: l'app doit tourner sur http://localhost:5001
python docs\generate_screenshots.py
```

> Playwright n'est nécessaire que pour régénérer la documentation ; il n'est pas dans
> `requirements.txt`.

## Régénérer la présentation PowerPoint

La présentation [`Presentation_exo-optimisation.pptx`](Presentation_exo-optimisation.pptx)
(10 diapositives, notes de l'orateur incluses) est produite par
[`build_presentation.py`](build_presentation.py) à partir des captures de `docs/screenshots/`.

```bat
pip install python-pptx pillow
python docs\build_presentation.py
```

> `python-pptx` et `pillow` ne sont nécessaires que pour régénérer la présentation ; ils ne sont pas
> dans `requirements.txt`.
