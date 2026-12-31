"""Towns of the wide world and the roads between them. Asks the game's own ground how high it lies (game/tools/ground_query.gd, needs a graphics card), then
  1. chooses a level, dry place for one town beside each zone's landmark and for villages spread through the rest of it;
  2. joins neighbours by the cheapest road over the real ground (path.c), later roads falling in with earlier ones;
  3. smooths the roads, gives them a gentle profile, and turns whatever crosses water into bridges.
Output: game/world/ways.json (towns) and ways.bin (roads), read by game/scripts/ways.gd and cut into the ground by shaders/land.glsl. Run after zones.py:  python tools/ways.py"""
import sys,os,json,time,zlib,subprocess,ctypes,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw
HERE=os.path.dirname(os.path.abspath(__file__));GAME=HERE+'/../game';CACHE=HERE+'/../.cache';os.makedirs(CACHE,exist_ok=True);N=4096;C=128.;HALF=262144.
GODOT=os.environ.get('GODOT',HERE+'/../../_tools/godot/Godot_v4.8-stable_win64_console.exe')
WAY=dict(down=['Goldenmere Downs','Bellwether Coast','The Crownlands','Kingsfold','Wraithwood','Amberwood'],north=['Highwinter','Frostmarch','Stormcrown','Skerrow Fjords',"Titan's Steps",'Ironmoor','Greywater'],sand=['Saltglass Flats','Ochre Reach','Copperfall Canyons','Bonewhite','Halcyon Shore'],
 lamp=['Blossom Vale','Silverbirk','Jadewater','Duskmire','Last Light'],kiln=['Emberfall','Cinder Barrens'],glow=['Thornwick','Mossgrave Fen','Glimmerdeep','The Hollow Hills'],steppe=['Violet Steppe','Suncradle','Windmother Plateau']);WAY={z:w for w,l in WAY.items() for z in l}
TOWN={'Goldenmere Downs':'Haywain','Bellwether Coast':'Seven Bells','The Crownlands':'Threecrown','Kingsfold':'Hedgeminster','Wraithwood':'Last Candle','Amberwood':'Octobermarket','Highwinter':'Hrimgard','Frostmarch':'Blue Ice','Stormcrown':'Ladderhead','Skerrow Fjords':'Skerrowvik',"Titan's Steps":'Heelstone','Ironmoor':'Rainhold','Greywater':'Lakeheim','Saltglass Flats':'Mirrorgate','Ochre Reach':'Long Steps','Copperfall Canyons':'Halfway Down','Bonewhite':'Ribshade','Halcyon Shore':'Slow Tide',
 'Blossom Vale':'Quiet Petal','Silverbirk':'Paper Bark','Jadewater':'Green Stair','Duskmire':'Handless Lantern','Last Light':'Tomorrow','Emberfall':'Stillfalling','Cinder Barrens':'Warmstone','Thornwick':'Listening','Mossgrave Fen':'Suggestion','Glimmerdeep':'Humwell','The Hollow Hills':'Knock First','Violet Steppe':'Combed Grass','Suncradle':'Lion Tree','Windmother Plateau':"Mother's Lap"}
PARTS=dict(down=('Apple Barley Fox Hob Mead Oat Pepper Quill Rook Thistle Wren Button Candle Dapple Finch Gander Honey Marrow Nettle Otter Plum Tansy Willow Badger Cobble','bury combe cross den ford ham hollow ley mere stead stow wick worth bridge'),
 north=('Ask Eld Fros Grim Hal Isk Kald Lang Myr Orm Rav Skar Sten Tor Ulf Varg Vind Bryn Hest Snae','fjall gard heim holt vik stad dal nes torp haven sund by'),sand=('Abra Basha Dour Esh Farra Hala Jessa Kesh Lamar Marra Nadir Oura Rima Saffa Tamar Umber Zahra',' Wells, Steps, Gate, Shade, Cisterns, Market, Reach, Ropes, Awnings'),
 lamp=('Nine Slow Late Quiet Red Folded Seventh Painted Morning Drifting Kind Patient Second Borrowed',' Lanterns, Heron, Water, Plum, Stair, Crane, Bell, Carp, Rain, Moth, Ferry, Umbrella'),kiln=('Ash Cinder Coal Slag Ember Soot Clinker Flint Scoria Tinder Brand','hold vent pit works gate hearth fall rise kettle ward'),
 glow=('Lumen Moth Spindle Gill Veil Dew Murk Pale Toad Sprig Hush Glim Snail','cap root light hollow ring stool bough well shade moss'),steppe=('Argal Boro Dzer Erden Khol Naran Oyun Sarn Tala Temur Yesu Altan',' Fires, Rest, Winds, Herds, Wheel, Saddle, Bells,gar,tai'))
