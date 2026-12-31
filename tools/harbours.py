"""Little harbours of the wide world, each at the end of a side road of its own. Run after ways.py and finds.py:  python tools/harbours.py
Adds the side roads to game/world/ways.bin and rows of [harbour, which name, x, z, facing the water, height, sections of pier] to finds.json; game/scripts/towns.gd quay() builds them. Can be run again."""
from ways import *
APART=8200.;PAD=24.;LEVEL=2.
def read():
    f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n,c,m,_=np.frombuffer(b,'<i4',4);o=16
    P=np.frombuffer(b,'<f4',n*4,o).reshape(-1,4);o+=n*16;C=np.frombuffer(b,'<i4',c*2,o).reshape(-1,2);o+=c*8;B=np.frombuffer(b,'<f4',c*4,o).reshape(-1,4);return P,C,B
def write(P,C,B):
    sq=[[] for _ in range(4096)];lo=np.clip(np.floor((B[:,:2]-140+262144)/8192),0,63).astype(int);hi=np.clip(np.floor((B[:,2:]+140+262144)/8192),0,63).astype(int)
    for i in range(len(C)):
        for z in range(lo[i,1],hi[i,1]+1):
            for x in range(lo[i,0],hi[i,0]+1): sq[z*64+x].append(i)
    off=np.cumsum([0]+[len(s) for s in sq]).astype('<i4');ids=np.array([i for s in sq for i in s],'<i4');b=np.array([len(P),len(C),len(ids),0],'<i4').tobytes()+P.astype('<f4').tobytes()+C.astype('<i4').tobytes()+B.astype('<f4').tobytes()+off.tobytes()+ids.tobytes();open(GAME+'/world/ways.bin','wb').write(np.array([len(b)],'<i4').tobytes()+zlib.compress(b,9))
