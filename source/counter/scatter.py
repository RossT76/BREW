# finds a loose, natural arrangement: 12 tables, 4 chairs each
import numpy as np, math, json, sys
NT=12; CR=.34; TR=.54
def allowed(a,b,r):   # penalty for leaving the seating area (metres outside)
    p=max(0,1.72+r-a)+max(0,3.6+r-b)+max(0,b+r-13.55)
    lim=13.3 if b<9.6 else 13.3-min(1,(b-9.6)/1.6)*2.7      # keep the way in from the front doors open
    return p+max(0,a+r-lim)
def chairs(T,D): return [[(t[0]+d[k][0]*math.cos(d[k][1]),t[1]+d[k][0]*math.sin(d[k][1])) for k in range(4)] for t,d in zip(T,D)]
def cost(T,D):
    C=chairs(T,D); e=0
    for i in range(NT):
        for c in C[i]: e+=60*allowed(*c,CR)**2+8*allowed(*c,CR)
    X=np.array([c for q in C for c in q]); own=np.repeat(np.arange(NT),4); P=np.array([t[:2] for t in T])
    d=np.hypot(X[:,None,0]-X[None,:,0],X[:,None,1]-X[None,:,1])-2*CR; m=own[:,None]!=own[None,:]; g=d[m]; e+=(np.clip(.95-g,0,None)**2).sum()*4+(np.clip(.72-g,0,None)**2).sum()*40
    d=np.hypot(X[:,None,0]-P[None,:,0],X[:,None,1]-P[None,:,1])-CR-TR; m=own[:,None]!=np.arange(NT)[None,:]; g2=d[m]; e+=(np.clip(.9-g2,0,None)**2).sum()*6+(np.clip(.7-g2,0,None)**2).sum()*40
    return e,g.min(),g2.min()
best=None
for seed in range(int(sys.argv[1]),int(sys.argv[2])):
    R=np.random.default_rng(seed); T=[[R.uniform(3.2,11.8),R.uniform(5,12),R.uniform(0,math.pi/2)] for _ in range(NT)]
    J=[[(R.uniform(1.12,1.24),k*math.pi/2+R.normal(0,.13)) for k in range(4)] for _ in range(NT)]
    mk=lambda T:[[(r,t[2]+a) for r,a in j] for t,j in zip(T,J)]
    c=cost(T,mk(T))[0]; n=22000
    for s in range(n):
        q=1-s/n; i=R.integers(NT); o=list(T[i])
        if R.random()<.06: T[i]=[R.uniform(3,12),R.uniform(4.8,12.2),R.uniform(0,1.57)]
        else: T[i]=[o[0]+R.normal(0,.05+.5*q),o[1]+R.normal(0,.05+.5*q),o[2]+R.normal(0,.05+.4*q)]
        c2=cost(T,mk(T))[0]
        if c2<c or R.random()<math.exp((c-c2)/(.002+.6*q*q)): c=c2
        else: T[i]=o
    f=cost(T,mk(T))
    if best is None or f[0]<best[0]: best=(f[0],f[1],f[2],seed,[[*t[:2]] for t in T],mk(T)); print(seed,[round(float(x),3) for x in f],flush=True)
json.dump(best,open(f'/tmp/c/scatter_{sys.argv[1]}.json','w'),default=float)
