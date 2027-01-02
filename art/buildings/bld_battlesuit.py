"""T'au battlesuit bay: a throne of two tall blades that floats and slowly turns over a glowing dish."""
from post_tau import *

K = Kit("tau", "bld_battlesuit")
mats(K, (188, 138, 78), scale=1.6, white=(166, 166, 166), blue=(26, 64, 176), cyan=(104, 176, 232), glow=.75)
K.mat("navy", (42, 74, 172), low=(36, 60, 150), high=(84, 128, 214), rough=.35, bump=.04, scale=2, glow=.5, dirt=.25, wear=.4)
K.mat("sky", (84, 156, 228), low=(70, 136, 218), high=(120, 188, 244), rough=.3, bump=0, scale=6, glow=.75, dirt=0, wear=0)
lin = lambda P, z: next((a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if z <= b[0]), P[-1][1]) if z > P[0][0] else P[0][1]


def frame(o, t, n):
    """Local y along t, z along n (made square to t), x to the right of them, origin o."""
    t = Vector(t).normalized(); n = Vector(n); n = (n - t * n.dot(t)).normalized()
    return Matrix.Translation(o) @ Matrix((t.cross(n), t, n)).transposed().to_4x4()


# ---- dish on the ground --------------------------------------------------------------------------------------------------------
def pod():
    """Arched shell on the rim, drawn to the front (-y): slopes outwards, its inner end glows."""
    d, n = Vector((0, -.894, -.447)), Vector((0, -.447, .894))
    o = Vector((0, -1.7, .42))
    M = Matrix.Translation(o) @ Matrix((Vector((1, 0, 0)), n, Vector((1, 0, 0)).cross(n))).transposed().to_4x4()
    s = 1 if Vector((1, 0, 0)).cross(n).dot(d) > 0 else -1
    A = lambda w, h, y0=-.3: [(-w, y0), (w, y0), (w, h - w * .98)] + [(w * cos(radians(a)), h - w * .98 + w * .98 * sin(radians(a))) for a in range(18, 180, 18)] + [(-w, h - w * .98)]

    def seg(z0, z1, w, h, mat, b=.03, y0=-.2):
        L = []
        for z, i in ((z0, b), (z0 + b, 0), (z1 - b, 0), (z1, b)):
            L.append([(x, y, s * z) for x, y in A(w - i, h - i, y0)])
        K.loft(L, mat)
    with K.at(M):
        seg(-.02, .16, .44, .54, "hull")
        seg(.14, .84, .4, .5, "hull2", 0)
        seg(.2, .78, .425, .525, "hull")
        seg(.82, 1.0, .44, .54, "hull")
        # inner end: glowing louvre; outer end: sunk field
        K.loft([[(x, y, s * z) for x, y in A(w, h, .0)] for z, w, h in ((.0, .3, .4), (-.035, .3, .4))], "navy")
        for i in range(5):
            y = .06 + i * .07
            w = .27 if y < .15 else .27 * sqrt(max(1 - ((y - .13) / .27) ** 2, .1))
            K.box((0, y, -s * .045), (2 * w, .035, .03), "cyan" if i % 2 else "blue", 0)
        K.loft([[(x, y, s * z) for x, y in A(w, h, -.12)] for z, w, h in ((.98, .3, .4), (1.02, .3, .4), (1.03, .28, .38))], "hull2")
        K.box((0, .08, s * 1.03), (.3, .05, .03), "dark", 0)
        for y in (.0, .16):
            K.box((0, y, s * 1.03), (.3, .05, .03), "dark", 0)
        for t in (-1, 1):
            K.box((t * .42, .02, s * .5), (.04, .1, .3), "dark", 0)
    K.box((0, -1.62, .42), (.46, .2, .06), "blue", .01, rot=rx(14))


