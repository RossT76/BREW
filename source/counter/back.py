# three more tables in the space between the vending machines and the booths
import numpy as np,math,json,sys; sys.path.insert(0,'/tmp/c'); import layout as Y
old=[t for t in Y.tables if int(t[0][1:])<=12]; OC=np.array([(a,b) for n,(a,b,f) in Y.chairs.items() if int(n[1:].split('_')[0])<=12]); OT=np.array([(t[1],t[2]) for t in old])
best=None
for seed in range(6):
    R=np.random.default_rng(seed); X=[[.8+3*i+R.uniform(-.3,.3),R.uniform(.7,1.5)] for i in range(3)]; D=[[[R.uniform(1.1,1.24),k*math.pi/2+R.uniform(0,.5)+i] for k in range(4)] for i in range(3)]
    def cost():
        C=np.array([(x[0]+r*math.cos(t),x[1]+r*math.sin(t)) for x,d in zip(X,D) for r,t in d]); own=np.repeat(range(3),4); P=np.array(X); e=0
        e+=(np.clip(-.72-(C[:,0]-.34),0,None)**2).sum()*60+(np.clip(C[:,0]+.34-8.95,0,None)**2).sum()*60+(np.clip(-.62-(C[:,1]-.34),0,None)**2).sum()*60
        g=np.hypot(C[:,None,0]-C[None,:,0],C[:,None,1]-C[None,:,1])-.68; m=own[:,None]<own[None]; e+=(np.clip(.85-g[m],0,None)**2).sum()*20
        g=np.hypot(C[:,None,0]-P[None,:,0],C[:,None,1]-P[None,:,1])-.88; m=own[:,None]!=np.arange(3)[None]; e+=(np.clip(.9-g[m],0,None)**2).sum()*20
        g=np.hypot(C[:,None,0]-OC[None,:,0],C[:,None,1]-OC[None,:,1])-.66; e+=(np.clip(.92-g,0,None)**2).sum()*40
        q=C[(C[:,0]<1.4)]; 
        if len(q): e+=(np.clip(q[:,1]+.34+.85-3.2,0,None)**2).sum()*40
        b=sorted(P[:,1]); e+=sum(max(0,.35-(v-u))**2 for u,v in zip(b,b[1:]))*3
        for d in D:
            a=sorted(t%(2*math.pi) for r,t in d)
            for k in range(4): e+=max(0,1.22-(a[(k+1)%4]-a[k])%(2*math.pi))**2*30
        return e
    c=cost(); n=9000
    for s in range(n):
        q=1-s/n; i=R.integers(3)
        if R.random()<.5: o=X[i]; X[i]=[o[0]+R.normal(0,.02+.2*q),o[1]+R.normal(0,.02+.2*q)]; u=1
        else: k=R.integers(4); o=D[i][k]; D[i][k]=[float(np.clip(o[0]+R.normal(0,.03),1.1,1.24)),o[1]+R.normal(0,.03+.2*q)]; u=0
        c2=cost()
        if c2<c or R.random()<math.exp((c-c2)/(.001+.3*q*q)): c=c2
        elif u: X[i]=o
        else: D[i][k]=o
    if best is None or c<best[0]: best=(c,X,D); print(seed,round(c,4),np.round(X,2).tolist())
R=np.random.default_rng(9); rows=[(f'T{13+i}',round(float(x[0]),2),round(float(x[1]),2),[(round(math.degrees(t)%360,1),round(float(r),2),round(float(np.clip(R.normal(0,8),-15,15)),1)) for r,t in sorted(d,key=lambda v:v[1]%(2*math.pi))]) for i,(x,d) in enumerate(zip(*best[1:]))]
json.dump(rows,open('/tmp/c/back.json','w'))
