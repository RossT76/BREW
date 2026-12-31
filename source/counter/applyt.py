import json,math,re,numpy as np
_,g1,g2,seed,T,D,W=json.load(open('/tmp/c/refb_0.json')); print('seed',seed); R=np.random.default_rng(5)
o=list(range(12)); pick=[]
for q in ((8.6,7.9),(5.6,5.6),(8.8,4.9)): i=min(o,key=lambda i:math.dist(T[i],q)); pick.append(i); o.remove(i)
order=pick+sorted(o,key=lambda i:(round(T[i][1]),T[i][0])); lit='tables=[\n'
for n,i in enumerate(order):
    ch=sorted(((math.degrees(a)%360,r) for r,a in D[i])); lit+=f" {(f'T{n+1}',round(T[i][0],2),round(T[i][1],2),[(round(a,1),round(r,2),round(float(np.clip(R.normal(0,8),-15,15)),1)) for a,r in ch])!r},\n"
s=open('/tmp/c/layout.py').read(); a=s.index('tables=[\n'); b=s.index('\n]',a)+2; s=s[:a]+lit+']'+s[b:]; s=s.replace('found by scatter.py)','found by scatter.py and refine2.py)'); open('/tmp/c/layout.py','w').write(s)
