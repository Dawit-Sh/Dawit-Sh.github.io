"""Enkutatash, Ethiopian New Year: adey abeba daisies, the meadow under Entoto, Abebayehosh girls, coffee, Addis Ababa, tibeb.

Two halves in one file:
    python _season-art/enkutatash.py [names]              weaves the tibeb thread by thread and embroiders the letters (no Blender)
    sh _season-art/r.sh enkutatash "names" ...            renders the 3D things
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import bpy
    BLENDER = True
except ImportError:
    BLENDER = False

# =====================================================================================================================
#  The loom (plain Python)
# =====================================================================================================================
if not BLENDER:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from scipy import ndimage as nd

    HERE = os.path.dirname(os.path.abspath(__file__))
    OUT = os.path.join(os.environ.get('SEASON_OUT') or os.path.join(HERE, '_out'), 'enkutatash')
    os.makedirs(OUT, exist_ok=True)
    WANT = sys.argv[1:]
    want = lambda n: not WANT or n in WANT
    hexc = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
    # thread colours: 0 is the bare cotton
    YARN = {0: '#f7f2e4', 1: '#0c7a3c', 2: '#f6b912', 3: '#d32a1c', 4: '#1c4f9c', 5: '#1b1713', 6: '#fffaf0', 7: '#0a5a2e', 8: '#e07f12', 9: '#9d1a14'}
    G, Y, R, B, K, W, DG, O, DR = 1, 2, 3, 4, 5, 6, 7, 8, 9

    def weave(grid, cell=8, seed=1, down=2, cotton=True, float_len=6):
        """grid[row][col] of yarn numbers to a picture: every run of one colour is a satin float of thread, tied down now and then.
        Tiles in x. cell: pixels per thread before it is scaled down by `down`."""
        rng = np.random.default_rng(seed)
        H, W_ = grid.shape
        h, w = H * cell, W_ * cell
        rgb, spec = np.zeros((h, w, 3)), np.zeros((h, w))
        pal = np.stack([hexc(YARN[i]) for i in range(10)])
        v = (np.arange(cell) + .5) / cell * 2 - 1                      # across one thread
        body = np.sqrt(np.clip(1 - (v * .97) ** 2, 0, 1))              # round
        lit = np.exp(-((v + .34) / .34) ** 2)                          # the light catches its upper side
        for r in range(H):
            row = grid[r]
            cut = np.zeros(W_ + 1, bool)
            for c in range(W_):
                cut[c] = row[c] != row[c - 1] or (row[c] != 0 and (c + (r % 3) * 2) % float_len == 0) or (row[c] == 0 and (c + r) % 2 == 0)
            starts = [c for c in range(W_) if cut[c]] or [0]
            tone = rng.normal(0, .028)
            for i, c0 in enumerate(starts):
                c1 = starts[i + 1] if i + 1 < len(starts) else starts[0] + W_
                n = (c1 - c0) * cell
                u = (np.arange(n) + .5) / n * 2 - 1
                y = row[c0]
                puff = np.clip(1 - np.abs(u) ** (7 if y else 3), 0, 1) ** .5
                sh = rng.normal(0, .035) + tone
                fibre = nd.gaussian_filter(rng.normal(0, 1, (cell, n)), (.55, 5), mode='nearest')
                fibre /= fibre.std() + 1e-6
                base = (.34 + .66 * body[:, None]) * (.52 + .48 * puff[None])
                if y == 0:
                    under = ((c0 + r) // 2) % 2
                    base = .80 + .2 * base * (1 if under else .9)
                    fibre *= .5
                col = pal[y] * (1 + sh)
                px = np.arange(c0 * cell, c0 * cell + n) % w
                block = col[None, None] * (base * (1 + .055 * fibre))[..., None]
                shine = lit[:, None] * puff[None] * (.55 + .45 * np.cos(u * 1.5 + rng.uniform(-.5, .5)))[None] * (1 + .25 * fibre)
                rgb[r * cell:(r + 1) * cell, px] = block
                spec[r * cell:(r + 1) * cell, px] = shine * (.34 if y else .06)
        rgb = rgb + spec[..., None] * np.array([1, .97, .9])
        # threads stand up from the cotton: a soft shade under every edge of the pattern
        raised = np.kron((grid != 0).astype(float), np.ones((cell, cell)))
        sh = nd.shift(nd.gaussian_filter(raised, 2.4, mode=('nearest', 'wrap')), (cell * .45, 0), order=1, mode='nearest')
        rgb *= (1 - .34 * np.clip(sh - raised, 0, 1))[..., None]
        im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('uint8'))
        return im.resize((w // down, h // down), Image.LANCZOS) if down > 1 else im

    def lozenge(g, cx, cy, rings, sx=1, sy=1):
        """Nested stepped diamonds. rings: [(radius, colour), ...] from the outside in."""
        H, W_ = g.shape
        yy, xx = np.mgrid[0:H, 0:W_]
        dx = np.abs((xx - cx + W_ / 2) % W_ - W_ / 2)
        d = np.floor(dx / sx) + np.floor(np.abs(yy - cy) / sy)
        for r, c in rings:
            g[d <= r] = c

    def cross(g, cx, cy, c, arm=2, tip=None):
        H, W_ = g.shape
        for k in range(-arm, arm + 1):
            g[int(cy + k), int(cx) % W_] = c
            g[int(cy), int(cx + k) % W_] = c
        if tip is not None:
            for a, b in ((-arm, -1), (-arm, 1), (arm, -1), (arm, 1)):
                g[int(cy + a), int(cx + b) % W_] = tip
                g[int(cy + b), int(cx + a) % W_] = tip

    def stripes(g, y0, cols):
        for i, c in enumerate(cols):
            g[y0 + i] = c

    def teeth(g, y0, n, c, bg, per, up=True, off=0):
        """A row of little stepped triangles n threads high."""
        W_ = g.shape[1]
        for j in range(n):
            q = j if up else n - 1 - j
            for x in range(W_):
                d = abs((x + off) % per - per // 2)
                g[y0 + j, x] = c if d <= q * (per / 2) / n else bg

    def band_wide():
        """The big band: nested lozenges on green, crosses between, framed by gold, red and black."""
        P, H = 56, 45
        g = np.zeros((H, P), int)
        m = H // 2
        g[8:H - 8] = DG
        a, b = 14, 42
        lozenge(g, a, m, [(15, K), (14, Y), (12, O), (11, R), (8, DR), (7, W), (5, G), (3, Y), (1, R)])
        lozenge(g, b, m, [(15, K), (14, Y), (12, W), (11, B), (8, K), (7, Y), (5, R), (3, W), (1, G)])
        cross(g, a, m, W, 1)
        cross(g, b, m, W, 1)
        for x in (0, 28):                                              # what's left between them, above and below
            for y in (m - 11, m + 11):
                lozenge(g, x, y, [(4, Y), (2, R), (0, W)])
            lozenge(g, x, m, [(1, Y)])
        for top in (True, False):
            rows = [G, G, Y, K, None, None, None, K]
            for i, c in enumerate(rows):
                if c is not None:
                    g[i if top else H - 1 - i] = c
            for j in range(3):
                for x in range(P):
                    d = abs(x % 8 - 4)
                    g[(4 + j) if top else H - 5 - j, x] = R if d <= j else Y
        return g

    def band_mid():
        """The band of the film strip and the section lines: a chain of lozenges and crosses on cotton."""
        P, H = 48, 25
        g = np.zeros((H, P), int)
        m = H // 2
        g[4:H - 4] = W
        lozenge(g, 12, m, [(8, G), (6, Y), (5, G), (3, R), (1, Y)])
        lozenge(g, 36, m, [(8, R), (6, Y), (5, R), (3, G), (1, Y)])
        for x in (0, 24):
            lozenge(g, x, m, [(3, K), (2, Y), (0, B)])
            for y in (m - 7, m + 7):
                lozenge(g, x, y, [(1, B)])
        for i, c in enumerate([G, Y, R, K]):
            g[i] = c
            g[H - 1 - i] = c
        return g

    def band_thin():
        P, H = 16, 9
        g = np.zeros((H, P), int)
        g[1:8] = Y
        lozenge(g, 4, 4, [(3, R), (1, W)])
        lozenge(g, 12, 4, [(3, G), (1, Y)])
        g[0] = g[8] = DG
        return g

    def save(im, n):
        im.save(os.path.join(OUT, n + '.png'))
        print('WOVEN', n, im.size)

    def cotton(n=360, seed=3):
        """Handspun cotton, a see-through veil of light and dark threads to lay over any colour; tiles both ways."""
        r = np.random.default_rng(seed)
        c = 3
        k = n // c
        slub = lambda: nd.gaussian_filter1d(r.normal(0, 1, (k, k)), 6, axis=1, mode='wrap')
        a, b = slub(), slub().T
        a /= a.std(); b /= b.std()
        over = (np.add.outer(np.arange(k), np.arange(k)) % 2).astype(float)
        t = np.where(over > 0, a, b) * .5 + (over - .5) * .7
        t = np.kron(t, np.ones((c, c)))
        t = nd.gaussian_filter(t, .7, mode='wrap')
        thick = nd.gaussian_filter1d(r.normal(0, 1, k), 1, mode='wrap')
        t += np.repeat(np.where(thick > 1.35, 1.3, 0), c)[:, None] * .5 + np.repeat(np.where(np.roll(thick, 40) > 1.4, 1.2, 0), c)[None] * .45
        al = np.clip(np.abs(t) * .085, 0, .3)
        col = np.where(t[..., None] > 0, np.array([1, 1, 1.]), np.array([.42, .34, .2]))
        return Image.fromarray((np.dstack([col, np.where(t > 0, al * 1.6, al)]) * 255).astype('uint8'), 'RGBA')

    def gauze(w=720, h=150, seed=8):
        """Netela, the thin white shawl: you see through it, it falls in soft folds, a tibeb hem runs along its foot."""
        r = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        fold = sum(a * np.sin(2 * np.pi * (k * xx / w) + p + .7 * np.sin(2 * np.pi * xx / w * 2 + yy / h * 1.6)) for k, a, p in ((3, .5, .4), (5, .35, 2.1), (8, .2, 4)))
        warp = .5 + .5 * np.cos(2 * np.pi * xx / 3)
        weft = .5 + .5 * np.cos(2 * np.pi * yy / 3)
        slubx = np.repeat(np.clip(nd.gaussian_filter1d(r.normal(0, 1, w // 3), 1, mode='wrap') * 1.4, 0, 1.6), 3)[None]
        sluby = np.repeat(np.clip(nd.gaussian_filter1d(r.normal(0, 1, h // 3), 1, mode='wrap') * 1.4, 0, 1.6), 3)[:, None]
        th = np.maximum(warp * (1 + .5 * slubx), weft * (1 + .5 * sluby))
        al = np.clip(.12 + .3 * th + .2 * np.clip(fold, 0, 1), 0, .82)
        li = np.clip(.965 + .06 * fold, .8, 1)
        im = np.dstack([li, li * .995, li * .97, al])
        return Image.fromarray((im * 255).astype('uint8'), 'RGBA')

    def ring(tile, size=132, inner=98):
        """The thin band bent into a circle, for the small photo."""
        s = size * 3
        yy, xx = np.mgrid[0:s, 0:s] - (s - 1) / 2
        rr, a = np.hypot(xx, yy) / 3, np.arctan2(yy, xx)
        t = np.asarray(tile.convert('RGB')).astype(float)
        th, tw = t.shape[:2]
        n = round(np.pi * (size + inner) / 2 / (tw * (size - inner) / 2 / th))
        v = (size / 2 - rr) / ((size - inner) / 2) * th
        u = (a / (2 * np.pi) * n * tw) % tw
        px = np.stack([nd.map_coordinates(t[..., i], [np.clip(v, 0, th - 1), u], order=1, mode='grid-wrap') for i in range(3)], -1)
        al = np.clip((size / 2 - rr) * 2, 0, 1) * np.clip((rr - inner / 2) * 2, 0, 1)
        return Image.fromarray(np.dstack([px, al * 255]).astype('uint8'), 'RGBA').resize((size, size), Image.LANCZOS)

    def frame(tile, corner, n, m=None):
        """Four lengths of band and four corner squares around a hole: n repeats a side."""
        t = tile.convert('RGBA')
        w, h = t.size
        L = n * w
        s = L + 2 * h
        im = Image.new('RGBA', (s, s))
        side = Image.new('RGBA', (L, h))
        for i in range(n):
            side.paste(t, (i * w, 0))
        for k in range(4):
            im.paste(side, (h, 0))
            im.paste(corner, (0, 0))
            im = im.rotate(-90)
        return im

    def corner_grid(H):
        g = np.zeros((H, H), int)
        m = H // 2
        for i, c in enumerate([G, Y, R, K]):
            g[i:H - i, i:H - i] = c
        g[4:H - 4, 4:H - 4] = DG
        lozenge(g, m, m, [(m - 4, Y), (m - 6, R), (m - 8, W), (m - 10, G)])
        cross(g, m, m, Y, 2)
        return g

    def satin(mask, a, b, edge, ang=62, step=5.2, seed=1, plain=False):
        """Fills a shape with satin stitch, the way letters are embroidered: slanted silk threads that bulge in the middle.
        plain: smoother silk and a dark, even edge, so small light letters stay sharp on a dark page."""
        r = np.random.default_rng(seed)
        m = np.asarray(mask).astype(float) / 255
        h, w = m.shape
        d = nd.distance_transform_edt(m > .5)
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        t = np.radians(ang)
        q = (xx * np.cos(t) + yy * np.sin(t)) / step
        k = np.floor(q).astype(int)
        v = (q - k) * 2 - 1
        tone = r.normal(0, .05, k.max() - k.min() + 2)[k - k.min()]
        puff = np.clip(d / 11, 0, 1) ** .6
        gy, gx = np.gradient(nd.gaussian_filter(puff, 2.2))
        light = np.clip(.78 + 3.4 * (-gx * .5 - gy * .86), .4, 1.35)
        body = .62 + .38 * np.sqrt(np.clip(1 - v ** 2, 0, 1))
        sheen = np.exp(-((v + .3) / .4) ** 2) * np.clip(light - .5, 0, 1) * .42
        mixv = np.clip(yy / h, 0, 1)[..., None]
        col = hexc(a) * (1 - mixv) + hexc(b) * mixv
        px = col * (body * light * (1 + tone))[..., None] + sheen[..., None]
        rim = nd.gaussian_filter((nd.binary_dilation(m > .5, iterations=4)).astype(float), 1)
        rq = np.floor((xx - yy) / 4.5) % 2                            # a corded outline
        rcol = hexc(edge) * (.8 + .3 * rq)[..., None]
        soft = nd.gaussian_filter(m, 1)[..., None]
        if plain:
            px = col * (np.clip(.94 + 1.1 * (-gx * .5 - gy * .86), .8, 1.08) * (.93 + .07 * np.sqrt(np.clip(1 - v ** 2, 0, 1))))[..., None]
            rcol, soft = np.broadcast_to(hexc(edge), px.shape), m[..., None]
        out = px * soft + rcol * (1 - soft)
        return Image.fromarray((np.dstack([np.clip(out, 0, 1), np.clip(rim, 0, 1)]) * 255).astype('uint8'), 'RGBA')

    def letters(s, size, font, pad=16):
        f = ImageFont.truetype(font, size)
        x0, y0, x1, y1 = f.getbbox(s)
        im = Image.new('L', (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad))
        ImageDraw.Draw(im).text((pad - x0, pad - y0), s, 255, font=f, stroke_width=max(1, size // 46), stroke_fill=255)
        return im

    NYALA = 'C:/Windows/Fonts/nyala.ttf'
    SILK = {'day': ('#0f8a45', '#0a5f33', '#f1b31c'), 'night': ('#fff3bd', '#ffd45c', '#4a2c0a')}
    GEEZ = '፩፪፫፬፭፮፯፰፱፲፳፴፵፶፷፸፹፺፻፼'

    if want('weave'):
        wide, mid, thin = weave(band_wide(), 8, 1, 2), weave(band_mid(), 8, 2, 2), weave(band_thin(), 8, 3, 2)
        save(wide, 'tibeb-h')
        save(wide.rotate(90, expand=True), 'tibeb-v')
        save(mid, 'hem')
        save(mid.rotate(90, expand=True), 'hem-v')
        save(thin, 'edge')
        save(thin.rotate(90, expand=True), 'edge-v')
        save(ring(thin), 'ring')
        save(frame(mid, weave(corner_grid(25), 8, 5, 2).convert('RGBA'), 3), 'frame')
        save(frame(thin, weave(corner_grid(9), 8, 5, 2).convert('RGBA'), 3), 'stitch')
    if want('cloth'):
        save(cotton(), 'cotton')
        save(gauze(), 'gauze')
    if want('letters'):
        for n, (a, b, e) in SILK.items():
            # every Ge'ez number once, each in its own box of the same height, so any year can be put together
            f = ImageFont.truetype(NYALA, 150)
            boxes = [f.getbbox(c) for c in GEEZ]
            top, bot = min(b_[1] for b_ in boxes), max(b_[3] for b_ in boxes)
            cw, ch = max(b_[2] - b_[0] for b_ in boxes) + 20, bot - top + 20
            sheet = Image.new('RGBA', (cw * len(GEEZ), ch))
            for i, c in enumerate(GEEZ):
                m = Image.new('L', (cw, ch))
                x0, _, x1, _ = boxes[i]
                ImageDraw.Draw(m).text(((cw - (x1 - x0)) / 2 - x0, 10 - top), c, 255, font=f, stroke_width=2 if n == 'day' else 1, stroke_fill=255)      # thicker, and the bars above and below grow into the number
                sheet.paste(satin(m, a, b, e, seed=i, plain=n == 'night'), (i * cw, 0))
            print('geez cell', cw, ch, [round((b_[2] - b_[0] + 20) / cw, 2) for b_ in boxes])
            save(sheet, f'geez-{n}')
            save(satin(letters('እንኳን አደረሳችሁ', 128, NYALA), a, b, e, plain=n == 'night'), f'greeting-{n}')
    sys.exit()


# =====================================================================================================================
#  The 3D things (Blender)
# =====================================================================================================================
from lib import *
from random import Random
import numpy as np

engine(96)
rad = math.radians


# ---------- Adey abeba, grown petal by petal ----------
def petal_mat():
    """Golden petals: deeper at the root, fine darker veins, light glowing through them."""
    m = bpy.data.materials.new('petal')
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
    uv = N('ShaderNodeUVMap')
    sep = N('ShaderNodeSeparateXYZ')
    L(uv.outputs[0], sep.inputs[0])
    r = N('ShaderNodeValToRGB')
    e = r.color_ramp.elements
    e[0].position, e[0].color = .0, (*lin('#ee8a00'), 1)
    e[1].position, e[1].color = 1, (*lin('#ffd92e'), 1)
    q = e.new(.3)
    q.color = (*lin('#ffb30a'), 1)
    q = e.new(.62)
    q.color = (*lin('#ffc812'), 1)
    L(sep.outputs['X'], r.inputs[0])
    w = N('ShaderNodeMath')
    w.operation = 'SINE'
    k = N('ShaderNodeMath')
    k.operation = 'MULTIPLY'
    k.inputs[1].default_value = 44
    L(sep.outputs['Y'], k.inputs[0])
    L(k.outputs[0], w.inputs[0])
    rg = N('ShaderNodeMapRange')
    rg.inputs['From Min'].default_value, rg.inputs['From Max'].default_value = -1, 1
    rg.inputs['To Min'].default_value, rg.inputs['To Max'].default_value = .86, 1.04
    L(w.outputs[0], rg.inputs[0])
    mx = N('ShaderNodeVectorMath')
    mx.operation = 'SCALE'
    L(r.outputs[0], mx.inputs[0])
    L(rg.outputs[0], next(i for i in mx.inputs if i.name == 'Scale'))
    L(mx.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .42
    tr = N('ShaderNodeBsdfTranslucent')
    L(mx.outputs[0], tr.inputs['Color'])
    mixs = N('ShaderNodeMixShader')
    mixs.inputs[0].default_value = .34
    L(b.outputs[0], mixs.inputs[1])
    L(tr.outputs[0], mixs.inputs[2])
    L(mixs.outputs[0], out.inputs[0])
    return m


def leafy(c, c2, tr=.3):
    m = mat(c, .55, mix=c2, mixscale=3, sheen=.15).copy()
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    out = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL')
    g = t.nodes.new('ShaderNodeBsdfTranslucent')
    g.inputs['Color'].default_value = (*lin(c2), 1)
    x = t.nodes.new('ShaderNodeMixShader')
    x.inputs[0].default_value = tr
    t.links.new(b.outputs[0], x.inputs[1])
    t.links.new(g.outputs[0], x.inputs[2])
    t.links.new(x.outputs[0], out.inputs[0])
    return m


PETAL, HEART, RUST, POLLEN, LEAF, STEM = range(6)


def flora():
    """The six materials every plant is made of. Made again after reset() so nothing is left over."""
    return [petal_mat(), mat('#8a3c06', .7, bump=.3), mat('#cf6a08', .6, sss=.2), mat('#ffb114', .5, sss=.3), leafy('#2f7a33', '#58a83c'), mat('#4d8a36', .6)]


ease = lambda t: t * t * (3 - 2 * t)
mixf = lambda a, b, t: a + (b - a) * t


class Plant:
    """Collects petals, leaves and stems into one mesh that can stand in a field a thousand times."""
    def __init__(s):
        s.b = bmesh.new()
        s.uv = s.b.loops.layers.uv.new('UVMap')

    def sheet(s, P, mi, UV=None, wrap=False):
        V = [[s.b.verts.new(p) for p in row] for row in P]
        n = len(P[0])
        for i in range(len(P) - 1):
            for j in range(n if wrap else n - 1):
                k = (j + 1) % n
                try:
                    f = s.b.faces.new((V[i][j], V[i][k], V[i + 1][k], V[i + 1][j]))
                except ValueError:
                    continue
                f.material_index = mi
                f.smooth = True
                if UV:
                    for l, (a, c) in zip(f.loops, ((i, j), (i, k), (i + 1, k), (i + 1, j))):
                        l[s.uv].uv = UV[a][c]
        return V

    def stem(s, pts, r0, r1=None, mi=STEM, n=7, sub=5):
        r1 = r1 or r0
        P = [Vector(p) for p in pts]
        Q = []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
            for k in range(sub):
                t = k / sub
                Q.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        Q.append(P[-1])
        rows = []
        up = Vector((.3, 1, .1)).normalized()
        for i, p in enumerate(Q):
            d = (Q[min(i + 1, len(Q) - 1)] - Q[max(0, i - 1)]).normalized()
            a = d.cross(up).normalized()
            c = a.cross(d)
            r = mixf(r0, r1, i / (len(Q) - 1))
            rows.append([p + (a * math.cos(TAU * k / n) + c * math.sin(TAU * k / n)) * r for k in range(n)])
        s.sheet(rows, mi, wrap=True)
        return Q[-1], (Q[-1] - Q[-2]).normalized()

    def blob(s, M, r, mi, seg=6):
        g = bmesh.ops.create_icosphere(s.b, subdivisions=seg // 4, radius=1, matrix=M @ Matrix.Diagonal((*r, 1)))
        for v in g['verts']:
            for f in v.link_faces:
                f.material_index = mi
                f.smooth = True

    def petal(s, M, L, W, o, r, mi=PETAL, nu=13, nv=13, droop=0):
        """o: 0 still folded in the bud, 1 wide open. M turns it to its place around the heart."""
        e = ease(min(1, max(0, o)))
        P, UV = [], []
        q = r.uniform(-1, 1)
        ln = L * mixf(.5, 1, e)
        for j in range(nv):                      # built rib by rib so the tip can be notched
            v = j / (nv - 1) * 2 - 1
            tip = 1 - .13 * v * v - .055 * (.5 + .5 * math.cos((v * 3 + .06 * q) * math.pi * 1.0)) * (1 if abs(v) < .97 else .3) - .02 * abs(v) ** 6
            x, z = 0, 0
            row, uvr = [], []
            for i in range(nu):
                u = i / (nu - 1)
                th = mixf(rad(66 + 44 * u), rad(24 - (34 + 10 * q + droop) * u), e)
                if i:
                    x += math.cos(th) * ln * tip / (nu - 1)
                    z += math.sin(th) * ln * tip / (nu - 1)
                w = W * mixf(.42, 1, e) * (.24 + .76 * math.sin(min(1, u * 1.12 + .02) * math.pi * .62) ** 1.15) * (1 - .22 * max(0, u - .72) / .28)
                bow = mixf(7.5, 1.1 + .5 * q, e)                     # how tightly it wraps the heart
                y = math.sin(v * w * bow) / bow
                cup = (1 - math.cos(v * w * bow)) / bow
                rib = .020 * W * 2.6 * math.cos(v * math.pi * 3) * math.sin(u * math.pi) ** .6 * mixf(.3, 1, e)
                wav = .03 * W * math.sin(u * 5 + q * 3) * v
                off = cup + rib + wav
                row.append(M @ Vector((x - math.sin(th) * off, y, z + math.cos(th) * off)))
                uvr.append((u, v * .5 + .5))
            P.append(row)
            UV.append(uvr)
        s.sheet(P, mi, UV)

    def flower(s, M, size=1, o=1.0, seed=0, n=8, fine=True):
        """Facing up the Z axis of M; size is its radius when open."""
        r = Random(seed)
        M = M @ Matrix.Scale(size, 4)
        R = .19
        for i in range(n):
            a = TAU * i / n + r.uniform(-.07, .07)
            k = Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((R * .62 * mixf(.55, 1, ease(o)), 0, .014 * (i % 2) + .02)) @ Matrix.Rotation(r.uniform(-.1, .1), 4, 'X')
            s.petal(M @ k, .84 * r.uniform(.93, 1.05), .262 * r.uniform(.9, 1.1), min(1, o * 1.0 + r.uniform(-.05, .05) * (o > .05)), r, nu=13 if fine else 7, nv=13 if fine else 7, droop=r.uniform(-8, 14))
        g = mixf(.55, 1, ease(o))
        s.blob(M @ Matrix.Translation((0, 0, .05)), (R * .92 * g, R * .92 * g, .085), RUST, 8)
        N = 84 if fine else 24
        for i in range(N):                       # the florets, wound in a spiral like every daisy's
            f = (i + .5) / N
            rr = R * g * math.sqrt(f)
            a = i * 2.39996
            p = Vector((rr * math.cos(a), rr * math.sin(a), .135 - .085 * f * f))
            d = Vector((p.x * 1.6, p.y * 1.6, .22)).normalized()
            k = M @ Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            big = 1 if fine else 1.9
            s.blob(k, (.0145 * big, .0145 * big, .034 + .012 * f), HEART if f < .34 else RUST if f < .7 else POLLEN, 4 if not fine else 6)
        for i in range(n):                       # sepals under it
            a = TAU * (i + .5) / n
            k = M @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((.088, 0, -.02))
            s.petal(k, .34 if o > .4 else .62, .06 if o > .4 else .11, min(.86, o), r, LEAF, 6, 5)
        s.blob(M @ Matrix.Translation((0, 0, -.03)), (.12, .12, .07), STEM, 6)

    def leaf(s, M, size=1, seed=0, lobes=5):
        """Feathery, cut into narrow fingers. Grows along +X of M, its face up."""
        r = Random(seed)
        M = M @ Matrix.Scale(size, 4)
        bend = r.uniform(.15, .5)
        spine = lambda t: Vector((t, .05 * math.sin(t * 3 + seed), .28 * t - bend * t * t))

        def finger(p, a, ln, w):
            c, q = math.cos(a), math.sin(a)
            rows = []
            for i in range(6):
                t = i / 5
                ww = w * math.sin((t * .86 + .1) * math.pi) ** .8 * (1 - t * .25)
                x, zz = ln * t, -.22 * ln * t * t
                rows.append([M @ (p + Vector((c * x - q * v * ww, q * x + c * v * ww, zz + abs(v) * ww * .45))) for v in (-1, 0, 1)])
            s.sheet(rows, LEAF)
        s.sheet([[M @ (spine(i / 8) + Vector((0, v * .017 * (1.2 - i / 8), 0))) for v in (-1, 0, 1)] for i in range(9)], STEM)
        for i in range(lobes):
            t = .26 + .62 * i / lobes
            ln = .44 * math.sin((.25 + .7 * i / lobes) * math.pi) + .1
            for k in (-1, 1):
                a = k * rad(52 - 14 * i / lobes + r.uniform(-7, 7))
                finger(spine(t), a, ln * r.uniform(.85, 1.1), .062)
                if i in (1, 2) and lobes > 4:
                    m = spine(t) + Vector((math.cos(a), math.sin(a), -.05)) * ln * .45
                    finger(m, a + k * .6, ln * .4, .035)
        finger(spine(.86), 0, .36, .066)

    def done(s, mats):
        me = bpy.data.meshes.new('plant')
        s.b.to_mesh(me)
        s.b.free()
        for m in mats:
            me.materials.append(m)
        return me


def put(me, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, parent=None):
    o = bpy.data.objects.new('p', me)
    o.location, o.rotation_euler, o.scale = loc, [rad(a) for a in rot], (scale,) * 3 if isinstance(scale, (int, float)) else scale
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


FACE = Matrix.Rotation(rad(90 - 24), 4, 'X')          # a flower that looks at us and a little up


unease = lambda e: .5 - math.sin(math.asin(max(-1, min(1, 1 - 2 * e))) / 3)      # so that the frames of a bloom are evenly apart


# one flower from bud to open, for everything that blooms on the page
if wanted('bloom'):
    N = 12
    for f in range(N):
        reset()
        F = flora()
        p = Plant()
        p.flower(FACE @ Matrix.Rotation(.2, 4, 'Z'), 1, unease(f / (N - 1)), 3)
        put(p.done(F))
        studio((0, 0, 0), 1.15, power=.92)
        camera((0, 0, 0), 2.12, el=0)
        render('enkutatash/bloom', 260, 260, f)


# the same on its stem, for the ground: it grows as it opens
if wanted('stalk'):
    N = 14
    for f in range(N):
        reset()
        F = flora()
        p = Plant()
        g = f / (N - 1)
        k = ease(min(1, g / .55))
        h = mixf(.35, 2.05, k)
        top, d = p.stem([(0, 0, -.15), (.05 * k, 0, h * .4), (-.05 * k, -.02, h * .75), (.03, -.05, h)], .032, .024)
        for z, a, q in ((.2, 20, .62), (.42, 200, .66), (.62, -30, .46), (.3, 250, .4)):
            zz = z * h
            sc = q * ease(min(1, max(0, (k - z * .7) * 2.2)))
            if sc > .02:
                p.leaf(Matrix.Translation((.05 * k * (1 - z), 0, zz)) @ Matrix.Rotation(rad(a), 4, 'Z') @ Matrix.Rotation(rad(-34), 4, 'Y'), sc, int(z * 99))
        o = unease(min(1, max(0, (g - .32) / .68)))
        p.flower(Matrix.Translation(top) @ Matrix.Rotation(rad(mixf(12, 52, ease(g))), 4, 'X') @ Matrix.Rotation(.4, 4, 'Z'), mixf(.36, .62, ease(min(1, g * 1.4))), o, 9)
        put(p.done(F))
        studio((0, 0, 1.2), 1.7, power=.95)
        camera((0, 0, 1.24), 1.75, el=6)
        render('enkutatash/stalk', 210, 310, f)


# one petal, turning over as it falls
if wanted('petal'):
    N = 12
    for f in range(N):
        reset()
        F = flora()
        p = Plant()
        w = TAU * f / N
        p.petal(Matrix.Rotation(w, 4, 'X') @ Matrix.Rotation(.5 * math.sin(w), 4, 'Z') @ Matrix.Translation((-.45, 0, 0)), .9, .28, 1, Random(4), droop=16)
        put(p.done(F))
        studio((0, 0, 0), .8)
        camera((0, 0, 0), 1.12, el=20)
        render('enkutatash/petal', 96, 96, f)


# ---------- The rope: a garland of adey abeba that can be repeated; the page bends it ----------
def garland(seed=5):
    reset()
    F = flora()
    r = Random(seed)
    L = 5.6
    flowers = []
    for i in range(9):
        p = Plant()
        p.flower(Matrix.Identity(4), 1, [1, .97, 1, .9, 1, .74, 1, .95, .5][i], 20 + i)
        flowers.append(p.done(F))
    leaves = []
    for i in range(5):
        p = Plant()
        p.leaf(Matrix.Identity(4), 1, i)
        leaves.append(p.done(F))
    def wrapped(me, x, y, z, rot, sc):
        for s in (-L, 0, L):
            if -1.2 < x + s < L + 1.2:
                put(me, (x + s, y, z), rot, sc)
    p = Plant()
    p.stem([(-1.5, .1, 0), (0, .1, 0), (L / 2, .1, 0), (L, .1, 0), (L + 1.5, .1, 0)], .07)
    put(p.done(F))
    n = 64
    for i in range(n):
        x = (i + r.random()) / n * L
        a = r.uniform(0, 360)
        wrapped(r.choice(leaves), x, r.uniform(-.02, .14), 0, (r.uniform(-30, 30) + 90, r.uniform(-40, 40), a), r.uniform(.42, .64))
    n = 15
    for i in range(n):
        x = (i + .5) / n * L + r.uniform(-.08, .08)
        z = (.15 if i % 2 else -.14) + r.uniform(-.05, .05)
        k = r.uniform(.3, .43) * (1.05 if i % 3 == 0 else 1)
        wrapped(flowers[i % 8], x, -.12 - r.uniform(0, .16), z, (r.uniform(48, 108), r.uniform(-28, 28), r.uniform(0, 360)), k)
    for i in range(12):
        x = (i + r.random()) / 12 * L
        wrapped(flowers[8], x, -.1, r.choice((-1, 1)) * r.uniform(.28, .4), (90 + r.uniform(-60, 60), r.uniform(-60, 60), 0), r.uniform(.2, .28))
    studio((L / 2, 0, 0), 2.3, power=.95)
    camera((L / 2, 0, 0), L, persp=False, el=0)
    render('enkutatash/garland', 1400, 270)


if wanted('garland'):
    garland()


# ---------- What hangs from it: a posy, and a cotton tassel ----------
if wanted('posy'):
    reset()
    F = flora()
    r = Random(3)
    p = Plant()
    for i, (x, z, k, a) in enumerate(((0, -.95, .42, 0), (-.34, -.78, .36, -30), (.36, -.74, .37, 30), (-.13, -.52, .3, -14), (.2, -.46, .28, 18))):
        end, d = p.stem([(0, .05, .12), (x * .5, .02, z * .45), (x, -.04 * i, z + .06)], .022, .018)
        p.flower(Matrix.Translation((x, -.1 - .05 * i, z)) @ Matrix.Rotation(rad(a), 4, 'Y') @ Matrix.Rotation(rad(104), 4, 'X') @ Matrix.Rotation(i, 4, 'Z'), k, 1 if i != 3 else .8, 40 + i)
    for i in range(9):
        a = rad(-90 + (i - 4) * 27 + r.uniform(-8, 8))
        p.leaf(Matrix.Translation((0, .06, -.2 - .03 * i)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Rotation(rad(-80), 4, 'X'), r.uniform(.5, .72), i)
    put(p.done(F))
    red, gold = mat('#d32a1c', .5, sheen=.5), mat('#f6b912', .4, sheen=.4)
    lathe([(.07, -.1), (.085, -.07), (.085, .07), (.07, .1)], red, (0, .04, -.02), n=30)
    for k in (-1, 1):
        tube([(0, -.03, 0), (k * .16, -.06, .12), (k * .3, -.05, .05), (k * .01, -.05, -.01)], .034, red, flat=.4, n=12)
        tube([(0, -.05, 0), (k * .1, -.07, -.16), (k * .17, -.06, -.32)], .034, gold if k > 0 else red, flat=.4, n=12)
    studio((0, 0, -.5), 1.0)
    camera((0, 0, -.5), 1.62, el=2)
    render('enkutatash/posy', 210, 210)

if wanted('tassel'):
    reset()
    r = Random(2)
    cot = mat('#fbf6ea', .8, sheen=.6)
    col = [mat('#0c7a3c', .5, sheen=.5), mat('#f6b912', .5, sheen=.5), mat('#d32a1c', .5, sheen=.5)]
    tube([(0, 0, .3), (0, 0, 0)], .03, cot, n=10)
    ball((0, 0, .0), (.17, .17, .16), cot)
    for i, (z, c) in enumerate(((-.12, 0), (-.18, 1), (-.24, 2))):
        tube([(math.cos(a) * .135, math.sin(a) * .135, z) for a in [TAU * k / 20 for k in range(21)]], .036, col[c], caps=False, n=10, sub=2)
    for i in range(110):
        a, q = r.uniform(0, TAU), math.sqrt(r.random())
        x, y = math.cos(a) * q, math.sin(a) * q
        ln = r.uniform(.82, .95)
        tube([(x * .12, y * .12, -.22), (x * .2, y * .2, -.5), (x * .25 + r.uniform(-.02, .02), y * .25, -.26 - ln)], .014, cot if i % 5 else col[i // 5 % 3], n=6, sub=3)
    studio((0, 0, -.4), .95)
    camera((0, 0, -.45), .8, el=2)
    render('enkutatash/tassel', 120, 270)


# ---------- Cloth with real tibeb woven into it ----------
WOVEN = os.path.join(OUT, 'enkutatash')              # the bands the loom made (run this file with plain python first)


def woven(name, nx, ny=1, rough=.6):
    """The woven band as a material; it repeats nx times around and ny times up (needs a UV map)."""
    m = bpy.data.materials.new('woven')
    m.use_nodes = True
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    uv, mp, im = t.nodes.new('ShaderNodeUVMap'), t.nodes.new('ShaderNodeMapping'), t.nodes.new('ShaderNodeTexImage')
    im.image = bpy.data.images.load(os.path.join(WOVEN, name + '.png'), check_existing=True)
    mp.inputs['Scale'].default_value = (nx, ny, 1)
    t.links.new(uv.outputs[0], mp.inputs[0])
    t.links.new(mp.outputs[0], im.inputs[0])
    t.links.new(im.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = .3
    u = t.nodes.new('ShaderNodeBump')
    u.inputs['Strength'].default_value = .35
    u.inputs['Distance'].default_value = .01
    t.links.new(im.outputs[0], u.inputs['Height'])
    t.links.new(u.outputs[0], b.inputs['Normal'])
    return m


def drape(rows, m, parent=None, n=96, thick=.012):
    """Turned cloth with folds. rows: [(radius, height, fold depth, folds, phase, x shift, y shift)], and a UV map around and up."""
    b = bmesh.new()
    uv = b.loops.layers.uv.new('UVMap')
    V = []
    for r, z, f, k, ph, dx, dy in rows:
        V.append([b.verts.new((dx + math.cos(a) * r * (1 + f * math.sin(k * a + ph)), dy + math.sin(a) * r * (1 + f * math.sin(k * a + ph)), z)) for a in [TAU * j / n for j in range(n)]])
    z0, z1 = rows[0][1], rows[-1][1]
    for i in range(len(rows) - 1):
        for j in range(n):
            k = (j + 1) % n
            f = b.faces.new((V[i][j], V[i][k], V[i + 1][k], V[i + 1][j]))
            f.smooth = True
            va, vb = (rows[i][1] - z0) / (z1 - z0), (rows[i + 1][1] - z0) / (z1 - z0)
            for l, c in zip(f.loops, ((j / n, va), ((j + 1) / n, va), ((j + 1) / n, vb), (j / n, vb))):
                l[uv].uv = c
    me = bpy.data.meshes.new('d')
    b.to_mesh(me)
    b.free()
    o = obj(me, m, parent=parent)
    if thick:
        o.modifiers.new('t', 'SOLIDIFY').thickness = thick
    return o


# ---------- The girls who sing Abebayehosh from door to door ----------
SKINS = {'a': '#bf8460', 'b': '#ab7150', 'c': '#b57b5c'}


def skin_mat(c=None):
    """Warm skin with a soft shine. Without a colour it reads the one painted on the mesh."""
    m = mat(c or '#a66a40', .46, sss=.1, coat=.0) if c else bpy.data.materials.new('skin')
    if not c:
        m.use_nodes = True
        t = m.node_tree
        b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        v = t.nodes.new('ShaderNodeVertexColor')
        v.layer_name = 'Col'
        t.links.new(v.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value = .46
        b.inputs['Subsurface Weight'].default_value = .1
        b.inputs['Subsurface Radius'].default_value = (.09, .045, .03)
        b.inputs['Subsurface Scale'].default_value = .25
    return m


def grid(P, m, parent=None, col=None, wrap=False):
    """A sheet of points (rows, columns, 3) as a smooth surface, with a colour for each point if given."""
    h, w = P.shape[:2]
    i = np.arange(h * w).reshape(h, w)
    j = np.roll(i, -1, 1) if wrap else i[:, 1:]
    i = i if wrap else i[:, :-1]
    F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('g')
    me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist())
    if col is not None:
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', np.concatenate([col.reshape(-1, 3), np.ones((h * w, 1))], 1).astype('f').ravel())
    return obj(me, m, parent=parent)


def bump(y, z, y0, z0, ry, rz):
    return np.exp(-((y - y0) / ry) ** 2 - ((z - z0) / rz) ** 2)


step = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
HAIR_P, HAIR_N = np.array((.13, 0, .148)), np.array((-.766, 0, .643))         # hair grows behind this plane


def skull(d):
    """How far the head reaches in each direction: a round skull with full cheeks, a small chin and a button nose."""
    r1 = 1 / np.sqrt((d[..., 0] / .2) ** 2 + (d[..., 1] / .196) ** 2 + (d[..., 2] / .205) ** 2)
    c, e = np.array((.045, 0, -.07)), np.array((.155, .15, .128))
    A, B, C = ((d / e) ** 2).sum(-1), (d * c / e ** 2).sum(-1), ((c / e) ** 2).sum() - 1
    r2 = (B + np.sqrt(B * B - A * C)) / A
    r = np.log(np.exp(r1 * 70) + np.exp(r2 * 70)) / 70 - .004
    p = d * r[..., None]
    y, z, f = np.abs(p[..., 1]), p[..., 2], step(p[..., 0] / .1)
    r = r + f * (.017 * bump(y, z, .098, -.052, .042, .034)                    # cheeks, lifted by the smile
                 + .008 * bump(y, z, 0, -.158, .036, .024)                     # chin
                 - .009 * bump(y, z, .076, .012, .04, .034)                    # eye sockets
                 + .005 * bump(y, z, .07, .078, .05, .018)                     # brow
                 + .024 * bump(y, z, 0, -.034, .021, .0165)                   # nose
                 + .013 * bump(y, z, .0225, -.0385, .012, .0105)
                 + .003 * bump(y, z, 0, -.004, .016, .034))
    return r


def on_face(y, z, up=0):
    """The point of the face at y, z (seen from the front), lifted a little off the skin."""
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float))
    lo, hi = np.zeros(y.shape), np.full(y.shape, .4)
    for _ in range(30):
        x = (lo + hi) / 2
        q = np.stack([x, y, z], -1)
        n = np.linalg.norm(q, axis=-1)
        out = n > skull(q / n[..., None])
        lo, hi = np.where(out, lo, x), np.where(out, x, hi)
    q = np.stack([(lo + hi) / 2, y, z], -1)
    return q + np.asarray(up)[..., None] * q / np.linalg.norm(q, axis=-1)[..., None]


def plait(path, out, w=.0145, gap=.0125, seed=0):
    """Knots of a braid along a path: left, right, left, right, each lying over the last. out: which way is off the head."""
    P = np.asarray(path, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = max(3, int(L[-1] / gap))
    at = np.linspace(0, L[-1], n)
    C = np.stack([np.interp(at, L, P[:, i]) for i in range(3)], 1)
    U = np.stack([np.interp(at, L, out[:, i]) for i in range(3)], 1)
    T = np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    S = np.cross(U, T)
    S /= np.linalg.norm(S, axis=1)[:, None]
    U = np.cross(T, S)
    k = np.minimum(1, np.minimum(np.arange(n) + 1.6, (n - np.arange(n)) * .35 + 1.2) / 3)         # thin where it starts and ends
    a, b = np.meshgrid(np.linspace(0, TAU, 10, endpoint=False), np.linspace(.0, math.pi, 7))
    ball_ = np.stack([np.cos(b), np.sin(b) * np.cos(a), np.sin(b) * np.sin(a)], -1).reshape(-1, 3)
    i = np.arange(70).reshape(7, 10)
    j = np.roll(i, -1, 1)
    F0 = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    V, F = [], []
    for q in range(n):
        g = 1 if q % 2 else -1
        ang = g * .62
        t2, s2 = T[q] * math.cos(ang) - S[q] * math.sin(ang), T[q] * math.sin(ang) + S[q] * math.cos(ang)
        c = C[q] + S[q] * g * w * .36 * k[q]
        V.append(c + ball_[:, :1] * t2 * w * 1.12 * max(.8, k[q]) + ball_[:, 1:2] * s2 * w * .66 * k[q] + ball_[:, 2:] * U[q] * w * .74 * k[q])
        F.append(F0 + q * 70)
    return np.concatenate(V), np.concatenate(F)


def face(hd, tone, sing, shut, s):
    """A happy face. sing: how wide the mouth is open (0 is a closed smile). shut: eyes closed with joy."""
    skin = np.array(lin(tone))
    mixc = lambda a, c, k: a * (1 - k[..., None]) + np.array(lin(c)) * k[..., None]
    # the smile: both corners high, the lower lip swings down when she sings
    w, zc = .07 - .004 * sing, -.0705
    upper = lambda y: zc - .0165 * (1 - np.minimum(1, np.abs(y / w)) ** 2)
    lower = lambda y: zc - (.0185 + .056 * sing) * (1 - np.minimum(1, np.abs(y / w)) ** 2.3)
    # skin, scalp and the inside of the mouth are one mesh, finest around the face
    th = np.concatenate([np.linspace(1e-5, 1.15, 230), np.linspace(1.17, math.pi - .004, 110)])
    ph = np.linspace(0, TAU, 320, endpoint=False)
    T, H = np.meshgrid(th, ph, indexing='ij')
    d = np.stack([np.cos(T), np.sin(T) * np.cos(H), np.sin(T) * np.sin(H)], -1)
    r = skull(d)
    p = d * r[..., None]
    y, z, front = p[..., 1], p[..., 2], p[..., 0] > .05
    room = np.where(front & (np.abs(y) < w), np.minimum(upper(y) - z, z - lower(y)), -1)
    inside = step(room / .005)
    corner = bump(np.abs(y), z, w + .006, zc + .001, .011, .012) * front
    r = r - .05 * inside - .0055 * corner
    p = d * r[..., None]
    col = np.broadcast_to(skin, p.shape)
    ya = np.abs(y)
    col = mixc(col, '#d0643c', .42 * bump(ya, z, .108, -.05, .034, .026) * front)
    col = mixc(col, '#c56a45', .3 * bump(ya, z, 0, -.036, .03, .02) * front)
    col = mixc(col, '#5b2f1c', .3 * corner)
    grow = ((p - HAIR_P) @ HAIR_N) + .004 * np.sin(H * 9)
    col = mixc(col, '#3d241a', .86 * step(grow / .02))
    col = mixc(col, '#3a0d0c', step(room / .0025))
    grid(p, skin_mat(), hd, col, wrap=True)
    # teeth and tongue
    Y, K = np.meshgrid(np.linspace(-.84, .84, 41) * w, np.linspace(0, 1, 9))
    tall = (.013 + .0085 * sing) * np.sqrt(np.clip(1 - (Y / w) ** 2, .02, 1))
    Z = upper(Y) + .004 - K * (tall + .004)
    Z = np.maximum(Z, lower(Y) - .002)
    grid(on_face(Y, Z, -.0035 - .004 * K ** 3), mat('#fffaf2', .3, coat=.3, emit=.12), hd)
    if sing > .25:
        q = on_face(0, float(lower(0)) + .001, -.03)
        ball(tuple(q), (.026, .034, .0185 * min(1, sing + .1)), mat('#c9685f', .5, coat=.15), hd)
    lips = lambda f, up, lift: [tuple(v) for v in on_face(np.linspace(-1, 1, 13) * w, f(np.linspace(-1, 1, 13) * w) + up, lift)]
    prof = np.sin(np.linspace(.0, math.pi, 13)) ** .7
    rose = mat({'a': '#a4573f', 'b': '#8d4a35', 'c': '#99523c'}[{v: k for k, v in SKINS.items()}[tone]], .42, sss=.08, coat=.08)
    bow = 1 - .22 * np.exp(-(np.linspace(-1, 1, 13) / .1) ** 2)
    tube(lips(upper, .0025, .0005), list(.0026 + .0034 * prof * bow), rose, hd, n=12, sub=4)
    tube(lips(lower, -.003, .0005), list(.0026 + .0044 * prof), rose, hd, n=12, sub=4)
    # eyes: dark and shining, with lids; the lower ones are pushed up by the smile
    lid, lash = skin_mat(tone), mat('#160c08', .45)
    for g in (-1, 1):
        c = on_face(g * .076, .012)
        e = empty(tuple(c + np.array((-.0215, 0, 0))), (0, 0, g * 15), hd)
        R = np.array((.036, .0465, .053))
        A, B = np.meshgrid(np.concatenate([np.linspace(0, .34, 6), np.linspace(.35, .37, 3), np.linspace(.4, .7, 8), np.linspace(.71, .74, 3), np.linspace(.8, 1.9, 14)]), np.linspace(0, TAU, 64, endpoint=False), indexing='ij')
        look_y, look_z = -g * .13, -.05
        q = np.stack([np.cos(A), np.sin(A) * np.cos(B), np.sin(A) * np.sin(B)], -1)
        q = q @ np.array(Matrix.Rotation(look_y, 3, 'Z')) @ np.array(Matrix.Rotation(look_z, 3, 'Y'))
        k = np.broadcast_to(np.array(lin('#fffdf8')), q.shape)
        glow = np.clip(.5 - np.sin(B) * .6, 0, 1) * step((A - .34) / .3)              # the iris lights up below
        iris = np.array(lin('#2b1409')) * (1 - glow[..., None]) + np.array(lin('#8a4a1e')) * glow[..., None]
        k = np.where((A < .725)[..., None], iris, k)
        k = np.where((A > .66)[..., None] & (A < .725)[..., None], np.array(lin('#1c0d06')), k)
        k = np.where((A < .36)[..., None], np.array(lin('#070302')), k)
        m = bpy.data.materials.new('eye')
        m.use_nodes = True
        t = m.node_tree
        b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        v = t.nodes.new('ShaderNodeVertexColor')
        v.layer_name = 'Col'
        t.links.new(v.outputs[0], b.inputs['Base Color'])
        b.inputs['Roughness'].default_value, b.inputs['Specular IOR Level'].default_value = .3, .12
        grid(q * R, m, e, k, wrap=True)
        if shut < .6:
            for (yy, zz, rr) in ((.3, .42, .0088), (-.26, -.3, .004)):
                xx = math.sqrt(max(0, 1 - yy * yy - zz * zz))
                ball((xx * R[0] * 1.03, yy * R[1], zz * R[2]), (.003, rr, rr), mat('#ffffff', .3, emit=1.3), e, seg=18)
        f = np.linspace(-1.38, 1.38, 37)                                             # across the eye; the outer corner sits higher
        tilt = .1 * np.sin(f) * g
        up_, lo_ = .72 - .1 * f ** 2 + tilt, -.27 - .3 * f ** 2 + tilt
        meet = .02 - .3 * f ** 2 + tilt
        up_, lo_ = up_ + (meet - up_) * shut, lo_ + (meet - .03 - lo_) * shut
        for edge, end in ((up_, 1.75), (lo_, -1.75)):
            u = np.linspace(0, 1, 14)[:, None]
            la = edge[None] * (1 - u) + end * u
            puff = 1.075 + .03 * np.sin(np.clip(u * 3, 0, 1) * math.pi)
            q = np.stack([np.cos(f)[None] * np.cos(la), np.broadcast_to(np.sin(f), la.shape), np.cos(f)[None] * np.sin(la)], -1) * puff[..., None]
            grid(q * R, lid, e)
        q = np.stack([np.cos(f) * np.cos(up_), np.sin(f), np.cos(f) * np.sin(up_)], -1) * 1.1 * R
        q = q[2:-2] if g > 0 else q[2:-2][::-1]                                      # from the nose outwards
        tube([tuple(v) for v in q[::4]], list(np.linspace(.0018, .0052, len(q[::4]))), lash, e, n=8, sub=4)
        for i, (back, ln) in enumerate(((3, .013), (7, .0125), (11, .011))):
            a = Vector(q[-1 - back])
            dirn = Vector((.35, g * (1 - i * .22), .55 + i * .3)).normalized()
            tube([a, a + dirn * ln * .6, a + dirn * ln + Vector((0, 0, .003))], [.0032, .0022, .001], lash, e, n=6, sub=3)
        # brows: calm and a little arched, thicker by the nose
        yy = np.linspace(.036, .122, 7)
        zz = .087 + .0135 * np.sin(np.linspace(.12, 1, 7) * math.pi * .86) + .004 * sing
        tube([tuple(v) for v in on_face(g * yy, zz, .001)], [.006, .0078, .0078, .007, .0058, .0044, .0022], mat('#2a1912', .75), hd, n=10, sub=4, flat=.6)
        # ears with small gold drops
        blend([ball((-.004, g * .197, -.022), (.03, .019, .042), None, hd), ball((.006, g * .204, -.05), (.018, .014, .018), None, hd)], .005, lid, 4)
        ball((.008, g * .213, -.078), .0135, mat('#f2b632', .2, metal=1), hd, seg=18)
    # shuruba: fine rows plaited tight to the head from the brow to the nape, then free braids with beads
    hair = mat('#1b120e', .42, sheen=.3, bump=.35, scale=160)
    V, F, n0 = [], [], 0
    rows = 13
    for i in range(rows):
        u = (i - (rows - 1) / 2) / ((rows - 1) / 2)
        a = np.radians(np.linspace(0, 212, 260))
        be = u * 1.2 * (1 - .3 * step((a - 1.2) / 2.4))
        dd = np.stack([np.cos(a) * np.cos(be), np.sin(be), np.sin(a) * np.cos(be)], -1)
        q = dd * (skull(dd) + .004)[:, None]
        q, o = q[(q - HAIR_P) @ HAIR_N > .006], dd[(q - HAIR_P) @ HAIR_N > .006]
        end = q[-1]
        sway = .03 * s(-.9 + u)
        x0, y0, z0 = end
        tail = [end, (x0 - .02 - .01 * abs(u), y0 * 1.1, z0 - .05), (x0 - .022 + sway * .4, y0 * 1.2, z0 - .12), (x0 - .012 + sway, y0 * 1.25, z0 - .2 - .02 * (i % 2))]
        tail = np.array([tail[0]] + [list(v) for v in tail[1:]])
        g = np.linspace(0, 3, 40)
        tail = np.stack([np.interp(g, range(4), tail[:, c]) for c in range(3)], 1)
        tail = np.concatenate([tail[:1], (tail[:-2] + tail[1:-1] * 2 + tail[2:]) / 4, tail[-1:]])
        for path, out, wd in ((q, o, .0155), (tail, np.broadcast_to(np.array((-.9, .44 * (1 if u > 0 else -1), .05)), tail.shape), .0165)):
            v_, f_ = plait(path, np.asarray(out), wd, wd * .84)
            V.append(v_)
            F.append(f_ + n0)
            n0 += len(v_)
        tip = Vector(tail[-1])
        for j in range(2):
            ball(tip - Vector((0, 0, .008 + j * .019)), (.0125, .0125, .0105), [mat('#f2b632', .2, metal=1), mat('#d32a1c', .3, coat=1), mat('#0c7a3c', .3, coat=1)][(i + j) % 3], hd, seg=16)
    me = bpy.data.meshes.new('h')
    me.from_pydata(np.concatenate(V).tolist(), [], np.concatenate(F).tolist())
    obj(me, hair, parent=hd)


def girl(t, who='a', walk=True):
    """a carries flowers, b beats the kebero, c (the little one) claps. t runs 0 to 1 and comes back."""
    w = TAU * t
    s = lambda k=0, n=1: math.sin(w * n + k)
    k = 1 if who != 'c' else .84
    root = empty((0, 0, 0), (0, 0, 0), None, k)
    cloth = mat('#fdfaf2', .85, sss=.12, sheen=.5, bump=.12, scale=90)
    skin = skin_mat(SKINS[who])
    gold = mat('#f2b632', .2, metal=1)
    up = .016 * abs(s()) if walk else .01 * (1 + s(0, 2))
    body = empty((0, 0, up), (2.4 * s() if walk else 3.2 * s(), 2.5 if walk else 0, 5 * s(.4) if walk else 0), root)
    # feet under the hem
    shoe = mat('#8a4b22', .5, coat=.3)
    for y, ph in ((-.095, 0), (.095, math.pi)):
        a = s(ph) if walk else 0
        ft = empty((.13 * a + .02, y, .05 + (.05 * max(0, math.cos(w + ph)) if walk else 0)), (0, -16 * a if walk else 0, 0), root)
        tube([(0, 0, .22), (0, 0, .05)], .047, skin, ft, n=14)
        blend([ball((.03, 0, -.015), (.088, .05, .034), None, ft), ball((-.02, 0, .0), (.05, .046, .045), None, ft)], .008, shoe, 3)
    # the dress: a bell of white cotton in soft folds with a tibeb hem, waist and neck
    sw = lambda z: ((.03 * s(-.5) * (1 - z) ** 1.5) if walk else 0, (.018 * s(-.7) * (1 - z)))
    prof = [(.335, .1), (.325, .15), (.3, .24), (.262, .34), (.215, .45), (.172, .54), (.148, .6), (.158, .66), (.166, .73), (.14, .8), (.085, .845), (.06, .86)]
    row = lambda r, z, f=0: (r, z, f * max(0, 1 - z / .56), 11, .5 * s(-.4), *sw(min(1, z / .6)))
    drape([row(r, z, .055) for r, z in prof], cloth, body)
    hem = [row(r + .008, z, .055) for r, z in [(.336, .098), (.331, .125), (.322, .16), (.311, .2)]]
    drape(hem, woven('hem', 9), body)
    drape([(r + .006, z, 0, 1, 0, *sw(1)) for r, z in [(.1505, .575), (.1485, .6), (.1505, .625)]], woven('edge', 14), body)
    # the embroidery down the chest
    pts = [(.158, .64), (.1665, .7), (.163, .75), (.143, .795)]
    b = bmesh.new()
    uv = b.loops.layers.uv.new('UVMap')
    V = [[b.verts.new((math.cos(a) * (r + .007), math.sin(a) * (r + .007), z)) for a in (-.17, -.06, .06, .17)] for r, z in pts]
    for i in range(3):
        for j in range(3):
            f = b.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
            for l, c in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                l[uv].uv = (c[0] / 3, c[1] / 3)
    me = bpy.data.meshes.new('c')
    b.to_mesh(me)
    b.free()
    obj(me, woven('hem', 1.2), parent=body)
    tube([(math.cos(a) * .088, math.sin(a) * .088, .838) for a in [TAU * i / 20 for i in range(21)]], .013, mat('#0c7a3c', .5), body, n=8, sub=2, caps=False)
    # head
    hd = empty((.012, 0, 1.045), (4 * s(1.1), -4 + 3 * s(.6, 2), (-20 if walk else -8) + 4 * s(.8)), body)
    tube([(-.01, 0, -.24), (0, 0, -.12)], .056, skin, hd, n=16)
    beat = {'a': 0, 'b': 1.9, 'c': 4.1}[who]                      # each sings in her own time
    sing = .5 + .5 * s(.4 + beat, 2)
    shut = 0 if walk else max(0, 1 - abs(((t - {'a': .42, 'b': .72, 'c': .58}[who]) * 12)) / 1.6)
    face(hd, SKINS[who], sing ** 1.3, min(1, shut * 1.7), s)
    # a daisy behind the ear
    F = flora()
    p = Plant()
    p.flower(Matrix.Translation((.05, -.222, .085)) @ Matrix.Rotation(rad(82), 4, 'X') @ Matrix.Rotation(rad(24), 4, 'Y'), .078, 1, 5, fine=False)
    put(p.done(F), parent=hd)

    def arm(y, elbow, hand, r0=.05):
        sh = Vector((0, y * .13, .775))
        tube([sh, sh.lerp(Vector(elbow), .55), elbow], [.062, .066, .058], cloth, body, n=18)          # a wide short sleeve
        e, h = Vector(elbow), Vector(hand)
        d = (h - e).normalized()
        tube([e - d * .02, e.lerp(h, .5), h], [.04, .036, .031], skin, body, n=14)
        tq = d.to_track_quat('Z', 'Y').to_euler()
        g = empty(e + d * .012, [math.degrees(a) for a in tq], body)
        lathe([(.062, -.016), (.064, 0), (.06, .014)], mat('#d32a1c', .5), (0, 0, 0), g, 24)
        ball(h + d * .02, (.043, .038, .043), skin, body)
        return h

    if who == 'a':
        q = .02 * s(.3)
        h1 = arm(-1, (.12, -.215, .6), (.265, -.075, .615 + q))
        arm(1, (.11, .215, .6), (.26, .07, .6 + q))
        g = empty((.285, 0, .6 + q), (0, 16 + 4 * s(.5), 0), body)
        p = Plant()
        rr = Random(8)
        for i in range(11):
            a, q2 = i * 2.4, .038 * math.sqrt(i)
            x, y = math.cos(a) * q2, math.sin(a) * q2
            top = Vector((x * 1.5, y * 1.5, .27 - .5 * q2 + rr.uniform(-.015, .02)))
            p.stem([(x * .2, y * .2, -.15), (x * .3, y * .3, 0), top], .006, n=5, sub=3)
            p.flower(Matrix.Translation(top) @ Vector((x * 5 + .35, y * 5 - .5, 1)).to_track_quat('Z', 'Y').to_matrix().to_4x4(), .084, 1 if i % 4 else .75, i, fine=False)
        for i in range(9):
            a = i * .72
            p.leaf(Matrix.Translation((0, 0, .08)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(rad(-42), 4, 'Y'), .19, i, 4)
        put(p.done(F), parent=g)
    elif who == 'b':
        # the kebero: a two-headed drum, wide end up front, hung from the shoulder
        g = empty((.27, 0, .53), (0, 76, 12), body)
        wood = mat('#a3241c', .45, coat=.4, bump=.1)
        lathe(curve_profile([(.1, -.17), (.125, -.08), (.15, .03), (.158, .12)], 4), wood, (0, 0, 0), g, 48, rot=(0, 0, 0)).rotation_euler = (0, rad(-90), 0)
        g2 = empty((0, 0, 0), (0, -90, 0), g)
        for z, rr in ((.12, .16), (-.17, .103)):
            lathe([(0, z), (rr - .012, z), (rr, z - .008 * (1 if z > 0 else -1))], mat('#ecdcbc', .6, sss=.2), (0, 0, 0), g2, 48)
            tube([(math.cos(a) * rr, math.sin(a) * rr, z * .93) for a in [TAU * i / 24 for i in range(25)]], .009, gold, g2, n=8, sub=2, caps=False)
        for i in range(12):
            a, c = TAU * i / 12, TAU * (i + .5) / 12
            tube([(math.cos(a) * .162, math.sin(a) * .162, .11), (math.cos(c) * .106, math.sin(c) * .106, -.158)], .0045, mat('#f3e6c8', .7), g2, n=6, sub=1)
        tube([(.24, -.13, .6), (.1, -.165, .72), (-.03, -.09, .85), (-.1, .06, .84), (0, .165, .72), (.22, .15, .58)], .012, mat('#0c7a3c', .6), body, n=8)
        b1, b2 = max(0, s(0, 2)), max(0, s(math.pi, 2))
        arm(-1, (.09, -.25, .63), (.27, -.21 - .06 * b1, .6 + .05 * b1))
        arm(1, (.09, .25, .63), (.27, .19 + .06 * b2, .58 + .05 * b2))
    else:
        c = .5 + .5 * s(0, 2)
        arm(-1, (.12, -.2, .61), (.265, -.025 - .1 * c, .71))
        arm(1, (.12, .2, .61), (.265, .025 + .1 * c, .71))
    return root


for who in 'abc':
    if os.environ.get('FACE'):                                        # FACE="0 .4": big close-ups to check the faces, for my eyes only
        for f, t in enumerate(os.environ['FACE'].split()):
            if wanted('face-' + who):
                reset()
                girl(float(t), who, False)
                studio((0, 0, .65), 1.0)
                camera((0, 0, 1.03 if who != 'c' else .87), .56 if who != 'c' else .48, az=62, el=6)
                render('enkutatash/face-' + who, 700, 700, f)
    if wanted('girl-' + who):
        N = 12
        for f in range(0, N, 4 if QUICK else 1):
            reset()
            girl(f / N, who, True)
            studio((0, 0, .65), 1.0)
            camera((.06, 0, .64 if who != 'c' else .55), 1.1 if who != 'c' else .92, az=38, el=6)
            render('enkutatash/girl-' + who, 360, 440, f)
    if wanted('sing-' + who):
        N = 12
        for f in range(0, N, 4 if QUICK else 1):
            reset()
            girl(f / N, who, False)
            studio((0, 0, .65), 1.0)
            camera((.02, 0, .64 if who != 'c' else .55), 1.02 if who != 'c' else .9, az=62, el=6)
            render('enkutatash/sing-' + who, 330, 440, f)


# ---------- The bee, a little full of itself, and a butterfly ----------
def bee(f, n=4):
    w = TAU * f / n
    e = empty((0, 0, 0), (0, 8, 0))
    fuzz, dark = mat('#ffbe1a', .8, sheen=.8, bump=.6, scale=40, sss=.15), mat('#2a1a10', .75, sheen=.6, bump=.6, scale=40)
    rough_up(ball((-.05, 0, 0), (.42, .33, .33), fuzz, e, seg=64), .02, .05)
    for x, r in ((-.02, .332), (-.21, .3)):
        rough_up(tube([(x, math.cos(a) * r, math.sin(a) * r) for a in [TAU * i / 32 for i in range(33)]], .052, dark, e, n=14, sub=2, caps=False), .02, .04)
    tube([(-.44, 0, -.02), (-.54, 0, -.04)], [.05, .008], dark, e)
    h = empty((.34, 0, .06), (0, -6, 0), e)
    rough_up(ball((0, 0, 0), (.235, .245, .235), fuzz, h, seg=48), .014, .05)
    for y in (-1, 1):
        ball((.15, y * .115, .06), (.075, .085, .105), mat('#fffdf6', .15, coat=1), h)
        ball((.21, y * .1, .05), (.032, .042, .058), mat('#0c0705', .06, coat=1), h)
        ball((.238, y * .088, .078), .013, mat('#ffffff', .2, emit=1.5), h, seg=16)
        ball((.17, y * .16, -.075), (.03, .045, .03), mat('#ff8f5a', .7, sss=.3), h)
        tube([(.07, y * .08, .2), (.13, y * .12, .36), (.22, y * .13, .42)], .014, dark, h, n=10)
        ball((.225, y * .13, .425), .034, dark, h, seg=20)
        for x in (-.16, .02, .16):
            tube([(x, y * .16, -.24), (x + .02, y * .22, -.36), (x - .03, y * .2, -.44)], [.024, .02, .024], dark, e, n=8)
        g = empty((-.02, y * .13, .27), (y * (-14 - 46 * math.cos(w)), 0, y * -14), e)
        wing = mat('#f4fbff', .1, coat=1, alpha=.55)
        for (cx, cy, rx, ry) in ((-.06, .36, .2, .37), (-.24, .25, .14, .25)):
            ball((cx, y * cy, .02), (rx, ry, .012), wing, g, (0, 0, y * 18))
    tube([(.2, -.07, -.1), (.232, 0, -.135), (.2, .075, -.085)], .012, dark, h, n=8)
    # a yellow daisy worn as a hat
    p = Plant()
    p.flower(Matrix.Translation((-.02, -.02, .262)) @ Matrix.Rotation(rad(20), 4, 'X') @ Matrix.Rotation(rad(-6), 4, 'Y'), .25, 1, 2)
    put(p.done(flora()), parent=h)


if wanted('bee'):
    for f in range(4):
        reset()
        bee(f)
        studio((0, 0, 0), .85)
        camera((.03, 0, .1), 1.42, az=34, el=10)
        render('enkutatash/bee', 180, 180, f)


def butterfly(t):
    a = -(8 + 64 * (.5 + .5 * math.cos(TAU * t)))
    ink = mat('#24140c', .6, sheen=.4)
    e = empty((0, 0, 0), (0, -18, 0))
    tube([(-.3, 0, -.02), (-.1, 0, 0), (.1, 0, .02), (.2, 0, .04)], [.02, .034, .045, .03], ink, e, n=12)
    ball((.24, 0, .05), .042, ink, e)
    for y in (-1, 1):
        tube([(.26, y * .015, .07), (.36, y * .06, .16), (.42, y * .1, .17)], .006, ink, e, n=6)
        ball((.42, y * .1, .17), .013, ink, e, seg=12)
        g = empty((.02, y * .02, .02), (y * a, 0, 0), e)
        up = [(.1, 0), (.24, .1), (.4, .34), (.42, .52), (.3, .58), (.1, .5), (-.04, .3), (-.06, .06)]
        lo = [(.0, .02), (-.06, .22), (-.1, .4), (-.24, .44), (-.38, .34), (-.36, .18), (-.2, .04)]
        for pts, c, spots in ((up, '#ff9d14', ((.33, .47, .034), (.24, .52, .024), (.36, .38, .02))), (lo, '#ffc42a', ((-.28, .36, .03), (-.18, .39, .022)))):
            P = [(q[0] + 5, q[1]) for q in curve_profile([(x + 5, z) for x, z in pts + pts[:1]], 6)][:-1]
            P = [(x - 10, z) for x, z in P]
            cx, cz = sum(x for x, _ in P) / len(P), sum(z for _, z in P) / len(P)
            q = lambda k, d, c_: slab([(cx + (x - cx) * k, y * (cz + (z - cz) * k)) for x, z in P][::y], d, c_, (0, 0, 0), .003, g, rot=(-90 * 1, 0, 0) if False else (90, 0, 0), smooth=False)
            q(1, .010, ink)
            q(.8, .016, mat(c, .5, sheen=.4))
            q(.42, .02, mat('#ffe27a', .5, sheen=.4))
            for sx, sz, sr in spots:
                for zz in (.007, -.007):
                    ball((sx, -y * sz if False else y * sz * -1, zz), (sr, sr, .004), mat('#fff8e6', .5), g, seg=16)
    return e


if wanted('butterfly'):
    N = 10
    for f in range(N):
        reset()
        butterfly(f / N)
        studio((0, 0, 0), .8)
        camera((0, 0, .12), 1.3, az=28, el=34)
        render('enkutatash/butterfly', 170, 170, f)


# =====================================================================================================================
#  The land: green highlands after the rains, yellow with adey abeba
# =====================================================================================================================
def sun(frm, power, color, soft=3):
    d = bpy.data.lights.new('s', 'SUN')
    d.energy, d.color, d.angle = power, lin(color), rad(soft)
    o = bpy.data.objects.new('s', d)
    o.rotation_euler = (-Vector(frm)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(o)


def sky_light(night):
    if night:                                    # New Year's Eve: a big moon behind the hills, the warmth of fires in front
        sun((4, 7, 6), 3.2, '#a9cddb', 6)
        sun((-6, -8, 5), 1.9, '#ffdcae', 14)
        world(strength=.75, top='#5f8088', low='#4a3a26')
    else:                                        # the first clear morning after the rains
        sun((-6, -6, 7), 3.5, '#fff0cf', 5)
        sun((7, 8, 5), .9, '#d9ecff', 20)
        world(strength=.72, top='#e6f3ff', low='#d6d9ae')


def land_mat(near, far, haze, y0, y1, gold=.5, night=False):
    """Grass that turns blue with distance, with clouds of yellow flowers on it."""
    m = bpy.data.materials.new('land')
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    geo, sep = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ')
    L(geo.outputs['Position'], sep.inputs[0])

    def noise(scale, lo, hi, detail=4):
        n, r = N('ShaderNodeTexNoise'), N('ShaderNodeMapRange')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        r.interpolation_type = 'SMOOTHSTEP'
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = lo, hi
        L(geo.outputs['Position'], n.inputs['Vector'])
        L(n.outputs[0], r.inputs['Value'])
        return r.outputs[0]

    def mixc(fac, a, c):
        n = N('ShaderNodeMix')
        n.data_type = 'RGBA'
        cs = [i for i in n.inputs if i.type == 'RGBA']
        for sock, v in zip(cs, (a, c)):
            if isinstance(v, str):
                sock.default_value = (*lin(v), 1)
            else:
                L(v, sock)
        f = next(i for i in n.inputs if i.type == 'VALUE' and i.enabled)
        if isinstance(fac, (int, float)):
            f.default_value = fac
        else:
            L(fac, f)
        return next(o for o in n.outputs if o.type == 'RGBA')

    def times(a, c):
        n = N('ShaderNodeMath')
        n.operation = 'MULTIPLY'
        L(a, n.inputs[0])
        if isinstance(c, (int, float)):
            n.inputs[1].default_value = c
        else:
            L(c, n.inputs[1])
        return n.outputs[0]
    dist = N('ShaderNodeMapRange')
    dist.inputs['From Min'].default_value, dist.inputs['From Max'].default_value = y0, y1
    L(sep.outputs['Y'], dist.inputs['Value'])
    col = mixc(noise(.7, .35, .65), near, far)
    col = mixc(times(times(noise(.33, .52, .62), noise(9, .42, .6, 6)), gold), col, '#c99a17' if night else '#f7c21c')
    col = mixc(times(dist.outputs[0], .66), col, haze)
    L(col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .9
    b.inputs['Sheen Weight'].default_value = .2
    u, n = N('ShaderNodeBump'), N('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 14
    n.inputs['Detail'].default_value = 6
    u.inputs['Strength'].default_value = .5
    u.inputs['Distance'].default_value = .06
    L(geo.outputs['Position'], n.inputs['Vector'])
    L(n.outputs[0], u.inputs['Height'])
    L(u.outputs[0], b.inputs['Normal'])
    return m


def tuft_meshes(mats, seed=1, tall=.34, k=4, blades=26, spread=.16):
    out = []
    r = Random(seed)
    for _ in range(k):
        b = bmesh.new()
        for i in range(blades):
            a, q = r.uniform(0, TAU), spread * math.sqrt(r.random())
            x, y = q * math.cos(a), q * math.sin(a)
            h, w = tall * r.uniform(.5, 1.1), r.uniform(.007, .013)
            lx, ly = r.uniform(-.5, .5) * h, r.uniform(-.5, .3) * h
            c = r.uniform(0, TAU)
            sx, sy = math.cos(c) * w, math.sin(c) * w
            V = []
            for j in range(4):
                u = j / 3
                ww = 1 - u * .92
                V.append((b.verts.new((x + lx * u * u - sx * ww, y + ly * u * u - sy * ww, h * u * (1 - .16 * u))), b.verts.new((x + lx * u * u + sx * ww, y + ly * u * u + sy * ww, h * u * (1 - .16 * u)))))
            mi = r.randrange(len(mats))
            for (p0, p1), (q0, q1) in zip(V, V[1:]):
                b.faces.new((p0, p1, q1, q0)).material_index = mi
        me = bpy.data.meshes.new('tuft')
        b.to_mesh(me)
        b.free()
        for m in mats:
            me.materials.append(m)
        out.append(me)
    return out


def flower_plants(F, k=9, seed=3, fine=False, lo=.32, hi=.62):
    out = []
    r = Random(seed)
    for i in range(k):
        p = Plant()
        for j in range(r.choice((1, 1, 2, 3))):
            h = r.uniform(lo, hi)
            dx, dy = r.uniform(-.13, .13), r.uniform(-.1, .1)
            top, d = p.stem([(0, 0, -.05), (dx * .3, dy * .3, h * .5), (dx, dy, h)], .009, .007, n=5, sub=3)
            tilt = Vector((r.uniform(-.5, .5) + dx, -r.uniform(.45, 1.5), r.uniform(.7, 1.1)))
            o = 1 if r.random() < .8 else r.uniform(.3, .8)
            p.flower(Matrix.Translation(top) @ tilt.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, 6), 4, 'Z'), r.uniform(.12, .165) * (1 if o > .7 else .8), o, r.randrange(999), fine=fine)
            p.leaf(Matrix.Translation((dx * .3, dy * .3, h * .35)) @ Matrix.Rotation(r.uniform(0, TAU), 4, 'Z') @ Matrix.Rotation(-.5, 4, 'Y'), r.uniform(.2, .3), r.randrange(99), 4)
        out.append(p.done(F))
    return out


def canopy(mats, blobs, leaf=.05, n=900, seed=1, droop=0):
    """Leaves scattered over a handful of balls."""
    r = Random(seed)
    b = bmesh.new()
    tot = sum(q[3] ** 2 for q in blobs)
    for (cx, cy, cz, R, *sq) in blobs:
        sz = sq[0] if sq else 1
        for i in range(int(n * R * R / tot)):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
            q = R * r.uniform(.72, 1.06)
            p = Vector((cx + d.x * q, cy + d.y * q, cz + d.z * q * sz))
            a = (d + Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1) - droop)) * .9).normalized()
            c = a.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))).normalized()
            ln, w = leaf * r.uniform(.8, 1.5), leaf * .38
            V = [b.verts.new(p), b.verts.new(p + a * ln * .5 + c * w), b.verts.new(p + a * ln), b.verts.new(p + a * ln * .5 - c * w)]
            b.faces.new(V).material_index = r.randrange(len(mats))
    me = bpy.data.meshes.new('canopy')
    b.to_mesh(me)
    b.free()
    for m in mats:
        me.materials.append(m)
    return me


def eucalyptus(mats, bark, h=2.6, seed=1):
    """The tall thin trees that stand all over Entoto."""
    r = Random(seed)
    e = empty()
    lean = r.uniform(-.12, .12)
    tube([(0, 0, -.1), (lean * .3, 0, h * .4), (lean, 0, h * .85)], [.045 * h / 2.6, .034 * h / 2.6, .012], bark, e, n=8)
    B = []
    for i in range(9):
        f = .3 + .68 * i / 8
        R = h * .085 * math.sin((.16 + .8 * (f - .3) / .7) * math.pi) ** .7 + .045
        a = i * 2.4
        B.append((lean * f + math.cos(a) * R * 1.15, math.sin(a) * R * 1.15, h * f, R, 1.2))
    o = put(canopy(mats, B, .085, 1500, seed, .5), parent=e)
    for (x, y, z, R, s) in B:
        ball((x, y, z), (R * .72, R * .72, R * .9), mats[0], e, seg=12)
    return e


def girar(mats, bark, h=1.6, seed=1):
    """A flat-topped acacia."""
    r = Random(seed)
    e = empty()
    B = []
    for i in range(5):
        a = TAU * i / 5 + r.uniform(-.3, .3)
        q = h * r.uniform(.34, .5)
        x, y, z = math.cos(a) * q, math.sin(a) * q * .7, h * r.uniform(.84, .98)
        tube([(0, 0, h * .3), (x * .4, y * .4, h * .62), (x, y, z)], [.05 * h, .032 * h, .015 * h], bark, e, n=8)
        B.append((x, y, z + .03, h * .3, .34))
    B.append((0, 0, h * 1.02, h * .36, .34))
    tube([(0, 0, -.1), (.02, 0, h * .2), (0, 0, h * .34)], [.085 * h, .062 * h, .055 * h], bark, e, n=10)
    for (x, y, z, R, s) in B:
        ball((x, y, z), (R * .8, R * .8, R * .24), mats[0], e, seg=14)
    put(canopy(mats, B, .06, 2600, seed), parent=e)
    return e


def thatch(R, H, z, seed=1, tiers=6, rows=430):
    """Grass laid in rings, each ring over the one below it."""
    r = Random(seed)
    b = bmesh.new()
    for t in range(tiers):
        f0, f1 = t / tiers, min(1, (t + 1.75) / tiers)
        for i in range(int(rows * (1 - f0 * .72))):
            a = TAU * (i + r.random()) / int(rows * (1 - f0 * .72))
            jit = r.uniform(-.05, .03)
            pts = []
            for u in (0, .35, .7, 1):
                f = mixf(f0 - .035 + jit, f1, u)
                rr = R * (1 - f) ** .92 + .02 + (.05 if u == 0 else .035 if u < .5 else 0) * R
                pts.append(Vector((math.cos(a) * rr, math.sin(a) * rr, z + H * f + .03 * (1 - u))))
            w = R * .0125 * r.uniform(.6, 1.5) * (1 - f0 * .3)
            sd = Vector((-math.sin(a), math.cos(a), r.uniform(-.2, .2)))
            nn = Vector((math.cos(a), math.sin(a), .5)) * w * .7
            V = [(b.verts.new(p - sd * w * (1 - .35 * j / 3)), b.verts.new(p + nn), b.verts.new(p + sd * w * (1 - .35 * j / 3))) for j, p in enumerate(pts)]
            mi = r.choice((0, 0, 1, 2))
            for A, B_ in zip(V, V[1:]):
                b.faces.new((A[0], A[1], B_[1], B_[0])).material_index = mi
                b.faces.new((A[1], A[2], B_[2], B_[1])).material_index = mi
    me = bpy.data.meshes.new('thatch')
    b.to_mesh(me)
    b.free()
    for c in ('#d2a24e', '#b98638', '#e6be6c'):
        me.materials.append(mat(c, .9))
    o = put(me)
    ball((0, 0, 0), .01, mat('#7a5524', .9), o)
    c = lathe([(R * .93, z + .02), (R * .5, z + H * .5), (.02, z + H * .98)], mat('#7a5524', .9), n=48, parent=o)
    return o


def ember(e=1.0, c='#ff3a00'):
    m = mat('#1c0400', .9, bump=.5, scale=20, mix='#2a0800', mixscale=7 + e)
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Emission Color'].default_value = (*lin(c), 1)
    b.inputs['Emission Strength'].default_value = e
    return m


def tukul(x, y, z, s=1, seed=1, night=False, door=-.12):
    e = empty((x, y, z), (0, 0, 0), None, s)
    mud = mat('#c98a56', .95, bump=.5, scale=9, mix='#b87544', mixscale=5)
    r = Random(seed)
    lathe([(.8, -.2), (.8, .02), (.79, .78), (.0, .8)], mud, (0, 0, 0), e, 64)
    lathe([(.813, -.2), (.813, .17), (.795, .185)], mat('#8f3d22', .95, bump=.4, scale=12), (0, 0, 0), e, 64)
    for i in range(34):                          # a painted zigzag around the wall
        a0, a1 = TAU * i / 34, TAU * (i + 1) / 34
        za, zb = (.27, .36) if i % 2 else (.36, .27)
        tube([(math.cos(a0) * .803, math.sin(a0) * .803, za), (math.cos(a1) * .803, math.sin(a1) * .803, zb)], .013, mat('#fbf3df', .9), e, n=6, sub=1)
    a = rad(-90) + door
    D = empty((math.cos(a) * .79, math.sin(a) * .79, 0), (0, 0, math.degrees(a) + 90), e)
    box((.4, .06, .62), (ember(.85, '#ff7a14') if night else mat('#3a2010', .8)), (0, 0, .31), .01, D)
    if not night:
        box((.17, .05, .6), mat('#8a5327', .8, bump=.5, scale=20), (-.1, -.03, .3), .01, D)
    for q in (-.22, .22):
        box((.06, .1, .68), mat('#6b3f1d', .8, bump=.4), (q, -.01, .33), .012, D)
    box((.52, .1, .07), mat('#6b3f1d', .8, bump=.4), (0, -.01, .68), .012, D)
    for k in (-1, 1):
        q = a + k * .62
        W = empty((math.cos(q) * .796, math.sin(q) * .796, .5), (0, 0, math.degrees(q) + 90), e)
        box((.17, .04, .17), mat('#ff9416', .5, emit=.8) if night else mat('#4a2c18', .6), (0, 0, 0), .01, W)
        for zz in (-.095, .095):
            box((.24, .05, .035), mat('#6b3f1d', .8), (0, -.01, zz), .008, W)
        for xx in (-.1, .1):
            box((.035, .05, .2), mat('#6b3f1d', .8), (xx, -.01, 0), .008, W)
    th = thatch(1.18, 1.02, .66, seed)
    th.parent = e
    lathe(curve_profile([(.0, 0), (.085, .0), (.1, .06), (.05, .11), (.07, .17), (.035, .22), (.012, .3), (0, .31)], 4), mat('#a34a25', .7, bump=.2), (0, 0, 1.6), e, 24)
    if night:
        d = bpy.data.lights.new('l', 'POINT')
        d.energy, d.color, d.shadow_soft_size = 11 * s, lin('#ff9f3d'), .2
        o = bpy.data.objects.new('l', d)
        o.location = (x + math.cos(a) * 1.25 * s, y + math.sin(a) * 1.25 * s, z + .5 * s)
        bpy.context.collection.objects.link(o)
    return e


PAL = {0: dict(near='#5f9f3a', far='#7fb84a', haze='#86b7cf', gum=('#4f8a63', '#6fa57a', '#3f7552'), tree=('#4c8b35', '#6aa744', '#3b7330'), grass=('#5da23a', '#7bbb48', '#46872f')),
       1: dict(near='#3f7434', far='#548a3e', haze='#3f6a70', gum=('#2f5a4a', '#3f6c58', '#254a3d'), tree=('#2f5c2a', '#3f7034', '#264c22'), grass=('#3a6b2b', '#4c8036', '#2d5522'))}


def country(kind, night):
    """kind 'meadow': hills, trees, two tukuls, flowers. kind 'field': only flowers and far hills, for behind the headline."""
    reset()
    P = PAL[night]
    r = Random({'meadow': 5, 'field': 11}[kind])
    big = kind == 'meadow'
    H0 = hill_shape(3, .22)
    peaks = [(-13.5, 21, 5.5, 3, 1.1), (-5.4, 23, 5.6, 3, 1.5), (3.4, 20, 4.4, 3, .85), (10.8, 23, 5.4, 3, 1.55), (17.4, 21, 4, 3, .95), (-9, 12, 4.6, 2.6, .95), (0, 12.5, 4.6, 2.6, .62), (8.6, 12, 4.4, 2.6, 1.0), (-17, 11, 4.4, 2.4, .8), (16.5, 11.5, 4.4, 2.6, .75)]

    def H(x, y):
        z = H0(x, y) * (1 if y < 5 else max(0, 1 - (y - 5) / 6))
        for cx, cy, rx, ry, h in peaks:
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d < 4:
                z += h * math.exp(-d * 1.6) * (1 if big else .8)
        if y > 8:
            z += min(1, (y - 8) / 6) * (.05 * math.sin(x * 2.3 + y) + .035 * math.sin(x * 5.1 - y * 2) + .06 * math.sin(x * .9 + 2))
        return z
    ground(46, 34, land_mat(P['near'], P['far'], P['haze'], 6, 24, .9, night), lambda x, y: H(x, y + 9), (0, 9, 0), .2)
    F = flora()
    gr = [leafy(c, P['grass'][1], .25) for c in P['grass']]
    gum = [mat(c, .75, sheen=.2) for c in P['gum']]
    tre = [mat(c, .8, sheen=.2) for c in P['tree']]
    bark = mat('#cdbfa8' if not night else '#7d7365', .85, bump=.4)
    dark = mat('#5a3c26', .9, bump=.5)
    plants = flower_plants(F, 10)
    tufts = tuft_meshes(gr)
    # trees: gums along the hills, an acacia or two
    base = {}
    for i in range(4):
        base[i] = eucalyptus(gum, bark, 2.6, i)
    def copy(e, loc, s, rz):
        n = empty(loc, (0, 0, rz), None, s)
        for c in e.children:
            o = bpy.data.objects.new('i', c.data)
            o.matrix_local = c.matrix_local.copy()
            bpy.context.collection.objects.link(o)
            o.parent = n
        return n
    bpy.context.view_layer.update()
    groups = [(-11.4, 9.6, 6), (-6.6, 10.6, 7), (-1.4, 11, 4), (2.4, 10.4, 5), (7.4, 10.4, 7), (11.6, 10, 4), (-14.6, 10, 4), (14.6, 10, 5)] if big else [(-13, 10, 7), (-8.4, 11, 5), (-3, 11, 4), (4, 11, 6), (10.4, 10.6, 8), (15, 10, 4)]
    for gx, gy, n in groups:
        for i in range(n):
            x, y = gx + r.uniform(-1.3, 1.3), gy + r.uniform(-.8, .8)
            copy(base[r.randrange(4)], (x, y, H(x, y) - .05), r.uniform(.42, .72), r.uniform(0, 360))
    for e in base.values():
        hide([e])
    scrub = [canopy([mat(c, .85) for c in P['gum']], [(0, 0, 0, 1, .8), (.7, .2, -.1, .7, .8)], .62, 420, 50 + i) for i in range(3)]
    for i in range(420):                         # woods on the far slopes, seen as dots
        x, y = r.uniform(-15, 15), r.uniform(13.5, 23.5)
        if math.sin(x * 1.1 + 2 * math.sin(y * .8)) > -.1:
            put(r.choice(scrub), (x, y, H(x, y) + .05), (0, 0, r.uniform(0, 360)), r.uniform(.07, .14))
    if big:
        for x, y, s, q in ((-6.4, 3.4, 1.0, 1), (6.9, 3.2, 1.02, 2), (12.9, 3.6, .8, 3), (-13.4, 3.4, .85, 4)):
            g = girar(tre, dark, 1.75, q)
            g.location, g.scale = (x, y, H(x, y) - .05), (s,) * 3
        for x, y, s, q, d in ((-9.2, 2.5, 1.0, 1, .25), (-3.2, 3.5, .74, 2, -.2), (3.6, 2.7, .95, 3, .1), (9.7, 2.3, .9, 4, -.35)):
            tukul(x, y, H(x, y) - .04, s, q, night, d)
    path = lambda x: -1.55 + .16 * math.sin(x * .5)
    span = 14.5
    for i in range(5200 if big else 4600):
        x, y = r.uniform(-span, span), r.uniform(-5.6, 5) if r.random() < .8 else r.uniform(4, 9)
        o = put(r.choice(tufts), (x, y, H(x, y) - .02), (0, 0, r.uniform(0, 360)), r.uniform(.6, 1.15) * (.62 if y > 2 else 1))
    clump = lambda x, y: math.sin(x * .9 + 1.3 * math.sin(y * .7)) + math.sin(y * 1.3 + x * .35)
    n = 0
    while n < (1500 if big else 2300):
        x = r.uniform(-span, span)
        y = r.uniform(-5.6, 7.5)
        if clump(x, y) < r.uniform(-1.6, 1.0):
            continue
        if big and any(((x - a) / .95) ** 2 + ((y - b + .7) / 2.1) ** 2 < 1 for a, b in ((-9.2, 2.5), (-3.2, 3.5), (3.6, 2.7), (9.7, 2.3))):
            continue
        if big and y < -2.8 and r.random() < .72:          # a green way along the front, where people walk
            continue
        n += 1
        put(r.choice(plants), (x, y, H(x, y) - .03), (0, 0, r.uniform(-50, 50)), r.uniform(.75, 1.15) * mixf(1.08, .62, min(1, max(0, (y + 4) / 10))))
    sky_light(night)
    if big:
        camera((0, 0, 1.42), 21, az=0, el=6, dist=60)
        render('enkutatash/meadow-' + ('night' if night else 'day'), 3200, 600)
    else:
        camera((0, 0, 1.26), 21, az=0, el=6, dist=60)
        render('enkutatash/field-' + ('night' if night else 'day'), 3200, 520)


def hill_shape(seed, amp=.22):
    r = Random(seed)
    ks = [(r.uniform(.25, .7), r.uniform(.2, .6), r.uniform(0, 9), r.uniform(.3, 1)) for _ in range(5)]
    return lambda x, y: amp * sum(a * math.sin(kx * x + ph) * math.cos(ky * y + ph * .7) for kx, ky, ph, a in ks) / 2


for kind in ('meadow', 'field'):
    for q in (0, 1):
        if wanted(f'{kind}-' + ('night' if q else 'day')):
            country(kind, q)


# =====================================================================================================================
#  Buna: the coffee ceremony
# =====================================================================================================================
def coil(profile, name, nx, parent=None, loc=(0, 0, 0), step=.035, seg=120):
    """Coiled basketwork: a turned shape whose surface is a rope of grass wound round and round, with the pattern sewn in."""
    P = curve_profile(profile, 14)
    rows, run = [], 0
    for i in range(len(P)):
        if i:
            run += math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1])
        rows.append((P[i][0], P[i][1], run))
    n = max(8, int(run / step) * 6)
    out = []
    j = 0
    for k in range(n + 1):
        t = run * k / n
        while j < len(rows) - 2 and rows[j + 1][2] < t:
            j += 1
        a, b = rows[j], rows[j + 1]
        f = 0 if b[2] == a[2] else min(1, max(0, (t - a[2]) / (b[2] - a[2])))
        dx, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dz) or 1
        bump = step * .32 * abs(math.sin(math.pi * t / step))
        out.append((mixf(a[0], b[0], f) + dz / ln * bump, mixf(a[1], b[1], f) - dx / ln * bump, t / run))
    b = bmesh.new()
    uv = b.loops.layers.uv.new('UVMap')
    V = [[b.verts.new((max(.001, r) * math.cos(TAU * j / seg), max(.001, r) * math.sin(TAU * j / seg), z)) for j in range(seg)] for r, z, _ in out]
    for i in range(len(out) - 1):
        for j in range(seg):
            k = (j + 1) % seg
            f = b.faces.new((V[i][j], V[i][k], V[i + 1][k], V[i + 1][j]))
            f.smooth = True
            for l, c in zip(f.loops, ((j / seg, out[i][2]), ((j + 1) / seg, out[i][2]), ((j + 1) / seg, out[i + 1][2]), (j / seg, out[i + 1][2]))):
                l[uv].uv = c
    me = bpy.data.meshes.new('coil')
    b.to_mesh(me)
    b.free()
    o = obj(me, woven(name, nx) if isinstance(name, str) else name, parent=parent)
    o.location = loc
    return o


def kernels(k=5, seed=2):
    """Popped corn: a hard little heart that burst into folded petals of foam."""
    white, warm = '#fff8e8', '#ffe7ae'
    m = mat(white, .75, sss=.35, bump=.25, scale=26, mix=warm, mixscale=5)
    hull = mat('#d98a1c', .35, coat=.5)
    out = []
    r = Random(seed)
    for i in range(k):
        B = [ball((0, 0, 0), .3)]
        n = r.choice((4, 5, 6))
        for j in range(n):
            a = TAU * j / n + r.uniform(-.3, .3)
            z = r.uniform(-.15, .3)
            d = Vector((math.cos(a), math.sin(a), z)).normalized()
            R = r.uniform(.24, .36)
            c = d * r.uniform(.3, .42)
            B.append(ball(c, (R, R * r.uniform(.75, 1), R * r.uniform(.7, .95)), rot=(r.uniform(0, 90), r.uniform(0, 90), 0)))
            for q in range(2):                   # each lobe folds into two smaller ones
                e = c + (d + Vector((r.uniform(-.8, .8), r.uniform(-.8, .8), r.uniform(-.3, .9)))).normalized() * R * .72
                B.append(ball(e, R * r.uniform(.4, .58)))
        B.append(ball((r.uniform(-.1, .1), r.uniform(-.1, .1), .36), .22))
        o = blend(B, .032, m, 3, .5)
        rough_up(o, .07, .13, 2)
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        b = bmesh.new()
        b.from_mesh(me)
        me.materials.append(hull)
        for q in range(2):
            a = r.uniform(0, TAU)
            g = bmesh.ops.create_icosphere(b, subdivisions=2, radius=1, matrix=Matrix.Translation((math.cos(a) * .22, math.sin(a) * .22, -.24)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((.1, .15, .05, 1)))
            for v in g['verts']:
                for f in v.link_faces:
                    f.material_index = 1
        b.to_mesh(me)
        b.free()
        me.shade_smooth()
        out.append(me)
    return out


def sini(x, y, z, full, parent=None):
    """The little white cup without a handle, on its saucer."""
    e = empty((x, y, z), (0, 0, 0), parent)
    por = mat('#fdfcf8', .12, coat=1, sss=.15)
    lathe(curve_profile([(0, .012), (.1, .012), (.2, .04), (.215, .05), (.2, .052), (.1, .028), (0, .026)], 4), por, (0, 0, 0), e, 64)
    lathe([(r, z_) for r, z_ in curve_profile([(.0, .03), (.075, .03), (.078, .05), (.1, .09), (.142, .17), (.158, .232), (.162, .24), (.152, .238), (.132, .17), (.09, .095), (.0, .075)], 5)], por, (0, 0, 0), e, 72)
    drape([(r + .002, z_, 0, 1, 0, 0, 0) for r, z_ in ((.134, .156), (.141, .17), (.1465, .188), (.151, .204))], woven('edge', 9, rough=.15), e, thick=0)
    for r, z_ in ((.206, .0505),):
        tube([(math.cos(a) * r, math.sin(a) * r, z_) for a in [TAU * i / 40 for i in range(41)]], .004, mat('#d9a520', .2, metal=1), e, n=6, sub=1, caps=False)
    if full:
        lathe([(0, .208), (.134, .208), (.148, .21)], mat('#2a1207', .05, coat=1), (0, 0, 0), e, 48)
        tube([(math.cos(a) * .138, math.sin(a) * .138, .2095) for a in [TAU * i / 40 for i in range(41)]], .007, mat('#9a5a26', .3, coat=.6), e, n=6, sub=1, caps=False)
    return e


def jebena(parent=None):
    """The black clay coffee pot: round belly, tall neck, a spout to the right and a handle to the left."""
    e = empty((0, 0, 0), (0, 0, 0), parent)
    clay = mat('#2b2320', .36, coat=.45, bump=.12, scale=22, mix='#1d1715', mixscale=5)
    lathe(curve_profile([(0, -.36), (.16, -.345), (.3, -.24), (.375, -.06), (.36, .1), (.26, .25), (.14, .345), (.088, .43), (.074, .56), (.078, .7), (.098, .8), (.118, .83), (.112, .85), (.085, .84), (.06, .8), (.055, .6)], 9), clay, (0, 0, 0), e, 96)
    tube([(.27, 0, .05), (.4, 0, .15), (.485, 0, .29), (.545, 0, .43), (.6, 0, .5)], [.105, .072, .05, .039, .042], clay, e, n=22, sub=8, caps=False)
    lathe([(.028, -.02), (.044, .0), (.05, .02), (.036, .024), (.026, .01)], clay, (.6, 0, .5), e, 24, rot=(0, 42, 0))
    tube([(-.08, 0, .72), (-.24, 0, .74), (-.38, 0, .62), (-.44, 0, .42), (-.41, 0, .24), (-.31, 0, .13)], [.04, .038, .036, .036, .04, .052], clay, e, n=18, sub=8)
    for z, r in ((.17, .327), (.205, .303), (.62, .079)):                                        # lines pressed into the clay
        tube([(math.cos(a) * r, math.sin(a) * r, z) for a in [TAU * i / 48 for i in range(49)]], .008, clay, e, n=8, sub=1, caps=False)
    for i in range(26):
        a = TAU * i / 26
        ball((math.cos(a) * .349, math.sin(a) * .349, .125), .013, clay, e, seg=10)
    straw = mat('#d8a850', .8, bump=.6, scale=60)
    lathe(curve_profile([(.0, .8), (.062, .8), (.07, .86), (.045, .9), (.05, .94), (.0, .965)], 4), straw, (0, 0, 0), e, 30)
    rg = [mat(c, .5) for c in ('#0c7a3c', '#f6b912', '#d32a1c')]
    for i, z in enumerate((.455, .478, .501)):                                                   # a ring of beads on the neck
        tube([(math.cos(a) * (.09 - .004 * i), math.sin(a) * (.09 - .004 * i), z) for a in [TAU * j / 24 for j in range(25)]], .0125, rg[i], e, n=8, sub=1, caps=False)
    return e


CUPS = (-1.16, -.58, 0, .58, 1.16)
BUNA_W, BUNA_EL = 12.0, 20


def buna(night, full=False, floor_only=False):
    reset()
    r = Random(6)
    F = flora()
    P = PAL[night]
    # the cotton hanging behind, in folds, with its tibeb hem
    cot = mat('#fdf8fb' if not night else '#5e5348', .9, sss=.1, sheen=.5, bump=.1, scale=120)
    b = bmesh.new()
    uv = b.loops.layers.uv.new('UVMap')
    n, W = 900, 15.0
    zs = [.2, .21, .5, .51, .9, 1.5, 2.2, 3.4]
    fold = lambda x, z: (.15 * math.sin(x * 5.2 + .7 * math.sin(x * 1.3)) + .06 * math.sin(x * 11.7 + 1)) * (1 - .1 * z) + .1 * math.sin(x * .8 + 2)
    V = [[b.verts.new((x, 2.15 + fold(x, z), z + .02 * math.sin(x * 2.1))) for x in [(i / n - .5) * W for i in range(n + 1)]] for z in zs]
    for j in range(len(zs) - 1):
        for i in range(n):
            f = b.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i]))
            f.smooth = True
            f.material_index = 1 if j == 1 else 0
            for l, (p, q) in zip(f.loops, ((i, 0), (i + 1, 0), (i + 1, 1), (i, 1))):
                l[uv].uv = (p / n, q)
    me = bpy.data.meshes.new('curtain')
    b.to_mesh(me)
    b.free()
    me.materials.append(cot)
    me.materials.append(woven('tibeb-h', W / .29 * 180 / 224 * .8))
    obj(me, None)
    # the floor: fresh cut grass strewn all over, with flowers thrown on it
    ground(16, 7, mat('#8a5a34', .95, bump=.4, scale=6, mix='#a06b40'), lambda x, y: 0, (0, 0, 0), .5)
    gr = [leafy(c, P['grass'][1], .25) for c in PAL[0]['grass']]
    lying = []
    for k in range(5):
        b = bmesh.new()
        for i in range(34):
            a, q = r.uniform(0, TAU), .3 * math.sqrt(r.random())
            x, y, c = q * math.cos(a), q * math.sin(a), r.uniform(0, TAU)
            ln, w = r.uniform(.25, .6), r.uniform(.008, .014)
            u, v = Vector((math.cos(c), math.sin(c), 0)), Vector((-math.sin(c), math.cos(c), 0)) * w
            bend = r.uniform(-.12, .12)
            z = r.uniform(.01, .07)
            pts = [Vector((x, y, z)) + u * ln * (t - .5) + v / w * bend * t * t + Vector((0, 0, .05 * math.sin(t * 3) * r.random())) for t in (0, .33, .66, 1)]
            vs = [(b.verts.new(p - v * (1 - .8 * j / 3) + Vector((0, 0, .004))), b.verts.new(p + v * (1 - .8 * j / 3))) for j, p in enumerate(pts)]
            mi = r.randrange(3)
            for (p0, p1), (q0, q1) in zip(vs, vs[1:]):
                b.faces.new((p0, p1, q1, q0)).material_index = mi
        me = bpy.data.meshes.new('cut')
        b.to_mesh(me)
        b.free()
        for m in gr:
            me.materials.append(m)
        lying.append(me)
    for i in range(2600):
        put(r.choice(lying), (r.uniform(-7, 7), r.uniform(-1.9, 2.3), 0), (0, 0, r.uniform(0, 360)), r.uniform(.8, 1.2))
    heads = []
    for i in range(5):
        p = Plant()
        p.flower(Matrix.Identity(4), 1, (1, .95, 1, .85, 1)[i], 60 + i)
        p.stem([(0, 0, -.05), (.1, 0, -.35), (.35, 0, -.6)], .03, n=6, sub=3)
        heads.append(p.done(F))
    k = 0
    while k < 46:
        x, y = r.uniform(-6.2, 6.2), r.uniform(-.74, 1.75)
        if abs(x) < 2.05 and y < 1.0 or (-3.4 < x < -2.2 and y < .6) or (1.95 < x < 3.75 and y < 1.1) or (3.3 < x < 4.6 and y < 1.4) or (-4.6 < x < -3.3 and y < 1):
            continue
        k += 1
        put(heads[k % 5], (x, y, .1), (r.uniform(18, 58), r.uniform(-24, 24), r.uniform(0, 360)), r.uniform(.17, .23))
    # rekebot: the low table for the cups
    wood = mat('#7d4320', .4, coat=.35, bump=.25, scale=8, mix='#5f3016', mixscale=3)
    T = empty((0, 0, 0))
    box((3.5, 1.02, .08), wood, (0, 0, .46), .025, T)
    box((3.36, .9, .16), wood, (0, 0, .35), .012, T)
    b = bmesh.new()
    uv = b.loops.layers.uv.new('UVMap')
    f = b.faces.new([b.verts.new(v) for v in ((-1.62, -.456, .29), (1.62, -.456, .29), (1.62, -.456, .41), (-1.62, -.456, .41))])
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    me = bpy.data.meshes.new('apron')
    b.to_mesh(me)
    b.free()
    obj(me, woven('hem', 14, rough=.45), smooth=False)
    for x in (-1.55, 1.55):
        for y in (-.36, .36):
            lathe(curve_profile([(.075, 0), (.05, .05), (.07, .12), (.045, .2), (.07, .3)], 4), wood, (x, y, 0), T, 24)
    lace = mat('#fffdf6', .85, sheen=.4, bump=.4, scale=60)
    box((3.1, .8, .012), lace, (0, 0, .506), .004, T)
    for x in CUPS:
        sini(x, -.06, .512, full)
    for i, x in enumerate((-.87, -.29, .29, .87)):
        sini(x, .27, .512, False).scale = (.86,) * 3
    # sugar in its pot
    # the charcoal stove on the left
    st = empty((-2.78, -.1, 0))
    terra = mat('#a9512c', .8, bump=.35, scale=14, mix='#8f3f20')
    lathe(curve_profile([(.0, .0), (.27, .0), (.25, .06), (.17, .14), (.2, .22), (.34, .32), (.41, .42), (.425, .5), (.39, .5), (.35, .42), (.24, .33), (.0, .3)], 6), terra, (0, 0, 0), st, 72)
    for i in range(12):
        a = TAU * i / 12
        ball((math.cos(a) * .3, math.sin(a) * .3, .31), (.035, .035, .03), mat('#2a1008', .9), st, seg=12)
    for i in range(3):
        a = TAU * i / 3 + .5
        box((.12, .09, .09), terra, (math.cos(a) * .36, math.sin(a) * .36, .52), .025, st, (0, 0, math.degrees(a)))
    rr = Random(5)
    for i in range(46):
        a, q = rr.uniform(0, TAU), .33 * math.sqrt(rr.random())
        hot = rr.random() < .6
        c = rough_up(box((.1, .08, .075), (ember(.95), ember(.7, '#ff5a08'), ember(.55, '#e02a00'))[i % 3] if hot else mat('#2b2522', .95, bump=.6), (math.cos(a) * q, math.sin(a) * q, .42 + rr.uniform(-.03, .05)), .02, st, [rr.uniform(0, 90) for _ in range(3)]), .02, .05)
    d = bpy.data.lights.new('l', 'POINT')
    d.energy, d.color, d.shadow_soft_size = (14 if night else 5), lin('#ff7a2a'), .2
    o = bpy.data.objects.new('l', d)
    o.location = (-2.78, -.1, .62)
    bpy.context.collection.objects.link(o)
    # popcorn in its basket
    PX, PY = 2.62, -.16
    pb = empty((PX, PY, 0), scale=1.2)
    coil([(.0, .03), (.34, .03), (.44, .1), (.56, .22), (.66, .3)], 'hem', 7, pb)
    coil([(.66, .3), (.63, .3), (.53, .2), (.38, .1), (0, .08)], mat('#e3b45c', .9), 1, pb)
    K = kernels()
    rr = Random(9)
    for lay, (q, z, n) in enumerate(((.66, .28, 46), (.6, .38, 42), (.5, .48, 32), (.37, .58, 18), (.2, .67, 7))):
        for i in range(n):
            a, s = i * 2.39996 + lay, math.sqrt((i + .5) / n) * q
            put(K[rr.randrange(5)], (PX + math.cos(a) * s, PY + math.sin(a) * s, z + rr.uniform(-.02, .03)), [rr.uniform(0, 360) for _ in range(3)], rr.uniform(.115, .15))
    for x, y in ((1.86, -.66), (3.5, -.7), (3.7, -.5), (3.92, -.72)):
        put(K[rr.randrange(5)], (x, y, .1), [rr.uniform(0, 360) for _ in range(3)], .135)
    # the mesob, the tall basket everybody eats around, and a three-legged stool
    ms = empty((3.94, .85, 0), scale=.84)
    coil([(.6, .0), (.56, .12), (.42, .3), (.33, .48), (.38, .62), (.58, .78), (.76, .9)], 'tibeb-h', 7, ms)
    coil([(.8, .9), (.82, .98), (.78, 1.06)], 'edge', 34, ms)
    coil([(.79, 1.06), (.74, 1.24), (.58, 1.46), (.34, 1.62), (.12, 1.7)], 'tibeb-h', 7, ms)
    coil([(.12, 1.7), (.09, 1.78), (.12, 1.84), (.06, 1.92), (.0, 1.94)], 'edge', 8, ms)
    for (x, y, h, s) in ((-4.1, .75, .62, .92),):
        q = empty((x, y, 0), (0, 0, 20), None, s)
        lathe(curve_profile([(0, h - .1), (.36, h - .06), (.43, h + .04), (.4, h + .05), (.3, h - .01), (0, h - .035)], 5), wood, (0, 0, 0), q, 64)
        for i in range(3):
            a = TAU * i / 3
            tube([(math.cos(a) * .2, math.sin(a) * .2, h - .08), (math.cos(a) * .34, math.sin(a) * .34, .0)], [.055, .04], wood, q, n=14)
    # incense beside the stove
    ib = empty((-3.5, -.55, 0))
    lathe(curve_profile([(0, 0), (.15, 0), (.1, .06), (.06, .14), (.12, .22), (.17, .3), (.15, .3), (.1, .24), (0, .22)], 5), terra, (0, 0, 0), ib, 48)
    for i in range(7):
        ball((math.cos(i * 2.4) * .06, math.sin(i * 2.4) * .06, .27), .035, ember(.8) if i % 2 else mat('#efe2c4', .7), ib, seg=12)
    if night:
        area((-5, -6, 5.5), (0, 0, .6), 4, 520, '#ffd19a')
        area((5, -5, 5), (1, 0, .6), 4, 300, '#ffe6c8')
        world(strength=.42, top='#7a6a58', low='#4a3826')
    else:
        area((-5, -7, 7), (0, 0, .6), 4, 900, '#fffaf0')
        area((6, -5, 5), (1, 0, .6), 5, 280, '#ffffff')
        world(strength=.9, top='#ffffff', low='#f1ede4')
    camera((0, 0, .98), BUNA_W, az=0, el=BUNA_EL, dist=30, persp=False)


BUNA_PX = (3200, 600)
for q in (0, 1):
    n = 'buna-' + ('night' if q else 'day')
    if wanted(n):
        buna(q)
        render('enkutatash/' + n, *BUNA_PX)
        # only the cups again, full of coffee: laid over the empty ones, each fades in as it is poured
        sc = bpy.context.scene
        for o in [o for o in bpy.data.objects if o.type == 'EMPTY' and abs(o.location.y + .06) < 1e-4 and abs(o.location.z - .512) < 1e-4]:
            x = o.location.x
            lathe([(0, .208), (.134, .208), (.148, .21)], mat('#2a1207', .05, coat=1), (0, 0, 0), o, 48)
            tube([(math.cos(a) * .138, math.sin(a) * .138, .2095) for a in [TAU * i / 40 for i in range(41)]], .007, mat('#9a5a26', .3, coat=.6), o, n=6, sub=1, caps=False)
        sc.render.use_border = sc.render.use_crop_to_border = True
        sy = lambda z, y: .5 + ((z - .98) * math.cos(rad(BUNA_EL)) + y * math.sin(rad(BUNA_EL))) / (BUNA_W * 600 / 3200)
        sc.render.border_min_x, sc.render.border_max_x = .5 - 1.5 / BUNA_W, .5 + 1.5 / BUNA_W
        sc.render.border_min_y, sc.render.border_max_y = sy(.6, -.2), sy(.8, .06)
        render('enkutatash/' + n.replace('buna', 'cups'), *BUNA_PX)
        sc.render.use_border = sc.render.use_crop_to_border = False
        print('CUPS top', sc.render.border_max_y, 'bottom', sc.render.border_min_y, flush=True)

if wanted('jebena'):
    reset()
    jebena()
    area((-5, -7, 7), (0, 0, .2), 4, 900, '#fff4de')
    area((6, -5, 5), (0, 0, .2), 5, 420, '#ffffff')
    area((2, 5, 4), (0, 0, .2), 3, 500, '#ffe9c4')
    world(strength=.9, top='#ffffff', low='#d8c39c')
    camera((.06, 0, .28), 1.36, az=0, el=BUNA_EL, dist=30, persp=False)
    render('enkutatash/jebena', 400, 460)

if wanted('kernel'):
    for f in range(4):
        reset()
        K = kernels()
        put(K[f], (0, 0, 0), (20 * f, 30 * f, 50 * f), 1)
        studio((0, 0, 0), .9)
        world(strength=.8, top='#ffffff', low='#ffe6b0')
        camera((0, 0, 0), 1.7, el=10)
        render('enkutatash/kernel', 100, 100, f)


# =====================================================================================================================
#  Addis Ababa on New Year's morning, and on the eve
# =====================================================================================================================
def windows(wall, night, w=.11, h=.13, gap=.32, glass='#6f97ad', seed=0, lit=.4):
    """A wall of windows. At night some are lit, each its own warm colour."""
    m = bpy.data.materials.new('win')
    m.use_nodes = True
    t = m.node_tree
    N, L = t.nodes.new, t.links.new
    b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    co, sep, cmb = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeCombineXYZ')
    L(co.outputs['Object'], sep.inputs[0])
    ad = N('ShaderNodeMath')
    L(sep.outputs['X'], ad.inputs[0])
    L(sep.outputs['Y'], ad.inputs[1])
    L(ad.outputs[0], cmb.inputs['X'])
    L(sep.outputs['Z'], cmb.inputs['Y'])

    def bricks(c1, c2, mortar, bias):
        k = N('ShaderNodeTexBrick')
        k.offset, k.squash = 0, 1
        k.inputs['Color1'].default_value, k.inputs['Color2'].default_value, k.inputs['Mortar'].default_value = (*lin(c1), 1), (*lin(c2), 1), (*lin(mortar), 1)
        k.inputs['Scale'].default_value = 1
        k.inputs['Mortar Size'].default_value = min(w, h) * gap * .5
        k.inputs['Mortar Smooth'].default_value = .1
        k.inputs['Bias'].default_value = bias
        k.inputs['Brick Width'].default_value, k.inputs['Row Height'].default_value = w, h
        L(cmb.outputs[0], k.inputs['Vector'])
        return k
    a = bricks(glass if not night else '#26333a', '#a9c6d3' if not night else '#3a4a50', wall, 0)
    L(a.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .4
    if night:
        e = bricks('#000000', '#ffffff', '#000000', lit - 1)
        rmp = N('ShaderNodeValToRGB')
        rmp.color_ramp.elements[0].position, rmp.color_ramp.elements[1].position = .02, .12
        rmp.color_ramp.elements[1].color = (*lin('#ff9a2e'), 1)
        rmp.color_ramp.elements[0].color = (0, 0, 0, 1)
        bw = N('ShaderNodeRGBToBW')
        L(e.outputs[0], bw.inputs[0])
        L(bw.outputs[0], rmp.inputs[0])
        L(rmp.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = .95
    return m


def lens(x, y, w, d, h, m, prof, n=48, z=0, slant=0):
    """A tower on an oval plan. prof(u) is how wide it is at height u."""
    b = bmesh.new()
    rows = []
    for i in range(25):
        u = i / 24
        k = prof(u)
        ring = []
        for j in range(n):
            a = TAU * j / n
            px = math.copysign(abs(math.cos(a)) ** .8, math.cos(a)) * w / 2 * k
            ring.append(b.verts.new((px, math.sin(a) * d / 2 * k, h * u + (slant * px if i == 24 else 0))))
        rows.append(ring)
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(n):
            b.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
    b.faces.new(rows[-1])
    me = bpy.data.meshes.new('lens')
    b.to_mesh(me)
    b.free()
    o = obj(me, m)
    o.location = (x, y, z)
    return o


def addis(night):
    reset()
    P = PAL[night]
    r = Random(21)
    H0 = hill_shape(8, .12)
    peaks = [(-14, 22, 6, 3, .55), (-6.5, 24, 5, 3, .8), (3, 22, 5, 3, .5), (10.4, 24, 5, 3, .95), (18, 22, 5, 3, .5)]     # Entoto, to the north of the city

    def H(x, y):
        z = H0(x, y) * (0 if y < 0 else min(1, y / 3)) * (1 if y < 8 else max(0, 1 - (y - 8) / 6))
        for cx, cy, rx, ry, h in peaks:
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d < 4:
                z += h * math.exp(-d * 1.6)
        if y > 12:
            z += min(1, (y - 12) / 6) * (.05 * math.sin(x * 2.3 + y) + .035 * math.sin(x * 5.1 - y * 2) + .06 * math.sin(x * .9 + 2))
        return z
    ground(46, 34, land_mat(P['near'], P['far'], P['haze'], 8, 26, .35, night), lambda x, y: H(x, y + 9), (0, 9, 0), .25)
    gr = [leafy(c, P['grass'][1], .25) for c in P['grass']]
    gum = [mat(c, .75, sheen=.2) for c in P['gum']]
    tre = [mat(c, .8, sheen=.2) for c in P['tree']]
    bark, dark = mat('#cdbfa8' if not night else '#7d7365', .85, bump=.4), mat('#5a3c26', .9, bump=.5)
    scrub = [canopy([mat(c, .85) for c in P['gum']], [(0, 0, 0, 1, .8), (.7, .2, -.1, .7, .8)], .62, 420, 50 + i) for i in range(3)]
    for i in range(900):
        x, y = r.uniform(-15, 15), r.uniform(14.5, 24)
        if math.sin(x * 1.1 + 2 * math.sin(y * .8)) > -.5:
            put(r.choice(scrub), (x, y, H(x, y) + .04), (0, 0, r.uniform(0, 360)), r.uniform(.05, .1))
    # the city in the middle distance
    walls = ('#e9dcc4', '#d9c3a0', '#f1ece0', '#c9d3d6', '#e2b79a', '#d8d2c4', '#c7a78c', '#eee4cf') if not night else ('#6f6759', '#6a5c48', '#7a7468', '#5c666b', '#75594a', '#6a665d', '#5f4d3f', '#776f62')
    glassy = ('#5f93b4', '#6aa3a8', '#4f7fa3', '#7f9fb0')
    tank = mat('#1f2426', .5)
    keep = [(-4.4, 1.5), (6.1, 1.7)]

    def block(x, y, w, d, h, k):
        wall = walls[k % len(walls)]
        m = windows(wall, night, r.uniform(.1, .15), r.uniform(.12, .15), r.uniform(.45, .8), glassy[k % 4], k, r.uniform(.25, .6))
        z = H(x, y) - .1
        box((w, d, h), m, (0, 0, 0), .008).location = (x, y, z + h / 2)
        cap = mat(wall, .8)
        box((w + .05, d + .05, .035), cap, (x, y, z + h), .006)
        kind = k % 5
        if kind in (0, 3):                       # balconies
            for f in range(1, int(h / .28)):
                box((w * .36, .07, .025), cap, (x + w * (.22 if k % 2 else -.22), y - d / 2 - .03, z + f * .28), .004)
        if kind in (1, 4):
            box((w * .4, d * .5, .16), cap, (x - w * .15, y, z + h + .09), .008)
        for q in range(k % 3 + 1):               # the black water tanks every roof has
            lathe([(0, 0), (.05, 0), (.05, .1), (.03, .125), (0, .13)], tank, (x + w * (.3 - q * .16), y - d * .1, z + h + .02), n=16)
        if h > 1.7:
            tube([(x, y, z + h), (x, y, z + h + .32)], .008, mat('#b0b6ba', .5), n=6)
    k = 0
    for row, (y, lo, hi, step) in enumerate(((10.8, .9, 2.0, .95), (9.0, .6, 1.7, .88), (7.4, .4, 1.15, .86))):
        x = -14.5 + row * .3
        while x < 14.5:
            k += 1
            w = r.uniform(.5, .85)
            h = mixf(lo, hi, r.random() ** 1.7) * (1 + .22 * math.exp(-((x - 1) / 6) ** 2))
            if not any(abs(x - a) < c * (1 if row else .8) for a, c in keep) and r.random() > .1:
                block(x, y + r.uniform(-.3, .3), w, r.uniform(.45, .7), h, k)
            x += step * r.uniform(.9, 1.25)
    # the tall glass tower everybody knows, with its two round halls, and the African Union: a slab and a dome
    white = mat('#f4f2ec', .5)
    gl = windows('#dbe9ee', night, .055, .085, .5, '#2f78a8', 3, .45)
    tz = H(-4.4, 8.6) - .1
    wide = lambda u: .84 + .3 * math.sin(min(1, u * 1.02) * math.pi * .78) - .28 * max(0, u - .62) / .38
    lens(-4.4, 8.6, 1.02, .8, 2.62, gl, wide, z=tz, slant=-.34)
    for a in (-.51, .51):
        tube([(-4.4 + a * wide(u), 8.18, tz + 2.62 * u - (.34 * a * wide(u) if u == 1 else 0)) for u in [i / 10 for i in range(11)]], .022, white, n=8, sub=2)
    for x, w in ((-5.35, .95), (-3.5, .85)):
        lens(x, 8.0, w, .7, .42, gl, lambda u: 1 - .12 * u, z=H(x, 8) - .06)
        lens(x, 8.0, w * .98, .72, .05, white, lambda u: .94, z=H(x, 8) + .35)
    au = windows('#efe9dc', night, .07, .1, .6, '#7fa0b0', 5, .5)
    az = H(6.1, 8.6) - .1
    lens(6.35, 8.8, .8, .5, 2.05, au, lambda u: 1, z=az)
    lens(6.35, 8.8, .84, .54, .08, white, lambda u: 1, z=az + 2.05)
    ball((5.35, 8.1, az + .06), (.72, .6, .52), windows('#e9eef0', night, .09, .09, .35, '#9fc0cc', 6, .6))
    tube([(5.35 + math.cos(a) * .73, 8.1 + math.sin(a) * .61, az + .12) for a in [TAU * i / 40 for i in range(41)]], .035, white, n=10, sub=1, caps=False)
    # small houses with tin roofs, among trees
    for i in range(46):
        x, y = -14 + i * .62 + r.uniform(-.2, .2), r.uniform(4.6, 6.2)
        w, h = r.uniform(.42, .7), r.uniform(.2, .32)
        z = H(x, y) - .03
        box((w, .4, h), windows(walls[i % 8], night, .16, .3, 1.1, '#5d7785', i, .75), (0, 0, 0), .006).location = (x, y, z + h / 2)
        tin = mat(('#8f4a30', '#5f7f8c', '#a5653f', '#7c8f94', '#3f7a5a')[i % 5], .5, metal=.2, bump=.2, scale=40)
        slab([(-w / 2 - .05, 0), (w / 2 + .05, 0), (w / 2 + .02, .02), (0, .17), (-w / 2 - .02, .02)], .52, tin, (x, y, z + h), .004)
    base = [eucalyptus(gum, bark, 2.6, i) for i in range(4)]
    acac = [girar(tre, dark, 1.6, 7)]
    bpy.context.view_layer.update()

    def copy(e, loc, s, rz):
        n = empty(loc, (0, 0, rz), None, s)
        for c in e.children:
            o = bpy.data.objects.new('i', c.data)
            o.matrix_local = c.matrix_local.copy()
            bpy.context.collection.objects.link(o)
            o.parent = n
    for i in range(64):
        x, y = r.uniform(-14.5, 14.5), r.choice((r.uniform(5.2, 7), r.uniform(3.4, 4.6)))
        if min(abs(x + 4.4), abs(x - 6)) < 1.1 and r.random() < .75:
            continue
        copy(base[i % 4] if r.random() < .8 else acac[0], (x, y, H(x, y) - .05), r.uniform(.26, .42), r.uniform(0, 360))
    for e in base + acac:
        hide([e])
    # the road along the front, its kerb painted black and yellow, a verge in flower on both sides
    tar = mat('#4a4c50' if not night else '#34363a', .85, bump=.25, scale=40)
    box((40, 2.1, .06), tar, (0, -1.35, .0), .01)
    for i in range(26):
        box((.62, .06, .01), mat('#f3efe2', .7), (-14.6 + i * 1.18, -1.4, .034), .002)
    for i in range(96):
        for y in (-.27, -2.43):
            box((.3, .1, .1), mat(('#f2b20f', '#23241f')[i % 2], .7), (-14.4 + i * .302, y, .05), .012)
    F = flora()
    plants, tufts = flower_plants(F, 8), tuft_meshes(gr, tall=.26)
    for i in range(3000):
        x = r.uniform(-14.5, 14.5)
        y = r.uniform(-5.4, -2.6) if i % 3 else r.uniform(-.1, 3.4)
        put(r.choice(tufts), (x, y, H(x, y) - .01), (0, 0, r.uniform(0, 360)), r.uniform(.6, 1.1))
    for i in range(760):
        x = r.uniform(-14.5, 14.5)
        y = r.uniform(.1, 2.6)
        if math.sin(x * 1.1 + y) + math.sin(x * .37 + 2) < r.uniform(-1.4, .9):
            continue
        put(r.choice(plants), (x, y, H(x, y) - .03), (0, 0, r.uniform(-50, 50)), r.uniform(.6, .92))
    for i in range(10):                          # street lamps
        x = -13.2 + i * 2.95
        g = mat('#6d7478', .5, metal=.5)
        tube([(x, -.05, 0), (x, -.05, 1.25), (x + .02, -.2, 1.42), (x + .03, -.5, 1.45)], .017, g, n=8)
        ball((x + .03, -.55, 1.44), (.05, .1, .022), mat('#ffd48a', .4, emit=6) if night else mat('#e8e8e2', .4))
        if night:
            d = bpy.data.lights.new('l', 'POINT')
            d.energy, d.color, d.shadow_soft_size = 7, lin('#ffc070'), .06
            o = bpy.data.objects.new('l', d)
            o.location = (x + .03, -.6, 1.36)
            bpy.context.collection.objects.link(o)
    sky_light(night)
    if not night:                                # the sun is only just up, low behind the city
        sun((-2, 8, 3.2), 2.2, '#ffc27a', 4)
    camera((0, 0, 1.36), 21, az=0, el=6, dist=60)
    render('enkutatash/addis-' + ('night' if night else 'day'), 3200, 600)


for q in (0, 1):
    if wanted('addis-' + ('night' if q else 'day')):
        addis(q)


# ---------- The blue and white minibus on its way home for the holiday, flowers and a sheep on its roof ----------
def sheep(e):
    wool = mat('#fbf6ea', .95, sheen=.8, sss=.2, bump=.6, scale=30)
    face = mat('#3a2a20', .7, sheen=.4)
    r = Random(3)
    B = [ball((0, 0, .02), (.3, .2, .2), None, e)]
    for i in range(34):
        a, z = r.uniform(0, TAU), r.uniform(-1, 1)
        q = math.sqrt(1 - z * z)
        B.append(ball((math.cos(a) * q * .28, math.sin(a) * q * .19, .02 + z * .19), r.uniform(.06, .085), None, e, seg=14))
    blend(B, .014, wool, 2)
    h = empty((.3, -.03, .17), (0, 0, 0))
    blend([ball((0, 0, 0), (.1, .085, .1), None), ball((.08, 0, -.035), (.085, .06, .062), None)], .01, face, 5).parent = h
    blend([ball((-.02 + .03 * math.cos(q * 2.1), .045 * math.sin(q * 2.1), .085), .05, None, seg=14) for q in range(3)], .01, wool, 2).parent = h
    for y in (-1, 1):
        ball((.055, y * .066, .03), (.022, .02, .026), mat('#ffffff', .2, coat=1), h)
        ball((.066, y * .078, .03), (.012, .012, .015), mat('#0c0705', .1, coat=1), h)
        ball((-.03, y * .12, .02), (.03, .07, .018), face, h, (y * -24, 0, y * 20))
    tube([(.15, -.045, -.055), (.168, 0, -.068), (.15, .045, -.055)], .006, mat('#c98a7a', .6), h, n=8)
    p = Plant()                                  # it holds a flower in its mouth
    p.stem([(.15, .02, -.06), (.2, -.06, -.06), (.24, -.13, -.03)], .006, n=6)
    p.flower(Matrix.Translation((.24, -.14, -.02)) @ Matrix.Rotation(rad(70), 4, 'X'), .075, 1, 3, fine=False)
    put(p.done(flora()), parent=h)
    return h


def bus():
    e = empty()
    white, blue = mat('#f7f7f2', .25, coat=1), mat('#1c5fb4', .25, coat=1)
    glass, black = mat('#22333d', .08, coat=1), mat('#1c1e20', .6)
    chrome = mat('#cfd4d8', .2, metal=1)
    side = [(-1.5, .3), (1.42, .3), (1.55, .36), (1.57, .55), (1.5, .72), (1.36, .8), (1.02, 1.28), (.9, 1.34), (-1.4, 1.34), (-1.5, 1.26), (-1.54, .9)]
    slab(side, 1.08, white, (0, 0, 0), .07, e, seg=6)
    low = [(-1.54, .3), (1.44, .3), (1.565, .36), (1.585, .55), (1.53, .7), (-1.55, .7)]
    slab(low, 1.11, blue, (0, 0, 0), .06, e, seg=6)
    slab([(-1.56, .7), (1.5, .7), (1.49, .735), (-1.56, .735)], 1.115, mat('#f6b912', .4), (0, 0, 0), .006, e)
    f = -.548
    for pts in ([(-1.4, .82), (-.86, .82), (-.86, 1.22), (-1.36, 1.22)], [(-.78, .82), (-.2, .82), (-.2, 1.22), (-.78, 1.22)], [(-.1, .82), (.42, .82), (.42, 1.22), (-.1, 1.22)], [(.54, .82), (1.2, .82), (.93, 1.22), (.54, 1.22)]):
        slab(pts, .02, mat('#5a6a70', .6), (0, f, 0), .012, e)
        slab(pts, .008, mat('#1d2c34', .05, coat=1, alpha=.16), (0, f - .062, 0), .003, e)
    # who's on board: an uncle, a grandmother in her netela, a child who can't wait, and the driver
    skin = [mat(c, .55, sss=.15) for c in ('#7c4a2a', '#8f5a38', '#6f4024', '#7a4828')]
    hairm = mat('#14100e', .7, bump=.4, scale=60)
    y = f - .012
    for x, z, k, kind in ((-1.12, 1.0, 0, 'man'), (-.48, .99, 1, 'gran'), (.17, .97, 2, 'kid'), (.76, 1.0, 3, 'driver')):
        q = 1 if kind != 'kid' else .86
        ball((x, y, z - .155), (.15 * q, .03, .085), mat({'man': '#2f6fb0', 'gran': '#fbf7ec', 'kid': '#fbf7ec', 'driver': '#d8ccb0'}[kind], .8), e)
        if kind == 'gran':
            ball((x, y, z + .012), (.115, .028, .135), mat('#fbf7ec', .85, sheen=.4), e)
        else:
            ball((x - .008, y, z + .035), (.1 * q, .028, .105 * q), hairm, e)
        ball((x + .012, y - .012, z), (.09 * q, .034, .1 * q), skin[k], e)
        for d in (-.026, .044):
            ball((x + d * q + .012, y - .046, z + .014), (.0125, .006, .0165), mat('#0c0705', .2), e, seg=14)
        tube([(x - .02, y - .045, z - .036), (x + .02, y - .05, z - .052), (x + .058, y - .045, z - .034)], .0062, mat('#fffaf0' if kind == 'kid' else '#4a1512', .5), e, n=6)
        if kind == 'driver':
            ball((x + .01, y - .004, z + .078), (.1, .04, .036), mat('#0c7a3c', .7), e)
            ball((x + .1, y - .004, z + .07), (.05, .04, .012), mat('#0c7a3c', .7), e)
        if kind == 'kid':
            p = Plant()
            p.flower(Matrix.Translation((x - .07, y - .04, z + .07)) @ Matrix.Rotation(rad(90), 4, 'X'), .055, 1, 3, fine=False)
            put(p.done(flora()), parent=e)
    slab([(-1.47, .738), (1.33, .738), (1.27, .824), (-1.45, .824)], .035, white, (0, f - .045, 0), .01, e)
    slab([(1.29, .84), (1.33, .84), (1.02, 1.26), (.97, 1.26)], .95, glass, (.035, 0, 0), .01, e)
    for x0 in (-.15, .48):
        box((.012, .02, .9), mat('#9aa3aa', .5), (x0, f - .005, .78), .003, e)
    box((.62, .02, .012), mat('#9aa3aa', .5), (.16, f - .005, .77), .003, e)
    for x in (-.72, .36, .62):
        box((.1, .03, .025), chrome, (x, f - .075, .775), .008, e)
    for x in (-.98, 1.0):                        # wheel arches
        slab([(math.cos(a) * .275, math.sin(a) * .275) for a in [math.pi * i / 24 for i in range(25)]], .05, black, (x, f - .012, .3), .004, e, smooth=False)
    box((.16, 1.14, .1), black, (1.53, 0, .34), .03, e)
    box((.14, 1.14, .1), black, (-1.52, 0, .34), .03, e)
    ball((1.53, -.44, .55), (.05, .1, .075), mat('#fff3c4', .15, coat=1, emit=1.2), e)
    ball((-1.54, -.47, .55), (.025, .06, .1), mat('#d32a1c', .2, coat=1, emit=.4), e)
    tube([(1.2, -.55, .86), (1.24, -.66, .9)], .012, black, e, n=8)
    box((.05, .05, .14), black, (1.25, -.68, .94), .015, e)
    # the band of tibeb its driver is proud of
    b = bmesh.new()
    uv = b.loops.layers.uv.new('UVMap')
    q = b.faces.new([b.verts.new(v) for v in ((-1.44, -.561, .47), (1.3, -.561, .47), (1.3, -.561, .6), (-1.44, -.561, .6))])
    for l, c in zip(q.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    me = bpy.data.meshes.new('band')
    b.to_mesh(me)
    b.free()
    obj(me, woven('hem', 11, rough=.3), smooth=False, parent=e)
    # roof rack
    for y in (-.42, .42):
        tube([(-1.3, y, 1.44), (.78, y, 1.44)], .016, chrome, e, n=8, sub=1)
        tube([(-1.3, y, 1.52), (.78, y, 1.52)], .016, chrome, e, n=8, sub=1)
        for i in range(7):
            tube([(-1.3 + i * .346, y, 1.34), (-1.3 + i * .346, y, 1.53)], .013, chrome, e, n=8, sub=1)
    # flowers heaped on it, and the yellow jerrycan that goes everywhere
    F = flora()
    r = Random(12)
    heads = []
    for i in range(6):
        p = Plant()
        p.flower(Matrix.Identity(4), 1, (1, .95, 1, .85, 1, .7)[i], 80 + i, fine=False)
        heads.append(p.done(F))
    lv = []
    for i in range(3):
        p = Plant()
        p.leaf(Matrix.Identity(4), 1, i)
        lv.append(p.done(F))
    for i in range(120):
        x = r.uniform(-1.28, .1)
        y = r.uniform(-.44, .4)
        top = 1.5 + .22 * math.sin((x + 1.3) / 1.4 * math.pi) ** .6
        put(r.choice(lv), (x, y, top - .06), (r.uniform(-40, 40), r.uniform(-30, 30), r.uniform(0, 360)), r.uniform(.18, .28), e)
        if i < 74:
            put(heads[i % 6], (x, y, top + r.uniform(-.03, .05)), (r.uniform(10, 85), r.uniform(-40, 40), r.uniform(0, 360)), r.uniform(.1, .145), e)
    jc = mat('#f3b50c', .4, coat=.3)
    box((.2, .15, .28), jc, (.72, -.3, 1.58), .035, e)
    tube([(.65, -.3, 1.72), (.66, -.3, 1.77), (.74, -.3, 1.77), (.76, -.3, 1.72)], .015, jc, e, n=8)
    ball((.79, -.3, 1.73), (.03, .03, .025), mat('#1c1e20', .5), e)
    return e


if wanted('bus'):
    reset()
    bus()
    studio((0, 0, .9), 1.9, power=1.0)
    camera((0, 0, 1.0), 3.5, az=0, el=6, persp=False)
    render('enkutatash/bus', 1000, 620)
if wanted('bus-sheep'):
    N = 8
    for f in range(N):
        reset()
        w = TAU * f / N
        h = sheep(empty((0, 0, 0), (0, 2 * math.sin(w), 0)))
        h.rotation_euler = (0, rad(10 + 7 * math.sin(w)), rad(-24))
        studio((0, 0, 0), .7)
        camera((.08, 0, .02), .95, az=14, el=8)
        render('enkutatash/bus-sheep', 170, 130, f)
if wanted('bus-wheel'):
    reset()
    tyre, rim = mat('#1a1b1d', .8, bump=.2), mat('#d5dade', .25, metal=1)
    lathe(curve_profile([(.13, -.05), (.2, -.08), (.235, -.05), (.24, 0), (.235, .05), (.2, .08), (.13, .05)], 5), tyre, rot=(90, 0, 0))
    lathe([(0, .02), (.05, .03), (.06, .045), (.135, .03), (.15, .05), (.155, 0)], rim, rot=(90, 0, 0))
    for i in range(6):
        a = TAU * i / 6
        ball((math.cos(a) * .1, -.03, math.sin(a) * .1), (.022, .012, .022), mat('#33383c', .5))
    ball((0, -.045, 0), (.035, .02, .035), mat('#1c5fb4', .3))
    studio((0, 0, 0), .5)
    camera((0, 0, 0), .5, el=0)
    render('enkutatash/bus-wheel', 143, 143)


# ---------- Chibo: the torch of dry branches that is lit on the eve ----------
if wanted('chibo'):
    reset()
    r = Random(4)
    barks = [mat(c, .9, bump=.6, scale=30) for c in ('#7a4e2a', '#946238', '#5d3a20', '#a8743f')]
    for i in range(120):
        a, q = r.uniform(0, TAU), math.sqrt(r.random())
        x, y = math.cos(a) * q * .34, math.sin(a) * q * .34
        tx, ty = (math.cos(a + .35) * q * .1 + r.uniform(-.05, .05), math.sin(a + .35) * q * .1 + r.uniform(-.04, .04))
        h = r.uniform(1.5, 2.05) * (1.05 - .25 * q)
        tube([(x, y, 0), (x * .62, y * .62, .7), (mixf(x * .5, tx, .7), mixf(y * .5, ty, .7), h * .72), (tx, ty, h)], [.026, .022, .017, .008], r.choice(barks), n=7, sub=3)
    rope_ = mat('#d9b26a', .9, bump=.6, scale=60)
    for z, q in ((.42, .278), (.82, .215), (1.16, .17)):
        for k in range(3):
            tube([(math.cos(a) * q, math.sin(a) * q, z + k * .03 + .012 * math.sin(a)) for a in [TAU * i / 26 for i in range(27)]], .02, rope_, n=8, sub=1, caps=False)
    F = flora()
    p = Plant()
    for i in range(7):
        a = rad(-170 + i * 26)
        p.flower(Matrix.Translation((math.cos(a) * .3, math.sin(a) * .3, .5 + .02 * (i % 2))) @ Vector((math.cos(a), math.sin(a), .45)).to_track_quat('Z', 'Y').to_matrix().to_4x4(), .1, 1, i, fine=False)
        p.leaf(Matrix.Translation((math.cos(a) * .28, math.sin(a) * .28, .46)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(.5, 4, 'Y'), .22, i, 4)
    put(p.done(F))
    for i in range(16):
        a, q = r.uniform(0, TAU), r.uniform(.36, .62)
        tube([(math.cos(a) * q, math.sin(a) * q, .03), (math.cos(a + .8) * q * .9, math.sin(a + .8) * q * .9, .07)], .03, r.choice(barks), n=8)
    area((-2.5, -3.5, 2.5), (0, 0, .8), 2, 130, '#ffe6c4')
    area((0, -.8, 3.2), (0, 0, 1.2), .8, 60, '#ffa04a')
    area((2.5, 2, 3), (0, 0, .8), 2, 110, '#ffb060')
    world(strength=.3, top='#ff9a4a', low='#3a2414')
    camera((0, 0, .98), 1.7, az=0, el=6)
    render('enkutatash/chibo', 300, 390)


# ---------- The near edge of the grass, in front of whoever walks by; and a spray of flowers for the corner of a frame ----------
def verge(night):
    reset()
    P = PAL[night]
    r = Random(17)
    gr = [leafy(c, P['grass'][1], .25) for c in P['grass']]
    F = flora()
    plants, tufts = flower_plants(F, 12, 8, fine=True, lo=.3, hi=.7), tuft_meshes(gr, 4, tall=.4, k=5, blades=34)
    ground(32, 2.6, land_mat(P['near'], P['far'], P['haze'], 8, 26, 0, night), lambda x, y: 0, (0, -4.7, 0), .4)
    for i in range(2600):
        put(r.choice(tufts), (r.uniform(-11.5, 11.5), -3.5 - 1.9 * r.random() ** .8, 0), (0, 0, r.uniform(0, 360)), r.uniform(.6, 1.05))
    for i in range(250):
        x = r.uniform(-11.5, 11.5)
        if math.sin(x * 1.9) + .8 * math.sin(x * .73 + 1) + .5 * math.sin(x * 4.1) < r.uniform(-.3, .9):
            continue
        put(r.choice(plants), (x, r.uniform(-5.3, -3.9), -.03), (0, 0, r.uniform(-50, 50)), r.uniform(.85, 1.2))
    sky_light(night)
    camera((0, 0, .06), 21, az=0, el=6, dist=60)
    render('enkutatash/verge-' + ('night' if night else 'day'), 3200, 190)


for q in (0, 1):
    if wanted('verge-' + ('night' if q else 'day')):
        verge(q)

if wanted('spray'):
    reset()
    F = flora()
    r = Random(6)
    p = Plant()
    spots = [(0, 0, .43, 1), (.62, -.12, .36, 1), (-.1, .66, .37, 1), (1.12, .04, .27, .92), (.06, 1.2, .28, .95), (1.52, -.1, .2, .62), (-.12, 1.62, .2, .55), (.44, .42, .27, 1)]
    for i, (x, z, k, o) in enumerate(spots):
        p.stem([(.05, .3, .05), (x * .5, .25, z * .5), (x, .06, z)], .024, .018)
        a = Vector((x * .35 - .1, -1, z * .35 + .25)).normalized()
        p.flower(Matrix.Translation((x, -.05 - .05 * (i % 3) - (.1 if i == 0 else 0), z)) @ a.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(i * 1.3, 4, 'Z'), k, o, 60 + i)
    for i in range(26):
        f = i / 26
        along = i % 2
        t = r.uniform(-.1, 1.5)
        x, z = (t, r.uniform(-.2, .12)) if along else (r.uniform(-.2, .12), t)
        ang = r.uniform(-70, 60) if along else r.uniform(30, 160)
        p.leaf(Matrix.Translation((x, .16 + .1 * r.random(), z)) @ Matrix.Rotation(-rad(ang), 4, 'Y') @ Matrix.Rotation(rad(-90 + r.uniform(-25, 25)), 4, 'X'), r.uniform(.42, .66), i)
    put(p.done(F))
    studio((.6, 0, .6), 1.5, power=.95)
    camera((.6, 0, .62), 3.15, el=0)
    render('enkutatash/spray', 460, 460)


# ---------- A sprig of its fine leaves, for the year written in flowers ----------
if wanted('sprig'):
    reset()
    p = Plant()
    for i, (a, k) in enumerate(((58, .62), (4, .72), (-48, .6))):
        p.leaf(Matrix.Rotation(rad(-a), 4, 'Y') @ Matrix.Rotation(rad(-90 + 8 * i), 4, 'X'), k, i)
    put(p.done(flora()))
    studio((0, 0, .3), .9)
    camera((.1, 0, .3), 1.9, el=0)
    render('enkutatash/sprig', 120, 120)
