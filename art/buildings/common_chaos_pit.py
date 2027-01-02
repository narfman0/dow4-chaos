"""Shared by the daemon pit and the sacrificial circle: flesh-rock mound, brass planks, spear fences, impaled remains, floor signs."""
import common_chaos as C
from common_chaos import *


def pit_materials(K, s, lip0, lip1):
    """mound = old wrinkled hide: grey-brown, meandering creases at three sizes that also dent the surface, thin blood runs, raw red above lip0..lip1.
    s = fineness (1 for the 11 m pit, 1.7 for the 6.5 m circle)."""
    crease = []

    def hide(n, l, c):
        co, sep, off, wn, sq = (n.new(k) for k in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeVectorMath", "ShaderNodeTexNoise", "ShaderNodeMapping"))
        l.new(co.outputs["Object"], sep.inputs[0])
        wn.inputs["Scale"].default_value, wn.inputs["Detail"].default_value = .9 * s, 4      # bends every line, so that none runs straight down
        l.new(co.outputs["Object"], wn.inputs["Vector"])
        off.operation = "MULTIPLY_ADD"
        off.inputs[1].default_value = (.95 / s,) * 3
        flat, nrm, ln, sc, s3, cb, hh = (n.new(k) for k in ("ShaderNodeCombineXYZ", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "ShaderNodeVectorMath", "ShaderNodeSeparateXYZ", "ShaderNodeCombineXYZ", "ShaderNodeMath"))
        l.new(sep.outputs[0], flat.inputs[0]); l.new(sep.outputs[1], flat.inputs[1])
        nrm.operation, ln.operation, sc.operation, hh.operation = "NORMALIZE", "LENGTH", "SCALE", "MULTIPLY"
        l.new(flat.outputs[0], nrm.inputs[0]); l.new(flat.outputs[0], ln.inputs[0])
        sc.inputs["Scale"].default_value = 4.3 / s; l.new(nrm.outputs[0], sc.inputs[0]); l.new(sc.outputs[0], s3.inputs[0])
        hh.inputs[1].default_value = .42; l.new(ln.outputs["Value"], hh.inputs[0])
        l.new(s3.outputs[0], cb.inputs[0]); l.new(s3.outputs[1], cb.inputs[1]); l.new(hh.outputs[0], cb.inputs[2])   # stretched down the slope, then bent
        l.new(wn.outputs["Color"], off.inputs[0]); l.new(cb.outputs[0], off.inputs[2])
        l.new(off.outputs[0], sq.inputs["Vector"])

        def m(op, a, b=0.0, clamp=False):
            q = n.new("ShaderNodeMath"); q.operation = op; q.use_clamp = clamp
            for k, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    q.inputs[k].default_value = v
                else:
                    l.new(v, q.inputs[k])
            return q.outputs[0]

        def noise_(scale, detail=6, rough=.6):
            t = n.new("ShaderNodeTexNoise")
            t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Roughness"].default_value = scale * s, detail, rough
            l.new(sq.outputs[0], t.inputs["Vector"])
            return t.outputs[0]

        def ramp(v, lo, hi, a=0.0, b=1.0):
            r = n.new("ShaderNodeMapRange")
            for k, q in enumerate((lo, hi, a, b)):
                r.inputs[k + 1].default_value = q
            l.new(v, r.inputs[0]); return r.outputs[0]

        def fold(scale, width, detail=3):                      # 1 in a crease, 0 on the skin between
            return ramp(m("ABSOLUTE", m("SUBTRACT", noise_(scale, detail, .55), .5)), width, 0.0)

        def tint(c, f, colour):
            x = n.new("ShaderNodeMix"); x.data_type = "RGBA"
            l.new(f, x.inputs[0]); l.new(c, x.inputs[6]); x.inputs[7].default_value = srgb(colour)
            return x.outputs[2]
        big, mid, small = fold(1.3, .035, 5), fold(3.4, .05), fold(8.5, .07)
        patch = ramp(noise_(.8), .42, .60, .25, 1)               # calm and wrinkled areas
        c = tint(c, ramp(noise_(1.1), .50, .66, 0, .55), (128, 120, 103))
        c = tint(c, ramp(noise_(1.7), .54, .68, 0, .45), (82, 72, 63))
        c = tint(c, ramp(noise_(7, 3), .52, .72, 0, .4), (140, 130, 112))
        c = tint(c, m("MULTIPLY", small, m("MULTIPLY", patch, .55)), (62, 53, 46))
        c = tint(c, m("MULTIPLY", mid, m("MULTIPLY", patch, .75)), (50, 42, 38))
        c = tint(c, m("MULTIPLY", big, .72), (42, 34, 32))
        c = tint(c, m("MULTIPLY", fold(1.0, .020, 6), ramp(noise_(.7), .52, .57, 0, .75)), (92, 26, 26))   # blood in some folds
        d = (lip1 - lip0)
        h = m("ADD", sep.outputs[2], m("MULTIPLY", m("SUBTRACT", noise_(2.2, 8, .7), .5), d * 4.2))
        c = tint(c, ramp(h, lip0, lip1, 0, .82), (76, 33, 33))
        red = ramp(h, lip0, lip1)
        c = tint(c, m("MULTIPLY", red, m("MULTIPLY", mid, .7)), (40, 16, 18))
        c = tint(c, m("MULTIPLY", red, ramp(noise_(6, 5), .55, .68, 0, .45)), (118, 60, 55))
        crease.append(m("ADD", m("ADD", m("MULTIPLY", big, -1.0), m("MULTIPLY", mid, -.7)), m("ADD", m("MULTIPLY", small, -.30), m("MULTIPLY", noise_(9, 4), .25))))
        return c
    K.mat("mound", (108, 99, 85), low=(82, 73, 63), high=(152, 141, 122), rough=.66, scale=1.3 * s, bump=.75, extra=hide)
    t = K.mats[-1].node_tree
    bu = next(q for q in t.nodes if q.type == "BUMP")
    t.links.new(crease[0], bu.inputs["Height"])
    bu.inputs["Distance"].default_value = .030 / s
    K.mat("gut", (108, 28, 26), low=(62, 14, 14), high=(180, 84, 70), rough=.22, scale=2 * s)
    K.mat("rag", (46, 26, 24), low=(28, 15, 15), high=(88, 60, 52), rough=.8, scale=2 * s)

    def rot(n, l, c):
        c = nodes_mix(n, l, c, (64, 46, 37), 2.2 * s, .50, .62, .75, 10, 1.0, .7)
        c = nodes_mix(n, l, c, (150, 128, 102), 3.1 * s, .58, .68, .6, 10, .8, .7)
        return nodes_mix(n, l, c, (78, 26, 24), 2.6 * s, .57, .64, .7, 10, 1.5, .6)
    K.mat("husk", (124, 102, 82), low=(56, 40, 32), high=(186, 162, 132), rough=.6, scale=2.4 * s, dirt=1.0, wear=.5, extra=rot)
    K.mat("oldbone", (166, 143, 114), low=(80, 57, 44), high=(214, 192, 158), rough=.6, scale=2.4 * s, dirt=1.0, wear=.5)
    K.mat("blackiron", (40, 36, 35), low=(24, 21, 21), high=(74, 68, 64), rough=.5, metal=.2, scale=2 * s, dirt=.5, wear=.25)


def polar(P):
    """Radius of a convex outline round the origin as a function of the angle."""
    Q = sorted(P, key=lambda p: atan2(p[1], p[0]))

    def f(a):
        d = Vector((cos(a), sin(a)))
        for i in range(len(Q)):
            p, q = Vector(Q[i - 1]), Vector(Q[i])
            e = q - p
            k = d.x * e.y - d.y * e.x
            if abs(k) < 1e-9:
                continue
            t, u = (p.x * e.y - p.y * e.x) / k, (p.x * d.y - p.y * d.x) / k
            if t > 0 and -1e-6 <= u <= 1 + 1e-6:
                return t
        return max(Vector(q).length for q in Q)
    return f


def mound(K, foot, lip, prof, inner, z0=-.42, n=72, amp=.16, seed=0, u=1.0, rows=22):
    """foot, lip = outlines; prof = [(share of the way from foot to lip, z, relief), ...]; inner = [(share of the lip radius, z), ...] down to the floor.
    The slope is a hide with bent folds: warped noise in space, no flutes. u = size of the folds."""
    f, g = polar(foot), polar(lip)
    A = [2 * pi * k / n for k in range(n)]
    L = [[(f(a) * .97 * cos(a), f(a) * .97 * sin(a), z0) for a in A], [(f(a) * cos(a), f(a) * sin(a), z0 + min(.08, max(.02, prof[0][1] - z0 - .02))) for a in A]]

    def at(t):
        for p, q in zip(prof, prof[1:]):
            if t <= q[0] + 1e-9:
                k = (t - p[0]) / (q[0] - p[0])
                return [p[i] + (q[i] - p[i]) * k for i in (1, 2)]
        return prof[-1][1:]
    for j in range(rows):
        t = j / (rows - 1)
        z, w = at(t)
        row = []
        for a in A:
            r = f(a) * (1 - t) + g(a) * t
            p = Vector((3.9 * cos(a), 3.9 * sin(a), r * .45 / u)) + Vector((seed, 2 * seed, 0))
            p += Vector((noise.noise(p * .7), noise.noise(p * .7 + Vector((9, 0, 0))), 0)) * .95
            v = noise.fractal(p * .55, .9, 2.0, 3) * .8                                  # broad swells
            v += .18 - 1.9 * abs(noise.noise(p * 1.0)) * .8 - .9 * abs(noise.noise(p * 2.3 + Vector((4, 4, 0))))   # folds, small folds
            d = amp * w * v
            row.append(((r + d * .75) * cos(a), (r + d * .75) * sin(a), z + d * .55))
        L.append(row)
    for t, z in inner:
        L.append([(g(a) * t * cos(a) * (1 + .012 * noise.noise(Vector((cos(a) * 9, sin(a) * 9, z)))), g(a) * t * sin(a), z + .03 * noise.noise(Vector((cos(a) * 6, sin(a) * 6, z * 3)))) for a in A])
    K.loft(L, "mound")


def plank(K, a, b, w=.22, d=.10, up=(0, 0, 1), cut=.0, mat="gold", nails=True, seed=0):
    """Rough brass-bound plank from a to b; w across (towards `up` x axis), cut = how much longer one edge is at the end."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    rng = random.Random(seed + int(L * 100))
    with K.at(aim(a, b, up)):
        m = 4
        rows = []
        for i in range(m + 1):
            t = i / m
            q, e = 1 + rng.uniform(-.06, .06), rng.uniform(-.02, .02) * w
            z = lambda x: L * t + (cut * (x / w + .5) if i == m else 0)
            hw, hd, c = w / 2 * q, d / 2, min(w, d) * .16
            rows.append([(x + e, y, z(x)) for x, y in ((-hw + c, -hd), (hw - c, -hd), (hw, -hd + c), (hw, hd - c), (hw - c, hd), (-hw + c, hd), (-hw, hd - c), (-hw, -hd + c))])
        K.loft(rows, mat)
        for s in (1, -1):                                    # split grain
            for k in range(2):
                x, l = rng.uniform(-.3, .3) * w, rng.uniform(.25, .5) * L
                K.box((x, s * d / 2, rng.uniform(.3, .7) * L), (w * .05, d * .10, l), "rust", 0)
        if nails:
            C.studs(K, [(x * w * .28, s * d / 2, z) for z in (min(.12, L * .08), L - min(.14, L * .1)) for x in (-1, 1) for s in (1,)], w * .10, "dark", (0, 1, 0))
            C.studs(K, [(0, -d / 2, z) for z in (L * .06, L * .94)], w * .10, "dark", (0, -1, 0))


def lance(K, a, b, r=.03, head=.34, mat="gold", pole="dark"):
    """Spear from a to its tip b in any direction."""
    a, b = Vector(a), Vector(b)
    L = (b - a).length
    with K.at(aim(a, b)):
        C.spear(K, (0, 0, 0), L, mat, pole, r, head)


def fence(K, a, b, n=3, h=.62, out=.18, w=.10, r=.022, head=.24, down=.22, sag=.0):
    """Plank from a to b with n spears stuck through it, leaning outwards."""
    a, b = Vector(a), Vector(b)
    c = (a + b) / 2
    o = Vector((c.x, c.y, 0)).normalized()
    plank(K, a, b, w, w * .55, up=o, nails=False)
    for i in range(n):
        p = a.lerp(b, (i + .5) / n)
        lance(K, p - Vector((0, 0, down)) - o * .05, p + Vector((0, 0, h * (1 if i % 2 else .9))) + o * out, r, head)
        K.ring(p + o * .01, r * 1.7, r * .7, "rust", n=6, ns=3)


def torso(K, arms=((-.34, -.05, -.10), (.34, -.05, -.10)), head=True, rag=True, tris=900, mat="husk", tilt=0, legs=False):
    """Withered remains, 1 high from hip to crown, chest at the origin looking along -y. arms = where each hand hangs (None = stump)."""
    P = [("ball", (0, 0, .02), (.155, .10, .19)), ("limb", [(0, .03, -.05), (0, .035, -.25), (0, .02, -.38)], [.075, .055, .08]), ("ball", (0, .01, -.40), (.14, .095, .075)),
         ("limb", [(-.20, .02, .17), (0, -.02, .20), (.20, .02, .17)], [.065, .05, .065]), ("limb", [(0, .02, .20), (0, -.01, .32)], [.05, .045])]
    for i in range(4):
        z = .10 - i * .075
        for s in (-1, 1):
            P.append(("limb", [(s * .02, -.115 - .004 * i, z - .02), (s * .11, -.112, z), (s * .175, -.02, z + .04)], [.029, .031, .029]))
    P.append(("cut", (0, -.13, -.24), (.09, .10, .075)))
    for s, h in zip((-1, 1), arms):
        S = Vector((s * .21, .02, .17))
        if h is None:
            P.append(("limb", [S, S + Vector((s * .06, .0, -.12))], [.06, .04]))
        else:
            h = Vector(h)
            e = S.lerp(h, .5) + Vector((s * .06, .04, -.03))
            P += [("limb", [S, e, h], [.056, .040, .030]), ("ball", h, .042)]
            for q in (-1, 0, 1):
                P.append(("limb", [h, h + (h - e).normalized() * .10 + Vector((q * .028, -.01, 0))], [.024, .017]))
    if legs:
        for s in (-1, 1):
            P.append(("limb", [(s * .08, .0, -.42), (s * .10, -.03, -.68), (s * .07, .03, -.95)], [.06, .042, .032]))
    K.organic(P, mat, voxel=.0175, tris=tris, smooth=2, bumps=.012, bump_size=.09)
    if head:
        C.skull(K, (.01, -.05, .42), .27, (sin(radians(tilt)), -1, -.25), "oldbone")
    if rag:
        with K.at(T(0, -.02, -.36)):
            K.banner(.26, .40, "rag", wave=.03, tatter=.25, thick=.05, nx=4, nz=4, taper=.25)


def guts(K, p, d, L, r, seed=0):
    """Loose loop of entrails on the slope."""
    rng = random.Random(seed)
    p, d = Vector(p), Vector(d).normalized()
    s = d.cross(Vector((0, 0, 1))).normalized()
    pts = [p + d * L * i / 5 + s * L * .07 * (1 if i % 2 else -1) * rng.uniform(.5, 1.1) for i in range(6)]
    K.tube(pts, [r * .5, r, r * 1.15, r * .9, r, r * .35], "gut", 7, 18)


def signs(K, z, ra, rb, w, star, z_star, start=0.0, ridge=.05, h=.07):
    """Eight ridged arrows from ra to rb and the glowing eye in the middle."""
    for M in radial(8, start):
        with K.at(M, T(ra, 0, z)):
            C.arrow3(K, rb - ra, w, h, ridge, neck=.50, stem=.44)
            C.studs(K, [((rb - ra) * .60, 0, h + ridge)], w * .09, "dark")
    with K.at(T(0, 0, z_star)):
        C.eye_star(K, star, h=star * .13)
