"""Where the twelve places people remember stand (scripts/quarters.gd; models qa_* to qd_* from tools/quarters1.py to quarters4.py): each in its country, beside a road and facing it, on ground that suits it.
Run after stronghold.py:  python tools/places.py [id ...]     Output: game/world/places.json, rows {id, x, z, y, yaw, r: how far round the ground is level, up: how high it hangs, track}. Read by quarters.gd and ways.gd."""
from ways import *
ALL=dict(white=('Halcyon Shore','sea',0),water=('Copperfall Canyons','gorge',0),fair=('Kingsfold','flat',0),college=('Silverbirk','flat',140),evening=('Duskmire','flat',0),order=('Highwinter','high',0),
  exchange=('The Crownlands','flat',0),forge=('Ironmoor','flat',0),house=('Wraithwood','flat',0),wrecks=('Bellwether Coast','sea',0),temple=('Jadewater','flat',0),walker=('Ochre Reach','flat',0))
R0=78.
def bake():
    r=np.random.default_rng(11);Z=[z['name'] for z in json.load(open(GAME+'/world/land.json'))['zones']];raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.kron(np.frombuffer(raw[512*512*32:],'u1').reshape(512,512),np.ones((4,4),'u1'))
    J=json.load(open(GAME+'/world/ways.json'));f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4);keep=np.flatnonzero((P[:,3]>0)&(np.roll(P[:,3],-1)>0)&(np.roll(P[:,3],1)>0));R=P[keep][:,:3].astype(float);U=P[keep+1][:,[0,2]]-P[keep-1][:,[0,2]];U/=np.maximum(np.hypot(*U.T),1e-3)[:,None]
    T=np.array([[t['x'],t['q'],t['r']] for t in J['towns']]);G_=json.load(open(GAME+'/world/greats.json'))['at'];K=json.load(open(GAME+'/world/keep.json'));F=np.array([q[2:4] for n_ in('finds','finds2','stairs') for q in json.load(open(f'{GAME}/world/{n_}.json'))]+[q[1:3] for q in json.load(open(GAME+'/world/seats.json'))]+[q[2:4] for q in G_]+[q[7:9] for q in G_]+[[K['x'],K['z']]]+[[q['x'],q['z']] for q in json.load(open(GAME+'/world/places.json')) if len(sys.argv)>1 and q['id'] not in sys.argv[1:]]+([q[1:3] for q in json.load(open(GAME+'/world/vistas.json'))] if len(sys.argv)>1 else []),float)
    path=GAME+'/world/places.json';out=json.load(open(path)) if os.path.exists(path) and len(sys.argv)>1 else [];out=[o for o in out if o['id'] not in sys.argv[1:]]
    for id_,(name,kind,up) in ALL.items():
        if len(sys.argv)>1 and id_ not in sys.argv[1:]: continue
        z=Z.index(name);k=np.flatnonzero(own[((R[:,2]+HALF)/256).astype(int),((R[:,0]+HALF)/256).astype(int)]==z);k=r.permutation(k)[:5200];sd=np.where(r.random(len(k))<.5,1.,-1.);off=96+r.random(len(k))*70
        X=R[k][:,[0,2]]+np.stack([U[k,1],-U[k,0]],1)*(sd*off)[:,None]
        m=((np.hypot(X[:,None,0]-T[None,:,0],X[:,None,1]-T[None,:,1])-T[None,:,2]).min(1)>700)&(np.hypot(X[:,None,0]-F[None,:,0],X[:,None,1]-F[None,:,1]).min(1)>620);X,k=X[m],k[m]
        dr=np.array([np.hypot(R[:,0]-x[0],R[:,2]-x[1]).min() for x in X]);X,k,dr=X[dr>90],k[dr>90],dr[dr>90]
        a=np.arange(16)*np.pi/8;ox=np.concatenate([[0]]+[np.sin(a)*q for q in(30,60,R0)]+[np.sin(a)*q for q in(260,420)]);oz=np.concatenate([[0]]+[np.cos(a)*q for q in(30,60,R0)]+[np.cos(a)*q for q in(260,420)])
        H=ask(X[:,:1]+ox,X[:,1:]+oz,4.);I=H[:,:49];O=H[:,49:];rel=np.percentile(I,94,1)-np.percentile(I,6,1);y=np.percentile(I,60,1);s=rel*1.6+np.abs(y-R[k,1])*.8+np.where(I.min(1)<2.5,60,0)
        if kind=='sea': s+=np.where((O<-1.5).mean(1)>.18,0,60)+np.clip(y-14,0,40)
        if kind=='gorge': s-=np.clip(np.percentile(O,85,1)-y,0,70)*.35
        if kind=='high': s+=np.clip(O.mean(1)-y,-40,40)*.7
        if up: s-=0
        i=int(s.argmin());x=X[i];e=R[k[i]];d=np.hypot(R[:,0]-x[0],R[:,2]-x[1]);e=R[int(d.argmin())];yaw=np.arctan2(e[0]-x[0],e[2]-x[1]);u=np.array([np.sin(yaw),np.cos(yaw)]);L=d.min();gy=float(y[i])
        c=x+u*np.linspace(58,L,6)[:,None];h=np.linspace(gy,e[1],6);tr=[[round(float(p[0]),1),round(float(q)-.04,2),round(float(p[1]),1),2.8] for p,q in zip(c,h)];tr[-1][3]=0
        out.append(dict(id=id_,x=round(float(x[0]),1),z=round(float(x[1]),1),y=round(gy,2),yaw=round(float(yaw),4),r=R0,up=up,track=tr));tick('%-8s %-20s at %.1f, %.1f km, %.0f m up; relief %.1f m, %.0f m from the road, sea near by %.0f%%'%(id_,name,x[0]/1000,x[1]/1000,gy,rel[i],L,(O[i]<-1.5).mean()*100))
    out.sort(key=lambda o:list(ALL).index(o['id']));json.dump(out,open(path,'w'),separators=(',',':'))
if __name__=='__main__': bake()
