"""AbsolutLEE brand style helpers (fonts, colours, text with soft shadow, emoji stickers)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
FONTS, EMOJI = ROOT / 'fonts', ROOT / 'assets' / 'emoji_ios'   # Apple (iOS) emoji, 64px source
BUTTER = (255, 236, 150)          # #FFEC96 lighter butter yellow
CREAM = (255, 250, 235)
INK = (40, 36, 30)
W, H = 1080, 1920
# TikTok safe area (1080x1920 units): sides get cropped on tall phones, top = search bar,
# right = like/comment/share rail, bottom = username/caption/progress bar
SAFE = (110, 190, 940, 1480)          # x0, y0, x1, y1

EMOJI_CODES = {'🌪️': '1f32a-fe0f', '👉': '1f449', '📝': '1f4dd', '🌷': '1f337', '💇‍♀️': '1f487-200d-2640-fe0f', '🕶️': '1f576-fe0f', '🥔': '1f954', '💾': '1f4be', '🍸': '1f378', '🇻🇳': '1f1fb-1f1f3', '🍾': '1f37e', '🧸': '1f9f8', '😍': '1f60d', '🥰': '1f970', '🐱': '1f431', '🥺': '1f97a', '😅': '1f605', '🙃': '1f643', '📵': '1f4f5', '🦫': '1f9ab', '🐕': '1f415', '🧋': '1f9cb', '🚽': '1f6bd', '😵': '1f635', '🪫': '1faab', '🍧': '1f367', '🍝': '1f35d', '💤': '1f4a4', '🏆': '1f3c6', '😤': '1f624', '🤷': '1f937', '🎀': '1f380', '😳': '1f633', '🍅': '1f345', '🦴': '1f9b4', '🩺': '1fa7a', '💅': '1f485', '🫣': '1fae3', '🤡': '1f921', '🚶': '1f6b6', '👶': '1f476', '🍼': '1f37c', '📍': '1f4cd', '💸': '1f4b8', '🧵': '1f9f5', '🗓': '1f5d3', '✅': '2705', '✨': '2728',
               '🤵': '1f935', '💍': '1f48d', '🦩': '1f9a9', '🍺': '1f37a', '😍': '1f60d', '🎉': '1f389',
               '👀': '1f440', '📏': '1f4cf', '🇹🇭': '1f1f9-1f1ed', '💛': '1f49b', '✈️': '2708', '👔': '1f454',
               '✂️': '2702', '🥰': '1f970', '❤️': '2764', '📸': '1f4f8', '🤍': '1f90d',
               '👰': '1f470', '💐': '1f490', '🥂': '1f942', '💒': '1f492', '💌': '1f48c', '💕': '1f495',
               '💪': '1f4aa', '🔖': '1f516', '🥳': '1f973', '🔥': '1f525', '🤔': '1f914', '💀': '1f480', '🥹': '1f979', '💗': '1f497', '💃': '1f483', '🧾': '1f9fe', '💯': '1f4af',
               '🍻': '1f37b', '🏋️': '1f3cb', '🔓': '1f513', '💼': '1f4bc', '👍': '1f44d', '👏': '1f44f',
               '💄': '1f484', '⚡': '26a1', '💇': '1f487', '👗': '1f457', '👠': '1f460', '🎨': '1f3a8',
               '😭': '1f62d', '☝️': '261d', '🤭': '1f92d', '📱': '1f4f1', '😩': '1f629', '🙈': '1f648', '🎬': '1f3ac', '❌': '274c', '😘': '1f618', '💋': '1f48b', '😗': '1f617', '🍔': '1f354', '🧳': '1f9f3', '⏪': '23ea', '😂': '1f602', '🇮🇩': '1f1ee-1f1e9', '☀️': '2600', '🌍': '1f30d', '🍜': '1f35c', '🌟': '1f31f', '🌌': '1f30c', '🌄': '1f304', '🌅': '1f305',
               '☁️': '2601', '🚙': '1f699', '🚐': '1f690', '😴': '1f634', '🥱': '1f971', '🖤': '1f5a4', '🌋': '1f30b', '🌿': '1f33f',
               '🎟️': '1f39f', '🧡': '1f9e1', '🍱': '1f371', '☕': '2615', '🌙': '1f319', '😋': '1f60b', '🤤': '1f924', '⭐': '2b50',
               '🌠': '1f320', '🏔️': '1f3d4', '🚗': '1f697', '🌾': '1f33e', '🗻': '1f5fb', '🏞️': '1f3de', '🪨': '1faa8', '🏠': '1f3e0', '🇨🇳': '1f1e8-1f1f3', '🤠': '1f920', '🎰': '1f3b0', '🎴': '1f3b4', '🌸': '1f338', '🔑': '1f511', '🖨️': '1f5a8', '🍶': '1f376', '🏺': '1f3fa', '🧭': '1f9ed', '🫡': '1fae1', '🦕': '1f995', '🌴': '1f334', '💜': '1f49c', '💖': '1f496', '🎁': '1f381', '💚': '1f49a', '🧽': '1f9fd', '🧸': '1f9f8', '⏰': '23f0', '🖼️': '1f5bc', '🍬': '1f36c', '🥤': '1f964', '👇': '1f447', '🤩': '1f929', '🫶': '1faf6', '🧱': '1f9f1', '🏗️': '1f3d7', '😎': '1f60e', '😌': '1f60c', '🔔': '1f514', '🦁': '1f981', '🧧': '1f9e7', '🪩': '1faa9', '🍳': '1f373', '🚫': '1f6ab', '🔍': '1f50d', '🤣': '1f923', '🥚': '1f95a', '👖': '1f456', '🩲': '1fa72', '🪦': '1faa6', '🥓': '1f953', '🍰': '1f370', '🎞️': '1f39e-fe0f', '📖': '1f4d6', '🍓': '1f353', '💙': '1f499', '😬': '1f62c'}


def font(kind, size):
    f = {
        'bootzy': ('BootzyTM.ttf', None),
        'script': ('GreatVibes-Regular.ttf', None),
        'caption': ('PublicSans-Italic%5Bwght%5D.ttf', 'SemiBold Italic'),
        'caption_reg': ('PublicSans-Italic%5Bwght%5D.ttf', 'Italic'),
        'info': ('BeVietnamPro-Italic.ttf', None),
        'info_bold': ('BeVietnamPro-BoldItalic.ttf', None),
    }[kind]
    ft = ImageFont.truetype(str(FONTS / f[0]), size)
    if f[1]:
        ft.set_variation_by_name(f[1])
    return ft


def text(img, xy, s, f, fill, anchor='mm', shadow=10, shadow_alpha=170):
    """Draw text with a soft dark shadow so it reads on any footage."""
    if shadow:
        sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text(xy, s, font=f, fill=(0, 0, 0, shadow_alpha), anchor=anchor)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(shadow)))
    ImageDraw.Draw(img).text(xy, s, font=f, fill=fill, anchor=anchor)


EMOJI_HI = ROOT / 'assets' / 'emoji_ios_160'                      # same Apple set at 160px: crisp at callout sizes


def emoji(ch, size):
    hi = EMOJI_HI / f'{EMOJI_CODES[ch]}.png'
    if hi.exists() and (size > 64 or not (EMOJI / f'{EMOJI_CODES[ch]}.png').exists()):
        return Image.open(hi).convert('RGBA').resize((size, size), Image.LANCZOS)
    e = Image.open(EMOJI / f'{EMOJI_CODES[ch]}.png').convert('RGBA').resize((size, size), Image.LANCZOS)
    return e.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)) if size > 64 else e


def paste_emoji(img, ch, center, size, angle=0):
    e = emoji(ch, size)
    if angle:
        e = e.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(e, (int(center[0] - e.width / 2), int(center[1] - e.height / 2)))


def backdrop(frame, blur=18, dim=0.55):
    """Blurred, dimmed frame for title / info card backgrounds."""
    b = frame.convert('RGB').resize((W, H)).filter(ImageFilter.GaussianBlur(blur))
    return Image.blend(Image.new('RGB', (W, H), (0, 0, 0)), b, dim).convert('RGBA')


# ---------------------------------------------------------------------------
# Series title card: same layout + same wedding emojis for every episode
TAG_BG, TAG_FG = (200, 228, 252, 225), (35, 60, 110)
SERIES_EMOJIS = [('🤵', -0.36, -0.02, 105, -10), ('👰', 0.36, -0.02, 105, 10),   # (emoji, dx, dy, size, angle)
                 ('💐', -0.40, 0.16, 95, 12), ('🥂', 0.40, 0.17, 95, -12),     # dx/dy as fraction of W around centre
                 ('🤍', 0.38, -0.17, 70, 10)]


def tag(img, center, s, size=46, angle=0):
    """[ bracket label ] on a light-blue box."""
    f = font('caption_reg', size)
    w, h = int(f.getlength(s)) + int(size * 0.96), int(size * 1.65)
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(t)
    d.rectangle((0, 0, w, h), fill=TAG_BG)
    d.text((w / 2, h / 2), s, font=f, fill=TAG_FG, anchor='mm')
    if angle:
        t = t.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(t, (int(center[0] - t.width / 2), int(center[1] - t.height / 2)))


def series_title(im, ep_line, cy=H // 2, series='[ wedding series ]', parts=None, k=1):
    """Centred block: tag / absolutlee / i d(ring) / ep tag, plus the fixed wedding emojis.
    parts: optional set of names to draw only some pieces (for animation):
    dim, tag1, absolutlee, i, d, ring, tag2, emoji0..emoji4
    k: layout scale (1 = 1080x1920 canvas, 2 = 2160x3840 cover; cy is in canvas pixels)"""
    W, H = im.size
    on = lambda n: parts is None or n in parts
    if on('dim'):
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for y in range(H):
            gd.line((0, y, W, y), fill=(0, 0, 0, int(80 * max(0, 1 - abs(y - cy) / (520 * k)))))
        im.alpha_composite(g)
    d = ImageDraw.Draw(im)
    f1, f2 = font('bootzy', round(170 * k)), font('bootzy', round(290 * k))
    y1 = cy - 140 * k
    if on('absolutlee'):
        text(im, (W // 2, y1), 'absolutlee', f1, BUTTER, shadow=12 * k)
    a_t, a_b = d.textbbox((W // 2, y1), 'absolutlee', font=f1, anchor='mm')[1::2]
    d_top = d.textbbox((0, 0), 'd', font=f2, anchor='ls')[1]   # negative: ascender height above baseline
    y2 = a_b - d_top + 8 * k                        # baseline of "i do", almost touching "absolutlee"
    o_l, o_t, o_r, o_b = d.textbbox((0, 0), 'o', font=f2, anchor='ls')
    o_w, o_h = o_r - o_l, o_b - o_t
    w_i, w_d = f2.getlength('i'), f2.getlength('d')
    word_gap, o_gap = int(o_w * 0.35), int(o_w * 0.04)
    x = (W - (w_i + word_gap + w_d + o_gap + o_w)) / 2
    if on('i'):
        text(im, (x, y2), 'i', f2, 'white', anchor='ls', shadow=16 * k)
    if on('d'):
        text(im, (x + w_i + word_gap, y2), 'd', f2, 'white', anchor='ls', shadow=16 * k)
    ring = int(o_h * 1.3)
    if on('ring'):
        paste_emoji(im, '💍', (x + w_i + word_gap + w_d + o_gap + o_w / 2, y2 - o_h / 2 - ring * 0.12), ring, -6)
    if on('tag1'):
        tag(im, (W // 2, a_t - 60 * k), series, round(46 * k))
    if on('tag2'):
        tag(im, (W // 2, y2 + 80 * k), ep_line, round(46 * k))
    for i, (e, dx, dy, size, ang) in enumerate(SERIES_EMOJIS):
        if on(f'emoji{i}'):
            paste_emoji(im, e, (W // 2 + dx * 1080 * k, cy + dy * 1080 * k), round(size * k), ang)
    return im


TITLE_ORDER = ['tag1', 'absolutlee', 'i', 'd', 'ring', 'tag2', 'emoji0', 'emoji1', 'emoji2', 'emoji3', 'emoji4']


def series_title_parts(ep_line, cy=H // 2, series='[ wedding series ]'):
    """Return (dim_layer, [(name, sprite, centre), ...]) for line-by-line animation."""
    dim = series_title(Image.new('RGBA', (W, H), (0, 0, 0, 0)), ep_line, cy, series, {'dim'})
    out = []
    for n in TITLE_ORDER:
        layer = series_title(Image.new('RGBA', (W, H), (0, 0, 0, 0)), ep_line, cy, series, {n})
        bb = layer.getbbox()
        out.append((n, layer.crop(bb), ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)))
    return dim, out


def sticker(ch, size, outline=7):
    """Emoji with a white sticker outline + soft shadow so it pops on any footage."""
    e = emoji(ch, size)
    pad = outline + 16
    c = Image.new('RGBA', (size + 2 * pad, size + 2 * pad), (0, 0, 0, 0))
    c.paste(e, (pad, pad), e)
    a = c.split()[3].point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(outline * 2 + 1))
    out = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * 0.45))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (0, 0))
    white = Image.new('RGBA', c.size, (255, 255, 255, 0))
    white.putalpha(a.filter(ImageFilter.GaussianBlur(1)))
    out.alpha_composite(white)
    out.alpha_composite(c)
    return out


# ---------------------------------------------------------------------------
# absolutlee abroad title (matches the accommodations cover): butter "absolutlee",
# big white "abroad" with 🌍 as the o, blue tags top-right + left, 🇮🇩 ☀️ ✈️
ABROAD_ORDER = ['absolutlee', 'abr', 'globe', 'ad', 'tag1', 'tag2', 'flag', 'cloud', 'sun', 'plane']


def abroad_title(im, tag1, tag2, cy=H // 2, parts=None, k=1):
    """k: layout scale (1 = 1080x1920 canvas, 2 = native 2160x3840 for a high-res cover)."""
    on = lambda n: parts is None or n in parts
    Wk = W * k
    d = ImageDraw.Draw(im)
    f1 = font('bootzy', int(150 * k))
    big = 300 * k
    f2 = font('bootzy', big)
    o_l, o_t, o_r, o_b = d.textbbox((0, 0), 'o', font=f2, anchor='ls')
    w_abr, w_ad, o_w = f2.getlength('abr'), f2.getlength('ad'), o_r - o_l
    total = w_abr + o_w * 1.08 + w_ad
    if total > 880 * k:                            # keep "abroad" inside the frame
        f2 = font('bootzy', int(big * 880 * k / total))
    o_l, o_t, o_r, o_b = d.textbbox((0, 0), 'o', font=f2, anchor='ls')
    o_w, o_h = o_r - o_l, o_b - o_t
    gap = int(o_w * 0.04)
    w_abr, w_ad = f2.getlength('abr'), f2.getlength('ad')
    total = w_abr + gap + o_w + gap + w_ad
    y1 = cy * k - 120 * k
    if on('absolutlee'):
        text(im, (Wk // 2, y1), 'absolutlee', f1, BUTTER, shadow=12 * k)
    a_t, a_b = d.textbbox((Wk // 2, y1), 'absolutlee', font=f1, anchor='mm')[1::2]
    b_top = d.textbbox((0, 0), 'b', font=f2, anchor='ls')[1]
    y2 = a_b - b_top + 4 * k                        # baseline of "abroad", tucked under "absolutlee"
    x = (Wk - total) / 2
    if on('abr'):
        text(im, (x, y2), 'abr', f2, 'white', anchor='ls', shadow=16 * k)
    if on('globe'):
        paste_emoji(im, '🌍', (x + w_abr + gap + o_w / 2, y2 - o_h / 2), int(o_h * 1.25))
    if on('ad'):
        text(im, (x + w_abr + gap + o_w + gap, y2), 'ad', f2, 'white', anchor='ls', shadow=16 * k)
    if on('tag1'):
        tag(im, (Wk // 2 + 110 * k, a_t - 55 * k), tag1, 42 * k, -3)
    if on('tag2'):
        tag(im, (Wk // 2 - 160 * k, y2 + 75 * k), tag2, 42 * k, 0)
    if on('flag'):
        paste_emoji(im, '🇮🇩', (Wk // 2 - 350 * k, a_t - 25 * k), 90 * k, 6)
    if on('cloud'):
        paste_emoji(im, '☁️', (Wk // 2 - 258 * k, a_t - 82 * k), 70 * k, -4)
    if on('sun'):
        paste_emoji(im, '☀️', (Wk // 2 + 220 * k, y2 + 60 * k), 80 * k, 0)
    if on('plane'):
        paste_emoji(im, '✈️', (Wk // 2 + 330 * k, y2 + 110 * k), 90 * k, -8)
    return im


def abroad_title_parts(tag1, tag2, cy=H // 2):
    out = []
    for n in ABROAD_ORDER:
        layer = abroad_title(Image.new('RGBA', (W, H), (0, 0, 0, 0)), tag1, tag2, cy, {n})
        bb = layer.getbbox()
        out.append((n, layer.crop(bb), ((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2)))
    return out
