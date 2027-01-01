"""Model kit. Everything is assembled from convex, bevelled pieces and written as .glb.
Vertex layout: UV0 metres/layer scale | UV1 (material layer, emission) | COLOR rgb tint, a = baked AO.
Because the material travels per vertex, a whole castle wing is one draw call. Kinds:
 s = surface, l = foliage card, f = facade (interior-mapped windows), g = glass, h = hologram.
Node names: mesh, far (distant LOD), col (collision)."""
import time
import numpy as np, json, struct, os, math, contextlib
from common import GAME
from textures import LAYERS
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
L={n:i for i,n in enumerate(LAYERS)}
SC=dict(ashlar=2.6,flags=2.8,boards=1.6,slates=2.6,bricks=2.0,crag=5,scales=2.6,cinders=5,palebark=3,paleroot=1.6,lightmoss=4,lightrock=7,lightthatch=1.4,lightshingle=2.2,lightcobble=2.2,lightearth=3,castle=2.6,flagstone=2.8,planks=1.6,slate=2.6,rooftile=2.6,concrete=4,plaster=3.5,pavers=3,cliff=5,mossrock=4,ring=14,bark=1.6,junglebark=3,redrock=7,asphalt=5,paint=2.5,brushed=1.5,fabric=.5,gold=.8,leather=.6,fur=.7,feather=.5,skin=.6,ore=2.4,thatch=1.4,glassdark=4,snow=5,grass=2.5,forest=3,jungle=3,sand=4,dirt=3,brick=2.0,cobble=2.2,rubble=3.4,shingle=2.2,gravel=2.6,tile=1.6,corrugated=2.4,marble=3.2,ash=4,basalt=6,obsidian=3,felrock=5,sinew=2.6,hellsteel=2.6,clinker=5,holystone=3.6)
CM=np.array([1.,1.,1.,1.])
CRISP=not os.environ.get('BLUNT')
SOFT={'snow','grass','forest','jungle','lightmoss'} # what a lump of is round
CARDS=['broad','pine','fern','palm','bigleaf','flower','vine','bloom']
def hexc(c):
    if isinstance(c,str): c=[(int(c[i:i+2],16)/255)**2.2 for i in(0,2,4)]
    return np.array(c,float)
def put(p,b): # Windows may hold a file for a moment after somebody has looked at it
    for i in range(40):
        try:
            with open(p,'wb') as f: f.write(b)
            return
        except OSError:
            if i==39: raise
            time.sleep(.25)
def rot(ax,ay=0,az=0):
    a,b,c=np.radians([ax,ay,az]);X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]);Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]);Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]);return Y@X@Z
def norm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def frame(d):
    d=norm(np.asarray(d,float));u=np.array([1.,0,0]) if abs(d[1])>.9 else np.array([0,1.,0]);x=norm(np.cross(u,d));return x,np.cross(d,x),d
def _rims(R):
    """rings with a small rounded shoulder put in at each open end"""
    R=[list(r) for r in R];e=[0,0]
    for k in(0,1):
        a,b=(R[0],R[1]) if k==0 else (R[-1],R[-2]);d=np.array(b[0],float)-np.array(a[0],float);l=np.linalg.norm(d);r=min(a[1],a[2]);t=min(.03,r*.2,l*.2)
        if r<.03 or t<.003: continue
        lid=[tuple(a[0]),a[1]-t,a[2]-t];g=t/l;side=[tuple(np.array(a[0],float)+d*g),a[1]+(b[1]-a[1])*g,a[2]+(b[2]-a[2])*g];e[k]=1
        R=[lid,side]+R[1:] if k==0 else R[:-1]+[side,lid]
    return ([tuple(r) for r in R],e) if any(e) else None
