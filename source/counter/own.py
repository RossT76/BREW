# own BREW meshes: lists of quads (TL,TR,BR,BL seen from the front) + atlas rect
import numpy as np,json,base64,copy
H=2048.; BRN=(1000,1700,1400,2000); CRM=(640,400,690,700)
def quad(tl,tr,br,bl,r): return (np.array([tl,tr,br,bl],float),r)
def box(lo,hi,front=None,back=None,oth=BRN,topr=None):
    x0,y0,z0=lo;x1,y1,z1=hi; q=[]
    q.append(quad((x1,y1,z1),(x0,y1,z1),(x0,y1,z0),(x1,y1,z0),front or oth))  # +y, viewer's left is +x
    q.append(quad((x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0),back or oth))
    q.append(quad((x0,y1,z1),(x0,y0,z1),(x0,y0,z0),(x0,y1,z0),oth)); q.append(quad((x1,y0,z1),(x1,y1,z1),(x1,y1,z0),(x1,y0,z0),oth))
    q.append(quad((x1,y0,z1),(x0,y0,z1),(x0,y1,z1),(x1,y1,z1),topr or oth)); q.append(quad((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),oth)); return q
def label(r): w=.73;h=.195; return box((-w/2,-.012,.30),(w/2,.012,.30+h),r,r)+box((-.27,-.01,0),(-.25,.01,.30))+box((.25,-.01,0),(.27,.01,.30))+box((-.3,-.05,0),(.3,.05,.012))
def lowlabel(r): return box((-.28,0,-.075),(.28,.016,.075),r)   # flat plate, back at y 0
def wood(L,y0,y1,z0,z1):
    # 1 texture metre = 1 m, grain along x ; rects are given in texture pixels of a 2048 "virtual" sheet
    m=2048; b=box((0,y0,z0),(L,y1,z1)); out=[]
    for P,_ in b:
        w=np.linalg.norm(P[1]-P[0]); h=np.linalg.norm(P[3]-P[0]); out.append((P,(0,0,w*m,h*m)))
    return out
OWN=dict(
 menu=('signs',box((-1.4,-.05,-.7),(1.4,0,.7),(0,0,2048,1024))),
 end_panel=('signs',box((-.65,-.03,0),(.65,.03,1.06),(0,1024,900,1758))),
 front_logo=('signs',[quad((.45,0,.15),(-.45,0,.15),(-.45,0,-.15),(.45,0,-.15),(910,1030,2038,1406))]),
 label_order=('signs',lowlabel((920,1440,1481,1591))), label_pickup=('signs',lowlabel((1484,1440,2045,1591))),
 shelves=('signs',sum([box((-2.44,-.43,z),(-.06,-.05,z+.014),oth=CRM) for z in (.352,.652)],[])+box((-2.44,-.46,.046),(-.06,-.04,.054),oth=CRM)),
 worktop=('wood',wood(5.0,-.262,.235,1.055,1.112)+wood(5.0,-.262,-.244,.905,1.056)),
 front_board=('signs',box((0,-.232,.10),(5.0,-.05,.90),oth=(1520,1720,1880,1980))))
def booth_top():
    import sys; sys.path.insert(0,'/tmp/k'); from lib import load
    P=np.concatenate([c[0] for c in load('bar_table_f',None,'/tmp/bo/j')[0]]); P=P[P[:,2]>.775]; ys=np.concatenate([[-.797],np.linspace(-.78,.78,27),[.797]]); hull=[]
    from scipy.spatial import ConvexHull
    h=P[:,:2][ConvexHull(P[:,:2]).vertices]; h=np.vstack([h,h[:1]])
    def half(y):
        xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(h[:-1],h[1:]) if (a[1]-y)*(b[1]-y)<=0 and a[1]!=b[1]]; return max(map(abs,xs)) if xs else 0
    w=[max(half(float(np.clip(y,h[:,1].min()+1e-4,h[:,1].max()-1e-4)))+.004,.01) for y in ys]; q=[];m=2048;z0,z1=-.03,.022
    for i in range(len(ys)-1):
        y0,y1,a,b=ys[i],ys[i+1],w[i],w[i+1]
        for s in (0,1):   # two halves, so each piece stays close to a rectangle ; grain runs along the table
            A=[(0,y0),(0,y1),(-b,y1),(-a,y0)] if s else [(a,y0),(b,y1),(0,y1),(0,y0)]
            A=A[::-1]; q.append((np.array([(x,y,z1) for x,y in A],float),[((y+1)*m,(x+1)*m) for x,y in A]))
        for s in (0,1):
            A=[(0,y0),(0,y1),(-b,y1),(-a,y0)] if s else [(a,y0),(b,y1),(0,y1),(0,y0)]; q.append((np.array([(x,y,z0) for x,y in A],float),[((y+1)*m,(x+1)*m) for x,y in A]))
        for sg in (1,-1):
            L=np.hypot(y1-y0,b-a); c=[(sg*a,y0,z1),(sg*b,y1,z1),(sg*b,y1,z0),(sg*a,y0,z0)]
            if sg<0: pass
            c=c if sg>0 else [c[1],c[0],c[3],c[2]]
            u=[(y0+1)*m,(y1+1)*m]; u=u if sg>0 else u[::-1]
            q.append((np.array(c,float),[(u[0],0),(u[1],0),(u[1],(z1-z0)*m),(u[0],(z1-z0)*m)]))
    for y,a,sg in ((ys[0],w[0],-1),(ys[-1],w[-1],1)):   # the two ends (front seen from -y / +y)
        x0,x1=(-a,a) if sg<0 else (a,-a); q.append((np.array([(x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0)],float),[(0,0),(2*a*m,0),(2*a*m,(z1-z0)*m),(0,(z1-z0)*m)]))
    return q
