"""Cut the IMG_1787 segment (4.8 s + 7.8 s) with Charis's underwear hidden under a grey/white mosaic.

The box follows hand-placed keyframes (original-clip seconds, centre x/y in the 1080x1920 frame). The mosaic is
desaturated and lifted toward light grey, so it reads as a neutral blur patch instead of showing the colours.

usage: python3 pixelate_1787.py /path/to/IMG_1787.MOV /home/user/footage_kid6h/clips/IMG_1787.mp4
"""
import subprocess, sys

SS, DUR = 4.8, 7.8
KEYS = [(9.9, 365, 950), (10.5, 370, 970), (11.0, 355, 1035), (11.5, 510, 1040), (12.0, 520, 1105), (12.6, 520, 1110)]
BW, BH, BLOCK = 260, 220, 20                     # box size, mosaic block size (px)


def expr(i):
    """Piecewise-linear ffmpeg expression over segment time t for coordinate i (1 = x, 2 = y)."""
    k = [(t - SS, x, y) for t, x, y in KEYS]
    e = f'{k[-1][i]}'
    for (t0, *a), (t1, *b) in reversed(list(zip(k, k[1:]))):
        e = f'if(lt(t,{t1:.2f}),{a[i - 1]}+({b[i - 1]}-{a[i - 1]})*(t-{t0:.2f})/{t1 - t0:.2f},{e})'
    return e


src, out = sys.argv[1], sys.argv[2]
x, y, t0 = f'({expr(1)})-{BW}/2', f'({expr(2)})-{BH}/2', KEYS[0][0] - SS
fc = (f"[0:v]scale=1080:1920,split[a][b];"
      f"[b]crop=w={BW}:h={BH}:x='{x}':y='{y}',hue=s=0,eq=brightness=0.10:contrast=0.55,"
      f"scale={BW // BLOCK}:{BH // BLOCK},scale={BW}:{BH}:flags=neighbor[p];"
      f"[a][p]overlay=x='{x}':y='{y}':enable='gte(t,{t0:.2f})'[v]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(SS), '-t', str(DUR), '-i', src, '-filter_complex', fc,
                '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '19', '-preset', 'veryfast', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
print('wrote', out)
