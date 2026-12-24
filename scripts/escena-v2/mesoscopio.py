"""Mesoscopio v2 (Propuesta 3 detallada). Modelo paramétrico por módulos.
Copia simplificada para la web de blender/escaner/mesoscopio_v2/src/mesoscopio.py (canal de diseño de piezas):
misma geometría y posiciones, sin barrenos pequeños ni tornillería oculta, y el sinfín como cilindro con estrías.
Marcos: 'm1' (módulo 1: Z = eje óptico hacia el objeto, lente en el origen, Y arriba del módulo, X hacia el brazo),
'arm' (brazo horizontal apuntando a +Y, pivote en el origen), 'carr' (carro del poste, pivote en el origen), 'world'.
"""
import math
import cadquery as cq
from geo import *

PARTS = []
def add(pid, ref, name, module, group, kind, mat, color, shape, frame="world", explode=(0, 0, 0), note="", export=None, infill=0.6):
    if isinstance(shape, cq.Workplane):
        shape = shape.val() if len(shape.vals()) == 1 else cq.Compound.makeCompound(shape.vals())
    PARTS.append(dict(id=pid, ref=ref, name=name, module=module, group=group, kind=kind, mat=mat, color=color,
                      shape=shape, frame=frame, explode=tuple(explode), note=note))

PT = 45.0
XR = 165.0
YR = 50.0
YL = -25.0
ZP_MIN, ZP_MAX = 67.0, 262.0
XW = 228.0
ZW = 42.0
BX0, BX1 = 81.0, 131.0
BN = 20.0
S0, S1 = 22.0, 400.0

# MÓDULO 1
Z_PL0, Z_PL1 = 3.6, 7.6
Z_BX0 = Z_PL1 + 13.0
Z_BACK = Z_BX0 + 1.6
Z_STEP = Z_BX0 + 12.6
Z_BX1 = Z_BX0 + 16.2
Z_G0, Z_G1 = 15.6, 19.6
PIN = (-71.2, 0.0)
EARS = [(sx * 65.0, sy * 65.0) for sx in (-1, 1) for sy in (-1, 1)]
PH = dict(x0=-131.0, x1=31.0, y0=-63.3, y1=14.0, t=8.0)

