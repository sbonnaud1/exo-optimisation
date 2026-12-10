from ortools.sat.python import cp_model

# 1. Créer le modèle CP
model = cp_model.CpModel()

# 2. Définir les variables et leurs domaines (valeurs possibles de 1 à 3)
x = model.NewIntVar(1, 3, "X")
y = model.NewIntVar(1, 3, "Y")
z = model.NewIntVar(1, 3, "Z")

# 3. Ajouter des contraintes logiques et globales
# Contrainte globale : toutes les variables doivent être distinctes
model.AddAllDifferent([x, y, z])

# Contrainte logique / relationnelle
model.Add(x > y)

# 4. Créer le solveur et lancer la recherche d'une solution valide
solver = cp_model.CpSolver()
status = solver.Solve(model)

# Affichage des résultats
if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
    print(f"Solution trouvée :")
    print(f"X = {solver.Value(x)}")
    print(f"Y = {solver.Value(y)}")
    print(f"Z = {solver.Value(z)}")
else:
    print("Aucune solution ne respecte ces critères.")
