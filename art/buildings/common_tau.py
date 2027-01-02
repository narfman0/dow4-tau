"""Shared T'au parts: materials, armour skins with gaps, vents, lenses, hoses, sept emblem, glyphs, straps, antennas."""
from stagekit import *

# local (a, b, c) -> (y, z, x): draw an outline in the yz plane, pull it along x
SIDE = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
# local (a, b, c) -> (x, -c, b): draw in the xz plane, +c looks to the front (-y)
FRONT = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def mats(K, hull=(188, 138, 78), scale=1.0, white=(146, 146, 148), blue=(16, 78, 214), cyan=(70, 170, 250), glow=.85):
    k = 4.0 / max(K.size) * scale
    dim = lambda c, f: tuple(x * f for x in c)
    K.mat("hull", hull, low=dim(hull, .93), high=(236, 198, 140), rough=.44, bump=.05, scale=k, dirt=.72, wear=1.0)
    K.mat("hull2", dim(hull, .8), low=dim(hull, .74), high=(214, 172, 116), rough=.48, bump=.05, scale=k, dirt=.72, wear=1.0)
    K.mat("hull3", dim(hull, .52), low=dim(hull, .46), high=dim(hull, .8), rough=.55, bump=.05, scale=k, dirt=.7, wear=.5)
    K.mat("white", white, low=dim(white, .94), high=dim(white, 1.22), rough=.4, bump=.04, scale=k, dirt=.6, wear=.35)
    K.mat("dark", (54, 51, 49), low=(46, 44, 42), high=(104, 99, 94), rough=.5, metal=.3, bump=.08, scale=k * 2, dirt=.5, wear=.7)
    K.mat("rubber", (76, 71, 64), low=(66, 62, 56), high=(108, 102, 94), rough=.6, bump=.05, scale=k * 2, dirt=.7, wear=.4)
    K.mat("steel", (102, 101, 100), low=(90, 89, 88), high=(156, 154, 150), rough=.4, metal=.4, bump=.06, scale=k * 2, dirt=.55, wear=.6)
    K.mat("maroon", (88, 41, 43), low=(80, 37, 39), high=(146, 84, 80), rough=.38, bump=.04, scale=k, dirt=.55, wear=.5)
    K.mat("blue", blue, low=dim(blue, .75), high=tuple(min(255, x * 1.5 + 20) for x in blue), rough=.3, bump=0, scale=k * 6, glow=glow, dirt=.0, wear=0)
    K.mat("cyan", cyan, low=dim(cyan, .85), high=tuple(min(255, x * 1.2 + 25) for x in cyan), rough=.3, bump=0, scale=k * 6, glow=glow + .1, dirt=0, wear=0)
    K.mat("red", (226, 62, 40), low=(200, 36, 26), high=(255, 130, 90), rough=.25, bump=0, scale=k * 2, glow=.8, dirt=0, wear=0)


def count(K, tag, _last={}):
    """Prints the triangles added since the last call."""
    n = sum(len(f.verts) - 2 for f in K.bm.faces)
    print("NEW part", tag, n - _last.get("n", 0))
    _last["n"] = n


# ---- outlines --------------------------------------------------------------------------------------------------------
def clip(poly, p, n, gap=0.0):
    """Part of an outline on the side of the line through p that n points to, kept gap/2 away from the line."""
    p, n = Vector(p), Vector(n).normalized()
    out, N = [], len(poly)
    f = [(Vector(q[:2]) - p).dot(n) - gap / 2 for q in poly]
    for i in range(N):
        a, b, fa, fb = Vector(poly[i][:2]), Vector(poly[(i + 1) % N][:2]), f[i], f[(i + 1) % N]
        if fa >= 0:
            out.append(a)
        if (fa > 0 > fb) or (fa < 0 < fb):
            out.append(a.lerp(b, fa / (fa - fb)))
    return tidy(out)


def tidy(poly, d=.012):
    """Without doubled points; counter-clockwise."""
    out = []
    for p in poly:
        p = Vector(p[:2])
        if not out or (p - out[-1]).length > d:
            out.append(p)
    if len(out) > 1 and (out[0] - out[-1]).length <= d:
        out.pop()
    if sum(a.x * c.y - c.x * a.y for a, c in zip(out, out[1:] + out[:1])) < 0:
        out = out[::-1]
    return out


def arc(cx, cy, r, a, b, n=10, ry=None):
    return [(cx + r * cos(radians(a + (b - a) * i / n)), cy + (ry or r) * sin(radians(a + (b - a) * i / n))) for i in range(n + 1)]


def sector(r0, r1, a, b, gap=.0, n=8, cx=0.0, cy=0.0):
    """Ring segment with parallel gaps to its neighbours."""
    def ang(r): return degrees(math.asin(min(gap / 2 / max(r, 1e-3), .9)))
    o = arc(cx, cy, r1, a + ang(r1), b - ang(r1), n)
    if r0 < gap:
        return o + [(cx + gap * .7 * cos(radians((a + b) / 2)), cy + gap * .7 * sin(radians((a + b) / 2)))]
    return o + arc(cx, cy, r0, b - ang(r0), a + ang(r0), max(2, int(n * .7)))


