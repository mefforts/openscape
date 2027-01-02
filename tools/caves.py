"""Caves one walks into from the open: carved as one continuous volume, joined to the hillside without a seam.
   caves.py [names] [--quick]      in Blender's python (numpy): blender -b --factory-startup --python-exit-code 1 --python caves.py -- way slot …
Output: game/world/caves/NAME.bin (chunks: corners, normals, colours, triangles) and game/world/caves.json (holes in the land, ways, lamps, water, pieces).

A cave is a field that is negative where there is air. The rooms and passages are smooth shapes joined softly; layered, blocky rock is pushed into them; a floor is cut level;
stalactites stand in it. Above the land is air as well, except inside the heap of rock round each mouth, so the surface between the two kinds of air and the rock is one surface,
and only what lies inside or close to a mouth is kept. caves.gd takes the land away in the circles named here (`holes`), and nowhere else.
Colours: red = how much daylight gets there, green = floor, blue = what glows or grows there, alpha = how open the spot is."""
import sys,os,json,zlib,struct,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
OUT=os.path.join(GAME,'world','caves');os.makedirs(OUT,exist_ok=True)
H_=.5 # how fine the rock is carved, metres
BR=24 # cells to a block that is looked at together
CH=32. # metres to a chunk that is drawn together

# ---------------------------------------------------------------- noise
_r=np.random.default_rng(77);G=32;NG=_r.uniform(-1,1,(G,G,G)).astype('f4');RG=_r.uniform(0,1,(G,G,G,4)).astype('f4')
def vn(x,y,z): # smooth noise, -1..1, repeats every 32
    xi,yi,zi=np.floor(x),np.floor(y),np.floor(z);fx,fy,fz=x-xi,y-yi,z-zi;fx,fy,fz=[f*f*(3-2*f) for f in(fx,fy,fz)];a,b,c=[q.astype('i4')&31 for q in(xi,yi,zi)];a1,b1,c1=(a+1)&31,(b+1)&31,(c+1)&31
    q=lambda u,v:NG[u,v,c]*(1-fz)+NG[u,v,c1]*fz
    return ((q(a,b)*(1-fy)+q(a,b1)*fy)*(1-fx)+(q(a1,b)*(1-fy)+q(a1,b1)*fy)*fx)*1.5
def fbm(x,y,z,n=3):
    s=0;a=1.;t=0
    for i in range(n): s=s+a*vn(x+i*7.3,y+i*3.1,z+i*5.7);t+=a;a*=.5;x,y,z=x*2.03,y*2.03,z*2.03
    return s/t
def blocks(x,y,z): # rock that breaks along flat faces: each lump of space has a face of its own, standing out by its own amount
    bx,by,bz=np.floor(x-.5),np.floor(y-.5),np.floor(z-.5);best=np.full(x.shape,9.,'f4');out=np.zeros(x.shape,'f4')
    for i in range(8):
        cx,cy,cz=bx+(i&1),by+((i>>1)&1),bz+((i>>2)&1);r=RG[cx.astype('i4')&31,cy.astype('i4')&31,cz.astype('i4')&31];dx,dy,dz=x-cx-.5-(r[...,0]-.5)*.8,y-cy-.5-(r[...,1]-.5)*.8,z-cz-.5-(r[...,2]-.5)*.8
        d=dx*dx+dy*dy+dz*dz;m=d<best;best=np.where(m,d,best);a=r[...,3]*6.283;e=(r[...,0]-.5)*1.4;out=np.where(m,(r[...,1]-.5)*1.3+(dx*np.cos(a)+dz*np.sin(a))*.9+dy*e,out)
    return out
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)

# ---------------------------------------------------------------- the land above
_h={}
def isle(k):
    if k not in _h: _h[k]=np.frombuffer(zlib.decompress(open(f'{GAME}/world/height{"2" if k else ""}.bin','rb').read()),'<f4').reshape(N,N)
    return _h[k]
def ground(C,x,z): # as World.height
    if 'hat' in C: return C['hat'](x,z)
    h=isle(C['isle']);X0=-2048.+(X2 if C['isle'] else 0);u=np.clip((x-X0)*.5-.5,0,N-1.01);v=np.clip((z+2048.)*.5-.5,0,N-1.01);i=u.astype('i4');j=v.astype('i4');f=u-i;g=v-j
    return (h[j,i]*(1-f)+h[j,i+1]*f)*(1-g)+(h[j+1,i]*(1-f)+h[j+1,i+1]*f)*g

# ---------------------------------------------------------------- shapes
def curve(P): # the way through a passage: [x, floor, z, half width, height] made smooth and cut into short pieces
    P=np.array(P,'f8');n=len(P);o=[]
    for i in range(n-1):
        p0,p1,p2,p3=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)];m=max(int(np.linalg.norm((p2-p1)[:3])/7.),1)
        for t in np.arange(m)/m: o.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
    o.append(P[-1]);o=np.array(o);o[:,3]=np.maximum(o[:,3],1.4);o[:,4]=np.maximum(o[:,4],2.6);return o
