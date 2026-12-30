import sys; sys.path[:0]=['/tmp/c']; import layout as Y,json,copy,math,glob,zlib
RAW={}
import os
for f in glob.glob('/tmp/k/raw/**/*.mesh',recursive=True): RAW[os.path.basename(f)[:-5]]=os.path.relpath(f,'/tmp/k/raw').replace('/','\\')
D=json.load(open('/tmp/b8/j/cafe.streamingsector.json')); r=D['Data']['RootChunk']; N=r['nodes']; ND=r['nodeData']['Data']; n0=len(N)
hid=[int(n['HandleId']) for n in N]; print('handles',min(hid),max(hid),len(set(hid))); nh=max(int(x) for x in __import__('re').findall(r'"HandleId": "(\d+)"',json.dumps(r)))+1
by={x['NodeIndex']:x for x in ND}
T_m,T_c,T_l=205,39,254; assert 'brew_bin' in N[T_m]['Data']['mesh']['DepotPath']['$value']
from random import Random; R=Random(1100); qs={x['QuestPrefabRefHash']['$value'] for x in ND}
import re
bufs=[int(x) for x in re.findall(r'"BufferId": "(\d+)"',json.dumps(r))]; nb=max(bufs)+1
def q(yaw): h=math.radians(yaw)/2; return math.sin(h),math.cos(h)
def add(ti,name,pos,yaw,scale=1,stream=None):
    global nh
    n=copy.deepcopy(N[ti]); n['HandleId']=str(nh); nh+=1; d=n['Data']; d['debugName']['$value']='13_Counter / '+name; x=copy.deepcopy(by[ti]); x['NodeIndex']=len(N)
    for k in ('Position','Pivot'): x[k].update(X=pos[0],Y=pos[1],Z=pos[2])
    for k in ('Max','Min'): x['Bounds'][k].update(X=pos[0],Y=pos[1],Z=pos[2])
    k,w=q(yaw); x['Orientation'].update(i=0,j=0,k=k,r=w); sx,sy,sz=scale if isinstance(scale,tuple) else (scale,)*3; x['Scale'].update(X=sx,Y=sy,Z=sz)
    while True:
        s=str(R.getrandbits(64))
        if s not in qs: qs.add(s); break
    x['QuestPrefabRefHash'].update({'$storage':'uint64','$value':s})
    if stream: x['MaxStreamingDistance'],x['UkFloat1']=stream
    N.append(n); ND.append(x); return d
used=set()
for e in Y.L:
    p='?' in e['m']; m=RAW[e['m'][1:-5] if e['m'].endswith('.mesh') else e['m'][1:]] if p else e['m']; used.add(m)
    small=('items\\models' in m)
    d=add(T_m,e['name'].lstrip('?'),Y.world(e['a'],e['b'],e['z']),e['yaw'],e['s'],(28,35) if small else None); d['mesh']['DepotPath']['$value']=m; d['meshAppearance']['$value']=e['app']
def col(name,a,b,ha,hb,hh,z0=0):
    global nb
    pos=Y.world(a,b,z0+hh); d=add(T_c,'Col_'+name,pos,55); c=d['compiledData']; c['BufferId']=str(nb); nb+=1; ac=c['Data']['Actors'][0]
    for k,v in zip('xyz',pos): ac['Position'][k]['Bits']=round(v*131072)
    s=ac['Shapes'][0]; s['Size'].update(X=ha,Y=hb,Z=hh); k,w=q(55); s['Rotation'].update(k=k,r=w); d['extents'].update(X=max(ha,hb,hh),Y=max(ha,hb,hh),Z=max(ha,hb,hh))
# local x at yaw 55 = +a ; local y = +b
for b in Y.BOX: col(*b)
for i,(a,b) in enumerate(Y.bins): col(f'Bin_{i+1}',a,b,.2,.2,.4)
for n,a,b,_ in Y.tables: col('Table_'+n,a,b,.41,.41,.40*Y.TS*1)
for n,(a,b,f) in Y.chairs.items():
    if n in Y.TAKEN: continue   # a solid box would push the seated guest out of the chair
    col('Chair_'+n,a,b,.29,.35,.33); s=N[-1]['Data']['compiledData']['Data']['Actors'][0]['Shapes'][0]; k,w=q(f+90); s['Rotation'].update(k=k,r=w); ND[-1]['Orientation'].update(k=k,r=w)
for n,a,b,z,i,rad in Y.LIGHT:
    d=add(T_l,n,Y.world(a,b,z),0); d['intensity']=i; d['radius']=rad; d['color'].update(Red=255,Green=214,Blue=165)
print('nodes',n0,'->',len(N),len(ND)); json.dump(D,open('/tmp/c/cafe.streamingsector.json','w')); open('/tmp/c/used.txt','w').write('\n'.join(sorted(used))); print('\n'.join(sorted(used)))
