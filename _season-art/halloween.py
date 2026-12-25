"""Halloween: the moon, bats, a ghost, a witch, the graveyard, the ad brewer and his cat, the haunted house."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import numpy as np

engine(96)
BONE = '#f0e4c8'
SERIF = 'C:/Windows/Fonts/georgiab.ttf'
sin, cos, pi = math.sin, math.cos, math.pi


# ---------- helpers this holiday needs ----------
def save(name, a):
    """Writes a (height, width, 4) array of 0..1 as a picture, for things that are painted and not rendered."""
    h, w = a.shape[:2]
    im = bpy.data.images.new('x', w, h, alpha=True, float_buffer=False)
    im.alpha_mode = 'STRAIGHT'
    im.pixels.foreach_set(np.ascontiguousarray(a[::-1], dtype=np.float32).ravel())
    p = os.path.join(OUT, name + '.png')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    im.filepath_raw, im.file_format = p, 'PNG'
    im.save()
    print('SAVED', p, flush=True)


def mesh(verts, faces, m, parent=None, smooth=True):
    me = bpy.data.meshes.new('m')
    me.from_pydata([tuple(v) for v in verts], [], faces)
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    return obj(me, m, smooth, parent)


def sheet(f, nu, nv, m, parent=None, thick=.015, closed=False):
    """A cloth: f(u, v) gives the point, u and v run 0 to 1."""
    V = [f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]
    F = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    o = mesh(V, F, m, parent)
    if thick:
        s = o.modifiers.new('s', 'SOLIDIFY')
        s.thickness, s.offset = thick, 0
    return o


def twoface(a, b, rough=.75, sheen=.5, bump=.25, scale=60):
    """One colour outside, another inside: a cape and its lining."""
    m = bpy.data.materials.new('two')
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    p = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    g, mix = N('ShaderNodeNewGeometry'), N('ShaderNodeMix')
    mix.data_type = 'RGBA'
    c = [i for i in mix.inputs if i.type == 'RGBA']
    c[0].default_value, c[1].default_value = (*lin(a), 1), (*lin(b), 1)
    L(g.outputs['Backfacing'], next(i for i in mix.inputs if i.type == 'VALUE' and i.enabled))
    L(next(o for o in mix.outputs if o.type == 'RGBA'), p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Sheen Weight'].default_value = sheen
    n, u, co = N('ShaderNodeTexNoise'), N('ShaderNodeBump'), N('ShaderNodeTexCoord')
    n.inputs['Scale'].default_value = scale
    u.inputs['Strength'].default_value, u.inputs['Distance'].default_value = bump, .02
    L(co.outputs['Object'], n.inputs['Vector'])
    L(n.outputs[0], u.inputs['Height'])
    L(u.outputs[0], p.inputs['Normal'])
    return m


def glow(low, high, strength=1, z=(-.5, .4)):
    """Light and nothing else, from one colour at the bottom to another at the top: the inside of a lantern, a window."""
    m = bpy.data.materials.new('glow')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N, L = t.nodes.new, t.links.new
    out, em, co, sep, mr, ramp = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeValToRGB')
    L(co.outputs['Object'], sep.inputs[0])
    L(sep.outputs['Z'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = z
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*lin(low), 1), (*lin(high), 1)
    L(mr.outputs[0], ramp.inputs[0])
    L(ramp.outputs[0], em.inputs['Color'])
    em.inputs['Strength'].default_value = strength
    L(em.outputs[0], out.inputs[0])
    return m


def bake(o):
    """Applies an object's modifiers and place to its mesh."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
    me.transform(o.matrix_world)
    m = [s for s in me.materials]
    n = bpy.data.objects.new('o', me)
    bpy.context.collection.objects.link(n)
    bpy.data.objects.remove(o)
    return n


def weld(o, d=.00002):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=d)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(o.data)
    b.free()
    return o


def carve(o, cutters, cutmat):
    """Cuts shapes out of o; the cut faces get their own material."""
    o = bake(o)
    size = max(o.dimensions)
    for c in cutters:
        c = weld(bake(c))
        c.data.materials.clear()
        c.data.materials.append(cutmat)
        c.data.polygons.foreach_set('material_index', [0] * len(c.data.polygons))
        if cutmat.name not in [x.name for x in o.data.materials if x]:
            o.data.materials.append(cutmat)
        for solver in ('MANIFOLD', 'EXACT', 'FLOAT'):
            q = o.copy()
            q.data = o.data.copy()
            bpy.context.collection.objects.link(q)
            b = q.modifiers.new('c', 'BOOLEAN')
            b.operation, b.object = 'DIFFERENCE', c
            try:
                b.solver = solver
                if solver == 'EXACT':
                    b.use_self = True
                    b.material_mode = 'TRANSFER'
            except Exception:
                pass
            q = bake(q)
            bpy.context.view_layer.update()
            if len(q.data.polygons) > 20 and max(q.dimensions) > size * .97 and len(q.data.polygons) != len(o.data.polygons):
                bpy.data.objects.remove(o)
                o = q
                if solver != 'MANIFOLD':
                    print('SLOW CUT', solver, len(c.data.polygons), flush=True)
                break
            bpy.data.objects.remove(q)
        else:
            print('NOT CUT', len(o.data.polygons), flush=True)
        bpy.data.objects.remove(c)
    try:
        o.data.set_sharp_from_angle(angle=math.radians(35))
    except Exception:
        pass
    return o


def point(loc, power, color, size=.08, parent=None):
    d = bpy.data.lights.new('l', 'POINT')
    d.energy, d.color, d.shadow_soft_size = power, lin(color), size
    o = bpy.data.objects.new('l', d)
    o.location = loc
    if parent:
        o.parent = parent
    bpy.context.collection.objects.link(o)
    return o


def spooky(c=(0, 0, 0), r=1.0, power=1.0, amb=.55):
    """The studio light of this holiday: a warm key, a strong violet rim and a little green from below."""
    c = Vector(c)
    k = 85 * r * r * power
    area(c + Vector((-2.4, -3.0, 3.4)) * r, c, 2.4 * r, k * 2.1, (1, .93, .84))
    area(c + Vector((3.4, -2.2, 1.0)) * r, c, 3.0 * r, k * .5, (.86, .8, 1))
    area(c + Vector((2.4, 2.8, 2.6)) * r, c, 1.6 * r, k * 2.6, '#b18cff')
    area(c + Vector((-2.8, 2.6, 1.6)) * r, c, 1.5 * r, k * 1.6, '#c7a6ff')
    area(c + Vector((0, -1.6, -3)) * r, c, 2.4 * r, k * .35, '#b6f07a')
    world(strength=amb, top='#f5f0ff', low='#b7a9c4')


def pumpkin(loc, s, lit=1, face='grin', parent=None, rot=(0, 0, 0), color='#f07a14', seed=0, ribs=11):
    """s: how wide. face: grin, spook, oh, or None for a whole one. lit: 0 dark inside, 1 a candle, more is brighter."""
    r = random.Random(seed)
    e = empty(loc, rot, parent, s / 2)
    nu, nv = 132, 56
    skin = mat(color, .32, coat=.55, sss=.12, bump=.16, scale=11, mix='#d95708', mixscale=2.2)
    tall = r.uniform(.74, .86)
    V, F = [], []
    for j in range(nv + 1):
        ph = pi * j / nv
        for i in range(nu):
            th = TAU * i / nu
            rib = abs(cos(th * ribs / 2)) ** .55
            R = 1 - .15 * (1 - rib) * sin(ph) ** .6
            pinch = 1 - .32 * math.exp(-(ph / .42) ** 2) - .2 * math.exp(-((pi - ph) / .5) ** 2)
            V.append((R * sin(ph) ** .86 * cos(th), R * sin(ph) ** .86 * sin(th), cos(ph) * tall * pinch * (1 - .04 * (1 - rib))))
    for j in range(nv):
        for i in range(nu):
            F.append((j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i))
    o = weld(mesh(V, F, skin, e))
    if face:
        q = o.modifiers.new('s', 'SOLIDIFY')
        q.thickness, q.offset = .2, -1
        cut = []
        def hole(pts):
            cut.append(slab(pts, 1.1, None, (0, -.95, 0), .0, e, smooth=False))
        if face == 'grin':
            for k in (-1, 1):
                hole([(k * .16, .13), (k * .56, .2), (k * .4, .47)][::k])
            hole([(-.07, .02), (.07, .02), (0, .14)])
            top, low = [], []
            for i in range(25):
                a = -1 + i / 12
                x, y = a * .64, -.1 - .24 * (1 - a * a)
                op = .15 * (1 - abs(a) ** 3.5)
                top.append((x, y + op * .8 - (.1 if i in (8, 9, 10, 15, 16) else 0)))
                low.append((x, y - op + (.1 if i in (4, 5, 12, 13, 19, 20) else 0)))
            hole(top + low[::-1][1:-1])
        elif face == 'spook':
            for k in (-1, 1):
                hole([(k * .32 + .17 * cos(a), .22 + .2 * sin(a)) for a in [TAU * i / 16 for i in range(16)]])
            hole([(-.5, -.12), (-.33, -.05), (-.17, -.14), (0, -.05), (.17, -.14), (.33, -.05), (.5, -.12), (.4, -.36), (.25, -.27), (.09, -.4), (-.09, -.28), (-.25, -.4), (-.4, -.28)])
        elif face == 'oh':
            for k in (-1, 1):
                hole([(k * .16, .16), (k * .5, .08), (k * .5, .34), (k * .24, .42)][::k])
            hole([(.21 * cos(a), -.2 + .17 * sin(a)) for a in [TAU * i / 18 for i in range(18)]])
        flesh = glow('#ffd93a', '#ff8a0a', 1.05 * lit) if lit else mat('#a8641f', .7)
        o.data.materials.append(flesh)
        q.material_offset = q.material_offset_rim = 1
        o = carve(o, cut, flesh)
        o.parent = e
        bpy.context.view_layer.update()
        o.matrix_parent_inverse = e.matrix_world.inverted()
        if lit:
            ball((0, .2, -.2), (.5, .4, .4), glow('#ffe75a', '#ffb01c', 1.15 * lit, (-1, 1)), e, seg=20)
            point((0, .05, -.1), .16 * lit * s * s, '#ffd23a', .05, e)
        else:
            ball((0, .3, -.05), (.62, .5, .5), mat('#2a1410', .9), e, seg=24)
    stem = mat('#5f6b2a', .75, bump=.6, scale=26, mix='#8a7a3a')
    tube([(0, 0, tall * .62), (.02, 0, tall * .95), (.12, -.02, tall * 1.2), (.27, -.05, tall * 1.3)], [.2, .12, .1, .125], stem, e, n=7, sub=5)
    return e


def deadtree(loc, h, m, seed=0, lean=0, depth=5, spread=1.0, parent=None, n=9, gnarl=1.0, fat=1.0):
    """A bare twisted tree. Each branch wanders, forks and thins out."""
    r = random.Random(seed)
    e = empty(loc, (0, 0, 0), parent)
    def grow(p, d, ln, rad, k, first=False):
        pts, rr = [p], [rad]
        q = p.copy()
        steps = 6 if k == depth else 4
        for i in range(steps):
            d = (d + Vector((r.uniform(-1, 1), r.uniform(-.5, .5), r.uniform(-.55, .7))) * .34 * gnarl + Vector((0, 0, .1 if k > 2 else -.12))).normalized()
            q = q + d * ln / steps
            pts.append(q.copy())
            rr.append(rad * (1 - (.4 if k > 1 else .85) * (i + 1) / steps) * (r.uniform(.9, 1.14) if k > 2 else 1))
        if k == depth:
            rr[0] *= 1.75
            rr[1] *= 1.12
        o = tube(pts, rr, m, e, n=max(5, (n if k < depth else n * 2) - (depth - k)), sub=6 if k == depth else 4 if k > 2 else 3)
        if k == depth:
            rough_up(o, .016 * h, .06 * h, 2)
        if k <= 1:
            return
        kids = r.choice((2, 3)) if k > 2 else 2
        side0 = r.choice((-1, 1))
        for j in range(kids + (1 if k == depth else 0)):
            i = steps if j == 0 else min(steps, max(1, round(r.uniform(.45, 1) * steps)))
            x = side0 * (-1) ** j * r.uniform(.5, 1.3) * spread if j else r.uniform(-.5, .5) * spread
            grow(pts[i] - (d * rr[i] * .6 if j == 0 else Vector()), (d * .75 + Vector((x, r.uniform(-.7, .7), r.uniform(-.15, .7)))).normalized(), ln * r.uniform(.6, .84), rr[i] * (.97 if j == 0 else .66), k - 1)
    grow(Vector((0, 0, 0)), Vector((lean, 0, 1)).normalized(), h * .38, h * .042 * fat, depth)
    for a in range(7):                              # roots
        t = TAU * a / 7 + r.uniform(-.3, .3)
        tube([(0, 0, h * .09), (cos(t) * h * .055, sin(t) * h * .045, h * .03), (cos(t) * h * .11, sin(t) * h * .08, h * .008), (cos(t) * h * .17, sin(t) * h * .11, -h * .025)], [h * .035 * fat, h * .026, h * .016, h * .006], m, e, n=8, sub=4)
    return e


# ---------- the moon ----------
if wanted('moon'):
    reset()
    r = random.Random(31)
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=8 if not QUICK else 7, radius=1)
    P = np.array([v.co[:] for v in b.verts])
    H = np.zeros(len(P))
    seen = []
    n = 0
    while n < 170:
        big = n < 11
        a = Vector((r.uniform(-.85, .85), -.9, r.uniform(-.85, .85))).normalized() if big else Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        R = r.uniform(.12, .25) if big else r.choice((.03, .04, .05, .06, .08)) * r.uniform(.8, 1.1)
        n += 1
        if any(a.angle(q) < (R + k) * 1.12 for q, k in seen):
            continue
        seen.append((a, R))
        d = np.arccos(np.clip(P @ np.array(a), -1, 1)) / R
        dep = R * (.2 if big else .26)
        H += np.where(d < 1, dep * (np.clip((d - .55) / .45, 0, 1) ** 2 - 1), 0) + dep * .4 * np.exp(-((d - 1.03) / .13) ** 2)
        if big:                                     # a small peak in the middle
            H += dep * .35 * np.exp(-(d / .14) ** 2)
    for v, h in zip(b.verts, H):
        v.co *= 1 + h
    me = bpy.data.meshes.new('moon')
    b.to_mesh(me)
    b.free()
    obj(me, mat('#fff3d2', .95, bump=.4, scale=9, mix='#dcc79c', mixscale=1.5, detail=9))
    area((-2.9, -4.2, 2.7), (0, 0, 0), 1.6, 640, '#fff2d6')
    area((3, -4, -1), (0, 0, 0), 4, 130, '#e8b9ff')
    area((2.5, 2.4, -1.5), (0, 0, 0), 2, 160, '#ff9d4a')
    world(strength=.42, top='#fff4dd', low='#c9a8dc')
    camera((0, 0, 0), 2.16, el=0)
    render('halloween/moon', 760, 760)


