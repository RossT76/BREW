# Gives the BREW robot the normal civilian walk. The injured-leg walks stay as the game has them (user, 30 Dec 2026). In: brew_robot.ent.json (WolvenKit "convert serialize"). Usage: walk_anims.py in out
import json,sys,re
CIV='base\\animations\\npc\\generic_characters\\male_average\\locomotion\\man_average_civilian_locomotion.anims'
BAD=re.compile(r'(ma_android_unarmed_locomotion_patrolling|ma_android_locomotion_patrolling)\.anims$')
d=json.load(open(sys.argv[1])); n=0
def w(o):
    global n
    if isinstance(o,dict):
        if o.get('$type')=='animAnimSetupEntry':
            p=o['animSet']['DepotPath']
            if BAD.search(p['$value']): p['$value']=CIV; n+=1
        for v in o.values(): w(v)
    elif isinstance(o,list):
        for v in o: w(v)
w(d); print('entries changed',n); json.dump(d,open(sys.argv[2],'w'))
