import math, random
random.seed(7)
W,H=1400,900
cx,cy=470,450
o=[]
a=o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
a('''<defs>
<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#f4ffd6" stop-opacity="0.95"/><stop offset="60%" stop-color="#dcffb0" stop-opacity="0.35"/><stop offset="100%" stop-color="#dcffb0" stop-opacity="0"/></radialGradient>
<radialGradient id="smi" cx="40%" cy="30%" r="80%"><stop offset="0%" stop-color="#f1fbe2"/><stop offset="55%" stop-color="#cfeab0"/><stop offset="100%" stop-color="#a9d483"/></radialGradient>
<radialGradient id="yog" cx="45%" cy="40%" r="65%"><stop offset="0%" stop-color="#ffffff"/><stop offset="100%" stop-color="#eeeae0"/></radialGradient>
<radialGradient id="grape" cx="35%" cy="30%" r="75%"><stop offset="0%" stop-color="#e9f7a8"/><stop offset="60%" stop-color="#b5d65a"/><stop offset="100%" stop-color="#86a933"/></radialGradient>
<radialGradient id="melon" cx="35%" cy="30%" r="75%"><stop offset="0%" stop-color="#f4ffd9"/><stop offset="100%" stop-color="#bfe08d"/></radialGradient>
<radialGradient id="bowl" cx="50%" cy="45%" r="60%"><stop offset="0%" stop-color="#f7f4ee"/><stop offset="100%" stop-color="#dcd6ca"/></radialGradient>
<filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#6b5d45" flood-opacity="0.28"/></filter>
<filter id="soft"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#5a4a30" flood-opacity="0.25"/></filter>
</defs>''')
a(f'<rect width="{W}" height="{H}" fill="#efe9df"/>')
# bowl
a(f'<circle cx="{cx}" cy="{cy}" r="345" fill="#b9d6d0" filter="url(#sh)"/>')
a(f'<circle cx="{cx}" cy="{cy}" r="345" fill="none" stroke="#a3c6bf" stroke-width="6"/>')
for _ in range(220):
    ang=random.random()*6.283; r=290+random.random()*52
    a(f'<circle cx="{cx+r*math.cos(ang):.1f}" cy="{cy+r*math.sin(ang):.1f}" r="{random.uniform(0.8,2.4):.1f}" fill="#5f7f78" opacity="{random.uniform(.3,.7):.2f}"/>')
a(f'<circle cx="{cx}" cy="{cy}" r="292" fill="url(#bowl)"/>')
# yogurt base (swoosh)
a(f'<path d="M{cx-235},{cy+10} C{cx-240},{cy-170} {cx-60},{cy-250} {cx+90},{cy-225} C{cx+250},{cy-190} {cx+260},{cy+40} {cx+215},{cy+150} C{cx+160},{cy+250} {cx-40},{cy+270} {cx-150},{cy+210} C{cx-225},{cy+165} {cx-232},{cy+90} {cx-235},{cy+10} Z" fill="url(#yog)" filter="url(#soft)"/>')
for i in range(14):
    y=cy-170+i*26; w=150+60*math.sin(i/3)
    a(f'<path d="M{cx-w},{y} q{w},{-8} {2*w},0" stroke="#e7e2d6" stroke-width="2" fill="none" opacity=".7"/>')

def granola(x,y,n,spread):
    for _ in range(n):
        gx=x+random.uniform(-spread,spread); gy=y+random.uniform(-spread*.6,spread*.6)
        pts=[]
        k=random.randint(5,7); rr=random.uniform(7,14)
        for j in range(k):
            t=j/k*6.283; rad=rr*random.uniform(.6,1.1)
            pts.append(f"{gx+rad*math.cos(t):.1f},{gy+rad*math.sin(t):.1f}")
        col=random.choice(["#a8743d","#8e5f2f","#b9864a","#6f8f3a","#7e9b45"])
        a(f'<polygon points="{" ".join(pts)}" fill="{col}" filter="url(#soft)"/>')
        if random.random()<.4:
            a(f'<ellipse cx="{gx+3:.1f}" cy="{gy-2:.1f}" rx="4" ry="2" fill="#e9d3a6" opacity=".8"/>')
def grape(x,y,r=22):
    a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#grape)" filter="url(#soft)"/><ellipse cx="{x-r*.35}" cy="{y-r*.4}" rx="{r*.28}" ry="{r*.16}" fill="#fff" opacity=".7"/>')
