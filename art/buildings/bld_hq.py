"""T'au command centre: round core with a floating disc, two flared wings, four shield towers, spire."""
from common_tau import *

K = Kit("tau", "bld_hq")
mats(K)
GAP = .075


# ---- wings (drawn for +x, +y half) ------------------------------------------------------------------------------------
def W(x, y):
    """Upper skin of the wing: falls outwards in a curve and rounds off at the tower side."""
    r = max(x - 1.9, 0) / 5.1
    s = max(abs(y) - (.5 + .52 * x), 0)
    return (x, y, 2.16 - .92 * r ** 1.7 - .22 * s * s - .5 * max((x - 5.7) / 1.25, 0) ** 2)


def Pz(x, y):
    """Lower platform in the crook of the wing."""
    k = min(max((6.8 - x) / 2.5, 0), 1)
    return (x, y, .3 + 1.0 * k ** .85 - .03 * y * y)


CRES = [(6.95 - 2.65 * spow(cos(radians(a)), .8), 2.5 * spow(sin(radians(a)), .85)) for a in [0, 9, 18, 27, 36, 45, 54, 63, 72, 81, 90]]
RC = 2.6
ROOT = arc(0, 0, RC, 51, 0, 10)
ARM = ROOT + CRES[:-1] + [(6.92, 2.52), (6.72, 3.1), (6.3, 3.85), (5.72, 4.5), (4.6, 3.78), (3.6, 3.26), (2.6, 2.76), (1.75, 2.24)]
TIP_P, TIP_N = (5.05, 3.2), (.86, .5)


