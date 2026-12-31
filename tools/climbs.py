"""Where the ways up stand that nobody made (models vi_KIND_SKIN from tools/wildways.py): five or six to a country, off the road but within sight of it, on ground that lets the first step be reached.
Run after vistas.py:  python tools/climbs.py     Output: game/world/climbs.json, rows [kind, x, z, height, turned, 1]; kinds count on after the thirty-two shapes of the countries. Read by vistas.gd."""
from ways import *
import struct
NAMES='needles_red needles_sand needles_pale needles_moss needles_white cleft_red cleft_sand cleft_grey cleft_white stump_brown stump_bleach organ_dark organ_burnt organ_teal'.split() # as in vistas.gd
IN='cleft_sand stump_brown needles_pale needles_white cleft_white cleft_white organ_dark cleft_grey stump_bleach needles_sand needles_red cleft_red needles_sand cleft_sand stump_brown needles_moss stump_brown needles_moss organ_dark stump_brown needles_moss needles_pale stump_bleach organ_burnt organ_burnt organ_teal stump_bleach cleft_sand stump_brown organ_dark cleft_grey needles_red'.split()
def bake():
    r=np.random.default_rng(41);raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.kron(np.frombuffer(raw[512*512*32:],'u1').reshape(512,512),np.ones((4,4),'u1'))
    J=json.load(open(GAME+'/world/ways.json'));f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4);k=np.flatnonzero((P[:,3]>0)&(np.roll(P[:,3],-1)>0))[:-1];R=P[k,:3];U=norm2(P[k+1][:,[0,2]]-R[:,[0,2]])
    W=lambda n_:json.load(open(f'{GAME}/world/{n_}.json'));T=[[t['x'],t['q'],t['r']+260] for t in J['towns']];G=W('greats')['at'];K=W('keep')
    F=np.array(T+[[q[2],q[3],260] for n_ in('finds','finds2','stairs') for q in W(n_)]+[[q[1],q[2],500] for q in W('seats')]+[[q[2],q[3],700] for q in G]+[[q[7],q[8],260] for q in G]+[[K['x'],K['z'],1200]]+[[q['x'],q['z'],700] for q in W('places')]+[[q[1],q[2],520] for q in W('vistas')])
    cells=collections.defaultdict(list)
    for p in R[:,[0,2]]: cells[(int(p[0]//256),int(p[1]//256))].append(p)
    def road(x): q=[p for i in(-1,0,1) for j in(-1,0,1) for p in cells.get((int(x[0]//256)+i,int(x[1]//256)+j),[])];return np.hypot(*(np.array(q)-x).T).min() if q else 999.
    q=r.permutation(len(R))[:26000];sd=np.where(r.random(len(q))<.5,1.,-1.);X=R[q][:,[0,2]]+np.stack([U[q,1],-U[q,0]],1)*(sd*(130+r.random(len(q))*420))[:,None];m=(np.abs(X)<250000).all(1)&~((np.abs(X[:,0]+3072)<19000)&(np.abs(X[:,1])<16000));X,q=X[m],q[m];ok=np.ones(len(X),bool)
    for a in range(0,len(X),2000): ok[a:a+2000]=(np.hypot(X[a:a+2000,None,0]-F[None,:,0],X[a:a+2000,None,1]-F[None,:,1])-F[None,:,2]).min(1)>0
    X,q=X[ok],q[ok];d=np.array([road(x) for x in X]);X,q=X[d>105],q[d>105];tick('%d places'%len(X))
    a=np.arange(12)*np.pi/6;ox=np.concatenate([[0],np.sin(a)*16,np.sin(a)*38,np.sin(a)*62]);oz=np.concatenate([[0],np.cos(a)*16,np.cos(a)*38,np.cos(a)*62]);H=np.concatenate([ask(X[i:i+6000,:1]+ox,X[i:i+6000,1:]+oz,2.) for i in range(0,len(X),6000)]);tick('heights')
    z=own[((X[:,1]+HALF)/256).astype(int).clip(0,2047),((X[:,0]+HALF)/256).astype(int).clip(0,2047)];S=H.max(1)-H.min(1)+6*r.random(len(X))+np.where((H.min(1)<1.5)|(z>31)|(H.max(1)-H.min(1)>20),1e9,0);got=[];many=np.zeros(32,int)
    for i in np.argsort(S):
        if S[i]>1e8: break
        if many[z[i]]>=6 or any(np.hypot(*(X[i]-X[j]))<6500 for j in got): continue
        got.append(i);many[z[i]]+=1
    FT={}
    for k in NAMES: d_=open(f'{GAME}/models/vi_{k}.glb','rb').read();J_=json.loads(d_[20:20+struct.unpack('<I',d_[12:16])[0]]);FT[k]=[n['translation'] for n in J_['nodes'] if n['name']=='at_foot'][0]
    T=np.linspace(-np.pi,np.pi,36,endpoint=False);out=[]
    for i in got: out.append([32+NAMES.index(IN[z[i]]),round(float(X[i,0]),1),round(float(X[i,1]),1),0.,0.,1.])
    A=[];B_=[]
    for o in out:
        p=FT[NAMES[o[0]-32]]
        for t in T:
            for m in(1.,.93): x,zz=p[0]*m,p[2]*m;A.append(o[1]+x*np.cos(t)+zz*np.sin(t));B_.append(o[2]-x*np.sin(t)+zz*np.cos(t))
    E=ask(np.array(A)[:,None],np.array(B_)[:,None],1.).reshape(len(out),36,2);worst=0
    for o,h,i in zip(out,E,got): # stand it so that the first step is knee high, turned so that the rest of the ground under it is lower rather than higher
        base=np.percentile(H[i],55);c=np.abs(h.mean(1)-base)+3*np.abs(h[:,0]-h[:,1]);k=int(c.argmin());o[3]=round(float(h[k].mean())+.4,2);o[4]=round(float(T[k]),3);worst=max(worst,float(c[k]))
    json.dump(out,open(GAME+'/world/climbs.json','w'),separators=(',',':'));print(len(out),'ways up; in each country',many.tolist(),'worst seat %.1f'%worst)
def norm2(v): return v/np.maximum(np.hypot(v[:,0],v[:,1]),1e-6)[:,None]
if __name__=='__main__': bake()
