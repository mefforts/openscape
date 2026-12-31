"""The rock of every country. Blender -b --factory-startup --python-exit-code 1 --python outcrops.py [-- kinds or whole names]
Sixteen kinds of stone; of each three great formations (st_KIND_a, _d, _e), two boulders (_b, _f) and what lies about (_c). Each kind breaks in its own way: slate in tilted fins, granite in tors, basalt in columns, sandstone in hoodoos, limestone in needles.
The masses are laid roughly, blown up to the size of a hill, and carve.py welds and wears them there: beds, joints, runnels, broken lips. Also the ice of the high snowfields (ice_a, ice_b) and the crystals of Glimmerdeep (wd_shard_00 to 02)."""
import sys
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];ARGS=args;sys.argv=sys.argv[:1]+['--','--none']
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import carve as K
from carve import *
from math import pi,sin,cos,tau
args=ARGS
K.flat=lambda V,way:(np.full(len(V),1e9),np.zeros(len(V)))
# worn like the rock of which country; colour at the foot and at the top; what lies on it, and its colour; how often; the three formations
KIND=dict(
 chalk=('bell','948c7c','d8d0bc','grass','6c7444',.0,'stack arch stack'),slate=('fjord','2c3038','70787e','lightmoss','50583c',.10,'fins fins tor'),ice=('frost','2a5468','a4c2cc','snow','dfe8ee',-.35,'fins arch spires'),
 basalt=('storm','2a2a30','62625f','lightmoss','5c5c40',.05,'columns columns columns'),mesa=('copper','7a3420','c07c4c','','',9,'hoodoo hoodoo arch'),bonestone=('bone','8a7050','d8c4a0','','',9,'scour arch hoodoo'),
 honey=('golden','6a5232','b89a64','lightmoss','6c7038',.12,'tor tor tor'),titan=('titan','3a423e','868c7c','grass','54683a',-.05,'tower tor tower'),rust=('iron','3a2420','8c5034','','',9,'fins spires hoodoo'),
 jade=('jade','26403a','70907f','grass','4a6c30',-.05,'spires spires arch'),mire=('thorn','2c2c28','60604f','lightmoss','4c5c2c',-.12,'tor spires tor'),slag=('cinder','1e1a1c','50423e','','',9,'fins tor spires'),
 glimmer=('glimmer','182a30','4c6c70','lightmoss','2c5c50',.08,'tor spires arch'),fey=('blossom','3c4438','8c907c','lightmoss','64783c',-.10,'tor arch stack'),kite=('violet','5a4e60','a898a4','lightmoss','80746c',.2,'scour hoodoo arch'),
 last=('last','2e2c36','80706c','grass','8c7c48',.05,'fins spires tower'))
