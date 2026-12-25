"""New Year: foil balloon numbers, champagne, penguins in party hats, a mirror ball, a toy city at midnight."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from christmas import *

GOLD = '#f2b84a'
gold = lambda r=.2: mat(GOLD, r, metal=1)

# ---------- the balloons: every digit is a sausage of foil, flattened and creased ----------
arc = lambda cx, cz, rx, rz, a, b, n=12: [(cx + rx * math.cos(math.radians(a + (b - a) * i / n / 4)), cz + rz * math.sin(math.radians(a + (b - a) * i / n / 4))) for i in range(n * 4 + 1)]
DIGITS = {
    0: [arc(0, .5, .27, .42, 0, 360, 24)],
    1: [[(-.2, .72), (-.04, .84), (.06, .92), (.06, .5), (.06, .06)]],
    2: [arc(0, .66, .25, .26, 165, -20, 12) + [(.12, .4), (-.1, .2), (-.24, .07), (0, .06), (.27, .06)]],
    3: [arc(-.02, .71, .23, .21, 150, -80, 10), arc(-.02, .29, .27, .24, 85, -150, 12)],
    4: [[(.06, .92), (-.1, .66), (-.3, .32), (0, .32), (.32, .32)], [(.16, .62), (.16, .3), (.16, .06)]],
    5: [[(.24, .92), (0, .92), (-.17, .92), (-.2, .74), (-.22, .54)] + arc(-.0, .33, .26, .27, 125, -145, 14)],
    6: [[(.17, .93), (-.04, .8), (-.2, .56), (-.255, .34)] + arc(0, .31, .255, .255, 180, 540, 22)],
    7: [[(-.25, .92), (0, .92), (.25, .92), (.13, .62), (.01, .34), (-.07, .05)]],
    8: [arc(0, .72, .21, .2, -90, 270, 20), arc(0, .28, .255, .235, 90, 450, 22)],
    9: [[(-.17, .07), (.04, .2), (.2, .44), (.255, .66)] + arc(0, .69, .255, .255, 0, 360, 22)],
}


def swept(strokes, r):
    """Round beads close together along every stroke: once melted, all the ends and corners are round."""
    P = []
    for q in strokes:
        for (x0, z0), (x1, z1) in zip(q, q[1:]):
            n = max(1, round(math.hypot(x1 - x0, z1 - z0) / .022))
            P += [ball((x0 + (x1 - x0) * i / n, 0, z0 + (z1 - z0) * i / n), r, None, seg=28) for i in range(n + 1)]
    return P


def balloon(d):
    reset()
    P = swept(DIGITS[d], .118)
    foil = mat('#f7d58d', .1, metal=1, bump=.05, scale=5, detail=2)
    o = blend(P, .012, foil, 14)
    o.scale = (1, .82, 1)
    # the seam that runs round every foil balloon
    seam = blend(swept(DIGITS[d], .125), .012, mat('#e8bd6c', .2, metal=1), 10)
    seam.scale = (1, .1, 1)
    # a few soft creases across the bends
    t = bpy.data.textures.new('w', 'CLOUDS')
    t.noise_scale, t.noise_depth = .16, 1
    m = o.modifiers.new('d', 'DISPLACE')
    m.texture, m.texture_coords, m.strength, m.mid_level = t, 'GLOBAL', .012, .5
    studio((0, 0, .5), .8, key=(1, .95, .85), rim=(1, .82, .62))
    area((-1.2, -2.2, .2), (0, 0, .5), .5, 40, '#fff8ea')
    area((1.5, -1.6, 1.6), (0, 0, .5), .35, 45, '#fff2d6')
    world(strength=1.1, top='#fffaf0', low='#b98a4e')
    camera((0, 0, .49), 1.24, az=-12, el=4)
    render(f'newyear/b{d}', 330, 420)


for d in range(10):
    if wanted(f'b{d}'):
        balloon(d)


# ---------- champagne ----------
def bottle(corked=False):
    e = empty()
    glass = mat('#0f3d24', .08, coat=1, sss=.05)
    prof = curve_profile([(0, .0), (.27, .0), (.3, .03), (.3, .2), (.3, .8), (.285, .98), (.2, 1.17), (.125, 1.32), (.108, 1.5), (.108, 1.62), (.118, 1.64), (.118, 1.68), (.1, 1.69), (.085, 1.66), (0, 1.6)], 6)
    lathe(prof, glass, (0, 0, 0), e, 96)
    foil = mat('#f0b440', .24, metal=1, bump=.5, scale=22)
    rough_up(lathe(curve_profile([(.215, 1.14), (.168, 1.235), (.13, 1.325), (.114, 1.5), (.114, 1.6), (.106, 1.6)], 6), foil, (0, 0, 0), e, 96), .008, .05)
    # the label: a cream band with gold rules and a star
    lab = mat('#fbf3df', .55, bump=.08, scale=90)
    lathe([(.3025, .3), (.305, .3), (.305, .74), (.3025, .74)], lab, (0, 0, 0), e, 96)
    for z in (.325, .345, .695, .715):
        lathe([(.3055, z - .004), (.308, z), (.3055, z + .004)], gold(), (0, 0, 0), e, 96)
    star = [(math.cos(math.pi / 2 + i * math.pi / 5) * (.1 if i % 2 == 0 else .043), math.sin(math.pi / 2 + i * math.pi / 5) * (.1 if i % 2 == 0 else .043)) for i in range(10)]
    slab(star, .02, gold(), (0, -.304, .55), .005, e)
    for k in (-1, 1):
        tube([(k * .13, -.278, .43), (k * .06, -.3, .4), (0, -.306, .43)], .007, gold(), e, n=8)
    if corked:
        cork((0, 0, 1.6), e)
    return e


def cork(loc, parent=None):
    e = empty(loc, (0, 0, 0), parent)
    c = mat('#d8a56a', .85, bump=.6, scale=30, mix='#b98048', mixscale=9)
    lathe(curve_profile([(0, -.02), (.075, -.02), (.08, .02), (.075, .1), (.085, .14), (.125, .17), (.135, .22), (.12, .28), (.06, .305), (0, .31)], 5), c, (0, 0, 0), e)
    lathe([(0, .315), (.075, .31), (.078, .3)], gold(), (0, 0, 0), e)
    return e


if wanted('bottle'):
    reset()
    bottle()
    studio((0, 0, .85), 1.2)
    camera((0, 0, .85), 1.62, az=8, el=6)
    render('newyear/bottle', 420, 620)


def flute(level, face=True):
    reset()
    g = mat('#f4f8fb', .0, glass=1, ior=1.18)
    out = curve_profile([(.0, .02), (.2, .0), (.205, .012), (.05, .035), (.022, .09), (.02, .36), (.034, .44), (.105, .56), (.135, .76), (.138, .98), (.128, 1.14)], 6)
    inn = curve_profile([(.121, 1.14), (.13, .98), (.127, .76), (.098, .575), (.0, .47)], 6)
    lathe(out + inn, g, (0, 0, 0), n=96)
    if level:
        w = curve_profile([(.0, .475), (.095, .58), (.1235, .76), (.1265, .93), (.1265, .96), (0, .96)], 6)
        lathe(w, mat('#ffcf62', .05, sss=.0, coat=1, emit=.28, alpha=.9), (0, 0, 0), n=96)
        r = random.Random(3)
        for i in range(60):
            z = r.uniform(.52, .95)
            q = r.uniform(0, .1)
            a = r.uniform(math.pi, TAU)
            ball((math.cos(a) * (.05 + q * .7), math.sin(a) * (.05 + q * .7), z), r.uniform(.004, .009), mat('#fff6d8', .1, emit=1.0), seg=10)
        for i in range(34):          # a ring of foam
            a = TAU * i / 34
            ball((math.cos(a) * r.uniform(.03, .115), math.sin(a) * r.uniform(.03, .115), .965), r.uniform(.012, .024), mat('#fffaf0', .5, sss=.3), seg=14)
    studio((0, 0, .6), .8)
    world(strength=1.1, top='#ffffff', low='#c9a266')
    camera((0, 0, .57), .9, az=0, el=9)
    render('newyear/flute' + ('-full' if level else ''), 210, 280)


for n, l in (('flute', 0), ('flute-full', 1)):
    if wanted(n):
        flute(l)


# ---------- the penguins ----------
if wanted('ride'):                    # on the cork: wobbling before, arms out in the air
    for f in range(10):
        reset()
        cork((0, 0, -.28))
        e = penguin(f / 10, 'sit', '#1d2f6f', '#d8395a', party=True)
        studio((0, 0, .4), .95)
        camera((.02, 0, .52), 1.75, az=34, el=7)
        render('newyear/ride', 300, 380, f)

if wanted('chute'):                   # coming down under a paper umbrella
    for f in range(12):
        reset()
        t = TAU * f / 12
        g = empty((0, 0, 1.0), (0, 5 * math.sin(t), 0))
        p = penguin(f / 12, 'hang', '#1d2f6f', '#d8395a', party=True)
        p.parent.parent = g
        p.parent.location = (0, 0, -1.0)
        cols = [mat(c, .5, sss=.2, sheen=.3) for c in ('#f4b93f', '#fbf4e2')]
        n = 8
        for i in range(n):            # eight gores, puffed a little
            b = bmesh.new()
            R = []
            for a in range(9):
                q = (i + a / 8) / n * TAU
                R.append([b.verts.new((math.cos(q) * .78 * math.sin(h) * (1 - .06 * math.sin(math.pi * a / 8) * (h > 1.3)), math.sin(q) * .78 * math.sin(h) * (1 - .06 * math.sin(math.pi * a / 8) * (h > 1.3)), .55 * math.cos(h) + .03 * math.sin(math.pi * a / 8))) for h in [.02 + j / 10 * 1.45 for j in range(11)]])
            for u, v in zip(R, R[1:]):
                for j in range(10):
                    b.faces.new((u[j], u[j + 1], v[j + 1], v[j]))
            me = bpy.data.meshes.new('c')
            b.to_mesh(me)
            b.free()
            o = obj(me, cols[i % 2], parent=g)
            o.location = (0, 0, .62)
            o.modifiers.new('s', 'SOLIDIFY').thickness = .012
            q = i / n * TAU
            tube([(math.cos(q) * .775, math.sin(q) * .775, .69), (0, math.copysign(.2, math.sin(q) + .01), .12)], .0045, gold(), g, n=6)
            ball((math.cos(q) * .78, math.sin(q) * .78, .68), .022, gold(), g, seg=14)
        ball((0, 0, 1.2), .035, gold(), g)
        studio((0, 0, .9), 1.4)
        camera((0, 0, 1.06), 2.7, az=24, el=6)
        render('newyear/chute', 400, 480, f)

for nm, sc, cp in (('pal-a', '#d8395a', '#2f5fd0'), ('pal-b', '#2f8f6b', '#f0b93a')):
    if wanted(nm):                    # two friends who jump for joy
        for f in range(12):
            reset()
            penguin(f / 12, 'cheer', sc, cp, party=True)
            studio((0, 0, .5), .85)
            camera((0, 0, .68), 1.7, az=34, el=7)
            render('newyear/' + nm, 330, 390, f)

if wanted('partyhat'):
    reset()
    h = empty((0, 0, 0), (0, 0, 0))
    lathe([(.0, 1.2), (.02, 1.2), (.43, .0), (.41, -.01), (0, 1.1)], mat('#c9355a', .3, coat=.6), (0, 0, 0), h, 96)
    for k in range(5):
        z = .1 + k * .2
        r = .43 * (1 - z / 1.2) + .008
        tube([(math.cos(a) * r, math.sin(a) * r, z + .05 * math.sin(a * 7)) for a in [TAU * i / 98 for i in range(99)]], .02, gold(), h, sub=2, caps=False, n=8)
    fluff([ball((0, 0, 1.22), .15, None, h)], .02, c='#f7d98a', strength=.09, size=.08)
    fluff([tube([(math.cos(a) * .43, math.sin(a) * .43, .01) for a in [TAU * i / 40 for i in range(41)]], .06, None, h, sub=2, caps=False)], .02, c='#f7d98a', strength=.07, size=.07)
    studio((0, 0, .6), 1)
    camera((0, 0, .62), 1.7, az=0, el=3)
    render('newyear/partyhat', 300, 400)


# ---------- what hangs from the rope ----------
if wanted('mirror'):                  # a mirror ball: it only needs to turn by one mirror to go on for ever
    N, rows, per = 12, 14, 27
    r = random.Random(4)
    tilt = [[(r.uniform(-7, 7), r.uniform(-7, 7), r.randrange(4)) for _ in range(3)] for _ in range(rows)]
    for f in range(N):
        reset()
        e = empty((0, 0, 0), (0, 0, 360 / per * 3 * f / N))
        ball((0, 0, 0), .478, mat('#6c7484', .3, metal=1), e, seg=64)
        glass = [mat(c, .02, metal=1) for c in ('#ffffff', '#ffe9bd', '#e6eefc', '#ffffff')]
        for i in range(rows):
            la = math.pi * ((i + .5) / rows - .5)
            for j in range(per):
                a = TAU * j / per
                w = TAU * math.cos(la) / per * .5
                ty, tz, g = tilt[i][j % 3]
                box((.012, w * .93, math.pi / rows * .5 * .93), glass[g], (math.cos(la) * math.cos(a) * .491, math.cos(la) * math.sin(a) * .491, math.sin(la) * .491), .002, e, (0, -math.degrees(la) + ty, math.degrees(a) + tz), seg=1)
        lathe([(0, .09), (.05, .09), (.07, .06), (.075, 0), (0, 0)], gold(), (0, 0, .48))
        tube([(math.cos(a) * .035, 0, .6 + math.sin(a) * .035) for a in [TAU * i / 16 for i in range(17)]], .01, gold(), n=8, sub=2, caps=False)
        studio((0, 0, 0), .8, power=1.3)
        area((2, -3, -1), (0, 0, 0), .5, 60, '#ff9db0')
        area((-3, -2, -1.4), (0, 0, 0), .5, 60, '#8fc6ff')
        area((.5, -4, 2.6), (0, 0, 0), .4, 120, '#ffd98a')
        for i in range(9):
            q = TAU * i / 9
            area((math.cos(q) * 3, -1.6 + math.sin(q * 2), math.sin(q) * 3), (0, 0, 0), .28, 34, ('#ffffff', '#ffe2a8', '#cfe0ff')[i % 3])
        world(strength=.65, top='#ffffff', low='#75688c')
        camera((0, 0, .05), 1.2, az=0, el=3)
        render('newyear/mirror', 330, 360, f)


def star3(name, c, r1=.5, r2=.2):
    reset()
    m = mat(c, .16, metal=1)
    b = bmesh.new()
    P = [(math.cos(math.pi / 2 + i * math.pi / 5) * (r1 if i % 2 == 0 else r2), math.sin(math.pi / 2 + i * math.pi / 5) * (r1 if i % 2 == 0 else r2)) for i in range(10)]
    v = [b.verts.new((x, 0, z)) for x, z in P]
    f1, f2 = b.verts.new((0, -.15, 0)), b.verts.new((0, .15, 0))
    for i in range(10):
        b.faces.new((v[i], v[(i + 1) % 10], f1))
        b.faces.new((v[(i + 1) % 10], v[i], f2))
    me = bpy.data.meshes.new('s')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, smooth=False)
    w = o.modifiers.new('b', 'BEVEL')
    w.width, w.segments = .012, 3
    tube([(math.cos(a) * .035, 0, .53 + math.sin(a) * .035) for a in [TAU * i / 16 for i in range(17)]], .01, gold(), n=8, sub=2, caps=False)
    studio((0, 0, 0), .8)
    world(strength=1.15, top='#fff8e8', low='#d9a457')
    camera((0, 0, .02), 1.15, az=14, el=6)
    render('newyear/' + name, 170, 180)


for n, c in (('star-gold', '#f0b440'), ('star-rose', '#e08a86')):
    if wanted(n):
        star3(n, c)

for n, c, c2 in (('comb-ivory', '#fdf3dc', '#f3d79a'), ('comb-navy', '#24367c', '#3f57b0'), ('comb-rose', '#d9566f', '#f08c98')):
    if wanted(n):                     # paper honeycomb balls
        reset()
        k = 40
        for i in range(k):
            a = TAU * i / k
            pts = [(math.cos(h) * .5 * (1 - .035 * (0.5 + .5 * math.cos(h * 16 + (i % 2) * math.pi))), math.sin(h) * .5) for h in [math.pi * (j / 48 - .5) for j in range(49)]]
            slab([(0, -.5)] + pts + [(0, .5)], .012, mat(c if i % 2 else c2, .8, sss=.35), (0, 0, 0), .002, rot=(0, 0, math.degrees(a)), smooth=False, seg=1)
        ball((0, 0, .5), .03, gold())
        tube([(math.cos(a) * .03, 0, .55 + math.sin(a) * .03) for a in [TAU * i / 16 for i in range(17)]], .009, gold(), n=8, sub=2, caps=False)
        studio((0, 0, 0), .85)
        camera((0, 0, .03), 1.16, az=0, el=8)
        render('newyear/' + n, 190, 200)

if wanted('beads'):                   # the rope itself: gold beads and little stars
    reset()
    L, r = 4.0, random.Random(1)
    n = 40
    for i in range(n):
        x = (i + .5) / n * L
        big = i % 5 == 2
        ball((x, 0, 0), .085 if big else .047, mat('#f6e7c4', .16, coat=1, sss=.2) if big else gold(.16), seg=32)
    studio((L / 2, 0, 0), 2)
    world(strength=1.15, top='#fff8e8', low='#d9a457')
    camera((L / 2, 0, 0), L, az=0, el=0)
    render('newyear/beads', 1200, 60)

if wanted('fringe'):                  # tinsel for the edge of the film strip
    reset()
    L, r = 6.0, random.Random(2)
    ms = [mat(c, r.uniform(.12, .3), metal=1) for c in ('#ffe2a0', '#f7cf7c', '#fff0c8', '#e9b95c', '#fbd98c')]
    n = 330
    for i in range(n):
        x = (i + r.random()) / n * L
        ln = r.uniform(.62, .82)
        ph, tw = r.uniform(0, 6), r.uniform(5, 11)
        y = r.uniform(-.12, .12)
        for s in (-L, 0, L):
            if not -.2 < x + s < L + .2:
                continue
            b = bmesh.new()
            prev = None
            for j in range(13):
                q = j / 12
                a = ph + q * tw
                cx = x + s + .03 * math.sin(ph + q * 3) * q
                w = .017
                p = [b.verts.new((cx + math.cos(a) * w, y + math.sin(a) * w, -q * ln)), b.verts.new((cx - math.cos(a) * w, y - math.sin(a) * w, -q * ln))]
                if prev:
                    b.faces.new((prev[0], prev[1], p[1], p[0]))
                prev = p
            me = bpy.data.meshes.new('f')
            b.to_mesh(me)
            b.free()
            obj(me, ms[i % 5])
    studio((L / 2, 0, -.4), 3)
    world(strength=1.9, top='#ffffff', low='#f0cf92')
    camera((L / 2, 0, -.42), L, az=0, el=0)
    render('newyear/fringe', 1440, 205)


# ---------- the city ----------
def panes(base, kx, kz, share, glow, night, cool='#5b6f92', rough=.6):
    """A wall with a grid of windows, some of them lit. Worked out in the material, so a whole city is cheap."""
    m = bpy.data.materials.new('panes')
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    co, sep = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ')
    L(co.outputs['Object'], sep.inputs[0])

    def f(op, a, c=None, d=None):
        n = N('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((a, c, d)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L(v, n.inputs[i])
        return n.outputs[0]
    side = f('ADD', sep.outputs['X'], sep.outputs['Y'])
    u, w = f('MULTIPLY', side, kx), f('MULTIPLY', sep.outputs['Z'], kz)
    fu, fw = f('FRACT', u), f('FRACT', w)
    mask = f('MULTIPLY', f('LESS_THAN', f('ABSOLUTE', f('SUBTRACT', fu, .5)), .27), f('LESS_THAN', f('ABSOLUTE', f('SUBTRACT', fw, .5)), .32))
    geo, gs = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ')
    L(geo.outputs['Normal'], gs.inputs[0])
    mask = f('MULTIPLY', mask, f('LESS_THAN', gs.outputs['Z'], .5))
    cell, wn = N('ShaderNodeCombineXYZ'), N('ShaderNodeTexWhiteNoise')
    L(f('FLOOR', u), cell.inputs[0])
    L(f('FLOOR', w), cell.inputs[1])
    cell.inputs[2].default_value = random.random() * 50
    L(cell.outputs[0], wn.inputs[0])
    on = f('LESS_THAN', wn.outputs[0], share)

    def mix(fac, a, c):
        n = N('ShaderNodeMix')
        n.data_type = 'RGBA'
        L(fac, next(i for i in n.inputs if i.type == 'VALUE' and i.enabled))
        q = [i for i in n.inputs if i.type == 'RGBA']
        for i, v in zip(q, (a, c)):
            if isinstance(v, str):
                i.default_value = (*lin(v), 1)
            else:
                L(v, i)
        return next(o for o in n.outputs if o.type == 'RGBA')
    L(mix(mask, base, mix(on, cool, glow)), b.inputs['Base Color'])
    L(mix(on, '#000000', glow), b.inputs['Emission Color'])
    L(f('MULTIPLY', f('MULTIPLY', mask, on), 3.2 if night else 1.0), b.inputs['Emission Strength'])
    b.inputs['Roughness'].default_value = rough
    return m


def city(night):
    reset()
    random.seed(5)
    r = random.Random(21)
    walls = ['#e9c9a0', '#d98f7a', '#8fb0a4', '#7b93c4', '#f0e2c6', '#c76d62', '#a7a0cf', '#dcb25e'] if not night else ['#3a4a86', '#5b3f74', '#2c5a72', '#6b4a63', '#444e92', '#7a5560', '#35406f', '#59508c']
    trim = mat('#fbf1dc' if not night else '#8f86b8', .6)
    B = []
    for row, (y, lo, hi) in enumerate(((3.6, 2.7, 4.6), (1.8, 1.7, 3.2), (0, .9, 2.0))):
        x = -20.6
        while x < 20:
            w = r.uniform(.95, 1.7)
            h = r.uniform(lo, hi) * (1 if abs(x + w / 2) > 5.5 else .74)
            d = 1.2
            if row == 1 and -10.9 < x + w / 2 < -9.1:
                x += w
                continue
            c = r.choice(walls)
            kx = max(2, round(w / .3)) / w
            glow = r.choice(['#ffc562', '#ffd88a', '#ffb14a'])
            m = panes(c, kx, r.choice([2.6, 3.0, 3.4]), .62 if night else .3, glow, night, '#1c2650' if night else '#6b86ae')
            box((w * .97, d, h), m, (x + w / 2, y, h / 2), .035)
            top = r.random()
            cx = x + w / 2
            box((w * 1.02, d * 1.05, .08), trim, (cx, y, h + .02), .02)
            if top < .22:             # a stepped crown and a needle
                box((w * .62, d * .6, .36), m, (cx, y, h + .22), .03)
                box((w * .34, d * .34, .3), trim, (cx, y, h + .52), .02)
                tube([(cx, y, h + .6), (cx, y, h + 1.15)], [.03, .008], gold(.3), n=8)
                ball((cx, y, h + 1.17), .035, mat('#ff5a5a', .3, emit=5 if night else 1), seg=12)
            elif top < .42:           # a water tank
                wood = mat('#8a5a3a', .85, bump=.5, scale=20)
                lathe([(0, .22), (.2, .22), (.21, .55), (0, .55)], wood, (cx, y, h), n=24)
                lathe([(.24, .55), (0, .74)], mat('#5b4a44', .7), (cx, y, h), n=24)
                for k in range(4):
                    a = TAU * k / 4 + .7
                    tube([(cx + math.cos(a) * .14, y + math.sin(a) * .14, h), (cx + math.cos(a) * .14, y + math.sin(a) * .14, h + .24)], .018, wood, n=6)
            elif top < .6:            # a dome
                lathe(curve_profile([(.36, 0), (.36, .1), (.3, .28), (.16, .4), (0, .44)], 5), mat('#6fae9c' if not night else '#3f6f86', .4, metal=.3), (cx, y, h + .05), n=40)
                tube([(cx, y, h + .46), (cx, y, h + .72)], [.02, .006], gold(.3), n=8)
            elif top < .75:           # a pitched roof
                slab([(-w * .5, 0), (w * .5, 0), (0, w * .42)], d, mat('#b0503f' if not night else '#4a3560', .7), (cx, y, h + .05), .03)
            else:                     # a roof garden with lights
                for k in range(3):
                    ball((cx + (k - 1) * w * .26, y - .3, h + .14), (.16, .16, .13), mat('#4f8f5b' if not night else '#2b5a55', .8, bump=.6, scale=30), seg=20)
            x += w
    # the clock tower
    tx, ty = -10, 1.8
    st = panes('#f1dfbb' if not night else '#7a6fae', 3, 2.2, .5, '#ffc562', night, '#6b86ae' if not night else '#1c2650')
    box((1.15, 1.15, 3.3), st, (tx, ty, 1.65), .04)
    box((1.35, 1.35, .14), trim, (tx, ty, 3.3), .03)
    box((1.28, 1.28, 1.25), mat('#f7e8c8' if not night else '#8a7fc0', .6), (tx, ty, 3.97), .05)
    lathe([(0, .03), (.5, .03), (.52, 0), (.52, -.03)], mat('#fffaf0', .4, emit=1.6 if night else .12), (tx, ty - .655, 3.97), rot=(90, 0, 0), n=72)
    tube([(tx + math.cos(a) * .52, ty - .67, 3.97 + math.sin(a) * .52) for a in [TAU * i / 48 for i in range(49)]], .045, gold(.25), sub=2, caps=False, n=12)
    for i in range(12):
        a = TAU * i / 12
        box((.035, .03, .11 if i % 3 == 0 else .06), mat('#3a2c1a', .5), (tx + math.sin(a) * .4, ty - .695, 3.97 + math.cos(a) * .4), .006, rot=(0, math.degrees(a), 0))
    box((1.4, 1.4, .12), trim, (tx, ty, 4.62), .03)
    lathe([(.92, 0), (.1, 1.15), (0, 1.2)], mat('#4f9a8a' if not night else '#33607c', .45, metal=.35), (tx, ty, 4.66), n=4, rot=(0, 0, 45))
    tube([(tx, ty, 5.8), (tx, ty, 6.35)], [.04, .01], gold(.25), n=10)
    ball((tx, ty, 6.0), .07, gold(.25))
    # trees with lights along the street
    for i in range(42):
        x = -20 + i * .97 + r.uniform(-.2, .2)
        y = -1.1 + r.uniform(-.12, .12)
        tube([(x, y, 0), (x, y, .3)], .03, mat('#5b3f2c', .9), n=8)
        rough_up(ball((x, y, .46), (.22, .22, .25), mat('#5c9a5f' if not night else '#2c5c58', .8, bump=.5, scale=24), seg=24), .07, .12)
        for k in range(7):
            a = r.uniform(math.pi * 1.05, TAU * .97)
            z = r.uniform(-.13, .17)
            ball((x + math.cos(a) * .2, y + math.sin(a) * .2, .46 + z), .017, mat('#ffd98a', .3, emit=7 if night else 1.2), seg=8)
    ground(60, 14, fade_y(mat('#f3e6cd' if not night else '#27305f', .8), (4.8, 6), (-2.9, -1.5)), res=.5)
    if night:
        area((-12, -11, 9), (0, 0, 2), 14, 1700, '#a4b4ff')
        area((13, -9, 5), (0, 0, 2), 12, 1300, '#ff9fc0')
        area((0, 11, 6), (0, 0, 3), 24, 1900, '#ffb36b')
        world(strength=.35, top='#5a64b8', low='#2a1f4a')
    else:
        area((-13, -11, 9), (0, 0, 2), 12, 3900, '#ffe9c9')
        area((13, 9, 8), (0, 0, 2), 14, 2200, '#ffc3a0')
        world(strength=.8, top='#fff6e6', low='#f3d4b6')
    camera((0, 0, 3.05), 39, az=0, el=7, dist=60)
    render('newyear/city-' + ('night' if night else 'day'), 2900, 560)


for n in (0, 1):
    if wanted('city-' + ('night' if n else 'day')):
        city(n)
