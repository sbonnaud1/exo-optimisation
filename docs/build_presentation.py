"""Génère docs/Presentation_exo-optimisation.pptx (python-pptx).

Usage : python docs/build_presentation.py
Utilise les captures de docs/screenshots/ (voir generate_screenshots.py).
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).parent
SHOTS = HERE / "screenshots"
OUT = HERE / "Presentation_exo-optimisation.pptx"

NAVY = RGBColor(0x1F, 0x2A, 0x44)
BLUE = RGBColor(0x3B, 0x82, 0xD4)
PURPLE = RGBColor(0x7C, 0x5C, 0xD8)
TEXT = RGBColor(0x1F, 0x23, 0x28)
MUTED = RGBColor(0x57, 0x60, 0x6A)
SURFACE = RGBColor(0xF7, 0xF8, 0xFA)
BORDER = RGBColor(0xE5, 0xE7, 0xEB)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5
MARGIN = 0.7


def rect(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(0.75)
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, paras, anchor=MSO_ANCHOR.TOP):
    """paras : liste de (texte, taille, gras, couleur[, puce]) ou de str."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, p in enumerate(paras):
        txt, size, bold, color = p[:4]
        bullet = len(p) > 4 and p[4]
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.space_after = Pt(6)
        run = para.add_run()
        run.text = ("•  " + txt) if bullet else txt
        run.font.name = FONT
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return tb


def picture(slide, name, x, y, w, h):
    """Insère l'image dans la boîte (x, y, w, h) sans la déformer, centrée, avec cadre."""
    path = SHOTS / name
    iw, ih = Image.open(path).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    rect(slide, px - 0.04, py - 0.04, pw + 0.08, ph + 0.08, WHITE, BORDER)
    slide.shapes.add_picture(str(path), Inches(px), Inches(py), Inches(pw), Inches(ph))


def base(title, subtitle=None, notes=None):
    slide = prs.slides.add_slide(BLANK)
    rect(slide, 0, 0, SW, 1.15, NAVY)
    rect(slide, 0, 1.15, SW, 0.06, BLUE)
    text(slide, MARGIN, 0.2, SW - 2 * MARGIN, 0.6, [(title, 28, True, WHITE)], MSO_ANCHOR.MIDDLE)
    if subtitle:
        text(slide, MARGIN, 0.72, SW - 2 * MARGIN, 0.35, [(subtitle, 14, False, RGBColor(0xC9, 0xD3, 0xE6))])
    if notes:
        slide.notes_slide.notes_text_frame.text = notes
    return slide


def card(slide, x, y, w, h, heading, lines, accent=BLUE, size=14):
    rect(slide, x, y, w, h, SURFACE, BORDER)
    rect(slide, x, y, 0.07, h, accent)
    paras = [(heading, 16, True, NAVY)] + [(ln, size, False, TEXT, True) for ln in lines]
    text(slide, x + 0.2, y + 0.1, w - 0.35, h - 0.2, paras)


def table(slide, x, y, w, rows, col_w, row_h=0.5, size=13):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(row_h * len(rows)))
    tbl = shape.table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (SURFACE if i % 2 else WHITE)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = cell.margin_right = Inches(0.1)
            tf = cell.text_frame
            tf.word_wrap = True
            run = tf.paragraphs[0].add_run()
            run.text = val
            run.font.name = FONT
            run.font.size = Pt(size)
            run.font.bold = i == 0 or j == 0
            run.font.color.rgb = WHITE if i == 0 else TEXT
    return tbl


# 1. Titre ------------------------------------------------------------------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, NAVY)
rect(s, MARGIN, 3.55, 1.2, 0.07, BLUE)
text(s, MARGIN, 1.9, 11.5, 1.6, [("Solveurs d'optimisation", 48, True, WHITE)], MSO_ANCHOR.BOTTOM)
text(s, MARGIN, 3.8, 11.5, 1.2, [
    ("MIP, programmation par contraintes (satisfaction et optimisation) et transport", 22, False, RGBColor(0xC9, 0xD3, 0xE6)),
    ("Application web Flask · IBM CPLEX et CP Optimizer (docplex)", 16, False, RGBColor(0x9F, 0xB0, 0xCC)),
])
s.notes_slide.notes_text_frame.text = (
    "Présentation de l'application exo-optimisation : une application Flask à 4 onglets qui illustre "
    "trois familles de problèmes d'optimisation avec IBM CPLEX et CP Optimizer.")