LT={'cliff':'crag','redrock':'lightrock','mossrock':'lightmoss','sand':'lightrock','junglebark':'palebark','marble':'crag','clinker':'cinders'}
TALL=dict(chalk=14,slate=15,ice=12,basalt=13,mesa=17,bonestone=10,honey=12,titan=23,rust=13,jade=17,mire=11,slag=12,glimmer=14,fey=12,kite=14,last=15)
class Heap:
    def __init__(s,seed): s.q=np.random.default_rng(seed);s.T=[]
    def hull(s,P):
        bm=bmesh.new();[bm.verts.new(p) for p in P];bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);s.T.append(np.array([[v.co[:] for v in f.verts] for f in bm.faces]));bm.free()
    def lump(s,c,r,yaw=0.,tilt=0.,way=0.,sq=.55,n=26):
        """a broken block: half sizes r, square (sq small) or round (1), turned by yaw and tipped by tilt towards way"""
        d=norm(s.q.normal(size=(n,3)));p=np.sign(d)*np.abs(d)**sq;p=p/np.maximum(np.abs(p).max(1,keepdims=True),.72)*np.array(r)*(.88+.18*s.q.random((n,1)))
        cy,sy=cos(yaw),sin(yaw);p=p@np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]]);ax=np.array([sin(way),0,-cos(way)]);ct,st=cos(tilt),sin(tilt);p=p*ct+np.cross(ax,p)*st+ax*(p@ax)[:,None]*(1-ct);s.hull(p+np.array(c,float))
    def pipe(s,P,R,m=18):
        """a body along the points P, R(i, angle) thick"""
        P=np.array(P,float);n=len(P);G=[];w=np.array([1.,0,.001])
        for i in range(n):
            t=norm(P[min(i+1,n-1)]-P[max(i-1,0)]);w=norm(w-t*(w@t));o=np.cross(t,w);G.append([P[i]+(w*cos(a)+o*sin(a))*R(i,a) for a in np.linspace(0,tau,m+1)[:-1]])
        G=np.array(G);T=[]
        for i in range(n-1):
            for j in range(m): a,b_,c,d=G[i,j],G[i,(j+1)%m],G[i+1,(j+1)%m],G[i+1,j];T+=[[a,b_,c],[a,c,d]]
        for g,f in((G[0],-1),(G[-1],1)): T+=[[g.mean(0),g[j],g[(j+1)%m]][::f] for j in range(m)]
        s.T.append(np.array(T))
    def feet(s,r,n,h):
        """what has fallen off it"""
        for k in range(n): a=s.q.random()*tau;d=r*(.75+.75*s.q.random());z=h*(.35+.8*s.q.random()**2);s.lump((cos(a)*d,z*.25,sin(a)*d),(z*(.8+.5*s.q.random()),z*.7,z*(.7+.4*s.q.random())),s.q.random()*tau,.5*s.q.random(),s.q.random()*tau)
def tor(s,H,k): # granite: big blocks that were one block once
    q=s.q;W=H*.42;piles=[(0,0,1.)]+[(cos(a)*W*(1.05+.3*q.random()),sin(a)*W*(.8+.3*q.random()),.35+.35*q.random()) for a in q.random()*tau+np.arange(2+q.integers(2))*2.3]
    for x,z,f in piles:
        y=-1.;h=H*f;w=W*(.62+.45*f);yaw=q.random()*tau
        while y<h*.96:
            t=min(H*(.13+.13*q.random()),h-y+.6);g=1-.42*max(y,0)/h;yaw+=q.normal()*.12;two=q.random()<.45 and g>.7
            for e in((-1,1) if two else (0,)): s.lump((x+cos(yaw)*e*w*g*.45+q.normal()*w*.07,y+t*.5,z-sin(yaw)*e*w*g*.45+q.normal()*w*.07),(w*g*(.52 if two else .82)*(.85+.3*q.random()),t*.56,w*g*(.62+.2*q.random())),yaw,q.normal()*.06,q.random()*tau,.42)
            y+=t*.93
    s.feet(W*1.5,7,H*.11)
def tower(s,H,k): # the same, but higher than sense
    q=s.q;W=H*.20
    for x,z,f in [(0,0,1.),(W*1.5,W*.3,.62),(-W*1.1,W*.8,.40)]:
        y=-1.;h=H*f;yaw=.3+q.random();w=W*(1.0 if f==1 else .72)
        while y<h*.97:
            t=min(H*(.10+.14*q.random()),h-y+.6);g=1.12-.40*max(y,0)/h;yaw+=q.normal()*.10;s.lump((x+q.normal()*w*.09,y+t*.5,z+q.normal()*w*.09),(w*g*(.92+.2*q.random()),t*.58,w*g*(.80+.2*q.random())),yaw,q.normal()*.05,q.random()*tau,.40);y+=t*.92
    s.feet(W*2.2,9,H*.07)
def fins(s,H,k): # beds stood on edge
    q=s.q;way=q.random()*tau;lean=.30+.25*q.random();n=7;u=np.array([cos(way),0,sin(way)]);w=np.array([-sin(way),0,cos(way)])
    for i in range(n):
        f=[.42,.66,.86,1.,.80,.55,.34][i]*(.9+.2*q.random());h=H*f*.62;d=(i-3)*H*.125;t=H*(.050+.035*q.random());L=H*(.26+.16*q.random())*(.7+.4*f);c=u*d+w*q.normal()*H*.09
        s.lump(c+Y*h*.62,(t,h,L),-way,lean+q.normal()*.05,way,.33,30)
        if q.random()<.7: s.lump(c+Y*h*.30+w*L*.8*q.choice([-1,1]),(t*1.1,h*.55,L*.5),-way,lean+q.normal()*.09,way,.33)
    s.lump((0,0,0),(H*.44,H*.10,H*.32),-way,0,0,.8);s.feet(H*.5,8,H*.09)
