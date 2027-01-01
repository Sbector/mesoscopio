"""Arma la escena del inicio con el aparato de la versión 0.3, revisión 0.3.8 (celular derecho).

Uso: python escena.py <ensamble_derecho.glb> <glb con la calabaza> <salida.glb> <secciones.json>

El ensamble trae cada pieza con su nombre, en mm, Z arriba, con el brazo a 45° y el lente a 140 mm
del pivote. Aquí se regresa cada pieza a su marco propio, se aligera y se anima.
Los movimientos son los de `pose()` en src/escena5.py del canal de diseño.
"""
import json, math, struct, sys
import numpy as np
import DracoPy
import mapbox_earcut as earcut

ENSAMBLE, CALABAZA, SALIDA, SECCIONES_JSON = sys.argv[1:5]
TH0, D0 = 45.0, 140.0        # pose del ensamble de entrada
ZP = 122.0                   # altura del pivote del brazo
WX, WZ = -160.0, 92.0        # eje del sinfín
Z_PLATO = 75.0               # cara de arriba del disco grande, puesto sobre el plato chico
PLIEGUE = 32.0               # ángulo a partir del cual una arista es dura
FPS = 30

# ------------------------------------------------------------------ piezas
# prefijo del nombre -> (nodo, material)
PIEZAS = {
    "01_caja": ("Fijo", "impreso"), "02_tapa": ("Fijo", "impreso"),
    "03_plato": ("Plato", "impreso"), "19_disco": ("Plato", "impreso"), "20_puente": ("Fijo", "impreso"), "M1_": ("Fijo", "motor"), "E_placa": ("Fijo", "electronica"),
    "04_torre": ("Fijo", "impreso"), "05_sinfin": ("Sinfin", "impreso"), "M2_": ("Fijo", "motor"),
    "06_brazo": ("Brazo", "impreso"), "12R_": ("Modulo1", "reflector"), "F_filtro": ("Filtro", "vidrio"),
    "09_corona": ("Filtro", "impreso"), "B_balero": ("Fijo", "acero"), "C_tornillo": ("Fijo", "acero"),
    "10_pinon": ("Pinon", "impreso"), "11R_": ("Modulo1", "impreso"), "14R_": ("Modulo1", "impreso"),
    "S_tornillos": ("Modulo1", "acero"), "13R_": ("Modulo1", "acrilico"), "P_pelicula": ("Modulo1", "pelicula"),
    "16_separador": ("Fijo", "impreso"), "W_arandela": ("Fijo", "acero"), "N_tuerca": ("Fijo", "acero"),
    "K_interruptor": ("Fijo", "motor"), "17_soporte": ("Fijo", "impreso"), "S_oreja": ("Modulo1", "acero"),
    "T_tira": ("Modulo1", "led"), "08_mordaza": ("Modulo1", "mordaza"), "15_tapa": ("Modulo1", "mordaza"),
    "T_lentes": ("Modulo1", "lente"), "T_telefono": ("Modulo1", "telefono"), "07_placa": ("Modulo1", "impreso"),
    "18_extension": ("Modulo1", "mordaza"), "21_oreja": ("Modulo1", "impreso"),
}
OMITIR = ("X_objeto",)

MATERIALES = {   # color sRGB, rugosidad, metal, extras
    "impreso": ("#3F8F8A", 0.62, 0), "mordaza": ("#C9CFCB", 0.6, 0), "motor": ("#3B3F47", 0.5, 0.3),
    "acero": ("#B9BEC6", 0.3, 0.9), "electronica": ("#2F7A4A", 0.6, 0), "telefono": ("#4A5878", 0.4, 0.2),
    "lente": ("#1C2A44", 0.15, 0),
    "reflector": ("#F4F3EE", 0.8, 0, dict(emite="#FFF3DC", fuerza=0.35)),
    "led": ("#FFE9A8", 0.4, 0, dict(emite="#FFE9A8", fuerza=1.5)),
    "vidrio": ("#9FB7C9", 0.05, 0, dict(alfa=0.45)), "acrilico": ("#DCE7EC", 0.1, 0, dict(alfa=0.18)),
    "pelicula": ("#7C64B8", 0.2, 0, dict(alfa=0.35)),
}

