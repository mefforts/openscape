# review.py SEED LETTER : one view from the road in every country, well away from towns
import json,os,sys,zlib,numpy as np,subprocess
r=np.random.default_rng(int(sys.argv[1]));L=sys.argv[2];HALF=262144
b=zlib.decompress(open('game/world/ways.bin','rb').read()[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4)
raw=zlib.decompress(open('game/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512)
T=np.array([[t['x'],t['q'],t['r']] for t in json.load(open('game/world/ways.json'))['towns']])
k=np.flatnonzero((P[:,3]>0)&(np.roll(P[:,3],-1)>0)&(np.roll(P[:,3],1)>0));k=r.permutation(k);X=P[k][:,[0,2]];z=own[((X[:,1]+HALF)/1024).astype(int).clip(0,511),((X[:,0]+HALF)/1024).astype(int).clip(0,511)]
a=[]
for c in range(32):
    for i in np.flatnonzero(z==c):
        if (np.hypot(T[:,0]-X[i,0],T[:,1]-X[i,1])-T[:,2]).min()>900: break
    a+=['rv%s_%02d'%(L,c),json.dumps({"road":[int(k[i]),0,float(r.choice([-7,0,7])),2.6],"pos":[0,0,0],"yaw":int(r.integers(-40,41)),"pitch":-3,"h":float(r.choice([8.2,11,15.5,17.2]))})]
subprocess.run([sys.executable,os.path.join(os.path.dirname(os.path.abspath(__file__)),'view.py')]+a,check=True)
