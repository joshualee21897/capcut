"""Tiny frame-by-frame vertical video editor (PIL compositing + FFmpeg I/O).

Timeline = list of Shot (sequential). Overlays are timed elements drawn on top.
Audio = SFX hits + optional original-audio snippets (+ later the voiceover).
"""
import math, subprocess, os, hashlib
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps, ImageFilter, ImageDraw, ImageEnhance
from style import *
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

FPS = 30
SCALE = int(os.environ.get('EDIT_SCALE', '2'))      # 2 = 4K output (2160x3840); layout stays in 1080 units
OW, OH = W * SCALE, H * SCALE
CACHE = Path(os.environ.get('EDIT_CACHE', '/home/user/edit_cache'))
CACHE.mkdir(parents=True, exist_ok=True)
# STILLS="1.2,3.4" renders only those timeline frames as JPEGs into STILLS_DIR (quick layout previews)
STILLS = [float(x) for x in os.environ.get('STILLS', '').split(',') if x]
STILLS_DIR = os.environ.get('STILLS_DIR', str(CACHE))


# ----------------------------------------------------------------------------- shots
@dataclass
class Shot:
    src: str                       # video or photo path, or a callable(t)->Image for generated frames
    dur: float
    ss: float = 0.0                # source in-point (video)
    speed: float = 1.0
    zoom: tuple = (1.0, 1.06)      # start/end scale (slow push-in by default)
    trans: str = 'cut'             # cut | punch | whip | flash
    freeze: bool = False           # hold the in-point frame
    photo_style: str = 'fill'      # fill | polaroid (for stills)
    pan: tuple = (0.5, 0.5)        # zoom centre (fraction of frame)
    soft: float = 0.0              # >0: dim + soften (background under a photo/card)
    glitch: float = 0.0            # >0: RGB-split / band-shift glitch strength over the whole shot


def _probe_color(src):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                        '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
    return r.split('\n')[0].strip().strip(',')            # some iPhone files print 'arib-std-b67,'


# light film look (not vintage): soft lifted blacks, gentle highlight roll-off, warm highs / cool lows,
# faint moving grain, very mild vignette
LOOK = os.environ.get('EDIT_LOOK', 'default')
LOOKS = {
    'default': dict(luma=0.47, sat=0.30, sat_rng=(0.8, 1.25), contrast=1.04,
                    curve="0/0.035 0.25/0.24 0.5/0.5 0.75/0.765 1/0.97", vignette=0.32),
    'natural': dict(luma=0.50, sat=0.29, sat_rng=(0.9, 1.3), contrast=1.02, wb=1.0, warm=False,
                    curve="0/0.03 0.25/0.245 0.5/0.505 0.75/0.765 1/0.975", vignette=0.2),
    'mid': dict(luma=0.50, sat=0.28, sat_rng=(0.9, 1.2), contrast=1.02, wb=0.6, warmth=0.5, grain=0, clean=True,
                curve="0/0.035 0.25/0.245 0.5/0.505 0.75/0.765 1/0.975", vignette=0.18),
    'mid_warm': dict(luma=0.51, sat=0.28, sat_rng=(0.82, 1.3), contrast=1.02, wb=0.8, warmth=0.8, grain=0, clean=True,   # strong per-clip matching, then one shared warmth
                     curve="0/0.035 0.25/0.245 0.5/0.505 0.75/0.765 1/0.975", vignette=0.18),
    'vivid': dict(luma=0.40, sat=0.46, sat_rng=(1.08, 1.5), contrast=1.10, wb=0.0, warmth=0.0, grain=0, clean=True,
                  gamma_rng=(0.9, 1.15),               # light shows / coloured lighting: keep the colour, keep blacks deep
                  curve="0/0.0 0.2/0.17 0.5/0.5 0.8/0.84 1/1", vignette=0.12),
    'light': dict(luma=0.56, sat=0.24, sat_rng=(0.78, 1.0), contrast=0.96,
                  curve="0/0.075 0.25/0.30 0.5/0.56 0.75/0.80 1/0.97", vignette=0.15),
}
FILM = ("curves=all='0/0.035 0.25/0.24 0.5/0.5 0.75/0.765 1/0.97',"
        "colorbalance=rh=0.025:gh=0.008:bh=-0.02:rs=-0.012:bs=0.015,"
        "vignette=angle=0.32,noise=alls=4:allf=t")


TONEMAP_NATURAL = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
                   'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,')     # EDIT_LOOK=none: HDR -> SDR only, no grade
TONEMAP = ('zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,'
           'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,')


