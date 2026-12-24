"""Arma la escena web del inicio con el mesoscopio v2.
Salida: escena.json + escena.bin (mallas por nodo y material, árbol de nodos y muestras de la animación),
que tools/armar.mjs convierte en GLB.

Unidades del modelo: mm, Z arriba. El nodo raíz pasa a metros y a Y arriba (glTF).
"""
import json, math, sys, base64
import numpy as np
import mesoscopio as M

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
TOL, ANG = 0.25, 0.35
FPS = 30
D0 = 200.0
M.sleeve_parts(D0)

# ------------------------------------------------------------------ materiales (sRGB hex -> factores lineales)
def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]

MATS = {
    "print":  dict(color="#3F8F8A", rough=0.62, metal=0.0),
    "acr":    dict(color="#3A3D45", rough=0.32, metal=0.0),
    "flock":  dict(color="#141519", rough=0.95, metal=0.0),
    "steel":  dict(color="#B9BEC6", rough=0.30, metal=0.9),
    "alu":    dict(color="#D5D8DD", rough=0.35, metal=0.9),
    "brass":  dict(color="#C9A04A", rough=0.35, metal=0.9),
    "motor":  dict(color="#3B3F47", rough=0.50, metal=0.3),
    "phone":  dict(color="#4A5878", rough=0.40, metal=0.2),
    "screen": dict(color="#1C2A44", rough=0.15, metal=0.0),
    "glass":  dict(color="#9FB7C9", rough=0.05, metal=0.0, alpha=0.45),
    "film":   dict(color="#7C64B8", rough=0.20, metal=0.0, alpha=0.55),
    "opal":   dict(color="#F2F2F0", rough=0.50, metal=0.0, alpha=0.80, emissive="#FFF3DC", emissive_strength=0.6),
    "led":    dict(color="#FFE9A8", rough=0.40, metal=0.0, emissive="#FFE9A8", emissive_strength=1.5),
    "foam":   dict(color="#1A1A1A", rough=0.95, metal=0.0),
    "belt":   dict(color="#1E1E1E", rough=0.85, metal=0.0),
    "servo":  dict(color="#3E5FC4", rough=0.45, metal=0.0),
}
for m in MATS.values():
    m["base"] = lin(m["color"]) + [m.get("alpha", 1.0)]
    if "emissive" in m: m["emissive_lin"] = lin(m["emissive"])
FLOCK = {"m2_fondo", "m2_plato"}

# ------------------------------------------------------------------ árbol de nodos (marco Z arriba, mm)
# Cada parte va a un nodo; las piezas que giran sobre un eje propio se trasladan a su pivote.
TURN = {"m2_plato", "m2_cubo_plato", "m2_eje_plato", "m2_polea60"}
CRANK = {"m3_manivela", "m3_mango"}
FILT = {"m1_corona", "m1_filtro", "m1_filtro_vidrio"}
WHEEL = {"m2_rueda", "m2_eje_pivote"}
WORM = {"m2_sinfin", "m2_eje_sinfin", "m2_cople"}
PIV = {"Polea20": (-58.6, 0, 0), "Manivela": (M.XR, M.YL, 0), "Sinfin": (M.XW, 0, M.ZW), "Pinon": (M.PIN[0], M.PIN[1], 0)}

def node_of(p):
    i, fr = p["id"], p["frame"]
    if i in TURN: return "Plato"
    if i == "m2_polea20": return "Polea20"
    if i in CRANK: return "Manivela"
    if i in FILT: return "Filtro"
    if i == "m1_pinon": return "Pinon"
    if i in WHEEL: return "Rueda"
    if i in WORM: return "Sinfin"
    if fr == "world": return "Fijo"
    if fr == "carr": return "Carro"
    if fr == "arm": return "CarroBrazo" if p.get("sleeve") else "Brazo"
    if fr == "m1": return "Modulo1"
    raise ValueError(i)

