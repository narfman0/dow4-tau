"""T'au shield generator, one function for bld_shield and bld_shield_large (the same model at two heights in the game)."""
from common_tau import *

CX = .18                                                         # middle of the building in x
Z0 = -.21
G = .036
U = 2.4                                                          # metres of u for one radian
PROF = [(1.6, 2.26), (2.05, 2.1), (2.45, 1.86), (2.78, 1.52), (2.95, 1.12), (3.02, .7), (3.05, .15)]
CUM = [0.0]
for p_, q_ in zip(PROF, PROF[1:]):
    CUM.append(CUM[-1] + math.dist(p_, q_))
deg = lambda a: radians(a) * U
LIP = 1.4


def dome(u, v, off=0.0):
    """u = angle (from +x) times U, v = way down the shell from the dish."""
    i = max(k for k in range(len(CUM) - 1) if v >= CUM[k] or k == 0)
    p = spline(PROF, (i + (v - CUM[i]) / (CUM[i + 1] - CUM[i])) / (len(PROF) - 1))
    a = u / U
    return ((p[0] + off) * cos(a), (p[0] + off) * .955 * sin(a), p[1] + off * .4)


def low(f):
    """Lower edge of the shell: legs at both ends, lip between."""
    return 2.62 + (LIP + .04 - 2.62) * min(max((abs(f) - 11) / 23, 0), 1) ** .62


def wrap(K, r, a0, a1, z0, z1, mat, t=.035, b=.015, k=0.0, grid=.24):
    """Plate bent round an upright cylinder; angles in degrees. k = slanted lower corner."""
    S = lambda u, v: (r * cos(u / r), r * sin(u / r), v)
    a0, a1 = radians(a0) * r, radians(a1) * r
    o = [(a0, z0), (a1 - k, z0), (a1, z0 + k), (a1, z1), (a0, z1)] if k else [(a0, z0), (a1, z0), (a1, z1), (a0, z1)]
    skin(K, S, o, mat, t=t, b=b, d=.03, grid=(grid, 0), up=(cos((a0 + a1) / 2 / r), sin((a0 + a1) / 2 / r), 0))


def shell(K):
    K.revolve([(2.3, 1.36, "dark"), (2.66, 1.44, "dark"), (2.72, 1.5, "dark"), (2.42, 1.81, "dark"), (2.02, 2.05, "dark"), (1.62, 2.17, "dark"), (1.5, 2.1, "dark")], "dark", 48, sy=.955)
    for side in (0, 180):
        fs = [-34] + [s * (11 + 23 * (i / 8) ** 1.6) for s, r in ((-1, range(7, -1, -1)), (1, range(8))) for i in r] + [34]
        o = [(deg(side + f), low(f)) for f in fs] + [(deg(side + 33.2), .03), (deg(side - 33.2), .03)]
        c = deg(side)
        skin(K, lambda u, v: dome(u, v, -.09), [(c + (p[0] - c) * .95, p[1] * .985 + .01) for p in o], "dark", t=.03, b=.01, d=.12, grid=.5)
        skin(K, dome, clip(o, (0, .955), (0, -1), G), "hull", t=.05, b=.02, d=.05, grid=.34)
        skin(K, dome, clip(o, (0, .955), (0, 1), G), "hull", t=.06, b=.025, d=.14, grid=.34)
        for s in (-1, 1):
            e = [dome(deg(side + s * (11.5 + 22 * (i / 9) ** 1.6)), low(11.5 + 22 * (i / 9) ** 1.6) - .05, .06) for i in range(10)]
            K.tube(e, .055, "hull", 7, 12)
            for i in (2, 5):
                skin(K, dome, rect(.16, .13, deg(side + s * (14 + i * 2.6)), 1.2 + .1 * (5 - i)), "hull2", t=.08, b=.012, d=.02, grid=0)
        # maroon spade from the dish down to the cooler
        sp = [(-.55, .05), (-.78, .3), (-.74, .52), (-.5, .72), (-.33, 1.0), (-.28, 1.45), (.28, 1.45), (.33, 1.0), (.5, .72), (.74, .52), (.78, .3), (.55, .05)]
        skin(K, dome, [(c + p[0] * 1.05, p[1] + (.03 if p[1] > .06 else 0)) for p in sp], "hull2", t=.07, b=0, d=.03, grid=.34)
        skin(K, dome, [(c + p[0], p[1]) for p in sp], "maroon", t=.095, b=.018, d=.02, grid=.34)
    for mid in (90, 270):
        for a, b in ((-56, -18), (-18, 18), (18, 56)):
            o = [(deg(mid + a) + G * .7, .03), (deg(mid + b) - G * .7, .03), (deg(mid + b) - G / 2, .93), (deg(mid + a) + G / 2, .93)]
            if a != -18 and mid == 90:                           # stepped seam beside the rear generator
                k = 1 if a < 0 else -1
                o = o[:2] + [(o[1][0], .4), (o[1][0] - .0, .93)] + o[3:]
            skin(K, dome, o, "hull", t=.05, b=.02, d=.05, grid=.34)
        for a, b in ((-56, -38), (-38, 0), (0, 38), (38, 56)):
            o = [(deg(mid + a) + G / 2, .98), (deg(mid + b) - G / 2, .98), (deg(mid + b) - G / 2, 1.44), (deg(mid + a) + G / 2, 1.44)]
            skin(K, dome, o, "hull", t=.06, b=.025, d=.16, grid=(.34, .23))
            if abs(a + b) > 60:
                skin(K, dome, [(p[0] + (.1 if i in (0, 3) else -.1), p[1] + (.06 if i < 2 else -.06)) for i, p in enumerate(o)], "maroon", t=.08, b=.015, d=.0, grid=(.3, 0))
        for f in (-27, 27):
            skin(K, dome, rect(.24, .2, deg(mid + f), .42), "hull2", t=.075, b=.012, d=.02, grid=0)
            skin(K, dome, rect(.13, .1, deg(mid + f), .42), "hull", t=.09, b=.012, d=.02, grid=0)
            k = 1 if f > 0 else -1
            skin(K, dome, [(deg(mid + f + k * 9), .14), (deg(mid + f + k * 25), .14), (deg(mid + f + k * 25), .3), (deg(mid + f + k * 16), .78), (deg(mid + f + k * 9), .78)], "hull", t=.075, b=.016, d=.0, grid=.34)
        for f in (-40, 40):
            skin(K, dome, rect(.45, .045, deg(mid + f), .84), "dark", t=.06, b=0, d=.02, grid=(.2, 0))


