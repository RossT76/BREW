import sys; sys.path.insert(0,'/tmp/c'); import layout as Y,numpy as np,math,json
O=[(a,b,.47) for _,a,b,_ in Y.tables]+[(a,b,.32) for a,b,_ in Y.chairs.values()]+[(p[2],p[3],.32) for p in Y.NP if p[0] in('browse','pickup')]+[(a,b,.21) for a,b in Y.bins]; O=np.array(O); RV=.41
S=.1; A=np.arange(-.7,16.6,S); B=np.arange(-.3,13.4,S); aa,bb=np.meshgrid(A,B,indexing='ij'); P=np.stack([aa.ravel(),bb.ravel()],1)
def clear(p): return (np.hypot(p[:,None,0]-O[None,:,0],p[:,None,1]-O[None,:,1])-O[None,:,2]).min(1)
c=np.minimum(clear(P),np.minimum(np.where(P[:,1]>2.3,P[:,0]-.72,P[:,0]+1.1),np.minimum(17.1-P[:,0],np.where((P[:,0]>9.2),P[:,1]-.75,P[:,1]+.72)))); ok=c>RV+.02
Q=P[ok];cq=c[ok]
def line(p,q):
    d=q-p; L=(d**2).sum(); t=np.clip(((O[:,:2]-p)@d)/L,0,1); return (np.hypot(*(O[:,:2]-p-t[:,None]*d).T)-O[:,2]).min() if not ((min(p[0],q[0])<1.13 and max(p[1],q[1])>2.35) and min(p[1],q[1])<2.35 and False) else 0
W=[np.array(p) for p in json.load(open('/tmp/c/refb_0.json'))[6]+[[1.27,4.8],[1.27,3.4]]]; W=[p for p in W if min((np.hypot(*(O[:,:2]-p).T)-O[:,2]).min(),p[0]-.72)>RV]; print('aisle points',len(W))
N=list(W); idx=np.argsort(-np.minimum(cq,.75)+np.random.default_rng(1).random(len(cq))*.05)
for i in idx:
    if all(math.dist(Q[i],n)>1.05 for n in N): N.append(Q[i])
for i in idx:   # a few more in the narrow gaps, so they join up
    if all(math.dist(Q[i],n)>.62 for n in N): N.append(Q[i])
E=[[j for j in range(len(N)) if j!=i and math.dist(N[i],N[j])<3.2 and line(N[i],N[j])>RV] for i in range(len(N))]
def comp(s,ban=()):
    seen={s};q=[s]
    while q:
        for j in E[q.pop()]:
            if j not in seen and j not in ban: seen.add(j);q.append(j)
    return seen
best=max((comp(i) for i in range(len(N))),key=len); keep=set(best)
# drop points that add nothing
need=[n for i,n in enumerate(N) if i in keep]
def cover(K): X=np.array([N[k] for k in K]); return np.hypot(Q[:,None,0]-X[None,:,0],Q[:,None,1]-X[None,:,1]).min(1)
reach=cover(keep)<.9
PIN=set(range(len(W)))
for i in sorted(keep-PIN,key=lambda i:min(math.dist(N[i],N[j]) for j in keep if j!=i)):
    K=keep-{i}; ban={x for x in range(len(N)) if x not in K}
    if len(comp(next(iter(K)),ban))==len(K) and (cover(K)[reach]<1.25).all(): keep=K
K=sorted(keep,key=lambda i:(round(N[i][1]),N[i][0])); new={k:i+1 for i,k in enumerate(K)}
pts=[(round(float(N[k][0]),2),round(float(N[k][1]),2)) for k in K]; adj=[[new[j] for j in E[k] if j in keep] for k in K]
json.dump(dict(pts=pts,adj=adj),open('/tmp/c/net.json','w')); print(len(N),'->',len(pts),'points',sum(map(len,adj))//2,'links; tightest link',round(min(line(np.array(pts[i]),np.array(pts[j-1])) for i in range(len(pts)) for j in adj[i]),2))
X=np.array(pts); near=[(n,round(float(np.hypot(X[:,0]-a,X[:,1]-b).min()),2)) for n,a,b,_ in Y.tables]; print('nearest walking point to each table',near)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
f,ax=plt.subplots(figsize=(12,9))
for a,b,r in O: ax.add_patch(plt.Circle((a,b),r,color='#C8520F' if r>.4 else '#2A1710'))
for i,l in enumerate(adj):
    for j in l: ax.plot([pts[i][0],pts[j-1][0]],[pts[i][1],pts[j-1][1]],color='#4488cc',lw=1)
ax.plot(*X.T,'o',color='#114477',ms=4); ax.axvspan(-1.1,.72,color='#DB6A1C',alpha=.4); ax.axvspan(17.18,17.8,color='#D9B48C'); ax.set_xlim(-1.2,18);ax.set_ylim(-1,14);ax.set_aspect('equal'); plt.savefig('/tmp/c/net.png',dpi=70)
