"""AbsolutLEE I Do: Saigon pre-wedding photo reel. ~19 s, no VO/captions: finished photos cut on the half-beat of
"Lovely" (94 bpm), with the behind-the-scenes clip of the same moment just before its photo. Retro film look on everything.
usage: render.py [out.mp4]   STILLS=1 -> one frame per slot into a contact sheet   (video only; sound is added in the app)"""
import os, sys, subprocess, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from filmlook import look, finish

PH, CL = '/home/user/footage_w5/photos/DUY%s.jpg', '/home/user/footage_w3/clips/IMG_%s.mp4'
W, H, FPS = 1080, 1920, 30
T0, HB = 0.78, 0.3193                    # first cut, then one half-beat per slot (measured on the reference song)

# photo: (id, cx, cy, zoom, flags)   flags: b = black & white, r / l = landscape turned sideways (heads to the left / right), s = small (half) slot
# clip:  ('v' + id, in-point, speed, slots)      a number at the end = how many slots it stays
P = lambda i, cx=.5, cy=.5, z=1.0, f='', n=1: dict(p=i, cx=cx, cy=cy, z=z, f=f, n=0.5 if 's' in f else n)
V = lambda i, ss, sp=1.0, n=2, cx=.5, cy=.5, z=1.0, f='': dict(v=i, ss=ss, sp=sp, n=n, cx=cx, cy=cy, z=z, f=f)
CUT = [                                                                       # photos always show the whole picture (zoom 1), landscapes turned sideways
    V('4639', 3.0, 1.4, 0),                                                   # opening: the twirl
    P('05405'), P('05324'), V('4637', 3.2, 1.3), P('05360'), P('05448', f='b'), V('4633', 2.6, 1.3), P('05257'), P('05518'), P('05230'),
    V('4635', 0.6, 1.2), P('05525'), P('05573', f='b'), P('05587'), P('05600'), P('05500'), V('4655', 3.0, 1.3), P('05645', f='r'),
    P('05653'), P('05682', f='b'), P('05758'), P('05765'),
    V('4673', 1.0, 1.4), P('05783'),                                          # night, both of them on the Mustang
    P('05257', f='sb'), P('05360', f='s'), P('05448', f='s'), P('05573', f='s'), P('06211', f='s'), P('06109', f='slb'),   # quick burst: colour <-> b&w repeats
    P('05806'), P('05956'), P('05990'), P('05901', f='b'), P('06117', f='r'), P('06082'), V('4690', 3.4, 1.2), P('06250', f='l'),
    P('05956', f='b'), P('06074'), P('06109', f='l'), V('4687', 1.4, 1.3), P('06237'),
    P('06211', f='b'), P('06301'), P('06286'), V('4694', 5.0, 1.3), P('06336', n=2),
    P('06327', n=3)]                                                          # last frame: both arms up
BAR = {'4639', '4637', '4633', '4635', '4655'}
LEAK = {}                                                                     # {cut: side} adds an orange light leak; R + J don't want them

t = 0.0
for i, c in enumerate(CUT):
    c['i'], c['t'] = i, t
    t = round(t + (T0 if i == 0 else c['n'] * HB), 4)
TOTAL = t
fr = [round(c['t'] * FPS) for c in CUT] + [round(TOTAL * FPS)]


def crop(im, c, extra=1.0):
    """9:16 window centred on (cx, cy), a little bigger than the frame so the picture can drift."""
    w, h = im.size
    cw = min(w, h * 9 / 16) / c['z'] * extra
    ch = cw * 16 / 9
    x = min(max(c['cx'] * w - cw / 2, 0), w - cw)
    y = min(max(c['cy'] * h - ch / 2, 0), h - ch)
    return im.resize((W + 60, round((W + 60) * 16 / 9)), Image.LANCZOS, box=(x, y, x + cw, y + ch))


