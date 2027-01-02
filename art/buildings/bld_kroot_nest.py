"""Kroot nest: a T'au mast on three armour shoulders and three domed lobes, hung with Kroot trophies on ropes."""
from common_tau import *

K = Kit("tau", "bld_kroot_nest")
mats(K, (190, 140, 78), scale=1.6, white=(150, 150, 150), blue=(24, 66, 176), cyan=(64, 130, 220), glow=.7)
K.mat("lobe", (166, 120, 66), low=(140, 100, 54), high=(226, 186, 128), rough=.46, bump=.05, scale=.7, dirt=.8, wear=1.0)
K.mat("cream", (222, 200, 160), low=(190, 164, 120), high=(236, 222, 190), rough=.5, bump=.04, scale=4)
K.mat("rope", (80, 80, 66), low=(58, 58, 48), high=(132, 130, 112), rough=.85, bump=.2, scale=6, dirt=.7, wear=.8)
K.mat("bone", (168, 156, 130), low=(112, 98, 74), high=(214, 206, 184), rough=.55, bump=.15, scale=3, dirt=.8, wear=.6)
K.mat("meat", (112, 30, 32), low=(66, 14, 17), high=(186, 104, 96), rough=.42, bump=.4, scale=11, dirt=.8, wear=1.0)
K.mat("fat", (152, 92, 82), low=(112, 50, 48), high=(204, 160, 146), rough=.4, bump=.2, scale=5, dirt=.7, wear=.5)
K.mat("ork", (76, 98, 50), low=(48, 64, 32), high=(122, 142, 84), rough=.6, bump=.3, scale=5, dirt=.8, wear=.5)
K.mat("hide", (88, 85, 80), low=(56, 53, 50), high=(132, 127, 118), rough=.9, bump=.4, scale=5, dirt=.8, wear=.7)
K.mat("cloth", (84, 30, 34), low=(48, 18, 22), high=(128, 62, 62), rough=.9, bump=.25, scale=4, dirt=.8, wear=.5)
K.mat("ash", (128, 126, 120), low=(92, 90, 86), high=(170, 168, 160), rough=.85, bump=.2, scale=6, dirt=.7, wear=.5)
K.mat("char", (46, 43, 41), low=(38, 35, 33), high=(82, 78, 72), rough=.9, bump=.2, scale=5, dirt=.6, wear=.5)
G = .045

# ---- base: shoulders at 0/120/240 degrees from the front, lobes between them ------------------------------------------------------
HS = [(.3, 2.62), (.4, 2.3), (.5, 2.05), (.62, 1.84), (.85, 1.6), (1.1, 1.43), (1.45, 1.28), (1.8, 1.19), (2.35, 1.07), (2.7, .94), (3.0, .74), (3.2, .47), (3.31, .22), (3.36, .0)]
hs = lambda r: lin(HS, r)


def roll(x, y, zf, R0, dr, zb, L, a0=27, a1=100):
    """Surface height zf(x, y) that rolls over beyond the radius R0: L metres of outline run round the edge down to zb."""
    r = sqrt(x * x + y * y)
    if r <= R0:
        return (x, y, zf(x, y))
    dx, dy = x / r, y / r
    z0, c = zf(dx * R0, dy * R0), lambda a: cos(radians(a))
    a = a0 + (a1 - a0) * (r - R0) / L
    q = R0 + dr * (c(90 - a) - c(90 - a0)) / (1 - c(90 - a0))
    return (dx * q, dy * q, z0 - (z0 - zb) * (c(a0) - c(a)) / (c(a0) - c(a1)))


EDGE = [(.13, .36), (.15, .7), (.21, 1.3), (.34, 1.8), (.6, 2.2), (.98, 2.48), (1.33, 2.62)]
RIM = [(3.86 * sin(radians(a)), 3.86 * cos(radians(a))) for a in (25.5, 21, 16, 11, 5.5, 0)]