def pillar(s,x,z,H,r,prof,lobes=3,lean=(0,0),n=26):
    q=s.q;ph=q.random(6)*tau;ys=np.linspace(-1.2,H,n);P=[(x+lean[0]*max(y,0)/H+r*.10*sin(y/H*5+ph[0]),y,z+lean[1]*max(y,0)/H+r*.10*cos(y/H*4+ph[1])) for y in ys]
    s.pipe(P,lambda i,a:r*max(.04,float(prof(np.clip(ys[i]/H,0,1))))*(1+.13*sin(lobes*a+ph[2]+ys[i]*.12)+.08*sin((lobes+2)*a+ph[3]-ys[i]*.2)))
def hoodoo(s,H,k): # a hard bed on a soft one
    q=s.q;ph=q.random()*9
    for x,z,f in [(0,0,1.),(H*.34,H*.10,.66),(-H*.24,H*.26,.45)][:2+int(q.integers(2))]:
        h=H*f;r=H*(.105+.05*f)*(1 if f<1 else 1.05);neck=.62+.08*q.random()
        def prof(t,ph=ph+f*7): return (1.35-.95*t+.10*sin(t*31+ph)+.07*sin(t*53+ph*2)) if t<neck else (.62+1.2*float(sm(neck,neck+.10,t))-.55*float(sm(.90,1.,t))+.08*sin(t*40+ph))
        pillar(s,x,z,h,r,prof,3,(q.normal()*h*.05,q.normal()*h*.05),34)
    s.lump((H*.05,0,H*.08),(H*.36,H*.07,H*.30),q.random()*3,0,0,.9);s.feet(H*.36,8,H*.07)
def scour(s,H,k): # blown out below by sand, streamlined above
    q=s.q;d=q.random()*tau;u=np.array([cos(d),0,sin(d)])
    for off,f in((0,1.),(H*.72,.62),(-H*.62,.44)):
        h=H*f;c=u*off+np.array([-u[2],0,u[0]])*q.normal()*H*.10;L=h*.95
        for t in np.linspace(-1,1,7):
            r=h*.34*(1-.55*abs(t)**1.6)*(1.15 if t<0 else .9);s.lump(c+u*t*L*.62+Y*(h*(.66-.16*t)*(1-.18*abs(t))),(r*1.35,r*.85,r),-d,.12*t,d,.85)
            if abs(t)<.75: s.lump(c+u*t*L*.5+Y*h*.2,(r*.75,h*.42,r*.55),-d,0,0,.8)
    s.feet(H*.8,5,H*.07)
def stack(s,H,k): # what the sea or the plough left standing
    q=s.q
    for x,z,f in [(0,0,1.),(H*.42,-H*.12,.55),(-H*.40,H*.2,.30)]:
        h=H*f;r=H*(.17+.10*f);ph=q.random()*9;pillar(s,x,z,h,r,lambda t:(1.0-.22*float(sm(0,.10,t))+.12*float(sm(.12,.5,t))+.08*sin(t*13+ph)-.10*float(sm(.95,1.,t))),4,(q.normal()*h*.06,q.normal()*h*.06),30)
    s.feet(H*.42,10,H*.10)
def spires(s,H,k): # needles with the rain running down them
    q=s.q;n=7;a0=q.random()*tau
    for i in range(n):
        f=[1.,.78,.62,.70,.46,.36,.28][i]*(.92+.16*q.random());a=a0+i*2.4;d=0 if i==0 else H*(.13+.045*i);h=H*f;r=H*(.075+.06*f);ph=q.random()*9
        pillar(s,cos(a)*d,sin(a)*d,h,r,lambda t:(1.28-1.08*t**1.25+.09*sin(t*17+ph)+.05*sin(t*37+ph)),5,(cos(a)*h*.07+q.normal()*h*.03,sin(a)*h*.07),28)
    s.lump((0,0,0),(H*.36,H*.09,H*.32),0,0,0,.9);s.feet(H*.42,7,H*.07)
