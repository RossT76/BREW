import re,sys,math; sys.path.insert(0,'/tmp/c'); from lupa import luajit21; import numpy as np, layout as Y, json
s=open('/tmp/b8/test8.py').read(); src=open('/tmp/b107/test.py').read(); H=src.split("H=r'''")[1].split("'''")[0]; X=s.split("X=r'''")[1].split("'''")[0]
P=json.load(open('/tmp/c/net.json'))['pts']; lua=open('/home/claude/brew/bin/x64/plugins/cyber_engine_tweaks/mods/BrewRobots/init.lua',encoding='utf-8').read()
starts=[tuple(map(float,m)) for m in re.findall(r'BREW_Robot_\d_\w+",\n\s*pos = \{ x = ([-\d.]+), y = ([-\d.]+)',lua)]
T=r'''
VX,VY=VPOS[1],VPOS[2]; local gp=Game.GetPlayer; Game.GetPlayer=function() local p=gp(); p.GetWorldPosition=function() return {x=VX,y=VY} end; return p end
math.randomseed(SEED); ev.onInit(); for i=1,30 do ev.onUpdate(0.016); if ents[1] then ents[1].x,ents[1].y=S1[1],S1[2] end; if ents[2] then ents[2].x,ents[2].y=S2[1],S2[2] end end; track={{},{}}; mind=99
local function step(n) for k=1,n do ev.onUpdate(0.05)
  for i=1,2 do local e=ents[i]; if e.cmd then local t=e.cmd.movementTarget.w.v; local dx,dy=t.x-e.x,t.y-e.y; local d=math.sqrt(dx*dx+dy*dy); if d>0.1 then local h=math.atan2(dy,dx); e.h=e.h or h; local df=(h-e.h+math.pi)%(2*math.pi)-math.pi; e.h=e.h+math.max(-0.2,math.min(0.2,df)); local v=math.abs(df)>0.7 and 0.008 or 0.065; e.x=e.x+math.cos(e.h)*v; e.y=e.y+math.sin(e.h)*v end end
   if k%4==0 then track[i][#track[i]+1]={e.x,e.y} end end
  mind=math.min(mind,math.sqrt((ents[1].x-ents[2].x)^2+(ents[1].y-ents[2].y)^2)) end end
step(20*MIN*60); local r={"walks "..ents[1].walks.." "..ents[2].walks.."  robots closest "..string.format("%.2f",mind)}
local w=ents[1].walks+ents[2].walks; ob["NPCPuppet.OnHit"](ents[1],{}); r[#r+1]="hit: still walking "..tostring(ents[1].cmd~=nil or ents[2].cmd~=nil).." turrets open "..open()
step(380); r[#r+1]="walks while turrets are down "..(ents[1].walks+ents[2].walks-w).." aims "..ents[3].aims; step(1200); r[#r+1]="after: turrets open "..open().." walks "..(ents[1].walks+ents[2].walks-w)
return table.concat(r,"\n").."\n"..table.concat(out,"\n")
'''
O=[(a,b,.46,'table '+n) for n,a,b,_ in Y.tables]+[(a,b,.31,'chair '+n) for n,(a,b,f) in Y.chairs.items()]+[(p[2],p[3],.25,p[0]) for p in Y.NP if p[0] in('browse','pickup')]+[(a,b,.2,'bin') for a,b in Y.bins]; OO=np.array([o[:3] for o in O])
for seed,v,mins in ((1,(12.3,13.5),40),(2,(6.4,7.0),15),(3,(16.2,8.2),15)):
    L=luajit21.LuaRuntime(); L.execute(H); L.execute(X); g=L.globals(); w=Y.world(*v); g.VPOS=L.table(w[0],w[1]); g.SEED=seed; g.MIN=mins; g.S1=L.table(*starts[0]); g.S2=L.table(*starts[1]); L.execute(lua); print(f'== V at {v}, {mins} min\n'+L.execute(T))
    A=[np.array([Y.ab(p[1],p[2]) for p in g.track[i].values()]) for i in (1,2)]
    for i,ab in enumerate(A):
        d=np.hypot(ab[:,None,0]-OO[None,:,0],ab[:,None,1]-OO[None,:,1])-OO[None,:,2]; k=np.unravel_index(d.argmin(),d.shape); print('robot',i+1,'closest to furniture %.2f m (%s)'%(d.min(),O[k[1]][3]),'closest to V %.2f'%np.hypot(*(ab-np.array(v)).T).min(),'points visited',sum(np.hypot(*(ab-np.array(p)).T).min()<.6 for p in P),'of',len(P),'standing still %d%%'%(100*(np.hypot(*np.diff(ab,axis=0).T)<.01).mean()))
    al=np.concatenate(A); print('together',sum(np.hypot(*(al-np.array(p)).T).min()<.6 for p in P))
