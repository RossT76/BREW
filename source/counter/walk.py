import sys; sys.path.insert(0,'/tmp/c'); import layout as Y,numpy as np,math
from collections import deque
S=.05; A=np.arange(-1.1,19.6,S); Bb=np.arange(-.7,14.1,S); G=np.ones((len(A),len(Bb)),bool); aa,bb=np.meshgrid(A,Bb,indexing='ij'); RV=.32
for n,a,b,_ in Y.tables: G&=np.hypot(aa-a,bb-b)>.45+RV
for n,(a,b,f) in Y.chairs.items(): G&=np.hypot(aa-a,bb-b)>.31+RV
for n,a,b,ha,hb,hh,*z in Y.BOX:
    if n=='Duckboard': continue
    G&=~((abs(aa-a)<ha+RV)&(abs(bb-b)<hb+RV))
G&=~((aa>9.75-RV)&(aa<14.75+RV)&(bb<.15+RV)); G&=bb>-.72+RV
for a,b in Y.bins: G&=np.hypot(aa-a,bb-b)>.2+RV
seen=np.zeros_like(G); q=deque([(int((12.3+1.1)/S),int(13.7/S))]); print('door free',G[q[0]]); seen[q[0]]=1
while q:
    i,j=q.popleft()
    for x,y in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
        if 0<=x<len(A) and 0<=y<len(Bb) and G[x,y] and not seen[x,y]: seen[x,y]=1; q.append((x,y))
bad=[]
for n,(a,b,f) in list(Y.chairs.items())+list(Y.BOOTH_SEATS.items()):
    d=np.hypot(aa-a,bb-b)[seen].min(); 
    if d>1.2: bad.append((n,round(float(d),2)))
print('seats',len(Y.chairs),len(Y.BOOTH_SEATS),'not reachable within 1.2 m:',bad); 
for nm,p in dict(till=(16.7,8.3),pickup=(16.6,4.2),vending=(12,1),booth_aisle=(1.3,8)).items(): print(nm,round(float(np.hypot(aa-p[0],bb-p[1])[seen].min()),2))
lanes=[]
O=[(a,b,.54) for _,a,b,_ in Y.tables]+[(a,b,.34) for a,b,_ in Y.chairs.values()]+[(p[2],p[3],.3) for p in Y.NP]+[(a,b,.25) for a,b in Y.bins]
def seg(p,a,b): a,b,p=map(np.array,(a,b,p)); t=np.clip(np.dot(p-a,b-a)/np.dot(b-a,b-a),0,1); return np.linalg.norm(p-a-t*(b-a))
for k,L in enumerate(lanes): print('robot',k+1,'clearance',round(min(seg(o[:2],L[i],L[(i+1)%len(L)])-o[2] for o in O for i in range(len(L))),2))
