# Adds the BREW logo patches to the robot vest. Run next to m.py. Needs, in j/ (WolvenKit "convert serialize" output):
# the vest mesh from an archive BEFORE the logo was added (1.0.7), and cafe texture glow_d.xbm as a template.
# Change the brew_back_logo.png path below to custom_assets/. Then "convert deserialize" new/ and pack.
from m import *; from PIL import Image,ImageDraw,ImageFilter; import io,struct,copy
from scipy.spatial import cKDTree
BR=(0x2A,0x17,0x10);CR=(0xF4,0xE7,0xD0);TAN=(0xD9,0xB4,0x8C)
W,Hh=1024,2048
# regions in metres: centre x=0, width .26; texture px/m
PX=W/.26
FR=dict(z0=1.325,h=.13,y0=0); BK=dict(z0=1.12,h=.36,y0=600)   # y0 = texture row of region top
src=Image.open('/mnt/user-data/uploads/Mods/Cyberpunk 2077/BREW/custom_assets/brew_back_logo.png').convert('RGBA').crop((0,0,756,180))
al=src.split()[3]; bb=al.getbbox(); al=al.crop(bb)
def word(wm):
    w=round(wm*PX); s=4; h=round(w*al.height/al.width)
    a=al.resize((w*s,h*s),Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)).point(lambda v:max(0,min(255,int((v-128)*4+128)))).resize((w,h),Image.LANCZOS)
    return a
col=Image.new('RGB',(W,Hh),BR); alpha=Image.new('L',(W,Hh),0)
def put(a,cx,top,c=BR):
    x=round(cx-a.width/2); alpha.paste(a,(x,top),a); col.paste(Image.new('RGB',a.size,c),(x,top),a.point(lambda v:255 if v else 0))
a=word(.175); put(a,W/2,FR['y0']+round((FR['h']*PX-a.height)/2)); wf=(a.width/PX,a.height/PX)
a=word(.19); put(a,W/2,BK['y0']+round(.075*PX)); wb=(a.width/PX,a.height/PX)
# cup, drawn 4x
S4=4; cw=round(.095*PX); ch=round(cw*1.87); L=Image.new('RGBA',(cw*S4,ch*S4),(0,0,0,0)); dr=ImageDraw.Draw(L)
def T(p): return [(( x-237)/268*cw*S4,(y-277)/ (268*1.5)*0.8*ch*S4*1.0) for x,y in p]
sc=cw*S4/268
def T(p): return [((x-237)*sc,(y-280)*sc) for x,y in p]
dr=ImageDraw.Draw(L)
import math
for cx in (313,371,429):
    pts=[]
    for k in range(61):
        t=k/60; pts.append((cx+11*math.sin(t*2*math.pi)*1.0,291+96*t))
    for x,y in T(pts): r=9*sc; dr.ellipse((x-r,y-r,x+r,y+r),fill=CR+(255,))