def half_wing():
    # dark body, plinth
    body = [(1.7, 0.0)] + [(x - .1, y + .06) for x, y in CRES[:-1]] + [(6.78, 2.62), (6.55, 3.1), (6.15, 3.75), (5.68, 4.32), (4.62, 3.62), (3.6, 3.1), (2.6, 2.6), (1.7, 2.05)]
    skin(K, lambda x, y: (x, y, W(x, y)[2] - .06), body, "dark", t=.02, b=.02, zb=-.2, grid=1.0)
    K.prism(inset(tidy(ARM), .02), -.57, .1, "dark", .05)
    # armour
    inner = clip(ARM, TIP_P, (-TIP_N[0], -TIP_N[1]), GAP)
    tip = clip(ARM, TIP_P, TIP_N, GAP)
    cen = clip(inner, (0, .62), (0, -1), GAP)
    side = clip(inner, (0, .62), (0, 1), GAP)
    a_, b_ = (3.35, 1.9), (.88, .47)
    skin(K, W, clip(side, a_, (-b_[0], -b_[1]), GAP), "hull", t=.07, b=.03, d=.28, grid=.45)
    skin(K, W, clip(side, a_, b_, GAP), "hull", t=.07, b=.03, d=.3, grid=.45)
    skin(K, W, clip(cen, (0, 0), (0, 1), .0), "hull2", t=.05, b=.02, d=.25, grid=.5)
    skin(K, W, tip, "hull", t=.09, b=.17, zb=.2, grid=.4)
    # raised field and slots on the tip, writing on the arm
    skin(K, lambda x, y: (x, y, W(x, y)[2] + .09), [(5.5, 3.88), (5.32, 3.55), (6.05, 2.78), (6.42, 2.9), (5.98, 3.58), (5.68, 3.98)], "hull", t=.05, b=.03, d=.05, grid=.5)
    for i in range(4):
        with K.at(T(6.35 - i * .12, 3.44 + i * .19, .47), rz(-59.5)):
            K.box((0, 0, 0), (.09, .3, .26), "dark", 0)
    # grille on the tip, raised fields, hatch and marking on the arm
    ov = lambda h: (lambda x, y: (x, y, W(x, y)[2] + h))
    for i in range(7):
        x, y = 5.55 + i * .09, 3.42 + -i * .075
        a, b = Vector((.62, .78)), Vector((.78, -.62))
        p = Vector((x, y))
        skin(K, ov(.13), [p - a * .16 - b * .022, p + a * .16 - b * .022, p + a * .16 + b * .022, p - a * .16 + b * .022], "dark", t=.03, b=0, d=.03, grid=0)
    f1 = clip(inset(clip(side, a_, b_, GAP), .2), (4.55, 2.75), (-.86, -.5), 0)
    skin(K, ov(.07), clip(f1, (3.95, 2.55), (.45, -.9), 0), "hull", t=.045, b=.025, d=.03, grid=.45)
    skin(K, ov(.07), clip(inset(clip(side, a_, (-b_[0], -b_[1]), GAP), .16), (2.3, 1.62), (.47, -.88), 0), "hull", t=.045, b=.025, d=.03, grid=.45)
    with K.at(T(2.72, 1.98, W(2.72, 1.98)[2] + .07), rz(-28), ry(6)):
        port(K, .22, "hull2", 14, h=.05)
    skin(K, ov(.07), [(4.62, 3.28), (4.86, 2.9), (4.95, 2.95), (4.71, 3.33)], "white", t=.03, b=.01, d=.02, grid=0)
    skin(K, ov(.05), clip(rect(.5, .34, 3.05, 0), (0, 0), (0, 1), 0), "dark", t=.03, b=0, d=.02, grid=0)
    with K.at(T(4.18, 2.98, W(4.18, 2.98)[2] + .07), rz(29), ry(12)):
        glyphs(K, 1.15, .2, "dark", .02)
    # crescent: rolled rim and ribbed wall under it
    rim = [(x, y, W(x, y)[2] + .06) for x, y in CRES[:-1]]
    K.sweep(rim, [(.09, -.12), (.1, .02), (.03, .1), (-.09, .1), (-.16, .02), (-.16, -.12)], "hull")
    for i in range(1, 21):
        p, q = spline(CRES, (i - .3) / 20.5), spline(CRES, (i + .1) / 20.5)
        d = atan2(q.y - p.y, q.x - p.x)
        lo, hi = Pz(p.x, p.y)[2] - .1, W(p.x, p.y)[2] - .06
        K.box((p.x + .02, p.y - .02, (lo + hi) / 2), (.1, .16, hi - lo), "dark" if i % 2 else "steel", 0, rot=Matrix.Rotation(d, 4, "Z"))
    # three louvred coolers on the tower side
    for x, y in ((5.02, 4.22), (4.14, 3.72), (3.3, 3.3)):
        with K.at(T(x - .06, y + .12, .28), rz(29), scale(1.08)):
            K.box((0, -.1, -.22), (.66, .85, 1.08), "dark", .05, taper=.92)
            K.box((0, .2, -.66), (.72, .5, .2), "dark", .04)
            with K.at(T(0, .3, .02), rx(-62)):
                vent(K, .56, .52, 4, "steel", "steel", "dark", rim=.06, depth=.08)


for mx in (Matrix(), MIRROR_X):
    with K.at(mx):
        for my in (Matrix(), MIRROR_Y):
            with K.at(my):
                half_wing()
        out = arc(3.3, 0, 3.42, -46, 46, 14)
        out = tidy([(min(x, 6.72), y) for x, y in out] + [(4.1, 2.35), (4.1, -2.35)])
        K.prism(out, -.57, .14, "dark", .06)
        skin(K, lambda x, y: (x, y, Pz(x, y)[2] - .05), inset(out, .08), "dark", t=.0, b=0, zb=-.1, grid=.9)
        cx = 5.42
        for a0, a1 in ((-52, 52), (52, 128), (128, 232), (232, 308)):
            p = clip(out, (cx, 0), (-sin(radians(a0)), cos(radians(a0))), GAP)
            p = clip(p, (cx, 0), (sin(radians(a1)), -cos(radians(a1))), GAP)
            skin(K, Pz, p, "hull", t=.06, b=.03, d=.2, grid=.5)
        z = Pz(cx, 0)[2]
        with K.at(T(cx, 0, z + .02), ry(23)):
            K.revolve([(1.24, -.2, "hull"), (1.22, .1, "hull"), (1.15, .17, "hull"), (1.03, .17, "hull"), (1.0, .11, "hull"), (.99, .04, "dark"), (.1, .04, "dark")], "hull", 40)
            dome_plates(K, .97, .17, "maroon", gap=.05, t=.035, seg=8, z0=.08, inner=.6, start=22.5)
            for M in radial(8):
                with K.at(M):
                    K.box((1.12, 0, .16), (.16, .1, .06), "hull2", 0)

