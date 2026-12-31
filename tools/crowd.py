#!/usr/bin/env python3
"""crowd.py : who is out on the streets, and the paths they walk. Run after layout.py; reads .cache/layout.pkl and the models' collision meshes.

Each city block, the suburb and the castle ward is sliced at body height into a quarter-metre plan of what is in the way. People who sit, wait, sell and talk
are placed first; then closed walking loops are routed round everything, themselves included. Nobody walks through a lamp post, because the lamp post is in the plan.
Output: game/world/crowd.bin, deflated: uint32 path width, rows, people; paths RGBA32F; 25 floats a person (scripts/people.gd says what they are)."""
from common import *
import json,struct,pickle,zlib,heapq,sys,time
from concurrent.futures import ProcessPoolExecutor
PW=512;C=.25;FIG=['jacket','hoodie','coat','dress','suit','curl','courier','elder','beanie','smith','goodwife','merchant','guard','pilgrim','maid'];GUARD=12;MERCHANT=11
WALK,STAND,TALK,SIT,PHONE,SERVE,WATCH=range(7)
CLOTH=['c23b3b','e8a33c','3f8f8a','2f3a52','2e78c8','7a5a9a','d8d2c4','3c6a48','b85a7a','4a4e58','c87848','8aa4b8','20242e','e0c048','5a7a3a','a03048','f0e8dc','6a86c0']
LEGS=['2c3444','3c5a78','262a34','4a4a50','5a6a80','6a5a48','1e2026','8a8070','30343e','486078'];HAIR=['14100e','241a16','3a2418','4a2c1c','6a3c20','8a4a24','a85a2c','c89858','d8b070','8a8680','c8c4bc'];SKIN=['f2cdb0','f0c4a4','e8b48e','dca47c','c98f68','b0744c','8a5a3c','6e4630','54331f']
OLDA=['7a6a4c','d8cbb0','6a2436','6e5a44','4c7a5c','8a4a2c','3e4a5e','a07a3c','5a3a5a','72806a'];OLDB=['8a3a28','4a6a7a','c8a050','8a7a5c','e0d4b8','3a4a3a','6a4a30','34506a']
# ---- models, sliced
_col={};LOOSE={'bin','hydrant','signal','fence','mailbox','scooters','yardlamp','swing','shed','lanecorner'}
def mesh(n):
    if n in _col: return _col[n]
    f=f'{GAME}/models/{n}.glb';out=None
    if os.path.exists(f):
        d=open(f,'rb').read();k=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+k]);bn=d[28+k:];T=[]
        def acc(i):
            a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']];m={'SCALAR':1,'VEC3':3}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(bn,dt,a['count']*m,o).reshape(-1,m)
        W=[m for m in j['meshes'] if m['name'].endswith('_col')] or ([m for m in j['meshes'] if m['name'].endswith('_mesh')] if n in LOOSE else [])
        for m in W[:1]:
            for p in m['primitives']: P=acc(p['attributes']['POSITION']);T.append(P[acc(p['indices']).ravel()].reshape(-1,3,3).astype(float) if 'indices' in p else P.reshape(-1,3,3).astype(float))
        if T: out=np.concatenate(T)
    _col[n]=out;return out