def _grade(src, ss, pre):
    """Auto colour-match: measure a frame and pull brightness, white balance (skin tones) and
    saturation towards one common target, so every clip looks like the same video."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ss:.2f}', '-i', src, '-frames:v', '1',
                          '-vf', pre + 'scale=180:320', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    if not raw:
        return 'eq=contrast=1.04'
    a = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.float32) / 255
    mid = a[(a.max(1) > 0.08) & (a.min(1) < 0.95)]                    # ignore blown highlights / crushed blacks
    mid = mid if len(mid) > 100 else a
    m = mid.mean(0)
    wb = LOOKS[LOOK].get('wb', 0.5)
    gains = np.clip((m.mean() / np.maximum(m, 1e-3)) ** wb, 0.82, 1.18)    # grey-world white balance (strength per look)
    luma = float((a @ np.array([0.2126, 0.7152, 0.0722])).mean())
    mx, mn = a.max(1), a.min(1)
    sat = float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-3), 0).mean())
    L = LOOKS[LOOK]
    gamma = float(np.clip(np.log(max(luma, 0.05)) / np.log(L['luma']), *L.get('gamma_rng', (0.85, 1.4))))
    satf = float(np.clip(L['sat'] / max(sat, 0.05), *L['sat_rng']))
    return (f'colorchannelmixer=rr={gains[0]:.3f}:gg={gains[1]:.3f}:bb={gains[2]:.3f},'
            f'eq=contrast={L["contrast"]}:gamma={gamma:.3f}:saturation={satf:.3f}')


def film_filter():
    L = LOOKS[LOOK]
    k = L.get('warmth', 1.0 if L.get('warm', True) else 0.0)
    cb = (f'colorbalance=rh={0.025 * k:.4f}:gh={0.008 * k:.4f}:bh={-0.02 * k:.4f}:rs={-0.012 * k:.4f}:bs={0.015 * k:.4f},'
          if k else '')
    clean = 'hqdn3d=1.5:1.2:3:3,unsharp=5:5:0.55:5:5:0,' if L.get('clean') else ''
    grain = L.get('grain', 2)
    return (f"{clean}curves=all='{L['curve']}',{cb}vignette=angle={L['vignette']}"
            + (f",noise=alls={grain}:allf=t" if grain else ''))


def _proxy(shot):
    """Transcode the used part of a clip to OWxOH@30 H.264, tone-mapped (HDR) and colour-matched (cached)."""
    key = hashlib.md5(f'v9|{LOOK}|{OW}|{shot.src}|{shot.ss}|{shot.dur}|{shot.speed}|{shot.freeze}'.encode()).hexdigest()[:12]
    out = CACHE / f'{Path(shot.src).stem}_{key}.mp4'
    if out.exists():
        return out
    hdr = _probe_color(shot.src) in ('arib-std-b67', 'smpte2084')
    if LOOK == 'none':                      # untouched footage: only convert HDR to SDR, no grade, no film look
        pre = TONEMAP_NATURAL if hdr else ''
        eq, film = 'null', 'null'
    else:
        pre = TONEMAP if hdr else ''
        eq, film = _grade(shot.src, shot.ss + min(shot.dur, 2) / 2, pre), film_filter()
    sp = abs(shot.speed)
    src_len = 0.05 if shot.freeze else shot.dur * sp + 0.2
    rev = 'reverse,' if shot.speed < 0 else ''
    vf = (pre + rev + f'scale={OW}:{OH}:force_original_aspect_ratio=increase:flags=lanczos,crop={OW}:{OH},'
          f'setpts=PTS/{sp},fps={FPS},{eq},{film}'
          + (',setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709' if hdr else ''))   # tag as SDR after tone-mapping
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{shot.ss:.3f}', '-t', f'{src_len:.3f}', '-i', shot.src,
                    '-vf', vf, '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16']
                   + (['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709'] if hdr else [])
                   + [str(out)], check=True)
    return out


class FrameSource:
    def __init__(self, shot):
        self.shot, self.n = shot, 0
        ext = Path(shot.src).suffix.lower() if isinstance(shot.src, str) else ''
        self.still = None
        if callable(shot.src):
            self.gen = shot.src
        elif ext in ('.jpg', '.jpeg', '.png', '.heic'):
            self.still = self._photo(shot.src, shot.photo_style)
        else:
            p = _proxy(shot)
            self.proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', str(p), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                         stdout=subprocess.PIPE)
            self.last = None

    @staticmethod
    def _photo(path, style):
        im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
        im.thumbnail((2000, 2000))
        im.thumbnail((OH, OH))
        fill = ImageOps.fit(im, (OW, OH))
        if style == 'fill':
            return fill
        bg = ImageEnhance.Brightness(fill.filter(ImageFilter.GaussianBlur(30))).enhance(0.6)
        pw = 760
        ph = int(pw * im.height / im.width)
        if ph > 1100:
            ph = 1100
            pw = int(ph * im.width / im.height)
        card = Image.new('RGB', (pw + 50, ph + 170), (252, 250, 245))
        card.paste(im.resize((pw, ph)), (25, 25))
        card = card.convert('RGBA').rotate(-4, resample=Image.BICUBIC, expand=True)
        bg = bg.convert('RGBA')
        sh = Image.new('RGBA', card.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 120), mask=card.split()[3])
        x, y = (W - card.width) // 2, (H - card.height) // 2 - 60
        bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)), (x + 12, y + 20))
        bg.alpha_composite(card, (x, y))
        return bg.convert('RGB')

    def frame(self, t):
        if self.still is not None:
            return self.still
        if hasattr(self, 'gen'):
            return self.gen(t)
        if self.shot.freeze and self.last is not None:
            return self.last
        buf = self.proc.stdout.read(OW * OH * 3)
        if len(buf) == OW * OH * 3:
            self.last = Image.frombuffer('RGB', (OW, OH), buf)
        return self.last

    def close(self):
        if hasattr(self, 'proc'):
            self.proc.stdout.close()
            self.proc.wait()


def _zoom(im, s, pan=(0.5, 0.5), dx=0):
    if abs(s - 1) < 1e-3 and not dx:
        return im
    cw, ch = OW / s, OH / s
    cx = pan[0] * OW - dx * SCALE / s
    x0 = min(max(cx - cw / 2, 0), OW - cw)
    y0 = min(max(pan[1] * OH - ch / 2, 0), OH - ch)
    return im.resize((OW, OH), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


_SEG = None


def person_mask(im):
    """Soft alpha mask of the person in an RGB frame (u2net_human_seg on a small copy, upscaled)."""
    global _SEG
    from rembg import remove, new_session
    if _SEG is None:
        _SEG = new_session('u2net_human_seg')
    small = im.resize((im.width // 4, im.height // 4))
    m = remove(small, session=_SEG, only_mask=True)
    return m.resize(im.size, Image.BILINEAR).filter(ImageFilter.GaussianBlur(2))


def glitch_frame(im, strength, seed):
    """Digital glitch: RGB channel split, shifted horizontal bands, scanlines."""
    rng = np.random.default_rng(seed)
    a = np.asarray(im).copy()
    k = int(18 * strength * SCALE) + 1
    a[:, :, 0] = np.roll(a[:, :, 0], k, axis=1)
    a[:, :, 2] = np.roll(a[:, :, 2], -k, axis=1)
    h = a.shape[0]
    for _ in range(int(6 * strength) + 2):
        y0 = int(rng.integers(0, h - 10)); bh = int(rng.integers(8, 90)) * SCALE
        a[y0:y0 + bh] = np.roll(a[y0:y0 + bh], int(rng.integers(-80, 80)) * SCALE, axis=1)
    a[::4 * SCALE] = (a[::4 * SCALE] * 0.7).astype(np.uint8)
    return Image.fromarray(a)


def ease_out_back(x, k=1.70158):
    x -= 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


# ----------------------------------------------------------------------------- overlays
@dataclass
class Overlay:
    t0: float
    t1: float
    layer: Image.Image             # RGBA sprite
    pos: tuple                     # centre
    anim: str = 'pop'              # pop | fade | slide_up | none
    wobble: float = 0.0            # degrees of idle rotation sway
    full: bool = False             # full-frame layer (pos ignored)
    turn: bool = False             # fake left/right turn (horizontal squash) like an animated sticker
    fade_out: bool = True
    behind: bool = False           # drawn BEHIND the person in frame (needs person segmentation)
    safe: bool = True              # keep inside the TikTok safe area (shrink + nudge if needed)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        a = t - self.t0
        scale, alpha, dy, rot = 1.0, 1.0, 0, 0.0
        if self.anim == 'pop':
            scale = max(0.01, ease_out_back(min(a / 0.28, 1)))
        elif self.anim == 'bounce':                         # strong sticker bounce
            scale = max(0.01, ease_out_back(min(a / 0.35, 1), 3.2))
        elif self.anim == 'drop':                           # falls in from above, settles
            p = min(a / 0.45, 1)
            dy = int(-(1 - ease_out_back(p, 1.2)) * 700)
            rot0 = (1 - p) * 14
        elif self.anim == 'fade':
            alpha = min(a / 0.25, 1)
        elif self.anim == 'slide_up':  # noqa
            p = min(a / 0.6, 1)
            dy = int((1 - (1 - (1 - p) ** 3)) * (H * 0.7))
        out = self.t1 - t
        if out < 0.15 and self.anim != 'none' and self.fade_out:
            alpha *= out / 0.15
        if self.wobble:
            rot = self.wobble * math.sin(2 * math.pi * a / 1.6)
        if self.anim == 'drop':
            rot += rot0
        spr = self.layer
        if self.turn:
            sx = 0.86 + 0.14 * abs(math.cos(math.pi * a / 1.3))
            spr = spr.resize((max(1, int(spr.width * sx)), spr.height), Image.BILINEAR)
        if self.full and scale == 1 and not rot:
            if alpha < 1:
                spr = spr.copy()
                spr.putalpha(spr.split()[3].point(lambda v: int(v * alpha)))
            canvas.alpha_composite(spr, (0, dy))
            return
        if scale != 1:
            spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BILINEAR)
        if rot:
            spr = spr.rotate(rot, resample=Image.BILINEAR, expand=True)
        if alpha < 1:
            spr = spr.copy()
            spr.putalpha(spr.split()[3].point(lambda v: int(v * alpha)))
        cx, cy = (W / 2, H / 2) if self.full else self.pos
        if self.safe and not self.full:
            sx0, sy0, sx1, sy1 = SAFE
            if spr.width > sx1 - sx0:                        # too wide for the safe area: shrink
                k = (sx1 - sx0) / spr.width
                spr = spr.resize((int(spr.width * k), max(1, int(spr.height * k))), Image.BILINEAR)
            cx = min(max(cx, sx0 + spr.width / 2), sx1 - spr.width / 2)
            if spr.height < sy1 - sy0:
                cy = min(max(cy, sy0 + spr.height / 2), sy1 - spr.height / 2)
        x, y = int(cx - spr.width / 2), int(cy - spr.height / 2 + dy)
        if x + spr.width <= 0 or y + spr.height <= 0 or x >= canvas.width or y >= canvas.height:
            return                                       # fully off-screen (e.g. mid-drop): nothing to draw
        canvas.alpha_composite(spr, (max(x, 0), max(y, 0)),
                               (max(-x, 0), max(-y, 0)))


def sprite_text(s, f, fill, shadow=8, pad=30):
    tmp = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    l, t, r, b = tmp.textbbox((0, 0), s, font=f, anchor='lt')
    im = Image.new('RGBA', (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    text(im, (pad - l, pad - t), s, f, fill, anchor='lt', shadow=shadow)
    return im


def sprite_emoji(ch, size):
    return emoji(ch, size)


def sprite_tag(s, size=46, ch=None):
    f = font('caption_reg', size)
    e = size + 12 if ch else 0
    w, h = int(f.getlength(s)) + 44 + (e + 14 if ch else 0), size + 30
    im = Image.new('RGBA', (w, h), TAG_BG)
    d = ImageDraw.Draw(im)
    if ch:
        im.alpha_composite(emoji(ch, e), (18, (h - e) // 2))
    d.text(((w + (e + 14 if ch else 0)) / 2, h / 2), s, font=f, fill=TAG_FG, anchor='mm')
    return im


class Karaoke:
    """One caption line: all words shown dim, each word fills to full colour as it's spoken.
    words: [(word, t_start), ...]; highlight: set of lowercase words drawn in BUTTER."""
    DIM = 120

    def __init__(self, words, t1, y=1400, size=44, highlight=()):
        self.t0, self.t1, self.y = words[0][1], t1, y
        f = font('caption', size)
        pad, gap = 30, f.getlength(' ')
        widths = [f.getlength(w) for w, _ in words]
        tw = sum(widths) + gap * (len(words) - 1)
        asc, desc = f.getmetrics()
        hgt = asc + desc + 2 * pad
        self.full = Image.new('RGBA', (int(tw + 2 * pad), hgt), (0, 0, 0, 0))
        self.dim = Image.new('RGBA', self.full.size, (0, 0, 0, 0))
        x, self.edges = pad, []
        for (w, ts), ww in zip(words, widths):
            col = BUTTER if w.lower() in highlight else (255, 255, 255)
            text(self.full, (x, pad), w, f, col, anchor='la', shadow=6)
            ImageDraw.Draw(self.dim).text((x, pad), w, font=f, fill=col + (self.DIM,), anchor='la')
            x += ww + gap
            self.edges.append((ts, int(x - gap / 2)))
        sh = Image.new('RGBA', self.dim.size, (0, 0, 0, 0))
        sh.putalpha(self.dim.split()[3].point(lambda v: v // 2))
        self.dim = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), self.dim)

    def draw(self, canvas, t):
        if not (self.t0 <= t < self.t1):
            return
        x0, y0 = int((W - self.full.width) / 2), int(self.y - self.full.height / 2)
        x0 = max(x0, SAFE[0] - 30)
        canvas.alpha_composite(self.dim, (x0, y0))
        cut = 0
        for ts, edge in self.edges:
            if t >= ts:
                cut = edge
        if cut:
            canvas.alpha_composite(self.full.crop((0, 0, cut, self.full.height)), (x0, y0))


def karaoke_from_script(paragraphs, starts, ends, words_per=5, highlight=(), y=1400, size=44):
    """Placeholder word timing: words evenly spread over each paragraph (until the VO exists)."""
    out = []
    for para, t0, t1 in zip(paragraphs, starts, ends):
        words = para.lower().split()
        step = (t1 - t0) / len(words)
        for i in range(0, len(words), words_per):
            chunk = [(w, t0 + (i + j) * step) for j, w in enumerate(words[i:i + words_per])]
            end = t0 + min(i + words_per, len(words)) * step
            out.append(Karaoke(chunk, end, y, size, highlight))
    return out


def polaroid(path, width=640, angle=-4):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    im.thumbnail((1600, 1600))
    ph = int(width * im.height / im.width)
    if ph > 860:
        ph, width = 860, int(860 * im.width / im.height)
    card = Image.new('RGBA', (width + 44, ph + 150), (252, 250, 245, 255))
    card.paste(im.resize((width, ph)), (22, 22))
    card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    out = Image.new('RGBA', (card.width + 40, card.height + 50), (0, 0, 0, 0))
    sh = Image.new('RGBA', card.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, 120), mask=card.split()[3])
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (24, 34))
    out.alpha_composite(card, (10, 10))
    return out


def captions_from_script(paragraphs, starts, ends, words_per=4):
    """Placeholder caption chunks spread evenly over each paragraph's time window."""
    out = []
    for para, t0, t1 in zip(paragraphs, starts, ends):
        words = para.lower().split()
        chunks = [' '.join(words[i:i + words_per]) for i in range(0, len(words), words_per)]
        step = (t1 - t0) / len(chunks)
        for i, c in enumerate(chunks):
            out.append((t0 + i * step, t0 + (i + 1) * step, c))
    return out