def m1_parts():
    G = "M1"
    ph = box(PH["x0"], PH["x1"], PH["y0"], PH["y1"], -PH["t"], 0).edges("|Z").fillet(8)
    for dx in (13, 0, -13):
        ph = ph.union(tubez(5.75, 4.4, 0, 1.6, dx, 0))
    add("tel_s24fe", "TEL", "Teléfono", 1, G, "referencia", "—", "phone", ph, "m1", (0, 0, -95))
    add("tel_lentes", "TEL", "Teléfono", 1, G, "referencia", "—", "glass",
        cylz(4.4, 0, 1.2, 13).union(cylz(4.4, 0, 1.2, 0)).union(cylz(4.4, 0, 1.2, -13)), "m1", (0, 0, -95))
    add("tel_pantalla", "TEL", "Teléfono", 1, G, "referencia", "—", "screen",
        box(PH["x0"] + 3, PH["x1"] - 3, PH["y0"] + 3, PH["y1"] - 3, -PH["t"] - 0.3, -PH["t"]), "m1", (0, 0, -95))
    add("m1_junta", "M1-JUNTA", "Junta", 1, G, "comprar", "", "foam", tubez(5.75, 4.0, 1.6, Z_PL0, 0, 0), "m1", (0, 0, -40))
    for i, (px, py) in enumerate([(-115, -48), (-115, 2), (-50, 4), (22, -48)]):
        add(f"m1_almohadilla_{i}", "M1-ALMOH", "Almohadilla", 1, G, "comprar", "", "foam",
            box(px - 5, px + 5, py - 5, py + 5, 0, Z_PL0), "m1", (0, 0, -40))
    pl = box(-140, 62, -72, 62, Z_PL0, Z_PL1)
    for (ex, ey) in EARS:
        if not (-140 <= ex <= 62 and -72 <= ey <= 62):
            sx = 1 if ex > 0 else -1; sy = 1 if ey > 0 else -1
            pl = pl.union(cylz(7, Z_PL0, Z_PL1, ex, ey)).union(box(min(ex, ex - sx * 9), max(ex, ex - sx * 9), min(ey, ey - sy * 9), max(ey, ey - sy * 9), Z_PL0, Z_PL1))
    boss = cylz(28, Z_PL1, Z_PL1 + 4)
    pl = pl.union(boss)
    cone = cq.Workplane("XY").workplane(offset=Z_PL0 - 0.1).circle(9.0).workplane(offset=Z_PL1 + 2.1 - Z_PL0).circle(23.5).loft()
    pl = pl.cut(cone).cut(cylz(24.6, Z_PL1 + 2, Z_PL1 + 4.1))
    for (wx0, wx1) in ((-128, -86), (-60, -30)):
        pl = pl.cut(box(wx0, wx1, -52, -12, Z_PL0 - 1, Z_PL1 + 1).edges("|Z").fillet(5))
    for hx in (-100, -20):
        pl = pl.cut(box(hx - 1.7, hx + 1.7, -70, -58, Z_PL0 - 1, Z_PL1 + 1))
    pl = pl.cut(box(28, 44, -21.7, -18.3, Z_PL0 - 1, Z_PL1 + 1))
    pl = pl.cut(box(-52, -48, 12, 42, Z_PL0 - 1, Z_PL1 + 1))
    for (hx, hy) in EARS + [(50, -17), (50, 17), (57, 0)]:
        pl = pl.cut(cylz(1.7, Z_PL0 - 1, Z_PL1 + 1, hx, hy))
    add("m1_placa", "M1-PLACA", "Placa portacelular", 1, G, "imprimir", "", "print", pl, "m1", (0, 0, 0))
    for i, hx in enumerate((-100, -20)):
        yb = PH["y0"]
        h = box(hx - 8, hx + 8, yb - 8.7, yb, -10.5, Z_PL0).union(box(hx - 8, hx + 8, yb, yb + 4, -10.5, -8.5))
        h = h.cut(cylz(1.6, -6, Z_PL0 + 1, hx, yb - 4.3))
        add(f"m1_gancho_{i}", "M1-GANCHO", "Gancho", 1, G, "imprimir", "", "print", h, "m1", (0, -30, -55))
    st = box(PH["x1"], PH["x1"] + 7, -35, -5, -10.5, Z_PL0).union(box(PH["x1"] - 4, PH["x1"], -35, -5, -10.5, -8.5)).cut(cylz(1.6, -6, Z_PL0 + 1, PH["x1"] + 3.5, -20))
    add("m1_tope", "M1-TOPE", "Tope", 1, G, "imprimir", "", "print", st, "m1", (35, 0, -55))
    yt = PH["y1"]
    jaw = box(-62, -38, yt, yt + 10, -10.5, Z_PL0).union(box(-62, -38, yt - 4, yt, -10.5, -8.5)).union(box(-51.8, -48.2, yt + 1, yt + 9, Z_PL0, Z_PL1 + 3))
    jaw = jaw.cut(cyly(1.7, yt + 2, yt + 11, -50, -4))
    add("m1_mordaza", "M1-MORDAZA", "Mordaza", 1, G, "imprimir", "", "print", jaw, "m1", (0, 35, -55))
    sb = box(-64, -36, 44, 50, -10.5, Z_PL0).cut(cyly(1.7, 43, 51, -50, -4))
    add("m1_bloque_resorte", "M1-BLOQUE", "Bloque", 1, G, "imprimir", "", "print", sb, "m1", (0, 55, -55))
    for i, sx in enumerate((-58, -42)):
        add(f"m1_resorte_{i}", "M1-RESORTE", "Resorte", 1, G, "comprar", "", "steel",
            tubey(2.5, 1.9, yt + 10, 44, sx, -4), "m1", (0, 45, -55))
    add("m1_guia_mordaza", "M1-GUIA", "Tornillo guía", 1, G, "comprar", "", "steel",
        cyly(1.5, yt + 2, 51, -50, -4).union(cyly(2.75, 50, 53, -50, -4)), "m1", (0, 70, -55))
    for i, (ex, ey) in enumerate(EARS):
        add(f"m1_separador_{i}", "M1-SEP", "Separador", 1, G, "comprar", "", "brass",
            cq.Workplane("XY").workplane(offset=Z_PL1).center(ex, ey).polygon(6, 5.5 / math.cos(math.pi / 6)).extrude(13).cut(cylz(1.5, Z_PL1 - 1, Z_BX0 + 1, ex, ey)),
            "m1", (0, 0, 30))
    sr = tubez(24.5, 23.0, Z_PL1 + 2, Z_PL1 + 4).union(tubez(27, 23.0, Z_PL1 + 4, Z_PL1 + 5.5))
    add("m1_aro_reductor", "M1-ARO", "Aro reductor", 1, G, "comprar", "", "alu", sr, "m1", (0, 0, 22))
    zf = Z_PL1 + 5.5
    filt = tubez(27, 23.0, zf, zf + 2).union(tubez(27.75, 23.5, zf + 2, Z_G1))
    add("m1_filtro", "M1-FILTRO", "Filtro polarizador", 1, G, "tengo", "", "alu", filt, "m1", (0, 0, 40))
    add("m1_filtro_vidrio", "M1-FILTRO", "Filtro polarizador", 1, G, "tengo", "", "glass", cylz(23.5, zf + 3, zf + 4), "m1", (0, 0, 40))
    ring = gear(1.0, 72, Z_G1 - Z_G0, 0, Z_G0).cut(cylz(27.85, Z_G0 - 1, Z_G1 + 1))
    add("m1_corona", "M1-CORONA", "Corona", 1, G, "imprimir", "", "print", ring, "m1", (0, 0, 58))
    pin = gear(1.0, 70, Z_G1 - Z_G0, 0, Z_G0).rotate((0, 0, 0), (0, 0, 1), 180.0 / 70).translate((PIN[0], PIN[1], 0))
    pin = pin.cut(cylz(1.65, Z_G0 - 1, Z_G1 + 1, *PIN)).cut(cylz(2.55, Z_G1 - 3.2, Z_G1 + 1, *PIN)).cut(box(PIN[0] - 3, PIN[0] + 3, PIN[1] - 10, PIN[1] + 10, Z_G1 - 1.6, Z_G1 + 1))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        pin = pin.cut(cylz(7.5, Z_G0 - 1, Z_G1 + 1, PIN[0] + 20 * math.cos(a), PIN[1] + 20 * math.sin(a)))
    add("m1_pinon", "M1-PINON", "Piñón", 1, G, "imprimir", "", "print", pin, "m1", (-40, 0, 58))
    add("m1_sep_pinon", "M1-SEPPIN", "Separador del piñón", 1, G, "imprimir", "", "print",
        tubez(3.5, 1.7, Z_PL1, Z_G0, *PIN), "m1", (-40, 0, 30))
    bx = box(-62, 62, -62, 62, Z_BX0, Z_BX1)
    for (ex, ey) in EARS:
        bx = bx.union(cylz(4.5, Z_BX0, Z_BX1, ex, ey)).union(
            box(min(ex, ex * 0.9), max(ex, ex * 0.9), min(ey, ey * 0.9), max(ey, ey * 0.9), Z_BX0, Z_BX1))
    bx = bx.union(cyly(6.5, -69, -61, 0, Z_BX0 + 5.9))
    for yb_ in (-16.0, 27.0):
        bx = bx.union(cylx(3.5, -66, -61, yb_, Z_BX0 + 8.5))
    bx = bx.cut(box(-59.4, 59.4, -59.4, 59.4, Z_BACK, Z_STEP)).cut(box(-60.4, 60.4, -60.4, 60.4, Z_STEP, Z_BX1 + 1))
    bx = bx.union(tubez(45.6, 43, Z_BACK - 0.1, Z_STEP)).union(tubez(44.6, 43, Z_STEP, Z_BX1)).cut(cylz(43, Z_BX0 - 1, Z_BX1 + 1))
    for (ex, ey) in EARS:
        bx = bx.cut(cylz(2.0, Z_BX1 - 6, Z_BX1 + 1, ex, ey)).cut(cylz(2.0, Z_BX0 - 1, Z_BX0 + 6, ex, ey))
    bx = bx.cut(cyly(4.8, -70, -62.5, 0, Z_BX0 + 5.9))
    for yb_ in (-16.0, 27.0):
        bx = bx.cut(cylx(2.0, -67, -62.6, yb_, Z_BX0 + 8.5))
    add("m1_caja_luz", "M1-CAJA", "Caja de luz", 1, G, "imprimir", "", "print", bx, "m1", (0, 0, 85))
    add("m1_inserto_tripie", "M1-INS14", "Inserto", 1, G, "comprar", "", "brass",
        tubey(4.8, 3.2, -69, -62.6, 0, Z_BX0 + 5.9), "m1", (0, -30, 85))
    bars = [(-47.5, 52.5, 47.5, 57.5), (47.5, 57.5, -52.5, 47.5), (-52.5, 47.5, -57.5, -47.5), (-57.5, -47.5, -47.5, 52.5)]
    for i, (x0, x1, y0, y1) in enumerate(bars):
        add(f"m1_barra_{i}", "M1-BARRA", "Barra", 1, G, "comprar", "", "alu", box(x0, x1, y0, y1, Z_BACK, Z_BACK + 2), "m1", (0, 0, 108))
        hor = (x1 - x0) > (y1 - y0)
        led = box(x0, x1, y0 + 1, y1 - 1, Z_BACK + 2, Z_BACK + 3) if hor else box(x0 + 1, x1 - 1, y0, y1, Z_BACK + 2, Z_BACK + 3)
        add(f"m1_led_{i}", "M1-LED", "Tira LED", 1, G, "tengo", "", "led", led, "m1", (0, 0, 118))
    dif = box(-60.3, 60.3, -60.3, 60.3, Z_STEP, Z_STEP + 2).cut(cylz(44.7, Z_STEP - 1, Z_STEP + 3))
    add("m1_difusor", "M1-DIF", "Difusor", 1, G, "láser", "", "opal", dif, "m1", (0, 0, 135))
    film = box(-62, 62, -62, 62, Z_BX1, Z_BX1 + 0.2).cut(cylz(44.7, Z_BX1 - 1, Z_BX1 + 1))
    add("m1_pelicula", "M1-PEL", "Película polarizadora", 1, G, "tengo", "", "film", film, "m1", (0, 0, 152))
    zf0 = Z_BX1 + 0.2
    fr = box(-64, 64, -64, 64, zf0, zf0 + 3.2).cut(box(-58, 58, -58, 58, zf0 - 1, zf0 + 4))
    for s_ in (-1, 1):
        fr = fr.union(box(-50, 50, s_ * 62.2 if s_ > 0 else -64, 64 if s_ > 0 else -62.2, zf0 - 4, zf0))
        fr = fr.union(box(s_ * 62.2 if s_ > 0 else -64, 64 if s_ > 0 else -62.2, -50, 50, zf0 - 4, zf0))
    for (ex, ey) in EARS:
        fr = fr.union(cylz(4.5, zf0, zf0 + 3.2, ex, ey)).cut(cylz(1.7, zf0 - 1, zf0 + 4, ex, ey))
    add("m1_marco", "M1-MARCO", "Marco frontal", 1, G, "imprimir", "", "print", fr, "m1", (0, 0, 170))
    ir = tubez(48, 42, zf0, zf0 + 3.2).union(tubez(42.95, 41.95, zf0 - 4, zf0))
    add("m1_anillo", "M1-ANILLO", "Anillo interior", 1, G, "imprimir", "", "print", ir, "m1", (0, 0, 190))
    for i, (ex, ey) in enumerate(EARS):
        add(f"m1_tornillo_marco_{i}", "M1-TM3x8", "Tornillo", 1, G, "comprar", "", "steel",
            screw(3, 8, z_top=zf0 + 3.2, x=ex, y=ey), "m1", (0, 0, 205))
    br = box(44, 62.6, -25, 25, Z_PL1, Z_PL1 + 4).union(box(62.6, 67.6, -25, 25, -40, Z_BX1 - 4.3))
    br = br.union(box(56, 62.6, -25, 25, Z_PL1 + 4, Z_PL1 + 8))
    for (hx, hy) in [(50, -17), (50, 17), (57, 0)]:
        br = br.cut(cylz(1.7, Z_PL1 - 1, Z_PL1 + 10, hx, hy))
    for zz in (-20.0, -34.0):
        br = br.cut(box(61, 69, -26, -5, zz - 2.2, zz + 2.2)).cut(cylx(2.2, 61, 69, -5, zz))
    add("m1_mensula", "M1-MENSULA", "Ménsula al brazo", 1, G, "imprimir", "", "print", br, "m1", (75, 0, 0))
    for i, (hx, hy) in enumerate([(50, -17), (50, 17), (57, 0)]):
        add(f"m1_tornillo_mensula_{i}", "M1-TM3x12", "Tornillo", 1, G, "comprar", "", "steel",
            screw(3, 12, z_top=Z_PL1 + 4 if hx < 56 else Z_PL1 + 8, x=hx, y=hy), "m1", (75, 0, 30))