def melon(x,y,r=17):
    a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#melon)" filter="url(#soft)"/><circle cx="{x-r*.3}" cy="{y-r*.35}" r="{r*.2}" fill="#fff" opacity=".7"/>')
def kiwi(x,y,r=38):
    a(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#7a5a3a" filter="url(#soft)"/><circle cx="{x}" cy="{y}" r="{r-3}" fill="#8cc63f"/><circle cx="{x}" cy="{y}" r="{r*.6}" fill="#a9d65c"/><ellipse cx="{x}" cy="{y}" rx="{r*.28}" ry="{r*.2}" fill="#f2f5d8"/>')
    for j in range(14):
        t=j/14*6.283
        a(f'<ellipse cx="{x+r*.42*math.cos(t):.1f}" cy="{y+r*.42*math.sin(t):.1f}" rx="2.4" ry="1.4" transform="rotate({math.degrees(t):.0f} {x+r*.42*math.cos(t):.1f} {y+r*.42*math.sin(t):.1f})" fill="#2b2418"/>')
def star(x,y,r=14,col="#fbf6e6"):
    pts=[]
    for j in range(10):
        t=-math.pi/2+j*math.pi/5; rad=r if j%2==0 else r*.45
        pts.append(f"{x+rad*math.cos(t):.1f},{y+rad*math.sin(t):.1f}")
    a(f'<polygon points="{" ".join(pts)}" fill="{col}" stroke="#e8dcb8" stroke-width="1.5" stroke-linejoin="round" filter="url(#soft)"/>')
def leaf(x,y,rot):
    a(f'<g transform="translate({x},{y}) rotate({rot})"><path d="M0,0 C10,-14 30,-14 40,0 C30,14 10,14 0,0 Z" fill="#5fae5a"/><path d="M2,0 L36,0" stroke="#3f8a3d" stroke-width="1.5"/></g>')
def coconut(x,y):
    for _ in range(6):
        gx=x+random.uniform(-25,25); gy=y+random.uniform(-15,15)
        a(f'<rect x="{gx:.1f}" y="{gy:.1f}" width="{random.uniform(8,14):.1f}" height="4" rx="2" fill="#fffdf6" stroke="#e6dfcf" stroke-width="1" transform="rotate({random.randint(0,180)} {gx:.1f} {gy:.1f})"/>')

# rim toppings: granola arc lower-left, fruits around
granola(cx-170,cy+150,28,55)
granola(cx+195,cy-120,16,35)
kiwi(cx+190,cy+60); kiwi(cx+150,cy+140,34)
for (dx,dy) in [(-215,-40),(-195,10),(-225,40),(-170,-120)]:
    grape(cx+dx,cy+dy)
for (dx,dy) in [(60,195),(95,215),(30,225),(-60,230)]:
    melon(cx+dx,cy+dy)
grape(cx+225,cy-30,20); grape(cx+120,cy-220,19)
coconut(cx-90,cy-195); coconut(cx+215,cy+0)
for (dx,dy,r) in [(-120,-160,13),(160,-180,15),(-235,95,12),(5,190,13),(215,-70,12),(-40,-215,11)]:
    star(cx+dx,cy+dy,r)
leaf(cx+130,cy-200,-30); leaf(cx-150,cy+90,150)
# chia "night sky" dots
for _ in range(40):
    a(f'<circle cx="{cx+random.uniform(-120,140):.1f}" cy="{cy+random.uniform(130,180):.1f}" r="1.6" fill="#3a3a3a" opacity=".55"/>')

# main Smiski (hugging knees) — glow halo
sx,sy=cx-5,cy-20
a(f'<circle cx="{sx}" cy="{sy}" r="190" fill="url(#glow)"/>')
a(f'<g filter="url(#soft)">')
# body/knees
a(f'<path d="M{sx-62},{sy+40} C{sx-80},{sy+120} {sx-45},{sy+150} {sx},{sy+150} C{sx+45},{sy+150} {sx+80},{sy+120} {sx+62},{sy+40} Z" fill="url(#smi)"/>')
# knees
a(f'<ellipse cx="{sx-26}" cy="{sy+92}" rx="30" ry="36" fill="url(#smi)" stroke="#b7d996" stroke-width="2"/>')
a(f'<ellipse cx="{sx+26}" cy="{sy+92}" rx="30" ry="36" fill="url(#smi)" stroke="#b7d996" stroke-width="2"/>')
# feet
a(f'<ellipse cx="{sx-30}" cy="{sy+150}" rx="22" ry="12" fill="url(#smi)" stroke="#b7d996" stroke-width="2"/>')
a(f'<ellipse cx="{sx+30}" cy="{sy+150}" rx="22" ry="12" fill="url(#smi)" stroke="#b7d996" stroke-width="2"/>')
# arms wrapping knees
a(f'<path d="M{sx-66},{sy+50} C{sx-70},{sy+100} {sx-20},{sy+112} {sx+4},{sy+100}" stroke="#b7d996" stroke-width="16" stroke-linecap="round" fill="none"/>')
a(f'<path d="M{sx-66},{sy+50} C{sx-70},{sy+100} {sx-20},{sy+112} {sx+4},{sy+100}" stroke="#d6efbd" stroke-width="12" stroke-linecap="round" fill="none"/>')
a(f'<path d="M{sx+66},{sy+50} C{sx+70},{sy+100} {sx+20},{sy+112} {sx-4},{sy+100}" stroke="#b7d996" stroke-width="16" stroke-linecap="round" fill="none"/>')
a(f'<path d="M{sx+66},{sy+50} C{sx+70},{sy+100} {sx+20},{sy+112} {sx-4},{sy+100}" stroke="#d6efbd" stroke-width="12" stroke-linecap="round" fill="none"/>')
# head (big, slightly bean-shaped, faceless)
a(f'<path d="M{sx},{sy-110} C{sx+70},{sy-112} {sx+92},{sy-55} {sx+84},{sy-5} C{sx+76},{sy+40} {sx+40},{sy+58} {sx},{sy+58} C{sx-40},{sy+58} {sx-76},{sy+40} {sx-84},{sy-5} C{sx-92},{sy-55} {sx-70},{sy-112} {sx},{sy-110} Z" fill="url(#smi)" stroke="#b7d996" stroke-width="2.5"/>')
a(f'<ellipse cx="{sx-30}" cy="{sy-72}" rx="24" ry="13" fill="#fff" opacity=".55" transform="rotate(-20 {sx-30} {sy-72})"/>')
# original face: dot eyes, blush, tiny smile (chia + strawberry powder)
a(f'<ellipse cx="{sx-28}" cy="{sy-8}" rx="6" ry="8" fill="#2f2a22"/><ellipse cx="{sx+28}" cy="{sy-8}" rx="6" ry="8" fill="#2f2a22"/>')
a(f'<circle cx="{sx-26}" cy="{sy-11}" r="2" fill="#fff"/><circle cx="{sx+30}" cy="{sy-11}" r="2" fill="#fff"/>')
a(f'<ellipse cx="{sx-48}" cy="{sy+12}" rx="13" ry="7" fill="#f6a9b0" opacity=".75"/><ellipse cx="{sx+48}" cy="{sy+12}" rx="13" ry="7" fill="#f6a9b0" opacity=".75"/>')
a(f'<path d="M{sx-8},{sy+14} q8,8 16,0" stroke="#2f2a22" stroke-width="3" fill="none" stroke-linecap="round"/>')
# sprout on head (mint leaves)
a(f'<path d="M{sx},{sy-108} C{sx-2},{sy-125} {sx+2},{sy-135} {sx+4},{sy-142}" stroke="#4f9a4b" stroke-width="4" fill="none" stroke-linecap="round"/>')
a(f'<path d="M{sx+3},{sy-138} C{sx-14},{sy-160} {sx-42},{sy-156} {sx-48},{sy-142} C{sx-32},{sy-128} {sx-10},{sy-128} {sx+3},{sy-138} Z" fill="#6cbf5f" stroke="#4f9a4b" stroke-width="2"/>')
a(f'<path d="M{sx+5},{sy-138} C{sx+18},{sy-162} {sx+46},{sy-160} {sx+52},{sy-146} C{sx+36},{sy-130} {sx+16},{sy-128} {sx+5},{sy-138} Z" fill="#7fcc6e" stroke="#4f9a4b" stroke-width="2"/>')
# piped texture lines
for i in range(5):
    a(f'<path d="M{sx-50+i*6},{sy-40+i*18} q{50-i*6},-10 {100-i*12},0" stroke="#c3e2a3" stroke-width="1.5" fill="none" opacity=".6"/>')
a('</g>')

# peeking mini Smiski behind granola (upper right)
px,py=cx+150,cy-75
a(f'<circle cx="{px}" cy="{py}" r="70" fill="url(#glow)"/>')
a(f'<g filter="url(#soft)"><path d="M{px},{py-48} C{px+32},{py-50} {px+42},{py-24} {px+38},{py} L{px-38},{py} C{px-42},{py-24} {px-32},{py-50} {px},{py-48} Z" fill="url(#smi)" stroke="#b7d996" stroke-width="2"/>')
a(f'<ellipse cx="{px-22}" cy="{py+2}" rx="11" ry="8" fill="url(#smi)" stroke="#b7d996" stroke-width="2"/><ellipse cx="{px+22}" cy="{py+2}" rx="11" ry="8" fill="url(#smi)" stroke="#b7d996" stroke-width="2"/>')
a(f'<ellipse cx="{px-12}" cy="{py-32}" rx="10" ry="5" fill="#fff" opacity=".55" transform="rotate(-20 {px-12} {py-32})"/>')
a(f'<circle cx="{px-12}" cy="{py-18}" r="3.5" fill="#2f2a22"/><circle cx="{px+12}" cy="{py-18}" r="3.5" fill="#2f2a22"/><ellipse cx="{px-22}" cy="{py-8}" rx="6" ry="3.5" fill="#f6a9b0" opacity=".75"/><ellipse cx="{px+22}" cy="{py-8}" rx="6" ry="3.5" fill="#f6a9b0" opacity=".75"/>')
a(f'<path d="M{px},{py-47} q2,-10 6,-14" stroke="#4f9a4b" stroke-width="3" fill="none"/><path d="M{px+5},{py-60} c-8,-10 -22,-8 -24,-1 c8,7 18,6 24,1 Z" fill="#6cbf5f"/><path d="M{px+6},{py-60} c6,-11 20,-10 22,-3 c-7,7 -16,7 -22,3 Z" fill="#7fcc6e"/></g>')
granola(px,py+22,12,38)

# ---- menu card ----
mx=880
a(f'<rect x="{mx-30}" y="60" width="500" height="800" rx="28" fill="#fbf8f2" stroke="#e2d9c7" stroke-width="2"/>')
F='font-family="Georgia, serif"'; S='font-family="Helvetica, Arial, sans-serif"'
a(f'<text x="{mx}" y="135" {S} font-size="15" letter-spacing="4" fill="#8aa86a">SERIES 01 · GLOW SPROUTS</text>')
a(f'<text x="{mx}" y="190" {F} font-size="44" fill="#3d4a33">Glow Garden</text>')
a(f'<text x="{mx}" y="235" {F} font-size="44" fill="#3d4a33" font-style="italic">Bowl</text>')
a(f'<text x="{mx}" y="272" {S} font-size="17" fill="#7a7466">A shy glow sprout hugging its knees in a</text>')
a(f'<text x="{mx}" y="296" {S} font-size="17" fill="#7a7466">garden of green fruit &amp; matcha crunch</text>')
items=[("#cfeab0","Matcha dry-yogurt sprout","Yogurt + matcha; chia eyes, berry blush"),
("#ffffff","Dry yogurt base","Strained Greek yogurt + honey"),
("#b5d65a","Shine Muscat grapes","Whole, chilled"),
("#8cc63f","Kiwi slices","Green &amp; gold"),
("#d9efb5","Honeydew pearls","Melon-baller scoops"),
("#8e5f2f","Matcha pistachio granola","House-baked clusters"),
("#fbf6e6","White chocolate stars","Or banana stars"),
("#fffdf6","Toasted coconut flakes","Light &amp; crunchy"),
("#3a3a3a","Chia seeds","The night sky"),
("#5fae5a","Fresh mint","To finish")]
y=350
for col,n,d in items:
    a(f'<circle cx="{mx+10}" cy="{y-6}" r="10" fill="{col}" stroke="#cfc6b2" stroke-width="1.5"/>')
    a(f'<text x="{mx+34}" y="{y}" {S} font-size="19" fill="#3d4a33" font-weight="bold">{n}</text>')
    if d: a(f'<text x="{mx+34}" y="{y+21}" {S} font-size="14.5" fill="#8b8576">{d}</text>')
    y+=46
a(f'<line x1="{mx}" y1="{y}" x2="{mx+440}" y2="{y}" stroke="#e2d9c7" stroke-width="1.5"/>')
a(f'<text x="{mx}" y="{y+34}" {S} font-size="15" fill="#8aa86a" letter-spacing="2">ADD-ON: “GLOW” DRIZZLE (HONEY + YUZU)</text>')
a('</svg>')
open('bowl.svg','w').write("\n".join(o))
