"""What the T'au buildings do: panels that slide together, hover drones that circle with blue light while they work, doors that sink into the floor.
common_tau.py hands this Kit to every recipe."""
from stagekit import *


class Kit(StageKit):
    LIT = frozenset(("blue", "cyan", "red", "e0", "e1", "e2", "e3", "e4", "e5", "navy", "sky"))
    STYLE = "panels"

    def prepare(self):
        import common_tau as C
        self.C = C
        getattr(self, self.model[4:], self.other)()

    # ---- parts -----------------------------------------------------------------------------------------------------------------------
    def drone(self, s):
        """Gun drone: a saucer with a lit belly, two aerials, the twin carbine below. Looks along +y, the way it flies."""
        with self.at(scale(s)):
            self.revolve([(.16, -.17), (.30, -.15, "dark"), (.34, -.10, "blue"), (.62, -.07, "cyan"), (.70, -.03, "dark"), (.86, .0, "hull"), (.88, .05, "hull"), (.62, .17, "hull"), (.34, .24, "hull"), (.32, .27, "maroon"), (.03, .31, "maroon")], "dark", 18)
            for x in (-.2, .2):
                self.cyl((x, .1, -.16), (x, .74, -.18), .055, "dark", n=6)
                self.cyl((x * 1.4, -.3, .16), (x * 1.6, -.42, .72), .022, "steel", n=5)

    def drones(self, name, c, r, s, n, clip, home, seconds=10, tilt=8):
        """n drones that lift off from `home`, circle round c and land again."""
        with self.at(T(*c)):
            with self.stowed(name, home):
                pass
            back = Vector(home) - Vector(c)
            with self.on(self.spin(name, name + "_ring", (0, 0, 0), (0, 0, 1), 1, seconds)):
                for i in range(n):
                    with self.at(rz(360 * i / n), T(r, 0, .18 * s * (i % 2)), ry(tilt)):
                        self.drone(s)
            z = dict(size=0, at=back)
            self.show(clip, name, (0, z), (.5, dict(size=(.35, .35, 1), at=back * .25)), (1, {}), (11.2, {}), (11.7, dict(size=(.35, .35, 1), at=back * .25)), (12, z))

    def lamps(self, pts, s, nrm=(0, -.7, 1)):
        self.progress(pts, nrm, lambda K: K.revolve([(1.4 * s, -.5 * s), (1.4 * s, .15 * s, "dark"), (1.1 * s, .3 * s, "hull2"), (1.0 * s, .2 * s, "cyan"), (.9 * s, .42 * s, "cyan"), (.06 * s, .5 * s, "cyan")], "dark", 14))

    def sinking(self, x0, x1, y, z0, z1, n=3, t=.10, mat="hull", seconds=.6):
        """A door of n panels one above the other that run down into the floor, the lowest first."""
        h = (z1 - z0) / n
        for i in range(n):
            z = z0 + h * i
            with self.on(self.door(f"leaf{i}", (0, y, z), move=(0, 0, -(z1 - z0) - .08 - .0 * i), at=(.0, .86 + .14 * i / max(1, n - 1)), seconds=seconds)):
                self.box(((x0 + x1) / 2, y, z + h / 2), (x1 - x0 - .03, t, h - .035), mat if i % 2 == 0 else "white", .02)
                self.box(((x0 + x1) / 2, y - t * .52, z + h / 2), ((x1 - x0) * .62, .03, h * .16), "dark", 0)
                for s in (-1, 1):
                    self.box(((x0 + x1) / 2 + s * (x1 - x0) * .40, y - t * .52, z + h / 2), ((x1 - x0) * .07, .035, h * .34), "blue", 0)

    def porch(self, w, z0, z1, y0, y1, label="porch", at=(.50, .62), t=.20, roof=None):
        """Plain frame with cut corners round an opening w wide, from the front y0 back to y1, lit round its mouth."""
        o = [(-w / 2 - t, z0), (-w / 2 - t, z1 - .18), (-w / 2 + .12, z1 + t), (w / 2 - .12, z1 + t), (w / 2 + t, z1 - .18), (w / 2 + t, z0)]
        i = [(-w / 2, z0), (-w / 2, z1 - .24), (-w / 2 + .2, z1), (w / 2 - .2, z1), (w / 2, z1 - .24), (w / 2, z0)]
        for which in ((0, 4), (1, 2, 3)):                            # roof: the mover the upper part belongs to
            with self.on(roof) if roof and which[0] else self.group(label, at=at, move=(0, -2.2 * self.k, 0), way="slide"):
              for a in which:
                P = [(o[a][0], o[a][1]), (o[a + 1][0], o[a + 1][1]), (i[a + 1][0], i[a + 1][1]), (i[a][0], i[a][1])]
                V = [(x, y, z) for y in (y0, y1) for x, z in P]
                self.emit(V, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(k, k + 4, (k + 1) % 4 + 4, (k + 1) % 4) for k in range(4)], "hull" if a != 2 else "maroon", False)
                m = [((P[0][0] + P[3][0]) / 2, (P[0][1] + P[3][1]) / 2), ((P[1][0] + P[2][0]) / 2, (P[1][1] + P[2][1]) / 2)]
                c, d = Vector(((m[0][0] + m[1][0]) / 2, y0 - .01, (m[0][1] + m[1][1]) / 2)), Vector((m[1][0] - m[0][0], 0, m[1][1] - m[0][1]))
                self.box(c, (d.length * .78, .05, .055), "blue", 0, rot=ry(-degrees(atan2(d.z, d.x))))

    # ---- building by building --------------------------------------------------------------------------------------------------------
    def barracks(self):
        # the largest thing it makes is the Devilfish, 7.5 wide and 4.1 high in the game = 3.66 by 2.0 here
        # it hovers: its hull is drawn from 2.3 to 6.7 m above the floor, higher than any gate under this roof. So the whole dome rises with the door
        w, z0, z1 = 3.84, -.19, 2.06
        self.door("roof", (0, 0, 2), move=(0, 0, 1.95), at=(0, .6), seconds=.6)
        self.bm.verts.ensure_lookup_table()
        self.take("roof", self.bm.verts[:self.dome])
        self.arrive["roof"] = ((0, 0, 8), .56, .84)
        self.tunnel((-w / 2, w / 2), (-3.7, 2.35), (z0 - .1, z1))
        self.hall((-w / 2, w / 2), (-3.15, 2.3), (z0, z1), "hull3", "dark", "blue", roof=False, n=4)
        self.porch(w, z0 - .02, z1, -3.55, -1.9, roof="roof")
        self.sinking(-w / 2, w / 2, -3.32, z0, z1, 3)
        self.drones("drones", (0, 0, 3.55), 2.35, .62, 4, "make", (0, 0, 2.3))
        self.drones("probe", (0, 0, 3.2), 1.3, .5, 2, "study", (0, 0, 2.3), seconds=16)
        self.lamps([(-.9 + .45 * i, -3.56, z1 + .11) for i in range(5)], .075, (0, -1, .15))

    def hq(self):
        w, z0, z1 = 1.56, -.5, 1.62
        self.tunnel((-w / 2, w / 2), (-2.95, .4), (z0, z1))
        self.hall((-w / 2, w / 2), (-2.6, .35), (z0, z1), "hull3", "dark", "blue", n=3)
        self.porch(w, z0 - .05, z1, -2.98, -2.2, t=.16)
        self.sinking(-w / 2, w / 2, -2.78, z0, z1, 3)
        self.drones("drones", (0, 0, 4.6), 3.1, .85, 5, "make", (0, 0, 2.7))
        self.drones("probe", (0, 0, 4.1), 1.6, .7, 2, "study", (0, 0, 2.7), seconds=16)
        self.lamps([(-.5 + .25 * i, -2.99, z1 + .08) for i in range(5)], .055, (0, -1, .15))

    def vehicle(self):
        # the ship lies over the way out: it lifts off, the tank glides out under it (bld_vehicle.py)
        self.drones("drones", (0, -2.3, 7.2), 5.2, 1.2, 4, "make", (0, 4.4, 2.0))
        self.drones("probe", (0, 4.3, 8.0), 2.2, 1.0, 2, "study", (0, 4.4, 2.0), seconds=16)
        with self.at(T(0, -1.82, 0)):
            with self.group("pad", at=(.02, .16), way="rise"):       # the landing field inside the ring of lights: there before the ship comes
                self.revolve([(3.82, -.12), (3.80, .10, "dark"), (3.74, .12, "dark"), (3.72, .22, "hull2"), (3.66, .27, "hull2"), (2.55, .27, "hull"), (2.50, .20, "dark"), (2.36, .20, "dark"), (2.32, .27, "hull2"), (1.1, .27, "hull2"), (1.05, .22, "maroon"), (.03, .24, "maroon")], "hull", 40)
            for i in range(8):
                with self.at(rz(45 * i + 22.5), T(3.1, 0, .26)):
                    self.box((0, 0, 0), (.85, .12, .05), "cyan", 0)
        self.arrive["ship"] = ((-7, -9, 9), .58, .90)

    def kroot_nest(self):
        # a lobe of the shell is the gate; it was turned a sixth so that one faces the way out, which lies 15 degrees to one side
        old = [v.co[:] for v in self.bm.verts]
        self.tunnel((-1.5, 1.5), (-3.4, 1.2), (-.5, 1.45), keep=())
        self.hall((-1.5, 1.5), (-2.3, 1.1), (-.5, 1.5), "hull3", "dark", "blue", roof=False, n=3)
        self.drones("drones", (0, 0, 5.0), 2.5, .6, 3, "make", (0, 0, 2.2))
        self.drones("probe", (0, 0, 4.2), 1.7, .5, 2, "study", (0, 0, 2.2), seconds=16)
        self.place(self.along((1.17, 2), (3, -5), 1.285), old)

    def other(self):
        c, r, L = (self.lo + self.hi) / 2, max(self.size.x, self.size.y) / 2, self.size.length
        if self.model == "bld_battlesuit":
            c = Vector((0, 0, 0))
        self.drones("probe", (c.x, c.y, self.lo.z + self.size.z * .78), r * .9, .058 * L, 2, "study", (c.x, c.y, self.lo.z + self.size.z * .25), seconds=14)
