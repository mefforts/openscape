"""Ways up that nobody made. Blender -b --factory-startup --python-exit-code 1 --python wildways.py [-- names] [quick]
Four kinds of place, each to be climbed by jumping from one broken ledge to the next: rock needles, a cleft between two walls, a colossal dead tree, a hill of basalt columns.
The way is laid first, in steps the hero can jump (rise under 1.2 m, middle to middle under 4.4 m), the rock is put behind it, more broken ledges are strewn where nobody can use them, and then carve.py welds and wears it all.
Every step is felt for afterwards: is there floor, is there headroom, is the air between free. Models vi_NAME, placed by climbs.py, used by scripts/vistas.gd like the other shapes of the land."""
import sys,inspect
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];ARGS=args;sys.argv=sys.argv[:1]+['--','--none']
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import carve as K
from carve import *
args=ARGS
from math import pi,sin,cos,tau
# rock texture, colour from the foot to the top; worn like which country's rock
SKIN=dict(red=('ochre','8a3e22','c87848'),sand=('golden','9a7440','d8b878'),pale=('bell','8a8478','c8c0ac'),moss=('blossom','4c5440','8c8a6c'),white=('salt','9a8e8c','e0d4cc'),grey=('fjord','4a4e50','8c8c84'),brown=('amber','4a3222','8a6644'),bleach=('wraith','7a7468','c4bca8'),dark=('storm','26262c','5a5a60'),burnt=('ember','241c1c','5c4238'),teal=('glimmer','16282c','3c6464'))
ALL=dict(needles='red sand pale moss white',cleft='red sand grey white',stump='brown bleach',organ='dark burnt teal')
NAMES=[f'{k}_{s}' for k,v in ALL.items() for s in v.split()]
# the way is here a list of ledges, not one unbroken path
def flat(V,way):
    d=np.full(len(V),1e9);h=np.zeros(len(V))
    for a,q,hw in way:
        u=(q-a)*[1,0,1];L=max(u@u,1e-6);t=np.clip(((V-a)@u)/L,0,1);c=a+(q-a)*t[:,None];e=np.maximum(0,np.hypot(V[:,0]-c[:,0],V[:,2]-c[:,2])-hw+1.3)+np.maximum(0,np.abs(V[:,1]-c[:,1])-2.2)*2;m=e<d;d=np.where(m,e,d);h=np.where(m,c[:,1],h)
    return d,h
K.flat=flat
exec(inspect.getsource(K.wear).replace('def wear','def wear_').replace('sm(half+1.,half+7.,d)','sm(half+.2,half+3.2,d)').replace('np.abs(V[:,1]-hy)<1.7','np.abs(V[:,1]-hy)<1.3'),K.__dict__);wear_=K.wear_
class Lay:
    def __init__(s,seed): s.r=np.random.default_rng(seed);s.T=[];s.C=[];s.L=[];s.bold=[];s.marks={};s.keep=[]
    def add(s,T,c): T=np.asarray(T,float);s.T.append(T);s.C.append(np.tile(np.asarray(c,float)[None],(len(T),1)) if np.ndim(c)==1 else c)
    def hull(s,P,c):
        bm=bmesh.new();[bm.verts.new(p) for p in P];bmesh.ops.convex_hull(bm,input=bm.verts[:]);bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);s.add([[v.co[:] for v in f.verts] for f in bm.faces],c);bm.free()
    def ledge(s,a,back,r,th,c,way=True,long=0.):
        """a flat place at a, broken out of the rock that lies towards back; long: how far it reaches the other way"""
        a=np.array(a,float);u=norm((np.array(back,float)-a)*[1,0,1]+[1e-6,0,0]);w=np.cross(Y,u);q=s.r;P=[]
        for k in range(8):
            t=tau*(k+.3*q.random())/8;m=r*(.92+.26*q.random());P.append(a+u*(cos(t)*m-(long if cos(t)<0 else 0))+w*sin(t)*m)
        D=np.linalg.norm((np.array(back)-a)*[1,0,1]);P+=[a+u*D+w*r*.9*e for e in(-1,1)]
        for e in(-1,1): P+=[a+u*(r*.35)+w*r*.62*e-Y*th*(.55+.3*q.random()),a+u*D+w*r*.8*e-Y*th*(1.5+.6*q.random()),a-u*(r*.55+long*.8)+w*r*.4*e-Y*th*.32]
        s.hull(P,c)
        if way: s.L.append((a-u*long*.7,a+u*r*.3,r,a.copy()))
    def free(s,P,gap=.7):
        """is this clear of the way, of the heads on it and of the jumps between?"""
        P=np.asarray(P,float).reshape(-1,3)
        for i,(a0,a1,r,m) in enumerate(s.L):
            for c,rr in [(m,r)]+([((m+s.L[i+1][3])/2,1.2)] if i+1<len(s.L) else []):
                if ((np.hypot(P[:,0]-c[0],P[:,2]-c[2])<rr+gap)&(P[:,1]>c[1]-.8)&(P[:,1]<c[1]+4.2)).any(): return False
        return True
