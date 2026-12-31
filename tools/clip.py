#!/usr/bin/env python3
"""clip.py OUT.gif VIEW [seconds=5] [fps=15] [WxH=960x540] [key=value...] : a moving picture of a named view (tools/views.json).

Time in the game advances by exactly one frame per picture, so slow machines give the same clip. GODOT as for views.py."""
import sys,os,json,glob,subprocess
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from views import R,godot
def main():
    out,name=sys.argv[1:3];o=dict(a.split('=',1) for a in sys.argv[3:]);fps=int(o.pop('fps',15));n=int(float(o.pop('seconds',5))*fps);size=o.pop('size','960x540')
    v=dict(json.load(open(R+'/tools/views.json'))[name]);v.update({k:float(x) for k,x in o.items()});os.makedirs(R+'/.cache/clip',exist_ok=True);b=f'{R}/.cache/clip/{name}'
    for f in glob.glob(b+'.*'): os.remove(f)
    v.update(out=b,clip=n);json.dump([v],open(b+'.json','w'))
    q=subprocess.Popen([godot(),'--path',R+'/game','--position','6000,3000','--audio-driver','Dummy','--resolution',size,'--fixed-fps',str(fps),'--','--shots='+b+'.json'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',errors='replace')
    try: log=q.communicate(timeout=150)[0]
    except subprocess.TimeoutExpired: subprocess.run(['taskkill','/F','/T','/PID',str(q.pid)],capture_output=True) if os.name=='nt' else q.kill();log=q.communicate()[0]
    print('\n'.join(l for l in log.splitlines() if 'SCRIPT' in l or 'SHADER' in l)[:900]);F=[Image.open(f).convert('RGB') for f in sorted(glob.glob(b+'.*.jpg'))]
    if not F: sys.exit('NOT RENDERED')
    if out.endswith('.gif'): M=Image.new('RGB',(F[0].width,F[0].height));k=4;[M.paste(F[(i*len(F))//16].resize((M.width//k,M.height//k)),(i%k*(M.width//k),i//k*(M.height//k))) for i in range(16)];pal=M.quantize(255,method=Image.Quantize.FASTOCTREE);F=[f.quantize(palette=pal,dither=Image.Dither.FLOYDSTEINBERG) for f in F];F[0].save(out,save_all=True,append_images=F[1:],duration=1000//fps,loop=0)
    else: F[0].save(out,save_all=True,append_images=F[1:],duration=1000//fps,loop=0,quality=78,method=3)
    print(out,len(F),'frames',os.path.getsize(out)//1024,'KB')
if __name__=='__main__': main()
