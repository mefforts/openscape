"""match.py LODS.json : makes the plainer shapes of a model the colour and the thickness of the richer one they take over from, so that nothing changes shade as you walk up to it.
The engine measures (scripts/selftest.gd lods(): godot --path game -- --selftest --lods, with PICS=folder, writes folder/lods.json): for every pair of shapes how much brighter the
richer one is, red green blue, and how much more of the picture it covers, seen from the distance at which they change places. What comes of it goes into world/matched.json, which tools/import_model.gd
puts into the vertex colours and the size of the leaf cards when a model is imported. Measuring and running this again takes care of what is left.
A model is imported again when its .import file changes: nothing here is animated, so the frames a second of its animation count how often that was needed."""
import json,re,sys,os
import numpy as np
from common import GAME
R=json.load(open(sys.argv[1]));mp=GAME+'/world/matched.json';M=json.load(open(mp)) if os.path.exists(mp) else {};n=0
for name,row in R.items():
    if name.startswith('rm_'): continue # furniture is never seen from far enough off
    p=f'{GAME}/models/{name}.glb.import'
    if not os.path.exists(p): continue
    col=np.ones(3);area=1.;old=M.get(name,{});new=dict(old)
    for s in row:
        col=col*np.clip(s[1:4],.3,2.6);area*=s[4]
        if np.abs(np.log(col)).max()<.05 and abs(np.log(area))<.15: continue
        was=old.get(s[0],[1,1,1,1]);k=np.clip(was[3]*area**.45 if abs(np.log(area))>=.15 else was[3],.68,1.5);new[s[0]]=[round(float(v),3) for v in [*np.clip(np.array(was[:3])*col,.25,2.6),k]]
    if new==old: continue
    M[name]=new;n+=1;t=open(p,encoding='utf8',newline='').read();f=int(re.search(r'animation/fps=(\d+)',t).group(1));open(p,'w',encoding='utf8',newline='').write(t.replace(f'animation/fps={f}',f'animation/fps={f+1}'))
open(mp,'w',newline='\n').write('{'+',\n'.join(json.dumps(k)+':'+json.dumps(v,separators=(',',':')) for k,v in sorted(M.items()))+'}\n');print('models to put right',n,'of',len(R))
