import sys; sys.path[:0]=['/tmp/c']; import own,layout as Y,json,copy,io,base64,os,glob,re,math; from own import *; from PIL import Image
OUT='/tmp/c/out/'; 
def save(p,D): p=OUT+p.replace('\\','/')+'.json'; os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(D,open(p,'w'))
# ---- textures
def xbm(im,p,comp='TCM_DXTAlpha'):
    im=im.convert('RGBA').transpose(Image.FLIP_TOP_BOTTOM); w,h=W0=im.size; mips=[]
    while min(w,h)>=8:
        f=io.BytesIO(); im.resize((w,h),Image.BOX).save(f,'DDS',pixel_format='DXT5'); d=f.getvalue()[128:]; assert len(d)==w*h; mips.append((w,h,d)); w//=2;h//=2
    t=json.load(open('/tmp/b8/j/glow_d.xbm.json')); r=t['Data']['RootChunk']; r['width'],r['height']=W0; r['setup']['compression']=comp; b=r['renderTextureResource']['renderResourceBlobPC']['Data']; hh=b['header']; hh['sizeInfo'].update(width=W0[0],height=W0[1]); M=[];o=0;tpl=hh['mipMapInfo'][0]
    for w,h,dd in mips: x=copy.deepcopy(tpl); x['layout'].update(rowPitch=w*4,slicePitch=w*h); x['placement'].update(offset=o,size=w*h); o+=w*h; M.append(x)
    hh['mipMapInfo']=M; hh['textureInfo'].update(dataAlignment=16,mipCount=len(M),sliceSize=o,textureDataSize=o); b['textureData']['Bytes']=base64.b64encode(b''.join(x[2] for x in mips)).decode(); save(p,t)