def shoulder():
    """Drawn along +y, falls outwards; the dark body shows on both sides."""
    S = lambda x, y: roll(x, y, lambda p, q: hs(sqrt(p * p + q * q)), 2.6, .69, -.55, 1.26)
    half = EDGE + RIM[:-1]
    o = half + [RIM[-1]] + [(-x, y) for x, y in half[::-1]]
    grow = [(x + .1, y) for x, y in EDGE] + [(1.38, 2.72), (1.36, 2.95), (1.22, 3.02), (.8, 3.14), (.4, 3.2)]
    skin(K, lambda x, y: (x, y, hs(sqrt(x * x + y * y)) - .13 - .75 * max(sqrt(x * x + y * y) - 2.6, 0)), grow + [(0, 3.22)] + [(-x, y) for x, y in grow[::-1]], "dark", t=.0, b=0, zb=-.52, grid=.3)
    neck, body = clip(o, (0, 1.92), (0, -1), G), clip(o, (0, 1.92), (0, 1), G)
    skin(K, S, neck, "hull", t=.05, b=.022, d=.14, grid=(0, .16))
    skin(K, lambda x, y: (x, y, S(x, y)[2] + .05), clip(inset(tidy(clip(neck, (0, 1.05), (0, 1), 0)), .055), (0, 1.86), (0, -1), 0), "hull", t=.025, b=.012, d=.03, grid=(0, .16))
    skin(K, S, rect(.055, .55, 0, .72), "hull2", t=.075, b=.01, d=.02, grid=(0, .1))
    for s in (Matrix(), MIRROR_X):
        with K.at(s):
            q = clip(body, (0, 0), (1, 0), G)
            # stepped seam in the middle of the outer plate
            q = [p for p in q]
            skin(K, S, clip(q, (0, 2.62), (0, -1), G), "hull", t=.05, b=.022, d=.14, grid=.3)
            skin(K, S, clip(q, (0, 2.62), (0, 1), G), "hull", t=.055, b=.03, d=.12, grid=(.3, .2), up=(0, 1, .7))
            U = lambda h: (lambda x, y: tuple(Vector(S(x, y)) + h * Vector((x * .25, y * .25, 1)).normalized()))
            skin(K, U(.05), [(.1, 2.04), (.36, 2.1), (.62, 2.38), (.62, 2.54), (.1, 2.54)], "hull", t=.03, b=.014, d=.03, grid=(0, .2))
            skin(K, S, [(.09, 2.74), (.26, 2.74), (.26, 2.9), (.42, 2.9), (.42, 3.3), (.32, 3.4), (.32, 3.7), (.09, 3.72)], "hull", t=.085, b=.014, d=.0, grid=(0, .2), up=(0, 1, .7))
            skin(K, S, [(.52, 2.74), (.66, 2.74), (.66, 3.2), (.8, 3.34), (.8, 3.6), (.66, 3.64), (.52, 3.5)], "hull", t=.085, b=.014, d=.0, grid=(0, .2), up=(0, 1, .7))
            # latch for the ropes
            x, y = 1.04, 2.78
            p = Vector(S(x, y))
            with K.at(frame(p + Vector((0, 0, .05)), Vector(S(x * 1.02, y * 1.02)) - p, (0, .3, 1))):
                K.box((0, 0, .0), (.3, .34, .07), "hull2", .015)
                K.box((0, 0, .025), (.2, .24, .05), "hull3", 0)
                K.box((0, 0, .06), (.12, .16, .07), "cream", .015)
            # skirt: slots
            for i in range(3):
                a = 9 + i * 5
                with K.at(rz(-a), T(0, 3.375, -.3)):
                    K.box((0, 0, 0), (.13, .06, .2), "dark", 0)


# lobe outline in its own frame (+y outwards): follows the edges of the two shoulders beside it
TILT, DC, DR = 25.0, Vector((0, 1.46)), .9
off = [(x + .2, y - .04) for x, y in EDGE[1:]] + [(1.52, 2.6), (1.72, 3.0)]
turn = lambda p, a: (p[0] * cos(radians(a)) - p[1] * sin(radians(a)), p[0] * sin(radians(a)) + p[1] * cos(radians(a)))
RIGHT = [turn((-x, y), -60) for x, y in off]                       # the shoulder to the right of the lobe, its left edge
LOBE = RIGHT + arc(0, 0, 3.72, 90 - 29.5, 90 + 29.5, 12) + [(-x, y) for x, y in RIGHT[::-1]]


def lz(x, y):
    d = max(sqrt(x * x + (y - DC.y) ** 2) - DR, 0)
    return 1.0 - .466 * (y - DC.y) - .26 * d * d - .5 * max(d - .62, 0) ** 2


