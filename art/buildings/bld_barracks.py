"""T'au barracks: shell dome with a light ring, two vaulted gates, ladders, towers of different kinds."""
from common_tau import *

K = Kit("tau", "bld_barracks")
mats(K)
G = .05
Z0 = -.21

# ---- dome ----------------------------------------------------------------------------------------------------------------
PROF = [(1.62, 2.24), (2.05, 2.1), (2.45, 1.86), (2.78, 1.52), (2.95, 1.12), (3.02, .7), (3.05, .15)]
CUM = [0.0]
for p, q in zip(PROF, PROF[1:]):
    CUM.append(CUM[-1] + math.dist(p, q))
U = 2.4                                                          # metres of u for one radian


def dome(u, v, off=0.0):
    """u = angle (from +x) times U, v = way down the shell from the light ring."""
    i = max(k for k in range(len(CUM) - 1) if v >= CUM[k] or k == 0)
    p = spline(PROF, (i + (v - CUM[i]) / (CUM[i + 1] - CUM[i])) / (len(PROF) - 1))
    a = u / U
    return ((p[0] + off) * cos(a), (p[0] + off) * .955 * sin(a), p[1] + off * .4)


LIP = 1.4


def low(f):
    """Lower edge of the shell at the angle f (degrees) from the x axis: legs at both ends, lip between."""
    f = abs(f)
    t = min(max((f - 11) / 23, 0), 1)
    return 2.62 + (LIP + .04 - 2.62) * t ** .62


deg = lambda a: radians(a) * U
K.revolve([(2.3, 1.36, "dark"), (2.66, 1.44, "dark"), (2.72, 1.5, "dark"), (2.42, 1.81, "dark"), (2.02, 2.05, "dark"), (1.6, 2.19, "dark"), (1.5, 2.1, "dark")], "dark", 56, sy=.955)
for side in (0, 180):
    # leg over the end of the building
    fs = [-34] + [s * (11 + 23 * (i / 9) ** 1.6) for s, r in ((-1, range(8, -1, -1)), (1, range(9))) for i in r] + [34]
    o = [(deg(side + f), low(f)) for f in fs] + [(deg(side + 34 - .8), .03), (deg(side - 34 + .8), .03)]
    c = deg(side)
    skin(K, lambda u, v: dome(u, v, -.09), [(c + (p[0] - c) * .95, p[1] * .985 + .01) for p in o], "dark", t=.03, b=.01, d=.12, grid=.5)
    skin(K, dome, clip(o, (0, .955), (0, -1), G), "hull", t=.05, b=.02, d=.05, grid=.3)
    skin(K, dome, clip(o, (0, .955), (0, 1), G), "hull", t=.06, b=.025, d=.14, grid=.3)
    # rolled lip round the two arched openings
    for s in (-1, 1):
        e = [dome(deg(side + s * (11.5 + 22 * (i / 10) ** 1.6)), low(11.5 + 22 * (i / 10) ** 1.6) - .05, .06) for i in range(11)]
        K.tube(e, .055, "hull", 8, 14)
        for i in (2, 5):
            f = 14 + i * 2.6
            skin(K, dome, rect(.16, .13, deg(side + s * f), 1.2 + .1 * (5 - i)), "hull2", t=.08, b=.012, d=.02, grid=0)
    # maroon spade
    sp = [(-.5, .05), (-.7, .3), (-.66, .52), (-.42, .74), (-.24, 1.0), (-.19, 1.35), (-.19, 1.7), (.19, 1.7), (.19, 1.35), (.24, 1.0), (.42, .74), (.66, .52), (.7, .3), (.5, .05)]
    big = [(p[0] * 1.07 + (.03 if p[0] > 0 else -.03), p[1] + (.04 if p[1] > .06 else .0)) for p in sp]
    skin(K, dome, [(c + p[0], p[1]) for p in big], "dark", t=.074, b=0, d=.03, grid=.3)
    skin(K, dome, [(c + p[0], p[1]) for p in sp], "maroon", t=.1, b=.018, d=.02, grid=.3)