def dish():
    K.revolve([(1.72, -.79), (1.76, -.76), (1.84, -.32), (1.6, -.3)], "dark", 16)
    for M in radial(32):
        with K.at(M):
            K.box((1.79, 0, -.53), (.08, .14, .46), "steel" if K.rng.random() < .3 else "dark", 0, rot=ry(12))
    K.revolve([(1.5, -.4, "dark"), (1.72, -.34, "dark"), (2.16, -.24, "hull3"), (2.36, -.2, "hull2"), (2.42, -.14, "hull"), (2.4, -.08, "hull"), (2.3, -.07, "hull"), (2.27, -.13, "dark"), (1.8, .26, "dark"), (1.72, .3, "hull"), (1.68, .43, "hull"), (1.62, .46, "hull"),
               (1.55, .46, "hull"), (1.52, .42, "hull"), (1.5, .3, "dark")], "hull", 64)
    slope = lambda x, y: (x, y, .3 - (sqrt(x * x + y * y) - 1.76) * .8)
    for i in range(8):
        a = 45 * i + 22.5
        skin(K, slope, sector(1.78, 2.26, a - 12, a + 12, 0, 4), "hull", t=.04, b=.02, d=.08, grid=0)
        skin(K, slope, sector(1.86, 2.16, a - 8.5, a + 8.5, 0, 3), "hull2", t=.06, b=.015, d=.02, grid=0)
        for k in (-1, 0, 1):
            with K.at(rz(a + k * 7)):
                K.box((2.4, 0, -.14), (.06, .18, .05), "dark", 0)
    for a in range(0, 360, 45):
        with K.at(rz(a + 90)):
            pod()
    # consoles between the pods
    for a in (-67.5, 22.5, 157.5):
        with K.at(rz(a), T(2.0, 0, .2), ry(16)):
            K.box((0, 0, .1), (.44, 1.0, .34), "hull", .05)
            K.box((-.02, .27, .28), (.32, .34, .04), "hull2", .015)
            K.box((-.02, .27, .3), (.2, .2, .03), "navy", .0)
            K.box((-.02, .3, .315), (.12, .05, .02), "cyan", 0)
            for i in range(3):
                K.box((0, -.12 - i * .11, .27), (.36, .05, .03), "dark", 0)
            for i in range(2):
                K.box((.22, -.15 - i * .13, .12), (.03, .06, .2), "dark", 0)
    # light field: bed, four lamps, the star between them, blocks round the edge
    K.revolve([(1.51, .2, "navy"), (1.51, .33, "navy"), (1.0, .3, "navy"), (.002, .3, "navy")], "navy", 48)
    F = lambda h: (lambda x, y: (x, y, .3 + h))
    for q in range(4):
        with K.at(rz(90 * q)):
            skin(K, F(0), sector(1.24, 1.48, 4, 41, 0, 6), "blue", t=.05, b=.015, d=.03, grid=0)
            skin(K, F(0), sector(1.24, 1.48, 49, 86, 0, 6), "blue", t=.05, b=.015, d=.03, grid=0)
            for i in range(6):
                with K.at(rz(12 + i * 13.2)):
                    K.box((1.36, 0, .355), (.16, .05, .03), "navy" if i % 2 else "cyan", 0)
            skin(K, F(0), [(.1, -.16), (.5, -.16), (.78, -.3), (1.18, -.26), (1.18, .26), (.78, .3), (.5, .16), (.1, .16)], "sky", t=.045, b=.015, d=.02, grid=0)
            skin(K, F(.045), [(.86, -.16), (1.12, -.16), (1.12, .16), (.86, .16)], "blue", t=.02, b=.008, d=.02, grid=0)
            with K.at(T(.6, .6, .3)):
                K.revolve([(.36, 0, "navy"), (.36, .06, "navy"), (.33, .085, "navy"), (.28, .085, "navy"), (.265, .05, "blue"), (.235, .05, "blue"), (.22, .075, "cyan"), (.1, .095, "cyan"), (.002, .095, "cyan")], "navy", 24)
    K.revolve([(.24, .3, "navy"), (.24, .37, "navy"), (.2, .39, "navy"), (.15, .39, "blue"), (.002, .4, "cyan")], "navy", 20)


dish()
count(K, "dish")

# ---- the throne -----------------------------------------------------------------------------------------------------------------
KS = (0, .1, .3, .55, .8, .93, 1)
X0 = lambda z: lin([(1.78, -1.0), (2.2, -1.32), (2.55, -1.55), (2.85, -1.55), (3.0, -1.2), (3.1, -.5), (3.62, -.38)], z)
X1 = lambda z: lin([(1.78, .72), (2.2, 1.0), (2.9, 1.12), (3.2, 1.2), (3.62, 1.2)], z)
HW = lambda z: lin([(1.78, .78), (2.2, 1.06), (2.55, 1.28), (2.85, 1.36), (3.2, 1.28), (3.62, 1.02)], z)