# ---- armour ----------------------------------------------------------------------------------------------------------
def skin(K, S, poly, mat, t=.06, b=.03, d=.1, grid=.5, up=(0, 0, 1), zb=None, side=None):
    """Armour plate on the surface S(u, v) -> point (u, v in metres): the outline `poly` (may be concave) raised by t with
    a chamfer b, its edge going down to d below the surface or to the height zb. grid = mesh width that follows the curve."""
    poly = tidy(poly)
    inn = inset(poly, b) if b else poly
    up, e = Vector(up), 1e-3

    def nor(u, v):
        a = Vector(S(u + e, v)) - Vector(S(u - e, v))
        c = Vector(S(u, v + e)) - Vector(S(u, v - e))
        n = a.cross(c).normalized()
        return n
    m = bmesh.new()
    m.faces.new([m.verts.new((p[0], p[1], 0)) for p in inn])
    if grid:
        gu, gv = grid if isinstance(grid, (tuple, list)) else (grid, grid)
        for ax, g in ((0, gu), (1, gv)):
            if not g:
                continue
            lo, hi = min(p[ax] for p in inn), max(p[ax] for p in inn)
            k = int((hi - lo) / g + .5)
            for i in range(1, k):
                co = [0, 0, 0]; co[ax] = lo + (hi - lo) * i / k
                no = [0, 0, 0]; no[ax] = 1
                bmesh.ops.bisect_plane(m, geom=m.verts[:] + m.edges[:] + m.faces[:], dist=1e-4, plane_co=co, plane_no=no)
    m.normal_update()
    if m.faces and sum(f.normal.z for f in m.faces) < 0:
        bmesh.ops.reverse_faces(m, faces=m.faces[:])
    nxt = {}
    for f in m.faces:
        for l in f.loops:
            if len(l.edge.link_faces) == 1:
                nxt[l.vert] = l.link_loop_next.vert
    start = next(iter(nxt)); loop = [start]
    while nxt[loop[-1]] is not start and len(loop) < 5000:
        loop.append(nxt[loop[-1]])
    m.verts.index_update()
    raw = {v.index: nor(v.co.x, v.co.y) for v in m.verts}
    pos = {v.index: Vector(S(v.co.x, v.co.y)) for v in m.verts}
    sg = {i: (1 if n.dot(up) >= 0 else -1) for i, n in raw.items()}
    V = [pos[i] + raw[i] * sg[i] * t for i in range(len(m.verts))]
    F = [[v.index for v in f.verts] for f in m.faces]
    M = [mat] * len(F)
    n = len(loop)
    A, B = [], []
    for k, v in enumerate(loop):
        i = v.index
        p0, p1, p2 = pos[loop[k - 1].index], pos[i], pos[loop[(k + 1) % n].index]
        o1, o2 = (p1 - p0).cross(raw[i]).normalized(), (p2 - p1).cross(raw[i]).normalized()
        o = (o1 + o2) / max(1 + o1.dot(o2), .35)
        q = p1 + o * b
        A.append(q + raw[i] * sg[i] * (t - b))
        w = q - raw[i] * sg[i] * d
        if zb is not None:
            w = Vector((A[-1].x, A[-1].y, zb))
        B.append(w)
    loop = [v.index for v in loop]
    m.free()
    base = len(V)
    V += A + B
    for k in range(n):
        j = (k + 1) % n
        F.append([loop[k], base + k, base + j, loop[j]]); M.append(mat)
        F.append([base + k, base + n + k, base + n + j, base + j]); M.append(side or mat)
    F.append([base + n + k for k in range(n)]); M.append(side or mat)
    K.emit(V, F, M)


def plane(o, a, b):
    """Flat surface through o with unit directions a, b."""
    o, a, b = Vector(o), Vector(a).normalized(), Vector(b).normalized()
    return lambda u, v: o + a * u + b * v


FLAT = plane((0, 0, 0), (1, 0, 0), (0, 1, 0))


# ---- fittings: all on the local xy plane, growing along +z -------------------------------------------------------------
def vent(K, w, h, n=5, frame="hull2", slat="dark", back="dark", rim=.0, depth=.05):
    """Framed louvre."""
    f = rim or min(w, h) * .13
    K.box((0, 0, .0), (w - f, h - f, depth * .5), back, 0)
    for s in (-1, 1):
        K.box((s * (w - f) / 2, 0, depth * .4), (f, h, depth * 1.4), frame, 0)
        K.box((0, s * (h - f) / 2, depth * .4), (w - f * 1.6, f, depth * 1.3), frame, 0)
    for i in range(n):
        y = (i + .5) / n * (h - 2 * f) - (h - 2 * f) / 2
        K.box((0, y, depth * .45), (w - 2 * f, (h - 2 * f) / n * .72, depth * .35), slat, 0, rot=rx(32))