# ------------------------------------------------------------------ álgebra
def giro(eje, grados):
    a = math.radians(grados); c, s = math.cos(a), math.sin(a)
    return np.array({"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
                     "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[eje])

def cuat(eje, grados):
    a = math.radians(grados) / 2
    return [math.sin(a) if e == eje else 0.0 for e in "xyz"] + [math.cos(a)]

def cmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return [aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz]

def leer_glb(ruta):
    b = open(ruta, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[20 + n + 8:]

# ------------------------------------------------------------------ mallas
def accesor(j, bin_, i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]
    tipo = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    return np.frombuffer(bin_, tipo, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)

def soldar(P, T):
    _, prim, inv = np.unique(np.round(P * 1e3).astype(np.int64), axis=0, return_index=True, return_inverse=True)
    T = inv.ravel()[T]
    return P[prim], T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 2] != T[:, 0])]

def con_normales(P, T):
    """Normales por esquina: promedia las caras vecinas que no pasan del pliegue."""
    A = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    area = np.linalg.norm(A, axis=1); T = T[area > 1e-9]; A = A[area > 1e-9]
    U = A / np.linalg.norm(A, axis=1, keepdims=True); cosp = math.cos(math.radians(PLIEGUE))
    vecinas = [[] for _ in P]
    for f, t in enumerate(T):
        for v in t: vecinas[v].append(f)
    V, N, I, visto = [], [], [], {}
    for f, t in enumerate(T):
        for v in t:
            fs_ = [g for g in vecinas[v] if U[g] @ U[f] >= cosp]
            n = A[fs_].sum(0); n = n / (np.linalg.norm(n) or 1)
            k = (v, *np.round(n * 200).astype(int))
            if k not in visto: visto[k] = len(V); V.append(P[v]); N.append(n)
            I.append(visto[k])
    return np.array(V, "f4"), np.array(N, "f4"), np.array(I, "u4").reshape(-1, 3)

def rehacer_cara(P, T):
    """Vuelve a triangular la cara plana z=0 usando solo su contorno y sus huecos."""
    cara = (np.abs(P[T][:, :, 2]) < 1e-6).all(1)
    aristas = {(int(t[k]), int(t[(k + 1) % 3])) for t in T[cara] for k in range(3)}
    sigue = {}
    for a, b_ in aristas:
        if (b_, a) not in aristas: sigue.setdefault(a, []).append(b_)
    lazos = []
    while sigue:
        a = next(iter(sigue)); lazo = [a]
        while lazo[-1] in sigue:
            x = sigue[lazo[-1]]; y = x.pop()
            if not x: del sigue[lazo[-1]]
            if y == a: break
            lazo.append(y)
        if len(lazo) > 2: lazos.append(lazo)
    area = lambda l: abs(np.dot(P[l, 0], np.roll(P[l, 1], -1)) - np.dot(P[l, 1], np.roll(P[l, 0], -1))) / 2
    lazos = sorted((l for l in lazos if area(l) > 0.05), key=area, reverse=True)
    ids = np.concatenate(lazos); t = ids[earcut.triangulate_float64(P[ids, :2], np.cumsum([len(l) for l in lazos]).astype("u4")).reshape(-1, 3).astype(int)]
    u, v = P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]
    alreves = u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0] > 0   # la cara mira a -z
    t[alreves] = t[alreves][:, ::-1]
    return soldar(P, np.vstack([T[~cara], t]))