def needles(s,c0,c1):
    q=s.r;N=6;c=np.zeros(3);dr=q.random()*tau;y=0.;cols=[];turn=1
    H=[17,27,36,46,55,64]
    for i in range(N):
        r0=[6.,6.6,7.6,8.,9.4,10.5][i]*(.95+.1*q.random());ph=q.random(4)*tau
        def R(y,a,r0=r0,ph=ph,h=H[i]): return r0*(1.22-.30*sm(-6,h*.55,np.asarray(y,float))+.10*np.sin(np.asarray(y)/6.5+ph[0])+.08*np.cos(2*a+ph[1])+.05*np.cos(5*a+ph[2]+np.asarray(y)*.05))
        cols.append((c.copy(),R,H[i]))
        dr+=turn*(.75+.5*q.random());turn=turn if q.random()<.6 else -turn
        if i<N-1: r1=[6.,6.6,7.6,8.,9.4,10.5][i+1];c=c+np.array([cos(dr),0,sin(dr)])*(r0+r1+6.4)
    way=[];y=.75;sg=1;a=None
    for i,(c,R,h) in enumerate(cols):
        nxt=cols[i+1][0] if i<N-1 else None;out_=np.arctan2(*(nxt-c)[[2,0]]) if nxt is not None else None
        if a is None: a=out_+pi*1.15*sg
        goal=[9.,18.,28.,38.,48.,H[-1]][i];k=0
        while True:
            left=((out_-a)*sg)%tau if out_ is not None else 9.
            rr=float(R(y,a));p=c+np.array([cos(a),0,sin(a)])*(rr+1.05)
            last=out_ is not None and y>goal-4 and left<.30
            if out_ is None and y>=goal-.4: break
            big=k%7==6;s.ledge([p[0],y,p[2]],c+np.array([cos(a),0,sin(a)])*(rr-3.),(2.3 if big else 1.55+.35*q.random()),2.4+2*q.random(),mix_(c0,c1,y/64))
            if last:
                e=c+np.array([cos(out_),0,sin(out_)])*(float(R(y,out_))+3.4);y+=.35;s.ledge([e[0],y,e[2]],c+np.array([cos(out_),0,sin(out_)])*(rr-2),1.5,1.7,mix_(c0,c1,y/64));break
            step=3.55/(rr+1.05);a+=sg*(min(step,left) if out_ is not None and y>goal-4 and left<step*1.6 and left>.3 else step);y+=.25 if big else .72+.38*q.random();k+=1
            if k>70: raise SystemExit('lost its way')
        if nxt is not None: a=np.arctan2(*(c-nxt)[[2,0]]);y+=.45;sg=-sg if q.random()<.45 else sg
    top=cols[-1];c=top[0]
    for i,(c_,R,h) in enumerate(cols):
        hh=y+.35 if i==N-1 else h;Q=np.linspace(-16,hh,26);A_=np.linspace(0,tau,25)[:-1];G=np.array([[c_+[cos(t)*float(R(yy,t))*(1 if yy<hh-4 or i==N-1 else 1-.45*((yy-hh+4)/4)**2),yy+(0 if yy<hh-.1 or i==N-1 else 1.6*sin(t+i)),sin(t)*float(R(yy,t))*(1 if yy<hh-4 or i==N-1 else 1-.45*((yy-hh+4)/4)**2)] for t in A_] for yy in Q]);tube_(s,G,c0,c1,64)
    s.end=c+Y*(y+.35);s.L.append((s.end-[5,0,0],s.end+[5,0,0],5.,s.end.copy()))
    strew(s,[(c_,R,h) for c_,R,h in cols],70,c0,c1,64);s.far_=[c_ for c_,_,_ in cols]
def mix_(a,b,t): t=float(np.clip(t,0,1));return a*(1-t)+b*t
def tube_(s,G,c0,c1,h):
    T=[];C=[]
    n=G.shape[1]
    for i in range(len(G)-1):
        for j in range(n):
            a,b,c,d=G[i,j],G[i,(j+1)%n],G[i+1,(j+1)%n],G[i+1,j];T+=[[a,c,b],[a,d,c]];C+=[mix_(c0,c1,a[1]/h)]*2
    for G_,f in((G[0],1),(G[-1],-1)):
        m=G_.mean(0)
        for j in range(n): T.append([m,G_[j],G_[(j+1)%n]][::f]);C.append(mix_(c0,c1,m[1]/h))
    s.add(T,np.array(C))