def dish(K):
    """Dark fan in the roof: ribs, two rows of lamps, a ridge with a red light."""
    K.revolve([(1.66, 2.14, "hull"), (1.66, 2.29, "hull"), (1.62, 2.325, "hull"), (1.57, 2.325, "hull"), (1.55, 2.29, "hull"), (1.54, 2.2, "dark"), (1.3, 2.23, "dark"), (.6, 2.38, "dark"), (.01, 2.46, "dark")], "dark", 56, sy=.98)
    N = 40
    top = lambda r: 2.46 - .2 * (r / 1.5) ** 1.15
    for i in range(N):
        a = 360 * (i + .5) / N
        lit = 24 < a < 66 or 114 < a < 156
        if min(abs(a - 90), abs(a - 270)) < 6 or min(abs(a), abs(a - 180), abs(a - 360)) < 13:
            continue
        r0, r1 = .36 + .06 * (i % 2), (1.0 if lit else 1.5)
        w0, w1 = .055 * r0 / .5, .165 * r1 / 1.5
        with K.at(rz(a)):
            K.loft([[(r, y, z) for y, z in ((-w, top(r) - .06), (w, top(r) - .06), (w, top(r) + .015), (w * .3, top(r) + .045), (-w, top(r) + .03))] for r, w in ((r0, w0 * .8), (r1, w1 * .55))], "rubber" if i % 2 else "dark")
            if lit:
                K.box((1.29, 0, top(1.29) - .0), (.44, .19, .07), "blue", 0, rot=ry(8))
                with K.at(T(1.24, 0, top(1.24) + .02), ry(8)):
                    K.box((0, 0, .015), (.2, .125, .03), "cyan", 0)
    K.revolve([(.34, 2.36), (.34, 2.46), (.3, 2.485), (.002, 2.5)], "rubber", 24)
    for y0, y1 in ((-1.48, -.3), (.3, 1.48)):
        K.prism([(-.12, y0), (.12, y0), (.12, y1), (-.12, y1)], 2.2, 2.42, "dark", .02)
        with K.at(T(0, (y0 + y1) / 2, 0)):
            K.prism(rect(.1, 1.1), 2.4, 2.45, "steel", .012)
    with K.at(T(0, 1.32, 2.44)):
        K.revolve([(.09, -.02, "dark"), (.09, .03, "dark"), (.065, .045, "dark"), (.055, .025, "red"), (.002, .04, "red")], "dark", 14)
    for s in (0, 180):
        with K.at(rz(s), T(1.4, 0, 2.28), ry(8)):
            K.box((0, 0, 0), (.2, .62, .1), "steel", .02)
            for y in (-.13, .13):
                K.box((0, y, .05), (.09, .12, .03), "dark", 0)