def sinfin(P, T):
    """La rosca original pesa 180 mil triángulos: se conserva el cubo y se rehace la rosca (módulo 1, una entrada)."""
    Y0, Y1, R0, R1, PASO, N = -13.0, 8.0, 4.8, 7.0, math.pi, 20
    T = T[P[T][:, :, 1].max(1) <= Y0 + 0.01]
    a = np.linspace(0, 2 * math.pi, 33)[:-1]; aro = lambda r, y: np.stack([r * np.cos(a), np.full(32, y), r * np.sin(a)], 1)
    cil = np.vstack([aro(R0, Y0), aro(R0, Y1), [[0, Y1, 0]]]); k = np.arange(32); s = (k + 1) % 32
    tc = np.vstack([np.stack([k, k + 32, s], 1), np.stack([s, k + 32, s + 32], 1), np.stack([k + 32, np.full(32, 64), s + 32], 1)])
    n = int((Y1 - Y0 - 3) / PASO * N); h = np.arange(n + 1); an = h * 2 * math.pi / N; y = Y0 + 1.5 + h * PASO / N
    perfil = [(R0 - 0.1, -1.1), (R1, -0.35), (R1, 0.35), (R0 - 0.1, 1.1)]
    ros = np.stack([np.stack([r * np.cos(an), y + dy, r * np.sin(an)], 1) for r, dy in perfil], 1).reshape(-1, 3)
    tr = [[4 * i + q, 4 * i + q + 1, 4 * i + 4 + q] for i in range(n) for q in range(3)] + \
         [[4 * i + q + 1, 4 * i + 5 + q, 4 * i + 4 + q] for i in range(n) for q in range(3)] + \
         [[0, 2, 1], [0, 3, 2], [4 * n, 4 * n + 1, 4 * n + 2], [4 * n, 4 * n + 2, 4 * n + 3]]
    return soldar(np.vstack([P, cil, ros]), np.vstack([T, tc + len(P), np.array(tr) + len(P) + len(cil)]))

def a_marco_propio(nodo, P):
    if nodo in ("Fijo", "Plato"): return P
    if nodo == "Sinfin": return P - [WX, 0, WZ]
    if nodo == "Brazo": return (P - [0, 0, ZP]) @ giro("x", TH0)
    a = math.radians(TH0)
    return (P - [0, D0 * math.cos(a), ZP + D0 * math.sin(a)]) @ giro("x", TH0 + 90)

j, b = leer_glb(ENSAMBLE)
grupos = {}
for n in j["nodes"]:
    if "mesh" not in n or n["name"].startswith(OMITIR): continue
    nodo, mat = next(v for k, v in PIEZAS.items() if n["name"].startswith(k))
    p = j["meshes"][n["mesh"]]["primitives"][0]
    P, T = soldar(accesor(j, b, p["attributes"]["POSITION"]).astype(float), accesor(j, b, p["indices"]).reshape(-1, 3).astype(np.int64))
    P = a_marco_propio(nodo, P)
    if n["name"].startswith("07_placa"):   # las letras grabadas (0.6 mm) no se ven a esta escala
        P[(P[:, 2] > 0) & (P[:, 2] < 0.9), 2] = 0
        P, T = rehacer_cara(*soldar(P, T))
    if nodo == "Sinfin": P, T = sinfin(P, T)
    if nodo == "Pinon": PIN = np.array([*(P[:, :2].min(0) + P[:, :2].max(0)) / 2, 0]); P = P - PIN
    print(f'{n["name"]:28s} {nodo:8s} {len(T):6d}')
    grupos.setdefault(nodo, {}).setdefault(mat, []).append((P, T))
print("eje del piñón", PIN.round(2))

# ------------------------------------------------------------------ guion
SECCIONES = [("CAM_01_Objeto", 0, 4), ("CAM_02_Distancia", 4, 8.5), ("CAM_03_Luz", 8.5, 13), ("CAM_04_Giro", 13, 18.5),
             ("CAM_05_Brazo", 18.5, 25), ("CAM_06_Voltear", 25, 29.5), ("CAM_07_Modelo", 29.5, 33.5)]
DUR = SECCIONES[-1][2]
D_CAPTURA = 180.0            # la más lejana de las cinco distancias: el objeto cabe entero en la foto
TH_MIN = 6.0                 # mínimo con el celular derecho, el disco puesto y el lente a D_CAPTURA
suave = lambda u: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, u)))
tramo = lambda t, a, b_: suave((t - a) / (b_ - a))
mezcla = lambda a, b_, u: a + (b_ - a) * u

