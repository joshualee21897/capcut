"""Sample of the movie-style subtitles (monospace, box, word fade-in) on the bridal-party talking clip."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'tools'))
os.environ.setdefault('EDIT_LOOK', 'none')
from editor import *          # noqa
from film_subs import film_subtitles, letterbox

SRC = '/home/user/footage_ep3/new/IMG_9662.MOV'
A, B = 2.9, 17.6
LB = os.environ.get('LB', '1') == '1'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'renders/sample_film_subs.mp4'
segs = json.load(open('/home/user/footage_ep3/new/talk62_words.json'))
words = [dict(w=w['w'], s=w['s'] - A, e=w['e'] - A) for sg in segs for w in sg['words'] if A <= w['s'] < B - 0.1]
dur = B - A
shots = [Shot(SRC, dur, A, zoom=(1.0, 1.0))]
top = []
if LB:
    top.append(letterbox(0, dur))
top += film_subtitles(words, y=1205 if LB else 1330)
og = [(SRC, A, dur, 0, 1.4, VOICE_FOCUS + ',loudnorm=I=-16')]
render(shots, top, [], og, OUT, total=dur)
print('wrote', OUT)
