import sys
from PIL import Image, ImageChops, ImageFilter
from rembg import remove,new_session
S='/tmp/claude-0/s/806489627741/scratchpad/vn/'
k,box=sys.argv[1],[float(v) for v in sys.argv[2].split(',')]
im=Image.open(f'/home/user/footage_w5/photos/DUY0{k}.jpg').convert('RGB'); W,H=im.size
b=(int(box[0]*W),int(box[1]*H),int(box[2]*W),int(box[3]*H)); c=im.crop(b); c.thumbnail((2000,3000))
br=c.point(lambda v:int(255*(v/255)**.55)); ms=[]
for m in ('u2net_human_seg','isnet-general-use'):
    s=new_session(m); a=remove(br,session=s,only_mask=True); a2=remove(c,session=s,only_mask=True); ms+= [a,a2]
for n,m in zip(('ub','u','ib','i'),ms): m.save(S+f'cut/t{k}_{n}.png')
c.save(S+f'cut/t{k}.jpg',quality=95); print(k,c.size,b)