def by(x, z):
    k = (x - X0(z)) / (X1(z) - X0(z))
    return HW(z) * lin([(0, .5), (.1, .72), (.3, .94), (.55, 1), (.8, .95), (.93, .74), (1, .5)], k)


def gondola():
    L = []
    for z, i in ((1.78, .06), (1.84, 0), (2.2, 0), (2.55, 0), (2.85, 0), (3.0, 0), (3.1, 0), (3.56, 0), (3.62, .06)):
        xs = [X0(z) + (X1(z) - X0(z)) * k for k in KS]
        r = [(x, by(x, z) - i, z) for x in xs]
        L.append(r + [(x, -y, z) for x, y, _ in r[::-1]])
    K.loft(L, "hull")
    for s in (-1, 1):
        S = lambda u, v: (u, s * by(u, v), v)
        up = (0, s, -.1)
        # lower louvre in the flank
        q = [(-1.3, 2.36), (-.95, 1.98), (.05, 2.6), (-.08, 2.84)]
        skin(K, S, q, "dark", t=.012, b=0, d=.03, grid=.4, up=up)
        for i in range(9):
            k = (i + .5) / 9
            a, b = Vector(q[0]).lerp(Vector(q[3]), k), Vector(q[1]).lerp(Vector(q[2]), k)
            a, b = Vector(S(*a)), Vector(S(*b))
            with K.at(frame((a + b) / 2, b - a, (0, s, 0))):
                K.box((0, 0, .02), (.07, (b - a).length, .09), "steel" if i % 2 else "dark", 0)
        for p in ([(-1.38, 2.44), (-1.3, 2.52), (-.08, 2.96), (.0, 2.9), (-.08, 2.84), (-1.3, 2.36)], [(-1.0, 1.96), (.08, 2.6), (.16, 2.52), (-.9, 1.88)]):
            skin(K, S, p, "hull", t=.07, b=.02, d=.05, grid=.4, up=up)
        skin(K, S, [(-.7, 1.92), (.7, 1.92), (.92, 2.25), (.9, 2.5), (.3, 2.5)], "hull", t=.04, b=.02, d=.05, grid=.4, up=up)
        for i in range(3):
            K.box((.5 + i * .1, s * (by(.5, 2.2) + .035), 2.2), (.045, .04, .2), "dark", 0)
    # mouth in the front: dark grille over a lower lip
    K.box((-1.42, 0, 2.72), (.3, 1.3, .2), "dark", .02)
    for i in range(11):
        K.box((-1.585, -.55 + i * .11, 2.72), (.05, .05, .17), "steel", 0)
    K.prism([(-1.66, -.5), (-1.66, .5), (-1.3, .95), (-1.2, .95), (-1.2, -.95), (-1.3, -.95)], 2.42, 2.6, "hull", .04)
    K.box((-1.2, 0, 2.1), (.2, .9, .34), "hull2", .04, rot=ry(-24))
    # bowl
    with K.at(T(-1.42, 0, 0)):
        K.revolve([(.7, 2.78, "dark"), (.86, 2.86, "hull3"), (.96, 2.98, "hull"), (1.0, 3.1, "hull"), (1.0, 3.42, "hull"), (.97, 3.55, "hull"), (.92, 3.58, "hull"), (.88, 3.56, "hull"), (.67, 3.3, "hull2"), (.66, 3.22, "dark"), (.6, 3.2, "dark")], "hull", 48)
        for M in radial(32):
            with K.at(M):
                K.box((.785, 0, 3.445), (.3, .05, .06), "hull", 0, rot=ry(-51))
        for i in range(6):                                        # slots in the front of the bowl
            with K.at(rz(180 - 25 + i * 10)):
                K.box((.99, 0, 3.24), (.05, .08, .16), "dark", 0)
        K.ring((0, 0, 3.0), .97, .035, "dark", n=40, ns=6)
        K.revolve([(.655, 3.1, "navy"), (.655, 3.25, "navy"), (.55, 3.23, "navy"), (.002, 3.23, "navy")], "navy", 36)
        for i in range(12):
            skin(K, lambda x, y: (x, y, 3.23), sector(.5, .63, 30 * i + 2, 30 * i + 28, 0, 2), "blue", t=.03, b=.008, d=.02, grid=0)
        for M in radial(4):
            with K.at(M, T(.32, 0, 3.23)):
                K.revolve([(.15, 0, "navy"), (.15, .035, "navy"), (.12, .05, "cyan"), (.002, .06, "cyan")], "navy", 16, sx=1.15)
        K.revolve([(.14, 3.22, "blue"), (.14, 3.28, "blue"), (.1, 3.3, "navy"), (.002, 3.3, "navy")], "blue", 16)