PARENT = {"Mesoscopio": None, "Fijo": "Mesoscopio", "Plato": "Mesoscopio", "Objeto": "Plato", "Polea20": "Mesoscopio",
          "Manivela": "Mesoscopio", "Carro": "Mesoscopio", "Rueda": "Carro", "Sinfin": "Carro", "Brazo": "Carro",
          "CarroBrazo": "Brazo", "Modulo1": "CarroBrazo", "Filtro": "Modulo1", "Pinon": "Modulo1", "LUZ_Anillo": "Modulo1"}

# ------------------------------------------------------------------ teselado
def tess(shape, off):
    shape.mesh(TOL, ANG)
    P, N, I = [], [], []
    base = 0
    for f in shape.Faces():
        v, t = f.tessellate(TOL, ANG)
        if not t: continue
        v = np.array([[q.x, q.y, q.z] for q in v], dtype=np.float64) - off
        t = np.array(t, dtype=np.int64)
        a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
        fn = np.cross(b - a, c - a)
        vn = np.zeros_like(v)
        for k in range(3): np.add.at(vn, t[:, k], fn)
        ln = np.linalg.norm(vn, axis=1, keepdims=True); ln[ln == 0] = 1
        P.append(v); N.append(vn / ln); I.append(t + base); base += len(v)
    if not P: return None
    return np.vstack(P), np.vstack(N), np.vstack(I)

groups = {}   # (node, mat) -> list of (P, N, I)
ntri = {}
for p in M.PARTS:
    nd = node_of(p)
    mat = "flock" if p["id"] in FLOCK else p["color"]
    off = np.array(PIV.get(nd, (0, 0, 0)), dtype=np.float64)
    r = tess(p["shape"], off)
    if r is None: continue
    groups.setdefault((nd, mat), []).append(r)
    ntri[p["id"]] = len(r[2])

blob = bytearray()
def put(arr, dtype):
    global blob
    while len(blob) % 4: blob.append(0)
    o = len(blob); b = np.ascontiguousarray(arr, dtype=dtype).tobytes(); blob += b
    return dict(offset=o, length=len(b))

meshes = {}
for (nd, mat), lst in groups.items():
    P = []; N = []; I = []; base = 0
    for (p_, n_, i_) in lst:
        P.append(p_); N.append(n_); I.append(i_ + base); base += len(p_)
    P = np.vstack(P); N = np.vstack(N); I = np.vstack(I)
    meshes.setdefault(nd, []).append(dict(material=mat, count=len(P), tris=len(I),
                                          position=put(P, "<f4"), normal=put(N, "<f4"), index=put(I.reshape(-1), "<u4")))

# ------------------------------------------------------------------ utilidades de animación
def quat_axis(ax, deg):
    a = math.radians(deg) / 2; s = math.sin(a)
    return [ax[0] * s, ax[1] * s, ax[2] * s, math.cos(a)]

def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz]

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def seg(t, t0, t1): return ease((t - t0) / (t1 - t0))

def to_gl(v):  # mm, Z arriba -> m, Y arriba
    return np.array([v[0], v[2], -v[1]], dtype=np.float64) * 0.001

def look_quat(pos, tgt):
    """Cuaternión de una cámara glTF (mira a -Z, arriba +Y) en pos mirando a tgt (coordenadas glTF)."""
    f = tgt - pos; f /= np.linalg.norm(f)
    z = -f; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    R = np.array([x, y, z]).T
    w = math.sqrt(max(0, 1 + R[0, 0] + R[1, 1] + R[2, 2])) / 2
    if w > 1e-6:
        return [(R[2, 1] - R[1, 2]) / (4 * w), (R[0, 2] - R[2, 0]) / (4 * w), (R[1, 0] - R[0, 1]) / (4 * w), w]
    i = int(np.argmax([R[0, 0], R[1, 1], R[2, 2]]))
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(max(0, 1 + R[i, i] - R[j, j] - R[k, k])) * 2
    q = [0, 0, 0, 0]; q[i] = s / 4; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s; q[3] = (R[k, j] - R[j, k]) / s
    return q