class Cave:
    def __init__(s,C):
        s.C=C;s.seg=[];s.ways=[]
        for w in C.get('ways',[]):
            c=curve(w);s.ways.append(c);l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c[:,:3],axis=0),axis=1))]
            for a,b,la in zip(c[:-1],c[1:],l): s.seg.append((a,b,la))
        s.rooms=C.get('rooms',[]);s.shafts=C.get('shafts',[]);s.pools=C.get('pools',[]);s.spikes=[];s.heap=[];s.A=C.get('rough',1.);s.terr=C.get('terrace',0.)
        for m in C.get('mouths',[]): s._heap(m)
    def _heap(s,m): # the rock that frames a mouth: two jambs, a lintel and what has come down. m: x, floor, z, the way one goes in (degrees, 0 = +z), half width, height, how big the heap is
        x,y,z,a,w,h,g=m;a=np.radians(a);f=np.array([np.sin(a),np.cos(a)]);r=np.array([f[1],-f[0]]);R=np.random.default_rng(int(abs(x*13+z*7)))
        def put(u,v,t,sx,sy,sz,lean):
            p=np.array([x,z])+r*u+f*v
            if 'hat' in s.C and t>h: t=min(t,float(ground(s.C,p[0],p[1]))-y+sy*.30) # what lies over the door lies on the hill
            s.heap.append((p[0],y+t,p[1],sx,sy,sz,a+lean,R.uniform(-.16,.16)))
        for e in(-1,1): put(e*(w+1.7*g),1.2,h*.36,1.9*g,h*.66,2.6*g,e*.2);put(e*(w+4.4*g),3.0,h*.20,2.3*g,h*.46,2.9*g,-e*.35);put(e*(w+6.8*g),5.2,h*.08,1.9*g,h*.30,2.2*g,e*.5)
        put(0,3.4,h+1.7*g,w+2.2*g,1.9*g,3.2*g,.08);put(w*.5,5.4,h+3.9*g,w*.7+1.2*g,1.6*g,2.6*g,-.25);put(-w*.7,6.2,h+3.0*g,w*.5+1.2*g,1.5*g,2.4*g,.3)
    def box(s):
        q=[];[q.extend([a[:3]-[a[3]+5,8,a[3]+5],a[:3]+[a[3]+5,a[4]+6,a[3]+5]]) for w in s.ways for a in w]
        for r in s.rooms: q+=[[r[0]-r[3]-6,r[1]-10,r[2]-r[4]-6],[r[0]+r[3]+6,r[1]+r[5]+8,r[2]+r[4]+6]]
        for r in s.shafts: q+=[[r[0]-r[2]-8,r[3]-2,r[1]-r[2]-8],[r[0]+r[2]+8,r[4]+8,r[1]+r[2]+8]]
        for r in s.heap: m=max(r[3:6])+3;q+=[[r[0]-m,r[1]-m,r[2]-m],[r[0]+m,r[1]+m,r[2]+m]]
        q=np.array(q);return q.min(0),q.max(0)
    def core(s,x,y,z,near=None): # smooth air without rock in it, and the floor below
        d=np.full(x.shape,60.,'f4');F=np.zeros(x.shape,'f4');W=np.full(x.shape,1e-9,'f4');Fp=np.zeros(x.shape,'f4');Wp=np.full(x.shape,1e-9,'f4');rib=np.full(x.shape,9.,'f4');ribs=s.C.get('ribs',0.)
        S=s.seg if near is None else near[0];Ro=s.rooms if near is None else near[1];Sh=s.shafts if near is None else near[2]
        for a,b,la in S:
            vx,vz=b[0]-a[0],b[2]-a[2];L=max(vx*vx+vz*vz,1e-6);t0=((x-a[0])*vx+(z-a[2])*vz)/L;t=np.clip(t0,0,1);l=np.hypot(x-a[0]-vx*t,z-a[2]-vz*t);f=a[1]+(b[1]-a[1])*t;w=a[3]+(b[3]-a[3])*t;h=a[4]+(b[4]-a[4])*t
            c=h*.34;e=y-f-c;up=e>0;q=np.sqrt((l/w)**2+np.where(up,e/(h-c),e/(c*1.35))**2)+1e-6;m=np.minimum(w,np.where(up,h-c,c*1.35));g=(q-1)*m
            if s.C.get('slot'): tw=(w+.7*ss(5.,1.5,y-f))*(1.-.72*ss(.14,.95,(y-f)/h))*(1+.18*vn(x*.07,y*.16,z*.07));g=np.maximum(l-tw,(y-f-h)*.6) # a cleft: wide below, a hand's breadth above
            if ribs and near is not None: al=la+t0*np.sqrt(L);o=np.hypot((al+ribs*.5)%ribs-ribs*.5,np.maximum(np.abs(t0-t)*np.sqrt(L)-.9,0)*3.);rib=np.minimum(rib,np.hypot(np.hypot((q-.90)*m,o*(1.+.0*q)),0)-(.50+.30*ss(h*1.0,0,y-f))-.05+2.5*ss(.85,.45,l/w)*ss(3.,.5,y-f))
            d=smin(d,g,2.2);k=np.exp(-np.maximum(g,-3)*.9);F+=f*k;W+=k;k=ss(1.9,.9,l/np.maximum(w,2.4))*ss(h+3,h*.5,np.abs(y-f))*np.exp(-l*.5);Fp+=f*k;Wp+=k
        for r in Ro: # x, floor, z, half sizes, height[, how much the floor climbs towards the walls]
            wob=1.+.13*vn(x*.021+r[0],y*.008,z*.021+r[2])+.07*vn(x*.06,y*.02,z*.06+9.);u=np.hypot((x-r[0])/r[3],(z-r[2])/r[4])/wob;h=r[5];c=h*.22;e=y-r[1]-c;q=np.sqrt(u*u+np.where(e>0,e/(h-c),e/(c*1.6))**2)+1e-6;g=(q-1)*min(r[3],r[4],h*.8)
            f=r[1]+(r[6]*ss(.42,1.,u) if len(r)>6 else 0.);d=smin(d,g,4.);k=np.exp(-np.maximum(g,-3)*.9);F+=f*k;W+=k
        for r in Sh: # a chimney to the open air: x, z, half width, from, to, how much wider it gets towards the bottom
            t=np.clip((y-r[3])/(r[4]-r[3]),0,1);w=r[2]*(1+(r[5] if len(r)>5 else .5)*(1-t)**1.5)*(1+.16*vn(x*.05,y*.045,z*.05+4));g=np.maximum(np.hypot(x-r[0],z-r[1])-w,np.maximum(r[3]-y,y-r[4])*.8);d=smin(d,g,3.)
        F=F/W;u=ss(0,.12,Wp);s._path=u;return d,F*(1-u)+Fp/Wp*u,rib,W # a path keeps its own level where it crosses a room
    def floor(s,x,z,F): # right after `core` for the same places
        if s.terr: F0=F;k=F+.7*vn(x*.11,2.,z*.11);st=s.terr;q=k/st;i=np.floor(q);F=st*(i+ss(.62,1.,q-i))-.1;F=F+(F0-F)*s._path # no steps where one walks
        F=F+.16*fbm(x*.16,1.5,z*.16,2)
        for p in s.pools: # x, level, z, half sizes, depth: the floor goes down under the water
            u=np.hypot((x-p[0])/p[3],(z-p[2])/p[4])/(1+.16*vn(x*.05+p[0],3.,z*.05)+.07*vn(x*.15,5.,z*.15));F=F+(np.minimum(F,p[1]-p[5])-F)*ss(1.06,.72,u)*(1-s._path)
        return F
    def rough(s,x,y,z): # how far the rock stands into the room
        C=s.C;wx=x+2.5*vn(x*.05,y*.05,z*.05);k=C.get('strata',.5);b=C.get('blocky',.6);o=.95*fbm(x*.075,y*.10,z*.075,3)
        if b: o=o+b*blocks(wx*.30,y*.42,z*.30)+b*.38*blocks(wx*.83+5,y*1.1,z*.83)
        if k: q=y*C.get('beds',.42)+1.1*vn(x*.03,y*.06,z*.03)+.05*wx*C.get('dip',.6);f=q-np.floor(q);o=o+k*(ss(0.,.16,f)*(1-ss(.72,1.,f))-.5)*(1.+.5*vn(np.floor(q)*3.7,x*.04,z*.04))
        if C.get('flutes'): o=o+C['flutes']*(np.abs(vn(x*.34,y*.05,z*.34))-.35)
        if C.get('swirl'): q=y*.33+1.9*vn(x*.045,y*.05,z*.045)+.02*x;o=C['swirl']*np.sin(q*6.283*.5)*(1+.4*vn(x*.1,y*.1,z*.1))+.35*fbm(x*.11,y*.3,z*.11,2)
        return o*s.A
    def air(s,x,y,z,near=None):
        d,F,rib,W=s.core(x,y,z,near);Fl=s.floor(x,z,F);fm=ss(.25,2.6,y-Fl);d=d-s.rough(x,y,z)*-1.*fm*ss(9.,2.,np.abs(d))
        d=np.where(W>1e-5,smax(d,Fl-y,.35),d)
        for q in (s.spikes if near is None else near[3]): # x, z, tip, root, thickness at the root, +1 up -1 down
            t=(y-q[2])/(q[3]-q[2]);r=q[4]*np.clip(t,0,1.15)**.75*(1+.18*np.sin(y*2.6+q[0])+.20*vn(x*.9,y*.35,z*.9));l=np.hypot(x-q[0]-.25*np.sin(y*.5+q[1]),z-q[1])-r;d=smax(d,-np.maximum(np.maximum(l,(-t)*abs(q[3]-q[2])*.7),(t-1.)*abs(q[3]-q[2])-1.5),.5)
        if s.C.get('ribs'): d=smax(d,-rib,.25)
        return d,F,Fl
    def outcrop(s,x,y,z):
        o=np.full(x.shape,40.,'f4')
        for q in s.heap:
            dx,dy,dz=x-q[0],y-q[1],z-q[2];c,n=np.cos(q[6]),np.sin(q[6]);u=dx*c-dz*n;v=dx*n+dz*c;u=u+dy*q[7];e=np.maximum(np.maximum(np.abs(u)-q[3]*.62,np.abs(dy)-q[4]*.72),np.abs(v)-q[5]*.62);r=(np.sqrt((u/q[3])**2+(dy/q[4])**2+(v/q[5])**2)-1)*min(q[3:6]);o=smin(o,np.maximum(e*.7,r),.7)
        return o+np.where(o<6,-.55*s.rough(x,y,z)/max(s.A,.3),0)
    def field(s,x,y,z,near=None):
        a,F,Fl=s.air(x,y,z,near);h=ground(s.C,x,z);o=s.outcrop(x,y,z) if s.heap else np.full(x.shape,40.,'f4');sky=np.maximum((h-y)*.8,-o);return np.minimum(a,sky),a,h-y,o
    def near(s,lo,hi): # what matters inside a block
        m=6.;S=[q for q in s.seg if min(q[0][0]-q[0][3],q[1][0]-q[1][3])-m<hi[0] and max(q[0][0]+q[0][3],q[1][0]+q[1][3])+m>lo[0] and min(q[0][2]-q[0][3],q[1][2]-q[1][3])-m<hi[2] and max(q[0][2]+q[0][3],q[1][2]+q[1][3])+m>lo[2]]
        R=[r for r in s.rooms if r[0]-r[3]*1.25-m<hi[0] and r[0]+r[3]*1.25+m>lo[0] and r[2]-r[4]*1.25-m<hi[2] and r[2]+r[4]*1.25+m>lo[2]];T=[r for r in s.shafts if r[0]-r[2]*2-m<hi[0] and r[0]+r[2]*2+m>lo[0] and r[1]-r[2]*2-m<hi[2] and r[1]+r[2]*2+m>lo[2]]
        K=[q for q in s.spikes if q[0]-q[4]-1<hi[0] and q[0]+q[4]+1>lo[0] and q[1]-q[4]-1<hi[2] and q[1]+q[4]+1>lo[2] and min(q[2],q[3])-1<hi[1] and max(q[2],q[3])+1>lo[1]];return S,R,T,K
    def _off(s,p,a,b): vx,vz=b[0]-a[0],b[2]-a[2];t=min(max(((p[0]-a[0])*vx+(p[2]-a[2])*vz)/max(vx*vx+vz*vz,1e-6),0),1);return np.hypot(p[0]-a[0]-vx*t,p[2]-a[2]-vz*t)
    def grow(s): # stalactites and what stands under them: looks for roof and floor first
        D=s.C.get('drip');
        if not D: return
        R=np.random.default_rng(D.get('seed',5));P=[]
        for r in s.rooms: n=int(D['n']*r[3]*r[4]/100.);a=R.uniform(0,6.283,n);q=np.sqrt(R.uniform(.02,1.,n));P+=[(r[0]+np.cos(b)*r[3]*c*.97,r[1]+r[5]*.3,r[2]+np.sin(b)*r[4]*c*.97,r[5]) for b,c in zip(a,q)]
        for w in s.ways:
            for a,b in zip(w[:-1],w[1:]):
                for _ in range(R.poisson(D.get('way',.5))): t=R.uniform();c=a+(b-a)*t;u=b-a;l=np.hypot(u[0],u[2])+1e-6;e=R.choice([-1,1])*R.uniform(.35,.95)*c[3];P.append((c[0]+u[2]/l*e,c[1]+c[4]*.4,c[2]-u[0]/l*e,c[4]))
        if not P: return
        P=np.array(P);hs=np.arange(-40,90,.5);X=np.repeat(P[:,0:1],len(hs),1);Z=np.repeat(P[:,2:3],len(hs),1);Y=P[:,1:2]+hs;a=s.air(X,Y,Z)[0];k0=80;taken=[]
        for i,p in enumerate(P):
            v=a[i]<0
            if not v[k0]: continue
            j=k0
            while j<len(hs)-1 and v[j]: j+=1
            g=k0
            while g>0 and v[g]: g-=1
            top,bot=Y[i,j],Y[i,g];gap=top-bot
            if j==len(hs)-1 or gap<3.: continue
            big=R.uniform()**2.2;r=(.28+1.5*big)*min(1.,gap/12+.35)*D.get('fat',1.);
            if any(np.hypot(p[0]-q[0],p[2]-q[1])<(r+q[2])*.8 for q in taken): continue
            dc=min([s._off(p,a_,b_)-.55*min(a_[3],3.) for a_,b_,_ in s.seg]+[9.]);lo_=.16+.5*R.uniform();L=gap*lo_ if gap<14 else min(gap*.6,3.+22*big*R.uniform(.5,1.1))
            if gap<9 and dc<r+.6: L=min(L,max(gap-3.0,0.))
            if L<.8: continue
            taken.append((p[0],p[2],r));s.spikes.append((p[0],p[2],top-L,top+1.2,r,-1))
            if D.get('up',1.)and R.uniform()<.62*D.get('up',1.) and dc>r+1.0 and not any(np.hypot((p[0]-q[0])/q[3],(p[2]-q[2])/q[4])<.95 for q in s.pools):
                U=min(L*R.uniform(.35,.8),9.)
                if L+U>gap*.86: s.spikes[-1]=(p[0],p[2],bot-3,top+1.2,r*.9,-1);s.spikes.append((p[0],p[2],top+1,bot-.8,r*1.15,1)) # they have met
                else: s.spikes.append((p[0],p[2],bot+U,bot-.8,r*1.25,1))

