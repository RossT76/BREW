import math
O=(-561.73,918.74); u=(.57353,.81917); v=(-.81880,.57408); FZ=19.96
YA=-35.0  # yaw of a node whose +x runs along... local +y = +a
def world(a,b,z=0): return (O[0]+a*u[0]+b*v[0],O[1]+a*u[1]+b*v[1],FZ+z)
# yaw for "local +y points to": +a=-35, -a=145, +b(street)=55, -b(back wall)=-125
TO=dict(pa=-35.,ma=145.,pb=55.,mb=-125.)
L=[]; 
def put(m,a,b,z=0,yaw=145.,s=1.,app='default',col=None,name=None): L.append(dict(m=m,a=a,b=b,z=z,yaw=yaw,s=s,app=app,col=col,name=name or m.split('\\')[-1][:-5]))
K='base\\environment\\decoration\\furniture\\kitchen\\rich_kitchen_furniture\\'; C='brew\\counter\\'; IT='brew\\items\\models\\'
AF=17.44            # counter origin ; front face a=17.20, staff edge a=17.66
put(C+'showcase.mesh',17.22,11.3,0,145); put(C+'shelves.mesh',17.22,11.3,0,145)
put(C+'counter_a.mesh',AF,8.8,0,-35); put(C+'counter_a.mesh',AF,6.8,0,-35); put(C+'counter_c.mesh',AF,4.8,0,-35); put(C+'worktop.mesh',AF,8.8,0,-35); put(C+'front_board.mesh',AF,8.8,0,-35)
put(C+'gate.mesh',19.64,3.79,0,-125); put(C+'gate_cap.mesh',18.72,3.79,0,-125); put(C+'duckboard.mesh',17.84,11.15,0,-35)   # local +x runs towards +a
put(C+'end_panel.mesh',18.36,11.27,0,55); put(C+'front_logo.mesh',17.204,7.8,.55,145); put(C+'front_logo.mesh',17.204,5.6,.55,145)
put(C+'menu.mesh',19.63,7.4,2.75,145)   # the visible brick is 23 cm in front of the wall's own position (a 19.64)
B=19.66; W='rich_wood'
b=11.3
for k,(m,w) in enumerate((('rich_kitchen_furniutre_c',1.4),('rich_kitchen_furniutre_b',1.4),('rich_kitchen_furniutre_c',1.4),('rich_kitchen_furniutre_c',1.4),('rich_kitchen_furniutre_c',1.4),('rich_kitchen_furniutre_a',.61))):
    put(K+m+'.mesh',B,b,0,145,app=W); b=round(b-w,3)
EA='base\\environment\\decoration\\electronics\\appliances\\'
APP={}
def app(m,*x,**k): put('?'+m,*x,**k)
app('morgue_sink_a_tap_a',B-.14,9.55,.98,-35,.72)
app('coffee_machine_d_neokitsch',B-.45,7.9,1.0,-35); app('coffee_machine_a',B-.40,7.2,1.0,55); app('coffee_machine_a_pot_a',B-.40,7.2,1.034,55,.98); app('coffee_machine_c',B-.40,6.5,1.0,-125); app('coffee_machine_c_pot_a',B-.485,6.5,1.05,55)
app('kitchen_appliance_a',B-.45,5.7,1.0,145); app('kitchen_appliance_d',B-.45,11.0,1.0,145)
app('takeout_cup_stack_a_empty',B-.35,7.6,1.0,0); app('takeout_cup_stack_b_empty',B-.35,6.95,1.0,0); app('takeout_cup_stack_a_empty',B-.35,6.85,1.0,40); app('takeout_cup_stack_b_empty',B-.55,6.15,1.0,0)
app('kitchen_tray_a',B-.45,10.35,1.0,145); app('kitchen_tray_b',B-.45,4.9,1.0,145)
app('cash_register_a',17.43,8.35,1.112,-35); app('cash_register_a_drawer',17.48,8.35,1.120,-35)   # keys and drawer face the staff
put(C+'label_order.mesh',17.177,8.35,1.008,145); put(C+'label_pickup.mesh',17.177,4.22,1.008,145)
# finished orders at the pick-up end
app('kitchen_tray_a',17.42,4.78,1.112,55)
for m,a,bb,y in (('coffee',17.36,4.92,20),('coffee',17.50,4.90,80),('pastry',17.43,4.68,55),('sandwich',17.42,3.97,100)): put(IT+m+'.mesh',a,bb,1.125 if bb>4.5 else 1.112,y)
app('takeout_cup_stack_b_empty',17.5,5.25,1.112,0); app('takeout_cup_stack_a_empty',17.38,5.27,1.112,0)
# food display, three levels (glass front a=17.22, back a=17.70)
def row(m,b0,n,step,z,aa,yaw): 
    for k in range(n): put(IT+m+'.mesh',aa,b0-k*step,z,yaw+(k*37%11-5))