def arch(s,H,k): # a wall with the middle gone
    q=s.q;d=q.random()*tau;u=np.array([cos(d),0,sin(d)]);w=np.array([-u[2],0,u[0]]);L=H*.62;ph=q.random(4)*tau;n=26;P=[];R=[]
    for i in range(n):
        t=i/(n-1);a=pi*t;x=-cos(a)*L*(1+.10*sin(a*2+ph[0]));y=max(-1.2,H*.80*sin(a)**.72 if 0<t<1 else -1.2);P.append(u*(x+q.normal()*H*.012)+w*H*.05*sin(a*3+ph[1])+Y*y);R.append(H*(.125+.13*abs(cos(a))**1.5+.035*sin(a*7+ph[2])+(.05 if t<.5 else 0)))
    s.pipe(P,lambda i,a:R[i]*(1+.16*sin(3*a+ph[3]+i*.2)));
    for e in(-1,1): s.lump(u*L*e*1.02+Y*H*.10,(H*.26,H*.24,H*.21),-d,.08*e,d,.6)
    s.lump(u*L*(.2+.3*q.random())+Y*H*.05,(H*.12,H*.08,H*.10),q.random()*3,.3,d,.5);s.feet(H*.7,6,H*.09)
FORM=dict(tor=tor,tower=tower,fins=fins,hoodoo=hoodoo,scour=scour,stack=stack,spires=spires,arch=arch)
def columns(b,H,c0,c1,seed,like,a_=.066):
    """basalt that cooled slowly: a sheaf of columns, broken off at every height"""
    q=np.random.default_rng(seed);a=H*a_;C=[];w0=q.random()*tau;lean=np.array([cos(w0),0,sin(w0)])*(.10+.22*q.random());R=9 if a_<.1 else 4
    for i in range(-R,R+1):
        for j in range(-R,R+1):
            x=a*1.5*i;z=a*3**.5*(j+i/2);d=np.hypot(x*.80,z*1.15)/(H*.46)
            if d>1+.12*q.normal(): continue
            h=H*(1-.95*d**1.5)*(.86+.22*q.random())+.4
            if sin(np.arctan2(z,x)-w0)>.55 and d>.35: h*=.35+.3*q.random() # one side has come down
            C.append((x,z,h))
    col=[];Q=[]
    for x,z,h in C:
        t=min(h/H,1);dk=(c0*(1-t)+c1*t)*(.72+.55*q.random());p=np.array([x,0.,z]);ax=norm(Y+lean*(h/H)+q.normal(size=3)*[.012,0,.012]);y=-1.;tw=q.normal()*.05
        ys=[-1.2]
        while ys[-1]<h: ys.append(min(h,ys[-1]+a*(2.2+4.5*q.random())))
        for y0,y1 in zip(ys,ys[1:]): rr=a*(.985+.05*q.random());f=.90;b.loft([(p+ax*y0,rr*f,rr*f),(p+ax*(y0+a*.09),rr,rr),(p+ax*(y1-a*.09),rr,rr),(p+ax*y1,rr*f,rr*f)],'crag',np.clip(dk*(.85+.3*q.random())/MEAN['crag'],0,1),6,smooth=False,phase=tw)
        if q.random()<.5 and t>.12: e=p+ax*h;b.loft([(e-ax*.02,a*.9,a*.9),(e+ax*a*.16,a*.62,a*.62)],'lightmoss',np.clip(hexc('5c5c40')*(.7+.5*q.random())/MEAN['lightmoss'],0,1),6,phase=tw)
        Q.append((p,ax,h))
    for k in range(12): # and lies about
        an=q.random()*tau;d=H*(.46+.32*q.random());L=a*(1.5+4*q.random());dr=norm([cos(an*3),.08+.1*q.random(),sin(an*3)]);p=np.array([cos(an)*d,a*.55,sin(an)*d]);b.loft([(p-dr*L*.5,a*.9,a*.9),(p-dr*L*.46,a,a),(p+dr*L*.46,a,a),(p+dr*L*.5,a*.9,a*.9)],'crag',np.clip(c0*(1.+.6*q.random())/MEAN['crag'],0,1),6,smooth=False)
    G={}
    for p,ax,h in Q: G.setdefault((round(p[0]/(a*3.4)),round(p[2]/(a*3.4))),[]).append((p,ax,h))
    for v in G.values():
        p=np.mean([x[0] for x in v],0);h=np.mean([x[2] for x in v]);ax=norm(np.mean([x[1] for x in v],0));r=a*(.9+.42*len(v)**.5);t=min(h/H,1)
        with b.far(): b.loft([(p-Y*1.2,r,r),(p+ax*h,r,r)],'crag',np.clip((c0*(1-t)+c1*t)/MEAN['crag'],0,1),5,smooth=False)
        with b.collide(): pass
        s=Heap(1);s.hull([p+np.array([cos(j*tau/6)*r,0,sin(j*tau/6)*r])+(ax*h if u else -Y) for j in range(6) for u in(0,1)]);col.append(s.T[0])
    b.col=[np.concatenate(col)]