# ---------------------------------------------------------------- many hands
def hands(name,job,P=None): # the same work cut into parts, each in a python of its own
    import subprocess;n=int(os.environ.get('HANDS','8'));d=os.path.join(CACHE,'caves');os.makedirs(d,exist_ok=True);f=f'{d}/{name}_{job}';ex=sys.executable if 'python' in os.path.basename(sys.executable).lower() else os.path.join(sys.prefix,'bin','python.exe')
    if P is not None: np.save(f+'.npy',P)
    q=[subprocess.Popen([ex,os.path.abspath(__file__),'--part',name,job,str(i),str(n),str(H_),f]) for i in range(n)]
    if any([w.wait() for w in q]): raise SystemExit(f'{name} {job}: a part failed')
    o=[dict(np.load(f'{f}_{i}.npz')) for i in range(n)];[os.remove(f'{f}_{i}.npz') for i in range(n)]
    if P is not None: os.remove(f+'.npy')
    return [np.concatenate([w[k] for w in o]) for k in sorted(o[0])]
def part(a): # what one of them does
    import cavelist
    global H_
    name,job,i,n,h,f=a;i=int(i);n=int(n);H_=float(h);s=Cave(cavelist.ALL[name]);s.grow();q=lambda F,P:np.concatenate([F(P[j:j+60000]) for j in range(0,len(P),60000)]) if len(P) else np.zeros((0,3),'f4')
    if job=='nets': np.savez(f'{f}_{i}.npz',**dict(zip('abc',nets(s,(i,n)))));return
    P=np.load(f+'.npy');P=P[len(P)*i//n:len(P)*(i+1)//n]
    if job=='open': P,Nn=P[:,:3],P[:,3:];o=np.zeros(len(P),'f4')
    if job=='open':
        for d in(.5,1.2,2.8,6.): o+=np.clip(-q(lambda p:s.field(p[:,0],p[:,1],p[:,2])[0],P+Nn*d)/d,0,1)*.25
        np.savez(f'{f}_{i}.npz',a=o);return
    A=q(lambda p:np.stack(s.air(p[:,0],p[:,1],p[:,2]),1),P);np.savez(f'{f}_{i}.npz',a=A[:,0],b=A[:,1],c=A[:,2],d=q(lambda p:s.outcrop(p[:,0],p[:,1],p[:,2]),P) if s.heap else np.full(len(P),40.))

# ---------------------------------------------------------------- the surface
def nets(s,only=None):
    lo,hi=s.box();c0=np.floor(lo/(H_*BR)).astype(int);c1=np.ceil(hi/(H_*BR)).astype(int);g=np.stack(np.meshgrid(*[np.arange(a,b) for a,b in zip(c0,c1)],indexing='ij'),-1).reshape(-1,3);mid=(g+.5)*H_*BR;e=H_*BR
    o=s.core(mid[:,0],mid[:,1],mid[:,2])[0];keep=np.abs(o)<e*.87+6.
    sp=np.zeros(len(g),bool)
    for q in s.spikes: a=np.array([q[0]-q[4]-1,min(q[2],q[3])-1,q[1]-q[4]-1]);b=np.array([q[0]+q[4]+1,max(q[2],q[3])+1,q[1]+q[4]+1]);sp|=((g*e<b)&((g+1)*e>a)).all(1)
    if s.heap: sp|=s.outcrop(mid[:,0],mid[:,1],mid[:,2])<e*.87+1.5
    for F in range(1): sp|=np.zeros(len(g),bool)
    fl=np.zeros(len(g),bool) # floors under high rooms lie far from the smooth wall of the room
    for r in s.rooms+[ (w[0],w[1],w[2],w[3]+2,w[3]+2,w[4],0.) for W in s.ways for w in W]: fl|=(np.hypot((mid[:,0]-r[0])/(r[3]*1.3+e*.7),(mid[:,2]-r[2])/(r[4]*1.3+e*.7))<1)&(mid[:,1]>r[1]-e-8)&(mid[:,1]<r[1]+e+(r[6] if len(r)>6 else 0))
    g=g[keep|sp|fl];g=g if only is None else g[only[0]::only[1]];VK=[];VP=[];FK=[];t0=time.time();ax=np.arange(BR+2)
    for b in g:
        base=b*BR;X=((base[0]+ax)*H_).astype('f4');Y=((base[1]+ax)*H_).astype('f4');Z=((base[2]+ax)*H_).astype('f4');x,y,z=np.meshgrid(X,Y,Z,indexing='ij');lo_=base*H_;v=s.field(x,y,z,s.near(lo_,lo_+(BR+2)*H_))[0];n=v<0
        if n.all() or not n.any(): continue
        # a corner for every cell the surface goes through: the middle of where it cuts the edges
        m=BR+1;c=sum(n[i:m+i,j:m+j,k:m+k].astype('i1') for i in(0,1) for j in(0,1) for k in(0,1));cell=(c>0)&(c<8);ci=np.argwhere(cell)
        if len(ci)==0: continue
        acc=np.zeros((len(ci),3),'f4');cnt=np.zeros(len(ci),'f4');I,J,K=ci.T
        for d_ in range(3):
            for p in(0,1):
                for q in(0,1):
                    o0=[0,0,0];o1=[0,0,0];a,bb=[w for w in range(3) if w!=d_];o0[a]=o1[a]=p;o0[bb]=o1[bb]=q;o1[d_]=1;v0=v[I+o0[0],J+o0[1],K+o0[2]];v1=v[I+o1[0],J+o1[1],K+o1[2]];w=(v0<0)!=(v1<0);t=np.where(w,v0/np.where(w,v0-v1,1),0);pt=np.array(o0,'f4')[None]+0.;pt=np.repeat(pt,len(ci),0);pt[:,d_]+=t;acc[w]+=pt[w];cnt[w]+=1
        pos=(ci+acc/cnt[:,None]+base)*H_;key=lambda q:(((q[:,0]+base[0]+40000).astype('i8'))<<40)|(((q[:,1]+base[1]+40000).astype('i8'))<<20)|((q[:,2]+base[2]+40000).astype('i8'));VK.append(key(ci));VP.append(pos.astype('f4'))
        for d_ in range(3): # a face for every edge that it cuts
            a,bb=[(1,2),(2,0),(0,1)][d_];sl0=[slice(1,BR+1)]*3;sl0[d_]=slice(0,BR);sl1=list(sl0);sl1[d_]=slice(1,BR+1);e0=n[tuple(sl0)];e1=n[tuple(sl1)];w=np.argwhere(e0!=e1)
            if len(w)==0: continue
            off=np.array([1,1,1]);off[d_]=0;w=w+off;fw=n[w[:,0],w[:,1],w[:,2]];A_=np.zeros(3,int);A_[a]=1;B_=np.zeros(3,int);B_[bb]=1;q=[key(w-A_-B_),key(w-B_),key(w),key(w-A_)];q=np.stack(q,1);q[fw]=q[fw][:,::-1];FK.append(q)
    K=np.concatenate(VK);P=np.concatenate(VP);Q=np.concatenate(FK);
    if only is not None: return K,P,Q
    return sew(K,P,Q,t0)
def sew(K,P,Q,t0):
    K,i=np.unique(K,return_index=True);P=P[i];q=np.searchsorted(K,Q);ok=(K[np.minimum(q,len(K)-1)]==Q).all(1);q=q[ok]
    print('  carved, %d corners, %.0f s'%(len(P),time.time()-t0),flush=True)
    return P,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
def normals(P,T):
    n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);o=np.zeros_like(P);[np.add.at(o,T[:,i],n) for i in range(3)];return o/(np.linalg.norm(o,axis=1,keepdims=True)+1e-9)