class B:
    def __init__(s,seed=0): s.k={};s.detv={};s.det=False;s.farv={};s.midv={};s.impv={};s.M=np.eye(4);s.r=np.random.default_rng(seed);s.col=[];s.cur=s.k;s.solid=False;s.inside=False;s.anchor={};s.solids=[]
    @contextlib.contextmanager
    def at(s,p=(0,0,0),r=(0,0,0),k=1.):
        o=s.M;m=np.eye(4);m[:3,:3]=rot(*r)*k if np.isscalar(k) else rot(*r)@np.diag(k);m[:3,3]=p;s.M=o@m;yield s;s.M=o
    @contextlib.contextmanager
    def far(s): s.cur=s.farv;yield s;s.cur=s.k
    @contextlib.contextmanager
    def mid(s): s.cur=s.midv;yield s;s.cur=s.k
    @contextlib.contextmanager
    def imp(s): s.cur=s.impv;yield s;s.cur=s.k
    @contextlib.contextmanager
    def collide(s,on=True): o=s.solid;s.solid=on;yield s;s.solid=o
    @contextlib.contextmanager
    def indoor(s): o=s.inside,s.det;s.inside=s.det=True;yield s;s.inside,s.det=o
    @contextlib.contextmanager
    def detail(s): o=s.det;s.det=True;yield s;s.det=o # drawn only from close by, in a mesh of its own
    def mark(s,name,p): s.anchor[f'{name}#{len(s.anchor)}' if name in s.anchor else name]=[float(x) for x in (s.M@np.array([*p,1]))[:3]]
    def flame(s,p,w,h): s.mark(f'f{int(w*100)}x{int(h*100)}e',p) # a living flame, drawn by flame.gdshader: base point, width, height
    def tri(s,P,N,UV,layer,tint,kind='s',emit=0.,ao=None,J=None,W=None):
        """P (n,3,3) local triangles"""
        P=np.asarray(P,float);n=len(P);R=s.M[:3,:3];p=P@R.T+s.M[:3,3];c=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);fl=np.linalg.det(R)<0
        if N is None: nn=np.repeat(norm(-c if fl else c)[:,None],3,1)
        else: nn=norm(np.asarray(N,float)@np.linalg.inv(R))
        if UV is None:
            a=np.abs(nn[:,0]);ax=np.argmax(a*np.array([1.,1.02,1.01]),1);q=p/(1. if kind=='f' else SC.get(layer,2.));u=np.where((ax==0)[:,None],q[...,2],q[...,0]);v=np.where((ax==1)[:,None],q[...,2],q[...,1]*(1 if kind=='f' else -1));UV=np.stack([u,v],-1)
        t=np.broadcast_to(np.asarray(hexc(tint) if isinstance(tint,str) else tint,float),(n,3,3) if np.ndim(tint)<3 else np.shape(tint))
        a=np.ones((n,3)) if ao is None else np.broadcast_to(ao,(n,3))
        d=dict(p=p,n=nn,uv=np.broadcast_to(UV,(n,3,2)),u2=np.broadcast_to(np.array([L.get(layer,0) if isinstance(layer,str) else layer,-1. if s.inside and not emit and kind=='s' else emit],float),(n,3,2)),c=np.concatenate([t,a[...,None]],-1),j=np.zeros((n,3,4)) if J is None else J,w=np.tile([1.,0,0,0],(n,3,1)) if W is None else W)
        if fl: d={k:x[:,::-1] for k,x in d.items()}
        (s.detv if s.det and s.cur is s.k else s.cur).setdefault(kind,[]).append(d)
        if s.solid and kind!='l': s.col.append(d['p'])
    def poly(s,V,F,layer,tint='ffffff',kind='s',emit=0.,orient=True,uv=None,bev=0.):
        V=np.asarray(V,float);c=V.mean(0);T=[];U=[]
        for f in F:
            q=V[list(f)];uu=None if uv is None else [uv[i] for i in f]
            nn=sum(np.cross(q[i]-q[0],q[i+1]-q[0]) for i in range(1,len(q)-1))
            if orient and nn@(q.mean(0)-c)<0: q=q[::-1];uu=uu and uu[::-1]
            for i in range(1,len(q)-1):T.append([q[0],q[i],q[i+1]]);uu and U.append([uu[0],uu[i],uu[i+1]])
        s.tri(T,None,U or None,layer,tint,kind,emit)
        if CRISP and kind=='s' and orient and uv is None and not emit and len(F)<=14 and np.ndim(tint)<2 and (s.cur is s.k):
            d=(s.detv if s.det else s.k)['s'][-1];s.solids.append((d,d['p'].copy(),V@s.M[:3,:3].T+s.M[:3,3],[tuple(q) for q in F],layer,bev))
    def crisp(s):
        """nothing in the world has a perfect corner. Every solid piece gets its open edges taken off, softly shaded from face to face and marked (layer + .25) so that
        the shader can wear them pale. Where two pieces lie flush, or one runs into another, the edge is left: no seams"""
        S=[q for q in s.solids if any(q[0] is d for d in s.k.get('s',[])+s.detv.get('s',[])) and q[0]['p'].shape==q[1].shape and np.array_equal(q[0]['p'],q[1])] if len(s.solids)<400 else None
        if S is None: live={id(d) for d in s.k.get('s',[])+s.detv.get('s',[])};S=[q for q in s.solids if id(q[0]) in live and q[0]['p'].shape==q[1].shape and np.array_equal(q[0]['p'],q[1])]
        s.solids=[]
        if not S: return
        lo=np.array([q[2].min(0) for q in S]);hi=np.array([q[2].max(0) for q in S]);big=np.linalg.norm(hi.max(0)-lo.min(0));G=[]
        for d,_,V,F,_,_ in S:
            c=V.mean(0);P=[]
            for f in F:
                q=V[list(f)];n=sum(np.cross(q[i]-q[0],q[i+1]-q[0]) for i in range(1,len(q)-1));l=np.linalg.norm(n)
                if l<1e-9: P=None;break
                n=n/l
                if n@(q.mean(0)-c)<0: f=f[::-1];n=-n
                P.append((f,n,n@q.mean(0)))
            G.append(P)
        N=[None if g is None else np.array([[*n,o] for _,n,o in g]) for g in G]
        def buried(i,p): # does this point lie inside some other piece?
            for j in np.nonzero((lo<p).all(1)&(hi>p).all(1))[0]:
                if j!=i and N[j] is not None and (N[j][:,:3]@p<N[j][:,3]-1e-5).all(): return True
            return False
        for i,(d,p0,V,_,layer,bev) in enumerate(S):
            if G[i] is None or (d['u2'][...,1]>0).any() or np.ptp(d['u2'][...,0])>.01: continue
            ext=np.sort(hi[i]-lo[i]);e_={}
            if ext[0]<.012 or ext[2]<max(.05,big*.012): continue
            b0=min(bev or np.clip(ext[0]*.09,.004,.05),ext[0]*.24);bad=False
            for k,(f,n,o) in enumerate(G[i]):
                for a,b_ in zip(f,f[1:]+f[:1]):
                    if (a,b_) in e_: bad=True
                    e_[a,b_]=k
            if bad or any((b_,a) not in e_ for a,b_ in e_): continue
            hard={}
            for (a,b_),k in e_.items():
                g=e_[b_,a]
                if g<k: continue
                n,m=G[i][k][1],G[i][g][1];h=n@m<.90
                if h and len(S)>1:
                    t=0
                    for u in(.12,.5,.88):
                        p=V[a]*(1-u)+V[b_]*u;t+=buried(i,p+(n-m)*.008) or buried(i,p+(m-n)*.008)
                    h=t<2
                hard[a,b_]=hard[b_,a]=h
            if not any(hard.values()): continue
            for b in(b0,b0*.5):
                C={};ok=True
                for k,(f,n,o) in enumerate(G[i]):
                    m=len(f);q=V[list(f)];D=norm(np.roll(q,-1,0)-q);I=np.cross(n,D);off=np.array([b if hard[f[t],f[(t+1)%m]] else 0. for t in range(m)]);Q=[]
                    for t in range(m): # where the two moved edges meet
                        u=(t-1)%m;den=np.cross(D[u],D[t])@n
                        if abs(den)<.05: w=(I[u]*off[u]+I[t]*off[t])/2
                        else: w=(D[t]*off[u]*-1.+D[u]*off[t])/den
                        Q.append(q[t]+w);C[k,f[t]]=q[t]+w
                    E=np.roll(Q,-1,0)-np.array(Q)
                    if ((E*D).sum(1)<np.linalg.norm(np.roll(q,-1,0)-q,axis=1)*.25).any(): ok=False;break
                if ok: break
            if not ok: continue
            T=[];M=[];A=[];fl=[]
            def add(ps,ns,ax,edge):
                for t in range(1,len(ps)-1):
                    q=[ps[0],ps[t],ps[t+1]];c=np.cross(q[1]-q[0],q[2]-q[0])
                    if np.linalg.norm(c)<1e-9: continue
                    z=[ns[0],ns[t],ns[t+1]]
                    if c@(z[0]+z[1]+z[2])<0: q=q[::-1];z=z[::-1]
                    T.append(q);M.append(z);A.append(ax);fl.append(edge)
            for k,(f,n,o) in enumerate(G[i]): add([C[k,v] for v in f],[n]*len(f),n,0.)
            for (a,b_),k in e_.items():
                g=e_[b_,a]
                if g>k and hard[a,b_]: n,m=G[i][k][1],G[i][g][1];add([C[k,b_],C[k,a],C[g,a],C[g,b_]],[n,n,m,m],n,1.)
            for v in range(len(V)):
                r=[k for k,(f,_,_) in enumerate(G[i]) if v in f]
                if len(r)<3 or not any(h and v in e for e,h in hard.items()): continue
                o_=[r[0]]
                while len(o_)<len(r): # walk round the corner
                    f=G[i][o_[-1]][0];w=f[f.index(v)-1];g=e_.get((v,w))
                    if g is None or g in o_: break
                    o_.append(g)
                if len(o_)==len(r): add([C[k,v] for k in o_],[G[i][k][1] for k in o_],G[i][o_[0]][1],1.)
            T=np.array(T);M=np.array(M);A=np.abs(np.array(A));fl=np.array(fl);m=len(T);ax=np.argmax(A*np.array([1.,1.02,1.01]),1);q=T/SC.get(layer,2.);u=np.where((ax==0)[:,None],q[...,2],q[...,0]);v=np.where((ax==1)[:,None],q[...,2],-q[...,1])
            c=np.broadcast_to(d['c'][0,0],(m,3,4)).copy()
            if np.ptp(d['c'].reshape(-1,4),axis=0).max()>.004: # painted corner by corner after it was made: every new corner takes after the nearest old one
                o=p0.reshape(-1,3);c=d['c'].reshape(-1,4)[((T.reshape(-1,1,3)-o[None])**2).sum(2).argmin(1)].reshape(m,3,4)
            u2=np.broadcast_to(d['u2'][0,0],(m,3,2)).copy();u2[...,0]+=.25*fl[:,None]
            new=dict(p=T,n=M,uv=np.stack([u,v],-1),u2=u2,c=c,j=np.broadcast_to(d['j'][0,0],(m,3,4)).copy(),w=np.broadcast_to(d['w'][0,0],(m,3,4)).copy());d.update(new)
    def colbox(s,c,z):
        o=s.solid;k=s.cur;s.cur={};s.solid=True;s.box(c,z,0);s.cur=k;s.solid=o
    def box(s,c,z,layer,tint='ffffff',bev=0.,kind='s',emit=0.,taper=1.):
        c=np.array(c,float);h=np.array(z,float)/2;sg=[(x,y,k) for x in(-1,1) for y in(-1,1) for k in(-1,1)];soft=CRISP and kind=='s' and not emit and s.cur is s.k and bev<=.07
        if not bev or soft:
            V=np.array([(x*h[0]*(taper if y>0 else 1),y*h[1],k*h[2]*(taper if y>0 else 1)) for x,y,k in sg])+c;F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
        else:
            b=min(bev,h.min()*.49);V=[];ix={}
            for sgn in sg:
                for a in range(3):
                    v=np.array(sgn)*(h-b);v[a]=sgn[a]*h[a]
                    if sgn[1]>0: v[[0,2]]*=taper
                    ix[sgn,a]=len(V);V.append(v+c)
            F=[tuple(ix[q,a] for q in sg) for a in range(3)];F=[(ix[x,a]) for x in sg for a in(0,1,2)] and [];o=[(-1,-1),(1,-1),(1,1),(-1,1)]
            for a in range(3):
                e=[i for i in range(3) if i!=a]
                for sa in(-1,1):
                    q=[]
                    for (m,n) in o: t=[0,0,0];t[a]=sa;t[e[0]]=m;t[e[1]]=n;q.append(ix[tuple(t),a])
                    F.append(tuple(q))
                for m in(-1,1):
                    for n in(-1,1):
                        t0=[0,0,0];t0[a]=-1;t0[e[0]]=m;t0[e[1]]=n;t1=list(t0);t1[a]=1;F.append((ix[tuple(t0),e[0]],ix[tuple(t0),e[1]],ix[tuple(t1),e[1]],ix[tuple(t1),e[0]]))
            F+=[tuple(ix[q,a] for a in range(3)) for q in sg]
        s.poly(V,F,layer,tint,kind,emit,bev=bev if soft else 0.)
    def loft(s,rings,layer,tint='ffffff',n=8,smooth=True,cap=True,wts=None,kind='s',emit=0.,vs=1.,tints=None,us=None,phase=0.,sq=1.,uvr=None):
        """rings: [(center, rx, rz[, up/dir frame])]; superellipse sq<1 = boxier. wts: per ring {bone:w}"""
        rim=None;R_=max(max(r[1],r[2]) for r in rings)
        if CRISP and kind=='s' and s.cur is s.k and smooth and not emit:
            if sq==1. and 6<=n<24 and R_>.09 and us is None: # round enough that no corner shows
                while n<24 and R_*(1-np.cos(np.pi/n))>.012+.004*R_: n*=2
            if cap and len(rings)>1 and wts is None and len(rings[0])==3: rim=_rims(rings)
        if CRISP and kind=='s' and s.cur is s.k and not emit and sq==1. and wts is None and .07<R_<1.15 and len(rings[0])==3 and 7<=n<20 and (smooth or n>=9) and all(abs(r[1]-r[2])<1e-6 for r in rings) and (us is not None or not smooth):
            n*=3 if n<=10 else 2;turned=True;smooth=True # a barrel, a jar, a wheel: round about, with its edges kept
        else: turned=False
        if rim: rings,ends=rim;tints=None if tints is None else [tints[0]]*ends[0]+list(tints)+[tints[-1]]*ends[1]
        m=len(rings);C=np.array([r[0] for r in rings],float);a=np.arange(n)/n*2*np.pi+phase;ca,sa=np.cos(a),np.sin(a);ca=np.sign(ca)*np.abs(ca)**sq;sa=np.sign(sa)*np.abs(sa)**sq
        D=np.gradient(C,axis=0) if m>1 else np.array([[0,1,0.]]);V=[];px=None
        for i,r in enumerate(rings):
            d=norm(D[i])
            if px is None: x=np.array([1.,0,0]) if abs(d[0])<.9 else np.array([0,0,-1.])
            else: x=px
            x=norm(x-d*(x@d));z=np.cross(x,d);px=x;V.append(C[i]+np.outer(ca*r[1],x)+np.outer(sa*r[2],z))
        V=np.array(V);NN=np.zeros_like(V)
        for i in range(m):
            i0,i1=max(i-1,0),min(i+1,m-1);t=V[i1]-V[i0];e=np.roll(V[i],-1,0)-np.roll(V[i],1,0);q=np.cross(e,t);q=q*np.sign(((V[i]-C[i])*q).sum(1)+1e-12)[:,None];NN[i]=norm(q)
        if rim: # the side keeps its shading to the very rim, and the rim turns over into the lid
            if ends[0]: NN[0]=norm(C[0]-C[1]);q=np.cross(np.roll(V[1],-1,0)-np.roll(V[1],1,0),V[2]-V[1]);NN[1]=norm(q*np.sign(((V[1]-C[1])*q).sum(1)+1e-12)[:,None])
            if ends[1]: NN[-1]=norm(C[-1]-C[-2]);q=np.cross(np.roll(V[-2],-1,0)-np.roll(V[-2],1,0),V[-2]-V[-3]);NN[-2]=norm(q*np.sign(((V[-2]-C[-2])*q).sum(1)+1e-12)[:,None])
        ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]/SC.get(layer,2.)*vs;avg=np.mean([r[1]+r[2] for r in rings])*np.pi/SC.get(layer,2.);ur=us or max(1,round(avg));T=[];N=[];U=[];J=[];W=[];TT=[]
        NS=None
        if turned and m>1: # each band of the profile has its own slope; where two meet gently they share it
            SG=[]
            for i in range(m-1):
                t=V[i+1]-V[i];e=np.roll(V[i],-1,0)-np.roll(V[i],1,0);e2=np.roll(V[i+1],-1,0)-np.roll(V[i+1],1,0);q=np.cross(e+e2,t);o_=(V[i]-C[i])+(V[i+1]-C[i+1]);q=q*np.sign((o_*q).sum(1)+1e-12)[:,None];SG.append(norm(q))
            NS=[]
            for i in range(m-1):
                a_,b_=SG[i],SG[i]
                if i>0 and (SG[i-1]*SG[i]).sum(1).mean()>.86: a_=norm(SG[i-1]+SG[i])
                if i<m-2 and (SG[i+1]*SG[i]).sum(1).mean()>.86: b_=norm(SG[i+1]+SG[i])
                NS.append((a_,b_))
        def wj(i):
            j=np.zeros(4);w=np.zeros(4);q=(wts[i] if wts else {0:1.})
            for k,(b,x) in enumerate(q.items()): j[k]=b;w[k]=x
            return j,w/w.sum()
        ws=[wj(i) for i in range(m)];flip=np.dot(np.cross(V[0][1]-V[0][0],V[-1][0]-V[0][0]),V[0][0]-C[0])<0 if m>1 else False
        for i in range(m-1):
            for k in range(n):
                k2=(k+1)%n;u0,u1=k/n*ur,(k+1)/n*ur;q=[(i,k,u0),(i,k2,u1),(i+1,k2,u1),(i+1,k,u0)]
                if flip:q=q[::-1]
                for t in((0,1,2),(0,2,3)):
                    T.append([V[q[g][0]][q[g][1]] for g in t]);N.append([(NN[q[g][0]] if NS is None else NS[i][q[g][0]-i])[q[g][1]] for g in t]);U.append([(q[g][2],-ln[q[g][0]]) for g in t]);J.append([ws[q[g][0]][0] for g in t]);W.append([ws[q[g][0]][1] for g in t]);tints is not None and TT.append([hexc(tints[q[g][0]]) for g in t])
        if cap:
            for i,sg in((0,-1),(m-1,1)):
                if rings[i][1]<.004: continue
                nn=norm(D[i])*sg
                for k in range(n):
                    q=[C[i],V[i][k],V[i][(k+1)%n]]
                    if np.cross(q[1]-q[0],q[2]-q[0])@nn<0:q=[q[0],q[2],q[1]]
                    T.append(q);N.append([nn]*3);U.append([(p[0]/SC.get(layer,2.),(p[2]+p[1])/SC.get(layer,2.)) for p in q]);J.append([ws[i][0]]*3);W.append([ws[i][1]]*3);tints is not None and TT.append([hexc(tints[i])]*3)
        s.tri(T,N if smooth else None,np.array(U),layer,np.array(TT) if tints is not None else tint,kind,emit,J=np.array(J),W=np.array(W))
        if rim:
            d=(s.detv if s.det else s.k)[kind][-1];d['u2']=d['u2'].copy();ends[0] and d['u2'].__setitem__((slice(0,2*n),slice(None),0),d['u2'][0,0,0]+.25);ends[1] and d['u2'].__setitem__((slice(2*n*(m-2),2*n*(m-1)),slice(None),0),d['u2'][2*n,0,0]+.25)
    def cyl(s,p0,p1,r0,r1=None,layer='concrete',tint='ffffff',n=8,smooth=True,**k): r1=r0 if r1 is None else r1;s.loft([(p0,r0,r0),(p1,r1,r1)],layer,tint,n,smooth,**k)
    def lathe(s,prof,layer,tint='ffffff',n=10,c=(0,0,0),smooth=True,**k): s.loft([((c[0],c[1]+y+i*1e-4,c[2]),r,r) for i,(r,y) in enumerate(prof)],layer,tint,n,smooth,**k)
    def prism(s,poly,y0,y1,layer,tint='ffffff',**k):
        n=len(poly);V=[(x,y0,z) for x,z in poly]+[(x,y1,z) for x,z in poly];s.poly(V,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],layer,tint,**k)
    def extr(s,prof,length,layer,tint='ffffff',**k):
        """convex profile in xy, extruded along z, centred"""
        n=len(prof);V=[(x,y,-length/2) for x,y in prof]+[(x,y,length/2) for x,y in prof];s.poly(V,[tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],layer,tint,**k)
    def rock(s,c,z,layer,tint='ffffff',sub=2,rough=.22,flat=.5,cuts=7,smooth=False,**k):
        """boulder: icosphere chopped by random planes so it reads as fractured stone"""
        import bmesh
        bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1);V=np.array([v.co[:] for v in bm.verts]);F=[[v.index for v in f.verts] for f in bm.faces];bm.free()
        for i in range(cuts): d=norm(s.r.normal(size=3));o=.55+.35*s.r.random();q=V@d-o;V=V-np.outer(np.maximum(q,0),d)
        V*=(1+(s.r.random((len(V),1))-.5)*rough*.5);V[:,1]=np.where(V[:,1]<-flat,-flat+(V[:,1]+flat)*.15,V[:,1]);
        if CRISP and layer in SOFT and not k and s.cur is s.k and max(z)>.45: return s._soft(V,F,np.array(z,float),np.array(c,float),layer,tint)
        V=V*np.array(z)/1+np.array(c);s.poly(V,F,layer,tint,**k)
    def _soft(s,V,F,z,c,layer,tint):
        """snow, turf and clipped hedge do not break like stone: the same lump in the same place, drawn finer, its corners rounded off and shaded smooth"""
        lo,hi=V.min(0),V.max(0);F=np.array(F)
        for _ in range(2 if max(z)>3.4 or len(F)<100 and max(z)>1.6 else 1):
            e={};nV=list(V)
            def mid(a,b):
                q=(min(a,b),max(a,b))
                if q not in e: e[q]=len(nV);nV.append((V[a]+V[b])/2)
                return e[q]
            F=np.array([t for a,b,d in F for x,y,w in [(mid(a,b),mid(b,d),mid(d,a))] for t in((a,x,w),(x,b,y),(w,y,d),(x,y,w))]);V=np.array(nV)
            for _ in range(3):
                S_=np.zeros_like(V);n=np.zeros(len(V))
                for a,b in((0,1),(1,2),(2,0)): np.add.at(S_,F[:,a],V[F[:,b]]);np.add.at(S_,F[:,b],V[F[:,a]]);np.add.at(n,F[:,a],1);np.add.at(n,F[:,b],1)
                V=V*.45+S_/n[:,None]*.55
        V=(V-V.min(0))/np.maximum(np.ptp(V,axis=0),1e-6)*(hi-lo)+lo
        if layer!='snow': q=V*z;V=V*(1+.035*np.sin(q[:,0]*2.9+q[:,1]*1.3+c[0])*np.sin(q[:,1]*2.6+q[:,2]*1.7+c[1])*np.sin(q[:,2]*2.7+q[:,0]*.9))[:,None] # a hedge is never quite even
        V=V*z+c;T=V[F];fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);flip=((T.mean(1)-V.mean(0))*fn).sum(1)<0
        if flip.mean()>.5: F=F[:,::-1];T=V[F];fn=-fn
        N=np.zeros_like(V)
        for a in range(3): np.add.at(N,F[:,a],fn)
        s.tri(T,norm(N)[F],None,layer,tint)
    def card(s,c,up,side,w,h,cell,tint='ffffff',nrm=None,ao=1.,wind=.5,bend=0.,seg=1,two=False,J=None,W=None,cur=None):
        """foliage quad; base at c, grows along up. nrm=shared soft normal"""
        up=norm(np.array(up,float));side=norm(np.array(side,float));fn=norm(np.cross(side,up));T=[];U=[];N=[];A=[];ci=CARDS.index(cell);P=[];p=np.array(c,float);d=up.copy()
        for i in range(seg+1):
            P.append((p-side*w/2,p+side*w/2));d=norm(d+np.array([0,-bend/seg,0]));p=p+d*h/seg
        for i in range(seg):
            a,b=P[i];e,f=P[i+1];v0,v1=1-i/seg,1-(i+1)/seg;x0,x1=(ci+.01)/8,(ci+.99)/8;q=[(a,x0,v0),(b,x1,v0),(f,x1,v1),(e,x0,v1)]
            for t in((0,1,2),(0,2,3)):T.append([q[g][0] for g in t]);U.append([(q[g][1],min(max(q[g][2],.004),.996)) for g in t]);A.append([wind*(1-q[g][2]) if wind>=0 else -wind for g in t])
        T=np.array(T);nn=np.tile(fn if nrm is None else norm(np.array(nrm,float)),(len(T),3,1));cu=s.detv if s.det and s.cur is s.k else s.cur;n0=len(cu.get('l',[]));s.tri(T,nn,np.array(U),0,tint,'l',0,ao)
        cu['l'][n0]['u2']=np.stack([np.full((len(T),3),s.r.random()),np.array(A)],-1)
    def refine(s,k,m):
        """conformal split of long edges so baked AO has enough vertices to land on"""
        for d in k.get('s',[]):
            while True:
                e=np.linalg.norm(np.roll(d['p'],-1,1)-d['p'],axis=2)>m;c=e.sum(1)
                if not c.any(): break
                out=[{q:x[c==0] for q,x in d.items()}]
                for pat in range(1,8):
                    f=[bool(pat>>i&1) for i in range(3)];sel=(e==f).all(1)
                    if not sel.any(): continue
                    g={q:np.concatenate([x[sel],(x[sel]+np.roll(x[sel],-1,1))/2],1) for q,x in d.items()};n=sum(f)
                    if n==3:T=[(0,3,5),(3,1,4),(5,4,2),(3,4,5)]
                    elif n==1:i=f.index(True);a,b_,c_=i,(i+1)%3,(i+2)%3;T=[(a,3+i,c_),(3+i,b_,c_)]
                    else:i=f.index(False);a,b_,c_=i,(i+1)%3,(i+2)%3;T=[(a,b_,3+b_),(a,3+b_,3+c_),(3+b_,c_,3+c_)]
                    for t in T: out.append({q:x[:,list(t)] for q,x in g.items()})
                new={q:np.concatenate([o[q] for o in out]) for q in d};d.clear();d.update(new)
    # ---- output
    def bake_ao(s,k,rays=20,dist=3.,ground=True):
        if 's' not in k and 'f' not in k: return
        ds=[d for q in('s','f') for d in k.get(q,[])];P=np.concatenate([d['p'] for d in ds]);V=P.reshape(-1,3);F=np.arange(len(V)).reshape(-1,3).tolist();lo,hi=V.min(0),V.max(0);V2=V.tolist()
        if ground: b=len(V2);V2+=[[lo[0]-9,lo[1]-.01,lo[2]-9],[hi[0]+9,lo[1]-.01,lo[2]-9],[hi[0]+9,lo[1]-.01,hi[2]+9],[lo[0]-9,lo[1]-.01,hi[2]+9]];F.append([b,b+1,b+2,b+3])
        t=BVHTree.FromPolygons(V2,F);rg=np.random.default_rng(1);z=(np.arange(rays)+.5)/rays;ph=np.arange(rays)*2.39996;H=np.stack([np.sqrt(1-z)*np.cos(ph),np.sqrt(1-z)*np.sin(ph),np.sqrt(z)],1);cache={}
        for d in ds:
            p=d['p'].reshape(-1,3);n=d['n'].reshape(-1,3);ctr=np.repeat(d['p'].mean(1),3,0);o=p+(ctr-p)*.06+n*.015;a=np.empty(len(p))
            for i in range(len(p)):
                key=(*np.round(p[i],2),*np.round(n[i],1));v=cache.get(key)
                if v is None:
                    x,y,w=frame(n[i]);h=0;ov=Vector(o[i])
                    for r in H@np.array([x,y,w]):
                        g=t.ray_cast(ov,Vector(r),dist)
                        if g[0] is not None: h+=1-g[3]/dist*.7
                    v=cache[key]=max(.18,1-h/rays*1.05)
                a[i]=v
            d['c'][...,3]*=a.reshape(-1,3)
    def even(s,much=.8,keep=('gold','brushed','glassdark','ring','fabric','paint','ice')):
        """tints chosen as finished colours: take out what the painted layer would add, so that they come out as chosen (not darker, not twice as red)"""
        from carve import MEAN
        M=np.ones((len(LAYERS)+1,3))
        for n,i in L.items():
            if n not in keep and i!=30: M[i]=np.asarray(MEAN[n])**-much
        for st in (s.k,s.detv,s.midv,s.farv,s.impv):
            for d in st.get('s',[]):
                x=d['c'][...,:3]*np.where(d['u2'][...,1:]>0,1.,M[np.clip(d['u2'][...,0].astype(int),0,len(LAYERS))]);d['c']=np.concatenate([x/np.maximum(x.max(-1,keepdims=True),1.),d['c'][...,3:]],-1)
    def save(s,name,ao=3.,rays=20,joints=None,ground=True,split=0):
        s.crisp()
        al={q:s.k.get(q,[])+s.detv.get(q,[]) for q in(*s.k,*s.detv)} # detail shares the light bake with its shell
        if split: s.refine(al,split)
        if ao: s.bake_ao(al,rays,ao,ground);s.bake_ao(s.farv,8,ao,ground);s.bake_ao(s.midv,8,ao,ground)
        bin_=bytearray();js=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[]);cnt=0
        def acc(a,ct,ty,mm=False,tgt=34962,norm_=False):
            while len(bin_)%4: bin_.append(0)
            js['bufferViews'].append(dict(buffer=0,byteOffset=len(bin_),byteLength=a.nbytes,**(dict(target=tgt) if tgt else {})));bin_.extend(a.tobytes());d=dict(bufferView=len(js['bufferViews'])-1,componentType=ct,count=len(a),type=ty)
            if norm_:d['normalized']=True
            if mm:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
            js['accessors'].append(d);return len(js['accessors'])-1
        def mesh(k,nm):
            nonlocal cnt
            pr=[]
            for kind,ds in k.items():
                g={q:np.concatenate([d[q] for d in ds]).reshape(-1,ds[0][q].shape[-1]).astype('f4') for q in ds[0]};al=np.round(np.hstack([g[q] for q in('p','n','uv','u2','c')]+([g['j'],g['w']] if joints else [])),4);_,ix,inv=np.unique(al,axis=0,return_index=True,return_inverse=True);inv=inv.reshape(-1);g={q:x[ix] for q,x in g.items()};cnt+=len(inv)//3
                a=dict(POSITION=acc(g['p'],5126,'VEC3',True),NORMAL=acc(norm(g['n']).astype('f4'),5126,'VEC3'),TEXCOORD_0=acc(g['uv'],5126,'VEC2'),TEXCOORD_1=acc(g['u2'],5126,'VEC2'),COLOR_0=acc((np.clip(g['c']/CM,0,1)*255+.5).astype('u1'),5121,'VEC4',norm_=True))
                if joints:a.update(JOINTS_0=acc(g['j'].astype('u2'),5123,'VEC4'),WEIGHTS_0=acc(g['w'],5126,'VEC4'))
                js['materials'].append(dict(name=kind,doubleSided=kind=='l'));pr.append(dict(attributes=a,indices=acc(inv.astype('u4'),5125,'SCALAR',tgt=34963),material=len(js['materials'])-1))
            js['meshes'].append(dict(name=name+'_'+nm,primitives=pr));js['nodes'].append(dict(name=nm,mesh=len(js['meshes'])-1));js['scenes'][0]['nodes'].append(len(js['nodes'])-1)
        mesh(s.k,'mesh')
        if s.detv: mesh(s.detv,'det')
        if s.midv: mesh(s.midv,'mid')
        if s.farv: mesh(s.farv,'far')
        if s.impv: mesh(s.impv,'imp')
        if s.col:
            p=np.concatenate(s.col).reshape(-1,3).astype('f4');u,inv=np.unique(np.round(p,3),axis=0,return_inverse=True);js['meshes'].append(dict(name=name+'_col',primitives=[dict(attributes=dict(POSITION=acc(u,5126,'VEC3',True)),indices=acc(inv.reshape(-1).astype('u4'),5125,'SCALAR',tgt=34963))]));js['nodes'].append(dict(name='col',mesh=len(js['meshes'])-1));js['scenes'][0]['nodes'].append(len(js['nodes'])-1)
        if joints:
            b=len(js['nodes']);J=joints
            for i,(nm,par,p) in enumerate(J): q=np.array(p)-(np.array(J[par][2]) if par>=0 else 0);js['nodes'].append(dict(name=nm,translation=[float(x) for x in q],children=[b+k for k,z in enumerate(J) if z[1]==i]))
            for n in js['nodes']: n.get('children')==[] and n.pop('children')
            ibm=np.stack([np.r_[np.eye(4)[:3].ravel(),-np.array(p),1.] for _,_,p in J]).astype('f4');js['skins']=[dict(joints=list(range(b,b+len(J))),skeleton=b,inverseBindMatrices=acc(ibm,5126,'MAT4',tgt=None))];js['nodes'][0]['skin']=0;js['scenes'][0]['nodes'].append(b)
        for k,p in s.anchor.items(): js['nodes'].append(dict(name='at_'+k,translation=p));js['scenes'][0]['nodes'].append(len(js['nodes'])-1)
        while len(bin_)%4: bin_.append(0)
        js['buffers']=[dict(byteLength=len(bin_))];j=json.dumps(js,separators=(',',':')).encode();j+=b' '*(-len(j)%4);put(f'{os.environ.get("GLB_OUT") or GAME+"/models"}/{name}.glb',struct.pack('<4sII',b'glTF',2,28+len(j)+len(bin_))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bin_),b'BIN\0')+bytes(bin_));print(f'{name:18s}{cnt:7d} tris')
