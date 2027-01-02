"""The towns grown up. Round the street and square that towns.gd lays (plan) come the quarters: streets in rings and spokes that give way to the lie of the land, houses shoulder to shoulder along them, yards and trees behind,
squares, one great building of each people, and a wall with its gates round the chief town of every country. Run after precincts.py and tombs.py:  python tools/cities.py [names]   (needs GODOT)
Output: game/world/cities.json, rows as those of precincts.json, with pool 4; `walks` for the people; `nof` the fields that have been built over. Read by scripts/surrounds.gd, towns.gd, ways.gd, land.gd."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
from surrounds import *
import importlib.util
sp=importlib.util.spec_from_file_location('bnd',HERE+'/bounds.py');bnd=importlib.util.module_from_spec(sp);sp.loader.exec_module(bnd)
SQ=192.;BO={}
def box(n): # the plan of a model: x0 x1 z0 z1 top
    if n not in BO: r=bnd.bounds(f'{GAME}/models/{n}.glb');q=r.get('mesh') or r.get('det') or next(iter(r.values()));BO[n]=(q[0],q[3],q[2],q[5],q[4])
    return BO[n]
def corners(x,z,a,b,k,g=0.): c,s=cos(a),sin(a);return np.array([(x+u*c+v*s,z-u*s+v*c) for u,v in((b[0]*k-g,b[2]*k-g),(b[1]*k+g,b[2]*k-g),(b[1]*k+g,b[3]*k+g),(b[0]*k-g,b[3]*k+g))])
def meet(P,Q): # two turned rectangles
    for R in(P,Q):
        for i in(0,1):
            e=R[i+1]-R[i];n=np.array((e[1],-e[0]));p,q=P@n,Q@n
            if p.max()<=q.min() or q.max()<=p.min(): return False
    return True
class City:
    def __init__(s,t,z,zone,H,at,roads,names,other):
        s.t,s.z,s.way=t,z,t['way'];s.r=random.Random(t['i']*131+9);s.names=names;s.main=bool(t['main']);s.at=at;s.X,s.Z=t['x'],t['q'];s.roads=roads;s.zone=zone;s.cells=collections.defaultdict(list);s.P=[];s.G=[];s.ST=[];s.near=collections.defaultdict(list);s.disc=[];s.keep=[];s.level=[];s.walks=[];s.other=other
        a=t['a'];s.al=np.array((sin(a),cos(a)));s.ac=np.array((cos(a),-sin(a)));R=t['r'];s.R=R
        s.old=[corners(*(np.array((s.X,s.Z))),a,(-60 if s.main else -42,60 if s.main else 42,-R-3,R+3),1.)]
        s.bound()
    def u(s,a,b): return s.r.uniform(a,b)
    def pol(s,th,d): return s.X+d*sin(th),s.Z+d*cos(th)
    def bound(s): # how far the houses go, this way and that
        n=72;s.rb=np.zeros(n);top=430. if s.main else s.R+96.;ph=[s.u(0,6.28) for _ in range(3)]
        for i in range(n):
            th=i*2*pi/n;want=top*(1+.11*sin(2*th+ph[0])+.08*sin(3*th+ph[1])+.05*sin(5*th+ph[2]));d=s.R+14;h0=s.t['y'];bad=0
            while d<want:
                x,z=s.pol(th,d);h=s.at(x,z);g=abs(s.at(*s.pol(th,d+14))-s.at(*s.pol(th,d-14)))/28
                if h<2.4 or g>.42 or abs(h-h0)>(95 if s.main else 40): bad+=1
                elif any(math.hypot(x-o[0],z-o[1])<o[2]+20 for o in s.other): bad=9
                else: bad=max(bad-1,0)
                if bad>3: d-=40;break
                d+=8
            s.rb[i]=max(d,s.R+14)
        k=np.array([1,2,3,2,1.]);k/=k.sum();p=np.r_[s.rb[-4:],s.rb,s.rb[:4]];p=np.minimum(p,np.convolve(np.pad(p,2,'edge'),k,'valid')+12);s.rb=np.convolve(np.pad(p,2,'edge'),k,'valid')[4:-4]
    def edge(s,th): f=(th/(2*pi)%1)*72;i=int(f);return s.rb[i%72]*(1-f+i)+s.rb[(i+1)%72]*(f-i)
    def inside(s,x,z,m=0.): d=math.hypot(x-s.X,z-s.Z);return d<s.edge(math.atan2(x-s.X,z-s.Z))-m
    # ---- streets
    def street(s,pts,w,name=''): # w: half its width. Cut where the land is too steep or wet, or where it would run along another
        L=[];run=[]
        for q in pts:
            h=s.at(*q);ok=h>1.6 and not any(math.hypot(q[0]-o[0],q[1]-o[1])<o[2] for o in s.other)
            if run and ok: d=math.hypot(q[0]-run[-1][0],q[1]-run[-1][1]);ok=abs(h-s.at(*run[-1]))<.30*max(d,1)
            if ok: run.append(q)
            else: L.append(run);run=[]
        L.append(run);got=False
        for p in L:
            if len(p)<3 or sum(math.dist(a,b) for a,b in zip(p[:-1],p[1:]))<34: continue
            i=len(s.ST);s.ST.append((p,w));got=True
            for a,b in zip(p[:-1],p[1:]):
                n=max(int(math.dist(a,b)/3),1)
                for k in range(n+1): x=a[0]+(b[0]-a[0])*k/n;z=a[1]+(b[1]-a[1])*k/n;s.near[(int(x//12),int(z//12))].append((x,z,w,i))
        return got
    def off(s,x,z,r=24.,skip=-1): # metres to the edge of the nearest street
        b=r;c=int(x//12),int(z//12);m=int(r//12)+1
        for i in range(-m,m+1):
            for j in range(-m,m+1):
                for q in s.near.get((c[0]+i,c[1]+j),()):
                    if q[3]!=skip: b=min(b,math.hypot(q[0]-x,q[1]-z)-q[2])
        return b
    def free(s,C,gap=0.,way=.5): # may this stand here?
        for o in s.old:
            if meet(C,o): return False
        m=C.mean(0);rr=np.hypot(*(C-m).T).max()
        if any(math.hypot(m[0]-d[0],m[1]-d[1])<d[2]+rr*.72 for d in s.disc) or any(math.hypot(m[0]-d[0],m[1]-d[1])<d[2]+rr*.72 for d in s.keep): return False
        e=C-m;P=[(m[0]+e[i,0]*(1-f)+e[(i+1)%4,0]*f,m[1]+e[i,1]*(1-f)+e[(i+1)%4,1]*f) for i in range(4) for f in np.linspace(0,1,max(int(np.hypot(*(e[(i+1)%4]-e[i]))/3)+1,2),endpoint=False)]
        if any(s.off(x,z,6.)<way for x,z in P): return False
        if rr>9 and any(s.off(m[0]+(x-m[0])*.5,m[1]+(z-m[1])*.5,6.)<way for x,z in P): return False
        c0=np.floor(C.min(0)/24).astype(int);c1=np.floor(C.max(0)/24).astype(int);seen=set()
        for i in range(c0[0],c1[0]+1):
            for j in range(c0[1],c1[1]+1):
                for k in s.cells.get((i,j),()):
                    if k not in seen:
                        seen.add(k)
                        if meet(C,s.P[k][8]): return False
        return True
    def put(s,m,x,z,a,k=1.,gap=.15,sunk=.1,slope=3.2,way=.5,force=False,h=None,lean=0.):
        if m not in s.names: return False
        b=box(m);C=corners(x,z,a,b,k,gap)
        if not force and not s.free(C,way=way): return False
        H=[s.at(*c) for c in C]+[s.at(x,z)]
        if min(H)<1.3 or max(H)-min(H)>slope: return False
        i=len(s.P);s.P.append([m,x,z,a,k,sunk,lean,max(b[1]-b[0],b[3]-b[2])*k*.5,C,h]);c0=np.floor(C.min(0)/24).astype(int);c1=np.floor(C.max(0)/24).astype(int)
        for u in range(c0[0],c1[0]+1):
            for v in range(c0[1],c1[1]+1): s.cells[(u,v)].append(i)
        return True
    def plan(s):
        t=s.t;R=s.R;X,Z=s.X,s.Z;big=s.main;k0=R+12
        # the roads that come in already stand for streets
        for run in s.roads:
            for a,b in zip(run[:-1],run[1:]):
                n=max(int(math.dist(a[:2],b[:2])/3),1)
                for k in range(n+1): s.near[(int((a[0]+(b[0]-a[0])*k/n)//12),int((a[1]+(b[1]-a[1])*k/n)//12))].append((a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n,3.1,-7))
        ways_=[math.atan2(q[0]-X,q[1]-Z) for run in s.roads for q in run if abs(math.hypot(q[0]-X,q[1]-Z)-R-60)<9]
        fr=(0.,.22,.46,.74) if big else (.0,);wob=[s.u(0,6.28) for _ in range(6)];P=lambda th,f: (lambda e: s.pol(th,(k0+(e-k0)*f)*(1+.022*sin(3*th+wob[0]+f*5)+.016*sin(7*th+wob[1]))))(s.edge(th))
        # the great square and the great building: on the best ground near the middle of it all
        mk=f'cy_{s.way}_mark';s.seat=None
        if big and mk in s.names:
            b=box(mk);rm=max(b[1]-b[0],b[3]-b[2])*.5;best=None
            for _ in range(500):
                th=s.u(0,6.28);d=s.u(R+rm+22,max(s.edge(th)-rm-16,R+rm+23));x,z=s.pol(th,d);H=[s.at(x+rm*e*sin(a),z+rm*e*cos(a)) for e in(.5,1.) for a in np.arange(8)*pi/4]+[s.at(x,z)]
                if min(H)<3 or not s.inside(x,z,rm+8) or min((math.hypot(q[0]-x,q[1]-z) for run in s.roads for q in run),default=999)<rm+8 or any(math.hypot(x-o[0],z-o[1])<o[2]+rm for o in s.other): continue
                v=max(H)-min(H)-.22*(np.mean(H)-t['y'])+.018*abs(d-R-rm-60)
                if best is None or v<best[0]: best=(v,th,d,x,z,float(np.median(H)),max(H)-min(H))
            if best:
                _,th,d,x,z,h,dh=best;a=th+pi;f=b[3]+17;qx,qz=x+f*sin(a),z+f*cos(a);s.seat=(x,z,a,h);s.level.append([x,h,z,rm*.92+3]);s.disc.append([qx,qz,17.]);s.put(mk,x,z,a,1.,.5,.1,99,force=True,h=h);s.square(qx,qz,17.,h)
                g=[(qx+(X+(R+12)*sin(th)-qx)*e,qz+(Z+(R+12)*cos(th)-qz)*e) for e in np.linspace(.0,1,8)];s.street(g,4.2)
        if big: # two lanes along the flanks of the old town, and the ways through to them
            e=math.sqrt(R*R-80*80)
            for sd in(1,-1):
                q=lambda l,c: (X+s.al[0]*l+s.ac[0]*c*sd,Z+s.al[1]*l+s.ac[1]*c*sd);s.street([q(l,80) for l in np.linspace(-e-8,e+8,14)],2.5)
        for k,f in enumerate(fr): # the rings
            n=int(2*pi*(k0+(s.rb.mean()-k0)*f)/11);ring=[P(i*2*pi/n,f) for i in range(n)];ring.append(ring[0]);gone=[i for i,q in enumerate(ring) if any(math.hypot(q[0]-o[0],q[1]-o[2])<o[3]+9 for o in s.level) or s.edge(math.atan2(q[0]-X,q[1]-Z))<k0+40+f*120]
            r_=[];i0=(gone[-1]+1)%n if gone else 0
            for i in range(n+1):
                j=(i0+i)%n
                if j in gone: r_ and s.street(r_,2.9 if k else 3.3);r_=[]
                else: r_.append(ring[j])
            r_ and s.street(r_,2.9 if k else 3.3);s.walks.append(k)
        m=9 if big else 5;base=s.u(0,6.28)
        for i in range(m): # the spokes, the outer ones between the inner
            th=base+(i+s.u(-.16,.16))*2*pi/m
            if any(abs((th-w+pi)%(2*pi)-pi)<.24 for w in ways_): continue
            b_=s.u(-.10,.10);s.street([P(th+b_*f,f) for f in np.linspace(0,1.04 if i%3==0 else .97,max(int((s.edge(th)-k0)/11),4))],2.6)
        if big:
            for i in range(m*2):
                th=base+(i+.5+s.u(-.16,.16))*pi/m;f0,f1=(fr[1],fr[2]) if i%4==0 else (fr[2],fr[3]) if i%4==1 else (fr[3],.98) if i%4==2 else (fr[0],fr[1])
                if any(abs((th-w+pi)%(2*pi)-pi)<.12 for w in ways_): continue
                s.street([P(th,f) for f in np.linspace(f0,f1,8)],2.2)
            for _ in range(60): # lesser squares where two streets meet
                if len(s.disc)>5: break
                p,w=s.r.choice(s.ST);x,z=s.r.choice(p);r=s.u(10,14)
                if s.inside(x,z,40) and math.hypot(x-X,z-Z)>R+60 and all(math.hypot(x-d[0],z-d[1])>105 for d in s.disc) and max(s.at(x+r*sin(a),z+r*cos(a)) for a in np.arange(8)*pi/4)-min(s.at(x+r*sin(a),z+r*cos(a)) for a in np.arange(8)*pi/4)<5: s.disc.append([x,z,r]);s.square(x,z,r,s.at(x,z))
            s.walls(ways_)
        s.houses();s.yards()
    def square(s,x,z,r,h):
        w=s.way;big=r>15;m=s.r.choice([q for q in(f'cy_{w}_fount','tk_statue','tk_well',f'hm_{w}_03') if q in s.names]) if not big or f'cy_{w}_fount' not in s.names else f'cy_{w}_fount'
        if not big and s.r.random()<.35: m=s.main_tree();k=1.25;s.G.append([m,x,z,s.u(0,6.28),k,.2]);m=None
        s.sqs=getattr(s,'sqs',[]);s.sqs.append((x,z,r));m and s.put(m,x,z,s.u(0,6.28),1.,.1,.06,9,force=True)
        n=6 if big else 4;a0=s.u(0,6)
        for i in range(n):
            a=a0+i*2*pi/n+s.u(-.15,.15);d=r*.72;s.stand([f'hm_{w}_04','tk_bench',f'hm_{w}_04','tk_awning','tk_cart','tk_casks'][(i+int(x))%6],x+d*sin(a),z+d*cos(a),a+pi)
        for i in range(4): a=a0+.5+i*pi/2;s.stand('wy_lamp',x+r*.94*sin(a),z+r*.94*cos(a),a+pi)
    def stand(s,m,x,z,a,k=1.): # on a square, where put() would refuse
        b=box(m);C=corners(x,z,a,b,k,.1)
        if s.off(x,z,8.)<max(b[1],b[3])*k*.8 or any(meet(C,q[8]) for q in s.P[-40:]): return
        s.put(m,x,z,a,k,.1,.12,2.5,force=True)
    def main_tree(s): return s.r.choice(s.zone['trees'])
    def walls(s,ways_): # along the edge, with a gate for every street that goes through, and towers
        w=s.way;W,T,G=f'cy_{w}_wall',f'cy_{w}_tower',f'cy_{w}_gate'
        if W not in s.names: return
        per=0;th=0.;pts=[];ln=box(W)[1]-box(W)[0]-.8
        while th<2*pi: d=s.edge(th)+9;pts.append((th,*s.pol(th,d)));th+=ln/d/1.03
        n=len(pts);s.gates=0;last=-9
        for i in range(n):
            (t0,x0,z0),(t1,x1,z1)=pts[i],pts[(i+1)%n];x,z=(x0+x1)/2,(z0+z1)/2;L=math.hypot(x1-x0,z1-z0);a=math.atan2(x1-x0,z1-z0)-pi/2;out=math.atan2(x-s.X,z-s.Z);a=a if cos(a-out)>0 else a+pi
            if s.at(x,z)<1.5 or any(math.hypot(x-o[0],z-o[1])<o[2] for o in s.other) or s.edge(out)<s.R+50: last=-9;continue
            o=min(s.off(x+(x1-x0)*e,z+(z1-z0)*e,20.) for e in(-.36,-.18,0,.18,.36))
            if o<1.2: # somebody goes through here
                q=min((q for c in((i_,j_) for i_ in range(-3,4) for j_ in range(-3,4)) for q in s.near.get((int(x//12)+c[0],int(z//12)+c[1]),())),key=lambda q: math.hypot(q[0]-x,q[1]-z));road=q[3]==-7
                if road and G in s.names and s.put(G,q[0],q[1],a,1.,0,.6,14,force=True): s.gates+=1
                elif not road and G in s.names: s.put(G,q[0],q[1],a,.72,0,.6,12,force=True)
                k_=1. if road else .7;[s.keep.append([q[0]+e*sin(a),q[1]+e*cos(a),13*k_]) for e in (-16*k_,16*k_,34*k_)];last=i;continue
            s.put(W,x,z,a,(L+.5)/ln if .7<(L+.5)/ln<1.3 else 1.,0,1.2,16,force=True)
            if (i%4==0 or last==i-1) and T in s.names: s.put(T,x0,z0,out,1.,0,1.2,16,force=True)
    def houses(s):
        w=s.way;A=[q for q in(f'hs_{w}_a',f'hs_{w}_b',f'hs_{w}_c',f'hs_{w}_e') if q in s.names];tall=[q for q in(f'cy_{w}_ta',f'cy_{w}_tb',f'cy_{w}_tc') if q in s.names];plain=[q for q in(f'hm_{w}_00',f'hm_{w}_01',f'hs_{w}_c',f'hs_{w}_e') if q in s.names];odd=[q for q in(f'hs_{w}_d','tk_forge',f'hm_{w}_02',f'cy_{w}_market') if q in s.names];quarter={}
        runs=[(p,wd,i) for i,(p,wd) in enumerate(s.ST)]+[([(q[0],q[1]) for q in run],3.1,-7) for run in s.roads];runs.sort(key=lambda q: -q[1]);nodd=collections.Counter()
        for p,wd,i in runs:
            for sd in(1,-1):
                d=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(p[:-1],p[1:])])];p_=np.array(p);at=lambda l: np.array((np.interp(l,d,p_[:,0]),np.interp(l,d,p_[:,1])));l=s.u(0,4);prev=''
                while l<d[-1]-3:
                    c=at(l);r=math.hypot(c[0]-s.X,c[1]-s.Z);e=s.edge(math.atan2(c[0]-s.X,c[1]-s.Z));f=(r-s.R)/max(e-s.R,20.)
                    if f>1.55 or (r<s.R+5 and abs((c-(s.X,s.Z))@s.ac)<60) or (i==-7 and f>1.5): l+=7;continue
                    rich=f<.45;q=s.r.random();L=A if q<(.75 if rich else .45) else plain
                    if s.main and tall and q<(.62 if f<.35 else .34 if f<.72 else .07): L=tall
                    if f<1 and s.r.random()<.045: L=odd
                    m=s.r.choice(L or plain);m=m if m!=prev or s.r.random()<.25 else s.r.choice(A)
                    if L is odd:
                        if nodd[m]>=(3 if s.main else 1): m=s.r.choice(A)
                    b=box(m);k=s.u(.95,1.08);W_=(b[1]-b[0])*k;g=s.u(.1,1.) if f<.5 else s.u(.6,3.5) if f<.95 else s.u(5,16)
                    c=at(l+W_/2);c2=at(min(l+W_/2+1.5,d[-1]))-at(max(l+W_/2-1.5,0));n=np.hypot(*c2)
                    if n<.01: l+=3;continue
                    c2/=n;no=np.array((c2[1],-c2[0]))*sd;a=math.atan2(-no[0],-no[1]);back=wd+1.1+(0 if f<.6 else s.u(0,1.6))+b[3]*k;x,z=c+no*back-np.array((cos(a),-sin(a)))*(b[0]+b[1])*.5*k
                    if s.put(m,x,z,a+(0 if f<.6 else s.u(-.05,.05)),k,.12,.14,5. if s.main else 3.4): l+=W_+g;prev=m;L is odd and nodd.update([m])
                    else: l+=2.2
        # a second row in the middle of the blocks, looking the way of the nearest street
        for _ in range(4200 if s.main else 300):
            th=s.u(0,6.28);e=s.edge(th);f=math.sqrt(s.u(0,1));x,z=s.pol(th,s.R*.82+(e-s.R*.82-8)*f)
            if s.r.random()<f*.55: continue
            c=int(x//12),int(z//12);b_=None
            for i in range(-3,4):
                for j in range(-3,4):
                    for q in s.near.get((c[0]+i,c[1]+j),()):
                        d=math.hypot(q[0]-x,q[1]-z)
                        if b_ is None or d<b_[0]: b_=(d,q)
            if b_ is None or not 15<b_[0]<36: continue
            s.put(s.r.choice(A+A+plain),x,z,math.atan2(b_[1][0]-x,b_[1][1]-z)+s.r.choice((0,0,pi/2,-pi/2))+s.u(-.08,.08),s.u(.9,1.05),.5,.14,4.6 if s.main else 3.2,way=3.)
        # lamps down the streets
        for p,wd in s.ST:
            d=0
            for j in range(1,len(p)-1):
                d+=math.dist(p[j],p[j-1])
                if d>19: d=0;v=np.array(p[j+1])-np.array(p[j-1]);v/=np.hypot(*v)+1e-6;sg=1 if j&1 else -1;x,z=np.array(p[j])+np.array((v[1],-v[0]))*sg*(wd+.25);s.put('wy_lamp',x,z,math.atan2(-v[1]*sg,v[0]*sg),.92,.05,.05,2.5,way=-.9)
    def yards(s): # behind the houses, and by their walls, what people leave about; and trees
        Y=["tk_cart","tk_loaded","tk_stack","tk_casks","tk_logs","tk_rack","tk_plot","tk_trough","tk_awning","tk_bench","tk_sacks","tk_coop","tk_plot","tk_plot",f'hm_{s.way}_04',f'cy_{s.way}_shed'];Y=[y for y in Y if y in s.names];n=(1350 if s.main else 190);k=0
        for _ in range(n*3):
            if k>n*.8: break
            th=s.u(0,6.28);e=s.edge(th);x,z=s.pol(th,(s.R*.8)+(e-s.R*.8-4)*math.sqrt(s.u(.02,1)));o=s.off(x,z,20.);q=s.r.random()
            if o<1: continue
            if q<.46 and o>3: 
                m=s.main_tree();kk=s.u(.6,1.15);C=corners(x,z,0,(-2.1,2.1,-2.1,2.1),1.)
                if s.free(C,way=1.) and s.at(x,z)>1.5: i=len(s.P);s.G.append([m,x,z,s.u(0,6.28),kk,.2]);s.P.append([None,x,z,0,1,0,0,2,C,None]);[s.cells[(u,v)].append(i) for u in range(int((x-3)//24),int((x+3)//24)+1) for v in range(int((z-3)//24),int((z+3)//24)+1)];k+=1
            elif s.put(s.r.choice(Y),x,z,round(s.u(0,4))*pi/2+s.u(-.3,.3),s.u(.92,1.06),.3,.12,1.6,way=.6): k+=1
def bake():
    only=[a for a in sys.argv[1:] if not a.startswith('-')];W=lambda n: json.load(open(f'{GAME}/world/{n}.json',encoding='utf8'));L=W('land');T=W('ways')['towns'];f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);R=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4).astype(float)
    names={os.path.basename(p)[:-4] for p in __import__('glob').glob(GAME+'/models/*.glb')};out=[]
    V=W('vistas');V=V if isinstance(V,list) else V['at'];F=np.array([[q[2],q[3],46] for k in('finds','finds2','stairs') for q in W(k)]+[[q[1],q[2],130] for q in W('climbs')]+[[q[2],q[3],q[6]+120] for q in W('greats')['at']]+[[q[1],q[2],q[4]+12] for q in W('seats')]+[[q[1],q[2],44*float(q[5])+10] for q in V]+[[t['org'][0],t['org'][2],40] for t in W('tombs')]+[[q['org'][0],q['org'][2],70] for q in W('caves') if 'wide' in q],float)
    J=[];A=[];N=72;C=16.
    for i,t in enumerate(T):
        t['i']=i
        if only and t['n'] not in only or not t['main'] and '--all' not in sys.argv: continue
        g=(np.arange(N)-N/2+.5)*C;gx,gz=np.meshgrid(t['x']+g,t['q']+g);A.append(np.stack([gx.ravel(),gz.ravel()],1));J.append(t)
    al=np.concatenate(A);H=ask(al[:,0],al[:,1],C).reshape(len(J),N,N)
    for t,h in zip(J,H):
        X,Z=t['x'],t['q'];g=(np.arange(N)-N/2+.5)*C;dd=np.hypot(*np.meshgrid(g,g));raw=h.copy();h=h*1.
        # the land as it will be: the old town on its one level, and softened under the new
        near=R[(np.abs(R[:,0]-X)<700)&(np.abs(R[:,2]-Z)<700)]
        k=np.exp(-.5*(np.arange(-3,4)*C/22.)**2);k/=k.sum()
        for _ in range(2): h=np.apply_along_axis(lambda v: np.convolve(np.pad(v,3,'edge'),k,'valid'),0,h);h=np.apply_along_axis(lambda v: np.convolve(np.pad(v,3,'edge'),k,'valid'),1,h)
        e=np.clip((t['r']+64-dd)/58,0,1);e=e*e*(3-2*e);h=h*(1-e)+t['y']*e
        ii=np.flatnonzero((np.abs(R[:,0]-X)<640)&(np.abs(R[:,2]-Z)<640));runs=[];cur=[]
        for a in ii: # the roads about, run by run
            if cur and (a!=cur[-1]+1 or R[cur[-1],3]==0): runs.append(cur);cur=[]
            cur.append(a)
        cur and runs.append(cur);runs=[[(R[a,0],R[a,2],R[a,1],R[a,3]) for a in q] for q in runs if len(q)>1]
        for q in runs: # and the land leans to them
            for x,z,y,w in q:
                if w<0: continue
                u=(x-X)/C+N/2-.5;v=(z-Z)/C+N/2-.5
                for i_ in range(int(u)-1,int(u)+3):
                    for j_ in range(int(v)-1,int(v)+3):
                        if 0<=i_<N and 0<=j_<N: m=max(0,1-math.hypot(i_-u,j_-v)/2.2)*.8;h[j_,i_]=h[j_,i_]*(1-m)+y*m
        def at(x,z,h=h): u=min(max((x-X)/C+N/2-.5,0),N-1.01);v=min(max((z-Z)/C+N/2-.5,0),N-1.01);i,j=int(u),int(v);f,g_=u-i,v-j;return (h[j,i]*(1-f)+h[j,i+1]*f)*(1-g_)+(h[j+1,i]*(1-f)+h[j+1,i+1]*f)*g_
        oth=[tuple(q) for q in F[np.hypot(F[:,0]-X,F[:,1]-Z)<700+F[:,2]]]+[(q['x'],q['q'],q['r']+20) for q in T if q is not t and math.hypot(q['x']-X,q['q']-Z)<900]
        s=City(t,t['z'],L['zones'][t['z']],h,at,[[(q[0],q[1]) for q in r_] for r_ in runs],names,oth);s.plan()
        rn=lambda v,n=1: round(float(v),n);sq=collections.defaultdict(list)
        for q in s.P:
            if q[0]: sq[(int(q[1]//SQ),int(q[2]//SQ))].append([q[0],rn(q[1],2),rn(q[2],2),rn(q[3]%(2*pi),3),rn(q[4],3),rn(q[5],2),rn(q[6],3),rn(q[7],1)]+([rn(q[9],2)] if q[9] is not None else []))
        tr=[]
        for p,w in s.ST: v=[[rn(a[0]),rn(at(*a)-.02,2),rn(a[1]),w] for a in p];v[-1][3]=0;tr.append(v)
        nof=[k for k,q in enumerate(t['f']) if any(s.inside((q[0]*(1-e)+q[3]*e),(q[1]*(1-e)+q[4]*e),-16) for e in(0,.5,1))]
        clear=[[rn(X),0,rn(Z),rn(s.rb.min()*.97)]]+[[rn(v) for v in(*s.pol(j*2*pi/24,s.rb[j*3]*.62),)] for j in range(24)];clear=[clear[0]]+[[c[0],0,c[1],rn(s.rb[j*3]*.40)] for j,c in enumerate(clear[1:])]
        walks=[]
        for p,w in s.ST: # closed loops for those who are out: up one side of a street and down the other
            d=sum(math.dist(a,b) for a,b in zip(p[:-1],p[1:]))
            if d>90 and True: walks.append([[rn(a[0]),rn(a[1])] for a in (p if d<420 else p[:max(int(len(p)*420/d),3)])])
        walks.sort(key=lambda p: min(math.hypot(a[0]-X,a[1]-Z) for a in p))
        out.append(dict(i=t['i'],x=X,z=Z,r=rn(s.rb.max()+40),paint=rn(s.rb.mean()),rb=[rn(v) for v in s.rb[::2]],track=tr,swell=[],level=[[rn(q[0]),rn(q[1],2),rn(q[2]),rn(q[3])] for q in s.level],disc=[[rn(q[0]),rn(at(q[0],q[1]) if not s.seat or i_ else s.seat[3],2),rn(q[1]),rn(q[2])] for i_,q in enumerate(s.disc)],clear=clear,walks=walks[:34],nof=nof,parts=[dict(x=c[0]*SQ+SQ/2,z=c[1]*SQ+SQ/2,put=v) for c,v in sq.items()],grow=[[q[0],rn(q[1]),rn(q[2]),rn(q[3],2),rn(q[4],2),q[5]] for q in s.G]))
        c=collections.Counter(q[0] for q in s.P if q[0]);hs=sum(v for k_,v in c.items() if k_[:3] in('hs_','hm_') and k_[-1]!='4' or k_[-3:] in('_ta','_tb','_tc'));print('%-16s %-18s %4d houses, %5d things in %2d squares (most %3d, %2d kinds), %3d trees, %4d m of street, out to %d..%d m, %d gates, %d squares, %d fields gone%s'%(t['n'],L['zones'][t['z']]['name'],hs,len(s.P),len(sq),max(map(len,sq.values())),max(len({e[0] for e in v}) for v in sq.values()),len(s.G),sum(sum(math.dist(a,b) for a,b in zip(p[:-1],p[1:])) for p,w in s.ST),s.rb.min(),s.rb.max(),getattr(s,'gates',0),len(s.disc),len(nof),'' if s.seat or not t['main'] else ', NO SEAT'),flush=True)
    # the pieces go apart as plain numbers, or reading them would take the game a good while
    nm=sorted({e[0] for q in out for p in q['parts'] for e in p['put']});ix={n:i for i,n in enumerate(nm)};B=[]
    for q in out:
        ps=[]
        for p in q['parts']: ps.append([p['x'],p['z'],len(B),len(p['put'])]);B+=[[ix[e[0]],*e[1:8],e[8] if len(e)>8 else -9999] for e in p['put']]
        q['parts']=ps
    open(GAME+'/world/cities.bin','wb').write(np.array(B,'<f4').tobytes());json.dump(dict(names=nm,towns=out),open(GAME+'/world/cities.json','w',encoding='utf8'),separators=(',',':'));print(len(out),'towns,',len(B),'pieces,',os.path.getsize(GAME+'/world/cities.json')//1024,'+',os.path.getsize(GAME+'/world/cities.bin')//1024,'kB')
if __name__=='__main__':
    bake();print('now let the game say how high it all stands: rides.sh citysit')
