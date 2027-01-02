"""Listening post, three tiers: post_base (all), post_cap (tier 1), post_guns (tier 2), post_rail (tier 3)."""
from common_tau import *

GP = .045


def rim(K, prof, a, b, mat, n=6):
    """Closed section (r, z) drawn round the z axis from angle a to b: one segment of a thick ring."""
    K.loft([[(r * cos(radians(a + (b - a) * i / n)), r * sin(radians(a + (b - a) * i / n)), z) for r, z in prof] for i in range(n + 1)], mat)


def toothed(r0, r1, a, b, n, m=3):
    """Outline from the middle whose arc jumps between two radii: the painted field edge of the old roofs."""
    o = []
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        o += arc(0, 0, r1 if i % 2 else r0, p + .3, q - .3, m)
    return o


def sept(K, r, mat="white", h=.018):
    """The old sign of the posts: ring, small ring at the top, the line running down from it. Local xy, +y up."""
    w = r * .11
    for cy, R, n in ((0, r - w, 24), (r * .4, r * .3, 14)):
        with K.at(T(0, cy, 0)):
            K.revolve([(R - w, -.01), (R + w, -.01), (R + w, h * .7), (R + w * .5, h), (R - w * .5, h), (R - w, h * .7), (R - w, -.01)], mat, n, caps=False)
    K.box((0, -r * .4, h * .3), (w * 1.7, r * .98, h * 1.2), mat, 0)


# ---- body ------------------------------------------------------------------------------------------------------------------
RB = lambda z: 1.44 - .0877 * (z - 1.02)
UU = 1.37                                                         # metres of u for one radian on the tower
du = lambda a: radians(a) * UU


def wall(off=0.0):
    return lambda u, v: ((RB(v) + off) * cos(u / UU), (RB(v) + off) * sin(u / UU), v)


def out(a):
    return (cos(radians(a)), sin(radians(a)), 0)


def leg_block(K, z0, z1, mat, g=0.0):
    """Slice of the outrigger (looks to -y) between two heights, chamfered all round."""
    lin = lambda P, z: next((a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(P, P[1:]) if z <= b[0] + 1e-6), P[-1][1])
    RO, RI, HW = [(-.56, 3.42), (.36, 3.42), (1.72, 2.74), (1.88, 2.6)], [(-.56, 2.33), (1.88, 2.24)], [(-.56, .425), (.3, .425), (1.88, .3)]

    def loop(z, i):
        ro, ri, w, c = lin(RO, z) - i + g, lin(RI, z) + i - g, lin(HW, z) - i + g, .05
        return [(-w + c, -ro, z), (w - c, -ro, z), (w, -ro + c, z), (w, -ri - c, z), (w - c, -ri, z), (-w + c, -ri, z), (-w, -ri - c, z), (-w, -ro + c, z)]
    b = .035
    zs = [z0 + b] + [z for z in (.36, 1.0, 1.72) if z0 + b < z < z1 - b] + [z1 - b]
    K.loft([loop(z0, b)] + [loop(z, 0) for z in zs] + [loop(z1, b)], mat)