# ----------------------------------------------------------------------------- render
def render(shots, overlays, sfx, og_audio, out_path, vo_path=None, total=None):
    total = total or sum(s.dur for s in shots)
    nframes = int(round(total * FPS))
    silent = str(CACHE / 'video_only.mp4')
    if os.environ.get('AUDIO_ONLY'):
        return _mux(silent, total, sfx, og_audio, out_path, vo_path)
    starts = np.cumsum([0] + [s.dur for s in shots])
    n0, n1, si = 0, nframes, -1
    jobs = 1 if STILLS else min(int(os.environ.get('EDIT_JOBS', '1')), len(shots))
    if jobs > 1 and not any(s.trans == 'slide' for s in shots):     # ('slide' needs the previous shot's last frame)
        first = [int(np.ceil(x * FPS - 1e-6)) for x in starts[:-1]]  # first output frame of each shot
        cuts = sorted({min(range(len(shots)), key=lambda i: abs(first[i] - nframes * j / jobs)) for j in range(jobs)} | {0})
        parts, pids = [], []
        for c, i in enumerate(cuts):
            parts.append(str(CACHE / f'part_{os.getpid()}_{c}.mp4'))
            pid = os.fork()
            if pid == 0:
                n0, n1, si, silent = first[i], first[cuts[c + 1]] if c + 1 < len(cuts) else nframes, i - 1, parts[-1]
                break
            pids.append(pid)
        else:
            bad = [pid for pid in pids if os.waitpid(pid, 0)[1] != 0]
            if bad:
                raise RuntimeError(f'{len(bad)} render part(s) failed')
            lst = CACHE / f'parts_{os.getpid()}.txt'
            lst.write_text(''.join(f"file '{q}'\n" for q in parts))
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', silent], check=True)
            for q in parts + [str(lst)]:
                os.remove(q)
            return _mux(silent, total, sfx, og_audio, out_path, vo_path)
        try:
            _draw(shots, overlays, silent, starts, n0, n1, si)
            os._exit(0)
        except BaseException:
            import traceback
            traceback.print_exc()
            os._exit(1)
    _draw(shots, overlays, silent, starts, n0, n1, si)
    if STILLS:
        return total
    return _mux(silent, total, sfx, og_audio, out_path, vo_path)


