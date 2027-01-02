"""T'au beacon: drum on four arched legs, two tall shell slabs with folded antenna arms between them, mast on top."""
from common_tau import *

K = Kit("tau", "bld_beacon")


def soot(n, l, col):
    """Brown soot that gathers in a wide band round every recess, broken up by clouds."""
    ao, no, co = n.new("ShaderNodeAmbientOcclusion"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeTexCoord")
    ao.inputs["Distance"].default_value, ao.samples = 1.5, 16
    no.inputs["Scale"].default_value, no.inputs["Detail"].default_value = .9, 5
    l.new(co.outputs["Object"], no.inputs["Vector"])
    f = []
    for src, v in ((ao.outputs["AO"], (.4, .95, .62, 0)), (no.outputs[0], (.36, .6, .45, 1))):
        r = n.new("ShaderNodeMapRange")
        for i, x in enumerate(v):
            r.inputs[i + 1].default_value = x
        l.new(src, r.inputs[0])
        f.append(r.outputs[0])
    m, x = n.new("ShaderNodeMath"), n.new("ShaderNodeMix")
    m.operation = "MULTIPLY"
    l.new(f[0], m.inputs[0]); l.new(f[1], m.inputs[1])
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    l.new(m.outputs[0], x.inputs[0]); l.new(col, x.inputs[6])
    x.inputs[7].default_value = (.33, .2, .1, 1)
    return x.outputs[2]


plain = K.mat
K.mat = lambda name, base, **kw: plain(name, base, **{**kw, **(dict(dirt=.8, wear=1.15, extra=soot) if name in ("hull", "hull2", "cream") else {})})
K.mat("soot", (78, 49, 26), low=(62, 38, 20), high=(140, 96, 54), rough=.6, bump=.06, scale=.6, dirt=.8, wear=.8)
mats(K, (170, 122, 64), scale=2.4, white=(166, 166, 164), blue=(40, 60, 200), cyan=(92, 120, 246), glow=.8)
G = .085


def pane(S, q, mat, e=.05, t=.06, b=.035, d=.2, grid=.5, up=(0, 0, 1)):
    """Plate in two steps: a soot-brown foot that goes deep into the seam, the clean plate on it, drawn in by e."""
    q = tidy(q)
    skin(K, S, q, "soot", t=t * .3, b=.012, d=d, grid=grid, up=up)
    skin(K, S, inset(q, e), mat, t=t, b=b, d=.02, grid=grid, up=up)


def frame_ring(o, w, z0, z1, mat, b=.05):
    """Raised frame along the outline o, w wide, open in the middle."""
    o = tidy(o)
    K.loft([[(x, y, z) for x, y in (inset(o, i) if i else o)] for i, z in ((.03, z0), (0, z0 + .03), (0, z1 - b), (b, z1), (w - b, z1), (w, z1 - b), (w, z0), (.03, z0))], mat, caps=(False, False))

CY = -.18                                                        # middle of the drum in y

# ---- drum: four bowed faces with notched corners ------------------------------------------------------------------------------------
HX, HY = 3.6, 3.17


def face(side, prof, x0=0.0):
    """Surface of one side: u in metres along it (at full size), v along the profile [(v, scale, z)]."""
    ns = side in "NS"
    w = 2.74 if ns else 1.72
    sg = -1 if side in "SW" else 1

    def S(u, v):
        k, z = lin([(p[0], p[1]) for p in prof], v), lin([(p[0], p[2]) for p in prof], v)
        d = (HY - .64 * (u / w) ** 2) if ns else (HX - .2 * (u / w) ** 2)
        return (u * k, CY + sg * d * k, z) if ns else (sg * d * k, CY + u * k, z)
    return S, w, ((0, sg, .4) if ns else (sg, 0, .4))


def corner(k0, k1, z0, z1, mat, b=.05):
    for sx in (1, -1):
        for sy in (1, -1):
            o = [(3.4, 1.66), (3.02, 1.95), (2.72, 2.5), (2.3, 2.2), (2.85, 1.5)]
            K.loft([[(sx * x * (k - e), CY + sy * y * (k - e), z) for x, y in o] for k, z, e in ((k0, z0, .015), (k0, z0 + b, 0), (k1, z1 - b, 0), (k1, z1, .015))], mat)


o8 = [(sx * x, CY + sy * y) for sx, sy, r in ((1, 1, 1), (-1, 1, -1), (-1, -1, 1), (1, -1, -1)) for x, y in [(3.38, 1.6), (2.98, 1.88), (2.66, 2.42), (1.4, 2.95)][::r]]
at = lambda k, z: [(x * k, CY + (y - CY) * k, z) for x, y in o8]
K.loft([at(.86, -.63), at(.94, -.3), at(.94, 3.5), at(.8, 4.0), at(.8, 4.4), at(.69, 4.45), at(.69, 5.2)], "soot")
for side in "NSEW":
    # wall rows, shoulder, second step, collar
    S, w, up = face(side, [(-1, .93, -.62), (-.3, 1, -.3), (3.62, 1, 3.62)])
    for z0, z1, m in ((-.92, -.13, "hull3"), (-.01, 1.69, "hull2"), (1.81, 3.05, "hull"), (3.17, 3.5, "hull2")):
        cuts = [-w, -w * .42, w * .42, w] if side in "NS" else [-w, 0, w]
        for a, b in zip(cuts, cuts[1:]):
            if abs(a + b) < .01 and z1 < 3:                       # behind the legs
                continue
            pane(S, rect(b - a - G, z1 - z0, (a + b) / 2, (z0 + z1) / 2), m, t=.07, d=.26, grid=(.7, 0) if z0 > -.5 else (.7, .4), up=up)
    S2, _, up = face(side, [(0, 1.02, 3.62), (.75, .87, 4.16)])
    for a, b in ((-w, 0), (0, w)):
        pane(S2, rect(b - a - G, .7, (a + b) / 2, .36), "hull", t=.07, d=.26, grid=(.8, 0), up=(0, 0, 1))
    S3, _, up = face(side, [(0, .86, 4.1), (1, .86, 5.1)])
    pane(S3, rect(2 * w - G, .5, 0, .37), "hull2", t=.07, d=.4, grid=(.8, 0), up=up)
    S4, _, up = face(side, [(0, .755, 4.7), (2, .755, 6.7)])
    cuts = [-w, -w * .36, w * .36, w] if side in "NS" else [-w, w]
    for a, b in zip(cuts, cuts[1:]):
        if a < 0 < b:                                             # behind each foot: deep dark pocket with ribs
            h = min(b, .98)
            for u0, u1 in ((a, -h), (h, b)):
                if u1 - u0 > .2:
                    pane(S4, rect(u1 - u0 - .07, 1.08, (u0 + u1) / 2, .8), "hull", d=.2, grid=(.7, 0), up=up)
            skin(K, S4, rect(2 * h - .07, .3, 0, 1.19), "hull", t=.06, b=.03, d=.2, grid=(.7, 0), up=up)
            for i in range(5):
                skin(K, S4, rect(.13, .74, (i - 2) * h * .4, .63), "soot", t=-.02, b=.015, d=.14, grid=0, up=up)
            continue
        pane(S4, rect(b - a - .07, 1.08, (a + b) / 2, .8), "hull", d=.2, grid=(.7, 0), up=up)
    if side in "NS":
        for s in (-1, 1):
            p = Vector(S((s * 1.75), 2.5)) + Vector((0, .1 if side == "N" else -.1, 0))
            K.box(p, (.62, .1, .14), "dark", .02, rot=rz(s * (-12 if side == "N" else 12)))
            q = Vector(S((s * 2.0), .75))
            for i in range(3):
                K.box(q + Vector((0, .08 if side == "N" else -.08, .3 - i * .2)), (.7, .08, .08), "dark", 0, rot=rz(s * (-15 if side == "N" else 15)))
corner(1.0, 1.0, -.1, 1.69, "hull2")
corner(1.0, 1.0, 1.81, 3.5, "hull")
corner(1.02, .89, 3.62, 4.1, "hull", .02)
corner(.89, .89, 4.22, 4.74, "hull2")
corner(.775, .775, 4.9, 6.1, "hull")
corner(.97, .97, -.1, 3.6, "soot")
corner(.86, .86, 3.9, 4.8, "soot")
corner(.745, .745, 4.6, 6.0, "soot")
# rolled lip of the collar and its dark well
o = [(3.4, 1.66), (3.02, 1.95), (2.72, 2.5), (1.5, 2.95), (0, 3.17)]
full = o + [(-x, y) for x, y in o[-2::-1]] + [(-3.6, 0)] + [(-x, -y) for x, y in o] + [(x, -y) for x, y in o[-2::-1]] + [(3.6, 0)]
L = [[(x * k, CY + y * k, z) for x, y in full] for k, z in ((.76, 6.0), (.785, 6.05), (.785, 6.28), (.77, 6.36), (.71, 6.36), (.695, 6.3))]
K.loft(L, "hull", caps=(False, False))
K.loft([[(x * k, CY + y * k, z) for x, y in full] for k, z in ((.6955, 6.299), (.6945, 6.299), (.69, 5.2))], "hull3", caps=(False, False))
K.prism([(x * .72, CY + y * .72) for x, y in full], 5.0, 5.25, "dark", 0)
count(K, "drum")

# ---- legs ------------------------------------------------------------------------------------------------------------------------------
C = [(3.5, 6.24), (4.3, 6.22), (5.0, 5.96), (5.65, 5.42), (6.08, 4.75), (6.27, 4.05), (6.32, 3.1), (6.32, 1.2)]
TAB, s = [], 0
for i in range(81):
    p = spline(C, i / 80)
    if i:
        s += (p - q).length
    TAB.append((s, p.x, p.y)); q = p
LEN = s


def curve(u, v):
    return (u, lin([(a, y) for a, y, z in TAB], v), lin([(a, z) for a, y, z in TAB], v))


def leg():
    """Arched leg along +y from the middle of the drum."""
    up = (0, .7, .7)
    inner = [(4.92, -.4), (4.82, 2.4), (4.76, 3.9), (4.45, 4.65), (3.6, 5.3)]
    outer = [spline(C, i / 9) for i in range(10)]
    with K.at(SIDE):
        K.prism([(p.x - .08, p.y - .15) for p in outer] + [(6.24, -.4)] + inner, -1.08, 1.08, "soot", .03)
        for s in (-1, 1):                                         # side cheeks in two fields
            o = tidy([(p.x + .06, p.y + .08) for p in outer] + [(6.38, 1.0), (6.3, -.1), (4.9, -.1)] + inner[1:])
            for a, m in ((clip(o, (0, 3.35), (.25, 1), G), "hull"), (clip(o, (0, 3.35), (-.25, -1), G), "hull2")):
                K.prism(a, s * 1.16 - .11, s * 1.16 + .11, m, .045)
                K.prism(inset(tidy(a), .055), s * 1.26 - .025, s * 1.26 + .025, "soot", 0)
                K.prism(inset(tidy(a), .1), s * 1.27 - .03, s * 1.27 + .03, m, .02)
            for i in range(4):
                K.prism(rect(.09, .5, 5.2 + i * .2, 1.0), s * 1.29 - .03, s * 1.29 + .025, "dark", 0)
            f = [(5.0, 2.3), (5.35, 2.75), (5.95, 2.75), (6.15, 2.4), (6.15, 1.42), (5.05, 1.42)]
            K.prism(f, s * 1.295 - .045, s * 1.295 + .045, "hull", .03)
            K.prism([(4.95, 4.0), (5.75, 4.45), (5.95, 4.1), (5.2, 3.65)], s * 1.29 - .04, s * 1.29 + .04, "hull2", .03)
        # shoe
        K.prism([(4.9, -.63), (6.6, -.63), (6.6, .02), (4.9, .02)], -1.2, 1.2, "hull3", .04)
        K.prism([(6.0, .0), (6.62, .0), (6.62, .95), (6.42, 1.28), (6.0, 1.28)], -1.13, 1.13, "hull", .08, 2)
        # strut to the drum
        K.prism([(3.3, -.5), (4.95, -.5), (4.95, 1.5), (3.3, 1.45)], -.5, .5, "hull3", .04)
        K.prism([(3.3, 1.45), (4.95, 1.5), (4.95, 2.35), (3.3, 2.05)], -.42, .42, "dark", .03)
    for i in range(6):
        K.box((0, 3.75 + i * .2, 2.12 + i * .036), (.94, .1, .16), "steel" if i % 2 else "dark", 0, rot=rx(10))
    # plates on the back of the leg, strap in the middle
    rows = [.04, .92, 1.75, 2.6, 3.5, 4.35, LEN - .35]
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for s in (-1, 1):
            x0, x1 = (.31, 1.01)
            pane(curve, [(s * x0, a + .035), (s * x1, a + .035), (s * x1, b - .035), (s * x0, b - .035)], "hull3" if i == 0 else "hull2" if (i + (s > 0)) % 3 == 0 else "hull", e=.028, t=.06 + .025 * ((i + (s > 0)) % 2), b=.025, d=.12, grid=(0, .42), up=up)
    skin(K, curve, rect(.48, LEN - .55, 0, LEN / 2 - .1), "cream", t=.15, b=.04, d=.1, grid=(0, .5), up=up)
    for v in (.55, 2.1, LEN - .75):
        skin(K, curve, rect(.66, .26, 0, v), "hull", t=.19, b=.03, d=.1, grid=0, up=up)


K.mat("cream", (200, 152, 86), low=(180, 134, 74), high=(230, 194, 136), rough=.45, bump=.05, scale=.5, dirt=.7, wear=1.0)
for a, x, y in ((0, .1, -.64), (180, 0, .38), (-90, 0, .22), (90, 0, -.32)):
    with K.at(T(x, y, 0), rz(a)):
        leg()
count(K, "legs")

# ---- slabs --------------------------------------------------------------------------------------------------------------------------------
BACK = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # (a, b, c) -> (x, y = c, z)
F0 = [(-2.36, 5.2), (2.46, 5.2), (2.5, 15.1), (2.42, 16.3), (2.2, 17.2), (1.82, 17.95), (1.32, 18.5), (.72, 18.86), (.1, 19.0), (-2.2, 19.02)]
F1 = [(-1.72, 5.2), (1.94, 5.2), (1.97, 15.0), (1.88, 16.0), (1.66, 16.75), (1.32, 17.36), (.85, 17.8), (.3, 18.04), (-.3, 18.12), (-1.68, 18.14)]
fd = lambda x, z: 1.93 - .3 * ((x - .1) / 1.9) ** 2 - .42 * max((z - 14.6) / 3.5, 0) ** 2
with K.at(FRONT):
    K.prism(inset(tidy(F0), .012), .46, .8, "hull", .05)
    K.prism(inset(tidy(F0), .15), .7, .84, "soot", 0)
    frame_ring(F0, .25, .76, 1.1, "hull")
    K.prism(inset(tidy(F1), -.17), .77, 1.26, "hull2", .1)
    K.prism(inset(tidy(F1), .08), 1.2, 1.3, "soot", 0)
    S = lambda x, z: (x, z, fd(x, z))
    up = (0, 0, 1)
    row = lambda z0, z1: clip(clip(F1, (0, z0), (0, 1), G), (0, z1), (0, -1), G)
    left, right = (lambda q, x: clip(q, (x, 0), (-1, 0), G)), (lambda q, x: clip(q, (x, 0), (1, 0), G))
    for q, m in ((row(15.05, 30), "hull"), (left(row(8.5, 15.05), .14), "hull"), (right(row(11.77, 15.05), .14), "hull"), (right(row(8.5, 11.77), .14), "hull"),
                 (right(row(4, 8.5), .72), "hull2"), (clip(left(row(4, 8.5), .72), (-.4, 8.3), (.72, -.7), G), "hull"), (clip(left(row(4, 8.5), .72), (-.4, 8.3), (-.72, .7), G), "hull2")):
        pane(S, q, m, e=.055, d=.62, grid=(.75, 1.3), up=up)
    # raised field, slots, handle
    skin(K, S, rect(1.25, 2.2, -.85, 13.55), "hull", t=.105, b=.03, d=.0, grid=(.7, 0), up=up)
    K.box((-1.3, 13.22, fd(-1.3, 13.2) + .13), (.32, .2, .12), "dark", .02)
    K.box((-.28, 10.6, fd(-.3, 10.6) + .09), (.7, .16, .12), "dark", .02)
    for i in range(3):
        K.box((1.1, 9.0 + i * .24, fd(1.1, 9) + .06), (.8, .11, .06), "dark", 0)
    with K.at(T(1.05, 14.2, fd(1.05, 14.2) + .062)):
        glyphs(K, 1.0, .2, "hull3", .03)
# inside of the front slab: lit machinery
with K.at(BACK):
    K.prism(inset(tidy(F0), .22), -.5, -.4, "dark", 0)
    for z, x0, x1, m in ((17.6, -1.95, 1.35, "blue"), (16.45, -1.9, -.2, "blue"), (15.7, .5, 2.1, "blue")):
        n = 4 if x1 - x0 > 2 else 2
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            K.box(((a + b) / 2, z, -.38), (b - a - .1, .11, .07), "cyan" if i % 2 else m, 0)
    for x, z, w, h in ((-1.5, 18.25, .9, .5), (-.3, 18.25, 1.1, .45), (-1.55, 17.0, .7, .7), (-.6, 17.05, .9, .6), (.5, 17.0, .9, .7), (1.45, 16.7, .7, .6), (.8, 16.1, 1.0, .45), (-1.6, 15.8, .7, .8)):
        K.box((x, z, -.39), (w, h, .1), "steel" if K.rng.random() < .35 else "dark", .02)
B0 = [(-2.18, 5.2), (2.42, 5.2), (2.4, 13.6), (2.3, 14.7), (2.02, 15.6), (1.55, 16.35), (.95, 16.85), (.3, 17.05), (-.35, 16.95), (-1.0, 16.55), (-1.55, 15.85), (-1.95, 14.9), (-2.14, 13.6)]
B1 = [(-1.75, 5.2), (1.98, 5.2), (1.96, 13.4), (1.85, 14.3), (1.6, 15.05), (1.2, 15.7), (.7, 16.1), (.2, 16.22), (-.3, 16.12), (-.85, 15.75), (-1.28, 15.15), (-1.56, 14.4), (-1.72, 13.4)]
bd = lambda x, z: 1.5 - .26 * ((x - .12) / 1.85) ** 2 - .35 * max((z - 13.2) / 3, 0) ** 2
with K.at(BACK):
    K.prism(inset(tidy(B0), .012), -.02, .34, "hull", .05)
    K.prism(inset(tidy(B0), .12), .25, .38, "soot", 0)
    frame_ring(B0, .2, .3, .6, "hull")
    K.prism(inset(tidy(B1), -.09), .31, .8, "hull2", .08)
    K.prism(inset(tidy(B1), .08), .7, .84, "soot", 0)
    S = lambda x, z: (x, z, bd(x, z))
    up = (0, 0, 1)
    row = lambda z0, z1: clip(clip(B1, (0, z0), (0, 1), G), (0, z1), (0, -1), G)
    for q, m in ((row(12.35, 30), "hull"), (clip(clip(row(8.4, 12.35), (.95, 0), (1, 0), G), (.95, 9.9), (.8, .6), 0), "hull"), (clip(row(8.4, 12.35), (.95, 0), (-1, 0), G), "hull"),
                 (clip(row(4, 8.4), (.1, 7), (1, -.25), G), "hull2"), (clip(row(4, 8.4), (.1, 7), (-1, .25), G), "hull")):
        pane(S, q, m, e=.055, d=.6, grid=(.75, 1.2), up=up)
    # great sign
    with K.at(T(.12, 14.05, bd(.12, 14.05) + .06), rx(6)):
        lathe(K, [(1.2, -.25), (1.2, .1), (1.13, .18), (.92, .18), (.86, .12)], "white", 44)
        K.revolve([(.87, .0), (.865, .1), (.002, .115)], "dark", 40)
        with K.at(T(0, .24, .1)):
            lathe(K, [(.36, -.02), (.36, .05), (.34, .065), (.27, .065), (.25, .05), (.25, -.02)], "white", 24)
        K.box((0, -.5, .125), (.13, .78, .08), "white", .015)
    skin(K, S, [(-1.52, 7.9), (-1.2, 7.9), (-1.2, 8.35), (-1.36, 8.5), (-1.36, 12.1), (-1.52, 12.1)], "white", t=.095, b=.015, d=.0, grid=(0, 1.5), up=up)
    for i in range(5):
        K.box((1.42, 10.8 - i * .34, bd(1.42, 10) + .08), (.36 if i % 2 else .26, .2, .05), "white", 0)
    for i in range(3):
        K.box((.3 - i * .0, 11.6 - i * .22, bd(.3, 11.5) + .06), (.9, .1, .06), "dark", 0)
# dark core in the gap
K.box((.35, -.25, 10.1), (3.3, .46, 10.0), "dark", 0)
for i in range(9):
    K.box((2.05, -.25, 6.4 + i * 1.0), (.16, .4, .5), "steel" if i % 2 else "dark", 0)
count(K, "slabs")


# ---- folded arms --------------------------------------------------------------------------------------------------------------------------------
def arm(a, b, c, d, y, w, bolts):
    """Tapering girder: tip corners a (upper), b (lower); root corners c, d; w thick."""
    a, b, c, d = map(Vector, (a, b, c, d))
    at = lambda s, t: a.lerp(c, s).lerp(b.lerp(d, s), t)          # s from the tip, t from the upper edge
    with K.at(T(0, y, 0), FRONT):
        K.prism([at(0, 0), at(0, 1), at(1, 1), at(1, 0)], -w / 2 + .03, w / 2 - .03, "soot", .02)
        for t0, t1, s0, s1 in ((0, .3, 0, .62), (0, .24, .635, 1), (.74, 1, .0, .3), (.8, 1, .315, 1)):
            K.prism([at(s0, t0), at(s0, t1), at(s1, t1), at(s1, t0)], -w / 2, w / 2, "hull", .025)
        K.prism([at(.004, .315), at(.004, .725), at(.1, .725), at(.1, .315)], -w / 2, w / 2, "hull", .02)
        K.prism([at(.34, .3), at(.34, .8), at(.4, .8), at(.4, .3)], -w / 2 + .01, w / 2 - .01, "hull", .02)
        K.prism([at(.14, .36), at(.14, .68), at(.31, .68), at(.31, .36)], -w / 2 + .015, w / 2 - .015, "dark", 0)
        K.prism([at(.44, .36), at(.44, .72), at(.94, .74), at(.94, .32)], -w / 2 + .015, w / 2 - .015, "dark", 0)
        for t in bolts:
            p = at(.045, t)
            for h in (w / 2 + .05,):
                K.cyl((p.x, p.y, -h), (p.x, p.y, h), .1, "cream", n=10, bevel=.03)


arm((-8.8, 9.72), (-8.34, 8.82), (-1.0, 13.9), (-1.0, 11.63), -.11, .2, (.2, .8))
arm((-5.86, 8.7), (-5.26, 8.02), (-1.6, 12.85), (-1.6, 11.2), -.33, .19, (.5,))
arm((-3.05, 9.92), (-2.52, 9.34), (-1.35, 11.55), (-1.1, 10.8), -.11, .2, (.5,))
count(K, "arms")

# ---- mast ------------------------------------------------------------------------------------------------------------------------------------------
Y = -.76
sec = lambda q, h: [(q[0], Y - h, q[2]), (q[1], Y - h, q[2]), (q[1], Y + h, q[2]), (q[0], Y + h, q[2])]
K.loft([sec((-1.98, -.8, 18.9), .3), sec((-1.95, -.95, 19.3), .26), sec((-1.9, -1.2, 19.75), .22)], "dark")
for i in range(3):
    K.box((-1.4 - i * .04, Y, 19.08 + i * .13), (1.12 - i * .16, .6 - i * .05, .05), "steel", 0)
with K.at(T(0, Y, 0), FRONT):
    K.prism([(-2.05, 19.45), (-1.5, 19.22), (-.95, 19.66), (-.95, 19.74), (-1.46, 19.76), (-1.46, 20.1), (-2.08, 20.1)], -.27, .27, "hull", .05)
K.loft([sec((-2.1, -1.44, 20.13), .26), sec((-2.12, -1.44, 20.35), .27), sec((-2.04, -1.46, 21.2), .19), sec((-1.96, -1.48, 21.62), .14)][:3] + [[(-1.96, Y - .13, 21.64), (-1.49, Y - .13, 21.8), (-1.49, Y + .13, 21.8), (-1.96, Y + .13, 21.64)]], "hull")
K.box((-1.42, Y, 20.75), (.12, .2, 1.3), "dark", .02)
for z in (20.3, 21.1):
    K.box((-1.44, Y, z), (.2, .3, .12), "hull2", .02)
for s in (-1, 1):
    K.box((-1.74, Y + s * .235, 20.7), (.24, .04, .5), "hull2", .015)
    K.box((-1.78, Y + s * .265, 20.24), (.5, .04, .1), "dark", 0)
K.tube([(-1.4, Y, 21.2), (-1.4, Y, 22.0), (-1.4, Y, 22.67)], [.055, .045, .022], "steel", 8, 4)
count(K, "mast")
K.finish(tris=(2000, 25000))