def ray(a):
    """Distance from the middle of the disc to the edge of the lobe in the direction a."""
    d, best = Vector((cos(radians(a)), sin(radians(a)))), 9
    for p, q in zip(LOBE, LOBE[1:] + LOBE[:1]):
        p, q = Vector(p) - DC, Vector(q) - DC
        e = q - p
        k = d.x * e.y - d.y * e.x
        if abs(k) < 1e-9:
            continue
        t = (p.x * e.y - p.y * e.x) / k
        u = (p.x * d.y - p.y * d.x) / k
        if t > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = min(best, t)
    return best


def lobe():
    S = lambda x, y: roll(x, y, lz, 2.45, .57, -.55, 1.27, 38, 118)
    cuts = [90, 142, 200, 340, 398, 450]
    at = lambda a, r: (DC.x + r * cos(radians(a)), DC.y + r * sin(radians(a)))
    n = 72
    skin(K, lambda x, y: (x, y, min(lz(x, y), lz(x, y) - (sqrt(x * x + y * y) - 2.5) * .9) - .09), [at(a, min(ray(a) - .03, (2.87 - 1.46 * sin(radians(a))) if 20 < a < 160 else 9)) for a in range(0, 360, 6)], "dark", t=0, b=0, zb=-.5, grid=.5)
    for a0, a1 in zip(cuts, cuts[1:]):
        if a0 == 200:                                             # behind the disc only a narrow strip is left
            continue
        k = max(4, int((a1 - a0) / 5))
        A = [a0 + 1.1 + (a1 - a0 - 2.2) * i / k for i in range(k + 1)]
        o = [at(a, ray(a)) for a in A] + [at(a, DR + .1) for a in A[::-1]]
        outer = a0 in (90, 398)
        skin(K, S, o, "lobe", t=.05, b=.025, grid=.38, d=.14, up=(0, 1, .7) if outer else (0, 0, 1))
        m = (a0 + a1) / 2
        if outer:
            q = [at(m - 13, DR + .32), at(m + 13, DR + .32), at(m + 12, 1.62), at(m + 4, 1.7), at(m + 4, 1.95), at(m - 9, 1.95), at(m - 9, 1.62), at(m - 13, 1.55)]
            skin(K, S, q, "lobe", t=.075, b=.014, d=.0, grid=.3, up=(0, 1, .7))
            for i in range(3):
                skin(K, S, [at(m + 5 + i * 3.2, 1.78), at(m + 6.6 + i * 3.2, 1.78), at(m + 6.6 + i * 3.2, 1.98), at(m + 5 + i * 3.2, 1.98)], "dark", t=.06, b=0, d=.0, grid=0, up=(0, 1, .7))
    # collar and disc
    with K.at(T(DC.x, DC.y, 1.0), rx(-TILT)):
        r = DR * 1.03
        lathe(K, [(r + .1, -.1), (r + .1, .06), (r + .05, .12), (r - .02, .12), (r - .05, .08)], "hull", 40)
        lathe(K, [(r - .048, .079), (r - .052, .079), (r - .06, -.06)], "hull2", 40)
        for a in range(0, 360, 45):
            with K.at(rz(a + 20), T(r + .035, 0, .115)):
                K.box((0, 0, 0), (.15, .24 if a % 90 else .1, .05), "hull2" if a % 90 else "dark", .012)
        dome_plates(K, r - .08, .13, "maroon", gap=.045, t=.04, seg=6, z0=-.03, inner=.62, start=10, grid=.6)
        with K.at(T(0, 0, .135), rz(10)):
            K.box((0, 0, 0), (.36, .13, .05), "maroon", .02)
            K.box((0, 0, .02), (.2, .04, .03), "dark", 0)
        for s in (-1, 1):
            with K.at(rz(-60), T(s * .67, 0, .055)):
                for i in range(4):
                    K.box((0, -.09 + i * .06, 0), (.12, .025, .04), "dark", 0)
    # tongue that hangs from the mast over the disc
    P = [Vector((0, .36, 2.52)), Vector((0, .47, 2.05)), Vector((0, .68, 1.66)), Vector((0, .93, 1.42))]
    W = [.07, .1, .17, .27]
    L = []
    for i, (p, w) in enumerate(zip(P, W)):
        t = (P[min(i + 1, 3)] - P[max(i - 1, 0)]).normalized()
        n = Vector((0, -t.z, t.y)); n = n if n.y > 0 else -n
        L.append([p + Vector((x * w, 0, 0)) + n * h for x, h in ((-1, -.12), (1, -.12), (1, .02), (.86, .05), (-.86, .05), (-1, .02))])
    K.loft(L, "hull")
    for i in (0, 1):
        a, b = P[i], P[i + 1]
        t = (b - a).normalized(); n = Vector((0, -t.z, t.y))
        with K.at(frame((a + b) / 2, b - a, n)):
            K.box((0, 0, .05), (.045, (b - a).length, .04), "dark", 0)
    t = (P[3] - P[2]).normalized(); n = Vector((0, -t.z, t.y))
    with K.at(frame((P[2] + P[3]) / 2, t, n)):
        K.box((0, -.04, .05), (.25, .16, .03), "dark", .01)
        with K.at(T(0, -.04, .065)):
            glyphs(K, .2, .09, "hull2", .015, 3)
        K.box((0, .12, .05), (.4, .05, .03), "hull2", .01)


