"""T'au vehicle bay: a hovering transport with four engine drums over a ring of light posts, and the docking tower behind it."""
from post_tau import *

K = Kit("tau", "bld_vehicle")
mats(K, (186, 136, 76), scale=2.2, white=(158, 158, 158), blue=(18, 74, 158), cyan=(66, 142, 205), glow=.7)
G = .045
PX_ = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # outline in (x, z), pulled along y
UP = rx(-90)                                                                  # local +z looks along +y
lin = lambda P, z: next((a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if z <= b[0]), P[-1][1]) if z > P[0][0] else P[0][1]


def frame(o, t, n):
    """Local y along t, z along n, x to the right of them, origin o."""
    t, n = Vector(t).normalized(), Vector(n).normalized()
    return Matrix.Translation(o) @ Matrix((t.cross(n), t, n)).transposed().to_4x4()


# ---- hull of the ship (frame: nose to +x, middle at y = 0) -------------------------------------------------------------------
HY = lambda z: lin([(1.5, 1.6), (2.4, 2.12), (3.35, 2.4), (4.4, 2.4)], z)
ZE = lambda x: lin([(-7.3, 4.6), (-3, 4.72), (0, 4.82), (6, 4.83)], x)
CR = lambda x: lin([(-3.4, .0), (-.3, .25), (6, .25)], x)
roof = lambda x, y: (x, y, ZE(x) + CR(x) * (1 - (y / 2.2) ** 2))