# ---------- a bat, one wing beat ----------
def bat(t, parent=None, fur='#4b3466', skin='#7a4fa0', calm=False):
    w = TAU * t
    e = empty((0, 0, .05 * -cos(w)), (0, -8, 0), parent)
    coat = mat(fur, .8, sheen=.9, bump=.5, scale=45)
    web, bone = mat(skin, .55, sss=.25, sheen=.4, bump=.1, scale=20), mat('#3a2650', .6, sheen=.4)
    blend([ball((0, 0, 0), (.17, .14, .15), None, e), ball((.12, 0, .1), (.155, .15, .145), None, e), ball((-.13, 0, -.05), (.1, .09, .09), None, e)], .014, coat, 7)
    for y in (-1, 1):
        ear = empty((.11, y * .09, .22), (y * -20, -8, 0), e)
        lathe(curve_profile([(.0, .19), (.03, .14), (.062, .05), (.05, -.02)], 5), coat, (0, 0, 0), ear, 20)
        ball((.025, 0, .05), (.03, .036, .07), mat('#e58ab0', .6, sss=.3), ear)
        ball((.225, y * .068, .125), (.04, .05, .056), mat('#fffbe9', .15, coat=1, emit=.25), e)
        ball((.256, y * .062, .122), (.018, .026, .032), mat('#1a0d22', .05, coat=1), e)
        ball((.272, y * .066, .14), .008, mat('#ffffff', .1, emit=2), e, seg=12)
        lathe([(.016, 0), (.012, -.03), (0, -.055)], mat('#ffffff', .25, coat=.6), (.25, y * .034, .035), e, 10)
        ball((-.1, y * .06, -.13), (.035, .025, .05), bone, e, (0, 20, 0))
    ball((.275, 0, .085), (.022, .032, .02), mat('#e58ab0', .4, coat=.4), e)
    tube([(.262, -.06, .04), (.272, 0, .03), (.262, .06, .04)], .007, mat('#1a0d22', .6), e, n=8)
    a1 = math.radians(8 + 40 * sin(w))
    a2 = math.radians(2 + 34 * sin(w - 1.1))
    for y in (-1, 1):
        def at(sp, ch, up=0):                       # span and chord to a point; the wing folds at the wrist
            k = .44
            i, o = min(sp, k), max(0, sp - k)
            return Vector((ch + .02, y * (.09 + i * cos(a1) + o * cos(a1 + a2)), .04 + i * sin(a1) + o * sin(a1 + a2) + up))
        wrist = (.44, .19)
        tips = [(1.12, .1), (1.02, -.24), (.74, -.42), (.4, -.4)]
        n, q = 8, 10
        V, F = [], []
        for s in range(3):
            A, B = tips[s], tips[s + 1]
            base = len(V)
            for i in range(n + 1):
                for j in range(q + 1):
                    v, u = j / q, i / n
                    ex, ey = A[0] + (B[0] - A[0]) * v, A[1] + (B[1] - A[1]) * v
                    sc = 1 - .2 * 4 * v * (1 - v)
                    px, py = wrist[0] + (ex - wrist[0]) * u * sc, wrist[1] + (ey - wrist[1]) * u * sc
                    V.append(at(px, py, .05 * 4 * v * (1 - v) * u * (1 if cos(w) > 0 else -1) * abs(cos(w))))
            for i in range(n):
                for j in range(q):
                    F.append((base + i * (q + 1) + j, base + i * (q + 1) + j + 1, base + (i + 1) * (q + 1) + j + 1, base + (i + 1) * (q + 1) + j))
        base = len(V)
        for i in range(n + 1):                      # from the arm back to the body
            for j in range(q + 1):
                v, u = j / q, i / n
                top = (.0 + .44 * v, .1 + .09 * v + .05 * sin(pi * v))
                lo = (.0 + .4 * v, -.2 - .2 * v + .11 * 4 * v * (1 - v))
                V.append(at(top[0] + (lo[0] - top[0]) * u, top[1] + (lo[1] - top[1]) * u))
        for i in range(n):
            for j in range(q):
                F.append((base + i * (q + 1) + j, base + i * (q + 1) + j + 1, base + (i + 1) * (q + 1) + j + 1, base + (i + 1) * (q + 1) + j))
        o = mesh(V, F, web, e)
        sd = o.modifiers.new('s', 'SOLIDIFY')
        sd.thickness, sd.offset = .014, 0
        o.modifiers.new('u', 'SUBSURF').render_levels = 1
        tube([at(0, .1), at(.22, .2), at(*wrist)], [.034, .026, .022], bone, e, n=10)
        for tx, ty in tips:
            tube([at(*wrist), at(wrist[0] + (tx - wrist[0]) * .5, wrist[1] + (ty - wrist[1]) * .5 + .015), at(tx, ty)], [.018, .013, .006], bone, e, n=8)
        ball(at(wrist[0], wrist[1] + .045, .01), (.032, .015, .015), mat('#f0e4c8', .4), e, (0, -30, 0), seg=12)
    return e


if wanted('bat'):
    N = 12
    for f in range(N):
        reset()
        bat(f / N)
        spooky((0, 0, 0), .8, 1.1)
        camera((0, 0, .06), 2.3, az=48, el=8)
        render('halloween/bat', 420, 400, f)


# ---------- the ghost: a sheet that floats ----------
def ghost(t, look=0):
    w = TAU * t
    e = empty((0, 0, .02 * sin(w)), (0, 5 + 2 * sin(w + .6), 0))
    m = mat('#f6f1ff', .7, sss=.5, sheen=.5, bump=.05, scale=20, emit=.1)
    nu, nv = 110, 46
    def f(u, v):
        th = TAU * u
        q = min(1, v / .32) * pi / 2
        z = .72 + .33 * cos(q) if v < .32 else .72 - .8 * (v - .32) / .68
        R = .3 * sin(q) + .16 * max(0, v - .3) ** 1.2
        fold = max(0, v - .3) ** 1.25
        R *= 1 + fold * (.2 * sin(7 * th + 1.5 * sin(w + v * 3)) + .1 * sin(11 * th - w))
        back = -.34 * max(0, v - .35) ** 1.7 + .05 * fold * sin(w - 4 * v)
        hem = .07 * max(0, v - .75) * 4 * sin(5 * th + w)
        return Vector((cos(th) * R + back, sin(th) * R * .92 + .04 * fold * sin(w - 3 * v + 1), z + hem))
    b = sheet(f, nu, nv, m, e, .02)
    b.modifiers.new('w', 'WELD').merge_threshold = .0008
    for y in (-1, 1):                               # little arms held out
        a = empty((.04, y * .25, .55), (0, -14 + 10 * sin(w + y), y * (14 if y < 0 else 40)), e)
        tube([(-.06, 0, -.02), (.08, 0, .02), (.2, 0, .02)], [.1, .085, .06], m, a, n=16)
    ink = mat('#24122f', .12, coat=1)
    d = empty((0, 0, .8), (0, 0, look), e)
    for y in (-1, 1):
        ball((.255, y * .105, .035), (.035, .05, .078), ink, d)
        ball((.287, y * .118, .068), (.008, .013, .017), mat('#ffffff', .1, emit=2), d, seg=12)
        ball((.245, y * .19, -.055), (.02, .042, .026), mat('#ffa9c0', .8, sss=.4), d)
    ball((.302, 0, -.09), (.022, .034, .046), ink, d)
    return e


if wanted('ghost'):
    N = 14
    for f in range(N):
        reset()
        ghost(f / N)
        spooky((0, 0, .5), .9, .95, .75)
        camera((-.05, 0, .5), 1.5, az=56, el=4)
        render('halloween/ghost', 380, 420, f)


# ---------- things that hang from the rope ----------
def skull(loc, s, parent=None, rot=(0, 0, 0), glow=None, jaw=0):
    e = empty(loc, rot, parent, s)
    m = mat(BONE, .5, sss=.25, coat=.2, bump=.12, scale=18, mix='#d9c49a', mixscale=3)
    ink = mat('#241226', .7)
    blend([ball((0, 0, .1), (.44, .47, .41), None, e), ball((.17, 0, -.16), (.25, .3, .2), None, e), ball((.24, -.2, .0), (.13, .13, .1), None, e), ball((.24, .2, .0), (.13, .13, .1), None, e)], .022 * s, m, 7)
    for y in (-1, 1):
        ball((.335, y * .165, .015), (.1, .125, .135), ink, e)
        if glow:
            ball((.425, y * .155, .02), (.02, .038, .042), mat(glow, .3, emit=5), e)
    ball((.41, 0, -.135), (.045, .045, .06), ink, e, (0, 0, 0))
    for i in range(6):
        y = -.15 + i * .06
        box((.075, .053, .1), m, (.4 - .9 * y * y, y, -.32), .018, e)
    j = empty((.05, 0, -.3), (0, jaw, 0), e)
    blend([tube([(-.02, y * .24, .05), (.08, y * .23, -.1), (.27, y * .1, -.14), (.31, 0, -.14)], [.06, .07, .075, .075], None, j) for y in (-1, 1)], .02 * s, m, 4)
    for i in range(5):
        y = -.12 + i * .06
        box((.06, .052, .075), m, (.345 - .9 * y * y, y, -.075), .016, j)
    return e


def candycorn(loc, s, parent=None, rot=(0, 0, 0)):
    e = empty(loc, rot, parent, s)
    pr = curve_profile([(.0, .0), (.2, .01), (.31, .06), (.33, .14), (.3, .28), (.22, .5), (.13, .7), (.06, .82), (0, .86)], 8)
    for (a, b, c) in ((0, .25, '#ffc22e'), (.25, .56, '#ff7a14'), (.56, 1, '#fff6e6')):
        seg = [(r, z) for r, z in pr if a - .012 <= z <= b + .012]
        lathe(seg, mat(c, .3, coat=.7, sss=.25), (0, 0, 0), e).scale.y = .62
    return e


def ring(z, parent=None, r=.05):
    tube([(cos(a) * r, 0, z + sin(a) * r) for a in [TAU * i / 20 for i in range(21)]], r * .26, mat('#8a6a3a', .35, metal=1), parent, n=10, sub=2, caps=False)


for n, lit in (('jack', 0), ('jack-lit', 1.0)):
    if wanted(n):
        reset()
        pumpkin((0, 0, 0), 1.0, lit, 'grin', seed=2, rot=(0, 0, 6))
        spooky((0, 0, 0), .8)
        camera((.0, 0, .06), 1.22, el=4)
        render('halloween/' + n, 220, 220)
for n, lit in (('jack2', 0), ('jack2-lit', 1.0)):
    if wanted(n):
        reset()
        pumpkin((0, 0, 0), 1.0, lit, 'spook', seed=5, rot=(0, 0, -8), color='#f4902a')
        spooky((0, 0, 0), .8)
        camera((.0, 0, .06), 1.22, el=4)
        render('halloween/' + n, 220, 220)
if wanted('skull'):
    reset()
    skull((0, 0, 0), 1, rot=(0, 6, -68), jaw=9)
    ring(.52)
    spooky((0, 0, 0), .8)
    camera((0, 0, .01), 1.22, el=2)
    render('halloween/skull', 200, 220)
if wanted('corn'):
    reset()
    candycorn((0, 0, -.42), 1, rot=(0, 0, 0))
    ring(.465, r=.045)
    spooky((0, 0, 0), .8)
    camera((0, 0, 0), 1.1, el=2)
    render('halloween/corn', 150, 190)


def spider(loc, s, parent=None, rot=(0, 0, 0), curl=0):
    """Hangs head down from its thread; big shy eyes."""
    e = empty(loc, rot, parent, s)
    fur = mat('#3b2550', .75, sheen=1, bump=.8, scale=40)
    rough_up(ball((0, 0, .12), (.27, .27, .3), fur, e), .03, .05)
    rough_up(ball((0, -.06, -.23), (.2, .2, .18), fur, e), .02, .05)
    for k, (x, z, q) in enumerate(((-.075, -.24, .075), (.075, -.24, .075), (-.15, -.15, .038), (.15, -.15, .038))):
        ball((x, -.235 if k < 2 else -.19, z), q, mat('#fffbe9', .12, coat=1, emit=.3), e, seg=24)
        ball((x * .92, (-.235 if k < 2 else -.19) - q * .72, z - q * .12), q * .5, mat('#1a0d22', .05, coat=1), e, seg=20)
        ball((x * .92 - q * .18, (-.235 if k < 2 else -.19) - q * 1.1, z + q * .15), q * .14, mat('#ffffff', .1, emit=2), e, seg=10)
    for i in range(4):                              # a warning in orange on its back
        ball((0, -.265 + .03 * abs(i - 1.5), .02 + i * .07), (.05 - .008 * i, .02, .03), mat('#ff7a14', .5), e, seg=16)
    leg = mat('#56386f', .6, sheen=.7, bump=.4, scale=50)
    for y in (-1, 1):
        for i in range(4):
            up = (.02, .2, .4, .52)[i] + curl       # knee, then a long thin shin that hangs down
            out = (.34, .46, .47, .36)[i]
            tip = (-.62, -.38, .02, .3)[i]
            far = (.2, .5, .62, .56)[i]
            tube([(y * .13, -.03, -.1 + .02 * i), (y * out * .62, -.1, up - .02), (y * out, -.1, up), (y * (out + far) / 1.75, -.08, (up + tip) / 2 - .02), (y * far, -.06, tip)], [.03, .034, .03, .02, .009], leg, e, n=10)
    return e


if wanted('spider'):
    reset()
    spider((0, 0, 0), 1)
    spooky((0, 0, 0), .85)
    camera((0, 0, .0), 1.42, el=2)
    render('halloween/spider', 240, 230)