def tidy(P,T):
    u=np.unique(T);m=np.full(len(P),-1);m[u]=np.arange(len(u));return P[u],m[T]
def thin(P,T,ratio): # Blender takes out the corners that change nothing
    import bpy
    me=bpy.data.meshes.new('c');me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype('f4').ravel());me.loops.add(len(T)*3);me.loops.foreach_set('vertex_index',T.astype('i4').ravel());me.polygons.add(len(T));me.polygons.foreach_set('loop_start',np.arange(0,len(T)*3,3,dtype='i4'));me.update(calc_edges=True);ob=bpy.data.objects.new('c',me);bpy.context.scene.collection.objects.link(ob)
    d=ob.modifiers.new('d','DECIMATE');d.ratio=ratio;e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();e.calc_loop_triangles();p=np.zeros(len(e.vertices)*3,'f4');e.vertices.foreach_get('co',p);t=np.zeros(len(e.loop_triangles)*3,'i4');e.loop_triangles.foreach_get('vertices',t);ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear();bpy.data.objects.remove(ob);bpy.data.meshes.remove(me);return p.reshape(-1,3),t.reshape(-1,3)

# ---------------------------------------------------------------- where the land has to give way
def holes(s):
    o=[]
    spots=[(m[0]+np.sin(np.radians(m[3]))*5,m[2]+np.cos(np.radians(m[3]))*5,18+m[4]*2) for m in s.C.get('mouths',[])]+[(r[0],r[1],r[2]*1.6+4) for r in s.shafts]
    for x,z,R in spots:
        g=np.arange(-R,R+.1,.75);X,Z=np.meshgrid(x+g,z+g,indexing='ij');hs=np.stack([ground(s.C,X+i,Z+j) for i,j in((0,0),(1,0),(-1,0),(0,1),(0,-1))]);h0,h1=hs.min(0),hs.max(0);a=np.minimum.reduce([s.air(X,h0-1.1+(h1-h0+1.3)*k,Z)[0] for k in(0.,.2,.4,.6,.8,1.)]);m=(a<.45)&(np.hypot(X-x,Z-z)<R)
        if not m.any(): print('  no way out at',x,z);continue
        p=np.stack([X[m],Z[m]],1);c=p.mean(0);u,sv,vt=np.linalg.svd(p-c,full_matrices=False);t=(p-c)@vt[0];w=np.abs((p-c)@vt[1]).max();L=t.max()-t.min();n=max(1,min(4,int(np.ceil(L/max(w*1.6,3.)))))
        for i in range(n):
            a0,a1=t.min()+L*i/n,t.min()+L*(i+1)/n;k=(t>=a0-.01)&(t<=a1+.01)
            if k.any(): q=(p[k].min(0)+p[k].max(0))/2;o.append([round(float(q[0]),2),round(float(q[1]),2),round(float(np.linalg.norm(p[k]-q,axis=1).max()+.5),2)])
    return o