def wall(b,p0,p1,y0,y1,th,layer='castle',tint='ffffff',ops=(),frame_=None,**k):
    """wall from p0 to p1 (x,z) with openings (u centre, width, sill, height, 'a' arched | 'r' square)"""
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;Ln=np.hypot(*d);H=y1-y0
    with b.at((p0[0],y0,p0[1]),(0,np.degrees(np.arctan2(-d[1],d[0])),0)):
        x=0.;bx=lambda a,c,e,f:(c-a>.01 and f-e>.01) and b.box(((a+c)/2,(e+f)/2,0),(c-a,f-e,th),layer,tint,**k)
        for u,w,s_,h,t in sorted(ops):
            a,c=u-w/2,u+w/2;bx(x,a,0,H);bx(a,c,0,s_);bx(a,c,s_+h,H);x=c
            if t=='a':
                r=min(w*.62,h*.45);n=4;y=s_+h
                for sg in(-1,1):
                    q=[(np.sin(i/n*np.pi/2)*w/2,(np.cos(i/n*np.pi/2)**.8)*r) for i in range(n+1)] # half pointed arch
                    for i in range(n): b.extr([(u+sg*q[i][0],y+.01),(u+sg*q[i+1][0],y+.01),(u+sg*q[i+1][0],y-r+q[i+1][1]),(u+sg*q[i][0],y-r+q[i][1])],th*.999,layer,tint)
            if frame_:
                fl,ft,fw=frame_
                for sg in(-1,1): b.box((u+sg*(w/2-fw/2),s_+h/2-(h*.2 if t=='a' else 0),0),(fw,h*(.6 if t=='a' else 1),th+.12),fl,ft,.02)
                s_>.3 and b.box((u,s_,0),(w+.2,.14,th+.3),fl,ft,.03)
        bx(x,Ln,0,H)