dr.polygon(T([(253,475),(489,475),(455,775),(287,775)]),fill=CR+(255,))
dr.polygon(T([(254,553),(488,553),(473,691),(269,691)]),fill=TAN+(255,))
dr.polygon(T([(271,409),(471,409),(483,445),(499,445),(505,475),(237,475),(243,445),(259,445)]),fill=BR+(255,))
L=L.crop((0,0,cw*S4,round(500*sc))); cup=L.resize((L.width//S4,L.height//S4),Image.LANCZOS)
cx0=round(W/2-cup.width/2); cy0=BK['y0']+round(.075*PX)+round(wb[1]*PX)+round(.02*PX)
A=cup.split()[3]; big=Image.new('RGB',cup.size,CR); big.paste(cup.convert('RGB'),(0,0),A.point(lambda v:255 if v>200 else 0)); 
col.paste(big,(cx0,cy0),A.point(lambda v:255 if v else 0)); alpha.paste(A,(cx0,cy0),A)
art=Image.merge('RGBA',(*col.split(),alpha)); art.save('robot_logo.png')
# texture
def dds_mips(im):
    im=im.transpose(Image.FLIP_TOP_BOTTOM); out=[]; w,h=im.size
    while min(w,h)>=8:
        f=io.BytesIO(); im.resize((w,h),Image.BOX).save(f,'DDS',pixel_format='DXT5'); d=f.getvalue()[128:]; assert len(d)==w*h,(len(d),w,h); out.append((w,h,d)); w//=2;h//=2
    return out
mips=dds_mips(art); t=json.load(open('j/glow_d.xbm.json')); r=t['Data']['RootChunk']; r['width'],r['height']=W,Hh; r['setup']['compression']='TCM_DXTAlpha'
b=r['renderTextureResource']['renderResourceBlobPC']['Data']; hh=b['header']; hh['sizeInfo'].update(width=W,height=Hh); M=[];o=0;tpl=hh['mipMapInfo'][0]
for w,h2,dd in mips:
    x=copy.deepcopy(tpl); x['layout'].update(rowPitch=w*4,slicePitch=w*h2); x['placement'].update(offset=o,size=w*h2); o+=w*h2; M.append(x)
hh['mipMapInfo']=M; hh['textureInfo'].update(dataAlignment=16,mipCount=len(M),sliceSize=o,textureDataSize=o); b['textureData']['Bytes']=base64.b64encode(b''.join(x[2] for x in mips)).decode()
import os; os.makedirs('new/brew/robots',exist_ok=True); json.dump(t,open('new/brew/robots/brew_robot_logo_d.xbm.json','w'))
# mesh
D,d,h,buf,S,O,C=open_mesh()
def patch(c,R,sg):
    P,N,T=c['P'],c['N'],c['i']; m=sg*N[T].mean(1)[:,1]>.2; T=T[m]; tz=P[T][:,:,2]; tx=np.abs(P[T][:,:,0])
    lw,lh,ztop=(.18,.05,R['z0']+R['h']/2+.025) if sg>0 else (.2,.235,R['z0']+R['h']-.07)
    k=(tz.max(1)>ztop-lh)&(tz.min(1)<ztop)&(tx.min(1)<lw/2); T=T[k]
    ce=P[T].mean(1); tree=cKDTree(ce[:,[0,2]]); keep=[not any(sg*ce[j][1]>sg*ce[i][1]+.002 for j in tree.query_ball_point(ce[i][[0,2]],.006)) for i in range(len(T))]
    print('inner layer dropped',len(T)-sum(keep)); T=T[np.array(keep)]
    v,inv=np.unique(T,return_inverse=True); T2=inv.reshape(-1,3); s=[x[v].copy() for x in c['s']]
    Pn=P[v]+N[v]*.0012; q=np.clip(np.round((Pn-O)/S*32767),-32767,32767).astype('<i2'); s[0][:,:6]=q.view(np.uint8).reshape(-1,6)
    u=.5-sg*Pn[:,0]*PX/W; row=R['y0']+(R['z0']+R['h']-Pn[:,2])*PX; vv=1-row/Hh
    s[1][:]=np.stack([u,vv],1).astype('<f2').view(np.uint8).reshape(-1,4)
    px=P[T][:,:,[0,2]]; e=px[:,1]-px[:,0]; f=px[:,2]-px[:,0]; ar=abs(e[:,0]*f[:,1]-e[:,1]*f[:,0]).sum()/2
    print('front' if sg>0 else 'back','tris',len(T),'proj area',ar.round(4),'x',Pn[:,0].min().round(3),Pn[:,0].max().round(3),'z',Pn[:,2].min().round(3),Pn[:,2].max().round(3),'rows',row.min().round(),row.max().round(),'u',u.min().round(3),u.max().round(3))
    return s,T2
def al16(b): return b+b'\0'*(-len(b)%16)
vb=al16(buf[:h['vertexBufferSize']]); ib=buf[h['indexBufferOffset']:h['indexBufferOffset']+h['indexBufferSize']]; assert h['indexBufferOffset']+h['indexBufferSize']==len(buf)
prev=[]
for src_k,dst in ((0,4),(5,9)):
    f,ft=patch(C[src_k],FR,1); g,gt=patch(C[src_k],BK,-1); n=len(f[0]); s=[np.concatenate([a,b2]) for a,b2 in zip(f,g)]; T=np.concatenate([ft,gt+n])
    c=h['renderChunkInfos'][dst]; 
    assert c['chunkVertices']['vertexLayout']['slotStrides']==h['renderChunkInfos'][src_k]['chunkVertices']['vertexLayout']['slotStrides']
    offs=[]
    for x in s: offs.append(len(vb)); vb=al16(vb+x.tobytes())
    c['chunkVertices']['byteOffsets']['Elements'][:4]=offs; ib=ib+b'\0'*(-len(ib)%4); c['chunkIndices']['teOffset']=len(ib); ib+=T.astype('<u2').tobytes(); c['numVertices']=len(s[0]); c['numIndices']=T.size
h['vertexBufferSize']=len(vb); h['indexBufferOffset']=len(vb); h['indexBufferSize']=len(ib); d['renderResourceBlob']['Data']['renderBuffer']['Bytes']=base64.b64encode(vb+ib).decode()
mt=[e['index'] for e in d['materialEntries'] if e['name']['$value']=='dec_brand'][0]; m=d['localMaterialBuffer']['materials'][mt]
cn=lambda p:{'DepotPath':{'$type':'ResourcePath','$storage':'string','$value':p},'Flags':'Default'}
m['values']=[{'$type':'rRef:ITexture','DiffuseTexture':cn('brew\\robots\\brew_robot_logo_d.xbm')},{'$type':'Color','DiffuseColor':{'$type':'Color','Alpha':255,'Blue':255,'Green':255,'Red':255}},{'$type':'Float','DiffuseAlpha':1.0},{'$type':'Float','NormalAlpha':0.0},{'$type':'rRef:ITexture','RoughnessTexture':cn('engine\\textures\\editor\\white.xbm')},{'$type':'Float','RoughnessScale':0.6},{'$type':'rRef:ITexture','MetalnessTexture':cn('engine\\textures\\editor\\black.xbm')}]
json.dump(D,open('new/brew/robots/t1_028_ma_tank__brew.mesh.json','w'))
