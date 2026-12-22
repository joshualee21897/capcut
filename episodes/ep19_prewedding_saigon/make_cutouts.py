"""Background-removed full-body cutouts of the two looks for the receipt finale (bar look, Mustang look).

usage: python3 make_cutouts.py            -> /home/user/footage_w3/cutouts/{bar,car}.png (+ _preview.jpg)
"""
import os, subprocess, io
from PIL import Image
from rembg import remove, new_session

C, OUT = '/home/user/footage_w3/clips/', '/home/user/footage_w3/cutouts/'
SEG = {l.split()[0]: float(l.split()[1]) for l in open(os.path.join(os.path.dirname(__file__), 'segments.txt')) if l.strip()}
LOOKS = {'bar': ('4637', 1.2), 'car': ('4674', 1.0)}     # (clip, ORIGINAL-clip second): both standing, full body
os.makedirs(OUT, exist_ok=True)
sess = new_session('u2net_human_seg')
prev = []
for name, (n, t) in LOOKS.items():
    png = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t - SEG[n]), '-i', C + f'IMG_{n}.mp4', '-frames:v', '1',
                          '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, check=True).stdout
    im = Image.open(io.BytesIO(png)).convert('RGB')
    cut = remove(im, session=sess, post_process_mask=True)
    cut = cut.crop(cut.getbbox())
    cut.save(OUT + f'{name}.png')
    bg = Image.new('RGBA', cut.size, (90, 140, 90, 255))
    bg.alpha_composite(cut)
    prev.append(bg.convert('RGB').resize((int(cut.width * 500 / cut.height), 500)))
    print(name, cut.size)
sheet = Image.new('RGB', (sum(p.width for p in prev) + 20, 500), 'white')
x = 0
for p in prev:
    sheet.paste(p, (x, 0)); x += p.width + 20
sheet.save(OUT + '_preview.jpg')