def arrays(q):
    P=[];U=[];N=[];T=[];I=[]
    for p,rr in q:
        k=len(P); t=p[1]-p[0]; t/=np.linalg.norm(t); up=p[0]-p[3]; up-=t*np.dot(up,t); up/=np.linalg.norm(up); n=np.cross(t,up); a,b,c,d=rr if not isinstance(rr[0],tuple) else (0,)*4
        P+=list(p); U+=[(a/H,1-b/H),(c/H,1-b/H),(c/H,1-d/H),(a/H,1-d/H)] if not isinstance(rr[0],tuple) else [(x/H,1-y/H) for x,y in rr]; N+=[n]*4; T+=[t]*4; I+=[(k,k+1,k+2),(k,k+2,k+3)]
    P,U,N,T,I=map(np.array,(P,U,N,T,I)); 
    for j,(x,y,z) in enumerate(I):
        if np.dot(np.cross(P[y]-P[x],P[z]-P[x]),N[x])>0: I[j]=(x,z,y)
    return P,U,N,T,I
ORP=(1520,1720,1880,1980)
OWN['gate']=('signs',box((1.92,-.03,0),(2.44,0,1.053),oth=ORP)+box((.92,-.025,.04),(1.90,.012,.98),(63,1024,837,1758),ORP,oth=ORP)
 +box((1.76,.012,.72),(1.80,.034,.90))+box((.90,-.045,0),(.92,-.03,.98))+box((1.90,-.045,0),(1.92,-.03,.98)))   # end of the counter: gate and a fixed panel
OWN['gate_cap']=('wood',wood(.98,-.05,.035,.98,1.02))
OWN['duckboard']=('wood',sum([[(P+np.array([0,.146*k,0]),r) for P,r in wood(6.8,0,.128,.050,.080)] for k in range(6)],[])+sum([[(P+np.array([x,0,0]),r) for P,r in wood(.08,0,.858,0,.050)] for x in (.1,1.7,3.36,5.0,6.62)],[]))
OWN['booth_top']=('wood',booth_top())
def cn(v): return {'$type':'CName','$storage':'string','$value':v}
def res(p): return {'DepotPath':{'$type':'ResourcePath','$storage':'string','$value':p},'Flags':'Default'}
def tex(k,p): return {'$type':'rRef:ITexture',k:res(p)}
def fl(k,v): return {'$type':'Float',k:v}
def mb(values,mask=0): return {'$type':'CMaterialInstance','audioTag':cn('None'),'baseMaterial':res('engine\\materials\\metal_base.remt'),'cookingPlatform':'PLATFORM_None','enableMask':mask,'metadata':None,'resourceVersion':4,'values':values}
E_='engine\\textures\\editor\\'
def signmat(t,rough=.75,emis=None):
    v=[tex('BaseColor',t),tex('Normal',E_+'normal.xbm'),tex('Roughness',E_+'white.xbm'),fl('RoughnessScale',rough),fl('MetalnessScale',0)]
    if emis is not None: v+=[tex('Emissive',t),{'$type':'Color','EmissiveColor':{'$type':'Color','Alpha':255,'Blue':255,'Green':255,'Red':255}},fl('EmissiveEV',emis),fl('EmissiveLift',0)]
    return mb(v)
def dec4(v,w): a=np.clip(np.round((v+1)/2*1023-.01),0,1023).astype(np.uint32); return a[:,0]|a[:,1]<<10|a[:,2]<<20|(w<<30)
def build(name):
    kind,q=OWN[name]; P,U,N,T,I=arrays(q); D=json.load(open('/tmp/n/ij/sign.mesh.json')); r=D['Data']['RootChunk']; b=r['renderResourceBlob']['Data']; h=b['header']
    lo,hi=P.min(0),P.max(0); O=(lo+hi)/2; S=(hi-lo)/2; n=len(P); Sd=np.where(S<1e-9,1,S)
    s0=np.full((n,4),32767,'<i2'); s0[:,:3]=np.round((P-O)/Sd*32767); s1=U.astype('<f2'); s2=np.stack([dec4(N,1),dec4(T,0)],1).astype('<u4'); s3=np.zeros((n,8),np.uint8)
    vb=b'';off=[]
    for x in (s0,s1,s2,s3): off.append(len(vb)); vb+=x.tobytes(); vb+=b'\0'*(-len(vb)%16)
    io=(len(vb)+1023)//1024*1024; ib=I.astype('<u2').tobytes(); b['renderBuffer']['Bytes']=base64.b64encode(vb+b'\0'*(io-len(vb))+ib).decode()
    h['indexBufferOffset']=io; h['indexBufferSize']=len(ib); h['vertexBufferSize']=len(vb)
    for k,i in zip('XYZ',range(3)): h['quantizationOffset'][k]=float(O[i]); h['quantizationScale'][k]=float(S[i]); r['boundingBox']['Min'][k]=float(lo[i]); r['boundingBox']['Max'][k]=float(hi[i])
    c=h['renderChunkInfos'][0]; c['chunkVertices']['byteOffsets']['Elements']=off+[0]; c['numIndices']=I.size; c['numVertices']=n
    r['appearances']=r['appearances'][:1]; r['appearances'][0]['Data']['chunkMaterials']=[cn('brew')]; r['materialEntries']=r['materialEntries'][:1]; r['materialEntries'][0]['name']=cn('brew')
    lit={'menu':0,'label_order':0,'label_pickup':0,'front_board':0,'front_logo':0,'end_panel':0,'gate':0}.get(name)
    r['localMaterialBuffer']['materials']=[signmat('brew\\counter\\wood_d.xbm',.45) if kind=='wood' else signmat('brew\\counter\\signs_d.xbm',.6,lit)]
    return D