def wall(K):
    RW = lambda z: 2.78 - .2 * (z - Z0)
    K.revolve([(2.86, Z0, "dark"), (2.86, Z0 + .13, "dark"), (2.8, Z0 + .17, "dark"), (RW(0) - .05, Z0 + .2, "dark"), (RW(1.45) - .05, 1.45, "dark")], "dark", 48, sy=.955)
    S = lambda u, v: (RW(v) * cos(u / U), RW(v) * .955 * sin(u / U), v)
    for mid in (90, 270):
        up = (0, sin(radians(mid)), 0)
        for a, b in ((-78, -62), (-62, -40), (-40, -16), (16, 40), (40, 62), (62, 78)):
            m2 = max(abs(a), abs(b)) > 63
            for z0, z1, m in ((.02, .28, "hull2"), (.32, 1.4, "hull")):
                skin(K, S, [(deg(mid + a) + .02, z0), (deg(mid + b) - .02, z0), (deg(mid + b) - .02, z1), (deg(mid + a) + .02, z1)], "hull3" if m2 else m, t=.035, b=.015, d=.05, grid=(.36, 0), up=up)
            if not m2:
                c = deg(mid + (a + b) / 2)
                skin(K, S, rect(.42, .3, c, .95), "hull2", t=.05, b=.012, d=.03, grid=(.25, 0), up=up)
                skin(K, S, rect(.3, .05, c, .62), "dark", t=.05, b=0, d=.03, grid=(.2, 0), up=up)
        # two bent pipes on the +x side
        for i in range(2):
            p = lambda f, z, o=.0: (lambda q: (q[0] * (1 + o / 2.6), q[1] * (1 + o / 2.6), z))(S(deg(mid + (1 if mid > 180 else -1) * f), z))
            z = .82 - i * .13
            K.tube([p(27, z), p(29, z, .1), p(35, z - .01, .12), p(38 - i * 1.6, z - .1, .12), p(39 - i * 1.6, .1, .13)], .05, "rubber", 8, 10)
            K.tube([p(26.4, z, -.02), p(26.8, z, .1), p(29, z, .11)], .066, "hull2", 8, 3)


def cooler(K, base):
    """Two-stage cooling tower; the western one stands on the nose of the shell."""
    lo = [(.5, Z0, "dark"), (.5, Z0 + .1, "dark"), (.42, Z0 + .13, "hull"), (.42, 1.2, "hull"), (.45, 1.24, "dark")] if base else [(.3, .9, "dark"), (.34, 1.3, "dark")]
    K.revolve(lo + [(.45, 1.36, "hull"), (.52, 1.5, "hull"), (.52, 2.02, "hull"), (.42, 2.17, "hull"), (.4, 2.2, "dark"), (.35, 2.21, "dark"), (.35, 2.86, "dark"), (.42, 2.87, "hull"), (.46, 2.92, "hull"),
                    (.46, 3.66, "hull"), (.36, 3.88, "hull"), (.31, 3.9, "hull"), (.29, 3.86, "dark"), (.27, 3.6, "dark"), (.02, 3.6, "dark")], "hull", 28)
    for M in radial(14):
        with K.at(M):
            K.box((.362, 0, 2.53), (.05, .07, .64), "steel" if K.rng.random() < .6 else "dark", 0)
    for M in radial(6):
        with K.at(M):
            K.box((.17, 0, 3.64), (.26, .035, .12), "steel", 0)
    for i in range(4):
        wrap(K, .46, 90 * i + 3, 90 * i + 87, 2.97, 3.56, "hull", k=.14 if i % 2 else 0)
        wrap(K, .52, 90 * i + 20, 90 * i + 104, 1.53, 1.99, "hull", k=.12 if i % 2 else 0)
        if base:
            wrap(K, .42, 90 * i + 4, 90 * i + 86, -.04, 1.16, "hull2" if i % 2 else "hull")
    for z in (2.2, 2.87):
        K.ring((0, 0, z), .4, .022, "steel", n=24, ns=5)