def _draw(shots, overlays, silent, starts, n0, n1, si):
    if STILLS:
        enc = subprocess.Popen(['cat'], stdin=subprocess.PIPE, stdout=subprocess.DEVNULL)
    enc = enc if STILLS else subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}',
                            '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv',   # RGB -> BT.709 YUV
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-tune', 'film', '-pix_fmt', 'yuv420p',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                            silent], stdin=subprocess.PIPE)
    white = Image.new('RGB', (OW, OH), (255, 255, 255))
    src = None
    for n in range(n0, n1):
        t = n / FPS
        if STILLS:
            k = min(int(np.searchsorted(starts, t, 'right')) - 1, len(shots) - 1)
            if shots[k].trans != 'slide' and not any(starts[k] - 0.02 <= x <= starts[k + 1] + 0.02 for x in STILLS):
                continue
            if si < k - 1:
                if src:
                    src.close(); src = None
                si = k - 1
        while si + 1 < len(shots) and t + 1e-6 >= starts[si + 1]:   # same tolerance as the part split in render()
            if src:
                src.close()
            si += 1
            src = FrameSource(shots[si])
        sh = shots[si]
        lt = max(t - starts[si], 0)
        base = src.frame(lt)
        if STILLS and not any(abs(t - x) < 0.5 / FPS for x in STILLS):
            continue                                   # stills preview: only composite the requested frames
        s = sh.zoom[0] + (sh.zoom[1] - sh.zoom[0]) * min(lt / sh.dur, 1)
        dx, tr = 0, min(lt / 0.2, 1)
        if sh.trans == 'punch' and tr < 1:
            s *= 1 + 0.18 * (1 - tr) ** 2
        if sh.trans == 'whip' and tr < 1:
            dx = int((1 - tr) ** 2 * W * 0.6)
        if sh.trans == 'zoomblur' and tr < 1:
            s *= 1 + 0.45 * (1 - tr) ** 2
        im = _zoom(base, s, sh.pan, dx)
        if sh.trans in ('whip', 'zoomblur') and tr < 1:
            im = im.resize((OW // 8, OH // 8)).resize((OW, OH), Image.BILINEAR) if tr < 0.5 else \
                im.filter(ImageFilter.BoxBlur(int(20 * (1 - tr)) + 1))
        if sh.trans == 'slide' and tr < 1:
            off = int((1 - tr) ** 3 * OH)
            prev = getattr(render, '_last', im)
            frame = prev.copy()
            frame.paste(im.crop((0, 0, OW, OH - off)), (0, off))
            im = frame
        if sh.soft:
            im = ImageEnhance.Brightness(im.resize((OW // 8, OH // 8)).resize((OW, OH), Image.BILINEAR)).enhance(1 - sh.soft)
        if sh.glitch:
            im = glitch_frame(im, sh.glitch, n)
        if sh.trans == 'flash' and lt < 0.18:
            im = Image.blend(im, white, 1 - lt / 0.18)
        render._last = im
        behind = [o for o in overlays if getattr(o, 'behind', False) and o.t0 <= t < o.t1]
        if behind:                                   # big words behind the person
            bl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            for o in behind:
                o.draw(bl, t)
            bb = bl.getbbox()
            if bb:
                person = im.copy()
                mask = person_mask(person)
                reg = bl.crop(bb)
                if SCALE != 1:
                    reg = reg.resize((reg.width * SCALE, reg.height * SCALE), Image.BICUBIC)
                im = im.copy()
                im.paste(reg, (bb[0] * SCALE, bb[1] * SCALE), reg)
                im.paste(person, (0, 0), mask)
        # overlays are laid out in 1080-wide units, then scaled up onto the 4K frame
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for o in overlays:
            if not getattr(o, 'behind', False):
                o.draw(ov, t)
        bb = ov.getbbox()
        if bb:
            reg = ov.crop(bb)
            if SCALE != 1:
                reg = reg.resize((reg.width * SCALE, reg.height * SCALE), Image.BICUBIC)
            frame = im.copy() if im is base else im
            frame.paste(reg, (bb[0] * SCALE, bb[1] * SCALE), reg)
            im = frame
        if STILLS:
            im.save(os.path.join(STILLS_DIR, f'still_{t:06.2f}.jpg'), quality=88)
            continue
        enc.stdin.write(im.tobytes())
    if src:
        src.close()
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError('video encode failed')


def _mux(silent, total, sfx, og_audio, out_path, vo_path):

    # audio: silence bed + og snippets + sfx (+ vo)
    inputs, filters, labels = ['-f', 'lavfi', '-t', f'{total:.3f}', '-i', 'anullsrc=r=44100:cl=stereo'], [], ['[1:a]']
    k = 2                                           # input 0 = video, 1 = silence bed
    for path, ss, dur, at, vol, *extra in og_audio:
        if dur < 0.2:                                   # slivers too short to fade cleanly: skip
            continue
        inputs += ['-ss', f'{max(ss, 0):.3f}', '-t', f'{dur:.3f}', '-i', path]
        pre = (extra[0] + ',') if extra and extra[0] else ''
        filters.append(f'[{k}:a]{pre}volume={vol},afade=t=in:d=0.08,afade=t=out:st={dur - 0.15}:d=0.15,'
                       f'adelay={int(at * 1000)}|{int(at * 1000)}[a{k}]')
        labels.append(f'[a{k}]')
        k += 1
    for path, at, vol in sfx:
        inputs += ['-i', path]
        filters.append(f'[{k}:a]volume={vol},adelay={int(at * 1000)}|{int(at * 1000)}[a{k}]')
        labels.append(f'[a{k}]')
        k += 1
    if vo_path:
        inputs += ['-i', vo_path]
        labels.append(f'[{k}:a]')
        k += 1
    filters.append(f'{"".join(labels)}amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95[out]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', silent] + inputs +
                   ['-filter_complex', ';'.join(filters), '-map', '0:v', '-map', '[out]', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-t', f'{total:.3f}', '-movflags', '+faststart', str(out_path)],
                   check=True)
    return total


# ----------------------------------------------------------------------------- emphasis callouts
def callout_lines(lines, ch=None, color=None, emoji_size=150, gap=40):
    """Big Bootzy emphasis text in mixed sizes, e.g. [('THIS', 90, 'l'), ('GIANT', 240, 'c'), ('TOAD', 110, 'r')].
    Returns [(sprite, (cx, cy) offset from block centre)] so each line can animate in separately."""
    color = color or BUTTER
    sprites = []
    for ln in lines:
        s_, size, align = ln[:3]
        col = ln[3] if len(ln) > 3 else color
        sp = sprite_text(s_, font('bootzy', size), col, shadow=14, pad=24)
        maxw = SAFE[2] - SAFE[0] + 48
        if sp.width > maxw:
            sp = sp.resize((maxw, int(sp.height * maxw / sp.width)), Image.LANCZOS)
        sprites.append((sp, align))
    wmax = max(sp.width for sp, _ in sprites)
    total_h = sum(sp.height - gap for sp, _ in sprites)
    y = -total_h / 2
    out = []
    for sp, align in sprites:
        h = sp.height - gap
        dx = {'l': -(wmax - sp.width) / 2, 'r': (wmax - sp.width) / 2}.get(align, 0)
        out.append((sp, (dx, y + h / 2)))
        y += h
    if ch:
        chs = [ch] if isinstance(ch, str) else list(ch)
        wide_sp, (lx, ly) = max(out, key=lambda o: o[0].width)
        half = wide_sp.width / 2
        spots = [(lx + half + emoji_size * 0.15, -total_h / 2 - emoji_size * 0.3, 1),     # above the top-right corner
                 (lx - half - emoji_size * 0.15, total_h / 2 + emoji_size * 0.15, -1)]    # below the bottom-left corner
        for c, (ex, ey, side) in zip(chs, spots):
            lim = W / 2 - 30 - emoji_size / 2                    # keep the whole sticker on screen
            if abs(ex) > lim:
                ex = side * lim
                ey = -total_h / 2 - emoji_size * 0.3             # tuck above the text, never below onto faces
            out.append((sticker(c, emoji_size), (ex, ey)))
    return out


def cutout_sprite(path, height, outline=8):
    """Background-removed person as a sticker (white outline + soft shadow), scaled to height."""
    im = Image.open(path).convert('RGBA')
    im = im.resize((int(im.width * height / im.height), height), Image.LANCZOS)
    pad = outline + 20
    c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    c.alpha_composite(im, (pad, pad))
    a = c.split()[3].point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(outline * 2 + 1))
    out = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * 0.4))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (6, 10))
    wl = Image.new('RGBA', c.size, (255, 255, 255, 0))
    wl.putalpha(a.filter(ImageFilter.GaussianBlur(1)))
    out.alpha_composite(wl)
    out.alpha_composite(c)
    return out


def parse_emphasis(paragraphs, starts, ends, words_per=5, highlight=(), y=1400, size=44):
    """Paragraphs may mark {emphasised phrases}. Emphasised words are NOT shown as karaoke captions
    (they become big callouts instead). Placeholder timing spreads words evenly over each paragraph.
    Returns (karaoke_list, [(phrase_text, t0, t1), ...])."""
    import re
    kar, phrases = [], []
    for para, t0, t1 in zip(paragraphs, starts, ends):
        toks = []
        for m in re.finditer(r'\{([^}]*)\}|(\S+)', para):
            if m.group(1) is not None:
                ws = m.group(1).split()
                toks += [(w, len(phrases) + 0.5) for w in ws]   # tagged with a temp phrase marker
                phrases.append([m.group(1), None, None])
            else:
                toks.append((m.group(2), None))
        step = (t1 - t0) / len(toks)
        chunk = []

        def flush(end_t):
            if chunk:
                kar.append(Karaoke([(w.lower(), ts) for w, ts in chunk], end_t, y, size, highlight))
                chunk.clear()
        for i, (w, ph) in enumerate(toks):
            ts = t0 + i * step
            if ph is not None:
                flush(ts)
                p = phrases[int(ph)]
                p[1] = ts if p[1] is None else p[1]
                p[2] = ts + step
            else:
                chunk.append((w, ts))
                if len(chunk) == words_per or w.endswith(('.', '?', '!')):
                    flush(ts + step)
        flush(t1)
    return kar, [tuple(p) for p in phrases]


# ----------------------------------------------------------------------------- script <-> voiceover alignment
def _norm(w):
    import re
    return re.sub(r'[^a-z0-9]', '', w.lower())


def align_script(paragraphs, vo_words):
    """Give every script word a time from the cleaned VO's Whisper words (script text wins for spelling).
    Script may contain {emphasis phrases}. Returns list of dicts: w, s, e, para, phrase (id or None)."""
    import re, difflib
    toks, pid = [], 0
    for pi, para in enumerate(paragraphs):
        for m in re.finditer(r'\{([^}]*)\}|(\S+)', para):
            if m.group(1) is not None:
                for w in m.group(1).split():
                    toks.append(dict(w=w, para=pi, phrase=pid))
                pid += 1
            else:
                toks.append(dict(w=m.group(2), para=pi, phrase=None))
    A, B = [_norm(t['w']) for t in toks], [_norm(w['w']) for w in vo_words]
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    for blk in sm.get_matching_blocks():
        for k in range(blk.size):
            toks[blk.a + k]['s'], toks[blk.a + k]['e'] = vo_words[blk.b + k]['s'], vo_words[blk.b + k]['e']
    # interpolate unmatched words between their matched neighbours
    known = [i for i, t in enumerate(toks) if 's' in t]
    for i, t in enumerate(toks):
        if 's' in t:
            continue
        lo = max([k for k in known if k < i], default=None)
        hi = min([k for k in known if k > i], default=None)
        t0 = toks[lo]['e'] if lo is not None else 0.0
        t1 = toks[hi]['s'] if hi is not None else t0 + 0.4 * (i - (lo or 0))
        n_lo, n_hi = (lo if lo is not None else -1), (hi if hi is not None else len(toks))
        frac0 = (i - n_lo - 1) / max(n_hi - n_lo - 1, 1)
        frac1 = (i - n_lo) / max(n_hi - n_lo - 1, 1)
        t['s'], t['e'] = t0 + (t1 - t0) * frac0, t0 + (t1 - t0) * frac1
    return toks


def clean_caption_word(w):
    import re
    w = w.replace('-', ' ').replace('%', ' percent')
    w = re.sub(r"[^a-z0-9'.: ]", '', w.lower())
    return re.sub(r'(?<!\d)[.:]|[.:](?!\d)', '', w).strip()          # keep 6:33 / 5.2, drop other stops


def build_captions(toks, highlight=(), max_chars=32, y=1400, size=44, y_at=None):
    """Karaoke lines for the non-emphasised words + (text, t0, t1) for each emphasised phrase.
    Lines follow phrases: break at sentence ends / emphasis / paragraphs, ~max_chars per line, never a lone word.
    y_at(t) -> caption y for a line starting at t (lets captions move for an end card)."""
    runs, phrases, cur = [], {}, []
    for t in toks:
        if t['phrase'] is not None:
            if cur:
                runs.append(cur); cur = []
            p = phrases.setdefault(t['phrase'], [[], t['s'], t['e']])
            p[0].append(t['w']); p[2] = t['e']
            continue
        if cur and cur[-1]['para'] != t['para']:
            runs.append(cur); cur = []
        cw = clean_caption_word(t['w']).split()
        for j, part in enumerate(cw):
            cur.append(dict(t, w=part, soft=(j == len(cw) - 1 and t['w'].endswith((',', ':', ';')))))
        if t['w'].endswith(('.', '?', '!')):
            runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    # merge lone-word runs into a neighbour in the same paragraph
    merged = []
    for r in runs:
        if merged and (len(r) == 1 or len(merged[-1]) == 1) and r[0]['para'] == merged[-1][-1]['para'] \
                and len(' '.join(x['w'] for x in merged[-1] + r)) <= max_chars + 10:
            merged[-1] += r
        else:
            merged.append(r)
    lines = []
    L = lambda ws: len(' '.join(x['w'] for x in ws))
    for r in merged:
        line = []
        for wd in r:
            if line and L(line + [wd]) > max_chars:
                soft = [i for i, x in enumerate(line[:-1]) if x.get('soft') and i >= 1]
                cut = soft[-1] + 1 if soft and L(line[:soft[-1] + 1]) >= 12 else len(line)
                lines.append(line[:cut]); line = line[cut:]
            line.append(wd)
            if wd.get('soft') and L(line) >= 16:              # natural pause: end the line here
                lines.append(line); line = []
        if line:
            if len(line) == 1 and lines and lines[-1][-1]['para'] == line[0]['para'] and L(lines[-1] + line) <= max_chars + 10:
                lines[-1] += line
            else:
                lines.append(line)
    kar = []
    for i, ln in enumerate(lines):
        nxt = lines[i + 1][0]['s'] if i + 1 < len(lines) else None
        end = min(ln[-1]['e'] + 0.4, nxt - 0.02) if nxt else ln[-1]['e'] + 0.6
        yy = y_at(ln[0]['s']) if y_at else y
        kar.append(Karaoke([(x['w'], x['s']) for x in ln], end, yy, size, highlight))
    return kar, [(' '.join(p[0]), p[1], p[2]) for _, p in sorted(phrases.items())]


def synthetic_vo_words(paragraphs, wps=2.7, gap_end=0.35, gap_comma=0.15):
    """Placeholder word timings from the script (before a voiceover exists), in vo_clean.json format."""
    import re
    words, t = [], 0.25
    for para in paragraphs:
        for w in re.sub(r'[{}]', '', para).split():
            d = max(0.18, 0.06 * len(w) + 0.12) / (wps / 2.7)
            words.append(dict(w=w, s=round(t, 3), e=round(t + d, 3)))
            t += d + (gap_end if w.endswith(('.', '?', '!', '…')) else gap_comma if w.endswith((',', ':')) else 0.02)
    return words, t


def no_signal_frame(t, seed=0):
    """Blooper 'no signal' screen: SMPTE-style colour bars with wobble, static, rolling band (OW x OH)."""
    rng = np.random.default_rng(seed + int(t * 60))
    w, h = OW // 4, OH // 4
    top = [(192, 192, 192), (192, 192, 0), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192)]
    mid = [(0, 0, 192), (19, 19, 19), (192, 0, 192), (19, 19, 19), (0, 192, 192), (19, 19, 19), (192, 192, 192)]
    a = np.zeros((h, w, 3), np.uint8)
    bw = w / 7
    for i in range(7):
        x0, x1 = int(i * bw), int((i + 1) * bw)
        a[:int(h * 0.67), x0:x1] = top[i]
        a[int(h * 0.67):int(h * 0.75), x0:x1] = mid[i]
    for i, c in enumerate([(0, 33, 76), (255, 255, 255), (50, 0, 106), (19, 19, 19)]):
        a[int(h * 0.75):, int(i * w / 4):int((i + 1) * w / 4)] = c
    for y in range(h):                                       # horizontal wobble / tearing
        off = int(6 * np.sin(y / 9 + t * 40) + (rng.integers(-25, 25) if rng.random() < 0.04 else 0))
        a[y] = np.roll(a[y], off, axis=0)
    roll = int((t * 1.7 % 1) * h)                            # rolling dark band
    a[roll:roll + h // 14] = (a[roll:roll + h // 14] * 0.55).astype(np.uint8)
    noise = rng.integers(0, 90, (h, w, 1), dtype=np.uint8)   # static
    a = np.clip(a.astype(np.int16) + noise - 45, 0, 255).astype(np.uint8)
    a[::3] = (a[::3] * 0.8).astype(np.uint8)                 # scanlines
    return Image.fromarray(a).resize((OW, OH), Image.NEAREST)


# speech-focus filter for clips with background chatter / laughter (best effort, keeps the main voice)
VOICE_FOCUS = ('highpass=f=180,lowpass=f=6500,afftdn=nr=18:nf=-32:tn=1,'
               'agate=threshold=0.05:ratio=5:attack=4:release=180,acompressor=threshold=-18dB:ratio=3:makeup=2')


def collage_clip(tiles, dur, out_name):
    """2x2 video collage (each tile graded + film look via _proxy). tiles = [(src, ss)], returns mp4 path."""
    paths = [_proxy(Shot(src, dur, ss=ss)) for src, ss in tiles]
    out = CACHE / out_name
    tw, th = OW // 2, OH // 2
    inp, fc = [], []
    for i, p_ in enumerate(paths):
        inp += ['-i', str(p_)]
        fc.append(f'[{i}:v]scale={tw}:{th}:force_original_aspect_ratio=increase,crop={tw}:{th},setsar=1[v{i}]')
    fc.append(''.join(f'[v{i}]' for i in range(4)) + f'xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0[out]')
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(fc), '-map', '[out]',
                    '-t', f'{dur}', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', str(out)], check=True)
    return out