def hull():
    L = []
    for x, zb in ((-7.18, 1.75), (-5.6, 1.55), (-3, 1.52), (0, 1.5), (3, 1.52), (5.6, 1.6)):
        zs = [zb + (4.4 - zb) * k for k in (0, .33, .66, 1)]
        r = [(x, HY(z) - .07, z) for z in zs] + [(x, 2.08, ZE(x) - .07), (x, .9, roof(x, .9)[2] - .07)]
        if x < -7:                                                # the tail face leans: its top reaches further back
            r = [(-7.1 + max(4.6 - z, 0) * .4, y, z) for _, y, z in r]
        L.append(r + [(p, -y, z) for p, y, z in r[::-1]])
    K.loft(L, "dark")
    for s in (-1, 1):
        S = lambda u, v: (u, s * HY(v), v)
        X = [-7.12, -4.3, -1.35, .62]
        for a, b in list(zip(X, X[1:])) + [(2.0, 5.45)]:
            for z0, z1, m in ((1.6, 2.38, "hull2"), (2.44, 3.3, "hull"), (3.36, 4.4, "hull")):
                o = [(a + G / 2, z0), (b - G / 2, z0), (b - G / 2, z1), (a + G / 2, z1)]
                if a == X[0] and z0 < 3:                          # the tail is cut upwards
                    o[0] = (a + (1.22 if z0 < 2 else .9), z0)
                    o[3] = (a + (.92 if z0 < 2 else .55), z1)
                elif a == X[0]:
                    o[0] = (a + .52, z0)
                skin(K, S, o, m, t=.03, b=.02, d=.08, grid=0, up=(0, s, 0))
        # shoulder between side and roof
        SH = lambda u, v: (u, s * (2.4 - .31 * v), 4.44 + (ZE(u) - 4.44) * v)
        for a, b in ((-7.12, -2.75), (-2.68, .6), (.66, 3.0), (3.05, 5.48)):
            skin(K, SH, [(a, .03), (b, .03), (b, 1), (a, 1)], "hull", t=.05, b=.025, d=.08, grid=(2.2, 0), up=(0, s, .6))
        # dark concertina between the pylons, long rails above and below
        for i in range(8):
            K.box((.78 + i * .16, s * 2.36, 3.4), (.09, .12, 1.7), "steel" if i % 2 else "dark", 0)
        K.box((2.7, s * 2.5, 4.43), (5.8, .26, .14), "hull", .04)
        K.box((2.8, s * 2.42, 2.36), (6.2, .34, .16), "hull", .04)
        # gear-shaped badge
        with K.at(T(-.4, s * 2.43, 3.3), rz(90 + s * 90), FRONT):
            K.revolve([(.78, -.1), (.78, .05), (.72, .1), (.56, .1), (.54, .06)], "dark", 32)
            for M in radial(8, 22.5):
                with K.at(M):
                    K.box((.78, 0, .02), (.18, .3, .16), "dark", .02)
            lathe(K, [(.555, .04), (.55, .13), (.52, .15), (.46, .15)], "maroon", 28)
            K.revolve([(.47, .08), (.465, .11), (.002, .115)], "dark", 28)
            with K.at(T(0, 0, .115)):
                sept(K, .42, "white", .025)
    # ---- roof
    c = (1.84, .04)
    for s in (Matrix(), MIRROR_Y):
        with K.at(s):
            o = arc(*c, 1.8, 3, 121, 12) + arc(*c, 2.25, 125, 176, 7) + [(-.88, .035), (-.88, .3), (-1.08, .3), (-1.08, .95), (-.88, 1.2), (-.88, 2.06), (5.47, 2.06), (5.47, .035)]
            for p, q, m in ((clip(o, (3.75, 0), (-1, 0), G), 0, "hull"), (clip(o, (3.75, 0), (1, 0), G), 1, "hull")):
                skin(K, roof, p, m, t=.05, b=.025, d=.08, grid=.8)
            # stepped plates over the mid deck
            B = [-2.42, -1.92, -1.42, -.92]
            for a, b in zip(B, B[1:]):
                j = .2
                o = [(a + G / 2, 2.06), (a + G / 2, 1.2), (a + G / 2 - j, .95), (a + G / 2 - j, .3), (a + G / 2, .3), (a + G / 2, .03),
                     (b - G / 2, .03), (b - G / 2, .3), (b - G / 2 - j, .3), (b - G / 2 - j, .95), (b - G / 2, 1.2), (b - G / 2, 2.06)]
                skin(K, roof, o, "hull", t=.05, b=.02, d=.08, grid=0)
            # rear deck: frame strips, louvres on the dark bed
            skin(K, roof, [(-7.12, 1.93), (-2.95, 1.93), (-2.8, 2.06), (-7.12, 2.06)], "hull", t=.05, b=.02, d=.08, grid=0)
            for y in (1.0, 1.58):
                with K.at(T(-6.05, y, ZE(-6) - .05), rz(90)):
                    vent(K, .5, 1.75, 9, "dark", "steel", "dark", rim=.05, depth=.12)
            with K.at(T(-3.72, 1.6, ZE(-3.7) - .06), rz(4)):
                K.box((0, 0, .03), (.62, .56, .1), "dark", .02)
                for i in range(4):
                    K.box((-.2 + i * .13, 0, .09), (.06, .42, .03), "steel", 0)
    skin(K, roof, [(-2.46, 2.06), (-2.74, 2.06), (-3.05, 1.55), (-3.6, 1.05), (-4.5, .7), (-7.12, .7), (-7.12, -.7), (-4.5, -.7), (-3.6, -1.05), (-3.05, -1.55), (-2.74, -2.06), (-2.46, -2.06), (-2.46, -1.2), (-2.66, -.95), (-2.66, -.3), (-2.46, -.3), (-2.46, .3), (-2.66, .3), (-2.66, .95), (-2.46, 1.2)],
         "hull", t=.05, b=.02, d=.08, grid=(.9, 0))
    K.box((-7.13, 0, 4.5), (.14, 4.5, .24), "hull", .04)
    # collar with the round hatch, fan of slots, black box
    z = roof(1.84, 0)[2]
    with K.at(T(c[0], c[1], z)):
        for i in range(5):
            a = -117 + 46.8 * i
            rim(K, [(1.42, -.2), (1.78, -.2), (1.78, .06), (1.7, .17), (1.5, .17), (1.42, .1)], a + .8, a + 46, "hull", 6)
        K.revolve([(1.41, -.2, "dark"), (1.41, .02, "dark"), (1.35, .02, "dark"), (1.34, .1, "maroon"), (1.31, .13, "maroon"), (1.21, .13, "maroon"), (1.19, .09, "dark"), (1.0, .09, "dark")], "dark", 48)
        dm = lambda x, y: (x, y, .19 - .07 * (x * x + y * y) / 1.2)
        d = arc(0, 0, 1.17, 0, 352.5, 47)
        skin(K, dm, clip(d, (0, 0), (-.18, 1), .04), "hull", t=.04, b=.02, d=.1, grid=.6)
        skin(K, dm, clip(d, (0, 0), (.18, -1), .04), "hull", t=.04, b=.02, d=.1, grid=.6)
        for a in (55, 262):
            with K.at(rz(a)):
                K.box((1.1, 0, .16), (.24, .36, .1), "maroon", .02)
        with K.at(rz(180)):
            for i in range(5):
                with K.at(rz(-24 + i * 12)):
                    K.box((1.02, 0, .2), (.14, .15, .04), "dark", 0)
        f = lambda x, y: (x, y, .0)
        skin(K, f, sector(1.4, 1.78, 123, 237, 0, 10), "hull", t=.02, b=.015, d=.12, grid=0)
        skin(K, f, sector(1.82, 2.23, 125, 235, 0, 12), "hull2", t=.045, b=.02, d=.12, grid=0)
        for i in range(10):
            a = 131 + 98 * i / 9
            if abs(a - 180) > 12:
                with K.at(rz(a)):
                    K.box((2.03, 0, .045), (.32, .12, .03), "dark", 0)
        K.box((-2.1, 0, .12), (.78, .62, .3), "dark", .04)
        for i in range(5):
            K.box((-2.38 + i * .14, 0, .275), (.07, .5, .03), "steel", 0)
    # lamps
    for x, y in ((-.5, 1.5), (-2.72, -.75)):
        with K.at(T(x, y, roof(x, y)[2] + .04)):
            K.revolve([(.27, -.05, "dark"), (.27, .05, "dark"), (.22, .08, "dark"), (.17, .08, "dark")], "dark", 6)
            K.revolve([(.16, .07, "white"), (.15, .13, "white"), (.09, .16, "white"), (.002, .165, "white")], "white", 12)
    # field with two sensors (right), raised field (left)
    R = lambda h: (lambda x, y: (x, y, roof(x, y)[2] + h))
    skin(K, R(.05), [(3.95, -.3), (5.1, -.3), (5.1, -.72), (4.72, -.72), (4.72, -1.15), (5.1, -1.15), (5.1, -1.62), (3.95, -1.62)], "hull", t=.035, b=.015, d=.03, grid=0)
    for y in (-.6, -1.28):
        K.box((4.25, y, roof(4.2, y)[2] + .09), (.32, .3, .06), "dark", .015)
        K.box((4.25, y, roof(4.2, y)[2] + .115), (.18, .05, .03), "cyan", 0)
    for i in range(3):
        a = 3.95 + i * .42
        skin(K, R(.05), [(a, .3), (a + .34, .3), (a + .34, .75), (a + .52, .9), (a + .52, 1.55), (a + .18, 1.55), (a + .18, .9), (a, .75)], "hull", t=.03, b=.012, d=.03, grid=0)
    with K.at(T(4.55, 1.82, roof(4.55, 1.82)[2] + .05)):
        glyphs(K, 1.1, .14, "white", .02)