def lathe(K, prof, mat, n=24):
    """revolve() without end faces: a ring that stays open in the middle."""
    K.loft([[(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for i in range(n)] for r, z in prof], mat, caps=(False, False))


def lens(K, r, rim="dark", glow="blue", n=16, h=None, ring=None):
    """Sensor eye: stepped housing with a glowing lens."""
    h = h or r * .5
    K.revolve([(r * 1.0, -h * .5, rim), (r, h * .6, rim), (r * .88, h, rim), (r * .7, h, ring or rim), (r * .62, h * .55, "dark"),
               (r * .56, h * .55, glow), (r * .4, h * .85, glow), (r * .02, h, glow)], rim, n)


def port(K, r, frame="hull", n=20, spokes=0, h=None):
    """Round vent: raised collar, dark well, ribbed hub."""
    h = h or r * .3
    K.revolve([(r * 1.02, -h, frame), (r, h * .7, frame), (r * .93, h, frame), (r * .8, h, frame), (r * .74, h * .6, frame), (r * .72, h * .15, "dark"),
               (r * .5, h * .15, "dark"), (r * .46, h * .5, "steel"), (r * .34, h * .62, "steel"), (r * .3, h * .3, "dark"), (r * .02, h * .35, "dark")], frame, n)
    for M in radial(spokes):
        with K.at(M):
            K.box((r * .6, 0, 0), (r * .3, r * .07, h * .7), "dark", 0)


def emblem(K, r, mat="white", h=.02, n=28):
    """T'au sign: a broken ring, the inner circle and the line that cuts them."""
    w = r * .15
    skin_ring = lambda r0, r1, a, b, k: skin(K, FLAT, sector(r0, r1, a, b, 0, k), mat, t=h, b=h * .3, d=.02, grid=0)
    skin_ring(r - w, r, 112, 270, n // 2)
    skin_ring(r - w, r, 270.5, 428, n // 2)
    K.revolve([(r * .36, -.02), (r * .36, h * .8), (r * .34, h)], mat, 16)
    K.box((0, r * .72, h * .4), (w, r * .62, h * 1.2), mat, 0)


def glyphs(K, w, h, mat="dark", d=.02, n=None):
    """A line of T'au writing."""
    n = n or max(2, int(w / h / .85))
    p, s = w / n, h * .16
    for i in range(n):
        x, k = (i + .5) * p - w / 2, K.rng.randrange(5)
        a = p * .62
        L = {0: [(0, .42, a, 0), (-a / 2, 0, 0, .84), (a * .1, -.42, a * .8, 0)], 1: [(a / 2, 0, 0, .84), (0, .42, a, 0), (-a * .2, -.05, a * .5, 0)],
             2: [(0, 0, 0, .84), (a * .3, .42, a * .5, 0)], 3: [(-a / 2, .1, 0, .6), (a / 2, -.1, 0, .6), (0, -.42, a, 0)], 4: [(0, .42, a, 0), (0, -.42, a, 0), (0, 0, a * .4, 0)]}[k]
        for cx, cy, bw, bh in L:
            K.box((x + cx, cy * h, d / 2 - .01), (max(bw, s), max(bh * h, s), d + .02), mat, 0)


def hose(K, pts, r, mat="rubber", ribs=9, n=10, ridge=1.17):
    """Ribbed duct."""
    prof = [r]
    for _ in range(ribs):
        prof += [r * ridge, r * ridge, r]
    K.tube(pts, prof, mat, n, len(prof) - 1)


def blade(K, w, d, h, mat="white", lean=.0, notch=3, slot="dark"):
    """Upright antenna fin, foot at the origin, broad side in xz; slanted tip, dark slots."""
    o = [(-w / 2, 0), (w / 2, 0), (w / 2 + lean, h * .97 - w * .9), (w / 2 + lean - w * .45, h), (-w / 2 + lean, h * .94)]
    with K.at(FRONT):
        K.prism(o, -d / 2, d / 2, mat, min(d, w) * .22)
        for i in range(notch):
            y = h * (.72 + .055 * i)
            x = lean * (y / h) + w * .12
            K.prism(rect(w * .5, h * .022, x, y), -d / 2 - .006, d / 2 + .006, slot, 0)


def dome_plates(K, r, h, mat, gap=.05, t=.035, seg=6, z0=0.0, inner=.55, under="dark", grid=.4, start=0.0, split=True, nseg=6):
    """Low dome of separate plates (circle cut by a line in the middle) on a dark bed."""
    S = lambda x, y: (x, y, z0 + h * (1 - (x * x + y * y) / (r * r)))
    K.revolve([(r * .995, z0 - t * 2, under), (r * .99, z0, under)] + [(r * (1 - i / 5) + .001, z0 + h * (1 - (1 - i / 5) ** 2), under) for i in range(1, 6)], under, 32)
    g = min(gap * .3, .02)
    for i in range(seg):
        skin(K, S, sector(r * inner + gap / 2, r, start + 360 * i / seg, start + 360 * (i + 1) / seg, gap, nseg), mat, t=t, b=g, d=t, grid=grid)
    if split:
        for a in (0, 180):
            skin(K, S, clip(arc(0, 0, r * inner - gap / 2, start + a, start + a + 180, nseg * 2), (0, 0), (-sin(radians(start + a)), cos(radians(start + a))), gap), mat, t=t, b=g, d=t, grid=grid)
    else:
        skin(K, S, arc(0, 0, r * inner - gap / 2, 0, 360 - 360 / (nseg * 3), nseg * 3 - 1), mat, t=t, b=g, d=t, grid=grid)


# ---- gun turret: bld_turret and its weapon variants --------------------------------------------------------------------
RAD = lambda z: .985 - .115 * z                               # outside of the drum at height z


def turret_base(K):
    """Drum with four armour quarters, four outrigger legs; top of the deck at z = 1.54."""
    wall = lambda off: (lambda u, v: ((RAD(v) + off) * sin(u), -(RAD(v) + off) * cos(u), v))    # u = angle from the front
    K.revolve([(1.0, 0, "dark"), (1.03, .02, "dark"), (1.03, .1, "dark"), (.97, .13, "dark"), (.9, .14, "dark"), (.8, 1.3, "dark"), (.8, 1.42, "dark"), (.3, 1.42, "dark")], "dark", 36)
    for q in range(4):
        with K.at(rz(45 + 90 * q)):
            S = lambda u, v: wall(-.03)(u, v)
            def quarter(a, z0, z1, k=.0):                     # outline in (angle, height), a little wider at the foot
                return [(-a - k, z0), (a + k, z0), (a, z1), (-a, z1)]
            arcskin(K, S, quarter(.52, .1, 1.22, .02), "hull", t=.055, b=.02, d=.1, grid=(.11, 0))
            arcskin(K, S, quarter(.38, .34, 1.12, .015), "hull", t=.085, b=.018, d=.0, grid=(.13, 0))
            arcskin(K, S, quarter(.4, .16, .28), "hull2", t=.075, b=.012, d=.0, grid=(.13, 0))
            for s in (-1, 1):
                with K.at(rz(s * 26.5), T(0, -(RAD(.7) + .027), .7), rx(-6.6), FRONT):
                    K.box((0, 0, 0), (.035, .34, .03), "dark", 0)
            with K.at(T(0, -(RAD(1.0) + .055), 1.0), rx(-6.6), FRONT):
                emblem(K, .12, "white", .014, 14)
            with K.at(T(0, -(RAD(.22) + .045), .22), rx(-6.6), FRONT):
                glyphs(K, .34, .055, "dark", .012)
        # recessed bay behind the leg: ribs, duct sockets
        with K.at(rz(90 * q)):
            for i in range(6):
                z = .28 + i * .17
                K.box((0, -RAD(z) + .1, z), (.5, .1, .05), "steel" if i % 2 else "dark", 0)
            with K.at(T(0, 0, 0)):
                turret_leg(K)
    # deck: rim of eight plates, inner ring, turntable well
    for i in range(8):
        a = 45 * i
        K_rim(K, a + 1.2, a + 43.8)
    top = lambda x, y: (x, y, 1.5 - .02 * (1 - (x * x + y * y) / .5))
    for i in range(4):
        skin(K, top, sector(.36, .7, 45 + 90 * i, 135 + 90 * i, .035, 8), "hull2", t=.03, b=.012, d=.05, grid=.25)
    for M in radial(8, 22.5):
        with K.at(M):
            K.box((.62, 0, 1.53), (.1, .05, .03), "dark", 0)


def arcskin(K, S, poly, mat, **k):
    """skin() for S(angle, height): works in metres so that the chamfers stay even."""
    skin(K, lambda u, v: S(u / .95, v), [(p[0] * .95, p[1]) for p in poly], mat, up=(0, -1, 0), **{**k, "grid": (k["grid"][0] * .95, k["grid"][1])})


def K_rim(K, a, b, n=5):
    """One segment of the thick rounded rim round the deck."""
    prof = [(.9, 1.25), (.925, 1.28), (.92, 1.46), (.9, 1.51), (.86, 1.54), (.75, 1.54), (.73, 1.51), (.73, 1.4), (.8, 1.25)]
    K.loft([[(r * cos(radians(a + (b - a) * i / n)), r * sin(radians(a + (b - a) * i / n)), z) for r, z in prof] for i in range(n + 1)], "hull")


def turret_leg(K):
    """Outrigger at the front (-y)."""
    # drawn in (distance, height); SIDE turned so that distance runs to -y
    P = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    w = .25
    with K.at(P):
        K.prism([(1.2, 0), (1.71, 0), (1.71, .3), (1.6, .72), (1.3, 1.2), (1.12, 1.2), (1.16, .4)], -w + .04, w - .04, "dark", .02)
        K.prism([(1.19, 0), (1.74, 0), (1.745, .06), (1.745, .27), (1.72, .295), (1.18, .295)], -w - .035, w + .035, "hull", .03)
        o = [(1.175, .33), (1.735, .33), (1.73, .5), (1.69, .64), (1.6, .82), (1.32, 1.27), (1.25, 1.32), (1.12, 1.32), (1.09, 1.28)]
        K.prism(o, -w - .02, w + .02, "hull", .04)
    # side fields: white shield plate and slots
    for s in (Matrix(), MIRROR_X):
        with K.at(s):
            S = lambda u, v: (w + .02, -u, v)
            skin(K, S, [(1.2, .36), (1.5, .36), (1.33, .84), (1.2, .84)], "white", t=.03, b=.012, d=.02, grid=0, up=(1, 0, 0))
            skin(K, S, [(1.57, .38), (1.68, .38), (1.67, .54), (1.55, .8), (1.32, 1.17), (1.18, 1.22), (1.18, .9), (1.385, .9)], "hull", t=.018, b=.01, d=.02, grid=0, up=(1, 0, 0))
            for i in range(3):
                K.box((w + .035, -1.42 - i * .075, .16), (.02, .035, .12), "dark", 0)
    # round sensor well on the slope
    a, b = Vector((0, -1.6, .82)), Vector((0, -1.32, 1.27))
    t = (b - a).normalized()
    n = Vector((0, -t.z, t.y))
    n = n if n.z > 0 else -n
    m = Matrix((Vector((1, 0, 0)), t, Vector((1, 0, 0)).cross(t))).transposed().to_4x4()
    with K.at(Matrix.Translation(a.lerp(b, .12)), m):
        # collar, inner wall and well are parts of their own: joined, the UV unwrap lays the wall over the near side of the ring
        lathe(K, [(.215, -.12), (.213, .055), (.2, .068), (.168, .068)], "hull", 24)
        lathe(K, [(.17, .0675), (.166, .0675), (.165, .012)], "hull", 24)
        K.revolve([(.17, -.1, "dark"), (.17, .016, "dark"), (.1, .016, "dark"), (.099, .034, "steel"), (.09, .036, "steel"), (.068, .036, "steel"), (.067, .02, "dark"), (.002, .022, "dark")], "dark", 20)
        for M in radial(4, 45):
            with K.at(M):
                K.box((.13, 0, .022), (.07, .018, .03), "steel", 0)
    with K.at(Matrix.Translation(a.lerp(b, .78) + n * .0), m):
        K.box((0, 0, .0), (.3, .1, .03), "hull2", .01)
        K.box((0, 0, .012), (.2, .03, .03), "dark", 0)
    with K.at(T(0, -1.745, .16), FRONT):
        vent(K, .3, .14, 3, "hull2", "dark", "dark", depth=.02)
    # struts to the drum
    for z in (.9, .33):
        K.cyl((0, -1.2, z), (0, -.8, z), .075, "steel", n=14)
        for y in (-1.12, -1.02):
            K.cyl((0, y - .025, z), (0, y + .025, z), .1, "dark", n=12, bevel=.008)
        K.cyl((0, -.93, z), (0, -.84, z), .125, "hull2", n=16, bevel=.015)


def turret_head(K):
    """Turntable, sensor block, axle of the guns and the round roof with its four red lamps."""
    with K.on("aim_horizontal_main"):
        K.revolve([(.34, 1.44, "dark"), (.34, 1.55, "dark"), (.31, 1.58, "steel"), (.25, 1.58, "steel"), (.24, 1.64, "dark"), (.2, 1.66, "dark"), (.1, 1.66, "dark")], "dark", 28)
        for s in (-1, 1):
            K.box((s * .2, .03, 1.68), (.06, .3, .16), "dark", .015)
    with K.on("turret_sensory_box"):
        o = [(-.21, -.3), (.21, -.3), (.24, -.24), (.24, .3), (.16, .37), (-.16, .37), (-.24, .3), (-.24, -.24)]
        K.prism(o, 1.68, 2.0, "hull", .025, 2)
        K.prism(inset(o, .03), 1.99, 2.08, "dark", .01)
        with K.at(T(0, -.3, 1.84), FRONT):
            K.box((0, 0, .0), (.36, .24, .05), "dark", .015)
            with K.at(T(.09, -.02, .03)):
                lens(K, .075, "steel", "red", 16, .04)
            with K.at(T(-.1, .035, .03)):
                lens(K, .042, "steel", "cyan", 12, .03)
            with K.at(T(-.1, -.065, .03)):
                lens(K, .032, "steel", "cyan", 10, .025)
        with K.at(T(0, .37, 1.84), FRONT, ry(180)):
            vent(K, .26, .2, 4, "hull2", "dark", "dark", depth=.03)
    with K.on("aim_vertical_main"):
        K.cyl((-.36, .03, 1.8), (.36, .03, 1.8), .07, "steel", n=14)
        for s in (-1, 1):
            K.cyl((s * .25, .03, 1.8), (s * .29, .03, 1.8), .11, "dark", n=16, bevel=.01)
    with K.on("turret_head"):
        cap = lambda x, y: (x, y, 2.362 - .2 * ((x * x + y * y) / 1.1) ** .9)
        K.revolve([(.2, 2.04, "dark"), (.5, 2.055, "dark"), (.55, 2.03, "steel"), (.62, 2.03, "steel"), (.66, 2.06, "dark"), (.95, 2.09, "dark"), (1.0, 2.12, "dark"), (.98, 2.16, "dark")]
                  + [(r, cap(r, 0)[2] - .0, "dark") for r in (.75, .4, .01)], "dark", 32)
        K.revolve([(.96, 2.07, "hull2"), (1.05, 2.095, "hull2"), (1.09, 2.13, "hull"), (1.09, 2.155, "hull"), (1.06, 2.185, "hull"), (1.0, 2.2, "hull"), (.985, 2.17, "hull"), (.96, 2.07, "hull2")], "hull", 48)
        for i in range(8):
            skin(K, cap, sector(.735, .965, 45 * i, 45 * (i + 1), .022, 6), "hull", t=.026, b=.01, d=.04, grid=0)
        for i in range(8):
            with K.at(rz(45 * i + 22.5), T(.85, 0, cap(.85, 0)[2] + .026), ry(9)):
                K.box((0, 0, 0), (.09, .045 if i % 2 else .16, .02), "hull2" if i % 2 else "dark", .006)
        for a in (0, 180):
            skin(K, cap, clip(sector(.39, .715, a, a + 180, 0, 16), (0, 0), (0, 1 if a == 0 else -1), .03), "white", t=.026, b=.01, d=.04, grid=.4)
        skin(K, cap, arc(0, 0, .365, 0, 350, 23), "white", t=.026, b=.01, d=.04, grid=.3)
        # sign on the roof: the circle and the line that leaves it to the front
        skin(K, cap, arc(0, 0, .15, 0, 345, 23), "maroon", t=.036, b=.008, d=.02, grid=0)
        skin(K, cap, rect(.07, .24, 0, -.55), "maroon", t=.034, b=.008, d=.02, grid=(0, .12))
        for k, b in enumerate(("side_red_light_01", "side_red_light_002", "side_red_light_003", "side_red_light_004")):
            with K.at(rz(90 * k)):
                K.box((.98, 0, 2.06), (.2, .1, .05), "hull", .015)
                K.cyl((1.0, 0, 2.02), (1.12, 0, 2.02), .042, "hull", n=12, bevel=.008)
                K.ball((1.118, 0, 2.02), .03, "red", 10, 6)
                K.box((.85, 0, 2.05), (.16, .07, .05), "dark", .01)


def burst_cannon(K, side):
    """side = 'l' (+x) or 'r' (-x): housing on its bone, the four barrels on the spinning bone."""
    x, z = .455 if side == "l" else -.462, 1.8
    s = 1 if side == "l" else -1
    ax = Matrix.Translation((x, 0, z)) @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))     # +z of the part looks to -y
    with K.on(f"burstcannons_{side}"):
        with K.at(ax):
            K.revolve([(.1, -.66, "dark"), (.13, -.63, "dark"), (.13, -.5, "dark"), (.155, -.47, "dark"), (.17, -.44, "steel"), (.17, -.4, "steel"), (.155, -.38, "dark"), (.155, .1, "dark"),
                       (.175, .12, "steel"), (.175, .2, "steel"), (.165, .215, "steel"), (.13, .215, "dark"), (.12, .16, "dark")], "dark", 24)
            K.ring((0, 0, .06), .157, .012, "cyan", n=20, ns=4)
            # armour shell over the housing, open at the bottom
            for a0, a1 in ((20, 160),):
                shell = lambda u, v: (.158 * cos(u / .158), .158 * sin(u / .158), v)
                skin(K, shell, [(radians(a0) * .158, -.36), (radians(a1) * .158, -.36), (radians(a1) * .158, .02), (radians(a0) * .158, .02)], "hull", t=.028, b=.01, d=.02, grid=(.055, 0), up=(0, 1, 0))
            for i in range(4):
                with K.at(rz(45 * i + 22), T(0, .13, -.565)):
                    K.box((0, 0, 0), (.03, .02, .1), "steel", 0)
        K.box((x + s * .17, .12, z - .02), (.07, .24, .13), "dark", .02)
        K.cyl((x + s * .19, .12, z - .02), (x + s * .225, .12, z - .02), .045, "steel", n=12, bevel=.008)
        K.box((x - s * .17, .05, z), (.1, .18, .15), "dark", .02)
        K.box((x, .06, z - .17), (.14, .34, .07), "dark", .015)
        K.tube([(x, .3, z - .17), (x - s * .06, .42, z - .16), (x - s * .1, .52, z - .06), (x - s * .06, .56, z)], .025, "rubber", 8, 8)
    with K.on(f"burstbarrels_{side}"):
        with K.at(ax):
            K.cyl((0, 0, .12), (0, 0, 1.08), .03, "dark", n=8)
            K.revolve([(.1, .15, "dark"), (.125, .2, "dark"), (.125, .26, "steel"), (.11, .28, "steel"), (.02, .28, "steel")], "dark", 16)
            K.revolve([(.02, .82, "dark"), (.13, .82, "dark"), (.14, .83, "dark"), (.14, .87, "dark"), (.13, .88, "dark"), (.02, .88, "dark")], "dark", 16)
            K.revolve([(.02, 1.06, "dark"), (.15, 1.06, "steel"), (.165, 1.075, "steel"), (.165, 1.12, "steel"), (.15, 1.135, "steel"), (.02, 1.135, "dark")], "dark", 20)
            for M in radial(4, 45):
                with K.at(M, T(.088, 0, 0)):
                    K.revolve([(.036, .2, "steel"), (.036, .74, "steel"), (.046, .75, "dark"), (.046, .95, "dark"), (.036, .96, "steel"), (.036, 1.13, "steel"), (.044, 1.135, "steel"),
                               (.044, 1.2, "steel"), (.03, 1.2, "steel"), (.026, 1.14, "dark"), (.002, 1.14, "dark")], "steel", 8)


# ---- weapons of the turret variants, the rifle also on the listening posts -------------------------------------------------
def missile_pod(K, side):
    """Six-tube pod; tips on the bone that kicks when they fire."""
    s = 1 if side == "l" else -1
    A = (T(s * .53, 0, 1.79), FRONT)                              # +z of the part looks to the front
    o = rounded(rect(.37, .43), .05, 2)
    cells = [(sx * .083, (j - 1) * .136) for sx in (-1, 1) for j in range(3)]
    with K.on("missile_pod_pivot"):
        with K.at(*A):
            K.prism(o, -.36, .17, "dark", .02)
            K.prism(inset(o, .025), -.42, -.35, "steel", .02)
            K.prism(inset(o, .02), .16, .2, "dark", 0)
            K.prism(o, .195, .25, "steel", .016)
            K.prism(inset(o, .022), .24, .262, "dark", .006)
            for x, y in cells:
                with K.at(T(x, y, .255)):
                    lathe(K, [(.066, -.005), (.066, .022), (.06, .03), (.05, .03)], "steel", 12)
                    lathe(K, [(.0505, .0295), (.0495, .0295), (.049, .004)], "dark", 12)
                    K.revolve([(.052, -.004), (.052, .006), (.002, .006)], "dark", 12)
            with K.at(T(0, 0, -.42), ry(180)):
                vent(K, .26, .3, 4, "dark", "steel", "dark", depth=.03)
            # top: raised spine, clamps
            K.box((0, .215, -.1), (.2, .025, .42), "steel", .008)
            for z in (-.24, .06):
                K.box((0, .0, z), (.385, .445, .035), "steel", .012)
        for t in (1, -1):                                         # cheeks outside and inside
            S = lambda u, v: (s * .53 + t * .185, u, v)
            up = (t, 0, 0)
            skin(K, S, [(-.03, 1.62), (.2, 1.62), (.2, 1.96), (.05, 1.96), (-.03, 1.88)], "hull" if t == s else "dark", t=.022, b=.008, d=.02, grid=0, up=up)
            skin(K, S, [(.28, 1.62), (.35, 1.62), (.35, 1.96), (.28, 1.96)], "steel", t=.016, b=.006, d=.02, grid=0, up=up)
            if t == s:
                for i in range(3):
                    K.box((s * .53 + t * .21, .03 + i * .05, 1.7), (.012, .022, .09), "dark", 0)
                K.box((s * .53 + t * .207, .11, 1.86), (.012, .12, .018), "cyan", 0)
        K.box((s * .33, .03, 1.8), (.07, .22, .2), "dark", .02)
    with K.on(f"missile_pod_{side}_missile"):
        with K.at(*A):
            for x, y in cells:
                with K.at(T(x, y, .255)):
                    K.revolve([(.038, -.02, "steel"), (.038, .018, "steel"), (.034, .036, "white"), (.022, .054, "white"), (.003, .062, "white")], "steel", 10)


def rifle_housing(K, s=1):
    """Body of the plasma rifle round the axis x = 0, z = 0, muzzle to -y; s = side that looks outwards."""
    sec = lambda w, z0, z1, c=.03: [(-w + c, z0), (w - c, z0), (w, z0 + c), (w, z1 - c), (w - c, z1), (-w + c, z1), (-w, z1 - c), (-w, z0 + c)]
    L = [(.73, .1, -.13, .06), (.71, .125, -.16, .08), (.42, .13, -.185, .1), (.36, .135, -.185, .165), (-.16, .135, -.175, .165), (-.2, .115, -.15, .145)]
    K.loft([[(x, y, z) for x, z in sec(w, a, b)] for y, w, a, b in L], "dark")
    for t in (1, -1):
        S = lambda u, v: (t * .132, u, v)
        up = (t, 0, 0)
        skin(K, S, [(-.13, -.02), (.33, -.02), (.33, .135), (-.13, .135)], "steel", t=.02, b=.008, d=.02, grid=0, up=up)
        skin(K, S, [(-.13, -.15), (.2, -.15), (.26, -.05), (-.13, -.05)], "dark", t=.018, b=.007, d=.02, grid=0, up=up)
        for i in range(3):
            K.box((t * .154, .29 - i * .055, .058), (.012, .02, .11), "dark", 0, rot=rx(35))
        for y in (-.03, -.095):
            with K.at(T(t * .152, y, .07), rz(90 * t), FRONT):
                K.revolve([(.028, -.01, "dark"), (.028, .008, "dark"), (.02, .01, "dark"), (.017, .006, "cyan"), (.002, .009, "cyan")], "dark", 10)
        K.box((t * .146, .46, -.03), (.02, .2, .05), "steel", .006)
    K.box((0, .05, .165), (.13, .3, .03), "steel", .01)
    K.box((0, .55, .1), (.15, .16, .1), "steel", .025)
    K.cyl((0, .74, -.03), (0, .7, -.03), .07, "steel", n=14, bevel=.012)
    # carrying handle outside, power cell below
    K.tube([(s * .12, .36, -.1), (s * .25, .33, -.115), (s * .25, .07, -.115), (s * .12, .04, -.1)], .02, "dark", 6, 9)
    K.box((0, .1, -.2), (.14, .3, .05), "dark", .014)
    # collar the barrel slides through
    with K.at(FRONT):
        K.revolve([(.1, .17, "dark"), (.145, .18, "steel"), (.15, .2, "steel"), (.15, .245, "steel"), (.14, .26, "steel"), (.1, .26, "dark")], "dark", 20)


def rifle_barrel(K):
    """Barrel jacket with a glowing slit, slotted muzzle; from y = -.1 to -1.29."""
    with K.at(FRONT):
        K.revolve([(.05, .1), (.108, .12), (.108, .87), (.05, .89)], "dark", 18)
        for a in (0, 120, 240):                                   # three long shells, light in the gaps
            sh = lambda u, v: (.108 * cos(u / .108), .108 * sin(u / .108), v)
            h = radians(48) * .108
            c = radians(90 + a) * .108
            n = Vector((cos(radians(90 + a)), sin(radians(90 + a)), 0))
            skin(K, sh, [(c - h, .33), (c + h, .33), (c + h, .78), (c + h * .6, .84), (c - h * .6, .84), (c - h, .78)], "steel" if a == 0 else "dark", t=.028, b=.01, d=.02, grid=(.05, 0), up=n)
            with K.at(rz(150 + a)):
                K.box((.112, 0, .56), (.012, .018, .42), "cyan", 0)
        K.revolve([(.1, .84, "dark"), (.143, .85, "steel"), (.15, .865, "steel"), (.15, .91, "steel"), (.14, .925, "steel"), (.1, .925, "dark")], "dark", 20)
        K.revolve([(.08, .92), (.112, .925), (.112, 1.08), (.07, 1.1)], "dark", 14)
        for M in radial(10):
            with K.at(M):
                K.box((.122, 0, 1.005), (.03, .045, .17), "steel", 0)
        K.revolve([(.08, 1.07, "steel"), (.14, 1.08, "steel"), (.142, 1.12, "steel"), (.1, 1.215, "steel"), (.075, 1.22, "steel")], "steel", 18)
        K.revolve([(.068, 1.2, "dark"), (.068, 1.275, "dark"), (.06, 1.285, "dark"), (.045, 1.285, "dark"), (.042, 1.27, "cyan"), (.002, 1.27, "cyan")], "dark", 6)


def plasma_rifle(K, side):
    s = 1 if side == "l" else -1
    x = .455 * s
    with K.on(f"plasma_rifle_{side}"):
        with K.at(T(x, 0, 1.815)):
            rifle_housing(K, s)
        K.box((s * .32, .05, 1.8), (.1, .18, .15), "dark", .02)
    with K.on(f"plasma_barrel_{side}"):
        with K.at(T(x, 0, 1.815)):
            rifle_barrel(K)


# ---- later additions ---------------------------------------------------------------------------------------------------------
def frame(o, t, n):
    """Local y along t, z along n (made square to t), x to the right of them, origin o."""
    t, n = Vector(t).normalized(), Vector(n)
    n = (n - t * n.dot(t)).normalized()
    return Matrix.Translation(o) @ Matrix((t.cross(n), t, n)).transposed().to_4x4()


def lin(P, z):
    """Broken line through (z, value) points."""
    if z <= P[0][0]:
        return P[0][1]
    for a, b in zip(P, P[1:]):
        if z <= b[0]:
            return a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0])
    return P[-1][1]