K.revolve([(2.7, -.55), (2.86, -.45), (2.8, -.1), (2.4, .2), (1.5, .62), (.9, .95), (.6, 1.25), (.48, 1.6), (.4, 2.0), (.38, 2.5)], "dark", 48)
for q in range(3):
    with K.at(rz(120 * q)):                                         # a lobe to the front: it is the gate, hinged at its upper end
        shoulder()
    with K.at(rz(180 + 120 * q)):
        if q == 0:
            with K.on(K.door("petal", (0, .55, 1.55), move=(0, -.1, .35), turn=68, axis=(1, 0, 0), seconds=.7)):
                lobe()
        else:
            lobe()
count(K, "base")

# ---- mast ----------------------------------------------------------------------------------------------------------------------------
def shell(r, a0, a1, z0, z1, mat, t=.035, b=.015, step=0.0, grid=.14):
    """Plate bent round the mast, angles in degrees; step = notch in the lower edge."""
    S = lambda u, v: (r * cos(u / r), r * sin(u / r), v)
    u0, u1 = radians(a0) * r, radians(a1) * r
    m = (u0 + u1) / 2
    o = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
    if step:
        o = [(u0, z0), (m - .16, z0), (m - .1, z0 + step), (m + .1, z0 + step), (m + .16, z0), (u1, z0), (u1, z1), (u0, z1)]
    skin(K, S, o, mat, t=t, b=b, d=.03, grid=(grid, 0), up=(cos(m / r), sin(m / r), 0))


# lower cup
K.revolve([(.4, 2.42, "dark"), (.52, 2.44, "dark"), (.57, 2.5, "dark"), (.57, 2.56, "dark"), (.55, 2.58, "dark"), (.55, 3.62, "dark"), (.4, 3.62, "dark")], "dark", 36)
lathe(K, [(.57, 3.6), (.6, 3.63), (.6, 3.72), (.57, 3.755), (.49, 3.755), (.46, 3.73)], "hull", 40)
lathe(K, [(.4605, 3.729), (.4595, 3.729), (.455, 3.45)], "hull2", 40)
for a, w in ((180, 180), (0, 90), (90, 90)):
    shell(.565, a + 1, a + w - 1, 2.6, 2.73, "hull2", grid=.17)
    shell(.565, a + 1, a + w - 1, 2.76, 3.31, "hull", step=.07, grid=.17)
    shell(.565, a + 1, a + w - 1, 3.34, 3.61, "hull", grid=.17)
    with K.at(rz(a + w / 2), T(.6, 0, 2.77)):
        K.box((0, 0, 0), (.04, .16, .07), "dark", 0)
# ribbed neck with the light behind
K.cyl((0, 0, 2.4), (0, 0, 6.6), .27, "dark", n=24, bevel=0)
for z0, z1 in ((3.5, 5.5), (5.68, 6.55)):
    n = int((z1 - z0) / .19)
    for i in range(n):
        z = z0 + (i + .5) * (z1 - z0) / n
        S = lambda u, v: (.27 * cos(u / .27), .27 * sin(u / .27), z + v + .03 * cos((u / .27 + pi / 2) * 6))
        u0, u1 = radians(118) * .27, radians(422) * .27
        h = (.086 if i % 4 else .06)
        L = []
        for k in range(15):
            a = radians(118 + 304 * k / 14)
            dz = .02 * cos((a + pi / 2) * 3)
            L.append([(r * cos(a), r * sin(a), z + dz + e) for r, e in ((.26, -h), (.306, -h), (.306, h), (.26, h))])
        K.loft(L, "dark" if i % 4 else "steel")
    for x in (-.055, .055):
        K.box((x, .27, (z0 + z1) / 2), (.05, .03, z1 - z0 - .04), "cyan" if x < 0 else "blue", 0)
    for x in (-.115, .0, .115):
        K.box((x, .262, (z0 + z1) / 2), (.03, .06, z1 - z0), "dark", 0)
