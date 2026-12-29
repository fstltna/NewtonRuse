#!/usr/bin/env python3
"""Draws the figures as gray pictures for the Newton, from HollyRuse's masks.

    python3 tools/make_tiles.py ../HollyRuse [preview.png]      (needs cairocffi, Pillow, numpy)

Writes src/tiles.ns.  House Saffron is black on white, House Juniper white on
black.  Every picture comes in two sizes: large for the upright screen and
small for the sideways one.  The form is the one Newton OS 2.1 uses for its
own gray icons: 4-bit 'cbits, 0 white to 15 black, after a 16-byte header."""
import struct, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.dont_write_bytecode = True
SRC = sys.argv[1]; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, SRC + '/tools'); import make_art as art
FONT = {1: '00100 01100 00100 00100 00100 00100 01110', 2: '01110 10001 00001 00110 01000 10000 11111',
        3: '01110 10001 00001 00110 00001 10001 01110', 4: '00010 00110 01010 10010 11111 00010 00010',
        5: '11111 10000 11110 00001 00001 10001 01110', 6: '01110 10000 10000 11110 10001 10001 01110',
        7: '11111 00001 00010 00100 00100 01000 01000', 8: '01110 10001 10001 01110 10001 10001 01110'}
GREY = dict(cloak="#a0a0a0", dark="#606060", light="#e0e0e0", trim="#ffffff", gem="#505050")

def mask(k, house, S, w, h):
    """mask k shrunk to fit w by h: its darkness 0..1 and its coverage 0..1"""
    s, c = art.sheet(2400, 2400); c.translate(1200, 1200); c.scale(8, 8)
    if k == 0: art.blank(c, art.HOUSES[house])
    elif k <= 8: art.MASKS[k](c)
    else:
        c.translate(-90, -115); art.hatch(c, GREY, False) if k == 9 else art.musicbox(c, GREY, False, 0)
    a = np.frombuffer(bytes(s.get_data()), np.uint8).reshape(2400, 2400, 4).astype(float) / 255
    al = a[..., 3]; ys, xs = np.where(al > .05); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    y = a[..., 2] * .3 + a[..., 1] * .59 + a[..., 0] * .11     # already multiplied by the coverage
    f = min(w / (x1 - x0), h / (y1 - y0)); W, H = max(1, round((x1 - x0) * f)), max(1, round((y1 - y0) * f))
    sh = lambda q: np.asarray(Image.fromarray((q[y0:y1, x0:x1] * 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)).astype(float) / 255
    A = sh(al); Y = sh(y) / np.maximum(A, .05); Y = Y.clip(0, 1)
    lo, hi = np.percentile(Y[A > .6], 3), np.percentile(Y[A > .6], 97)
    return 1 - ((Y - lo) / (hi - lo)).clip(0, 1), A

def tile(k, house, S):
    dark = house == 1; bg = 14 if dark else 0
    im = Image.new('L', (S, S), 15); d = ImageDraw.Draw(im)
    d.rectangle((1, 1, S - 2, S - 2), fill=bg)
    if dark: d.rectangle((1, 1, S - 2, S - 2), outline=6)
    t = np.asarray(im).astype(float).copy(); m = S - 6
    if k in (0, 9, 10): w, h = m, m
    else: w, h = m + 1, round(m * .88)
    D, A = mask(k, house, S, w, h); H, W = D.shape
    if k in (0, 9, 10): x, y = (S - W) // 2, (S - H) // 2
    else: x, y = (S - W) // 2, 3 + max(0, (h - H) // 2 - 1)
    if dark:                                            # a pale rim, so that it stands out
        c = np.zeros((S, S)); c[y:y + H, x:x + W] = A
        rim = np.asarray(Image.fromarray((c * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))).astype(float) / 255
        inner = np.zeros((S, S), bool); inner[2:-2, 2:-2] = True; rim = np.where(inner, rim, 0)
        t = t * (1 - rim) + 1 * rim
    q = t[y:y + H, x:x + W]; q[:] = q * (1 - A) + D * 15 * A
    im = Image.fromarray(np.round(t.clip(0, 15)).astype(np.uint8))
    d = ImageDraw.Draw(im)
    if 1 <= k <= 8:                                     # the number, in the lower right corner
        x, y = S - 9, S - 11
        d.rectangle((x - 1, y - 1, S - 2, S - 2), fill=0 if dark else 15)
        for j, r in enumerate(FONT[k].split()):
            for i, b in enumerate(r):
                if b == '1': d.point((x + 1 + i, y + 1 + j), fill=15 if dark else 0)
    for a, b in ((0, 0), (S - 1, 0), (0, S - 1), (S - 1, S - 1)): im.putpixel((a, b), 5)
    return np.asarray(im).astype(int)

def small(k):                                           # for the count of rivals, 20 x 20
    t = np.zeros((20, 20)); D, A = mask(k, 0, 20, 20, 20); H, W = D.shape; x, y = (20 - W) // 2, (20 - H) // 2
    t[y:y + H, x:x + W] = D * 15 * A; return np.round(t).astype(int)

def pack(l):
    S = len(l); rb = (S + 7) // 8 * 4
    return struct.pack('>IHHhhhh', 0, rb, 0, 0, 0, S, S) + b''.join(bytes((r + [0, 0])[i] << 4 | (r + [0, 0])[i + 1] for i in range(0, S, 2)).ljust(rb, b'\0') for r in l.tolist())
def hexs(b): h = b.hex().upper(); return '\n'.join('        "%s"' % h[i:i + 96] for i in range(0, len(h), 96))
BIG, LOW = 32, 26
T = [tile(k, h, S) for S in (BIG, LOW) for h in (0, 1) for k in range(11)] + [small(k) for k in range(1, 11)]
out = ["// Pictures, made by tools/make_tiles.py from HollyRuse's masks\n"]
for S in (BIG, LOW, 20): out.append("DefConst('kNrBox%d, {left: 0, top: 0, right: %d, bottom: %d});" % (S, S, S))
out.append('')
for i, l in enumerate(T):
    assert 0 <= l.min() and l.max() <= 15
    out.append("DefConst('kNrPic%d, {\n    bounds: kNrBox%d,\n    colorData: {bitdepth: 4, cbits: MakeBinaryFromHex(\n%s, 'cbits)}});\n" % (i, len(l), hexs(pack(l))))
out.append("// 0 to 21 large, 22 to 43 small (each: Saffron stranger, 1 to 10, then Juniper), 44 to 53 for the count")
out.append("DefConst('kNrPics, [%s]);\n" % ', '.join(('\n    ' if i % 11 == 0 else '') + 'kNrPic%d' % i for i in range(len(T))))
open(HERE + '/src/tiles.ns', 'w').write('\n'.join(out))
if len(sys.argv) > 2:
    im = Image.new('L', (11 * 36, 160), 190)
    for i, l in enumerate(T):
        r = i // 11; im.paste(Image.fromarray((255 - l * 17).astype(np.uint8)), (i % 11 * 36 + 2, (2, 36, 70, 100, 130)[r]))
    im.resize((im.width * 3, im.height * 3), 0).save(sys.argv[2])
print(len(T), 'pictures')
