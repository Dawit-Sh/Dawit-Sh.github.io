"""Frost: feathers of ice that grow from the edges of a picture. python _season-art/frost.py (writes to $SEASON_OUT/christmas)"""
import math, os, random
from PIL import Image, ImageDraw, ImageFilter

out = os.environ['SEASON_OUT'] + '/christmas/'
S = 2


def feather(d, r, x, y, a, length, depth, w):
    """One feather: a stem that bends a little, with smaller feathers at 60 degrees, longest near the root."""
    n = max(3, int(length / (11 if depth else 13) / S))
    step = length / n
    bend = r.uniform(-.012, .012)
    for i in range(n):
        f = i / n
        x2, y2 = x + math.cos(a) * step, y + math.sin(a) * step
        d.line((x, y, x2, y2), fill=int(235 * (1 - f * .65)), width=max(1, round(w * (1 - f * .7))))
        if depth and i:
            for s in (-1, 1):
                if i % 2 == s % 2 or depth == 1 and r.random() < .6:
                    feather(d, r, x2, y2, a + s * math.radians(58 + r.uniform(-5, 5)), length * (.36 if depth == 2 else .3) * (1 - f) ** .8 * r.uniform(.7, 1.1), depth - 1, w * .55)
        x, y, a = x2, y2, a + bend


def save(m, name, size):
    glow = m.filter(ImageFilter.GaussianBlur(7 * S))
    a = Image.new('L', m.size)
    a = Image.blend(m.filter(ImageFilter.GaussianBlur(.6)), glow, .0)
    a = Image.fromarray(__import__('numpy').maximum(__import__('numpy').asarray(a), (__import__('numpy').asarray(glow) * 1.5).clip(0, 150).astype('uint8')))
    im = Image.new('RGBA', m.size, (250, 253, 255, 0))
    im.putalpha(a)
    im.resize(size, Image.LANCZOS).save(out + name)


r = random.Random(4)
W, H = 760, 620
m = Image.new('L', (W * S, H * S))
d = ImageDraw.Draw(m)
for i in range(15):                 # one corner; the page mirrors it
    f = (i / 15) ** 1.1
    if i % 2:
        x, y, a = f * W * S, -4, math.radians(90 - 38 * (1 - f) + r.uniform(-14, 14))
    else:
        x, y, a = -4, f * H * S, math.radians(0 + 38 * (1 - f) + r.uniform(-14, 14))
    feather(d, r, x, y, a, (1 - f) ** 1.2 * 420 * S * r.uniform(.6, 1) + 40 * S, 2, 3.4 * S)
save(m, 'frost.png', (W, H))