def frames(c, n0, n1):
    if 'p' in c:
        im = Image.open(PH % c['p'])
        if c['z'] < 2:
            im.draft('RGB', (3504, 3504))
        im = im.convert('RGB')
        if 'r' in c['f'] or 'l' in c['f']:
            im = im.rotate(90 if 'r' in c['f'] else -90, expand=True)
        g = look(np.asarray(crop(im, c)), 'b' in c['f'])
        for n in range(n0, n1):
            yield g
    else:
        warm = np.array([1.07, 0.96, 0.84] if c['v'] in BAR else [1.04, 0.98, 0.97], np.float32)      # phone clips: match the photos' warmth
        d, step = (n1 - n0) / FPS, 12                                        # clips run at 12 pictures a second, like old cine film
        k = int(np.ceil(d * step)) + 1
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(c['ss']), '-i', CL % c['v'], '-vf',
                              f"setpts=PTS/{c['sp']},fps={step},scale={W}:{H}", '-frames:v', str(k), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                             capture_output=True, check=True).stdout
        a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
        last = -1
        for n in range(n0, n1):
            j = min(int((n - n0) / FPS * step), len(a) - 1)
            if j != last:
                g, last = look(np.clip(np.asarray(crop(Image.fromarray(a[j]), c), np.float32) / 255 * warm, 0, 1), 'b' in c['f']), j
            yield g


def compose(c, g, n, n0, n1):
    q = (n - n0) / max(n1 - n0, 1)
    gh, gw = g.shape[:2]
    r = np.random.default_rng(n // 3)
    push = 10 * q if 'p' in c and 's' not in c['f'] else 8                    # slow push-in on photos + slight gate weave
    dx, dy = r.uniform(-3, 3, 2)
    x0, y0 = push + dx, push * 16 / 9 + dy
    cw, ch = gw - 2 * push - 8, gh - 2 * push * 16 / 9 - 14
    im = [Image.fromarray(g[..., k]).resize((W, H), Image.BILINEAR, box=(max(x0, 0), max(y0, 0), min(max(x0, 0) + cw, gw), min(max(y0, 0) + ch, gh)))
          for k in range(3)]
    x = np.stack([np.asarray(k) for k in im], -1)
    a = n - n0
    if a < 3:
        x = x * (1 + (0.06, 0.03, 0.01)[a])                                  # a tiny exposure pop on every cut
    if c['i'] in LEAK and a < 9:
        s = np.linspace(0, 1, W, dtype=np.float32)
        s = s if LEAK[c['i']] else s[::-1]
        v = 0.6 + 0.4 * np.sin(np.linspace(0, 3.1, H, dtype=np.float32) + c['i'])
        m = (np.clip(s * 1.5 - 0.45 - a * 0.05, 0, 1) ** 1.6 * (1 - a / 9))[None] * v[:, None]
        x = 1 - (1 - np.clip(x, 0, 1)) * (1 - m[..., None] * np.array([1.0, 0.45, 0.12], np.float32))
    ink, sh = liner()
    x = np.clip(x, 0, 1) * (1 - sh)                                          # under the grain, so it looks printed on the film
    x = x * (1 - ink) + ink * np.array([0.97, 0.94, 0.86], np.float32)
    return finish(np.clip(x, 0, 1).astype(np.float32), n)


LINE, LINE_Y, LINE_SIZE = ('this is your sign to book your', 'pre-wedding shoot in vietnam'), 268, 34      # on screen the whole time; TikTok's search bar covers y < 224


def liner():
    """typewriter line, top centre: (ink mask, soft shadow mask), made once per process."""
    if not hasattr(liner, 'm'):
        ft = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'fonts', 'SpecialElite-Regular.ttf'), LINE_SIZE)
        m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
        for k, s in enumerate(LINE):
            d.text((W / 2, LINE_Y + k * LINE_SIZE * 1.3), s, font=ft, fill=255, anchor='mm')
        f = lambda im: np.asarray(im, np.float32)[..., None] / 255
        sh = np.clip(f(m.filter(ImageFilter.GaussianBlur(3))) * 1.1 + f(m.filter(ImageFilter.GaussianBlur(16))) * 1.3, 0, 1)
        liner.m = f(m.filter(ImageFilter.GaussianBlur(0.7))) * 0.96, sh * 0.62
    return liner.m