count(K, "wings")
# ---- core --------------------------------------------------------------------------------------------------------------
K.revolve([(2.3, -.57, "dark"), (2.3, 1.5, "dark"), (2.62, 1.6, "dark"), (2.66, 1.84, "dark"), (2.62, 1.9, "steel"), (2.54, 1.9, "steel"), (2.5, 1.84, "dark"),
           (2.46, 1.84, "blue"), (2.36, 1.96, "cyan"), (2.24, 2.12, "blue"), (2.08, 2.3, "blue"), (1.9, 2.32, "dark")], "dark", 56)
for M in radial(24, 3):
    with K.at(M):
        K.box((2.3, 0, 2.09), (.12, .11, .56), "dark", .015, rot=ry(-38))
disc = lambda x, y: (x, y, 2.38 + .4 * (1 - min(max((sqrt(x * x + y * y) - 1.2) / 1.0, 0), 1) ** 1.4))
K.revolve([(1.6, 2.2, "dark"), (2.02, 2.27, "dark"), (2.08, 2.33, "dark"), (2.06, 2.37, "dark"), (1.7, 2.6, "dark"), (1.25, 2.76, "dark"), (1.2, 2.7, "dark")], "dark", 48)
for i in range(12):
    a = 360 * i / 12
    skin(K, disc, sector(1.32, 1.9, a, a + 30, .055, 6), "hull", t=.055, b=.025, d=.05, grid=.35)
    skin(K, disc, sector(1.94, 2.2, a, a + 15, .07, 3), "hull", t=.05, b=.025, d=.1, grid=0)
    skin(K, disc, sector(1.94, 2.2, a + 15, a + 30, .07, 3), "hull2" if i % 3 == 0 else "hull", t=.05, b=.025, d=.1, grid=0)
for M in radial(12, 15):
    with K.at(M, T(1.72, 0, 2.62), ry(24)):
        K.box((0, 0, .03), (.2, .1, .06), "dark", .015)
K.revolve([(1.3, 2.7, "steel"), (1.3, 2.83, "steel"), (1.25, 2.86, "steel"), (1.21, 2.84, "steel"), (1.18, 2.8, "cyan"), (1.14, 2.9, "blue"), (1.1, 2.9, "dark")], "steel", 48)
dome_plates(K, 1.16, .2, "maroon", gap=.05, t=.045, seg=8, z0=2.88, inner=.62, start=11)
K.revolve([(.2, 2.9, "steel"), (.2, 3.16, "steel"), (.16, 3.19, "steel"), (.02, 3.2, "steel")], "steel", 16)
# antenna on the dome
with K.at(T(.6, .52, 2.95), rz(-40)):
    K.box((0, 0, .06), (.42, .34, .2), "dark", .03)
    K.cyl((0, .0, .1), (0, 0, .5), .07, "dark", n=10)
    with K.at(T(.06, 0, .28)):
        blade(K, .2, .06, 1.56, "white", .03)
    with K.at(T(-.14, 0, .2)):
        blade(K, .12, .05, 1.15, "steel", -.02, 0)