def slim(K):
    K.revolve([(.33, Z0, "dark"), (.33, Z0 + .08, "dark"), (.29, Z0 + .1, "hull"), (.29, .52, "hull"), (.25, .59, "hull"), (.2, .6, "dark"), (.2, 1.76, "dark"), (.23, 1.78, "hull"), (.28, 1.88, "hull"),
               (.28, 2.7, "hull"), (.22, 2.8, "hull"), (.18, 2.82, "hull"), (.01, 2.84, "hull")], "hull", 20)
    for M in radial(8):
        with K.at(M):
            K.box((.21, 0, 1.18), (.045, .06, 1.12), "steel", 0)
    K.ring((0, 0, 1.2), .222, .03, "dark", n=14, ns=4)
    for i in range(3):
        wrap(K, .28, 120 * i + 4, 120 * i + 116, 1.92, 2.62, "hull", t=.028, k=.1 if i == 0 else 0, grid=.17)
        wrap(K, .29, 120 * i + 4, 120 * i + 116, -.06, .5, "hull2" if i else "hull", t=.028, grid=.17)


def mushroom(K):
    K.revolve([(.44, Z0, "dark"), (.44, Z0 + .09, "dark"), (.4, Z0 + .12, "hull"), (.4, .66, "hull"), (.36, .74, "hull"), (.31, .76, "dark"), (.31, .86, "dark"), (.33, .88, "hull"), (.33, 1.86, "hull"),
               (.3, 1.92, "dark"), (.3, 2.0, "dark"), (.4, 2.09, "hull"), (.49, 2.2, "hull"), (.49, 2.29, "hull"), (.44, 2.36, "hull"), (.3, 2.43, "hull"), (.01, 2.48, "hull")], "hull", 28)
    for i in range(4):
        wrap(K, .33, 90 * i + 4, 90 * i + 86, .94, 1.44, "hull", t=.03)
        wrap(K, .33, 90 * i + 4, 90 * i + 86, 1.49, 1.83, "hull2" if i % 2 else "hull", t=.03)
        wrap(K, .4, 90 * i + 34, 90 * i + 116, -.04, .62, "hull", t=.03, k=.1)
        with K.at(rz(90 * i + 45), T(.465, 0, 2.34), ry(35)):
            K.box((0, 0, 0), (.05, .24, .03), "dark", 0)
    K.box((-.02, .38, 1.5), (.26, .22, .5), "dark", .03)
    K.box((-.02, .47, 1.5), (.18, .16, .74), "steel", .025)
    with K.at(T(-.02, .5, 1.34), rz(20), rx(-3)):
        blade(K, .11, .05, 2.08, "white", -.04, 2)


def tank(K):
    K.revolve([(.44, Z0, "dark"), (.44, Z0 + .09, "dark"), (.4, Z0 + .12, "hull"), (.4, .34, "hull"), (.36, .4, "dark"), (.32, .41, "dark"), (.32, .52, "dark"), (.37, .54, "hull"), (.4, .6, "hull"),
               (.4, 1.08, "hull"), (.36, 1.14, "hull"), (.3, 1.26, "hull"), (.27, 1.28, "dark"), (.25, 1.28, "dark"), (.23, 1.31, "hull2"), (.01, 1.33, "hull2")], "hull", 24)
    for M in radial(10):
        with K.at(M):
            K.box((.335, 0, .465), (.04, .08, .12), "steel", 0)
    for i in range(4):
        wrap(K, .4, 90 * i + 4, 90 * i + 86, .63, 1.05, "hull", t=.03, k=.1)
        wrap(K, .4, 90 * i + 49, 90 * i + 131, -.05, .3, "hull2", t=.03)
    K.tube([(-.25, 0, .85), (-.5, 0, .8), (-.8, 0, .6)], .08, "rubber", 8, 6)


