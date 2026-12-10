from pulp import LpMaximize, LpProblem, LpVariable

# 1. Créer le problème d'optimisation (Maximisation)
model = LpProblem(name="Maximiser_Profit", sense=LpMaximize)

# 2. Définir les variables de décision (doivent être des entiers)
# x = quantité de Produit A, y = quantité de Produit B
x = LpVariable(name="Produit_A", lowBound=0, cat="Integer")
y = LpVariable(name="Produit_B", lowBound=0, cat="Integer")

# 3. Ajouter la fonction objectif (Profit : 50€ par A, 40€ par B)
model += 50 * x + 40 * y, "Profit_Total"

# 4. Ajouter les contraintes linéaires
model += 3 * x + 2 * y <= 20, "Contrainte_Main_d_oeuvre"
model += 4 * x + 1 * y <= 15, "Contrainte_Matieres_Premieres"

# 5. Résoudre le problème
status = model.solve()

# Affichage des résultats
print(f"Statut de la solution : {model.status}")
print(f"Produire {x.varValue} unités de Produit A")
print(f"Produire {y.varValue} unités de Produit B")
print(f"Profit Maximum = {model.objective.value()} €")