def xtal(b,p,d,L,w,c0,c1,q,emit=.0,dirty=.0):
    """one crystal: six unequal sides, a point that is never in the middle, dark at the root and clear at the tip"""
    p=np.array(p,float);d=norm(np.array(d,float));u=norm(np.cross(d,[.3,.2,1.]));v=np.cross(d,u);n=6;an=np.arange(n)*tau/n+q.normal(size=n)*.10+q.random();rr=w*(.82+.36*q.random(n));st=[(-.12,1.,0.),(.45,1.04,.35),(.72+.12*q.random(),.96,.75)];tip=p+d*L+(u*q.normal()+v*q.normal())*w*.30;c0,c1=[np.asarray(x,float) for x in(c0,c1)]
    R_=[np.array([p+d*(L*t)+(u*cos(a)+v*sin(a))*r*k+(d*L*.09*sin(a*2+rr[0]*9) if t>.5 else 0) for a,r in zip(an,rr)]) for t,k,_ in st];T=[];C=[]
    cs=[c0*(1-m)+c1*m for _,_,m in st]
    for i in range(2):
        for j in range(n):
            f=.78+.40*((j*37+int(w*991))%7)/7;a_,b_,c_,e_=R_[i][j],R_[i][(j+1)%n],R_[i+1][(j+1)%n],R_[i+1][j];T+=[[a_,b_,c_],[a_,c_,e_]];C+=[[cs[i]*f,cs[i]*f,cs[i+1]*f],[cs[i]*f,cs[i+1]*f,cs[i+1]*f]]
    for j in range(n): f=.85+.45*((j*53+int(L*97))%7)/7;T.append([R_[2][j],R_[2][(j+1)%n],tip]);C.append([cs[2]*f,cs[2]*f,c1*1.15*f])
    T=np.array(T);cen=(p+d*L*.4);wr=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*(T.mean(1)-(p+d*((T.mean(1)-p)@d)[:,None]))).sum(1)<0;C=np.array(C);T[wr]=T[wr][:,::-1];C[wr]=C[wr][:,::-1];b.tri(T,None,None,'marble',np.clip(C/MEAN['marble'],0,1),emit=emit);return T
def surface(V,F,q,n,test):
    N=fn(V,F);A=np.linalg.norm(N,axis=1);N=norm(N+1e-12);m=V[F].mean(1);ok=test(m,N);p=A*ok
    if p.sum()<=0: return []
    return [(m[i],N[i]) for i in q.choice(len(F),n,p=p/p.sum())]