# 2. Vue d'ensemble ----------------------------------------------------------
s = base("Une application, quatre onglets", "http://127.0.0.1:5001 · start.bat",
         "Chaque onglet propose des exemples pré-remplis : on clique sur un exemple, puis sur Résoudre.")
picture(s, "00-accueil.png", 0.6, 1.5, 6.2, 5.6)
table(s, 7.1, 1.6, 5.55, [
    ["Onglet", "Problème", "Route"],
    ["MIP", "Maximiser un profit", "/solve"],
    ["CP satisfaction", "Énumérer les solutions, sans objectif", "/solve-cp"],
    ["CP optimisation", "Minimiser le coût d'une flotte de bus", "/solve-cp-opt"],
    ["Transport", "Minimiser le coût d'acheminement", "/solve-transport"],
], [1.55, 2.35, 1.65], row_h=0.78, size=12)
text(s, 7.1, 5.7, 5.55, 1.2, [
    ("Trois façons de modéliser : une programmation linéaire en nombres entiers, de la programmation par contraintes, et un problème de flux.", 14, False, MUTED)])

# 3. Architecture ------------------------------------------------------------
s = base("Architecture", "Un serveur Flask, deux solveurs IBM",
         "cpo_setup.py localise cpoptimizer.exe installé par pip install cplex et le déclare à docplex.cp.")
card(s, 0.7, 1.6, 3.8, 3.3, "Navigateur", [
    "templates/index_cplex.html",
    "4 onglets, exemples, aide",
    "Résultats, barres, graphiques",
    "Requêtes JSON (fetch)",
])
card(s, 4.77, 1.6, 3.8, 3.3, "Flask : app_cplex.py", [
    "4 routes POST",
    "Validation des entrées côté serveur",
    "Erreurs 400 en français",
    "Écoute sur 127.0.0.1:5001",
], accent=PURPLE)
card(s, 8.84, 1.6, 3.8, 3.3, "Solveurs IBM (docplex)", [
    "CPLEX 22.2 : MIP et transport",
    "CP Optimizer : onglets CP",
    "cpoptimizer.exe via pip install cplex",
    "cpo_setup.py le repère automatiquement",
])
for x in (4.52, 8.59):
    a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x), Inches(3.05), Inches(0.22), Inches(0.35))
    a.fill.solid(); a.fill.fore_color.rgb = BLUE; a.line.fill.background()
text(s, 0.7, 5.3, 11.9, 1.7, [
    ("Fichiers clés", 16, True, NAVY),
    ("app_cplex.py · cpo_setup.py · zoocpo_bus.py · solve_transport.py · _test_cp_enum.py · docs/GUIDE.md", 14, False, TEXT, True),
    ("Version autonome sans CPLEX : PuLP + CBC et OR-Tools CP-SAT (open source)", 14, False, TEXT, True),
])

# 4. MIP ---------------------------------------------------------------------
s = base("MIP : maximiser un profit", "Onglet 1 · POST /solve",
         "Optimum A=0, B=10, profit 400 euros. La main d'oeuvre est saturée (20/20), les matières premières à 10/15. "
         "Le croisement des deux droites (A=2, B=7) ne donne que 380 euros.")
text(s, 0.7, 1.5, 5.9, 5.5, [
    ("Le problème", 18, True, NAVY),
    ("Deux produits A et B en quantités entières, avec profit unitaire et ressources limitées.", 14, False, TEXT),
    ("Le modèle", 18, True, NAVY),
    ("maximiser 50·A + 40·B", 15, True, BLUE),
    ("3·A + 2·B ≤ 20  (main d'œuvre)", 14, False, TEXT),
    ("4·A + 1·B ≤ 15  (matières premières)", 14, False, TEXT),
    ("A, B entiers ≥ 0", 14, False, TEXT),
    ("Lecture", 18, True, NAVY),
    ("Optimum : A = 0, B = 10, profit 400 €", 14, False, TEXT, True),
    ("Main d'œuvre saturée (20/20) : c'est le goulot", 14, False, TEXT, True),
    ("Le point d'angle (2 ; 7) ne rapporte que 380 €", 14, False, TEXT, True),
])
picture(s, "01-mip-usine-resultats.png", 7.2, 1.45, 5.4, 5.65)