def nose():
    """Two fore parts of flat planes: the long one to the left, the short one with the sloped face to the right."""
    A = {5.5: [(0, 1.6), (1.6, 1.6), (2.12, 2.4), (2.42, 3.3), (2.42, 4.4), (1.95, 5.1), (.2, 5.1), (0, 4.9)],
         6.6: [(0, 1.62), (1.55, 1.62), (2.08, 2.4), (2.38, 3.3), (2.36, 4.36), (1.88, 5.08), (.2, 5.08), (0, 4.88)],
         7.35: [(.02, 1.95), (1.4, 1.95), (1.9, 2.55), (2.18, 3.3), (2.12, 4.1), (1.7, 4.8), (.25, 4.8), (.04, 4.62)],
         8.0: [(.1, 2.45), (1.25, 2.45), (1.62, 2.8), (1.92, 3.28), (1.85, 3.78), (1.5, 4.3), (.35, 4.3), (.12, 4.12)],
         8.42: [(.35, 2.95), (1.1, 2.95), (1.35, 3.1), (1.6, 3.33), (1.55, 3.55), (1.3, 3.82), (.5, 3.82), (.36, 3.72)]}
    B = {5.5: [(-.09, 1.6), (-1.6, 1.6), (-2.12, 2.4), (-2.42, 3.3), (-2.42, 4.4), (-2.0, 4.86), (-.25, 4.92), (-.09, 4.86)],
         6.5: [(-.09, 1.62), (-1.55, 1.62), (-2.08, 2.4), (-2.38, 3.3), (-2.36, 4.34), (-1.94, 4.78), (-.25, 4.84), (-.09, 4.78)],
         7.05: [(-.09, 1.95), (-1.5, 1.95), (-1.98, 2.5), (-2.22, 3.2), (-2.16, 3.95), (-1.78, 4.3), (-.25, 4.36), (-.09, 4.3)],
         7.55: [(-.09, 2.5), (-1.3, 2.5), (-1.65, 2.76), (-1.9, 3.1), (-1.85, 3.35), (-1.55, 3.56), (-.25, 3.6), (-.09, 3.52)]}

    def at(Q, x, i):
        X = sorted(Q)
        a, b = next(((a, b) for a, b in zip(X, X[1:]) if x <= b), (X[-2], X[-1]))
        k = (x - a) / (b - a)
        return Vector(Q[a][i]).lerp(Vector(Q[b][i]), k)

    def body(Q, x0, x1, i=0.0, mat="hull"):
        """Piece of a fore part between two stations, bevelled at both ends; i = how far it is drawn in."""
        L = []
        X = [x0, x0 + .05] + [x for x in sorted(Q) if x0 + .06 < x < x1 - .06] + [x1 - .05, x1]
        for n, x in enumerate(X):
            j = i + (.05 if n in (0, len(X) - 1) else 0)
            P = [at(Q, x, k) for k in range(8)]
            c = sum(P, Vector((0, 0))) / 8
            L.append([(x, *(p + (c - p).normalized() * j)) for p in P])
        K.loft(L, mat)

    def facet(Q, k, o, mat, t, up, **kw):
        """Raised plate on the plane between edges k and k + 1: outline in (x, share across)."""
        skin(K, lambda u, v: (u, *at(Q, u, k).lerp(at(Q, u, k + 1), v)), o, mat, t=t, b=kw.get("b", .02), d=.03, grid=kw.get("grid", 0), up=up)
    body(A, 5.5, 8.35, .06, "dark")
    body(B, 5.5, 7.45, .06, "dark")
    for Q, C in ((A, (5.52, 7.3, 8.42)), (B, (5.52, 6.62, 7.55))):
        body(Q, C[0], C[1] - .025)
        body(Q, C[1] + .025, C[2])
    # planes of the long part: shoulder, flank with gills, visor in the cap
    facet(A, 4, [(5.7, .15), (7.1, .15), (7.0, .85), (5.7, .85)], "hull", .045, (0, 1, 1))
    facet(A, 3, [(5.7, .12), (6.85, .12), (6.85, .88), (5.7, .88)], "hull2", .04, (0, 1, 0))
    for i in range(5):
        p = at(A, 5.95 + i * .16, 3).lerp(at(A, 5.95 + i * .16, 4), .5)
        K.box((5.95 + i * .16, p.x + .04, p.y), (.075, .05, .62), "dark", 0)
    facet(A, 2, [(5.7, .15), (7.1, .15), (7.1, .85), (5.7, .85)], "hull", .035, (0, 1, -.3))
    facet(A, 3, [(7.5, .3), (8.2, .3), (8.2, .8), (7.5, .8)], "dark", .025, (0, 1, 0))
    facet(A, 3, [(7.58, .45), (8.12, .45), (8.12, .62), (7.58, .62)], "cyan", .035, (0, 1, 0), b=.005)
    facet(A, 4, [(7.5, .15), (8.2, .2), (8.2, .8), (7.5, .85)], "hull", .035, (0, 1, 1))
    # ... raised spine with hatch, white strokes
    facet(A, 5, [(5.62, .1), (7.12, .1), (7.12, .78), (6.98, .9), (5.62, .9)], "hull", .07, (0, 0, 1), b=.03)
    facet(A, 5, [(5.85, .24), (6.55, .24), (6.55, .36), (6.72, .36), (6.72, .66), (6.55, .66), (6.55, .78), (5.85, .78)], "hull", .11, (0, 0, 1))
    with K.at(T(6.2, 1.06, 5.2)):
        K.revolve([(.32, -.02), (.32, .05), (.28, .075), (.22, .075), (.2, .04), (.002, .045)], "hull2", 20, sy=.72)
    facet(A, 5, [(7.45, .12), (8.3, .16), (8.3, .84), (7.45, .88)], "hull", .05, (.5, 0, 1))
    for i in range(3):
        a = .24 + i * .19
        facet(A, 5, [(7.6 + i * .06, a), (8.08 + i * .04, a + .01), (8.08 + i * .04, a + .12), (7.6 + i * .06, a + .12)], "white", .07, (.5, 0, 1), b=.008)
    # short part: roof plate, sloped face with sensor strip, flank
    facet(B, 5, [(5.62, .08), (6.5, .08), (6.5, .92), (5.62, .92)], "hull", .045, (0, 0, 1))
    facet(B, 5, [(6.72, .08), (7.45, .1), (7.45, .92), (6.72, .92)], "hull", .045, (1, 0, 1))
    facet(B, 5, [(6.95, .2), (7.25, .2), (7.25, .8), (6.95, .8)], "dark", .06, (1, 0, 1), b=.01)
    facet(B, 5, [(7.05, .26), (7.14, .26), (7.14, .74), (7.05, .74)], "cyan", .07, (1, 0, 1), b=.004)
    facet(B, 3, [(5.7, .12), (6.5, .12), (6.5, .88), (5.7, .88)], "hull2", .04, (0, -1, 0))
    for i in range(3):
        K.box((6.1, -2.44, 3.55 + i * .22), (.55, .06, .09), "dark", 0)
    facet(B, 4, [(5.7, .15), (6.5, .15), (6.5, .85), (5.7, .85)], "hull", .035, (0, -1, 1))
    facet(B, 2, [(5.7, .15), (6.5, .15), (6.5, .85), (5.7, .85)], "hull", .035, (0, -1, -.3))
    for y in (.72, 1.08):
        with K.at(T(8.38, y, 3.32), ry(90)):
            lens(K, .12, "dark", "cyan", 12, .08)


