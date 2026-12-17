from flask import Flask, render_template, request, jsonify
from docplex.mp.model import Model          # MIP / LP  (moteur CPLEX)
from docplex.cp.model import CpoModel       # CP        (moteur CP Optimizer)
import cpo_setup                            # noqa: F401  (localise cpoptimizer)
import math
import time

app = Flask(__name__, template_folder="templates")

MAX_CONSTRAINTS = 20   # contraintes MIP
MAX_NODES       = 10   # sources / destinations transport
MAX_ABS         = 1_000_000


class InputError(ValueError):
    """Entrée invalide : message affichable à l'utilisateur (HTTP 400)."""


@app.errorhandler(InputError)
def handle_input_error(e):
    return jsonify({"error": str(e)}), 400


def body_dict():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise InputError("Corps de requête JSON invalide.")
    return data


def num(value, label, minimum=None):
    """Nombre fini (pas bool, pas NaN/inf), borné en valeur absolue."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputError(f"{label} doit être un nombre.")
    if not math.isfinite(value) or abs(value) > MAX_ABS:
        raise InputError(f"{label} est hors limites (|valeur| ≤ {MAX_ABS}).")
    if minimum is not None and value < minimum:
        raise InputError(f"{label} doit être ≥ {minimum}.")
    return value


def integer(value, label):
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputError(f"{label} doit être un entier.")
    return int(num(value, label))


def field(obj, key, label):
    if not isinstance(obj, dict) or key not in obj:
        raise InputError(f"{label} : champ « {key} » manquant.")
    return obj[key]


def as_list(value, label, max_len):
    if not isinstance(value, list):
        raise InputError(f"{label} doit être une liste.")
    if len(value) > max_len:
        raise InputError(f"{label} : {max_len} éléments maximum.")
    return value


@app.route("/")
def index():
    return render_template("index_cplex.html")


# ── Route MIP (docplex CPLEX) — N contraintes dynamiques ─────────────────────
@app.route("/solve", methods=["POST"])
def solve():
    data = body_dict()

    profit_a = num(field(data, "profit_a", "Requête"), "Profit A")
    profit_b = num(field(data, "profit_b", "Requête"), "Profit B")
    raw      = as_list(data.get("constraints", []), "Les contraintes", MAX_CONSTRAINTS)
    constraints = []
    for i, c in enumerate(raw, 1):
        constraints.append({
            "coeff_a": num(field(c, "coeff_a", f"Contrainte {i}"), f"Contrainte {i} : coefficient A"),
            "coeff_b": num(field(c, "coeff_b", f"Contrainte {i}"), f"Contrainte {i} : coefficient B"),
            "rhs":     num(field(c, "rhs",     f"Contrainte {i}"), f"Contrainte {i} : limite"),
        })

    m = Model("Maximiser_Profit")
    x = m.integer_var(lb=0, name="Produit_A")
    y = m.integer_var(lb=0, name="Produit_B")
    m.maximize(profit_a * x + profit_b * y)

    for i, c in enumerate(constraints):
        ca, cb, rhs = float(c["coeff_a"]), float(c["coeff_b"]), float(c["rhs"])
        m.add_constraint(ca * x + cb * y <= rhs, f"C_{i}")

    t0  = time.perf_counter()
    sol = m.solve(log_output=False)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    if sol:
        va   = sol[x]
        vb   = sol[y]
        used = [float(c["coeff_a"]) * va + float(c["coeff_b"]) * vb for c in constraints]
        sd   = m.solve_details
        gap  = round(getattr(sd, "mip_relative_gap", 0) * 100, 4)
        nodes = int(getattr(sd, "nb_nodes_processed", 0))
        return jsonify({
            "status":        1,
            "produit_a":     va,
            "produit_b":     vb,
            "profit":        m.objective_value,
            "used":          used,
            "solve_time_ms": elapsed_ms,
            "mip_gap":       gap,
            "nodes":         nodes,
        })
    else:
        return jsonify({
            "status":        -1,
            "produit_a":     0,
            "produit_b":     0,
            "profit":        0,
            "used":          [0] * len(constraints),
            "solve_time_ms": elapsed_ms,
            "mip_gap":       None,
            "nodes":         0,
        })


# ── Route CP (CP Optimizer — satisfaction : énumération des solutions) ──────
# Payload : { n_vars, min_val, max_val, all_diff, order_pairs }
@app.route("/solve-cp", methods=["POST"])
def solve_cp():
    data = body_dict()

    n        = max(2, min(6, integer(data.get("n_vars", 3), "Le nombre de variables")))
    lo       = integer(field(data, "min_val", "Requête"), "La valeur min")
    hi       = integer(field(data, "max_val", "Requête"), "La valeur max")
    if lo > hi:
        raise InputError("La valeur min doit être ≤ à la valeur max.")
    if hi - lo > 1000:
        raise InputError("L'intervalle [min, max] est limité à 1000 valeurs.")
    all_diff = bool(data.get("all_diff", True))
    pairs    = as_list(data.get("order_pairs", []), "Les paires d'ordre", 30)
    for p in pairs:
        if not isinstance(p, list) or len(p) != 2:
            raise InputError("Chaque paire d'ordre doit contenir 2 indices.")
        integer(p[0], "Indice de paire d'ordre")
        integer(p[1], "Indice de paire d'ordre")

    LIMIT = 100

    # Modèle CP : variables entières + contraintes globales, sans objectif
    # (problème de satisfaction). CP Optimizer énumère les solutions.
    mdl = CpoModel(name="CP_Satisfaction")
    vs  = [mdl.integer_var(lo, hi, name=f"V{i}") for i in range(n)]
    if all_diff:
        mdl.add(mdl.all_diff(vs))
    for pair in pairs:
        i, j = int(pair[0]), int(pair[1])
        if 0 <= i < n and 0 <= j < n:
            mdl.add(vs[i] > vs[j])

    solutions = []
    t0 = time.perf_counter()
    search = mdl.start_search(SearchType="DepthFirst", Workers=1, LogVerbosity="Quiet")
    try:
        for sol in search:
            solutions.append([int(sol[v]) for v in vs])
            if len(solutions) >= LIMIT:
                break
    finally:
        search.end_search()
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    return jsonify({
        "status":        "FEASIBLE" if solutions else "INFEASIBLE",
        "solutions":     solutions,
        "count":         len(solutions),
        "n_vars":        n,
        "solve_time_ms": elapsed_ms,
    })


# ── Route CP optimisation (CP Optimizer — minimiser un coût) ────────────────
# Même problème que zoocpo.py (docplex) : combien de bus de chaque type ?
# Payload : { capacity_a, cost_a, capacity_b, cost_b, passengers }
@app.route("/solve-cp-opt", methods=["POST"])
def solve_cp_opt():
    data = body_dict()
    cap_a = integer(field(data, "capacity_a", "Requête"), "La capacité du bus A")
    cap_b = integer(field(data, "capacity_b", "Requête"), "La capacité du bus B")
    cost_a = integer(field(data, "cost_a", "Requête"), "Le coût du bus A")
    cost_b = integer(field(data, "cost_b", "Requête"), "Le coût du bus B")
    passengers = integer(field(data, "passengers", "Requête"), "Le nombre de passagers")
    for label, v in (("La capacité du bus A", cap_a), ("La capacité du bus B", cap_b),
                     ("Le coût du bus A", cost_a), ("Le coût du bus B", cost_b)):
        if v < 1:
            raise InputError(f"{label} doit être ≥ 1.")
    if passengers < 0:
        raise InputError("Le nombre de passagers doit être ≥ 0.")

    mdl = CpoModel(name="buses")
    nb_a = mdl.integer_var(0, 1000, name="nbBusA")
    nb_b = mdl.integer_var(0, 1000, name="nbBusB")
    mdl.add(nb_a * cap_a + nb_b * cap_b >= passengers)
    mdl.minimize(nb_a * cost_a + nb_b * cost_b)

    t0 = time.perf_counter()
    sol = mdl.solve(LogVerbosity="Quiet", Workers=1)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    if sol and sol.is_solution():
        va, vb = int(sol[nb_a]), int(sol[nb_b])
        return jsonify({
            "status":        1,
            "solve_status":  str(sol.get_solve_status()),
            "nb_a":          va,
            "nb_b":          vb,
            "seats":         va * cap_a + vb * cap_b,
            "total_cost":    va * cost_a + vb * cost_b,
            "solve_time_ms": elapsed_ms,
        })
    return jsonify({
        "status":        -1,
        "solve_status":  str(sol.get_solve_status()) if sol else "Infeasible",
        "nb_a": 0, "nb_b": 0, "seats": 0, "total_cost": 0,
        "solve_time_ms": elapsed_ms,
    })


# ── Route Transport (docplex CPLEX) ──────────────────────────────────────────
@app.route("/solve-transport", methods=["POST"])
def solve_transport():
    data         = body_dict()
    sources      = as_list(field(data, "sources", "Requête"), "Les sources", MAX_NODES)
    destinations = as_list(field(data, "destinations", "Requête"), "Les destinations", MAX_NODES)
    costs        = as_list(field(data, "costs", "Requête"), "La matrice des coûts", MAX_NODES)

    m_src  = len(sources)
    m_dst  = len(destinations)
    if m_src == 0 or m_dst == 0:
        raise InputError("Il faut au moins une source et une destination.")
    for i, s in enumerate(sources, 1):
        num(field(s, "supply", f"Source {i}"), f"Offre de la source {i}", minimum=0)
    for j, d in enumerate(destinations, 1):
        num(field(d, "demand", f"Destination {j}"), f"Demande de la destination {j}", minimum=0)
    if len(costs) != m_src:
        raise InputError("La matrice des coûts doit avoir une ligne par source.")
    for i, row in enumerate(costs, 1):
        as_list(row, f"Ligne {i} des coûts", MAX_NODES)
        if len(row) != m_dst:
            raise InputError("La matrice des coûts doit avoir une colonne par destination.")
        for j, c in enumerate(row, 1):
            num(c, f"Coût ({i},{j})")

    mdl = Model("Transport_Minimisation")
    x   = [[mdl.integer_var(lb=0, name=f"x_{i}_{j}")
            for j in range(m_dst)] for i in range(m_src)]

    mdl.minimize(mdl.sum(costs[i][j] * x[i][j]
                         for i in range(m_src) for j in range(m_dst)))

    for i in range(m_src):
        mdl.add_constraint(mdl.sum(x[i][j] for j in range(m_dst)) <= sources[i]["supply"],
                           f"Offre_{i}")
    for j in range(m_dst):
        mdl.add_constraint(mdl.sum(x[i][j] for i in range(m_src)) >= destinations[j]["demand"],
                           f"Demande_{j}")

    t0  = time.perf_counter()
    sol = mdl.solve(log_output=False)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    if sol:
        flows         = [[int(round(sol[x[i][j]] or 0)) for j in range(m_dst)] for i in range(m_src)]
        total_cost    = int(sum(costs[i][j] * flows[i][j] for i in range(m_src) for j in range(m_dst)))
        source_used   = [sum(flows[i][j] for j in range(m_dst)) for i in range(m_src)]
        dest_received = [sum(flows[i][j] for i in range(m_src)) for j in range(m_dst)]
        sd    = mdl.solve_details
        nodes = int(getattr(sd, "nb_nodes_processed", 0))
        return jsonify({
            "status":        1,
            "flows":         flows,
            "total_cost":    total_cost,
            "source_used":   source_used,
            "dest_received": dest_received,
            "solve_time_ms": elapsed_ms,
            "nodes":         nodes,
        })
    else:
        return jsonify({
            "status":        -1,
            "flows":         [[0] * m_dst for _ in range(m_src)],
            "total_cost":    0,
            "source_used":   [0] * m_src,
            "dest_received": [0] * m_dst,
            "solve_time_ms": elapsed_ms,
            "nodes":         0,
        })


if __name__ == "__main__":
    app.run(host="127.0.0.1", debug=True, port=5001)
