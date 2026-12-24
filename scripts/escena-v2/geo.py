"""Utilidades geométricas (mm). Ejes: X eje del pivote (hacia el poste), Y hacia la cámara con el brazo a 0°, Z arriba.
Copia de blender/escaner/mesoscopio_v2/src/geo.py (canal diseño de piezas)."""
import cadquery as cq, math
import numpy as np

def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def cylz(r, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)

def tubez(ro, ri, z0, z1, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(ro).circle(ri).extrude(z1 - z0)

def to_x(wp):
    return wp.rotate((0, 0, 0), (0, 1, 0), 90)

def to_y(wp):
    return wp.rotate((0, 0, 0), (1, 0, 0), -90)

def cylx(r, x0, x1, y=0.0, z=0.0):
    return to_x(cylz(r, x0, x1, -z, y))

def tubex(ro, ri, x0, x1, y=0.0, z=0.0):
    return to_x(tubez(ro, ri, x0, x1, -z, y))

def cyly(r, y0, y1, x=0.0, z=0.0):
    return to_y(cylz(r, y0, y1, x, -z))

def tubey(ro, ri, y0, y1, x=0.0, z=0.0):
    return to_y(tubez(ro, ri, y0, y1, x, -z))

def inv(a):
    return math.tan(a) - a

def gear_pts(m, z, pa=20.0, backlash=0.15, n=7):
    pa = math.radians(pa)
    rp = m * z / 2; rb = rp * math.cos(pa); ra = rp + m; rf = rp - 1.25 * m
    psi = math.pi / (2 * z) - backlash / (2 * rp)
    r0 = max(rb, rf)
    def th(r):
        a = math.acos(min(1.0, rb / r)); return psi + inv(pa) - inv(a)
    rs = [r0 + (ra - r0) * i / n for i in range(n + 1)]
    pts = []
    for k in range(z):
        phi = 2 * math.pi * k / z
        if rf < rb:
            pts.append((rf * math.cos(phi - th(r0)), rf * math.sin(phi - th(r0))))
        for r in rs:
            pts.append((r * math.cos(phi - th(r)), r * math.sin(phi - th(r))))
        for r in reversed(rs):
            pts.append((r * math.cos(phi + th(r)), r * math.sin(phi + th(r))))
        if rf < rb:
            pts.append((rf * math.cos(phi + th(r0)), rf * math.sin(phi + th(r0))))
    return pts

def gear(m, z, h, bore=0.0, z0=0.0):
    g = cq.Workplane("XY").workplane(offset=z0).polyline(gear_pts(m, z)).close().extrude(h)
    if bore > 0:
        g = g.cut(cylz(bore / 2, z0 - 1, z0 + h + 1))
    return g

def worm(m, d, L, bore, starts=1, n=240):
    """Sinfín a lo largo de Z, z de -L/2 a L/2 (sección helicoidal por extrusión con giro)."""
    rf = d / 2 - 1.25 * m; ra = d / 2 + m; p = math.pi * m
    lead = p * starts; tan = math.tan(math.radians(20)); t2 = p / 4
    pts = []
    for i in range(n):
        phi = 2 * math.pi * i / n
        u = (phi / (2 * math.pi)) * lead
        u = ((u + p / 2) % p) - p / 2
        r = d / 2 + (t2 - abs(u)) / tan
        r = min(ra, max(rf, r))
        pts.append((r * math.cos(phi), r * math.sin(phi)))
    w = cq.Workplane("XY").workplane(offset=-L / 2).polyline(pts).close().twistExtrude(L, -360.0 * L / lead)
    if bore:
        w = w.cut(cylz(bore / 2, -L, L))
    return w

def knob(r, h, z0=0.0, lobes=6):
    k = cylz(r * 0.78, z0, z0 + h)
    for i in range(lobes):
        a = 2 * math.pi * i / lobes
        k = k.union(cylz(r * 0.3, z0, z0 + h, (r * 0.7) * math.cos(a), (r * 0.7) * math.sin(a)))
    return k

def screw(d, L, head_d=None, head_h=None, z_top=0.0, x=0.0, y=0.0):
    head_d = head_d or 1.75 * d; head_h = head_h or d
    return cylz(head_d / 2, z_top, z_top + head_h, x, y).union(cylz(d / 2 * 0.92, z_top - L, z_top, x, y))

def T(x=0, y=0, z=0):
    M = np.eye(4); M[:3, 3] = (x, y, z); return M

def Rx(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    M = np.eye(4); M[1, 1] = c; M[1, 2] = -s; M[2, 1] = s; M[2, 2] = c; return M

def Rz(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    M = np.eye(4); M[0, 0] = c; M[0, 1] = -s; M[1, 0] = s; M[1, 1] = c; return M

def hull2_pts(c1, r1, c2, r2, n=96):
    pts = []
    for i in range(720):
        a = 2 * math.pi * i / 720
        pts.append((c1[0] + r1 * math.cos(a), c1[1] + r1 * math.sin(a)))
        pts.append((c2[0] + r2 * math.cos(a), c2[1] + r2 * math.sin(a)))
    P = sorted(set((round(x, 6), round(y, 6)) for x, y in pts))
    def cross(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]

def hull2(c1, r1, c2, r2, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).polyline(hull2_pts(c1, r1, c2, r2)).close().extrude(z1 - z0)
