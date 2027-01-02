"""Chaos HQ: armoured hall with two gold hoops, sloped back gate, gabled front gate, side bastions, blade spire.

The fore part (octagon roof, fore hall, gable with its gate) is cut along x = 0 into two jaws that open for the units (clip "door"): half() sorts or cuts what is built inside
into <name>L and <name>R. lid = roof half, hat = its hatch half, gab = half of the gable front; names with an s hold their thorns and spears."""
from common_chaos import *
import common_chaos as C
from staged import *

GAP = .012                                                  # half the joint between the jaws


class HQ(SKit):
    jaw, suf, hold = None, "", None

    @contextmanager
    def half(self, name):
        old, self.jaw = self.jaw, name
        yield
        self.jaw = old

    @contextmanager
    def one_half(self, side=None):
        """What is built inside goes to one jaw whole, the one its first solid falls to (or `side`)."""
        old, self.hold = self.hold, self.hold or [side]
        yield
        self.hold = old

    def emit(self, verts, faces, mat, smooth=True):
        if not self.jaw or self._bone:
            return super().emit(verts, faces, mat, smooth)
        P = [self._m @ Vector(v) for v in verts]
        x = [p.x for p in P]
        lo, hi, side = min(x), max(x), "R" if sum(x) / len(x) > -.005 else "L"
        if self.hold:
            side = self.hold[0] = self.hold[0] or side
        elif lo < -.07 and hi > .07 and hi - lo >= .5:
            return self._cut(P, faces, mat, smooth)
        with self.on(self.jaw + self.suf + side):
            super().emit(verts, faces, mat, smooth)

    def _shut(self, b):
        r = bmesh.ops.holes_fill(b, edges=[e for e in b.edges if len(e.link_faces) == 1], sides=0)
        for f in r["faces"]:
            f.material_index = self.mi("iron")

    def _cut(self, P, faces, mat, smooth):
        names, b = list(self.mat_index), bmesh.new()
        vs = [b.verts.new(p) for p in P]
        for i, f in enumerate(faces):
            try:
                b.faces.new([vs[k] for k in f]).material_index = self.mi(mat if isinstance(mat, str) else mat[i])
            except ValueError:
                pass
        self._shut(b)
        for s, side in ((1, "R"), (-1, "L")):
            c = b.copy()
            bmesh.ops.bisect_plane(c, geom=c.verts[:] + c.edges[:] + c.faces[:], dist=1e-5, plane_co=(s * GAP, 0, 0), plane_no=(s, 0, 0), clear_inner=True)
            self._shut(c)
            c.verts.index_update()
            m, self._m = self._m, Matrix()
            with self.on(self.jaw + self.suf + side):
                super().emit([v.co.copy() for v in c.verts], [[v.index for v in f.verts] for f in c.faces], [names[f.material_index] for f in c.faces], smooth)
            self._m = m
            c.free()
        b.free()

    def _bake(self, ob):
        """The jaws stand aside too, each for itself: the hall behind them and their own inner sides are seen open and must not be baked black."""
        me = ob.data
        n = len(me.vertices)
        bone, P = np.empty(n, np.int32), np.empty(n * 3, np.float32)
        me.attributes["bone"].data.foreach_get("value", bone)
        me.vertices.foreach_get("co", P)
        Q = P.reshape(-1, 3).copy()
        for i, b in enumerate(self.bones):
            if b in self.aside:
                Q[bone == i, 1] += 150.0
            elif b.startswith(JAWS):
                Q[bone == i, 1] += 300.0 if b.endswith("L") else 340.0
        me.vertices.foreach_set("co", Q.ravel()); me.update()
        Kit._bake(self, ob)
        ob.data.vertices.foreach_set("co", P); ob.data.update()


JAWS = ("lid", "hat", "gab", "chim")
K = HQ("chaos", "bld_hq", box=((-5.27, -8.05, -.25), (5.27, 8.2, 7.75)))
C.LOW = True
materials(K, 1.0, .88)
fires(K)
K.mat("gut", (112, 84, 76), low=(74, 48, 44), high=(168, 138, 120), rough=.5, scale=1.6, glow=.10, dirt=.5, extra=lambda n, l, c: nodes_mix(n, l, c, (124, 38, 30), 2.6, .55, .63, .6, 10, 2.5, .6))   # inside of the hall and of the jaws
lean(K)
box = K.box
K.box = lambda c, size, mat, bevel=.03, rot=None, seg=1, taper=1.0: box(c, size, mat, bevel if max(size) > .6 else 0, rot, seg, taper)       # (the triangles go into the jaws and the hall)
W = 2.2                                                     # half width of the hall
ROOF = 2.8
MOUTH = -1.7                                                # the solid hall ends here, before it lies the hollow one behind the jaws
CUT = 2.40                                                  # below it walls that stay, above it the jaws


def small_skull(big):
    """Skulls up to .36: the same head with fewer sides."""
    def f(K, c, s, face=(0, -1, 0), mat="bone", up=(0, 0, 1), dark="dark"):
        if s > .365:
            return big(K, c, s, face, mat, up, dark)
        c = Vector(c)
        with K.at(aim(c, c + Vector(face), up), scale(s)):
            K.ball((0, .12, -.02), (.37, .38, .42), mat, 5, 4)
            K.box((0, -.18, .17), (.48, .24, .34), mat, 0)
            K.box((0, -.38, .14), (.32, .2, .3), mat, 0, rot=rx(8))
            for x in (-1, 1):
                K.box((x * .155, .02, .32), (.21, .21, .15), dark, 0, rz(45))
    return f


def hull():
    prof = [(-W, -.12), (W, -.12), (W, 2.46), (W - .1, 2.6), (1.95, ROOF), (-1.95, ROOF), (-W + .1, 2.6), (-W, 2.46)]
    for a, b in ((5.35, 2.58), (2.74, .10), (.26, MOUTH)):      # three lengths, their joints under the hoops
        K.loft([[(x, y, z) for x, z in prof] for y in (a, b)], "gore")
    # rear wedge: recessed gate between two cheeks
    with K.at(SIDE):
        K.prism([(4.8, -.12), (7.2, -.12), (7.2, .05), (5.2, ROOF - .02), (4.8, ROOF - .02)], -1.8, 1.8, "hide", .02)
    for s in (1, -1):
        with K.at(scale(s, 1, 1), SIDE):
            K.prism([(4.7, -.14), (7.62, -.14), (7.62, .16), (5.62, 2.92), (4.7, 2.92)], 1.72, W + .1, "iron", .06)
            K.prism([(5.0, 2.96), (5.62, 2.96), (7.5, .35), (7.5, .2), (5.0, 2.7)], 1.84, 2.18, "dark", .02)
        a, b = Vector((s * 2.0, 5.62, 2.9)), Vector((s * 2.0, 7.56, .22))
        n = Vector((0, 2.76, 2.0)).normalized()
        for i in range(5):
            thorn(K, a.lerp(b, .06 + i * .215) + n * .02, (s * .12, 1, .42 - i * .07), .74, .085)
        for i in range(6):
            studs(K, [a.lerp(b, .08 + i * .165) + n * .03 + Vector((s * .16, 0, 0)), a.lerp(b, .08 + i * .165) + n * .03 - Vector((s * .17, 0, 0))], .035, "steel", n)
        with K.at(scale(s, 1, 1), SIDE, T(0, 0, W + .1)):       # vents near the foot
            for i in range(3):
                K.box((6.55, .35 + .2 * i, 0), (.46 - .1 * i, .1, .06), "rust", .015)


def plinth():
    for s in (1, -1):
        K.box((s * (W + .05), .2, .02), (.24, 10.4, .26), "dark", .04)