m1_parts()

# MÓDULO 4 — servo del filtro
def sg90(zc, x, y):
    case = box(x - 6.1, x + 6.1, y - 5.9, y + 16.6, zc, zc + 22.7)
    tabs = box(x - 6.1, x + 6.1, y + 5.35 - 16.1, y + 5.35 + 16.1, zc + 4.3, zc + 6.8)
    for hy in (5.35 - 13.9, 5.35 + 13.9):
        tabs = tabs.cut(cylz(1.0, zc, zc + 8, x, y + hy))
    return case.union(tabs).union(cylz(5.9, zc - 3.5, zc, x, y)).union(cylz(2.4, zc - 6.5, zc - 3.5, x, y))

def m4_parts():
    G = "M4"; zc = Z_G1 - 3.0 + 6.5 + 0.5
    add("m4_servo", "M4-SG90", "Servo", 4, G, "tengo", "", "servo", sg90(zc, PIN[0], PIN[1]), "m1", (-35, 0, 60))
    zb0 = zc + 4.3 - 2.5
    sb = box(-80, -66.4, -20, 31, zb0, zb0 + 2.5).cut(box(PIN[0] - 6.4, PIN[0] + 6.4, PIN[1] - 6.2, PIN[1] + 16.9, zb0 - 1, zb0 + 4))
    for yb_ in (-16.0, 27.0):
        sb = sb.union(box(-68.4, -66.4, yb_ - 4, yb_ + 4, zb0, Z_BX0 + 12.0)).cut(cylx(1.7, -70, -65, yb_, Z_BX0 + 8.5))
        sb = sb.cut(cylx(3.1, -75, -68.4, yb_, Z_BX0 + 8.5))
    add("m4_soporte", "M4-SOPORTE", "Soporte del servo", 4, G, "imprimir", "", "print", sb, "m1", (-35, 0, 35))