def post_leg(K):
    """Arm and outrigger, drawn to the front (-y)."""
    # arm: ochre beam on a maroon block, bracket at the tower
    K.box((0, -1.95, 1.13), (.5, 1.1, .27), "hull", .045)
    K.box((0, -1.95, .64), (.42, 1.1, .74), "maroon", .02)
    K.box((0, -1.5, 1.12), (.68, .24, .4), "hull", .05)
    for s in (-1, 1):
        K.box((s * .215, -1.98, .66), (.04, .42, .42), "maroon", .015)
        for i in range(3):
            K.box((s * .24, -1.88 - i * .1, .66), (.03, .04, .3), "dark", 0)
    K.box((0, -2.02, 1.275), (.26, .3, .03), "hull2", .01)
    # leg: dark core, foot, middle, head
    leg_block(K, -.5, 1.8, "dark", -.03)
    leg_block(K, -.56, .0, "hull3")
    leg_block(K, .035, 1.27, "hull")
    leg_block(K, 1.305, 1.88, "hull")
    t = Vector((0, .68, 1.36)).normalized()
    n = Vector((0, -t.z, t.y))
    M = Matrix((Vector((1, 0, 0)), t, n)).transposed().to_4x4()
    at = lambda z: Vector((0, -(3.42 - .68 * (z - .36) / 1.36), z))
    with K.at(Matrix.Translation(at(.86)), M):
        lathe(K, [(.375, -.05), (.375, .035), (.355, .055), (.315, .055)], "maroon", 28)
        K.revolve([(.317, .0), (.316, .03), (.002, .032)], "dark", 28)
        with K.at(T(0, 0, .033)):
            sept(K, .295, "white", .022)
    # stepped plate on the head (the painted bracket of the old one)
    S = lambda u, v: at(1.3) + t * v + Vector((u, 0, 0))
    skin(K, S, [(-.2, .1), (-.1, .1), (-.1, .2), (.1, .2), (.1, .1), (.2, .1), (.2, .42), (-.2, .42)], "hull", t=.03, b=.012, d=.02, grid=0, up=n)
    # notch plate on the foot, vent
    S = lambda u, v: (u, -3.42, v)
    skin(K, S, [(-.36, -.02), (-.36, .24), (.36, .24), (.36, -.02), (.2, -.02), (.2, -.12), (-.2, -.12), (-.2, -.02)], "hull", t=.03, b=.012, d=.02, grid=0, up=(0, -1, 0))
    with K.at(T(0, -3.42, -.34), FRONT):
        vent(K, .44, .16, 3, "hull3", "dark", "dark", depth=.04)
    # maroon shield in a white frame on both flanks
    HW = lambda z: .425 - .125 * max(z - .3, 0) / 1.58
    for s in (-1, 1):
        S = lambda u, v: (s * HW(v), -u, v)
        up = (s, 0, 0)
        skin(K, S, [(2.4, .3), (2.98, .3), (2.72, 1.06), (2.4, 1.06)], "white", t=.018, b=.008, d=.02, grid=0, up=up)
        skin(K, S, [(2.445, .345), (2.92, .345), (2.69, 1.015), (2.445, 1.015)], "maroon", t=.034, b=.012, d=.02, grid=0, up=up)
        for i in range(3):
            K.box((s * (HW(1.55) + .0), -(2.36 + i * .1), 1.55), (.03, .045, .24), "dark", 0)
        K.box((s * .425, -2.9, -.28), (.03, .5, .05), "dark", 0)


def wedge(K):
    """Curved foot between the outriggers, drawn to the front."""
    L = []
    for z, r, w in ((-.52, 2.34, .43), (-.2, 2.33, .4), (.12, 2.24, .355), (.4, 2.06, .31), (.56, 1.93, .285), (.6, 1.87, .25)):
        L.append([(-w + .05, -r, z), (w - .05, -r, z), (w, -r + .06, z), (w, -1.5, z), (-w, -1.5, z), (-w, -r + .06, z)])
    K.loft(L, "hull3")
    R = lambda z: spline([(2.34, 0), (2.33, 0), (2.24, 0), (2.06, 0)], (z + .52) / .92)[0]
    S = lambda u, v: (u, -R(v), v)
    skin(K, S, [(-.27, -.4), (.27, -.4), (.2, .3), (-.2, .3)], "hull2", t=.035, b=.015, d=.03, grid=(0, .2), up=(0, -1, 0))
    for i in range(3):
        K.box((0, -R(-.28 + i * .1) - .035, -.28 + i * .1), (.22, .03, .045), "dark", 0)


