"""Puts raw frames side by side on light and dark to judge them: python look.py out.png cols width frame.png ..."""
import sys
from PIL import Image
out, cols, w, *files = sys.argv[1:]
cols, w = int(cols), int(w)
ims = []
for f in files:
    im = Image.open(f).convert('RGBA')
    ims.append(im.resize((w, round(im.height * w / im.width)), Image.LANCZOS))
h = max(i.height for i in ims)
rows = -(-len(ims) // cols)
sheet = Image.new('RGB', (cols * w, rows * h * 2), '#f7f7f8')
sheet.paste('#0f1012', (0, rows * h, cols * w, rows * h * 2))
for i, im in enumerate(ims):
    for k in (0, 1):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h + k * rows * h), im)
sheet.save(out)