# 5. CP satisfaction ---------------------------------------------------------
s = base("CP satisfaction : aucune optimisation", "Onglet 2 · POST /solve-cp · IBM CP Optimizer",
         "Point clé : sans objectif, la programmation par contraintes ne maximise ni ne minimise rien. "
         "3 variables dans [1..3], AllDifferent et V0 > V1 : 3! = 6 permutations, la moitié respecte V0 > V1, soit 3 solutions.")
text(s, 0.7, 1.5, 6.2, 5.6, [
    ("Pas d'objectif", 18, True, NAVY),
    ("Le solveur cherche toutes les affectations qui respectent les contraintes. Elles sont toutes équivalentes.", 14, False, TEXT),
    ("Exemple : 3 variables dans [1..3]", 18, True, NAVY),
    ("AllDifferent : valeurs toutes distinctes", 14, False, TEXT, True),
    ("Ordre : V0 > V1", 14, False, TEXT, True),
    ("Résultat : 3 solutions", 18, True, NAVY),
    ("[3,1,2], [2,1,3], [3,2,1]", 15, True, BLUE),
    ("Vérification : 3! = 6 permutations, V0 > V1 en garde la moitié.", 14, False, TEXT),
    ("Avec 4 variables (V0 > V1 et V2 > V3) : 24 / 2 / 2 = 6 solutions.", 14, False, TEXT),
])
picture(s, "04-cp-3vars-resultats.png", 7.2, 1.5, 5.4, 2.6)
picture(s, "05-cp-4vars-resultats.png", 7.2, 4.35, 5.4, 2.9)

# 6. CP optimisation ---------------------------------------------------------
s = base("CP optimisation : minimiser le coût de bus", "Onglet 3 · POST /solve-cp-opt · inspiré de zoocpo.py (AlexFleischerParis)",
         "Dès qu'on ajoute minimize ou maximize, la CP devient un problème d'optimisation. "
         "6 bus de 40 places et 2 bus de 30 places : 300 places pile, coût 3800 euros. 8 bus de 40 places coûteraient 4000 euros.")
text(s, 0.7, 1.5, 6.2, 5.6, [
    ("Le problème", 18, True, NAVY),
    ("Transporter 300 passagers avec des bus de 40 places (500 €) et de 30 places (400 €).", 14, False, TEXT),
    ("Le modèle CP", 18, True, NAVY),
    ("minimize( 500·nbA + 400·nbB )", 15, True, BLUE),
    ("40·nbA + 30·nbB ≥ 300", 14, False, TEXT),
    ("nbA, nbB entiers dans [0, 1000]", 14, False, TEXT),
    ("Résultat : statut Optimal", 18, True, NAVY),
    ("6 bus de 40 places + 2 bus de 30 places", 14, False, TEXT, True),
    ("300 places, coût minimum 3 800 €", 14, False, TEXT, True),
    ("8 bus de 40 places : 4 000 €, donc plus cher", 14, False, TEXT, True),
])
picture(s, "08-cpo-bus-parametres.png", 7.2, 1.5, 5.4, 3.3)
picture(s, "08-cpo-bus-resultats.png", 7.2, 4.95, 5.4, 2.15)

# 7. Comparaison -------------------------------------------------------------
s = base("MIP, CP satisfaction, CP optimisation", "Ce qui change vraiment, c'est l'objectif",
         "La CP n'est pas de l'optimisation par nature : c'est la présence d'un objectif qui fait la différence.")
table(s, 0.7, 1.6, 11.9, [
    ["", "MIP", "CP satisfaction", "CP optimisation"],
    ["Solveur", "CPLEX", "CP Optimizer", "CP Optimizer"],
    ["Objectif", "maximize / minimize", "Aucun", "minimize / maximize"],
    ["Variables", "Entières ou continues", "Entières, contraintes logiques (AllDifferent…)", "Entières"],
    ["Résultat", "Une solution optimale", "Toutes les solutions valides", "Une solution optimale"],
    ["Exemple", "Profit d'une usine", "3 solutions pour 3 variables", "Flotte de bus à 3 800 €"],
], [1.7, 3.0, 3.8, 3.4], row_h=0.72, size=14)
rect(s, 0.7, 6.15, 11.9, 0.85, SURFACE, BORDER)
rect(s, 0.7, 6.15, 0.07, 0.85, PURPLE)
text(s, 0.95, 6.2, 11.5, 0.75, [("À retenir : la CP « pure » ne maximise rien. Elle devient de l'optimisation dès qu'on ajoute un objectif.", 15, True, NAVY)], MSO_ANCHOR.MIDDLE)