# hatch between the towers, front and back
for M in (Matrix(), rz(180)):
    with K.at(M):
        K.box((0, -2.36, .5), (1.0, .4, 2.14), "dark", .05)
        with K.at(T(0, -2.57, 1.14), FRONT):
            K.box((0, 0, 0), (.5, .5, .12), "hull", .05)
            K.box((0, 0, .06), (.3, .3, .05), "hull2", .02)
        with K.at(T(0, -2.57, .35), FRONT):
            vent(K, .7, .62, 4, "steel", "steel", "dark", depth=.07)


count(K, "core")
# ---- shield towers -------------------------------------------------------------------------------------------------------
def tower():
    """Looks along +y (outwards); the core is behind it."""
    base = [(-1.0, 3.5), (1.0, 3.5), (1.42, 5.36), (.82, 5.92), (-.82, 5.92), (-1.42, 5.36)]
    K.prism(base, -.57, .12, "dark", .05)
    K.prism(inset(base, .1), .1, .3, "dark", .02)
    # dark inner frame
    w = lambda y: .82 + (y - 3.6) * .215
    prof = [(3.72, .2), (3.72, 3.92), (5.22, 4.86), (5.3, 4.8), (5.3, .2)]
    K.loft([[(s * (w(y) + .02), y, z) for y, z in prof] for s in (-1, 1)], "dark")
    # side shields
    for s in (Matrix(), MIRROR_X):
        with K.at(s, T(1.11, 4.55, 0), rz(-12), SIDE):
            o = rounded([(-1.0, -.0), (.92, -.0), (1.05, .5), (1.05, 5.1), (.86, 5.2), (-.98, 4.08), (-1.04, 3.8)], .1, 2)
            K.prism(o, -.09, .11, "hull", .04)
            # armour fields on the outside
            S = lambda u, v: (u, v, .11)
            f = inset(tidy(rounded([(-.98, .1), (.9, .1), (1.0, .5), (1.0, 4.98), (.84, 5.04), (-.94, 3.98)], .06, 1)), .1)
            skin(K, S, clip(f, (0, 2.95), (.32, 1), GAP), "hull", t=.06, b=.03, d=.04, grid=0)
            lowr = clip(f, (0, 2.95), (-.32, -1), GAP)
            skin(K, S, clip(lowr, (0, 1.25), (0, 1), GAP), "hull", t=.06, b=.03, d=.04, grid=0)
            skin(K, S, clip(lowr, (0, 1.25), (0, -1), GAP), "hull2", t=.05, b=.02, d=.04, grid=0)
            skin(K, S, clip(clip(inset(f, .16), (0, 3.2), (.32, 1), 0), (.3, 4.0), (-.5, -1), 0), "hull", t=.095, b=.03, d=.0, grid=0)
            for i in range(3):
                K.box((.62 - i * .16, 4.42 - i * .1, .17), (.09, .24, .04), "dark", 0)
            with K.at(T(.42, 2.02, .17)):
                port(K, .26, "hull2", 12)
            K.box((-.5, 1.62, .18), (.5, .08, .03), "dark", 0)
    # outer face: plate rows each side of the white strap
    for s in (Matrix(), MIRROR_X):
        with K.at(s):
            for z0, z1, m in ((1.42, 2.18, "hull"), (2.18, 2.94, "hull"), (2.94, 3.7, "hull2"), (3.7, 4.78, "hull")):
                skin(K, lambda u, v: (u, 5.3, v), [(.34, z0 + .03), (1.11, z0 + .03), (1.11, z1 - .03), (.34, z1 - .03)], m, t=.07, b=.03, d=.04, grid=0, up=(0, 1, 0))
            K.box((.7, 5.38, 4.45), (.4, .04, .09), "dark", .01)
            K.box((.95, 5.38, 2.55), (.1, .05, .34), "dark", .01)
    # sloped head with the round intake
    d = Vector((0, 1.5, .94)).normalized()
    Sh = plane((0, 3.72, 3.92), (1, 0, 0), d)
    skin(K, Sh, [(-.8, .02), (.8, .02), (1.13, 1.74), (-1.13, 1.74)], "hull", t=.09, b=.04, d=.05, grid=0)
    with K.at(Matrix.Translation(Sh(0, .74)), rx(degrees(atan2(d.z, d.y)))):
        K.revolve([(.5, .06, "dark"), (.5, .14, "dark"), (.44, .17, "steel"), (.38, .16, "steel"), (.34, .1, "dark"), (.26, .1, "steel"), (.18, .17, "steel"), (.02, .19, "steel")], "dark", 24, sx=.88, sy=1.15)
        for s in (-1, 1):
            K.box((s * .66, -.38, .11), (.16, .22, .05), "hull2", .02)
    # white strap over the head and down the face
    sec = [(-.29, 0), (.29, 0), (.29, .1), (.22, .16), (-.22, .16), (-.29, .1)]
    n = Vector((0, -.94, 1.5)).normalized()
    path = [Sh(0, 1.02) + n * .06, Sh(0, 1.5) + n * .08, Vector((0, 5.2, 4.98)), Vector((0, 5.33, 4.9)), Vector((0, 5.4, 4.74)), Vector((0, 5.4, 4.3))]
    L = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        nn = Vector((0, -t.z, t.y))
        L.append([p + Vector((x, 0, 0)) + nn * h for x, h in sec])
    K.loft(L, "white")
    K.box((0, 5.36, 2.86), (.52, .16, 3.1), "dark", .02)
    for i in range(4):
        K.box((0, 5.42, 3.86 - i * .74), (.58, .2, .69), "white", .05)
    # foot
    ft = [(-1.3, 5.2), (1.3, 5.2), (1.33, 5.4), (.76, 5.9), (-.76, 5.9), (-1.33, 5.4)]
    K.prism(ft, .2, .96, "hull", .06)
    K.prism(ft, .96, 1.38, "hull", .05, top=.86)
    with K.at(T(0, 5.92, .58), FRONT, ry(180)):
        vent(K, .62, .3, 3, "hull2", "dark", "dark", depth=.05)
    for s in (-1, 1):
        with K.at(T(s * 1.08, 5.66, .58), rz(-s * 41), FRONT, ry(180)):
            K.box((0, 0, 0), (.4, .4, .05), "hull2", .02)
    # inner face: collar plate and ducts to the core
    skin(K, lambda u, v: (u, 3.72, v), [(-.74, 3.14), (.74, 3.14), (.74, 3.84), (-.74, 3.84)], "hull", t=.07, b=.03, d=.04, grid=0, up=(0, -1, 0))
    for s in (-1, 1):
        x = s * .39
        hose(K, [(x, 3.85, 2.72), (x, 3.3, 2.6), (x, 2.75, 2.12), (x * .95, 2.2, 1.86)], .34)
        K.ring((x, 3.64, 2.7), .37, .07, "steel", (0, 1, -.1), 16, 6)
        K.tube([(x * 1.4, 3.8, 1.5), (x * 1.4, 3.1, 1.45), (x * 1.3, 2.2, 1.2)], .15, "steel", 8, 6)
    K.box((0, 3.6, 1.7), (1.5, .3, .5), "dark", .05)


