"""Génère les copies d'écran de la documentation (docs/screenshots/*.png).

Prérequis : l'app tourne sur http://127.0.0.1:5001 (start.bat) et
    pip install playwright
Le script pilote Microsoft Edge déjà installé (aucun téléchargement de navigateur).

Usage : python docs/generate_screenshots.py
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:5001"
OUT = Path(__file__).parent / "screenshots"
OUT.mkdir(exist_ok=True)


def shot(page, selector, name):
    page.locator(selector).screenshot(path=str(OUT / f"{name}.png"))
    print("OK", name)


def run_tab(page, tab, example_idx, prefix):
    """Charge un exemple, capture les paramètres puis les résultats."""
    page.click(f'.tab-btn[data-tab="{tab}"]')
    page.click(f'.example-btn[data-ex="{tab}"][data-idx="{example_idx}"]')
    shot(page, f"#panel-{tab} .card >> nth=0", f"{prefix}-parametres")
    page.click(f"#{tab}-btn")
    page.wait_for_selector(f"#{tab}-results", state="visible")
    page.wait_for_timeout(1500)  # animations des barres / canvas
    shot(page, f"#{tab}-results", f"{prefix}-resultats")


with sync_playwright() as p:
    browser = p.chromium.launch(channel="msedge")
    page = browser.new_page(viewport={"width": 1100, "height": 900}, device_scale_factor=1)
    page.goto(URL)

    # Vue d'ensemble : en-tête + onglets + paramètres MIP
    page.screenshot(path=str(OUT / "00-accueil.png"))
    print("OK 00-accueil")

    # MIP : Usine classique et Boulangerie
    run_tab(page, "mip", 0, "01-mip-usine")
    page.click('.example-btn[data-ex="mip"][data-idx="1"]')
    page.click("#mip-btn")
    page.wait_for_timeout(1500)
    shot(page, "#mip-results", "02-mip-boulangerie-resultats")

    # CP satisfaction : 3 variables, puis 4 variables
    run_tab(page, "cp", 0, "04-cp-3vars")
    run_tab(page, "cp", 1, "05-cp-4vars")

    # CP optimisation : problème des bus (minimiser le coût)
    run_tab(page, "cpo", 0, "08-cpo-bus")

    # Transport : cas équilibré, puis distribution régionale (offre excédentaire)
    run_tab(page, "tr", 0, "06-transport-equilibre")
    page.click('.example-btn[data-ex="tr"][data-idx="2"]')
    page.click("#tr-btn")
    page.wait_for_timeout(1500)
    shot(page, "#tr-results", "07-transport-regional-resultats")

    browser.close()
