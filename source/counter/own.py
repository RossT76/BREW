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
 label_order=('signs',label((920,1440,1481,1591))), label_pickup=('signs',label((1484,1440,2045,1591))),
 shelves=('signs',sum([box((-2.44,-.43,z),(-.06,-.05,z+.014),oth=CRM) for z in (.352,.652)],[])+box((-2.44,-.46,.046),(-.06,-.04,.054),oth=CRM)),
 worktop=('wood',wood(5.0,-.262,.235,1.055,1.112)+wood(5.0,-.262,-.244,.905,1.056)),
 front_board=('signs',box((0,-.232,.10),(5.0,-.05,.90),oth=(905,1030,1050,1400))))
def arrays(q):
    P=[];U=[];N=[];T=[];I=[]
    for p,(a,b,c,d) in q:
        k=len(P); t=p[1]-p[0]; t/=np.linalg.norm(t); up=p[0]-p[3]; up/=np.linalg.norm(up); n=np.cross(t,up)
        P+=list(p); U+=[(a/H,1-b/H),(c/H,1-b/H),(c/H,1-d/H),(a/H,1-d/H)]; N+=[n]*4; T+=[t]*4; I+=[(k,k+1,k+2),(k,k+2,k+3)]
    P,U,N,T,I=map(np.array,(P,U,N,T,I)); 
    for j,(x,y,z) in enumerate(I):
        if np.dot(np.cross(P[y]-P[x],P[z]-P[x]),N[x])>0: I[j]=(x,z,y)
    return P,U,N,T,I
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
    lit={'menu':0,'label_order':0,'label_pickup':0,'front_board':0,'front_logo':0,'end_panel':0}.get(name)
    r['localMaterialBuffer']['materials']=[signmat('brew\\counter\\wood_d.xbm',.45) if kind=='wood' else signmat('brew\\counter\\signs_d.xbm',.6,lit)]
    return D