def dust(a, n):
    r = np.random.default_rng(5000 + n)
    if r.random() < 0.22:                                                    # a speck or hair now and then
        im = Image.fromarray(a); d = ImageDraw.Draw(im, 'RGBA')
        x, y, s = r.integers(60, W - 60), r.choice([r.integers(60, 420), r.integers(1500, H - 60)]), r.integers(2, 5)
        if r.random() < 0.7:
            d.ellipse((x, y, x + s, y + s), fill=(255, 246, 225, 190))
        else:
            d.arc((x, y, x + 46, y + 30), int(r.integers(0, 180)), int(r.integers(200, 330)), fill=(255, 246, 225, 150), width=2)
        a = np.asarray(im)
    return a


if __name__ == '__main__':
    print(f'{len(CUT)} shots, {len({c["p"] for c in CUT if "p" in c})} different photos, {TOTAL:.2f}s')
    if os.environ.get('STILLS'):
        from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
        def one(i):
            c, a, b = CUT[i], fr[i], fr[i + 1]
            n = a + (b - a) // 2
            for m, g in zip(range(a, b), frames(c, a, b)):
                if m == n:
                    return Image.fromarray(compose(c, g, n, a, b)).resize((216, 384), Image.LANCZOS)
        with ProcessPoolExecutor(4) as e:
            r = list(e.map(one, range(len(CUT))))
        cols = 10
        sh = Image.new('RGB', (cols * 216, -(-len(r) // cols) * 384)); d = ImageDraw.Draw(sh); ft = ImageFont.load_default(20)
        for i, im in enumerate(r):
            x, y = i % cols * 216, i // cols * 384
            sh.paste(im, (x, y)); c = CUT[i]
            d.text((x + 3, y + 360), f"{c['t']:.1f} {c.get('p', c.get('v'))[-4:]}{'v' if 'v' in c else ''}", fill='red', font=ft)
        sh.save(os.environ['STILLS'], quality=90)
        sys.exit()
    out = sys.argv[1]
    from concurrent.futures import ProcessPoolExecutor
    cache = '/home/user/edit_cache/reel'; os.makedirs(cache, exist_ok=True)
    code = open(__file__).read().split('# ---- output')[0].split('CUT = [')[0] + open(__file__).read().split('def crop(')[1].split("if __name__")[0] \
        + open(os.path.join(os.path.dirname(__file__), '..', '..', 'tools', 'filmlook.py')).read()

    def shot(i):                                                             # each shot is its own file, re-made only when it changes
        a, b = fr[i], fr[i + 1]
        seg = f"{cache}/{hashlib.md5(repr((CUT[i], a, b, LEAK.get(i), code)).encode()).hexdigest()[:14]}.mp4"
        if not os.path.exists(seg):
            enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                    '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p',
                                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', seg + '.tmp.mp4'], stdin=subprocess.PIPE)
            for n, g in zip(range(a, b), frames(CUT[i], a, b)):
                enc.stdin.write(dust(compose(CUT[i], g, n, a, b), n).tobytes())
            enc.stdin.close()
            if enc.wait():
                raise RuntimeError(f'shot {i} failed')
            os.replace(seg + '.tmp.mp4', seg)
        return seg
    with ProcessPoolExecutor(4) as e:
        segs = list(e.map(shot, range(len(CUT))))
    open(out + '.txt', 'w').write(''.join(f"file '{q}'\n" for q in segs))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-c', 'copy', out], check=True)
    os.remove(out + '.txt')
    print('wrote', out)