def turn(q): x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def yawof(r): return 2*np.arctan2(r[4],r[6])
class Plan:
    def __init__(s,x0,z0,w,d,ground,I,A):
        s.x0,s.z0,s.nx,s.nz=x0,z0,int(w/C),int(d/C);s.g=ground;s.stop=np.zeros((s.nz,s.nx),bool);s.floor=np.full((s.nz,s.nx),-9.,'f4');s.pave=np.zeros((s.nz,s.nx),bool)
        for n,rows in I.items():
            if n not in A or not rows: continue
            r=np.vstack(rows);r=r[(r[:,0]>x0-130)&(r[:,0]<x0+w+130)&(r[:,2]>z0-130)&(r[:,2]<z0+d+130)]
            if not len(r): continue
            if A[n]['col']=='r':
                for q in r: s.disc(q[0],q[2],A[n]['r']*q[7]+.12)
                continue
            if A[n]['col']!='mesh' and n not in LOOSE: continue
            M=mesh(n)
            if M is None: continue
            R_=np.abs(M[...,[0,2]]).max()*1.42
            for q in r:
                if q[0]+R_*q[7]<x0 or q[0]-R_*q[7]>x0+w or q[2]+R_*q[7]<z0 or q[2]-R_*q[7]>z0+d: continue
                s.add((M@turn(q[3:7]).T)*q[7]+q[:3],n)
    def cell(s,x,z): return np.floor((np.asarray(z)-s.z0)/C).astype(int),np.floor((np.asarray(x)-s.x0)/C).astype(int)
    def keep(s,j,i): return (j>=0)&(i>=0)&(j<s.nz)&(i<s.nx)
    def add(s,T,n):
        lo,hi=T.min(1),T.max(1);x1,z1=s.x0+s.nx*C,s.z0+s.nz*C;T=T[(hi[:,0]>s.x0)&(lo[:,0]<x1)&(hi[:,2]>s.z0)&(lo[:,2]<z1)]
        if not len(T): return
        T=T.copy();T[...,1]-=s.g(T[...,0],T[...,2]);lo,hi=T[...,1].min(1),T[...,1].max(1)
        for h in(.42,.7,1.,1.3,1.65):
            U=T[(lo<h)&(hi>=h)]
            if not len(U): continue
            a,b=U,np.roll(U,-1,1);da,db=a[...,1]-h,b[...,1]-h;x=(da<0)!=(db<0);t=da/np.where(x,da-db,1);P=a+(b-a)*t[...,None];ok=x.sum(1)==2;P,x=P[ok],x[ok]
            if not len(P): continue
            o=np.argsort(~x,1,kind='stable');p,q=P[np.arange(len(P)),o[:,0]],P[np.arange(len(P)),o[:,1]];L=np.hypot(*(q-p)[:,[0,2]].T)
            for g in np.unique(np.ceil(L/.12).astype(int)):
                k=np.ceil(L/.12).astype(int)==g;u=np.linspace(0,1,g+1)[None,:,None];S=(p[k][:,None]*(1-u)+q[k][:,None]*u).reshape(-1,3);j,i=s.cell(S[:,0],S[:,2]);m=s.keep(j,i);s.stop[j[m],i[m]]=True
        N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(N,axis=1)+1e-9;U=T[(np.abs(N[:,1])/ar>.7)&(lo>-.8)&(hi<.60)]
        if len(U):
            L=np.max(np.linalg.norm(U-np.roll(U,-1,1),axis=2),1);G=np.ceil(L/.2).astype(int)
            for g in np.unique(G):
                a,b=np.meshgrid(np.arange(g+1)/g,np.arange(g+1)/g);k=a+b<=1.0001;a,b=a[k][None,:,None],b[k][None,:,None];V=U[G==g]
                for v in np.array_split(V,max(1,len(V)*a.size//2000000)):
                    S=(v[:,None,0]*(1-a-b)+v[:,None,1]*a+v[:,None,2]*b).reshape(-1,3);j,i=s.cell(S[:,0],S[:,2]);m=s.keep(j,i);np.maximum.at(s.floor,(j[m],i[m]),S[m,1])
    def disc(s,x,z,r):
        k=int(r/C)+1;j,i=s.cell(x,z)
        for a in range(-k,k+1):
            for b in range(-k,k+1):
                if np.hypot((i+a+.5)*C+s.x0-x,(j+b+.5)*C+s.z0-z)<=r and s.keep(j+b,i+a): s.stop[j+b,i+a]=True
    def ready(s,allow=None):
        s.floor=np.where(s.floor<-5,0.,s.floor);f=s.floor;b=s.stop.copy()
        if allow is not None: b|=~allow
        st=np.zeros_like(b);d=np.abs(np.diff(f,axis=0))>.40;st[1:]|=d;d=np.abs(np.diff(f,axis=1))>.40;st[:,1:]|=d;b|=st;K=9;cl=np.full(b.shape,K*C,'f4');off=sorted({(a,c) for a in range(-K,K+1) for c in range(-K,K+1) if a*a+c*c<K*K},key=lambda q:-(q[0]**2+q[1]**2));B=np.pad(b,K,constant_values=True)
        for a,c in off: q=B[K+a:K+a+b.shape[0],K+c:K+c+b.shape[1]];cl[q]=np.hypot(a,c)*C
        s.cl=cl;s.m=cl[::2,::2]>.45;s.main=s.biggest()
    def biggest(s):
        lab=np.zeros(s.m.shape,int);k=0;best=(0,0);J,I_=np.nonzero(s.m)
        for j,i in zip(J.tolist(),I_.tolist()):
            if lab[j,i]: continue
            k+=1;st=[(j,i)];lab[j,i]=k;n=0
            while st:
                a,b=st.pop();n+=1
                for c,d in((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                    if 0<=c<lab.shape[0] and 0<=d<lab.shape[1] and s.m[c,d] and not lab[c,d]: lab[c,d]=k;st.append((c,d))
            best=max(best,(n,k))
        return lab==best[1] if k else s.m
    def at(s,f,x,z): j,i=s.cell(x,z);return f[np.clip(j,0,s.nz-1),np.clip(i,0,s.nx-1)]
    def y(s,x,z): f=s.at(s.floor,x,z);return np.where(f<-5,0.,f)+s.g(x,z)
    def snap(s,x,z,far=6.):
        J,I_=np.nonzero(s.main)
        if not len(J): return None
        d=np.hypot(I_*2*C+s.x0+C/2-x,J*2*C+s.z0+C/2-z)+np.maximum(0,.9-s.cl[J*2,I_*2])*1.5;k=d.argmin();return (int(J[k]),int(I_[k])) if d[k]<far else None
    def route(s,a,b):
        m,cost=s.main,s.cost;D={a:0.};fr={};q=[(0.,a)];done=set();H_,W_=m.shape
        while q:
            _,u=heapq.heappop(q)
            if u==b: break
            if u in done: continue
            done.add(u);du=D[u]
            for dj,di,w in((1,0,1.),(-1,0,1.),(0,1,1.),(0,-1,1.),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)):
                j,i=u[0]+dj,u[1]+di
                if 0<=j<H_ and 0<=i<W_ and m[j,i]:
                    n=du+w*cost[j,i]
                    if n<D.get((j,i),1e9): D[j,i]=n;fr[j,i]=u;heapq.heappush(q,(n+np.hypot(j-b[0],i-b[1]),(j,i)))
        if b not in fr and a!=b: return None
        o=[b]
        while o[-1]!=a: o.append(fr[o[-1]])
        return o[::-1]
    def loop(s,W):
        c=s.cl[::2,::2];s.cost=1+2.6*np.maximum(0,1.15-c)+(0 if not s.pave.any() else np.where(s.pave[::2,::2],0,2.2));P=[];W=[q for q in(s.snap(*w) for w in W) if q];W=[w for k,w in enumerate(W) if w!=W[k-1]]
        if len(W)<3: return None
        for a,b in zip(W,W[1:]+W[:1]):
            r=s.route(a,b)
            if r is None: return None
            P+=r[:-1]
        p=np.array(P,float)[:,::-1]*2*C+C/2+[s.x0,s.z0];q=p.copy()
        for _ in range(26): # ease the corners, but never into anything
            n=q*.5+.25*(np.roll(q,1,0)+np.roll(q,-1,0));ok=s.at(s.cl,n[:,0],n[:,1])>=np.minimum(.55,s.at(s.cl,q[:,0],q[:,1]));q=np.where(ok[:,None],n,q)
        c=np.vstack([q,q[:1]]);L=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];u=np.arange(PW)/PW*L[-1];x,z=np.interp(u,L,c[:,0]),np.interp(u,L,c[:,1]);y=s.y(x,z)
        for _ in range(2): y=np.maximum(y*.5+.25*(np.roll(y,1)+np.roll(y,-1)),y-.05)
        return dict(p=np.stack([x,y,z,s.at(s.cl,x,z)],1).astype('f4'),L=float(L[-1]))
hx=lambda c:float(int(c,16))
class Crowd:
    def __init__(s,seed,figs): s.r=np.random.default_rng(seed);s.P=[];s.L=[];s.figs=figs
    def dye(s,k):
        r=s.r;old=k>=9;c=lambda a:hx(a[r.integers(len(a))]);sk=int(np.clip(r.integers(len(SKIN)),0,8));hr=r.integers(len(HAIR)) if sk<4 else r.integers(4)
        if k==7: hr=9+r.integers(2)
        return [c(OLDA if old else CLOTH) if k!=GUARD else hx('9a2c34'),c(OLDB) if old and k!=GUARD else hx('3a3a42') if k==GUARD else c(LEGS) if k not in(2,3) else c(CLOTH),hx(HAIR[hr]),hx(SKIN[sk])]
    def size(s,k): return float(np.clip(s.r.normal(.985 if k in(0,4,6,9,11,12) else .945,.035),.88,1.07))
    def one(s,x,y,z,yaw,pose,k=None,sz=None): # yaw: facing (-sin,-cos)
        k=int(s.figs[s.r.integers(len(s.figs))]) if k is None else k;s.P.append([k,x,z,.6,-1.,0.,float(pose),x,1.,0.,yaw%(2*np.pi),y,0.,sz or s.size(k),s.r.random()*(pose!=SERVE),z,*s.dye(k),0,y,0,0,0])
    def walkers(s,l,n,k=None,lane=.30):
        row=len(s.L);s.L.append(l);p=l['p'];c=(p[:,[0,2]].max(0)+p[:,[0,2]].min(0))/2;R=float(np.hypot(*(p[:,[0,2]]-c).T).max());tight=np.quantile(p[:,3],.08);lane=min(lane,max(.05,tight-.42));v=s.r.uniform(1.12,1.42)
        for d in(1,-1):
            m=n//2+(d>0)*(n%2);at=np.cumsum(s.r.uniform(.5,1.5,m+1));at=at[:-1]/at[-1]*l['L']
            for a in at:
                f=int(s.figs[s.r.integers(len(s.figs))]) if k is None else k;two=k is None and lane>.24 and s.r.random()<.22
                for e in range(1+two): f=f if not e else int(s.figs[s.r.integers(len(s.figs))]);s.P.append([f,c[0],c[1],R,row,v*d,0.,0.,l['L'],lane+(-.55*e if two else 0.)+(.12 if two else 0),0.,0.,float(a)+.15*e,s.size(f),s.r.random(),0.,*s.dye(f),1,float(p[:,1].mean()),0,0,0])
def local(r,a,b): y=yawof(r);c,s=np.cos(y),np.sin(y);return r[0]+a*c+b*s,r[2]-a*s+b*c,y
def near(I,n,x,z,R): 
    if not I.get(n): return []
    r=np.vstack(I[n]);return r[(np.abs(r[:,0]-x)<R)&(np.abs(r[:,2]-z)<R)]
def furniture(q,P,I,x,z,R,busy=1.):
    r=q.r;pi=np.pi
    for b in near(I,'bench',x,z,R):
        for a in(-.46,.46):
            if r.random()<.34*busy: X,Z,y=local(b,a,-.06);q.one(X,b[1],Z,y+pi+r.normal()*.05,SIT)
    for b in near(I,'shelter',x,z,R):
        if r.random()<.6*busy: X,Z,y=local(b,-1.0+r.random()*.9,-.2);q.one(X,b[1]+.03,Z,y+pi,SIT)
        for a in(1.25,-1.5):
            if r.random()<.45*busy: X,Z,y=local(b,a,.42+.2*r.random());q.one(X,b[1],Z,y+pi+r.normal()*.5,[STAND,PHONE][r.integers(2)]);P.disc(X,Z,.3)
    for b in near(I,'stall',x,z,R):
        X,Z,y=local(b,r.uniform(-.7,.7),-1.32);q.one(X,b[1],Z,y+pi,SERVE)
        for i in range(5):
            if r.random()<.42*busy: X,Z,y=local(b,-1.4+i*.7,1.55);q.one(X,b[1]+.21,Z,y+r.normal()*.12,SIT)
        if r.random()<.6*busy: X,Z,y=local(b,r.uniform(-1.2,1.2),2.5);q.one(X,b[1],Z,y+r.normal()*.2,STAND);P.disc(X,Z,.35)
    for n,d,p in(('vending',1.05,.4),('terminal',.9,.4)):
        for b in near(I,n,x,z,R):
            if r.random()<p*busy: X,Z,y=local(b,r.uniform(-.2,.2),d);P.at(P.stop,X,Z) or (q.one(X,b[1],Z,y+r.normal()*.1,[STAND,PHONE][r.integers(2)]),P.disc(X,Z,.35))
def indoors(q,P,I,x,z,R): # who is in the noodle bar, the bookshop, the arcade and the glasshouse; tools/rooms.py says where the seats are
    r=q.r;pi=np.pi;F=.20;hp=pi/2
    W=[(-16.9+i,11.18,F+.27,0,SIT,.55) for i in range(6)]+[(-10.22,7.5+i,F+.27,hp,SIT,.5) for i in range(3)]+[(-14.9,8.9,F,pi,SERVE,1)]
    W+=[(X+s*.80,15.35+e,F+.07,s*hp,SIT,.55) for X in(-16.25,-9.2) for s in(-1,1) for e in(-.42,.42)]
    W+=[(8.4,10.95,F,pi,SERVE,1),(-.9,13.2,F+.04,np.radians(240),SIT,.7),(1.,15.5,F+.04,np.radians(40),SIT,.5),(.2,15.,3.99,np.radians(330),SIT,.6),(15.4,7.,3.99,np.radians(60),SIT,.6),(3.5,5.75,F,0,PHONE,.8),(11.0,7.4,F,-hp,PHONE,.6),(14.,7.1,F,-hp,STAND,.5),(9.,5.85,3.95,0,PHONE,.7),(5.2,13.6,F,pi,PHONE,.5),(10.4,13.6,F,pi,STAND,.6)]
    W+=[(7.30,-16.55+.98*i,F,hp,TALK,.45) for i in(1,3,5)]+[(7.30,-3.76,F,hp,TALK,.6),(9.05,-16.1,F,0,TALK,.6),(12.2,-16.1,F,0,TALK,.5)]+[(13.1,-13.5+i,F,hp,TALK,.45) for i in range(4)]+[(10.3,-13.5+i,F,-hp,TALK,.45) for i in range(4)]+[(14.85,-14.45,F,-hp,TALK,.8),(9.5,-.62,F,0,SERVE,1),(14.8,-2.7,F+.21,hp,TALK,.8),(13.1,-4.15,F,hp,TALK,.6)]
    W+=[(-9.4,-15.25,F,pi,SERVE,1)]
    x0,x1,z0,z1=-17.4,-4.2,-17.4,-6.;cx,cz=(x0+x1)/2,(z0+z1)/2
    for i,(X,Z,c) in enumerate(((x0+4.4,z1-1.9,2),(x0+3.9,z0+5.0,3),(cx+.2,cz+.2,3),(x1-2.0,z1-2.0,2),(cx+2.9,cz+.9,2),(x0+5.0,z0+2.8,2))): W+=[(X+.70*np.cos(a),Z+.70*np.sin(a),F+.02,np.arctan2(-np.cos(a),-np.sin(a))+pi,SIT,.6) for a in np.arange(c)*2*pi/c+.5+i]
    for X,Z,y in((-13.5,2.6,0),(-13.5,-2.6,pi),(.2,1.6,np.radians(-20))): W+=[(X+e*np.cos(y)+s*.72*np.sin(y),Z-e*np.sin(y)+s*.72*np.cos(y),F-.03,y+(0 if s>0 else pi),SIT,.45) for e in(-.45,.45) for s in(-1,1)]
    for b in near(I,'lot_rooms',x,z,R):
        for a,c,h,f,pose,p in W:
            if r.random()<p: X,Z,y=local(b,a,c);q.one(X,b[1]+h,Z,y+f+r.normal()*.04,pose);q.P[-1][14]*=.45;pose!=SIT and P.disc(X,Z,.35)
def talkers(q,P,n,ok): # little knots of people, where there is room to stand about
    J,I_=np.nonzero(ok);r=q.r;had=[]
    if not len(J): return
    for _ in range(n*6):
        k=r.integers(len(J));x,z=P.x0+(I_[k]+.5)*C,P.z0+(J[k]+.5)*C
        if len(had)>=n: return
        if any(np.hypot(x-a,z-b)<5 for a,b in had): continue
        had.append((x,z));m=[1,2,2,2,3][r.integers(5)];a0=r.random()*6.28;R=.0 if m==1 else .50 if m==2 else .62
        for i in range(m): a=a0+i*2*np.pi/m;X,Z=x+np.sin(a)*R,z+np.cos(a)*R;q.one(X,float(P.y(X,Z)),Z,a+r.normal()*.12,PHONE if m==1 and r.random()<.6 else STAND if m==1 else TALK)
        P.disc(x,z,R+.35)
def block(job):
    i,j,I,A=job;cx,cz=CITY[0]+i*100+50,CITY[1]+j*100+50;g=CITY_Y+.18;P=Plan(cx-46,cz-46,92,92,lambda x,z:g,I,A);q=Crowd(7000+i*31+j*977,list(range(9)));k=np.exp(-(np.hypot(cx-CITY[0],cz-CITY[1])/360)**2)
    zz,xx=np.mgrid[0:P.nz,0:P.nx];xx=xx*C-46+C/2;zz=zz*C-46+C/2;canal=i==0 and cz>180;allow=(np.abs(xx)<41.7)&(np.abs(zz)<41.7)&((not canal)|(np.abs(xx)>19.3)) # nobody stands on the water
    furniture(q,P,I,cx,cz,46);indoors(q,P,I,cx,cz,46);P.ready(allow)
    talkers(q,P,2+int(4*k),(P.cl>1.3)&(np.maximum(np.abs(xx),np.abs(zz))<40.5)&np.repeat(np.repeat(P.main,2,0),2,1)[:P.nz,:P.nx]);P.ready(allow)
    e=39.3;S=[[(e,-e),(e,0),(e,e),(0,e),(-e,e),(-e,0),(-e,-e),(0,-e)],[(e,-e),(e,0),(0,0),(0,-e)],[(-e,e),(-e,0),(0,0),(0,e)],[(e,e),(0,e),(0,0),(0,-e),(e,-e),(e,0)]]
    if canal: S=[[(s*39,-39),(s*39,0),(s*39,39),(s*22,39),(s*22,0),(s*22,-39)] for s in(-1,1)]
    for n,w in enumerate(S):
        l=P.loop([(cx+a,cz+b) for a,b in w])
        if l is None or l['L']<60: continue
        if n==0 or canal: q.walkers(l,int((17+24*k)*(.55 if canal else 1)))
        elif q.r.random()<.75: q.walkers(l,int(4+7*k))
    return q.P,q.L,f'block {i},{j}: {len(q.L)} loops {len(q.P)} people'
def suburb(job):
    _,_,I,A=job;D=dict(np.load(CACHE+'/terrain.npz'));h=D['h']
    def H(x,z): u=np.clip((np.asarray(x)+SIZE/2)/CELL-.5,0,N-1.001);v=np.clip((np.asarray(z)+SIZE/2)/CELL-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);a=u-i;b=v-j;return (h[j,i]*(1-a)+h[j,i+1]*a)*(1-b)+(h[j+1,i]*(1-a)+h[j+1,i+1]*a)*b
    x0,z0=395.,425.;P=Plan(x0,z0,285,270,H,I,A);q=Crowd(515,[0,1,2,3,5,7,7,8]);r=q.r;gx,gz=512.,588.;furniture(q,P,I,gx,gz,150,1.3);zz,xx=np.mgrid[0:P.nz,0:P.nx];xx=xx*C+x0;zz=zz*C+z0
    for n,seat in(('picnic',.0),):
        for b in near(I,n,gx,gz,80):
            for a,s_ in((-.5,1),(.5,1),(.0,-1)):
                if r.random()<.6: X,Z,y=local(b,a,.78*s_);q.one(X,b[1]-.02,Z,y+(0 if s_>0 else np.pi),SIT)
    P.ready();G=np.hypot(xx-gx,zz-gz);cd=D['cdist']
    def K(x,z): i=np.clip((np.asarray(x)+SIZE/2)/CELL,0,N-1).astype(int);j=np.clip((np.asarray(z)+SIZE/2)/CELL,0,N-1).astype(int);return cd[j,i]
    for run in larkruns(H,K,6.3,.2):
        for o in(-.5,-.25,0,.25,.5): t=np.gradient(run,axis=0);t/=np.hypot(t[:,0],t[:,2])[:,None];j,i=P.cell(run[:,0]-t[:,2]*o,run[:,2]+t[:,0]*o);m=P.keep(j,i);P.pave[j[m],i[m]]=True
    talkers(q,P,9,(P.cl>1.6)&(G<38)&(G>7));talkers(q,P,7,(P.cl>1.)&P.pave);P.ready()
    p=catmull(ROADS['lane'],2.);e=catmull(ROADS['east'],2.);a,b=[int(np.hypot(*(e-w).T).argmin()) for w in((430,440),(592,526))];ring=np.vstack([p,e[a:b][::-1]]) # the lane and the stretch of high road that closes it
    for side in(1,-1):
        t=np.roll(ring,-3,0)-np.roll(ring,3,0);t/=np.hypot(*t.T)[:,None]+1e-9;c=ring+np.stack([-t[:,1],t[:,0]],1)*side*6.3;l=P.loop([tuple(c[k]) for k in range(0,len(c)-4,14)])
        if l is not None: q.walkers(l,26);print('  lane',round(l['L']))
    for R,n in((29.5,12),(14.,6)):
        l=P.loop([(gx+np.sin(a)*R,gz+np.cos(a)*R) for a in np.arange(12)*np.pi/6])
        if l is not None: q.walkers(l,n)
    return q.P,q.L,f'Larkspur: {len(q.L)} loops {len(q.P)} people'
def castle(job):
    _,_,I,A=job;kx,kz=CASTLE;P=Plan(kx-118,kz-116,236,246,lambda x,z:CASTLE_Y,I,A);q=Crowd(808,[9,9,10,10,11,13,14,14]);r=q.r;zz,xx=np.mgrid[0:P.nz,0:P.nx];xx=xx*C-118;zz=zz*C-116
    for a,b,y in WARD.get('guards',()): X,Z=kx+a,kz+b;q.one(X,float(P.y(X,Z)),Z,y,WATCH,GUARD,1.03);P.disc(X,Z,.5)
    for a,b,y,k in WARD.get('sellers',()): X,Z=kx+a,kz+b;q.one(X,float(P.y(X,Z)),Z,y,SERVE,k);P.disc(X,Z,.4)
    for a,b,y in WARD.get('seats',()): X,Z=kx+a,kz+b;q.one(X,CASTLE_Y+.03,Z,y,SIT)
    P.ready(zz<112);pickle.dump((P.cl,P.main,P.floor,P.stop),open(CACHE+'/ward.pkl','wb'));In=np.repeat(np.repeat(P.main,2,0),2,1)[:P.nz,:P.nx]
    talkers(q,P,16,(P.cl>1.4)&(zz>5)&(zz<100)&In);talkers(q,P,5,(P.cl>1.3)&(zz<=5)&In);P.ready(zz<112);q.figs=[9,10,11,13,14,14,10,9,GUARD]
    J,I_=np.nonzero(P.main&(P.cl[::2,::2]>1.1));X,Z=I_*.5-118,J*.5-116
    for w,n in WARD['rounds']:
        l=P.loop([(kx+a,kz+b) for a,b in w]);print('  ward',None if l is None else round(l['L']));l and q.walkers(l,n)
    for w in WARD['patrols']:
        l=P.loop([(kx+a,kz+b) for a,b in w]);print('  patrol',None if l is None else round(l['L']));l and q.walkers(l,3,GUARD,.0)
    return q.P,q.L,f'castle: {len(q.L)} loops {len(q.P)} people'
# the castle's own people, metres from the middle of the ward. Gate at z +104, hall door at z 0
WARD=dict(guards=[(-5.4,95,np.pi),(5.4,95,np.pi),(-4.4,40.2,np.pi),(4.4,40.2,np.pi)],
 rounds=[([(0,92),(20,60),(16,36),(0,22),(-16,36),(-20,60)],14),([(-60,86),(-30,84),(0,80),(30,84),(60,86),(78,60),(50,30),(0,14),(-50,30),(-78,60)],20),([(-76,24),(-76,-30),(-50,14),(-20,16)],7),([(76,20),(76,-34),(50,10),(24,16)],7)],
 patrols=[[(0,88),(80,84),(80,-60),(40,12),(-40,12),(-80,-50),(-80,84)]])
import ast
MARKET=next(ast.literal_eval(n.value) for n in ast.parse(open(os.path.join(ROOT,'tools','castle.py'),encoding='utf8').read()).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='MARKET') # castle.py itself needs Blender
for x,z,yw,k,_ in MARKET: # a seller behind every trestle
    a=np.radians(yw);WARD['sellers']=[*WARD.get('sellers',()),(x-np.sin(a)*.98,z-np.cos(a)*.98,a+np.pi,{5:9,0:10,7:14,1:10}.get(k,11))]
def main():
    A,I=pickle.load(open(CACHE+'/layout.pkl','rb'));t=time.time();J=[]
    def cut(x,z,R): 
        o={}
        for n,rows in I.items():
            if rows and n in A: r=np.vstack(rows);r=r[(np.abs(r[:,0]-x)<R)&(np.abs(r[:,2]-z)<R)]; 
            else: continue
            if len(r): o[n]=[r]
        return o
    only=sys.argv[1:];J=[(castle,(0,0,cut(*CASTLE,200),A)),(suburb,(0,0,cut(512,588,300),A))]+[(block,(i,j,cut(CITY[0]+i*100+50,CITY[1]+j*100+50,130),A)) for i,j in city_cells()]
    if only: J=[q for q in J if q[0].__name__ in only]
    P,L=[],[]
    with ProcessPoolExecutor(10) as ex:
        for f in [ex.submit(fn,a) for fn,a in J]:
            p,l,msg=f.result()
            for q in p:
                if q[20]: q[4]+=len(L)
            P+=p;L+=l
            if 'block' not in msg or only: print(msg)
    a=np.array(P,'f4');b=np.stack([l['p'] for l in L]).astype('f4')
    if not only: open(GAME+'/world/crowd.bin','wb').write(zlib.compress(struct.pack('<III',PW,len(L),len(P))+b.tobytes()+a.tobytes(),9))
    print(f'crowd: {len(P)} people, {len(L)} loops, tightest {b[...,3].min():.2f} m clear, {time.time()-t:.0f} s')
if __name__=='__main__': main()
