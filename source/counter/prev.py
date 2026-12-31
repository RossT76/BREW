import sys; sys.path[:0]=['/tmp/c','/tmp/k','/tmp/n']; import sheet; from sheet import *; import own,layout as Y,os
from mathutils import Vector
reset(); s=bpy.context.scene; s.cycles.samples=24; s.world.node_tree.nodes['Background'].inputs[1].default_value=.35
def flat(n,c,e=0,rough=.5):
    if n in M: return M[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*c,1); p.inputs['Roughness'].default_value=rough; M[n]=m; return m
def img(n,f,e=0):
    if n in M: return M[n]
    m=flat(n,(1,1,1)); t=m.node_tree; i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(f); p=t.nodes['Principled BSDF']; t.links.new(i.outputs[0],p.inputs['Base Color']); i.image.alpha_mode='CHANNEL_PACKED'; t.links.new(i.outputs[1],p.inputs['Alpha'])
    if e: t.links.new(i.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    return m
BRW=(.0231,.0086,.0052);ORG=(.5776,.0844,.0048)
def obj(P,I,m,loc,yaw,sc,UV=None):
    me=bpy.data.meshes.new('o'); me.from_pydata(P.tolist(),[],[list(map(int,t))[::-1] for t in I]); me.materials.append(m)
    if UV is not None:
        l=me.uv_layers.new()
        for k,lp in enumerate(me.loops): l.data[k].uv=UV[lp.vertex_index]
    o=bpy.data.objects.new('o',me); o.location=loc; o.rotation_euler.z=math.radians(yaw); o.scale=sc if isinstance(sc,tuple) else (sc,)*3; bpy.context.collection.objects.link(o)
SRC=dict(bin_clean='brew_bin',booth_single='diner_sofa_01_c',booth_double='diner_sofa_01_a',booth_table='bar_table_f',showcase='showcase_b',counter_a='bar_counter_03_b',counter_b='bar_counter_03_b',counter_c='bar_counter_03_h',counter_door='bar_counter_03_swing_door')
def pick(mn,n,own_):
    l=mn.lower()
    if 'glass' in l: 
        if 'g' not in M:
            m=bpy.data.materials.new('g'); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Alpha'].default_value=.12; M['g']=m
        return M['g']
    if 'sofa' in l: return flat('lea',ORG,rough=.45)
    if n=='bin_clean': return flat('org',ORG)
    if own_ and 'bar_table' not in l: return flat('org',ORG) if 'emis' in l else flat('brw',BRW,rough=.35)
    if 'furniture_mat' in l: return flat('kw',(.13,.05,.02),rough=.3)
    if 'table' in l or 'loung' in l or 'bin' in l: return flat('brw2',(.05,.02,.012))
    return mat(mn)
cache={}
for e in Y.L:
    n=e['m'].split('\\')[-1].replace('?','').replace('.mesh',''); loc=(e['a'],e['b'],e['z'])
    # room frame: a->x, b->y : world yaw 145 (faces -a) ; room yaw = yaw - (-35) - 90 mirrored? handled by using world coords
    loc=Y.world(e['a'],e['b'],e['z']); loc=(loc[0]-Y.O[0],loc[1]-Y.O[1],e['z'])
    if n in own.OWN:
        k,q=own.OWN[n]; P,U,N,T,I=own.arrays(q); obj(P,I,img('signs','/tmp/c/signs_rgba.png',.35) if k=='signs' else img('wood','/tmp/c/wood.png'),loc,e['yaw'],e['s'],U); continue
    if 'items\\models' in e['m']:
        import json
        D=json.load(open(f'/tmp/n/ij/{n}.mesh.json'))['Data']['RootChunk']; 
        for P,I,mn in load(n,None,'/tmp/n/ij')[0]: obj(P,I,flat('it_'+n,dict(coffee=ORG,tea=(.55,.2,.05),water=(.5,.7,.8),pastry=(.6,.3,.08),sandwich=(.75,.5,.25),noodlepot=(.8,.65,.45))[n]),loc,e['yaw'],e['s'])
        continue
    if n in('japanese_lantern_b','ashtray_kitsch_custom'):
        h,w=(.27,.07) if n[0]=='j' else (.05,.07); q=[(x,y,z) for z in(0,h) for x,y in((-w,-w),(w,-w),(w,w),(-w,w))]; obj(np.array(q,float),[(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),(1,5,6),(1,6,2),(2,6,7),(2,7,3),(3,7,4),(3,4,0)],flat(n,(1,.85,.6) if n[0]=='j' else (.02,.01,.01)),loc,e['yaw'],1); continue
    jd='/tmp/n/ij' if n=='bin_clean' else '/tmp/bo/j' if os.path.exists(f'/tmp/bo/j/{SRC.get(n,n)}.mesh.json') and n.startswith('booth') else '/tmp/n/ij' if os.path.exists(f'/tmp/n/ij/{n}.mesh.json') else '/tmp/k/j'
    for P,I,mn in load(SRC.get(n,n),e['app'] if n not in SRC else None,jd)[0]: obj(P,I,pick(mn,n,n in SRC),loc,e['yaw'],e['s'])
# room
def slab(a0,b0,a1,b1,z0,z1,c,n):
    Pp=[]; 
    for a,b,z in [(a0,b0,z0),(a1,b0,z0),(a1,b1,z0),(a0,b1,z0),(a0,b0,z1),(a1,b0,z1),(a1,b1,z1),(a0,b1,z1)]: w=Y.world(a,b,0); Pp.append((w[0]-Y.O[0],w[1]-Y.O[1],z))
    obj(np.array(Pp),[(0,1,2),(0,2,3),(4,6,5),(4,7,6),(0,4,5),(0,5,1),(1,5,6),(1,6,2),(2,6,7),(2,7,3),(3,7,4),(3,4,0)],flat(n,c),(0,0,0),0,1)
slab(-1.4,-1,19.9,14.2,-.05,0,(.25,.22,.2),'fl'); slab(19.64,-1,20,14.2,0,5.7,(.35,.33,.32),'wl'); slab(-1.4,-1.1,20,-1,0,5.7,(.3,.28,.27),'wb'); slab(-1.3,-1,-1.15,14.2,0,5.7,(.35,.33,.32),'wr'); slab(9.8,-1,14.7,-.1,0,2,ORG,'vend')
# people as bone tubes
import fkpose
SUB=dict(lean='sit_chair__2h_on_lap__01',burger='sit_chair_table_lean0__2h_cutlery__01',wait='stand__2h_on_sides__01')
files={}
for f in glob.glob('/tmp/n/an/j/*.json'):
    fem='female' in f
    try:
        for x in fkpose.names(f[:-11]): files.setdefault((x,fem),f[:-11])
    except Exception: pass
for who,ws,a,b,yaw,sx,an in Y.NP:
    fem=sx=='f'; an=an or SUB[ws]; 
    if (an,fem) not in files: fem=not fem
    B,par,Pp=fkpose.pose(files[(an,fem)],an,.5,fem); w=Y.world(a,b); base=Vector((w[0]-Y.O[0],w[1]-Y.O[1],Y.STAFF_Z if who in('barista','server') else 0)); r=math.radians(yaw); R=lambda p:Vector((p[0]*math.cos(r)-p[1]*math.sin(r),p[0]*math.sin(r)+p[1]*math.cos(r),p[2]))+base
    keep=[i for i,n in enumerate(B) if n in('Hips','Spine','Spine1','Spine2','Spine3','Neck','Neck1','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','LeftToeBase','RightUpLeg','RightLeg','RightFoot','RightToeBase')]
    m=flat('ppl'+sx,(.1,.3,.7) if sx=='m' else (.7,.1,.35))
    for i in keep:
        j=par[i]
        if j in keep:
            p,q=R(Pp[i]),R(Pp[j]); d=p-q; rad=.045 if 'Arm' in B[i] or 'Hand' in B[i] else .075 if 'Leg' in B[i] or 'Foot' in B[i] else .12
            if d.length<.01: continue
            bpy.ops.mesh.primitive_cylinder_add(radius=rad,depth=d.length+rad,location=(p+q)/2,rotation=d.to_track_quat('Z','Y').to_euler(),vertices=12); bpy.context.object.data.materials.append(m)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.115,location=R(Pp[B.index('Head')])+Vector((0,0,.08))); bpy.context.object.data.materials.append(m)