# ---------- the witch's hat for the photo ----------
def witchhat(e, bend=0, cloth=None):
    cloth = cloth or mat('#4a2468', .8, sheen=.8, bump=.35, scale=55, mix='#3a1a55', mixscale=5)
    nu, nv = 90, 14
    def brim(u, v):
        th = TAU * u
        R = .4 + .56 * v
        return Vector((cos(th) * R * 1.04, sin(th) * R * .9, -.02 + .055 * sin(2 * th + .8) * v + .03 * sin(5 * th) * v ** 2 - .05 * v + .06 * v ** 3))
    b = sheet(brim, nu, nv, cloth, e, .035)
    b.modifiers.new('w', 'WELD').merge_threshold = .001
    tube([brim(i / 60, 1) for i in range(61)], .024, cloth, e, n=10, sub=1, caps=False)
    r = random.Random(4)
    P = [(0, 0, -.05), (0, 0, .15), (.02, 0, .4), (-.03, 0, .62), (-.1, 0, .82), (-.24 - bend * .3, 0, 1.0), (-.44 - bend, -.02, 1.03 - bend * .3), (-.58 - bend, -.03, .92 - bend * .8)]
    cone = tube(P, [.45, .43, .34, .27, .2, .135, .085, .03], cloth, e, n=48, sub=10, caps=False)
    t = bpy.data.textures.new('f', 'WOOD')
    t.wood_type, t.noise_basis_2, t.noise_scale, t.turbulence = 'BANDNOISE', 'SIN', .14, 6
    d = cone.modifiers.new('d', 'DISPLACE')
    d.texture, d.texture_coords, d.strength = t, 'LOCAL', .035
    band = mat('#ff8a1f', .45, sheen=.5, bump=.12, scale=70)
    lathe([(.452, .0), (.462, .02), (.445, .15), (.43, .165)], band, (0, 0, -.0), e)
    g = mat('#ffcf4a', .2, metal=1)
    for x, z, sx, sz in ((-.09, .085, .035, .17), (.09, .085, .035, .17), (0, .01, .215, .035), (0, .16, .215, .035), (0, .085, .03, .1)):
        box((sx, .045, sz), g, (x + .02, -.462, z), .012, e, rot=(-5, 0, 0))
    return e


if wanted('hat'):
    reset()
    witchhat(empty((0, 0, 0), (0, 4, 12)))
    spooky((0, 0, .4), 1.15)
    camera((-.02, 0, .42), 2.08, az=0, el=7)
    render('halloween/hat', 560, 420)


# ---------- webs, the cord, fog ----------
def thread(pts, r, m, sub=5):
    return tube(pts, r, m, n=6, sub=sub, caps=False)


if wanted('web'):
    reset()
    r = random.Random(9)
    m = mat('#ffffff', .6, emit=.9)
    spokes = [math.radians(a) for a in (-3, 9, 21, 32, 44, 55, 67, 79, 92)]
    L = [1.9, 1.42, 1.32, 1.12, 1.24, 1.08, 1.3, 1.46, 1.86]
    at = lambda a, d: Vector((cos(a) * d, 0, -sin(a) * d))
    for a, l in zip(spokes, L):
        thread([at(a, 0), at(a, l * .5) + Vector((0, 0, -.012 * l)), at(a, l)], [.0065, .005, .0035], m)
    for k in range(15):                             # the rings sag between the spokes
        d = .13 + k * .078 + .0016 * k * k
        for i in range(len(spokes) - 1):
            a, b = spokes[i], spokes[i + 1]
            j = r.uniform(-.012, .012)
            da, db = d + j, d + r.uniform(-.012, .012)
            if da > L[i] * .97 or db > L[i + 1] * .97 or r.random() < .07 + .012 * k:
                continue
            c = at((a + b) / 2, (da + db) / 2 * (.86 - .012 * k * .4))
            thread([at(a, da), c, at(b, db)], [.0042, .0034, .0042], m)
            if r.random() < .16:                    # dust caught in it
                ball(c.lerp(at(b, db), r.uniform(0, .5)), (r.uniform(.006, .016),) * 3, m, seg=8)
    for i in range(7):                              # loose ends
        a = r.choice(spokes[1:-1])
        p = at(a, r.uniform(.6, 1.1))
        thread([p, p + Vector((r.uniform(-.03, .03), 0, -.1)), p + Vector((r.uniform(-.06, .06), 0, -r.uniform(.16, .3)))], [.003, .0026, .002], m)
    world(strength=1)
    camera((.8, 0, -.8), 1.66, el=0)
    render('halloween/web', 700, 700)


if wanted('cord'):
    reset()
    r = random.Random(3)
    L = 4.0
    ropes = mat('#8a6b52', .9, sheen=.4, bump=.9, scale=38, mix='#5d4238', mixscale=9)
    for k in range(3):
        tube([(-.4 + i * .05, cos(TAU * i * .05 / .4 + k * TAU / 3) * .055, sin(TAU * i * .05 / .4 + k * TAU / 3) * .055) for i in range(97)], .062, ropes, n=12, sub=2)
    for i in range(110):                            # stray fibres
        x, a = r.uniform(0, L), r.uniform(0, TAU)
        p = Vector((x, cos(a) * .1, sin(a) * .1))
        tube([p, p + Vector((r.uniform(.03, .1), cos(a) * .03, sin(a) * .035)), p + Vector((r.uniform(.08, .2), cos(a) * .05, sin(a) * .08 - .02))], [.006, .005, .002], ropes, n=5, sub=3)
    web = mat('#b9aecb', .7, emit=.55)
    def drape(x0, x1, d, rows):                     # a web hung like a hammock under the cord
        n = max(3, round((x1 - x0) / .16))
        top = [Vector((x0 + (x1 - x0) * i / n, -.09, -.05)) for i in range(n + 1)]
        low = []
        for i, p in enumerate(top):
            t = i / n
            low.append(p + Vector((r.uniform(-.03, .03), 0, -d * (4 * t * (1 - t)) ** .8 * r.uniform(.8, 1.1))))
        for s in (-L, 0, L):
            q = Vector((s, 0, 0))
            for a, b in zip(top, low):
                if (a - b).length > .03:
                    thread([a + q, b + q], .0065, web, 2)
            for k in range(1, rows + 1):
                f = k / rows
                for i in range(n):
                    if (low[i] - top[i]).length + (low[i + 1] - top[i + 1]).length < .06 or (s == 0 and False):
                        continue
                    a, b = top[i].lerp(low[i], f), top[i + 1].lerp(low[i + 1], f)
                    thread([a + q, (a + b) / 2 + Vector((0, 0, -.025 - .02 * f)) + q, b + q], .0052 + (.003 if k == rows else 0), web, 4)
    drape(.1, 1.25, .42, 5)
    drape(1.35, 2.0, .26, 3)
    drape(2.1, 3.5, .5, 6)
    drape(3.55, 3.98, .2, 3)
    studio((L / 2, 0, 0), 2)
    camera((L / 2, 0, 0), L, el=0)
    render('halloween/cord', 1400, 420)


def noise(w, h, cells, seed, octaves=5, fall=.52):
    """Cloudy noise that repeats sideways."""
    g = np.random.default_rng(seed)
    out, amp, tot = np.zeros((h, w)), 1, 0
    for o in range(octaves):
        cx, cy = int(cells[0] * 2 ** o), int(cells[1] * 2 ** o) + 2
        a = g.random((cy + 1, cx))
        x, y = np.arange(w) / w * cx, np.arange(h) / h * (cy - 1)
        xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = x - xi, y - yi
        fx, fy = fx * fx * fx * (fx * (fx * 6 - 15) + 10), (fy * fy * fy * (fy * (fy * 6 - 15) + 10))[:, None]
        x1 = (xi + 1) % cx
        top = a[yi][:, xi % cx] * (1 - fx) + a[yi][:, x1] * fx
        bot = a[yi + 1][:, xi % cx] * (1 - fx) + a[yi + 1][:, x1] * fx
        out += amp * (top * (1 - fy) + bot * fy)
        tot += amp
        amp *= fall
    return out / tot


if wanted('fog'):
    w, h = 1200, 260
    n = noise(w, h, (4, 1.6), 5, 6, .55)
    m = noise(w, h, (3, 1), 8, 4)
    y = np.linspace(0, 1, h)[:, None]
    env = np.clip(y / .55, 0, 1) ** 1.3 * np.clip((1 - y) / .45, 0, 1) ** 1.6
    a = np.clip((n * .8 + m * .45 - .36) * 2.2, 0, 1) ** 1.2 * env
    save('halloween/fog', np.dstack([np.ones((h, w))] * 3 + [np.clip(a, 0, 1)]))


# ---------- the witch on her broom ----------
def striped(p0, p1, r0, r1, c1, c2, n, parent=None):
    p0, p1 = Vector(p0), Vector(p1)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        tube([p0.lerp(p1, a), p0.lerp(p1, (a + b) / 2), p0.lerp(p1, b)], [r0 + (r1 - r0) * a, (r0 + (r1 - r0) * (a + b) / 2) * 1.05, r0 + (r1 - r0) * b], mat((c1, c2)[i % 2], .8, sheen=.6, bump=.4, scale=70), parent, n=16, sub=2)


def boot(loc, rot, s, parent):
    e = empty(loc, rot, parent, s)
    m = mat('#2a1838', .28, coat=.8, bump=.08, scale=30)
    blend([tube([(0, 0, .3), (0, 0, .1), (.04, 0, .02)], [.11, .1, .105], None, e), tube([(.0, 0, .0), (.16, 0, -.02), (.33, 0, .0), (.45, 0, .08), (.46, 0, .17)], [.1, .1, .075, .05, .024], None, e)], .014, m, 4)
    tube([(cos(a) * .115, sin(a) * .115, .31) for a in [TAU * i / 20 for i in range(21)]], .032, m, e, n=10, sub=2, caps=False)
    box((.11, .16, .09), m, (-.03, 0, -.1), .015, e)
    g = mat('#ffcf4a', .2, metal=1)
    for y in (-1, 1):
        box((.09, .02, .085), g, (.12, y * .105, .04), .01, e)
        box((.045, .025, .04), m, (.12, y * .109, .04), .004, e)


def witch(t):
    reset()
    w = TAU * t
    s = lambda k=0: sin(w + k)
    root = empty((0, 0, .02 * s(.4)), (0, -7 + 1.6 * s(0), 0))
    skin = mat('#8fc04a', .5, sss=.3, coat=.12, bump=.05, scale=25, mix='#7fb03e', mixscale=3)
    dress = mat('#7a3aa8', .8, sheen=.8, bump=.3, scale=60, mix='#6a2f97', mixscale=4)
    wood, straw = mat('#7a4e2c', .75, bump=.7, scale=22, mix='#5c3820'), [mat(c, .8, sheen=.4) for c in ('#e0a53c', '#c98a2b', '#eebb58')]
    # the broom
    tube([(-.85, 0, .02), (-.4, 0, -.01), (.1, 0, .03), (.6, 0, -.01), (1.05, 0, .06), (1.32, 0, .03)], [.04, .044, .038, .045, .038, .044], wood, root, n=14, sub=8)
    r = random.Random(6)
    for i in range(170):
        a, q = r.uniform(0, TAU), r.uniform(.1, 1) ** .6
        ln, fan = r.uniform(.72, 1.0), .24 * q
        c, d = cos(a), sin(a)
        wv = .02 * s(a + i)
        tube([(-.72, c * .05 * q, d * .05 * q + .01), (-.95, c * .13 * q, d * .13 * q), (-1.15, c * fan, d * fan + wv), (-.72 - ln, c * fan * .82, d * fan * .75 - .03 + wv * 1.6)], [.014, .015, .013, .005], straw[i % 3], root, n=5, sub=4)
    ball((-.98, 0, 0), (.24, .13, .13), straw[1], root)
    for x in (-.76, -.8, -.84):
        q = .062 + (-.74 - x) * .28
        tube([(x, cos(a) * q, sin(a) * q + .005) for a in [TAU * i / 20 for i in range(21)]], .02, mat('#d8452a', .7, sheen=.5), root, n=8, sub=2, caps=False)
    # a lantern on the nose of the broom
    lan = empty((1.27, 0, .0), (0, 9 * s(-.9), 0), root)
    tube([(0, 0, 0), (0, 0, -.17)], .008, wood, lan, n=6)
    pumpkin((0, 0, -.33), .33, 1.0, 'grin', lan, rot=(0, 0, 34), seed=3)
    # legs, then the dress over them
    for y in (-1, 1):
        k = 7 * s(y * .8)
        hip, knee = Vector((-.08, y * .13, .13)), Vector((.24, y * .2, .0))
        sh = Vector((sin(math.radians(-14 + k)), 0, -cos(math.radians(-14 + k)))) * .36
        striped(hip, knee, .1, .085, '#ff8a1f', '#2f1a42', 4, root)
        striped(knee, knee + sh, .085, .062, '#2f1a42', '#ff8a1f', 5, root)
        boot(knee + sh * 1.12 + Vector((0, 0, -.02)), (0, k * .8 - 8, y * -4), .82, root)
    blend([ball((-.12, 0, .2), (.27, .24, .19), None, root), ball((-.04, 0, .4), (.185, .185, .2), None, root), ball((.06, 0, .6), (.16, .2, .13), None, root)], .018, dress, 7)
    def skirt(u, v):
        a = -2.3 + 4.6 * u
        R = .2 + .16 * v
        wave = .05 * v * sin(5 * a + w) + .05 * v * v * sin(w - 2 + a)
        return Vector((-.12 - .42 * v ** 1.2 * (1 + .3 * cos(a)) + .12 * abs(sin(a)) * v, sin(a) * (R + .05 * v) * 1.02, .26 + cos(a) * .12 * (1 - v) - .2 * v ** 1.5 * (.6 - .6 * cos(a)) + wave))
    sheet(skirt, 40, 14, twoface('#7a3aa8', '#ff8a1f'), root, .02)
    tube([(-.09 + cos(a) * .19, sin(a) * .195, .33 + .05 * cos(a)) for a in [TAU * i / 24 for i in range(25)]], .034, mat('#ff8a1f', .5, sheen=.5), root, sub=2, caps=False, n=12)
    # arms
    for y in (-1, 1):
        sh, el, ha = Vector((.06, y * .18, .62)), Vector((.26, y * .29, .38)), Vector((.52 + .1 * (y > 0), y * .03, .11))
        tube([sh, el, el.lerp(ha, .72)], [.085, .08, .115], dress, root, n=18, sub=8)
        tube([el.lerp(ha, .5), ha], [.045, .042], skin, root, n=12)
        blend([ball(ha + Vector((0, 0, -.045)), (.062, .062, .062), None, root)] + [tube([ha + Vector((-.045 + .032 * i, y * .045, -.02)), ha + Vector((-.045 + .032 * i, -y * .01, -.0)), ha + Vector((-.045 + .032 * i, -y * .055, -.05))], .021, None, root, n=8, sub=3) for i in range(4)], .009, skin, 3)
    # the cape
    def cape(u, v):
        q = -1 + 2 * v
        x = .02 - 1.02 * u ** 1.05
        wide = .14 + .36 * u ** .8
        ph = 5.4 * u - w
        up = .05 * u + .13 * u * sin(ph) + .035 * u * sin(ph * 1.7 + 3 * q)
        fold = .035 * u * sin(9 * q + w * 1 + 3 * u)
        return Vector((x + .06 * u * cos(3 * q + w), q * wide * .62 + fold - .1 * u, .7 + .16 * u + up + q * wide * .66 - .12 * abs(q) * (1 - u)))
    sheet(cape, 46, 22, twoface('#ff8a1f', '#38194f'), root, .018)
    tube([(.04 + cos(a) * .13, sin(a) * .15, .71 + .02 * cos(a)) for a in [TAU * i / 24 for i in range(25)]], .04, mat('#38194f', .75, sheen=.8), root, sub=2, caps=False, n=12)
    ball((.17, -.06, .7), (.03, .035, .035), mat('#8dff3a', .1, coat=1, emit=.5), root)
    # her head
    h = empty((.15, 0, .95), (0, 6 + 2.5 * s(.7), -6), root)
    blend([ball((0, 0, 0), (.25, .235, .25), None, h), ball((.07, 0, -.14), (.17, .165, .13), None, h), ball((.19, 0, -.23), (.075, .07, .075), None, h), ball((.13, -.13, -.07), (.09, .07, .07), None, h), ball((.13, .13, -.07), (.09, .07, .07), None, h),
           tube([(.2, 0, .02), (.35, 0, .035), (.47, 0, -.02), (.52, 0, -.12)], [.075, .062, .045, .02], None, h, n=16)], .012, skin, 5)
    ball((.37, -.04, .07), .022, mat('#6f9a36', .5, sss=.3), h, seg=16)
    lid = mat('#7a3aa8', .6, sss=.2)
    for y in (-1, 1):
        ball((.185, y * .105, .055), (.062, .064, .068), mat('#fffbe6', .1, coat=1), h)
        ball((.232, y * .112, .05), (.024, .033, .036), mat('#f0a818', .15, coat=1), h)
        ball((.247, y * .114, .05), (.014, .017, .024), mat('#120818', .05, coat=1), h)
        ball((.262, y * .108, .066), .0075, mat('#ffffff', .1, emit=2), h, seg=10)
        ball((.176, y * .106, .085), (.066, .07, .058), lid, h, (0, 24, 0))
        tube([(.235, y * .045, .135), (.24, y * .105, .165), (.17, y * .18, .15)], [.017, .021, .01], mat('#c9490f', .8, sheen=.5), h, n=10)
        ball((-.0, y * .235, .0), (.05, .035, .075), skin, h, (0, 0, y * 20))
        ball((.17, y * .16, -.075), (.03, .04, .03), mat('#a8c94e', .7, sss=.4), h)
    ink = mat('#2a0f22', .6)
    tube([(.225, .075, -.115), (.26, .0, -.15), (.235, -.09, -.13), (.175, -.17, -.075)], [.012, .02, .02, .008], ink, h, n=10)
    box((.02, .035, .04), mat('#fff3cf', .3, coat=.5), (.268, -.03, -.142), .008, h)
    hair = [mat(c, .55, sheen=.6, coat=.15) for c in ('#f0641a', '#d94f10', '#ff8130')]
    r = random.Random(2)
    for i in range(34):
        a = r.uniform(.45, 1.0) * pi * (1 if i % 2 else -1)
        z0 = r.uniform(-.13, .13)
        b0 = Vector((cos(a) * .22, sin(a) * .225, z0))
        ln = r.uniform(.38, .62)
        ph = i * .7
        pts = [b0]
        for k in range(1, 6):
            f = k / 5
            pts.append(b0 + Vector((-ln * f - .02, sin(a) * .07 * sin(pi * f) + .025 * sin(7 * f + ph - w), -.09 * f + .06 * f * sin(6 * f + ph * .3 - w) + z0 * .8 * f)))
        tube(pts, [.036, .04, .036, .03, .02, .007], hair[i % 3], h, n=8, sub=4)
    ha = empty((-.015, 0, .13), (0, -13 + 2 * s(.3), 0), h, .5)
    witchhat(ha, .12 + .07 * s(-.8), mat('#3f1c5c', .8, sheen=.9, bump=.35, scale=55, mix='#31154a', mixscale=5))
    # the cat who did not want to come
    c = empty((-1.12, -.02, .17), (0, 4 * s(1.4), 6), root, .7)
    cat_parts(c, t, 'ride')