def rear():
    """Rear gate face: frame, bars, star, clamps."""
    M, w0, w1, H = quad((1.72, 7.2, .05), (-1.72, 7.2, .05), (1.72, 5.22, ROOF - .02), (-1.72, 5.22, ROOF - .02))
    with K.at(M):
        K.box((0, H - .16, .10), (3.5, .36, .28), "iron", .05)
        K.box((0, H - .40, .10), (3.3, .09, .16), "gold", .02)
        for x in (-1.25, -.75, -.25, .25, .75, 1.25):
            K.cyl((x, .1, .06), (x, H - .35, .06), .085, "dark", n=6)
            for q in range(3):
                K.ring((x, .75 + q * .75, .06), .09, .035, "rust", (0, 1, 0), 7, 3)
        for x in (-1.2, -.4, .4, 1.2):
            K.box((x, .12, .10), (.34, .5, .36), "gold", .05)
            K.box((x, .20, .28), (.16, .24, .08), "dark", .02)
        K.box((0, .06, .03), (3.5, .2, .24), "iron", .04)
    with K.at(M, T(0, 1.55, 0)):
        K.revolve([(.90, .0, "iron"), (.90, .17, "iron"), (.82, .22, "gold"), (.74, .18, "gold"), (.70, .13, "hide"), (.01, .13, "hide")], "iron", 24)
        with K.at(T(0, 0, .13)):
            eye_star(K, .66, h=.08)
            K.part("starfire", (0, 0, -.07))                  # its heart swells while something is studied
            K.key("study", "starfire", *[(i * 1.5, dict(move=(0, 0, .128), size=(.45, 1.05)[i % 2])) for i in range(5)])
            with K.on("starfire"):
                K.prism([(q * cos(radians(22.5 * k + 90)), q * sin(radians(22.5 * k + 90))) for k in range(16) for q in [.69 * (1 if k % 4 == 0 else .92) if k % 2 == 0 else .35]], -.11, -.035, "glow", 0)
            K.aside.add("starfire")
    with K.at(M):
        for s in (1, -1):
            festoon(K, (s * 1.55, H - .4, .2), (s * .85, 1.5, .2), .25, .24, 1, .28, (0, 0, 1), (0, -1, 0))
            festoon(K, (s * 1.6, 1.3, .2), (s * .7, .95, .2), .2, .24, 0, .24, (0, 0, 1), (0, -1, 0))
    skull(K, (0, 5.62, 2.74), .42, (0, 1, .35))


def side_walls():
    for s in (1, -1):
        with K.at(scale(s, 1, 1), SIDE):
            with K.at(T(0, 0, W + .1)):                    # rear bay on the cheek
                panel(K, [(3.2, .10), (6.1, .10), (6.1, .75), (5.05, 2.15), (3.2, 2.15)], .11, .10, teeth=(0, 1))
                with K.at(T(4.35, 2.2, .06)):
                    flayed(K, 1.15, 1.35)
                chain(K, [(5.25, 1.8, .1), (5.15, 1.1, .12), (5.3, .5, .1)], .26)
                chain(K, [(5.5, 1.4, .1), (5.45, .9, .12), (5.55, .4, .1)], .26)
                K.box((4.6, 2.42, .02), (2.6, .14, .1), "iron", .03)
            with K.at(T(0, 0, W)):
                K.box((3.95, 2.62, .02), (1.8, .3, .2), "iron", .05)
                # middle bay
                panel(K, [(.62, .10), (2.38, .10), (2.38, 2.1), (.62, 2.1)], .11, .12, teeth=(0, 2, 1))
                K.prism([(1.62, .85), (1.86, .85), (1.86, 1.95), (1.62, 1.95)], 0, .10, "iron", .02)
                K.prism([(1.70, .95), (1.78, .95), (1.78, 1.85), (1.70, 1.85)], .08, .115, "dark", 0)
                for i in range(2):
                    festoon(K, (.75, .80 - i * .26, .1), (2.25, .80 - i * .26, .1), .1, .26, 0, face=(0, 0, 1), down=(0, -1, 0))
                for i, (x, y) in enumerate(((.90, 1.82), (1.22, 1.86), (1.02, 1.52), (1.34, 1.50))):
                    skull(K, (x, y, .13), .29, (.1 * (i % 3 - 1), 0, 1), up=(0, 1, 0))
                for y in (.62, 2.38):
                    K.box(((.62 + 2.38) / 2, 2.32, .03), (.9, .16, .12), "rust", .03)
                # front bay behind the bastion
                panel(K, [(-1.0, .10), (.0, .10), (.0, 2.1), (-1.0, 2.1)], .1, .1, teeth=(0,))
                for i in range(1):
                    skull(K, (-.52 + .24 * (i % 2) - .1, .95 + i * .34, .1), .32, (0, 0, 1), up=(0, 1, 0))
                K.box((-.5, 2.32, .03), (.7, .16, .12), "rust", .03)


def hoop(y):
    """Gold strap over the hall, with spikes, a skull boss and a hanging reliquary on both walls."""
    a = .31
    pts = [(-W - .12, .25), (-W - .12, 2.5), (-2.02, ROOF + .12), (2.02, ROOF + .12), (W + .12, 2.5), (W + .12, .25)]
    loops = []
    for i, (x, z) in enumerate(pts):
        n = Vector([(-1, 0), (-1, .45), (-.45, 1), (.45, 1), (1, .45), (1, 0)][i])
        q = [(-a, -.25), (-a, -.02), (-a + .06, .05), (a - .06, .05), (a, -.02), (a, -.25)]
        loops.append([(x + n.x * v, y + u, z + n.y * v) for u, v in q])
    K.loft(loops, "gold")
    for x in (-1.45, 1.45):
        K.box((x, y, ROOF + .15), (.42, .70, .16), "iron", .04)
        studs(K, [(x + i * .13, y + j * .26, ROOF + .23) for i in (-1, 1) for j in (-1, 1)], .04, "steel")
    for x in (-.72, .72):
        thorn(K, (x + math.copysign(.24, x), y, ROOF + .16), (0, 0, 1), .8, .085)
    for s in (1, -1):
        for dy, z, L in ((-.12, 2.56, .92), (.14, 2.42, .8)):
            thorn(K, (s * (W + .12), y + dy, z), (s, 0, .55), L, .09)
        with K.at(scale(s, 1, 1)):
            skull(K, (W + .2, y, 2.12), .36, (1, 0, 0), "gold")
            thorn(K, (W + .17, y, 1.68), (1, 0, .1), .62, .08)
            with K.at(SIDE, T(y, 0, W + .15)):
                K.prism([(-.27, .1), (.27, .1), (.27, 1.05), (.16, 1.2), (-.16, 1.2), (-.27, 1.05)], 0, .34, "iron", .05)
                with K.at(T(0, .68, .34)):
                    K.revolve([(.27, -.02, "gold"), (.27, .05, "gold"), (.21, .05, "gold"), (.19, -.0, "dark"), (.01, -.0, "dark")], "gold", 8, sy=1.45, start=22.5)
                    K.box((0, 0, .03), (.14, .44, .08), "iron", .02)
                for i in range(3):
                    K.box((0, .02 + i * .10, .17), (.40 - .05 * (2 - i), .07, .26 - .04 * (2 - i)), "dark", .015)
            for z in (.98, .40):
                thorn(K, (W + .5, y, z), (1, 0, .15), .5, .06)