# collar ring
lathe(K, [(.46, 5.5), (.6, 5.5), (.625, 5.54), (.625, 5.7), (.59, 5.76), (.5, 5.76), (.47, 5.73)], "hull", 40)
lathe(K, [(.4705, 5.729), (.4695, 5.729), (.465, 5.45)], "hull2", 40)
K.revolve([(.3, 5.47), (.55, 5.42), (.58, 5.45), (.58, 5.52), (.3, 5.55)], "dark", 36)
for M in radial(16):
    with K.at(M):
        K.box((.585, 0, 5.47), (.04, .09, .07), "steel", 0)
for M in radial(3, 30):
    with K.at(M):
        K.box((.62, 0, 5.63), (.04, .2, .06), "hull2", .01)
# upper drum
K.revolve([(.3, 6.45, "dark"), (.42, 6.5, "dark"), (.52, 6.62, "dark"), (.545, 6.68, "dark"), (.545, 9.1, "dark"), (.4, 9.1, "dark")], "dark", 40)
lathe(K, [(.55, 9.02), (.585, 9.05), (.585, 9.2), (.555, 9.25), (.47, 9.25), (.44, 9.22)], "hull", 40)
lathe(K, [(.4405, 9.219), (.4395, 9.219), (.435, 9.0)], "hull2", 40)
for a, w in ((180, 180), (0, 90), (90, 90)):
    e0, e1 = a + 1, a + w - 1
    shell(.548, e0, e1, 8.76, 9.035, "hull", grid=.17)
    shell(.548, e0, e1, 8.1, 8.71, "maroon", t=.03, grid=.17)
    shell(.548, e0, e1, 7.43, 8.05, "hull", grid=.17)
    with K.at(rz(a + w / 2), T(.565, 0, 8.05)):
        K.box((0, 0, 0), (.05, .22, .07), "hull2", .012)
        K.box((.02, 0, .0), (.04, .12, .035), "dark", 0)
# lowest row leaves room for the lit window at the back
for a0, a1 in ((110, 179), (181, 359), (361, 430)):
    shell(.548, a0, a1, 6.72, 7.39, "hull", grid=.17)
for a in (225, 315):
    shell(.578, a - 24, a + 24, 6.86, 7.2, "hull", t=.02, b=.01, grid=.17)
K.box((0, .56, 7.22), (.24, .07, 1.06), "hull", .03)
K.box((0, .585, 7.22), (.16, .06, .92), "dark", .01)
for i in range(6):
    K.box((0, .612, 6.86 + i * .144), (.1, .03, .1), "cyan" if i % 3 == 1 else "blue", 0)
# deck between the antennas
K.revolve([(.44, 8.95), (.44, 9.08), (.002, 9.08)], "dark", 32)
for x, y, w, d in ((0, .2, .5, .05), (.05, -.2, .42, .06), (-.27, 0, .06, .34), (.25, .05, .05, .22), (0, 0, .4, .24)):
    K.box((x, y, 9.09), (w, d, .05), "steel" if d < .2 and w < .5 else "dark", .008)
for x0, x1, dy, zt, lean in ((-.265, -.06, .09, 9.96, .1), (-.012, .118, .055, 10.33, -.06)):
    K.box(((x0 + x1) / 2, 0, 9.24), (x1 - x0 + .03, dy * 2 + .03, .4), "dark", .015)
    K.loft([[(x0, -dy, z), (x1, -dy, z), (x1, dy, z), (x0, dy, z)] if z < 9.6 else [(x0, -dy, zt - max(lean, 0)), (x1, -dy, zt + min(lean, 0)), (x1, dy, zt + min(lean, 0)), (x0, dy, zt - max(lean, 0))] for z in (9.36, 99)], "white")
    for s in (-1, 1):
        for i in range(3):
            K.box(((x0 + x1) / 2, s * dy, 9.62 + i * .07), ((x1 - x0) * .5, .02, .035), "dark", 0)
    K.box(((x0 + x1) / 2, 0, 9.44), (x1 - x0 + .025, dy * 2 + .025, .04), "steel", 0)