jc, bc = leer_glb(CALABAZA)
nc = next(n for n in jc["nodes"] if "mesh" in n and "Captura1Feb2026" in jc["meshes"][n["mesh"]]["name"])
pc = jc["meshes"][nc["mesh"]]["primitives"][0]; ac = jc["accessors"][pc["attributes"]["POSITION"]]
cmin, cmax = np.array(ac["min"]) * 1000, np.array(ac["max"]) * 1000
print("calabaza (mm)", (cmax - cmin).round(1))
Z_OBJ = Z_PLATO + (cmax - cmin)[1] / 2  # acostada sobre el plato, como se escaneó (y es hacia arriba en su archivo)

def pasos(t, a, b_, n):
    """Giro por pasos: avanza y se detiene n veces entre a y b. Devuelve (vueltas de 0 a 1, disparo)."""
    u = min(1, max(0, (t - a) / (b_ - a))) * n; k = min(n - 1, int(u)); f = u - k
    return (k + suave(f / 0.55)) / n, max(0, 1 - abs(f - 0.78) / 0.14) if a < t < b_ else 0

def estado(t):
    s = dict(tt=0.0, th=25.0, d=120.0, psi=0.0, cae=0.0, alza=0.0, volteo=0.0, flash=0.15)
    s["cae"] = 150 * (1 - tramo(t, 0.6, 2.6))
    s["d"] = 120 + sum(20 * tramo(t, a, a + 0.75) for a in (5.0, 6.0, 7.0))   # 120, 140, 160 y 180 mm
    s["flash"] = mezcla(0.15, 1.0, tramo(t, 9.3, 10.3))
    s["psi"] = 75 * tramo(t, 10.4, 12.7)
    s["th"] = 25 + (TH_MIN - 25) * tramo(t, 13.0, 14.0)
    g, f = pasos(t, 14.2, 18.4, 10); s["tt"] += 360 * g; dis = f
    alturas = [TH_MIN, 35, 60, 80]
    for k, a in enumerate((18.6, 20.7, 22.8)):
        s["th"] += (alturas[k + 1] - alturas[k]) * tramo(t, a, a + 0.8)
        g, f = pasos(t, a + 0.85, a + 2.05, 4); s["tt"] += 180 * g; dis = max(dis, f)
    s["th"] += 10 * tramo(t, 25.0, 25.7)
    dis = max(dis, max(0, 1 - abs(t - 26.1) / 0.18))
    s["th"] -= 55 * tramo(t, 26.5, 27.6)
    s["alza"] = 40 * (tramo(t, 27.3, 28.0) - tramo(t, 28.7, 29.4))
    s["volteo"] = 180 * tramo(t, 27.8, 28.9)   # rueda sobre su eje largo: queda a la vista la cara que tocaba el plato
    s["alza"] += 45 * tramo(t, 29.6, 31.0)   # el modelo 3D ya no se apoya en el plato
    if t > 14: s["flash"] = 0.7 + 0.7 * dis
    s["flash"] = mezcla(s["flash"], 0.35, tramo(t, 29.4, 30.4))
    s["tt"] += 120 * tramo(t, 29.6, 33.5)
    return s

def orbita(c, r, az, el):
    a, e = math.radians(az), math.radians(el)
    return [c[0] + r * math.cos(e) * math.cos(a), c[1] + r * math.cos(e) * math.sin(a), c[2] + r * math.sin(e)]

# El brazo está en -x, el celular en +y. Azimut 0 = desde +x.
def vista(i, u):
    if i == 0: c = (-45, 45, 125); return orbita(c, 800, -44 + 16 * u, 22), c, 30
    if i == 1: c = (-45, 80, 130); return orbita(c, 740, -28 + 16 * u, 16), c, 30
    if i == 2: c = (-15, 85, 150); return orbita(c, 620, -50 + 14 * u, 6), c, 28
    if i == 3: c = (-45, 70, 118); return orbita(c, 740, -34 + 20 * u, 24), c, 30
    if i == 4: c = (-45, 60, 180); return orbita(c, 860, 2 - 10 * u, 12), c, 30
    if i == 5: c = (-45, 50, 168); return orbita(c, 840, -16 - 22 * u, 22), c, 30
    c = (0, 10 + 32 * suave(u), Z_OBJ + 50 * suave(u)); return orbita(c, mezcla(860, 720, suave(u)), -36 + 20 * u, 14), c, 28