def boss(i, y):
    """The middle of a hoop is a press: it thumps on its glowing ram while a unit is made."""
    with put(K, f"boss{i}", .36 + .03 * i, .41 + .03 * i, move=(0, 0, -.5)):              # pushed up out of the strap, so that the ram stays unseen
        K.box((0, y, ROOF + .17), (.62, .46, .08), "gold", .03)
        skull(K, (0, y - .02, ROOF + .24), .40, (0, -.35, 1), "gold", (0, 1, 0))
        for x in (-.72, .72):
            K.box((x, y, ROOF + .17), (.2, .2, .1), "dark", .02, rz(45))
        K.box((0, y, ROOF + .125), (1.30, .30, .06), "dark", 0)
        K.box((0, y, ROOF - .12), (1.16, .26, .40), "rift", 0)
    K.key("work", f"boss{i}", *beat(.36, i))


def beat(up, phase=0, secs=4):
    """Two strokes of 2 s: quickly up, a rest, down with a thump. phase 1 = half a beat later."""
    one = [(0, 0), (.35, 1), (1.0, 1), (1.2, 0)] if not phase else [(0, 1), (.2, 0), (1.0, 0), (1.35, 1)]
    return [(t + q, dict(move=(0, 0, up * v))) for q in range(0, secs, 2) for t, v in one] + [(secs, dict(move=(0, 0, up * one[0][1])))]


def roof():
    # rear bay
    K.box((0, 5.16, ROOF + .03), (3.5, .5, .16), "iron", .05)
    K.box((0, 4.98, ROOF + .12), (2.9, .09, .07), "gold", .02)
    for x in (-1, 0, 1):
        with K.at(T(x, 4.95, ROOF + .02)):
            tooth(K, (0, 0), (0, -1), .2)
    for s in (1, -1):
        K.box((s * 1.4, 4.35, ROOF + .06), (.44, .56, .2), "iron", .06)
        K.ball((s * 1.4, 4.35, ROOF + .15), (.15, .15, .1), "gold", 10, 5)
        spear(K, (s * 1.62, 4.92, ROOF), 1.05)
        for y0, y1 in ((3.05, 3.9), (.75, 1.35), (1.5, 2.3), (-.9, -.2)):  # rust-red vents along the eaves
            y = (y0 + y1) / 2
            K.box((s * 1.72, y, ROOF + .03), (.24, y1 - y0, .16), "iron", .03)
            for i in range(4):
                K.box((s * 1.72, y0 + (i + .5) * (y1 - y0) / 4, ROOF + .09), (.17, (y1 - y0) / 4 - .05, .12), "rust", .015)
        for y in (2.35, .0):
            spear(K, (s * 1.68, y - .15, ROOF), 1.05)
        P = [(s * 1.24, 4.1, ROOF + .06), (s * 1.27, 3.4, ROOF + .06), (s * 1.22, 2.65, ROOF + .24), (s * 1.26, 1.6, ROOF + .06), (s * 1.22, .3, ROOF + .24), (s * 1.25, -.4, ROOF + .06), (s * 1.24, -1.0, ROOF + .06)]
        chain(K, P, .2)
        for i, y in enumerate((3.65, 1.75, -.35)):
            skull(K, (s * 1.27 + .05 * (i % 2), y, ROOF + .12), .33, (.2 * (i % 3 - 1), -.6, 1), up=(0, 1, 0))
        thorn(K, (s * (W + .02), 5.45, 2.75), (s, .05, .16), .95, .1)
        thorn(K, (s * (W + .02), 5.1, 2.72), (s, 0, .10), .72, .08)
        thorn(K, (s * 1.0, 5.62, ROOF - .02), (0, .75, .7), .85, .09)
    # inset roof plates
    for y0, y1 in ((3.2, 4.75), (.72, 2.35)):
        with K.at(T(0, 0, ROOF)):
            panel(K, [(-.92, y0), (.92, y0), (.92, y1), (-.92, y1)], .07, .06, "gore", "iron", r=.12)
    with K.at(T(0, 0, ROOF)):
        panel(K, [(-.95, -.98), (.95, -.98), (.95, -.08), (-.95, -.08)], .07, .06, "gore", "iron", r=.12)
    tendrils(K, (0, 4.1, ROOF + .03), 1.25, 7, .10, seed=4)
    K.ball((0, 4.1, ROOF + .02), (.32, .32, .16), "flesh", 12, 6)
    skull_pole(K, (-.05, 4.55, ROOF), 1.25, .36)
    # pipes
    for y0, y1 in ((3.15, 4.75), (.72, 2.4)):
        hose(K, [(-.98, y1, ROOF + .08), (-.98, (y0 + y1) / 2, ROOF + .09), (-.98, y0, ROOF + .08)], .075)
        K.prism([(-1.28, y0 - .22), (-.6, y0 - .22), (-.78, y0 + .08), (-1.12, y0 + .08)], ROOF - .02, ROOF + .2, "iron", .04)
    hose(K, [(-.98, -.05, ROOF + .08), (-.8, -.3, ROOF + .09), (.1, -.42, ROOF + .09), (.36, -.6, ROOF + .09), (.38, -1.15, ROOF + .08)], .08)
    # the chained dead in the middle bay
    z = ROOF + .07
    skull(K, (.35, 1.05, z + .05), .4, (.15, -.2, 1), up=(-.5, 1, 0))
    K.tube([(.28, 1.2, z), (.05, 1.6, z + .05), (-.2, 2.0, z)], .045, "bone", 6, 6)
    for i in range(5):
        c = Vector((.2, 1.33, z)).lerp(Vector((-.08, 1.8, z)), i / 4)
        d = Vector((.86, .5, 0))
        w = .30 - .035 * abs(i - 1.5)
        K.tube([c - d * w - Vector((0, 0, .04)), c - d * w * .6 + Vector((0, 0, .06)), c + Vector((0, 0, .09)), c + d * w * .6 + Vector((0, 0, .06)), c + d * w - Vector((0, 0, .04))], .026, "bone", 5, 6)
    for P in ([(.45, 1.45, z), (.72, 1.7, z + .04), (.6, 2.1, z)], [(0, 1.2, z), (-.35, 1.05, z + .04), (-.62, 1.3, z)], [(-.25, 2.0, z), (-.5, 1.9, z + .05), (-.7, 2.2, z)], [(-.15, 2.05, z), (.1, 2.2, z + .04), (.4, 2.28, z)]):
        K.tube(P, [.045, .035, .04], "bone", 5, 6)


def chimneys():
    """Stub chimneys, two behind the hatch and two at the back: they pump by turns at work."""
    for i, at in enumerate((((-.52, -.8, 0, .95, .17), (1.86, 4.65, -.08, .82, .15)), ((-.12, -.8, 0, .95, .17), (-1.86, 4.65, -.08, .82, .15)))):
        with put(K, f"pump{i}", .68 + .03 * i, .73 + .03 * i, move=(0, 0, 1.6)):
            for x, y, z, h, r in at:
                cone(K, (x, y, ROOF + z), h, r)
                K.cyl((x, y, ROOF - .55), (x, y, ROOF + z), r * 1.1, "dark", n=8, bevel=0)
        K.key("work", f"pump{i}", *beat(.34, i))


def fire_in_roof():
    """WORK: the vents along the eaves breathe fire by turns. MAKE: the roof plates fill with glow from the back to the front, bar by bar."""
    for g in (0, 1):
        K.part(f"vent{g}", (0, 0, ROOF))
        K.key("work", f"vent{g}", *[(t, dict(move=(0, 0, (.115, .03)[int(t + g) % 2]))) for t in range(5)])
        K.aside.add(f"vent{g}")
        with K.on(f"vent{g}"):
            for y0, y1 in (((3.05, 3.9), (.75, 1.35)), ((1.5, 2.3), (-.9, -.2)))[g]:
                for s in (1, -1):
                    for i in range(4):
                        K.box((s * 1.72, y0 + (i + .5) * (y1 - y0) / 4, ROOF - .01), (.20, (y1 - y0) / 4 - .025, .13), "forge", 0)
    bars = [y for a, b, n in ((4.63, 3.32, 3), (2.23, .84, 3), (-.20, -.87, 2)) for y in [(a + (b - a) * (i + .5) / n, abs(b - a) / n - .085) for i in range(n)]]
    for k, (y, d) in enumerate(bars):
        K.part(f"fill{k}", (0, y, ROOF - .07))
        up, n = dict(move=(0, 0, .105)), len(bars)
        K.key("make", f"fill{k}", *([(0, {})] + [(k, {})] * bool(k) + [(k + .7, up), (n, up)]), ease=False)
        K.aside.add(f"fill{k}")
        with K.on(f"fill{k}"):
            for x in (-.53, 0, .53):
                K.box((x, y, ROOF - .07), (.46, d, .05), "glow", 0)


