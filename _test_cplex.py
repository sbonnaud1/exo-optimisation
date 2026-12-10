from docplex.mp.model import Model
import time

m = Model('test')
x = m.integer_var(lb=0, name='A')
y = m.integer_var(lb=0, name='B')
m.maximize(50*x + 40*y)
m.add_constraint(3*x + 2*y <= 20)
m.add_constraint(4*x + 1*y <= 15)
t0 = time.perf_counter()
sol = m.solve(log_output=False)
ms = round((time.perf_counter()-t0)*1000, 2)
print('A=%s B=%s profit=%s time=%sms' % (sol[x], sol[y], m.objective_value, ms))
sd = m.solve_details
gap = getattr(sd, 'mip_relative_gap', 0)
nodes = getattr(sd, 'nb_nodes_processed', 0)
print('gap=%s%% nodes=%s' % (round(gap*100,4), nodes))