# stations of the blades: (height, front x, z), (back x, z)
ST = [((.02, 3.55), (1.18, 3.0)), ((.12, 4.0), (1.78, 3.62)), ((.22, 4.5), (1.99, 4.05)), ((.28, 4.9), (2.0, 4.86)), ((.33, 5.3), (1.83, 5.62)), ((.18, 5.94), (1.67, 6.25)), ((-.15, 7.06), (1.38, 7.0)),
      ((-.36, 7.5), (1.14, 7.6)), ((-.57, 7.92), (.9, 8.16)), ((-.33, 8.8), (.47, 8.92)), ((-.06, 9.72), (-.02, 9.78))]
YO = lambda z: lin([(3.0, 1.02), (3.6, .96), (4.46, .84), (5.97, .77), (7.9, .72), (9.78, .45)], z)
YI = lambda z: lin([(3.0, .56), (5.97, .53), (7.9, .48), (9.78, .34)], z)


def station(v):
    i = min(int(v), len(ST) - 2)
    k = v - i
    return [Vector(a).lerp(Vector(b), k) for a, b in zip(ST[i], ST[i + 1])]


def blade_piece(v0, v1, mat, g=0.0, back=True):
    """Both side shells between two stations, with the back wall joining them."""
    n = [v0, v0 + .06] + [i for i in range(len(ST)) if v0 + .07 < i < v1 - .07] + [v1 - .06, v1]
    for s in (-1, 1):
        L = []
        for j, v in enumerate(n):
            f, b = station(v)
            i = .03 if j in (0, len(n) - 1) else 0
            w = (b - f).length
            t = (b - f) / max(w, 1e-4)
            z = (f.y + b.y) / 2
            yo, yi = YO(z) + g - i, YI(z)
            c = min(.09, w * .3)
            e = .24 if back else -g + i
            P = [(-g + i, yi + .04), (-g + i, yo - .1), (c, yo), (max(w - e, w * .72), yo - (0 if back else .06)), (max(w - e, w * .72) + (.02 if back else 0), yi)]
            L.append([(f.x + t.x * a, s * y, f.y + t.y * a) for a, y in P])
        K.loft(L, mat)
    if back:
        L = []
        for j, v in enumerate(n):
            f, b = station(v)
            i = .03 if j in (0, len(n) - 1) else 0
            t = (b - f).normalized()
            z = (f.y + b.y) / 2
            yo = YO(z) + g - i
            P = [(-.27, yo - .004), (g - .02 - i, yo * .62), (g - i, 0), (g - .02 - i, -yo * .62), (-.27, -yo + .004), (-.5, -yo + .12), (-.5, yo - .12)]
            L.append([(b.x + t.x * a, y, b.y + t.y * a) for a, y in P])
        K.loft(L, mat)