def cat_parts(e, t, pose='sit'):
    w = TAU * t
    s = lambda k=0: sin(w + k)
    fur, pink = mat('#33254a', .7, sheen=1, bump=.55, scale=60, detail=6), mat('#f08aa8', .5, sss=.3)
    if pose == 'sit':
        blend([ball((-.09, 0, .2), (.235, .2, .2), None, e), ball((.03, 0, .37), (.155, .155, .2), None, e), ball((.07, 0, .5), (.12, .125, .13), None, e), ball((.0, -.15, .12), (.16, .075, .13), None, e), ball((.0, .15, .12), (.16, .075, .13), None, e)]
              + [tube([(.12, y * .075, .36), (.17, y * .075, .16), (.18, y * .075, .04)], [.075, .055, .05], None, e) for y in (-1, 1)]
              + [ball((.215, y * .075, .035), (.075, .052, .04), None, e) for y in (-1, 1)] + [ball((.14, y * .185, .035), (.085, .05, .038), None, e) for y in (-1, 1)], .014, fur, 6)
        T = [(-.27, 0, .1), (-.42, .02, .07), (-.55, .03 + .04 * s(.3), .14), (-.6, .03 + .09 * s(0), .3), (-.55, .02 + .12 * s(-.5), .46), (-.62, .02 + .15 * s(-1.0), .58)]
        tube(T, [.06, .062, .06, .056, .05, .036], fur, e, n=14)
        hd = empty((.13, 0, .7), (5 * s(.4), -5 + 4 * s(0), 5 * s(1.2)), e)
    else:
        blend([ball((-.05, 0, .16), (.24, .16, .15), None, e), ball((-.2, 0, .2), (.15, .15, .15), None, e)] + [tube([(x, y * .1, .14), (x + .05, y * .17, .02), (x + .04, y * .16, -.12)], [.06, .05, .045], None, e) for x in (-.2, .12) for y in (-1, 1)], .018, fur, 6)
        rough_up(tube([(-.3, 0, .24), (-.42, 0, .42 + .02 * s(0)), (-.4, .01, .62), (-.3 + .05 * s(1), .02, .8)], [.05, .085, .1, .05], fur, e, n=16, sub=8), .05, .04)
        hd = empty((.2, 0, .32), (0, -6 + 3 * s(2), -12), e)
    blend([ball((0, 0, 0), (.185, .205, .17), None, hd), ball((.13, -.045, -.06), (.06, .06, .05), None, hd), ball((.13, .045, -.06), (.06, .06, .05), None, hd), ball((.03, -.12, -.05), (.1, .09, .09), None, hd), ball((.03, .12, -.05), (.1, .09, .09), None, hd)], .012, fur, 5)
    tw = 9 * max(0, s(2.2)) ** 6
    for y in (-1, 1):
        ear = empty((-.01, y * .115, .12), (y * (-16 - (tw if y < 0 else 0)) if pose == 'sit' else y * -52, -6, 0), hd)
        lathe(curve_profile([(0, .175), (.03, .13), (.075, .02), (.07, -.05)], 5), fur, (0, 0, 0), ear, 24)
        ball((.035, 0, .035), (.035, .045, .075), pink, ear, seg=20)
        big = 1 if pose == 'sit' else 1.2
        ball((.142, y * .085, .015), (.05 * big, .062 * big, .064 * big), mat('#c8f23c', .1, coat=1, emit=.35), hd)
        ball((.184 + .008 * (big - 1) * 5, y * .088, .015), (.017, .019 if pose == 'sit' else .014, .046 if pose == 'sit' else .02), mat('#120818', .05, coat=1), hd)
        ball((.196, y * .078, .038), .0095, mat('#ffffff', .1, emit=2.5), hd, seg=10)
        for k in (-1, 0, 1):
            tube([(.16, y * .07, -.06 + .012 * k), (.17, y * .19, -.05 + .03 * k), (.13, y * .3, -.06 + .055 * k)], [.0035, .003, .0015], mat('#efe6ff', .5, emit=.3), hd, n=5, sub=4)
    ball((.187, 0, -.035), (.018, .024, .016), pink, hd)
    if pose == 'sit':
        tube([(cos(a) * .125 + .065, sin(a) * .13, .555 + .03 * -cos(a)) for a in [TAU * i / 20 for i in range(21)]], .022, mat('#ff8a1f', .45, sheen=.4), e, sub=2, caps=False, n=10)
        ball((.2, 0, .5), .036, mat('#ffcf4a', .2, metal=1), e, seg=24)
    else:
        ball((.182, 0, -.085), (.014, .03, .022), mat('#5a1530', .5), hd)


if wanted('witch'):
    N = 12
    for f in range(0, N, 4 if QUICK else 1):
        witch(f / N)
        spooky((0, 0, .4), 1.55, 1.05)
        camera((-.16, 0, .52), 3.36, az=26, el=5)
        render('halloween/witch', 800, 600, f)

if wanted('cat'):
    N = 12
    for f in range(N):
        reset()
        cat_parts(empty(), f / N)
        spooky((0, 0, .4), .85, 1.15)
        camera((-.12, 0, .47), 1.32, az=42, el=6)
        render('halloween/cat', 360, 330, f)


# ---------- bones: the hand from the grave, and the cook ----------
def bone(a, b, r, m, parent=None, knob=1.5):
    a, b = Vector(a), Vector(b)
    tube([a, a.lerp(b, .12), a.lerp(b, .3), a.lerp(b, .5), a.lerp(b, .7), a.lerp(b, .88), b], [r * knob, r * knob * .96, r * .92, r * .8, r * .92, r * knob * .96, r * knob], m, parent, n=12, sub=4)


def ivory(dirt=0):
    return mat('#f3e8cd', .5, sss=.25, coat=.15, bump=.14, scale=24, mix='#d8c496' if not dirt else '#a58a5e', mixscale=3.5)


def bonehand(e, m, curl=(0, 0, 0, 0), spread=1.0, thumb=0):
    """Palm up the z axis, back of the hand to -y."""
    for i in range(4):
        x = (-.105 + .07 * i)
        a = math.radians((-15 + 10 * i) * spread)
        p0 = Vector((x * .55, 0, .06))
        p1 = p0 + Vector((sin(a), 0, cos(a))) * .23
        bone(p0, p1, .021, m, e, 1.35)
        ln = (.15, .175, .165, .13)[i]
        d, c = a * 1.35, 0
        for k in range(3):
            c += math.radians(curl[i]) * (.6 + .4 * k)
            v = Vector((sin(d) * cos(c), -sin(c), cos(d) * cos(c)))
            p2 = p1 + v * ln * (1, .72, .55)[k]
            bone(p1 + v * .012, p2 - v * .006, (.021, .018, .0155)[k], m, e, 1.42)
            p1 = p2
    a = math.radians(-58 + thumb)
    p = Vector((-.05, 0, .06))
    for k, ln in enumerate((.13, .12, .09)):
        q = p + Vector((sin(a), -.15, cos(a))).normalized() * ln
        bone(p, q, .023 - .002 * k, m, e, 1.4)
        p, a = q, a + math.radians(14)
    for i in range(7):                              # the little stones of the wrist
        ball((-.06 + .04 * (i % 4) + (.02 if i > 3 else 0), 0, .012 + .04 * (i > 3)), (.028, .03, .025), m, e, seg=16)


if wanted('hand'):
    N = 14
    for f in range(N):
        reset()
        w = TAU * f / N
        m = ivory(1)
        arm = empty((0, 0, 0), (0, 4 * sin(w), 0))
        bone((-.045, .01, -.75), (-.04, 0, -.02), .032, m, arm)
        bone((.05, .03, -.75), (.045, .01, -.02), .028, m, arm)
        h = empty((0, 0, .02), (0, 21 * sin(w - .5), 0), arm)
        g = lambda k: 9 + 9 * sin(w - 1.2 - k * .5)
        bonehand(h, m, (g(0), g(1), g(2), g(3)), 1.0, 6 * sin(w))
        spooky((0, 0, 0), .75, 1.05)
        camera((0, 0, .0), 1.0, az=-12, el=4)
        render('halloween/hand', 320, 460, f)


def ik(a, c, l1, l2, bend):
    """Where the elbow goes between shoulder a and hand c; bend says which way it points."""
    a, c = Vector(a), Vector(c)
    d = c - a
    L = min(d.length, (l1 + l2) * .995)
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
    y = math.sqrt(max(0, l1 * l1 - x * x))
    n = d.normalized()
    b = Vector(bend)
    b = (b - n * b.dot(n)).normalized()
    return a + n * x + b * y


def cook(t):
    """A small skeleton in a cook's hat who stirs the pot."""
    w = TAU * t
    m = ivory()
    tip = Vector((.02 + .27 * cos(w), -.02 + .2 * sin(w), .78))
    grip = Vector((-.2 + .13 * cos(w), .3 + .09 * sin(w), 1.72))
    up = (grip - tip).normalized()
    wood = mat('#a8713c', .65, bump=.5, scale=20, mix='#8a5a2c')
    tube([tip, tip + up * .25, grip + up * .22], [.03, .026, .034], wood, n=12)
    ball(tip, (.11, .1, .05), wood)
    R = Matrix.Translation((-.66 + .02 * cos(w), .62, .0)) @ Matrix.Rotation(math.radians(-44 + 4 * sin(w)), 4, 'Z') @ Matrix.Rotation(math.radians(5 + 2.5 * cos(w)), 4, 'Y')
    e = empty()
    e.matrix_world = R
    bob = .015 * sin(2 * w)
    pts = [(-.02, 0, .55), (-.05, 0, .75), (-.02, 0, .98), (0, 0, 1.2), (.01, 0, 1.33 + bob)]
    for i in range(13):
        f = i / 12 * 3.999
        a, b = Vector(pts[int(f)]), Vector(pts[int(f) + 1])
        ball(a.lerp(b, f % 1), (.058, .062, .032), m, e, seg=18)
    blend([ball((-.02, y * .11, .56), (.09, .13, .1), None, e, (y * 25, 0, 0)) for y in (-1, 1)], .02, m, 4)
    for i in range(5):                              # ribs
        z, q = 1.17 - i * .085, (.17, .205, .215, .2, .165)[i]
        for y in (-1, 1):
            tube([(-.035, y * .02, z + .03), (-.05, y * q * .8, z + .02), (.05, y * q * 1.05, z - .03), (.15, y * q * .62, z - .06), (.17, y * .03, z - .045)], [.022, .024, .024, .022, .02], m, e, n=10, sub=5)
    tube([(.175, 0, 1.16), (.185, 0, .98), (.175, 0, .85)], [.036, .034, .02], m, e, n=12, flat=.8)
    for y in (-1, 1):
        bone((-.02, y * .1, .5), (.02, y * .13, .02), .035, m, e)
        tube([(.12, y * .03, 1.21), (.05, y * .14, 1.25), (-.02, y * .235, 1.23)], [.022, .02, .026], m, e, n=10)
        sh = R @ Vector((0, y * .245, 1.2))
        ha = grip if y > 0 else tip.lerp(grip, .66)
        ha = ha + Vector((0, -.03, 0))
        el = ik(sh, ha, .34, .36, R.to_3x3() @ Vector((-.25, y * .9, -.7)))
        ball(sh, .052, m, seg=20)
        bone(sh, el, .032, m)
        bone(el, ha - (ha - el).normalized() * .05, .028, m)
        side = up.cross(ha - el).normalized()
        blend([ball(ha - (ha - el).normalized() * .03, (.05, .05, .05))] + [tube([ha + up * (.045 - .03 * i) - side * .045, ha + up * (.045 - .03 * i) + (ha - el).normalized() * .048, ha + up * (.045 - .03 * i) + side * .05], .018, n=8, sub=4) for i in range(4)], .009, m, 2)
    hd = empty((.06, 0, 1.6 + bob), (4 * sin(w + .5), 4 + 4 * sin(w), 8 * sin(w - .6)), e)
    skull((0, 0, 0), .62, hd, glow='#9bff3a', jaw=7 + 7 * max(0, sin(2 * w)))
    cloth = mat('#fff9ee', .85, sheen=.6, sss=.2, bump=.12, scale=30)
    c = empty((-.03, 0, .27), (0, -9 + 2 * sin(w), 0), hd)
    lathe(curve_profile([(.0, -.04), (.2, -.04), (.215, .02), (.2, .14), (.19, .16), (0, .16)], 5), cloth, (0, 0, 0), c)
    q = [ball((.13 * cos(a), .13 * sin(a), .24 + .02 * sin(a * 2)), (.13, .13, .12), None, c, seg=24) for a in [TAU * i / 7 for i in range(7)]] + [ball((0, 0, .27), (.17, .17, .13), None, c)]
    blend(q, .016, cloth, 4)
    sc = mat('#ff7a14', .8, sheen=.7, bump=.4, scale=50)
    tube([(cos(a) * .12 + .01, sin(a) * .13, 1.31 + bob - .03 * cos(a)) for a in [TAU * i / 24 for i in range(25)]], .042, sc, e, sub=2, caps=False, n=12)
    for y in (-1, 1):
        tube([(.14, y * .01, 1.28 + bob), (.19, y * .06, 1.2 + bob), (.2, y * .09, 1.12 + bob)], [.028, .045, .03], sc, e, n=10, flat=.5)


