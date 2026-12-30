import sys; sys.path[:0]=['/tmp/c','/tmp/b8']; import json,copy,re,os,numpy as np; from PIL import Image,ImageDraw,ImageFilter
import build as B; from own import *; from m import open_mesh; from art import word,cup,OR,BR
B.OUT='/tmp/c/outs/'; ORL=(.5775804,.0843762,.004777)
def scale(c): return {'$type':'Vector4','BaseColorScale':{'$type':'Vector4','W':1,'X':c[0],'Y':c[1],'Z':c[2]}}
def cloth(t,nrm,c=None,rough=.9): return mb([tex('BaseColor',t or E_+'white.xbm')]+([scale(c)] if c else [])+[tex('Normal',nrm),tex('Roughness',E_+'white.xbm'),fl('RoughnessScale',rough),fl('MetalnessScale',0)])
BRL=(.0231534,.0085681,.0051815)
G='base\\characters\\garment\\'
def bake(f,ci,rect,draw,W=1024):
    # rect: x0,x1 (metres, seen from the front: left = +x), z0,z1 ; paints orange cloth with the artwork projected from the front
    C=open_mesh(f'/tmp/n/g/j/{f}.mesh.json')[-1][ci]; P,U,N,I=C['P'],C['U'],C['N'],C['i']; x0,x1,z0,z1=rect; ppm=6000; art=Image.new('RGB',(round((x1-x0)*ppm),round((z1-z0)*ppm)),OR); draw(art); art=np.array(art)
    rng=np.random.default_rng(1); T=np.ones((W,W,3))*np.array(OR); k=0
    for t in I:
        if N[t].mean(0)[1]<.25: continue
        p=P[t]; 
        if p[:,0].max()<x0 or p[:,0].min()>x1 or p[:,2].max()<z0 or p[:,2].min()>z1: continue
        uv=U[t]*W; lo=np.floor(uv.min(0)).astype(int); hi=np.ceil(uv.max(0)).astype(int)+1; X,Yy=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1])); X=X.ravel();Yy=Yy.ravel()
        a,b,c=uv; d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9: continue
        u=((X+.5-a[0])*(c[1]-a[1])-(Yy+.5-a[1])*(c[0]-a[0]))/d; v=((b[0]-a[0])*(Yy+.5-a[1])-(b[1]-a[1])*(X+.5-a[0]))/d; m=(u>=-.02)&(v>=-.02)&(u+v<=1.02)
        q=p[0]+u[m,None]*(p[1]-p[0])+v[m,None]*(p[2]-p[0]); ax=((x1-q[:,0])*ppm).astype(int); ay=((z1-q[:,2])*ppm).astype(int); g=(ax>=0)&(ay>=0)&(ax<art.shape[1])&(ay<art.shape[0])
        T[Yy[m][g]%W,X[m][g]%W]=art[ay[g],ax[g]]; k+=1
    weave=1+.05*(rng.random((W,W,1))-.5)+.03*((np.indices((W,W)).sum(0)//2%2)[...,None]-.5)
    im=Image.fromarray(np.clip(T*weave,0,255).astype('uint8')); print(f,'painted',k); return im.transpose(Image.FLIP_TOP_BOTTOM)   # row 0 = V 1
def bib(a): word(a,a.width/2,a.height*.80,round(.20*6000)); cup(a,a.width//2,round(a.height*.36),round(.085*6000),body=(0xF4,0xE7,0xD0),steam=(0xF4,0xE7,0xD0))
a=bake('t2_112_ma_jacket__foil_apron',1,(-.13,.13,1.20,1.46),bib,2048); a.save('apron_m.png'); B.xbm(a,'brew\\npc\\apron_server_d.xbm')
b=bake('l1_042_wa_skirt__apron_diner',0,(-.09,.09,.915,.985),lambda a:word(a,a.width/2,a.height/2,round(.13*6000)),1024); b.save('apron_w.png'); B.xbm(b,'brew\\npc\\apron_barista_d.xbm')
def setmesh(src,dst,rule):  # rule(chunk index) -> (name, material)
    D=json.load(open(f'/tmp/n/g/j/{src}.mesh.json')); r=D['Data']['RootChunk']; A=r['appearances'][0]; A['Data']['name']=cn('default'); names=[];mats=[]
    cm=[]
    for i in range(len(r['renderResourceBlob']['Data']['header']['renderChunkInfos'])):
        n,m=rule(i)
        if n not in names: names.append(n); mats.append(m)
        cm.append(cn(n))
    A['Data']['chunkMaterials']=cm; r['appearances']=[A]; tpl=r['materialEntries'][0]; r['materialEntries']=[]
    for k,n in enumerate(names): e=copy.deepcopy(tpl); e.update(name=cn(n),index=k,isLocalInstance=1); r['materialEntries'].append(e)
    lb=r['localMaterialBuffer']
    if not lb.get('rawData'):   # this mesh keeps its only material inside the file itself
        assert len(mats)==1; r['preloadLocalMaterialInstances'][0]['Data']=mats[0]; mats=[]
    lb['materials']=mats; B.save(dst,D); print(dst,[c['$value'] for c in cm][:8])
NA=G+'citizen_municipal\\torso\\t2_112_jacket__foil_apron\\textures\\t2_112_ma_jacket__foil_apron_n01.xbm'
main=cloth('brew\\npc\\apron_server_d.xbm',NA); trim=cloth(None,NA,BRL)
setmesh('t2_112_ma_jacket__foil_apron','brew\\npc\\apron_server.mesh',lambda i:('apron',main) if i%6==1 else ('trim',trim))
NB=G+'citizen_service\\legs\\l1_042_skirt__apron_diner\\textures\\l1_042_wa_skirt__apron_diner_n01.xbm'
setmesh('l1_042_wa_skirt__apron_diner','brew\\npc\\apron_barista.mesh',lambda i:('apron',cloth('brew\\npc\\apron_barista_d.xbm',NB)))
NV=G+'citizen_casual\\head\\h1_001_hat__visor\\textures\\h1_001_wa_hat__visor_n01.xbm'
setmesh('h1_001_wa_hat__visor','brew\\npc\\visor.mesh',lambda i:('band',cloth(None,NV,BRL,.7)) if i%2==0 else ('brim',cloth(None,E_+'normal.xbm',ORL,.5)))
# appearance + entity
def person(sx,app,out,swap):
    D=json.load(open(f'/tmp/n/j/service__vendor_{sx}.app.json')); r=D['Data']['RootChunk']; r['appearances']=[a for a in r['appearances'] if a['Data']['name']['$value']==app]; assert len(r['appearances'])==1; a=r['appearances'][0]['Data']; n=0
    r['censorshipMapping']=[]; r['DismWoundConfig']['Configs']=[c for c in r['DismWoundConfig']['Configs'] if c['Data']['AppearanceName']['$value']==app]
    for lst in (a['components'],a['compiledData']['Data']['Chunks']):
        for c in lst:
            if not isinstance(c.get('mesh'),dict): continue
            p=c['mesh']['DepotPath']['$value'].split('\\')[-1]
            if p in swap: np_,na=swap[p]; c['meshAppearance']=cn(na); n+=1; c['mesh']['DepotPath'].update({'$storage':'string','$value':np_}) if np_ else None
    for x in a['resolvedDependencies']:
        p=x['DepotPath']['$value'].split('\\')[-1]
        if p in swap and swap[p][0]: x['DepotPath']['$value']=swap[p][0]; n+=100
    print(out,'swapped',n); B.save(f'brew\\npc\\{out}.app',D)
    E=json.load(open(f'/tmp/n/j/service__vendor_{sx}.ent.json')); e=E['Data']['RootChunk']; x=e['appearances'][0]; x['name']=cn(out); x['appearanceName']=cn(app); x['appearanceResource']['DepotPath'].update({'$storage':'string','$value':f'brew\\npc\\{out}.app'}); e['appearances']=[x]; e['defaultAppearance']=cn(out)
    e['resolvedDependencies']=[d for d in e['resolvedDependencies'] if not str(d['DepotPath']['$value']).endswith('.app')]; B.save(f'brew\\npc\\{out}.ent',E)
person('wa','_sq017__barista','brew_barista',{'l1_042_wa_skirt__apron_diner.mesh':('brew\\npc\\apron_barista.mesh','default'),'h1_001_wa_hat__visor.mesh':('brew\\npc\\visor.mesh','default'),'t2_075_wa_jacket__tied.mesh':(None,'black')})
person('ma','_std_arr_medicstore_01','brew_server',{'t2_112_ma_jacket__foil_apron.mesh':('brew\\npc\\apron_server.mesh','default')})
W='base\\workspots\\'
WS=dict(rag=W+'bar\\bar\\generic__stand_bar_lean_front_rag__clean__01',glass=W+'bar\\ground\\generic__stand_glass__clean__01',wait=W+'common\\ground\\generic__stand_ground__wait__02',phone_stand=W+'common\\ground\\generic__stand_ground_cellphone__check_phone__01',burger=W+'diner\\chair_table\\generic__sit_chair_table_burger__eat__01',lean=W+'common\\chair_table\\generic__sit_chair_table_lean_front__sit_around__01',phone_sit=W+'common\\chair_table\\generic__sit_chair_table_lean_front_cellphone__check_phone__01',tablet=W+'common\\chair\\generic__sit_chair_tablet__read__01')
MOVE=re.compile(r'step|turn|walk')
def still(k,p):
    # our own copy of the game's animation list: no walking in, no walking off, no bumps, and it never ends
    D=json.load(open('/tmp/n/j/'+p.split('\\')[-1]+'.workspot.json')); w=D['Data']['RootChunk']['workspotTree']['Data']; root=w['rootEntry']['Data']
    root['list']=[e for e in root['list'] if e['Data']['$type'] in('workSequence','workFastExit')]
    def clean(e):
        if 'list' not in e: return
        keep=[i for i,x in enumerate(e['list']) if x['Data']['$type'] in('workSequence','workRandomList','workAnimClip') and not MOVE.search((x['Data'].get('animName') or {}).get('$value','') )]
        if 'weights' in e: e['weights']=[e['weights'][i] for i in keep]; t=sum(e['weights']); e['weights']=[x/t for x in e['weights']]; e['dontRepeatLastAnims']=min(e['dontRepeatLastAnims'],max(0,len(keep)-1))
        e['list']=[e['list'][i] for i in keep]
        for x in e['list']: clean(x['Data'])
    names=[]
    for e in root['list']:
        if e['Data']['$type']=='workSequence': clean(e['Data']); e['Data'].update(loopInfinitely=1,previousLoopInfinitely=1); root['idleAnim']=copy.deepcopy(e['Data']['idleAnim']); names.append((e['Data']['idleAnim']['$value'],[y['Data']['animName']['$value'] for x in e['Data']['list'] for y in x['Data'].get('list',[x])]))
    w['initialCanUseExits']=0
    H=set(re.findall(r'"HandleId": "(\d+)"',json.dumps(D))); assert not set(re.findall(r'"HandleRefId": "(\d+)"',json.dumps(D)))-H
    assert len(names)==1 and names[0][1]; print(k,names[0][0],len(names[0][1]),'moves'); B.save(f'brew\\npc\\{k}.workspot',D); return names[0]
USED={}
for k,p in WS.items():
    assert os.path.exists('/tmp/n/raw/'+p.replace('\\','/')+'.workspot'),p
    USED[k]=still(k,p)
    D=json.load(open('/tmp/n/ws/workspot_device.ent.json')); r=D['Data']['RootChunk']; n=0
    for c in r['components']+r['compiledData']['Data']['Chunks']:
        if 'workspotResource' in c: c['workspotResource']['DepotPath'].update({'$storage':'string','$value':f'brew\\npc\\{k}.workspot'}); n+=1
    assert n==2; B.save(f'brew\\npc\\ws_{k}.ent',D)
json.dump(USED,open('/tmp/c/used_anims.json','w'))
