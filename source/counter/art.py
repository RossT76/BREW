from PIL import Image,ImageDraw,ImageFont,ImageFilter; import math,glob,numpy as np
OR=(0xC8,0x52,0x0F);LO=(0xDB,0x6A,0x1C);CR=(0xF4,0xE7,0xD0);BR=(0x2A,0x17,0x10);TAN=(0xD9,0xB4,0x8C)
import subprocess
P=[l.split(':')[0] for l in subprocess.run("fc-list | grep -i archivo",shell=True,capture_output=True,text=True).stdout.splitlines()]
BLK=next((p for p in P if 'ArchivoBlack' in p),P[0] if P else '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
F=lambda s:ImageFont.truetype(BLK,s); FB=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf',s)
al=Image.open('/home/claude/brew/custom_assets/brew_back_logo.png').convert('RGBA').crop((0,0,756,180)).split()[3]; al=al.crop(al.getbbox())
def word(im,cx,cy,w,c=BR):
    h=round(w*al.height/al.width); a=al.resize((w*2,h*2),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v:max(0,min(255,(v-128)*3+128))).resize((w,h),Image.LANCZOS); im.paste(Image.new('RGB',a.size,c),(round(cx-w/2),round(cy-h/2)),a)
def cup(im,cx,cy,w,body=OR,sleeve=TAN,lid=BR,steam=OR):
    s=4;sc=w*s/268; L=Image.new('RGBA',(w*s,round(500*sc)),(0,0,0,0)); d=ImageDraw.Draw(L); T=lambda p:[((x-237)*sc,(y-280)*sc) for x,y in p]
    for x0 in (313,371,429):
        for k in range(81):
            t=k/80; x,y=T([(x0+11*math.sin(t*2*math.pi),291+96*t)])[0]; r=8.5*sc; d.ellipse((x-r,y-r,x+r,y+r),fill=steam+(255,))
    d.polygon(T([(253,475),(489,475),(455,775),(287,775)]),fill=body+(255,)); d.polygon(T([(254,553),(488,553),(473,691),(269,691)]),fill=sleeve+(255,)); d.polygon(T([(271,409),(471,409),(483,445),(499,445),(505,475),(237,475),(243,445),(259,445)]),fill=lid+(255,))
    L=L.resize((L.width//s,L.height//s),Image.LANCZOS); im.paste(L.convert('RGB'),(round(cx-L.width/2),round(cy-L.height/2)),L.split()[3]); word(im,cx,round(cy-L.height/2+342*L.width/268),round(w*.6))
def rays(im,box,cx,cy,n=36):
    d=ImageDraw.Draw(im); x0,y0,x1,y1=box; d.rectangle(box,fill=OR); S=Image.new('L',(x1-x0,y1-y0),0); e=ImageDraw.Draw(S); R=4000
    for k in range(0,n,2):
        a,b=2*math.pi*k/n,2*math.pi*(k+1)/n; e.polygon([(cx-x0,cy-y0),(cx-x0+R*math.cos(a),cy-y0+R*math.sin(a)),(cx-x0+R*math.cos(b),cy-y0+R*math.sin(b))],fill=255)
    im.paste(LO,(x0,y0),S)
def tc(d,cx,cy,t,f,c): d.text((cx,cy),t,font=f,fill=c,anchor='mm')
W=2048; A=Image.new('RGB',(W,W),BR); d=ImageDraw.Draw(A)
# menu board 0..2048 x 0..1024 : 2.8 x 1.4 m
d.rectangle((0,0,2047,1023),fill=BR); d.rectangle((20,20,2027,1003),fill=CR); rays(A,(20,20,620,1003),320,560); d.ellipse((60,300,580,820),fill=CR); cup(A,320,560,220); word(A,320,170,430)
tc(d,1322,120,'MENU',F(120),OR); d.rectangle((700,205,1944,213),fill=BR)
for x,h,its in ((1010,'DRINKS',['Coffee','Tea','Water']),(1634,'FOOD',['Sandwich','Pastry','Noodle Pot'])):
    tc(d,x,300,h,F(74),BR)
    for k,t in enumerate(its): tc(d,x,440+k*130,t,FB(78),BR)
d.rectangle((1318,260,1324,770),fill=TAN); d.rectangle((700,830,1944,838),fill=BR); tc(d,1322,915,'Order here  •  Collect at PICK UP',FB(52),OR)
# end panel 0..900 x 1024..1758 : 1.3 x 1.06 m
rays(A,(0,1024,900,1758),450,1390); d.ellipse((190,1130,710,1650),fill=CR); cup(A,450,1390,235)
# front panel logo 924..2048 x 1024..1404 : flat orange
d.rectangle((900,1024,2047,1410),fill=OR); word(A,1474,1217,760)
# ORDER HERE, PICK UP 
for y,t in ((1430,'ORDER HERE'),(1600,'PICK UP')):
    pass
def lab(x0,y0,t): d.rectangle((x0,y0,x0+560,y0+150),fill=OR); d.rectangle((x0+10,y0+10,x0+550,y0+140),fill=CR); tc(d,x0+280,y0+75,t,F(70),BR)
lab(920,1440,'ORDER HERE'); lab(1484,1440,'PICK UP')
d.rectangle((1500,1700,1900,2000),fill=OR)   # plain orange, for the counter front
A.save('signs.png')
# light wood worktop, 1 m tile
rng=np.random.default_rng(4); n=512; y,x=np.mgrid[0:n,0:n]/n
def per(a,b,s): return np.sin(2*np.pi*(a*x+b*y)+s)
warp=.04*per(1,2,.3)+.02*per(2,3,1.1)+.012*per(3,7,2)
g=np.zeros((n,n))
for f,am in((7,.5),(17,.3),(41,.22),(83,.14)): g+=am*np.sin(2*np.pi*f*(y+warp)+rng.uniform(0,6))
nz=np.array(Image.fromarray((rng.random((n,n))*255).astype('uint8')).filter(ImageFilter.BoxBlur(1)).resize((n,n)))/255-.5
st=np.repeat(rng.random((n,16)),32,1)-.5
v=np.clip(.5+.22*g+.12*st+.1*nz,0,1)[...,None]; c0=np.array((0x9A,0x62,0x34));c1=np.array(TAN)
Image.fromarray((c0+(c1-c0)*v).astype('uint8')).save('wood.png')
a=Image.new('L',(W,W),255); a.paste(0,(900,1024,2048,1410)); m=Image.new('RGB',(W,W),(255,255,255)); word(m,1474,1217,760,(0,0,0)); a.paste(m.convert('L').point(lambda v:255-v).crop((900,1024,2048,1410)),(900,1024))
c2=A.copy(); ImageDraw.Draw(c2).rectangle((900,1024,2047,1410),fill=BR); c2.putalpha(a); c2.save('signs_rgba.png')