def bake_harbours():
    r=np.random.default_rng(5);J=json.load(open(GAME+'/world/ways.json'));F=[q for q in json.load(open(GAME+'/world/finds.json')) if q[0]!='harbour'];P,C,B=read()
    if 'own' in J: C,B=C[:J['own'][1]],B[:J['own'][1]];P=P[:J['own'][0]]
    J['own']=[len(P),len(C)];T=np.array([[t['x'],t['q'],t['r']] for t in J['towns']]);G=np.array([[q[2],q[3]] for q in F])
    k=np.flatnonzero((P[:,3]>0)&(np.roll(P[:,3],-1)>0)&(np.roll(P[:,3],1)>0));k=k[(np.abs(P[k,0])<250000)&(np.abs(P[k,2])<250000)&(P[k,1]<34)&~((np.abs(P[k,0]+3072)<16000)&(np.abs(P[k,2])<13000))][::2]
    print('low road points',len(k));a8=np.arange(8)*np.pi/4;D=np.array([130.,210.,290.,370.,450.]);X=P[k][:,[0,2]]
    h=ask(X[:,None,None,0]+np.sin(a8)[None,:,None]*D[None,None],X[:,None,None,1]+np.cos(a8)[None,:,None]*D[None,None],16.);w=(h<-2.5)&(h>-14);i,j,_=np.nonzero(w);u=np.unique(np.stack([i,j],1),axis=0);r.shuffle(u);u=u[:16000];tick('towards water %d'%len(u))
    a=a8[u[:,1]]+r.uniform(-.35,.35,len(u));X=X[u[:,0]];K=k[u[:,0]];d=np.stack([np.sin(a),np.cos(a)],1);s=np.arange(0,640,8.);h=ask(X[:,:1]+d[:,:1]*s,X[:,1:]+d[:,1:]*s,2.)
    sh=(h<.35).argmax(1);ok=(sh>=11)&(sh<62);e=np.arange(len(u));at=lambda n:h[e,np.clip(sh+n,0,79)]
    back=np.stack([at(-n) for n in range(1,8)],1);deep=np.stack([at(n) for n in range(3,9)],1);far=np.stack([at(n) for n in range(8,17)],1)
    ok&=(back.max(1)<11)&(back.min(1)>.4)&(far.max(1)<-3.4)&(at(4)>-5.8)&(deep.min(1)>-16);n=np.clip((deep>-5.7).sum(1)+2,3,8);ok&=at(3)<0.;X,K,d,sh,n,back,a=X[ok],K[ok],d[ok],sh[ok],n[ok],back[ok],a[ok];tick('shores %d'%len(X))
    O=X+d*(sh*8.-PAD)[:,None];c=np.stack([d[:,1],-d[:,0]],1);S=np.array([[-20,20],[-20,-20],[0,24],[0,-24],[12,18],[12,-18]]);g=ask(O[:,:1]+d[:,:1]*S[:,0]+c[:,:1]*S[:,1],O[:,1:]+d[:,1:]*S[:,0]+c[:,1:]*S[:,1],2.);Q=np.array([[62,14],[62,-14],[90,20],[90,-20],[48,11]]);v=ask(O[:,:1]+d[:,:1]*Q[:,0]+c[:,:1]*Q[:,1],O[:,1:]+d[:,1:]*Q[:,0]+c[:,1:]*Q[:,1],2.)
    ok=(g.min(1)>.35)&(g.max(1)<12)&(v[:,:4].max(1)<-2.6);ok&=(np.hypot(O[:,None,0]-T[None,:,0],O[:,None,1]-T[None,:,1])-T[None,:,2]).min(1)>160;ok&=np.hypot(O[:,None,0]-G[None,:,0],O[:,None,1]-G[None,:,1]).min(1)>260
    cost=np.where(ok,np.abs(g-LEVEL).mean(1)+back.mean(1)*.4+np.abs(sh*8-190)*.004+r.random(len(O)),1e9);got=[]
    cells=collections.defaultdict(list)
    for p in P[:,[0,2]]: cells[(int(p[0]//256),int(p[1]//256))].append(p)
    def road(x): q=[p for i in(-1,0,1) for j in(-1,0,1) for p in cells.get((int(x[0]//256)+i,int(x[1]//256)+j),[])];return np.hypot(*(np.array(q)-x).T).min() if q else 999.
    for i in np.argsort(cost):
        if cost[i]>1e8: break
        if any(np.hypot(*(O[i]-O[j]))<APART for j in got) or road(O[i])<58: continue
        got.append(i)
    NP,NC,NB=[P],[list(q) for q in C],[list(q) for q in B];at_=len(P);out=[]
    R=[]
    for m_,i in enumerate(got):
        L=sh[i]*8.-PAD-8;m=max(int(L/14),3);t=np.linspace(0,1,m+1);bend=np.sin(t*np.pi)*min(L*.07,16)*(1 if m_%2 else -1);R.append((L,m,X[i]+d[i]*(t*L)[:,None]+c[i]*bend[:,None]))
    Y=ask(np.concatenate([q[2][:,0] for q in R]),np.concatenate([q[2][:,1] for q in R]),4.);o=0
    for m_,i in enumerate(got): # the road down: over the ground as it lies, but never steep
        L,m,q=R[m_];y=Y[o:o+m+1].copy();o+=m+1;y0=P[K[i]][1]
        for _ in range(3): y[1:-1]=(y[:-2]+y[1:-1]*2+y[2:])/4
        y=np.maximum(y,LEVEL);y[0]=y0;y[-1]=LEVEL;st=L/m
        for _ in range(60):
            for z in range(1,m): y[z]=np.clip(y[z],max(y[z-1],y[z+1])-.16*st,min(y[z-1],y[z+1])+.16*st)
        N=np.stack([q[:,0],y,q[:,1],np.full(m+1,2.5)],1);N[-1,3]=0.;NP.append(N);NC.append([at_,m+1]);at_+=m+1;NB.append([N[:,0].min()-3,N[:,2].min()-3,N[:,0].max()+3,N[:,2].max()+3])
        out.append(['harbour',m_,round(float(O[i,0]),1),round(float(O[i,1]),1),round(float(a[i]),3),LEVEL,int(n[i])])
    write(np.concatenate(NP),np.array(NC),np.array(NB));json.dump(J,open(GAME+'/world/ways.json','w'),separators=(',',':'));json.dump(F+out,open(GAME+'/world/finds.json','w'),separators=(',',':'));tick('harbours %d, sections of pier %s'%(len(out),np.bincount(n[got]).tolist()))
if __name__=='__main__': bake_harbours()
