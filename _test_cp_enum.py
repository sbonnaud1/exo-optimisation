"""Satisfaction CP : énumération de toutes les solutions avec CP Optimizer.

Aucun objectif : on ne maximise ni ne minimise rien.
3 variables dans [1..3], AllDifferent, V0 > V1  ->  3 solutions.
"""
import time

import cpo_setup  # noqa: F401  (localise cpoptimizer)
from docplex.cp.model import CpoModel

n = 3
lo, hi = 1, 3
pairs = [[0, 1]]   # V0 > V1
LIMIT = 100

m = CpoModel(name="CP_satisfaction")
vs = [m.integer_var(lo, hi, name="V%d" % i) for i in range(n)]
m.add(m.all_diff(vs))
for i, j in pairs:
    m.add(vs[i] > vs[j])

t0 = time.perf_counter()
solutions = []
search = m.start_search(SearchType="DepthFirst", Workers=1, LogVerbosity="Quiet")
try:
    for sol in search:
        solutions.append([sol[v] for v in vs])
        if len(solutions) >= LIMIT:
            break
finally:
    search.end_search()

ms = round((time.perf_counter() - t0) * 1000, 2)
print("Found %d solutions in %sms:" % (len(solutions), ms))
for i, s in enumerate(solutions, 1):
    print("  %d: %s" % (i, s))