def light(s,P): # how much of the day finds its way to each corner: outward from the mouths through the air, and straight down the shafts
    st=2.;lo,hi=s.box();n=np.ceil((hi-lo)/st).astype(int)+1;g=[lo[i]+np.arange(n[i])*st for i in range(3)];X,Y,Z=np.meshgrid(*g,indexing='ij');air=np.zeros(X.shape,bool)
    for i in range(0,n[0],24): q=slice(i,i+24);air[q]=s.core(X[q],Y[q],Z[q])[0]<.6
    h=ground(s.C,X[:,0,:],Z[:,0,:])[:,None,:];out=Y>h-1.;D=np.full(X.shape,1e9,'f4');D[out&air]=0
    for r in s.shafts: m=(np.hypot(X-r[0],Z-r[1])<r[2]*1.1)&air;D[m]=np.minimum(D[m],np.maximum(r[4]-Y[m],0)*.16)
    for _ in range(int(150/st)):
        E=D
        for ax in range(3):
            for d in(1,-1): q=np.roll(D,d,ax)+st;E=np.minimum(E,q)
        E=np.where(air,E,1e9)
        if np.allclose(E,D): break
        D=E
    D2=D.copy()
    for ax in range(3):
        for d in(1,-1): D2=np.minimum(D2,np.roll(D,d,ax)+st*.5)
    s.day=lambda p:np.exp(-np.minimum(D2[tuple(np.clip(np.round((p-lo)/st).astype(int),0,n-1).T)],200)/s.C.get('dusk',13.));return s.day(P)