def pot(goo=True):
    """The iron cauldron, full to the brim. Returns what hides the cook."""
    before = set(bpy.data.objects)
    iron = mat('#3a3346', .5, metal=.35, coat=.35, bump=.45, scale=14, mix='#2a2434', mixscale=4)
    lathe(curve_profile([(0, .1), (.3, .12), (.55, .27), (.69, .5), (.68, .72), (.58, .87), (.56, .93), (.64, .97), (.66, 1.01), (.62, 1.04), (.56, 1.02), (.53, .95), (.53, .8)], 7), iron)
    lathe(curve_profile([(.69, .57), (.715, .59), (.715, .65), (.69, .67)], 4), iron)
    for i in range(14):
        a = TAU * i / 14
        ball((cos(a) * .715, sin(a) * .715, .62), .024, iron, seg=14)
    for a in (-2.3, -.84, pi / 2):
        tube([(cos(a) * .42, sin(a) * .42, .22), (cos(a) * .5, sin(a) * .5, .1), (cos(a) * .6, sin(a) * .6, -.06)], [.1, .075, .06], iron, n=14)
    for k in (-1, 1):
        tube([(k * .64, -.02, .86), (k * .74, -.02, .9), (k * .7, -.02, .96)], .03, iron, n=10)
        tube([(k * (.75 + .02 * cos(a)), -.02 + .1 * cos(a), .8 + .1 * sin(a)) for a in [TAU * i / 20 for i in range(21)]], .022, iron, n=10, sub=2, caps=False)
    g = mat('#8fe01c', .12, sss=.3, coat=1, emit=.42, bump=.06, scale=5)
    r = random.Random(8)
    G = [ball((0, 0, .86), (.555, .555, .13))]
    for i in range(8):
        a, q = r.uniform(0, TAU), r.uniform(.1, .42)
        G.append(ball((cos(a) * q, sin(a) * q, .97), (r.uniform(.05, .13),) * 3, seg=24))
    for a, d in ((-1.95, .34), (-1.6, .16), (-1.3, .52), (-1.02, .22), (-.55, .3), (-2.5, .2)):   # it boils over
        x, y = cos(a), sin(a)
        G.append(tube([(x * .48, y * .48, 1.0), (x * .6, y * .6, 1.05), (x * .69, y * .69, .98), (x * .655, y * .655, .9 - d * .1), (x * (.6 + .1 * min(1, d * 1.8)), y * (.6 + .1 * min(1, d * 1.8)), .9 - d * .6), (x * .725, y * .725, .92 - d)], [.07, .075, .06, .045, .04, .062], n=14))
    blend(G, .015, g, 6)
    return [o for o in bpy.data.objects if o not in before]


def logs():
    bark, cut = mat('#6b4630', .9, bump=1, scale=16, mix='#4a2f22'), mat('#d8a56a', .8, bump=.3, scale=30)
    for x, y, a, ln in ((-.05, -.3, 12, 1.25), (.1, .1, -24, 1.2), (0, -.42, -10, 1.0), (-.2, .3, 40, 1.1)):
        e = empty((x, y, .0), (0, 0, a))
        rough_up(tube([(-ln / 2, 0, 0), (0, 0, .015), (ln / 2, 0, 0)], .085, bark, e, n=18, caps=False), .02, .08)
        for k in (-1, 1):
            ball((k * ln / 2, 0, 0), (.012, .08, .08), cut, e)
    st = [mat(c, .85, bump=.6, scale=12) for c in ('#8b7f98', '#6f647e', '#9c91a8')]
    for i in range(13):
        a = TAU * i / 13
        rough_up(ball((cos(a) * .86, sin(a) * .62 - .05, -.05), (.14, .12, .1), st[i % 3], rot=(0, 0, i * 40), seg=24), .05, .12)


def brewlight():
    spooky((0, 0, .9), 1.35, 1.0)
    point((0, 0, 1.35), 16, '#9bff3a', .35)
    point((0, -.6, .12), 9, '#ff8a2a', .2)


BREWCAM = dict(target=(-.1, 0, 1.03), width=2.5, az=0, el=11)
if wanted('cook'):
    N = 14
    for f in range(0, N, 5 if QUICK else 1):
        reset()
        for o in pot():
            o.is_holdout = True
        cook(f / N)
        brewlight()
        camera(**BREWCAM)
        render('halloween/cook', 600, 640, f)
if wanted('pot'):
    reset()
    pot()
    logs()
    brewlight()
    camera(**BREWCAM)
    render('halloween/pot', 600, 640)
if wanted('fire'):
    N = 10
    for f in range(N):
        reset()
        w = TAU * f / N
        r = random.Random(3)
        for layer, (c, em, k, n) in enumerate(((('#ff9a14', '#e2340a'), 1.0, 1, 11), (('#ffcf2e', '#ff7a10'), 1.05, .72, 9), (('#fff6b8', '#ffc22e'), 1.1, .42, 7))):
            for i in range(n):
                x = (-.5 + i / (n - 1)) * 1.05
                h = (.46 - .9 * x * x) * k * (.72 + .28 * sin(w * r.choice((1, 2)) + i * 2.1)) * r.uniform(.8, 1.15)
                sw = .07 * sin(w + i * 1.7)
                tube([(x, -.02 * layer, .0), (x + sw * .3, -.02 * layer, h * .35), (x + sw, -.02 * layer, h * .7), (x + sw * .4, -.02 * layer, h)], [.08 * (.6 + .4 * k), .078 * (.6 + .4 * k), .04 * k + .012, .004], glow(*c, em, (.02, .4 * k)), n=12, sub=6)
        world(strength=.3)
        camera((0, 0, .22), 1.4, el=2)
        render('halloween/fire', 340, 150, f)


# ---------- what goes into the pot, and what comes out ----------
if wanted('bits'):
    for f in range(4):
        reset()
        steel = mat('#d9dde8', .18, metal=1)
        if f == 0:                                  # a hook
            e = empty((0, 0, 0), (0, 0, 24))
            tube([(.12, 0, .62), (.12, 0, .1), (.1, 0, -.25), (-.08, 0, -.5), (-.32, 0, -.42), (-.4, 0, -.14)], [.055, .06, .062, .064, .056, .03], steel, e, n=16, sub=8)
            lathe([(0, .3), (.05, .16), (.11, .0), (0, .0)], steel, (-.4, 0, -.12), e, 24)
            tube([(-.34, 0, .0), (-.24, 0, -.08), (-.2, 0, -.2)], [.05, .035, .008], steel, e, n=10)
            tube([(.12 + cos(a) * .1, 0, .7 + sin(a) * .1) for a in [TAU * i / 20 for i in range(21)]], .04, steel, e, n=10, sub=2, caps=False)
            for k in range(5):
                tube([(.12 + cos(a) * .078, sin(a) * .078, .36 + k * .045) for a in [TAU * i / 16 for i in range(17)]], .028, mat('#ff5a1f', .5, sheen=.5), e, n=8, sub=2, caps=False)
        elif f == 1:                                # a script, line by line
            e = empty((0, 0, 0), (0, 8, 16))
            pap = mat('#fbf0d6', .85, bump=.12, scale=9, mix='#eedcb2', mixscale=2)
            sheet(lambda u, v: Vector((-.4 + .8 * u, .05 * sin(v * 5), .55 - 1.1 * v)), 6, 20, pap, e, .025)
            for z, k in ((.57, 1), (-.57, -1)):
                tube([(-.47, -.03 * k, z), (.47, -.03 * k, z)], .075, pap, e, n=20, caps=False)
                for x in (-1, 1):
                    ball((x * .5, -.03 * k, z), (.045, .055, .055), mat('#7a3aa8', .35, coat=.6), e)
            for i in range(7):
                z = .38 - i * .125
                y = .05 * sin((.55 - z) / 1.1 * 5) - .022
                box((.6 if i % 3 else .34, .012, .04), mat('#ff7a14' if i == 0 else '#6a5478', .7), (0 if i % 3 else -.13, y, z), .004, e)
        elif f == 2:                                # a clapperboard
            e = empty((0, 0, -.05), (0, -6, 20))
            dk, wh = mat('#2c2036', .4, coat=.5), mat('#fff6e6', .5)
            box((1.0, .08, .62), dk, (0, 0, -.12), .03, e)
            for q, z, a in ((e, .26, 0), (e, .4, -17)):
                g = empty((-.5, 0, z), (0, a, 0), q)
                box((1.0, .09, .13), dk, (.5, 0, 0), .02, g)
                for i in range(4):
                    slab([(.1 + i * .24, -.063), (.2 + i * .24, -.063), (.27 + i * .24, .063), (.17 + i * .24, .063)], .1, wh, (0, 0, 0), .004, g)
            slab([(-.09, -.14), (.13, 0), (-.09, .14)], .1, mat('#ff7a14', .4, coat=.6), (0, -.01, -.13), .015, e)
        else:                                       # a microphone
            e = empty((0, 0, 0), (0, 28, 0))
            lathe(curve_profile([(0, -.6), (.07, -.59), (.09, -.5), (.13, .1), (.14, .16)], 6), mat('#7a3aa8', .3, coat=.8), (0, 0, 0), e)
            lathe([(.15, .14), (.2, .16), (.2, .24), (.15, .26)], mat('#ffcf4a', .2, metal=1), (0, 0, 0), e)
            ball((0, 0, .4), (.24, .24, .25), mat('#aeb4c6', .3, metal=.9, bump=1, scale=26), e)
        spooky((0, 0, 0), 1, 1.05)
        camera((0, 0, .04), 1.6, el=5)
        render('halloween/bits', 200, 200, f)