def stairs(b,p,dirdeg,w,rise,run_,n,layer='flagstone',tint='ffffff',solid=True):
    """steps climbing along local -z from p; collision is a smooth ramp"""
    with b.at(p,(0,dirdeg,0)):
        o=b.solid;b.solid=False
        for i in range(n): h=rise*(i+1)/n;b.box((0,h/2 if solid else h-.09,-run_*(i+.5)/n),(w,h if solid else .18,run_/n+.02),layer,tint,.015)
        b.solid=o;V=[(sx*w/2,y,z) for sx in(-1,1) for y,z in((-.2,0.25),(rise-.35,-run_),(rise,-run_),(rise,-run_-.3),(0.02,.25))];k=b.cur;b.cur={};b.solid=True;b.poly([v for v in V if True],[(0,1,3,4),(5,6,8,9),(4,3,8,9),(0,1,6,5),(1,2,3)],0,orient=True);b.cur=k;b.solid=o
def coarse(b,g,src='k',leaf=3):
    """the whole model again for looking at from far away: corners closer together than g become one, and whatever has no size left is dropped.
    What glows is kept as it is, since a lit window is seen from any distance; one leaf in `leaf` is kept, and grown to make up for the rest"""
    out={}
    for kind,ds in getattr(b,src).items():
        d={q:np.concatenate([np.broadcast_to(x[q],np.shape(x[q])) for x in ds]) for q in ds[0]};lit=(d['u2'][:,0,1]>0) if kind=='s' else np.zeros(len(d['p']),bool)
        if kind=='l':
            n=len(d['p'])//2*2;on=np.repeat(np.arange(n//2)%leaf==0,2);d={q:x[:n][on].copy() for q,x in d.items()};c=d['p'].reshape(-1,6,3).mean(1).repeat(6,0).reshape(-1,3,3);d['p']=c+(d['p']-c)*leaf**.5;out[kind]=[d];continue
        P=d['p'].reshape(-1,3);k=np.unique(np.floor(P/g).astype(int),axis=0,return_inverse=True)[1].reshape(-1);u,ix=np.unique(np.c_[k,np.round(P/.01).astype(int)],axis=0,return_index=True)
        m=np.stack([np.bincount(u[:,0],P[ix,i],k.max()+1) for i in range(3)],1)/np.bincount(u[:,0],minlength=k.max()+1)[:,None];k=k.reshape(-1,3);on=((k[:,0]!=k[:,1])&(k[:,1]!=k[:,2])&(k[:,0]!=k[:,2]))|lit
        p=np.where(lit[:,None,None],d['p'],m[k]);d={q:x[on].copy() for q,x in d.items()};d['p']=p[on];out[kind]=[d]
    return out
