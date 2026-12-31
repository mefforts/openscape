"""Where the shapes of the land stand (scripts/vistas.gd; models vi_* from tools/carve.py): one kind to a country, about every fifteen kilometres, within sight of a road and on ground that carries it.
Run after places.py:  python tools/vistas.py     Output: game/world/vistas.json, rows [country, x, z, height, turned, size], and in one row a country x and z of its champion. Read by vistas.gd and ways.gd."""
from ways import *
KEY='golden thorn bell salt high frost storm fjord silver violet ochre copper bone lion amber blossom crown titan iron fen jade halcyon dusk ember cinder glimmer wraith mother hollow grey fold last'.split() # in the order of the countries in land.json
APART=12500.
def bake():
    r=np.random.default_rng(23);raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.kron(np.frombuffer(raw[512*512*32:],'u1').reshape(512,512),np.ones((4,4),'u1'))
    J=json.load(open(GAME+'/world/ways.json'));f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4);k=np.flatnonzero((P[:,3]>0)&(np.roll(P[:,3],-1)>0)&(np.roll(P[:,3],1)>0));R=P[k][:,:3].astype(float);U=P[k+1][:,[0,2]]-P[k-1][:,[0,2]];U/=np.maximum(np.hypot(*U.T),1e-3)[:,None]
    W=lambda n_:json.load(open(f'{GAME}/world/{n_}.json'));T=np.array([[t['x'],t['q'],t['r']+650] for t in J['towns']]);G=W('greats')['at'];K=W('keep')
    F=[[q[2],q[3],420] for n_ in('finds','finds2','stairs') for q in W(n_)]+[[q[1],q[2],900] for q in W('seats')]+[[q[2],q[3],1100] for q in G]+[[q[7],q[8],300] for q in G]+[[K['x'],K['z'],1500]]+[[q['x'],q['z'],1100] for q in W('places')];F=np.concatenate([T,np.array(F,float)])
    cells=collections.defaultdict(list)
    for p in R[:,[0,2]]: cells[(int(p[0]//256),int(p[1]//256))].append(p)
    def road(x): q=[p for i in(-1,0,1) for j in(-1,0,1) for p in cells.get((int(x[0]//256)+i,int(x[1]//256)+j),[])];return np.hypot(*(np.array(q)-x).T).min() if q else 999.
    q=r.permutation(len(R))[:42000];sd=np.where(r.random(len(q))<.5,1.,-1.);off=230+r.random(len(q))**1.3*1500;X=R[q][:,[0,2]]+np.stack([U[q,1],-U[q,0]],1)*(sd*off)[:,None]
    m=(np.abs(X)<250000).all(1)&~((np.abs(X[:,0]+3072)<19000)&(np.abs(X[:,1])<16000));X,q=X[m],q[m];tick('%d places beside the roads'%len(X))
    ok=np.ones(len(X),bool)
    for a in range(0,len(X),2000): ok[a:a+2000]=(np.hypot(X[a:a+2000,None,0]-F[None,:,0],X[a:a+2000,None,1]-F[None,:,1])-F[None,:,2]).min(1)>0
    X,q=X[ok],q[ok];d=np.array([road(x) for x in X]);X,q=X[d>210],q[d>210];tick('%d of them clear of everything else'%len(X))
    a=np.arange(12)*np.pi/6;ox=np.concatenate([[0],np.sin(a)*22,np.sin(a)*46]);oz=np.concatenate([[0],np.cos(a)*22,np.cos(a)*46]);H=ask(X[:,:1]+ox,X[:,1:]+oz,2.);lo=H.min(1);rel=H.max(1)-lo;tick('heights')
    z=own[((X[:,1]+HALF)/256).astype(int).clip(0,2047),((X[:,0]+HALF)/256).astype(int).clip(0,2047)];S=rel*1.0-np.clip(H.mean(1)-R[q,1],-30,40)*.12+r.random(len(X))*7+np.where((lo<2.)|(rel>27)|(z>31),1e9,0)+np.where(rel>13,1e4,0);got=[];grid=collections.defaultdict(list)
    many=np.zeros(256,int);BEST={}
    for i in np.argsort(S):
        if S[i]>1e8: break
        if S[i]>5e3 and many[z[i]]>=13: continue # steep ground only where a country has little else
        c=(int(X[i,0]//APART),int(X[i,1]//APART))
        if any(np.hypot(*(X[i]-X[j]))<APART for u in(-1,0,1) for v in(-1,0,1) for j in grid[(c[0]+u,c[1]+v)]): continue
        grid[c].append(i);got.append(i);many[z[i]]+=1
    out=[]
    for i in got:
        e=R[q[i]];w=np.arctan2(e[0]-X[i,0],e[2]-X[i,1])+r.normal()*.5;out.append([int(z[i]),round(float(X[i,0]),1),round(float(X[i,1]),1),round(float(np.percentile(H[i],30)),2),round(float(w),3),round(float((.75+.55*r.random()**1.4)*{'amber':1.55,'thorn':1.3,'salt':1.2}.get(KEY[z[i]],1.)),3)])
    # where the champion of the country stands (scripts/champs.gd): beside one of its shapes, on the most level clearing between 105 and 175 m from the middle of it, towards the road
    for u in range(32):
        c=[o for o in out if o[0]==u][:9]
        if not c or KEY[u] in('frost','lion','wraith','mother'): continue
        a=np.array([o[4]+k for o in c for k in np.linspace(-1.5,1.5,13) for _ in range(5)]);l=np.tile(np.linspace(105,175,5),len(c)*13);ox=np.repeat([o[1] for o in c],65)+np.sin(a)*l;oz=np.repeat([o[2] for o in c],65)+np.cos(a)*l;b=np.arange(8)*np.pi/4
        E=ask(ox[:,None]+np.concatenate([[0],np.sin(b)*8,np.sin(b)*17]),oz[:,None]+np.concatenate([[0],np.cos(b)*8,np.cos(b)*17]),2.);s=E.max(1)-E.min(1)+np.where(E.min(1)<1.5,1e9,0)+np.array([max(0,30-road((x,y)))*.4 for x,y in zip(ox,oz)])+np.repeat(np.arange(len(c)),65)*.12;i=int(s.argmin());o=c[i//65];o+=[round(float(ox[i]),1),round(float(oz[i]),1)];BEST[KEY[u]]=round(float(s[i]),1)
    print('how uneven the champions\' ground is, in metres:',BEST);json.dump(out,open(GAME+'/world/vistas.json','w'),separators=(',',':'));c=np.bincount([o[0] for o in out],minlength=32);tick('%d stand; in each country %s'%(len(out),dict(zip(KEY,c.tolist()))))
def seat():
    """turn every one so that its way begins on the ground: of two dozen ways to face, the one where the foot of the way lies nearest the grass, and among equals the one towards the road"""
    import struct;at=json.load(open(GAME+'/world/vistas.json'));FT={}
    for k in KEY:
        d=open(f'{GAME}/models/vi_{k}.glb','rb').read();J=json.loads(d[20:20+struct.unpack('<I',d[12:16])[0]]);FT[k]=[n['translation'] for n in J['nodes'] if n['name']=='at_foot'][0]
    T=np.linspace(-np.pi,np.pi,36,endpoint=False);X=[];Q=[]
    for o in at:
        p=FT[KEY[o[0]]];s=o[5]
        for t in T:
            y=o[4]+t
            for m in(0.,5.): x=p[0]*s;z=(p[2]+m)*s;X.append(o[1]+x*np.cos(y)+z*np.sin(y));Q.append(o[2]-x*np.sin(y)+z*np.cos(y))
    H=np.concatenate([ask(np.array(X[i:i+9000])[:,None],np.array(Q[i:i+9000])[:,None],1.).ravel() for i in range(0,len(X),9000)]).reshape(len(at),36,2);bad=0
    for o,h in zip(at,H):
        s=o[5];y0=FT[KEY[o[0]]][1]*s;up=h.max(1)-(o[3]-.4+y0);dn=(o[3]-.4+y0)-h.min(1);c=np.maximum(dn-.15,0)*1.+np.maximum(up-2.2,0)*.8+np.abs(T)*.12;i=int(c.argmin());o[4]=round(float((o[4]+T[i]+np.pi)%(2*np.pi)-np.pi),3)
        if dn[i]>.5: o[3]=round(o[3]-float(min(dn[i]-.2,6.)),2) # nothing fits: it sinks a little
        bad+=dn[i]>6.
    json.dump(at,open(GAME+'/world/vistas.json','w'),separators=(',',':'));tick('%d ways up that still begin in the air'%bad)
if __name__=='__main__':
    if 'seat' not in sys.argv: bake()
    seat()