if wanted('phone'):
    reset()
    e = empty((0, 0, 0), (0, 0, 20))
    def rr(w, h, r):
        return [(sx * (w / 2 - r) + r * cos(a), sz * (h / 2 - r) + r * sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for a in [a0 + pi / 2 * i / 8 for i in range(9)]]
    slab(rr(.78, 1.42, .14), .12, mat('#4a2468', .25, metal=.4, coat=1), (0, 0, 0), .035, e)
    slab(rr(.7, 1.34, .11), .02, mat('#ff8a1f', .3, coat=1, emit=.55, mix='#ff5a1f', mixscale=1.2), (0, -.062, 0), .004, e)
    lathe([(0, .012), (.2, .012), (.215, 0), (.2, -.012), (0, -.012)], mat('#fff8ea', .3, emit=.5), (0, -.085, .08), e, rot=(90, 0, 0))
    slab([(-.065, -.1), (.115, 0), (-.065, .1)], .03, mat('#c2410c', .4), (0, -.1, .08), .008, e)
    slab(rr(.2, .05, .024), .02, mat('#1a0d22', .3), (0, -.075, .58), .0, e)
    for i, wd in enumerate((.5, .36)):
        slab(rr(wd, .06, .029), .012, mat('#fff8ea', .4, emit=.4), (-.29 + wd / 2, -.075, -.42 - i * .11), .0, e)
    spooky((0, 0, 0), .95)
    camera((0, 0, 0), 1.7, el=4)
    render('halloween/phone', 280, 280)
if wanted('bubble'):
    reset()
    ball((0, 0, 0), .5, mat('#b6ff4a', .03, glass=.88, ior=1.12, coat=1, emit=.12), seg=80)
    ball((0, .02, 0), .485, mat('#7fd414', .4, alpha=.28), seg=60)
    spooky((0, 0, 0), .9, 1.3)
    camera((0, 0, 0), 1.06, el=0)
    render('halloween/bubble', 120, 120)


# ---------- land: the graveyard, the wood behind it, the house on the hill ----------
def mistcol(c, y, night, near=0, far=9, most=.86):
    """What stands further away goes paler in the fog."""
    k = min(most, max(0, (y - near) / (far - near)) ** .8 * most)
    a, b = Vector(lin(c)), Vector(lin('#d6cbe2' if not night else '#5a3570'))
    return '#%02x%02x%02x' % tuple(int(255 * min(1, max(0, v)) ** (1 / 2.2)) for v in a.lerp(b, k))


def gloom(night, c=(0, 0, 0)):
    """A grey violet afternoon in fog, or moonlight with a green breath in it."""
    c = Vector(c)
    if night:
        area(c + Vector((6, 9, 9)), c, 8, 3300, '#e2bbff')
        area(c + Vector((-9, 7, 6)), c, 8, 1900, '#d3a6ff')
        area(c + Vector((-6, -9, 8)), c, 10, 2100, '#ecd3f2')
        area(c + Vector((9, -8, 2)), c, 9, 420, '#b4f07a')
        world(strength=.42, top='#ad7fc6', low='#3d443a')
    else:
        area(c + Vector((-7, -8, 10)), c, 8, 1350, '#fff3e0')
        area(c + Vector((8, 9, 7)), c, 9, 800, '#e6d6ff')
        world(strength=.8, top='#f3ecfb', low='#cfc2dc')


H1 = lambda x, y: .16 * sin(.55 * x + 1) * cos(.4 * y) + .1 * sin(1.3 * x + y) + .05 * sin(2.9 * x - 1.7 * y)
BLADES = {}


def tuft(x, y, z, s, r, key):
    b = BLADES.setdefault(key, [[], []])
    for i in range(r.randint(7, 13)):
        a, h = r.uniform(0, TAU), s * r.uniform(.5, 1.1)
        d = Vector((cos(a), sin(a) * .6, 0))
        p = Vector((x, y, z)) + d * s * .22 * r.random()
        q = Vector((-d.y, d.x, 0)) * s * .055
        n = len(b[0])
        b[0] += [p - q, p + q, p + d * s * .18 + q * .7 + Vector((0, 0, h * .6)), p + d * s * .18 - q * .7 + Vector((0, 0, h * .6)), p + d * s * .5 + Vector((0, 0, h))]
        b[1] += [(n, n + 1, n + 2, n + 3), (n + 3, n + 2, n + 4)]


def tufts():
    for key, (V, F) in BLADES.items():
        mesh(V, F, mat(key, .8, sss=.1), smooth=False)
    BLADES.clear()


def mossy(base, dark, moss, amount=.3, scale=1.0):
    """Old stone: blotched, streaked by the rain, pitted, with moss on what faces up."""
    m = bpy.data.materials.new('mossy')
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    co, geo, sep = N('ShaderNodeTexCoord'), N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ')
    L(geo.outputs['Normal'], sep.inputs[0])
    def nz(sc, stretch=(1, 1, 1), detail=6):
        mp, n = N('ShaderNodeMapping'), N('ShaderNodeTexNoise')
        mp.inputs['Scale'].default_value = stretch
        L(co.outputs['Object'], mp.inputs['Vector'])
        L(mp.outputs[0], n.inputs['Vector'])
        n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = sc * scale, detail
        return n.outputs[0]
    def ramp(src, lo, hi):
        r = N('ShaderNodeMapRange')
        r.interpolation_type = 'SMOOTHSTEP'
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
        L(src, r.inputs['Value'])
        return r.outputs[0]
    def mix(f, a, c):
        x = N('ShaderNodeMix')
        x.data_type = 'RGBA'
        i = [q for q in x.inputs if q.type == 'RGBA']
        L(f, next(q for q in x.inputs if q.type == 'VALUE' and q.enabled))
        for sock, val in zip(i, (a, c)):
            if isinstance(val, str):
                sock.default_value = (*lin(val), 1)
            else:
                L(val, sock)
        return next(o for o in x.outputs if o.type == 'RGBA')
    c = mix(ramp(nz(2.3), .38, .68), base, dark)
    c = mix(ramp(nz(7, (1, 1, .12)), .5, .82), c, dark)
    c = mix(ramp(nz(34, detail=2), .62, .76), c, dark)
    add = N('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    L(nz(5), add.inputs[0])
    add.inputs[1].default_value = 1.1
    L(sep.outputs['Z'], add.inputs[2])
    c = mix(ramp(add.outputs[0], 1.02 - amount, 1.3 - amount), c, moss)
    L(c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .92
    u = N('ShaderNodeBump')
    u.inputs['Strength'].default_value, u.inputs['Distance'].default_value = .75, .03
    L(nz(16, detail=9), u.inputs['Height'])
    L(u.outputs[0], b.inputs['Normal'])
    return m


def stonemat(night, y=0, base='#b3aaae'):
    k = lambda c: mistcol(c, y, night, 0, 10)
    return mossy(k(base if not night else '#b3a6b8'), k('#7d7386' if not night else '#6d5c76'), k('#7f9a3e' if not night else '#6f9a44'), .36)


def stone(loc, w, h, kind='round', lines=(), rot=(0, 0, 0), night=False, seed=0, tint='#b3aaae', skullcap=False, crack=0):
    """A tombstone with its words cut into it. lines: [(text, size, height up the stone)]."""
    r = random.Random(seed)
    e = empty(loc, rot)
    if kind == 'round':
        P = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * cos(a), h - w * .42 + w * .42 * sin(a)) for a in [pi * i / 22 for i in range(23)]]
    elif kind == 'shoulder':
        q = w * .3
        P = [(-w / 2, 0), (w / 2, 0), (w / 2, h - w * .42), (w / 2 - .04 * w, h - w * .36), (q, h - w * .34)] + [(q * cos(a), h - q * .95 + q * .95 * sin(a)) for a in [pi * i / 18 for i in range(19)]] + [(-q, h - w * .34), (-w / 2 + .04 * w, h - w * .36), (-w / 2, h - w * .42)]
    elif kind == 'gothic':
        P = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * (1 - (i / 12) ** 1.9), h - w * .75 + w * .75 * (i / 12) ** .92) for i in range(13)] + [(-w / 2 * (1 - (i / 12) ** 1.9), h - w * .75 + w * .75 * (i / 12) ** .92) for i in range(11, -1, -1)]
    else:                                           # a cross
        k, a = w * .17, h * .66
        P = [(-k, 0), (k, 0), (k, a - k), (w / 2, a - k * 1.15), (w / 2, a + k * 1.15), (k, a + k), (k * 1.15, h), (-k * 1.15, h), (-k, a + k), (-w / 2, a + k * 1.15), (-w / 2, a - k * 1.15), (-k, a - k)]
    m = stonemat(night, loc[1], tint)
    d = .3 * min(1.2, w)
    o = slab(P, d, m, (0, 0, 0), .045, e, seg=3)
    cut = []
    for s, size, z in lines:
        cut.append(text(s, SERIF, size, .13, None if False else m, (0, -d / 2 + .0, z), 0, e))
    if kind != 'cross' and lines:                   # a border line, also cut in
        q = []
        for x, z in P[2:]:
            if not q or math.dist(q[-1], (x * .86, .14 + z * .885)) > .035:
                q.append((x * .86, .14 + z * .885))
        tr = tube([(x, -d / 2, z) for x, z in q], .02, m, e, n=6, sub=1)
        cut.append(tr)
    for i in range(4):                              # chips out of the edges
        x, z = r.choice(P[2:])
        cut.append(ball((x * 1.03, r.uniform(-d / 2, d / 2), z * 1.01), r.uniform(.03, .085), m, e, seg=10))
    if crack:                                       # one long crack from the edge
        x, z = crack
        top, bot = [], []
        for i in range(8):
            f = i / 7
            j = .05 * (-1) ** i * (1 - f * .5)
            top.append((x * (1 - f * .5) + j * .5, z - f * .5 + j + .022 * (1 - f)))
            bot.append((x * (1 - f * .5) + j * .5, z - f * .5 + j - .022 * (1 - f) - .004))
        cut.append(slab(top + bot[::-1], .12, m, (0, -d / 2, 0), 0, e, smooth=False))
    dark = mat(mistcol('#3f3150' if not night else '#120a1e', max(0, loc[1]), night), .95)
    if lines:
        o = carve(o, cut, dark)
    else:
        o = carve(o, cut, m)
    o.parent = e
    bpy.context.view_layer.update()
    o.matrix_parent_inverse = e.matrix_world.inverted()
    b = slab([(-w * .62, -.07), (w * .62, -.07), (w * .6, .1), (-w * .6, .1)], d * 1.7, m, (0, 0, 0), .04, e)
    if kind == 'cross':                             # a ring round the cross
        tube([(cos(a) * w * .3, 0, h * .66 + sin(a) * w * .3) for a in [TAU * i / 28 for i in range(29)]], .06 * w, m, e, n=8, sub=1, caps=False)
    if skullcap:
        k = skull((0, -d / 2 + .02, skullcap), w * .2, e, rot=(0, 0, -90))
    return e


def candle(loc, h, night, r=.05, lit=True):
    e = empty(loc)
    wax = mat('#f7ecd2', .5, sss=.5, coat=.2)
    lathe(curve_profile([(0, 0), (r * 1.5, 0), (r * 1.25, .02), (r, .05), (r, h * .8), (r * 1.06, h), (r * .7, h * .97), (0, h * .95)], 4), wax, (0, 0, 0), e, 20)
    for a, k in ((-1.2, .5), (-2.0, .3), (.2, .7)):
        tube([(cos(a) * r, sin(a) * r, h), (cos(a) * r * 1.12, sin(a) * r * 1.12, h * (1 - k))], [r * .25, r * .34], wax, e, n=8)
    tube([(0, 0, h), (0, 0, h + .03)], .006, mat('#2a1a1a', .9), e, n=6)
    lathe(curve_profile([(0, 0), (.03, .03), (.026, .07), (.01, .12), (0, .15)], 5), glow('#fff2a0', '#ff8a12', 1.1, (0, .14)), (0, 0, h + .02), e, 16)
    if night:
        point((loc[0], loc[1] - .12, loc[2] + h + .1), 2.2, '#ffab4a', .05)


def raven(loc, rot, s, night):
    e = empty(loc, rot, None, s)
    f = mat('#2b2140' if not night else '#241a3a', .45, sheen=.9, coat=.35, bump=.4, scale=30)
    blend([ball((0, 0, .3), (.27, .17, .19), None, e, (0, 28, 0)), ball((.2, 0, .5), (.135, .125, .125), None, e), tube([(-.15, 0, .22), (-.36, 0, .1), (-.56, 0, .02)], [.12, .09, .05], None, e, flat=.6)], .016, f, 5)
    for y in (-1, 1):
        ball((-.06, y * .15, .29), (.27, .04, .13), f, e, (0, 32, 0))
        ball((.27, y * .085, .54), .03, mat('#ffcf3a', .1, coat=1, emit=.8), e, seg=16)
        ball((.288, y * .1, .54), .014, mat('#0a0612', .1, coat=1), e, seg=10)
        tube([(.02, y * .06, .14), (.04, y * .06, -.02)], .016, mat('#4a3a55', .6), e, n=6)
    lathe(curve_profile([(.055, 0), (.045, .09), (.02, .18), (0, .22)], 5), mat('#4d4160', .3, coat=.6), (.3, 0, .5), e, 16, rot=(0, 98, 0))


def fence(x0, x1, y, night, H, seed=0, h=.85, gap=.23):
    r = random.Random(seed)
    m = mat(mistcol('#4a3a5e' if not night else '#5b3f68', y, night, 0, 9, .7), .5, metal=.2, bump=.4, scale=20)
    n = round((x1 - x0) / gap)
    top = []
    for i in range(n + 1):
        x = x0 + i * gap
        z, k = H(x, y) - .05, r.uniform(-.06, .06)
        if r.random() < .06:
            continue
        hh = h * r.uniform(.95, 1.05) * (1.12 if i % 7 == 0 else 1)
        tube([(x, y, z), (x + k, y, z + hh)], .024 if i % 7 else .045, m, n=7)
        lathe([(0, .15), (.045, .05), (.02, .0), (.035, -.02), (0, -.03)], m, (x + k, y, z + hh), None, 8, rot=(0, math.degrees(k), 0))
        top.append((x + k * .8, y - .01, z + hh * .8))
    tube(top, .02, m, n=6, sub=1)
    tube([(x, yy, z - h * .52) for x, yy, z in top], .02, m, n=6, sub=1)


def yard_back(night):
    """The wood in the fog and an old iron fence; used behind every scene."""
    reset()
    ground(46, 24, fade_y(mat(mistcol('#a79bb4' if not night else '#402748', 1.5, night), .95, bump=.5, scale=3, mix=mistcol('#98a274' if not night else '#33432f', 1.5, night), mixscale=.9), (5, 11.5), (-2.6, -.2)), lambda x, y: H1(x, y) + max(0, y) * .1, (0, 0, 0), .25)
    r = random.Random(21)
    order = list(range(36))
    r.shuffle(order)
    for i, k in enumerate(order):                   # far to near, never two trunks in one spot
        y = 7.4 - i * .165
        x = -14.4 + k * .82 + r.uniform(-.25, .25)
        c = mistcol('#6a587c' if not night else '#452a54', y, night, -1.5, 9)
        deadtree((x, y, H1(x, y) + y * .1 - .1), r.uniform(2.9, 4.6), mat(c, .9, bump=.7, scale=9), seed=100 + i, lean=r.uniform(-.25, .25), depth=5 if y < 5 else 4, spread=r.uniform(.8, 1.2), n=8, gnarl=1.35, fat=.85)
    for x0, x1, sd in ((-13, -7.2, 1), (-6.6, -.6, 2), (.8, 6.4, 3), (7.3, 13, 4)):
        fence(x0, x1, .35, night, lambda x, y: H1(x, y) + .02, sd)
    for x in (-6.9, -.3, .5, 6.85):                 # gate posts
        m = stonemat(night, .3)
        z = H1(x, .3)
        rough_up(box((.36, .36, 1.25), m, (x, .3, z + .55), .04), .03, .2, sub=2)
        box((.46, .46, .1), m, (x, .3, z + 1.2), .03)
        ball((x, .3, z + 1.38), .16, m)
    for i in range(70):
        x, y = r.uniform(-13, 13), r.uniform(-.6, 2.5)
        tuft(x, y, H1(x, y) + max(0, y) * .1 - .03, r.uniform(.18, .34), r, mistcol(r.choice(('#8d9a6a', '#a59a7a', '#7f7092')) if not night else r.choice(('#3a4a34', '#3a2d55', '#44543a')), y, night, -1, 7))
    tufts()
    gloom(night, (0, 0, 1))
    camera((0, 0, 1.95), 22, el=6, dist=60)
    render('halloween/wood-' + ('night' if night else 'day'), 2600, 560)


