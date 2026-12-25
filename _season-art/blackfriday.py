"""Black Friday: a warehouse in the week it matters. Parcels on a belt, an x-ray scanner, a hamster in a hi-vis vest,
a forklift, the delivery truck, and the tape that holds it all together."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

YEL, INK, BONE, KRAFT = '#ffd200', '#1b1b1e', '#f8f5ee', '#c39360'
BOLD, DIN = 'C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/bahnschrift.ttf'
engine(96)

yellow = lambda r=.32: mat(YEL, r, coat=.6)
black = lambda r=.42: mat(INK, r, coat=.35)
white = lambda r=.5: mat(BONE, r, coat=.2)
steel = lambda: mat('#b9bec6', .28, metal=1)
board = lambda c=KRAFT: mat(c, .85, bump=.16, scale=60, mix='#b58350' if c == KRAFT else None, mixscale=3)


def put(name, w, h, frame=None):
    render('blackfriday/' + name, w, h, frame)


def fit(o, w, h=9):
    """Shrinks lettering until it fits in w by h."""
    bpy.context.view_layer.update()
    k = min(1, w / max(1e-6, o.dimensions.x), h / max(1e-6, o.dimensions.y))
    o.scale = [s * k for s in o.scale]
    return o


def barcode(w, h, m, loc, parent=None, seed=1, d=.006):
    """Bars across w, facing the camera."""
    r = random.Random(seed)
    x = 0
    u = w / 46
    while x < w - u:
        b = u * r.choice([1, 1, 2, 3])
        box((min(b, w - x), d, h), m, (loc[0] - w / 2 + x + min(b, w - x) / 2, loc[1], loc[2]), 0, parent, seg=1)
        x += b + u * r.choice([1, 1, 2])


def stripes(w, h, d, m, loc, parent=None, n=8, lean=1, rot=(0, 0, 0)):
    """Slanted hazard stripes on a plate w by h."""
    e = empty(loc, rot, parent)
    s = w / n
    for i in range(-1, n + 1):
        P = [(i * s, 0), (i * s + s / 2, 0), (i * s + s / 2 + h * lean, h), (i * s + h * lean, h)]
        Q = []
        for k, (x, z) in enumerate(P):          # cut at the ends of the plate
            Q.append((min(w, max(0, x)), z))
        if Q[1][0] - Q[0][0] < .002 and Q[2][0] - Q[3][0] < .002:
            continue
        # keep the slant right where the plate ends
        poly = clip([(x, z) for x, z in P], 0, w)
        if len(poly) > 2:
            slab([(x - w / 2, z - h / 2) for x, z in poly], d, m, (0, 0, 0), 0, e, smooth=False)
    return e


def clip(P, lo, hi):
    for edge, sign in ((lo, 1), (hi, -1)):
        out = []
        for i in range(len(P)):
            a, b = P[i - 1], P[i]
            ina, inb = (a[0] - edge) * sign >= 0, (b[0] - edge) * sign >= 0
            if ina != inb:
                t = (edge - a[0]) / (b[0] - a[0])
                out.append((edge, a[1] + (b[1] - a[1]) * t))
            if inb:
                out.append(b)
        P = out
        if not P:
            return []
    clean = []
    for p in P:
        if not clean or abs(p[0] - clean[-1][0]) + abs(p[1] - clean[-1][1]) > 1e-5:
            clean.append(p)
    return clean


def label(s, w, h, parent, loc, paper=None, ink=None, seed=1):
    """A shipping label: the words big, a rule, a barcode."""
    paper, ink = paper or mat('#fffdf6', .55), ink or mat('#141416', .6)
    e = empty(loc, (0, 0, 0), parent)
    box((w, .012, h), paper, (0, 0, 0), .012, e)
    t = text(s, BOLD, h * .5, .004, ink, (0, -.009, h * .17), 0, e)
    fit(t, w * .88, h * .42)
    box((w * .9, .005, h * .025), ink, (0, -.008, -h * .12), 0, e)
    barcode(w * .6, h * .2, ink, (-w * .15, -.008, -h * .3), e, seed)
    for k in (0, 1):                            # this way up
        x = w * (.27 + .11 * k)
        slab([(x - .014 * w / .8, -h * .38), (x + .014 * w / .8, -h * .38), (x + .014 * w / .8, -h * .29), (x + .04 * w / .8, -h * .29), (x, -h * .19), (x - .04 * w / .8, -h * .29), (x - .014 * w / .8, -h * .29)], .005, ink, (0, -.008, 0), 0, e, smooth=False)
    return e


def parcel(w, d, h, c=KRAFT, tape='#d9b27a', lab=None, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seed=1, paper=None, ink=None):
    """A taped carton standing on loc."""
    e = empty(loc, rot, parent)
    box((w, d, h), board(c), (0, 0, h / 2), .022, e)
    fl = board(c)
    for k in (-1, 1):                           # the two flaps, lifted a hair
        box((w / 2 - .012, d - .01, .014), fl, (k * w / 4, 0, h + .004), .006, e, rot=(0, k * -.7, 0))
    tm = mat(tape, .22, coat=.7, bump=.05, scale=20)
    tw = min(.16, w * .15)
    box((tw, d + .008, .008), tm, (0, 0, h + .015), .003, e)
    box((tw, .008, min(.17, h * .2)), tm, (0, -d / 2 - .003, h - min(.17, h * .2) / 2 + .012), .003, e)
    if lab:
        label(lab, w * .82, h * .56, e, (0, -d / 2 - .008, h * .39), paper, ink, seed)
    return e


# ---------- the hamster who runs the warehouse ----------
def hardhat(parent, loc=(0, 0, 0), rot=(0, 0, 0), k=1, m=None):
    """A hard hat, front towards +X."""
    m = m or mat(YEL, .24, coat=1)
    e = empty(loc, rot, parent, k)
    dome = lathe(curve_profile([(.3, 0), (.302, .05), (.285, .13), (.235, .215), (.14, .27), (.05, .288), (0, .29)], 6), m, (0, 0, 0), e)
    dome.scale = (1.08, .96, 1)
    # the brim, longer in front
    n = 64
    b = bmesh.new()
    top, low = [], []
    for i in range(n):
        a = TAU * i / n
        f = max(0, math.cos(a)) ** 2
        rx, ry = .325 + .115 * f, .3 + .02 * f
        for ring, r0, z in ((top, 1, .012), (low, 1, -.012)):
            ring.append((b.verts.new((math.cos(a) * .29, math.sin(a) * .27, z + .012)), b.verts.new((math.cos(a) * rx, math.sin(a) * ry, z - .03 * f))))
    for i in range(n):
        j = (i + 1) % n
        b.faces.new((top[i][0], top[i][1], top[j][1], top[j][0]))
        b.faces.new((low[i][0], low[j][0], low[j][1], low[i][1]))
        b.faces.new((top[i][1], low[i][1], low[j][1], top[j][1]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('br')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, parent=e)
    x = o.modifiers.new('b', 'BEVEL')
    x.width, x.segments, x.limit_method = .008, 3, 'ANGLE'
    # three ribs over the crown
    for y in (-.085, 0, .085):
        s = math.sqrt(max(0, 1 - (y / .29) ** 2))
        pts = [(math.cos(a) * .325 * s, y, .02 + math.sin(a) * .285 * s ** .5) for a in [math.pi * (.09 + .82 * i / 14) for i in range(15)]]
        tube(pts, .024 if y == 0 else .017, m, e, n=12, sub=3)
    return e


def shell(c, r, z0, z1, gap, m, parent, thick=.022):
    """The vest: a slice of an ellipsoid, open in front. gap(z) is how far it opens to each side, in radians."""
    b = bmesh.new()
    nz, na = 22, 60
    rows = []
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        s = math.sqrt(max(.001, 1 - ((z - c[2]) / r[2]) ** 2))
        g = gap(j / nz)
        rows.append([b.verts.new((c[0] + math.cos(a) * r[0] * s, c[1] + math.sin(a) * r[1] * s, z)) for a in [g + (TAU - 2 * g) * i / na for i in range(na + 1)]])
    for x, y in zip(rows, rows[1:]):
        for i in range(na):
            b.faces.new((x[i], x[i + 1], y[i + 1], y[i]))
    me = bpy.data.meshes.new('v')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, parent=parent)
    o.modifiers.new('s', 'SOLIDIFY').thickness = thick
    x = o.modifiers.new('b', 'BEVEL')
    x.width, x.segments, x.limit_method = .007, 3, 'ANGLE'
    edge = lambda k: [(c[0] + math.cos(k * gap(j / 10)) * r[0] * 1.02 * s, c[1] + math.sin(k * gap(j / 10)) * r[1] * 1.02 * s, z) for j in range(11) for z in [z0 + (z1 - z0) * j / 10] for s in [math.sqrt(max(.001, 1 - ((z - c[2]) / r[2]) ** 2))]]
    return o, edge


def hamster(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), arms=None, feet=None, lean=0, head=(0, 0, 0), blink=0, hat=True, legs=True, smile=1, k=1):
    """Round, kraft-brown, in a hi-vis vest. Faces +X. arms: for each side (y -1, 1) the elbow and the paw, in body space."""
    root = empty(loc, rot, parent, k)
    e = empty((0, 0, .07), (0, lean, 0), root)
    fur, cream = mat('#b8743a', .8, sss=.12, sheen=.6, bump=.35, scale=55, detail=6), mat('#fff6e6', .8, sss=.3, sheen=.6, bump=.25, scale=55, detail=6)
    pink = mat('#f2a48e', .55, sss=.4)
    ink = mat('#0b0908', .06, coat=1)
    blend([ball((0, 0, .4), (.35, .345, .38), None, e), ball((.02, 0, .66), (.27, .28, .2), None, e)], .018, fur, 9)
    blend([ball((.085, 0, .36), (.29, .27, .315), None, e), ball((.09, 0, .56), (.2, .2, .15), None, e)], .018, cream, 7)
    hd = empty((.03, 0, .86), head, e)
    blend([ball((0, 0, .06), (.315, .325, .275), None, hd), ball((.08, -.16, -.05), (.21, .185, .18), None, hd), ball((.08, .16, -.05), (.21, .185, .18), None, hd)], .017, fur, 9)
    # the cream face: muzzle and two fat cheeks, and a blaze between the eyes
    blend([ball((.17, -.13, -.065), (.17, .165, .145), None, hd), ball((.17, .13, -.065), (.17, .165, .145), None, hd), ball((.235, 0, -.03), (.12, .12, .1), None, hd), ball((.2, 0, .1), (.125, .05, .14), None, hd)], .012, cream, 6)
    for y in (-1, 1):
        if blink:
            tube([(.262, y * .115, .078), (.275, y * .15, .07), (.255, y * .185, .078)], .011, ink, hd, n=10)
        else:
            ball((.258, y * .15, .08), (.036, .051, .065), ink, hd, (0, 0, y * 28))
            ball((.293, y * .148, .104), .0145, mat('#ffffff', .2, emit=1.3), hd)
            ball((.287, y * .173, .056), .007, mat('#ffffff', .2, emit=.9), hd)
        ball((.262, y * .222, -.03), (.022, .042, .03), mat('#f59a80', .7, sss=.4), hd, (0, 0, y * 42))
        tube([(.21, y * .1, .155), (.225, y * .15, .172), (.2, y * .2, .16)], .011, mat('#7e4a20', .8), hd, n=10)
        ball((-.03, y * .3, .2), (.05, .1, .1), fur, hd, (y * -24, 0, y * 8))
        ball((-.0, y * .308, .2), (.03, .068, .07), pink, hd, (y * -24, 0, y * 8))
        for k in (-1, 1):                       # whiskers
            tube([(.3, y * .1, -.035 + k * .012), (.31, y * .22, -.03 + k * .035), (.27, y * .33, -.035 + k * .06)], .0028, mat('#fff6e6', .5), hd, n=6)
    ball((.345, 0, .012), (.03, .037, .026), pink, hd)
    if smile:
        for y in (-1, 1):
            tube([(.352, 0, -.028), (.35, y * .03, -.052), (.335, y * .062, -.046)], .0068, mat('#5b2f1a', .6), hd, n=8)
        for y in (-1, 1):
            box((.016, .021, .034), mat('#ffffff', .25, coat=.6), (.342, y * .0115, -.065), .006, hd)
    if hat:
        hardhat(hd, (-.035, 0, .2), (0, -7, 0), 1.0)
    # the vest, its silver bands and its black hem
    vm = mat('#ffdc00', .62, sheen=.4, bump=.12, scale=120, emit=.1)
    c, r = (0, 0, .42), (.378, .372, .4)
    gap = lambda f: .34 + .5 * max(0, f - .45) ** 1.2 * 1.6
    v, edge = shell(c, r, .19, .705, gap, vm, e)
    band = mat('#f2f4f6', .3, metal=.35, coat=.6, emit=.16)
    for z in (.31, .485):
        shell(c, tuple(q + .012 for q in r), z - .034, z + .034, lambda f, z=z: gap((z - .034 + .068 * f - .19) / .515) + .02, band, e, .016)
    for k in (-1, 1):
        tube(edge(k), .013, black(.6), e, n=10, sub=2)
    ball((-.36, 0, .3), (.07, .07, .06), cream, e)
    # arms: shoulder, elbow, paw
    A = arms or {-1: ((.2, -.4, .42), (.36, -.24, .38)), 1: ((.2, .4, .42), (.36, .24, .38))}
    for y in (-1, 1):
        el, pw = A[y]
        tube([(.02, y * .29, .62), el, pw], [.105, .088, .068], fur, e, n=18)
        tube([(.02, y * .275, .635), tuple(Vector((.02, y * .29, .62)).lerp(Vector(el), .42))], [.128, .118], vm, e, n=20)
        blend([ball(pw, .07, None, e)] + [ball((pw[0] + .045, pw[1] + k * .032, pw[2] + .01), .028, None, e) for k in (-1, 0, 1)], .01, pink, 3)
    if legs:
        F = feet or {-1: (0, 0, 0), 1: (0, 0, 0)}
        for y in (-1, 1):
            fx, fz, fr = F[y]
            f = empty((.05 + fx, y * .16, .035 + fz), (0, fr, y * 10), root)
            blend([ball((0, 0, 0), (.13, .085, .05), None, f)] + [ball((.1, k * .042, -.005), (.045, .03, .032), None, f) for k in (-1, 0, 1)], .011, pink, 4)
            tube([(.0, 0, .02), (-.03, 0, .16)], [.075, .11], fur, f, n=14)
    return root, e, hd




# ---------- the parcels, and what the scanner sees in them ----------
def xray():
    """Only the edges of things glow, like on the screen of an x-ray machine."""
    m = bpy.data.materials.new('x')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N, L = t.nodes.new, t.links.new
    out, mix, tr, em, lw, pw = N('ShaderNodeOutputMaterial'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission'), N('ShaderNodeLayerWeight'), N('ShaderNodeMapRange')
    em.inputs['Color'].default_value = (*lin('#ffcf1a'), 1)
    em.inputs['Strength'].default_value = 1.5
    lw.inputs['Blend'].default_value = .42
    pw.inputs['To Min'].default_value, pw.inputs['To Max'].default_value = .16, .95
    L(lw.outputs['Facing'], pw.inputs['Value'])
    L(pw.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs[0])
    return m


def wire(w, d, h, m, e, r=.009):
    X, Y = w / 2, d / 2
    for x in (-X, X):
        for y in (-Y, Y):
            tube([(x, y, 0), (x, y, h)], r, m, e, n=8, sub=1)
    for z in (0, h):
        for y in (-Y, Y):
            tube([(-X, y, z), (X, y, z)], r, m, e, n=8, sub=1)
        for x in (-X, X):
            tube([(x, -Y, z), (x, Y, z)], r, m, e, n=8, sub=1)


def inside(kind, e, m):
    """The things people really order."""
    if kind == 'head':                          # a talking head
        ball((-.12, 0, .4), (.135, .13, .16), m, e)
        lathe(curve_profile([(.0, .0), (.27, .0), (.25, .09), (.1, .17), (.07, .26)], 6), m, (-.12, 0, .06), e)
        slab([(.1, .42), (.44, .42), (.44, .64), (.2, .64), (.1, .64)], .05, m, (0, 0, 0), .03, e)
        slab([(.14, .43), (.24, .43), (.1, .33)], .05, m, (0, 0, 0), .01, e)
        for k in range(3):
            ball((.19 + k * .08, -.05, .53), .024, m, e, seg=16)
    if kind == 'phone':
        box((.34, .05, .56), m, (0, 0, .34), .05, e, rot=(0, 9, 0))
        box((.28, .06, .46), m, (0, 0, .34), .03, e, rot=(0, 9, 0))
        slab([(-.06, -.085), (.095, 0), (-.06, .085)], .06, m, (0, -.02, .34), .012, e, rot=(0, 9, 0))
    if kind == 'robot':
        box((.4, .3, .32), m, (0, 0, .4), .08, e)
        for x in (-.09, .09):
            ball((x, -.16, .43), .05, m, e, seg=24)
        tube([(-.09, -.17, .31), (0, -.18, .295), (.09, -.17, .31)], .014, m, e, n=10)
        tube([(0, 0, .56), (0, 0, .66)], .015, m, e, n=8)
        ball((0, 0, .68), .034, m, e, seg=20)
        for x in (-1, 1):
            ball((x * .23, 0, .4), (.035, .07, .07), m, e, seg=20)
        lathe(curve_profile([(0, 0), (.2, 0), (.19, .1), (.08, .17)], 5), m, (0, 0, .06), e)
    if kind == 'masks':
        for x, z, k, r in ((-.17, .38, 1, 10), (.18, .32, -1, -10)):
            g = empty((x, 0, z), (0, r, 0), e)
            ball((0, 0, 0), (.16, .07, .21), m, g)
            for s in (-1, 1):
                tube([(s * .09, -.07, .06), (s * .06, -.075, .075 + .015 * k), (s * .03, -.07, .06)], .014, m, g, n=10)
            tube([(-.08, -.065, -.07 + .02 * k), (0, -.072, -.075 - .03 * k), (.08, -.065, -.07 + .02 * k)], .02, m, g, n=10)
    if kind == 'clap':
        box((.56, .05, .34), m, (0, 0, .28), .03, e)
        g = empty((-.28, 0, .47), (0, -17, 0), e)
        box((.57, .05, .08), m, (.285, 0, .04), .015, g)
        for i in range(4):
            slab([(.05 + i * .13, 0), (.1 + i * .13, 0), (.14 + i * .13, .08), (.09 + i * .13, .08)], .07, m, (0, 0, 0), .003, g)
        slab([(-.05, -.07), (.08, 0), (-.05, .07)], .07, m, (0, -.01, .27), .01, e)
    if kind == 'star':                          # the hero of an animated film
        P = [(math.cos(math.pi / 2 + i * math.pi / 5) * (.31 if i % 2 == 0 else .165), math.sin(math.pi / 2 + i * math.pi / 5) * (.31 if i % 2 == 0 else .165)) for i in range(10)]
        slab(P, .16, m, (0, 0, .36), .06, e, seg=8)
        for x in (-.06, .06):
            ball((x, -.1, .4), (.03, .03, .045), m, e, seg=20)
        tube([(-.07, -.1, .31), (0, -.105, .275), (.07, -.1, .31)], .016, m, e, n=10)
    if kind == 'hooks':
        for i, x in enumerate((-.24, 0, .24)):
            g = empty((x, 0, .02 * (i % 2)), (0, 0, 0), e)
            tube([(.0, 0, .6), (.0, 0, .3), (.01, 0, .17), (.07, 0, .1), (.14, 0, .15), (.14, 0, .25)], [.022, .022, .022, .021, .019, .008], m, g, n=12)
            tube([(.14, 0, .25), (.1, 0, .2)], [.012, .004], m, g, n=8)
            tube([(math.cos(a) * .035, 0, .635 + math.sin(a) * .035) for a in [TAU * j / 14 for j in range(15)]], .012, m, g, n=8, sub=1, caps=False)


#        name        words            w     d    h   carton tape   paper  ink    turn inside
GOODS = [('talk', 'Talking head', 1.22, .8, .8, KRAFT, '#dcb988', None, None, 5, 'head'),
         ('ugc', 'UGC', .9, .74, .76, INK, YEL, YEL, None, -7, 'phone'),
         ('aiugc', 'AI UGC', 1.0, .76, .84, BONE, INK, INK, BONE, 6, 'robot'),
         ('drama', 'AI drama', 1.14, .8, .7, YEL, INK, None, None, -5, 'masks'),
         ('broll', 'B-roll ad', 1.16, .78, .78, KRAFT, YEL, None, None, 7, 'clap'),
         ('pixar', 'Pixar-style', 1.18, .8, .86, BONE, YEL, YEL, None, -6, 'star'),
         ('hooks', '3 hooks', 1.04, .78, .74, KRAFT, INK, INK, YEL, 4, 'hooks')]
for i, (n, words, w, d, h, c, tp, paper, ink, turn, kind) in enumerate(GOODS):
    for part in ('box', 'xray'):
        if wanted(f'{part}-{n}'):
            reset()
            if part == 'box':
                parcel(w, d, h, c, tp, words, rot=(0, 0, turn), seed=i + 3, paper=paper and mat(paper, .5), ink=ink and mat(ink, .5))
                studio((0, 0, .45), .95)
            else:
                m = xray()
                e = empty((0, 0, 0), (0, 0, turn))
                wire(w, d, h, m, e)
                g = empty((0, 0, h * .5 - .4), parent=e, scale=1.14)
                inside(kind, g, m)
            camera((0, 0, .45), 1.5, az=0, el=9)
            put(f'{part}-{n}', 420, 330)


# ---------- the belt and the scanner ----------
def daylight(k=1, amb=.75):
    """Even light from upper left for things that repeat, so their ends meet."""
    for rot, p, c in (((48, 0, -32), 3.2, (1, .97, .92)), ((-52, 0, 28), 1.4, (.9, .94, 1))):
        d = bpy.data.lights.new('s', 'SUN')
        d.energy, d.angle, d.color = p * k, .35, c
        o = bpy.data.objects.new('s', d)
        o.rotation_euler = [math.radians(a) for a in rot]
        bpy.context.collection.objects.link(o)
    world(strength=amb, top='#ffffff', low='#b9b6b0')


def conveyor(L=3.0):
    """One bay of the conveyor. Its belt runs along the top (z 0), the floor is at -.8."""
    reset()
    st, bk, yl = steel(), black(.5), yellow(.36)
    for t in (-1, 0, 1):
        x0 = t * L
        box((L + .001, .92, .05), mat('#2a2a2d', .6), (x0 + L / 2, 0, -.045), 0)
        box((L + .001, .05, .2), bk, (x0 + L / 2, -.5, -.11), 0)
        box((L + .001, .062, .045), yl, (x0 + L / 2, -.5, -.03), .0)
        box((L + .001, .062, .02), yl, (x0 + L / 2, -.5, -.2), .0)
        box((L + .001, .05, .2), bk, (x0 + L / 2, .5, -.11), 0)
        for i in range(8):
            x = x0 + (i + .5) * L / 8
            lathe([(0, .03), (.042, .03), (.056, .016), (.058, 0)], st, (x, -.525, -.118), rot=(90, 0, 0), n=28)
            lathe([(0, .042), (.016, .04), (.018, .02)], bk, (x, -.525, -.118), rot=(90, 0, 0), n=6)
        for y in (-.42, .42):
            x = x0 + L / 2
            box((.1, .07, .6), yl, (x, y, -.5), .012)
            box((.24, .16, .03), bk, (x, y, -.785), .012)
            for s in (-1, 1):
                tube([(x + s * .02, y, -.52), (x + s * .3, y, -.22)], .022, yl, n=10, sub=1)
        tube([(x0 + L / 2, -.42, -.62), (x0 + L / 2, .42, -.62)], .025, yl, n=10, sub=1)
    daylight()
    camera((L / 2, 0, -.36), L, az=0, el=9, dist=20, persp=False)
    put('conveyor', 900, 330)


if wanted('conveyor'):
    conveyor()


def belt(L=1.5):
    reset()
    m = mat('#242427', .62, bump=.25, scale=60)
    for i in range(-6, 26):
        x = i * L / 12
        box((L / 12 - .016, .9, .03), m, (x, 0, -.012), .006)
    box((9, .9, .02), mat('#101012', .7), (0, 0, -.03), 0)
    for t in (-1, 0, 1, 2):
        box((.05, .9, .004), yellow(.5), (t * L + L / 24, 0, .005), 0)
    daylight()
    camera((L / 2, 0, 0), L, az=0, el=9, dist=20, persp=False)
    put('belt', 450, 48)


if wanted('belt'):
    belt()


def scanner():
    """The x-ray tunnel. Its screen is 1.9 by 1.3 with its middle at x 0, z .72, on the front face (y -.72)."""
    reset()
    bk, yl, wh = black(.38), yellow(), white()
    W, H, Y = 2.5, 1.95, -.72
    # the cabinet: a frame round the screen, so the screen sits deep
    out = [(-W / 2, -.8), (W / 2, -.8), (W / 2, H - .25), (W / 2 - .25, H), (-W / 2 + .25, H), (-W / 2, H - .25)]
    slab(out, 1.4, yl, (0, 0, 0), .06, seg=6)
    slab([(x * .955, -.8 + (z + .8) * .97 + .02) for x, z in out], .06, bk, (0, Y + .0, 0), .03)
    box((2.06, .05, 1.46), mat('#3a3a3e', .3, metal=.5, coat=.5), (0, Y - .03, .72), .07)
    box((1.92, .03, 1.32), mat('#0b0a07', .12, coat=1), (0, Y - .055, .72), .05)
    # below: hazard plate, vents, keypad, the word
    box((2.3, .03, .2), yl, (0, Y - .035, -.63), .015)
    stripes(2.28, .17, .012, bk, (0, Y - .055, -.63), n=13)
    t = text('X-RAY', BOLD, .19, .01, yl, (-.78, Y - .04, -.29), .003)
    for i in range(7):
        box((.03, .02, .16), mat('#050506', .5), (-.16 + i * .065, Y - .032, -.29), .006)
    for i in range(6):
        c = (YEL, '#f3efe4', '#d8d3c6', '#d8d3c6', '#f3efe4', '#ff4027')[i]
        box((.075, .04, .06), mat(c, .35, coat=.5, emit=.25 if i in (0, 5) else 0), (.55 + (i % 3) * .11, Y - .04, -.245 - (i // 3) * .09), .012)
    lathe([(0, .03), (.05, .03), (.06, 0)], mat('#c9cdd3', .25, metal=1), (1.02, Y - .03, -.29), rot=(90, 0, 0))
    for x in (-1.12, 1.12):
        for z in (1.62, -.42):
            ball((x * .985, Y - .03, z), (.03, .016, .03), steel(), seg=16)
    # rubber curtains at both ends
    for s in (-1, 1):
        for i in range(5):
            box((.03, .15, .98), mat('#2b2b2f', .7), (s * (W / 2 + .02), -.42 + i * .19, .5), .012, rot=(0, s * -3, 0))
        box((.09, 1.2, .1), bk, (s * (W / 2 + .015), 0, 1.06), .02)
    # the lamp on the roof: red over green
    box((.36, .3, .06), bk, (.0, -.2, H + .03), .02)
    tube([(0, -.2, H), (0, -.2, H + .14)], .035, steel(), n=14)
    for z, c in ((H + .13, '#1f9d55'), (H + .31, '#d6301c')):
        lathe(curve_profile([(.105, 0), (.112, .04), (.112, .13), (.105, .16)], 4), mat(c, .12, coat=1, glass=.35, emit=.35), (0, -.2, z), n=48)
        lathe([(.118, 0), (.118, .02), (0, .02)], bk, (0, -.2, z + .155))
    lathe(curve_profile([(.118, 0), (.1, .05), (0, .07)], 4), bk, (0, -.2, H + .475))
    studio((0, 0, .6), 1.75)
    camera((0, 0, .72), 3.0, az=0, el=9, dist=20, persp=False)
    put('scanner', 840, 980)


if wanted('scanner'):
    scanner()


def stamp(parent, loc):
    """A big rubber stamp, its rubber at loc."""
    e = empty(loc, (0, 0, 0), parent)
    box((.32, .4, .05), mat('#101012', .6), (0, 0, .025), .012, e)
    box((.35, .43, .09), yellow(), (0, 0, .09), .025, e)
    lathe(curve_profile([(.12, .13), (.06, .17), (.045, .26), (.06, .34), (.095, .4), (.09, .47), (0, .5)], 6), mat('#6f4426', .35, coat=.8, bump=.1, scale=14), (0, 0, 0), e)
    return e


if wanted('ham-stamp'):
    # 0 to 13: up, down, hold, back; 14: at rest with his eyes shut
    ups = [0, .08, .22, .36, .46, .5, .4, .02, -.34, -.37, -.34, -.22, -.1, -.02, 0]
    for f, u in enumerate(ups):
        reset()
        z = .4 + u * .62
        px = .47 + .03 * u
        A = {y: ((.2, y * .37, .42 + u * .3), (px - .03, y * .1, z + .3)) for y in (-1, 1)}
        r, e, hd = hamster(rot=(0, 0, -96), arms=A, lean=-6 * u, head=(0, -9 * u, 0), blink=f == 14 or 7 <= f <= 9, legs=True)
        stamp(e, (px, 0, z))
        studio((0, 0, .7), 1.1)
        camera((0, 0, .88), 1.9, az=0, el=9)
        put('ham-stamp', 430, 430, f)


if wanted('podium'):
    reset()
    box((1.15, .8, .08), yellow(), (0, 0, -.04), .02)
    stripes(1.13, .075, .012, black(), (0, -.405, -.04), n=9)
    for x in (-.48, .48):
        for y in (-.3, .3):
            box((.07, .07, 1.24), mat('#4a4a50', .4, metal=.4, coat=.4), (x, y, -.68), .01)
    box((1.0, .05, .06), mat('#4a4a50', .4, metal=.4, coat=.4), (0, -.3, -.72), .01)
    studio((0, 0, -.5), 1)
    camera((0, 0, -.65), 1.4, az=0, el=9)
    put('podium', 420, 440)


if wanted('seal'):
    reset()
    P = [(math.cos(TAU * i / 32) * (.5 if i % 2 else .44), math.sin(TAU * i / 32) * (.5 if i % 2 else .44)) for i in range(32)]
    slab(P, .05, yellow(.3), (0, 0, 0), .012)
    lathe([(.35, .0), (.35, .012), (.33, .012), (.33, 0)], black(), (0, -.022, 0), rot=(90, 0, 0))
    tube([(-.17, -.04, .0), (-.05, -.04, -.13), (.19, -.04, .14)], .045, black(), n=14, sub=1)
    studio((0, 0, 0), .8)
    camera((0, 0, 0), 1.1, az=0, el=0)
    put('seal', 130, 130)


# ---------- the forklift, in parts that share one frame ----------
def tyre(r, w, hub, loc=(0, 0, 0), parent=None):
    """A wheel standing on its edge, its face to the camera."""
    e = empty(loc, (90, 0, 0), parent)
    lathe(curve_profile([(r * .62, -w / 2), (r * .9, -w / 2), (r, -w * .3), (r, w * .3), (r * .9, w / 2), (r * .62, w / 2)], 5), mat('#232327', .75, bump=.2, scale=40), (0, 0, 0), e)
    for k in (-1, 1):
        lathe([(0, w * .3 * k), (r * .5, w * .3 * k), (r * .58, w * .44 * k), (r * .66, w * .46 * k)], hub, (0, 0, 0), e)
        lathe([(0, w * .52 * k), (r * .13, w * .5 * k), (r * .17, w * .3 * k)], steel(), (0, 0, 0), e, n=32)
        for i in range(5):
            a = TAU * i / 5
            ball((math.cos(a) * r * .34, math.sin(a) * r * .34, w * .33 * k), r * .075, mat('#2c2c30', .4, metal=.6), e, seg=16)
    return e


def forklift(t, part):
    """Faces left. part: body (with the driver), inner (the mast that slides), forks, wheel."""
    reset()
    w = TAU * t
    r = empty((0, 0, 0), (0, 0, 180))
    yl, bk, dk = yellow(.26), black(.4), mat('#6d7077', .36, metal=.7, coat=.4)
    if part == 'body':
        side = [(-.98, .24), (-1.03, .5), (-1.0, .86), (-.86, 1.0), (-.5, 1.0), (-.42, .9), (-.4, .58), (.3, .54), (.42, .82), (.62, .84), (.72, .7), (.74, .24)]
        slab(side, .92, yl, (0, 0, 0), .07, r, seg=6)
        slab([(-1.04, .2), (-1.05, .34), (.76, .34), (.75, .2)], .95, bk, (0, 0, 0), .02, r)
        for y in (-1, 1):
            stripes(.5, .13, .012, bk, (-.72, y * .465, .74), r, n=5)
            for x, q in ((-.62, .27), (.5, .3)):
                lathe([(0, .0), (q, 0), (q, .03), (0, .03)], mat('#0e0e10', .8), (x, y * .455, .24), r, rot=(90 * y, 0, 0), n=48)
        box((.44, .62, .12), bk, (-.24, 0, .66), .05, r)
        box((.13, .6, .56), bk, (-.45, 0, .93), .05, r, rot=(0, -10, 0))
        lathe(curve_profile([(.14, 0), (.14, .34), (.12, .4), (0, .42)], 4), mat('#d9dbe0', .35, metal=.5, coat=.5), (-.84, 0, .98), r, rot=(0, 0, 0))
        tube([(.55, 0, .8), (.36, 0, 1.04)], .025, dk, r, n=12)
        g = empty((.35, 0, 1.06), (0, -52, 0), r)
        tube([(math.cos(a) * .15, math.sin(a) * .15, 0) for a in [TAU * i / 24 for i in range(25)]], .02, bk, g, sub=2, caps=False)
        for y in (-.4, .4):
            tube([(-.78, y, .98), (-.74, y, 1.6), (-.55, y, 2.03), (-.3, y, 2.1), (.3, y, 2.08), (.48, y, 1.9), (.66, y, .82)], .033, bk, r, n=14, sub=5)
        for i in range(7):
            x = -.5 + i * .14
            tube([(x, -.4, 2.075), (x, .4, 2.075)], .018, bk, r, n=8, sub=1)
        lathe(curve_profile([(.07, 0), (.075, .05), (.06, .1), (0, .125)], 5), mat('#ff9d0a', .15, coat=1, emit=.9), (-.56, 0, 2.09), r)
        for y in (-.32, .32):
            ball((.74, y, .6), (.04, .07, .07), mat('#fff6d8', .15, coat=1, emit=1.2), r)
        for y in (-.21, .21):                   # the outer mast
            box((.1, .075, 1.92), dk, (.86, y, 1.06), .012, r)
        for z in (.2, 1.96):
            box((.09, .48, .07), dk, (.86, 0, z), .012, r)
        tube([(.83, 0, .2), (.83, 0, 1.7)], .04, steel(), r, n=16, sub=1)
        # the driver looks at us now and then
        hold = {y: ((.28, y * .35, .47), (.585, y * .12, .44 + .025 * y * math.sin(w))) for y in (-1, 1)}
        d, e, hd = hamster(r, (-.2, 0, .67), arms=hold, head=(3 * math.sin(w + 1), 2 * math.sin(w), 46 + 14 * math.sin(w)), blink=abs(t - .5) < .06, legs=False, lean=3 + 1.5 * math.sin(w), k=.86)
        for y in (-1, 1):                       # knees and boots
            tube([(-.1, y * .16, .8), (.16, y * .18, .82), (.27, y * .18, .62)], [.1, .09, .07], mat('#b8743a', .8, sss=.12, sheen=.6, bump=.35, scale=55, detail=6), r)
            ball((.32, y * .18, .6), (.11, .075, .05), mat('#f2a48e', .55, sss=.4), r)
    if part == 'inner':
        for y in (-.14, .14):
            box((.075, .06, 1.9), steel(), (.87, y, 1.05), .01, r)
        box((.075, .34, .07), steel(), (.87, 0, 1.97), .012, r)
    if part == 'forks':
        for y in (-.2, .2):
            slab([(.93, .42), (.98, .42), (.985, .1), (1.86, .055), (1.86, .035), (.93, .035)], .12, dk, (0, y, 0), .01, r)
        for z in (.16, .36):
            box((.05, .72, .06), bk, (.92, 0, z), .01, r)
        for y in (-.34, -.11, .11, .34):
            tube([(.93, y, .36), (.93, y, .86)], .018, bk, r, n=8, sub=1)
        tube([(.93, -.35, .86), (.93, .35, .86)], .022, bk, r, n=10, sub=1)
    if part == 'wheel':
        tyre(.25, .17, yl)
    studio((0, 0, .9), 1.6)
    if part == 'wheel':
        camera((0, 0, 0), .56, az=0, el=0)
        put('fork-wheel', 130, 130)
        return
    camera((-.3, 0, 1.16), 3.4, az=0, el=7, dist=30, persp=False)
    put('fork-' + part, 620, 500, int(round(t * 8)) if part == 'body' else None)


if wanted('fork-body'):
    for f in range(0, 8, 4 if QUICK else 1):
        forklift(f / 8, 'body')
for n in ('inner', 'forks', 'wheel'):
    if wanted('fork-' + n):
        forklift(0, n)


# ---------- plain cartons for the columns, and the one that goes on top ----------
for i, (n, c, tp) in enumerate((('a', KRAFT, '#dcb988'), ('b', KRAFT, YEL), ('c', INK, YEL), ('d', BONE, INK), ('e', YEL, INK))):
    if wanted('crate-' + n):
        reset()
        e = parcel(.8, .7, .56, c, tp)
        dark = mat('#2b2119' if c == KRAFT else BONE if c == INK else '#17171a', .8)
        for x in (.2, .29):                     # printed: this way up
            slab([(x - .012, .1), (x + .012, .1), (x + .012, .2), (x + .034, .2), (x, .27), (x - .034, .2), (x - .012, .2)], .004, dark, (0, -.352, 0), 0, e, smooth=False)
        box((.13, .004, .012), dark, (.245, -.352, .075), 0, e)
        box((.27, .008, .15), mat('#fffdf6', .55), (-.19, -.352, .17), .008, e)
        barcode(.2, .055, mat('#141416', .6), (-.19, -.358, .145), e, i + 5)
        box((.2, .004, .016), mat('#141416', .6), (-.19, -.358, .205), 0, e)
        studio((0, 0, .3), .8)
        camera((0, 0, .32), .98, az=0, el=7, dist=30, persp=False)
        put('crate-' + n, 270, 210)
if wanted('crate-top'):
    reset()
    parcel(.86, .72, .6, YEL, INK, 'Your ad', seed=9)
    studio((0, 0, .3), .8)
    camera((0, 0, .32), .98, az=0, el=7, dist=30, persp=False)
    put('crate-top', 270, 210)


# ---------- the delivery truck ----------
def truck():
    reset()
    yl, bk, wh, dk = yellow(.2), black(.3), mat('#fbf8f0', .3, coat=.6), mat('#2e2e33', .45, metal=.3, coat=.3)
    chrome, W = mat('#d5d9df', .16, metal=1), 1.5
    # the box
    box((3.35, W, 1.96), yl, (-.82, 0, 1.62), .07, seg=6)
    box((3.18, .02, .72), bk, (-.82, -W / 2 - .004, 1.76), .012)
    t = text('15 to 20 ads a week', BOLD, .5, .012, mat('#ffffff', .35, coat=.4), (-.82, -W / 2 - .022, 1.76), .003)
    fit(t, 2.86)
    for z in (.68, 2.58):
        for y in (-W / 2, W / 2):
            box((3.4, .05, .07), dk, (-.82, y, z), .015)
    for x in (-2.48, .84):
        box((.06, W + .05, 1.98), dk, (x, 0, 1.62), .015)
    stripes(3.2, .17, .012, bk, (-.82, -W / 2 - .006, .87), n=15)
    barcode(.7, .2, mat('#17171a', .5), (.32, -W / 2 - .004, 2.32), seed=4)
    for k in (0, 1):
        x = -2.2 + k * .17
        slab([(x - .025, 2.2), (x + .025, 2.2), (x + .025, 2.33), (x + .07, 2.33), (x, 2.45), (x - .07, 2.33), (x - .025, 2.33)], .01, mat('#17171a', .5), (0, -W / 2 - .004, 0), 0, smooth=False)
    # the frame under it
    box((4.6, .9, .14), dk, (.0, 0, .56), .02)
    for x0, x1 in ((-.92, .78),):
        for z in (.36, .5):
            tube([(x0, -.68, z), (x1, -.68, z)], .026, chrome, n=10, sub=1)
        for x in (x0, x1):
            tube([(x, -.68, .33), (x, -.6, .62)], .026, chrome, n=10, sub=1)
    box((.05, .4, .36), bk, (-2.32, -.5, .42), .01)
    box((.05, .13, .24), mat('#e02a18', .2, coat=1, emit=.8), (-2.52, -.66, .72), .02)
    tube([(-2.05, -.5, .34), (-2.62, -.5, .32)], .055, chrome, n=16, sub=1)
    # the cab, with a window right through it
    side = [(.96, .46), (.96, 1.98)] + [(x, z) for x, z in curve_profile([(.98, 2.08), (1.1, 2.2), (1.34, 2.235), (1.72, 2.21), (1.98, 2.08), (2.12, 1.8), (2.23, 1.46), (2.42, 1.355), (2.58, 1.22), (2.65, 1.0), (2.655, .72)], 5)] + [(2.64, .46)]
    cab = slab(side, 1.42, yl, (0, 0, 0), .09, seg=8)
    hole = slab([(1.2, 1.36), (1.2, 2.02), (1.74, 2.02), (1.94, 1.86), (2.1, 1.36)], 3, None, (0, 0, 0), .05)
    m = cab.modifiers.new('w', 'BOOLEAN')
    m.operation, m.object, m.solver = 'DIFFERENCE', hole, 'EXACT'
    hole.hide_render = True
    box((.9, .02, .7), mat('#2a2a2e', .6), (1.6, .66, 1.68), 0)
    for y in (-.715, ):
        P = [(1.17, 1.33), (1.17, 2.05), (1.75, 2.05), (1.97, 1.88), (2.14, 1.33)]
        tube([(x, y, z) for x, z in P + P[:1]], .028, bk, n=10, sub=1)
    slab([(1.2, 1.36), (1.2, 2.02), (1.74, 2.02), (1.94, 1.86), (2.1, 1.36)], .012, mat('#e8f2f7', .05, alpha=.06), (0, -.66, 0), 0)
    d, e, hd = hamster(None, (1.47, -.22, .84), (0, 0, 0), arms={-1: ((.2, -.36, .5), (.36, -.2, .62)), 1: ((.2, .36, .5), (.36, .2, .62))}, head=(0, 0, -44), legs=False, k=.74)
    li = bpy.data.lights.new('l', 'AREA')
    li.energy, li.size = 2.6, .5
    lo = bpy.data.objects.new('l', li)
    lo.location, lo.rotation_euler = (1.72, -1.1, 1.9), (math.radians(70), 0, 0)
    bpy.context.collection.objects.link(lo)
    slab([(2.12, 1.4), (1.95, 1.93), (2.02, 1.96), (2.23, 1.42)], 1.2, mat('#26282d', .08, coat=1), (.03, 0, 0), .02)
    for x in (1.1, 2.18):
        box((.012, .01, .74 if x < 2 else .3), dk, (x, -.712, .98 if x < 2 else 1.18), 0)
    box((.2, .04, .05), chrome, (1.3, -.73, 1.2), .018)
    box((1.68, .02, .13), bk, (1.8, -.708, .98), .004)
    tube([(2.12, -.7, 1.5), (2.2, -.86, 1.56), (2.2, -.86, 1.9)], .02, bk, n=10, sub=2)
    box((.07, .17, .34), bk, (2.2, -.88, 1.7), .035)
    # nose
    box((.16, 1.5, .22), dk, (2.66, 0, .5), .06)
    box((.06, .86, .34), bk, (2.655, 0, .86), .03)
    for z in (.76, .86, .96):
        box((.07, .8, .03), chrome, (2.665, 0, z), .01)
    for y in (-.56, .56):
        lathe(curve_profile([(.13, 0), (.13, .04), (.1, .07)], 4), chrome, (2.62, y, .88), rot=(0, 90, 0))
        ball((2.65, y, .88), (.05, .105, .105), mat('#fff4cf', .1, coat=1, emit=2.2))
    box((.05, .04, .08), mat('#ff9d0a', .2, coat=1, emit=.8), (2.56, -.71, 1.12), .012)
    for i in range(3):
        ball((1.5 + .0 * i, -.3 + i * .3, 2.24), (.05, .05, .035), mat('#ff9d0a', .2, coat=1, emit=1), seg=20)
    slab([(.9, 2.2), (.9, 2.52), (1.02, 2.5), (1.62, 2.24)], 1.2, wh, (.02, 0, 0), .05)
    # wheel wells
    for x in (-1.5, 1.72):
        slab([(x + math.cos(a) * .47, .4 + math.sin(a) * .47) for a in [math.pi * i / 24 for i in range(25)]], .06, mat('#0c0c0e', .85), (0, -.73, 0), 0, smooth=False)
        tube([(x + math.cos(a) * .47, -.765, .4 + math.sin(a) * .47) for a in [math.pi * i / 16 for i in range(17)]], .034, bk, n=10, sub=2)
    studio((0, 0, 1.3), 2.6)
    camera((0, 0, 1.36), 5.6, az=0, el=6, dist=30, persp=False)
    put('truck', 1240, 660)
    reset()
    tyre(.4, .3, mat('#fbf8f0', .3, coat=.6))
    studio((0, 0, 0), .8)
    camera((0, 0, 0), .84, az=0, el=0)
    put('truck-wheel', 190, 190)


if wanted('truck'):
    truck()


if wanted('ham-wave'):
    for f in range(10):
        reset()
        w = TAU * f / 10
        up = math.sin(w)
        A = {-1: ((.12, -.5, .74), (.16, -.6 - .1 * up, 1.06)), 1: ((.2, .38, .44), (.36, .2, .4))}
        r, e, hd = hamster(rot=(0, 0, -62), arms=A, head=(4 * math.sin(w), 0, 3 * math.sin(w)), lean=-1.5, blink=f == 6)
        # a clipboard under the other arm
        c = empty((.42, .16, .46), (0, -24, 0), e)
        box((.035, .34, .44), mat('#8a5a30', .6, bump=.1), (0, 0, 0), .012, c)
        box((.012, .29, .37), mat('#fffdf6', .6), (.022, 0, -.01), .004, c)
        box((.03, .14, .05), steel(), (.025, 0, .2), .012, c)
        for i in range(4):
            box((.006, .16, .014), mat('#2a2a2e', .6), (.031, -.03, .1 - i * .075), 0, c)
        studio((0, 0, .7), 1.1)
        camera((0, 0, .7), 1.6, az=0, el=7)
        put('ham-wave', 400, 400, f)


# ---------- what hangs from the tape ----------
def hook(e, z, m=None):
    """An s-hook whose top is at z."""
    tube([(.0, 0, z - .3), (.0, 0, z - .16), (.06, 0, z - .06), (.0, 0, z), (-.06, 0, z - .05), (-.055, 0, z - .1)], .021, m or steel(), e, n=12, sub=6)


def hang(name):
    reset()
    e = empty((0, 0, 0), (0, 0, 24))
    bk, yl = black(.35), yellow(.28)
    if name == 'parcel':
        parcel(.86, .7, .62, KRAFT, YEL, None, (0, 0, -.62), parent=e, seed=2)
        cord = mat('#1c1c1f', .6)
        for x in (-.2, .2):
            tube([(x, -.357, -.6), (x, -.357, .012), (x, .35, .012)], .014, cord, e, n=8, sub=1)
        tube([(-.435, -.1, -.6), (-.437, -.1, .02), (0, -.1, .035), (.437, -.1, .02), (.435, -.1, -.6)], .014, cord, e, n=8, sub=1)
        tube([(-.435, -.357, -.33), (.435, -.357, -.33), (.437, .3, -.33)], .014, cord, e, n=8, sub=1)
        for x in (-.2, .2):
            tube([(x, -.1, .02), (x * .3, -.03, .24), (0, 0, .32)], .014, cord, e, n=8)
        hook(empty((0, 0, 0)), .62)
        box((.26, .008, .17), mat('#fffdf6', .55), (.2, -.362, -.16), .008, e)
        barcode(.2, .08, mat('#141416', .6), (.2, -.368, -.18), e, 5)
        w, z = 1.3, 0
    if name == 'lamp':
        g = empty((0, 0, 0))
        lathe(curve_profile([(.0, .02), (.09, .02), (.13, -.02), (.16, -.13), (.27, -.25), (.46, -.36), (.52, -.45), (.525, -.48)], 6), bk, (0, 0, 0), g)
        lathe(curve_profile([(.515, -.48), (.45, -.37), (.26, -.265), (.15, -.15), (0, -.12)], 6), mat('#fff0b0', .3, emit=1.6), (0, 0, 0), g)
        lathe([(.525, -.485), (.545, -.475), (.545, -.445), (.52, -.44)], yl, (0, 0, 0), g)
        ball((0, 0, -.36), (.14, .14, .16), mat('#fff3c4', .2, emit=6), g)
        lathe(curve_profile([(.1, .0), (.1, .1), (.07, .14), (.03, .16), (0, .165)], 4), yl, (0, 0, .01), g)
        tube([(0, 0, .16), (0, 0, .42)], .018, bk, g, n=10, sub=1)
        w, z = 1.3, -.08
    if name == 'roll':
        g = empty((0, 0, 0), (0, 0, 26))
        r1, r0, d = .42, .27, .17
        lathe([(r0, -d), (r1, -d), (r1 + .003, -d * .4), (r1, 0), (r1 + .003, d * .4), (r1, d), (r0, d), (r0, -d)], mat(YEL, .22, coat=.9, bump=.06, scale=9), (0, 0, -.42), g, rot=(90, 0, 0))
        lathe([(r0 - .035, -d * 1.03), (r0 + .004, -d * 1.03), (r0 + .004, d * 1.03), (r0 - .035, d * 1.03), (r0 - .035, -d * 1.03)], board(), (0, 0, -.42), g, rot=(90, 0, 0))
        for k in range(3):
            lathe([(.3 + k * .036, d + .001), (.304 + k * .036, d + .003), (.308 + k * .036, d + .001)], mat('#c79a00', .4), (0, 0, -.42), g, rot=(90, 0, 0))
        # the loose end, torn
        P = [(.42, -.42), (.425, -.56), (.41, -.72), (.43, -.86)]
        b = bmesh.new()
        rows = []
        S = curve_profile(P, 6)
        for i, (x, zz) in enumerate(S):
            rows.append([b.verts.new((x, -d + 2 * d * j / 12, zz - (.03 * (j % 2) if i == len(S) - 1 else 0))) for j in range(13)])
        for x, y in zip(rows, rows[1:]):
            for j in range(12):
                b.faces.new((x[j], x[j + 1], y[j + 1], y[j]))
        me = bpy.data.meshes.new('e')
        b.to_mesh(me)
        b.free()
        o = obj(me, mat(YEL, .22, coat=.9, bump=.06, scale=9), parent=g)
        o.modifiers.new('s', 'SOLIDIFY').thickness = .008
        g2 = empty((0, 0, 0), (0, 0, 26))
        tube([(0, 0, -.115), (0, 0, .12), (.06, 0, .22), (0, 0, .29), (-.06, 0, .24), (-.055, 0, .19)], .021, steel(), g2, n=12, sub=6)
        tube([(0, 0, -.1), (0, -.0, -.16), (0, -.2, -.165)], .021, steel(), g2, n=12)
        w, z = 1.3, -.3
    if name == 'gun':                           # the scanner in your hand
        g = empty((0, 0, -.3), (0, 0, 16))
        blend([box((.52, .26, .24), None, (.02, 0, .02), .09, g), box((.2, .34, .22), None, (.27, 0, .03), .07, g), tube([(-.12, 0, -.06), (-.17, 0, -.3), (-.24, 0, -.56)], [.115, .1, .11], None, g)], .014, yl, 5)
        box((.03, .28, .16), mat('#1a0503', .08, coat=1), (.385, 0, .03), .02, g)
        box((.012, .24, .02), mat('#ff2a14', .2, emit=9), (.402, 0, .03), 0, g)
        for q in (-.133, ):
            box((.34, .012, .05), bk, (.0, q, .06), .004, g)
        tube([(-.03, 0, -.1), (-.0, 0, -.2), (-.06, 0, -.25)], .03, bk, g, n=12)
        for k in range(4):
            tube([(-.19 - k * .012, -.1, -.3 - k * .05), (-.1 - k * .012, -.09, -.31 - k * .05)], .012, bk, g, n=8, sub=1)
        ball((-.05, 0, .145), (.05, .04, .02), mat('#35d07f', .2, emit=1.5), g)
        P = [(math.sin(i * 1.1) * .045 - .0, math.cos(i * 1.1) * .045, .16 + i * .0165) for i in range(1, 26)]
        tube([(-.1, 0, -.18)] + [(x - .1, y, zz - .32) for x, y, zz in P], .014, bk, None, n=8, sub=3)
        hook(empty((-.09, 0, 0)), .5)
        w, z = 1.3, -.2
    studio((0, 0, -.2), .95)
    camera((0, 0, z - .06), w, az=0, el=2)
    put('hang-' + name, 260, 280)


for n in ('parcel', 'lamp', 'roll', 'gun'):
    if wanted('hang-' + n):
        hang(n)


if wanted('hat'):
    reset()
    hardhat(None, (0, 0, 0), (0, 0, -58), 1.5)
    stripe = black(.4)
    studio((0, 0, .15), .95)
    camera((0, 0, .17), 1.25, az=0, el=9)
    put('hat', 460, 330)


# ---------- tape ----------
def tape_strip(L=5.2, H=.5):
    """Barricade tape that repeats: the words, a run of stripes, the words again."""
    reset()
    m = mat(YEL, .3, coat=.55, bump=.12, scale=2.6, detail=2)
    ink = mat('#141416', .42, coat=.4, bump=.12, scale=2.6, detail=2)
    box((L * 3, .012, H), m, (L / 2, 0, 0), .0)
    for t in (-1, 0, 1):
        x = t * L
        o = text('BLACK FRIDAY', 'C:/Windows/Fonts/ariblk.ttf', .46, .003, ink, (x + 1.78, -.008, -.004), 0)
        fit(o, 3.3)
        stripes(1.5, H, .003, ink, (x + 4.3, -.008, 0), n=5)
        box((L, .003, .018), ink, (x + L / 2, -.008, H / 2 - .035), 0)
        box((L, .003, .018), ink, (x + L / 2, -.008, -H / 2 + .035), 0)
    daylight(.95, .7)
    camera((L / 2, 0, 0), L, az=0, el=0, dist=20, persp=False)
    put('tape', 1040, 104)


if wanted('tape'):
    tape_strip()


def torn(name, L, H, words=None, seed=1, w=600, curl=.03, col=YEL):
    """A piece torn off the roll, both ends ragged."""
    reset()
    r = random.Random(seed)
    b = bmesh.new()
    nx, ny = 60, 14
    end = [[r.uniform(0, .045 * H / .42) + (.05 * H / .42 if j % 2 else 0) for j in range(ny + 1)] for _ in (0, 1)]
    waves = [(r.uniform(2, 6), r.uniform(-3, 3), r.uniform(0, 6)) for _ in range(4)]
    rows = []
    for i in range(nx + 1):
        row = []
        for j in range(ny + 1):
            f = i / nx
            z = -H / 2 + H * j / ny
            x0, x1 = -L / 2 + end[0][j], L / 2 - end[1][j]
            x = x0 + (x1 - x0) * f
            y = -.004 * sum(math.sin(a * x + c * z + p) for a, c, p in waves) - curl * (max(0, abs(x) - L * .36) / (L * .14)) ** 2
            row.append(b.verts.new((x, y, z)))
        rows.append(row)
    for x, y in zip(rows, rows[1:]):
        for j in range(ny):
            b.faces.new((x[j], y[j], y[j + 1], x[j + 1]))
    me = bpy.data.meshes.new('t')
    b.to_mesh(me)
    b.free()
    o = obj(me, mat(col, .28, coat=.7, bump=.1, scale=5, detail=2))
    o.modifiers.new('s', 'SOLIDIFY').thickness = .008
    if words:
        t = text(words, 'C:/Windows/Fonts/ariblk.ttf', H * .62, .002, mat('#141416', .45, coat=.3), (0, -.021, 0), 0)
        fit(t, L * .74)
        for z in (-H * .41, H * .41):
            box((L * .74, .002, H * .035), mat('#141416', .45, coat=.3), (0, -.021, z), 0)
    daylight(.95, .7)
    camera((0, 0, 0), L * 1.03, az=0, el=0, dist=20, persp=False)
    put(name, w, round(w * (H + .06) / (L * 1.03)))


if wanted('tape-a'):
    torn('tape-a', 1.9, .5, 'FRAGILE', 3, 380)
if wanted('tape-b'):
    torn('tape-b', 1.7, .5, 'HANDLE WITH CARE', 8, 340)
if wanted('tape-long'):
    torn('tape-long', 3.2, .62, None, 5, 700, .0)


# ---------- the numbers: a belt seen from above, between two rails ----------
def rail(L=4.0):
    reset()
    yl, bk = yellow(.3), black(.45)
    for t in (-1, 0, 1):
        x0 = t * L
        box((L + .002, .3, .3), yl, (x0 + L / 2, 0, 0), .0)
        for i in range(8):
            a = x0 + i * L / 8
            slab([(a, -.15), (a + L / 16, -.15), (a + L / 16 + .3, .15), (a + .3, .15)], .012, bk, (0, -.152, 0), 0, smooth=False)
    # soft edges, and a lip of steel towards the belt
    tube([(-L, -.15, .15), (2 * L, -.15, .15)], .03, yl, n=20, sub=1)
    tube([(-L, -.16, -.17), (2 * L, -.16, -.17)], .035, steel(), n=20, sub=1)
    for i in range(-8, 16):
        x = (i + .5) * L / 8 + .22
        lathe([(0, .035), (.028, .03), (.036, .012), (.038, 0)], steel(), (x, -.156, 0), rot=(90, 0, 0), n=6)
    daylight()
    camera((L / 2, 0, -.012), L, az=0, el=0, dist=20, persp=False)
    put('rail', 960, 100)


if wanted('rail'):
    rail()


def rubber(L=2.0):
    reset()
    m = mat('#1f1f22', .7, bump=.3, scale=26, detail=5)
    box((L * 4, .1, 1.4), m, (L / 2, 0, 0), 0)
    for i in range(-6, 14):
        tube([(i * L / 4, -.05, -.7), (i * L / 4, -.05, .7)], .022, m, n=12, sub=1, flat=1)
    r = random.Random(3)
    for i in range(26):
        x, z, l = r.uniform(0, L), r.uniform(-.5, .5), r.uniform(.05, .3)
        for s in (-L, 0, L):
            box((l, .004, r.uniform(.002, .006)), mat('#3a3a3f', .8), (x + s, -.052, z), 0)
    daylight(.9, .5)
    camera((L / 2, 0, 0), L, az=0, el=0, dist=20, persp=False)
    put('rubber', 480, 240)


if wanted('rubber'):
    rubber()


# ---------- the warehouse, the street, the dock ----------
def rack(x, y, bays, levels, seed, m=None, tone=None, turn=0, bw=2.1, lh=.86, depth=.8, full=.93):
    """Pallet racking with cartons. tone(colour) can fade colours into the distance."""
    r = random.Random(seed)
    tone = tone or (lambda c: c)
    e = empty((x, y, 0), (0, 0, turn))
    up, beam = mat(tone('#2f2f34'), .5, coat=.2), mat(tone('#f2c200'), .4, coat=.3)
    H = levels * lh + .12
    for i in range(bays + 1):
        for q in (-depth / 2, depth / 2):
            box((.07, .07, H), up, ((i - bays / 2) * bw, q, H / 2), .008, e, seg=1)
        for k in range(levels * 2):             # the lattice between two posts
            z = k * lh / 2 + .1
            tube([((i - bays / 2) * bw, -depth / 2, z), ((i - bays / 2) * bw, depth / 2, z + lh / 2)], .014, up, e, n=6, sub=1, caps=False)
    cs = [KRAFT] * 9 + ['#b07f4c', '#d2a878', BONE, BONE, '#2a2a2e', YEL]
    for l in range(levels):
        z = l * lh + .13
        for i in range(bays):
            x0 = (i - bays / 2) * bw
            for q in (-depth / 2, depth / 2):
                box((bw, .05, .09), beam, (x0 + bw / 2, q, z - .05), .006, e, seg=1)
            box((bw - .06, depth - .08, .03), mat(tone('#9b7a52'), .8), (x0 + bw / 2, 0, z - .012), 0, e, seg=1)
            px = x0 + .1
            while px < x0 + bw - .3:
                w = r.uniform(.3, .62)
                if px + w > x0 + bw - .08:
                    break
                if r.random() < full:
                    h = r.uniform(.28, lh - .3)
                    c = tone(r.choice(cs))
                    d = r.uniform(.5, .68)
                    b = empty((px + w / 2, -depth / 2 + d / 2 + r.uniform(.02, .08), z), (0, 0, r.uniform(-3, 3)), e)
                    box((w, d, h), mat(c, .85), (0, 0, h / 2), .012, b, seg=2)
                    box((w * .15, .006, h * .26), mat(tone(YEL if r.random() < .4 else '#e2c79c'), .4), (0, -d / 2 - .002, h * .88), 0, b, seg=1)
                    if r.random() < .75:
                        box((w * .4, .006, h * .26), mat(tone('#fffdf6'), .6), (w * .2 * r.choice((-1, 1)), -d / 2 - .003, h * .36), 0, b, seg=1)
                        box((w * .28, .004, h * .06), mat(tone('#2b2b30'), .6), (w * .2 * 0 + 0, -d / 2 - .001, -9), 0, b, seg=1)
                    if h < .36 and r.random() < .5:
                        h2 = r.uniform(.14, max(.15, lh - .22 - h))
                        box((w * .8, d * .8, h2), mat(tone(r.choice(cs)), .85), (0, .02, h + h2 / 2), .012, b, rot=(0, 0, r.uniform(-9, 9)), seg=2)
                px += w + r.uniform(.03, .12)
    return e


def mixc(c, to, k):
    a, b = [int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], [int(to.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(round(p + (q - p) * k) for p, q in zip(a, b))


def cone(e, z0, z1, r0, r1, col, k):
    """The light under a lamp, seen in the dust."""
    m = bpy.data.materials.new('cone')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    N, L = t.nodes.new, t.links.new
    out, mix, tr, em, lw, geo, sep, fall, mul, face = N('ShaderNodeOutputMaterial'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeEmission'), N('ShaderNodeLayerWeight'), N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeMath'), N('ShaderNodeMapRange')
    em.inputs['Color'].default_value = (*lin(col), 1)
    em.inputs['Strength'].default_value = 1
    lw.inputs['Blend'].default_value = .5
    L(geo.outputs['Object'], sep.inputs[0])
    L(sep.outputs['Z'], fall.inputs['Value'])
    fall.inputs['From Min'].default_value, fall.inputs['From Max'].default_value = z1, z0
    fall.inputs['To Min'].default_value, fall.inputs['To Max'].default_value = 0, k
    L(lw.outputs['Facing'], face.inputs['Value'])
    face.inputs['To Min'].default_value, face.inputs['To Max'].default_value = 1, 0
    mul.operation = 'MULTIPLY'
    L(fall.outputs[0], mul.inputs[0])
    L(face.outputs[0], mul.inputs[1])
    L(mul.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1])
    L(em.outputs[0], mix.inputs[2])
    L(mix.outputs[0], out.inputs[0])
    o = lathe([(r0, z0), ((r0 + r1) / 2, (z0 + z1) / 2), (r1, z1)], m, (0, 0, 0), e, 48)
    o.visible_shadow = False
    return o


def pendant(x, y, z, night, k=1, watt=60, beam=.07):
    e = empty((x, y, z), scale=k)
    lathe(curve_profile([(.0, .02), (.09, .02), (.13, -.02), (.16, -.13), (.27, -.25), (.46, -.36), (.52, -.45), (.525, -.48)], 5), black(.35), (0, 0, 0), e, 40)
    ball((0, 0, -.4), (.36, .36, .1), mat('#fff0b8', .3, emit=9 if night else 2.2), e, seg=24)
    lathe([(.525, -.485), (.545, -.475), (.545, -.445), (.52, -.44)], yellow(), (0, 0, 0), e, 40)
    tube([(0, 0, 0), (0, 0, 4)], .014, black(), e, n=6, sub=1)
    if night:
        d = bpy.data.lights.new('p', 'SPOT')
        d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = watt * 10, lin('#ffedc9'), math.radians(96), .8, .3 * k
        o = bpy.data.objects.new('p', d)
        o.location = (x, y, z - .5 * k)
        bpy.context.collection.objects.link(o)
        if beam:
            cone(e, -.48, -4.6, .5, 2.3, '#fff0cc', beam)
    return e


def hall_light(night, c):
    c = Vector(c)
    if night:
        area(c + Vector((-6, -8, 8)), c, 9, 210, '#d5dae6')
        area(c + Vector((7, 8, 6)), c, 9, 160, '#fff0d2')
        world(strength=.1, top='#8d93a6', low='#1a1914')
    else:
        area(c + Vector((-7, -9, 10)), c, 9, 1500, '#fffaf0')
        area(c + Vector((8, 9, 7)), c, 9, 500, '#fff1d6')
        world(strength=.85, top='#ffffff', low='#d8d2c4')


def racks(night):
    """Racking from wall to wall, for behind a scene. The floor melts into the page."""
    reset()
    far = '#131211' if night else '#efede7'
    fl = fade_y(mat('#26241f' if night else '#dedad0', .28, coat=.25, bump=.05, scale=3, mix='#1f1d19' if night else '#e8e4da', mixscale=.8), (6, 9), (-3.1, -1.5))
    ground(46, 17, fl, loc=(0, 1, 0), res=.5)
    ln = fade_y(mat('#d9ad00' if night else '#f0c400', .5), (6, 9), (-3.1, -1.5))
    box((46, .09, .004), ln, (0, .55, .004), 0)
    rack(0, 2.3, 12, 3, 4, tone=lambda c: mixc(c, far, .16 if night else .3), lh=.9)
    rack(.7, 6.3, 13, 4, 9, tone=lambda c: mixc(c, far, .5 if night else .62), lh=.95)
    for i in range(7):
        pendant(-10.2 + i * 3.4, .9, 2.92, night, .62, 30)
    hall_light(night, (0, 0, 1))
    bpy.context.scene.cycles.transparent_max_bounces = 48
    camera((0, 0, 1.05), 21, az=0, el=9, dist=60)
    put('racks-' + ('night' if night else 'day'), 3200, 600)


for n in (0, 1):
    if wanted('racks-' + ('night' if n else 'day')):
        racks(n)


def aisle(night):
    """Down the middle of the warehouse: what the headline floats in."""
    reset()
    fog = '#0b0b0a' if night else '#f1efe9'
    fl = mat('#2a2822' if night else '#e4e0d6', .16 if night else .22, coat=.4, bump=.04, scale=2, mix='#1d1b17' if night else '#ece9e0', mixscale=.7)
    ground(22, 60, fl, loc=(0, 24, 0), res=1)
    ye = mat('#f0c400', .45)
    for x in (-1.75, 1.75):
        box((.11, 60, .005), ye, (x, 24, .004), 0)
    for i in range(18):
        box((.09, 1.0, .005), ye, (0, .5 + i * 2.4, .004), 0)
    for side in (-1, 1):
        rack(side * 3.0, 15.4, 15, 5, 5 + side, turn=90 * side, lh=1.02, bw=2.3, depth=1.1)
    # the far wall, with a door to the light; plain walls and a ceiling, so the picture has no holes
    shut = mat(fog, .9, emit=.0 if night else .5)
    for q in (-7.5, 7.5):
        box((.2, 70, 14), shut, (q, 20, 5), 0)
    box((20, 70, .2), shut, (0, 20, 8.6), 0)
    box((14, .2, 9), mat('#1c1b18' if night else '#f3f0e8', .8), (0, 34, 4.5), 0)
    box((2.6, .1, 3.0), mat('#ffdd8a' if night else '#ffffff', .5, emit=2.2 if night else 2.5), (0, 33.8, 1.5), 0)
    for i in range(7):
        pendant(0, 3.4 + i * 4.4, 4.5, night, 1.0, 80, beam=.05 if i else 0)
    if night:
        area((0, -4, 5), (0, 6, 1.5), 5, 70, '#f2ede2')
        world(strength=.07, top='#a9a48f', low='#1a1914')
    else:
        area((0, 4, 12), (0, 8, 0), 14, 1700, '#fffaf0')
        area((0, 22, 12), (0, 24, 0), 14, 1700, '#fffaf0')
        world(strength=1.0, top='#ffffff', low='#dcd6c8')
    # haze, in thin sheets
    m = bpy.data.materials.new('fog')
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    out, mx, tr, em = [t.nodes.new(n) for n in ('ShaderNodeOutputMaterial', 'ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeEmission')]
    em.inputs['Color'].default_value = (*lin(fog), 1)
    mx.inputs[0].default_value = .06 if night else .085
    t.links.new(tr.outputs[0], mx.inputs[1])
    t.links.new(em.outputs[0], mx.inputs[2])
    t.links.new(mx.outputs[0], out.inputs[0])
    for i in range(24):
        o = box((30, .002, 20), m, (0, -1.4 + i * 1.45, 5), 0)
        o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    bpy.context.scene.cycles.transparent_max_bounces = 90
    d = bpy.data.cameras.new('c')
    o = bpy.data.objects.new('c', d)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = (0, -2.2, 1.75), (math.radians(90), 0, 0)
    d.lens, d.shift_x, d.shift_y, d.clip_end = 27, -.13, .035, 500
    bpy.context.scene.camera = o
    put('aisle-' + ('night' if night else 'day'), 2200, 1240)


for n in (0, 1):
    if wanted('aisle-' + ('night' if n else 'day')):
        aisle(n)


def street(night):
    reset()
    r, rl = random.Random(21), random.Random(8)
    road = fade_y(mat('#29292b' if night else '#6c6c70', .75, bump=.25, scale=20, mix='#232325' if night else '#747478', mixscale=1.2), (20, 30), (-3.4, -2.3))
    ground(46, 5, road, loc=(0, -3.2, -.06), res=.5)
    pave = mat('#4b483f' if night else '#dedacf', .8, bump=.1, scale=8)
    box((46, 9, .12), pave, (0, 3.8, -.06), .02)
    for i in range(38):
        box((1.18, .14, .14), mat('#6a675c' if night else '#f0ece2', .7), (-22.4 + i * 1.2, -.72, -.05), .02, seg=2)
    ye = mat('#d8ab00' if night else '#ffcf00', .5)
    for i in range(22):
        box((1.05, .1, .004), ye, (-22 + i * 2.1, -1.85, -.055), 0)
    WALL = ['#e9e4d8', '#cbb594', '#8f8c85', '#d6d1c5', '#b98d5a', '#3a3a3e', '#f0c21a', '#e3ddcf', '#a7825a']
    x = -14.5
    i = 0
    while x < 14.5:
        w = r.uniform(1.5, 2.5)
        fl = r.choice([2, 2, 3, 3, 4]) if i % 4 else 2
        h = .95 + fl * .62
        c = WALL[(i * 4 + i // 3) % len(WALL)]
        dk = c in ('#3a3a3e', '#8f8c85')
        e = empty((x + w / 2, 1.0 + r.uniform(0, .25), 0))
        d = 1.6
        box((w - .06, d, h), mat(mixc(c, '#101010', .45) if night else c, .8, bump=.08, scale=20), (0, d / 2, h / 2), .035, e)
        tr = mat('#6e6a5e' if night else '#fbf8f0', .6)
        box((w + .06, .2, .13), tr, (0, 0, h), .03, e)
        box((w - .02, .1, .08), tr, (0, -.02, 1.0), .02, e)
        if r.random() < .5:                     # something on the roof
            box((.4, .4, .3), mat('#4c4a44' if night else '#b9b5aa', .6), (r.uniform(-.4, .4), .6, h + .15), .03, e)
        n = max(2, int(w / .55))
        for f in range(fl):
            for k in range(n):
                wx, wz = (k + .5 - n / 2) * (w - .2) / n, 1.34 + f * .62
                if wz > h - .2:
                    continue
                on = rl.random() < .6 and night
                g = mat(rl.choice(['#ffcf3f', '#ffdf80', '#ffc21f']), .3, emit=2.2) if on else mat('#1a1c22' if night else '#5d6a75', .12, coat=1)
                box((.27, .05, .38), g, (wx, -.005, wz), .015, e, seg=2)
                box((.33, .08, .04), tr, (wx, -.03, wz - .21), .01, e, seg=2)
        # a shop on the ground floor
        open_ = rl.random() < .75
        sh = mat('#ffd868', .3, emit=1.7) if night and open_ else mat('#20232a' if night else '#8fa3b0', .1, coat=1)
        box((w * .52, .05, .56), sh, (-w * .15, -.005, .42), .02, e)
        box((.34, .06, .7), mat('#1d1d20' if i % 2 else '#e0b000' if not night else '#a07d00', .4, coat=.4), (w * .3, -.01, .36), .02, e)
        aw = ('#1f1f22', '#fbf8f0') if i % 2 else (YEL, '#1f1f22') if i % 3 else ('#fbf8f0', YEL)
        q = max(5, int(w * .62 / .14))
        for k in range(q):
            slab([(0, 0), (-.34, -.17), (-.34, -.25), (0, -.1)], w * .62 / q, mat(mixc(aw[k % 2], '#101010', .3) if night else aw[k % 2], .6), (-w * .15 + (k + .5 - q / 2) * w * .62 / q, 0, .93), .004, e, rot=(0, 0, 90))
        x += w
        i += 1
    # autumn trees and street lamps
    for k, tx in enumerate((-12.4, -8.6, -5.0, -1.2, 2.6, 6.2, 9.8, 13.2)):
        g = empty((tx, .1, 0))
        tube([(0, 0, 0), (.02, 0, .5), (0, 0, .85)], [.055, .045, .035], mat('#4a3524', .9), g, n=10)
        c = ['#e8a91c', '#d08a2a', '#f0c436'][k % 3]
        lf = mat(mixc(c, '#14110a', .45) if night else c, .85, bump=.8, scale=16, sss=.1)
        rough_up(blend([ball((0, 0, 1.25), (.42, .4, .42), None, g), ball((-.2, -.05, 1.08), .27, None, g), ball((.22, -.03, 1.12), .27, None, g), ball((.05, 0, 1.55), .25, None, g)], .035, lf, 3), .1, .11)
        box((.42, .42, .08), mat('#2b2b2e', .6), (0, 0, .04), .02, g)
    for lx in (-10.5, -6.8, -3.1, .7, 4.4, 8.0, 11.6):
        g = empty((lx, -.45, 0))
        m = mat('#26262a', .35, metal=.5, coat=.4)
        lathe(curve_profile([(.11, 0), (.1, .06), (.05, .14), (.035, .3)], 4), m, (0, 0, 0), g, 24)
        tube([(0, 0, .2), (0, 0, 2.1), (.08, 0, 2.32), (.3, 0, 2.42), (.5, 0, 2.38)], .03, m, g, n=12, sub=6)
        lathe(curve_profile([(.0, .1), (.06, .08), (.16, .0), (.19, -.05)], 5), m, (.5, 0, 2.3), g, 32)
        ball((.5, 0, 2.25), (.12, .12, .08), mat('#ffe9a8', .2, emit=16 if night else .6), g, seg=24)
        if night:
            d = bpy.data.lights.new('l', 'SPOT')
            d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 260, lin('#ffcf78'), math.radians(120), .9, .12
            o = bpy.data.objects.new('l', d)
            o.location = (lx + .5, -.5, 2.15)
            bpy.context.collection.objects.link(o)
            ce = empty((lx + .5, -.45, 2.25))
            cone(ce, -.02, -2.2, .14, 1.0, '#ffdc8c', .2)
    # hydrants, a bin, a bench: small things that make it a street
    for hx in (-7.6, 5.4):
        lathe(curve_profile([(.1, 0), (.1, .04), (.07, .06), (.07, .3), (.1, .32), (.1, .35), (.06, .42), (0, .45)], 4), mat('#c79a00' if night else YEL, .35, coat=.6), (hx, -.42, 0), n=28)
    for bx in (-2.2, 9.0):
        for z, y in ((.24, -.3), (.24, -.42), (.42, -.18), (.52, -.16)):
            box((.9, .09 if z < .3 else .03, .03 if z < .3 else .08), mat('#8a5a30', .7), (bx, y, z), .01)
        for q in (-.36, .36):
            box((.04, .3, .24), mat('#26262a', .4), (bx + q, -.32, .12), .01)
    if night:
        area((-6, -9, 9), (0, 0, 1), 9, 330, '#b6bfd6')
        world(strength=.3, top='#39435e', low='#14130f')
    else:
        area((-8, -10, 11), (0, 0, 1), 7, 2100, '#fff6e4')
        world(strength=.85, top='#f4f7fb', low='#d9d2c2')
    bpy.context.scene.cycles.transparent_max_bounces = 48
    camera((0, 0, 1.25), 20, az=0, el=7, dist=60)
    put('street-' + ('night' if night else 'day'), 3200, 640)


for n in (0, 1):
    if wanted('street-' + ('night' if n else 'day')):
        street(n)


def depot():
    """The end of the warehouse, and the dock in front of the truck's tail."""
    reset()
    wall, tr, bk, yl = mat('#d9d4c8', .7), white(), black(), yellow()
    W, H = 3.4, 3.1
    box((W, 1.4, H), wall, (0, .7, H / 2), .03)
    for i in range(34):                         # ribbed metal
        tube([(-W / 2 + (i + .5) * W / 34, -.01, .75), (-W / 2 + (i + .5) * W / 34, -.01, H - .5)], .022, wall, n=10, sub=1)
    box((W + .16, 1.6, .16), bk, (0, .7, H + .04), .03)
    box((W + .06, .1, .5), yl, (0, -.04, H - .3), .03)
    t = text('WAREHOUSE', 'C:/Windows/Fonts/ariblk.ttf', .36, .02, black(.4), (0, -.1, H - .3), .004)
    fit(t, W * .8)
    # a door, half up, with cartons in the light behind it
    box((1.9, .12, 1.66), bk, (-.45, -.03, 1.47), .02)
    box((1.74, .08, 1.52), mat('#ffdf9a', .6, emit=.55), (-.45, -.07, 1.44), 0)
    r = random.Random(5)
    for x, z, w, h, c in ((-1.05, .7, .44, .4, KRAFT), (-.6, .7, .42, .5, KRAFT), (-1.0, 1.1, .36, .3, BONE), (-.14, .7, .46, .36, YEL), (-.16, 1.06, .38, .32, KRAFT), (-.58, 1.2, .36, .28, '#2a2a2e')):
        box((w, .06, h), board(c), (x, -.12, z + h / 2), .02)
        box((w * .16, .01, h * .3), mat('#e2c79c' if c != KRAFT else YEL, .4), (x, -.155, z + h * .85), 0)
        box((w * .4, .01, h * .24), mat('#fffdf6', .6), (x + w * .16, -.155, z + h * .34), 0)
    for i in range(5):
        box((1.76, .07, .12), mat('#b9bdc4', .35, metal=.6), (-.45, -.15, 2.14 - i * .125), .02)
    box((1.76, .08, .05), bk, (-.45, -.155, 1.56), .01)
    # lamp over the door
    e = empty((1.15, -.3, 2.3))
    tube([(0, .3, .1), (0, .1, .16), (0, 0, .06)], .02, bk, e, n=10)
    lathe(curve_profile([(.0, .06), (.07, .05), (.17, -.06), (.2, -.12)], 5), bk, (0, 0, 0), e, 32)
    ball((0, 0, -.1), (.13, .13, .07), mat('#ffe9a8', .2, emit=6), e, seg=24)
    # the wall below the dock
    box((W + .02, .2, .62), mat('#8f8c85', .85, bump=.2, scale=14), (0, -.1, .31), .02)
    stripes(W - .06, .13, .012, bk, (0, -.205, .52), n=13)
    studio((0, 0, 1.4), 2.3)
    camera((0, 0, 1.62), 3.8, az=0, el=6, dist=30, persp=False)
    put('depot', 840, 830)


if wanted('depot'):
    depot()
if wanted('dock'):
    reset()
    yl, bk = yellow(), black()
    box((1.9, 1.0, .5), mat('#a5a299', .85, bump=.2, scale=14), (0, 0, .25), .02)
    stripes(1.88, .13, .012, bk, (0, -.505, .4), n=9)
    box((1.92, 1.02, .05), yl, (0, 0, .51), .012)
    for i in range(12):                         # a bed of rollers
        tube([(-.84 + i * .153, -.4, .6), (-.84 + i * .153, .4, .6)], .05, steel(), n=20, sub=1)
        ball((-.84 + i * .153, -.45, .6), (.03, .02, .03), bk, seg=16)
    for y in (-.45, .45):
        box((1.88, .05, .1), yl if y < 0 else bk, (0, y, .57), .01)
    for x in (-.5, .5):
        box((.16, .12, .34), bk, (x, -.52, .19), .03)
    studio((0, 0, .4), 1.2)
    camera((0, 0, .3), 2.05, az=0, el=6, dist=30, persp=False)
    put('dock', 460, 190)