# upper field and lip between the legs
for mid in (90, 270):
    for a, b in ((-56, -20), (-20, 20), (20, 56)):
        o = [(deg(mid + a) + G / 2 * 1.4, .03), (deg(mid + b) - G / 2 * 1.4, .03), (deg(mid + b) - G / 2, .93), (deg(mid + a) + G / 2, .93)]
        if a == -20:                                            # chevron cut into the middle plate
            c = deg(mid)
            o = o[:3] + [(c + .28, .93), (c, .72), (c - .28, .93)] + o[3:]
        skin(K, dome, o, "hull", t=.05, b=.02, d=.05, grid=.3)
    for a, b in ((-56, -38), (-38, 0), (0, 38), (38, 56)):
        o = [(deg(mid + a) + G / 2, .98), (deg(mid + b) - G / 2, .98), (deg(mid + b) - G / 2, 1.44), (deg(mid + a) + G / 2, 1.44)]
        skin(K, dome, o, "maroon" if abs(a + b) > 60 else "hull", t=.06, b=.025, d=.16, grid=(.3, .16))
    for f in (-37, 37, -12, 12):
        v = .5 if abs(f) > 20 else .3
        skin(K, dome, rect(.17, .13, deg(mid + f), v), "hull2", t=.075, b=.012, d=.02, grid=0)
    for f in (-28, 28):
        skin(K, dome, rect(.5, .045, deg(mid + f), .8), "dark", t=.06, b=0, d=.02, grid=(.2, 0))
    p = dome(deg(mid - 30), .62, .055)
    q = Vector(dome(deg(mid - 30), .5, .055)) - Vector(p)
    x = Vector((sin(radians(mid - 30)), -cos(radians(mid - 30)), 0)) * -1
    y = q.normalized(); z = x.cross(y).normalized()
    with K.at(Matrix.Translation(p), Matrix((x, y, z)).transposed().to_4x4()):
        glyphs(K, .62, .1, "dark", .015)

# light ring
K.revolve([(1.68, 2.16, "hull"), (1.67, 2.29, "hull"), (1.63, 2.32, "hull"), (1.58, 2.31, "hull"), (1.55, 2.26, "hull"), (1.54, 2.12, "dark"), (1.18, 2.12, "dark"), (1.18, 2.4, "dark")], "dark", 56, sy=.97)
N = 36
for i in range(N):
    a = 360 * (i + .5) / N
    lit = 8 < a < 188
    with K.at(rz(a), T(1.37, 0, 2.15), ry(8)):
        K.box((0, 0, 0), (.32, .19, .1), "blue" if lit else "steel", .012 if not lit else 0)
        if lit:
            K.box((-.05, 0, .045), (.15, .1, .02), "cyan", 0)
    with K.at(rz(a + 180 / N), T(1.37, 0, 2.18), ry(8)):
        K.box((0, 0, 0), (.36, .035, .11), "dark", 0)
for a, m in ((90, "red"), (270, "white"), (0, "steel"), (180, "steel")):
    with K.at(rz(a), T(1.38, 0, 2.22), ry(8)):
        K.box((0, 0, 0), (.32, .24, .1), "dark", .02)
        K.revolve([(.07, .04), (.07, .06), (.04, .08), (.002, .085)], m, 12)

# cap
capS = lambda x, y: (x, y, 2.57 - .17 * (x * x + y * y) / 1.44)
K.revolve([(1.1, 2.2, "dark"), (1.13, 2.36, "dark"), (1.16, 2.39, "dark"), (.8, 2.47, "dark"), (.4, 2.53, "dark"), (.01, 2.55, "dark")], "dark", 48)
for a, b, m in ((-34, 34, "hull"), (34, 146, "maroon"), (146, 214, "hull"), (214, 326, "maroon")):
    skin(K, capS, sector(.99, 1.22, a, b, G, 12), m, t=.04, b=.018, d=.09, grid=0)