count(K, "mast")


# ---- wings with their arms --------------------------------------------------------------------------------------------------------------
def wing():
    """For x > 0."""
    with K.at(FRONT):
        K.prism([(.2, 6.52), (.33, 6.5), (.37, 6.3), (.5, 6.14), (.66, 6.06), (.9, 6.06), (.9, 5.8), (.58, 5.74), (.44, 5.62), (.2, 5.62)], -.085, .085, "hull", .025)
        o = [(1.12, 7.66), (.9, 7.67), (.865, 6.0), (.8, 5.35), (1.17, 5.05), (1.35, 5.14), (1.31, 5.88), (1.12, 6.06), (1.1, 6.58), (1.19, 6.72)]
        for q, z in ((clip(o, (0, 6.03), (0, 1), .03), 0), (clip(o, (0, 6.03), (0, -1), .03), 1)):
            K.prism(q, -.105, .105, "hull", .028)
        K.prism(inset(tidy(o), .05), -.08, .08, "dark", 0)
        for s in (-1, 1):
            S = lambda u, v: (u, v, s * .105)
            up = (0, 0, s)
            skin(K, S, [(.94, 7.32), (1.07, 7.32), (1.12, 6.92), (.94, 6.92)], "hull", t=.025, b=.012, d=.02, grid=0, up=up)
            skin(K, S, [(.94, 6.62), (1.06, 6.62), (1.07, 6.14), (.94, 6.14)], "hull2", t=.02, b=.01, d=.02, grid=0, up=up)
            for i in range(3):
                K.box((1.0 + i * .055, 6.77, s * .108), (.03, .17, .03), "dark", 0)
            skin(K, S, [(.92, 5.9), (1.24, 5.84), (1.27, 5.24), (1.16, 5.16), (.9, 5.38)], "hull", t=.022, b=.012, d=.02, grid=0, up=up)
            K.box((1.01, 7.5, s * .1), (.21, .035, .03), "dark", 0)
        K.prism([(1.31, 5.8), (1.36, 5.76), (1.385, 5.24), (1.33, 5.2)], -.05, .05, "maroon", .015)
    # lashings
    wind(K, (.72, 0, 5.82), (.72, 0, 6.05), .2, .2, 4, .026)
    wind(K, (1.07, 0, 5.4), (1.08, 0, 5.52), .56, .235, 1, .026)
    wind(K, (1.08, 0, 5.72), (1.08, 0, 5.86), .52, .235, 1, .026)
    for s in (-1, 1):
        for a, b in (((.86, 5.98), (1.3, 5.45)), ((.9, 5.4), (1.12, 5.98)), ((.98, 6.0), (1.33, 5.62))):
            rope(K, [(a[0], s * .125, a[1]), ((a[0] + b[0]) / 2, s * .14, (a[1] + b[1]) / 2), (b[0], s * .125, b[1])], .024)


for m in (Matrix(), MIRROR_X):
    with K.at(m):
        wing()
count(K, "wings")

# ---- ropes to the base, hide between two of them --------------------------------------------------------------------------------------------
def latch(deg, side):
    p = turn((side * 1.04, 2.78), 180 + deg)
    return Vector((p[0], p[1], hs(2.97) + .13))


def knot(p, r=.05):
    K.ball(p, (r, r, r * 1.25), "rope", 7, 5)
    K.ring(p, r * 1.05, r * .4, "ash", n=7, ns=4)


P0 = Vector((.86, -.1, 5.8))
SR = min((latch(0, s) for s in (-1, 1)), key=lambda p: -p.x)
L_ = [latch(d, s) for d in (120, 240) for s in (-1, 1)]
near = lambda x, y: min(L_, key=lambda p: (p.x - x) ** 2 + (p.y - y) ** 2)
NEa, NEb, NWa = near(1.83, 2.42), near(2.97, .44), near(-1.82, 2.42)
g1, g2 = P0.lerp(SR, .28), P0.lerp(SR, .55)
sagged = lambda a, b, s: [a, a.lerp(b, .5) - Vector((0, 0, s)), b]
rope(K, sagged(P0, SR, .04), .028, pitch=8)
rope(K, sagged(g1, NEa, .05), .026, pitch=8)
rope(K, sagged(g2, NEb, .05), .026, pitch=8)
rope(K, sagged(Vector((.8, .1, 5.86)), NWa, .06), .028, pitch=8)
for p in (SR, NEa, NEb, NWa):
    knot(p, .055)