def camara(t):
    cruce = 1.1
    for i, (_, a, b_) in enumerate(SECCIONES):
        if t < b_ or i == len(SECCIONES) - 1:
            p, g, f = vista(i, min(1, max(0, (t - a) / (b_ - a))))
            if i and t < a + cruce:
                w = suave((t - a) / cruce); q, h, k = vista(i - 1, 1.0)
                p, g, f = [mezcla(x, y, w) for x, y in zip(q, p)], [mezcla(x, y, w) for x, y in zip(h, g)], mezcla(k, f, w)
            return np.array(p, float), np.array(g, float), f

a_gl = lambda p: np.array([p[0], p[2], -p[1]]) / 1000   # mm Z arriba -> m Y arriba

def mirar(p, g):
    z = p - g; z /= np.linalg.norm(z); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
    m = np.stack([x, y, z], 1); w = math.sqrt(max(1e-12, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
    if w > 0.05: return [(m[2, 1] - m[1, 2]) / 4 / w, (m[0, 2] - m[2, 0]) / 4 / w, (m[1, 0] - m[0, 1]) / 4 / w, w]
    k = int(np.argmax(np.diag(m))); i, l = (k + 1) % 3, (k + 2) % 3
    r = math.sqrt(1 + m[k, k] - m[i, i] - m[l, l]); q = [0, 0, 0, 0]
    q[k] = r / 2; q[3] = (m[l, i] - m[i, l]) / 2 / r; q[i] = (m[i, k] + m[k, i]) / 2 / r; q[l] = (m[l, k] + m[k, l]) / 2 / r
    return q

tiempos = np.arange(int(DUR * FPS) + 1) / FPS
pistas = {}
def pista(nodo, via, v): pistas.setdefault((nodo, via), []).append(v)
for t in tiempos:
    s = estado(float(t))
    pista("Plato", "rotation", cuat("z", s["tt"]))
    pista("Objeto", "translation", [0, 0, Z_OBJ + s["cae"] + s["alza"]])
    pista("Objeto", "rotation", cuat("x", s["volteo"]))
    pista("Brazo", "rotation", cuat("x", s["th"]))
    pista("Sinfin", "rotation", cuat("y", ((s["th"] - TH0) * 48) % 360))
    pista("CarroBrazo", "translation", [0, s["d"], 0])
    pista("Filtro", "rotation", cuat("z", s["psi"]))
    pista("Pinon", "rotation", cuat("z", -s["psi"] * 72 / 40))
    p, g, f = camara(float(t)); p, g = a_gl(p), a_gl(g)
    pista("CAM_Web", "translation", p.tolist()); pista("CAM_Web", "rotation", mirar(p, g))
    pista("FOV_Web", "scale", [f, 1, 1]); pista("FLASH_Web", "scale", [max(s["flash"], 1e-4), 1, 1])

# ------------------------------------------------------------------ GLB
bin_ = bytearray(); G = dict(asset=dict(version="2.0", generator="escena-aparato"), bufferViews=[], accessors=[], meshes=[], nodes=[],
    materials=[], animations=[], cameras=[dict(name="CAM_Web", type="perspective",
    perspective=dict(aspectRatio=16 / 9, yfov=math.radians(30), znear=0.005, zfar=100))],
    extensionsUsed=["KHR_draco_mesh_compression", "KHR_lights_punctual", "KHR_materials_emissive_strength", "EXT_texture_webp"],
    extensionsRequired=["KHR_draco_mesh_compression", "EXT_texture_webp"])
def guardar(datos):
    while len(bin_) % 4: bin_.append(0)
    G["bufferViews"].append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(datos))); bin_.extend(datos)
    return len(G["bufferViews"]) - 1