disc = arc(0, 0, .955, 0, 352.5, 47)
up_, dn = clip(disc, (0, .17), (0, 1), G), clip(disc, (0, -.17), (0, -1), G)
skin(K, capS, up_, "hull", t=.045, b=.018, d=.05, grid=.3)
skin(K, capS, dn, "hull", t=.045, b=.018, d=.05, grid=.3)
skin(K, capS, clip(clip(disc, (0, .17), (0, -1), G), (0, -.17), (0, 1), G), "hull2", t=.03, b=.012, d=.05, grid=.3)
with K.at(T(0, -.52, 2.575), rx(5)):
    emblem(K, .24, "white", .022, 24)
for x in (-.55, .55):
    K.box((x, 0, 2.585), (.3, .12, .04), "dark", .01)
# antenna group
K.box((.1, .66, 2.58), (.62, .5, .1), "dark", .03)
with K.at(T(.13, .58, 2.55), rz(-35)):
    K.box((0, 0, .12), (.18, .12, .3), "dark", .02)
    blade(K, .15, .05, 1.63, "white", .03, 4)
with K.at(T(.2, .78, 2.55), rz(-35)):
    blade(K, .11, .045, 1.2, "steel", -.02, 2)
K.cyl((-.2, .74, 2.5), (-.2, .74, 2.75), .035, "dark", n=8)
K.cyl((-.2, .74, 2.7), (-.2, .74, 3.26), .024, "hull", .012, 8)
count(K, "dome")
K.dome = len(K.bm.verts)                                        # all up to here is the roof: it lifts for what hovers (tau_stage.py)

# ---- wall under the shell --------------------------------------------------------------------------------------------------
RW = lambda z: 2.78 - .2 * (z - Z0)
K.revolve([(2.86, Z0, "dark"), (2.86, Z0 + .13, "dark"), (2.8, Z0 + .17, "dark"), (RW(0) - .05, Z0 + .2, "dark"), (RW(1.45) - .05, 1.45, "dark")], "dark", 56, sy=.955)
for mid in (90, 270):
    for a, b in ((-78, -62), (-62, -42), (-42, -19), (19, 42), (42, 62), (62, 78)):
        S = lambda u, v: ((RW(v)) * cos(u / U), (RW(v)) * .955 * sin(u / U), v)
        for z0, z1, m in ((.02, .28, "hull2"), (.32, 1.4, "hull")):
            o = [(deg(mid + a) + .02, z0), (deg(mid + b) - .02, z0), (deg(mid + b) - .02, z1), (deg(mid + a) + .02, z1)]
            m = m if max(abs(a), abs(b)) < 63 else "hull3"
            skin(K, S, o, m, t=.035, b=.015, d=.05, grid=(.3, 0), up=(0, sin(radians(mid)), 0))
        c = deg(mid + (a + b) / 2)
        if max(abs(a), abs(b)) > 63:
            continue
        skin(K, S, rect(.4, .3, c, .85), "hull2", t=.05, b=.012, d=.03, grid=(.25, 0), up=(0, sin(radians(mid)), 0))
        skin(K, S, rect(.3, .05, c, .55), "dark", t=.05, b=0, d=.03, grid=(.2, 0), up=(0, sin(radians(mid)), 0))


def ladder():
    """Boarding ramp at the front (-y): two rails, three grey steps."""
    k = Vector((0, -.72, -1.68)).normalized()                     # way down
    for s in (-1, 1):
        with K.at(T(s * .6, 0, 0), SIDE):
            K.prism([(-3.24, Z0), (-2.5, Z0), (-2.4, 1.5), (-2.62, 1.5), (-2.7, 1.42)], -.09, .09, "hull", .03)
        K.box((s * .6, -2.99, .62), (.09, .05, .7), "hull2", .015, rot=rx(-21))
    with K.at(SIDE):
        K.prism([(-3.04, Z0), (-2.4, Z0), (-2.3, 1.45), (-2.45, 1.45)], -.53, .53, "dark", .01)
    for i in range(3):
        z = 1.1 - i * .52
        y = -2.62 - i * .215
        with K.at(T(0, y, z), rx(-13)):
            K.box((0, .02, 0), (.96, .12, .46), "white", .035)
            K.box((0, -.05, -.17), (.9, .1, .07), "steel", .015)
            for s in (-1, 1):
                K.box((s * .3, -.05, .06), (.2, .03, .05), "dark", 0)


