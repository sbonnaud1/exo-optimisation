"""Transport (MIP) : minimiser le coût d'acheminement avec CPLEX (docplex.mp).

Cas équilibré de l'application : 3 entrepôts (offres 30, 40, 50), 3 clients
(demandes 25, 35, 40). Résultat attendu : coût minimum 375 EUR, 5 routes actives.

Modèle : variables entières x[i][j] >= 0, objectif minimize, offre <= et demande >=.
"""
from docplex.mp.model import Model

sources = ["Entrepôt A", "Entrepôt B", "Entrepôt C"]
destinations = ["Client X", "Client Y", "Client Z"]
supply = [30, 40, 50]
demand = [25, 35, 40]
costs = [[2, 3, 1],
         [5, 4, 8],
         [5, 6, 8]]

mdl = Model("Transport_Minimisation")
x = [[mdl.integer_var(lb=0, name=f"x_{i}_{j}") for j in range(len(destinations))]
     for i in range(len(sources))]

mdl.minimize(mdl.sum(costs[i][j] * x[i][j]
                     for i in range(len(sources)) for j in range(len(destinations))))

for i in range(len(sources)):
    mdl.add_constraint(mdl.sum(x[i][j] for j in range(len(destinations))) <= supply[i],
                       f"Offre_{i}")
for j in range(len(destinations)):
    mdl.add_constraint(mdl.sum(x[i][j] for i in range(len(sources))) >= demand[j],
                       f"Demande_{j}")

sol = mdl.solve(log_output=False)
if not sol:
    print("Aucune solution réalisable.")
else:
    flows = [[int(round(sol[x[i][j]])) for j in range(len(destinations))]
             for i in range(len(sources))]
    print("Statut :", sol.solve_status.name)
    print("Coût total minimum :", int(round(sol.objective_value)), "EUR")
    routes = 0
    for i, s in enumerate(sources):
        for j, d in enumerate(destinations):
            if flows[i][j] > 0:
                routes += 1
                print(f"  {s} -> {d} : {flows[i][j]} unités ({costs[i][j]} EUR/unité)")
    print("Routes actives :", routes)