def post_base(K, tier=1):
    # ---- drum: lower wall, sloped shoulder, waist, upper ring, all of eight pieces on a dark core
    K.revolve([(1.7, -.56), (1.7, -.02), (1.4, .24), (1.36, .66), (1.6, .72), (1.66, 1.02), (1.3, 1.06)], "dark", 40)
    low = [(1.6, -.56), (1.75, -.56), (1.75, -.06), (1.7, .0), (1.45, .27), (1.36, .27), (1.36, .1), (1.6, -.1)]
    ring = [(1.45, .66), (1.58, .66), (1.76, .77), (1.77, .98), (1.73, 1.04), (1.62, 1.08), (1.45, 1.08)]
    for i in range(8):
        a = 45 * i
        rim(K, low, a + .9, a + 44.1, "maroon")
        rim(K, ring, a + 23.4, a + 66.6, "maroon")
        with K.at(rz(a + 22.5)):                                  # free wall between wedge and outrigger
            for z in (-.42, -.3, -.18):
                K.box((1.745, 0, z), (.05, .5, .05), "dark", 0)
            K.box((1.42, 0, .47), (.12, .34, .22), "dark", .02)
            K.box((1.48, 0, .47), (.04, .24, .05), "steel", 0)
        if i % 2 == 0:
            with K.at(rz(a)):                                     # raised field on the ring
                rim(K, [(1.7, .82), (1.8, .82), (1.8, .95), (1.7, .95)], -13, 13, "maroon", 4)
    for q in range(4):
        with K.at(rz(45 + 90 * q)):
            post_leg(K)
        with K.at(rz(90 * q)):
            wedge(K)

    # ---- tower
    K.revolve([(1.4, .98), (1.36, 1.3), (1.23, 2.7), (1.2, 2.76), (1.16, 3.1)], "dark", 40)
    for q in range(4):
        m = 45 + 90 * q                                           # shells run from seam to seam
        a0, a1 = du(m - 45) + GP / 2, du(m + 45) - GP / 2
        o = [(a0 + .33, 1.05), (a1 - .33, 1.05), (a1 - .33, 1.3), (a1 - .2, 1.44), (a1, 1.44), (a1, 2.52), (a1 - .2, 2.52), (a1 - .2, 2.7),
             (a0 + .2, 2.7), (a0 + .2, 2.52), (a0, 2.52), (a0, 1.44), (a0 + .2, 1.44), (a0 + .33, 1.3)]
        skin(K, wall(-.04), o, "hull", t=.045, b=.018, d=.04, grid=(.24, 0), up=out(m))
        for s in (-1, 1):                                         # raised lines beside the shield
            skin(K, wall(), rect(.05, .5, du(m) + s * .5, 2.0), "hull2", t=.016, b=.006, d=.02, grid=0, up=out(m))
        # shield: long plate that bends over the collar, U-shaped lower part
        sh = lambda u, v: Vector((*(Vector(out(m)[:2]) * (RB(v) + .02 - .3 * max(v - 3.12, 0) - .06 * max(v - 2.9, 0)) + Vector((-sin(radians(m)), cos(radians(m)))) * u), v))
        skin(K, sh, [(-.34, 2.23), (.34, 2.23), (.3, 3.27), (-.3, 3.27)], "hull", t=.12, b=.03, d=.1, grid=(0, .3), up=out(m))
        skin(K, sh, [(-.37, 1.8), (.37, 1.8), (.352, 2.19), (.19, 2.19), (.19, 1.96), (-.19, 1.96), (-.19, 2.19), (-.352, 2.19)], "hull", t=.12, b=.025, d=.1, grid=0, up=out(m))
        skin(K, sh, [(-.15, 2.0), (.15, 2.0), (.15, 2.27), (-.15, 2.27)], "hull2", t=.085, b=.015, d=.06, grid=0, up=out(m))
        skin(K, sh, [(-.05, 2.45), (.05, 2.45), (.05, 2.95), (-.05, 2.95)], "hull2", t=.135, b=.008, d=.02, grid=0, up=out(m))
        # seam: tab above, patch below
        c = 90 * q
        skin(K, wall(-.02), rect(.34, .2, du(c), 2.63), "maroon", t=.055, b=.015, d=.04, grid=(.17, 0), up=out(c))
        skin(K, wall(-.02), [(du(c) - .29, 1.06), (du(c) + .29, 1.06), (du(c) + .29, 1.29), (du(c) + .17, 1.4), (du(c) - .17, 1.4), (du(c) - .29, 1.29)], "maroon", t=.05, b=.015, d=.04, grid=(.2, 0), up=out(c))
        with K.at(rz(c + 90)):                                    # now -y is outwards
            if q % 2:                                             # front and back: hatch with a slit
                with K.at(T(0, -RB(1.2) - .04, 1.21), FRONT):
                    K.box((0, 0, 0), (.44, .24, .16), "maroon", .025)
                    K.box((0, 0, .075), (.32, .11, .03), "dark", .01)
                    K.box((0, 0, .09), (.24, .035, .012), "cyan", 0)
            else:                                                 # sides: two ribbed ducts into the deck
                for s in (-1, 1):
                    with K.at(rz(s * 23)):
                        K.tube([(0, -1.42, 1.74), (0, -1.53, 1.62), (0, -1.6, 1.42), (0, -1.6, 1.2), (0, -1.55, 1.04)], [.11] + [.14, .112] * 6 + [.13], "maroon", 10, 13)
                        S = lambda u, v: (u, -RB(v), v)
                        skin(K, S, [(-.19, 1.6), (.19, 1.6), (.19, 1.84), (0, 2.03), (-.19, 1.84)], "hull", t=.17, b=.05, d=.05, grid=0, up=(0, -1, 0))
                        K.box((0, -1.55, 1.08), (.3, .28, .06), "dark", .012)
    # collar
    co = [(1.14, 2.73), (1.3, 2.73), (1.315, 2.76), (1.3, 2.85), (1.27, 2.87), (1.275, 2.93), (1.27, 3.07), (1.21, 3.13), (1.1, 3.13)]
    for i in range(8):
        rim(K, co, 45 * i + 1, 45 * i + 44, "maroon", 5)
    if tier == 1:
        post_cap(K)
    count(K, "post")