with K.at(MIRROR_Y):                                             # behind only: the front is the hangar door (tau_stage.py)
    ladder()
count(K, "wall")

# ---- ends of the shell: nose in the west, lamp panel in the east -------------------------------------------------------------
with K.at(SIDE):                                                  # outlines in (y, z)
    pass
P = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # (a, b, c) -> (-a, c, b): outline in (-x, z), pulled along y
with K.at(P):
    K.prism([(2.8, Z0), (3.4, Z0), (3.4, .38), (3.1, 1.2), (2.8, 1.25)], -.52, .52, "dark", .03)
    K.prism([(2.9, Z0), (3.55, Z0), (3.53, .0), (3.47, .34), (2.9, .34)], -.46, .46, "maroon", .05)
    K.prism([(2.8, .38), (3.5, .38), (3.44, .62), (3.34, 1.24), (3.24, 1.36), (2.85, 1.42)], -.4, .4, "hull", .06, 2)
for i in range(3):
    K.box((-3.455, (i - .3) * .13, .56), (.06, .055, .28), "dark", 0, rot=ry(8))
K.box((-3.38, 0, 1.02), (.06, .46, .22), "hull2", .02, rot=ry(9))
for s in (-1, 1):
    for i in range(6):
        K.box((-3.08, s * .53, .3 + i * .16), (.42 - i * .04, .07, .08), "steel", .01)
with K.at(T(-3.56, 0, .06), rz(-90), FRONT):
    emblem(K, .13, "white", .02, 16)
# east
K.box((3.0, 0, .45), (.3, .9, 1.3), "dark", .04)
K.box((3.07, 0, .32), (.28, .72, 1.02), "maroon", .05)
for y in (-.18, .18):
    with K.at(T(3.2, y, .62), rz(90), FRONT):
        K.box((0, 0, 0), (.24, .12, .06), "white", .03)
for i in range(3):
    K.box((3.21, (i - 1) * .16, .2), (.03, .08, .3), "dark", 0)


# ---- vaulted gates -------------------------------------------------------------------------------------------------------------
def av(t, hw, h):
    return hw * spow(cos(t), .72), Z0 + (h - Z0) * spow(sin(t), .8)


def band(hw, h, th, y0, y1, mat, n=20, ch=.03, t0=.0, t1=pi):
    """Arch standing on the ground, th thick, from y0 to y1."""
    L = []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        a, b = Vector(av(t, hw, h)), Vector(av(t, hw + th, h + th))
        f = lambda k, y: (a.lerp(b, k).x, y, a.lerp(b, k).y)
        k = ch / th
        L.append([f(0, y0), f(1 - k, y0), f(1, y0 + ch), f(1, y1 - ch), f(1 - k, y1), f(0, y1)])
    K.loft(L, mat)


