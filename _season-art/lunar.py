"""Lunar New Year: lanterns, plum blossom, the dragon in parts that the page bends along a path, the lion, the town, the river
and the coins of the twelve animals. Patterns (brocade, gold leaf) are drawn first with ordinary Python (Pillow) into $SEASON_OUT/lunar-masks,
which this file starts by itself when they are missing."""
import math, os, random, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FONTS = 'C:/Windows/Fonts/'
SONG, HEI = FONTS + 'simsun.ttc', FONTS + 'msyhbd.ttc'
ANIMALS = dict(rat='鼠', ox='牛', tiger='虎', rabbit='兔', dragon='龙', snake='蛇', horse='马', goat='羊', monkey='猴', rooster='鸡', dog='狗', pig='猪')
MASKS = (os.environ.get('SEASON_OUT') or os.path.join(HERE, '_out')) + '/lunar-masks'


# ---------- patterns, drawn flat with Pillow (python _season-art/lunar.py) ----------
def cloud(k=1.0):
    """An auspicious cloud as lines [(x, y), ...]: a curled head of three lobes and tails that run out to the sides."""
    def curl(cx, cy, r, a0, turns, way, shrink=.2):
        n = int(40 * turns)
        return [(cx + math.cos(a0 + way * math.tau * turns * i / n) * r * (1 - (1 - shrink) * i / n), cy + math.sin(a0 + way * math.tau * turns * i / n) * r * (1 - (1 - shrink) * i / n)) for i in range(n + 1)]
    L = []
    for s in (-1, 1):
        L.append([(0, -.30)] + [(s * x, y) for x, y in curl(.36, .1, .36, -2.3, 1.55, 1)])          # two big curls that meet
        L.append([(s * x, y) for x, y in [(.74, .02), (.9, -.06), (1.04, .06), (1.0, .22), (.86, .24), (.82, .14), (.9, .1)]])
        L.append([(s * x, y) for x, y in [(0, .46), (.4, .52), (.86, .44), (1.25, .36), (1.62, .42), (2.05, .36)]])
        L.append([(s * x, y) for x, y in [(.5, .64), (.9, .6), (1.3, .54), (1.55, .56)]])
    L.append([(-.2, -.36), (-.17, -.52), (0, -.6), (.17, -.52), (.2, -.36)])
    return [[(x * k, y * k) for x, y in l] for l in L]


def smooth(pts, sub=10):
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for q in range(sub):
            t = q / sub
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    return out + [pts[-1]]