def openness(s,P,Nn): return np.clip(.10+1.15*hands(s.name,'open',np.concatenate([P,Nn],1))[0],0,1) # how much room there is in front of a corner

def build(name,C):
    t0=time.time();s=Cave(C);s.name=name;print(name,flush=True);s.grow();HO=holes(s);P,T=sew(*hands(name,'nets'),t0);P=P.astype('f8')
    h=ground(C,P[:,0],P[:,2]);dh=np.full(len(P),99.)
    for x,z,r in HO: dh=np.minimum(dh,np.hypot(P[:,0]-x,P[:,2]-z)-r)
    ao_,_,_,oc=hands(name,'air',P)
    land=(np.abs(P[:,1]-h)<.35)&(oc>.25)&(ao_>.3);keep=~(land&(dh>5.));keep&=~((P[:,1]>h+.35)&(oc>1.2)&(ao_>1.));T=T[keep[T].all(1)];
    P[:,1]-=np.where(land,-.22*ss(-1.,1.,dh)+1.0*ss(2.7,4.9,dh+.8*vn(P[:,0]*.5,1.,P[:,2]*.5)),0) # a lip over the edge of the gap, which is as ragged as the land is coarse, and then under it
    P,T=tidy(P,T);n0=len(T);k=C.get('thin',.45);P,T=thin(P,T,k) if k<1 else (P,T);Nn=normals(P,T)
    a=np.stack(hands(name,'air',P)[1:3],1);fl=ss(.9,.25,P[:,1]-a[:,1])*ss(.45,.8,Nn[:,1]);h=ground(C,P[:,0],P[:,2]);out=ss(-1.5,.3,P[:,1]-h)
    day=np.maximum(light(s,P),out);col=np.stack([day,np.maximum(fl,out*ss(.6,.85,Nn[:,1])),s.C['glow'](s,P,Nn,day) if 'glow' in C else np.zeros(len(P)),openness(s,P,Nn)],1)
    print('  %d triangles (%d before), %d spikes, holes %s'%(len(T),n0,len(s.spikes),HO),flush=True)
    o=P.min(0)//CH;cen=P[T].mean(1);ck=np.floor(cen/CH).astype(int);key=ck[:,0]*1000000+ck[:,1]*1000+ck[:,2];blob=b'';L=[];org=np.round(s.box()[0]).astype(int).tolist()
    for k in np.unique(key):
        t=T[key==k];u,inv=np.unique(t,return_inverse=True);p=np.round((P[u]-org)*128)/128;q=[p.astype('<f4').tobytes(),(np.round(Nn[u]*96)/96).astype('<f4').tobytes(),(np.clip(np.round(col[u]*100)/100,0,1)).astype('<f4').tobytes(),inv.reshape(-1,3)[:,::-1].astype('<i4').tobytes()];L.append([len(u),len(t)*3]+[round(float(v),1) for v in np.r_[p.min(0),p.max(0)]]);blob+=b''.join(q)
    z=zlib.compress(blob,9);open(f'{OUT}/{name}.bin','wb').write(z);lo,hi=P.min(0),P.max(0);info=dict(id=name,name=C['name'],sub=C['sub'],size=len(blob),org=org,chunks=L,lo=[round(float(v),1) for v in lo],hi=[round(float(v),1) for v in hi],holes=HO,look=C['look'],style=C.get('style',name),
        ways=[[[round(float(v),1) for v in q[:5]]+[round(float(d),2)] for q,d in zip(w[::2] if len(w)%2 else np.r_[w[::2],w[-1:]],s.day((w[::2] if len(w)%2 else np.r_[w[::2],w[-1:]])[:,:3]+[0,1.5,0]))] for w in s.ways],rooms=[[float(v) for v in r]+[round(float(s.day(np.array([[r[0],r[1]+2,r[2]]]))[0]),2)] for r in s.rooms],pools=[[float(v) for v in p] for p in s.pools],shafts=[[float(v) for v in p] for p in s.shafts],mouths=[[float(v) for v in m] for m in C.get('mouths',[])],lamps=C.get('lamps',[]),put=[])
    print('  %s: %.1f MB, %d chunks, %.0f s'%(name,len(z)/1e6,len(L),time.time()-t0),flush=True);return info