# 8. Transport ---------------------------------------------------------------
s = base("Transport : minimiser le coût d'acheminement", "Onglet 4 · POST /solve-transport · CPLEX",
         "Cas équilibré : coût minimum 375 euros avec 5 routes actives. Vérification : 30*1 + 5*5 + 35*4 + 20*5 + 10*8 = 375.")
text(s, 0.7, 1.5, 6.2, 5.6, [
    ("Le problème", 18, True, NAVY),
    ("Des entrepôts avec une offre, des destinations avec une demande, une matrice de coûts unitaires.", 14, False, TEXT),
    ("Cas équilibré", 18, True, NAVY),
    ("Offres : 30, 40, 50 · Demandes : 25, 35, 40", 14, False, TEXT, True),
    ("Résultat : coût minimum 375 €, 5 routes", 14, False, TEXT, True),
    ("Lecture", 18, True, NAVY),
    ("La route la moins chère (A→Z, 1 €) est utilisée à fond", 14, False, TEXT, True),
    ("Le plus cher des entrepôts (C) est le moins sollicité", 14, False, TEXT, True),
    ("Offre totale 120 > demande 100 : le surplus reste en stock", 14, False, TEXT, True),
])
picture(s, "06-transport-equilibre-resultats.png", 7.2, 1.45, 5.4, 5.65)

# 9. Fiabilité ---------------------------------------------------------------
s = base("Validation et sécurité", "Entrées contrôlées côté serveur",
         "debug=True est réservé au développement : à désactiver avant tout déploiement.")
table(s, 0.7, 1.6, 11.9, [
    ["Route", "Limites"],
    ["/solve", "20 contraintes max ; nombres finis, |valeur| ≤ 1 000 000"],
    ["/solve-cp", "min ≤ max, intervalle ≤ 1000 valeurs, entiers, 30 paires d'ordre max"],
    ["/solve-cp-opt", "capacités et coûts ≥ 1, passagers ≥ 0"],
    ["/solve-transport", "1 à 10 sources et destinations, offres et demandes ≥ 0, matrice des coûts cohérente"],
], [2.6, 9.3], row_h=0.62, size=14)
card(s, 0.7, 5.0, 5.8, 1.95, "Bonnes pratiques appliquées", [
    "Écoute sur 127.0.0.1 uniquement",
    "Erreur 400 avec message générique en français",
    "Aucune donnée sensible journalisée",
], size=13)
card(s, 6.8, 5.0, 5.8, 1.95, "À savoir", [
    "debug=True : développement uniquement",
    "CP Optimizer Community : petits modèles",
    "Largement suffisant pour ces exemples",
], accent=PURPLE, size=13)

# 10. Lancer -----------------------------------------------------------------
s = base("Lancer et explorer", "Tout est documenté dans le dépôt",
         "pip install -r requirements.txt puis start.bat. Le guide illustré se trouve dans docs/GUIDE.md.")
card(s, 0.7, 1.6, 5.8, 3.0, "Démarrage rapide", [
    "pip install -r requirements.txt",
    "start.bat  →  http://localhost:5001",
    "python zoocpo_bus.py  (bus en CP)",
    "python solve_transport.py  (transport, 375 €)",
    "python _test_cp_enum.py  (3 solutions)",
], size=14)
card(s, 6.8, 1.6, 5.8, 3.0, "Documentation", [
    "README.md : vue d'ensemble",
    "docs/GUIDE.md : exemples commentés",
    "docs/generate_screenshots.py : captures",
    "docs/build_presentation.py : ce PPT",
], accent=PURPLE, size=14)
rect(s, 0.7, 5.0, 11.9, 1.7, NAVY)
text(s, 1.0, 5.1, 11.3, 1.5, [
    ("Pistes pour aller plus loin", 18, True, WHITE),
    ("Ajouter un objectif à l'onglet CP satisfaction · plus de types de bus · contraintes de transport avec capacité par route", 15, False, RGBColor(0xC9, 0xD3, 0xE6)),
], MSO_ANCHOR.MIDDLE)

prs.save(OUT)
print("OK", OUT)