A, B, D, C = g1.lerp(NEa, .1), g1.lerp(NEa, .34), g2.lerp(NEb, .38), g2.lerp(NEb, .07)
A, B = A - Vector((0, 0, .02)), B - Vector((0, 0, .04))
for p in (g1, g2, A, B, C, D):
    knot(p)
mid = (A + B + C + D) / 4
nrm = (D - A).cross(C - B).normalized()


def hide(u, v):
    p = A.lerp(B, u).lerp(C.lerp(D, u), v)
    k = 1 - .5 * (4 * u * (1 - u)) * (2 * v - 1) ** 6 - .5 * (4 * v * (1 - v)) * (2 * u - 1) ** 6
    p = mid + (p - mid) * k
    return p + nrm * (.09 * sin(pi * u) * sin(pi * v) + .016 * sin(9 * u + 5 * v))


sheet(K, hide, 12, 14, .022, "hide")
for s in (-1, 1):
    c = Vector(hide(.5, .5)) + nrm * s * .012
    with K.at(frame(c, (A - D), nrm * s)):
        K.revolve([(.27, -.02), (.27, .014), (.255, .02), (.002, .022)], "char", 28)
        with K.at(T(0, 0, .022)):
            emblem(K, .22, "ash", .014, 18)
count(K, "ropes")

# ---- banner on the left wing -----------------------------------------------------------------------------------------------------------------
K.cyl((-1.3, 0, 5.67), (-2.2, 0, 5.67), .032, "hull", n=10, bevel=.008)
K.cyl((-2.19, 0, 5.67), (-2.25, 0, 5.67), .05, "hull", n=10, bevel=.012)
K.cyl((-1.36, 0, 5.67), (-1.46, 0, 5.67), .055, "hull", n=10, bevel=.012)
for x in (-2.1, -1.94, -1.7, -1.55):
    K.ring((x, 0, 5.665), .045, .014, "rope", (1, 0, 0), 10, 5)
tat = [.0, .1, .03, .12, .06, .13, .02, .09, .0]
fl = lambda u, v: (-2.15 + .64 * u, .025 * sin(u * 7 + v * 3) * v, 5.64 - v * (.95 - lin([(i / 8, t) for i, t in enumerate(tat)], u) * 1.1))
with K.on("bone_flag2"):
    sheet(K, fl, 16, 10, .02, "cloth")
    for s in (-1, 1):
        with K.at(T(-1.83, s * .022, 5.2), rz(0 if s < 0 else 180), FRONT):
            K.revolve([(.26, -.02), (.26, .01), (.245, .018), (.002, .02)], "char", 28)
            lathe(K, [(.3, -.01), (.3, .022), (.28, .034), (.25, .034), (.235, .018)], "ash", 28)
            with K.at(T(0, 0, .02)):
                with K.at(T(0, .1, 0)):
                    K.revolve([(.075, 0), (.075, .014), (.07, .018), (.05, .018), (.045, .004), (.002, .004)], "ash", 14)
                K.box((0, -.11, .006), (.035, .28, .02), "ash", 0)

# ---- trophies: each on the bone of the old one ----------------------------------------------------------------------------------------------------
with K.on("bone_meatrope_2"):
    rope(K, [(-.71, .0, 5.88), (-.72, .02, 5.2), (-.71, .02, 4.4)], .027)
with K.on("bone_meat_2"):
    K.organic([("limb", [(-.71, .02, 4.46), (-.73, .02, 4.2), (-.66, .03, 3.98), (-.6, .03, 3.84)], [.05, .15, .15, .05]), ("ball", (-.78, .02, 4.08), (.09, .1, .15))], "meat", .022, 620, .02, .09)
    K.organic([("limb", [(-.82, -.05, 4.24), (-.85, -.03, 4.05), (-.76, -.05, 3.9)], [.03, .05, .03])], "fat", .016, 160, .006, .06)
    for i in range(3):
        K.ring((-.71, .02, 4.4 + i * .04), .055, .018, "rope", n=8, ns=4)
with K.on("bone_meatrope_1"):
    rope(K, [(-.92, 0, 5.4), (-.9, .05, 4.6), (-.89, .09, 3.84)], .027)
