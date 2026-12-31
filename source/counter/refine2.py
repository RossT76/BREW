import json,math,numpy as np,sys
src=open('/tmp/c/scatter.py').read().split("best=None")[0]; sys.argv=['x','0','0']+sys.argv[1:]; exec(src.replace('.95-g,0','.78-g,0').replace('.9-g2','.8-g2')); ALN=3.0
_,_,_,seed,T0,D0=json.load(open('/tmp/c/scatter_100.json'))
AIS=[[(1.3,6.6),(4.1,6.6),(5.4,7.3),(6.9,7.3),(7.5,6.6),(7.4,4.8),(7.3,3.3)],[(6.9,7.3),(7.2,9.1),(8.9,9.1),(10.2,8.9),(12.1,9.6),(13.8,9.9)],[(1.3,10.0),(4.2,9.9),(6.0,10.2),(7.2,9.1)]]
pts=[];ref=[]
for l in AIS:
    q=[]
    for p in l:
        if p not in pts: pts.append(p)
        q.append(pts.index(p))
    ref+=list(zip(q,q[1:]))
FIX={0:'a',6:'b'}
def full(T,D,W):
    e,g1,g2=cost(T,D); C=chairs(T,D); O=np.array([(a,b,TR-.07) for a,b in T]+[(*c,.32) for q in C for c in q]); w=np.array(W); mn=9
    for i,j in ref:
        p,q=w[i],w[j]; d=q-p; t=np.clip(((O[:,:2]-p)@d)/(d@d+1e-9),0,1); g=np.hypot(*(O[:,:2]-p-t[:,None]*d).T)-O[:,2]; mn=min(mn,g.min()); e+=(np.clip(.47-g,0,None)**2).sum()*60
    X=np.array(T); iu=np.triu_indices(12,1); da=abs(X[iu[0],0]-X[iu[1],0]); db=abs(X[iu[0],1]-X[iu[1],1]); far=np.hypot(da,db)<4.2
    e+=((np.clip(.75-da,0,None)**2)[far].sum()+(np.clip(.75-db,0,None)**2)[far].sum())*ALN   # neighbours must not line up
    for q in D:   # chairs stay roughly spread round their table
        a=sorted(x[1]%(2*math.pi) for x in q); 
        for k in range(4): dd=(a[(k+1)%4]-a[k])%(2*math.pi); e+=max(0,1.22-dd)**2*30
    return e,g1,g2,mn
best=None
for seed in range(int(sys.argv[3]),int(sys.argv[4])):
    R=np.random.default_rng(seed); T=[list(t) for t in T0]; D=[[list(x) for x in q] for q in D0]; W=[list(p) for p in pts]; c=full(T,D,W)[0]; n=34000
    for s in range(n):
        q=1-s/n; u=R.random(); i=R.integers(12)
        if u<.4: o=T[i]; T[i]=[o[0]+R.normal(0,.02+.25*q),o[1]+R.normal(0,.02+.25*q)]
        elif u<.8: k=R.integers(4); o=D[i][k]; D[i][k]=[float(np.clip(o[0]+R.normal(0,.03),1.10,1.24)),o[1]+R.normal(0,.03+.15*q)]
        else:
            m=R.integers(len(W)); o=W[m]; W[m]=[o[0]+R.normal(0,.02+.1*q),o[1]+R.normal(0,.02+.1*q)]
            if pts[m][0]==1.3: W[m][0]=1.3
            if pts[m]==(7.3,3.3): W[m][1]=3.2
            if pts[m]==(13.8,9.9): W[m][0]=14.0
        c2=full(T,D,W)[0]
        if c2<c or R.random()<math.exp((c-c2)/(.002+.8*q*q)): c=c2
        elif u<.4: T[i]=o
        elif u<.8: D[i][k]=o
        else: W[m]=o
    f=full(T,D,W); 
    if best is None or f[0]<best[0]: best=[*map(float,f)]; json.dump([best[0],best[1],best[2],seed,T,D,W],open(f'/tmp/c/refb_{sys.argv[3]}.json','w'),default=float)
    print(seed,[round(float(x),3) for x in f],flush=True)