def throne():
    blade_piece(0, 3.92, "hull")
    blade_piece(3.97, 4.98, "maroon", .015)
    blade_piece(5.03, 6.05, "hull")
    blade_piece(5.98, 10, "hull", -.004, False)
    # dark spine between the blades
    L = []
    for v in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 9.55):
        f, b = station(v)
        z = (f.y + b.y) / 2
        w = (b - f).length
        t = (b - f) / w
        a0 = .28 + .06 * max(v - 5, 0) / 4
        a1 = max(w * .72, a0 + .1)
        y = YI(z) + .03
        L.append([(f.x + t.x * a, q, f.y + t.y * a) for a, q in ((a0, -y), (a0, y), (a1, y), (a1, -y))])
    K.loft(L, "dark")

    def on_spine(v, a=.16, back=False):
        """Frame on the front (or back) of the spine: y up along it, z out of it."""
        f, b = station(v); f2, b2 = station(v + .05)
        a = .28 + .06 * max(v - 5, 0) / 4
        t = (b - f).normalized()
        if back:
            w = (b - f).length * .72; w2 = (b2 - f2).length * .72
            p, q = f + t * w, f2 + (b2 - f2).normalized() * w2
        else:
            p, q = f + t * a, f2 + (b2 - f2).normalized() * a
        d = q - p
        return frame((p.x, 0, p.y), (d.x, 0, d.y), (1 if back else -1, 0, .0))
    for v, h, k in ((4.4, .62, 0), (5.42, 1.05, 1), (6.55, .62, 2), (7.55, .66, 0), (8.4, .78, 1), (9.13, .56, 2)):
        with K.at(on_spine(v)):
            K.box((0, 0, .02), (.94 - .08 * max(v - 7, 0), h, .07), "steel", .025)
            if k == 0:
                for i in range(4):
                    K.box((-.12 + i * .08, .02, .055), (.035, h * .6, .03), "dark", 0)
            elif k == 1:
                K.box((-.2, 0, .055), (.26, h * .7, .03), "dark", .01)
                K.box((.2, h * .15, .055), (.22, h * .35, .03), "dark", .01)
                K.box((.2, -h * .25, .055), (.22, .05, .03), "blue", 0)
            else:
                K.box((0, 0, .055), (.5, .06, .03), "dark", 0)
                K.box((0, h * .25, .055), (.5, .06, .03), "dark", 0)
    for v in (7.0, 7.7, 8.4, 9.0):
        with K.at(on_spine(v, back=True)):
            K.box((0, 0, .02), (.7, .5, .06), "steel" if v != 7.7 else "dark", .02)
            K.box((0, 0, .05), (.36, .08, .04), "blue" if v == 7.7 else "dark", 0)
    # two eyes over the seat
    for z, v in ((4.28, 1.62), (4.86, 2.9)):
        with K.at(on_spine(v)):
            K.box((0, 0, .02), (.6, .54, .08), "dark", .03)
            K.revolve([(.27, .02, "dark"), (.27, .14, "dark"), (.23, .18, "dark"), (.2, .18, "dark")], "dark", 8)
            K.revolve([(.205, .12, "navy"), (.2, .17, "navy"), (.16, .19, "blue"), (.12, .2, "blue"), (.11, .215, "cyan"), (.002, .235, "cyan")], "navy", 20)
    with K.at(on_spine(2.25)):
        K.box((0, 0, .02), (.16, .4, .1), "steel", .02)
    # plates on the flanks
    for s in (-1, 1):
        S = lambda u, v: (u, s * YO(v), v)
        up = (0, s, 0)
        PL = lambda o, m="hull", t=.04, b=.02, g=0: skin(K, S, o, m, t=t, b=b, d=.04, grid=g, up=up)
        PL([(.62, 5.16), (1.6, 5.38), (1.72, 4.85), (1.72, 4.12), (1.14, 3.36), (.62, 3.98), (.55, 4.4), (.6, 4.9)], t=.05)
        PL([(1.02, 5.0), (1.5, 5.1), (1.56, 4.2), (1.12, 3.68), (.98, 3.86), (1.1, 4.1)], t=.08, b=.02)
        PL([(.36, 5.14), (.52, 5.17), (.5, 4.45), (.36, 4.45)], "hull2")
        for i in range(3):
            K.box((.44, s * (YO(4.4) + .01), 4.2 - i * .09), (.16, .05, .045), "dark", 0)
        # upper flank: front plate, light channel, rear plate
        ch = [(.44, 6.24), (.33, 6.72), (.17, 7.2), (-.03, 7.82), (.17, 8.47), (.33, 8.94)]
        PL([(.2, 6.42), (.32, 6.44), (.22, 6.75), (.06, 7.2), (-.16, 7.82), (.06, 8.52), (.2, 8.95), (.08, 9.25), (-.14, 8.75), (-.43, 7.92), (-.02, 7.1)], t=.035)
        PL([(.58, 6.3), (1.42, 6.48), (1.18, 7.08), (.98, 7.55), (.78, 8.05), (.52, 8.6), (.3, 8.42), (.1, 7.82), (.3, 7.24), (.46, 6.75)], t=.05)
        PL([(.86, 6.5), (1.24, 6.58), (1.05, 7.0), (.92, 7.35), (.66, 7.9), (.56, 7.5), (.72, 7.0)], t=.075, b=.018)
        for i, (a, b) in enumerate(zip(ch, ch[1:])):
            a, b = Vector(S(*a)), Vector(S(*b))
            with K.at(frame((a + b) / 2, b - a, (0, s, 0))):
                l = (b - a).length
                K.box((0, 0, -.0), (.15, l + .06, .05), "navy", 0)
                n = 5 if i == 0 else 2
                for j in range(n):
                    K.box((0, (j + .5) * l / n - l / 2, .025), (.085, l / n * (.55 if n > 2 else .84), .03), "cyan" if (i + j) % 3 == 0 or n > 2 and j % 2 else "blue", 0)
        # maroon band: raised field
        PL([(.42, 5.42), (1.66, 5.72), (1.56, 6.1), (.32, 5.86)], "maroon", .045, .02)
        for i in range(3):
            K.box((.55 + i * .09, s * (YO(5.6) + .045), 5.66 + i * .02), (.04, .04, .2), "dark", 0)
        # louvre behind the seat, thick frame round it
        yf = lambda z: lin([(2.4, 1.33), (3.2, 1.31), (3.7, 1.16), (4.4, .93)], z)
        SF = lambda u, v: (u, s * yf(v), v)
        q = [(.2, 3.92), (.06, 3.2), (.4, 2.8), (1.1, 3.04)]
        skin(K, SF, [(.24, 4.0), (.02, 3.2), (.38, 2.72), (1.2, 3.0)], "dark", t=.0, b=0, d=.4, grid=(0, .3), up=up)
        for i in range(8):
            k = (i + .5) / 8
            a, b = Vector(q[1]).lerp(Vector(q[0]), k), Vector(q[2]).lerp(Vector(q[3]), k)
            a, b = Vector(SF(*a)), Vector(SF(*b))
            with K.at(frame((a + b) / 2, b - a, (0, s, 0))):
                K.box((0, 0, 0), (.07, (b - a).length, .09), "steel" if i % 2 else "dark", 0)
        skin(K, SF, [(-.24, 4.05), (.12, 4.4), (.3, 4.16), (.24, 3.9), (.1, 3.22), (.42, 2.84), (1.1, 3.08), (1.26, 2.92), (1.12, 2.58), (.36, 2.46), (-.22, 2.9), (-.5, 3.5)], "hull", t=.1, b=.04, d=.35, grid=(0, .35), up=up)
        for i in range(4):
            K.box((-.28 + i * .09, s * (yf(3.1) + .1), 3.08 + i * .035), (.04, .04, .11), "dark", 0)
        # cheek between bowl and blade
        L = []
        for x, z0, z1, y0, y1 in ((-1.0, 3.0, 3.52, .94, 1.12), (-.7, 3.0, 3.66, .78, 1.18), (-.35, 3.0, 3.88, .64, 1.14), (.02, 3.1, 4.14, .55, 1.0), (.24, 3.2, 4.4, .5, .86)):
            L.append([(x, s * a, z) for a, z in ((y0, z0), (y1 - .06, z0), (y1, z0 + .1), (y1, z1 - .2), (y1 - .16, z1 - .02), (y0 + .06, z1), (y0, z1 - .06))])
        K.loft(L, "hull")
    # ribbed ramp from the bowl to the spine, rail below the back
    K.loft([[(x, y, z) for y in (-w, w)] + [(x, w, 3.0), (x, -w, 3.0)] for x, w, z in ((-.46, .7, 3.5), (-.25, .64, 3.6), (.05, .56, 3.72), (.42, .54, 3.8))], "hull2")
    for i in range(9):
        k = (i - 4) / 4
        a, b = Vector((-.44, k * .62, 3.53)), Vector((.36, k * .46, 3.81))
        with K.at(frame((a + b) / 2, b - a, (0, 0, 1))):
            K.box((0, 0, 0), (.07, (b - a).length, .07), "hull", 0)
    K.box((1.72, 0, 3.72), (.2, 1.3, .16), "hull2", .04, rot=ry(42))
    for i in range(5):
        K.box((1.55, -.44 + i * .22, 3.42), (.12, .12, .16), "dark", .01, rot=ry(42))


