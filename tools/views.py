#!/usr/bin/env python3
"""views.py SHEET.png WxH name... : render named views (tools/views.json) and tile them into one contact sheet."""
import json,sys,subprocess,os
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));V=json.load(open(R+'/tools/views.json'));out,size,names=sys.argv[1],sys.argv[2],sys.argv[3:]
os.makedirs(R+'/.cache/v',exist_ok=True);L=[]
for n in names:
    base,*mods=n.split('@');v=dict(V[base])
    for m in mods:k,x=m.split('=',1);v[k]=float(x) if x.replace('.','',1).replace('-','',1).isdigit() else x.replace('_',' ')
    v['out']=f'{R}/.cache/v/{n.replace("@","_").replace("=","-")}.png';L.append(v)
j=f'{R}/.cache/v/{os.path.basename(out)}.json';json.dump(L,open(j,'w'))
for v in L:
    if os.path.exists(v['out']):os.remove(v['out'])
print(subprocess.run([R+'/tools/shoot.sh',j,size],capture_output=True,text=True).stdout)
W,H=map(int,size.split('x'));c=1 if len(L)==1 else 2;im=Image.new('RGB',(W*c,H*((len(L)+c-1)//c)))
for i,v in enumerate(L):
    if os.path.exists(v['out']):im.paste(Image.open(v['out']).convert('RGB'),(W*(i%c),H*(i//c)))
im.save(out)