def dress(b,s,kind,S,H,near,far,col,q,seed,cards=0):
    like,a0,a1,cap,cc_,often,_=KIND[kind];c0,c1=hexc(a0),hexc(a1);A=np.concatenate(s.T)*S;hy=np.clip(A.mean(1)[:,1]/(H*S),0,1);CC=c0*(1-hy[:,None])+c1*hy[:,None];qv=A.reshape(-1,3);tree=BVHTree.FromPolygons(qv.tolist(),np.arange(len(qv)).reshape(-1,3).tolist(),all_triangles=True);D=(tree,CC);lay=ROCK[like][0];LTn='marble' if kind=='ice' else LT[lay]
    V,F=weld(A,.74);F=F[V[F][:,:,1].max(1)>-1.0*S];W,tone,_,_=K.wear(V,F,like,seed,[])
    if kind in('ice','bonestone'): W=W*.55+V*.45 # these are smooth
    tr=BVHTree.FromPolygons(W.tolist(),F.tolist(),all_triangles=True);keep=None
    for n,store in((near,0),(far,1)):
        v,f=fewer(W,F,n);cn=corners(v,f,36 if not store else 50);u=np.unique(f);vn_=vnorm(v,f);tt=np.zeros(len(v))
        for i in u: h=tr.find_nearest(v[i]);tt[i]=tone[F[h[2]]].mean() if h[2] is not None else 0
        c,_=paint(v,vn_,like,D,seed,lay,tt,[])
        if kind=='ice': c=c*np.array([.92,1.02,1.08])
        cc=c[f];up=norm(fn(v,f)+1e-12)[:,1];g=(up>.60)&(fb(v[f].mean(1)/7.,seed+3,3)>often) if cap else np.zeros(len(f),bool)
        for sel,la in((g,cap),(~g,LTn)):
            if not sel.any(): continue
            x=cc[sel] if la==LTn else hexc(cc_)[None,None]*(.72+.56*(.5+.5*fb(v[f][sel].reshape(-1,3)/4.,seed,2)).reshape(-1,3,1));x=np.clip(x/MEAN[la],0,1)
            if store:
                with b.far(): b.tri(v[f][sel]/S,cn[sel],None,la,x)
            else: b.tri(v[f][sel]/S,cn[sel],None,la,x)
        if not store: keep=(v/S,f,g)
    v,f,g=keep
    if cards and g.any():
        cell={'grass':'broad','lightmoss':'fern'}.get(cap,'')
        if cell:
            for p,n_ in surface(v,f,q,cards,lambda m,N:g&(m[:,1]>.6)):
                for e in range(2): sd=norm(np.cross(Y,q.normal(size=3)));w=(.55+.5*q.random())*H/14;b.card(p-Y*.06,norm(Y+q.normal(size=3)*.35),sd,w,w,cell,np.clip(hexc(cc_)*(1.+.7*q.random())/.40,0,1),norm(Y+q.normal(size=3)*.3),.8,.12)
    if col: v,f2=fewer(W,F,col);b.col=[v[f2]/S]
    return keep
