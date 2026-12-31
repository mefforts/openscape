"""The wonders of the wide world: big strange things a little way off the roads, on ground that shows them. Run after ways.py:  python tools/finds.py, and after stairs.py and harbours.py:  python tools/finds.py more
Output: game/world/finds.json, rows of [kind, which of its names, x, z, turned, height], read by game/scripts/ways.gd. The models are wo_* (tools/wonders.py)."""
from ways import *
KIND='airship giant clock dragon bell door chess orrery whale library hands spindle'.split();APART=10500.;ROOM=26.
KIND2='teapot carousel nest mask marionette cello snail typewriter balloonwood mirror'.split()
def bake_finds(more=False): # more: the second ten kinds (tools/wonders2.py), between everything that is already there; a file of their own, so that what a player has seen keeps its number
    global KIND,APART
    old=[]
    if more: KIND,APART=KIND2,8200.;old=np.array([q[2:4] for q in json.load(open(GAME+'/world/finds.json'))+json.load(open(GAME+'/world/stairs.json'))]+[q[1:3] for q in json.load(open(GAME+'/world/seats.json'))],float)
    r=np.random.default_rng(79 if more else 77);J=json.load(open(GAME+'/world/ways.json'));f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4)
    T=np.array([[t['x'],t['q'],t['r']] for t in J['towns']]);land=np.flatnonzero((P[:,3]>0)&(np.roll(P[:,3],-1)>0)&(np.roll(P[:,3],1)>0));land=land[(np.abs(P[land,0])<250000)&(np.abs(P[land,2])<250000)]
    k=r.permutation(land)[:26000];d=P[k+1][:,[0,2]]-P[k-1][:,[0,2]];l=np.hypot(*d.T);k,d,l=k[(l>1)&(l<90)],d[(l>1)&(l<90)],l[(l>1)&(l<90)];d/=l[:,None];side=np.where(r.random(len(k))<.5,1.,-1.);off=70+r.random(len(k))**1.4*230;X=P[k][:,[0,2]]+np.stack([d[:,1],-d[:,0]],1)*(side*off)[:,None]
    m=(np.hypot(X[:,None,0]-T[None,:,0],X[:,None,1]-T[None,:,1])-T[None,:,2]).min(1)>380;m&=~((np.abs(X[:,0]+3072)<16000)&(np.abs(X[:,1])<13000));k,X,d,side=k[m],X[m],d[m],side[m]
    cells=collections.defaultdict(list)
    for p in P[:,[0,2]]: cells[(int(p[0]//256),int(p[1]//256))].append(p)
    def road(x): q=[p for i in(-1,0,1) for j in(-1,0,1) for p in cells.get((int(x[0]//256)+i,int(x[1]//256)+j),[])];return np.hypot(*(np.array(q)-x).T).min() if q else 999.
    m=np.array([road(x)>52 for x in X]);k,X,d,side=k[m],X[m],d[m],side[m];print('places to look at',len(X))
    a=np.arange(8)*np.pi/4;ox=np.concatenate([[0],np.sin(a)*12,np.sin(a)*24]);oz=np.concatenate([[0],np.cos(a)*12,np.cos(a)*24]);H=ask(X[:,:1]+ox,X[:,1:]+oz,2.);lo,hi=H.min(1),H.max(1);S=(hi-lo)*2.-np.clip(H.mean(1)-P[k,1],-20,26)*.5+r.random(len(X))*6;S=np.where((lo<4)|(hi-lo>6.),1e9,S)
    got=[];grid=collections.defaultdict(list)
    for i in np.argsort(S):
        if S[i]>1e8: break
        c=(int(X[i,0]//APART),int(X[i,1]//APART))
        if any(np.hypot(*(X[i]-X[j]))<APART for p in(-1,0,1) for q in(-1,0,1) for j in grid[(c[0]+p,c[1]+q)]): continue
        if len(old) and np.hypot(*(old-X[i]).T).min()<5600: continue
        grid[c].append(i);got.append(i)
    A=np.array([X[i] for i in got]);W=np.full((len(got),len(KIND)),1e9);cnt=np.zeros(len(KIND));out=[]
    for a_,i in enumerate(got): # whichever kind is furthest from here, or has been used least
        s=np.minimum(W[a_],90000)*(1-.10*r.random(len(KIND)))-cnt*900;q=int(s.argmax());cnt[q]+=1;W[:,q]=np.minimum(W[:,q],np.hypot(*(A-A[a_]).T));c=P[k[i]][[0,2]]-X[i]
        out.append([KIND[q],int(r.integers(4)),round(float(X[i,0]),1),round(float(X[i,1]),1),round(float(np.arctan2(c[0],c[1])+r.normal()*.25),3),round(float(H[i].mean()),2)])
    json.dump(out,open(GAME+('/world/finds2.json' if more else '/world/finds.json'),'w'),separators=(',',':'));print('wonders',len(out),dict(zip(KIND,cnt.astype(int))),'level to within %.1f m'%np.median([hi[i]-lo[i] for i in got]))
if __name__=='__main__': bake_finds('more' in sys.argv)