def post_cap(K):
    K.revolve([(1.16, 3.0), (1.12, 3.12), (1.0, 3.14), (.9, 3.2)], "dark", 36)
    lip = [(.78, 3.12), (.97, 3.14), (.98, 3.2), (.93, 3.25), (.78, 3.26)]
    for i in range(4):
        rim(K, lip, 90 * i + 46.2, 90 * i + 133.8, "maroon", 9)
    S = lambda x, y: (x, y, 3.43 - .21 * (x * x + y * y) / .8)
    K.revolve([(.86, 3.15), (.85, 3.2), (.6, 3.32), (.3, 3.4), (.01, 3.42)], "dark", 32)
    for a in range(0, 360, 90):
        skin(K, S, sector(.6, .9, a, a + 90, .03, 9), "maroon", t=.02, b=.01, d=.04, grid=.3)
    for a in (0, 180):                                            # ochre crown in two halves with a toothed edge
        skin(K, S, clip(toothed(.8, .7, a, a + 180, 7), (0, 0), (0, 1 if a == 0 else -1), .03), "hull", t=.05, b=.014, d=.05, grid=.25)
    K.revolve([(.17, 3.42), (.17, 3.49), (.15, 3.505), (.12, 3.505), (.12, 3.6), (.1, 3.62)], "hull2", 6)
    for i in range(4):
        with K.at(rz(90 * i + 22)):
            K.box((.46, 0, 3.425), (.16, .07, .03), "dark", .0, rot=ry(14))


# ---- the turning head ----------------------------------------------------------------------------------------------------------
def lamp(K, r, kind="red", mat="maroon", d=.3):
    """Five-sided housing on the local xy plane with a red eye, or a white disc cut by a line."""
    o = ngon(5, r, 90)
    K.prism(o, -d, 0, mat, .025)
    K.prism(ngon(5, r * .82, 90), -.01, .03, mat, .012)
    if kind == "red":
        with K.at(T(0, -r * .02, .03)):
            lathe(K, [(r * .5, -.01), (r * .5, .02), (r * .42, .03), (r * .36, .02)], "steel", 14)
            K.revolve([(r * .38, -.005), (r * .37, .014), (r * .2, .028), (.002, .032)], "red", 14)
    else:
        with K.at(T(0, -r * .02, .03)):
            K.revolve([(r * .48, -.01), (r * .47, .015), (r * .42, .022), (.002, .022)], "white", 16)
            K.box((0, 0, .022), (r * .12, r * .8, .012), "dark", 0, rot=rz(-35))