m4_parts()

# MÓDULO 2
def nema17(L=40.0):
    b = box(-21.15, 21.15, -21.15, 21.15, -L, 0).edges("|Z").chamfer(4)
    b = b.union(cylz(11, 0, 2)).union(cylz(2.5, 2, 24))
    return b

def bearing(d, D, w):
    return tubez(D / 2, d / 2, 0, w)

def m2_parts():
    G = "M2A"
    base = box(-160, 265, -215, 225, -6, 0).cut(cylz(11.5, -7, 1, -58.6, 0))
    add("m2_base", "M2-BASE", "Base", 2, G, "láser", "", "acr", base, "world")
    for i, (lx, ly) in enumerate([(-145, -200), (-145, 210), (250, -200), (250, 210)]):
        add(f"m2_pata_{i}", "M2-PATA", "Pata", 2, G, "imprimir", "", "print", cylz(12, -56, -6, lx, ly), "world", (0, 0, -45))
    add("m2_motor_m1", "M2-M1", "Motor del plato", 2, G, "tengo", "", "motor", nema17().translate((-58.6, 0, -6)), "world", (0, 0, -85))
    p20 = cylz(8, 2, 3).union(cylz(6.1, 3, 10)).union(cylz(8, 10, 11)).union(cylz(8, 11, 18)).cut(cylz(2.5, 0, 20)).translate((-58.6, 0, 0))
    add("m2_polea20", "M2-P20", "Polea 20T", 2, G, "tengo", "", "alu", p20, "world", (0, 0, 35))
    p60 = cylz(21, 2, 3).union(cylz(19.1, 3, 10)).union(cylz(21, 10, 11)).union(cylz(12.5, 11, 18)).cut(cylz(2.5, 0, 20))
    add("m2_polea60", "M2-P60", "Polea 60T", 2, G, "imprimir", "", "print", p60, "world", (0, 0, 35))
    belt = hull2((0, 0), 20.3, (-58.6, 0), 7.3, 3.5, 9.5).cut(hull2((0, 0), 19.1, (-58.6, 0), 6.1, 3.0, 10.0))
    add("m2_banda", "M2-BANDA", "Banda", 2, G, "comprar", "", "belt", belt, "world", (0, 0, 25))
    shp = hull2((0, 0), 66, (-58.6, 0), 16, 0, 38)
    cav = hull2((0, 0), 63.6, (-58.6, 0), 13.6, -1, 34)
    hs = shp.cut(cav)
    hs = hs.union(cylz(11, 19, 34)).cut(cylz(16, 33.9, 39))
    BALLS = [(42 * math.cos(math.radians(a)), 42 * math.sin(math.radians(a))) for a in (30, 150, 270)]
    for (bx_, by_) in BALLS:
        hs = hs.union(cylz(13, 26, 38, bx_, by_)).cut(cylz(11.1, 27, 39, bx_, by_))
    hs = hs.cut(cylz(8.0, 18.9, 25, 0, 0)).cut(cylz(8.0, 28.5, 35)).cut(cylz(3.0, 18, 40))
    add("m2_carcasa_plato", "M2-CARCASA", "Carcasa del plato", 2, G, "imprimir", "", "print", hs, "world", (0, 0, 70))
    add("m2_eje_plato", "M2-EJE5", "Eje del plato", 2, G, "tengo", "", "steel", cylz(2.5, 3, 41), "world", (0, 0, 135))
    for i, (bx_, by_) in enumerate(BALLS):
        bt = cylz(11, 28, 38, bx_, by_).union(cq.Workplane("XY").sphere(6).translate((bx_, by_, 36)))
        add(f"m2_bola_{i}", "M2-BOLA", "Bola transportadora", 2, G, "tengo", "", "steel", bt, "world", (0, 0, 125))
    hub = cylz(15, 34.5, 42).cut(cylz(2.55, 34, 43))
    add("m2_cubo_plato", "M2-CUBO", "Cubo del plato", 2, G, "imprimir", "", "print", hub, "world", (0, 0, 150))
    plate = cylz(55, PT - 3, PT)
    add("m2_plato", "M2-PLATO", "Plato", 2, G, "láser", "", "acr", plate, "world", (0, 0, 170))
    add("m2_fondo", "M2-FONDO", "Fondo negro", 2, G, "láser", "", "acr", box(-140, 140, -191.5, -188.5, 3, 423), "world", (0, -60, 30))
    for i, fx in enumerate((-100.0, 100.0)):
        ft = box(fx - 22, fx + 22, -205, -175, 0, 20).cut(box(fx - 23, fx + 23, -191.7, -188.3, 3, 21))
        add(f"m2_pie_fondo_{i}", "M2-PIEFONDO", "Pie del fondo", 2, G, "imprimir", "", "print", ft, "world", (0, -60, 0))
    eb = box(40, 190, 60, 170, -46, -6).cut(box(42.4, 187.6, 62.4, 167.6, -43.6, -5))
    add("m2_caja_electronica", "M2-CAJA", "Caja de electrónica", 2, G, "imprimir", "", "print", eb, "world", (0, 0, -60))

    G = "M2B"
    ft = box(140, 190, -70, 70, 0, 40)
    for sy in (-1, 1):
        ft = ft.union(cq.Workplane("XZ").polyline([(115, 0), (140, 0), (140, 38)]).close().extrude(-8).translate((0, sy * 62 - 4, 0)))
        ft = ft.cut(cylz(5.1, 2, 41, XR, sy * YR))
    add("m2_pie_poste", "M2-PIE", "Pie del poste", 2, G, "imprimir", "", "print", ft, "world", (0, 0, -40))
    for i, sy in enumerate((-1, 1)):
        add(f"m2_guia_{i}", "M2-GUIA", "Guía", 2, G, "tengo", "", "steel", cylz(5, 2, 352, XR, sy * YR), "world")
    cap = box(140, 190, -70, 70, 335, 357)
    for sy in (-1, 1):
        cap = cap.cut(cylz(5.1, 334, 352, XR, sy * YR))
    cap = cap.cut(cylz(11.05, 350, 358, XR, YL)).cut(cylz(4.6, 334, 358, XR, YL))
    add("m2_cabeza_poste", "M2-CABEZA", "Cabeza del poste", 2, G, "imprimir", "", "print", cap, "world", (0, 0, 70))
    cb = box(140, 200, -63, 63, -15, 65)
    for sy in (-1, 1):
        cb = cb.cut(cylz(9.55, -16, 66, XR, sy * YR))
    cb = cb.cut(cylx(4.3, 139, 201)).cut(cylx(11.05, 139, 147)).cut(cylx(11.05, 193, 201))
    cb = cb.cut(cylz(5.3, -16, 66, XR, YL)).cut(cylz(11.2, 61.5, 66, XR, YL))
    add("m2_carro_poste", "M2-CARRO", "Carro del poste", 2, G, "imprimir", "", "print", cb, "carr")
    for i, (sy, z0) in enumerate([(-1, -13), (-1, 34), (1, -13), (1, 34)]):
        add(f"m2_lm10uu_{i}", "M2-LM10", "LM10UU", 2, G, "tengo", "", "steel", tubez(9.5, 5, z0, z0 + 29, XR, sy * YR), "carr", (0, sy * 40, 0))
    for i, x0 in enumerate((140.0, 193.0)):
        add(f"m2_balero608_{i}", "M2-608", "608ZZ", 2, G, "comprar", "", "steel", tubex(11, 4, x0, x0 + 7), "carr")
    for i, sy in enumerate((-1, 1)):
        cl = tubez(13, 5.05, -30, -15, XR, sy * YR).cut(box(XR - 14, XR - 4, sy * YR - 0.8, sy * YR + 0.8, -31, -14))
        cl = cl.union(box(XR - 22, XR - 12, sy * YR - 6, sy * YR + 6, -30, -15)).cut(box(XR - 23, XR - 11, sy * YR - 0.8, sy * YR + 0.8, -31, -14))
        add(f"m2_abrazadera_{i}", "M2-ABRAZ", "Abrazadera", 2, G, "imprimir", "", "print", cl, "carr", (0, 0, -35))
    add("m2_eje_pivote", "M2-EJE8", "Eje del pivote", 2, G, "comprar", "", "steel", cylx(4, 100, 240), "carr")
    add("m2_sep_interior", "M2-SEPI", "Separador", 2, G, "imprimir", "", "print", tubex(7, 4.2, 134, 140), "carr")
    add("m2_sep_exterior", "M2-SEPE", "Separador", 2, G, "imprimir", "", "print", tubex(7, 4.2, 200, 224), "carr")
    wh = to_x(gear(1.0, 72, 8, 0, 0).rotate((0, 0, 0), (0, 0, 1), 2.5)).translate((XW - 4, 0, 0)).union(tubex(10, 4, XW + 4, XW + 14))
    wh = wh.cut(cylx(4.05, XW - 5, XW + 15))
    for k in range(6):
        a = math.radians(60 * k)
        wh = wh.cut(cylx(6.5, XW - 5, XW + 5, 22 * math.cos(a), 22 * math.sin(a)))
    add("m2_rueda", "M2-RUEDA", "Rueda del sinfín", 2, G, "imprimir", "", "print", wh, "carr")
    # Sinfín: en la web basta un cilindro con estrías (la hélice real pesa 38 MB en STL).
    sin = cylz(6.0, -9, 9)
    for k in range(6):
        sin = sin.union(tubez(7.0, 5.0, -8 + 3.0 * k, -7 + 3.0 * k))
    add("m2_sinfin", "M2-SINFIN", "Sinfín", 2, G, "imprimir", "", "print", to_y(sin).translate((XW, 0, ZW)), "carr")
    add("m2_eje_sinfin", "M2-EJE5S", "Eje del sinfín", 2, G, "tengo", "", "steel", cyly(2.5, -42, 30, XW, ZW), "carr")
    add("m2_cople", "M2-COPLE", "Cople", 2, G, "tengo", "", "alu", tubey(9.5, 2.5, -55, -30, XW, ZW), "carr")
    m2m = nema17().rotate((0, 0, 0), (1, 0, 0), -90).translate((XW, -67, ZW))
    add("m2_motor_m2", "M2-M2", "Motor del brazo", 2, G, "tengo", "", "motor", m2m, "carr")
    wb = box(200, 205, -67, 32, 18, 65)
    for (yy0, yy1) in ((23, 29), (-29, -23)):
        wb = wb.union(box(205, 240, yy0, yy1, 31, 53)).cut(cyly(2.8, yy0 - 1, yy1 + 1, XW, ZW))
    wb = wb.union(box(205, 251, -67, -64, 19, 65)).cut(cyly(11.5, -68, -63, XW, ZW))
    add("m2_soporte_sinfin", "M2-SOPSIN", "Soporte del sinfín", 2, G, "imprimir", "", "print", wb, "carr")
    hb = cylx(26, 76, 134).union(box(76, 134, 0, 64, -24, 24))
    hb = hb.cut(box(BX0 - 0.2, BX1 + 0.2, S0, 65, -BN - 0.2, BN + 0.2))
    hb = hb.cut(cylx(4.05, 100, 135))
    add("m2_cubo_brazo", "M2-CUBOB", "Cubo del brazo", 2, G, "imprimir", "", "print", hb, "arm")
    add("m2_viga_sup", "M2-VIGAH", "Viga", 2, G, "láser", "", "acr", box(BX0, BX1, S0, S1, BN - 3, BN), "arm")
    add("m2_viga_inf", "M2-VIGAH", "Viga", 2, G, "láser", "", "acr", box(BX0, BX1, S0, S1, -BN, -BN + 3), "arm")
    add("m2_viga_lat0", "M2-VIGAL", "Viga", 2, G, "láser", "", "acr", box(BX0, BX0 + 3, S0, S1, -BN + 3, BN - 3), "arm")
    add("m2_viga_lat1", "M2-VIGAL", "Viga", 2, G, "láser", "", "acr", box(BX1 - 3, BX1, S0, S1, -BN + 3, BN - 3), "arm")
    add("m2_tapa_viga", "M2-TAPAV", "Tapón de la viga", 2, G, "imprimir", "", "print",
        box(BX0, BX1, S1, S1 + 4, -BN, BN).union(box(BX0 + 3.2, BX1 - 3.2, S1 - 8, S1, -BN + 3.2, BN - 3.2)), "arm")