def gate(hoses):
    """Looks along +y; the mouth is at y = 0."""
    band(.7, 1.26, .08, -1.9, -.14, "dark", ch=.01)
    # roof and wall plates
    S = lambda u, v: (*[av(u / 1.2, .8, 1.36)[0]], v, av(u / 1.2, .8, 1.36)[1])
    for a, b in ((.02, .92), (.98, 2.16), (2.22, 3.12)):
        for y0, y1 in ((-1.85, -.98), (-.58, -.26)):
            skin(K, S, [(a * 1.2, y0), (b * 1.2, y0), (b * 1.2, y1), (a * 1.2, y1)], "hull", t=.04, b=.018, d=.05, grid=(.22, 0), up=(0, 0, 1))
    skin(K, S, rect(.26, .5, pi / 2 * 1.2, -1.36), "hull2", t=.07, b=.018, d=.02, grid=0)
    # white strap in three pieces
    for t0, t1 in ((0, .95), (1.02, 2.12), (2.19, pi)):
        band(.8, 1.36, .13, -.94, -.62, "white", 7, .035, t0, t1)
    band(.8, 1.36, .08, -.9, -.66, "dark", 20, .02)
    # mouth: deep hood with a lighter inner frame
    band(.72, 1.28, .2, -.24, .0, "hull", 22, .05)
    band(.66, 1.2, .1, -.2, -.05, "hull2", 20, .02)
    for i in range(5):
        t = pi * (i + .5) / 5
        x, z = av(t, .93, 1.49)
        with K.at(T(x, -.12, z), ry(degrees(atan2(x / .9, max(z - .3, .05))))):
            K.box((0, 0, 0), (.22, .1, .03), "hull2", .008)
    # door: round leaf with a maroon rim, cut by a line
    K.box((0, -.34, .5), (1.36, .08, 1.42), "dark", .02)
    with K.at(T(0, -.29, .55), FRONT, ry(180)):
        K.revolve([(.6, -.02, "maroon"), (.6, .03, "maroon"), (.57, .055, "maroon"), (.52, .055, "maroon"), (.5, .02, "maroon"), (.02, .02, "dark")], "maroon", 32)
        d = arc(0, 0, .485, 0, 348, 29)
        skin(K, FLAT, clip(d, (0, 0), (1, .25), .035), "hull", t=.05, b=.012, d=.0, grid=0)
        skin(K, FLAT, clip(d, (0, 0), (-1, -.25), .035), "hull", t=.05, b=.012, d=.0, grid=0)
        K.revolve([(.1, .04, "steel"), (.1, .07, "steel"), (.07, .08, "steel"), (.06, .06, "cyan"), (.002, .07, "cyan")], "steel", 14)
    K.box((0, -.12, Z0 + .05), (1.5, .4, .1), "dark", .02)
    for s in (-1, 1):
        K.box((s * .52, -.12, Z0 + .22), (.09, .3, .36), "hull2", .025)
        K.box((s * .52, .02, Z0 + .3), (.05, .03, .12), "cyan", 0)
    # bent pipes on the outer wall
    for i in range(3):
        z, r = .78 - i * .13, .045
        x = hoses * .87
        K.tube([(x * .97, -1.75 + i * .02, z), (x * 1.04, -1.5, z), (x * 1.07, -1.24 - i * .1, z - .02), (x * 1.07, -1.12 - i * .1, z - .14), (x * 1.06, -1.1 - i * .1, .1 + i * .03)], r, "dark", 8, 12)
    K.box((hoses * .9, -1.22, .06), (.14, .42, .14), "steel", .03)


AX = 22.2
for m in (Matrix(), MIRROR_Y):
    with K.at(m, T(3.68, -2.24, 0), rz(-90 - AX)):
        gate(1)
count(K, "gates")


# ---- towers --------------------------------------------------------------------------------------------------------------------
def wrap(r, a0, a1, z0, z1, mat, t=.035, b=.015, k=0.0, grid=.2):
    """Plate bent round an upright cylinder; angles in degrees. k = slanted lower corner."""
    S = lambda u, v: (r * cos(u / r), r * sin(u / r), v)
    a0, a1 = radians(a0) * r, radians(a1) * r
    o = [(a0, z0), (a1 - k, z0), (a1, z0 + k), (a1, z1), (a0, z1)] if k else [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]
    n = Vector((cos((a0 + a1) / 2 / r), sin((a0 + a1) / 2 / r), 0))
    skin(K, S, o, mat, t=t, b=b, d=.03, grid=(grid, 0), up=n)


