import sys,json,random; sys.path.insert(0,'/tmp/c'); import layout as Y
R='/home/claude/brew/'
A=dict(browse='service__vendor_ma__wat_kab_clothingshop_01',pickup='service__vendor_wa__cct_cpz_food_01',eat='service__vendor_ma__mq023__street_vendor_karim',chat='service__vendor_wa__std_rcr_clothingshop_01',phone='service__vendor_wa__wat_nid_clothingshop_01',tablet='service__vendor_wa__cct_cpz_medic_01')
NP=sorted(Y.NP,key=lambda n:n[0]!='server')   # the server comes first: he runs the shop
rows=[]
for n,ws,a,b,yaw,sx,_ in NP:
    rec={'barista':'BREW_Barista','server':'BREW_Server'}.get(n) or ('BREW_Guest_Woman' if sx=='f' else 'BREW_Guest_Man'); x,y,z=Y.world(a,b)
    rows.append(f'    this.Add(t"Character.{rec}", n"{A.get(n) or "brew_"+n}", r"brew\\\\npc\\\\ws_{ws}.ent", {x:.3f}, {y:.3f}, {19.96+(Y.STAFF_Z if n in('barista','server') else 0):.3f}, {(yaw+180)%360-180:.1f}); // {n}')
fx,fy,_=Y.world(17.35,8.0)
s=open('/tmp/c/people.reds').read().replace('//ROWS//','\n'.join(rows)).replace('@FX@',f'{fx:.3f}').replace('@FY@',f'{fy:.3f}')
open(R+'r6/scripts/BREW_JapantownCafe/brew_people.reds','w',newline='\n').write(s)
p=R+'bin/x64/plugins/cyber_engine_tweaks/mods/nativeInteractions/projects/BREW_JapantownCafe.json'; J=json.load(open(p)); T=J['interactions'][0]; old={i['name']:i['choiceUniqueID'] for i in J['interactions']}
J['interactions']=[i for i in J['interactions'] if 'Inside' not in i['name']]; rnd=random.Random(78)
for n,(a,b,f) in Y.chairs.items():
    if n in Y.TAKEN: continue
    x,y=Y.ahead((a,b,f),.08); i=json.loads(json.dumps(T)); i['name']='Inside_'+n
    i['worldIconPosition'].update(x=round(x,4),y=round(y,4),z=20.51); i['workspotPosition'].update(x=round(x,4),y=round(y,4),z=19.96); i['workspotRotation']['yaw']=round((f+360)%360-180,1); i['choiceUniqueID']=old.get('Inside_'+n) or rnd.randrange(2**29,2**32-1); J['interactions'].append(i)
for n,(a,b,f) in Y.BOOTH_SEATS.items():
    x,y,_=Y.world(a,b); i=json.loads(json.dumps(T)); i['name']='Inside_Booth_'+n
    i['worldIconPosition'].update(x=round(x,4),y=round(y,4),z=20.51); i['workspotPosition'].update(x=round(x,4),y=round(y,4),z=19.96); i['workspotRotation']['yaw']=round((f+360)%360-180,1); i['interactionRange']=1.7; i['choiceUniqueID']=old.get(i['name']) or rnd.randrange(2**29,2**32-1); J['interactions'].append(i)
seen=set()
for i in J['interactions']:
    while i['choiceUniqueID'] in seen: i['choiceUniqueID']=rnd.randrange(2**29,2**32-1)
    seen.add(i['choiceUniqueID'])
ids=[i['choiceUniqueID'] for i in J['interactions']]; assert len(set(ids))==len(ids)==76
open(p,'w',newline='\n').write(json.dumps(J))