def yard_front(night):
    """The stones. The middle eight units are what a phone sees."""
    reset()
    r = random.Random(5)
    G = lambda x, y: H1(x * 1.1 + 2, y) * .8
    earth = fade_y(mat('#8b7f97' if not night else '#402b4c', .95, bump=.8, scale=4, mix='#7f8f55' if not night else '#46603a', mixscale=1.1), (.9, 2.6), (-3.1, -1.75))
    ground(34, 7, earth, G, (0, 0, 0), .1)
    greens = ('#8c9a50', '#75894a', '#a39a6a', '#7c6d90') if not night else ('#4f6f38', '#648a44', '#4a3058', '#5a7a3e')
    def S(x, y, w, *a, **k):
        y += .25
        for i in range(12):                         # grass grown up against it
            q = x + r.uniform(-.68, .68) * w
            tuft(q, y - .3 - r.random() * .12, G(q, y - .3) - .04, r.uniform(.16, .3), r, r.choice(greens))
        return stone((x, y, G(x, y) - .06), w, *a, night=night, **k)
    S(-2.35, .1, 1.72, 2.2, 'round', [('RIP', .62, 1.5), ('slow', .4, 1.03), ('intros', .4, .66)], (-4, -6, 5), seed=1, crack=(.84, 1.5))
    S(1.95, -.05, 1.66, 2.05, 'shoulder', [('RIP', .5, 1.25), ('weak', .39, .87), ('hooks', .39, .53)], (-3, 5, -6), seed=2, tint='#a9a49a')
    S(6.35, .15, 1.7, 2.15, 'gothic', [('RIP', .5, 1.36), ('boring', .38, .95), ('CTAs', .38, .58)], (-4, -4, -5), seed=3, tint='#a49bb0')
    S(-6.4, .3, 1.2, 1.9, 'cross', (), (-2, -9, 8), seed=4)
    S(-8.6, .1, 1.1, 1.35, 'round', (), (-9, 8, 10), seed=5, crack=(.5, 1.1), tint='#a9a49a')
    S(-.2, 1.3, 1.0, 1.35, 'gothic', (), (0, 8, 6), seed=6)
    S(4.3, 1.2, 1.0, 1.5, 'cross', (), (0, 7, -4), seed=7)
    S(-4.5, 1.3, 1.1, 1.2, 'shoulder', (), (-3, 6, 3), seed=8)
    S(8.8, .7, 1.1, 1.5, 'round', (), (-2, 9, -8), seed=9)
    S(10.6, .1, 1.3, 1.25, 'shoulder', (), (-4, -7, -10), seed=10, tint='#a9a49a')
    S(-10.7, .7, 1.2, 1.7, 'gothic', (), (-2, 5, 6), seed=11)
    raven((-2.62, .35, G(-2.35, .35) + 2.1), (0, 0, -25), .62, night)
    lit = 1.0
    for x, y, s, f, a, sd in ((-3.75, -.55, .82, 'grin', 22, 2), (-1.05, -.35, .55, 'oh', 8, 7), (3.4, -.55, .9, 'spook', -14, 5), (4.15, -.75, .5, None, 0, 9), (-7.3, -.4, .75, 'grin', 14, 4), (7.75, -.45, .72, 'oh', -20, 6), (-9.8, -.6, .5, None, 0, 3), (9.7, -.7, .6, 'grin', -18, 8), (-4.45, -.8, .42, None, 0, 1)):
        pumpkin((x, y, G(x, y) + s * .34), s, lit, f, rot=(r.uniform(-4, 4), r.uniform(-7, 7), a), seed=sd)
        if f and night:
            point((x + .1, y - s * .95, G(x, y) + s * .3), 5 * s, '#ff9a2a', .15)
    for x, y, h in ((.62, -.5, .34), (.8, -.62, .22), (.48, -.7, .16), (-3.05, -.75, .2), (5.35, -.5, .3), (5.2, -.66, .18), (-5.6, -.3, .28), (-5.75, -.45, .17), (8.55, -.3, .25)):
        candle((x, y, G(x, y) - .02), h, night)
    skull((2.95, -.95, G(2.95, -.95) + .12), .3, rot=(0, 14, -62), jaw=0)
    m = ivory(1)
    bone((-1.9, -1.0, G(-1.9, -1) + .03), (-1.35, -.9, G(-1.35, -.9) + .05), .032, m)
    bone((6.0, -1.0, G(6, -1) + .03), (6.4, -1.12, G(6.4, -1.1) + .04), .028, m)
    deadtree((-5.25, .8, G(-5.25, .8) - .1), 3.55, mat('#5d4a68' if not night else '#4a2e58', .85, bump=.9, scale=8), 41, .16, 5, 1.0)
    deadtree((9.3, 1.3, G(9.3, 1.3) - .1), 3.6, mat('#5d4a68' if not night else '#4a2e58', .85, bump=.9, scale=8), 44, -.2, 5, 1.0)
    deadtree((-12.2, .5, G(-12.2, .5) - .1), 3.5, mat('#5d4a68' if not night else '#4a2e58', .85, bump=.9, scale=8), 47, .1, 5, 1.0)
    for i in range(240):
        x, y = r.uniform(-13, 13), r.uniform(-1.5, 1.4)
        tuft(x, y, G(x, y) - .03, r.uniform(.12, .27), r, r.choice(greens))
    tufts()
    for i in range(46):                             # leaves on the ground
        x, y = r.uniform(-12, 12), r.uniform(-1.5, .3)
        ball((x, y, G(x, y) + .015), (.07, .045, .008), mat(r.choice(('#d96a1a', '#b8491a', '#e0962a')), .7), None, (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), seg=10)
    gloom(night, (0, 0, 1))
    camera((0, 0, 1.28), 21, el=8, dist=60)
    render('halloween/yard-' + ('night' if night else 'day'), 3000, 640)


for n in (0, 1):
    if wanted('wood-' + ('night' if n else 'day')):
        yard_back(n)
    if wanted('yard-' + ('night' if n else 'day')):
        yard_front(n)


def earth(night):
    """A bare strip of the same ground, for whoever needs something to stand on."""
    reset()
    r = random.Random(15)
    G = lambda x, y: H1(x * 1.1 + 5, y) * .8 - max(0, y - .5) * .1
    ground(34, 7, fade_y(mat('#8b7f97' if not night else '#402b4c', .95, bump=.8, scale=4, mix='#7f8f55' if not night else '#46603a', mixscale=1.1), (2.4, 3.3), (-3.1, -1.75)), G, (0, 0, 0), .1)
    for i in range(330):
        x, y = r.uniform(-13, 13), r.uniform(-1.7, 2.6)
        tuft(x, y, G(x, y) - .03, r.uniform(.12, .28), r, r.choice(('#8c9a50', '#75894a', '#a39a6a', '#7c6d90') if not night else ('#4f6f38', '#648a44', '#4a3058', '#5a7a3e')))
    tufts()
    for i in range(90):
        x, y = r.uniform(-13, 13), r.uniform(-1.6, 1.8)
        ball((x, y, G(x, y) + .015), (.075, .05, .008), mat(r.choice(('#d96a1a', '#b8491a', '#e0962a')), .7), None, (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), seg=10)
    for i in range(26):
        x, y, k = r.uniform(-13, 13), r.uniform(-1.5, 2.2), r.uniform(.05, .16)
        rough_up(ball((x, y, G(x, y)), (k * 1.3, k, k * .7), stonemat(night), seg=20), .04, .1)
    gloom(night, (0, 0, 1))
    camera((0, 0, .02), 21, el=11, dist=60)
    render('halloween/earth-' + ('night' if night else 'day'), 2600, 224)


for n in (0, 1):
    if wanted('earth-' + ('night' if n else 'day')):
        earth(n)


# ---------- small things for the page: slime that hangs, a stem, a whole pumpkin ----------
if wanted('slime'):
    reset()
    r = random.Random(12)
    L = 6.0
    g = mat('#86d81a', .1, sss=.35, coat=1, emit=.22, bump=.05, scale=5)
    B, x = [], .15
    for i in range(40):
        for q in (-L, 0, L):
            B.append(ball((i / 40 * L + q, 0, .12), (.16, .14, .13 + .03 * sin(TAU * i / 40 * 5)), seg=16))
    while x < L - .1:
        d, w = r.choice((.22, .34, .5, .72, .9)) * r.uniform(.85, 1.1), r.uniform(.065, .1)
        for q in (-L, 0, L):
            if -.6 < x + q < L + .6:
                B.append(tube([(x + q, -.03, .1), (x + q, -.05, -d * .3), (x + q, -.05, -d * .72), (x + q, -.05, -d)], [w * 1.8, w * .85, w * .72, w * 1.15], n=16))
        x += r.uniform(.26, .56)
    blend(B, .016, g, 6)
    spooky((L / 2, 0, -.3), 3, 1.0)
    camera((L / 2, 0, -.4), L, el=0)
    render('halloween/slime', 1200, 260)
if wanted('gourd'):
    reset()
    pumpkin((0, 0, 0), 1.0, 0, None, seed=2, rot=(0, 0, 6))
    spooky((0, 0, 0), .8)
    camera((.0, 0, .06), 1.22, el=4)
    render('halloween/gourd', 160, 160)
if wanted('stem'):
    reset()
    st = mat('#6f8a2a', .6, bump=.6, scale=26, mix='#8a7a3a')
    tube([(0, 0, -.1), (.0, 0, .2), (.08, 0, .5), (.28, 0, .66)], [.26, .15, .12, .15], st, n=8, sub=6)
    tube([(.05 + .16 * (i / 40) * 5 + .0 + .1 * cos(i * .55), -.1 + .1 * sin(i * .55), .12 + .05 * sin(i * .3) - .004 * i) for i in range(48)], [.03] * 24 + [.022] * 24, mat('#7fa52a', .5), n=8, sub=2)
    lf = mat('#5f8a26', .55, bump=.3, scale=14, sss=.2)
    def leaf(u, v):
        a, b = 1 - v, 2 * u - 1
        k = sin(pi * min(1, v * 1.02)) ** .7 * (.34 + .1 * abs(sin(v * 9)))
        return Vector((-.12 - .85 * v, -.05 - .05 * abs(b), .06 + .2 * sin(v * 2.6) + b * k * .8 - .1 * v))
    sheet(leaf, 16, 24, lf, None, .02)
    spooky((-.1, 0, .2), .8)
    camera((-.02, 0, .24), 2.0, el=8)
    render('halloween/stem', 200, 110)


if wanted('mound'):                                 # the earth the hand comes out of
    for n in (0, 1):
        reset()
        r = random.Random(3)
        hump = lambda x, y: .3 * math.exp(-(abs(x) / .5) ** 2.6) * math.exp(-((y + .1) / .3) ** 2) + .018 * sin(9 * x + 2) * cos(11 * y) - .05
        m = fade_y(mat('#7d6d80' if not n else '#402b4c', .95, bump=1, scale=9, mix='#6d5c58' if not n else '#2d1d38', mixscale=3), (.0, .3), (-.62, -.38))
        ground(1.6, 1.3, m, hump, (0, 0, 0), .025)
        cl = mat('#7a6872' if not n else '#4a3354', .95, bump=1, scale=11, mix='#5f4e4c' if not n else '#2d1d38', mixscale=4)
        for i in range(54):                         # clods pushed up from below
            x, y = r.gauss(0, .3), r.uniform(-.36, .02)
            if abs(x) > .72:
                continue
            k = r.uniform(.025, .075)
            rough_up(ball((x, y, hump(x, y) + k * .25), (k * 1.25, k, k * .85), cl, None, (r.uniform(-30, 30), 0, r.uniform(0, 180)), seg=16), .02, .06)
        for i in range(20):
            x = r.choice((-1, 1)) * r.uniform(.42, .74)
            y = r.uniform(-.3, 0)
            tuft(x, y, hump(x, y) - .02, r.uniform(.09, .17), r, r.choice(('#8c9a50', '#75894a', '#a39a6a') if not n else ('#4f6f38', '#648a44', '#5a7a3e')))
        tufts()
        gloom(n, (0, 0, 0))
        spooky((0, 0, 0), .9, .35 if n else .7, .3)
        camera((0, 0, .1), 1.7, el=6)
        render('halloween/mound-' + ('night' if n else 'day'), 300, 110)


for n, sd, ln in (('tree-a', 61, .26), ('tree-b', 64, -.22)):   # the ones that lean in beside the headline
    if wanted(n):
        reset()
        deadtree((0, 0, 0), 6.2, mat('#7a6a8c', .85, bump=1, scale=7, mix='#66567c', mixscale=2), sd, ln, 6, 1.15, n=12, gnarl=1.6, fat=1.05)
        area((4, 6, 7), (0, 0, 3), 5, 1500, '#c9a8ff')
        area((-6, -7, 7), (0, 0, 3), 5, 1100, '#fff0dc')
        world(strength=.5, top='#d9c8f0', low='#8a7a9c')
        camera((ln * 3, 0, 3.4), 7.6, el=2, dist=40)
        render('halloween/' + n, 900, 900)


# ---------- the haunted house ----------
def tiles(f, rows, cols, colors, seed=0, lift=.035, gap=.12, night=False):
    """Crooked shingles over a surface f(u, v): u along the row, v down the slope."""
    r = random.Random(seed)
    packs = {c: ([], []) for c in colors}
    for j in range(rows - 1, -1, -1):
        for i in range(-1, cols):
            u0, u1 = (i + (j % 2) * .5 + gap * .5) / cols, (i + 1 + (j % 2) * .5 - gap * .5) / cols
            u0, u1 = max(0, u0), min(1, u1)
            if u1 - u0 < .2 / cols or r.random() < .025:
                continue
            v0, v1 = max(0, (j - .35) / rows), min(1.02, (j + 1 + r.uniform(-.08, .16)) / rows)
            V, F = packs[r.choice(colors)]
            P = [Vector(f(u, v)) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
            nn = (P[1] - P[0]).cross(P[3] - P[0])
            nn = nn.normalized() if nn.length > 1e-9 else Vector((0, -1, 0))
            if nn.z < 0 or (abs(nn.z) < .02 and nn.y > 0):
                nn = -nn
            k = lift * r.uniform(.8, 1.35)
            q = [P[0] + nn * .004, P[1] + nn * .004, P[2] + nn * k, P[3] + nn * k * r.uniform(.8, 1.2)]
            n = len(V)
            V += q + [x - nn * .028 for x in q]
            F += [(n, n + 1, n + 2, n + 3), (n + 7, n + 6, n + 5, n + 4), (n, n + 4, n + 5, n + 1), (n + 1, n + 5, n + 6, n + 2), (n + 2, n + 6, n + 7, n + 3), (n + 3, n + 7, n + 4, n)]
    return [mesh(V, F, mat(c, .75, bump=.5, scale=12, sheen=.2), smooth=False) for c, (V, F) in packs.items() if F]


def bend(p):
    """What makes the house crooked: every point of it is pushed by this."""
    x, y, z = p
    k = .87 + .085 * z - .006 * z * z
    x = x * k + .21 * sin(z * .95 + .3) - .06
    x += .055 * max(0, z - 2.6) ** 1.6 * (1 if p[0] > .7 else -.45 if p[0] < -.2 else .2)
    return Vector((x, y * (.95 + .03 * z), z + .035 * p[0] * sin(z * .8)))


def crooked(objs, at):
    for o in objs:
        if o.type not in ('MESH', 'CURVE', 'FONT'):
            continue
        o = bake(o)
        b = bmesh.new()
        b.from_mesh(o.data)
        zs = [v.co.z for v in b.verts]
        z = math.ceil(min(zs) / .22) * .22
        while z < max(zs):
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1))
            z += .22
        for v in b.verts:
            v.co = bend(v.co) + Vector(at)
        b.to_mesh(o.data)
        b.free()