for a in (25.5, -25.5, 180 + 25.5, 180 - 25.5):
    with K.at(rz(a)):
        tower()

count(K, "towers")
# ---- spire on the +x wing --------------------------------------------------------------------------------------------------
def sect(z, x0, x1, hy, r=.16, e=0.0):
    """Rounded section; e lifts the +x side (slanted top)."""
    p = rounded(rect(x1 - x0, 2 * hy, (x0 + x1) / 2, 0), r, 3)
    return [(q[0], q[1], z + e * (q[0] - x0) / (x1 - x0)) for q in p]


zb = W(3.4, 0)[2]
fr = [(2.3, -.62), (2.75, -.72), (4.1, -.6), (4.3, -.35), (4.3, .35), (4.1, .6), (2.75, .72), (2.3, .62)]
K.plate(fr, [(0, zb - .3, "hull"), (0, zb + .16, "hull"), (.05, zb + .22, "hull"), (.16, zb + .22, "hull"), (.19, zb + .08, "dark"), (.3, zb + .08, "dark")], .08, 2)
K.box((3.42, 0, zb + .5), (.98, .5, 1.1), "dark", .05)
for i in range(5):
    K.box((3.42, 0, zb + .25 + i * .17), (1.06, .58, .09), "steel" if i % 2 else "dark", .02)