def ask(x,z,cell): # the height of the untouched ground at these places
    x=np.asarray(x);q=np.zeros((x.size,4),'<f4');q[:,0]=np.round(x).ravel();q[:,1]=np.round(z).ravel();q[:,2]=cell;a,b=CACHE+'/q.bin',CACHE+'/a.bin';q.tofile(a)
    if os.path.exists(b): os.remove(b)
    o=subprocess.run([GODOT,'--path',GAME,'--script','res://tools/ground_query.gd','--',os.path.abspath(a),os.path.abspath(b)],capture_output=True,text=True,timeout=240)
    if not os.path.exists(b): sys.exit(o.stdout[-800:]+o.stderr[-800:])
    return np.fromfile(b,'<f4').reshape(-1,4)[:,3].reshape(x.shape).astype(float)
def route_lib():
    so=CACHE+('/path.dll' if os.name=='nt' else '/path.so');src=HERE+'/path.c'
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(src): subprocess.check_call(([sys.executable,'-m','ziglang','cc'] if os.name=='nt' else ['gcc'])+['-O3','-shared',*([] if os.name=='nt' else ['-fPIC']),'-o',so,src])
    l=ctypes.CDLL(so);l.route.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_float,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_float];return l.route
T0=time.time()
def tick(s): print('%6.1f s  %s'%(time.time()-T0,s),flush=True)
def shift(a,dj,di): return np.roll(np.roll(a,dj,0),di,1)
def mxmn(h,r): # highest and lowest within r cells
    hi=lo=h
    for _ in range(r):
        hi=np.maximum.reduce([hi,shift(hi,1,0),shift(hi,-1,0)]);hi=np.maximum.reduce([hi,shift(hi,0,1),shift(hi,0,-1)]);lo=np.minimum.reduce([lo,shift(lo,1,0),shift(lo,-1,0)]);lo=np.minimum.reduce([lo,shift(lo,0,1),shift(lo,0,-1)])
    return hi,lo
def names(way,taken,r):
    a,b=PARTS[way];a=a.split();b=b.split(',') if ',' in b else b.split()
    while True:
        s=a[r.integers(len(a))]+b[r.integers(len(b))]
        if s not in taken: taken.add(s);return s