def tail():
    """Rear face: plate with the great sign, crossed maroon shields, two feet with lamps; the fin; two long twin guns."""
    t = Vector((-.42, 0, 1)).normalized()                         # the face leans outwards at the top
    n = Vector((-t.z, 0, t.x))
    F = frame((-6.84, 0, 3.3), t, n)
    with K.at(F):
        K.prism([(-2.3, 1.22), (-2.33, .1), (-2.05, -.95), (-1.62, -1.7), (1.62, -1.7), (2.05, -.95), (2.33, .1), (2.3, 1.22)], -.32, -.08, "hull2", .04)
        K.prism([(-1.55, -.62), (-1.0, -1.12), (1.0, -1.12), (1.55, -.62), (1.55, .55), (1.15, 1.02), (-1.15, 1.02), (-1.55, .55)], -.35, .09, "hull", .05)
        for s in (-1, 1):
            skin(K, FLAT, [(s * .98, -.95), (s * 1.42, -.55), (s * 1.42, .48), (s * 1.08, .88), (s * .86, .72), (s * 1.02, .3), (s * 1.02, -.42), (s * .86, -.78)], "hull", t=.14, b=.03, d=.0, grid=0)
            with K.at(T(s * 2.0, .45, .02)):
                K.prism([(-.3, -.42), (.12, -.42), (.33, .0), (.2, .45), (-.3, .45)] if s > 0 else [(.3, -.42), (-.12, -.42), (-.33, .0), (-.2, .45), (.3, .45)], -.2, .1, "maroon", .04)
                for a in (45, -45):
                    K.box((0, .0, .1), (.08, .85, .04), "maroon", .01, rot=rz(a))
            with K.at(T(s * 1.35, -1.55, -.12)):
                K.prism([(-.62, -.28), (.42, -.28), (.72, .28), (-.62, .28)] if s > 0 else [(.62, -.28), (-.42, -.28), (-.72, .28), (.62, .28)], -.3, .16, "hull", .05)
                for x in (-.2, .08):
                    with K.at(T(x * s, 0, .16)):
                        lens(K, .11, "dark", "red", 10, .05)
        lathe(K, [(.82, .02), (.82, .16), (.76, .21), (.66, .21)], "maroon", 36)
        K.revolve([(.67, .1), (.665, .16), (.002, .165)], "dark", 36)
        with K.at(T(0, 0, .165)):
            sept(K, .6, "white", .03)
    # fin
    X0 = lambda z: lin([(4.6, -7.05), (6.5, -6.92), (6.78, -6.72)], z)
    X1 = lambda z: lin([(4.6, -2.75), (4.95, -2.95), (5.35, -3.7), (6.5, -5.15), (6.78, -5.6)], z)
    HW = lambda z: lin([(4.6, .5), (5.2, .4), (6.5, .2), (6.78, .12)], z)

    def fy(x, z):
        k = (x - X0(z)) / max(X1(z) - X0(z), .1)
        return HW(z) * lin([(0, .8), (.1, 1), (.6, .82), (.93, .3), (1, .06)], k)
    L = []
    for z in (4.6, 4.95, 5.35, 5.95, 6.5, 6.72, 6.78):
        xs = [X0(z) + (X1(z) - X0(z)) * k for k in (0, .1, .6, .93, 1)]
        i = .05 if z > 6.75 else 0
        r = [(x, max(fy(x, z) - i, .01), z) for x in xs]
        L.append(r + [(x, -y, z) for x, y, _ in r[::-1]])
    K.loft(L, "hull")
    for s in (-1, 1):
        S = lambda u, v: (u, s * fy(u, v), v)
        up = (0, s, .2)
        skin(K, S, [(-6.62, 4.86), (-5.95, 4.86), (-6.05, 6.55), (-6.62, 6.55)], "maroon", t=.05, b=.018, d=.05, grid=(0, .6), up=up)
        skin(K, S, [(-6.5, 5.25), (-6.28, 5.25), (-6.28, 6.0), (-6.5, 6.0)], "dark", t=.065, b=.01, d=.05, grid=0, up=up)
        for z in (5.35, 5.72):
            skin(K, S, [(-5.8, z + .1), (-5.0, z), (-3.95 - (z - 5.35) * .95, z - .1), (-4.12 - (z - 5.35) * .95, z + .1), (-5.0, z + .22), (-5.8, z + .32)], "white", t=.04, b=.012, d=.04, grid=0, up=up)
        skin(K, S, [(-5.75, 4.86), (-4.2, 4.86), (-4.2, 5.0), (-4.8, 5.12), (-5.75, 5.12)], "hull2", t=.045, b=.015, d=.04, grid=0, up=up)
        K.box((-7.0, 0, 5.4 + s * .25), (.1, .3, .3), "dark", .02)
    K.box((-6.2, 0, 6.76), (1.0, .14, .06), "hull2", .02)
    # guns
    for s in (-1, 1):
        a, b = Vector((-4.35, s * 1.3, 4.98)), Vector((-8.3, s * 1.3, 6.1))
        K.prism([(-5.0, s * 1.3 - .24), (-4.0, s * 1.3 - .3), (-4.0, s * 1.3 + .3), (-5.0, s * 1.3 + .24)], 4.6, 4.88, "hull", .04)
        K.box((-4.55, s * 1.3, 4.98), (.5, .62, .24), "dark", .04)
        with K.at(aim(a, b)):
            K.prism(rounded(rect(.34, .4), .07, 1), -.35, .3, "hull", .05)
            K.prism(rounded(rect(.32, .36), .07, 1), .28, 1.9, "maroon", .03)
            for i in range(4):
                for t in (-1, 1):
                    K.box((t * .16, 0, .5 + i * .2), (.03, .2, .1), "dark", 0)
            K.box((0, .19, 1.1), (.14, .06, 1.2), "hull2", .015)
            K.prism(rounded(rect(.38, .46), .08, 1), 1.86, 3.12, "hull", .04)
            for t in (-1, 1):
                K.box((t * .19, 0, 2.5), (.04, .26, .74), "maroon", .01)
            for y in (-.12, .12):
                K.prism(rounded(rect(.19, .19, 0, y), .04, 1), 3.08, 4.02, "hull", .02)
                K.prism(rounded(rect(.235, .225, 0, y), .05, 1), 3.78, 4.1, "hull", .025)
                K.box((0, y, 4.09), (.1, .1, .04), "dark", 0)


