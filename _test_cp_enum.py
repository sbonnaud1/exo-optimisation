from docplex.mp.model import Model
import time

n = 3
lo, hi = 1, 3
all_diff = True
pairs = [[0, 1]]   # V0 > V1
solutions = []
LIMIT = 50
BIG_M = hi - lo + 1
t0 = time.perf_counter()

while len(solutions) < LIMIT:
    m = Model('CP_%d' % len(solutions))
    vs = [m.integer_var(lb=lo, ub=hi, name='V%d' % i) for i in range(n)]

    if all_diff:
        for i in range(n):
            for j in range(i+1, n):
                b = m.binary_var(name='b_%d_%d_%d' % (i, j, len(solutions)))
                m.add_constraint(vs[i] - vs[j] >= 1 - BIG_M * (1 - b))
                m.add_constraint(vs[j] - vs[i] >= 1 - BIG_M * b)

    for pair in pairs:
        i2, j2 = int(pair[0]), int(pair[1])
        if 0 <= i2 < n and 0 <= j2 < n:
            m.add_constraint(vs[i2] >= vs[j2] + 1)

    for s_idx, prev in enumerate(solutions):
        excl_b = [m.binary_var(name='eb_%d_%d_%d' % (s_idx, k, len(solutions))) for k in range(n)]
        excl_c = [m.binary_var(name='ec_%d_%d_%d' % (s_idx, k, len(solutions))) for k in range(n)]
        for k in range(n):
            b2 = excl_b[k]
            c  = excl_c[k]
            m.add_constraint(vs[k] - prev[k] >= 1 - BIG_M * (1 - c) - BIG_M * (1 - b2))
            m.add_constraint(prev[k] - vs[k] >= 1 - BIG_M * c       - BIG_M * (1 - b2))
        m.add_constraint(m.sum(excl_b) >= 1)

    m.minimize(m.sum(vs))
    sol = m.solve(log_output=False)
    if not sol:
        break
    solutions.append([int(round(sol[v])) for v in vs])

ms = round((time.perf_counter()-t0)*1000, 2)
print('Found %d solutions in %sms:' % (len(solutions), ms))
for i, s in enumerate(solutions):
    print('  %d: %s' % (i+1, s))