def strew(s,cols,n,c0,c1,h):
    """broken ledges everywhere else, so that the way is one of many"""
    q=s.r;k=0
    for _ in range(n*6):
        c,R,hh=cols[q.integers(len(cols))];a=q.random()*tau;y=2+q.random()*(hh-6);d=np.array([cos(a),0,sin(a)]);rr=float(R(y,a));r=.9+1.6*q.random();p=c+d*(rr+.7*r);p[1]=y;th=1.5+3.5*q.random()
        P=[p+[cos(t)*r*1.2,yy,sin(t)*r*1.2] for t in np.linspace(0,tau,9)[:-1] for yy in(.2,-.5*th,-1.4*th)]
        if not s.free(P): continue
        s.ledge(p,c+d*(rr-2.5),r,th,mix_(c0,c1,y/h)*(.85+.25*q.random()),way=False);k+=1
        if k>=n: return
def cleft(s,c0,c1):
    q=s.r;Hh=54.;W=34.;ph=q.random(8)*tau
    def face(x,y,e): return 3.2+.62*sin(x/7.5+ph[0]+e)+.5*sin(y/8+ph[1]+e*2)+.28*cos(x/3.6+y/5.2+ph[2])+.8*max(0,(y-40)/14)
    def shift(y): return 1.6*sin(y/13+ph[3]) # the cleft leans, first one way and then the other
    x=-W+3;d=1;e=1;y=.7;k=0;run=0;hold=0;T=[-27.,27.];pts=[]
    while y<Hh-1.2:
        big=k%8==7;z=e*min(face(x,y,e)-.9,1.95)+shift(y);r=2.0 if big else 1.4+.3*q.random();s.ledge([x,y,z],[x+q.normal()*.4,y,z+e*4.5],r,2.2+1.8*q.random(),mix_(c0,c1,y/Hh));run+=1
        y+=.25 if big else .74+.36*q.random();hold-=1;cross=run>=q.integers(2,5) and hold<=0 and (T[(d+1)//2]-x)*d>15;dx=1.5+.4*q.random() if cross else 3.2+.4*q.random()
        if (x+d*dx-T[(d+1)//2])*d>0: d=-d;cross=True;dx=.9;hold=6
        x+=d*dx;k+=1
        if cross: e=-e;run=0
        if k>120: raise SystemExit('lost its way')
    top=y
    for e_ in(1,-1):
        X_=np.linspace(-W-4,W+4,40);hh=top+.3 if e_==e else top+5.;G=[]
        for yy in np.linspace(-16,hh,28):
            en=1-.10*sm(0,1,yy/hh);wd=17-5*sm(-6,hh,yy);a=[[xx*en,yy+(0 if yy<hh-.1 or e_==e else 2.2*sin(xx/9+1)),e_*(face(xx,yy,e_)+2.5*max(0,abs(xx)-W+1)/5)+shift(yy)] for xx in X_];o=[[xx*en*.96,yy,e_*(wd*(1-.45*(abs(xx)/(W+4))**3)+1.2*sin(xx/6+yy/9+ph[4]))+shift(yy)] for xx in X_[::-1]];G.append(np.array(a+o)[::e_])
        tube_(s,np.array(G),c0,c1,Hh)
    z=e*(face(x,top,e)+4.4)+shift(top);s.end=np.array([x*.96,top+.3,z]);s.L.append((s.end-[3,0,0],s.end+[3,0,0],3.4,s.end.copy()))
    k=0
    for _ in range(300): # stones that fell in and stuck, and broken ledges on the walls
        xx=q.uniform(-W,W);yy=q.uniform(5,Hh);w=face(xx,yy,1)
        if q.random()<.3:
            r=np.array([w*.6,w*.55,w*1.12]);p=np.array([xx,yy,shift(yy)]);P=[p+r*norm(q.normal(size=3)) for _ in range(26)]
        else: e_=q.choice([-1,1]);p=np.array([xx,yy,e_*(face(xx,yy,e_)-.4)+shift(yy)]);r=np.array([1.+1.6*q.random(),.6+1.6*q.random(),1.3]);P=[p+r*norm(q.normal(size=3)) for _ in range(16)]
        if s.free(P,.9) and s.free([[xx+a,yy-b,shift(yy)+c] for a in(-2.5,0,2.5) for b in(-2,0,2) for c in(-2,0,2)],.5): s.hull(P,mix_(c0,c1,yy/Hh)*(.8+.3*q.random()));k+=1
        if k>46: break
    def Rr(y,a): return 13+1.5*sin(a*3)
    for _ in range(150): # and outside
        e_=q.choice([-1,1]);xx=q.uniform(-W+2,W-2);yy=q.uniform(1,Hh-8);wd=17-5*sm(-6,Hh,yy);zz=e_*(wd*(1-.45*(abs(xx)/(W+4))**3)+.4)+shift(yy);r=1.+2.4*q.random();s.ledge([xx,yy,zz],[xx,yy,zz-e_*5],r,1.5+4*q.random(),mix_(c0,c1,yy/Hh)*(.85+.25*q.random()),way=False)
def stump(s,c0,c1):
    q=s.r;Hh=44.;ph=q.random(8)*tau;hole=q.random()*tau;hy=21.
    def Ro(y,a): return 12.5-2.6*float(sm(0,34,y))+7.*float(np.exp(-max(y+1,0)/3.6))*(1+.55*cos(5*a+ph[0]))+.75*cos(9*a+ph[1]+y*.03)+.5*sin(y/7+ph[2])
    def Ri(y,a): return Ro(max(y,14.),a)-3.0
    def rim(a): return Hh+6.5*sin(a+ph[3])+3.*sin(3*a+ph[4])+1.6*sin(7*a+ph[5])
    # outside, up the shelves of fungus to the hole
    lv=[];y=hy
    while y>.9: lv.append(y);y-=.70+.36*q.random()
    lv=lv[::-1];a=hole
    out_=[]
    for y in lv[::-1]: out_.append((y,a));a-=3.5/(Ro(y,a)+1.1)
    for i,(y,a) in enumerate(out_[::-1]):
        d=np.array([cos(a),0,sin(a)]);p=d*(Ro(y,a)+(1.0 if i%6 else 1.5));p[1]=y;s.ledge(p,d*(Ro(y,a)-1.6)+Y*y,2.3 if i%6==0 else 1.5+.35*q.random(),1.3,c0*.8+c1*.35)
    d=np.array([cos(hole),0,sin(hole)]);m=(Ro(hy,hole)+Ri(hy,hole))/2;p=d*m;p[1]=hy+.35;s.L.append((d*(m-1.6)+Y*(hy+.35),d*(m+1.6)+Y*(hy+.35),1.9,p));y=hy+.6;a=hole+.25;k=0
    p=d*(Ri(hy,hole)-1.);p[1]=y;s.ledge(p,d*(Ri(y,a)+1.)+Y*y,1.8,1.6,c0*.7);y+=.8;a=hole+3.3/(Ri(y,a)-1.)
    while True: # inside, the other way about, to the lowest place of the rim
        r_=Ri(y,a);d=np.array([cos(a),0,sin(a)]);p=d*(r_-.95);p[1]=y;s.ledge(p,d*(r_+1.4)+Y*y,2.1 if k%6==5 else 1.5+.3*q.random(),1.5,c0*.7);k+=1
        if y>rim(a)-1.25 or k>70: break
        a+=3.4/(r_-.95);y+=.3 if k%6==0 else .72+.36*q.random()
    top=rim(a);e=d*(r_+1.5);top=y+.95;e[1]=top;s.end=e;at_=a
    # the wood itself, in staves, with the hole left out
    n=44
    for j in range(n):
        a0,a1=tau*j/n,tau*(j+1.25)/n;am=(a0+a1)/2;da=abs((am-hole+pi)%tau-pi);dt=abs((am-at_+pi)%tau-pi);h_=rim(am);h_=top if dt<.36 else max(h_,top+1.) if dt<.8 else h_
        for lo,hi in ([(-14,hy+.25),(hy+6.+1.5*cos(da*6),h_)] if da<.30 else [(-14,h_)]):
            ys=np.linspace(lo,hi,max(3,int((hi-lo)/3)));G=np.array([[[cos(t)*f(yy,t),yy+(0 if yy<hi-.1 or dt<.36 else .9*sin(j*2.4)),sin(t)*f(yy,t)] for t,f in((a0,Ro),(a1,Ro),(a1,Ri if yy>3 or True else Ro),(a0,Ri))] for yy in ys]);tube_(s,G,c0,c1,Hh)
    s.hull([[cos(t)*13,yy,sin(t)*13] for t in np.linspace(0,tau,13) for yy in(-14,2.5)],c0*.6) # rotted down to a floor of earth
    s.L.append((s.end-np.cross(Y,d)*2,s.end+np.cross(Y,d)*2,1.9,s.end.copy()))
    for j in range(9): # roots, and the stubs of great boughs
        t=ph[0]*0+tau*(j+.3*q.random())/9;L=16+10*q.random();P=[(Ro(1,t)-3,3.6,2.6),(Ro(1,t)+L*.35,1.6,2.),(Ro(1,t)+L*.7,.2,1.4),(Ro(1,t)+L,-2.4,.7)];w=.35*q.normal();pts=[(np.array([cos(t+w*i/3),0,sin(t+w*i/3)])*r+Y*yy,rr) for i,(r,yy,rr) in enumerate(P)]
        if s.free([p+[0,z,0] for p,rr in pts for z in(-rr,0,rr)],1.6): limb_(s,pts,c0,c0*.8+c1*.2)
    for j in range(5):
        t=q.random()*tau;yy=26+14*q.random();L=9+13*q.random();dd=np.array([cos(t),0,sin(t)]);pts=[(dd*(Ro(yy,t)-2)+Y*yy,2.5),(dd*(Ro(yy,t)+L*.4)+Y*(yy+L*.25),1.9),(dd*(Ro(yy,t)+L*.8)+Y*(yy+L*.62)+X*q.normal()*2,1.2),(dd*(Ro(yy,t)+L)+Y*(yy+L*.95),.5)]
        if yy<rim(t)-3 and s.free([p+[0,z,0] for p,rr in pts for z in(-rr,0,rr)],1.5): limb_(s,pts,c0,c1)
    def R2(y,a): return Ro(y,a)
    strew(s,[(np.zeros(3),R2,40.)],34,c0*.8+c1*.35,c1,Hh)
def limb_(s,pts,c0,c1):
    P=[];n=9
    for i,(p,r) in enumerate(pts):
        d=norm(pts[min(i+1,len(pts)-1)][0]-pts[max(i-1,0)][0]);x=norm(np.cross(d,Y)+1e-6);z=np.cross(x,d);P.append([p+r*(cos(tau*j/n)*x+sin(tau*j/n)*z) for j in range(n)])
    G=np.array(P);Q=[];
    for i in range(len(G)-1):
        for t in(0,.5): Q.append(G[i]*(1-t)+G[i+1]*t)
    tube_(s,np.array(Q+[G[-1]]),c0,c1,40)
def organ(s,c0,c1):
    """columns of basalt: nothing is worn here, it broke like this"""
    q=s.r;a=1.5;top=52.;R=44.;C={}
    for i in range(-40,41):
        for j in range(-40,41):
            x=a*1.5*i;z=a*3**.5*(j+i/2)
            if np.hypot(x,z)<R+3: C[(i,j)]=np.array([x,z])
    ph=q.random(6)*tau
    def hill(p): r=np.hypot(*p);t=np.arctan2(p[1],p[0]);k=r*(1+.10*cos(2*t+ph[0])+.08*cos(3*t+ph[1]));e=1.15+3.6*float(sm(-.1,.95,cos(t-ph[4])));u=1-(k/R)**e;w=top*max(u,0.)**.95 if u>0 else 14*max(u,-.4);n=float(fb(np.array([[p[0]/11,.5,p[1]/11]]),int(ph[5]*99),2)[0]);z=(w+5*n)/6.5;f=z-np.floor(z);return float((np.floor(z)+sm(.55,1.,f))*6.5) if w>3 else w
    N=[(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)];h={};path=[]
    # the way: from the edge inward, round and round, always to a neighbour
    t=ph[3];cur=min(C,key=lambda k:np.hypot(*(C[k]-np.array([cos(t),sin(t)])*(R-2))));y=.6;path.append((cur,y));used={cur};aim=t
    while np.hypot(*C[cur])>5.5 and len(path)<260:
        p=C[cur];r=np.hypot(*p);t=np.arctan2(p[1],p[0]);want=hill(p);inward=.10+.75*float(np.clip((y-want+5)/8,0,1));dirn=norm(np.array([-sin(t),cos(t)])*(1-inward)-np.array([cos(t),sin(t)])*inward)
        o=[(cur[0]+u,cur[1]+w) for u,w in N if (cur[0]+u,cur[1]+w) in C and (cur[0]+u,cur[1]+w) not in used]
        if not o: raise SystemExit('lost its way')
        nx=max(o,key=lambda k:norm(C[k]-p)@dirn+.12*q.random());y+=.18 if len(path)%8==7 else .40+.42*q.random();cur=nx;used.add(cur);path.append((cur,y))
    for k,(c,yy) in enumerate(path): h[c]=yy
    order={c:i for i,(c,_) in enumerate(path)};wayset=set(order)
    for k,p in C.items():
        if k in h: continue
        w=hill(p);j=q.random();y=w+(.9*(q.random()-.5)+(2.6*q.random() if q.random()<.16 else 0)-(3.*q.random() if q.random()<.10 else 0));near=[h[(k[0]+u,k[1]+z)] for u,z in N if (k[0]+u,k[1]+z) in wayset]
        if near: # beside the way: higher than one can jump, or well below it
            m=max(near);y=max(m+1.75+.5*q.random(),w) if w>m+.4 or q.random()<.12 else min(min(near)-1.6-.6*q.random(),w+1.)
        h[k]=y
    last,yt=path[-1];s.end=np.array([C[last][0],yt,C[last][1]])
    for u,w in N+[(0,0)]:
        k=(last[0]+u,last[1]+w)
        if k in h and k not in wayset or (u,w)==(0,0): h[k]=yt+(.0 if (u,w)==(0,0) else -.25*q.random())
    s.L=[(np.array([C[c][0],y,C[c][1]]),)*2+(1.25,np.array([C[c][0],y,C[c][1]])) for c,y in path];s.hex=(C,h,a,N,wayset)
def verify(s,T):
    """T: what is solid. Floor, headroom and free air for every step"""
    tree=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(len(T)*3).reshape(-1,3).tolist(),all_triangles=True);bad=[];Yp=[]
    for i,(a0,a1,r,m) in enumerate(s.L):
        g=[]
        for d in([0,0,0],[.6,0,0],[-.6,0,0],[0,0,.6],[0,0,-.6]):
            h=tree.ray_cast(m+d+Y*2.1,-Y,5.);g.append(h[0][1] if h[0] is not None else -99)
        y=sorted(g)[2];Yp.append(np.array([m[0],y,m[2]]))
        if abs(y-m[1])>.75: bad.append((i,'floor %.1f'%(y-m[1])));continue
        u=tree.ray_cast(Yp[-1]+Y*.5,Y,1.7)
        if u[0] is not None: bad.append((i,'head'))
    for i,(p,q) in enumerate(zip(Yp,Yp[1:])):
        up=q[1]-p[1];d=np.hypot(*(q-p)[[0,2]])
        if up>1.42: bad.append((i,'rise %.2f'%up))
        if d>5.6 and i<len(Yp)-2: bad.append((i,'gap %.1f'%d))
        a=p+Y*1.75;b=q+Y*1.35;w=b-a;L=np.linalg.norm(w);h=tree.ray_cast(a,w/L,L)
        if h[0] is not None: bad.append((i,'wall'))
    # from the grass onto the first ledge, and from the last onto the top: as wide as a man, not just a line
    f=norm(Yp[0]*[1,0,1]);sd=np.array([-f[2],0,f[0]]);g=Yp[0]*[1,0,1]+f*2.6
    for o in(-.36,0,.36):
        for h0,h1 in((1.95,1.6),(1.6,.35)):
            a=g+sd*o+Y*(h0-.4);b=Yp[0]+sd*o+Y*h1;w=b-a;L=np.linalg.norm(w);h=tree.ray_cast(a,w/L,L)
            if h[0] is not None: bad.append((-1,'way in'))
    if len(Yp)>2:
        p,q=Yp[-2],Yp[-1];w=(q-p)*[1,0,1];L=np.linalg.norm(w);w/=max(L,1e-6);edge=None
        for d in np.arange(.8,L,.2):
            h=tree.ray_cast(p+w*d+Y*3.2,-Y,4.)
            if h[0] is not None and h[0][1]>p[1]-.2 and d>1.5: edge=(d,h[0][1]-p[1]);break
        if edge is None or edge[0]>3.6 or edge[1]>1.40: bad.append((len(Yp)-2,'last hop %s'%(edge,)))
    return bad,Yp
def make(name,seed,quick=False):
    kind,sk=name.split('_');like,a0,a1=SKIN[sk];c0,c1=hexc(a0),hexc(a1);s=Lay(seed);globals()[kind](s,c0,c1);b=B(seed);b.k={'s':[]};b.cur=b.k;b.col=[];near=[];far=[];col=[];lay=ROCK[like][0]
    LT={'cliff':'crag','redrock':'lightrock','mossrock':'lightmoss','sand':'lightrock','junglebark':'palebark','marble':'crag','clinker':'cinders'}[lay];mean=MEAN[LT]
    if kind=='organ':
        C,h,a,N,ws=s.hex;T=[];K_=[];AX_=[];SM={};q=s.r;Fr=[]
        for k,p in C.items():
            y=h[k];c=np.array([p[0],y,p[1]]);dk=mix_(c0,c1,y/52)*(.78+.45*q.random());rr=a;tl=q.normal(size=2)*(.02 if k in ws else .10);age=float(np.clip(fb(np.array([[p[0]/15,y/15,p[1]/15]]),seed+8,3)[0]*1.6+.45,0,1));dk=dk*(1-.35*age)+hexc('6a5c40' if sk=='dark' else '4a2c1c' if sk=='burnt' else '2c4c44')*.42*age;tc=hexc('8a8a62' if sk=='dark' else '5c4a40' if sk=='burnt' else '3c7468')*(.45+.35*q.random()) if q.random()<.62 else dk*1.25;V6=[c+[cos(pi/3*j)*rr*1.004,0,sin(pi/3*j)*rr] for j in range(6)];V6=[v_+Y*((v_-c)[[0,2]]@tl) for v_ in V6];In=[c+(v_-c)*.88+Y*.0 for v_ in V6]
            Lo=[v_-Y*.16 for v_ in V6];g=dk.mean()
            for j in range(6):
                i=(j+1)%6;u,w=N[j] if False else (0,0);T+=[[c,In[i],In[j]],[In[j],In[i],Lo[i]],[In[j],Lo[i],Lo[j]]];K_+=[tc,dk*1.5,dk*1.5]
                mid=(V6[i]+V6[j])/2;nb=min(C,key=lambda z:(C[z][0]-(2*mid-c)[0])**2+(C[z][1]-(2*mid-c)[2])**2) if False else None
                dv=(mid-c)[[0,2]]*2;kk=(int(round(dv[0]/(a*1.5))),0);kk=(kk[0],int(round(dv[1]/(a*3**.5)-kk[0]/2)));n_=(k[0]+kk[0],k[1]+kk[1]);base=h.get(n_,-14.)-.6 if n_ in h else -14.
                if base>=Lo[j][1]: continue
                ys=[Lo[j][1]];# cross joints, as such columns break
                while ys[-1]>base: ys.append(max(base,ys[-1]-(2.2+4.5*q.random())))
                for y1,y0 in zip(ys,ys[1:]):
                    sh=dk*(.80+.35*q.random())*(1 if y0>-4 else .7);e0,e1=Lo[j]*[1,0,1],Lo[i]*[1,0,1];B0,B1=e0*.84+e1*.16,e1*.84+e0*.16;of=norm((mid-c)*[1,0,1]);r0,r1=norm(e0-c*[1,0,1]),norm(e1-c*[1,0,1])
                    for A0,A1,n0,n1,m0,m1 in((e0,B0,r0,of,.30,1.),(B0,B1,of,of,1.,1.),(B1,e1,of,r1,1.,.30)):
                        T+=[[A0+Y*y0,A0+Y*y1,A1+Y*y1],[A0+Y*y0,A1+Y*y1,A1+Y*y0]];K_+=[sh,sh];SM[len(T)-2]=([n0,n0,n1],[m0,m0,m1]);SM[len(T)-1]=([n0,n1,n1],[m0,m1,m1])
                    if y0>base+.1: v0=len(T);T+=[[e0+Y*(y0+.10),e0+Y*(y0-.02),e1+Y*(y0-.02)],[e0+Y*(y0+.10),e1+Y*(y0-.02),e1+Y*(y0+.10)]];T[-1]=[q_+of*.012 for q_ in T[-1]];T[-2]=[q_+of*.012 for q_ in T[-2]];K_+=[sh*.30,sh*.30]
            AX_+=[c]*(len(T)-len(AX_));Fr.append((p,y,dk))
        T=np.array(T);K_=np.array(K_);nrm=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]));m=T.mean(1);AX=np.array(AX_);fl=(nrm[:,1]<-.2)|((np.abs(nrm[:,1])<.2)&(((m-AX)*[1,0,1]*nrm).sum(1)<0));NN=np.repeat(nrm[:,None],3,1);sh_=np.ones((len(T),3,1))
        for k_,(a_,m_) in SM.items(): NN[k_]=a_;sh_[k_,:,0]=m_
        T[fl]=T[fl][:,::-1];NN[fl&(np.abs(nrm[:,1])>=.2)]*=-1;NN[fl]=NN[fl][:,::-1];sh_[fl]=sh_[fl][:,::-1];flat_=np.array([k_ not in SM for k_ in range(len(T))]);NN[flat_]=np.repeat(norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))[:,None],3,1)[flat_];cc=np.repeat(K_[:,None],3,1)*sh_;cc=cc*(1+.18*fb(T.reshape(-1,3)/7,seed,3).reshape(-1,3,1))
        wet=sm(5,0,T[...,1])[...,None];cc=cc*(1-.3*wet);top_=(norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))[:,1]>.7)
        for sel,la in((top_,'crag'),(~top_,'crag')): b.tri(T[sel],NN[sel],None,la,np.clip(cc[sel]/MEAN[la],0,1))
        col=[T];big=[]
        V_=[];Tr=[];r3=6.;g={}
        for x in np.arange(-54,55,r3):
            for z in np.arange(-54,55,r3):
                d=[y for p,y,_ in Fr if abs(p[0]-x)<4 and abs(p[1]-z)<4];g[(x,z)]=(np.mean(d) if d else -8)+(2.5*q.random() if d else 0)
        with b.far():
            for (x,z),y in g.items():
                if y<-7 : continue
                x0,x1,z0,z1=x-3,x+3,z-3,z+3;dk=mix_(c0,c1,y/52)*(.8+.3*q.random());P=np.array([[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1]]);Tt=[[P[0],P[2],P[1]],[P[0],P[3],P[2]]]
                for j,(dx,dz) in enumerate([(0,-r3),(r3,0),(0,r3),(-r3,0)]):
                    yb=g.get((x+dx,z+dz),-8.)
                    if yb<y: A0,A1=P[j],P[(j+1)%4];B0,B1=A0*[1,0,1]+Y*yb,A1*[1,0,1]+Y*yb;Tt+=[[A0,A1,B1],[A0,B1,B0]]
                Tt=np.array(Tt);cx=np.array([x,0,z]);nn=np.cross(Tt[:,1]-Tt[:,0],Tt[:,2]-Tt[:,0]);wr=np.where(np.abs(nn[:,1])>1e-3,nn[:,1]<0,((Tt.mean(1)-cx)*[1,0,1]*nn).sum(1)<0);Tt[wr]=Tt[wr][:,::-1]
                b.tri(Tt,None,None,'crag',np.clip(np.repeat(np.repeat(dk[None,None],3,1),len(Tt),0)/MEAN['crag'],0,1))
    else:
        A=np.concatenate(s.T);CC=np.concatenate(s.C);qv=A.reshape(-1,3);tree=BVHTree.FromPolygons(qv.tolist(),np.arange(len(qv)).reshape(-1,3).tolist(),all_triangles=True);D=(tree,CC)
        V,F=weld(A,.62 if not quick else 1.1);F=F[V[F][:,:,1].max(1)>-9];wy=[(a,q_,r) for a,q_,r,_ in s.L];wood=kind=='stump'
        W,tone,d,hy=wear_(V,F,like,seed,wy,wood,1.45)
        for n,store in((52000 if kind!='stump' else 46000,near),(3000,far)):
            v,f=fewer(W,F,n);cn=corners(v,f,34 if store is near else 48);fnn=norm(fn(v,f)+1e-12);u=np.unique(f);vn_=vnorm(v,f);tr=BVHTree.FromPolygons(W.tolist(),F.tolist(),all_triangles=True);tt=np.zeros(len(v))
            for i in u: hh=tr.find_nearest(v[i]);tt[i]=tone[F[hh[2]]].mean() if hh[2] is not None else 0
            c,_=paint(v,vn_,like,D,seed,lay,tt,wy);cc=c[f];upn=fnn[:,1];ed=np.linalg.norm(v[f].mean(1)[:,[0,2]]-s.end[[0,2]],axis=1);high=np.abs(v[f].mean(1)[:,1]-s.end[1])<1.4
            grn=(upn>.62)&((fb(v[f].mean(1)/6.,seed+3,3)>.02)|(high&(ed<9)&(ed>1.6)))&(sk not in('white','red') or False);grn&=~((sk=='sand')&~(high&(ed<9)))
            for sel,la in((grn,'grass'),(~grn,LT)):
                if not sel.any(): continue
                x=cc[sel]
                if la=='grass': x=hexc(dict(moss='5c6a34',brown='4c5628',bleach='70705a',pale='6c7444',grey='5a6440',sand='8c8448').get(sk,'5c6438'))[None,None]*(.75+.5*(.5+.5*fb(v[f][sel].reshape(-1,3)/4.,seed,2)).reshape(-1,3,1))
                store.append((v[f][sel],cn[sel],x/MEAN[la],la))
            if store is near: col=[v[f]]
        for p,n,c,la in near: b.tri(p,n,None,la,np.clip(c,0,1.))
        with b.far():
            for p,n,c,la in far: b.tri(p,n,None,la,np.clip(c,0,1.))
        K.LEAF[like]=K.LEAF.get(like,('broad','3c5426','8c9a48'));G=[(lo,hi) for lo,hi in []];grow(b,like,G,[],col,seed,wy)
    bad,Yp=verify(s,np.concatenate(col));e=Yp[-1]
    r=e+norm(np.array([1.,0,.3]))*1.5
    for k in range(7): b.rock((r[0]+.05*sin(k*3),e[1]+.10+.20*k,r[2]+.05*cos(k*5)),(.42-.045*k,.13,.38-.04*k),'crag','9a948a',1,.16,.4,5) # somebody has been here and left a cairn
    with b.collide(False): b.cyl((r[0]-.6,e[1]-.1,r[2]+.4),(r[0]-.5,e[1]+2.3,r[2]+.45),.035,.03,'boards','8a7050',6);b.poly([(r[0]-.5,e[1]+2.2,r[2]+.45),(r[0]-.5,e[1]+1.75,r[2]+.45),(r[0]+.5,e[1]+1.8,r[2]+.75),(r[0]+.45,e[1]+2.12,r[2]+.7)],[(0,1,2,3),(3,2,1,0)],'fabric','a83c2c') if hasattr(b,'poly') else None
    foot=Yp[0].copy();f=foot[[0,2]]/max(1e-6,np.hypot(*foot[[0,2]]));b.mark('foot',(foot[0]+f[0]*2.6,0.,foot[2]+f[1]*2.6));b.mark('sign',e);b.mark('ledge',e)
    for p in Yp: b.mark('step',p)
    b.col=col;print(name,seed,'steps',len(Yp),'to %.0f m'%e[1],'bad',bad[:8],len(bad),flush=True)
    return b,bad
if __name__=='__main__':
    for n in [x for x in args if x in NAMES] or NAMES:
        t0=time.time();best=None
        for k in range(1 if 'once' in args else 12):
            try: b,bad=make(n,NAMES.index(n)*11+5+k*131,'quick' in args)
            except SystemExit as e: print(n,'again:',e);continue
            if best is None or len(bad)<len(best[1]): best=(b,bad)
            if not bad: break
        b,bad=best;b.save('vi_'+n,0 if 'quick' in args else 13.,7);print(n,'saved, %d steps to look at, %.0f s'%(len(bad),time.time()-t0),flush=True)
