"""Where the ways down to the six deeps are: twenty-four green mounds with a mouth, off the roads. Run after finds.py:  python tools/stairs.py
Output: game/world/stairs.json, rows of ["deep", which deep, x, z, turned, height], read by game/scripts/finds.gd. The models are dp_* and wo_deep (tools/deeps.py)."""
from ways import *
GOES=[['Bellwether Coast','Greywater','Halcyon Shore','Jadewater'],['Thornwick','The Hollow Hills','Amberwood','Silverbirk'],['Ochre Reach','Cinder Barrens','Copperfall Canyons','Kingsfold'],
 ['Frostmarch','Highwinter','Skerrow Fjords','Stormcrown'],['Bonewhite','Suncradle','Saltglass Flats',"Titan's Steps"],['Mossgrave Fen','Duskmire','Wraithwood','Glimmerdeep']]
def bake_stairs():
    r=np.random.default_rng(5);Z=[z['name'] for z in json.load(open(GAME+'/world/land.json'))['zones']];raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512)
    J=json.load(open(GAME+'/world/ways.json'));f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4)
    T=np.array([[t['x'],t['q'],t['r']] for t in J['towns']]);F=np.array([[q[2],q[3]] for q in json.load(open(GAME+'/world/finds.json'))]+[[q[1],q[2]] for q in json.load(open(GAME+'/world/seats.json'))])
    k=np.flatnonzero((P[:,3]>0)&(np.roll(P[:,3],-1)>0)&(np.roll(P[:,3],1)>0));k=k[(np.abs(P[k,0])<250000)&(np.abs(P[k,2])<250000)];z=own[((P[k,2]+HALF)//1024).astype(int),((P[k,0]+HALF)//1024).astype(int)]
    cells=collections.defaultdict(list)
    for p in P[:,[0,2]]: cells[(int(p[0]//256),int(p[1]//256))].append(p)
    def road(x): q=[p for i in(-1,0,1) for j in(-1,0,1) for p in cells.get((int(x[0]//256)+i,int(x[1]//256)+j),[])];return np.hypot(*(np.array(q)-x).T).min() if q else 999.
    out=[]
    for d,names in enumerate(GOES):
        for name in names:
            c=k[z==Z.index(name)];c=r.permutation(c)[:4000];v=P[c+1][:,[0,2]]-P[c-1][:,[0,2]];l=np.hypot(*v.T);ok=(l>1)&(l<90);c,v,l=c[ok],v[ok],l[ok];v/=l[:,None];s=np.where(r.random(len(c))<.5,1.,-1.);off=62+r.random(len(c))*60;X=P[c][:,[0,2]]+np.stack([v[:,1],-v[:,0]],1)*(s*off)[:,None]
            m=((np.hypot(X[:,None,0]-T[None,:,0],X[:,None,1]-T[None,:,1])-T[None,:,2]).min(1)>420)&(np.hypot(X[:,None,0]-F[None,:,0],X[:,None,1]-F[None,:,1]).min(1)>900);c,X=c[m],X[m];m=np.array([road(x)>50 for x in X]);c,X=c[m],X[m]
            a=np.arange(8)*np.pi/4;H=ask(X[:,:1]+np.concatenate([[0],np.sin(a)*8,np.sin(a)*18]),X[:,1:]+np.concatenate([[0],np.cos(a)*8,np.cos(a)*18]),2.);sc=(H.max(1)-H.min(1))+np.where(H.min(1)<4,99,0)-np.clip(H.mean(1)-P[c,1],-9,9)*.15+r.random(len(X))*1.5;i=int(sc.argmin())
            w=P[c[i]][[0,2]]-X[i];out.append(['deep',d,round(float(X[i,0]),1),round(float(X[i,1]),1),round(float(np.arctan2(w[0],w[1])),3),round(float(H[i].mean()),2)]);tick('%-20s level to %.1f m, %d places looked at'%(name,H[i].max()-H[i].min(),len(X)))
    json.dump(out,open(GAME+'/world/stairs.json','w'),separators=(',',':'));print('stairs',len(out))
if __name__=='__main__': bake_stairs()
