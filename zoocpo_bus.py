"""Optimisation CP : problème des bus (d'après zoocpo.py d'Alex Fleischer).

Source : https://github.com/AlexFleischerParis/zoodocplex/blob/master/zoocpo.py

40 places à 500 EUR, 30 places à 400 EUR, 300 passagers, coût minimal.
Résultat attendu : 6 bus de 40 places + 2 bus de 30 places (3 800 EUR).
"""
import cpo_setup  # noqa: F401  (localise cpoptimizer)
from docplex.cp.model import CpoModel

mdl = CpoModel(name="buses")
nbbus40 = mdl.integer_var(0, 1000, name="nbBus40")
nbbus30 = mdl.integer_var(0, 1000, name="nbBus30")
mdl.add(nbbus40 * 40 + nbbus30 * 30 >= 300)
mdl.minimize(nbbus40 * 500 + nbbus30 * 400)

msol = mdl.solve(LogVerbosity="Quiet")
print(msol.get_solve_status())
print(msol[nbbus40], "bus de 40 places")
print(msol[nbbus30], "bus de 30 places")
print("coût total :", msol.get_objective_values()[0])