def make(name):
    _,kind,z=name.split('_');I=list(KIND).index(kind);seed=1000+I*37+'abcdef'.index(z)*7;q=np.random.default_rng(seed);b=B(seed);b.k={'s':[]};b.cur=b.k;b.col=[];like,a0,a1,_,_,_,forms=KIND[kind];H=float(TALL[kind]);gl=hexc('5cd0c4')
    if z in 'ade':
        fm=forms.split()['ade'.index(z)];H*=[1.,.82,.92]['ade'.index(z)]
        if fm=='columns': columns(b,H,hexc(a0),hexc(a1),seed,like);b.save(name,2.4,14);return len(b.col[0])
        s=Heap(seed);FORM[fm](s,H,kind);S=52/H if H<17 else 60/H;v,f,g=dress(b,s,kind,S,H,9000,460,300,q,seed,26)
        if kind=='glimmer':
            for p,n in surface(v,f,q,9,lambda m,N:(np.abs(N[:,1])<.75)&(m[:,1]>.4)&(m[:,1]<H*.7)):
                for k in range(6): d=norm(n*(.9)+Y*.35+q.normal(size=3)*.38);L=H*(.05+.11*q.random()**2);xtal(b,p+q.normal(size=3)*H*.018-n*.15,d,L,L*.15,hexc('0c3c44'),gl if k%3 else hexc('a08cd0'),q,.10+.12*q.random())
        if kind=='slag':
            for p,n in surface(v,f,q,14,lambda m,N:(np.abs(N[:,1])<.6)&(m[:,1]<H*.45)&(m[:,1]>.3)): # still warm inside
                u=norm(np.cross(n,Y));r=[p+n*.05]
                for k in range(5): r.append(r[-1]+(Y*.8+u*q.normal()*.8)*H*.035)
                tr=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);r=[np.array(tr.find_nearest(x)[0])+n*.015 for x in r];b.loft([(x,.045*sin((j+.6)/6.2*pi)+.01,.02) for j,x in enumerate(r)],'paint','ff6a24',4,emit=1.3)
        b.save(name,2.4,14)
    elif z in 'bf':
        H=2.7
        if kind=='basalt': columns(b,H*(1. if z=='b' else .7),hexc(a0),hexc(a1),seed,like,.15);b.save(name,.8,10);return 0
        s=Heap(seed);fl=forms.split()[0]=='fins'
        if fl:
            for i in range(3): s.lump((-.7+.75*i,.8*(1-.25*i),q.normal()*.3),(.34+.1*q.random(),1.75-.4*i,1.25-.2*i),.2,.38,0,.4)
        else:
            s.lump((0,.95,0),(1.5,1.55,1.25),q.random()*3,.12,q.random()*6,.6);s.lump((1.35,.35,.5),(.85,.85,.75),q.random()*3,.3,q.random()*6,.6)
            if z=='f': s.lump((-.3,1.75,.1),(1.15,.75,.95),q.random()*3,.2,q.random()*6,.6);s.lump((-1.5,.2,-.4),(.6,.6,.7),1.,.3,2.,.6)
        s.lump((.2,-.2,-.9),(.7,.5,.5),q.random()*3,.2,1.,.6);dress(b,s,kind,24/H,H,1500,90,90,q,seed,5)
        if kind=='glimmer':
            for k in range(7): a=q.random()*tau;xtal(b,(cos(a)*1.1,.1,sin(a)*1.0),(cos(a)*.6,1,sin(a)*.6),.5+1.2*q.random(),.13,hexc('0c3c44'),gl,q,.15)
        b.save(name,.9,12)
    else:
        s=Heap(seed);n=5
        for i in range(n): a=i*2.4+q.random();d=.12+.62*(i/n)**.6;r=[.42,.30,.24,.20,.15][i]*(.85+.3*q.random());s.lump((cos(a)*d,r*.35,sin(a)*d*.8),(r*1.15,r*.8,r*.9),q.random()*3,.3*q.random(),q.random()*6,.6,16)
        dress(b,s,kind,16/.6,.6,420,40,0,q,seed);b.save(name,.25,10)
def ice(name,H,n,seed):
    b=B(seed);q=np.random.default_rng(seed);b.k={'s':[]};b.cur=b.k;s=Heap(seed)
    for i in range(n): a=i*2.4+q.random()*.6;d=.30*H*(i/n)**.6*(i>0);h=H*[1.,.74,.55,.62,.40,.30,.24,.2][i]*.5;s.lump((cos(a)*d,h*.75,sin(a)*d),(h*.20,h,h*.32),q.random()*3,.10+.32*(i>0)*q.random(),a,.45,24)
    s.lump((0,0,0),(H*.36,H*.08,H*.32),0,0,0,.9);dress(b,s,'ice',30/H,H,2200,160,110,q,seed);b.save(name,1.2,12)