m2_parts()

def sleeve_parts(d):
    """Carro del brazo en la distancia d (lente-pivote). Marco 'arm'."""
    PARTS[:] = [p for p in PARTS if not p.get("sleeve")]
    n0 = len(PARTS)
    G = "M2B"; s0, s1 = d - 10, d + 50
    sv = box(67.6, BX1 + 5.4, s0, s1, -BN - 5.4, BN + 5.4).cut(box(BX0 - 0.4, BX1 + 0.4, s0 - 1, s1 + 1, -BN - 0.4, BN + 0.4))
    sv = sv.union(box(62.6, 67.6, s0, s1, -BN - 10.4, -BN - 5.4))
    for zz in (20.0, 34.0):
        sv = sv.cut(cylx(2.8, 66, 74.6, d + zz, -5)).cut(cylx(2.0, 66, 81, d + zz, -5))
    add("m2_carro_brazo", "M2-CARROB", "Carro del brazo", 2, G, "imprimir", "", "print", sv, "arm")
    kn = knob(9, 10, 0).translate(((BX0 + BX1) / 2, d + 20, BN + 5.4)).union(cylz(2.5, BN, BN + 5.4, (BX0 + BX1) / 2, d + 20))
    add("m2_perilla_dist", "M2-PERM5", "Perilla de distancia", 2, G, "imprimir", "", "print", kn, "arm")
    for i, zz in enumerate((20.0, 34.0)):
        k = cylx(7, 54.6, 62.6, d + zz, -5).union(cylx(2.0, 62.6, 76, d + zz, -5))
        add(f"m2_perilla_mod_{i}", "M2-PERM4", "Perilla del módulo", 2, G, "imprimir", "", "print", k, "arm")
    for p in PARTS[n0:]: p["sleeve"] = True