def side_at(a, r, z):
    """Frame at angle a (0 = +x), radius r: local x along the wall, y up, z outwards."""
    return rz(a + 90) @ T(0, -r, z) @ FRONT


def neck(K, z0, z1, r0, r1):
    zm = lambda k: z0 + (z1 - z0) * k
    K.revolve([(.7, z0 - .08), (1.02, z0 - .06), (1.04, z0 + .02), (r0 - .05, z0 + .04), (r1 - .05, z1), (.3, z1)], "dark", 32)
    R = lambda z: r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    for i in range(8):
        a = 45 * i + 22.5
        S = lambda u, v: ((R(v) - .03) * cos(u), (R(v) - .03) * sin(u), v)
        S1 = lambda u, v: S(u / .95, v)
        h = radians(20.5) * .95
        c = radians(a) * .95
        skin(K, S1, [(c - h, zm(.14)), (c + h, zm(.14)), (c + h, zm(.9)), (c - h, zm(.9))], "hull2", t=.035, b=.012, d=.03, grid=(.2, 0), up=out(a))
        for k in (-1, 0, 1):
            p = S(radians(a + k * 6), zm(.52))
            K.box(p, (.05, .05, (z1 - z0) * .36), "dark", 0, rot=rz(a + k * 6))


def rifle_on(K, side):
    """Plasma rifle of the post, on the pitch bone; its bracket turns with the head."""
    s = 1 if side == "l" else -1
    with K.on("bone_horizontal_aim"):
        K.box((s * 1.02, .02, 3.42), (.5, .3, .16), "dark", .03)
        K.cyl((s * 1.12, .02, 3.42), (s * 1.24, .02, 3.42), .13, "steel", n=16, bevel=.02)
    with K.on("bone_upgrade_01_vertical"):
        with K.at(T(s * 1.405, .32, 3.28), scale(1.2, 1.38, 1.2)):
            rifle_housing(K, s)
    with K.on(f"upgrade_01_{side}gun_barrel"):
        with K.at(T(s * 1.405, .32, 3.28), scale(1.2, 1.38, 1.2)):
            rifle_barrel(K)