# twin-stage cooling tower
with K.at(T(-2.62, -2.66, 0), rz(200)):
    K.revolve([(.5, Z0, "dark"), (.5, Z0 + .1, "dark"), (.44, Z0 + .13, "hull"), (.44, 1.2, "hull"), (.47, 1.24, "dark"), (.47, 1.3, "dark"), (.5, 1.34, "hull"), (.5, 1.92, "hull"), (.45, 2.02, "hull"),
               (.4, 2.05, "dark"), (.35, 2.06, "dark"), (.35, 2.76, "dark"), (.42, 2.77, "hull"), (.46, 2.82, "hull"), (.46, 3.5, "hull"), (.36, 3.76, "hull"), (.31, 3.78, "hull"), (.29, 3.74, "dark"),
               (.27, 3.4, "dark"), (.02, 3.4, "dark")], "hull", 32)
    for i in range(16):
        with K.at(rz(22.5 * i)):
            K.box((.365, 0, 2.41), (.05, .06, .66), "steel", 0)
    for i in range(6):
        with K.at(rz(60 * i)):
            K.box((.17, 0, 3.46), (.26, .035, .14), "steel", 0)
    K.cyl((0, 0, 3.38), (0, 0, 3.72), .07, "hull", .05, 10)
    for i in range(4):
        wrap(.46, 90 * i + 3, 90 * i + 87, 2.86, 3.46, "hull", k=.14 if i % 2 else 0)
        wrap(.5, 90 * i + 20, 90 * i + 104, 1.38, 1.9, "hull", k=.12 if i % 2 else 0)
        wrap(.44, 90 * i + 4, 90 * i + 86, -.04, .5, "hull2")
        wrap(.44, 90 * i + 4, 90 * i + 86, .55, 1.16, "hull")
    for z in (1.27, 2.05, 2.77):
        K.ring((0, 0, z), .445 if z < 2 else .4, .022, "steel", n=28, ns=6)
    for a in (28, 118):
        with K.at(rz(a), T(.5, 0, 3.2)):
            K.box((0, 0, 0), (.04, .2, .12), "dark", .01)

# slim filter tower
with K.at(T(-3.17, -1.73, 0), rz(190)):
    K.revolve([(.33, Z0, "dark"), (.33, Z0 + .08, "dark"), (.29, Z0 + .1, "hull"), (.29, .42, "hull"), (.25, .5, "hull"), (.19, .52, "dark"), (.19, 1.66, "dark"), (.25, 1.68, "hull"), (.29, 1.74, "hull"),
               (.29, 2.56, "hull"), (.22, 2.68, "hull"), (.1, 2.7, "hull"), (.09, 2.72, "steel"), (.01, 2.72, "steel")], "hull", 24)
    for i in range(8):
        with K.at(rz(45 * i)):
            K.box((.2, 0, 1.09), (.05, .06, 1.12), "steel", 0)
    for z in (.8, 1.1, 1.4):
        K.ring((0, 0, z), .215, .025, "dark", n=20, ns=6)
    for i in range(3):
        wrap(.29, 120 * i + 4, 120 * i + 116, 1.8, 2.52, "hull", t=.028, k=.1 if i == 0 else 0)
        wrap(.29, 120 * i + 4, 120 * i + 116, -.06, .4, "hull2" if i else "hull", t=.028)

# mushroom tower with the comms blade
with K.at(T(-2.35, 2.74, 0)):
    K.revolve([(.44, Z0, "dark"), (.44, Z0 + .09, "dark"), (.4, Z0 + .12, "hull"), (.4, .62, "hull"), (.36, .7, "hull"), (.31, .72, "dark"), (.31, .82, "dark"), (.33, .84, "hull"), (.33, 1.8, "hull"),
               (.3, 1.86, "dark"), (.3, 1.95, "dark"), (.4, 2.03, "hull"), (.49, 2.13, "hull"), (.49, 2.21, "hull"), (.44, 2.27, "hull"), (.3, 2.33, "hull"), (.26, 2.31, "dark"), (.24, 2.31, "dark"),
               (.22, 2.35, "hull"), (.01, 2.38, "hull")], "hull", 32)
    for i in range(4):
        wrap(.33, 90 * i + 4, 90 * i + 86, .9, 1.4, "hull", t=.03)
        wrap(.33, 90 * i + 4, 90 * i + 86, 1.45, 1.77, "hull2" if i % 2 else "hull", t=.03)
        wrap(.4, 90 * i + 34, 90 * i + 116, -.04, .58, "hull", t=.03, k=.1)
        with K.at(rz(90 * i + 45), T(.465, 0, 2.25), ry(35)):
            K.box((0, 0, 0), (.05, .24, .03), "dark", 0)
    K.box((-.2, .38, 1.45), (.26, .22, .5), "dark", .03)
    K.box((-.2, .46, 1.45), (.18, .16, .72), "steel", .025)
    with K.at(T(-.2, .5, 1.3), rz(20), rx(-3)):
        blade(K, .16, .05, 2.08, "white", -.04, 3)

