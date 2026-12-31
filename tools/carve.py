"""The great landforms, carved. Blender -b --factory-startup --python-exit-code 1 --python carve.py [-- names] [sheet]
landforms1.py and landforms2.py lay out the masses (outline, way up, marks); here the masses are welded into one body of rock and the rock is worn:
beds of uneven hardness, joints that part it into blocks, runnels, broken lips, dirt and stain. What one sees near, what one sees from far and what one walks on all come from that same body.
"""
import sys,random,time,runpy
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];sys.argv=sys.argv[:1]+['--','--none']
import bpy,bmesh
from mathutils.bvhtree import BVHTree
from kit import B,np,norm,hexc,LAYERS
from PIL import Image
import landforms1 as F1,landforms2 as F2
X,Y,Z=np.eye(3)
FIRST='golden thorn bell salt high frost storm fjord silver violet ochre copper bone lion amber blossom'.split()
SECOND='crown titan iron fen jade halcyon dusk ember cinder glimmer wraith mother hollow grey fold last'.split()
# rock texture | beds: how deep, how thick | joints: how deep, how wide, how tall (1 = cubes, 5 = columns) | runnels | roughness | how much of the hue is kept
ROCK=dict(golden=('sand',2.1,5.6,1.5,15,1.4,.7,.9),thorn=('mossrock',1.3,6,1.5,8,1.3,.6,1.),bell=('cliff',1.7,5.4,1.5,12,1.5,.7,1.),salt=('marble',.5,3,.7,7,1.5,1.1,.7),high=('marble',.8,7,2.1,10,1.6,.4,.5),frost=('marble',.5,7,1.7,8,1.8,.5,.4),
 storm=('cliff',.5,9,1.7,5,5.,.6,.8),fjord=('cliff',1.8,6,1.7,13,1.7,1.1,.8),silver=('marble',.8,8,1.4,7,3.,1.,.8),violet=('sand',.9,3.4,.9,11,1.2,.8,.7),ochre=('redrock',2.3,4.4,1.2,15,1.2,.6,.8),copper=('redrock',2.,6,1.9,14,1.6,1.1,.7),
 bone=('sand',0,5,.35,7,1.2,.4,.6),lion=('redrock',.6,5,1.2,13,1.,.7,1.1),amber=('junglebark',0,5,.9,6,1.,.4,.8),blossom=('mossrock',1.7,5.4,1.4,11,1.7,.9,.9),
 crown=('cliff',.7,8,1.2,8,2.4,.8,.9),titan=('mossrock',.6,6,1.1,14,1.1,.8,1.1),iron=('redrock',.9,5,2.1,8,2.4,1.1,.9),fen=('junglebark',0,5,.6,6,3.,.7,1.),jade=('cliff',1.6,6.4,1.7,12,2.,1.4,1.),halcyon=('marble',1.7,4.6,1.4,13,1.6,1.4,1.2),
 dusk=('cliff',.6,3.4,.9,8,1.4,.8,.8),ember=('cliff',.5,8,1.9,4.6,6.,.4,.7),cinder=('clinker',.4,5,1.3,8,1.,.5,1.9),glimmer=('cliff',.6,6,2.1,9,1.5,.5,.9),wraith=('marble',.6,7,1.1,8,2.6,1.6,.9),mother=('redrock',1.3,2.8,1.,8,1.,.5,.8),
 hollow=('mossrock',1.,5.4,1.4,12,1.6,.8,1.),grey=('cliff',.6,8,1.6,5,5.,.9,.8),fold=('dirt',.7,4,.6,6,1.4,1.,.8),last=('redrock',.7,7,1.7,9,2.4,1.,.8))