if __name__=='__main__':
    xbm(Image.open('/tmp/c/signs_rgba.png'),'brew\\counter\\signs_d.xbm'); xbm(Image.open('/tmp/c/wood.png'),'brew\\counter\\wood_d.xbm')
    for n in OWN:
        D=build(n)
        if n=='front_logo': m=D['Data']['RootChunk']['localMaterialBuffer']['materials'][0]; m['enableMask']=1
        save(f'brew\\counter\\{n}.mesh',D)
    # ---- mlsetups in BREW brown
    TM={'plastic_tech_01_300':1,'plastic_tech_glossy_01_300':1}
    for src,dst in (('ml_bar_counter_03_wood02','ml_counter'),('ml_showcase_black_black','ml_showcase')):
        D=json.load(open(f'/tmp/n/t/j/{src}.mlsetup.json')); k=0
        for l in D['Data']['RootChunk']['layers']:
            m=l['material']['DepotPath']['$value'].split('\\')[-1].split('.')[0]
            if m in TM: l['material']['DepotPath']['$value']=f'brew\\furniture\\materials\\{m}.mltemplate'; l['colorScale']=cn('brew_brown'); k+=1
        print(dst,'recoloured layers',k); save(f'brew\\counter\\{dst}.mlsetup',D)
    # ---- counter and display copies
    orange=mb([tex('BaseColor',E_+'white.xbm'),{'$type':'Vector4','BaseColorScale':{'$type':'Vector4','W':1,'X':.5775804,'Y':.0843762,'Z':.004777}},tex('Normal',E_+'normal.xbm'),tex('Roughness',E_+'white.xbm'),fl('RoughnessScale',.55),fl('MetalnessScale',0)])
    for src,dst,ml,ap in (('bar_counter_03_b','counter_a','ml_counter','default'),('bar_counter_03_h','counter_c','ml_counter','default'),('bar_counter_03_swing_door','counter_door','ml_counter','default'),('showcase_b','showcase','ml_showcase','black_black')):
        D=json.load(open(f'/tmp/k/j/{src}.mesh.json')); r=D['Data']['RootChunk']; A=[a for a in r['appearances'] if a['Data']['name']['$value']==ap][0]; A['Data']['name']=cn('default'); r['appearances']=[A]
        used={c['$value'] for c in A['Data']['chunkMaterials']}; ms=r['localMaterialBuffer']['materials']; log=[]
        for e in r['materialEntries']:
            n=e['name']['$value']
            if n not in used: continue
            assert e['isLocalInstance'],n; m=ms[e['index']]
            if 'multilayered' in m['baseMaterial']['DepotPath']['$value']:
                for x in m['values']:
                    if 'MultilayerSetup' in x: x['MultilayerSetup']=res(f'brew\\counter\\{ml}.mlsetup'); log.append(n)
            elif 'emissive' in n: ms[e['index']]=copy.deepcopy(orange); log.append(n)
        if dst=='showcase':
            for c in A['Data']['chunkMaterials']:
                if 'stickers' in c['$value']: c['$value']='xx_glass'
        print(dst,used,'changed',log); save(f'brew\\counter\\{dst}.mesh',D)

    # ---- booths
    MT='brew\\furniture\\materials\\'
    D=json.load(open('/tmp/bo/bt/leather_standard_clean_01_30.mltemplate.json')); L_=D['Data']['RootChunk']['overrides']['colorScale']
    src=[o for o in json.load(open('/tmp/bo/bt/enameled_metal_clean_01_30.mltemplate.json'))['Data']['RootChunk']['overrides']['colorScale'] if o['n']['$value']=='brew_orange'][0]; L_.append(copy.deepcopy(src)); save(MT+'leather_booth.mltemplate',D)
    D=json.load(open('/tmp/bo/t/j/ml_diner_sofa_01_c.mlsetup.json'))
    for l in D['Data']['RootChunk']['layers']:
        m=l['material']['DepotPath']['$value'].split('\\')[-1].split('.')[0]
        if m.startswith('leather'): l['material']['DepotPath']['$value']=MT+'leather_booth.mltemplate'; l['colorScale']=cn('brew_orange')
        elif m.startswith('plastic_scraped'): l['material']['DepotPath']['$value']=MT+'plastic_scraped_01_300.mltemplate'; l['colorScale']=cn('brew_brown')
        elif m.startswith('dirt') or 'rusty' in m: l['opacity']=.3
    save('brew\\booth\\ml_booth.mlsetup',D)
    tb=json.load(open('/tmp/n/ij/bar_table_a.mesh.json'))['Data']['RootChunk']; tm={e['name']['$value']:tb['localMaterialBuffer']['materials'][e['index']] for e in tb['materialEntries'] if e['isLocalInstance']}
    for src_,dst in (('diner_sofa_01_a','booth_double'),('diner_sofa_01_c','booth_single'),('bar_table_f','booth_table')):
        D=json.load(open(f'/tmp/bo/j/{src_}.mesh.json')); r=D['Data']['RootChunk']; A=[a for a in r['appearances'] if a['Data']['name']['$value']=='default'][0]; r['appearances']=[A]; used={c['$value'] for c in A['Data']['chunkMaterials']}; lb=r['localMaterialBuffer']; ms=lb.get('materials') if lb.get('materials') else None; log=[]
        for e in r['materialEntries']:
            n=e['name']['$value']
            if n not in used: continue
            assert e['isLocalInstance'],n
            get=lambda:ms[e['index']] if ms else r['preloadLocalMaterialInstances'][e['index']]['Data']
            if n=='VFX': 
                if ms: ms[e['index']]=copy.deepcopy(tm['VFX'])
                else: r['preloadLocalMaterialInstances'][e['index']]['Data']=copy.deepcopy(tm['VFX'])
                log.append(n)
            else:
                for x in get()['values']:
                    if 'MultilayerSetup' in x: x['MultilayerSetup']=res('brew\\furniture\\ml_bar_table.mlsetup' if dst=='booth_table' else 'brew\\booth\\ml_booth.mlsetup'); log.append(n)
        assert set(log)==used,(used,log); print(dst,log); save(f'brew\\booth\\{dst}.mesh',D)
    save('brew\\booth\\booth_top.mesh',build('booth_top'))

    # ---- clean bins for inside (same model, no dirt or rust)
    D=json.load(open('/tmp/bo/bt/ml_bin.mlsetup.json'))
    for l in D['Data']['RootChunk']['layers']:
        if re.search('dirt|dust|rust|grime|mud|stain|oil',l['material']['DepotPath']['$value'].split('\\')[-1]): l['opacity']=0.0
    save('brew\\counter\\ml_bin_clean.mlsetup',D)
    D=json.load(open('/tmp/n/ij/brew_bin.mesh.json')); r=D['Data']['RootChunk']; n=0
    for m in r['preloadLocalMaterialInstances']:
        for v in m['Data']['values']:
            if 'MultilayerSetup' in v: v['MultilayerSetup']=res('brew\\counter\\ml_bin_clean.mlsetup'); n+=1
    assert n==1; save('brew\\counter\\bin_clean.mesh',D)
