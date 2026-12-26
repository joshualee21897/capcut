"""Retro film look for photos and video frames: lifted matte blacks, creamy highlights, red-orange halation, soft bloom, grain.
look(img, bw=False) -> graded float32 RGB (0-1); finish(img, n) adds the moving parts (grain, dust) for output frame n."""
import numpy as np
from scipy.ndimage import gaussian_filter, zoom

LUM = np.array([0.299, 0.587, 0.114], np.float32)
_blur = lambda x, s, k: zoom(gaussian_filter(x[::k, ::k], (s / k, s / k) + (0,) * (x.ndim - 2)), (k, k) + (1,) * (x.ndim - 2), order=1)


def _fit(a, h, w):                              # zoomed blur layers can be a few px off
    return np.pad(a, ((0, max(h - a.shape[0], 0)), (0, max(w - a.shape[1], 0))) + ((0, 0),) * (a.ndim - 2), mode='edge')[:h, :w]


def look(im, bw=False, target=0.44, strength=1.0):
    x = np.asarray(im, np.float32) / 255 if getattr(im, 'dtype', None) != np.float32 else im
    h, w = x.shape[:2]
    y = x @ LUM
    m = float(np.clip(np.percentile(y, 97), 0.05, 1)) * 0.25 + float(y.mean()) * 0.75        # exposure: open up the dark night shots
    g = float(np.clip(np.log(target) / np.log(max(m, 0.02)), 0.50, 1.05))
    keep = np.clip((y - 0.36) / 0.45, 0, 1); keep = (keep * keep * (3 - 2 * keep))[..., None]      # open up the shadows only:
    x = np.power(np.clip(x, 0, 1), g) * (1 - keep) + x * keep                                     # skin and white dresses stay as shot
    x = np.where(x > 0.66, 0.66 + 0.28 * np.tanh((x - 0.66) / 0.28), x)                           # soft shoulder: whites keep their folds
    y = x @ LUM
    hot = np.clip((y - 0.62) / 0.28, 0, 1) ** 1.3
    s = w / 1080
    hal = _fit(_blur(hot, 16 * s, 4), h, w)[..., None] * np.array([1.0, 0.36, 0.10], np.float32)
    bloom = _fit(_blur(x * (0.25 + 0.75 * hot[..., None]), 38 * s, 8), h, w)
    x = 1 - (1 - x) * (1 - 0.40 * strength * hal) * (1 - 0.22 * strength * bloom)              # screen both on top
    x = 0.74 * x + 0.26 * gaussian_filter(x, (1.5 * s, 1.5 * s, 0))                           # old-lens softness
    y = (x @ LUM)[..., None]
    if bw:
        y = np.clip(x @ np.array([0.42, 0.46, 0.12], np.float32), 0, 1)[..., None]
        y = y + 0.22 * (y - 0.45) * (4 * y * (1 - y))
        x = (0.045 + 0.93 * y) * np.array([1.0, 0.985, 0.95], np.float32)
    else:
        cool = np.clip(x[..., 2:3] - np.maximum(x[..., :1], x[..., 1:2]), 0, 1)                # neon blue/purple: calm it right down
        x = y + (x - y) * (0.90 - 0.75 * np.clip(cool * 4, 0, 1))
        x = x + 0.10 * (x - 0.42) * (4 * y * (1 - y))
        sh, hi = np.clip(1 - y * 2.2, 0, 1), np.clip(y * 1.5 - 0.3, 0, 1)
        x = x + sh * np.array([0.012, 0.018, 0.004], np.float32) + hi * np.array([0.022, 0.006, -0.075], np.float32)
        x = 0.040 + 0.935 * np.clip(x, 0, 1)
    v = np.linspace(-1, 1, h)[:, None] ** 2 * 0.55 + np.linspace(-1, 1, w)[None] ** 2 * 0.45
    return np.clip(x * (1 - 0.12 * v[..., None]), 0, 1).astype(np.float32)


_rng = np.random.default_rng(7)
_plates = None


def finish(x, n, amount=0.028):
    global _plates
    h, w = x.shape[:2]
    if _plates is None or _plates[0].shape[:2] != (h + 64, w + 64):
        _plates = []
        for _ in range(6):
            a = gaussian_filter(_rng.standard_normal((h + 64, w + 64)).astype(np.float32), 0.9)
            _plates.append(a / a.std())
    r = np.random.default_rng(1000 + n)
    a, b = r.integers(0, 64, 2)
    y = (x @ LUM)
    out = x + (_plates[n % 6][a:a + h, b:b + w] * amount * (0.45 + 1.1 * np.sqrt(np.clip(y, 0, 1)) * (1 - y)))[..., None]
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)