SAT=dict(titan=.45,jade=.7,blossom=.6,high=.62,frost=.7,dusk=.75,violet=.7,storm=.7,salt=.75)
KEEP={'glassdark','paint','planks','fabric','gold','brushed','pavers','flagstone','slate','leather','ore','obsidian','holystone_'}
LEAF=dict(amber=('broad','c0481a','ffa838'),blossom=('bloom','d86a80','ffd8d0'),fold=('pine','1c3020','4c6438'),jade=('bigleaf','1c4826','6ea040'),crown=('broad','38521c','90a83c'),hollow=('broad','3a5420','8aa040'))
_a=np.asarray(Image.open(H.parent/'game/textures/atlas_albedo.png').convert('RGB').resize((1024,int(1024*Image.open(H.parent/'game/textures/atlas_albedo.png').size[1]/Image.open(H.parent/'game/textures/atlas_albedo.png').size[0])),Image.BOX),float)/255
_a=np.where(_a<=.04045,_a/12.92,((_a+.055)/1.055)**2.4);_c=1024//8
MEAN={n:np.maximum(_a[(i//8)*_c:(i//8+1)*_c,(i%8)*_c:(i%8+1)*_c].reshape(-1,3).mean(0),.02) for i,n in enumerate(LAYERS)}
# ---- noise
def h3(i,seed):
    i=i.astype(np.int64);n=(i[...,0]*73856093^i[...,1]*19349663^i[...,2]*83492791^seed*2654435761)&0x7fffffff
    n=(n*1103515245+12345)&0x7fffffff;n=((n>>13)^n)*(n%9973+7)&0x7fffffff;return (n%65521)/65521.
def vn(p,seed):
    i=np.floor(p);f=p-i;f=f*f*(3-2*f);r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+h3(i+[a,b,c],seed)*np.abs(1-a-f[:,0])*np.abs(1-b-f[:,1])*np.abs(1-c-f[:,2])
    return r*2-1
def fb(p,seed,o=4):
    s=0;a=1;t=0
    for k in range(o): s=s+a*vn(p*2**k+k*17.3,seed+k);t+=a;a*=.52
    return s/t
def cells(p,seed):
    """which block of a jointed rock a point is in, and how far it is to the crack beside it"""
    i=np.floor(p);d1=np.full(len(p),9.);d2=np.full(len(p),9.);idx=np.zeros(len(p))
    for a in(-1,0,1):
        for b in(-1,0,1):
            for c in(-1,0,1):
                q=i+[a,b,c];o=np.stack([h3(q,seed+k) for k in(1,2,3)],1);d=np.linalg.norm(q+.12+.76*o-p,axis=1);r=h3(q,seed+4)
                n=d<d1;d2=np.where(n,d1,np.minimum(d2,d));idx=np.where(n,r,idx);d1=np.where(n,d,d1)
    return idx*2-1,d2-d1
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
# ---- the masses
def parts(b):
    """everything the layout made, taken apart into pieces that hang together"""
    ds=b.k['s'];P=np.concatenate([d['p'] for d in ds]);C=np.concatenate([d['c'] for d in ds])[...,:3];U=np.concatenate([d['u2'] for d in ds])[:,0];i=np.concatenate([np.full(len(d['p']),j) for j,d in enumerate(ds)])
    _,v=np.unique(np.round(P.reshape(-1,3),2),axis=0,return_inverse=True);v=v.reshape(-1,3);L=np.arange(v.max()+1)
    while True:
        m=L[v].min(1);n=L.copy();np.minimum.at(n,v.ravel(),m.repeat(3));n=n[n]
        if (n==L).all(): break
        L=n
    comp=L[v[:,0]];return P,C,U,comp,i
def weld(P,vox):
    me=bpy.data.meshes.new('a');u,inv=np.unique(np.round(P.reshape(-1,3),3),axis=0,return_inverse=True);f=inv.reshape(-1,3);f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]
    me.from_pydata(u.tolist(),[],f.tolist());bm=bmesh.new();bm.from_mesh(me);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new('a',me);bpy.context.scene.collection.objects.link(ob);m=ob.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=vox;m.adaptivity=0
    return out(ob)
def out(ob):
    dg=bpy.context.evaluated_depsgraph_get();e=ob.evaluated_get(dg);me=e.to_mesh();me.calc_loop_triangles();V=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',V);F=np.empty(len(me.loop_triangles)*3,'i4');me.loop_triangles.foreach_get('vertices',F)
    V=V.reshape(-1,3).astype(float);F=F.reshape(-1,3).copy();e.to_mesh_clear();m=ob.data;bpy.data.objects.remove(ob);bpy.data.meshes.remove(m);return V,F
def fewer(V,F,n):
    if len(F)<=n: return V,F
    me=bpy.data.meshes.new('d');me.from_pydata(V.tolist(),[],F.tolist());ob=bpy.data.objects.new('d',me);bpy.context.scene.collection.objects.link(ob);m=ob.modifiers.new('d','DECIMATE');m.ratio=n/len(F);m.use_collapse_triangulate=True;return out(ob)
def fn(V,F): return np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
def vnorm(V,F):
    n=fn(V,F);N=np.zeros_like(V)
    for j in range(3): np.add.at(N,F[:,j],n)
    return norm(N+1e-12)
def corners(V,F,deg=34):
    """soft across a worn face, hard at a break"""
    n=fn(V,F);u=norm(n+1e-12);v=F.ravel();o=np.argsort(v,kind='stable');s=v[o];st=np.searchsorted(s,np.arange(len(V)));ct=np.bincount(v,minlength=len(V));N=np.zeros((len(v),3));t=o//3;c=np.cos(np.radians(deg))
    for k in range(ct.max()):
        ok=k<ct[v];q=t[np.minimum(st[v]+k,len(t)-1)];w=((u[q]*u[np.arange(len(v))//3]).sum(1)>c)&ok;N+=n[q]*w[:,None]
    return norm(N+1e-12).reshape(-1,3,3)
def flat(V,way):
    """how far a point is from the middle of the way up, across; and how high the way is there"""
    d=np.full(len(V),1e9);h=np.zeros(len(V));S=way
    for a,q in zip(S,S[1:]):
        u=(q-a)*[1,0,1];L=max(u@u,1e-6);t=np.clip(((V-a)@u)/L,0,1);c=a+(q-a)*t[:,None];e=np.hypot(V[:,0]-c[:,0],V[:,2]-c[:,2])+np.maximum(0,np.abs(V[:,1]-c[:,1])-4.5)*2;m=e<d;d=np.where(m,e,d);h=np.where(m,c[:,1],h)
    return d,h
def wear(V,F,k,seed,way,wood=False,half=2.6):
    lay,bed,th,jo,jw,jt,run,rough,_=(*ROCK[k],0) if len(ROCK[k])==8 else ROCK[k]
    if wood: bed=0;jo=.55;jw=3.2;jt=4.;run=1.;rough=.5
    d,hy=flat(V,way);calm=sm(half+1.,half+7.,d);N=vnorm(V,F);side=1-N[:,1]**2;tone=np.zeros(len(V))
    q=V+3.*np.stack([fb(V/19+9,seed+40,2),fb(V/19+31,seed+41,2),fb(V/19+57,seed+42,2)],1)
    off=np.zeros(len(V))
    if bed:
        y=V[:,1]+3.2*fb(V/[46,60,46],seed+1,2)+V[:,0]*.05*np.sin(seed)+V[:,2]*.04*np.cos(seed*2.);u=y/th+.33*np.sin(y/th*2.1+seed);i=np.floor(u);f=u-i;r=h3(np.stack([i,i*0,i*0],1),seed+5)*2-1;j,ed=cells(q/[jw*1.5,th*1.3,jw*1.5]+seed,seed+7)
        lip=np.minimum(f,1-f)*th;off+=bed*side**.7*(.75*r+.35*j-.75*np.exp(-(lip/.75)**2)+.3*sm(.55,.95,f));tone+=.13*r-.30*np.exp(-(lip/.6)**2)*side
    j,e=cells(q/[jw,jw*jt,jw]+seed*3,seed+11);w=e*jw*.5;pat=.35+1.0*sm(-.35,.45,fb(V/31,seed+61,2));off+=pat*jo*(.9*j-.95*np.exp(-(w/.7)**2));tone+=.10*j-.34*np.exp(-(w/.55)**2)
    j,e=cells(q/[jw*.42,jw*jt*.36,jw*.42]+seed*5,seed+13);pat=sm(-.1,.5,fb(V/23,seed+63,2));off+=pat*jo*.42*(j-.8*np.exp(-(e*jw*.21/.5)**2));tone+=.07*j*pat
    g=1-np.abs(fb(q/[7.5,52,7.5],seed+17,3))*2.4;off-=run*np.clip(g,0,1)**3*side*1.1;tone-=.12*np.clip(g,0,1)**3*side
    off+=2.6*fb(V/[27,40,27],seed+65,2)*side*(0 if wood else 1.);off+=rough*(1.1*fb(V/9,seed+19,4)+.35*fb(V/2.6,seed+23,2))
    up=sm(.6,.9,N[:,1]);off=off*(1-.72*up);off=np.where(calm<1,np.minimum(off,.0)*calm*(calm>.02)+np.maximum(off,0)*calm**2,off)
    W=V+N*off[:,None]
    tread=(d<half)&(np.abs(V[:,1]-hy)<1.7)&(N[:,1]>.45);W[tread,1]=hy[tread]+.05*fb(V[tread]/2.,seed+29,2) # the way itself is trodden level
    near=(d<half+2.2)&~tread&(np.abs(V[:,1]-hy)<1.7)&(N[:,1]>.45);t=sm(half,half+2.2,d[near]);W[near,1]=hy[near]*(1-t)+W[near,1]*t
    return W,tone,d,hy
def paint(P,N,k,src,seed,lay,tone,way):
    """colour from the layout, then what weather does: pale lips, dark clefts, wet feet, streaks, moss in the lee"""
    tree,C=src;c=np.empty((len(P),3))
    for i,p in enumerate(P):
        q=tree.find_nearest(p);c[i]=C[q[2]] if q[2] is not None else .3
    g=c.mean(1,keepdims=True);veg=(c[:,1]>c[:,0]*1.07)&(c[:,1]>c[:,2]*1.35)
    s=fb(P/[5,42,5],seed+51,3);big=fb(P/33,seed+52,3)
    m=1+tone+.14*big+.10*s*(1-np.abs(N[:,1]));foot=sm(26,1,P[:,1]+7*big);c=c*m[:,None];c*=(1-foot*.30)[:,None]*(1+foot[:,None]*np.array([-.02,.0,.03]))
    c+=(.05+.05*s)[:,None]*np.clip(tone+.05,0,.3)[:,None]*3*g
    g=c.mean(1,keepdims=True);sat=SAT.get(k,.88);c=g+(c-g)*sat;c=c*np.minimum(1,.62/np.maximum(c.max(1,keepdims=True),.62))**.5
    return np.clip(c,.004,None),veg
def carve(k,quick=False):
    t0=time.time();first=k in FIRST;seed=(FIRST+SECOND).index(k)*7+3
    if first:
        m=F1;m.name=k;m.b=b=B(102);_,m.layer,cs=m.lands[k];m.pal=[hexc(c) for c in cs.split()];m.far=False;m.rng=random.Random(733+FIRST.index(k));keep=m.deposits,m.patina,m.shrine;m.deposits=m.patina=m.shrine=lambda:None
        getattr(m,'vi_'+k)();m.detail();m.deposits,m.patina,m.shrine=keep;n0=len(b.k['s']);tr=m.tree(m.pack(b.k));
        if k in('ochre','lion','fjord','violet','bone','thorn','amber','frost'): m.special(tr)
        n1=len(b.k['s']);b.solids_=None;m.shrine();way=[np.array(p,float) for p in m.route[:8]];walk=[np.array(p,float) for p in m.walk]
    else:
        m=F2;i=SECOND.index(k);m.init(i,m.sites[i]);b=m.b;m.accents(i);n1=len(b.k['s']);m.relic(i);way=[np.array(p,float) for p in m.path];walk=way
    rest=b.k['s'][n1:];b.k['s']=b.k['s'][:n1];P,C,U,comp,src=parts(b);b.k['s']=[]
    layer=np.array(LAYERS+['?'])[np.clip(U[:,0].astype(int),0,len(LAYERS))];groups={'rock':[],'wood':[]};stay=[];leaf=[];vines=[]
    for q in np.unique(comp):
        s=comp==q;lo=P[s].reshape(-1,3).min(0);hi=P[s].reshape(-1,3).max(0);size=np.linalg.norm(hi-lo);l=layer[s][0];e=U[s,1].max()
        if e>0 or l in KEEP and not(size>30 and l in('slate','obsidian')): 
            if l=='paint' and e<=0 and k in LEAF and size>2: leaf.append((lo,hi));continue
            stay.append(s);continue
        if l in('forest','jungle'):
            if size>40: groups['rock'].append(s);continue
            hh=(hi-lo)[1];ww=max((hi-lo)[0],(hi-lo)[2])
            if k in LEAF and l=='forest' and 4<size and hh<1.6*ww: leaf.append((lo,hi))
            elif l=='jungle': stay.append(s)
            elif hh>5: vines.append((lo,hi))
            continue
        if size<5: stay.append(s);continue
        groups['wood' if l in('bark','junglebark') and k not in('amber','fen') or k in('thorn','fen') and l in('bark','junglebark') else 'rock'].append(s)
    span=np.linalg.norm(np.ptp(P.reshape(-1,3),axis=0));vox=.85 if not quick else 1.5;near=[];far=[];col=[];total={'rock':30000,'wood':8000}
    if k in('thorn','fen'): total={'rock':20000,'wood':20000}
    for g,L in groups.items():
        if not L: continue
        s=np.any(L,0);A=P[s];q=A.reshape(-1,3);tree=BVHTree.FromPolygons(q.tolist(),np.arange(len(q)).reshape(-1,3).tolist(),all_triangles=True);D=(tree,C[s].mean(1))
        V,F=weld(A,vox);F=F[V[F][:,:,1].max(1)>-23]
        W,tone,d,hy=wear(V,F,k,seed,way,g=='wood');lay=ROCK[k][0] if g=='rock' else 'junglebark'
        for n,store in((total[g],near),(2300 if g=='rock' else 1100,far)):
            v,f=fewer(W,F,n);cn=corners(v,f,34 if store is near else 48);fnn=norm(fn(v,f)+1e-12)
            # tone, from the nearest point of the full rock
            u=np.unique(f);vn_=vnorm(v,f);tr=BVHTree.FromPolygons(W.tolist(),F.tolist(),all_triangles=True);tt=np.zeros(len(v))
            for i in u: h=tr.find_nearest(v[i]);tt[i]=tone[F[h[2]]].mean() if h[2] is not None else 0
            c,veg=paint(v,vn_,k,D,seed,lay,tt,way);dw,hw=flat(v,way);cc=c[f];vg=veg[f].sum(1)>1
            green=vg&(fnn[:,1]>.52);road=(dw[f].mean(1)<2.7)&(np.abs(v[f][:,:,1].mean(1)-hw[f].mean(1))<1.6)&(fnn[:,1]>.6)&(g=='rock')
            for sel,la,mul in((green&~road,'grass',1.),(road,'gravel',1.),(~green&~road,lay,1.)):
                if not sel.any(): continue
                x=cc[sel];mean=MEAN[la];keep_=.75 if la==lay else 1.
                if la=='gravel': x=x*.6+x.mean(2,keepdims=True)*np.array([.46,.40,.32])
                store.append((v[f][sel],cn[sel],x/mean,la))
            if store is near: col.append(v[f])
    b.solids=[q for q in b.solids if any(q[0] is d for d in rest)];b.k={'s':rest};b.cur=b.k;b.col=[]
    for p,n,c,la in near: b.tri(p,n,None,la,np.clip(c,0,1.))
    for s in stay: b.tri(P[s],None,None,int(U[s,0][0]),C[s],emit=float(U[s,1][0]) if U[s,1][0]>0 else 0.)
    with b.far():
        for p,n,c,la in far: b.tri(p,n,None,la,np.clip(c,0,1.))
        kinds={}
        for s in stay:
            if np.linalg.norm(np.ptp(P[s].reshape(-1,3),axis=0))>9: kinds.setdefault((int(U[s,0][0]),round(float(max(U[s,1][0],0)),2)),[]).append(s)
        for (la,e),L in kinds.items():
            s=np.any(L,0);u,inv=np.unique(np.round(P[s].reshape(-1,3),2),axis=0,return_inverse=True);fc=inv.reshape(-1,3);v,fc=fewer(u,fc,900);t=BVHTree.FromPolygons(u.tolist(),inv.reshape(-1,3).tolist(),all_triangles=True);m=C[s].mean(1)
            c=np.array([m[t.find_nearest(p)[2] or 0] for p in v[fc].mean(1)]);b.tri(v[fc],None,None,la,np.repeat(c[:,None],3,1),emit=e)
    grow(b,k,leaf,vines,col,seed,way)
    b.col=[np.concatenate(col)]+[P[s] for s in stay if np.linalg.norm(np.ptp(P[s].reshape(-1,3),axis=0))>2.5 and layer[s][0] not in('glassdark','fabric','forest','jungle')]
    n=lambda q:sum(len(d['p']) for z in q.values() for d in z);print(k,'near',n(b.k),'far',n(b.farv),'solid',sum(map(len,b.col)),'leaf',len(leaf),'%.0f s'%(time.time()-t0),flush=True)
    b.save('vi_'+k,0 if quick else 13.,7);print(k,'%.0f s'%(time.time()-t0),flush=True)
def grow(b,k,leaf,vines,col,seed,way):
    """crowns of real leaves where the layout had lumps, and brush on whatever is green and level"""
    q=np.random.default_rng(seed);cell,a,z=LEAF.get(k,('broad','3c5426','8c9a48'))
    def pad(p,r,n,size,near=True):
        for j in range(n):
            t=1-1.8*(j+.5)/n;h=max(0,1-t*t)**.5;an=j*2.39996+q.random();d=np.array([h*np.cos(an),t,h*np.sin(an)]);o=p+d*r*(.6 if j%3==1 else .94);nn=norm(d*[.8,1,.8]+Y*.45);sd=norm(np.cross(nn+q.normal(size=3)*.45,Y)+q.normal(size=3)*.25);up=norm(np.cross(sd,nn)+q.normal(size=3)*.45)
            if up[1]>.2 and d[1]<.3: up=-up
            w=size*(.75+.6*q.random());tint=np.clip((hexc(a)*(1-.5-.5*t)+hexc(z)*(.5+.5*t))*(.75+.5*q.random())/.40,0,1);b.card(o-up*w*.5,up,sd,w,w,cell,tint,nn,float(np.clip(.52+.42*d[1]+.28*h,.33,1)),-.35)
    while True: # lumps that hang together are one crown
        done=True
        for i in range(len(leaf)):
            for j in range(len(leaf)-1,i,-1):
                (a0,a1),(b0,b1)=leaf[i],leaf[j];l=np.minimum(a0,b0);h=np.maximum(a1,b1)
                if np.linalg.norm((a0+a1-b0-b1)/2)<.42*(np.linalg.norm(a1-a0)+np.linalg.norm(b1-b0)) and (h-l).max()<17: leaf[i]=(l,h);leaf.pop(j);done=False
        if done: break
    print(k,'crowns',len(leaf))
    for lo,hi in leaf:
        r=np.maximum((hi-lo)/2,.8);p=(lo+hi)/2;s=float(np.clip(r.mean()*.75,1.1,4.));ar=r[0]*r[2]+1.6*r[1]*(r[0]+r[2])
        with b.collide(False):
            core=[(p+Y*r[1]*t,r[0]*w,r[2]*w) for t,w in((-.35,.12),(-.05,.36),(.35,.4),(.6,.12))];b.loft(core,'forest',np.clip(hexc(a)*.4/MEAN['forest'],0,1),7)
        pad(p,r,int(np.clip(ar/(s*s)*3.,14,80)),s)
        with b.far(): b.loft(core,'forest',np.clip(hexc(a)*.7/MEAN['forest'],0,1),4);pad(p,r,int(np.clip(ar/(s*s)*.5,3,9)),s*1.9)
    if vines and col:
        T=np.concatenate(col).reshape(-1,3);tree=BVHTree.FromPolygons(T.tolist(),np.arange(len(T)).reshape(-1,3).tolist(),all_triangles=True)
        for lo,hi in vines: # ivy down the faces, laid on the rock where it is now
            h=hi[1]-lo[1];w=max(1.5,min(3.2,max(hi[0]-lo[0],hi[2]-lo[2])*.6));p=(lo+hi)/2;best=None
            for an in range(8): # which way is out?
                o=np.array([np.cos(an*.785),0,np.sin(an*.785)]);r=tree.ray_cast(p+o*14,-o,28)
                if r[0] is not None and (best is None or abs(r[3]-14)<best[0]): best=(abs(r[3]-14),o)
            if best is None: continue
            o=best[1];sd=np.cross(Y,o);y=hi[1];last=None
            while y>lo[1]:
                r=tree.ray_cast(p*[1,0,1]+Y*y+o*14,-o,24)
                if r[0] is None: y-=2.;last=None;continue
                e=np.array(r[0])+o*.35;l=2.6+1.2*q.random();t=(y-lo[1])/h
                tint=np.clip((hexc('22381a')*(1-t)+hexc('5c7a34')*t)*(.75+.5*q.random())/.40,0,1);dn=norm((e-last)+1e-6) if last is not None and (e-last)[1]<-.5 else -Y
                b.card(e-dn*.8+sd*q.normal()*.45,dn,sd,w*(.7+.6*q.random())*(.45+.55*t),l+1.2,'vine',tint,norm(o+Y*.5),.8,.2)
                if q.random()<.6: b.card(e+sd*q.normal()*w*.4,norm(-Y+sd*q.normal()*.3),sd,1.3,1.3,'broad',tint,norm(o+Y*.5),.8,-.3)
                last=e;y-=l*.8
    if not col: return
    T=np.concatenate(col);n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(n,axis=1)/2;n=norm(n+1e-12)
    G=np.concatenate([np.concatenate([d['p'] for d in b.k['s'] if d['u2'][0,0,0]==LAYERS.index('grass')])]) if any(d['u2'][0,0,0]==LAYERS.index('grass') for d in b.k['s']) else None
    if G is None: return
    ng=np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0]);ag=np.linalg.norm(ng,axis=1)/2;num=int(np.clip(ag.sum()/75,10,150))
    for i in q.choice(len(G),num,p=ag/ag.sum()):
        w=q.dirichlet([1,1,1]);p=w@G[i]
        if flat(p[None],way)[0][0]<5: continue
        r=np.array([1.,.7,1.])*(.9+1.9*q.random()**2);pad(p+Y*r[1]*.35,r,int(6+3*r[0]),1.1+.35*r[0])
if __name__=='__main__':
    for k in [n for n in args if n in FIRST+SECOND] or FIRST+SECOND: carve(k,'quick' in args)