def engine(cx, y0, band, rear):
    """Engine drum left of the ship (+y): blue exhaust to the rear, maroon intake to the front, round plate outside."""
    W = 1.28
    with K.at(T(cx, y0, 3.45)):
        with K.at(UP):
            pr = [(1.0, .02), (1.2, .06)]
            for i in range(4):
                y = .12 + i * .28
                pr += [(1.2, y), (1.27, y + .04), (1.27, y + .2), (1.2, y + .24)]
            K.revolve(pr + [(1.2, W)], "maroon", 36)
            # outer plate: rim, two half discs, band with a hub
            K.revolve([(1.2, W - .06), (1.36, W - .04), (1.36, W + .16), (1.29, W + .24), (1.21, W + .24), (1.19, W + .15), (.6, W + .15)], "hull", 48)
            with K.at(T(0, 0, W + .15), rz(-band)):
                d = arc(0, 0, 1.165, 0, 352.5, 47)
                for t in (-1, 1):
                    o = clip(d, (0, t * .14), (0, t), .03)
                    skin(K, lambda x, y: (x, y, .1 - .04 * (x * x + y * y)), o, "hull", t=.03, b=.02, d=.12, grid=.75)
                    skin(K, FLAT, [(t * .2, -.12), (t * 1.12, -.12), (t * 1.12, .12), (t * .2, .12)], "hull2", t=.075, b=.018, d=.02, grid=0)
                    K.box((t * .82, 0, .08), (.26, .06, .03), "dark", 0)
                    skin(K, lambda x, y: (x, y, .13), [(t * .3, t * .3), (t * .72, t * .3), (t * .6, t * .62), (t * .3, t * .7)], "hull", t=.02, b=.01, d=.03, grid=0)
                K.prism(rounded(rect(.36, .36), .08, 1), 0, .15, "hull2", .03)
                K.revolve([(.12, .12, "dark"), (.12, .17, "dark"), (.08, .19, "steel"), (.002, .19, "steel")], "dark", 12)
        # rear block
        with K.at(PX_):
            o = [(-2.0, 1.17), (-.66, 1.3), (-.5, 1.0), (-.95, .1), (-.8, -.95), (-1.12, -1.04), (-1.56, -.74)]
            K.prism(o, .0, W, "hull", .06)
            K.prism([(.52, 1.28), (1.12, 1.24), (1.92, -1.22), (.42, -1.28), (.8, -.95), (.98, .0)], .0, W, "hull", .06)
            # scoop: two cheeks, floor and roof, dark throat
            o = [(1.02, 1.36), (1.6, 1.32), (2.42, -1.22), (1.7, -1.36), (1.5, -.7), (1.72, -.62), (1.2, .5), (1.4, .6)]
            K.prism(o, -.06, .1, "maroon", .03)
            K.prism([(1.02, 1.36), (1.28, 1.35), (1.62, .4), (1.98, -.62), (2.1, -1.0), (2.24, -1.31), (1.7, -1.36), (1.5, -.7), (1.72, -.62), (1.2, .5), (1.4, .6)], W - .1, W + .06, "maroon", .03)
            K.prism([(1.5, 1.33), (1.62, 1.32), (2.44, -1.22), (2.3, -1.3)], W - .1, W + .06, "maroon", .02)
        t = Vector((-.78, 0, 2.46)).normalized()
        n = Vector((t.z, 0, -t.x))
        for z, h in ((1.29, .14), (-1.24, .16)):
            x = 1.62 - (z - 1.29) * .32
            with K.at(frame((x - .28, W / 2, z), (0, 1, 0), (0, 0, 1))):
                if z < 0:
                    K.box((0, 0, 0), (.7, W + .02, h), "maroon", .03)
                else:
                    K.box((-.2, 0, 0), (.24, W + .02, h), "maroon", .03)
                    K.box((.22, 0, -.03), (.13, W + .02, h), "maroon", .02)
        with K.at(frame((1.6, W / 2, 0), t, n)):
            K.box((0, 0, -.1), (W - .1, 2.5, .16), "dark", 0)
            for i in range(6):
                K.box((0, -.98 + i * .39, .03), (W - .24, .15, .12), "rubber", 0, rot=rx(-25))
        # exhaust: frame, blue bed, slats, ribs outside
        t = Vector((-.44, 0, 1.91)).normalized()
        n = Vector((-t.z, 0, t.x))
        with K.at(frame((-1.79, W / 2, .21), t, n)):
            K.box((0, 0, .02), (W - .04, 1.86, .12), "dark", .03)
            for s in (-1, 1):
                K.box((s * .58, 0, .13), (.12, 1.86, .18), "dark", .03)
                K.box((0, s * .87, .13), (1.2, .12, .18), "dark", .03)
                K.box((0, s * .42, .085), (1.02, .74, .03), "blue", 0)
                for i in range(4):
                    K.box((0, s * .42 + (i - 1.5) * .18, .13), (1.02, .06, .05), "cyan" if i == 1 else "blue", 0, rot=rx(25))
            K.box((0, 0, .13), (1.04, .1, .16), "dark", .02)
            for i in range(9):
                K.box((-.67, -.8 + i * .2, .1), (.08, .09, .16), "steel", 0)
        # louvre in a maroon field on top; light tiles outside
        th = degrees(atan2(.13, 1.34))
        with K.at(T(-1.32, W / 2, 1.235), ry(-th)):
            skin(K, FLAT, [(-.5, -.42), (-.1, -.42), (-.1, -.5), (.42, -.5), (.5, -.4), (.5, .4), (.42, .5), (-.1, .5), (-.1, .42), (-.5, .42)], "maroon", t=.04, b=.015, d=.03, grid=0)
            with K.at(T(.02, 0, .04), rz(90)):
                vent(K, .62, .66, 6, "dark", "steel", "dark", rim=.05, depth=.05)
        for i in range(3):
            for j in range(2):
                K.box((-1.52 + i * .17 + j * .03, W + .01, .72 - j * .2), (.12, .05, .14), "white", .02)
        skin(K, lambda u, v: (u, W, v), [(-1.72, .38), (-1.2, .38), (-1.12, -.3), (-1.5, -.42)], "hull2", t=.03, b=.012, d=.02, grid=0, up=(0, 1, 0))
        if rear:
            with K.at(UP):
                K.revolve([(1.0, -.6, "hull"), (1.0, -.12, "hull"), (1.1, -.08, "hull"), (1.1, .04, "hull"), (.9, .05, "dark")], "hull", 28)
                for a in (60, 120, 90):
                    with K.at(rz(-a)):
                        K.box((1.0, 0, -.33), (.08, .3, .3), "maroon", .02)