# MÓDULO 3 — husillo y manivela
def m3_parts():
    G = "M3"
    add("m3_husillo", "M3-HUS", "Husillo", 3, G, "comprar", "", "steel", cylz(4, 76, 376, XR, YL), "world")
    nut = cylz(5.1, 50, 65, XR, YL).union(cylz(11, 61.5, 65, XR, YL)).cut(cylz(4, 40, 70, XR, YL))
    add("m3_tuerca", "M3-TUERCA", "Tuerca", 3, G, "comprar", "", "brass", nut, "carr")
    add("m3_balero608", "M2-608", "608ZZ", 3, G, "comprar", "", "steel", bearing(8, 22, 7).translate((XR, YL, 350)), "world")
    add("m3_collarin_sup", "M3-COLL", "Collarín", 3, G, "comprar", "", "steel", tubez(7.5, 4, 357.5, 365, XR, YL), "world")
    cr = cylz(9, 366, 376, XR, YL).union(box(XR - 5, XR + 5, YL, YL + 45, 366, 372)).union(cylz(6, 366, 372, XR, YL + 45))
    cr = cr.cut(cylz(4.05, 360, 380, XR, YL)).cut(cylz(1.6, 360, 380, XR, YL + 45))
    add("m3_manivela", "M3-MANIV", "Manivela", 3, G, "imprimir", "", "print", cr, "world")
    add("m3_mango", "M3-MANGO", "Mango", 3, G, "imprimir", "", "print", tubez(5.5, 1.7, 372, 392, XR, YL + 45).union(cylz(1.5, 366, 394, XR, YL + 45)), "world")
m3_parts()