def post_guns(K):
    """Tier 2: disc roof and two plasma rifles."""
    with K.on("bone_horizontal_aim"):
        neck(K, 3.2, 3.64, .98, .86)
        # disc: dark underside and rim, roof of separate plates
        K.revolve([(.8, 3.6), (1.42, 3.62), (1.47, 3.68), (1.46, 3.8), (1.1, 3.93), (.6, 4.02), (.01, 4.05)], "dark", 48)
        edge = [(1.36, 3.62), (1.5, 3.62), (1.54, 3.66), (1.54, 3.76), (1.5, 3.82), (1.36, 3.85)]
        S = lambda x, y: (x, y, 4.05 - .24 * (x * x + y * y) / 2.25)
        ang = [(-62, -20, "maroon"), (-20, 40, "maroon"), (40, 140, "hull2"), (140, 200, "maroon"), (200, 242, "maroon"), (242, 298, "hull")]
        for a, b, m in ang:
            rim(K, edge, a + .9, b - .9, "hull2" if m != "maroon" else "dark", max(4, int((b - a) / 8)))
        skin(K, S, sector(1.06, 1.36, 242, 298, .04, 10), "hull", t=.055, b=.02, d=.05, grid=.35)
        for a, b in ((-62, -20), (200, 242)):
            skin(K, S, sector(1.06, 1.36, a, b, .04, 8), "maroon", t=.035, b=.014, d=.05, grid=.35)
        for a, b in ((-20, 40), (140, 200)):
            skin(K, S, sector(1.06, 1.36, a, b, .04, 10), "maroon", t=.035, b=.014, d=.05, grid=.35)
        for i in range(8):                                        # pale tiles at the back
            skin(K, S, sector(1.1, 1.36, 42 + 12 * i, 54 + 12 * i, .035, 3), "white" if i % 2 else "hull", t=.045, b=.014, d=.05, grid=0)
        for a, b, r in ((40, 140, 1.06), (-62, 40, 1.02), (140, 242, 1.02), (242, 298, 1.02)):
            skin(K, S, sector(.42, r, a, b, .035, 9), "hull", t=.05, b=.016, d=.05, grid=.32)
        skin(K, S, arc(0, 0, .39, 0, 345, 23), "hull", t=.055, b=.016, d=.05, grid=.4)
        for a in (90, 270):
            with K.at(rz(a), T(.74, 0, S(.74, 0)[2] + .05), ry(9)):
                skin(K, FLAT, [(-.16, -.2), (.16, -.14), (.16, .14), (-.16, .2)], "hull2", t=.02, b=.008, d=.02, grid=0)
                for i in range(3):
                    K.box((-.08 + i * .08, 0, .02), (.03, .18, .02), "dark", 0)
        # knob, two slots
        K.revolve([(.22, 4.05), (.22, 4.13), (.19, 4.15), (.165, 4.15), (.165, 4.225), (.14, 4.25), (.002, 4.25)], "hull2", 6)
        for s in (-1, 1):
            K.box((s * .53, 0, 4.08), (.17, .32, .1), "hull2", .025)
            K.box((s * .53, 0, 4.12), (.1, .24, .08), "dark", .02)
        for a, kind, m in ((270, "red", "maroon"), (90, "red", "maroon"), (0, "cut", "hull"), (180, "cut", "hull")):
            with K.at(side_at(a, 1.62, 3.58)):
                lamp(K, .175, kind, m, .5)
    for side in "lr":
        rifle_on(K, side)
    count(K, "head")


