#!/usr/bin/env python3
"""views.py SHEET.png WxH name... : render named views (tools/views.json) and tile them into one contact sheet.

A name can carry changes: d_lake2@h=21@w=Mist. --keep=DIR also copies each full-size picture to DIR, for before/after pairs.
On Windows this runs Godot directly on the graphics card; set GODOT to its path if it is not on PATH. Elsewhere it goes through shoot.sh."""
import json,sys,subprocess,os,shutil
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
def godot():
    g=os.environ.get('GODOT') or shutil.which('godot')
    if not g: sys.exit('Godot not found: set GODOT to the path of the 4.8 executable')
    return g
def shoot(j,size):
    if os.name!='nt': return subprocess.run([R+'/tools/shoot.sh',j,size],capture_output=True,text=True).stdout
    q=subprocess.Popen([godot(),'--path',R+'/game','--position','6000,3000','--audio-driver','Dummy','--resolution',size,'--','--shots='+j],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    try: out,_=q.communicate(timeout=int(os.environ.get('LIMIT','140')))
    except subprocess.TimeoutExpired: subprocess.run(['taskkill','/F','/T','/PID',str(q.pid)],capture_output=True);out,_=q.communicate();out+='\nNOT RENDERED: stopped after the time limit' # a script error leaves the game waiting for ever
    p=subprocess.CompletedProcess(q.args,q.returncode,out,'')
    seen=dict.fromkeys(l for l in (p.stdout+p.stderr).splitlines() if any(k in l for k in('shot ','prof ','cost ','ERROR','error','NVIDIA','Intel','at: '))and 'leaked' not in l and 'Pages in use' not in l)
    return '\n'.join(list(seen)[:40])
def main():
    keep=[a[7:] for a in sys.argv if a.startswith('--keep=')];a=[a for a in sys.argv[1:] if not a.startswith('--')]
    V=json.load(open(R+'/tools/views.json'));out,size,names=a[0],a[1],a[2:];os.makedirs(R+'/.cache/v',exist_ok=True);L=[]
    for n in names:
        base,*mods=n.split('@');v=dict(V[base])
        for m in mods:k,x=m.split('=',1);v[k]=float(x) if x.replace('.','',1).replace('-','',1).isdigit() else x.replace('_',' ')
        v['out']=f'{R}/.cache/v/{n.replace("@","_").replace("=","-")}.png';L.append(v)
    j=f'{R}/.cache/v/{os.path.basename(out)}.json';json.dump(L,open(j,'w'))
    for v in L:
        if os.path.exists(v['out']):os.remove(v['out'])
    print(shoot(j,size));W,H=map(int,size.split('x'));c=1 if len(L)==1 else 2;im=Image.new('RGB',(W*c,H*((len(L)+c-1)//c)));miss=[]
    for i,v in enumerate(L):
        if not os.path.exists(v['out']):miss.append(names[i]);continue
        p=Image.open(v['out']).convert('RGB');im.paste(p if p.size==(W,H) else p.resize((W,H),Image.LANCZOS),(W*(i%c),H*(i//c)))
        for k in keep:os.makedirs(k,exist_ok=True);shutil.copy(v['out'],k)
    im.save(out,**({'quality':90} if out.endswith('.jpg') else {}))
    if miss: sys.exit('NOT RENDERED: '+' '.join(miss))
if __name__=='__main__': main()