def jaws():
    """The two halves of the roof over the fore hall: raised octagon with the hatch, falling off to the gable."""
    prof = [(-W, CUT), (W, CUT), (W, 2.46), (W - .1, 2.6), (1.95, ROOF), (-1.95, ROOF), (-W + .1, 2.6), (-W, 2.46)]
    K.loft([[(x, y, z) for x, z in prof] for y in (MOUTH - .02, -5.2)], "gore")
    oct1 = [(-1.05, -5.55), (1.05, -5.55), (1.85, -4.9), (1.85, -2.0), (1.2, -1.3), (-1.2, -1.3), (-1.85, -2.0), (-1.85, -4.9)]
    K.plate(oct1, [(0, ROOF - .3, "iron"), (0, ROOF + .12, "gore"), (.30, 3.3, "gore"), (.36, 3.36, "gold"), (.44, 3.36, "gold"), (.46, 3.32, "iron"), (.52, 3.32, "iron")], .05, 1)
    # greebled skirt of the octagon
    for s in (1, -1):
        for y in (-2.5, -3.2, -3.9):
            K.box((s * 1.80, y, 2.98), (.14, .44, .16), "rust", .02)
        with K.at(T(s * 1.45, -1.62, 3.05), rz(-s * 45)):
            K.box((0, 0, 0), (.62, .24, .34), "gold", .05)
            K.box((0, .1, 0), (.36, .12, .18), "dark", .02)
    K.box((0, -1.33, 3.0), (1.6, .2, .34), "rust", .04)
    for i in range(6):
        K.box((-.62 + i * .25, -1.23, 3.0), (.1, .1, .3), "dark", .015)
    # roof of the fore hall under the gable
    prof = [(-2.11, CUT), (2.11, CUT), (2.10, 2.42), (1.45, 3.02), (-1.45, 3.02), (-2.10, 2.42)]
    K.loft([[(x, y, z) for x, z in prof] for y in (-5.0, -6.6)], "gore")
    ramp = [[(-2.06, -6.05, CUT), (2.06, -6.05, CUT), (2.06, -6.05, 2.42), (1.43, -6.05, 2.98), (-1.43, -6.05, 2.98), (-2.06, -6.05, 2.42)],
            [(-2.10, -6.74, CUT), (2.10, -6.74, CUT), (2.10, -6.74, 2.47), (.74, -6.74, 3.65), (-.74, -6.74, 3.65), (-2.10, -6.74, 2.47)]]
    K.loft(ramp, "iron")
    M, a, b, H = quad((-.72, -6.80, 3.70), (.72, -6.80, 3.70), (-1.2, -6.05, 2.98), (1.2, -6.05, 2.98))
    with K.at(M):
        K.box((0, H / 2, .02), (.62, H - .1, .07), "iron", .03)
        studs(K, [(x, .15 + i * .24, .05) for x in (-.24, .24) for i in range(4)], .055, "dark")
        skull(K, (0, .3, .08), .32, (0, 0, 1), "gold", up=(0, 1, 0))
        K.box((0, H, .02), (1.5, .08, .1), "gold", .02)
        for s in (1, -1):
            with K.at(T(s * .52, .5, .02)):
                K.prism([(-.16, -.25), (.16, -.25), (0, .3)], 0, .05, "gold", .01)
    # beast skulls slumped on the slopes
    for s in (1, -1):
        c, n = Vector((s * 1.62, -5.95, 2.92)), Vector((s * .62, -.25, .74)).normalized()
        skull(K, c, .95, n, "bone", up=(-s * .5, 1, .5))
        for q in (1, -1):                                # its horns
            h = n.cross(Vector((-s * .5, 1, .5))).normalized() * q
            K.tube([c + h * .3 + n * .05 + Vector((0, .15, 0)), c + h * .62 + Vector((0, .42, .06)), c + h * .55 + n * .16 + Vector((0, .78, 0))], [.10, .07, .01], "bone", 6, 5)
        tendrils(K, (s * 1.25, -5.35, 2.97), .75, 4, .06, seed=8 + s, fork=False)
        with K.on(f"chim{'LR'[s > 0]}"):
            cone(K, (s * .55, -5.72, 3.02), .85, .17)
            K.cyl((s * .55, -5.72, 2.5), (s * .55, -5.72, 3.02), .187, "dark", n=8, bevel=0)
        for y, L_ in ((-6.4, .8), (-5.75, .72), (-4.7, .8)):
            thorn(K, (s * 2.05, y, 2.46), (s, 0, .45 if y < -5 else .7), L_, .09)
        thorn(K, (s * 1.8, -3.1, 3.02), (s, 0, .62), .85, .09)
        for y in (-2.35, -4.95):
            spear(K, (s * 1.42, y, 3.28), .98)
        spear(K, (s * 1.85, -5.35, 2.70), 1.1)
        # the inner side, seen when the jaws are open: a ribbed palate, fangs along the joint
        with K.at(scale(s, 1, 1)):
            K.box((1.05, -3.46, CUT - .01), (2.02, 3.40, .05), "gut", 0)
            K.box((1.02, -5.95, CUT - .01), (1.94, 1.50, .05), "gut", 0)
            for i in range(7):
                K.box((1.03, -2.05 - i * .72, CUT - .06), (1.80, .17, .13), ("iron", "rust")[i % 2], 0)
            K.box((.10, -4.2, CUT - .05), (.13, 4.7, .12), "gold", 0)
            for i in range(8):
                y = -2.05 - i * .60 - .30 * (s < 0)
                K.spike((.12, y, CUT - .06), (.10 + .02 * (i % 2), y, CUT - .74 + .12 * (i % 2)), .10, "bone", (.05, 0, 0), 4, 3)


def hatch():
    """The hatch on the octagon, one half to each jaw. WORK: the halves pump by turns, with fire under them and in their fields."""
    with K.at(T(0, -3.42, 3.32)):
        panel(K, [(-.8, -1.42), (.8, -1.42), (1.2, -1.0), (1.2, 1.0), (.8, 1.42), (-.8, 1.42), (-1.2, 1.0), (-1.2, -1.0)], .1, .13, teeth=(0, 4, 2, 6), sink=.03)
        for y in (-.8, .8):
            K.box((0, y, .07), (1.15, .42, .1), "iron", .03)
            for x in (-.27, .27):
                K.box((x, y, .13), (.4, .14, .1), "steel", .03)
            studs(K, [(x, y + q, .12) for x in (-.5, .5) for q in (-.13, .13)], .03, "steel")
        with K.one_half("L"):
            K.box((0, 0, .05), (.09, 2.3, .06), "gold", .015)
            K.box((0, 0, .06), (.34, .34, .1), "iron", .03, rz(45))
        for i, s in enumerate((1, -1)):
            side = "RL"[i]
            K.part(f"fire{side}", (s * .55, 0, 0))
            K.key("work", f"fire{side}", (0, dict(move=(0, 0, .085))), (4, dict(move=(0, 0, .085))))
            K.aside.add(f"fire{side}")
            K.under(f"fire{side}", f"hat{side}")
            with K.at(scale(s, 1, 1)):
                with K.on(f"fire{side}"):
                    K.prism([(.035, -1.23), (.72, -1.23), (1.02, -.92), (1.02, .92), (.72, 1.23), (.035, 1.23)], -.09, -.025, "rift", 0)
                with K.on(f"hat{side}"):
                    K.prism([(.03, -1.34), (.77, -1.34), (1.13, -.97), (1.13, .97), (.77, 1.34), (.03, 1.34)], -.50, -.035, "rift", 0)
            K.key("work", f"hat{side}", *beat(.30, i))