def railgun(K):
    """Long rail cannon at the right (+x) of the tier 3 head; its muzzle at y = -2.87."""
    P = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))        # (a, b, c) -> (a, c, b): section in xz, pulled along y
    sec = lambda x0, x1, z0, z1, c=.07: [(x0 + c, z0), (x1 - c, z0), (x1, z0 + c), (x1, z1 - c), (x1 - c, z1), (x0 + c, z1), (x0, z1 - c), (x0, z0 + c)]
    with K.at(P):
        K.prism(sec(1.2, 1.94, 3.46, 3.74), -2.3, .2, "dark", .02)
        # breech
        K.prism(sec(1.04, 2.13, 3.4, 3.84), .1, 1.86, "dark", .03)
        K.prism(sec(1.12, 2.05, 3.46, 3.78), 1.8, 1.95, "steel", .03)
        # barrel sleeves
        K.prism(sec(1.13, 2.01, 3.44, 3.76), -.52, .02, "steel", .025)
        K.prism(sec(1.13, 2.01, 3.44, 3.76), -1.26, -.57, "steel", .025)
        K.prism(sec(1.06, 2.07, 3.41, 3.78), -1.78, -1.36, "steel", .03)
        # head: outer skin, then the slot as a part of its own
        o = lambda i, y: [(x, y, z) for x, z in sec(.98 + i, 2.13 - i, 3.38 + i, 3.8 - i)]
    K.loft([o(.03, -1.86), o(0, -1.89), o(0, -2.84), o(.03, -2.87), o(.075, -2.87)], "steel", caps=(True, False))
    K.loft([o(.0755, -2.869), o(.085, -2.866), o(.095, -2.6)], "dark", caps=(False, True))
    for s in (-1, 1):                                             # rails and light inside the slot
        K.box((1.555 + s * .3, -2.72, 3.59), (.14, .26, .2), "steel", .015)
    K.box((1.555, -2.64, 3.59), (.36, .1, .06), "cyan", 0)
    for x in (1.09, 2.02):                                        # light in the gaps of the barrel
        K.box((x, -.62, 3.6), (.05, 1.2, .05), "cyan", 0)
    TOP = lambda z: (lambda u, v: (u, v, z))
    skin(K, TOP(3.84), [(1.16, .22), (1.98, .22), (1.98, 1.1), (1.84, 1.24), (1.84, 1.66), (1.16, 1.66)], "steel", t=.05, b=.02, d=.03, grid=0)
    skin(K, TOP(3.89), [(1.3, .34), (1.72, .34), (1.72, .92), (1.3, .92)], "dark", t=.02, b=.008, d=.02, grid=0)
    for i in range(4):
        K.box((2.0, 1.34 + i * .1, 3.85), (.2, .05, .06), "dark", 0)
    skin(K, TOP(3.76), [(1.72, -1.14), (1.94, -1.14), (1.94, -.7), (1.72, -.62)], "steel", t=.03, b=.01, d=.02, grid=0)
    skin(K, TOP(3.76), [(1.2, -.46), (1.62, -.46), (1.62, -.06), (1.2, -.06)], "dark", t=.02, b=.008, d=.02, grid=0)
    skin(K, TOP(3.8), [(1.3, -2.55), (1.81, -2.55), (1.81, -2.05), (1.3, -2.05)], "dark", t=.012, b=0, d=.02, grid=0)
    for i in range(2):
        for j in range(3):
            K.box((1.455 + i * .2, -2.15 - j * .15, 3.81), (.09, .11, .04), "white", 0)
    # flanks of the breech: vents and louvres
    for s, x in ((1, 2.13), (-1, 1.04)):
        with K.at(T(x, 1.1, 3.62), rz(90 * s), FRONT):
            vent(K, .7, .26, 5, "steel", "steel", "dark", depth=.05)
    # rear: exhaust, handle, looped feed
    with K.at(T(1.585, 1.95, 3.62), rz(180), FRONT):
        vent(K, .6, .22, 4, "dark", "steel", "dark", depth=.04)
    for y in (.44, 1.03):
        K.box((2.34, y, 3.68), (.5, .08, .1), "steel", .015)
    K.box((2.57, .735, 3.68), (.09, .7, .13), "steel", .025)
    hose(K, [(1.3, 1.86, 3.5), (1.28, 2.06, 3.1), (1.48, 2.14, 2.5), (1.8, 2.16, 2.27), (2.08, 2.12, 2.6), (2.1, 2.02, 3.1), (2.0, 1.84, 3.5)], .07, "rubber", 16, 8, 1.2)
    # trunnion below, whip antenna
    K.box((1.56, .3, 3.36), (.6, .5, .14), "dark", .03)
    K.cyl((1.95, 1.72, 3.8), (1.95, 1.72, 3.98), .075, "steel", n=10, bevel=.015)
    K.tube([(1.95, 1.72, 3.95), (1.955, 1.72, 4.6), (1.96, 1.72, 5.41)], [.04, .03, .01], "hull2", 8, 6)