z0,z1,z2=.054,.366,.666
row('pastry',11.12,6,.2,z2,17.36,-125+90); row('pastry',11.12,6,.2,z2,17.52,-125+90); row('sandwich',9.80,5,.2,z2,17.36,145); row('sandwich',9.80,5,.2,z2,17.54,145)
row('sandwich',11.12,6,.2,z1,17.36,145); row('noodlepot',9.80,6,.16,z1,17.36,145); row('noodlepot',9.80,6,.16,z1,17.53,145)
row('water',11.14,9,.12,z0,17.36,145); row('water',11.14,9,.12,z0,17.50,145); row('tea',9.90,7,.14,z0,17.36,145); row('noodlepot',9.88,6,.16,z0,17.53,145)
app('decoset_food_tray_a',17.46,10.9,1.0,55); app('decoset_food_tray_c',17.46,9.3,1.0,55); app('mixed_fast_food_k_takeout',17.5,8.95-.02,1.0,145) 
# bins
BIN=C+'bin_clean.mesh'
bins=[(17.0,3.0),(12.27,-.48),(14.24,13.75)]   # pick up, vending machines, front doors
for (a,bb),yw in zip(bins,(145,55,-125)): put(BIN,a,bb,0,yw)   # the label is on the +y side: always towards the room
# tables: (a,b,[angles of the chairs seen from the table, room degrees])
TB='brew\\furniture\\bar_table_a.mesh'; CH='brew\\furniture\\bar_lounge_chair_a.mesh'; TS=.93; CS=.95; CD=.86
# 12 round tables, 4 chairs each: (name, a, b, [(chair angle, distance, how far the chair is turned)]) ; arrangement found by scatter.py
tables=[
 ('T1', 8.4, 7.88, [(35.3, 1.16, -6.4), (105.4, 1.13, -10.6), (209.7, 1.1, -2.0), (325.8, 1.16, 3.4)]),
 ('T2', 5.93, 5.68, [(4.0, 1.1, 9.1), (144.8, 1.1, 0.9), (217.8, 1.23, -4.4), (289.7, 1.2, -6.3)]),
 ('T3', 9.0, 4.99, [(42.3, 1.1, 6.0), (111.4, 1.1, 13.1), (215.7, 1.1, 2.2), (286.8, 1.1, -9.9)]),
 ('T4', 11.77, 4.25, [(53.7, 1.14, -7.7), (127.1, 1.1, 12.8), (196.3, 1.1, 1.6), (344.1, 1.1, -13.9)]),
 ('T5', 2.74, 4.86, [(45.2, 1.22, -0.7), (120.2, 1.11, -9.3), (232.9, 1.11, -5.0), (312.6, 1.13, -3.9)]),
 ('T6', 12.27, 7.36, [(59.3, 1.11, -5.7), (166.7, 1.22, 4.4), (238.3, 1.1, -0.5), (308.9, 1.1, -4.7)]),
 ('T7', 3.3, 8.38, [(74.6, 1.16, 3.3), (147.9, 1.19, 6.6), (217.8, 1.1, -13.1), (287.7, 1.1, -2.1)]),
 ('T8', 5.3, 9.1, [(27.5, 1.1, -7.8), (97.1, 1.1, -1.4), (247.2, 1.1, -10.3), (317.6, 1.11, 0.2)]),
 ('T9', 10.98, 10.48, [(130.9, 1.11, -0.3), (201.2, 1.12, -2.4), (271.1, 1.1, -8.4), (340.5, 1.15, -3.2)]),
 ('T10', 2.5, 11.87, [(42.6, 1.24, -8.7), (111.7, 1.1, -10.8), (253.9, 1.12, 1.8), (328.9, 1.15, -8.9)]),
 ('T11', 8.79, 12.06, [(35.8, 1.23, 9.4), (109.3, 1.21, 5.7), (188.1, 1.1, -15.0), (261.2, 1.18, 2.2)]),
 ('T12', 6.01, 12.62, [(32.1, 1.11, -8.8), (147.5, 1.1, 0.3), (217.3, 1.21, 0.3), (286.3, 1.1, -15.0)]),
 ('T13', 0.77, 1.72, [(37.8, 1.17, -6.4), (166.7, 1.18, 1.9), (243.3, 1.16, -13.3), (327.1, 1.11, 5.2)]),
 ('T14', 4.18, 1.22, [(38.3, 1.12, 9.1), (113.4, 1.1, -3.6), (214.3, 1.1, 3.4), (303.0, 1.17, 2.0)]),
 ('T15', 7.41, 0.78, [(31.2, 1.21, -3.2), (105.5, 1.14, -6.9), (204.3, 1.11, -15.0), (307.9, 1.13, 11.3)]),
]
chairs={}; TAKEN={'T1_1':.98,'T1_3':.98,'T3_2':1.08,'T2_1':1.08}; CDV=1.15   # free chairs stand as far from the table as the patio ones, so V has room
for n,a,bb,an in tables:
    put(TB,a,bb,0,55+37*len(chairs),TS,name='Inside_Table_'+n)
    for k,(g,far,turn) in enumerate(an):
        r=math.radians(g); tk=f'{n}_{k+1}' in TAKEN; cd=TAKEN.get(f'{n}_{k+1}',far); ca,cb=a+cd*math.cos(r),bb+cd*math.sin(r); da,db=-math.cos(r),-math.sin(r)
        wx,wy=da*u[0]+db*v[0],da*u[1]+db*v[1]; f=math.degrees(math.atan2(-wx,wy))+(0 if tk else turn)  # yaw the sitter looks along
        chairs[f'{n}_{k+1}']=(ca,cb,f); put(CH,ca,cb,0,f+90,CS,name=f'Inside_Chair_{n}_{k+1}')