def hopper(K):
    """Intake, open side sloping down along +y."""
    with K.at(SIDE):
        K.prism([(-.85, Z0), (.78, Z0), (.76, .5), (.64, .64), (-.42, 1.62), (-.62, 1.66), (-.72, 1.56)], -.36, .36, "hull", .05, 2)
        K.prism([(-.86, Z0), (.82, Z0), (.82, Z0 + .1), (-.86, Z0 + .1)], -.4, .4, "dark", .02)
        for s in (1, -1):
            S = lambda u, v: (u, v, s * .36)
            f = [(-.72, -.02), (.7, -.02), (.68, .46), (.56, .58), (-.42, 1.46), (-.62, 1.46)]
            lw = clip(f, (0, .5), (0, -1), G)
            for o, m in ((clip(f, (0, .5), (0, 1), G), "hull"), (clip(lw, (.05, 0), (-1, 0), G), "hull2"), (clip(lw, (.05, 0), (1, 0), G), "hull")):
                skin(K, S, o, m, t=.035, b=.016, d=.03, grid=0, up=(0, 0, s))
            for i in range(3):
                K.box((-.5 + i * .1, .2, s * .4), (.045, .2, .03), "dark", 0)
    a, b = Vector((0, .64, .64)), Vector((0, -.42, 1.62))
    with K.at(frame(a.lerp(b, .5), b - a, (0, 1, 1))):
        L = (b - a).length
        K.box((0, 0, .0), (.5, L - .16, .06), "dark", 0)
        for s in (-1, 1):
            K.box((s * .3, 0, .04), (.1, L + .02, .12), "hull", .025)
            K.box((0, s * (L / 2 - .05), .04), (.52, .12, .12), "hull", .025)
        for i in range(4):
            K.box((0, (i - 1.5) * L * .2, .045), (.48, L * .13, .05), "rubber", 0, rot=rx(24))


def nose(K):
    P = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # outline in (-x, z), pulled along y
    with K.at(P):
        K.prism([(2.8, Z0), (3.4, Z0), (3.4, .38), (3.1, 1.2), (2.8, 1.25)], -.52, .52, "dark", .03)
        K.prism([(2.9, Z0), (3.7, Z0), (3.66, .1), (3.55, .5), (2.9, .5)], -.46, .46, "maroon", .05)
        K.prism([(2.7, .54), (3.6, .54), (3.5, .9), (3.36, 1.3), (3.26, 1.42), (2.7, 1.46)], -.38, .38, "hull", .06, 2)
    for i in range(3):
        K.box((-3.53, (i - 1.3) * .12, .78), (.07, .055, .26), "dark", 0, rot=ry(14))
    for s in (-1, 1):
        for i in range(6):
            K.box((-3.08, s * .53, .3 + i * .16), (.42 - i * .04, .07, .08), "maroon", .01)


# ---- the two generators: outline in (distance from the middle, height), drawn along +y -------------------------------------------------
D0 = [(2.56, 1.78), (3.1, 1.68), (3.8, 1.61), (4.6, 1.59), (5.3, 1.65), (5.9, 1.72), (6.87, 1.86)]
D1 = [(2.56, 3.09), (3.1, 3.18), (3.8, 3.25), (4.5, 3.25), (5.3, 3.19), (5.9, 3.12), (6.87, 2.95)]
HW = [(2.56, .2), (3.2, .27), (4.0, .3), (4.8, .3), (5.6, .24), (6.87, .14)]