def post_rail(K):
    """Tier 3: bigger armoured roof, one plasma rifle, the railgun."""
    with K.on("bone_horizontal_aim"):
        neck(K, 3.2, 3.62, 1.02, .96)
        # lower ring
        K.revolve([(.8, 3.52), (1.4, 3.5), (1.42, 3.7)], "dark", 40)
        for a, b, m in ((-60, 60, "hull3"), (60, 180, "dark"), (180, 300, "hull3")):
            rim(K, [(1.3, 3.46), (1.5, 3.46), (1.56, 3.5), (1.56, 3.6), (1.5, 3.66), (1.3, 3.66)], a + .9, b - .9, m, 14)
        # roof
        S = lambda x, y: (x, y, 4.36 - .32 * ((x * x + y * y) / 2.25) ** 1.15)
        K.revolve([(1.3, 3.64), (1.5, 3.7), (1.6, 3.78), (1.58, 3.95), (1.4, 4.03), (.9, 4.22), (.4, 4.32), (.01, 4.35)], "dark", 48)
        edge = [(1.42, 3.68), (1.56, 3.7), (1.66, 3.8), (1.67, 3.9), (1.62, 4.0), (1.42, 4.07)]
        for i in range(8):
            rim(K, edge, 45 * i + .8, 45 * i + 44.2, "maroon", 6)
        for i in range(4):
            skin(K, S, sector(1.0, 1.44, 180 + 45 * i, 225 + 45 * i, .03, 6), "maroon", t=.022, b=.012, d=.05, grid=.3)
        for a, b in ((180, 270), (270, 360)):                     # ochre front field with a toothed edge
            f = clip(toothed(1.27, 1.12, a, b, 5, 4) + [(0, 0)], (0, -.03), (0, -1), 0)
            skin(K, S, clip(f, (0, 0), (-1 if a == 180 else 1, 0), .035), "hull", t=.055, b=.016, d=.05, grid=.32)
        for a in (222, 318):                                      # hatch in either half
            with K.at(rz(a), T(.78, 0, S(.78, 0)[2] + .055), ry(13)):
                skin(K, FLAT, [(-.2, -.17), (.2, -.22), (.2, .22), (-.2, .17)], "hull2", t=.02, b=.01, d=.02, grid=0)
                K.box((.08, 0, .02), (.04, .28, .02), "dark", 0)
        for a, b in ((0, 38), (142, 180)):
            skin(K, S, sector(1.0, 1.44, a, b, .03, 6), "maroon", t=.03, b=.012, d=.05, grid=.3)
        # armour slab over the back half
        slab = [(-1.0, .02), (1.0, .02), (1.0, 1.22), (.82, 1.36), (.6, 1.5), (-.6, 1.5), (-.82, 1.36), (-1.0, 1.22)]
        SL = lambda x, y: (x, y, S(x * .75, y)[2] + .02)
        skin(K, SL, slab, "hull", t=.12, b=.04, d=.16, grid=.4)
        SU = lambda x, y: (x, y, SL(x, y)[2] + .12)
        skin(K, SU, [(-.38, .78), (.38, .78), (.38, 1.34), (.2, 1.34), (.2, 1.24), (-.2, 1.24), (-.2, 1.34), (-.38, 1.34)], "hull", t=.03, b=.012, d=.03, grid=.3)
        for i in range(3):
            p = SU((i - 1) * .1, .98)
            K.box((p[0], p[1], p[2] + .03), (.045, .28, .04), "dark", 0, rot=rx(-12))
        for s in (-1, 1):
            skin(K, SU, [(s * .5, .2), (s * .9, .2), (s * .9, .5), (s * .66, .5), (s * .5, .4)], "hull2", t=.025, b=.01, d=.02, grid=.3)
            # fins
            with K.at(T(s * .8, 0, 0), SIDE):
                z = SU(.8, .9)[2]
                K.prism([(.72, z - .06), (1.24, z - .16), (1.2, 4.6), (1.13, 4.67), (1.05, 4.66)], -.09, .09, "hull", .025)
            for i in range(3):
                K.box((s * .8, .92 + i * .06, 4.3 + i * .09), (.12, .06, .035), "dark", 0, rot=rx(48))
        # knob on the edge of the slab
        with K.at(T(0, 0, 4.38)):
            K.revolve([(.21, 0), (.21, .1), (.18, .13), (.12, .13), (.1, .1), (.002, .1)], "hull2", 5, start=-90)
            K.revolve([(.09, .09), (.08, .125), (.002, .13)], "dark", 10)
        for x, y in ((.38, -1.18), (.6, -1.08)):                  # two sensors in the front right
            with K.at(T(x, y, S(x, y)[2] + .04), rx(13)):
                lens(K, .075, "hull", "cyan", 12, .035)
        # lamps: upper row at the roof, lower row at the neck
        for a in (0, 90, 180, 270):
            with K.at(side_at(a, 1.86, 3.85)):
                lamp(K, .17, "red", "maroon", .4)
            if a != 0:
                with K.at(side_at(a, 1.62, 3.56)):
                    lamp(K, .15, "cut" if a == 180 else "red", "hull" if a == 180 else "maroon", .5)
        K.box((1.12, .3, 3.4), (.4, .5, .2), "dark", .03)
    rifle_on(K, "r")
    with K.on("bone_upgrade_02_vertical"):
        railgun(K)
    count(K, "head")