def ahead(c,d): # point d in front of a chair centre
    ca,cb,f=c; w=(-math.sin(math.radians(f)),math.cos(math.radians(f))); x,y,z=world(ca,cb); x+=w[0]*d; y+=w[1]*d; return x,y
def ab(x,y): 
    dx,dy=x-O[0],y-O[1]; return dx*u[0]+dy*u[1],dx*v[0]+dy*v[1]
TT=.8*TS
def onTable(m,ch,d,side,yaw=0):
    x,y=ahead(chairs[ch],d); f=math.radians(chairs[ch][2]); x+=math.cos(f)*side; y+=math.sin(f)*side; a,b=ab(x,y); put(IT+m+'.mesh',a,b,TT,yaw)
# guests: workspot, position, yaw
def seat(ch,d=.20): x,y=ahead(chairs[ch],d); a,b=ab(x,y); return a,b,chairs[ch][2]
NP=[('barista','rag',17.96,5.95,145.,'f','stand_bar_lean0__rh_on_rag__01'),('server','glass',18.22,8.0,145.,'m','stand__lh_glass_rh_rag__01'),
 ('browse','wait',16.25,9.9,-35.,'m',None),('pickup','phone_stand',16.35,5.1,-35.,'f','stand__2h_phone__03'),
 ('eat',"burger",*seat('T1_1'),'m',None),('chat','lean',*seat('T1_3'),'f',None),('phone','phone_sit',*seat('T3_2',.24),'f','sit_chair_lean180__2h_phone__01'),('tablet','tablet',*seat('T2_1',.24),'f','sit_chair_lean180__read_tablet__01')]
onTable('coffee','T1_1',.74,.25); onTable('coffee','T1_3',.67,-.24); onTable('pastry','T1_3',.72,.12,30); onTable('tea','T3_2',.73,.22); onTable('coffee','T2_1',.76,-.2); onTable('sandwich','T2_1',.80,.1,70)
# colliders: centre a,b, half sizes along a,b, half height
STAFF_Z=.08   # the staff stand on the duckboard, so their hands reach the worktop
BOX=[('Duckboard',18.27,7.75,.43,3.4,.04),('Counter_Front',17.37,7.55,.18,3.77,.556),('Counter_Gate',18.42,3.80,1.22,.04,.52),('Counter_End',18.36,11.27,.66,.05,.53),('Counter_Back',19.22,7.50,.46,3.82,.525)]
LIGHT=[('Counter_Front_Light_1',15.7,9.6,2.6,200,4.5),('Counter_Front_Light_2',15.7,7.2,2.6,200,4.5),('Counter_Front_Light_3',15.7,4.8,2.6,200,4.5),('Counter_Light_1',17.9,10.0,2.6,260,5.5),('Counter_Light_2',17.9,7.6,2.6,260,5.5),('Counter_Light_3',17.9,5.0,2.6,260,5.5),('Display_Light_1',17.40,10.6,.93,30,1.2),('Display_Light_2',17.40,9.5,.93,30,1.2)]+[(f'Tables_Light_{i_+1}',a_,b_,2.5,190,4.6) for i_,(a_,b_) in enumerate(((3.4,6.6),(7.2,6.5),(11.2,6.2),(4.3,10.6),(7.4,10.2),(10.8,9.0),(0.9,1.5),(4.2,1.4),(7.4,1.2)))]