def generator(K):
    ft = lambda d, z: lin(HW, z) * lin([(0, .5), (.18, .82), (.5, 1), (.82, .82), (1, .5)], (d - lin(D0, z)) / (lin(D1, z) - lin(D0, z)))
    L = []
    for z in (2.56, 2.62, 3.0, 3.5, 4.0, 4.6, 5.2, 5.8, 6.4, 6.81, 6.87):
        e = .05 if z in (2.56, 6.87) else 0
        d0, d1 = lin(D0, z) + .03 + e, lin(D1, z) - .03 - e
        P = [(d0 + (d1 - d0) * k) for k in (0, .18, .5, .82, 1)]
        r = [(max(ft(d, z) - .035 - e, .03), d, z) for d in P]
        L.append(r + [(-x, y, z) for x, y, z in r[::-1]])
    K.loft(L, "dark")
    out = lambda e: [(lin(D0, z) + e, z) for z in (2.6, 3.0, 3.5, 4.1, 4.7, 5.3, 5.9, 6.84)] + [(lin(D1, z) - e, z) for z in (6.84, 5.9, 5.3, 4.7, 4.1, 3.5, 3.0, 2.6)]
    o = out(.0)
    g = .075
    A, B, C, D = Vector((2.06, 6.9)), Vector((2.4, 5.68)), Vector((2.98, 4.84)), Vector((2.92, 2.5))

    def side_of(poly, p, q, left):
        t = (q - p); n = Vector((-t.y, t.x)) * (1 if left else -1)
        return clip(poly, p, n, g)
    for s in (Matrix(), MIRROR_X):
        with K.at(s):
            S = lambda u, v: (ft(u, v), u, v)
            up = (1, 0, 0)
            # inner head plate, inner body plate, outer plate in three convex parts that meet without a gap
            head = side_of(clip(o, (0, 5.65), (0, 1), g), A, B, False)
            body = clip(o, (0, 5.65), (0, -1), g)
            body = side_of(side_of(body, B, C, False), C, D, False)
            skin(K, S, head, "hull", t=.03, b=.02, d=.05, grid=(.3, .5), up=up)
            skin(K, S, body, "hull", t=.035, b=.025, d=.05, grid=(.3, .5), up=up)
            n = lambda p, q: (Vector((-(q - p).y, (q - p).x)).normalized() * g / 2)
            inner = [A + n(A, B), B + (n(A, B) + n(B, C)) * .55, C + (n(B, C) + n(C, D)) * .55, D + n(C, D)]
            strip = [(inner[0].x + .02, 6.84)] + [(p.x, p.y) for p in inner[1:3]] + [(inner[3].x, 2.6)] + [(lin(D1, z), z) for z in (2.6, 3.0, 3.5, 4.1, 4.7, 5.3, 5.9, 6.84)]
            skin(K, S, strip, "hull", t=.03, b=.02, d=.05, grid=(0, .5), up=up)
            # raised field with slots on the body
            skin(K, S, [(1.95, 5.3), (2.35, 5.3), (2.72, 4.72), (2.7, 3.1), (2.0, 3.1), (1.86, 4.2)], "hull", t=.05, b=.018, d=.0, grid=(.3, .55), up=up)
            for i in range(3):
                K.box((ft(2.2, 3.4) + .05, 2.12 + i * .13, 3.42), (.03, .06, .3), "dark", 0)
            K.box((ft(2.0, 6.1) + .035, 1.95, 6.2), (.03, .1, .3), "hull2", .01)
    # back edge: dark channel that carries the hoses
    for z in (3.2, 4.2, 5.25):
        K.box((0, lin(D1, z) - .02, z), (.2, .1, .5), "hull2", .025)
    # foot
    K.prism([(-.14, 1.98), (.14, 1.98), (.2, 2.15), (.2, 2.75), (.14, 2.92), (-.14, 2.92), (-.2, 2.75), (-.2, 2.15)], 1.7, 2.6, "rubber", .03)
    for i in range(3):
        K.box((0, 2.45, 2.06 + i * .17), (.44, 1.0, .07), "dark", .015)
    # crown: block with the blue stub, antenna
    K.prism(rounded(rect(.27, .44, 0, 2.66), .05, 1), 6.82, 7.26, "hull", .035)
    for y in (2.6, 2.72):
        K.box((0, y, 7.05), (.285, .03, .4), "dark", 0)
    K.box((0, 2.55, 7.27), (.13, .15, .06), "dark", .01)
    K.box((0, 2.55, 7.42), (.07, .1, .28), "blue", 0)
    K.box((0, 2.55, 7.44), (.085, .05, .16), "cyan", 0)
    K.box((0, 2.12, 6.98), (.12, .2, .28), "hull2", .02)
    K.box((0, 2.09, 7.35), (.06, .1, .8), "dark", .012)
    for z in (7.2, 7.36, 7.5):
        K.box((0, 2.09, z), (.08, .12, .04), "steel", 0)
    K.box((0, 2.09, 7.68), (.075, .12, .14), "hull2", .012)
    # emitters on the inner edge
    for z, dz in ((6.36, .04), (5.21, .0), (4.21, -.04), (3.34, -.07)):
        y = lin(D0, z)
        with K.at(aim((0, y + .06, z), (0, y - .5, z + dz))):
            K.revolve([(.07, -.02, "dark"), (.1, .03, "dark"), (.1, .17, "dark"), (.075, .21, "dark"), (.05, .215, "dark")], "dark", 8)
            K.revolve([(.052, .2, "cyan"), (.047, .3, "cyan"), (.036, .39, "blue"), (.03, .4, "dark"), (.004, .56, "dark")], "cyan", 8)
    # hoses down to the box
    for i, (z, y1, yb) in enumerate(((6.62, 3.97, 4.06), (5.78, 3.72, 3.87), (4.71, 3.5, 3.66), (3.57, 3.4, 3.44))):
        a = lin(D1, z)
        K.tube([(0, a - .03, z), (0, a + .12, z - .01)], .062, "hull2", 8, 1)
        zc = z - .32 - .1 * (3 - i)
        K.tube([(0, a + .08, z), (0, a + .24, z - .05), (0, (a + y1) / 2 + .1, (z + zc) / 2 + .05), (0, y1 - .02 + .04 * (i < 2), zc - .3), (0, y1 + .04, 2.6), (0, yb, 1.5)], .064, "rubber", 8, 15)
        K.ring((0, yb, 1.57), .085, .025, "dark", n=9, ns=4)
    # box, its rails and thick pipes to the wall
    with K.at(SIDE):
        bx = [(3.3, Z0), (4.76, Z0), (4.76, .58), (4.2, 1.54), (3.36, 1.56)]
        K.prism(bx, -.5, .5, "hull", .06, 2)
        for s in (-1, 1):
            S = lambda u, v: (u, v, s * .5)
            f = [(3.46, -.08), (4.64, -.08), (4.64, .54), (4.12, 1.42), (3.48, 1.44)]
            for q, m in ((clip(f, (0, .72), (0, 1), G), "hull"), (clip(clip(f, (0, .72), (0, -1), G), (3.95, 0), (-1, 0), G), "hull2"), (clip(clip(f, (0, .72), (0, -1), G), (3.95, 0), (1, 0), G), "hull")):
                skin(K, S, q, m, t=.03, b=.016, d=.03, grid=0, up=(0, 0, s))
            K.box((3.9, .72, s * .53), (.6, .05, .04), "dark", 0)
    n = Vector((0, .96, .56)).normalized()
    with K.at(frame((0, 4.5, 1.06), (0, -.56, .96), n)):
        K.box((0, 0, .02), (.76, .72, .05), "hull", .02)
        K.box((0, .1, .045), (.4, .1, .03), "dark", 0)
        K.box((0, -.14, .05), (.56, .2, .03), "hull2", .012)
    with K.at(T(0, 4.77, .18), FRONT, ry(180)):
        vent(K, .6, .34, 3, "hull2", "dark", "dark", depth=.05)
    for x in (-.2, .2):
        for z in (1.05, .45):
            K.cyl((x, 2.4, z), (x, 3.36, z), .15, "rubber", n=10, bevel=0)
            K.cyl((x, 3.02, z), (x, 3.3, z), .185, "hull2", n=12, bevel=.02)
    for s in (-1, 1):
        with K.at(T(s * .62, 0, 0), SIDE):
            K.prism([(3.1, Z0), (2.4, Z0), (2.3, 1.45), (2.5, 1.45), (2.6, 1.38)], -.08, .08, "hull", .03)