def gable():
    """The front: gable frame and gate, one half to each jaw."""
    # gable frame, one thick bent beam
    out = [(-2.22, -.14), (-2.17, 2.50), (-.72, 3.78), (.72, 3.78), (2.17, 2.50), (2.22, -.14)]
    inn = [(-1.60, -.14), (-1.60, 2.10), (-.52, 3.28), (.52, 3.28), (1.60, 2.10), (1.60, -.14)]
    L = []
    for (ox, oz), (ix, iz) in zip(out, inn):
        o, i = Vector((ox, oz)), Vector((ix, iz))
        d = (i - o).normalized()
        S = [(o, -6.75), (o, -7.36), (o + d * .07, -7.46), (i - d * .07, -7.46), (i, -7.38), (i, -6.75)]
        L.append([(p.x, y, p.y) for p, y in S])
    K.loft(L, "iron")
    K.sweep([(x * .995, -7.40, z - (.0 if z > 0 else 0)) for x, z in inn], [(-.07, -.10), (.07, -.10), (.07, .05), (.03, .09), (-.03, .09), (-.07, .05)], "gold", up=(0, -1, 0))
    for (ax, az), (bx, bz), ts in ((out[0], out[1], (.35, .7)), (out[1], out[2], (.5,)), (out[3], out[4], (.5,)), (out[4], out[5], (.3, .65))):
        i0, i1 = {out[0]: (0, 1), out[1]: (1, 2), out[3]: (3, 4), out[4]: (4, 5)}[(ax, az)]
        for k in ts:                                          # clamps across the frame
            o, i = Vector(out[i0]).lerp(Vector(out[i1]), k), Vector(inn[i0]).lerp(Vector(inn[i1]), k)
            c, d = (o + i) / 2, i - o
            K.box((c.x, -7.43, c.y), (d.length * .94, .16, .17), "dark", .04, ry(-degrees(atan2(d.y, d.x))))
            K.box((o.x, -7.08, o.y), (.10, .62, .17), "dark", .03, ry(-degrees(atan2(d.y, d.x))))
    mid = [(Vector(o) + Vector(i)) / 2 for o, i in zip(out, inn)]
    for a, b, n in ((0, 1, 7), (1, 2, 5), (2, 3, 4), (3, 4, 5), (4, 5, 7)):
        for i in range(n):
            p = mid[a].lerp(mid[b], (i + .5) / n)
            studs(K, [(p.x, -7.45, p.y)], .072, "dark" if i % 2 else "steel", (0, -1, 0))
    for s in (1, -1):
        skull(K, (s * 1.92, -7.5, 1.95), .38, (0, -1, 0), "gold")
        thorn(K, (s * 2.12, -7.2, 2.55), (s, -.25, .62), 1.45, .15)
        thorn(K, (s * 1.70, -7.0, 2.98), (s, 0, .75), 1.15, .12)
        thorn(K, (s * 1.22, -7.0, 3.38), (s * .9, 0, .9), 1.0, .11)
        for x, z, q in ((1.95, .95, .5), (1.95, .30, .5), (1.50, 2.72, .5), (.95, 3.30, .5)):
            thorn(K, (s * x, -7.42, z), (s * .1, -1, .0), .62, .065)
    with K.one_half("R"):
        skull(K, (0, -7.52, 3.50), .56)
        K.tube([(0, -7.62, 3.32), (.03, -7.68, 3.08), (-.03, -7.62, 2.86)], [.07, .06, .015], "red", 7, 6, flat=1.5)
    skull_pole(K, (0, -7.05, 3.70), 1.52, .36, two=True)
    # gate: two leaves behind the frame
    y = -6.95
    inn2 = [(-1.34, -.14), (-1.34, 1.94), (-.44, 2.98), (.44, 2.98), (1.34, 1.94), (1.34, -.14)]
    K.loft([[(ix, -7.36, iz), (jx, y - .06, jz), (jx * 1.02, y - .02, jz + .02), (ix * 1.05, y - .02, iz + .05), (ix * 1.05, -7.3, iz + .05)] for (ix, iz), (jx, jz) in zip(inn, inn2)], "dark")
    with K.at(T(0, y, 0), FRONT, scale(.86, .90, 1)):
        for s in (1, -1):
            with K.at(scale(s, 1, 1)):
                panel(K, [(.03, -.05), (1.60, -.05), (1.60, 2.12), (.54, 3.28), (.03, 3.28)], .11, .12, teeth=(0, 1), under=.1)
                studs(K, [(.3 + .26 * i, .18, .02) for i in range(5)], .035, "steel")
                for q in (.55, 1.55):                          # hinges
                    K.box((1.38, q, .08), (.46, .16, .14), "iron", .03)
                # inner side: back plate, bars, fangs along the joint
                K.prism([(.03, -.05), (1.60, -.05), (1.60, 2.12), (.54, 3.28), (.03, 3.28)], -.15, -.09, "gut", 0)
                for q in (.35, 1.25, 2.1):
                    K.box((.85, q, -.18), (1.50, .20, .10), ("iron", "rust")[q == 1.25], 0)
                K.box((.10, 1.6, -.17), (.13, 3.2, .10), "gold", 0)
                for i in range(4):
                    q = .55 + i * .72 + .3 * (s < 0)
                    K.spike((.12, q, -.16), (.12, q, -.62), .09, "bone", (.04, 0, 0), 4, 3)
        # two hanging swords
        for x in (-.62, .56):
            K.prism([(x - .05, .95), (x, .8), (x + .05, .95), (x + .05, 1.95), (x - .05, 1.95)], .06, .11, "steel", .015)
            K.box((x, 1.98, .09), (.36, .07, .08), "gold", .02)
            K.cyl((x, 1.98, .09), (x, 2.26, .09), .035, "rust", n=6)
            K.ball((x, 2.29, .09), .055, "gold", 8, 5)
        with K.one_half("R"):                                 # ring lock
            K.ring((0, .72, .16), .24, .05, "gold", n=18, ns=6)
            K.box((0, .72, .13), (.12, .44, .12), "gold", .02)
        chain(K, [(-.55, 2.75, .14), (-.35, 2.2, .16), (-.28, 1.6, .16)], .26)
        chain(K, [(-.55, 2.75, .14), (0, 2.95, .17), (.6, 2.72, .14)], .26)
        festoon(K, (.05, .95, .16), (1.45, 1.35, .14), .28, .26, 2, .30, (0, 0, 1), (0, -1, 0))
        for i, (a, b) in enumerate(((-.42, 1.62), (-.14, 1.66), (-.28, 1.42), (-.44, 1.20), (-.13, 1.24), (0, 2.72))):
            skull(K, (a, b, .20), .30, (.15 * (i % 3 - 1), 0, 1), up=(0, 1, 0))