# booths along the right wall (its visible brick is at a -1.15): single bench, table, back-to-back bench, ... single bench
BS=.92; BA=-1.14+BS; HD=.66*BS; SD=.76*BS; TW=1.04*BS; GAP=TW+.30; N_BOOTH=4; B0=3.25
BO='brew\\booth\\'; BOOTH_SEATS={}; BOOTH_BOX=[]
def bench(kind,b,yaw,name): put(BO+kind+'.mesh',BA,b,0,yaw,BS,name=name)
b=B0; bench('booth_single',b,55,'Booth_Bench_1'); BOOTH_BOX+=[('Booth_Seat_1',BA,b+SD/2,BS,SD/2,.20),('Booth_Back_1',BA,b+.13,BS,.13,.50)]
put(C+'front_logo.mesh',BA+BS+.006,b+.39,.305,-35,.48)
for k in range(1,N_BOOTH+1):
    f=b+(SD if k==1 else HD); t=f+GAP/2; e=f+GAP
    put(BO+'booth_table.mesh',-.46,t,0,-35,(.44,.60,BS),name=f'Booth_Table_{k}'); put(BO+'booth_top.mesh',-.46,t,.8*BS,-35,(BS,.85,1.0),name=f'Booth_Top_{k}')
    BOOTH_BOX.append((f'Booth_Table_{k}',-.56,t,.52,.22,.37)); LIGHT.append((f'Booth_Light_{k}',.1,t,2.1,150,3.6))
    if k<N_BOOTH:
        c=e+HD; bench('booth_double',c,55,f'Booth_Bench_{k+1}'); BOOTH_BOX+=[(f'Booth_Seat_{k+1}',BA,c,BS,HD,.20),(f'Booth_Back_{k+1}',BA,c,BS,.17,.50)]; n=c
    else:
        n=e+SD; bench('booth_single',n,-125,f'Booth_Bench_{k+1}'); BOOTH_BOX+=[(f'Booth_Seat_{k+1}',BA,n-SD/2,BS,SD/2,.20),(f'Booth_Back_{k+1}',BA,n-.13,BS,.13,.50)]
    for q in ((n-.36,n+.36) if k<N_BOOTH else (n-.39,)): put(C+'front_logo.mesh',BA+BS+.006,q,.305,-35,.48)
    # one easy-to-reach seat at the open end of each bench ; V's place is .14 m behind the bench's front edge
    BOOTH_SEATS[f'B{k}_1']=(.46,f-.14,55.); BOOTH_SEATS[f'B{k}_2']=(.46,e+.14,-125.)
    b=n
B_END=b; BOX+=BOOTH_BOX

# a lantern on every table inside, like the ones on the patio, and an ashtray on about 30% of them
LAN='base\\environment\\decoration\\lighting\\lanterns\\japanese_lantern\\japanese_lantern_b.mesh'; ASH='westbrook_club\\props\\ashtray_kitsch_custom.mesh'
_tops=[(n_,a_,b_,TT) for n_,a_,b_,_c in tables]+[(e['name'],e['a'],e['b'],e['z']+.022) for e in L if e['name'].startswith('Booth_Top_')]
for i_,(n_,a_,b_,z_) in enumerate(_tops):
    put(LAN,a_,b_,z_,(i_*47)%90,.5,app='emissive',name='Inside_Lantern_'+n_); LIGHT.append(('Inside_Lantern_Light_'+n_,a_,b_,z_+.14,25,2.5))
SMOKE={'T5':'burgundy','T8':'black','T11':'gold','T14':'black','Booth_Top_2':'burgundy','Booth_Top_4':'gold'}
for i_,(n_,a_,b_,z_) in enumerate(_tops):
    if n_ in SMOKE: g_=math.radians(70*i_); put(ASH,a_+.26*math.cos(g_),b_+.22*math.sin(g_),z_,i_*31,app=SMOKE[n_],name='Inside_Ashtray_'+n_)
