"""Christmas: the reindeer, Santa in his sleigh, the snowy village, the snowman and the baubles."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

FUR = '#8a4f2a'
engine(96)


def fur(c=FUR, b=.35):
    return mat(c, .75, sss=.12, sheen=.5, bump=b, scale=60, detail=6)


def deer(t, nose=False):
    """One stride. t runs 0 to 1 and comes back to where it started."""
    reset()
    w = TAU * t
    s = lambda k=0: math.sin(w + k)
    coat, belly, dark = fur(), fur('#ecd3b2'), mat('#3a2013', .4, coat=.4)
    red, gold = mat('#c8140e', .5, sheen=.4, bump=.15, scale=90), mat('#f2b632', .22, metal=1)
    body = empty((0, 0, .03 * s(1.2)), (0, 4 * s(.4), 0))
    P = []
    P.append(ball((-.24, 0, .6), (.275, .25, .265), None, body))
    P.append(ball((.03, 0, .6), (.29, .245, .25), None, body))
    P.append(ball((.25, 0, .66), (.235, .235, .255), None, body))
    P.append(tube([(.28, 0, .74), (.4, 0, .92), (.46, 0, 1.08)], [.19, .16, .15], None, body))

    def leg(x, y, z, a, k, back=False):             # a: how far forward the thigh is, k: how much the knee folds
        a, k = math.radians(a), math.radians(k)
        hip = Vector((x, y, z))
        knee = hip + Vector((math.sin(a), 0, -math.cos(a))) * .21
        fold = a + k if back else a - k
        foot = knee + Vector((math.sin(fold), 0, -math.cos(fold))) * .22
        P.append(tube([hip + Vector((0, 0, .06)), hip, knee, foot], [.135 if back else .11, .12 if back else .098, .066, .052], None, body, sub=4))
        d = (foot - knee).normalized()
        h = ball(foot + d * .035, (.07, .064, .054), dark, body)
        h.rotation_euler = (0, -math.atan2(d.x, -d.z), 0)
    leg(.28, -.13, .54, 36 + 32 * s(0), 70 - 44 * s(.3))
    leg(.3, .13, .54, 36 + 32 * s(.6), 70 - 44 * s(.9))
    leg(-.32, -.13, .54, -24 - 34 * s(.35), -34 - 30 * s(1.3), True)
    leg(-.3, .13, .54, -24 - 34 * s(.95), -34 - 30 * s(1.9), True)
    hd = empty((.5, 0, 1.2), (0, 8 + 5 * s(2.2), 0), body)
    P.append(ball((0, 0, .03), (.245, .225, .23), None, hd))
    P.append(ball((.19, 0, -.06), (.17, .16, .135), None, hd))
    bpy.context.view_layer.update()
    blend(P, .016, coat, 8)
    ball((.262, 0, -.082), (.132, .145, .108), belly, hd)
    if nose:
        ball((.385, 0, -.02), .072, mat('#f01208', .15, sss=.2, coat=1, emit=.25), hd)
    else:
        ball((.378, 0, -.024), (.058, .066, .052), mat('#2b1710', .2, coat=1), hd)
    tube([(.372, -.05, -.118), (.352, -.09, -.138), (.32, -.118, -.13)], .009, mat('#7c4a2c', .6), hd, n=10)
    for y in (-1, 1):
        ball((.128, y * .18, .062), (.045, .032, .062), mat('#0c0705', .06, coat=1), hd)
        ball((.15, y * .208, .09), .016, mat('#ffffff', .2, emit=1.2), hd)
        ball((.13, y * .213, .038), .008, mat('#ffffff', .2, emit=.8), hd)
        ball((.17, y * .172, -.03), (.03, .012, .022), mat('#e8705a', .7, sss=.3), hd)
        tube([(.09, y * .185, .165), (.125, y * .185, .19), (.165, y * .17, .182)], .013, fur('#5e3218'), hd, n=10)
        ball((-.1, y * .285, .13), (.06, .135, .075), fur(), hd, (y * 24, 0, -y * 20))
        ball((-.078, y * .288, .127), (.038, .1, .05), mat('#f0b9a0', .7, sss=.3), hd, (y * 24, 0, -y * 20))
        ant = mat('#e3c08d', .55, sss=.15, bump=.25, scale=40)
        a = empty((-.03, y * .09, .22), (y * -20, -10, 0), hd)
        tube([(0, 0, -.03), (-.05, 0, .1), (-.03, 0, .23), (.04, 0, .32)], [.04, .037, .033, .024], ant, a, n=14)
        tube([(-.045, 0, .09), (.05, 0, .15), (.08, 0, .2)], [.034, .028, .021], ant, a, n=14)
        tube([(-.035, 0, .2), (-.115, 0, .26), (-.13, 0, .32)], [.03, .026, .02], ant, a, n=14)
    blend([ball((-.04, 0, .255), (.09, .075, .055), None, hd), ball((.05, 0, .262), (.06, .05, .045), None, hd)], .012, fur('#a4633a'), 4)
    ball((-.5, 0, .74 + .02 * s(1)), (.1, .08, .09), belly, body, (0, 30, 0))
    ring = lambda x, z, ry, rz, tilt, m, r=.026: tube([(x + math.sin(tilt) * math.sin(k) * rz, math.cos(k) * ry, z + math.cos(tilt) * math.sin(k) * rz) for k in [TAU * i / 28 for i in range(29)]], r, m, body, n=12, sub=2, caps=False)
    ring(.37, .86, .2, .205, -.7, red, .036)
    ring(-.02, .6, .262, .262, 0, red, .03)
    tube([(.33, -.21, .83), (.15, -.255, .68), (-.02, -.265, .64)], .022, red, body, n=10)
    b = empty((.5, 0, .69), (0, -14 * s(.9), 0), body)
    ball((0, 0, -.05), .07, gold, b)
    ball((-.02, -.274, .61), .036, gold, body)


def deer_shot(name, nose):
    N = 16
    for f in range(0, N, 5 if QUICK else 1):
        deer(f / N, nose)
        studio((0, 0, .8), 1.25)
        camera((.02, 0, .86), 2.05, az=16, el=6)
        render(f'christmas/{name}', 520, 460, f)


if wanted('deer'):
    deer_shot('deer', False)
if wanted('rudolph'):
    deer_shot('rudolph', True)


# ---------- Santa ----------
def fluff(objs, voxel=.018, c='#fbf8f3', strength=.03, size=.06):
    return rough_up(blend(objs, voxel, mat(c, .85, sss=.25, sheen=.6), 2), strength, size, 2)


def present(size, c, ribbon, loc, rot=(0, 0, 0), parent=None):
    e = empty(loc, rot, parent)
    x, y, z = size
    box(size, mat(c, .38, coat=.3), (0, 0, 0), .018, e)
    r = mat(ribbon, .28, metal=.35, coat=.5)
    box((x * .2, y * 1.03, z * 1.03), r, (0, 0, 0), .008, e)
    box((x * 1.03, y * .2, z * 1.03), r, (0, 0, 0), .008, e)
    for k in (-1, 1):
        tube([(0, 0, z / 2), (k * x * .2, 0, z / 2 + x * .26), (k * x * .36, 0, z / 2 + x * .14), (k * .01, 0, z / 2 + .01)], x * .055, r, e, n=12, flat=2.4)
    ball((0, 0, z / 2 + x * .05), x * .09, r, e)
    return e


def sleigh(t):
    reset()
    w = TAU * t
    s = lambda k=0: math.sin(w + k)
    red, gold = mat('#b80f0c', .22, coat=1, bump=.02), mat('#f0b02c', .2, metal=1)
    cloth, trim = mat('#d2160f', .7, sheen=.7, bump=.3, scale=70), '#fbf8f3'
    # the sleigh: a curled shell, gold piping, gold runners
    edge = [(-.86, 1.0), (-.8, .93), (-.68, .8), (-.42, .7), (-.1, .66), (.2, .62), (.42, .62), (.6, .72), (.74, .9), (.84, 1.04), (.96, 1.06), (1.0, .97)]
    low = [(.97, .82), (.86, .62), (.68, .4), (.46, .27), (.1, .22), (-.4, .22), (-.66, .3), (-.84, .5), (-.92, .76)]
    sm = lambda P: [(v[0], v[1]) for v in curve_profile([(x + 5, z) for x, z in P], 6)]
    e2 = [(x - 5, z) for x, z in sm(edge)]
    l2 = [(x - 5, z) for x, z in sm(low)]
    slab(e2 + l2, .82, red, (0, 0, 0), .05)
    for y in (-.41, .41):
        tube([(x, y, z) for x, z in edge], .034, gold, n=14, sub=6)
        tube([(x * .985, y * 1.0, z + .02) for x, z in [(.86, .64), (.68, .43), (.46, .31), (.1, .265), (-.4, .265), (-.64, .34), (-.8, .52)]], .017, gold, n=10, sub=6)
        # a scroll on the side
        tube([(-.42 + math.cos(a) * r, y * 1.01, .47 + math.sin(a) * r) for a, r in [(i * .42, .012 + i * .0072) for i in range(18)]], .014, gold, n=10, sub=3)
        tube([(.3 - math.cos(a) * r, y * 1.01, .44 + math.sin(a) * r) for a, r in [(i * .42, .012 + i * .006) for i in range(16)]], .013, gold, n=10, sub=3)
        yr = y * .86
        tube([(-.98, yr, .06), (-.6, yr, 0), (0, yr, -.01), (.62, yr, 0), (.95, yr, .06), (1.16, yr, .22), (1.2, yr, .4), (1.08, yr, .47), (.99, yr, .38)], .032, gold, n=14, sub=8)
        for x in (-.5, .5):
            tube([(x, yr, .0), (x - .03, yr, .13), (x, yr, .27)], .025, gold, n=12)
    # the sack
    sack = mat('#7c1f1a', .85, sheen=.5, bump=.5, scale=45, mix='#6a1714')
    sk = blend([ball((-.5, 0, .98), (.36, .36, .36)), ball((-.44, 0, 1.26), (.26, .27, .2)), ball((-.6, .05, .86), (.3, .36, .3))], .025, sack, 8)
    rough_up(sk, .05, .22, 1)
    tube([(-.44 + math.cos(a) * .235, math.sin(a) * .25, 1.35 + .02 * math.cos(a * 3)) for a in [TAU * i / 24 for i in range(25)]], .035, sack, n=10, sub=2, caps=False)
    bb = .012 * s(1)
    present((.25, .25, .25), '#1c7a4b', '#f5c64a', (-.56, -.06, 1.44 + bb), (8, -14, 18))
    present((.2, .22, .3), '#2d63c8', '#ffffff', (-.3, .07, 1.45 - bb), (0, 16, -10))
    present((.2, .2, .2), '#f3ede2', '#d2160f', (-.44, .16, 1.55 + bb), (0, 4, 30))
    cane = [(-.68, .08, 1.35), (-.72, .08, 1.62), (-.74, .08, 1.72), (-.8, .08, 1.77), (-.87, .08, 1.74), (-.885, .08, 1.67)]
    tube(cane, .028, mat('#ffffff', .25, coat=1), n=14, sub=8)
    for i in range(6):
        a = i / 6
        ball((-.683 - .05 * a, .08, 1.38 + .32 * a), (.0315, .0315, .017), mat('#d2160f', .25, coat=1), None, (0, 24, 0))
    # Santa
    sb = empty((.12, 0, .6 + .012 * s(.5)), (0, -3 + 2 * s(.3), 0))
    b1 = blend([ball((0, 0, .26), (.31, .31, .32), None, sb), ball((.02, 0, .52), (.23, .25, .2), None, sb)], .02, cloth, 6)
    fluff([tube([(math.cos(a) * .215 + .035, math.sin(a) * .235, .63) for a in [TAU * i / 20 for i in range(21)]], .05, None, sb, sub=2, caps=False)])
    skin = mat('#f3b592', .5, sss=.35, coat=.1)
    # the arm with the reins, and the one that waves
    tube([(.05, -.2, .52), (.2, -.32, .38), (.42, -.27, .4)], [.115, .1, .085], cloth, sb)
    fluff([ball((.44, -.265, .405), (.055, .09, .09), None, sb)])
    ball((.525, -.255, .42), (.08, .066, .07), mat('#241a17', .6, sheen=.4), sb)
    ball((.52, -.275, .475), (.03, .03, .045), mat('#241a17', .6, sheen=.4), sb)
    ar = empty((.03, .2, .52), (0, 10 + 14 * s(0), 0), sb)
    tube([(0, 0, 0), (.13, .13, .17), (.17, .15, .4)], [.11, .098, .082], cloth, ar)
    fluff([ball((.175, .15, .43), (.09, .09, .05), None, ar)])
    ball((.185, .15, .525), (.07, .062, .082), mat('#241a17', .6, sheen=.4), ar)
    ball((.115, .13, .5), (.028, .03, .045), mat('#241a17', .6, sheen=.4), ar, (0, -40, 0))
    h = empty((.06, 0, .86), (0, 2 + 3 * s(1.1), 0), sb)
    ball((0, 0, 0), (.215, .205, .21), skin, h)
    ball((.215, 0, -.02), (.058, .056, .052), mat('#ee9a7c', .45, sss=.4, coat=.2), h)
    for y in (-1, 1):
        ball((.178, y * .088, .032), (.022, .025, .034), mat('#160d0a', .08, coat=1), h)
        ball((.197, y * .098, .046), .008, mat('#ffffff', .2, emit=1), h)
        ball((.165, y * .13, -.04), (.04, .042, .034), mat('#ea8168', .6, sss=.4), h)
        ball((-.01, y * .205, -.01), (.04, .03, .055), skin, h)
        fluff([tube([(.185, y * .045, .098), (.19, y * .1, .112), (.155, y * .15, .09)], [.02, .026, .015], None, h, n=12)], .009, strength=.012, size=.03)
    fluff([ball((.08, 0, -.17), (.165, .21, .15), None, h), ball((.1, 0, -.3), (.13, .165, .14), None, h), ball((.1, 0, -.4), (.075, .09, .1), None, h),
           ball((-.02, -.17, -.09), (.08, .05, .13), None, h), ball((-.02, .17, -.09), (.08, .05, .13), None, h)], .016, strength=.05, size=.075)
    fluff([tube([(.245, y * .01, -.075), (.22, y * .085, -.095), (.155, y * .16, -.07)], [.045, .043, .018], None, h, n=14) for y in (-1, 1)], .011, strength=.018, size=.04)
    hat = mat('#d2160f', .7, sheen=.7, bump=.3, scale=70)
    fl = 4 * s(.9)
    blend([ball((-.01, 0, .13), (.205, .2, .13), None, h), tube([(-.01, 0, .17), (-.03, 0, .33), (-.14, 0, .44 + .01 * s(0)), (-.27, 0, .4 + fl * .006), (-.34, 0, .29 + fl * .008)], [.175, .13, .09, .06, .035], None, h)], .016, hat, 6)
    fluff([tube([(math.cos(a) * .21 + .0, math.sin(a) * .208, .105 + .035 * math.cos(a)) for a in [TAU * i / 20 for i in range(21)]], .05, None, h, sub=2, caps=False)], .014, strength=.03, size=.05)
    fluff([ball((-.355, 0, .245 + fl * .008), .07, None, h)], .012, strength=.03, size=.05)


if wanted('sleigh'):
    N = 12
    for f in range(0, N, 5 if QUICK else 1):
        sleigh(f / N)
        studio((0, 0, .9), 1.45)
        camera((.1, 0, .92), 2.5, az=16, el=6)
        render('christmas/sleigh', 760, 660, f)


# ---------- the village ----------
WARM = {'emit': 5.5}


def window(e, x, y, z, w, h, lit, frame='#f7f2e8'):
    f = mat(frame, .5)
    glass = mat('#ffb63c', .3, **WARM) if lit else mat('#4d6076', .12, coat=1)
    box((w, .03, h), glass, (x, y, z), .004, e)
    for dx, dz, sx, sz in ((0, h / 2, w + .05, .035), (0, -h / 2, w + .07, .045), (-w / 2, 0, .035, h), (w / 2, 0, .035, h), (0, 0, .02, h), (0, 0, w, .02)):
        box((sx, .06, sz), f, (x + dx, y - .01, z + dz), .006, e)
    s = box((w + .1, .1, .04), mat('#f8fbff', .8, sss=.3), (x, y - .03, z - h / 2 + .035), .018, e)
    return s


def wreath(e, x, y, z, r):
    g = mat('#1d6b43', .8, bump=.6, scale=60)
    rough_up(tube([(x + math.cos(a) * r, y, z + math.sin(a) * r) for a in [TAU * i / 24 for i in range(25)]], r * .34, g, e, n=12, sub=3, caps=False), .02, .03)
    for i in range(6):
        a = TAU * i / 6 + .4
        ball((x + math.cos(a) * r, y - r * .32, z + math.sin(a) * r), r * .13, mat('#d2160f', .2, coat=1), e, seg=16)
    for k in (-1, 1):
        tube([(x, y - r * .3, z - r * .95), (x + k * r * .45, y - r * .32, z - r * .7), (x + k * r * .5, y - r * .32, z - r * 1.15), (x, y - r * .3, z - r * .98)], r * .1, mat('#d2160f', .4, sheen=.4), e, n=10, flat=1.6)


def house(x, y, w, h, roof, wall, door, lit, seed=1, floors=1, style='gable', rot=0, z=0):
    """A plump little house, w wide and h to the eaves, with a thick quilt of snow on the roof."""
    r = random.Random(seed)
    e = empty((x, y, z), (0, 0, rot))
    d = w * .85
    wm, trim = mat(wall, .75, bump=.12, scale=25), mat('#f7f2e8', .6)
    box((w, d, h), wm, (0, 0, h / 2), .03, e)
    snow = mat('#f8fbff', .8, sss=.35, bump=.12, scale=14)
    rh, ov = roof, .14
    if style == 'gable':            # the gable faces us
        slab([(-w / 2, h - .02), (w / 2, h - .02), (0, h + rh - .02)], d, wm, (0, 0, 0), .01, e)
        pts = [(-w / 2 - ov, h - ov * rh / (w / 2)), (0, h + rh), (w / 2 + ov, h - ov * rh / (w / 2))]
        up = lambda k: [(px * (1 + k * .1), pz + k) for px, pz in pts]
        slab(up(0) + up(.07)[::-1], d + .22, mat('#5b3324', .7), (0, 0, 0), .015, e)
        q = slab([(px * 1.03, pz + .06) for px, pz in pts] + [(pts[2][0] * 1.08, pts[2][1] + .15), (w * .2, h + rh * .68 + .22), (0, h + rh + .235), (-w * .2, h + rh * .68 + .22), (pts[0][0] * 1.08, pts[0][1] + .15)], d + .3, snow, (0, 0, 0), .07, e, seg=6)
        rough_up(q, .06, .3, 1, sub=2)
        ball((0, -d / 2 - .02, h + rh * .42), .09, mat('#ffb63c', .3, **WARM) if lit else mat('#4d6076', .1, coat=1), e, seg=24).scale = (.1, .02, .1)
    else:                           # the long side faces us
        sec = [(-d / 2 - ov, h - .08), (0, h + rh), (d / 2 + ov, h - .08)]
        a = slab([(sx, sz) for sx, sz in sec] + [(sx * 1.02, sz + .07) for sx, sz in sec[::-1]], w + .24, mat('#5b3324', .7), (0, 0, 0), .015, e, rot=(0, 0, 90))
        q = slab([(sx * 1.04, sz + .06) for sx, sz in sec] + [(sec[2][0] * 1.1, sec[2][1] + .17), (0, h + rh + .24), (sec[0][0] * 1.1, sec[0][1] + .17)], w + .32, snow, (0, 0, 0), .07, e, rot=(0, 0, 90), seg=6)
        rough_up(q, .06, .3, 1, sub=2)
        slab([(-d / 2, h - .02), (d / 2, h - .02), (0, h + rh - .06)], w, wm, (0, 0, 0), .01, e, rot=(0, 0, 90))
    f = -d / 2 - .005
    # door with a step, a canopy of snow and a wreath
    dx = {1: -.22, 2: .22}.get(seed % 3, 0) * w
    dh = min(.62, h * .74)
    box((.34, .05, dh), mat(door, .4, coat=.4), (dx, f - .012, dh / 2), .012, e)
    for sx in (-.19, .19):
        box((.045, .09, dh + .03), trim, (dx + sx, f - .02, dh / 2), .01, e)
    box((.48, .16, .05), trim, (dx, f - .05, dh + .03), .012, e)
    rough_up(ball((dx, f - .06, dh + .075), (.26, .11, .05), snow, e), .02, .1)
    wreath(e, dx, f - .06, dh * .66, .085)
    ball((dx + .115, f - .05, dh * .45), .018, mat('#f0b02c', .2, metal=1), e, seg=16)
    box((.5, .22, .06), snow, (dx, f - .12, .03), .03, e)
    ws = [q for q in (-.32 * w, 0, .32 * w) if abs(q - dx) > .32]
    for q in ws:
        window(e, q, f, min(h * .55, .5), .24, .3, lit)
    if floors == 2:
        for q in (-.28 * w, .28 * w):
            window(e, q, f, h * .8, .22, .28, lit)
    # chimney
    cx, cz = w * .27, h + rh * (.62 if style == 'gable' else .75)
    box((.2, .2, .56), mat('#a5452f', .8, bump=.5, scale=30, mix='#7d2f20'), (cx, .1, cz + .1), .015, e)
    box((.26, .26, .06), mat('#8a3a28', .8), (cx, .1, cz + .38), .012, e)
    rough_up(ball((cx, .1, cz + .43), (.15, .15, .07), snow, e), .02, .1)
    # bulbs along the eaves
    n = max(6, int(w / .16))
    for i in range(n + 1):
        k = i / n
        if style == 'gable':
            px = (k - .5) * (w + 2 * ov)
            pz = h + rh * (1 - abs(px) / (w / 2)) - .055
        else:
            px, pz = (k - .5) * (w + .2), h - .1
        c = ['#ff4a35', '#ffd34d', '#46d07f', '#5aa8ff'][i % 4]
        ball((px, -d / 2 - (.125 if style == 'gable' else .19), pz), .024, mat(c, .2, emit=3.4 if lit else .25), e, seg=12)
    return e


def lamp(x, y, lit, z=0):
    m = mat('#1f2a2e', .4, metal=.6)
    e = empty((x, y, z))
    tube([(0, 0, 0), (0, 0, .95)], .02, m, e, n=10)
    lathe([(0, 0), (.07, 0), (.05, .06), (.025, .12)], m, (0, 0, 0), e, 24)
    lathe([(.0, .0), (.045, 0), (.07, .16), (0, .16)], mat('#ffd98a', .3, emit=9 if lit else .15), (0, 0, .95), e, 6)
    lathe([(.095, .16), (.05, .22), (.012, .25), (0, .27)], m, (0, 0, .95), e, 6)
    rough_up(ball((0, 0, 1.18), (.085, .085, .04), mat('#f8fbff', .8, sss=.3), e), .01, .06)
    if lit:
        d = bpy.data.lights.new('l', 'POINT')
        d.energy, d.color, d.shadow_soft_size = 9, lin('#ffc268'), .08
        o = bpy.data.objects.new('l', d)
        o.location = (x, y - .12, z + 1.0)
        bpy.context.collection.objects.link(o)
    return e


def dusk(night, c, r):
    """Daylight for the light page; moonlight for the dark one."""
    c = Vector(c)
    if night:
        area(c + Vector((-6, -7, 9)), c, 9, 520, '#8fb2ff')
        area(c + Vector((8, 9, 6)), c, 9, 620, '#7da2f0')
        world(strength=.28, top='#5f7fbe', low='#1a2a4a')
    else:
        area(c + Vector((-7, -8, 10)), c, 8, 1500, '#fffaf2')
        area(c + Vector((8, 9, 7)), c, 9, 800, '#d6e6ff')
        world(strength=.8, top='#f4f9ff', low='#bcd6f5')


def hill(seed, amp=.22, base=0):
    r = random.Random(seed)
    ks = [(r.uniform(.25, .7), r.uniform(.2, .6), r.uniform(0, 9), r.uniform(.3, 1)) for _ in range(5)]
    return lambda x, y: base + amp * sum(a * math.sin(kx * x + ph) * math.cos(ky * y + ph * .7) for kx, ky, ph, a in ks) / 2


GREENS = ['#1c5a40', '#22694a', '#184e39', '#2a7551']


def village(night, lit):
    reset()
    WARM['emit'] = 5.5 if night else 1.1
    H = hill(4, .16)
    ground(40, 17, fade_y(mat('#f4f9ff', .85, sss=.4, bump=.15, scale=6.01), (3.2, 7), (-3.1, -1.5)), lambda x, y: H(x, y) + max(0, y - 1.2) * .16 + min(0, y + 1.6) * .12, (0, 0, 0), .16)
    spots = [(-10.3, 1.0, .9, .55, '#c9502f', '#1f4f7a', 'gable', 1), (-8.1, .9, .75, .5, '#e9c27a', '#9b1f1a', 'side', 1), (-5.9, .82, 1.25, .62, '#5d8f79', '#7c2318', 'gable', 2),
             (-3.4, 1.3, .72, .55, '#d9583a', '#1c6b45', 'side', 1), (-.6, .9, .85, .6, '#e8a44a', '#1d3f66', 'gable', 1), (1.7, .8, 1.3, .58, '#6d8fb8', '#a3241c', 'gable', 2),
             (4.1, 1.3, .75, .52, '#e6b0a0', '#1c6b45', 'side', 1), (6.6, .9, .92, .6, '#c9502f', '#e9c27a', 'gable', 1), (8.9, 1.15, .75, .52, '#8fb08a', '#9b1f1a', 'side', 1), (10.9, .9, .85, .55, '#e9c27a', '#1d3f66', 'gable', 1)]
    r = random.Random(7)
    for i, (x, w, h, rf, wall, door, st, fl) in enumerate(spots):
        y = r.uniform(-.25, .5)
        house(x, y, w, h, rf, wall, door, lit, i + 1, fl, st, r.uniform(-9, 9), H(x, y) + max(0, y - 1.2) * .16 - .04)
    t = 0
    for i in range(46):
        x, y = r.uniform(-14, 14), r.uniform(1.6, 5.5)
        pine((x, y, H(x, y) + (y - 1.2) * .16), r.uniform(.9, 1.9), snowy(r.choice(GREENS), r.uniform(.35, .6)), seed=i, fat=r.uniform(.3, .4))
    for i, x in enumerate([-9.25, -7.0, -4.75, -2.0, .55, 2.85, 5.3, 7.8, 9.95, -11.6, 12.0]):
        y = r.uniform(-.9, .1)
        pine((x, y, H(x, y) - .03), r.uniform(.75, 1.15), snowy(r.choice(GREENS), r.uniform(.4, .6)), seed=100 + i, fat=.36)
    for x in (-8.9, -4.35, .15, 3.25, 7.45):
        lamp(x, -1.15, lit, H(x, -1.15) + .02)
    fence = mat('#e8ddd0', .7)
    for x0 in (-6.9, 1.0, 5.0):
        for i in range(6):
            x = x0 + i * .2
            box((.05, .03, .3), snowy('#8a6242', .5), (x, -1.0, H(x, -1) + .13), .01)
        tube([(x0 - .05, -1.0, H(x0, -1) + .2), (x0 + 1.05, -1.0, H(x0 + 1, -1) + .2)], .016, snowy('#8a6242', .5), n=8)
    dusk(night, (0, 0, 1), 1)
    camera((0, 0, 1.05), 21, az=0, el=9, dist=60)
    n = {(0, 0): 'day', (0, 1): 'day-lit', (1, 0): 'night', (1, 1): 'night-lit'}[(night, lit)]
    render(f'christmas/village-{n}', 3200, 600)


for a, b, n in ((0, 0, 'village-day'), (0, 1, 'village-day-lit'), (1, 0, 'village-night'), (1, 1, 'village-night-lit')):
    if wanted(n):
        village(a, b)


# ---------- the penguin who builds the snowman ----------
def penguin(t, pose='push', scarf='#d2160f', cap='#1c7a4b', spin=0, party=False):
    w = TAU * t
    s = lambda k=0: math.sin(w + k)
    up = {'push': .0, 'cheer': .16 * max(0, s(0)), 'skate': .0, 'slide': 0, 'sit': 0, 'hang': 0}[pose]
    lean = {'push': 13, 'cheer': 0, 'skate': 5, 'slide': 66, 'sit': -6, 'hang': 0}[pose]
    rock = {'push': 7 * s(0), 'cheer': 3 * s(1), 'skate': 0, 'slide': 0, 'sit': 3 * s(0), 'hang': 0}[pose]
    root = empty((0, 0, up), (0, 0, spin))
    e = empty((0, 0, .06) if pose != 'slide' else (-.25, 0, .27), (rock, lean, 0), root)
    ink, white = mat('#1d2a3f', .5, sheen=.4, coat=.15, bump=.12, scale=80), mat('#fbfaf6', .6, sss=.3, sheen=.4)
    beak = mat('#ff9a1f', .35, sss=.2, coat=.4)
    blend([ball((0, 0, .34), (.27, .28, .34), None, e), ball((0, 0, .66), (.225, .23, .215), None, e)], .018, ink, 9)
    blend([ball((.075, 0, .3), (.215, .225, .275), None, e), ball((.085, 0, .5), (.15, .17, .13), None, e)], .016, white, 7)
    blend([ball((.095, -.075, .675), (.145, .1, .125), None, e), ball((.095, .075, .675), (.145, .1, .125), None, e)], .012, white, 5)
    for y in (-1, 1):
        ball((.212, y * .088, .715), (.024, .03, .042), mat('#0b0d12', .06, coat=1), e)
        ball((.232, y * .098, .735), .0095, mat('#ffffff', .2, emit=1.3), e)
        ball((.19, y * .14, .64), (.02, .035, .024), mat('#ff9f8c', .7, sss=.3), e)
        # wings
        a = {'push': (y * -8, -68 + 6 * s(y), 0), 'cheer': (y * (-125 - 22 * s(.6)), 0, 0), 'skate': (y * (-62 + 6 * s(0)), 0, 0), 'slide': (y * -34, 24, 0), 'sit': (y * (-70 - 16 * s(y)), 0, 0), 'hang': (y * -158, 0, 0)}[pose]
        g = empty((.0, y * .245, .5), a, e)
        ball((0, 0, -.15), (.085, .045, .19), ink, g)
        # feet
        step = {'push': s(0 if y > 0 else math.pi), 'cheer': 0, 'skate': 0, 'slide': 0, 'sit': 0, 'hang': 0}[pose]
        if pose in ('sit', 'hang'):
            f = empty((.2 if pose == 'sit' else .02, y * .13, .04 if pose == 'sit' else -.05 + .03 * s(y)), (0, -58 if pose == 'sit' else 34, y * 10), e)
        elif pose == 'slide':
            f = empty((.0, y * .13, .0), (0, 70 + 10 * s(y), 0), e)
        elif pose == 'skate' and y > 0:
            f = empty((-.2, y * .12, .12), (0, 40, 0), e)
        else:
            f = empty((.07 + .09 * step, y * .13, .005 + .05 * max(0, step) - (.05 if up else 0)), (0, -lean + (18 if up else 0), y * 14), e)
        blend([ball((.0, 0, 0), (.085, .075, .035), None, f), ball((.07, -.045, -.004), (.06, .034, .026), None, f), ball((.085, 0, -.004), (.065, .034, .026), None, f), ball((.07, .045, -.004), (.06, .034, .026), None, f)], .011, beak, 4)
        if pose == 'skate':
            box((.26, .02, .05), mat('#dfe6ee', .12, metal=1), (.02, 0, -.055), .008, f)
    blend([ball((.255, 0, .665), (.085, .062, .034), None, e), ball((.24, 0, .645), (.06, .05, .026), None, e)], .009, beak, 3)
    if party:                        # a bow tie and a paper hat
        silk, gold = mat(scarf, .3, sheen=.4, coat=.3), mat('#f0b93a', .2, metal=1)
        for y in (-1, 1):
            blend([ball((.2, y * .075, .5), (.03, .07, .055), None, e), ball((.2, y * .115, .5), (.028, .03, .07), None, e)], .008, silk, 3)
        ball((.222, 0, .5), (.03, .028, .032), gold, e)
        h = empty((-.02, 0, .84), (0, -8, 0), e)
        lathe([(.0, .42), (.008, .42), (.15, .0), (.142, -.004), (0, .38)], mat(cap, .3, coat=.6), (0, 0, 0), h, 64)
        for k in range(3):           # gold bands round the cone
            z = .06 + k * .11
            r = .15 * (1 - z / .42) + .004
            tube([(math.cos(a) * r, math.sin(a) * r, z + .02 * math.sin(a * 6)) for a in [TAU * i / 48 for i in range(49)]], .009, gold, h, sub=2, caps=False, n=8)
        fluff([ball((0, 0, .43), .055, None, h)], .01, c='#f7d98a', strength=.04, size=.035)
        fluff([tube([(math.cos(a) * .15, math.sin(a) * .15, .005) for a in [TAU * i / 24 for i in range(25)]], .022, None, h, sub=2, caps=False)], .009, c='#f7d98a', strength=.03, size=.03)
        return e
    # scarf and cap
    sc = mat(scarf, .85, sheen=.8, bump=.7, scale=55)
    tube([(math.cos(a) * .215 + .015, math.sin(a) * .228, .525 + .015 * math.sin(2 * a)) for a in [TAU * i / 24 for i in range(25)]], .055, sc, e, sub=3, caps=False, n=16)
    fl = 8 * s(.5)
    g = empty((-.1, -.2, .52), (0, 0, 0), e)
    tube([(0, 0, 0), (-.08, -.05, -.05 + fl * .002), (-.17, -.07, -.07 + fl * .005), (-.26, -.06, -.12 + fl * .007)], [.045, .056, .062, .068], sc, g, n=14, flat=.4)
    cp = mat(cap, .85, sheen=.8, bump=.8, scale=50)
    ball((-.01, 0, .8), (.205, .205, .16), cp, e)
    tube([(math.cos(a) * .205 - .01, math.sin(a) * .208, .775) for a in [TAU * i / 24 for i in range(25)]], .042, mat('#fbf8f3', .85, sheen=.8, bump=.8, scale=50), e, sub=2, caps=False)
    fluff([ball((-.03, 0, .985), .068, None, e)], .012, strength=.04, size=.04)
    return e


for pose, N, wide in (('push', 12, 0), ('cheer', 12, 0), ('skate', 16, 1), ('slide', 1, 0)):
    if wanted('penguin-' + pose):
        for f in range(N):
            reset()
            penguin(f / N, pose, *(('#1f63c4', '#f2b632') if pose == 'skate' else ('#f2b632', '#d2160f') if pose == 'slide' else ('#d2160f', '#1c7a4b')), spin=360 * f / N if pose == 'skate' else 0)
            studio((0, 0, .5), .85)
            camera((0 if pose != 'slide' else .12, 0, .55 if pose != 'slide' else .4), 1.45, az={'skate': 0, 'slide': 26}.get(pose, 34), el=7)
            render('christmas/penguin-' + pose, 380, 380, None if N == 1 else f)


# ---------- the snowman, in parts that share one frame ----------
def snowman():
    reset()
    snow = mat('#f6faff', .85, sss=.45, bump=.25, scale=12)
    coal, stick = mat('#17181c', .5, bump=.4, scale=40), mat('#5b3a22', .85, bump=.6, scale=40)
    P = {}
    P['base'] = [rough_up(ball((0, 0, .4), (.47, .46, .42), snow), .03, .2, sub=1)]
    P['body'] = [rough_up(ball((0, 0, .98), (.35, .34, .32), snow), .025, .16, sub=1)] + [ball((.13, -.335 + .02 * i * i, .86 + .13 * i), .033, coal) for i in range(3)]
    e = empty((0, 0, 1.46), (0, 0, 14))
    P['head'] = [e]
    rough_up(ball((0, 0, 0), (.265, .26, .25), snow, e), .018, .12, sub=1)
    for x in (-.085, .1):
        ball((x, -.235, .05), (.03, .024, .038), coal, e)
        ball((x - .012, -.257, .066), .007, mat('#ffffff', .2, emit=1.2), e)
        ball((x * 1.75, -.205, -.045), (.036, .014, .024), mat('#ff9f8c', .8, sss=.3), e)
    for i in range(6):
        a = math.radians(-62 + i * 25)
        ball((math.sin(a) * .115 + .008, -.242 + abs(math.sin(a)) * .025, -.045 - math.cos(a) * .062), .0135, coal, e)
    tube([(.01, -.24, .0), (.03, -.36, -.004), (.045, -.47, -.02)], [.042, .03, .01], mat('#ff8420', .55, sss=.25, bump=.4, scale=50), e, n=16)
    hat = mat('#1a1c22', .55, sheen=.5, bump=.15, scale=70)
    h = empty((-.02, .0, 1.66), (4, -9, 0))
    P['hat'] = [h]
    lathe(curve_profile([(0, .0), (.3, .0), (.325, .018), (.3, .036), (.205, .045), (.19, .08), (.182, .22), (.196, .33), (.18, .355), (0, .36)], 5), hat, (0, 0, 0), h)
    lathe([(.196, .05), (.2, .055), (.196, .125), (.19, .13)], mat('#d2160f', .5, sheen=.5), (0, 0, 0), h)
    for k in (0, 1):
        ball((.1 + .05 * k, -.17 + .045 * k, .13), (.05, .02, .022), mat('#1d6b43', .5), h, (0, -30 + 60 * k, 0))
    ball((.115, -.175, .11), .021, mat('#d2160f', .2, coat=1), h)
    sc = mat('#1f7a4d', .85, sheen=.8, bump=.8, scale=45, mix='#17633e', mixscale=30)
    P['scarf'] = [tube([(math.cos(a) * .27, math.sin(a) * .265, 1.24 + .02 * math.sin(a * 2)) for a in [TAU * i / 28 for i in range(29)]], .066, sc, sub=3, caps=False, n=18),
                  tube([(.12, -.24, 1.22), (.17, -.33, 1.08), (.18, -.36, .9), (.2, -.35, .76)], [.05, .062, .064, .07], sc, n=16, flat=.42)]
    for i in range(5):
        P['scarf'].append(tube([(.152 + i * .024, -.35, .74), (.15 + i * .025, -.352, .66)], .009, mat('#f3efe4', .8), n=8))
    mit = mat('#d2160f', .85, sheen=.8, bump=.7, scale=55)
    def arm(k, pts, tw, hand):
        o = [tube(pts, [.026, .021, .017], stick, n=10), tube(tw, [.013, .009], stick, n=8)]
        x, y, z = hand
        o += [ball(hand, (.07, .055, .08), mit), ball((x - k * .055, y, z - .01), (.028, .03, .042), mit, None, (0, -k * 40, 0))]
        return o
    P['armr'] = arm(1, [(.28, -.05, 1.05), (.5, -.06, 1.2), (.62, -.08, 1.42)], [(.5, -.06, 1.2), (.62, -.06, 1.22)], (.65, -.08, 1.49))
    P['arml'] = arm(-1, [(-.28, -.05, 1.02), (-.52, -.06, .98), (-.68, -.08, .82)], [(-.52, -.06, .98), (-.62, -.06, 1.04)], (-.71, -.08, .75))
    studio((0, 0, 1), 1.35)
    camera((0, 0, 1.02), 1.9, az=0, el=6)
    everything = [o for v in P.values() for o in v]
    for k, v in P.items():
        hide(everything)
        show(v)
        render('christmas/snowman-' + k, 480, 560)
    hide(everything)
    for f in range(12):
        reset()
        rough_up(ball((0, 0, .5), .5, snow if f == 0 else mat('#f6faff', .85, sss=.45, bump=.5, scale=5, mix='#dfeaf8', mixscale=3), rot=(0, 30 * f, 0)), .0, .2)
        studio((0, 0, .5), 1.1)
        camera((0, 0, .5), 1.1, az=0, el=6)
        render('christmas/snowball', 230, 230, f)


if wanted('snowman'):
    snowman()


# ---------- the toy train ----------
def train():
    reset()
    red, green, gold = mat('#c8150f', .25, coat=1), mat('#17633e', .28, coat=1), mat('#f0b02c', .2, metal=1)
    cream, navy, black = mat('#f7ecd6', .4, coat=.4), mat('#1e3f73', .28, coat=1), mat('#22252b', .4, coat=.4)
    Y = .3
    def chassis(x, l):
        box((l, .44, .07), black, (x, 0, .27), .02)
        for y in (-Y + .02, Y - .02):
            for k in (-1, 1):
                ball((x + k * l / 2, y * .7, .27), (.035, .035, .035), gold)
    # engine, facing right
    x = 2.9
    chassis(x, 1.5)
    tube([(x - .2, 0, .62), (x + .66, 0, .62)], .245, red, caps=False, n=40, sub=1)
    for q in (-.08, .2, .48, .67):
        lathe([(.25, -.016), (.257, -.014), (.257, .014), (.25, .016)], gold, (x + q, 0, .62), rot=(0, 90, 0))
    lathe([(0, .035), (.1, .035), (.2, .02), (.247, 0), (.247, -.03)], black, (x + .685, 0, .62), rot=(0, 90, 0))
    lathe([(0, .05), (.055, .05), (.07, .03), (.07, 0)], gold, (x + .7, 0, .62), rot=(0, 90, 0))
    lathe(curve_profile([(.075, 0), (.07, .14), (.075, .2), (.115, .3), (.13, .34), (.105, .35), (.09, .32)], 5), black, (x + .47, 0, .84))
    lathe([(.122, .325), (.138, .33), (.138, .355), (.12, .36)], gold, (x + .47, 0, .84))
    lathe(curve_profile([(.085, 0), (.085, .06), (.05, .12), (0, .135)], 5), gold, (x + .12, 0, .85))
    box((.56, .54, .5), green, (x - .47, 0, .56), .03)
    for sx in (-.24, .24):
        for sy in (-.24, .24):
            box((.05, .05, .36), green, (x - .47 + sx, sy, .95), .012)
    slab([(-.36, 0), (.36, 0), (.3, .07), (0, .11), (-.3, .07)], .66, red, (x - .47, 0, 1.11), .02)
    rough_up(slab([(-.33, .05), (.33, .05), (.28, .13), (0, .18), (-.28, .13)], .6, mat('#f8fbff', .85, sss=.4), (x - .47, 0, 1.11), .03), .02, .1, sub=2)
    lathe([(0, .1), (.07, .09), (.09, 0), (.07, -.04)], gold, (x + .74, 0, .92), rot=(0, 90, 0))
    ball((x + .8, 0, .92), (.03, .07, .07), mat('#fff0b8', .2, emit=5))
    slab([(0, 0), (.22, -.13), (.0, -.13)], .5, gold, (x + .72, 0, .3), .012)
    wreath(empty((x + .785, 0, .62), (0, 0, 90)), 0, -.03, 0, .12)
    # the driver: the bear
    fb = mat('#b87c4a', .85, sheen=.7, bump=.5, scale=60)
    ball((x - .45, -.05, .86), (.13, .12, .14), fb)
    ball((x - .43, -.06, 1.0), (.105, .1, .095), fb)
    for y in (-.07, .06):
        ball((x - .45, y - .06, 1.085), .034, fb)
    ball((x - .34, -.07, .985), (.045, .045, .036), mat('#ecd0a8', .8))
    ball((x - .3, -.07, .995), .014, black)
    ball((x - .35, -.125, 1.02), .011, black)
    # tender of presents, car with a tree, car with the snow globe
    x = 1.35
    chassis(x, 1.15)
    box((1.12, .52, .34), navy, (x, 0, .47), .03)
    box((1.18, .57, .05), gold, (x, 0, .64), .015)
    for i in range(3):
        ball((x - .36 + i * .36, -.262, .47), (.09, .012, .09), gold)
        ball((x - .36 + i * .36, -.268, .47), (.07, .012, .07), cream)
    present((.36, .36, .34), '#d2160f', '#f5c64a', (x - .33, 0, .8), (0, 0, 8))
    present((.3, .32, .24), '#1c7a4b', '#ffffff', (x + .06, -.05, .76), (0, 0, -10))
    present((.28, .28, .4), '#f3ede2', '#d2160f', (x + .38, .02, .84), (0, 0, 16))
    present((.24, .24, .2), '#2d63c8', '#f5c64a', (x + .05, -.02, 1.03), (0, 0, 22))
    x = -.05
    chassis(x, 1.15)
    box((1.14, .5, .07), red, (x, 0, .34), .02)
    for sx in (-.5, .5):
        for sy in (-.2, .2):
            tube([(x + sx, sy, .34), (x + sx, sy, .62)], .025, gold, n=10)
    e = empty((x, 0, .37), (0, 0, 0))
    lathe([(0, 0), (.13, 0), (.17, .16), (0, .16)], cream, (0, 0, 0), e)
    pine((0, 0, .1), .98, snowy('#1f6a48', .2), seed=5, fat=.38, parent=e)
    r = random.Random(3)
    for i in range(34):
        k = r.uniform(.05, .82)
        a = r.uniform(math.pi, TAU)
        q = .98 * .38 * (1 - k) ** .85 * .93
        ball((math.cos(a) * q, math.sin(a) * q, .26 + k * .78), .031, [red, gold, navy, cream][i % 4], e, seg=16)
    star = [(math.cos(math.pi / 2 + i * math.pi / 5) * (.11 if i % 2 == 0 else .048), math.sin(math.pi / 2 + i * math.pi / 5) * (.11 if i % 2 == 0 else .048)) for i in range(10)]
    slab(star, .05, mat('#ffc83a', .25, metal=.7, emit=.6), (0, 0, 1.15), .012, e)
    x = -1.45
    chassis(x, 1.15)
    box((1.12, .52, .24), green, (x, 0, .42), .03)
    box((1.18, .57, .045), gold, (x, 0, .55), .015)
    lathe([(0, .0), (.27, 0), (.25, .06), (.23, .08)], gold, (x, 0, .57))
    g = empty((x, 0, .92))
    H = lambda a, b: 0
    rough_up(ball((0, 0, -.2), (.25, .25, .12), mat('#f8fbff', .8, sss=.4), g), .02, .1)
    pine((.1, .06, -.14), .3, snowy('#1f6a48', .5), seed=9, parent=g)
    he = house(0, 0, 1.0, .75, .6, '#c9502f', '#1c6b45', True, 4)
    he.scale = (.21,) * 3
    he.parent = g
    he.location = (-.07, -.02, -.12)
    ball((0, 0, 0), .31, mat('#ffffff', .0, glass=1, ior=1.12), g, seg=64)
    for sx in (-.42, .42):
        present((.17, .17, .17), '#d2160f' if sx < 0 else '#f3ede2', '#f5c64a' if sx < 0 else '#1c7a4b', (x + sx, 0, .66), (0, 0, 14))
    for a, b in ((2.15, 1.93), (.78, .53), (-.62, -.88)):
        tube([(a, 0, .27), (b, 0, .27)], .02, gold, n=10)
    studio((.8, 0, .7), 3.0, power=1.05)
    camera((.98, 0, .86), 6.3, az=0, el=5, dist=26)
    render('christmas/train', 1840, 480)
    reset()
    gold, red, cream = mat('#f0b02c', .2, metal=1), mat('#c8150f', .25, coat=1), mat('#f7ecd6', .4, coat=.4)
    lathe([(.13, -.03), (.16, -.03), (.165, .03), (.13, .03), (.13, -.03)], red, (0, 0, 0), rot=(90, 0, 0))
    lathe([(0, -.03), (.045, -.03), (.045, .045), (0, .05)], gold, (0, 0, 0), rot=(90, 0, 0))
    for i in range(6):
        a = TAU * i / 6
        tube([(0, 0, 0), (math.cos(a) * .135, 0, math.sin(a) * .135)], .016, gold, n=8)
    studio((0, 0, 0), .5)
    world(strength=.9)
    camera((0, 0, 0), .36, el=0)
    render('christmas/wheel', 120, 120)


if wanted('train'):
    train()


# ---------- small things: baubles, a length of garland, presents ----------
def bauble(c, kind):
    glass = mat(c, .07, metal=.62, coat=1) if kind != 'matte' else mat(c, .42, metal=.35, coat=.3)
    gold = mat('#f0b84a', .2, metal=1)
    e = empty((0, 0, 0), (0, 0, 20))
    ball((0, 0, 0), .5, glass, e, seg=96)
    if kind == 'stripe':
        for z in (-.12, .12):
            r = math.sqrt(.25 - z * z) + .004
            tube([(math.cos(a) * r, math.sin(a) * r, z) for a in [TAU * i / 48 for i in range(49)]], .02, gold, e, sub=2, caps=False)
        for i in range(16):
            a = TAU * i / 16
            ball((math.cos(a) * .503, math.sin(a) * .503, 0), .034, mat('#ffffff', .3, coat=1), e, seg=16)
    if kind == 'star':
        for i in range(7):
            a = TAU * i / 7
            p = [(math.cos(math.pi / 2 + k * math.pi / 5) * (.12 if k % 2 == 0 else .05), math.sin(math.pi / 2 + k * math.pi / 5) * (.12 if k % 2 == 0 else .05)) for k in range(10)]
            slab(p, .02, gold, (math.cos(a) * .497, math.sin(a) * .497, 0), .004, e, rot=(0, 0, math.degrees(a) + 90))
    lathe([(0, .1), (.085, .1), (.1, .085), (.105, -.02), (.09, -.03)], gold, (0, 0, .5), e, 24)
    tube([(math.cos(a) * .06, 0, .64 + math.sin(a) * .06) for a in [TAU * i / 20 for i in range(21)]], .014, gold, e, n=10, sub=2, caps=False)


for n, c, k in (('red', '#c70f12', 'plain'), ('gold', '#e8a73a', 'matte'), ('green', '#0e6b47', 'stripe'), ('blue', '#7fb4e6', 'star'), ('ruby', '#a50f24', 'stripe')):
    if wanted('bauble-' + n):
        reset()
        bauble(c, k)
        studio((0, 0, 0), .9)
        camera((0, 0, .08), 1.28, az=0, el=4)
        render('christmas/bauble-' + n, 190, 210)


def garland(seed=2):
    """A straight length of fir garland that can be repeated; the page bends it."""
    reset()
    r = random.Random(seed)
    L = 4.0
    greens = [mat(c, .7, sheen=.3) for c in ('#1c5e3c', '#2a7a4c', '#164a31', '#3a8c58')]
    b = {k: bmesh.new() for k in range(4)}
    n = 5200
    for i in range(n):
        x = r.uniform(0, L)
        a = r.uniform(0, TAU)
        ln = r.uniform(.16, .34)
        lean = r.uniform(.25, .95) * (1 if r.random() < .8 else -.4)
        d = Vector((lean, math.cos(a), math.sin(a))).normalized()
        side = d.cross(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))).normalized() * .011
        p = Vector((x, 0, 0)) + Vector((0, math.cos(a), math.sin(a))) * .03
        for shift in (-L, 0, L):
            q = p + Vector((shift, 0, 0))
            if -.6 < q.x < L + .6:
                bm = b[i % 4]
                v = [bm.verts.new(q - side), bm.verts.new(q + side), bm.verts.new(q + d * ln * .7 + side * .8 + Vector((0, 0, -.01))), bm.verts.new(q + d * ln + Vector((0, 0, -.03))), bm.verts.new(q + d * ln * .7 - side * .8)]
                bm.faces.new(v)
    for k, bm in b.items():
        me = bpy.data.meshes.new('n')
        bm.to_mesh(me)
        bm.free()
        obj(me, greens[k], smooth=False)
    berry = mat('#d2160f', .15, coat=1)
    for i in range(9):
        x = (i + .5) / 9 * L + r.uniform(-.1, .1)
        for j in range(3):
            ball((x + .05 * math.cos(j * 2.1), -.2, r.uniform(-.1, .06) + .05 * math.sin(j * 2.1)), .038, berry, seg=16)
    frost = mat('#f4f9ff', .8, sss=.3)
    for i in range(60):
        ball((r.uniform(0, L), r.uniform(-.22, -.1), r.uniform(.02, .2)), r.uniform(.008, .02), frost, seg=10)
    studio((L / 2, 0, 0), 2)
    camera((L / 2, 0, 0), L, az=0, el=0)
    render('christmas/garland', 1200, 210)


if wanted('garland'):
    garland()


if wanted('gift'):
    for f, (c, rb) in enumerate((('#d2160f', '#f5c64a'), ('#1c7a4b', '#ffffff'), ('#2d63c8', '#f5c64a'), ('#f3ede2', '#d2160f'))):
        reset()
        present((1, 1, .9), c, rb, (0, 0, .45), (0, 0, 24))
        studio((0, 0, .5), 1.2)
        camera((0, 0, .58), 1.9, az=0, el=14)
        render('christmas/gift', 150, 150, f)


# ---------- a fir forest in the mist, for behind the headline ----------
def forest(night):
    reset()
    r = random.Random(12)
    H = hill(9, .3)
    ground(46, 22, fade_y(mat('#f4f9ff', .85, sss=.4), (3, 10), (-4.4, -2.2)), lambda x, y: H(x, y) + y * .1, (0, 0, 0), .3)
    for i in range(150):
        y = r.uniform(-1.6, 9)
        x = r.uniform(-17, 17)
        c = Vector(lin('#1f5c45')).lerp(Vector(lin('#8fb3c9' if not night else '#27466e')), min(1, max(0, (y + 1.5) / 9.5)))
        hexc = '#%02x%02x%02x' % tuple(int(255 * (v ** (1 / 2.2))) for v in c)
        if y < 0 and abs(x) < 6.5:
            continue
        pine((x, y, H(x, y) + y * .1 - .05), r.uniform(1.5, 3.1) * (1.1 if y < 1 else 1), snowy(hexc, r.uniform(.35, .7)), seed=i, fat=r.uniform(.26, .34), tiers=6)
    dusk(night, (0, 0, 1), 1)
    camera((0, 0, 1.75), 24, az=0, el=5, dist=60)
    render('christmas/forest-' + ('night' if night else 'day'), 2400, 520)


for n in (0, 1):
    if wanted('forest-' + ('night' if n else 'day')):
        forest(n)


# ---------- ice cubes for the ad rows, snow and icicles for the film strip, the hat for the photo ----------
def cubes():
    reset()
    r = random.Random(11)
    n = 5
    for i in range(n):
        m = mat('#e6f5ff', .02, glass=1, ior=1.16, bump=.12, scale=2.2 + i * .3)
        s = r.uniform(.93, .99)
        o = box((s, .8, s), m, (i + .5, 0, 0), .16, rot=(r.uniform(-3, 3), r.uniform(-3, 3), r.uniform(-4, 4)))
        rough_up(o, .04, .6, 2, sub=2)
        for k in range(7):          # little bubbles
            ball((i + .5 + r.uniform(-.3, .3), r.uniform(-.2, .2), r.uniform(-.32, .3)), r.uniform(.006, .02), mat('#ffffff', .02, glass=1, ior=1.0), seg=16)
    studio((n / 2, 0, 0), 1.8, power=1.5)
    world(strength=1.25, top='#ffffff', low='#6fb0ea')
    camera((n / 2, 0, 0), n, az=0, el=0)
    render('christmas/cubes', 760, 152)


if wanted('cubes'):
    cubes()


def snowcap():
    """A drift that lies along an edge; repeats every 6 units."""
    reset()
    r = random.Random(5)
    L = 6.0
    snow = mat('#f7fbff', .8, sss=.5, bump=.12, scale=14)
    B = []
    for i in range(30):
        x = i / 30 * L
        h = .1 + .055 * math.sin(TAU * i / 30 * 3 + 1) + .035 * math.sin(TAU * i / 30 * 7) + r.uniform(0, .02)
        for s in (-L, 0, L):
            if -1 < x + s < L + 1:
                B.append(ball((x + s, 0, 0), (.3, .22, h), None, seg=24))
    for i in range(7):               # laps that hang over the edge
        x, w, d = (i + .5) / 7 * L + r.uniform(-.3, .3), r.uniform(.16, .34), r.uniform(.05, .13)
        for s in (-L, 0, L):
            if -1 < x + s < L + 1:
                B.append(ball((x + s, -.12, -.04), (w, .12, d), None, seg=20))
    blend(B, .02, snow, 10)
    studio((L / 2, 0, 0), 3)
    world(strength=1.1, top='#ffffff', low='#8fbdf0')
    camera((L / 2, 0, -.02), L, az=0, el=0)
    render('christmas/snowcap', 1440, 170)


if wanted('snowcap'):
    snowcap()


def icicles():
    reset()
    r = random.Random(8)
    L = 6.0
    m = mat('#d8eeff', .02, glass=1, ior=1.2, bump=.12, scale=9)
    x = 0
    while x < L:
        h = r.uniform(.18, .95) * (1.25 if r.random() < .25 else .8)
        w = .05 + h * .075
        prof = [(w * 1.25, .12), (w, 0)]
        for k in range(1, 9):
            f = k / 9
            prof.append((w * (1 - f) ** .8 * (1 + .12 * math.sin(k * 2.4)), -h * f))
        prof.append((.003, -h))
        for s in (-L, 0, L):
            if -.5 < x + s < L + .5:
                lathe(prof, m, (x + s, 0, 0), None, 20)
        x += w * r.uniform(1.7, 4.2)
    studio((L / 2, 0, -.3), 3, power=1.3)
    world(strength=.9, top='#ffffff', low='#7fb4e8')
    camera((L / 2, 0, -.5), L, az=0, el=0)
    render('christmas/icicles', 1440, 260)


if wanted('icicles'):
    icicles()


def santahat():
    reset()
    hat = mat('#cf130d', .75, sheen=.8, bump=.35, scale=60)
    e = empty((0, 0, 0), (0, 0, 0))
    blend([ball((0, 0, .22), (.47, .45, .22), None, e), tube([(0, 0, .22), (.05, 0, .5), (.3, 0, .78), (.62, -.04, .72), (.8, -.1, .42)], [.42, .33, .23, .15, .09], None, e)], .025, hat, 8)
    fluff([tube([(math.cos(a) * .5, math.sin(a) * .48, -.02 + .03 * math.cos(a)) for a in [TAU * i / 24 for i in range(25)]], .125, None, e, sub=2, caps=False)], .025, strength=.07, size=.09)
    fluff([ball((.84, -.12, .3), .15, None, e)], .02, strength=.06, size=.08)
    studio((.1, 0, .3), 1.1)
    camera((.17, 0, .38), 1.8, az=0, el=2)
    render('christmas/hat', 520, 400)


if wanted('hat'):
    santahat()