def hall():
    """What the jaws hide: the hollow fore hall with its ribbed walls, a floor over embers, and the warp gate in its back wall. Free between x = -2 and 2."""
    F0, F1 = -.18, -.115                                     # the game's own floor: lower near the gate of the warp, higher from y = -5.2 on
    K.box((0, -3.45, -.222), (4.16, 3.46, .05), "rift", 0)
    K.box((0, -5.90, -.172), (3.84, 1.36, .06), "rift", 0)
    rng = random.Random(5)
    for j in range(5):                                         # flags with open joints, two of them gone
        for i in range(4):
            if (i, j) not in ((1, 1), (2, 3)):
                K.box((-1.545 + i * 1.03, -2.09 - j * .69, F0 - .03), (1.005 - rng.uniform(0, .03), .665 - rng.uniform(0, .03), .06), ("slate", "gore", "slate")[(i + 2 * j) % 3], 0, rz(rng.uniform(-1.2, 1.2)))
            else:
                for q in range(3):
                    K.box((-1.545 + i * 1.03, -2.09 - j * .69 + (q - 1) * .21, F0 - .03), (1.02, .07, .05), "iron", 0)
    for j in range(2):
        for i in range(3):
            K.box((-1.36 + i * 1.36, -5.60 - j * .76, F1 - .06), (1.325, .735, .12), ("gore", "slate")[(i + j) % 2], 0, rz(rng.uniform(-1.5, 1.5)))
    K.box((0, -7.13, F1 - .065), (4.0, .74, .12), "dark", 0)
    for s in (1, -1):
        with K.at(scale(s, 1, 1)):
            K.box((2.172, -3.46, 1.07), (.05, 3.46, 2.64), "gore", 0)
            K.box((2.13, -3.46, 1.07), (.05, 3.46, 2.64), "gut", 0)
            K.loft([[(x, y, z) for x, z in ((2.05, -.25), (2.14, -.25), (2.10, CUT - .005), (2.05, CUT - .005))] for y in (-5.0, -6.74)], ["gore"])
            K.box((2.055, -5.97, 1.05), (.04, 1.50, 2.62), "gut", 0)
            for i in range(6):                                 # ribs
                K.box((2.075, -1.98 - i * .65, 1.05), (.11, .15, 2.64), "iron", 0)
                K.box((2.06, -1.98 - i * .65, .12), (.12, .24, .60), "dark", 0)
            for y in (-5.75, -6.45):
                K.box((2.03, y, 1.05), (.06, .16, 2.62), "iron", 0)
            K.box((2.075, -3.46, 2.24), (.13, 3.44, .18), "gold", 0)
            K.box((2.075, -3.46, 1.26), (.10, 3.44, .09), "rust", 0)
            for i in range(5):
                skull(K, (2.16, -2.305 - i * .65, 1.72), .40, (-1, 0, .1))
            for i in (1, 3):
                festoon(K, (2.09, -2.05 - i * .65, 1.15), (2.09, -2.56 - i * .65, 1.15), .42, .24, 0, face=(-1, 0, 0))
            # the side wall outside, beside the gable
            with K.at(SIDE, T(0, 0, 2.12)):
                panel(K, [(-6.65, .12), (-5.45, .12), (-5.45, 1.6), (-5.85, 2.05), (-6.65, 2.05)], .1, .1, teeth=(0,))
                festoon(K, (-6.5, 1.4, .1), (-5.6, 1.5, .1), .3, .18, 2, .26, (0, 0, 1), (0, -1, 0))
                for i in range(2):
                    K.box((-6.35 + i * .5, 2.26, .0), (.4, .16, .1), "rust", .02)
            K.box((1.72, MOUTH - .10, 1.2), (.24, .16, 2.9), "iron", 0)
    K.box((0, MOUTH - .035, 1.2), (4.2, .05, 2.9), "gut", 0)
    with K.at(T(0, MOUTH - .05, 1.28), FRONT):
        K.revolve([(1.13, 0, "dark"), (1.13, .16, "gold"), (1.20, .24, "gold"), (1.27, .22, "gold"), (1.42, .22, "iron"), (1.49, .12, "iron"), (1.49, 0, "iron"), (1.13, 0, "iron")], "iron", 20, sy=.95, caps=False)
        for a in range(0, 360, 40):
            M = rz(a + 10)
            with K.at(scale(1, .95, 1), M):
                C.hook(K, (1.36, 0, .15), (-1, 0, .02), .62, .11, (0, 0, .05), "bone", 1)
        skull(K, (0, 1.30, .04), .56, (0, 0, 1), "gold", up=(0, 1, 0))
        rift(K, "warpgate", (0, 0, -.10), 1.14, up=.21, sy=.95, n=24)


def bastion_body(s):
    with K.at(scale(s, 1, 1)):
        K.loft([[(x, y, Z0) for x, y in BOT][::-1], [(x, y, Z1) for x, y in TOP][::-1]], "iron")
        # top: gold rim round a sunken gore deck
        with K.at(T(0, 0, Z1)):
            K.plate([Vector(p) for p in [(2.16, -4.82), (2.77, -4.82), (3.72, -3.06), (2.77, -1.25), (2.16, -1.25)]],
                    [(.10, -.16, "iron"), (0, -.12, "iron"), (0, .04, "gold"), (.05, .10, "gold"), (.15, .10, "gold"), (.19, .05, "gold"), (.24, .05, "gore")], .06, 2)


TOP = [(2.16, -1.35), (2.72, -1.35), (3.60, -3.06), (2.72, -4.72), (2.16, -4.72)]
BOT = [(2.16, -.85), (3.62, -.85), (4.86, -3.10), (3.62, -5.35), (2.16, -5.35)]
Z0, Z1 = -.12, 2.42


def bastion(s):
    top, bot = TOP, BOT
    def at(i, t, off=0.0):
        a, b = Vector((*bot[i], Z0)), Vector((*top[i], Z1))
        return a.lerp(b, t)
    with K.at(scale(s, 1, 1)):
        # leaning armoured faces: 1-2 looks to the back, 2-3 to the front, short 0-1 / 3-4
        for i, j, kind in ((2, 1, "maw"), (3, 2, "lock"), (1, 0, "wall"), (4, 3, "wall")):
            M, w0, w1, H = quad(at(i, 0), at(j, 0), at(i, 1), at(j, 1))
            with K.at(M):
                e = .24 if kind != "wall" else .12
                panel(K, [(-w0 + e, .10), (w0 - e, .10), (w1 - e * .9, H - .22), (-w1 + e * .9, H - .22)], .12 if kind != "wall" else .09, .11, teeth=(0, 1, 3) if kind != "wall" else (0,))
                if kind == "maw":
                    with K.at(T(0, H - .16, .08)):
                        flayed(K, 1.35, 1.75, maw=True)
                    festoon(K, (-w0 + .5, .95, .1), (w0 - .5, .95, .1), .35, .25, 1, .3, (0, 0, 1), (0, -1, 0))
                elif kind == "lock":
                    K.prism([(-.26, .55), (.26, .55), (.26, H - .3), (-.26, H - .3)], .0, .13, "iron", .04)
                    K.prism([(-.09, .95), (.09, .95), (.09, H - .75), (-.09, H - .75)], .11, .16, "dark", .02)
                    studs(K, [(x, .7 + k * .28, .13) for x in (-.19, .19) for k in range(6)], .035, "steel")
                    K.box((0, H - .28, .12), (.62, .24, .16), "iron", .04)
                    for y, sag in ((H - .55, .42), (1.05, .42)):
                        festoon(K, (-w0 + .55 + (y > 1.5) * .15, y, .14), (w0 - .55 - (y > 1.5) * .15, y, .14), sag, .25, 2, .30, (0, 0, 1), (0, -1, 0))
                else:
                    for q in range(3):
                        festoon(K, (-w0 + .25, .6 + q * .5, .07), (w0 - .3, .6 + q * .5, .07), .16, .27, 0, face=(0, 0, 1), down=(0, -1, 0))
        # corner pillars with clawed feet
        for i in (1, 2, 3):
            a, b = at(i, 0), at(i, 1)
            c = Vector((3.05, -3.08, 0))
            o = Vector((a.x - c.x, a.y - c.y, 0)).normalized()
            if i != 2:
                o = Vector((.62, 1 if i == 1 else -1, 0)).normalized()
            M = aim(a + o * .02, b + o * .02, o)
            H = (b - a).length
            with K.at(M):
                K.box((0, .02, H * .5 - .02), (.34, .30, H * .99), "iron", .06)
                for z in (.35, .58, .81):
                    K.box((0, .14, H * z), (.40, .14, .09), "dark", .02)
                K.box((0, .16, .62), (.22, .20, .95), "steel", .04, rx(6))
                K.box((0, .24, .30), (.34, .26, .34), "gold", .05, rx(6))
                K.box((0, .28, .02), (.26, .24, .3), "steel", .06, rx(6), taper=.9)
                K.box((0, .15, H * .47), (.16, .10, .16), "dark", .02, rz(0) @ ry(45))
            p = at(i, .60) + o * .15
            thorn(K, p, o + Vector((0, 0, .45)), .80 if i != 2 else .78, .10)
            q = at(i, 1)
            K.box((q.x, q.y, Z1 + .05), (.26, .26, .16), "gold", .05, rz(45))