WINDOWS = []


def manor(night, lit):
    reset()
    WINDOWS.clear()
    r = random.Random(4)
    wall, wall2, trim = ('#93809c', '#877394', '#eadfe6') if not night else ('#7a5788', '#6b4a7a', '#b898c0')
    roofs = ('#4d3a63', '#584470', '#453259') if not night else ('#4c3056', '#583862', '#41284a')
    tm, dk = mat(trim, .7, bump=.25, scale=20), mat('#3a2850' if not night else '#321c3c', .7, bump=.3, scale=16)
    def boards(x0, x1, y, z0, z1, top=None):        # a wall of planks; top(z) narrows it under a gable
        z = z0
        box((x1 - x0, .06, z1 - z0) if not top else (.1, .02, .1), dk, ((x0 + x1) / 2, y + .05, (z0 + z1) / 2), 0)
        while z < z1 - .02:
            h = .135
            a, b = (x0, x1) if not top else top(z + h / 2)
            if b - a > .12:
                n = max(1, round((b - a) / 1.0))
                for i in range(n):
                    xa, xb = a + (b - a) * i / n + .006, a + (b - a) * (i + 1) / n - .006
                    box((xb - xa, .05, h * .93), mat(r.choice((wall, wall2)), .85, bump=.45, scale=14), ((xa + xb) / 2, y + r.uniform(-.012, .012), z + h / 2), .008, rot=(-5, r.uniform(-.9, .9), 0), seg=1)
            z += h
    def win(x, y, z, w, h, arch=True, col=('#ffe27a', '#ff8a1c'), shut=True, broken=0):
        i = len(WINDOWS)
        WINDOWS.append(((x, y, z), w, h))
        g = glow(col[0], col[1], 1.15 if night else .95, (z + 1 - h * .5, z + 1 + h * .55)) if lit else mat('#2a2140' if not night else '#171028', .12, coat=1)
        P = [(-w / 2, -h / 2), (w / 2, -h / 2)] + ([(w / 2 * cos(a), h / 2 - w / 2 + w / 2 * sin(a)) for a in [pi * k / 10 for k in range(11)]] if arch else [(w / 2, h / 2), (-w / 2, h / 2)])
        slab(P, .03, g, (x, y, z), 0, smooth=False)
        tube([(x + a, y - .02, z + b) for a, b in P + P[:1]], .03, tm, n=8, sub=1, caps=False)
        for a, b in (((x, z - h / 2), (x, z + h / 2)), ((x - w / 2, z - .02), (x + w / 2, z - .02))):
            tube([(a[0], y - .02, a[1]), (b[0], y - .02, b[1])], .015, tm, n=6)
        box((w + .16, .12, .05), tm, (x, y - .05, z - h / 2 - .03), .012)
        if shut:
            for k in (-1, 1):
                e = empty((x + k * (w / 2 + .1), y - .03, z), (0, k * r.uniform(1, 13), k * 12))
                box((w * .44, .035, h * .9), dk, (0, 0, 0), .01, e)
                for q in range(5):
                    box((w * .34, .02, .035), mat(wall2, .8), (0, -.024, -h * .34 + q * h * .17), .004, e)
        if lit and night:
            point((x, y - .3, z), 2.6, '#ffa23a', .12)
    before = set(bpy.data.objects)
    # the middle: two floors under a steep bent gable
    boards(-1.15, 1.15, -.8, 0, 2.15)
    G = lambda z: ((-1.3 * (1 - max(0, (z - 2.1) / 1.95)) ** 1.35), (1.3 * (1 - max(0, (z - 2.1) / 1.95)) ** 1.35))
    boards(0, 0, -.8, 2.15, 4.0, G)
    slab([(-1.24, 2.1)] + [(G(z)[0] + .06, z) for z in [2.12 + .12 * i for i in range(16)]] + [(G(z)[1] - .06, z) for z in [3.92 - .12 * i for i in range(16)]] + [(1.24, 2.1)], .06, dk, (0, -.72, 0), 0)
    slab([(-1.15, 0), (1.15, 0), (1.15, 2.15), (-1.15, 2.15)], 1.55, dk, (0, .02, 0), 0)
    prof = [(1.52 * (1 - t) ** 1.35 + .02, 2.0 + 2.25 * t) for t in [i / 14 for i in range(15)]]
    for k in (-1, 1):
        edge = [(k * x, z) for x, z in prof] + [(k * max(0, x - .1), z - .1) for x, z in prof[::-1]]
        slab(edge, 1.9, mat(roofs[0], .8, bump=.4, scale=10), (0, 0, 0), 0)
        tube([(k * x, -.97, z - .05) for x, z in prof], .055, tm, n=8, sub=2)
        tiles(lambda u, v, k=k: (k * (prof[0][0] * v ** 1.35 + .02), -.99 + 1.98 * u, 4.25 - 2.25 * v), 15, 10, roofs, 5 + k)
    lathe([(0, .42), (.03, .3), (.02, .24), (.07, .19), (.07, .13), (.02, .08), (.05, 0)], dk, (0, -.93, 4.22), n=12)
    win(-.58, -.85, 1.62, .36, .56)
    win(.5, -.85, 1.62, .36, .56)
    win(0, -.85, 2.72, .4, .62, shut=False, col=('#d4ff6a', '#6fd01a'))
    tube([(-1.18, -.83, 2.12), (1.18, -.83, 2.12)], .05, tm, n=8)
    # a low wing on the left, its roof facing us
    boards(-2.5, -1.15, -.62, 0, 1.18)
    slab([(-2.5, 0), (-1.15, 0), (-1.15, 1.2), (-2.5, 1.2)], 1.2, dk, (0, .04, 0), 0)
    tiles(lambda u, v: (-2.68 + 1.62 * u, -.02 - .82 * v ** 1.2, 2.2 - 1.12 * v ** .8), 8, 9, roofs, 9)
    slab([(-2.62, 1.12), (-1.1, 1.12), (-1.1, 2.12), (-2.45, 2.12)], .1, dk, (0, .0, 0), .02, rot=(0, 0, 0))
    win(-1.86, -.67, .62, .4, .5)
    box((.28, .28, 1.0), mossy('#8f7f94' if not night else '#6b5a8a', '#6d5d75', '#7f9a3e', .2, 1.6), (-2.1, .1, 2.35), .02)
    box((.38, .38, .1), tm, (-2.1, .1, 2.88), .02)
    # the round tower on the right with its witch's hat of a roof
    tw = mat(wall, .85, bump=.5, scale=10)
    lathe([(.0, 0), (.6, 0), (.58, 1.6), (.6, 3.0), (.74, 3.12), (.74, 3.2), (.0, 3.2)], tw, (1.6, -.35, 0), n=40)
    for z in (.72, 1.62, 2.5):
        lathe([(.6, -.03), (.64, -.02), (.64, .03), (.6, .04)], tm, (1.6, -.35, z), n=40)
    for i in range(16):                             # planks round it
        a = -pi + pi * i / 15
        tube([(1.6 + cos(a) * .6, -.35 + sin(a) * .6, .02), (1.6 + cos(a) * .59, -.35 + sin(a) * .59, 3.02)], .012, dk, n=5)
    cone = lambda v: .92 * v ** 1.28 + .015
    tiles(lambda u, v: (1.6 + cos(TAU * u) * cone(v), -.35 + sin(TAU * u) * cone(v), 5.15 - 2.05 * v), 16, 30, roofs, 13, .03)
    lathe([(.0, 5.12), (.02, 5.1)] + [(cone(v) - .03, 5.13 - 2.05 * v) for v in [i / 12 for i in range(1, 13)]] + [(0, 3.1)], dk, (1.6, -.35, 0), n=30)
    lathe([(0, .5), (.02, .36), (.02, .2), (.07, .14), (.05, .06), (.03, 0)], mat('#c9a23a', .3, metal=1), (1.6, -.35, 5.12), n=14)
    for z, c in ((1.15, ('#ffe27a', '#ff8a1c')), (2.62, ('#ffe27a', '#ff8a1c'))):
        win(1.55, -.985, z, .32, .56, shut=False, col=c)
    # the door, its steps and a sagging porch
    boards(-.34, .34, -.86, 0, .1)
    D = [(-.27, 0), (.27, 0)] + [(.27 * cos(a), .62 + .27 * sin(a)) for a in [pi * k / 12 for k in range(13)]]
    slab(D, .06, mat('#c4501a', .5, coat=.3, bump=.4, scale=12, mix='#a53f14', mixscale=3), (0, -.88, .1), .01)
    tube([(x, -.9, z + .1) for x, z in D[1:] + D[:1]], .045, tm, n=8, sub=1)
    ball((.17, -.93, .5), .032, mat('#ffcf4a', .2, metal=1))
    tube([(cos(a) * .06, -.945, .72 + sin(a) * .06) for a in [TAU * i / 16 for i in range(17)]], .014, mat('#ffcf4a', .2, metal=1), n=8, sub=2, caps=False)
    for i in range(3):
        box((1.0 + i * .22, .24, .09), mat('#a392ac' if not night else '#7a68a0', .85, bump=.4, scale=12), (0, -1.0 - i * .2, .1 - i * .085), .015, rot=(0, (-1) ** i * 1.2, 0))
    for k in (-1, 1):
        tube([(k * .62, -1.32, -.05), (k * .6, -1.32, .5), (k * .62, -1.32, 1.12)], [.055, .035, .05], tm, n=10)
    tiles(lambda u, v: (-.82 + 1.64 * u, -.86 - .6 * v, 1.36 - .24 * v - .07 * sin(pi * u)), 4, 11, roofs, 17)
    slab([(-.8, 1.05), (.8, 1.05), (.82, 1.13), (0, 1.09), (-.82, 1.13)], .5, dk, (0, -1.14, 0), .01)
    house = [o for o in bpy.data.objects if o not in before]
    lamps = [o for o in house if o.type == 'LIGHT']
    top = 1.0
    crooked(house, (.1, 0, top))
    for o in lamps:
        o.location = bend(o.location) + Vector((.1, 0, top))
    # the hill
    hh = lambda x, y: top * math.exp(-((abs(x) / 3.9) ** 3.2)) * math.exp(-((max(0, -y - .9) / 1.55) ** 2)) + .06 * sin(1.9 * x + 1) * cos(1.3 * y) - .02
    earth = fade_y(mat('#8b8096' if not night else '#442d50', .95, bump=.8, scale=4, mix='#7f8f55' if not night else '#4b663c', mixscale=1.0), (1.5, 3.5), (-3.6, -2.3))
    ground(13, 8, earth, hh, (0, 0, 0), .1)
    for i in range(9):                              # stepping stones, winding down
        t = i / 8
        x, y = .1 + .75 * sin(t * 4.2) * t, -1.55 - 1.5 * t
        rough_up(ball((x, y, hh(x, y) + .0), (.2 + .05 * t, .1 + .02 * t, .05), mat('#b3a7b8' if not night else '#7f6fa6', .9, bump=.5, scale=9), seg=20), .02, .1)
    for x, y, s, f, a, sd in ((-.78, -1.45, .46, 'grin', 12, 2), (.84, -1.5, .4, 'oh', -14, 7), (-2.6, -1.35, .55, 'spook', 16, 5), (2.9, -1.3, .42, None, 0, 1), (3.25, -1.45, .55, 'grin', -20, 4)):
        pumpkin((x, y, hh(x, y) + s * .33), s, 1.0, f, rot=(0, r.uniform(-6, 6), a), seed=sd)
        if f and night:
            point((x, y - s * .9, hh(x, y) + s * .3), 3 * s, '#ff9a2a', .12)
    stone((-3.3, -.9, hh(-3.3, -.9) - .05), .62, .85, 'round', (), (0, -9, 8), night, 3)
    stone((-3.95, -.5, hh(-3.95, -.5) - .05), .5, .8, 'cross', (), (0, 8, 4), night, 4)
    tr = mat('#6a5878' if not night else '#57365f', .85, bump=.9, scale=8)
    deadtree((-3.45, .5, hh(-3.45, .5) - .1), 4.3, tr, 72, .2, 5, 1.1, gnarl=1.5)
    deadtree((3.75, .3, hh(3.75, .3) - .1), 3.9, tr, 78, -.16, 5, 1.1, gnarl=1.5)
    fence(-5.2, -2.9, -1.55, night, hh, 5, .62, .2)
    fence(2.0, 5.2, -1.65, night, hh, 6, .62, .2)
    # a post with the only sign that is needed here
    px, py = 1.72, -2.05
    z = hh(px, py)
    wd = mat('#c9a47e' if not night else '#c39a86', .85, bump=.5, scale=14, mix='#a88260', mixscale=3)
    tube([(px, py, z - .1), (px + .03, py, z + .5), (px, py, z + 1.02)], .045, wd, n=10)
    sg = empty((px + .02, py - .07, z + .78), (0, -7, 4))
    board = slab([(-.62, -.16), (.5, -.17), (.72, .0), (.5, .17), (-.62, .16), (-.57, .02)], .07, wd, (0, 0, 0), .015, sg)
    text('BRIEFS', SERIF, .27, .02, mat('#1c0a24', .7), (-.05, -.045, 0), .003, sg)
    for i in range(170):
        x, y = r.uniform(-5.6, 5.6), r.uniform(-2.9, .6)
        if abs(x) < 2.6 and y > -1.3 or abs(x - .1) < .9 and y > -3:
            continue
        tuft(x, y, hh(x, y) - .03, r.uniform(.1, .22), r, r.choice(('#8c9a50', '#75894a', '#a39a6a') if not night else ('#4b6a38', '#5a7f3e', '#4a3a6c')))
    tufts()
    gloom(night, (0, 0, 2))
    if lit and night:
        point(bend((0, -1.25, 1.0)) + Vector((.1, 0, top)), 2.5, '#ffa23a', .1)
    cam = camera((0, 0, 3.2), 10.4, el=6, dist=50)
    from bpy_extras.object_utils import world_to_camera_view as wv
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1040, 740
    bpy.context.view_layer.update()
    out = []
    for (x, y, zz), w, h in WINDOWS:
        c = wv(sc, cam, bend((x, y, zz)) + Vector((.1, 0, top)))
        out.append([round(c.x * 100, 1), round(100 - c.y * 100, 1)])
    print('WINDOWS', out, flush=True)
    render('halloween/manor-' + ('night' if night else 'day') + ('-lit' if lit else ''), 1040, 740)


for a, b, n in ((0, 0, 'manor-day'), (0, 1, 'manor-day-lit'), (1, 0, 'manor-night'), (1, 1, 'manor-night-lit')):
    if wanted(n):
        manor(a, b)
