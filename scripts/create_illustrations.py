"""Create original, clearly illustrative destination artwork (not photographs). Requires Pillow."""
from PIL import Image,ImageDraw
from pathlib import Path
import math,random
OUT=Path(__file__).resolve().parent.parent/'images'; OUT.mkdir(exist_ok=True)
W,H=1600,900
scenes=[('antalya','coast','#88bac3','#e5cf9e','#125c65','#456b52'),('sharm-el-sheikh','desert','#89c6dc','#f4d6a3','#0d8794','#b27649'),('nafplio','coast','#a6cbd3','#f4dfbe','#427d8a','#6a8361'),('lisbon','city','#89b6c3','#f5d2a0','#458696','#a96e50'),('paris','city','#aab8cc','#f6d8c2','#5c8085','#7b6278'),('rome','city','#b6c7b7','#f0cba1','#6f9691','#a37352'),('cappadocia','desert','#b6c8d6','#f6d0ab','#e5b482','#946f58'),('tokyo','city','#a5b4ce','#f3c7c9','#527984','#5b6282'),('dubai','city','#90baca','#f5d6a2','#5d9498','#b2875b'),('rio-de-janeiro','coast','#80c9d1','#f1e3b0','#16838b','#426d5b')]
def rgb(s):return tuple(bytes.fromhex(s[1:]))
def blend(a,b,t):return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
for n,(name,kind,top,bottom,sea,hill) in enumerate(scenes):
 r=random.Random(120+n); a,b,c,d=map(rgb,[top,bottom,sea,hill]); im=Image.new('RGB',(W,H)); p=ImageDraw.Draw(im)
 for y in range(H):p.line((0,y,W,y),fill=blend(a,b,min(1,y/(H*.7))))
 sunx=1200 if n%2==0 else 1090; suny=180+n%3*35;p.ellipse((sunx-84,suny-84,sunx+84,suny+84),fill=blend(b,(255,245,217),.8))
 for j in range(4):
  base=470+j*55;points=[(-20,H),(-20,base)];
  for x in range(0,W+100,100):
   y=base+55*math.sin(x/200+n+j)+r.randint(-80,40)-j*14;points.append((x,y))
  points.extend([(W+100,H)]);p.polygon(points,fill=blend(d,b,.53-j*.125))
 if kind=='coast' or name in ('lisbon','dubai'):
  p.rectangle((0,580,W,H),fill=c)
  for k in range(100):
   y=r.randrange(610,H);x=r.randrange(0,W);l=r.randrange(30,160);p.line((x,y,min(W,x+l),y),fill=blend(c,(255,255,220),r.uniform(.06,.22)),width=r.choice([2,3,4]))
  p.polygon([(0,770),(270,690),(460,722),(640,820),(900,900),(0,900)],fill=blend(d,b,.7));p.polygon([(0,760),(225,676),(340,696),(450,720),(230,790),(0,855)],fill=d)
 elif kind=='desert':
  for j in range(3):
   base=630+j*110;pts=[(0,H),(0,base)]+[(x,base+int(45*math.sin(x/(160+j*60)+n+j))) for x in range(0,W+1,40)]+[(W,H)];p.polygon(pts,fill=blend(d,b,.58-j*.12))
 if kind=='city':
  for j in range(2):
   base=630+j*85; x=-20
   while x<W:
    wid=r.randint(50,115);ht=r.randint(60,200)+(65 if j==0 else 0);y=base-ht;col=blend(d,b,r.uniform(.18,.65));p.rectangle((x,y,x+wid,base),fill=col);p.polygon([(x-5,y),(x+wid//2,y-r.randint(12,45)),(x+wid+5,y)],fill=blend(d,c,.25));
    for wy in range(y+20,base-15,33):
     for wx in range(x+12,x+wid-12,25):p.rectangle((wx,wy,wx+9,wy+13),fill=blend(col,(39,65,65),.55))
    x+=wid+r.randint(5,19)
  p.rectangle((0,715,W,H),fill=blend(c,d,.4));
  for j in range(12):p.line((0,735+j*15,W,735+j*15),fill=blend(c,b,.10),width=2)
 if name=='cappadocia':
  for x,y,sc in [(850,230,1),(1190,330,.65),(1400,180,.5)]:
   w=int(85*sc);h=int(105*sc);p.ellipse((x-w,y-h,x+w,y+h),fill=(185,103,70));p.ellipse((x-w*.45,y-h,x+w*.45,y+h),fill=(241,184,104));p.line((x-w*.4,y+h*.6,x-13,y+h+22),fill=d,width=3);p.line((x+w*.4,y+h*.6,x+13,y+h+22),fill=d,width=3);p.rectangle((x-16,y+h+20,x+16,y+h+39),fill=d)
 # Small graphic travel route and paper texture (no claim of geographic accuracy).
 for x,y in [(130,160),(220,130),(300,152)]:p.arc((x-23,y-8,x+23,y+14),180,340,fill=blend(a,(255,255,255),.8),width=3)
 for _ in range(2500):
  x=r.randrange(W);y=r.randrange(H);color=im.getpixel((x,y));p.point((x,y),fill=blend(color,(255,255,245),.08))
 im.save(OUT/f'art-{name}.webp',quality=88,method=6);im.resize((640,360),Image.Resampling.LANCZOS).save(OUT/f'art-{name}-640.webp',quality=86,method=6)
print('20 WebP files created')