def deck(s):
    """What stands on a bastion: it sinks into it before the jaw comes down there."""
    with K.at(scale(s, 1, 1)):
        for x, y in ((2.62, -1.55), (3.28, -2.75), (2.62, -4.52)):
            spear(K, (x, y, Z1 + .04), 1.05)
        chain(K, [(2.5, -1.5, Z1 + .1), (2.75, -2.1, Z1 + .1), (2.6, -2.45, Z1 + .1)], .26)
        chain(K, [(3.45, -3.05, Z1 + .1), (3.3, -3.0, Z1 + .1), (3.2, -3.2, Z1 + .1)], .26)
        chain(K, [(2.75, -4.6, Z1 + .1), (2.6, -4.2, Z1 + .1), (2.45, -3.9, Z1 + .1)], .26)
    z = Z1 + .05
    if s < 0:                                              # two domes on a riveted plate
        with K.at(T(-2.40, -3.08, z)):
            K.box((0, 0, .06), (.78, 1.55, .16), "iron", .05)
            studs(K, [(x, y, .14) for x in (-.32, .32) for y in (-.66, -.22, .22, .66)], .035, "steel")
            for i, y in enumerate((-.36, .36)):
              with K.at(T(0, y, 0)):
                K.part(f"dome{i}", (0, 0, .12))                # fire breaks through the domes while something is studied
                K.under(f"dome{i}", "deckL"); K.aside.add(f"dome{i}")
                K.key("study", f"dome{i}", *[(q * 1.5, dict(move=(0, 0, .004), size=(1.03, 1.24)[(q + i) % 2])) for q in range(5)])
                with K.on(f"dome{i}"):
                    K.revolve([(.225, .13), (.215, .29), (.135, .375), (.02, .405)], "rift", 14)
                K.revolve([(.34, .1, "gold"), (.34, .17, "gold"), (.29, .2, "gold"), (.27, .17, "dark"), (.24, .31, "dark"), (.15, .41, "dark"), (.03, .45, "dark")], "dark", 16)
        skull_pole(K, (-3.40, -3.08, z), .42, .36, (-1, 0, .1))
    else:                                                  # warp basin with the sarcophagus over it
        with K.at(T(2.42, -3.15, z)):
            K.plate(rect(1.0, 1.9), [(0, -.02, "iron"), (0, .13, "iron"), (.05, .17, "gold"), (.12, .17, "gold"), (.14, .05, "dark")], .05, 2)
            with K.on("warpl"):
                K.box((0, 0, .065), (.73, 1.63, .05), "warp", 0)
            K.part("pool", (0, 0, .01))
            K.under("pool", "deckR"); K.aside.add("pool")
            K.key("study", "pool", *[(q * 1.5, dict(move=(0, 0, .125), size=((.55, .45, 1), (1, 1, 1))[q % 2])) for q in range(5)])
            with K.on("pool"):
                K.prism([(-.35, -.60), (-.16, -.80), (.20, -.79), (.35, -.55), (.35, .62), (.14, .80), (-.22, .79), (-.35, .52)], -.02, .03, "rift", 0)
        c, z = Vector((2.17, -2.63, 0)), z - .0875              # (the old clip swings downwards from here)
        with K.on("satellite_1"):                              # floats up and down in the idle clip
            K.tube([c + Vector((.12, -.1, z - .25)), c + Vector((.16, -.05, z + .5)), c + Vector((0, .02, z + 1.1))], [.13, .09, .12], "flesh", 8, 8)
            for a in (40, 160, 280):
                d = Vector((cos(radians(a)), sin(radians(a)), 0))
                K.tube([c + d * .42 + Vector((.1, -.1, z - .22)), c + d * .22 + Vector((.08, 0, z + .45)), c + d * .15 + Vector((0, 0, z + 1.05))], [.06, .04, .05], "rust", 6, 6)
            with K.at(T(c.x, c.y, z + 1.05), rx(6)):
                K.prism([(-.18, -.55), (.18, -.55), (.32, .2), (.2, .5), (-.2, .5), (-.32, .2)], 0, .26, "iron", .05)
                K.prism([(-.12, -.45), (.12, -.45), (.23, .18), (.14, .4), (-.14, .4), (-.23, .18)], .24, .30, "dark", .02)
                K.prism([(-.03, -.35), (.03, -.35), (.03, .3), (-.03, .3)], .29, .33, "gold", 0)
                K.prism([(-.12, .08), (.12, .08), (.12, .14), (-.12, .14)], .29, .335, "gold", 0)
        skull(K, (3.25, -3.1, z + .2075), .36, (.5, 0, 1), "gold", (1, 0, 0))


def extras():
    # hoses from the hall into the ground, left side
    for i, y in enumerate((-.35, -.78)):
        hose(K, [(-2.1, y, 1.75 - i * .1), (-2.65, y + .05, 1.72 - i * .15), (-3.0, y + .3, 1.0), (-3.05, y + .42, .3), (-3.1, y + .45, -.12)], .13)
        K.ring((-2.22, y, 1.75 - i * .1), .17, .05, "gold", (1, 0, 0), 12, 5)
    # ribbed conveyor arcs beside the gate
    for s in (1, -1):
        P = [(s * 2.86, -4.95, 1.15), (s * 2.86, -5.6, 1.20), (s * 2.86, -6.2, .95), (s * 2.86, -6.65, .45), (s * 2.86, -6.85, -.13)]
        if s < 0:
            continue
        C = [spline(P, i / 14) for i in range(15)]
        K.sweep(C, [(-.26, -.10), (.26, -.10), (.26, .08), (.2, .08), (.2, .03), (-.2, .03), (-.2, .08), (-.26, .08)], "iron", up=(0, -.6, .8))
        for i in range(14):
            a, b = C[i], C[i + 1]
            with K.at(aim((a + b) / 2, b, (1, 0, 0))):
                K.box((0, 0, 0), (.13, .40, .14), "rust", .02, rz(0))
        for q in (.35, .7):
            p = spline(P, q)
            K.box((p.x, p.y + .12, p.z * .5 - .1), (.2, .2, p.z), "dark", .03)