ZS = [(3.02, 3.0, 3.95, .22), (3.2, 2.86, 4.15, .3), (3.6, 2.72, 4.4, .38), (4.2, 2.66, 4.5, .41), (5.0, 2.68, 4.47, .385), (5.8, 2.74, 4.38, .34), (6.5, 2.79, 4.28, .29), (6.86, 2.82, 4.22, .26)]
top = len(ZS) - 1
K.loft([sect(z, a, b, h, .15, .5 if i == top else (.3 if i == top - 1 else 0)) for i, (z, a, b, h) in enumerate(ZS)] + [sect(6.93, 2.88, 4.16, .2, .12, .5)], "hull")


def SY(x, z):
    for (a, _, _, h0), (b, _, _, h1) in zip(ZS, ZS[1:]):
        if z <= b:
            return h0 + (h1 - h0) * max((z - a) / (b - a), 0)
    return ZS[-1][3]


for s in (Matrix(), MIRROR_Y):
    with K.at(s):
        S = lambda u, v: (u, SY(u, v), v)
        o = [(2.95, 4.75), (4.28, 4.75), (4.16, 6.0), (4.08, 6.95), (2.95, 6.72)]
        skin(K, S, clip(o, (3.5, 5.6), (-.75, .66), GAP), "hull", t=.06, b=.03, d=.05, grid=(0, .4), up=(0, 1, 0))
        skin(K, S, clip(o, (3.5, 5.6), (.75, -.66), GAP), "hull", t=.06, b=.03, d=.05, grid=(0, .4), up=(0, 1, 0))
        skin(K, S, [(3.05, 3.32), (4.1, 3.32), (4.2, 3.62), (2.95, 3.62)], "hull2", t=.05, b=.02, d=.05, grid=0, up=(0, 1, 0))
        with K.at(T(3.72, SY(0, 5.15) + .06, 5.2), FRONT, ry(180)):
            emblem(K, .27, "white", .03, 20)
# clamps
for z in (3.86, 4.36):
    x0, x1, hy = 3.3, 4.72, .53
    K.loft([sect(z - .17, x0 + .04, x1 - .04, hy - .04, .14), sect(z - .13, x0, x1, hy, .14), sect(z + .13, x0, x1, hy, .14), sect(z + .17, x0 + .04, x1 - .04, hy - .04, .14)], "hull")
for z in (4.66, 3.42):
    K.loft([sect(q, 2.655, 4.51, h, .15) for q, h in ((z - .035, .4), (z - .03, .425), (z + .03, .425), (z + .035, .4))], "dark")
K.box((3.0, 0, 4.1), (.5, .92, .5), "dark", .05)
K.box((4.0, 0, 4.11), (1.2, .96, .12), "dark", .0)
# twin blades with the glowing coil
K.box((3.5, 0, 7.0), (1.0, .34, .5), "dark", .04, rot=ry(-19))
with K.at(T(3.12, 0, 6.8)):
    blade(K, .36, .1, 1.71, "white", .16, 4)
with K.at(T(3.86, 0, 7.05)):
    blade(K, .22, .1, 1.18, "white", .06, 2)
K.cyl((3.5, 0, 7.0), (3.56, 0, 7.95), .1, "blue", .08, 12)
for i in range(5):
    K.ring((3.51 + i * .012, 0, 7.18 + i * .17), .115, .035, "dark", n=12, ns=5)
count(K, "spire")
K.finish()