for n,a,b,z,i,rad in Y.LIGHT:
    w=Y.world(a,b,0); l=bpy.data.lights.new(n,'POINT'); l.energy=i*.22; l.color=(1,.8,.55); l.shadow_soft_size=.1; o=bpy.data.objects.new(n,l); o.location=(w[0]-Y.O[0],w[1]-Y.O[1],z); bpy.context.collection.objects.link(o)
def view(a,b,z,ta,tb,tz,out,lens=24):
    p=Y.world(a,b); t=Y.world(ta,tb); cam((p[0]-Y.O[0],p[1]-Y.O[1],z),(t[0]-Y.O[0],t[1]-Y.O[1],tz),lens=lens,res=(1300,760)); bpy.context.scene.render.filepath=out; bpy.ops.render.render(write_still=True)
V=dict(gate=(16.0,1.4,1.75,18.3,4.6,.75),backr=(9.6,3.1,2.2,1.5,2.6,.3),till3=(15.2,7.9,1.65,17.6,8.1,1.15),all=(13.6,12.9,4.6,4.4,6.4,.2),plan=(7.2,7.9,17,7.2,8,0),bend=(2.9,4.6,1.5,.3,5.9,.35),pk2=(14.4,4.0,1.75,17.9,5.0,.95),till2=(15.4,7.7,1.68,18.2,7.75,1.35),back2=(18.65,4.6,1.7,17.7,6.3,.95),back=(18.55,3.9,1.75,17.6,7.0,.9),pick=(14.6,3.4,1.75,17.9,5.0,.8),seat=(.25,3.9,1.15,.1,5.3,.75),booth=(4.6,4.2,1.9,-.6,8.4,.6),over=(8.6,8,4.2,1.2,8.2,.3),door=(11.8,13.6,1.75,17.6,6.6,1.0),front=(12.6,7.4,1.7,19,7.4,1.1),tables=(12.5,9,2.6,4,8,.5),top=(15.6,7.5,5.4,18.4,7.4,.6),staff=(18.7,3.0,2.1,18.2,8,.9))
for k in sys.argv[1:] or V: view(*V[k],f'/tmp/c/p_{k}.png')