def pylon():
    """Wing between hull and front drum (+y)."""
    o = [(1.05, 2.3), (1.05, 2.66), (1.78, 3.66), (4.95, 3.7), (5.5, 2.66), (5.5, 2.3)]
    K.prism(o, 4.02, 4.26, "hull", .05)
    K.prism(o, 2.2, 2.42, "hull", .05)
    K.prism(inset(tidy(o), .16), 2.4, 4.04, "dark", 0)
    for i in range(6):
        a, b = Vector((1.05, 2.66)), Vector((1.78, 3.66))
        p = a.lerp(b, (i + .5) / 6)
        K.box((p.x + .1, p.y - .07, 3.2), (.1, .12, 1.62), "steel" if i % 2 else "dark", 0, rot=rz(54))
    with K.at(T(3.47, 0, 3.45), UP):
        K.revolve([(1.02, 2.3), (1.02, 3.6)], "hull", 30)
    S = lambda x, y: (x, y, 3.45 + sqrt(max(1.02 ** 2 - (x - 3.47) ** 2, .05)))
    skin(K, S, [(2.95, 2.62), (3.1, 2.5), (3.84, 2.5), (3.99, 2.62), (3.99, 3.25), (3.84, 3.38), (3.1, 3.38), (2.95, 3.25)], "maroon", t=.04, b=.018, d=.04, grid=(.2, 0))
    for x0, x1 in ((1.5, 2.4), (4.5, 5.2)):
        skin(K, lambda u, v: (u, v, 4.26), [(x0, 2.6), (x1, 2.6), (x1, 3.4 if x0 > 4 else 3.45), (x0 + .5, 3.45), (x0, 2.8)] if x0 < 2 else [(x0, 2.6), (x1, 2.6), (x0 + .35, 3.4), (x0, 3.4)], "hull", t=.035, b=.015, d=.03, grid=0)


def skid(x, y, zt):
    """Landing pad on a strut."""
    K.box((x, y, 1.33), (1.7, .62, .14), "dark", .04)
    K.box((x, y, 1.44), (1.0, .46, .12), "steel", .03, taper=.8)
    K.prism([(x - .55, y - .18), (x + .55, y - .18), (x + .55, y + .18), (x - .55, y + .18)], 1.46, zt, "hull3", .03, top=.6)


SHIP = T(0, -2.27, 0) @ rz(-10)
with K.at(SHIP), K.on(K.door("ship", (0, 0, 3.4), move=(0, -.4, 3.9), turn=-3, axis=(1, 0, 0), seconds=.8)):      # lifts off for what was made
    hull()
    count(K, "hull")
    nose()
    tail()
    count(K, "nose, tail")
    for s in (Matrix(), MIRROR_Y):
        with K.at(s):
            engine(3.47, 3.66, 70, False)
            engine(-3.9, 2.78, -12, True)
            pylon()
            skid(3.47, 2.9, 2.25)
            skid(-3.07, 1.2, 1.7)
    for x, w in ((-.95, .6), (0, .75), (1.0, .6)):
        K.box((x, 0, 1.42), (w, 1.5, .36), "hull3", .05)
    count(K, "engines")

# ---- light posts --------------------------------------------------------------------------------------------------------------
for k in range(8):
    with K.at(T(0, -1.82, 0), rz(45 * k), T(4.06, 0, 0)):
        p = [(-.17, -.1), (-.1, -.16), (.1, -.16), (.17, -.1), (.17, .1), (.1, .16), (-.1, .16), (-.17, .1)]
        K.prism(p, -.84, -.3, "dark", .02)
        K.prism([(q[0] * 1.12, q[1] * 1.12) for q in p], -.32, -.06, "hull", .025)
        K.loft([[(q[0], q[1], z + (.42 * (q[0] + .17) if z > .1 else 0)) for q in p] for z in (-.08, .3)], "maroon")
        K.box((.1, 0, .14), (.17, .16, .58), "hull", .03)
        K.box((.1, 0, .47), (.1, .1, .1), "hull3", .02)
        K.box((-.168, 0, .08), (.03, .07, .24), "cyan", 0)
