"""Localise le runtime IBM CP Optimizer (cpoptimizer.exe).

`pip install cplex` installe cpoptimizer dans le dossier Scripts de Python,
qui n'est pas toujours dans le PATH. Importer ce module suffit à configurer
docplex.cp.
"""
import os
import shutil
import sysconfig

import docplex.cp.config as cp_config


def locate_cpoptimizer():
    if shutil.which("cpoptimizer"):
        return
    names = ("cpoptimizer.exe", "cpoptimizer")
    schemes = [None] + [s for s in ("nt_user", "posix_user") if s in sysconfig.get_scheme_names()]
    for scheme in schemes:
        folder = sysconfig.get_path("scripts", scheme) if scheme else sysconfig.get_path("scripts")
        for name in names:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                cp_config.context.solver.local.execfile = path
                return


locate_cpoptimizer()