# east tower: low tank
with K.at(T(4.03, 0, 0)):
    K.revolve([(.5, Z0, "dark"), (.5, Z0 + .09, "dark"), (.46, Z0 + .12, "hull"), (.46, .3, "hull"), (.42, .36, "dark"), (.37, .37, "dark"), (.37, .5, "dark"), (.42, .52, "hull"), (.45, .57, "hull"),
               (.45, 1.0, "hull"), (.41, 1.05, "hull"), (.43, 1.07, "hull"), (.43, 1.13, "hull"), (.35, 1.2, "hull"), (.32, 1.17, "dark"), (.3, 1.17, "dark"), (.28, 1.21, "hull2"), (.01, 1.23, "hull2")], "hull", 32)
    for i in range(12):
        with K.at(rz(30 * i)):
            K.box((.385, 0, .435), (.04, .08, .12), "steel", 0)
    for i in range(4):
        wrap(.45, 90 * i + 4, 90 * i + 86, .6, .97, "hull", t=.03, k=.1)
        wrap(.46, 90 * i + 49, 90 * i + 131, -.05, .26, "hull2", t=.03)
    K.box((0, 0, 1.23), (.4, .05, .02), "dark", 0)
    K.tube([(-.3, .0, .8), (-.6, 0, .75), (-.9, 0, .5), (-1.1, 0, .4)], .08, "rubber", 10, 10)

# intake hopper
with K.at(T(-3.06, 1.74, 0)):
    with K.at(SIDE):                                              # (y, z) along x
        o = [(-.78, Z0), (.86, Z0), (.84, .42), (.72, .56), (-.42, 1.56), (-.62, 1.6), (-.7, 1.5)]
        K.prism(o, -.38, .38, "hull", .05, 2)
        K.prism([(-.8, Z0 - .0), (.9, Z0 - .0), (.9, Z0 + .1), (-.8, Z0 + .1)], -.42, .42, "dark", .02)
        for s in (1, -1):
            S = lambda u, v: (u, v, s * .38)
            f = [(-.68, -.02), (.78, -.02), (.76, .38), (.62, .5), (-.42, 1.4), (-.62, 1.4)]
            skin(K, S, clip(f, (0, .42), (0, 1), G), "hull", t=.035, b=.016, d=.03, grid=0, up=(0, 0, s))
            skin(K, S, clip(clip(f, (0, .42), (0, -1), G), (.1, 0), (-1, 0), G), "hull2", t=.035, b=.016, d=.03, grid=0, up=(0, 0, s))
            skin(K, S, clip(clip(f, (0, .42), (0, -1), G), (.1, 0), (1, 0), G), "hull", t=.035, b=.016, d=.03, grid=0, up=(0, 0, s))
    a, b = Vector((0, .72, .56)), Vector((0, -.42, 1.56))
    t = (b - a).normalized()
    with K.at(Matrix.Translation(a.lerp(b, .5)), Matrix((Vector((1, 0, 0)), -t, Vector((1, 0, 0)).cross(-t))).transposed().to_4x4()):
        s = 1 if Vector((1, 0, 0)).cross(-t).z > 0 else -1
        with K.at(scale(1, 1, s)):
            vent(K, .64, 1.34, 5, "hull", "dark", "dark", rim=.09, depth=.14)
count(K, "towers")
K.finish()
