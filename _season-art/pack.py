"""Turns raw frames into the files the site uses.
    python _season-art/pack.py christmas            (reads $SEASON_OUT/christmas, writes assets/seasons/christmas)
One picture becomes one .webp cut to what's drawn. name.000.png, name.001.png, ... become one sheet, all cut the same,
laid out left to right in one row. art.json next to them lists each one's size and frames.
Options for a picture go in <holiday>.json: w (widest, in pixels), q and aq (quality), keep (don't cut), tint and smooth (ice).
"""
import json, os, re, sys
from pathlib import Path
from PIL import Image, ImageFilter

root = Path(__file__).resolve().parent.parent
name = sys.argv[1]
only = set(sys.argv[2:])
src = Path(os.environ.get('SEASON_OUT') or root / '_season-art/_out') / name
dst = root / 'assets/seasons' / name
dst.mkdir(parents=True, exist_ok=True)
opts = Path(__file__).parent / f'{name}.json'
cfg = json.loads(opts.read_text()) if opts.exists() else {}
index = dst / 'art.json'
art = json.loads(index.read_text()) if index.exists() else {}
groups = {}
for p in sorted(src.glob('*.png')):
    m = re.match(r'(.+?)(?:\.(\d{3}))?\.png$', p.name)
    groups.setdefault(m[1], []).append(p)
for key, files in groups.items():
    if only and key not in only:
        continue
    o = cfg.get(key, {})
    ims = [Image.open(f).convert('RGBA') for f in files]
    if o.get('keep'):
        box = (0, 0, *ims[0].size)
    else:
        bs = [im.getchannel('A').point(lambda a: 255 if a > 6 else 0).getbbox() for im in ims]
        bs = [b for b in bs if b]
        pad = 3
        box = (max(0, min(b[0] for b in bs) - pad), max(0, min(b[1] for b in bs) - pad),
               min(ims[0].width, max(b[2] for b in bs) + pad), min(ims[0].height, max(b[3] for b in bs) + pad))
    ims = [im.crop(box) for im in ims]
    k = min(1, o.get('w', 9999) / ims[0].width)
    w, h = round(ims[0].width * k), round(ims[0].height * k)
    if k < 1:
        ims = [im.resize((w, h), Image.LANCZOS) for im in ims]
    if o.get('smooth'):          # clear things come out grainy: smooth how see-through they are, and give them a colour
        t = tuple(int(o['tint'][i:i + 2], 16) for i in (1, 3, 5))
        for i, im in enumerate(ims):
            al = im.getchannel('A').filter(ImageFilter.MedianFilter(o['smooth'])).filter(ImageFilter.GaussianBlur(.8))
            rgb = im.convert('RGB').filter(ImageFilter.GaussianBlur(.5))
            ims[i] = Image.blend(rgb, Image.new('RGB', im.size, t), o.get('mix', .5)).convert('RGBA')
            ims[i].putalpha(al)
    n = len(ims)
    sheet = Image.new('RGBA', (w * n, h))
    for i, im in enumerate(ims):
        sheet.paste(im, (i * w, 0))
    sheet.save(dst / f'{key}.webp', quality=o.get('q', 80), alpha_quality=o.get('aq', 85), method=6)
    art[key] = {'w': w, 'h': h, **({'n': n} if n > 1 else {})}
    print(f'{key}: {n} x {w}x{h}, {(dst / f"{key}.webp").stat().st_size / 1024:.0f} KB')
index.write_text(json.dumps(dict(sorted(art.items())), separators=(',', ':')))
total = sum(f.stat().st_size for f in dst.glob('*.webp'))
print(f'{name}: {total / 1024:.0f} KB in all')