def sheet(K, S, nu, nv, t, mat):
    """Cloth or hide: S(u, v) for u, v in 0..1 -> point; closed, t thick."""
    e, V, F, m = 1e-3, [], [], nu + 1
    P, N = [], []
    for j in range(nv + 1):
        for i in range(m):
            u, v = i / nu, j / nv
            a = Vector(S(min(u + e, 1), v)) - Vector(S(max(u - e, 0), v))
            b = Vector(S(u, min(v + e, 1))) - Vector(S(u, max(v - e, 0)))
            P.append(Vector(S(u, v))); N.append(a.cross(b).normalized())
    n = len(P)
    V = [p + q * t / 2 for p, q in zip(P, N)] + [p - q * t / 2 for p, q in zip(P, N)]
    for j in range(nv):
        for i in range(nu):
            q = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)
            F += [q, tuple(k + n for k in q[::-1])]
    E = [i for i in range(m)] + [j * m + nu for j in range(1, nv + 1)] + [nv * m + i for i in range(nu - 1, -1, -1)] + [j * m for j in range(nv - 1, 0, -1)]
    F += [(a, a + n, E[(k + 1) % len(E)] + n, E[(k + 1) % len(E)]) for k, a in enumerate(E)]
    K.emit(V, F, mat)


def rope(K, pts, r, mat="rope", n=5, pitch=4.2):
    """Laid rope: a tube whose thickness swells once per strand."""
    pts = [Vector(p) for p in pts]
    L = sum((b - a).length for a, b in zip(pts, pts[1:]))
    k = max(3, int(L / (r * pitch)))
    prof = [r * (1.12 if i % 2 else .86) for i in range(2 * k + 1)]
    K.tube(pts, prof, mat, n, len(prof) - 1)