def shard(i):
    b=B(920+i);q=np.random.default_rng(920+i);b.k={'s':[]};b.cur=b.k;K_=[3.2,6.,1.7][i];n=[16,26,9][i];s=Heap(920+i)
    for k in range(5): a=k*2.4;s.lump((cos(a)*K_*.22,0,sin(a)*K_*.22),(K_*.24,K_*.15,K_*.22),q.random()*3,.2,a,.6)
    dress(b,s,'glimmer',22/K_,K_*.3,900,60,0,q,920+i);col=[]
    for k in range(n):
        a=k*2.39996;u=(k/n)**.6;d=norm([cos(a)*.62*u+q.normal()*.07,1.,sin(a)*.62*u+q.normal()*.07]);L=K_*(1.12-.80*u)*(.75+.45*q.random());c=[hexc('58c8c0'),hexc('86b4dc'),hexc('9a8ccc')][0 if q.random()<.6 else 1 if q.random()<.6 else 2];T=xtal(b,(cos(a)*K_*.26*u,K_*.04,sin(a)*K_*.26*u),d,L,L*(.085+.05*q.random()),hexc('0a2c38'),c,q,.10+.14*q.random())
        if L>K_*.5: col.append(T)
        if L>K_*.4:
            with b.far(): xtal(b,(cos(a)*K_*.26*u,K_*.04,sin(a)*K_*.26*u),d,L,L*.13,hexc('0a2c38'),c,np.random.default_rng(k),.15)
    b.col=col;b.mark('cool',(0,K_*.5,K_*.4));b.save(f'wd_shard_{i:02d}',1.2,10)
def glassrock(i):
    """volcanic glass: long broken blades that came up through the crust and still have heat at the root"""
    S=[1.,2.4,.6][i];H=5.6*S;seed=30+i;q=np.random.default_rng(seed);b=B(seed);b.k={'s':[]};b.cur=b.k;s=Heap(seed);way=q.random()*tau
    for k in range(8):
        a=way+k*2.4;d=S*.80*k**.5;h=H*[1.,.80,.62,.70,.45,.36,.28,.22][k];t=.10+.34*(k>0)*(.6+.6*q.random());u=np.array([cos(a),0,sin(a)]);w=S*(.80-.055*k);p=u*d-Y*S*.6;ax=norm(Y+u*t);sd=norm(np.cross(ax,[.2,.1,1.]));fw=np.cross(ax,sd);P=[]
        for e,g in((0,1.),(.35,.95),(.68,.62)): P+=[p+ax*h*e+sd*cos(c+k)*w*g*(.8+.35*q.random())+fw*sin(c+k)*w*.55*g for c in np.arange(5)*tau/5]
        P+=[p+ax*h*1.04+sd*w*.30,p+ax*h*.97-sd*w*.10+fw*w*.08];s.hull(P)
    s.lump((0,-S*.1,0),(S*2.1,S*.42,S*1.9),way,0,0,.8);s.feet(S*2.3,7,S*.8);K_=dict(KIND);KIND['slag']=('storm','121016','3a323a','','',9,'');v,f,g=dress(b,s,'slag',34/H,H,[2600,5200,1600][i],220,130,q,seed);KIND.update(K_)
    for p,n in surface(v,f,q,[6,12,4][i],lambda m,N:(np.abs(N[:,1])<.6)&(m[:,1]<H*.22)&(m[:,1]>.05)):
        u=norm(np.cross(n,Y));tr=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True);r=[p]
        for k in range(4): r.append(r[-1]+(Y*.8+u*q.normal()*.7)*S*.22)
        r=[np.array(tr.find_nearest(x)[0])+n*.012 for x in r];b.loft([(x,.05*S*sin((j+.6)/5.2*pi)+.006,.02) for j,x in enumerate(r)],'paint','ff6a24',4,emit=1.3)
    b.save(f'kn_shard_{i}',3,12)
if __name__=='__main__':
    todo=[f'st_{k}_{z}' for k in KIND for z in 'abcdef'];extra=['ice_a','ice_b','wd_shard_00','wd_shard_01','wd_shard_02','kn_shard_0','kn_shard_1','kn_shard_2']
    for n in [n for n in todo+extra if not args or n in args or n.split('_')[1] in args and n.startswith('st_') or 'ice' in args and n.startswith('ice_') or 'shards' in args and n[:3] in('wd_','kn_')]:
        t0=time.time()
        if n.startswith('st_'): make(n)
        elif n.startswith('ice'): ice(n,5.4 if n=='ice_a' else 2.9,8 if n=='ice_a' else 6,50 if n=='ice_a' else 51)
        elif n.startswith('kn'): glassrock(int(n[-1]))
        else: shard(int(n[-1]))
        print(n,'%.0f s'%(time.time()-t0),flush=True)