def shield(K):
    with K.at(T(CX, 0, 0)):
        shell(K)
        count(K, "shell")
        dish(K)
        count(K, "dish")
        wall(K)
        nose(K)
        count(K, "wall, nose")
        for s in (Matrix(), rz(180)):
            with K.at(s):
                generator(K)
        count(K, "generators")
    for x, b, a in ((-2.6, False, 0), (3.2, True, 180)):
        with K.at(T(x, 0, 0), rz(a)):
            cooler(K, b)
    for x, y, a in ((-1.68, 2.26, 30), (2.68, 2.26, 150), (-1.68, -2.66, 80), (2.68, -2.66, 200)):
        with K.at(T(x, y, 0), rz(a)):
            slim(K)
    with K.at(T(-2.0, 2.68, 0)):
        mushroom(K)
    with K.at(T(4.12, -.03, 0)):
        tank(K)
    count(K, "towers")
    for a, b in (((-2.22, 1.2), (-3.58, 1.98)), ((-2.22, -1.4), (-3.58, -2.2)), ((2.7, 1.38), (4.0, 2.0)), ((2.7, -1.44), (4.0, -2.08))):
        a, b = Vector(a), Vector(b)
        d = (b - a).normalized()
        m = b - d * .74
        with K.at(T(m.x, m.y, 0), rz(degrees(atan2(d.y, d.x)) - 90)):
            hopper(K)
    count(K, "hoppers")


def build(model):
    K = Kit("tau", model)
    mats(K, blue=(22, 60, 214), cyan=(90, 172, 250))
    shield(K)
    K.finish(tris=(2000, 35000))