def wind(K, a, b, w, d, turns, r, mat="rope"):
    """Lashing: rope wound round a bar of the section w (x) by d (y), from a to b."""
    a, b = Vector(a), Vector(b)
    P = []
    for i in range(turns * 4 + 1):
        q = a.lerp(b, i / (turns * 4))
        x, y = [(-1, -1), (1, -1), (1, 1), (-1, 1)][i % 4]
        P.append(q + Vector((x * w / 2, y * d / 2, 0)))
    for p, q in zip(P, P[1:]):
        e = (q - p).normalized() * r * .7
        K.tube([p - e, q + e], r, mat, 5, 1)


def turned(prof, R, off=0.0):
    """Surface of a turned part for skin(): u = angle in degrees times radians(1) * R (use U = lambda a: radians(a) * R),
    v = metres along the smooth line through prof [(r, z)]. Returns S, length."""
    P = [spline(prof, i / 60) for i in range(61)]
    C = [0.0]
    for p, q in zip(P, P[1:]):
        C.append(C[-1] + (q - p).length)

    def S(u, v):
        i = next((k for k in range(60) if v <= C[k + 1]), 59)
        p = P[i].lerp(P[i + 1], (v - C[i]) / max(C[i + 1] - C[i], 1e-6))
        d = P[i + 1] - P[i]
        n = Vector((-d.y, d.x)).normalized() if (P[-1] - P[0]).x > 0 else Vector((d.y, -d.x)).normalized() * -1
        return ((p.x + off * n.x) * cos(u / R), (p.x + off * n.x) * sin(u / R), p.y + off * n.y)
    return S, C[-1]


def energy(K):
    """Colours of the glowing energy columns: pale middle, two steps between, violet edge."""
    for n, c in (("beam", (134, 208, 228)), ("halo", (124, 160, 232)), ("halo0", (108, 116, 230)), ("violet", (92, 78, 222))):
        K.mat(n, c, low=tuple(x * .97 for x in c), high=tuple(min(255, x * 1.03) for x in c), rough=.3, bump=0, scale=1, glow=.74, dirt=0, wear=0)


from tau_stage import Kit                                          # last: the kit with construction, drones and doors