count(K, "posts")


# ---- docking tower ----------------------------------------------------------------------------------------------------------------
def tower():
    side = lambda s, w: ((lambda u, v: (s * w, u, v)), (s, 0, 0))
    cradle = [(2.74, -.12), (2.74, 1.15), (3.3, 2.0), (4.7, 2.0), (5.5, 2.36), (5.88, 2.8), (6.45, 2.8), (6.45, -.12)]
    with K.at(SIDE):
        K.prism([(2.72, -.84), (2.72, -.14), (6.4, -.14), (6.4, -.84)], -.55, .55, "hull3", .04)
        K.prism(cradle, -.36, .36, "dark", .03)
        for t in (-1, 1):
            K.prism(cradle, t * .5 - .14, t * .5 + .14, "hull", .05)
        # mast in two cheeks round a dark core
        mast = [(5.86, 2.3), (7.02, 2.3), (6.98, 9.35), (6.72, 9.58), (5.92, 10.02), (5.82, 9.85)]
        K.prism(mast, -.37, .37, "hull", .08)
        # slab in front of it, bevelled front edge
        slab = [(4.42, 5.42), (5.6, 4.88), (5.58, 10.12), (4.86, 10.52), (4.42, 10.44)]
        K.prism(slab, -.31, .31, "hull", .07)
        K.prism([(4.1, 5.75), (4.46, 5.55), (4.46, 8.15), (4.2, 8.3)], -.17, .17, "maroon", .07)
        K.prism([(4.18, 8.36), (4.46, 8.2), (4.46, 10.42), (4.3, 10.36)], -.17, .17, "hull", .06)
        for z in (9.0, 6.3):
            K.prism(rect(.5, .55, 5.72, z), -.16, .16, "dark", .03)
        # side pod at the back
        K.prism([(7.16, 7.35), (7.3, 7.4), (7.42, 7.75), (7.42, 9.2), (7.3, 9.48), (7.16, 9.5)], -.2, .2, "hull", .04)
        K.prism([(7.38, 7.75), (7.6, 8.05), (7.72, 8.45), (7.62, 8.9), (7.38, 9.2)], -.17, .17, "maroon", .05)
        K.prism(rect(.4, .3, 7.08, 8.15), -.12, .12, "dark", .02)
    K.box((0, 6.92, .0), (1.2, 1.2, .26), "hull", .04)
    K.box((0, 6.92, -.48), (1.32, 1.22, .72), "hull3", .05)
    K.loft([[(x * k, 6.92 + y * j, z) for x, y in rounded(rect(1.16, 1.16), .14, 1)] for z, k, j in ((.1, 1, 1), (2.2, .86, .92), (2.34, .8, .86))], "hull")
    for s in (-1, 1):
        S, up = side(s, .37)
        skin(K, S, [(6.62, 6.9), (6.86, 7.2), (6.82, 9.1), (6.6, 9.25), (6.5, 9.1), (6.66, 8.9), (6.66, 7.5), (6.5, 7.3)], "white", t=.03, b=.012, d=.02, grid=0, up=up)
        skin(K, S, [(6.0, 7.55), (6.5, 7.55), (6.5, 9.45), (6.0, 9.72)], "hull", t=.045, b=.02, d=.03, grid=0, up=up)
        for i in range(7):
            K.box((s * .37, 6.88, 3.0 + i * .24), (.05, .2, .13), "hull2", .0)
        # pipes with clips
        for y, z0, z1 in ((6.62, 2.55, 7.0), (6.16, 2.75, 6.75)):
            K.tube([(s * .46, y, z0), (s * .46, y, (z0 + z1) / 2), (s * .46, y, z1 - .2), (s * .34, y, z1 + .1)], .085, "hull", 8, 6)
            for z in (3.4, 4.7, 6.0):
                K.box((s * .45, y, z), (.22, .24, .1), "hull2", .015)
        # slab: maroon field, slots
        S, up = side(s, .31)
        skin(K, S, [(4.5, 5.68), (5.28, 5.35), (5.28, 7.75), (4.5, 8.15)], "maroon", t=.035, b=.018, d=.02, grid=0, up=up)
        skin(K, S, [(4.98, 6.9), (5.14, 6.9), (5.14, 7.55), (4.98, 7.55)], "maroon", t=.06, b=.015, d=.02, grid=0, up=up)
        skin(K, S, [(4.5, 8.35), (5.48, 7.92), (5.48, 9.9), (4.86, 10.3), (4.5, 10.24)], "hull", t=.04, b=.018, d=.02, grid=0, up=up)
        for i in range(3):
            K.box((s * .355, 4.68 + i * .2, 9.55), (.03, .08, .55), "dark", 0)
        # column foot
        S, up = side(s, .53)
        skin(K, S, [(6.55, .25), (6.95, .25), (6.95, 1.95), (6.6, 1.95)], "hull2", t=.05, b=.015, d=.05, grid=0, up=up)
        for i in range(6):
            K.box((s * .585, 6.76, .45 + i * .24), (.03, .26, .1), "dark", 0)
        skin(K, S, [(7.1, .2), (7.4, .2), (7.32, 2.0), (7.1, 2.0)], "maroon", t=.05, b=.015, d=.05, grid=0, up=up)
        # cables along the cradle
        for i in range(3):
            K.tube([(s * .66, 6.3, 1.7 - i * .15), (s * .67, 4.6, 1.68 - i * .15), (s * .67, 3.7, 1.55 - i * .17), (s * .67, 3.15 - i * .03, .7 - i * .1), (s * .66, 3.1, .0)], .055, "hull3" if i % 2 else "dark", 6, 12)
        # two claws on either side
        for y0, y1 in ((4.98, 6.12), (3.44, 4.72)):
            yc = (y0 + y1) / 2
            w = (y1 - y0) / 2
            K.loft([[(s * x, y, z) for x, y in ((.5, yc - w * k), (.92 + .24 * j, yc - w * k), (.92 + .24 * j, yc + w * k), (.5, yc + w * k))] for z, k, j in ((-.84, 1, 1), (-.2, 1, 1), (.7, .8, .35), (.86, .7, .1))], ["hull3", "hull", "hull"])
            for i in range(4):
                y = yc + (-.72, -.42, .42, .72)[i] * w
                with K.at(PX_):
                    K.prism([(s * 1.05, -.84), (s * 1.27, -.84), (s * 1.27, -.05), (s * 1.12, .45), (s * .98, .45)], y - .05, y + .05, "maroon", .015)
            with K.at(SIDE):
                K.prism([(yc - .3, .8), (yc + .3, .8), (yc + .13, 1.72), (yc, 1.9), (yc - .13, 1.72)], s * .8 - .13, s * .8 + .13, "hull", .04)
            with K.at(T(s * .93, yc, 1.42), rz(90 * s), FRONT):
                K.revolve([(.16, -.03, "maroon"), (.16, .04, "maroon"), (.1, .06, "maroon"), (.09, .02, "dark"), (.002, .025, "dark")], "maroon", 14)
            K.box((s * .94, yc, 1.05), (.04, .1, .4), "dark", 0)
    # light channels: mast front, cradle, wheel
    def channel(path, w=.3):
        for a, b in zip(path, path[1:]):
            a, b = Vector((0, *a)), Vector((0, *b))
            n = Vector((0, -(b - a).z, (b - a).y)).normalized()
            n = n if n.dot(Vector((0, 4.34, 3.43)) - a) > 0 else -n
            l = (b - a).length
            with K.at(frame((a + b) / 2, b - a, n)):
                K.box((0, 0, .0), (w, l, .1), "blue", 0)
                for i in range(int(l / .22)):
                    K.box((0, (i + .5) * .22 - l / 2, .05), (w, .07, .04), "cyan", 0)
    channel([(3.35, 1.98), (4.7, 1.98), (5.5, 2.36), (5.86, 2.78)])
    channel([(5.84, 2.85), (5.84, 4.7)], .22)
    # wheel
    with K.at(T(0, 4.34, 3.44)):
        with K.at(ry(90)):
            K.revolve([(1.2, -.3), (1.28, -.28), (1.28, .28), (1.2, .3)], "blue", 40)
            for i in range(30):
                with K.at(rz(12 * i)):
                    K.box((1.285, 0, 0), (.05, .07, .5), "cyan", 0)
        for s in (0, 180):
            with K.at(rz(s), ry(90)):
                K.revolve([(1.2, .26), (1.42, .28), (1.42, .42), (1.36, .5), (1.3, .5)], "hull", 40)
                dome = lambda x, y: (x, y, .84 - .36 * (x * x + y * y) / 1.69)
                K.revolve([(1.3, .4), (1.28, .47), (.9, .63), (.5, .74), (.01, .8)], "dark", 36)
                for i in range(4):
                    a = 90 * i
                    skin(K, dome, sector(.42, 1.3, a + 28, a + 90 + 0, .06, 7), "hull", t=.04, b=.02, d=.06, grid=.45)
                    skin(K, dome, sector(.42, .72, a, a + 28, .06, 3), "white", t=.03, b=.012, d=.05, grid=0)
                    for j in range(4):
                        with K.at(rz(a + 14)):
                            r = .82 + j * .13
                            K.box((r, 0, dome(r, 0)[2] + .0), (.06, .38 * r, .06), "steel", 0, rot=ry(22))
                K.revolve([(.38, .74, "hull"), (.38, .88, "hull"), (.32, .93, "hull"), (.2, .93, "hull"), (.18, .89, "dark"), (.1, .89, "dark"), (.09, .95, "steel"), (.002, .95, "steel")], "hull", 24)
    # horn: curved fin with a maroon back and a light strip inside
    C = [(3.62, 7.42, .1), (3.32, 6.7, .3), (3.08, 5.8, .46), (2.92, 4.9, .55), (2.84, 4.0, .55), (2.9, 3.0, .46), (3.12, 2.05, .4)]
    N = 12
    L, M_ = [], []
    for i in range(N + 1):
        y, z, w = spline(C, i / N)
        yi = 3.92 + .0 * z if z > 4.6 else 3.92 - .55 * (4.6 - z) / 2.5
        h = .27 if i else .2
        L.append([(-h * .3, y - .02, z), (h * .3, y - .02, z), (h, y + w * .55, z), (h, yi, z), (-h, yi, z), (-h, y + w * .55, z)])
    K.loft(L, "hull")
    L = []
    for i in range(1, N + 1):
        y, z, w = spline(C, (i + .0) / N)
        k = min(1, .35 + i * .16)
        L.append([(-.1, y - .09, z), (.1, y - .09, z), (.33, y + w * .5 * k, z), (.33, y + w * .8 * k, z), (-.33, y + w * .8 * k, z), (-.33, y + w * .5 * k, z)])
    K.loft(L, "maroon")
    for i in range(12):
        K.box((0, 3.93, 4.75 + i * .2), (.3, .06, .09), "cyan" if i % 3 == 0 else "blue", 0)
    K.box((0, 3.91, 5.85), (.36, .05, 2.5), "dark", 0)
    for z in (4.3, 3.1):
        for s in (-1, 1):
            K.cyl((s * .2, 2.95, z), (s * .5, 2.95, z), .09, "hull", n=8, bevel=.015)


tower()
count(K, "tower")
K.finish(tris=(2000, 45000))