def masks():
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    os.makedirs(MASKS, exist_ok=True)

    def stroke(d, pts, w, fill=255):
        pts = smooth(pts, 6) if len(pts) < 14 else pts
        d.line(pts, fill=fill, width=round(w), joint='curve')
        for x, y in (pts[0], pts[-1]):
            d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=fill)

    def put(d, ox, oy, k, w, W, H, lines=None):
        for l in lines or cloud(k):
            for dx in (-W, 0, W):
                for dy in (-H, 0, H):
                    stroke(d, [(ox + x + dx, oy + y + dy) for x, y in l], w)

    # gold leaf round a lantern: 2048 across is once round, 1024 down is top to bottom; the front is in the middle
    W, H = 2048, 1024
    for name, ch in (('lantern-fu', '福'), ('lantern-cloud', '')):
        m = Image.new('L', (W, H), 0)
        d = ImageDraw.Draw(m)
        for y0, s in ((150, 1), (H - 150, -1)):
            d.line((0, y0 - s * 30, W, y0 - s * 30), fill=255, width=9)
            n = 16
            for i in range(n):
                x = (i + .5) * W / n
                for r, w in ((56, 9), (30, 8)):
                    d.arc((x - r, y0 - r * 1.1, x + r, y0 + r * 1.1), 0 if s > 0 else 180, 180 if s > 0 else 360, fill=255, width=w)
                d.ellipse((x - 9, y0 + s * 6 - 9, x + 9, y0 + s * 6 + 9), fill=255)
                x = i * W / n
                d.polygon([(x - 12, y0 - s * 20), (x + 12, y0 - s * 20), (x, y0 + s * 58)], fill=255)
        if ch:
            q = Image.new('L', (700, 700), 0)                     # drawn square, then squeezed: the silk is wider than it is high
            dq = ImageDraw.Draw(q)
            dq.ellipse((14, 14, 686, 686), outline=255, width=20)
            dq.ellipse((48, 48, 652, 652), outline=255, width=8)
            dq.text((350, 356), ch, 255, ImageFont.truetype(HEI, 430), 'mm')
            q = q.resize((300, 600), Image.LANCZOS)
            for k in range(2):
                m.paste(q, (round(W * (.25 + .5 * k)) - 150, H // 2 - 300))
        else:
            for k in range(4):
                put(d, W * (.25 + .25 * k), H / 2, 122, 15, W, H * 9)
        m.filter(ImageFilter.GaussianBlur(1)).save(f'{MASKS}/{name}.png')

    # brocade for the film strip: woven clouds and coins in two weights (red channel: gold thread, green: raised damask)
    W, H = 1600, 400
    g, dm = Image.new('L', (W, H), 0), Image.new('L', (W, H), 0)
    dg, dd = ImageDraw.Draw(g), ImageDraw.Draw(dm)
    r = 50                                                        # interlocking coins, tone on tone
    for i in range(-1, W // r + 2):
        for j in range(-1, H // r + 2):
            if (i + j) % 2 == 0:
                dd.ellipse((i * r - r, j * r - r, i * r + r, j * r + r), outline=255, width=5)
    for x, y in ((200, 100), (1000, 100), (600, 300), (1400, 300)):
        for dr in (dd,):
            for dx in (-W, 0, W):
                for dy in (-H, 0, H):
                    dr.ellipse((x + dx - 190, y + dy - 82, x + dx + 190, y + dy + 82), fill=0)
        put(dg, x, y, 82, 6.5, W, H)
    Image.merge('RGB', (g, dm, g)).filter(ImageFilter.GaussianBlur(.8)).save(f'{MASKS}/brocade.png')

    # rice paper with fibres and flecks of gold leaf, for the cards; it repeats
    N, r = 360, random.Random(6)
    p = Image.new('RGBA', (N * 2, N * 2), (150, 110, 60, 0))
    d = ImageDraw.Draw(p)
    for i in range(260):
        x, y, a, ln = r.uniform(0, 2 * N), r.uniform(0, 2 * N), r.uniform(0, 6.3), r.uniform(20, 110)
        q, c = [(x, y)], (r.choice(((140, 100, 60), (255, 250, 235))) + (r.randint(14, 44),))
        for _ in range(8):
            a += r.uniform(-.35, .35)
            x, y = x + math.cos(a) * ln / 8, y + math.sin(a) * ln / 8
            q.append((x, y))
        for dx in (-2 * N, 0, 2 * N):
            for dy in (-2 * N, 0, 2 * N):
                d.line([(u + dx, v + dy) for u, v in q], fill=c, width=r.choice((1, 1, 2)), joint='curve')
    for i in range(46):
        x, y, s, a0 = r.uniform(12, 2 * N - 12), r.uniform(12, 2 * N - 12), r.uniform(1.5, 6.5) ** 1.02, r.uniform(0, 6)
        q = [(x + math.cos(a0 + k * 1.05) * s * r.uniform(.5, 1.1), y + math.sin(a0 + k * 1.05) * s * r.uniform(.5, 1.1)) for k in range(6)]
        d.polygon(q, fill=(r.choice(((222, 168, 66), (240, 200, 110), (196, 138, 44)))) + (r.randint(120, 215),))
    os.makedirs(os.path.dirname(MASKS) + '/lunar', exist_ok=True)
    p.resize((N, N), Image.LANCZOS).save(os.path.dirname(MASKS) + '/lunar/paper.png')


def lay_hills(n):
    """Puts the five distances over each other, each one sinking into mist at its foot."""
    import numpy as np
    from PIL import Image
    out = None
    for layer in range(4, -1, -1):
        a = np.asarray(Image.open(f'{MASKS}/hills-{n}-{layer}.png').convert('RGBA')).astype(float) / 255
        h = a.shape[0]
        y = np.linspace(0, 1, h)[:, None]
        lo, hi = .97 - .05 * layer, .5 - .045 * layer         # gone at lo, all there at hi
        f = np.clip((lo - y) / (lo - hi), 0, 1)
        al = a[..., 3] * f * f * (3 - 2 * f) * (.95 - .04 * layer)
        if out is None:
            out = np.dstack([a[..., :3] * al[..., None], al])
        else:
            out = np.dstack([a[..., :3] * al[..., None] + out[..., :3] * (1 - al[..., None]), al + out[..., 3] * (1 - al)])
    rgb = out[..., :3] / np.maximum(out[..., 3:], 1e-4)
    Image.fromarray((np.dstack([rgb, out[..., 3]]).clip(0, 1) * 255).astype('uint8')).save(f'{os.path.dirname(MASKS)}/lunar/hills-{n}.png')


try:
    import bpy
except ImportError:
    lay_hills(sys.argv[2]) if sys.argv[1:2] == ['hills'] else masks()
    sys.exit()

from lib import *
if not os.path.exists(f'{MASKS}/brocade.png') or os.path.getmtime(f'{MASKS}/brocade.png') < os.path.getmtime(__file__) and not ARGS:
    env = {k: v for k, v in os.environ.items() if not k.startswith('PYTHON')}
    subprocess.run(['python', os.path.abspath(__file__)], check=True, env=env)
engine(96)
RED, DEEP, CINNABAR, GOLD, CREAM, JADE, PINK, INK = '#c1121f', '#7d0a14', '#e2401f', '#f4c55e', '#fbf0d9', '#2f8f74', '#f3a5b5', '#2b1a14'
gold = lambda r=.24, c=GOLD: mat(c, r, metal=1)
lacquer = lambda c=RED: mat(c, .22, coat=1)
silk = lambda c=RED, b=.12: mat(c, .5, sheen=.7, bump=b, scale=90)


# ---------- helpers ----------
def fuse(objs, keep=False):
    """Several objects in one mesh, each part keeping its material: made once, then placed many times with inst()."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    b, mats = bmesh.new(), []
    for o in objs:
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.transform(o.matrix_world)
        names = [s.material.original if s.material else None for s in ev.material_slots] or [None]
        idx = []
        for m in names:
            if m not in mats:
                mats.append(m)
            idx.append(mats.index(m))
        n0 = len(b.faces)
        b.from_mesh(me)
        b.faces.ensure_lookup_table()
        for f in b.faces[n0:]:
            f.material_index = idx[min(f.material_index, len(idx) - 1)]
        ev.to_mesh_clear()
    me = bpy.data.meshes.new('fused')
    b.to_mesh(me)
    b.free()
    for m in mats:
        me.materials.append(m)
    if not keep:
        for o in objs:
            bpy.data.objects.remove(o)
    return me


def inst(me, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, parent=None, matrix=None):
    o = bpy.data.objects.new('i', me)
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    if matrix is not None:
        o.matrix_local = matrix
    else:
        o.location = loc
        o.rotation_euler = [math.radians(a) for a in rot]
        o.scale = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    return o


def nodes(m):
    t = m.node_tree
    return t, t.nodes.new, t.links.new, next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')


def leaf(m, png, top=GOLD, channel=0, bump=.4, uv=True, scale=(1, 1, 1), emit_off=True, rough=.28):
    """Lays gold (or any colour) on a material where a mask picture is white."""
    m = m.copy()
    t, N, L, b = nodes(m)
    tex, sep = N('ShaderNodeTexImage'), N('ShaderNodeSeparateColor')
    tex.image = bpy.data.images.load(f'{MASKS}/{png}.png', check_existing=True)
    tex.image.colorspace_settings.name = 'Non-Color'
    co, mp = N('ShaderNodeTexCoord'), N('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale
    L(co.outputs['UV' if uv else 'Object'], mp.inputs[0])
    L(mp.outputs[0], tex.inputs[0])
    L(tex.outputs[0], sep.inputs[0])
    g = N('ShaderNodeBsdfPrincipled')
    g.inputs['Base Color'].default_value = (*lin(top), 1)
    g.inputs['Metallic'].default_value = 1
    g.inputs['Roughness'].default_value = rough
    u = N('ShaderNodeBump')
    u.inputs['Strength'].default_value = bump
    u.inputs['Distance'].default_value = .02
    L(sep.outputs[channel], u.inputs['Height'])
    L(u.outputs[0], g.inputs['Normal'])
    mx = N('ShaderNodeMixShader')
    L(sep.outputs[channel], mx.inputs[0])
    L(b.outputs[0], mx.inputs[1])
    L(g.outputs[0], mx.inputs[2])
    L(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
    return m


def inner_glow(m, mid, edge, power):
    """Light from inside, brightest where you look straight at the surface."""
    m = m.copy()
    t, N, L, b = nodes(m)
    lw, r = N('ShaderNodeLayerWeight'), N('ShaderNodeValToRGB')
    lw.inputs[0].default_value = .5
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*lin(mid), 1), (*lin(edge), 1)
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .02, .62
    L(lw.outputs['Facing'], r.inputs[0])
    L(r.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = power
    return m


def ringpts(r, z=0, n=48, ry=None):                 # a little more than once round, so the ends hide in each other
    return [(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * (ry or r), z) for i in range(n + 3)]


def torus(R, r, m, y=0, parent=None, n=96, k=16):
    """A round ring standing up, seen from the front."""
    return lathe([(R + math.cos(TAU * i / k) * r, math.sin(TAU * i / k) * r) for i in range(k + 1)], m, (0, y, 0), parent, n, (90, 0, 0))


def hoop(r, z, w, m, parent=None, n=48):
    return tube(ringpts(r, z, n), w, m, parent, n=10, sub=1, caps=False)


def skein(loc, h, m, parent=None, w=.09, n=54, seed=0):
    """A silk tassel: a knot, a bead and a skirt of threads."""
    r = random.Random(seed)
    e = empty(loc, parent=parent)
    ball((0, 0, -.03), (.045, .045, .04), gold(), e, seg=20)
    ball((0, 0, -.1), (.05, .05, .046), mat(JADE, .25, sss=.2, coat=1), e, seg=24)
    lathe([(.02, -.13), (.05, -.145), (.058, -.17), (.05, -.2), (.04, -.21)], gold(), parent=e, n=24)
    for i in range(n):
        a, k = r.uniform(0, TAU), math.sqrt(r.random())
        x, y = math.cos(a) * k, math.sin(a) * k
        tube([(x * .038, y * .038, -.2), (x * w * .8, y * w * .8, -.2 - h * .4), (x * w, y * w, -.2 - h * r.uniform(.93, 1.02))], [.011, .009, .007], m, e, n=6, sub=3)
    hoop(.05, -.245, .008, gold(), e, 20)
    return e


# ---------- lanterns ----------
def lantern(size, ribs, glow, tail, kind):
    rx, rz = size
    turn = 180 / ribs
    e = empty((0, 0, 0), (0, 0, turn))
    b = bmesh.new()
    uvl = b.loops.layers.uv.new('uv')
    nt, np = ribs * 8, 40
    p0 = math.asin(min(1, .2 / rx))
    V = [[None] * (nt + 1) for _ in range(np + 1)]
    for j in range(np + 1):
        ph = p0 + (math.pi - 2 * p0) * j / np
        for i in range(nt):
            th = TAU * i / nt
            full = abs(math.sin(ph)) ** (.72 if kind == 'long' else 1)
            r = rx * full * (1 + .05 * abs(math.sin(ribs / 2 * th)) ** .7 * math.sin(ph))
            V[j][i] = b.verts.new((r * math.cos(th), r * math.sin(th), rz * math.cos(ph)))
        V[j][nt] = V[j][0]
    for j in range(np):
        for i in range(nt):
            f = b.faces.new((V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]))
            for lp, (a, c) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                lp[uvl].uv = (a / nt + turn / 360, 1 - c / np)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('lantern')
    b.to_mesh(me)
    b.free()
    skin = inner_glow(mat('#b80d1a', .42, sheen=.4, bump=.1, scale=120), '#ff3a14', '#5a0008', glow)
    obj(me, leaf(skin, 'lantern-fu' if kind == 'fu' else 'lantern-cloud', bump=.25), parent=e)
    for i in range(ribs):
        th = TAU * i / ribs
        P = []
        for j in range(0, 13):
            ph = p0 + (math.pi - 2 * p0) * j / 12
            full = abs(math.sin(ph)) ** (.72 if kind == 'long' else 1)
            P.append((rx * full * 1.004 * math.cos(th), rx * full * 1.004 * math.sin(th), rz * math.cos(ph)))
        tube(P, .0065, gold(.3), e, n=8, sub=4)
    zt = rz * math.cos(p0)
    for s in (1, -1):
        c = empty((0, 0, s * zt), (0 if s > 0 else 180, 0, 0), e)
        lathe(curve_profile([(.0, .1), (.13, .1), (.15, .085), (.15, .055), (.19, .045), (.215, .02), (.21, -.012), (.17, -.02)], 4), gold(), parent=c)
        lathe([(.151, .058), (.156, .062), (.156, .08), (.151, .084)], lacquer(DEEP), parent=c)
        for i in range(24):
            a = TAU * i / 24
            ball((math.cos(a) * .213, math.sin(a) * .213, .01), .012, gold(.18), c, seg=10)
    tube([(math.cos(a) * .035, 0, zt + .13 + math.sin(a) * .04) for a in [TAU * i / 16 for i in range(17)]], .009, gold(), e, n=8, sub=2, caps=False)
    skein((0, 0, -zt - .1), tail, mat('#c8101c', .55, sheen=.8), e)
    for a in range(0, 360, 90):
        x, y = math.cos(math.radians(a + 45)) * .17, math.sin(math.radians(a + 45)) * .17
        ball((x, y, -zt - .07), .016, gold(), e, seg=12)
        tube([(x, y, -zt - .08), (x, y, -zt - .3)], .006, mat(CREAM, .5), e, n=6)
        ball((x, y, -zt - .31), .015, mat(JADE, .25, coat=1), e, seg=12)


for n, size, ribs, tail, kind, view in (('lantern-a', (.56, .47), 16, .46, 'fu', (-.29, 1.36, 2.0)), ('lantern-b', (.47, .42), 14, .34, 'cloud', (-.22, 1.16, 1.7)), ('lantern-c', (.36, .56), 12, .36, 'long', (-.25, .94, 2.0))):
    if wanted(n):
        reset()
        lantern(size, ribs, .42, tail, kind)
        studio((0, 0, 0), 1.0, amb=.8)
        z, w, h = view
        camera((0, 0, z), w, az=0, el=3)
        render('lunar/' + n, 300, round(300 * h / w))


# ---------- the cord they hang on: three red strands and a gold one, it repeats ----------
if wanted('cord'):
    reset()
    L = 1.2
    for k in range(4):
        P = [(x, math.cos(TAU * (x / .4) + k * TAU / 4) * .055, math.sin(TAU * (x / .4) + k * TAU / 4) * .055) for x in [-.4 + i * .02 for i in range(int(2.0 / .02) + 1)]]
        tube(P, .046 if k else .03, silk('#b80f1b', .5) if k else gold(.3), n=12, sub=1)
    studio((L / 2, 0, 0), .8)
    camera((L / 2, 0, 0), L, az=0, el=0)
    render('lunar/cord', 480, 88)


# ---------- coins: one for each animal, and the little cash with a square hole ----------
def bronze(c='#f2c364', low='#6b3d12', r=.34):
    """Old gold: dark in the hollows, worn bright on the edges."""
    m = mat(c, r, metal=1, bump=.18, scale=26).copy()
    t, N, L, b = nodes(m)
    ao, rm, mx = N('ShaderNodeAmbientOcclusion'), N('ShaderNodeValToRGB'), None
    ao.inputs['Distance'].default_value = .11
    rm.color_ramp.elements[0].position, rm.color_ramp.elements[1].position = .32, .86
    rm.color_ramp.elements[0].color, rm.color_ramp.elements[1].color = (*lin(low), 1), (*lin(c), 1)
    L(ao.outputs['AO'], rm.inputs[0])
    L(rm.outputs[0], b.inputs['Base Color'])
    return m


def fret(m, e, r0, r1, n, w):
    """A ring of square spirals."""
    P = [(0, 0), (0, 1), (.86, 1), (.86, .22), (.3, .22), (.3, .68), (.58, .68)]
    for i in range(n):
        for (a, b), (c, d) in zip(P, P[1:]):
            pts = []
            for k in range(5):
                u, v = a + (c - a) * k / 4, b + (d - b) * k / 4
                th = TAU * (i + u) / n
                rr = r0 + (r1 - r0) * v
                pts.append((math.sin(th) * rr, -.105, math.cos(th) * rr))
            tube(pts, w, m, e, n=8, sub=1)


def coin(ch, small=False):
    e = empty((0, 0, 0), (0, 0, -17))
    m = bronze()
    R = 1
    if small:
        ring = [(math.cos(TAU * i / 96) * .93, math.sin(TAU * i / 96) * .93) for i in range(96)]
        b = bmesh.new()
        for y in (-1, 1):
            o = [b.verts.new((x, y * .06, z)) for x, z in ring]
            q = [b.verts.new((x, y * .06, z)) for x, z in [(-.26, -.26), (.26, -.26), (.26, .26), (-.26, .26)]]
            es = [b.edges.new((o[i], o[(i + 1) % 96])) for i in range(96)] + [b.edges.new((q[i], q[(i + 1) % 4])) for i in range(4)]
            bmesh.ops.triangle_fill(b, use_beauty=True, use_dissolve=False, edges=es)
        me = bpy.data.meshes.new('c')
        b.to_mesh(me)
        b.free()
        obj(me, m, False, e)
        s = .28
        for a, c in (((-s, -s), (s, -s)), ((s, -s), (s, s)), ((s, s), (-s, s)), ((-s, s), (-s, -s))):
            tube([(a[0], 0, a[1]), (c[0], 0, c[1])], .075, m, e, n=12)
        torus(.93, .11, m, 0, e)
        for ch2, x, z in (('福', 0, .6), ('寿', 0, -.6), ('禄', .6, 0), ('喜', -.6, 0)):
            text(ch2, HEI, .5, .06, m, (x, -.075, z), .012, e)
        return
    lathe([(0, -.07), (.86, -.07), (.9, -.1), (.93, -.13), (.985, -.13), (1.0, -.1), (1.0, .1), (.985, .13), (.93, .13), (.9, .1), (0, .07)], m, parent=e, n=160, rot=(90, 0, 0))
    for i in range(64):
        a = TAU * i / 64
        ball((math.cos(a) * .865, -.095, math.sin(a) * .865), .02, m, e, seg=12)
    fret(m, e, .665, .8, 26, .0125)
    torus(.62, .022, m, -.09, e)
    t = text(ch, SONG, .92, .1, m, (0, -.12, 0), .018, e, align='LEFT', valign='BOTTOM_BASELINE')
    t.data.offset = .022
    bpy.context.view_layer.update()
    bb = [Vector(v) for v in t.bound_box]                       # centre what is drawn, not the font's square
    x0, x1, y0, y1 = min(v.x for v in bb), max(v.x for v in bb), min(v.y for v in bb), max(v.y for v in bb)
    k = .9 / max(x1 - x0, y1 - y0)
    t.scale = (k, k, 1)
    t.location = (-(x0 + x1) / 2 * k, -.12, -(y0 + y1) / 2 * k)


for name, ch in [*ANIMALS.items(), ('cash', None)]:
    n = f'coin-{name}'
    if wanted(n) or 'coins' in ARGS:
        reset()
        coin(ch, ch is None)
        studio((0, 0, 0), 1.35, key=(1, .95, .86), power=1.25)
        world(strength=1.25, top='#fff6e2', low='#7a4a28')
        camera((0, 0, 0), 2.22, az=0, el=7)
        render('lunar/' + n, 440 if ch else 120, 440 if ch else 120)


# ---------- plum blossom ----------
def by_distance(stops, rough=.55, sss=.25, scale=1.0):
    """A colour that changes with the distance from the thing's own middle."""
    m = mat(stops[0][1], rough, sss=sss, sheen=.3).copy()
    t, N, L, b = nodes(m)
    co, ln, r = N('ShaderNodeTexCoord'), N('ShaderNodeVectorMath'), N('ShaderNodeValToRGB')
    ln.operation = 'LENGTH'
    L(co.outputs['Object'], ln.inputs[0])
    mu = N('ShaderNodeMath')
    mu.operation = 'MULTIPLY'
    mu.inputs[1].default_value = scale
    L(ln.outputs['Value'], mu.inputs[0])
    L(mu.outputs[0], r.inputs[0])
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for q, (at, c) in zip(e, stops):
        q.position, q.color = at, (*lin(c), 1)
    L(r.outputs[0], b.inputs['Base Color'])
    return m


def petal(m, L=1.0, W=.92, cup=.35, curl=.12, seed=0):
    """One round petal growing along +x from the origin, cupped up, with a soft wavy edge."""
    r = random.Random(seed)
    b = bmesh.new()
    nu, nv = 14, 12
    ph = r.uniform(0, 6)
    rows = []
    for i in range(nu + 1):
        u = 1 - (1 - i / nu) ** 1.7
        g = min(1, u / .56)
        w = W * .5 * ((.13 + .87 * g * g * (3 - 2 * g)) if u < .56 else math.sqrt(max(0, 1 - ((u - .56) / .44) ** 2)))
        row = []
        for j in range(nv + 1):
            v = -1 + 2 * j / nv
            x = L * u - .06 * L * (v * v) * u
            z = cup * (u ** 1.7) * L * .55 + cup * .55 * (v * v) * w + curl * .4 * math.sin(v * 5 + ph) * u * u * .12 - curl * max(0, u - .75) * L
            row.append(b.verts.new((x, v * w, z)))
        rows.append(row)
    for a, c in zip(rows, rows[1:]):
        for j in range(nv):
            b.faces.new((a[j], c[j], c[j + 1], a[j + 1]))
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    me = bpy.data.meshes.new('petal')
    b.to_mesh(me)
    b.free()
    o = obj(me, m)
    s = o.modifiers.new('s', 'SOLIDIFY')
    s.thickness = .018
    o.modifiers.new('u', 'SUBSURF').render_levels = 1
    return o


def blossom(open_=1.0, seed=0):
    """Five petals over five more, a ruff of stamens. Radius about 1, looking up +z."""
    r = random.Random(seed)
    pm = by_distance([(0, '#b81c46'), (.2, '#e2587d'), (.5, '#f7adc0'), (.85, '#fde3e8'), (1, '#fff3f3')])
    P = []
    for ring, (n, L, lift) in enumerate(((5, 1.0, 14), (5, .78, 34))):
        for i in range(n):
            a = 360 / n * i + ring * 36 + r.uniform(-5, 5)
            o = petal(pm, L * r.uniform(.94, 1.05), .98 * L, .42, .16, seed * 9 + i)
            o.rotation_euler = Euler((math.radians(r.uniform(-9, 9)), -math.radians(lift + (1 - open_) * 42 + r.uniform(-5, 5)), 0)).to_matrix().to_euler()
            o.matrix_world = Matrix.Rotation(math.radians(a), 4, 'Z') @ o.rotation_euler.to_matrix().to_4x4()
            P.append(o)
    st, an = mat('#ffe6c4', .5, sss=.2), mat('#f0b429', .5)
    for i in range(22):
        a, t = r.uniform(0, TAU), r.uniform(.12, .5)
        L = r.uniform(.42, .62)
        tip = (math.cos(a) * L * math.sin(t * 1.5), math.sin(a) * L * math.sin(t * 1.5), L * math.cos(t * 1.5) * .9 + .06)
        P.append(tube([(0, 0, .03), (tip[0] * .4, tip[1] * .4, tip[2] * .6), tip], .011, st, n=6, sub=2))
        P.append(ball(tip, .032, an, seg=10))
    P.append(ball((0, 0, .06), .07, mat('#c8d08a', .5), seg=12))
    for i in range(5):
        a = TAU * i / 5 + .3
        P.append(ball((math.cos(a) * .14, math.sin(a) * .14, -.05), (.13, .1, .05), mat('#7c1a2c', .5), rot=(0, 0, math.degrees(a)), seg=14))
    return fuse(P)


def bud(seed=0):
    r = random.Random(seed)
    P = [ball((0, 0, .3), (.3, .3, .32), by_distance([(0, '#b81c46'), (.35, '#d63f69'), (.7, '#f08fa9')], .5), seg=20)]
    for i in range(5):
        a = TAU * i / 5
        P.append(ball((math.cos(a) * .16, math.sin(a) * .16, .1), (.12, .1, .17), mat('#7c1a2c', .5), rot=(0, 25, math.degrees(a)), seg=12))
    P.append(tube([(0, 0, -.25), (0, 0, .05)], .05, mat('#6b3a30', .8), n=8))
    return fuse(P)


def branch(limbs, seed, name, view, size):
    """limbs: [(points, thick, thin, how many twigs)]; blossoms sit on the thin wood."""
    reset()
    r = random.Random(seed)
    bark = mat('#2f1c1a', .85, bump=1.0, scale=16, mix='#6d4c40', mixscale=5, detail=8)
    kinds = [blossom(o, s) for o, s in ((1, 1), (.8, 2), (.95, 3), (.55, 4))]
    small = [bud(1), bud(2)]
    spots = []

    def wood(P, a, z, sub=6):
        n = len(P)
        o = tube([(x + r.uniform(-.02, .02), y, zz + r.uniform(-.02, .02)) for x, y, zz in P], [a + (z - a) * (i / (n - 1)) ** .8 for i in range(n)], bark, n=16, sub=sub)
        return rough_up(o, a * .55 + .008, .13, 2, sub=1 if a > .04 else 0)
    for P, a, z, twigs, reach in limbs:
        wood(P, a, z)
        for k in range(int(len(P) * 1.3)):                       # knots
            i = r.randrange(len(P) - 1)
            f = r.random()
            q = Vector(P[i]).lerp(Vector(P[i + 1]), f)
            th = a + (z - a) * ((i + f) / (len(P) - 1)) ** .8
            if th > .035:
                rough_up(ball(q + Vector((0, -th * .3, th * r.choice((-.7, .7)))), th * r.uniform(.5, .8), bark, seg=16), th * .4, .07)
        for k in range(twigs):
            t = (k + r.uniform(.1, .9)) / twigs * (len(P) - 1.05)
            i, f = int(t), t - int(t)
            p, d = Vector(P[i]).lerp(Vector(P[i + 1]), f), (Vector(P[i + 1]) - Vector(P[i])).normalized()
            s = 1 if k % 2 else -1
            L = r.uniform(.45, 1) * reach
            ang = s * r.uniform(28, 68)
            Q = [p]
            for _ in range(4):
                d = Vector((d.x * math.cos(math.radians(ang)) - d.z * math.sin(math.radians(ang)), d.y * .6 + r.uniform(-.25, .1), d.x * math.sin(math.radians(ang)) + d.z * math.cos(math.radians(ang)))).normalized()
                ang = r.uniform(-24, 24)
                Q.append(Q[-1] + d * L / 4)
            wood([tuple(q) for q in Q], .02, .009, 4)
            for j in range(1, 5):
                if r.random() < .82:
                    spots.append((Q[j], (Q[j] - Q[j - 1]).normalized(), j == 4))
        for i in range(1, len(P)):
            if a + (z - a) * i / len(P) < .05 and r.random() < .7:
                spots.append((Vector(P[i]), Vector((r.uniform(-1, 1), -1, r.uniform(-.4, 1))).normalized(), False))
    for p, d, end in spots:
        if r.random() < (.22 if not end else .4):
            v = (d + Vector((r.uniform(-.5, .5), -.4, r.uniform(-.2, .6)))).normalized()
            inst(r.choice(small), matrix=Matrix.Translation(p + v * .03) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(r.uniform(.12, .17), 4))
        else:
            v = Vector((r.uniform(-.75, .75), -1, r.uniform(-.45, .85))).normalized()
            inst(r.choice(kinds), matrix=Matrix.Translation(p + v * .045) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z') @ Matrix.Scale(r.uniform(.12, .175), 4))
    (cx, cz), w, rr = view
    studio((cx, 0, cz), rr, key=(1, .95, .9), amb=.7)
    camera((cx, 0, cz), w, az=0, el=2)
    render('lunar/' + name, *size)


if wanted('branch-l'):      # from the left edge: one arm along the top, one hanging beside the words
    branch([([(-.35, .15, 3.02), (0, .08, 3.1), (.28, 0, 3.32), (.7, -.05, 3.5), (1.05, -.05, 3.4), (1.4, 0, 3.56), (1.72, 0, 3.46), (1.98, 0, 3.54)], .13, .014, 11, .42),
            ([(.2, 0, 3.26), (.42, -.08, 2.86), (.3, -.08, 2.42), (.5, -.08, 1.98), (.38, -.05, 1.5), (.52, -.05, 1.05), (.44, 0, .62)], .075, .012, 14, .46),
            ([(-.2, 0, 2.2), (.1, -.05, 2.0), (.16, -.05, 1.6), (.3, -.1, 1.3)], .045, .01, 4, .4)], 4, 'branch-l', ((1.25, 2.04), 2.5, 1.9), (760, 1240))
if wanted('branch-r'):      # from the right edge, above and beside the video
    branch([([(2.85, .15, 3.3), (2.5, .08, 3.42), (2.2, 0, 3.62), (1.78, -.05, 3.54), (1.35, -.05, 3.74), (.9, 0, 3.64), (.5, 0, 3.76)], .13, .014, 11, .42),
            ([(2.28, 0, 3.58), (2.06, -.08, 3.15), (2.24, -.08, 2.7), (2.02, -.08, 2.25), (2.2, -.05, 1.75), (2.0, -.05, 1.25), (2.12, 0, .75)], .075, .012, 14, .44)], 9, 'branch-r', ((1.25, 2.04), 2.5, 1.9), (760, 1240))

if wanted('petal'):
    for f in range(16):
        reset()
        o = petal(by_distance([(0, '#d8496f'), (.35, '#f39ab1'), (.8, '#fbd3dc'), (1, '#fff0f1')], .5, .4), 1, .95, .5, .2, 3)
        a = empty((0, 0, 0), (24, 360 * f / 16, 18))
        o.parent = a
        o.location = (-.5, 0, -.12)
        studio((0, 0, 0), .75, amb=.8)
        camera((0, 0, 0), 1.3, az=0, el=12)
        render('lunar/petal', 96, 96, f)


# ---------- the dragon, in parts: a length of body that repeats, a head that moves, a leg, a tail, the pearl ----------
FLAME = [(0, '#8f0d16'), (.3, '#c41a1c'), (.52, '#ee5a1c'), (.78, '#fba32c'), (1, '#ffe08a')]
HIDE = dict(rough=.3, coat=.8, sss=.05)


def dscale():
    """One scale lying in the xy plane, its free end toward -x: a gold rim round a red shield with a ridge."""
    g, d, hi = gold(.26), mat('#b30d19', **HIDE), mat('#dc2a20', **HIDE)
    return fuse([ball((0, 0, 0), (.185, .155, .03), g, seg=28), ball((.016, 0, .012), (.158, .128, .036), d, seg=28), ball((-.03, 0, .026), (.085, .07, .03), hi, seg=20)])


def on_body(x, phi, R, tilt=13, k=1.0, top=1.0):
    """A place on a body that runs along x: phi degrees from the ridge toward us."""
    a = math.radians(phi)
    n = Vector((0, -math.sin(a), math.cos(a)))
    m = Matrix((Vector((1, 0, 0)), n.cross(Vector((1, 0, 0))), n)).transposed().to_4x4()
    return Matrix.Translation((x, n.y * R, n.z * R * top)) @ m @ Matrix.Rotation(math.radians(tilt), 4, 'Y') @ Matrix.Scale(k, 4)


def lock(base, d, L, w, m, parent=None, bend=0, wave=0, flat=.42, curl=0):
    """A lock of mane: a flat flame that swings. bend lifts it, curl rolls the tip."""
    p, d = Vector(base), Vector(d).normalized()
    side = d.cross(Vector((0, 1, 0))).normalized()
    P = [p]
    a = 0
    for i in range(1, 7):
        a += bend / 6 + curl * (i / 6) ** 2 / 3 + wave * math.cos(i * .9) / 6
        q = Quaternion(Vector((0, 1, 0)), a)
        P.append(P[-1] + (q @ d) * L / 6)
    return tube([tuple(v) for v in P], [w * k for k in (.8, 1, .98, .82, .58, .3, .04)], m, parent, n=12, sub=4, flat=flat)


def dragon_body():
    reset()
    L, C, R = 2.4, .2, .5
    sc = dscale()
    for i in range(-5, int(L / C) + 6):
        for row, phi in enumerate(range(-62, 128, 21)):
            inst(sc, matrix=on_body((i + (row % 2) * .5) * C, phi, R - .012, 12, 1.0 - .08 * (abs(phi - 40) > 60)))
        belly = mat('#ffe0a0', .4, sss=.2, coat=.5)
        P = [(i * C + .02 * math.cos(k * .4), -math.sin(math.radians(q)) * R * .95, math.cos(math.radians(q)) * R * .95) for k, q in enumerate(range(112, 250, 12))]
        tube(P, .108, belly, n=14, sub=3)
    ball((L / 2, 0, 0), (L * 2, R * .9, R * .9), mat('#6d0a12', .5), seg=48)
    fr = by_distance([(0, '#1d6f5c'), (.3, '#35a184'), (.62, '#e8c65a'), (1, '#ffe9a6')], .4, .15, 1.9)
    fl = by_distance([(0, '#c41a1c'), (.4, '#f0641e'), (.75, '#fdb236'), (1, '#ffe08a')], .4, .15, 1.75)
    for q, (ln, w, m) in enumerate(((.56, .1, fl), (.34, .085, fr))):
        o = lock((0, 0, 0), (-.12, 0, 1), ln, w, m, bend=-.25, curl=-1.0, flat=.4)
        me = fuse([o])
        for i in range(-3, 13):
            x = (i + q * .5) * .3
            if -1 < x < L + 1:
                inst(me, (x, .02 * q, R * .93))
    for i in range(-10, int(L / .1) + 10):
        ball((i * .1, -R * .93, -.2), .03, gold(.2), seg=12)
    studio((L / 2, 0, 0), 3.2, amb=.85)
    camera((L / 2, 0, .13), L, az=0, el=0, persp=False)
    render('lunar/dragon-body', 720, 480)


from mathutils import Quaternion


def dragon_head(t):
    reset()
    w = TAU * t
    s = lambda k=0: math.sin(w + k)
    e = empty((0, 0, 0), (0, 3 * s(.4), -38))
    red, deep = mat('#c4121e', **HIDE), mat('#8f0a16', **HIDE)
    g, bone = gold(.24), mat('#fff6e0', .3, sss=.2, coat=.6)
    fl = by_distance(FLAME, .42, .12, .56)
    # skull, brow, muzzle
    blend([ball((-.05, 0, .06), (.46, .42, .4), None, e), ball((.3, 0, .02), (.36, .34, .27), None, e), ball((.62, 0, -.01), (.3, .31, .21), None, e), ball((.86, 0, .04), (.23, .31, .2), None, e),
           ball((.93, -.15, .17), (.14, .14, .12), None, e), ball((.93, .15, .17), (.14, .14, .12), None, e), ball((.18, -.24, .28), (.24, .15, .14), None, e), ball((.18, .24, .28), (.24, .15, .14), None, e),
           ball((.02, -.33, -.12), (.24, .16, .2), None, e), ball((.02, .33, -.12), (.24, .16, .2), None, e)], .022, red, 7)
    for y in (-1, 1):
        ball((1.035, y * .155, .195), (.052, .066, .052), mat('#3a0509', .5), e, (0, -25, y * -20))
        tube([(.975 + .085 * math.cos(a), y * .16 + .082 * math.sin(a), .25 - .075 * math.cos(a)) for a in [TAU * i / 16 for i in range(19)]], .024, g, e, n=10, sub=2, caps=False)
        # upper lip, curling up at the back into a smile
        tube([(1.08, y * .06, -.05), (1.02, y * .23, -.08), (.8, y * .32, -.13), (.5, y * .35, -.14), (.22, y * .42, -.11), (.0, y * .48, .02), (-.05, y * .47, .14)], [.035, .04, .04, .038, .036, .032, .014], g, e, n=12)
    for i in range(5):                                            # a ridge of gold studs down the nose
        ball((.36 + i * .11, 0, .3 - i * .022), (.06, .055 - i * .003, .04), g, e, seg=20)
    ball((.16, 0, .43), (.085, .085, .06), mat('#2f9f82', .12, sss=.3, coat=1), e)
    lathe([(.085, 0), (.115, 0), (.115, .04), (.09, .05)], g, (.16, 0, .38), e, 32, (0, 12, 0))
    # the open mouth
    j = empty((.02, 0, -.13), (0, 19 + 7 * s(-.6), 0), e)
    blend([ball((.0, 0, -.1), (.3, .33, .13), None, j), ball((.35, 0, -.12), (.32, .26, .1), None, j), ball((.66, 0, -.1), (.2, .21, .09), None, j)], .022, red, 6)
    ball((.32, 0, -.045), (.5, .23, .05), mat('#5a0610', .5, coat=.5), j)
    tube([(.05, 0, .0), (.35, 0, .035), (.62, 0, .02 + .03 * s(.5)), (.84, 0, .06 + .06 * s(.5))], [.11, .12, .1, .05], mat('#f0688a', .35, sss=.4, coat=.6), j, flat=.4)
    tube([(.0, -.33, -.02), (.35, -.27, -.02), (.66, -.21, -.01), (.84, -.09, 0), (.86, 0, 0), (.84, .09, 0), (.66, .21, -.01), (.35, .27, -.02), (0, .33, -.02)], .036, g, j, n=12)
    ball((.3, 0, -.02), (.62, .27, .1), mat('#4a0509', .6), e)
    for y in (-1, 1):
        for i, x in enumerate((.98, .84, .7, .56, .42)):
            k = 1.5 if i == 1 else .85
            tube([(x, y * (.17 + .035 * i), -.1), (x + .01, y * (.18 + .035 * i), -.1 - .07 * k), (x + .035, y * (.175 + .035 * i), -.1 - .13 * k)], [.036, .03, .008], bone, e, n=10, sub=3)
        for i, x in enumerate((.76, .62, .48, .34)):
            k = 1.4 if i == 0 else .8
            tube([(x, y * (.13 + .035 * i), .0), (x + .01, y * (.135 + .035 * i), .06 * k), (x + .03, y * (.13 + .035 * i), .12 * k)], [.032, .026, .007], bone, j, n=10, sub=3)
    # eyes: big, bright and kind
    shut = max(0, 1 - abs(((t - .62 + .5) % 1) - .5) / .075)
    for y in (-1, 1):
        h = empty((.36, y * .255, .27), (0, 0, y * 20), e, 1.17)
        ball((0, 0, 0), .175, mat('#fffaf0', .12, sss=.15, coat=1), h, seg=48)
        ball((.075, 0, -.004), (.112, .118, .122), mat('#f2a21c', .15, coat=1), h, seg=40)
        ball((.118, 0, -.004), (.078, .078, .092), mat('#160806', .05, coat=1), h, seg=32)
        if shut < .5:
            ball((.178, -.035, .048), .026, mat('#ffffff', .1, emit=2), h, seg=14)
            ball((.185, .03, -.035), .012, mat('#ffffff', .1, emit=1.4), h, seg=12)
        # lids: half shells that roll shut
        for up in (1, -1):
            half = lathe([(math.cos(a) * .19, math.sin(a) * .19) for a in [math.radians(k * 7.5) for k in range(13)]], deep if up > 0 else red, parent=h, n=40)
            half.rotation_euler = (0, math.radians((-38 + 74 * shut) if up > 0 else (180 + 48 - 34 * shut)), 0)
        tube([(math.cos(a) * .02 + .02, math.sin(a) * .196, math.cos(a) * .196) for a in [TAU * i / 28 for i in range(31)]], .022, g, h, n=10, sub=2, caps=False)
        for i, (dx, dz, L) in enumerate(((.16, .15, .34), (.04, .2, .5), (-.1, .19, .56))):          # brows like little flames
            lock((dx + .24, y * (.29 + .02 * i), .33 + dz), (-.5 - .3 * i, y * .35, .9 - .25 * i), L, .07, by_distance([(0, '#f7a823'), (.45, '#ffd25a'), (1, '#fff1b8')], .35, .15, .8), e, bend=-.3, curl=-1.6, wave=.14 * s(i * .8 + y))
        # antlers
        an = mat('#f0c878', .38, sss=.12, coat=.4, bump=.25, scale=30, mix='#b97f34', mixscale=3)
        a = empty((-.14, y * .2, .4), (y * -16, -24, 0), e)
        tube([(0, 0, -.06), (-.05, 0, .2), (-.02, 0, .46), (.1, 0, .7), (.12, 0, .86)], [.085, .07, .058, .045, .018], an, a, n=16)
        tube([(-.04, 0, .3), (.12, 0, .4), (.2, 0, .54)], [.05, .04, .014], an, a, n=14)
        tube([(-.02, 0, .46), (-.16, 0, .58), (-.2, 0, .74)], [.05, .04, .014], an, a, n=14)
        for q in range(3):
            hp = a and hoop(.088 - .004 * q, .01 + q * .035, .014, g, a, 24)
        # ears and the frill behind the jaw
        er = empty((-.22, y * .4, .16), (y * 28, -32 + 7 * s(1.4 + y), y * 34), e)
        ball((-.2, 0, .04), (.24, .05, .11), red, er)
        ball((-.18, y * .03, .04), (.18, .035, .07), mat('#ffb3a0', .5, sss=.3), er)
        for i in range(4):
            lock((-.1 - .02 * i, y * .42, -.02 - i * .1), (-.7, y * .75, .35 - .4 * i), .42 - .03 * i, .075, by_distance([(0, '#1d6f5c'), (.35, '#2f9f82'), (.7, '#8fd0a0'), (1, '#f4e6a0')], .4, .15, .78), e, bend=.1, curl=.5, wave=.12 * s(i * .7))
    # mane and beard
    r = random.Random(3)
    for ring, (x, rad, n, L) in enumerate(((-.2, .4, 17, .75), (-.36, .4, 19, .95), (-.5, .33, 15, 1.05))):
        for i in range(n):
            a = math.radians(-165 + 330 * (i + .5 * (ring % 2)) / (n - 1))
            sy, cz = math.sin(a), math.cos(a)
            lock((x, sy * rad, cz * rad + .04), (-1.05 + .15 * ring * -1, sy * .8, cz * .8 + .12), L * r.uniform(.85, 1.1), .115, fl, e, bend=r.uniform(-.25, .25), curl=r.uniform(-1.3, 1.3), wave=.3 * s(ring * .9 + i * 1.3), flat=.5)
    for i, y in enumerate((-.16, -.08, 0, .08, .16)):
        lock((.32 + .06 * (2 - abs(i - 2)), y, -.17), (-.35, y * 1.2, -1), .52 + .1 * (2 - abs(i - 2)), .075, by_distance([(0, '#ee5a1c'), (.5, '#fba32c'), (1, '#ffe9a6')], .42, .12, .62), j, bend=.25, curl=.9, wave=.26 * s(i * .8 + 2))


if wanted('dragon-body'):
    dragon_body()
if wanted('dragon-head'):
    N = 16
    for f in range(0, N, 5 if QUICK else 1):
        dragon_head(f / N)
        studio((0, 0, .1), 1.6, amb=.8)
        camera((-.12, 0, .16), 3.1, az=0, el=5)
        render('lunar/dragon-head', 520, 420, f)


def dragon_leg():
    reset()
    red, g = mat('#c4121e', **HIDE), gold(.24)
    fl = by_distance(FLAME, .42, .12, .95)
    blend([ball((0, 0, .02), (.27, .24, .27)), tube([(0, 0, 0), (-.13, 0, -.2), (-.1, 0, -.42)], [.25, .22, .15], None), tube([(-.1, 0, -.42), (.1, 0, -.56), (.3, 0, -.66)], [.15, .115, .1], None), ball((.36, 0, -.68), (.15, .15, .1))], .02, red, 6)
    sc = dscale()
    for i, (x, z, k) in enumerate(((-.02, .08, 1), (-.14, -.02, 1), (.06, -.04, 1), (-.06, -.13, 1), (-.18, -.17, .9), (.02, -.24, .9), (-.12, -.29, .85), (-.03, -.37, .75), (-.13, -.42, .7), (.02, -.5, .6), (.13, -.56, .55), (.22, -.6, .5))):
        n = Vector((0, -1, .25)).normalized()
        d = Vector((.25, 0, 1)).normalized() if z > -.45 else Vector((-1, 0, .4)).normalized()
        yy = n.cross(d).normalized()
        d = yy.cross(n)
        inst(sc, matrix=Matrix.Translation((x, -.235 + .1 * max(0, -z), z)) @ Matrix((d, yy, n)).transposed().to_4x4() @ Matrix.Rotation(math.radians(10), 4, 'Y') @ Matrix.Scale(k, 4))
    for i, (dx, dy, dz) in enumerate(((.3, -.16, .02), (.33, -.04, .06), (.3, .1, .06), (-.16, -.1, -.02))):
        b = Vector((.4, dy * .5, -.68))
        k = Vector((dx, dy, dz)) * .62
        tube([b, b + k + Vector((0, 0, .07)), b + k * 1.7 + Vector((0, 0, -.02))], [.075, .068, .058], red, n=14)
        c = b + k * 1.7 + Vector((0, 0, -.02))
        s = 1 if dx > 0 else -1
        tube([c - Vector((s * .02, 0, 0)), c + Vector((s * .09, dy * .1, .01)), c + Vector((s * .15, dy * .1, -.1))], [.052, .04, .006], mat('#ffe9b0', .2, coat=1), n=12)
        ball(c, (.06, .06, .06), g, seg=16)
    for i in range(6):
        lock((-.18, .02 * i - .1, -.26 - .035 * i), (-1, -.1, .5 - .28 * i), .5 - .035 * i, .075, fl, bend=-.2, curl=-.9 + .3 * i, flat=.5)
    studio((.05, 0, -.3), 1.0, amb=.85)
    camera((.16, 0, -.28), 2.0, az=0, el=4)
    render('lunar/dragon-leg', 340, 260)


def dragon_tail():
    reset()
    fl = by_distance([(0, '#8f0d16'), (.22, '#c41a1c'), (.45, '#ee5a1c'), (.72, '#fba32c'), (1, '#ffe08a')], .42, .12, .62)
    r = random.Random(5)
    for ring in range(3):
        for i in range(7):
            a = -52 + 104 * i / 6
            lock((.1 - ring * .05, (ring - 1) * .1, .0), (-math.cos(math.radians(a)), (ring - 1) * .3, math.sin(math.radians(a))), r.uniform(1.0, 1.45) * (1.12 - abs(a) / 130), .125, fl, bend=math.radians(a) * .25, curl=(1 if a < 0 else -1) * r.uniform(.4, 1.4), flat=.5)
    ball((.12, 0, 0), (.26, .2, .2), mat('#c4121e', **HIDE))
    torus(.2, .045, gold(.22)).rotation_euler = (0, math.radians(90), 0)
    studio((-.6, 0, 0), 1.3, amb=.85)
    camera((-.62, 0, 0), 2.1, az=0, el=0)
    render('lunar/dragon-tail', 340, 340)


def pearl():
    reset()
    m = inner_glow(mat('#fff1cf', .06, coat=1, sss=.2, mix='#f7b45a', mixscale=2.2), '#ffd98a', '#ff9a2a', .38)
    ball((0, 0, 0), .5, m, seg=96)
    fl = by_distance([(0, '#ffb02e'), (.5, '#ff9a2a'), (.75, '#ffc64a'), (1, '#fff0b0')], .35, .15, 1.0)
    for i in range(5):
        a = 100 + i * 34
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        lock((c * .42, .1, sn * .42), (c * .9 - .75, 0, sn * .9 + .35), .55 + .08 * (i % 2), .13, fl, bend=-.5, curl=-1.1, flat=.5)
    studio((0, 0, 0), 1, amb=.7)
    camera((-.14, 0, .1), 1.75, az=0, el=3)
    render('lunar/pearl', 220, 200)


for n, fn in (('dragon-leg', dragon_leg), ('dragon-tail', dragon_tail), ('pearl', pearl)):
    if wanted(n):
        fn()


# ---------- the lion of the lion dance: a head with a will of its own, a cloth back, and four very human feet ----------
def lion(walk=None, idle=None, lift=0, mouth=0, blink=0, chew=None):
    """walk, idle, chew: where in that loop (0 to 1). lift: how high the front stands up. mouth: how open."""
    reset()
    ph = TAU * (walk if walk is not None else idle if idle is not None else chew or 0)
    s = lambda k=0, n=1: math.sin(n * ph + k)
    amb = 1 if walk is None else .5
    yel, org, red, jade = mat('#ffb81f', .5, sheen=.5, bump=.12, scale=70), mat('#f4761b', .45, sheen=.5), mat('#cf1220', .45, sheen=.5), mat('#2f9f82', .45, sheen=.4)
    g, ink, white = gold(.24), mat('#17100e', .1, coat=1), '#fffaf0'
    root = empty((0, 0, 0), (0, 0, -20))
    bob = .035 * abs(s(.4)) if walk is not None else .012 * s(0)
    ease = lift * lift * (3 - 2 * lift)
    F = Vector((-.02 - .28 * ease, 0, 1.06 + bob + 1.02 * ease))          # where the back meets the head
    S = [Vector((-1.92, 0, .86 + bob)), Vector((-1.72, 0, 1.04 + bob)), Vector((-1.3, 0, 1.12 + bob + .04 * ease)), Vector((-.8 - .02 * ease, 0, 1.07 + bob * .5 + .36 * ease)), F]
    spine = [Vector(q) for q in _through(S, 7)]
    n = len(spine)

    def cloth(u, v, out=0):
        f = u * (n - 1)
        i = min(n - 2, int(f))
        p = spine[i].lerp(spine[i + 1], f - i)
        d = (spine[min(n - 1, i + 2)] - spine[max(0, i - 1)]).normalized()
        nn = Vector((-d.z * .75, 0, 1 if ease < .01 else abs(d.x) + .15)).normalized()
        full = min(1, (u / .16) ** .5) if u < .16 else 1
        a = math.radians(104 * v)
        ry, rz = .43 * full + out, .5 * full + out
        hem = .035 * math.sin(u * 46 + v * 2) * abs(v) ** 6
        return p + Vector((0, math.sin(a) * (ry + hem), 0)) + nn * ((math.cos(a) - 1) * rz + out)
    b = bmesh.new()
    nu, nv = 60, 36
    V = [[b.verts.new(cloth(i / nu, -1 + 2 * j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(nv):
            f = b.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
            f.material_index = 0 if (i // 12) % 2 == 0 else 1
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('cloth')
    b.to_mesh(me)
    b.free()
    o = obj(me, yel, parent=root)
    me.materials.append(org)
    o.modifiers.new('t', 'SOLIDIFY').thickness = .03
    sc = fuse([ball((0, 0, 0), (.12, .11, .02), g, seg=22), ball((-.008, 0, .01), (.1, .09, .025), red, seg=22)])
    sc2 = fuse([ball((0, 0, 0), (.12, .11, .02), red, seg=22), ball((-.008, 0, .01), (.1, .09, .025), mat('#ffc23a', .4, sheen=.4, coat=.3), seg=22)])
    for i in range(12):
        for j in range(9):
            u, v = (i + .6) / 12.3, -.92 + 1.55 * (j + (i % 2) * .5) / 8
            if u < .1 or v > .7:
                continue
            p, px, py = cloth(u, v, .018), cloth(u + .01, v, .018), cloth(u, v + .01, .018)
            x = (px - p).normalized()
            z = x.cross((py - p).normalized())
            z = z if z.dot(p - spine[min(n - 1, int(u * n))] + Vector((0, 0, .3))) > 0 else -z
            m = Matrix((x, z.cross(x), z)).transposed().to_4x4()
            inst(sc if (i // 3) % 2 else sc2, matrix=Matrix.Translation(p) @ m @ Matrix.Rotation(math.radians(9), 4, 'Y'), parent=root)
    trims = []
    for u in (.26, .5, .74):
        trims.append(tube([tuple(cloth(u, v / 10, .02)) for v in range(-10, 9)], .05, None, root, n=12, sub=2))
    trims.append(tube([tuple(cloth(.04 + .96 * k / 24, -1, .01) + Vector((0, 0, -.02 + .012 * math.sin(k * 2.4)))) for k in range(25)], .06, None, root, n=12, sub=2))
    _fluff(trims, .02, .055, .05)
    # the tail: a feather duster that wags
    tl = empty(tuple(S[0] + Vector((.04, 0, .05))), (0, -28 + 7 * s(.3, 2), 16 * s(.9, 2)), root)
    tube([(0, 0, 0), (-.16, 0, .1), (-.24, 0, .26)], [.08, .06, .05], red, tl)
    _fluff([ball((-.28, 0, .36), (.13, .13, .17), None, tl), ball((-.31, 0, .52), (.08, .08, .12), None, tl)], .016, .06, .05)
    # feet
    fur, shoe = [], mat('#c4121e', .35, coat=.6)
    for front in (0, 1):
        for y in (-1, 1):
            k = ph + (math.pi if y > 0 else 0) + (.9 if front else 0)
            sw = math.sin(k) if walk is not None else 0
            up = max(0, math.cos(k)) * .13 if walk is not None else 0
            hip = Vector((-1.42 + .08 * y, y * .17, .72)) if not front else Vector((-.38 + .07 * y, y * .17, .72))
            foot = Vector((hip.x + .22 * sw + .05, y * .18, .09 + up))
            if front and ease:                                   # standing on the other one's knees
                hip = hip.lerp(F + Vector((-.12, y * .13, -.74)), ease)
                foot = foot.lerp(Vector((-.92 + .06 * y, y * .2, .74)), ease)
            if not front and ease:
                foot = foot + Vector((-.16 if y < 0 else .2, 0, 0)) * ease
            knee = (hip + foot) / 2 + Vector((.12 + (.1 * ease if front else .12 * ease), 0, .02))
            c = red if front else mat('#f59a1c', .5, sheen=.5)
            tube([hip + Vector((0, 0, .1)), hip, knee, foot + Vector((-.03, 0, .1))], [.17, .17, .135, .09], c, root, n=18)
            d = (foot - knee)
            fur.append(tube([tuple(foot + Vector((-.03 + math.cos(a) * .1, math.sin(a) * .1, .17))) for a in [TAU * i / 12 for i in range(14)]], .045, None, root, n=10, sub=2, caps=False))
            fur.append(tube([tuple(knee + d * .1 + Vector((math.cos(a) * .125, math.sin(a) * .125, .0))) for a in [TAU * i / 12 for i in range(14)]], .035, None, root, n=10, sub=2, caps=False))
            pitch = -22 * sw if up else 0
            e = empty(tuple(foot), (0, pitch, 0), root)
            blend([ball((.04, 0, -.03), (.145, .075, .055), None, e), ball((-.03, 0, .01), (.075, .07, .07), None, e), ball((.16, 0, -.005), (.05, .05, .045), None, e)], .014, shoe, 4)
            box((.29, .13, .03), mat('#fff8ea', .6), (.04, 0, -.078), .012, e)
    _fluff(fur, .017, .04, .04)
    # the head
    nod = (5 * s(.2) if walk is not None else 4 * s(.0) if idle is not None else 6 * s(0, 2) if chew is not None else 0)
    h = empty(tuple(F + Vector((.3, 0, .1 + .02 * s(.8)))), (3 * s(.5) if idle is not None else 0, nod - 26 * ease * (1 - .75 * bool(chew is not None)) - (6 if idle is not None else 0), -16), root, .98)
    blend([ball((-.02, 0, .1), (.48, .5, .47), None, h), ball((.22, 0, .02), (.38, .47, .33), None, h), ball((.42, 0, -.06), (.3, .42, .17), None, h)], .024, yel, 7)
    _fluff([tube([(-.24 + .02 * math.cos(a * 3), math.sin(a) * .5, .08 + math.cos(a) * .48) for a in [math.radians(k * 15 - 150) for k in range(21)]], .085, None, h, n=14, sub=2)], .02, .08, .06)
    mane = by_distance([(0, '#b30d19'), (.42, '#cf1220'), (.6, '#f0641e'), (.82, '#ffb12e'), (1, '#ffe39a')], .5, .12, .82)
    for q, (x, n1, L) in enumerate(((-.3, 19, .5), (-.42, 17, .6))):
        for i in range(n1):
            a = math.radians(-158 + 316 * (i + .5 * q) / (n1 - .5))
            lock((x, math.sin(a) * .44, .08 + math.cos(a) * .42), (-.75, math.sin(a), math.cos(a)), L * (.9 + .16 * ((i * 7) % 3) / 2), .1, mane, h, bend=.12 * (-1) ** i, curl=.9 * (-1) ** (i // 2), wave=.22 * s(i * 1.1 + q), flat=.5)
    # upper lip: red, with a white moustache of fur
    blend([tube([(-.05, -.47, -.12), (.32, -.44, -.15), (.6, -.27, -.16), (.7, 0, -.15), (.6, .27, -.16), (.32, .44, -.15), (-.05, .47, -.12)], .085, None, h)], .018, red, 4)
    _fluff([tube([(-.1, -.5, -.05), (.32, -.47, -.08), (.62, -.29, -.085), (.725, 0, -.075), (.62, .29, -.085), (.32, .47, -.08), (-.1, .5, -.05)], .038, None, h)], .013, .035, .035)
    op = 7 + 30 * mouth + (9 * (1 + s(0, 2)) if chew is not None else 0)
    j = empty((-.02, 0, -.2), (0, op, 0), h)
    blend([ball((.2, 0, -.05), (.4, .38, .085), None, j), ball((.44, 0, -.04), (.2, .27, .07), None, j)], .018, red, 5)
    ball((.26, 0, .012), (.36, .3, .045), mat('#7a0a16', .6), j)
    tube([(.05, 0, .04), (.34, 0, .07), (.56, 0, .06)], [.14, .15, .09], mat('#ff7f9a', .4, sss=.4, coat=.5), j, flat=.35)
    ball((.2, 0, -.13), (.42, .38, .16), mat('#6a0812', .7), h)
    _fluff([tube([(.02, -.38, -.03), (.36, -.33, -.03), (.6, -.17, -.02), (.65, 0, -.015), (.6, .17, -.02), (.36, .33, -.03), (.02, .38, -.03)], .042, None, j)] , .013, .035, .035)
    _fluff([ball((.5 - .035 * abs(k), .085 * k, -.14 - .05 * (2 - abs(k))), (.055, .06, .13 + .03 * (2 - abs(k))), None, j, (0, 14, 0)) for k in (-2, -1, 0, 1, 2)], .014, .06, .045)
    # nose, forehead mirror, horn
    blend([ball((.68, 0, .03), (.12, .17, .11), None, h), ball((.72, -.11, -.0), (.07, .075, .065), None, h), ball((.72, .11, -.0), (.07, .075, .065), None, h)], .014, jade, 4)
    for y in (-1, 1):
        ball((.785, y * .1, -.012), (.02, .032, .024), ink, h, seg=16)
    m = empty((.44, 0, .37), (0, 52, 0), h)
    lathe([(0, .03), (.1, .025), (.115, .0)], mat('#dff3f4', .04, metal=1), parent=m, n=40)
    lathe([(.115, -.02), (.15, -.02), (.155, .02), (.135, .045), (.11, .03)], g, parent=m, n=40)
    lock((.12, 0, .46), (.18, 0, 1), .56, .15, by_distance([(0, '#1d6f5c'), (.4, '#35a184'), (.75, '#f0c95a'), (1, '#ffeeb4')], .35, .1, 1.05), h, bend=-.5, curl=-1.3, flat=.8)
    pom = []
    for y in (-1, 1):
        # eyes in a ruff of fur, with lids and lashes
        e = empty((.37, y * .275, .2), (0, -8, y * 22), h, 1.16)
        _fluff([tube([(math.cos(a) * .0 + .03, math.sin(a) * .2, math.cos(a) * .205) for a in [TAU * i / 20 for i in range(22)]], .055, None, e, n=12, sub=2, caps=False)], .014, .04, .035)
        ball((0, 0, 0), .172, mat('#fffdf6', .1, coat=1), e, seg=44)
        lx = .02 if ease > .3 else 0
        ball((.09, 0, lx), (.098, .108, .118), mat('#5a2a10', .1, coat=1), e, seg=36)
        ball((.112, 0, lx), (.082, .086, .098), ink, e, seg=32)
        if blink < .5:
            ball((.182, -.04, .052 + lx), .029, mat('#ffffff', .1, emit=2), e, seg=14)
            ball((.19, .03, -.035 + lx), .013, mat('#ffffff', .1, emit=1.4), e, seg=12)
        lid = empty((0, 0, 0), (0, -34 + 82 * blink, 0), e)
        lathe([(math.cos(a) * .187, math.sin(a) * .187) for a in [math.radians(k * 7.5) for k in range(13)]], red, parent=lid, n=40)
        for i in range(7):
            a = math.radians(-54 + 18 * i)
            tube([(math.cos(a) * .185, math.sin(a) * .185, .01), (math.cos(a) * .245, math.sin(a) * .245, .035), (math.cos(a) * .28, math.sin(a) * .28, .085)], [.012, .009, .003], ink, lid, n=6)
        # brows: little flames over the eyes
        for i in range(4):
            lock((.3 - .1 * i, y * (.24 + .05 * i), .46 + .015 * i), (-.25 - .28 * i, y * .4, 1), .24 + .035 * i, .062, by_distance([(0, '#cf1220'), (.55, '#cf1220'), (.8, '#ff8a24'), (1, '#ffd75e')], .45, .1, 1.05), h, bend=-.2, curl=-.8, wave=.1 * s(i + y))
        # cheeks with a curl
        c = empty((.18, y * .485, -.0), (0, 0, y * 66), h)
        tube([(.0, math.cos(a) * r, math.sin(a) * r) for a, r in [(i * .45, .015 + i * .0072) for i in range(18)]], .02, red, c, n=8, sub=2)
        # ears
        er = empty((-.1, y * .43, .36), (y * (-34 + 13 * s(y * .6, 2 if walk is None else 1)), -12, y * 20), h)
        blend([ball((0, 0, .12), (.06, .13, .19), None, er)], .018, org, 3)
        ball((.035, 0, .12), (.04, .085, .13), mat('#ffb0a8', .6, sss=.3), er)
        _fluff([tube([(0, math.sin(a) * .135, .12 + math.cos(a) * .195) for a in [math.radians(k * 18 - 144) for k in range(17)]], .035, None, er, n=10, sub=2)], .013, .03, .035)
        # pompoms on springs
        sway = .05 * s(1 + y, 2)
        tip = (.16 + sway, y * .3, .76 + .02 * s(0, 2))
        tube([(.16, y * .2, .5), (.15 + sway * .4, y * .26, .64), tip], .013, g, h, n=8)
        pom.append(ball(tip, .085, None, h, seg=24))
    rough_up(blend(pom, .013, mat('#e0252b', .85, sheen=.8), 1), .045, .035, 2)
    return root


def _through(P, sub):
    out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for q in range(sub):
            t = q / sub
            out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out + [P[-1]]


def _fluff(objs, voxel=.016, strength=.045, size=.045, c='#fffaf0'):
    return rough_up(blend(objs, voxel, mat(c, .85, sss=.25, sheen=.6), 2), strength, size, 2)


def lion_shot(name, tall, f=None, **kw):
    lion(**kw)
    studio((-.5, 0, .9), 1.75, amb=.75)
    H, W = (3.4, 3.6) if tall else (2.36, 3.6)
    el = 5
    camera((-.68, 0, (H / 2 - .1) / math.cos(math.radians(el))), W, az=0, el=el, persp=False)
    render('lunar/' + name, 576, round(160 * H), f)


BLINK = lambda t, at: max(0, 1 - abs(t - at) / .07)
for n, N, fn in (('lion-walk', 12, lambda t: dict(walk=t, blink=BLINK(t, .6))), ('lion-idle', 14, lambda t: dict(idle=t, mouth=.12 + .12 * math.sin(TAU * t), blink=max(BLINK(t, .3), BLINK(t, .5)))),
                 ('lion-rise', 14, lambda t: dict(lift=t, mouth=max(0, min(1, (t - .45) * 2.2)))), ('lion-chew', 10, lambda t: dict(lift=1, chew=t, mouth=.15, blink=BLINK(t, .5)))):
    if wanted(n):
        for f in range(0, N, 5 if QUICK else 1):
            lion_shot(n, n in ('lion-rise', 'lion-chew'), f, **fn(f / (N - 1) if n == 'lion-rise' else f / N))


# ---------- buildings: curled tile roofs, red columns, paper windows ----------
SLATE, HONEY, TEAL = '#566370', '#e39a2c', '#2f8a78'
LIT = {'on': False}


def roof(e, a0, b0, a1, b1, h, z, tile, lift=.16, step=.105, trim=None):
    """A hipped roof, a0 x b0 (half sizes) at the top and a1 x b1 at the eaves, with rounded tiles and corners that curl up."""
    tm, tr = mat(tile, .38, coat=.55, bump=.1, scale=14), trim or gold(.3)
    hgt = lambda u, v: z + h * (1 - v) ** 1.6 + lift * abs(u) ** 3.6 * v ** 1.4
    for side in range(4):
        A0, A1, B0, B1 = (a0, a1, b0, b1) if side % 2 == 0 else (b0, b1, a0, a1)
        q = empty((0, 0, 0), (0, 0, 90 * side), e)
        A, B = (lambda v: A0 + (A1 - A0) * v), (lambda v: B0 + (B1 - B0) * v)
        b = bmesh.new()
        V = [[b.verts.new((-A(j / 8) + 2 * A(j / 8) * i / 16, -B(j / 8), hgt(-1 + i / 8, j / 8))) for i in range(17)] for j in range(9)]
        for j in range(8):
            for i in range(16):
                b.faces.new((V[j][i], V[j + 1][i], V[j + 1][i + 1], V[j][i + 1]))
        me = bpy.data.meshes.new('roof')
        b.to_mesh(me)
        b.free()
        o = obj(me, tm, parent=q)
        o.modifiers.new('t', 'SOLIDIFY').thickness = -.045
        n = max(3, round(2 * A1 / step))
        for i in range(n + 1):                                # the round tiles that run down, each with a gold end
            c = -A1 + 2 * A1 * i / n
            v0 = 0 if abs(c) <= A0 else (abs(c) - A0) / (A1 - A0)
            if v0 > .93:
                continue
            P = [(c, -B(v) - .004, hgt(c / max(A(v), 1e-3), v) + .012) for v in [v0 + (1 - v0) * k / 5 for k in range(6)]]
            tube(P, .021, tm, q, n=8, sub=1)
            ball((P[-1][0], P[-1][1] - .012, P[-1][2]), .026, tr, q, seg=10)
        tube([(A(v), -B(v), hgt(1, v) + .02) for v in [k / 6 for k in range(7)]] + [(A1 + .05, -B1 - .05, hgt(1, 1) + .075)], [.036] * 7 + [.02], tr, q, n=10, sub=2)
        tube([(-A1 + 2 * A1 * i / 16, -B1, hgt(-1 + i / 8, 1) - .035) for i in range(17)], .02, mat('#8f0f18', .4, coat=.4), q, n=8, sub=1)
    if a0 > .05:
        tube([(-a0 - .04, 0, z + h + .1), (-a0, 0, z + h + .04), (0, 0, z + h + .03), (a0, 0, z + h + .04), (a0 + .04, 0, z + h + .1)], [.03, .045, .042, .045, .03], tr, e, n=10)


def pane(e, x, y, z, w, h, rot=0, round_=False):
    """A paper window with a wooden lattice; it glows when LIT."""
    q = empty((x, y, z), (0, 0, rot), e)
    pm = mat('#ffc267', .5, emit=3.2) if LIT['on'] else mat('#fff0cf', .6, emit=.12)
    wd = mat('#8f0f18', .4, coat=.4)
    if round_:
        lathe([(0, .0), (w / 2, 0)], pm, (0, 0, 0), q, 40, (90, 0, 0))
        torus(w / 2, .024, wd, -.01, q, 40, 10)
        for k in (-.5, 0, .5):
            L = w / 2 * math.sqrt(1 - k * k)
            box((2 * L, .02, .014), wd, (0, -.012, k * w / 2), 0, q)
            box((.014, .02, 2 * L), wd, (k * w / 2, -.012, 0), 0, q)
        return
    box((w, .02, h), pm, (0, 0, 0), 0, q)
    for sx in (-1, 1):
        box((.028, .05, h + .03), wd, (sx * w / 2, -.01, 0), .004, q)
        box((w + .03, .05, .028), wd, (0, -.01, sx * h / 2), .004, q)
    for k in (-.17, .17):
        box((.012, .03, h), wd, (k * w, -.01, 0), 0, q)
        box((w, .03, .012), wd, (0, -.01, k * h), 0, q)


def hang_lantern(e, x, y, z, r=.075):
    m = mat('#ee2408', .4, emit=.55) if LIT['on'] else mat('#d3141f', .4, sheen=.4, emit=.12)
    ball((x, y, z - r * 1.6), (r, r, r * .82), m, e, seg=20)
    for s in (-1, 1):
        ball((x, y, z - r * 1.6 + s * r * .8), (r * .42, r * .42, r * .14), gold(.3), e, seg=12)
    tube([(x, y, z), (x, y, z - r * .8)], .006, gold(.3), e, n=6)
    tube([(x, y, z - r * 2.4), (x, y, z - r * 3.6)], [.012, .02], mat('#c8101c', .6), e, n=8)


def storey(e, a, b, z, h, wall='#f7ead0', panes=3, door=False):
    """One floor: walls, red columns, a painted beam and windows all round."""
    red, wm = mat('#b5121d', .35, coat=.6), mat(wall, .75)
    box((2 * a, 2 * b, h), wm, (0, 0, z + h / 2), .01, e)
    n = panes
    for side, (A, B) in enumerate(((a, b), (b, a), (a, b), (b, a))):
        q = empty((0, 0, 0), (0, 0, 90 * side), e)
        for i in range(n + 1):
            x = -A + 2 * A * i / n
            tube([(x, -B - .012, z), (x, -B - .012, z + h)], .034, red, q, n=12, sub=1)
        box((2 * A + .1, .05, .06), mat('#256b5d', .4, coat=.4), (0, -B - .02, z + h - .03), .008, q)
        box((2 * A + .1, .055, .016), gold(.3), (0, -B - .022, z + h - .065), 0, q)
        for i in range(n):
            x = -A + 2 * A * (i + .5) / n
            w = 2 * A / n - .1
            if door and side == 0 and i == n // 2:
                box((w, .03, h * .8), red, (x, -B - .01, z + h * .4), .006, q)
                box((.012, .04, h * .8), mat('#5c0810', .5), (x, -B - .016, z + h * .4), 0, q)
                for s in (-1, 1):
                    ball((x + s * .04, -B - .035, z + h * .4), .016, gold(.2), q, seg=10)
                    f = box((.1, .012, .1), mat('#e01f2a', .6), (x + s * w * .24, -B - .03, z + h * .52), 0, q, (0, 45, 0))
                    text('福', HEI, .085, .004, gold(.35), (x + s * w * .24, -B - .038, z + h * .52), 0, q)
            else:
                pane(q, x, -B - .006, z + h * .47, w, h * .56)


def pagoda(x, y, z, s, tiers=5, tile=HONEY):
    e = empty((x, y, z), (0, 0, 24), None, s)
    st = mat('#d9cbb2', .8, bump=.2)
    for k in (0, 1):
        box((2.0 - .22 * k, 2.0 - .22 * k, .12), st, (0, 0, .06 + .12 * k), .02, e)
    zz = .24
    for t in range(tiers):
        a = .62 - .085 * t
        h = .5 - .035 * t
        storey(e, a, a, zz, h, panes=3 if t < 4 else 2, door=t == 0)
        zz += h
        roof(e, a - .06, a - .06, a + .34 - .02 * t, a + .34 - .02 * t, .22, zz - .015, tile, .17)
        for i in range(4):
            c = empty((0, 0, 0), (0, 0, 90 * i), e)
            hang_lantern(c, a + .3 - .02 * t, -(a + .3 - .02 * t), zz + .09, .062)
        zz += .17
    a = .62 - .085 * tiers
    roof(e, .02, .02, a + .42, a + .42, .42, zz - .06, tile, .19)
    lathe(curve_profile([(.1, 0), (.12, .05), (.06, .1), (.1, .16), (.11, .22), (.05, .29), (.08, .35), (.03, .42), (.045, .47), (.012, .6), (.0, .74)], 5), gold(.18), (0, 0, zz + .3), e, 32)
    return e


def gate(x, y, z, s):
    e = empty((x, y, z), (0, 0, 7), None, s)
    red, st, jade = mat('#b5121d', .3, coat=.8), mat('#d9cbb2', .8, bump=.2), mat('#256b5d', .4, coat=.4)
    X = (-1.35, -.62, .62, 1.35)
    for i, cx in enumerate(X):
        H = 1.75 if i in (1, 2) else 1.3
        tube([(cx, 0, .1), (cx, 0, H)], .085, red, e, n=20, sub=1)
        lathe(curve_profile([(.0, .3), (.1, .3), (.13, .24), (.11, .18), (.17, .12), (.19, 0)], 4), st, (cx, 0, 0), e, 32)
        hoop(.09, H * .5, .012, gold(.3), empty((cx, 0, 0), parent=e), 24)
    for a, b, zb in ((-.62, .62, 1.62), (-.62, .62, 1.22), (-1.35, -.62, 1.17), (.62, 1.35, 1.17), (-1.35, -.62, .93), (.62, 1.35, .93)):
        box((b - a, .11, .11), red, ((a + b) / 2, 0, zb), .012, e)
        box((b - a - .16, .125, .035), gold(.3), ((a + b) / 2, 0, zb), .004, e)
    box((1.1, .06, .3), mat('#7d0a14', .4, coat=.6), (0, 0, 1.42), .01, e)
    box((.62, .03, .24), gold(.35), (0, -.035, 1.42), .012, e)
    box((.57, .034, .19), mat('#8f0f18', .4, coat=.5), (0, -.037, 1.42), .008, e)
    text('新春', HEI, .2, .014, gold(.25), (0, -.06, 1.42), .003, e)
    for sx in (-1, 1):
        box((.64, .05, .13), jade, (sx * .985, 0, 1.05), .006, e)
    roof(e, .55, .03, .86, .33, .3, 1.75, TEAL, .17)
    for sx in (-1, 1):
        roof(empty((sx * 1.0, 0, 0), parent=e), .3, .03, .5, .27, .22, 1.3, TEAL, .14)
        hang_lantern(e, sx * .36, -.02, 1.18, .11)
        hang_lantern(e, sx * .985, -.02, .9, .085)
    return e


def home(x, y, z, a, h, tile=SLATE, rot=0, wall='#fbf3e2', moon=False, upper=False):
    e = empty((x, y, z), (0, 0, rot))
    box((2 * a + .3, 1.5, .1), mat('#cdbfa8', .8, bump=.2), (0, 0, .05), .02, e)
    if moon:                                                 # white wall with round windows
        box((2 * a, 1.1, h), mat(wall, .8), (0, 0, .1 + h / 2), .01, e)
        for s in (-1, 1):
            pane(e, s * a * .58, -.555, .1 + h * .55, h * .5, 0, round_=True)
        box((.36, .04, h * .78), mat('#b5121d', .35, coat=.6), (0, -.55, .1 + h * .39), .008, e)
        box((.13, .012, .13), mat('#e01f2a', .6), (0, -.578, .1 + h * .5), 0, e, (0, 45, 0))
        text('福', HEI, .11, .004, gold(.35), (0, -.588, .1 + h * .5), 0, e)
    else:
        storey(e, a, .55, .1, h, wall, 5 if a > .9 else 3, True)
    roof(e, a * .72, .03, a + .3, .86, .42 + .1 * a, .1 + h - .01, tile, .17, trim=gold(.3) if tile != SLATE else mat('#cfd3d2', .5))
    if upper:
        storey(e, a * .55, .3, .1 + h + .3, h * .62, wall, 3)
        roof(e, a * .4, .03, a * .55 + .26, .58, .36, .1 + h * 1.62 + .29, tile, .16)
    for s in (-1, 1):
        hang_lantern(e, s * a * .33, -.74, .1 + h + .02, .07)
    return e


def garden_wall(x0, x1, y, z, h=.42):
    e = empty(((x0 + x1) / 2, y, z))
    L = x1 - x0
    box((L, .1, h), mat('#fbf3e2', .8), (0, 0, h / 2), .008, e)
    roof(e, L / 2, .01, L / 2 + .03, .13, .1, h - .01, SLATE, 0, trim=mat('#cfd3d2', .5))
    for i in range(max(1, int(L / .8))):
        pane(e, -L / 2 + (i + .5) * L / max(1, int(L / .8)), -.056, h * .5, .24, 0, round_=True)


def cloud_pine(x, y, z, h, seed=0):
    """A pine the way painters draw it: a crooked trunk and flat cushions of needles."""
    r = random.Random(seed)
    e = empty((x, y, z))
    P = [(0, 0, -.05), (.1 * h, 0, .25 * h), (-.05 * h, 0, .5 * h), (.1 * h, 0, .75 * h), (.04 * h, 0, .95 * h)]
    tube(P, [.07 * h, .055 * h, .045 * h, .03 * h, .015 * h], mat('#5b3a2c', .9, bump=.6, scale=20), e, n=12)
    for i, (px, pz, w) in enumerate(((-.3, .5, .3), (.34, .62, .3), (-.2, .78, .27), (.22, .9, .22), (.02, 1.02, .24))):
        tube([(0, 0, (pz - .12) * h), (px * h * .8, 0, pz * h)], .02 * h, mat('#5b3a2c', .9), e, n=8)
        c = blend([ball((px * h + r.uniform(-.1, .1) * h * k, r.uniform(-.1, .1) * h, pz * h + .02 * h * k), (w * h * r.uniform(.5, .75), w * h * .6, .085 * h), None, e, seg=20) for k in range(3)], .035 * h, mat('#3f6b52', .8, mix='#2c5344', mixscale=3), 3)
        rough_up(c, .07 * h, .07 * h, 2, sub=1)


def plum_tree(x, y, z, h, seed=0):
    r = random.Random(seed)
    e = empty((x, y, z))
    wood = mat('#4a2c26', .9, bump=.6, scale=18)
    tube([(0, 0, -.05), (-.06 * h, 0, .2 * h), (.05 * h, 0, .42 * h), (0, 0, .6 * h)], [.06 * h, .05 * h, .038 * h, .025 * h], wood, e, n=12)
    pinks = [mat(c, .7, sss=.3) for c in ('#f6b3c1', '#ee8fa6', '#fbd5dc')]
    fl = [fuse([ball((math.cos(TAU * i / 5) * .6, math.sin(TAU * i / 5) * .6, 0), (.5, .5, .2), p, seg=10) for i in range(5)] + [ball((0, 0, .15), .2, mat('#f0b429', .5), seg=8)]) for p in pinks]
    for i in range(9):
        a = math.radians(r.uniform(-80, 80))
        L = h * r.uniform(.3, .5)
        p0 = Vector((0, 0, r.uniform(.35, .6) * h))
        p1 = p0 + Vector((math.sin(a) * L, r.uniform(-.2, .2) * h, math.cos(a) * L * .8 + .05 * h))
        tube([p0, (p0 + p1) / 2 + Vector((0, 0, -.04 * h)), p1], [.022 * h, .015 * h, .007 * h], wood, e, n=8)
        for k in range(26):
            q = p0.lerp(p1, r.uniform(.3, 1.08)) + Vector((r.gauss(0, .06), r.gauss(0, .07) - .02, r.gauss(0, .05))) * h
            v = Vector((r.uniform(-.7, .7), -1, r.uniform(-.2, 1))).normalized()
            inst(r.choice(fl), matrix=Matrix.Translation(q) @ v.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Scale(h * r.uniform(.022, .036), 4), parent=e)


def sky_light(night, c):
    c = Vector(c)
    if night:                                                # rose moonlight, and what the lanterns give
        L = [area(c + Vector((-7, -8, 9)), c, 9, 1500, '#dca4b0'), area(c + Vector((9, 9, 6)), c, 9, 1300, '#ffb066')]
        world(strength=.68, top='#86586e', low='#4a2030')
    else:
        L = [area(c + Vector((-7, -8, 10)), c, 8, 1500, '#fff1dc'), area(c + Vector((8, 9, 7)), c, 9, 800, '#ffe2cf')]
        world(strength=.85, top='#fffaf0', low='#e9d2b6')
    for o in L:                                              # no lamps mirrored in the water
        o.visible_glossy = False


def town(night):
    reset()
    LIT['on'] = night
    G = lambda x, y: .05 * math.sin(x * .7 + 1) * math.cos(y * .5) + max(0, y - 1.5) * .1
    gm = mat('#efdcbd' if not night else '#8a5a52', .9, bump=.25, scale=5.02, mix='#f6e9d2' if not night else '#744640', mixscale=.7)
    ground(40, 15, fade_y(gm, (2.6, 6), (-2.7, -1.2)), G, (0, 0, 0), .2)
    path = mat('#d8c6a6' if not night else '#a07560', .85, bump=.3, scale=12)
    for i in range(70):                                      # stepping stones
        x = -14 + i * .41
        ball((x, -1.0 + .22 * math.sin(x * .9), G(x, -1) + .0), (.17, .1, .03), path, seg=14)
    home(-10.6, .7, 0, .95, .62, rot=8)
    cloud_pine(-9.05, .2, 0, 1.5, 1)
    home(-7.55, .9, 0, .8, .6, moon=True, rot=-5, upper=True)
    plum_tree(-6.1, -.1, 0, 1.35, 2)
    garden_wall(-5.75, -4.25, .5, 0)
    home(-3.35, .8, 0, .85, .62, tile=HONEY, rot=6)
    cloud_pine(-2.15, .9, 0, 1.7, 3)
    gate(-.35, -.05, 0, .98)
    pagoda(2.75, 1.05, 0, 1.0)
    plum_tree(1.55, -.35, 0, 1.15, 4)
    garden_wall(3.95, 5.0, .4, 0)
    home(5.95, .8, 0, .9, .6, moon=True, rot=-7)
    plum_tree(7.35, .0, 0, 1.4, 5)
    home(8.85, .95, 0, 1.0, .64, tile=TEAL, rot=4, upper=True)
    cloud_pine(10.45, .1, 0, 1.45, 6)
    home(11.8, .8, 0, .8, .6, rot=-8)
    home(-12.7, .8, 0, .8, .6, moon=True, rot=-8)
    r = random.Random(2)
    for i in range(16):
        cloud_pine(r.uniform(-13, 13), r.uniform(2.6, 4.2), .15, r.uniform(1.1, 1.8), 20 + i)
    sky_light(night, (0, 0, 1))
    camera((0, 0, 1.94), 22, az=0, el=8, dist=60)
    render('lunar/town-' + ('night' if night else 'day'), 3200, 740)


for a in (0, 1):
    if wanted('town-' + ('night' if a else 'day')):
        town(a)


# ---------- mountains in the mist: blue-green peaks with ochre feet on silk; gold-edged lacquer at night ----------
def ramp_z(stops, rough=1.0, bump=.35, scale=3.0, metal=0):
    """A colour that changes with height, from the foot (0) of the thing to its top (1)."""
    m = mat(stops[0][1], rough, bump=bump, scale=scale, detail=9, metal=metal).copy()
    t, N, L, b = nodes(m)
    co, sp, r = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB')
    L(co.outputs['Generated'], sp.inputs[0])
    L(sp.outputs['Z'], r.inputs[0])
    e = r.color_ramp.elements
    while len(e) < len(stops):
        e.new(.5)
    for q, (at, c) in zip(e, stops):
        q.position, q.color = at, (*(lin(c) if isinstance(c, str) else c), 1)
    L(r.outputs[0], b.inputs['Base Color'])
    return m


def peak(x, y, h, w, m, seed):
    """A tall crag with folds running down it."""
    r = random.Random(seed)
    F = [(r.randint(3, 5), r.uniform(0, 6), .17), (r.randint(7, 10), r.uniform(0, 6), .1), (r.randint(14, 19), r.uniform(0, 6), .045)]
    b = bmesh.new()
    nt, nz = 120, 36
    lean = r.uniform(-.12, .12) * h
    rows = []
    for j in range(nz + 1):
        v = j / nz
        base = w * (max(0, 1 - v ** 2.6) ** .62 * (.62 + .38 * (1 - v)) + .75 * (1 - v) ** 3)
        ring = []
        for i in range(nt):
            th = TAU * i / nt
            f = 1 - sum(a * (1 - abs(math.sin(k * th / 2 + p + v * 1.7 * (1 + k * .05)))) ** 2 * (1.2 - v * .5) for k, p, a in F) * 1.35
            ring.append(b.verts.new((x + math.cos(th) * base * f + lean * v * v, y + math.sin(th) * base * f * .8, h * v * (1 + .035 * math.sin(3 * th + F[0][1])))))
        rows.append(ring)
    for a, c in zip(rows, rows[1:]):
        for i in range(nt):
            b.faces.new((a[i], a[(i + 1) % nt], c[(i + 1) % nt], c[i]))
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('peak')
    b.to_mesh(me)
    b.free()
    return rough_up(obj(me, m), h * .06, h * .16, 4)


def hills(night):
    n = 'night' if night else 'day'
    for layer in range(5):                                   # each distance on its own picture; Pillow lays them over each other with mist between
        reset()
        r = random.Random(40 + layer)
        k = layer / 4
        mist = Vector(lin('#f3e6d0' if not night else '#2c0d12'))
        C = [(0, '#e8d2ab'), (.3, '#d3b483'), (.55, '#7fa694'), (.8, '#3f7f78'), (1, '#2c5f63')] if not night else [(0, '#1c0709'), (.45, '#4a151b'), (.8, '#7d2a22'), (1, '#c9813a')]
        m = ramp_z([(a, tuple(Vector(lin(c)).lerp(mist, .1 + k * .72))) for a, c in C], scale=3 + layer * .01, rough=1 if not night else .55, metal=0 if not night else .35)
        H = 1.35 + 1.15 * k
        x = -14.5
        while x < 14.5:
            h = H * r.uniform(.5, 1.2) * ((.3 + .06 * abs(x)) if abs(x) < 9 and layer < 2 else 1)
            w = h * r.uniform(.24, .4)
            peak(x, 0, h, w, m, r.randrange(9999))
            if r.random() < .8:
                peak(x + w * r.uniform(-1.2, 1.2), .4, h * r.uniform(.4, .7), w * .7, m, r.randrange(9999))
            x += w * r.uniform(1.5, 3.4) + (1 - k) * r.uniform(0, 1.6)
        if night:
            area((-8, 6, 9), (0, 0, 1), 6, 6500, '#ffb45a')
            area((9, -7, 8), (0, 0, 1), 7, 1100, '#ffa468')
            world(strength=.6, top='#c07a5a', low='#3a1420')
        else:
            area((-8, -9, 11), (0, 0, 1), 6, 1500, '#fff0da')
            area((9, 7, 7), (0, 0, 1), 9, 500, '#ffe0c4')
            world(strength=.8, top='#ffffff', low='#ead6ba')
        camera((0, 0, 1.6), 24, az=0, el=3, dist=60)
        render(f'lunar-masks/hills-{n}-{layer}', 2400, 440)
    subprocess.run(['python', os.path.abspath(__file__), 'hills', n], check=True, env={k: v for k, v in os.environ.items() if not k.startswith('PYTHON')})


for a in (0, 1):
    if wanted('hills-' + ('night' if a else 'day')):
        hills(a)


# ---------- the river: a stone bridge that makes a full moon with its reflection ----------
def bridge(x, y, z, s):
    e = empty((x, y, z), scale=s)
    st = mat('#e6dcc8', .75, bump=.35, scale=9, mix='#cfc2aa', mixscale=2)
    R, T, W = 1.0, .17, .8
    top = lambda q: (R + T) * math.exp(-(q / 1.62) ** 2 * 1.05) - .1
    arch = lambda q: math.sqrt(max(0, R * R - q * q)) if abs(q) <= R else None
    b = bmesh.new()
    n = 62
    X = [-3.1 + 6.2 * i / n for i in range(n + 1)]
    for yy in (-W / 2, W / 2):                               # the two faces, cut out under the arch
        for i in range(n):
            vs = [((q, yy, arch(q) if arch(q) is not None else -.2), (q, yy, max((arch(q) or -.2) + .02, top(q)))) for q in (X[i], X[i + 1])]
            b.faces.new([b.verts.new(v) for v in (vs[0][0], vs[1][0], vs[1][1], vs[0][1])])
    for fn in (top, arch):
        for i in range(n):
            z0, z1 = fn(X[i]), fn(X[i + 1])
            if z0 is not None and z1 is not None:
                b.faces.new([b.verts.new(v) for v in ((X[i], -W / 2, z0), (X[i + 1], -W / 2, z1), (X[i + 1], W / 2, z1), (X[i], W / 2, z0))])
    me = bpy.data.meshes.new('bridge')
    b.to_mesh(me)
    b.free()
    obj(me, st, False, e)
    for i in range(17):                                      # the stones of the arch
        a = math.pi * (i + .5) / 17
        box((.165, .05, .2), st, (math.cos(a) * 1.08, -W / 2 - .012, math.sin(a) * 1.08), .012, e, (0, 90 - math.degrees(a), 0))
    P = [-2.4 + 4.8 * i / 14 for i in range(15)]
    for yy in (-W / 2 - .01, W / 2):
        tube([(q, yy, top(q) + .24) for q in P], .028, st, e, n=8, sub=3)
        for q in P:
            box((.07, .07, .32), st, (q, yy, top(q) + .14), .01, e)
            ball((q, yy, top(q) + .33), .05, st, e, seg=14)
        for q0, q1 in zip(P, P[1:]):
            q = (q0 + q1) / 2
            box((.27, .03, .13), mat('#d6c9b0', .8), (q, yy, top(q) + .12), .005, e, (0, -math.degrees(math.atan2(top(q1) - top(q0), q1 - q0)), 0))
    for q in (-2.05, 2.05):
        tube([(q, -W / 2 - .05, top(q) + .1), (q, -W / 2 - .05, top(q) + .75)], .018, mat('#7d0a14', .4), e, n=8)
        hang_lantern(e, q, -W / 2 - .07, top(q) + .78, .11)
    return e


def willow(x, y, z, h, seed=0):
    r = random.Random(seed)
    e = empty((x, y, z))
    tube([(0, 0, -.1), (.08 * h, 0, .3 * h), (-.02 * h, 0, .55 * h), (.05 * h, 0, .78 * h)], [.06 * h, .05 * h, .038 * h, .02 * h], mat('#5b4334', .9, bump=.6, scale=18), e, n=12)
    lf = [mat(c, .7, sss=.2) for c in ('#8fae5c', '#a9c46c', '#6f9650')]
    for i in range(64):
        a, d = r.uniform(0, TAU), r.uniform(.1, .42) * h
        cx, cy, top = math.cos(a) * d, math.sin(a) * d * .7, h * r.uniform(.78, 1.0) - d * .35
        ln = h * r.uniform(.35, .62)
        tube([(0, 0, h * .7), (cx * .7, cy * .7, top + .06 * h), (cx * 1.05, cy, top - .05 * h), (cx * 1.12, cy, top - ln * .55), (cx * 1.13 + r.uniform(-.03, .03) * h, cy, top - ln)], [.008 * h, .008 * h, .02 * h, .018 * h, .004 * h], lf[i % 3], e, n=6, sub=3)
    return e


def water(night):
    m = mat('#bcd8cc' if not night else '#2a0c14', .07, ior=1.33).copy()
    t, N, L, b = nodes(m)
    co, mp, no, bu = N('ShaderNodeTexCoord'), N('ShaderNodeMapping'), N('ShaderNodeTexNoise'), N('ShaderNodeBump')
    mp.inputs['Scale'].default_value = (.7, 5, 1)
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 1.4, 3
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .16, .05
    L(co.outputs['Object'], mp.inputs[0])
    L(mp.outputs[0], no.inputs['Vector'])
    L(no.outputs[0], bu.inputs['Height'])
    L(bu.outputs[0], b.inputs['Normal'])
    b.inputs['Metallic'].default_value = .55
    return ground(50, 12, m, loc=(0, -1.0, 0), res=1)


def river(night):
    reset()
    LIT['on'] = night
    water(night)
    land = mat('#cfc79a' if not night else '#6a4038', .9, bump=.4, scale=6, mix='#a9b77e' if not night else '#4e2c2c', mixscale=1.2)

    def G(x, y):                                             # the bank steps back where the bridge crosses
        back = 1.9 * max(0, 1 - ((x - .6) / 2.6) ** 4)
        return -.35 + .5 * min(1, max(0, (y + 3.3 + .3 * math.sin(x * .6 + 1) - back) / .9)) + .05 * math.sin(x * 1.3)
    ground(46, 9, land, G, (0, 4.6, 0), .16)
    bridge(.6, 1.7, -.02, 1.05)
    home(-6.1, 2.6, .12, .8, .6, moon=True, rot=8)
    pagoda(5.9, 3.4, .12, .74, 5, HONEY)
    home(-10.2, 3.0, .12, .85, .6, tile=HONEY, rot=8, upper=True)
    home(9.0, 2.7, .12, .85, .6, rot=-6)
    willow(-3.7, 1.9, .05, 2.3, 1)
    willow(10.9, 1.9, .05, 2.1, 2)
    plum_tree(-7.7, 1.7, .05, 1.5, 6)
    plum_tree(4.35, 2.0, .05, 1.3, 7)
    cloud_pine(-4.9, 3.4, .1, 1.9, 8)
    cloud_pine(7.5, 2.3, .05, 1.6, 9)
    cloud_pine(-12, 2.2, .05, 1.6, 10)
    r = random.Random(5)
    for i in range(26):
        x = r.uniform(-13, 13)
        if abs(x - .6) > 3.2:
            rough_up(ball((x, r.uniform(1.2, 1.7), .0), (r.uniform(.12, .34), r.uniform(.1, .2), r.uniform(.07, .17)), mat('#a89c8a' if not night else '#6a4c4a', .9, bump=.4), seg=16), .05, .1)
    for i in range(18):
        cloud_pine(r.uniform(-13, 13), r.uniform(5, 7.4), .1, r.uniform(1.1, 1.7), 40 + i)
    pad, fl = mat('#5f9668' if not night else '#4c5a44', .5, coat=.3), blossom(.8, 7)          # lotus leaves on the water
    for cx, cy, n in ((-9.4, -1.6, 7), (9.9, -1.5, 8), (-5.4, -.4, 4)):
        for i in range(n):
            x, y, w = cx + r.uniform(-1.4, 1.4), cy + r.uniform(-.7, .7), r.uniform(.16, .32)
            ball((x, y, .012), (w, w * .9, .012), pad, rot=(0, 0, r.uniform(0, 360)), seg=24)
            if i % 3 == 0:
                inst(fl, (x + .1, y, .05), (18, 0, 0), .14)
    sky_light(night, (0, 0, 1))
    camera((0, 0, 1.12), 22, az=0, el=11, dist=60)
    render('lunar/river-' + ('night' if night else 'day'), 3200, 800)


for a in (0, 1):
    if wanted('river-' + ('night' if a else 'day')):
        river(a)


# ---------- what floats on it, and over it ----------
def lotus_lantern():
    reset()
    pk = by_distance([(0, '#ffcf6a'), (.3, '#ff8f6a'), (.62, '#f0587a'), (1, '#ffd0d8')], .5, .3, .95).copy()
    b = nodes(pk)[3]
    b.inputs['Emission Color'].default_value = (*lin('#ff8a3a'), 1)
    b.inputs['Emission Strength'].default_value = .22
    for ring, (n, L, lift) in enumerate(((9, 1.0, 14), (8, .88, 40), (6, .68, 64))):
        for i in range(n):
            a = 360 / n * i + ring * 17
            o = petal(pk, L, .62 * L, .7, -.1, i)
            o.matrix_world = Matrix.Translation((0, 0, .05)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(-math.radians(lift), 4, 'Y') @ Matrix.Translation((.12, 0, 0))
    ball((0, 0, .02), (.95, .95, .05), mat('#3f8a5f', .5, coat=.3), seg=48)
    lathe([(0, 0), (.15, 0), (.15, .42), (0, .42)], mat('#fff0c8', .5, sss=.3, emit=.7), (0, 0, .05))
    lathe(curve_profile([(0, 0), (.055, .05), (.06, .11), (.025, .22), (0, .32)], 5), mat('#ffc03a', .3, emit=5), (0, 0, .5))
    d = bpy.data.lights.new('l', 'POINT')
    d.energy, d.color, d.shadow_soft_size = 26, lin('#ff9a3a'), .1
    o = bpy.data.objects.new('l', d)
    o.location = (0, 0, .75)
    bpy.context.collection.objects.link(o)
    studio((0, 0, .3), 1.2, power=.8, amb=.6)
    camera((0, 0, .34), 2.5, az=0, el=17)
    render('lunar/lotus', 260, 170)


def sky_lantern():
    reset()
    e = empty((0, 0, 0), (0, 0, 28))
    sk = ramp_z([(0, '#ff7a1a'), (.4, '#f0451a'), (1, '#b3121a')], .6, .15, 40)
    t, N, L, b = nodes(sk)
    L(next(n for n in t.nodes if n.type == 'VALTORGB').outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = .85
    prof = curve_profile([(.4, 0), (.5, .35), (.56, .75), (.5, 1.08), (.3, 1.24), (0, 1.29)], 6)
    o = lathe(prof, sk, parent=e, n=96)
    for v in o.data.vertices:                                 # four soft corners
        k = 1 + .085 * math.cos(4 * math.atan2(v.co.y, v.co.x))
        v.co.x *= k
        v.co.y *= k
    for i in range(4):
        a = math.radians(90 * i)
        tube([(math.cos(a) * r0 * 1.087, math.sin(a) * r0 * 1.087, z) for r0, z in prof[::4]], .009, mat('#ffb45a', .5, emit=.6), e, n=6, sub=1)
    hoop(.41, 0, .02, mat('#8a5a2a', .6), e)
    text('福', HEI, .46, .006, mat('#ffd98a', .5, emit=1.2), (0, -.585, .66), 0)
    lathe(curve_profile([(0, 0), (.08, .06), (.07, .14), (0, .32)], 5), mat('#ffe08a', .3, emit=7), (0, 0, -.1))
    ball((0, 0, -.1), (.1, .1, .04), mat('#5a3a1a', .6))
    studio((0, 0, .6), 1.1, power=.55, amb=.4)
    camera((0, 0, .6), 1.6, az=0, el=-7)
    render('lunar/skylantern', 200, 200)


def boat():
    reset()
    wd = mat('#8a4a26', .55, coat=.3, bump=.35, scale=12, mix='#6b3419', mixscale=3)
    e = empty((0, 0, 0), (0, 0, -8))
    half = lambda u: .42 * (1 - abs(u) ** 2.6) ** .7
    b = bmesh.new()
    n, m = 40, 14
    V = []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        keel, rim = .3 * abs(u) ** 2.6, .34 + .34 * abs(u) ** 2.4
        V.append([b.verts.new((u * 1.75, -math.cos(math.pi * j / m) * (half(u) + .02), rim - (rim - keel) * math.sin(math.pi * j / m) ** .7)) for j in range(m + 1)])
    for i in range(n):
        for j in range(m):
            b.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bpy.data.meshes.new('hull')
    b.to_mesh(me)
    b.free()
    obj(me, wd, parent=e).modifiers.new('t', 'SOLIDIFY').thickness = .04
    for y in (-1, 1):
        tube([(u * 1.76, y * (half(u) + .03), .35 + .34 * abs(u) ** 2.4) for u in [-1 + i / 10 for i in range(21)]], .032, mat('#b5121d', .35, coat=.6), e, n=10, sub=2)
        tube([(u * 1.74, y * (half(u) + .015), .24 + .34 * abs(u) ** 2.4) for u in [-.95 + i / 10.5 for i in range(21)]], .012, gold(.3), e, n=8, sub=2)
    # the woven roof
    mt = mat('#d8a75a', .75, bump=.6, scale=34, mix='#b98538', mixscale=20)
    for k in range(7):
        x = -.98 + .13 * k
        tube([(x, math.cos(a) * .44, .42 + math.sin(a) * .52) for a in [math.pi * i / 14 for i in range(15)]], .07, mt, e, n=10, sub=1)
    for x in (-1.04, -.15):
        tube([(x, math.cos(a) * .47, .4 + math.sin(a) * .56) for a in [math.pi * i / 14 for i in range(15)]], .028, mat('#7d4a22', .6), e, n=8, sub=1)
    ball((-.6, 0, .55), (.4, .36, .36), mat('#3a1a10', .9), e)
    # mandarins, and a lantern on a pole at the bow
    r = random.Random(1)
    for i in range(15):
        a, d = r.uniform(0, TAU), .17 * math.sqrt(r.random())
        ball((1.02 + math.cos(a) * d * 1.3, math.sin(a) * d, .44 + .05 * (i // 5) + r.uniform(0, .02)), .07, mat('#ff8a1a', .45, sss=.15, coat=.3, bump=.15, scale=60), e, seg=20)
        if i % 4 == 0:
            ball((1.02 + math.cos(a) * d * 1.3, math.sin(a) * d - .02, .515 + .05 * (i // 5)), (.045, .02, .012), mat('#3f7f46', .5), e, seg=10)
    tube([(1.45, .0, .5), (1.52, 0, 1.1), (1.62, 0, 1.38), (1.75, 0, 1.36)], [.022, .02, .016, .012], mat('#7d4a22', .6), e, n=8)
    hang_lantern(e, 1.75, 0, 1.36, .13)
    studio((0, 0, .5), 1.5, amb=.75)
    camera((.05, 0, .62), 3.8, az=0, el=8)
    render('lunar/boat', 560, 260)


# ---------- the goat, for the years that are its own ----------
def goat(t):
    reset()
    ph = TAU * t
    s = lambda k=0, n=1: math.sin(n * ph + k)
    wool, face, horn = '#fff8ec', mat('#fbeedd', .7, sss=.25, sheen=.5), mat('#d9ab66', .5, coat=.3, bump=.5, scale=28, mix='#a8763a', mixscale=6)
    silk, red, ink, hoof = mat('#f0a81e', .42, sheen=.6, bump=.15, scale=80), mat('#b5101c', .45, sheen=.4, coat=.2), mat('#17100e', .08, coat=1), mat('#5a3a2a', .4, coat=.4)
    e = empty((0, 0, 0), (0, 2.2 * s(0), -24))
    for y in (-1, 1):
        tube([(0, y * .13, .3), (.02, y * .14, .14), (.03, y * .14, .05)], [.1, .075, .07], face, e, n=16)
        ball((.045, y * .14, .035), (.085, .07, .045), hoof, e)
    _fluff([ball((-.01, 0, .3), (.27, .28, .2), None, e), ball((-.25, 0, .36), (.08, .07, .09), None, e)], .018, .06, .07, wool)
    # a padded jacket with gold trim and knots
    blend([ball((0, 0, .47), (.255, .265, .24), None, e), ball((.0, 0, .62), (.19, .2, .13), None, e)], .018, silk, 6)
    tube([(math.cos(a) * .262, math.sin(a) * .272, .335 + .012 * math.cos(2 * a)) for a in [TAU * i / 32 for i in range(35)]], .032, red, e, n=10, sub=2, caps=False)
    for k in range(3):
        z, x = .4 + .085 * k, .262 - .02 * k
        ball((x, 0, z), .024, red, e, seg=14)
        for y in (-1, 1):
            tube([(x, 0, z), (x - .008, y * .05, z + .012), (x - .016, y * .075, z), (x - .008, y * .05, z - .012), (x, 0, z)], .0095, red, e, n=8)
    lathe(curve_profile([(.15, .66), (.165, .7), (.155, .77), (.135, .775), (.13, .7)], 5), red, parent=e, n=48)
    tube([(math.cos(a) * .15, math.sin(a) * .15, .775) for a in [TAU * i / 32 for i in range(35)]], .01, gold(.25), e, n=8, sub=1, caps=False)
    # head
    h = empty((.02, 0, .88), (3 * s(.8), 5 + 3 * s(.4), -8), e)
    blend([ball((0, 0, .05), (.2, .2, .2), None, h), ball((.14, 0, -.02), (.15, .145, .125), None, h), ball((.22, 0, -.04), (.1, .125, .095), None, h)], .015, face, 6)
    jaw = .012 * s(0, 3)
    ball((.27, 0, .0), (.06, .075, .045), mat('#f0a7a0', .4, sss=.3, coat=.3), h)
    for y in (-1, 1):
        ball((.322, y * .03, .0), (.008, .014, .01), mat('#8a4a48', .5), h, seg=10)
    tube([(.312, -.055, -.075 + jaw), (.325, 0, -.088 + jaw), (.312, .055, -.075 + jaw)], .008, mat('#9a5a52', .5), h, n=8)
    _fluff([ball((.2, 0, -.17 + jaw), (.05, .055, .085), None, h), ball((.2, 0, -.26 + jaw), (.028, .03, .055), None, h)], .012, .03, .03, wool)
    _fluff([ball((-.0, 0, .235), (.13, .13, .07), None, h), ball((.09, .02, .215), (.065, .08, .05), None, h), ball((-.09, 0, .19), (.12, .16, .09), None, h)], .014, .05, .045, wool)
    bl = max(0, 1 - abs(t - .7) / .07)
    for y in (-1, 1):
        q = empty((.135, y * .115, .085), (0, 0, y * 30), h)
        if bl < .5:
            ball((0, 0, 0), (.045, .046, .056), ink, q, seg=28)
            ball((.04, -.014, .02), .014, mat('#ffffff', .2, emit=2), q, seg=12)
            ball((.042, .012, -.014), .006, mat('#ffffff', .2, emit=1.4), q, seg=10)
        else:
            tube([(.03, -.045, .0), (.045, 0, -.014), (.03, .045, .0)], .009, ink, q, n=8)
        ball((.15, y * .148, .0), (.026, .02, .02), mat('#ff9f94', .8, sss=.3), h, seg=14)
        # horns that sweep back in ridges
        a = [(-.02, y * .09, .22), (-.06, y * .13, .34), (-.17, y * .17, .42), (-.29, y * .2, .38), (-.34, y * .22, .27)]
        tube(a, [.055, .052, .044, .032, .012], horn, h, n=16)
        for k in range(9):
            f = k / 9 * 3.6
            i, g = int(f), f - int(f)
            ball(Vector(a[i]).lerp(Vector(a[i + 1]), g), .056 - .0042 * k, horn, h, seg=16)
        fl = 18 * max(0, math.sin(ph * 2 + 1)) ** 6 if y < 0 else 0
        er = empty((-.03, y * .19, .1), (y * (-20 + fl), 0, y * 12), h)
        blend([ball((0, y * .09, -.01), (.05, .12, .035), None, er), ball((0, y * .16, -.03), (.035, .07, .025), None, er)], .011, face, 3)
        ball((.018, y * .1, -.008), (.035, .085, .022), mat('#f3b3a8', .6, sss=.3), er)
    # one arm on the hip, one with a lantern on a stick
    tube([(.02, .22, .56), (.06, .33, .44), (.14, .25, .37)], [.085, .078, .066], silk, e, n=16)
    ball((.17, .22, .365), (.055, .05, .05), hoof, e)
    tube([(.03, -.22, .57), (.14, -.32, .5), (.27, -.29, .53)], [.085, .078, .066], silk, e, n=16)
    ball((.315, -.28, .54), (.055, .05, .055), hoof, e)
    hoop(.066, 0, .022, red, empty((.265, -.29, .53), (0, 90, 0), e), 24)
    tube([(.2, -.27, .36), (.32, -.285, .55), (.44, -.3, .82), (.58, -.31, .93)], [.013, .013, .011, .008], mat('#8a5a2a', .6), e, n=8)
    hang_lantern(empty((.58, -.31, .93), (0, 10 * s(1.2), 0), e), 0, 0, 0, .1)


if wanted('goat'):
    N = 14
    for f in range(0, N, 5 if QUICK else 1):
        goat(f / N)
        studio((0, 0, .6), 1.0, amb=.8)
        camera((.08, 0, .66), 1.5, az=0, el=6)
        render('lunar/goat', 360, 340, f)


# ---------- the lion's lunch, and what he brings up ----------
def cabbage():
    reset()
    lf = by_distance([(0, '#f2f3c4'), (.35, '#cfe08a'), (.7, '#86b84a'), (1, '#4f8f38')], .5, .25, .95)
    r = random.Random(4)
    for ring, (n, L, lift) in enumerate(((6, 1.0, 38), (6, .92, 56), (5, .8, 72), (4, .62, 84))):
        for i in range(n):
            a = 360 / n * i + ring * 31 + r.uniform(-8, 8)
            o = petal(lf, L, 1.05 * L, .5, .1, i + ring * 7)
            o.matrix_world = Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(-math.radians(lift), 4, 'Y') @ Matrix.Translation((.05, 0, 0))
            rough_up(o, .16, .16, 1)
    red, g = mat('#c4121e', .45, sheen=.5), gold(.28)
    tube(ringpts(.34, .16), .06, red, n=12, sub=1, caps=False)
    tube([(0, 0, .1), (0, 0, 1.35)], .022, red, n=8)
    e = empty((.34, -.52, -.12), (6, 12, -8))
    box((.42, .035, .62), mat('#c4121e', .4, coat=.3), (0, 0, 0), .02, e)
    tube([(-.2, -.024, .16), (0, -.026, .05), (.2, -.024, .16)], .012, g, e, n=8)
    ball((0, -.03, .06), (.06, .02, .06), g, e, seg=20)
    text('福', HEI, .2, .01, g, (0, -.026, -.13), .002, e)
    studio((0, 0, .4), 1.3, amb=.8)
    camera((.02, 0, .42), 2.35, az=0, el=6)
    render('lunar/cabbage', 240, 240)
    for f in range(8):
        reset()
        o = petal(lf, 1, 1, .5, .2, 3)
        rough_up(o, .12, .2, 1)
        a = empty((0, 0, 0), (28, 360 * f / 8, 20))
        o.parent, o.location = a, (-.5, 0, -.1)
        studio((0, 0, 0), .75, amb=.8)
        camera((0, 0, 0), 1.35, az=0, el=12)
        render('lunar/leaf', 90, 90, f)


def scroll():
    reset()
    g, red = gold(.28), mat('#c4121e', .55, sheen=.3, bump=.1, scale=70)
    W, H = 1.0, 3.7
    box((W, .03, H), red, (0, 0, -H / 2), .004)
    box((W * .86, .034, H * .955), mat('#a80d19', .6), (0, 0, -H / 2), .002)
    for sx in (-1, 1):
        box((.018, .04, H * .955), g, (sx * W * .43, 0, -H / 2), 0)
        box((.05, .038, H), mat('#e0a23a', .45, metal=.6), (sx * W * .485, 0, -H / 2), 0)
    for i, ch in enumerate('恭喜发财'):
        text(ch, HEI, .72, .02, g, (0, -.03, -.52 - i * .885), .008)
    tube([(-.62, 0, 0), (.62, 0, 0)], .07, mat('#7d0a14', .3, coat=.8), n=20, sub=1)
    for sx in (-1, 1):
        ball((sx * .66, 0, 0), (.06, .09, .09), g, seg=20)
    studio((0, 0, -H / 2), 2.2, power=1.1, amb=.9)
    camera((0, 0, -H / 2 + .03), 1.5, az=0, el=0, persp=False)
    render('lunar/scroll', 220, round(220 * 3.95 / 1.5))
    reset()
    lathe([(0, -.55), (.115, -.55), (.115, .55), (0, .55)], red, rot=(0, 90, 0), n=40)
    tube([(-.62, 0, 0), (.62, 0, 0)], .06, mat('#7d0a14', .3, coat=.8), n=20, sub=1)
    for sx in (-1, 1):
        ball((sx * .66, 0, 0), (.06, .09, .09), g, seg=20)
    studio((0, 0, 0), 1.0, amb=.9)
    camera((0, 0, 0), 1.5, az=0, el=0, persp=False)
    render('lunar/rod', 220, 44)


# ---------- silk, lattice and gold for the page itself ----------
def flat_shot(name, w, h, W, k=1.0):
    studio((0, 0, 0), 4 * k, amb=.9)
    camera((0, 0, 0), W, az=0, el=0, persp=False)
    render('lunar/' + name, w, h)


def brocade():
    """Red silk for the film strip: coins and clouds woven in, tone on tone. Repeats."""
    reset()
    b = bmesh.new()
    uv = b.loops.layers.uv.new('uv')
    f = b.faces.new([b.verts.new(p) for p in ((-4, 0, -1), (4, 0, -1), (4, 0, 1), (-4, 0, 1))])
    for lp, c in zip(f.loops, ((-.5, -.5), (1.5, -.5), (1.5, 1.5), (-.5, 1.5))):
        lp[uv].uv = c
    me = bpy.data.meshes.new('silk')
    b.to_mesh(me)
    b.free()
    m = leaf(mat('#9b0f1a', .5, sheen=.6, bump=.25, scale=60), 'brocade', '#c22a26', 1, bump=.5, rough=.42)
    t, N, L = m.node_tree, m.node_tree.nodes.new, m.node_tree.links.new
    next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED' and n.inputs['Metallic'].default_value == 1).inputs['Metallic'].default_value = .25
    sp, c, bu, mx = N('ShaderNodeSeparateColor'), N('ShaderNodeBsdfPrincipled'), N('ShaderNodeBump'), N('ShaderNodeMixShader')
    L(next(n for n in t.nodes if n.type == 'TEX_IMAGE').outputs[0], sp.inputs[0])       # the clouds, in a brighter thread, over the coins
    c.inputs['Base Color'].default_value = (*lin('#e0603a'), 1)
    c.inputs['Metallic'].default_value, c.inputs['Roughness'].default_value = .5, .38
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = .6, .03
    L(sp.outputs[0], bu.inputs['Height'])
    L(bu.outputs[0], c.inputs['Normal'])
    out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
    prev = out.inputs[0].links[0].from_socket
    L(sp.outputs[0], mx.inputs[0])
    L(prev, mx.inputs[1])
    L(c.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs[0])
    obj(me, m, False)
    flat_shot('brocade', 1200, 300, 4, 2)


def trim():
    """The woven gold edge: a running fret. Repeats every 4."""
    reset()
    box((12, .05, 1), mat('#6d0a12', .6), (0, .06, 0), 0)
    g = gold(.3)
    for z in (-.44, .44):
        tube([(-6, 0, z), (6, 0, z)], .055, g, n=10, sub=1)
    P = [(0, -.26), (0, .26), (.76, .26), (.76, -.1), (.3, -.1), (.3, .08), (.5, .08)]
    for i in range(-6, 7):
        tube([(i + x - .5, 0, z) for x, z in P], .045, g, n=8, sub=1)
        tube([(i - .5, 0, -.26), (i + .5, 0, -.26)], .045, g, n=8, sub=1)
    flat_shot('trim', 240, 60, 4, 1.2)


def clouds():
    """Clouds in gold wire: the relief behind the headline and the veil over an ad. Repeats."""
    reset()
    g = gold(.3)
    W, H = 6.4, 3.2
    for ox, oy, k in ((-1.6, .8, .92), (1.6, -.8, .92)):
        for l in cloud(k):
            for dx in (-W, 0, W):
                for dy in (-H, 0, H):
                    P = [(ox + x + dx, 0, oy - y + dy) for x, y in l]
                    if max(p[0] for p in P) > -W / 2 - .2 and min(p[0] for p in P) < W / 2 + .2 and max(p[2] for p in P) > -H / 2 - .2 and min(p[2] for p in P) < H / 2 + .2:
                        tube(P, .024, g, n=10, sub=1 if len(P) > 14 else 6)
    flat_shot('clouds', 960, 480, W, 2)


def moongate():
    """A carved frame with a round opening of radius 1 for the photo."""
    reset()
    red, g = mat('#9b0f1a', .25, coat=1), gold(.25)
    S = 1.13
    sq = lambda s, r: [(math.copysign(s - r, math.cos(a)) + math.cos(a) * r, math.copysign(s - r, math.sin(a)) + math.sin(a) * r) for a in [TAU * (i + .5) / 80 for i in range(80)]]
    for s, w, m in ((S, .036, red), (S - .05, .012, g), (S + .038, .012, g)):
        P = [(x, 0, z) for x, z in sq(s, .16)]
        tube(P + P[:3], w, m, n=12, sub=1, caps=False)
    torus(1.03, .034, red, 0, None, 160)
    torus(.996, .013, g, -.012, None, 160)
    torus(1.066, .012, g, -.01, None, 160)
    for i in range(72):
        a = TAU * i / 72
        ball((math.cos(a) * 1.03, -.034, math.sin(a) * 1.03), .0125, g, seg=10)
    for sx in (-1, 1):
        for sz in (-1, 1):                                   # a gold cloud in each corner, on a fine lattice
            e = empty((sx * .925, .0, sz * .925), (0, math.degrees(math.atan2(sx, sz)), 0))
            C = cloud(.155)
            for l in (C[0], C[1], C[4], C[5], C[8]):
                tube([(x, 0, -y) for x, y in l], .0115, g, e, n=8, sub=1 if len(l) > 14 else 5)
            for q in [.62 + .09 * i for i in range(6)]:
                zz = math.sqrt(max(0, 1.075 ** 2 - q * q))
                if zz < S - .06:
                    tube([(sx * q, .02, sz * zz), (sx * q, .02, sz * (S - .04))], .0065, g, n=6, sub=1)
                    tube([(sx * zz, .02, sz * q), (sx * (S - .04), .02, sz * q)], .0065, g, n=6, sub=1)
    studio((0, 0, 0), 1.7, amb=.95)
    camera((0, 0, 0), 2.4, az=0, el=0, persp=False)
    render('lunar/moongate', 720, 720)


def seal():
    reset()
    m = bronze()
    lathe([(0, -.06), (.8, -.06), (.86, -.12), (.95, -.12), (1, -.06), (1, .1), (0, .1)], m, n=80, rot=(90, 0, 0))
    text('福', HEI, 1.15, .1, m, (0, -.1, 0), .02)
    studio((0, 0, 0), 1.35, power=1.3)
    world(strength=1.3, top='#fff6e2', low='#7a4a28')
    camera((0, 0, 0), 2.1, az=0, el=0)
    render('lunar/seal', 64, 64)


def drum():
    reset()
    red, g, wd = mat('#b5121d', .25, coat=1), gold(.26), mat('#7d0a14', .35, coat=.7)
    e = empty((0, 0, .98), (0, 0, 26))
    b = empty((0, 0, 0), (58, 0, 0), e)
    lathe(curve_profile([(.52, -.36), (.6, -.22), (.635, 0), (.6, .22), (.52, .36)], 6), red, parent=b, n=80)
    skin = mat('#f6e6c4', .6, sss=.2, bump=.12, scale=12)
    for s in (1, -1):
        lathe([(0, s * .372), (.5, s * .368), (.525, s * .35)], skin, parent=b, n=80)
        for i in range(30):
            a = TAU * i / 30
            ball((math.cos(a) * .548, math.sin(a) * .548, s * .318), .021, g, b, seg=12)
        hoop(.578, s * .26, .014, g, b, 60)
    lathe([(0, .375), (.17, .374)], mat('#c4121e', .5), parent=b, n=48)
    tube(ringpts(.24, .374), .008, mat('#c4121e', .5), b, n=8, sub=1, caps=False)
    t = text('喜', HEI, .26, .004, g, (0, 0, .378), 0, b, rot=(0, 0, 0))
    for i in range(3):
        a = TAU * i / 3 + 1.1
        torus(.07, .014, g, 0, empty((math.cos(a) * .63, math.sin(a) * .63, 0), (0, 0, math.degrees(a) + 90), b), 32, 10)
    for sx in (-1, 1):                                        # a carved stand
        for sy in (-1, 1):
            tube([(sx * .3, sy * .3, .5), (sx * .5, sy * .42, .3), (sx * .4, sy * .4, .12), (sx * .56, sy * .48, .0)], [.045, .06, .045, .055], wd, n=14)
            ball((sx * .5, sy * .42, .31), .035, g, seg=14)
    tube(ringpts(.46, .28), .03, wd, n=10, sub=1, caps=False)
    for k, x in enumerate((-.12, .16)):                       # the sticks rest on the skin
        p = Matrix.Translation((0, 0, .98))
        tube([(x, -.62, 1.36), (x + .3 - .55 * k, -.8, 1.62)], [.022, .02], mat('#e8c48a', .5, coat=.4), n=10)
        ball((x, -.62, 1.36), .045, mat('#c4121e', .5), seg=16)
    studio((0, 0, .8), 1.5, amb=.8)
    camera((0, 0, .84), 1.9, az=0, el=7)
    render('lunar/drum', 360, 360)


def crackers():
    """A pole with a long string of firecrackers."""
    reset()
    r = random.Random(3)
    red, g = [mat(c, .5, sheen=.3) for c in ('#c4121e', '#d8202a', '#a80d19')], gold(.28)
    tube([(-.62, .1, 0), (-.6, .1, 1.6), (-.56, .1, 2.95), (-.3, .05, 3.2), (.0, 0, 3.2)], [.045, .04, .034, .028, .022], mat('#7d4a22', .6, bump=.3), n=12)
    lathe([(0, .12), (.2, .1), (.24, .0), (0, 0)], mat('#cdbfa8', .8, bump=.3), (-.62, .1, 0))
    tube([(0, 0, 3.2), (0, 0, .55)], .012, mat('#e6c27a', .6), n=6)
    ball((0, 0, 3.08), (.11, .11, .1), red[0], seg=24)
    lathe([(.112, -.03), (.118, 0), (.112, .03)], g, (0, 0, 3.08), n=32)
    for i in range(46):
        z = 2.92 - i * .052
        for k in range(3):
            a = i * 1.1 + k * TAU / 3 + r.uniform(-.2, .2)
            e = empty((math.cos(a) * .035, math.sin(a) * .035, z), (0, 0, math.degrees(a)))
            q = empty((0, 0, 0), (0, 118 + r.uniform(-14, 14), 0), e)
            tube([(0, 0, .02), (0, 0, .17)], .024, red[(i + k) % 3], q, n=10)
            for zz in (.035, .155):
                hoop(.0255, zz, .005, g, q, 12)
    studio((-.2, 0, 1.6), 2.2, amb=.85)
    camera((-.25, 0, 1.66), 1.35, az=0, el=4, dist=30)
    render('lunar/crackers', 230, 600)


for n, fn in (('drum', drum), ('crackers', crackers), ('lotus', lotus_lantern), ('skylantern', sky_lantern), ('boat', boat), ('cabbage', cabbage), ('scroll', scroll), ('brocade', brocade), ('trim', trim), ('clouds', clouds), ('moongate', moongate), ('seal', seal)):
    if wanted(n):
        fn()