with K.on("bone_meat_1"):
    K.organic([("limb", [(-.89, .09, 3.86), (-.88, .1, 3.5), (-.86, .1, 3.2), (-.86, .11, 2.9), (-.86, .12, 2.66)], [.06, .09, .13, .19, .12])], "fat", .024, 900, .016, .14)
    K.organic([("limb", [(-.76, .1, 3.36), (-.73, .1, 3.0), (-.76, .12, 2.68)], [.06, .13, .08])], "meat", .02, 420, .016, .08)
    K.ball((-.86, .12, 2.56), (.05, .05, .06), "bone", 10, 7)
    for i in range(4):
        K.ring((-.885, .09, 3.8 - i * .042), .078 + i * .004, .02, "rope", n=9, ns=4)
    for z, r in ((3.34, .115), (3.28, .122)):
        K.ring((-.87, .1, z), r, .018, "rope", (.1, 0, 1), 10, 4)
with K.on("bone_meatrope_3"):
    rope(K, [(.66, 0, 5.88), (.65, 0, 5.4), (.65, -.01, 4.86)], .027)
with K.on("bone_meat_3"):
    # the Ork's head looks to the front, a little to the right
    with K.at(T(.64, -.01, 4.68), rz(28), rx(-12)):
        K.organic([("ball", (0, .02, .06), (.15, .18, .15)), ("box", (0, -.13, .07), (.25, .08, .06)), ("ball", (0, -.17, -.0), (.05, .06, .05)), ("ball", (0, -.09, -.1), (.155, .13, .085)),
                   ("ball", (-.12, -.09, -.02), (.05, .06, .05)), ("ball", (.12, -.09, -.02), (.05, .06, .05)),
                   ("limb", [(-.13, .04, .05), (-.23, .08, .1)], [.045, .018]), ("limb", [(.13, .04, .05), (.23, .08, .1)], [.045, .018]), ("limb", [(0, .03, .16), (0, .03, .25)], [.06, .035])], "ork", .016, 1300, .006, .06)
        K.box((0, -.19, -.075), (.19, .05, .05), "char", .01)
        for x, h in ((-.085, .13), (.085, .13), (-.035, .07), (.035, .07)):
            K.spike((x, -.205, -.105), (x * 1.1, -.235, -.105 + h), .021, "bone", n=6, steps=3)
        for x in (-.04, 0, .04):
            K.spike((x, -.205, -.045), (x, -.215, -.095), .015, "bone", n=5, steps=2)
        for x in (-.06, .06):
            K.ball((x, -.168, .035), .022, "red", 8, 5)
    for i in range(3):
        K.ring((.65, -.01, 4.9 + i * .04), .05, .018, "rope", n=8, ns=4)
with K.on("bone_meatrope_4"):
    rope(K, [(.85, .04, 5.88), (.85, .12, 5.0), (.88, .2, 4.12)], .027)
with K.on("bone_meat_4"):
    K.organic([("limb", [(.88, .2, 4.18), (.87, .22, 3.98), (.92, .24, 3.74), (.98, .24, 3.56)], [.05, .12, .12, .04]), ("ball", (.82, .22, 3.92), (.08, .1, .1))], "meat", .02, 560, .018, .08)
    K.organic([("limb", [(.98, .18, 4.0), (1.0, .2, 3.84), (.99, .2, 3.68)], [.03, .045, .025])], "fat", .016, 160, .006, .06)
    for i in range(3):
        K.ring((.88, .2, 4.12 + i * .04), .052, .018, "rope", n=8, ns=4)
count(K, "trophies")

# tusks rammed into the seams
for a, b, r in (((-1.5, -2.76, -.35), (-1.62, -2.98, .95), .13), ((-1.58, .5, .6), (-1.84, -.06, 1.62), .12), ((-1.62, 2.38, .3), (-1.36, 1.86, 1.62), .12), ((1.6, 2.5, .2), (1.48, 2.88, 1.66), .1), ((1.48, 2.52, .3), (.95, 2.66, 1.3), .09)):
    K.spike(a, b, r, "bone", bend=(0, 0, -.1), n=9, steps=8)
    d = (Vector(b) - Vector(a)).normalized()
    K.ring(Vector(a).lerp(Vector(b), .32), r * .86, .02, "rope", d, 9, 4)
    K.ring(Vector(a).lerp(Vector(b), .37), r * .8, .02, "rope", d, 9, 4)
count(K, "tusks")
K.finish(tris=(2000, 45000))