def ball():
    """Drive ball under the throne with six bosses."""
    c = Vector((0, 0, 2.12))
    K.ball(c, .88, "navy", 28, 16)
    for z, r in ((1.72, .785), (1.42, .53)):
        K.ring((0, 0, z), r, .035, "blue", n=32, ns=6)
    for p in ((.5, -.52, 1.54), (-.26, -.69, 1.49), (-.59, -.04, 1.4), (-.36, .7, 1.54), (.32, .7, 1.56), (.8, -.06, 1.8)):
        d = (Vector(p) - c).normalized()
        with K.at(aim(c + d * .84, c + d * 2)):
            K.revolve([(.2, 0, "blue"), (.2, .1, "blue"), (.16, .14, "blue"), (.12, .14, "navy"), (.11, .11, "navy"), (.002, .11, "cyan")], "blue", 8)
    for M in radial(6, 15):
        with K.at(M):
            K.tube([(.86, 0, 1.95), (.76, 0, 1.6), (.42, 0, 1.33)], .03, "cyan", 5, 6)


def arms():
    for s in (-1, 1):
        # long arm with three lamps and a white forked end
        a, b = Vector((-2.02, s * .43, 3.5)), Vector((-3.98, s * 1.355, 4.83))
        M = frame(a, b - a, (0, 0, 1))
        l = (b - a).length
        with K.at(M):
            K.prism([(-.21, .2), (.21, .2), (.21, l * .66), (.14, l * .7), (-.14, l * .7), (-.21, l * .66)], -.09, .05, "hull", .025)
            K.prism([(-.17, .24), (.17, .24), (.17, l * .44), (.1, l * .5), (-.1, l * .5), (-.17, l * .44)], -.24, -.08, "hull2", .03)
            K.prism([(-.12, l * .62), (.12, l * .62), (.21, l * .69), (.21, l), (.05, l), (.05, l - .12), (-.05, l - .12), (-.05, l), (-.21, l), (-.21, l * .69)], -.075, .06, "white", .018)
            for t in (-1, 1):
                K.box((t * .13, l - .1, .06), (.09, .11, .04), "dark", 0)
            K.box((0, l * .8, .065), (.2, .3, .02), "hull2", 0)
            K.box((0, l * .345, .055), (.26, l * .43, .03), "dark", .0)
            for y, r in ((.48, .15), (.95, .115), (1.24, .115)):
                with K.at(T(0, y, .06)):
                    K.revolve([(r, 0, "hull"), (r, .05, "hull"), (r * .84, .065, "hull"), (r * .74, .045, "navy"), (r * .66, .06, "blue"), (r * .4, .09, "cyan"), (.002, .1, "cyan")], "hull", 16)
            for i in range(4):
                K.box((0, .34 + i * .1, -.25), (.36, .05, .06), "dark", 0)
        # short arm: plate on edge with a white end
        a, b = Vector((-1.95, s * .78, 3.26)), Vector((-3.05, s * 1.66, 4.1))
        with K.at(frame(a, b - a, (0, 0, 1))):
            l = (b - a).length
            with K.at(Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))):       # outline (height, length), thin across
                K.prism([(-.2, -.1), (.2, -.1), (.2, l * .8), (-.2, l * .8)], -.05, .05, "hull", .02)
                K.prism([(-.18, l * .78), (.18, l * .78), (.17, l * .94), (.06, l * 1.02), (-.16, l * .96)], -.04, .04, "white", .015)
                for t in (-1, 1):
                    skin(K, plane((0, 0, t * .05), (1, 0, 0), (0, 1, 0)), [(-.12, .2), (.12, .2), (.12, l * .4), (.02, l * .5), (.02, l * .7), (-.12, l * .7)], "hull2", t=.02, b=.008, d=.02, grid=0, up=(0, 0, t))
        # upright latch with lights, ball joint
        c = Vector((-1.96, s * .92, 3.42))
        o = (Vector((c.x + 1.42, c.y, 0))).normalized()
        with K.at(frame(c, (0, 0, 1), o)):
            K.prism([(-.24, -.34), (.24, -.34), (.24, .2), (.14, .34), (-.14, .34), (-.24, .2)], -.07, .1, "hull", .03)
            for x in (-.13, .13):
                K.box((x, .06, -.075), (.07, .4, .03), "cyan", 0)
            with K.at(T(0, -.12, .1)):
                K.revolve([(.13, 0), (.13, .06), (.09, .12), (.002, .14)], "dark", 14)
            for i in range(2):
                K.box((0, -.27 + i * .06, .1), (.34, .03, .03), "dark", 0)


with K.on("bonechair"):
    ball()
    gondola()
    count(K, "ball, gondola")
    throne()
    count(K, "blades")
    arms()
    count(K, "arms")
K.finish(tris=(2000, 45000))
