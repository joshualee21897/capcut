"""The reveal: film scans inside real-looking film frames. Photos pop in one by one (1, 2, 3 ...) on given times, then the film
slides on to the next set. Photos are always whole. scans: /home/user/footage_w4/photos/scan_0000NN.jpg"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
from functools import lru_cache
from PIL import Image, ImageDraw
from style import font

PH = '/home/user/footage_w4/photos/scan_0000%s.jpg'
W, H = 1080, 1920
BASE, REBATE, SLOT, INK, HOLE = (16, 11, 9), (34, 23, 17), (58, 36, 22), (236, 150, 58), (226, 214, 196)
EDGE = 50                                                      # sprocket band above / below the photos
TOP = 348                                                      # below TikTok's search bar and the caption line
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3


@lru_cache(None)
def scan(k, w):
    im = Image.open(PH % k).convert('RGB')
    return im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)


def strip(d, x0, x1, y, h, slots, shift=0):
    """film base with holes and orange edge print. slots = [(x, w, number)]"""
    d.rectangle((x0, y, x1, y + h + 2 * EDGE), fill=REBATE)
    for x in range(int(x0) - 60, int(x1) + 60, 46):
        for yy in (y + 9, y + h + 2 * EDGE - 9 - 20):
            d.rounded_rectangle((x, yy, x + 27, yy + 20), 5, fill=HOLE)
    f = font('caption_reg', 16)
    for x, w, n in slots:
        d.rectangle((x, y + EDGE, x + w, y + EDGE + h), fill=SLOT)
        d.text((x + 6, y + EDGE - 19), f'{n}', font=f, fill=INK)
        d.text((x + w - 6, y + EDGE - 19), 'SAIGON 400', font=f, fill=INK, anchor='ra')
        d.text((x + 6, y + EDGE + h + 2), f'{n}A', font=f, fill=INK)


def develop(im, x, y, ph, a):
    """photo appears: a bright flash that settles into the picture"""
    if a < 0:
        return
    if a < 0.16:
        ph = Image.blend(Image.new('RGB', ph.size, (255, 240, 214)), ph, ease(a / 0.16) * 0.92)
    im.paste(ph, (round(x), round(y)))


def grid(rows, times, first):
    """rows = [[ids], [ids]]: one film strip per row; times = when each photo appears (s after the page starts)."""
    items, y, n, bands = [], TOP, first, []
    for r in rows:
        w = 390 if len(r) == 2 else 804
        h = scan(r[0], w).height
        x = (W - (w * len(r) + 24 * (len(r) - 1))) / 2
        sl = []
        for k in r:
            items.append((k, w, x, y + EDGE)); sl.append((x, w, n)); x += w + 24; n += 1
        bands.append((y, h, sl)); y += h + 2 * EDGE + 14
    blank = Image.new('RGB', (W, H), BASE)
    for y, h, sl in bands:
        strip(ImageDraw.Draw(blank), 0, W, y, h, sl)

    def draw(t):
        im = blank.copy()
        for (k, w, x, y), at in zip(items, times):
            develop(im, x, y, scan(k, w), t - at)
        return im
    return draw


def roll(ids, times, first, w=840, gap=36):
    """one big frame at a time on a single strip; the film winds on to the next frame at each time."""
    h = scan(ids[0], w).height
    step, n = w + gap, len(ids)
    x0 = (W - w) // 2
    long = Image.new('RGB', (step * n + 2 * W, H), BASE)
    strip(ImageDraw.Draw(long), 0, long.width, TOP, h, [(W + x0 + i * step, w, first + i) for i in range(n)])
    for i, k in enumerate(ids):
        long.paste(scan(k, w), (W + x0 + i * step, TOP + EDGE))

    def draw(t):
        off = W + step * sum(ease((t - at) / 0.26) for at in times[1:])
        return long.crop((round(off), 0, round(off) + W, H))
    return draw


def wind(draw, prev):
    """film advance: the page slides in from the right, pushing the previous page out."""
    last = []

    def f(t):
        im = draw(t)
        if prev is None or t >= 0.26:
            return im
        if not last:
            last.append(prev(99))
        dx = round(W * (1 - ease(t / 0.26)))
        out = Image.new('RGB', (W, H), BASE)
        out.paste(last[0], (dx - W, 0)); out.paste(im, (dx, 0))
        return out
    return f


T1, T2, T3 = [0.0, 0.72, 1.42], [0.10, 0.89, 1.53, 1.98], [0.0, 1.36, 2.02]      # on: 10 / later / film | just us / eating / lazing / home | pretty / once / own
_a = grid([['64', '63'], ['49']], T1, 1)
_b = grid([['58', '53'], ['71', '42']], T2, 4)
_c = roll(['60', '48', '52'], T3, 8)
PAGES = {'page1': wind(_a, None), 'page2': wind(_b, _a), 'page3': wind(_c, _b)}
TIMES = {'page1': T1, 'page2': T2, 'page3': T3}