def places(h):
    J=json.load(open(GAME+'/world/land.json'));Z=J['zones'];raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512);own=np.kron(own,np.ones((8,8),'u1'));c=(np.arange(N)-N/2)*C+C/2;X,Y=np.meshgrid(c,c)
    hi,lo=mxmn(h,1);rel=hi-lo;wl=h<1.;near=wl.copy()
    for _ in range(9): near|=shift(near,1,0)|shift(near,-1,0)|shift(near,0,1)|shift(near,0,-1)
    ok=(lo>4.5)&(np.abs(X)<254000)&(np.abs(Y)<254000)&~((np.abs(X+3072)<16000)&(np.abs(Y)<13000));r=np.random.default_rng(4);S=rel*1.0+np.where(near,0,9.)+r.random(h.shape)*10;S=np.where(ok,S,1e9);T=[];taken=set(TOWN.values())
    B=S.reshape(N//4,4,N//4,4).transpose(0,2,1,3).reshape(N//4,N//4,16);k=B.argmin(-1);J_,I_=np.mgrid[0:N//4,0:N//4];Jc=J_*4+k//4;Ic=I_*4+k%4;bs=B.min(-1);good=bs<1e8;cs,cx,cy,co=bs[good],X[Jc,Ic][good],Y[Jc,Ic][good],own[Jc,Ic][good] # the best of every half kilometre
    for i,z in enumerate(Z): # the town by the landmark: near enough to see it, far enough not to be under it
        d=np.hypot(cx-z['at'][0],cy-z['at'][1]);k=int(np.where((d>1050)&(d<9000),cs*1.6+d*.007,1e9).argmin());T.append([i,cx[k],cy[k],1])
    for i,z in enumerate(Z):
        m=co==i;s,x,y=cs[m],cx[m],cy[m];n=int(np.clip(m.sum()*.262/640.,4,9))
        for t in T: s=np.where((x-t[1])**2+(y-t[2])**2<14500.**2,1e9,s)
        for _ in range(n):
            if not len(s): break
            k=int(s.argmin())
            if s[k]>45: break
            T.append([i,x[k],y[k],0]);s=np.where((x-x[k])**2+(y-y[k])**2<14500.**2,1e9,s)
    # look closer: the most level spot within reach of each
    g=(np.arange(61)-30)*16.;GX,GZ=np.meshgrid(g,g);P=np.array([[t[1],t[2]] for t in T]);H=ask(P[:,0,None,None]+GX,P[:,1,None,None]+GZ,2.);out=[]
    for t,H_,p in zip(T,H,P):
        big=t[3];R=104. if big else float([58,66,74,82][r.integers(4)]);m=int(np.ceil((R+8)/16));best=(1e9,);
        for j in range(m,61-m):
            for i in range(m,61-m):
                w=H_[j-m:j+m+1,i-m:i+m+1];lo_=w.min();s=w.std()*2+(w.max()-lo_)*.35+np.hypot(GX[j,i],GZ[j,i])*.006+(60 if lo_<4.2 else 0)
                if s<best[0]: best=(s,i,j,w.mean(),lo_)
        if best[4]<3.2 or best[0]>(60 if big else 34): continue
        zn=Z[t[0]]['name'];way=WAY[zn];out.append(dict(n=TOWN[zn] if big else names(way,taken,r),z=t[0],x=float(round(p[0]+GX[0,best[1]])),y=round(float(best[3]),2),q=float(round(p[1]+GZ[best[2],0])),r=R,way=way,main=big,cut=round(float(best[0]),1)))
    return out,Z
CROP=dict(down='wheat cabbage pumpkin lavender wheat',north='cabbage wheat cabbage',sand='corn vines corn',lamp='lavender vines cabbage',kiln='pumpkin corn',glow='lavender pumpkin cabbage',steppe='wheat corn')
def fields(T,strips): # level strips of farmland round each town, clear of the roads: [x, z, height, x, z, half width, crop]
    r=np.random.default_rng(9);C_=[]
    for i,t in enumerate(T):
        for _ in range(60):
            an=r.random()*2*np.pi;L=r.choice([24.,36.,48.])+(16 if r.random()<.3 else 0);w=r.choice([8.,10.,12.,14.]);d=t['r']+18+w+r.random()*95;a=an+(np.pi/2 if r.random()<.6 else 0)+r.normal()*.2;c=np.array([t['x']+np.sin(an)*d,t['q']+np.cos(an)*d]);u=np.array([np.sin(a),np.cos(a)]);C_.append((i,*(c-u*L/2),*(c+u*L/2),w,L))
    C_=np.array(C_);k=np.linspace(0,1,7);Q=[]
    for s in(-1,0,1):
        dx=C_[:,3]-C_[:,1];dz=C_[:,4]-C_[:,2];l=np.hypot(dx,dz);Q.append((C_[:,1,None]+dx[:,None]*k-dz[:,None]/l[:,None]*s*C_[:,5,None],C_[:,2,None]+dz[:,None]*k+dx[:,None]/l[:,None]*s*C_[:,5,None]))
    X=np.stack([q[0] for q in Q],1);Y=np.stack([q[1] for q in Q],1);H=ask(X,Y,2.);road=np.concatenate([s[:,[0,2]] for s in strips]);cells=collections.defaultdict(list)
    for p in road: cells[(int(p[0]//256),int(p[1]//256))].append(p)
    for t in T: t['f']=[]
    n=0
    for c,x,y,h in zip(C_,X,Y,H):
        t=T[int(c[0])];want=9 if t['main'] else 5
        if len(t['f'])>=want or h.min()<3.4 or h.max()-h.min()>3.6: continue
        P=np.stack([x.ravel(),y.ravel()],1);m=P.mean(0)
        if np.hypot(P[:,0]-t['x'],P[:,1]-t['q']).min()<t['r']+7: continue
        nr=[q for i in(-1,0,1) for j in(-1,0,1) for q in cells.get((int(m[0]//256)+i,int(m[1]//256)+j),[])]
        if nr and np.hypot(*(P[:,None]-np.array(nr)[None]).transpose(2,0,1)).min()<17: continue # points of a road lie 32 m apart
        if any(np.hypot(*(P[:,None]-g['P'][None]).transpose(2,0,1)).min()<9 for g in t['f']): continue
        cr=CROP[t['way']].split();t['f'].append(dict(P=P,v=[round(float(c[1]),1),round(float(c[2]),1),round(float(h.mean()),2),round(float(c[3]),1),round(float(c[4]),1),float(c[5]),cr[r.integers(len(cr))]]));n+=1
    for t in T: t['f']=[g['v'] for g in t['f']]
    print('fields',n)
def neighbours(P,far=62000.): # joined unless a third town is nearer to both, with a little slack so that there are ways round
    n=len(P);D=((P[:,None]-P[None])**2).sum(-1);E=[]
    for i in range(n):
        for j in range(i+1,n):
            if D[i,j]<far*far and not ((np.maximum(D[i],D[j])<D[i,j]*.80).any()): E.append((D[i,j]**.5,i,j))
    return sorted(E)
def bake():
    c=(np.arange(N)-N/2)*C+C/2;X,Y=np.meshgrid(c,c);h=ask(X,Y,32.).astype('<f4');tick('heights');T,Z=places(h);tick('places');P=np.array([[t['x'],t['q']] for t in T]);E=neighbours(P);print('towns',len(T),'pairs',len(E))
    for i,t in enumerate(T): # the street lies along the way the roads come
        D=[P[b if a==i else a]-P[i] for _,a,b in E if i in(a,b)];D=[d/np.hypot(*d) for d in D] or [np.array([1.,0.])];an=np.linspace(0,np.pi,72,endpoint=False);t['a']=round(float(an[np.argmax([sum(abs(np.dot(d,(np.sin(a),np.cos(a))))**2 for d in D) for a in an])]),4);t['ends']=0
    gate=lambda i,s:P[i]+np.array([np.sin(T[i]['a']),np.cos(T[i]['a'])])*s*(T[i]['r']+44.);cell=lambda p:int((p[1]+HALF)//C)*N+int((p[0]+HALF)//C)
    route=route_lib();used=np.zeros(N*N,'<u2');H=np.ascontiguousarray(h);out=np.zeros(20000,'<i4');roads=0;lost=0;tip={}
    key=CACHE+'/routes.npz';sig=np.concatenate([P.ravel(),h[::64,::64].ravel()]).astype('<f4')
    if os.path.exists(key) and np.array_equal(np.load(key)['sig'],sig): q=np.load(key);used=q['used'];roads=int(q['roads']);tip={int(a):(int(b),int(c_)) for a,b,c_ in q['tip']};E=[];[t.__setitem__('ends',int(e)) for t,e in zip(T,q['ends'])]
    for d,i,j in E:
        s=1 if np.dot(P[j]-P[i],gate(i,1)-P[i])>0 else -1;e=1 if np.dot(P[i]-P[j],gate(j,1)-P[j])>0 else -1;a,b=cell(gate(i,s)),cell(gate(j,e));n=route(H.ctypes.data,used.ctypes.data,C,a,b,out.ctypes.data,len(out),d*13.)
        if n: roads+=1;T[i]['ends']|=1 if s>0 else 2;T[j]['ends']|=1 if e>0 else 2;tip[a]=(i,s);tip[b]=(j,e)
        else: lost+=1
    np.savez_compressed(key,sig=sig,used=used,roads=roads,tip=np.array([(a,*b) for a,b in tip.items()]),ends=np.array([t['ends'] for t in T]));tick('routes');print('roads',roads,'given up',lost)
    # the web of cells, cut into runs between the places where roads meet
    DX=[1,1,0,-1,-1,-1,0,1,2,1,-1,-2,-2,-1,1,2];DZ=[0,1,1,1,0,-1,-1,-1,1,2,2,1,-1,-2,-2,-1];adj=collections.defaultdict(set)
    for k in np.nonzero(used)[0]:
        for d in range(16):
            if used[k]>>d&1: n=int(k)+DZ[d]*N+DX[d];adj[int(k)].add(n);adj[n].add(int(k))
    knot={k for k,v in adj.items() if len(v)!=2 or k in tip};done=set();runs=[]
    for k in knot:
        for n in adj[k]:
            if (k,n) in done: continue
            r=[k,n]
            while r[-1] not in knot: r.append(next(q for q in adj[r[-1]] if q!=r[-2]))
            done.add((r[0],r[1]));done.add((r[-1],r[-2]));runs.append(r)
    at=lambda k:gate(*tip[k]) if k in tip else np.array([(k%N-N/2)*C+C/2,(k//N-N/2)*C+C/2])
    S=[]
    for r in runs:
        p=np.array([at(k) for k in r],float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];m=max(int(round(L[-1]/32)),2);s=np.linspace(0,L[-1],m+1);p=np.stack([np.interp(s,L,p[:,i]) for i in(0,1)],1)
        for _ in range(90): q=p.copy();q[1:-1]=p[1:-1]*.5+.25*(p[2:]+p[:-2]);p=q # corners become bends
        w=np.interp(np.arange(m+1),[0,3,max(m-3,3.01),m],[0,1,1,0])if m>6 else np.zeros(m+1);t_=np.arange(m+1)*32.;side=np.stack([-np.gradient(p[:,1]),np.gradient(p[:,0])],1)/32.;p=p+side*(w*(7*np.sin(t_/97.+p[0,0])+11*np.sin(t_/211.+p[0,1])))[:,None];S.append(p) # nobody ever laid one with a ruler
    cut=np.cumsum([0]+[len(p) for p in S]);A=np.concatenate(S);G=(ask(A[:,0],A[:,1],2.)+ask(A[:,0]+5,A[:,1],8.)+ask(A[:,0],A[:,1]+5,8.))/3;ky=collections.defaultdict(list);tick('laid out')
    for r,i0,i1 in zip(runs,cut[:-1],cut[1:]): ky[r[0]].append(G[i0]);ky[r[-1]].append(G[i1-1])
    ky={k:(T[tip[k][0]]['y'] if k in tip else max(float(np.mean(v)),4.)) for k,v in ky.items()};strips=[];nb=0;mb=0;steep=[];deep=[]
    for r,p,i0,i1 in zip(runs,S,cut[:-1],cut[1:]):
        g=G[i0:i1].copy();n=len(p);k=np.ones(n);y=np.maximum(g,3.6);wet=g<1.4;y[0]=ky[r[0]];y[-1]=ky[r[-1]];i=1;fix=np.zeros(n,bool);fix[[0,-1]]=True
        while i<n-1: # what lies under water is bridged, straight and level
            if not wet[i]: i+=1;continue
            a=i
            while i<n-1 and (wet[i] or (i+2<n and wet[min(i+2,n-1)])): i+=1
            a=max(a-1,0);b=min(i,n-1)
            if b-a<2: b=min(b+1,n-1)
            top=max(7.5,min(y[a],y[b],11.));L=np.linspace(0,1,b-a+1)[:,None];p[a:b+1]=p[a]*(1-L)+p[b]*L
            if a>0 and b<n-1: y[a:b+1]=top;fix[a:b+1]=True;k[a:b]=-1;nb+=1;mb+=b-a
            i=b+1
        f=y.copy()
        for _ in range(260):
            q=y.copy();q[1:-1]=np.where(fix[1:-1],y[1:-1],(y[2:]+y[:-2])*.42+y[1:-1]*.12+f[1:-1]*.04);y=q
        step=np.hypot(*np.diff(p,axis=0).T)
        for _ in range(1): # never steeper than about 1 in 6, unless both ends are fixed
            for i in range(1,n-1):
                if not fix[i]: y[i]=min(max(y[i],y[i-1]-.16*step[i-1]),y[i-1]+.16*step[i-1])
            for i in range(n-2,0,-1):
                if not fix[i]: y[i]=min(max(y[i],y[i+1]-.16*step[i]),y[i+1]+.16*step[i])
        s=np.r_[g[:1],(g[2:]+g[:-2]+g[1:-1])/3,g[-1:]];y=np.where(fix,y,np.maximum(y,s-13.));hi_=(y-g>11.)&(k>0) # no cutting deeper than 13 m; where it would stand on a bank higher than 11, it goes over on piers
        for a in range(n-1):
            if hi_[a] and hi_[a+1]: k[a]=-1
        y=np.maximum(y,2.6);steep.append(np.abs(np.diff(y))/np.maximum(step,1));deep.append(np.abs(y-g)[k>0]);w=np.where(k>0,2.6,-2.6);w[-1]=0;strips.append(np.concatenate([p[:,:1],y[:,None],p[:,1:],w[:,None]],1))
    tick('graded')
    for t in T: # the street itself, from gate to gate
        d=np.array([np.sin(t['a']),np.cos(t['a'])]);R=t['r']+44;p=np.array([[t['x'],t['q']]+d*s for s in(-R,-R*.5,0,R*.5,R)]);w=np.array([3.6 if t['ends']&2 else .0,3.6,3.6,3.6,0]);q=np.concatenate([p[:,:1],p[:,:1]*0+t['y'],p[:,1:],w[:,None]],1)
        if not t['ends']&2: q=q[1:]
        if not t['ends']&1: q=q[:-1];q[-1,3]=0
        strips.append(q)
    fields(T,strips);steep=np.concatenate(steep);deep=np.concatenate(deep);km=sum(np.hypot(*np.diff(q[:,[0,2]],axis=0).T).sum() for q in strips)/1000;print('km of road %.0f in %d runs; bridges %d, %.1f km; steepest %.2f, 99th %.3f; cuts 99th %.1f m, worst %.1f'%(km,len(runs),nb,mb*.032,steep.max(),np.quantile(steep,.99),np.quantile(deep,.99),deep.max()))
    # pieces of at most 32 points, listed by squares of 8 km
    nodes=np.concatenate(strips).astype('<f4');ch=[];o=0
    for q in strips:
        for i in range(0,len(q)-1,32): e=min(i+33,len(q));ch.append((o+i,e-i,q[i:e,0].min(),q[i:e,2].min(),q[i:e,0].max(),q[i:e,2].max()))
        o+=len(q)
    sq=[[] for _ in range(64*64)]
    for i,(a,n,x0,z0,x1,z1) in enumerate(ch):
        for zz in range(int((z0-140+HALF)//8192),int((z1+140+HALF)//8192)+1):
            for xx in range(int((x0-140+HALF)//8192),int((x1+140+HALF)//8192)+1): sq[zz*64+xx].append(i)
    off=np.cumsum([0]+[len(s) for s in sq]).astype('<i4');ids=np.array([i for s in sq for i in s],'<i4');b=np.array([len(nodes),len(ch),len(ids),0],'<i4').tobytes()+nodes.tobytes()+np.array([c[:2] for c in ch],'<i4').tobytes()+np.array([c[2:] for c in ch],'<f4').tobytes()+off.tobytes()+ids.tobytes()
    open(GAME+'/world/ways.bin','wb').write(np.array([len(b)],'<i4').tobytes()+zlib.compress(b,9));json.dump(dict(ways=[WAY[z['name']] for z in Z],towns=[{k:v for k,v in t.items() if k!='cut'} for t in T],km=round(km),bridges=nb),open(GAME+'/world/ways.json','w'),separators=(',',':'));print('points',len(nodes),'pieces',len(ch),'bytes',os.path.getsize(GAME+'/world/ways.bin'))
    q=np.clip((h+60)/1400,0,1)**.6;im=Image.fromarray((np.where((h>0)[...,None],np.stack([q*.7+.25,q*.6+.3,q*.6+.2],-1),np.array([.12,.2,.32]))*255).astype('u1')[::2,::2]);d=ImageDraw.Draw(im);f=lambda p:((p[0]+HALF)/256,(p[1]+HALF)/256)
    for s in strips[:-len(T)]:
        d.line([f((a[0],a[2])) for a in s],fill=(255,210,90),width=2)
        for a,b in zip(s[:-1],s[1:]):
            if a[3]<0: d.line([f((a[0],a[2])),f((b[0],b[2]))],fill=(255,60,60),width=4)
    for t in T: x,y=f((t['x'],t['q']));r=5 if t['main'] else 3;d.ellipse([x-r,y-r,x+r,y+r],fill=(255,255,255),outline=(0,0,0))
    im.save(CACHE+'/ways.png')
if __name__=='__main__': bake()
