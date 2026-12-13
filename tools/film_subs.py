"""Movie-style subtitles: small monospace text on a thin translucent box, words fading in as they're spoken
(no karaoke highlight), one line at a time. Optional cinematic letterbox (16:9 strip in the vertical frame).

    from film_subs import film_subtitles, letterbox
    overlays += film_subtitles(words, y=1180)        # words: [{'w','s','e'}] on the edit timeline
    overlays.append(letterbox(0, total))
"""
from PIL import Image, ImageDraw, ImageFont
from style import FONTS, W, H
from editor import Overlay

MONO = str(FONTS / 'CourierPrime-Regular.ttf')


class FilmLine(Overlay):
    """One subtitle line: box appears with the first word, each word fades in at its own start time."""

    def __init__(self, words, t0, t1, y, size=34, fade=0.18, box_alpha=150, karaoke=False, dim=105):
        super().__init__(t0, t1, Image.new('RGBA', (1, 1)), (W / 2, y), 'none', safe=False, fade_out=False)
        self.words, self.y, self.fade = words, y, fade
        self.karaoke, self.dim = karaoke, dim               # karaoke: whole line shown dim, each word fills in as spoken
        self.f = ImageFont.truetype(MONO, size)
        text = ' '.join(w['w'] for w in words)
        self.tw = self.f.getlength(text)
        self.pad_x, self.pad_y, self.size, self.box_alpha = 14, 8, size, box_alpha
        x = W / 2 - self.tw / 2
        self.xs = []
        for w in words:                                   # x of each word along the full (final) line
            self.xs.append(x)
            x += self.f.getlength(w['w'] + ' ')

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        d = ImageDraw.Draw(canvas)
        x0, x1 = W / 2 - self.tw / 2 - self.pad_x, W / 2 + self.tw / 2 + self.pad_x
        y0, y1 = self.y - self.size * 0.62 - self.pad_y, self.y + self.size * 0.62 + self.pad_y
        layer = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rectangle((x0, y0, x1, y1), fill=(0, 0, 0, self.box_alpha))
        for w, x in zip(self.words, self.xs):
            a = min(max((t - w['s']) / self.fade, 0), 1)
            if self.karaoke:
                ld.text((x, self.y), w['w'], font=self.f, fill=(255, 255, 255, int(self.dim + (255 - self.dim) * a)),
                        anchor='lm')
                continue
            if a <= 0:
                continue
            ld.text((x, self.y), w['w'], font=self.f, fill=(255, 255, 255, int(255 * a)), anchor='lm')
        canvas.alpha_composite(layer)


def lines_from_words(words, max_chars=34):
    """Break into subtitle lines at sentence ends; at a comma once the line is long enough; when a line
    overflows, cut after its last comma if there is one (keeps phrases like "little flower bouquets" whole)."""
    L = lambda ws: len(' '.join(x['w'] for x in ws))
    lines, cur = [], []
    for w in words:
        if cur and L(cur + [w]) > max_chars:
            soft = [i for i, x in enumerate(cur[:-1]) if x['w'].endswith(',') and L(cur[:i + 1]) >= 8]
            cut = soft[-1] + 1 if soft else len(cur)
            lines.append(cur[:cut]); cur = cur[cut:]
        cur.append(w)
        if w['w'].endswith(('.', '?', '!')) or (w['w'].endswith(',') and L(cur) >= 16):
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    # balance a line that was cut mid-phrase with the next one (no stranded "Kallang." / "sponge.")
    for i in range(len(lines) - 1):
        a, b = lines[i], lines[i + 1]
        if a[-1]['w'].endswith((',', '.', '?', '!')):
            continue
        ab = a + b
        best = min((k for k in range(1, len(ab)) if L(ab[:k]) <= max_chars and L(ab[k:]) <= max_chars),
                   key=lambda k: max(L(ab[:k]), L(ab[k:])), default=None)
        if best:
            lines[i], lines[i + 1] = ab[:best], ab[best:]
    # a short mid-sentence leftover joins the next line if that stays readable
    i = 0
    while i < len(lines) - 1:
        a, b = lines[i], lines[i + 1]
        if L(a) < 15 and not a[-1]['w'].endswith((',', '.', '?', '!')) and L(a + b) <= max_chars + 4:
            lines[i:i + 2] = [a + b]
            continue
        i += 1
    return lines


def film_subtitles(words, y=1180, size=34, max_chars=34, hold=0.35, karaoke=False):
    """Overlays for a word list (timed on the edit timeline). Each line stays until the next starts."""
    lines = lines_from_words(words, max_chars)
    out = []
    for i, ln in enumerate(lines):
        t0 = ln[0]['s'] - 0.02
        t1 = lines[i + 1][0]['s'] - 0.02 if i + 1 < len(lines) else ln[-1]['e'] + hold
        t1 = min(t1, ln[-1]['e'] + 1.2)                      # don't linger over long pauses
        out.append(FilmLine(ln, t0, t1, y, size, karaoke=karaoke))
    return out


class _Letterbox(Overlay):
    def __init__(self, t0, t1, ratio=16 / 9):
        super().__init__(t0, t1, Image.new('RGBA', (1, 1)), (0, 0), 'none', safe=False, fade_out=False)
        self.h = int(W / ratio)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        top = (H - self.h) // 2
        d = ImageDraw.Draw(canvas)
        d.rectangle((0, 0, W, top), fill=(0, 0, 0, 255))
        d.rectangle((0, top + self.h, W, H), fill=(0, 0, 0, 255))


def letterbox(t0, t1, ratio=16 / 9):
    """Black bars so only a widescreen strip of the (vertical) frame shows, like the reference."""
    return _Letterbox(t0, t1, ratio)