def foot():
    """Blade spire on its flesh-grown foot."""
    with K.on("spire"), K.at(T(-2.80, -5.96, -.12)):
        spire(K, 7.85, mask=True)
    K.organic([("ball", (-2.85, -6.3, -.02), (.55, 1.0, .20)), ("ball", (-2.75, -7.05, -.02), (.36, .40, .16)),
               ("limb", [(-3.1, -5.6, .0), (-3.35, -6.0, .35), (-3.18, -6.3, .7)], [.16, .12, .04]), ("limb", [(-2.7, -7.1, .0), (-2.4, -7.2, .22), (-2.35, -6.9, .5)], [.12, .09, .03]),
               ("limb", [(-3.05, -6.8, .05), (-3.3, -7.1, .3), (-3.12, -6.9, .75)], [.13, .09, .03])], "flesh", voxel=.06, tris=650, bumps=.04, bump_size=.25)


def grip(fn):
    """In a jaw the whole thing goes to one half."""
    def f(K, *a, **k):
        if not K.jaw or K._bone:
            return fn(K, *a, **k)
        with K.one_half():
            return fn(K, *a, **k)
    f._whole = True
    return f


def spiky(fn):
    """Thorns, spears and poles on fixed parts go up by themselves, after what they stand on; those on a jaw hang on <jaw>s."""
    def f(K, *a, **k):
        if K._bone:
            return fn(K, *a, **k)
        old = K._split, K._cell, K.suf
        if K.jaw:
            K.suf = "s"
        elif K._split is not None:
            K._split, K._cell = SPIKES, [None]
        try:
            return fn(K, *a, **k)
        finally:
            K._split, K._cell, K.suf = old
    f._whole = True
    return f


count, wrap = tally(K, None)
C.skull = small_skull(C.skull)
link = C.chain
C.chain = lambda K, pts, size=.16, *a, **k: link(K, pts, size * 1.24, *a, **k)
for f in ("thorn", "spear", "cone", "skull", "chain", "skull_pole", "hose", "flayed", "tendrils", "spire", "panel", "tooth", "eye_star", "hook"):
    g = wrap(f, getattr(C, f))
    setattr(C, f, g); globals()[f] = g
C.skull = skull = grip(whole(C.skull))
wholes("chain flayed tendrils panel hose festoon eye_star", globals(), vars(C))
thorn, spear, skull_pole = (spiky(grip(whole(f))) for f in (thorn, spear, skull_pole))

LIGHTS(K, "lamp", .95)
side = lambda c: 1 if c.x > 0 else -1
bay = lambda c: 0 if c.y > 2.66 else 1 if c.y > .18 else 2
first = lambda c, p: c                                      # order: by the cell's own numbers
spikes = pieces(K, "spike", .78, .91, lambda c: (-int((c.y + 9) // 2.4), side(c)), out=.5, up=1.3, dur=.035, order=first)
spikes.__enter__()
SPIKES, K._split = K._split, None

# the jaws, their hatches, thorns and chimneys
for s in (1, -1):
    q = "LR"[s > 0]
    K.part(f"lid{q}", (s * 2.0, -3.6, 2.6))
    put(K, f"lid{q}", .66 + .03 * (s < 0), .735 + .03 * (s < 0), move=(s * 1.4, 0, 2.2), turn=s * 35, new=False)
    K.part(f"gab{q}", (s * 2.2, -6.75, 0))
    put(K, f"gab{q}", .75 + .03 * (s < 0), .82 + .03 * (s < 0), move=(s * .5, -2.2, 1.2), turn=s * 20, axis=(0, 0, 1), new=False)
    grow(K, f"lids{q}", .86, .92, (s * 1.2, -4.0, 2.55)); K.under(f"lids{q}", f"lid{q}")
    grow(K, f"gabs{q}", .87, .93, (s * 1.7, -7.1, 2.1)); K.under(f"gabs{q}", f"gab{q}")
    K.part(f"hat{q}", (s * .6, -3.42, 3.3)); K.under(f"hat{q}", f"lid{q}")
    K.part(f"chim{q}", (s * .55, -5.72, 3.0)); K.under(f"chim{q}", f"lid{q}")
    K.key("work", f"chim{q}", *beat(.34, int(s > 0)))
    put(K, f"deck{q}", .60 + .02 * (s < 0), .65 + .02 * (s < 0), pivot=(s * 2.7, -3, 2.4), move=(0, 0, 1.1))
    K.part(f"arm{q}", (s * 2.10, -6.77, 0))                   # the beams that hold the gable out, folded up inside its frame
    with K.on(f"arm{q}"):
        for z in (.50, 1.72):
            K.box((s * 2.10, -7.07, z), (.15, .56, .22), "iron", 0)
K.mover("satellite_1", (2.17, -2.63, 2.5), bob=.175, seconds=3); K.under("satellite_1", "deckR")     # floats up and down in the idle clip
K.part("warpl", (2.42, -3.15, 2.5)); K.under("warpl", "deckR")
K.key("build", "warpl", (0, dict(size=NO)), (.95 * BT, dict(size=NO)), (.95 * BT + .05, {}))
rise(K, "spire", .84, .935, 8.4, (-2.80, -5.96, -.12))

# going up
with pieces(K, "plinth", .0, .05, side, sink=.7, dur=.05):
    plinth()
with pieces(K, "hull", .02, .22, bay, sink=3.5, dur=.10, order=first):
    hull()
with lamps(K, "lamp"), pieces(K, "hall", .10, .28, lambda c: 1 + side(c) if abs(c.x) > 1.9 else 1 if c.z > .05 else 3, sink=3.5, dur=.09, order=first):
    hall()
with pieces(K, "hoop", .25, .36, bay, out=0, up=3.0, dur=.06, order=first):
    hoop(2.66); hoop(.18)
boss(0, 2.66); boss(1, .18)
with pieces(K, "rear", .30, .40, lambda c: 0 if c.z > 2.1 or c.z < .5 else 1, out=1.6, up=.6, dur=.05, order=first):
    rear()
with pieces(K, "side", .34, .47, lambda c: (-int((c.y + 9) // 2), side(c)), out=1.6, up=.5, dur=.05, order=first):
    side_walls()
with pieces(K, "bastion", .40, .53, side, sink=3.4, dur=.10):
    bastion_body(1); bastion_body(-1)
with pieces(K, "armour", .48, .62, lambda c: (0 if c.y > -2.4 else 1 if c.y > -3.8 else 2, side(c)), out=1.5, up=.6, dur=.05, order=first):
    bastion(1); bastion(-1)
with pieces(K, "roof", .54, .68, lambda c: (bay(c), int(c.x > 1.1) - int(c.x < -1.1)), out=0, up=2.0, dur=.05, order=first):
    roof()
for s in (1, -1):
    with K.on("deck" + "LR"[s > 0]):
        deck(s)
chimneys(); fire_in_roof()
with K.half("lid"):
    jaws()
with K.half("hat"):
    hatch()
with K.half("gab"):
    gable()
with pieces(K, "extra", .66, .78, side, sink=2.6, dur=.07):
    extras()
with pieces(K, "foot", .83, .88, sink=1.4, dur=.05):
    foot()
K._split = SPIKES
spikes.__exit__(None, None, None)

# the jaws open
SEC = .9
for s in (1, -1):
    q = "LR"[s > 0]
    K.door(f"deck{q}", move=(s * .35, 0, -1.45), at=(0, .5), seconds=SEC)
    K.door(f"lid{q}", move=(s * .80, 0, .15), turn=s * 120, axis=(0, 1, 0), at=(.10, 1), seconds=SEC)
    K.door(f"gab{q}", move=(s * .35, -.88, 0), turn=s * 100, seconds=SEC)
    K.key("door", f"arm{q}", (0, {}), (SEC, dict(size=(1, 2.0, 1), turn=s * 25)))
K.door("spire", move=(-.40, 0, 0), turn=-25, axis=(0, 1, 0), seconds=SEC)
show_tally(K, count)
finish(K)