_so={}
def solid(n): # points all over the solid shape of a model
    if n in _so: return _so[n]
    _so[n]=None;b=open(f'{GAME}/models/{n}.glb','rb').read();l=struct.unpack_from('<I',b,12)[0];J=json.loads(b[20:20+l]);B=b[28+l:]
    for o in J['nodes']:
        if o.get('name','').split('-')[0].split('.')[0]!='col' or 'mesh' not in o: continue
        def acc(i,ty,w): a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];return np.frombuffer(B,ty,a['count']*w,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
        r=J['meshes'][o['mesh']]['primitives'][0];P=acc(r['attributes']['POSITION'],'<f4',3);T=P[acc(r['indices'],{5123:'<u2',5125:'<u4',5121:'u1'}[J['accessors'][r['indices']]['componentType']],1).reshape(-1,3)];k=8;uv=np.array([(i/k,j/k) for i in range(k+1) for j in range(k+1-i)]);P=(T[:,None,0]+uv[None,:,:1]*(T[:,None,1]-T[:,None,0])+uv[None,:,1:]*(T[:,None,2]-T[:,None,0])).reshape(-1,3)
        _so[n]=np.unique((P*2).round()/2,axis=0)
    return _so[n]
def spot(s,x,z,y0,up=40.,down=12.): # the floor at a place, looked for downward from y0+up
    ys=np.arange(y0-down,y0+up,.1);a=s.air(np.full(ys.shape,x),ys,np.full(ys.shape,z))[0];v=a<0
    for i in range(1,len(ys)):
        if v[i] and not v[i-1]: return float(ys[i])
    return None

def away(q,C): # one of the wide world's was carved round 0,0: now to its true place
    if 'at' not in C: return q
    X,Z=C['at'];m=lambda L,i,j:[L.__setitem__(i,round(L[i]+X,2)),L.__setitem__(j,round(L[j]+Z,2))];[m(q[k],0,2) for k in('org','lo','hi')];[m(v,0,1) for k in('holes','shafts') for v in q[k]];[m(v,0,2) for w in q['ways'] for v in w];[m(v,0,2) for k in('rooms','pools','mouths','lamps','falls') for v in q.get(k,[])];[m(v,1,3) for v in q['put']]
    q['zone']=C['zone'];q['wide']=list(__import__('hollows').WANT).index(q['id']);return q
def main():
    import cavelist
    if '--part' in sys.argv: part(sys.argv[sys.argv.index('--part')+1:]);return
    A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:];R=os.path.join(CACHE,'caves');os.makedirs(R,exist_ok=True)
    global H_
    if '--quick' in A: H_=1.;A.remove('--quick')
    for n,C in ([] if 'join' in A else cavelist.all_(A)): json.dump(build(n,C),open(f'{R}/{n}.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':')) # several may be carved side by side; `join` puts the list together
    if 'join' in A: # with the rows of instances.bin that stand in a hole or against the rock of a mouth
        I=np.frombuffer(zlib.decompress(open(f'{GAME}/world/instances.bin','rb').read()),'<f4').reshape(-1,8);W=json.load(open(f'{GAME}/world/world.json',encoding='utf8'));aid=np.zeros(len(I),int)
        for a,o,c in W['groups']: aid[o:o+c]=a
        for n,C in cavelist.all_([]):
            f=f'{R}/{n}.json'
            if not os.path.exists(f): continue
            if 'hat' in C: q=json.load(open(f,encoding='utf8'));s=Cave(C);s.grow();__import__('cavedress').dress(s,q);q['gone']=[];json.dump(q,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));continue
            q=json.load(open(f,encoding='utf8'));m=np.zeros(len(I),bool)
            for x,z,r in q['holes']: m|=np.hypot(I[:,0]-x,I[:,2]-z)<r+2.5
            for x,y,z,a,w,h,e in q['mouths']: s,c=np.sin(np.radians(a)),np.cos(np.radians(a));u=(I[:,0]-x)*c-(I[:,2]-z)*s;v=(I[:,0]-x)*s+(I[:,2]-z)*c;m|=(np.abs(u)<w+5*e)&(v>-11)&(v<7*e)&(np.abs(I[:,1]-y)<h+14*e)
            s=Cave(C);lo,hi=np.array(q['lo'])-25,np.array(q['hi'])+25
            for k in np.nonzero((I[:,0]>lo[0])&(I[:,0]<hi[0])&(I[:,2]>lo[2])&(I[:,2]<hi[2])&~m)[0]: # big pieces that would stand in the way, looked at corner by corner
                a=W['assets'][aid[k]]
                if a['col']!='mesh': continue
                v=solid(a['name'])
                if v is None: continue
                x,y,z,w=I[k,3:7];Q=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);p=(v*I[k,7])@Q.T+I[k,:3];p=p[(p>lo).all(1)&(p<hi).all(1)]
                if len(p) and ((s.core(p[:,0],p[:,1],p[:,2])[0]<-.7)&(p[:,1]<ground(C,p[:,0],p[:,2])+14)).any(): m[k]=True;print('   ',a['name'],'reaches into it at',I[k,:3].round().tolist())
            s.grow();__import__('cavedress').dress(s,q);q['gone']=np.nonzero(m)[0].tolist();json.dump(q,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print(n,'takes away',m.sum())
    if 'join' in A: json.dump([away(json.load(open(f'{R}/{n}.json',encoding='utf8')),C) for n,C in cavelist.all_([]) if os.path.exists(f'{R}/{n}.json')],open(f'{GAME}/world/caves.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
if __name__=='__main__': main()