def nuevo(lista, x): G[lista].append(x); return len(G[lista]) - 1
lineal = lambda h: [(lambda x: x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]

idmat = {}
for k, (color, rug, metal, *extra) in MATERIALES.items():
    e = extra[0] if extra else {}
    m = dict(name=k, pbrMetallicRoughness=dict(baseColorFactor=lineal(color) + [e.get("alfa", 1.0)], roughnessFactor=rug, metallicFactor=metal))
    if "alfa" in e: m["alphaMode"] = "BLEND"
    if "emite" in e: m.update(emissiveFactor=lineal(e["emite"]), extensions=dict(KHR_materials_emissive_strength=dict(emissiveStrength=e["fuerza"])))
    idmat[k] = nuevo("materials", m)

mallas, tris = {}, 0
for nodo, mats in grupos.items():
    prims = []
    for mat, lst in mats.items():
        V, N, I, n0 = [], [], [], 0
        for P, T in lst:
            v, n, i = con_normales(P, T); V.append(v); N.append(n); I.append(i + n0); n0 += len(v)
        V, N, I = np.vstack(V), np.vstack(N), np.vstack(I); tris += len(I)
        d = DracoPy.encode(V, I, quantization_bits=14, compression_level=7, normals=N.astype(float), normal_quantization_bits=8)
        m = DracoPy.decode(d); ids = {a["attribute_type"]: a["unique_id"] for a in m.attributes}
        nv, nf = len(m.points), len(m.faces); P2 = np.asarray(m.points)
        pos = nuevo("accessors", dict(componentType=5126, count=nv, type="VEC3", min=P2.min(0).tolist(), max=P2.max(0).tolist()))
        nor = nuevo("accessors", dict(componentType=5126, count=nv, type="VEC3"))
        idx = nuevo("accessors", dict(componentType=5125, count=nf * 3, type="SCALAR"))
        prims.append(dict(attributes=dict(POSITION=pos, NORMAL=nor), indices=idx, material=idmat[mat],
            extensions=dict(KHR_draco_mesh_compression=dict(bufferView=guardar(d), attributes=dict(POSITION=ids[0], NORMAL=ids[1])))))
    mallas[nodo] = nuevo("meshes", dict(name=nodo, primitives=prims))

# la calabaza se copia tal cual: malla Draco y texturas WebP
def copiar_vista(i): v = jc["bufferViews"][i]; o = v.get("byteOffset", 0); return guardar(bc[o:o + v["byteLength"]])
mc = json.loads(json.dumps(jc["materials"][pc["material"]])); base_tex = {}
G.update(images=[], textures=[], samplers=jc.get("samplers", [{}]))
def copiar_textura(i):
    if i not in base_tex:
        t = jc["textures"][i]; im = jc["images"][t["extensions"]["EXT_texture_webp"]["source"]]
        k = nuevo("images", dict(name=im.get("name"), mimeType=im["mimeType"], bufferView=copiar_vista(im["bufferView"])))
        base_tex[i] = nuevo("textures", dict(sampler=t.get("sampler", 0), extensions=dict(EXT_texture_webp=dict(source=k))))
    return base_tex[i]
for d in (mc["pbrMetallicRoughness"].get("baseColorTexture"), mc["pbrMetallicRoughness"].get("metallicRoughnessTexture"), mc.get("normalTexture")):
    if d: d["index"] = copiar_textura(d["index"])
def copiar_accesor(i): a = dict(jc["accessors"][i]); a.pop("bufferView", None); a.pop("byteOffset", None); return nuevo("accessors", a)
ext = pc["extensions"]["KHR_draco_mesh_compression"]
mallas["Calabaza"] = nuevo("meshes", dict(name="Captura1Feb2026", primitives=[dict(
    attributes={k: copiar_accesor(v) for k, v in pc["attributes"].items()}, indices=copiar_accesor(pc["indices"]),
    material=nuevo("materials", mc), extensions=dict(KHR_draco_mesh_compression=dict(bufferView=copiar_vista(ext["bufferView"]), attributes=ext["attributes"])))]))

acostada = cmul(cuat("z", 90), cuat("x", 90))   # y hacia arriba -> z hacia arriba, con el largo a lo ancho de la foto
centro = giro("z", 90) @ giro("x", 90) @ ((cmin + cmax) / 2)
Z_LUZ = max(P[:, 2].max() for P, _ in grupos["Modulo1"]["pelicula"]) + 1
ARBOL = {   # nodo: (padre, propiedades)
    "Mesoscopio": (None, dict(rotation=cuat("x", -90), scale=[0.001] * 3)),
    "Fijo": ("Mesoscopio", {}), "Plato": ("Mesoscopio", {}), "Objeto": ("Plato", dict(translation=[0, 0, Z_OBJ])),
    "Sinfin": ("Mesoscopio", dict(translation=[WX, 0, WZ])), "Brazo": ("Mesoscopio", dict(translation=[0, 0, ZP])),
    "CarroBrazo": ("Brazo", dict(translation=[0, D0, 0])),
    "Modulo1": ("CarroBrazo", dict(rotation=cuat("x", 90))),   # lente en el origen, +z hacia el objeto
    "Filtro": ("Modulo1", {}), "Pinon": ("Modulo1", dict(translation=PIN.tolist())),
    "LUZ_Anillo": ("Modulo1", dict(translation=[0, 0, float(Z_LUZ)], rotation=cuat("x", 180), extensions=dict(KHR_lights_punctual=dict(light=0)))),
    "Calabaza": ("Objeto", dict(translation=(-centro).tolist(), rotation=acostada, scale=[1000] * 3)),
    "CAM_Web": (None, dict(camera=0)), "FOV_Web": (None, {}), "FLASH_Web": (None, {}),
}
idn = {k: nuevo("nodes", dict(name=k, **v[1], **({"mesh": mallas[k]} if k in mallas else {}))) for k, v in ARBOL.items()}
raices = []
for k, (padre, _) in ARBOL.items():
    if padre: G["nodes"][idn[padre]].setdefault("children", []).append(idn[k])
    else: raices.append(idn[k])
G.update(scene=0, scenes=[dict(name="Inicio", nodes=raices)], extensions=dict(KHR_lights_punctual=dict(lights=[
    dict(name="LUZ_Anillo", type="spot", color=[1, 0.92, 0.82], intensity=1, range=0.34, spot=dict(innerConeAngle=0.35, outerConeAngle=0.75))])))

def acc_f4(x, tipo):
    x = np.asarray(x, "<f4"); e = dict(min=[float(x.min())], max=[float(x.max())]) if tipo == "SCALAR" else {}
    return nuevo("accessors", dict(bufferView=guardar(x.tobytes()), componentType=5126, count=len(x), type=tipo, **e))
def cuadros_utiles(v, tol):
    """Quita los cuadros que la interpolación lineal ya reproduce."""
    v = np.asarray(v, float); quedan = [0]; i = 0
    while i < len(v) - 1:
        k = i + 1
        while k + 1 < len(v) and k - i < 60:
            u = np.linspace(0, 1, k + 2 - i)[:, None]
            if np.abs(v[i] * (1 - u) + v[k + 1] * u - v[i:k + 2]).max() > tol: break
            k += 1
        quedan.append(k); i = k
    return quedan
canales, muestras = [], []
for (nodo, via), v in pistas.items():
    v = np.array(v, float)
    if via == "rotation":
        for i in range(1, len(v)):
            if v[i] @ v[i - 1] < 0: v[i] = -v[i]
    q = cuadros_utiles(v, 2e-4 if via == "rotation" else 1e-5 if nodo == "CAM_Web" else 2e-3)
    muestras.append(dict(input=acc_f4(tiempos[q], "SCALAR"), output=acc_f4(v[q], "VEC4" if via == "rotation" else "VEC3"), interpolation="LINEAR"))
    canales.append(dict(sampler=len(muestras) - 1, target=dict(node=idn[nodo], path=via)))
# todas las pistas deben terminar en DUR para que la duración del clip no cambie
G["animations"] = [dict(name="Escaner", channels=canales, samplers=muestras)]
G["buffers"] = [dict(byteLength=len(bin_))]
js = json.dumps(G, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4); bin_ += b"\0" * (-len(bin_) % 4)
with open(SALIDA, "wb") as f:
    f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(bin_)) + struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(bin_), b"BIN\0") + bin_)
json.dump(dict(duracion_s=DUR, secciones=[dict(camara=c, pInicio=round(a / DUR, 4), pFin=round(b_ / DUR, 4)) for c, a, b_ in SECCIONES]),
          open(SECCIONES_JSON, "w"), indent=1)
print("triángulos", tris, "bytes", 28 + len(js) + len(bin_))
