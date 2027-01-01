"""What one sees through the doors of game/world/patchwork.json: a picture from just outside each of them, as its other side shows it (game/shaders/gate.gdshader). Run after patchwork.py, or whenever the country round a door has changed:  python tools/gatepics.py [number...]
Output: game/models/gates/gNN.webp"""
import sys,os,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import views
def main():
    os.environ['LIMIT']='1500';J=json.load(open(views.R+'/game/world/patchwork.json'));A=J['here']+J['there']+J['more'];L=[];out=views.R+'/game/models/gates';os.makedirs(out,exist_ok=True);os.makedirs(views.R+'/.cache/v',exist_ok=True)
    for i in [int(a) for a in sys.argv[1:]] or range(len(A)):
        q=A[i];a=q[4];L.append(dict(i=i,wide=[(q[1]+math.sin(a)*4)/1000,(q[2]+math.cos(a)*4)/1000,2.3],yaw=math.degrees(a)+180,pitch=2,h=[9.5,16.2][i%2],fov=64,ms=20,out=views.R+f'/.cache/v/gate{i:02d}.png'))
    for v in L:
        if os.path.exists(v['out']): os.remove(v['out'])
    j=views.R+'/.cache/v/gates.json';json.dump(L,open(j,'w'));print(views.shoot(j,'1600x900')[-600:]);miss=[]
    for v in L:
        if os.path.exists(v['out']): Image.open(v['out']).convert('RGB').resize((1024,576),Image.LANCZOS).save(f"{out}/g{v['i']:02d}.webp",quality=82)
        else: miss.append(v['i'])
    print('missing',miss)
if __name__=='__main__': main()