def crude(b,n=4,src='farv'):
    """a tree of solid shapes seen from half a kilometre: what it is made of, gathered into n lumps, each an eight-sided gem of the same size, lie and colour, and a post for the trunk. About forty triangles"""
    d={q:np.concatenate([np.broadcast_to(x[q],np.shape(x[q])) for x in getattr(b,src)['s']]) for q in('p','c','u2')};P=d['p'];A=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;C=P.mean(1);col=d['c'][...,:3].mean(1);ao=d['c'][...,3].mean(1);em=np.maximum(d['u2'][:,0,1],0);H=P[...,1].max()
    up=C[:,1]>H*.36;w=A*up;r=np.random.default_rng(3);F=np.c_[C,col*H*.5];K=[F[np.argmax(w)]]
    for i in range(n-1): D=np.min([((F-k)**2).sum(1) for k in K],0)*w**.5;K.append(F[np.argmax(D)])
    K=np.array(K)
    for i in range(12):
        g=((F[:,None]-K[None])**2).sum(2).argmin(1)
        for j in range(n):
            m=(g==j)&up
            if m.any(): K[j]=(F[m]*A[m,None]).sum(0)/A[m].sum()
    o=B(1)
    for j in range(n):
        m=(g==j)&up
        if not m.any() or A[m].sum()<1e-3: continue
        a=A[m]/A[m].sum();c=(C[m]*a[:,None]).sum(0);Q=P[m].reshape(-1,3)-c;S=(Q[:,:,None]*Q[:,None]*np.repeat(a,3)[:,None,None]/3).sum(0);ev,R=np.linalg.eigh(S);t=(col[m]*a[:,None]).sum(0);h=np.maximum(np.sqrt(ev)*1.75,H*.012);V=np.array([s*h[i]*R[:,i] for i in range(3) for s in(-1,1)])+c;V[:,1]=np.clip(V[:,1],0,H)
        o.poly(V,[(i,k,l) for i in(0,1) for k in(2,3) for l in(4,5)],'paint',t*(.72+.28*(ao[m]*a).sum()),emit=float((em[m]*a).sum()))
    lo=~up
    if lo.any():
        a=A[lo]/A[lo].sum();c=(C[lo]*a[:,None]).sum(0);h=max(np.sqrt((((C[lo]-c)[:,[0,2]]**2).sum(1)*a).sum())*.8,H*.02);t=(col[lo]*a[:,None]).sum(0)*.8;top=C[up].mean(0) if up.any() else c;y=min(H*.5,top[1])
        o.poly([(c[0]-h*1.2,-.6,c[2]-h),(c[0]+h*1.2,-.6,c[2]-h),(c[0],-.6,c[2]+h*1.3),(top[0]*.4+c[0]*.6,y,top[2]*.4+c[2]*.6)],[(0,1,3),(1,2,3),(2,0,3)],'paint',t)
    return o.k
def family(name,n):
    """a generator that makes n different members of one kind: called with 0..n-1, each saves name_00, name_01 ... build.py builds them, layout.py casts them so that twins never stand together"""
    return lambda f:f
def run(jobs):
    """fork a worker per asset; optional name filter on argv"""
    import sys;from concurrent.futures import ProcessPoolExecutor
    j=[f for f in jobs if len(sys.argv)<2 or any(a in f.__name__ for a in sys.argv[1:])]
    with ProcessPoolExecutor(int(os.environ.get('JOBS','4'))) as ex:
        for f in [ex.submit(x) for x in j]: f.result()