def orbit(tgt, r, az, el):
    a = math.radians(az); e = math.radians(el)
    return (tgt[0] + r * math.cos(e) * math.cos(a), tgt[1] + r * math.cos(e) * math.sin(a), tgt[2] + r * math.sin(e))

# ------------------------------------------------------------------ guion
# Cada sección: (cámara, inicio, fin). Los textos viven en src/data/escaner.ts.
SECCIONES = [
    ("CAM_01_Objeto",    0.0,  4.0),
    ("CAM_02_Altura",    4.0,  8.5),
    ("CAM_03_Luz",       8.5, 13.0),
    ("CAM_04_Giro",     13.0, 18.5),
    ("CAM_05_Brazo",    18.5, 25.0),
    ("CAM_06_Voltear",  25.0, 29.5),
    ("CAM_07_Modelo",   29.5, 33.5),
]
DUR = SECCIONES[-1][2]
OBJ_Z = M.PT            # cara superior del plato
OBJ_C = 21.0            # media altura de la calabaza escaneada (mm)
ZP0, ZP1 = 140.0, 78.0  # altura del pivote: inicial y centrada en el objeto
DD0 = 280.0             # distancia inicial del teléfono

def estado(t):
    s = dict(zp=ZP0, th=0.0, d=DD0, tt=0.0, psi=0.0, flash=0.0, drop=50.0, flip=0.0, lift=0.0)
    # 1. objeto al plato
    s["drop"] = 50.0 * (1 - seg(t, 0.8, 3.0))
    # 2. altura (manivela) y distancia
    s["zp"] = lerp(ZP0, ZP1, seg(t, 4.6, 7.0))
    s["d"] = lerp(DD0, D0, seg(t, 6.6, 8.2))
    # 3. luz y filtro
    s["flash"] = 0.15 + 0.85 * seg(t, 8.8, 9.6)
    s["psi"] = 90.0 * seg(t, 10.0, 12.2)
    # 4. mesa gira: 8 tomas de 45°
    tt = 0.0
    def pasos(t0, t1, n, vuelta):
        per = (t1 - t0) / n
        k = int(max(0, min(n, (t - t0) // per))) if t >= t0 else 0
        if t >= t1: return vuelta, False
        if t < t0: return 0.0, False
        fr = (t - t0) / per - k
        ang = vuelta / n * (k + ease(min(1.0, fr / 0.45)))
        foto = 0.55 < fr < 0.9
        return ang, foto
    a, foto1 = pasos(13.6, 18.2, 8, 360.0)
    tt += a
    # 5. el brazo sube por anillos con una vuelta corta en cada uno
    th = 0.0
    if t >= 18.5:
        th = lerp(0, 20, seg(t, 18.6, 19.4))
        th = lerp(th, 40, seg(t, 21.1, 21.7)) if t > 21.1 else th
        th = lerp(th, 60, seg(t, 23.0, 23.6)) if t > 23.0 else th
    b2, foto2 = pasos(19.5, 21.1, 6, 360.0)
    b3, foto3 = pasos(21.7, 23.0, 6, 360.0)
    b4, foto4 = pasos(23.6, 24.9, 6, 360.0)
    tt += b2 + b3 + b4
    # 6. vista cenital, volteo del objeto y regreso
    if t >= 25.0:
        th = lerp(60, 80, seg(t, 25.0, 25.8))
        th = lerp(th, 10, seg(t, 27.6, 28.8)) if t > 27.6 else th
    s["lift"] = 60.0 * (seg(t, 25.9, 26.5) - seg(t, 27.0, 27.6))
    s["flip"] = 180.0 * seg(t, 26.3, 27.2)
    b5, foto5 = pasos(28.6, 29.5, 4, 180.0)
    tt += b5
    # 7. cierre: el brazo descansa y la luz baja
    if t >= 29.5:
        th = lerp(10, 0, seg(t, 29.5, 30.8))
    s["th"] = th; s["tt"] = tt
    foto = foto1 or foto2 or foto3 or foto4 or foto5
    base = s["flash"]
    if t >= 29.5: base = lerp(1.0, 0.35, seg(t, 29.6, 31.0))
    s["flash"] = base * (2.4 if foto else 1.0)
    return s

def camara(t):
    """Posición, objetivo (mm, Z arriba) y fov vertical por tramo, con transición suave entre tramos."""
    def c1(u):  # vista general, gira un poco
        tgt = (40, 10, 150); return orbit(tgt, 1080, 100 + 25 * u, 24), tgt, 30
    def c2(u):  # poste y manivela
        tgt = (130, 20, 190); return orbit(tgt, 950, 30 + 15 * u, 20), tgt, 30
    def c3(u):  # frente del módulo de luz
        tgt = (-20, 120, 90); return orbit(tgt, 640, -150 + 25 * u, 16), tgt, 30
    def c4(u):  # plato girando, de tres cuartos
        tgt = (0, 0, 80); return orbit(tgt, 950, 40 + 40 * u, 35), tgt, 30
    def c5(u):  # de lado: el arco del brazo
        tgt = (0, 80, 130); return orbit(tgt, 1150, 178 - 15 * u, 14), tgt, 30
    def c6(u):  # desde arriba, el volteo
        tgt = (0, 0, 100); return orbit(tgt, 900, 60 + 30 * u, 55), tgt, 30
    def c7(u):  # cerca del objeto
        tgt = (0, 0, OBJ_Z + OBJ_C); return orbit(tgt, lerp(800, 480, ease(u)), 160 + 25 * u, 20), tgt, 28
    CS = [c1, c2, c3, c4, c5, c6, c7]
    TR = 1.1   # duración del cruce entre cámaras
    for i, (_, t0, t1) in enumerate(SECCIONES):
        if t < t1 or i == len(SECCIONES) - 1:
            u = (t - t0) / (t1 - t0)
            p, g, f = CS[i](max(0, min(1, u)))
            if i > 0 and t < t0 + TR:
                w = ease((t - t0) / TR)
                _, pt0, _ = SECCIONES[i - 1]
                pp, gp, fp = CS[i - 1](1.0)
                p = [lerp(a, b, w) for a, b in zip(pp, p)]; g = [lerp(a, b, w) for a, b in zip(gp, g)]; f = lerp(fp, f, w)
            return np.array(p, float), np.array(g, float), f

# ------------------------------------------------------------------ muestreo
times = [i / FPS for i in range(int(round(DUR * FPS)) + 1)]
ch = {k: dict(translation=[], rotation=[], scale=[]) for k in
      ("Plato", "Objeto", "Polea20", "Manivela", "Carro", "Rueda", "Sinfin", "Brazo", "CarroBrazo", "Filtro", "Pinon", "CAM_Web", "FOV_Web", "FLASH_Web")}
for t in times:
    s = estado(t)
    ch["Plato"]["rotation"].append(quat_axis((0, 0, 1), s["tt"]))
    # objeto: centro sobre el eje del plato; cae, se levanta y se voltea alrededor de su centro
    qflip = quat_axis((1, 0, 0), s["flip"])
    ch["Objeto"]["translation"].append([0, 0, OBJ_Z + OBJ_C + s["drop"] + s["lift"]])
    ch["Objeto"]["rotation"].append(qflip)
    ch["Polea20"]["rotation"].append(quat_axis((0, 0, 1), 3 * s["tt"]))
    ch["Manivela"]["rotation"].append(quat_axis((0, 0, 1), (s["zp"] - ZP0) * 90.0 % 360.0))
    ch["Carro"]["translation"].append([0, 0, s["zp"]])
    ch["Rueda"]["rotation"].append(quat_axis((1, 0, 0), s["th"]))
    ch["Sinfin"]["rotation"].append(quat_axis((0, 1, 0), (-18 * s["th"]) % 360.0))
    ch["Brazo"]["rotation"].append(quat_axis((1, 0, 0), s["th"]))
    ch["CarroBrazo"]["translation"].append([0, s["d"] - D0, 0])
    ch["Filtro"]["rotation"].append(quat_axis((0, 0, 1), s["psi"]))
    ch["Pinon"]["rotation"].append(quat_axis((0, 0, 1), -s["psi"] * 72 / 70))
    p, g, f = camara(t)
    pg, gg = to_gl(p), to_gl(g)
    ch["CAM_Web"]["translation"].append(pg.tolist())
    ch["CAM_Web"]["rotation"].append(look_quat(pg, gg))
    ch["FOV_Web"]["scale"].append([f, 1, 1])
    ch["FLASH_Web"]["scale"].append([max(s["flash"], 1e-4), 1, 1])

# cuaternión continuo (sin saltos de signo) para interpolar bien
for k, v in ch.items():
    q = v["rotation"]
    for i in range(1, len(q)):
        if sum(a * b for a, b in zip(q[i - 1], q[i])) < 0: q[i] = [-x for x in q[i]]

# giros grandes por cuadro (manivela, sinfín) necesitan muestreo más fino que 180°/cuadro
anim = {}
for k, v in ch.items():
    anim[k] = {kk: put(np.array(vv, dtype=np.float64), "<f4") for kk, vv in v.items() if vv}
tbuf = put(np.array(times), "<f4")

# ------------------------------------------------------------------ nodos estáticos
r90 = quat_axis((1, 0, 0), 90)
nodes = {
    "Mesoscopio": dict(rotation=quat_axis((1, 0, 0), -90), scale=[0.001] * 3),
    "Fijo": {}, "Plato": {}, "Objeto": {},
    "Polea20": dict(translation=list(PIV["Polea20"])),
    "Manivela": dict(translation=list(PIV["Manivela"])),
    "Carro": dict(translation=[0, 0, ZP0]),
    "Rueda": {}, "Sinfin": dict(translation=list(PIV["Sinfin"])), "Brazo": {},
    "CarroBrazo": dict(translation=[0, DD0 - D0, 0]),
    "Modulo1": dict(translation=[0, D0, 0], rotation=r90),
    "Filtro": {}, "Pinon": dict(translation=list(PIV["Pinon"])),
    # foco en la boca de la caja de luz mirando al objeto (+Z del módulo; los focos glTF miran a -Z)
    "LUZ_Anillo": dict(translation=[0, 0, M.Z_BX1 + 4.0], rotation=quat_axis((1, 0, 0), 180)),
}
info = dict(
    duracion=DUR, fps=FPS,
    secciones=[dict(camara=c, pInicio=round(t0 / DUR, 4), pFin=round(t1 / DUR, 4)) for c, t0, t1 in SECCIONES],
    materiales={k: dict(base=v["base"], rough=v["rough"], metal=v["metal"], emissive=v.get("emissive_lin"),
                        emissive_strength=v.get("emissive_strength"), alpha=v.get("alpha", 1.0)) for k, v in MATS.items()},
    parent=PARENT, nodes=nodes, meshes=meshes, anim=anim, times=tbuf,
    obj_centro_mm=OBJ_C,
)
open(f"{OUT}/escena.bin", "wb").write(bytes(blob))
json.dump(info, open(f"{OUT}/escena.json", "w"), indent=1)
tot = sum(m["tris"] for l in meshes.values() for m in l)
print("triángulos", tot, "bin", len(blob))
for k, v in sorted(ntri.items(), key=lambda x: -x[1])[:12]: print(" ", k, v)
