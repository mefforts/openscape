"""The ten signal places. Run in background Blender, optional -- [country ...] [draft]."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, norm, hexc
from icecourt import crystal
import numpy as np
from math import sin,cos,pi,tau,sqrt,atan2,degrees,ceil
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
A=np.array
O=(0,0,0)
M='brushed'; P='paint'; W='planks'; S='flagstone'; F='fabric'; G='gold'
gold='b18b57'; honey='d2ac72'; copper='995734'; green='426961'; dark='313237'
ink='282228'; oak='996849'; flame='ff9b41'; ice='90b6c0'; ivory='c9b08c'
def polar(r,y,a):return A((r*sin(a),y,r*cos(a)))
def spin(b,i,n,phase=0):return b.at(O,(0,phase+360*i/n,0))

def fade(c,x):return np.clip(hexc(c)*x,0,1)

def spline(values,n=3):
    # Interpolate every station, including the narrow recurved tips.
    p=A(values,float);q=np.pad(p,((1,1),(0,0)),mode='edge')
    a,h,k,d=[q[i:i+len(p)-1,None,:] for i in range(4)]
    t=np.arange(n)[None,:,None]/n
    return np.vstack(((h+.5*t*((k-a)+t*((2*a-5*h+4*k-d)+t*(3*(h-k)+d-a)))).reshape(-1,p.shape[1]),p[-1:]))

def surface(b,v,c,l=M,e=0,back=False,normals=None,kind='s'):
    # Shared normals across folds; duplicate only where the cloth or shell has two faces.
    v=A(v);h,w=v.shape[:2]
    a=np.arange(h*w).reshape(h,w)[:-1,:-1].ravel()
    idx=(a[:,None]+[0,w,w+1,0,w+1,1]).reshape(-1,3)
    def take(t):return t.reshape(-1,3)[idx]
    p=take(v);nn=None if normals is None else take(normals)
    cc=take(c) if np.ndim(c)==3 else c
    if back:
        offset=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))[:,None]*.009
        p=np.vstack((p+offset,(p-offset)[:,::-1]))
        if nn is not None:nn=np.vstack((nn,-nn[:,::-1]))
        if np.ndim(cc)==3:cc=np.vstack((cc,cc[:,::-1]))
    b.tri(p,nn,None,l,cc,kind,emit=e)

def grid(b,v,c,l=M,e=0,back=False):
    surface(b,v,c,l,e,back)
def cloth(b,v,c,l=F,e=0,back=True):
    v=A(v);surface(b,v,c,l,e,back,norm(np.cross(*np.gradient(v,axis=(0,1)))))

def sweep(b,pts,r,c,l=M,n=8,e=0,steps=1,cap=True,colors=None,kind='s'):
    # Rotation-minimising frames, local variation of both half-axes.
    pts=A(pts,float);rr=A(r)
    if rr.ndim<2:rr=np.broadcast_to(rr,(2,len(pts))).T
    data=np.c_[pts,rr]
    if colors is not None:data=np.c_[data,[hexc(x) for x in colors]]
    if steps>1:data=spline(data,steps)
    p=data[:,:3];d=norm(np.gradient(p,axis=0));x=A((1.,0,0)) if abs(d[0,0])<.91 else A((0.,0,1.))
    X=[]
    for u in d:
        x=norm(x-u*(x@u));X.append(x)
    X=A(X);Z=np.cross(X,d)
    a=np.arange(n+1)*tau/n
    v=p[:,None]+(X*data[:,3:4])[:,None]*np.cos(a)[None,:,None]+(Z*data[:,4:5])[:,None]*np.sin(a)[None,:,None]
    nn=norm(np.cross(np.roll(v[:,:n],-1,1)-np.roll(v[:,:n],1,1),np.gradient(v[:,:n],axis=0)))
    nn=np.concatenate([nn,nn[:,:1]],1)
    cc=np.broadcast_to(data[:,None,5:],v.shape).transpose(1,0,2) if colors is not None else c
    surface(b,v.transpose(1,0,2),cc,l,e,False,nn.transpose(1,0,2),kind)
    if cap:
        for i in (0,-1):
            if min(data[i,3:5])<.012:continue
            t=v[i][np.c_[np.zeros(n-2,int),np.arange(1,n-1),np.arange(2,n)]]
            b.tri(t if i==0 else t[:,::-1],None,None,l,data[i,5:] if colors is not None else c,kind,emit=e)

def tube(b,pts,r,c,l=M,n=7,e=0,flat=False,cap=True):
    if b.cur is b.k and np.max(r)<.2:
        with b.detail():sweep(b,pts,r,c,l,n,e,cap=cap)
    else:sweep(b,pts,r,c,l,n,e,cap=cap)
def rod(b,p,q,r,c=gold,l=M,n=6,e=0):
    tube(b,[p,q],r,c,l,n,e)
def gem(b,p,size,c,l=P,e=0,n=8,m=5):
    w,h,d=size;t=np.linspace(0,pi,m+1)
    sweep(b,A(p)+np.outer(-np.cos(t),[0,h,0]),np.outer(np.sin(t),[w,d]),c,l,n,e,cap=False)
def shell(b,profile,c,l=M,n=32,e=0):
    a=np.linspace(0,tau,n+1);r,y=A(profile).T
    radial=np.stack([np.sin(a),0*a,np.cos(a)],1)[:,None]
    p=radial*r[None,:,None]+np.outer(y,[0,1,0])
    # split normals at the shoulders
    nn=norm(np.diff(y)[None,:,None]*radial-np.outer(np.diff(r),[0,1,0]))
    for j in range(len(r)-1):surface(b,p[:,j:j+2],c,l,e,False,np.repeat(nn[:,j:j+1],2,1))
def band(b,r,y,w,h,c=gold,l=M,n=32,e=0):
    a=r-w/2;d=r+w/2;u=y-h/2;v=y+h/2
    shell(b,[(d,u),(d,v),(a,v),(a,u),(d,u)],c,l,n,e)
def disk(b,r,y,h,c,l=S,n=16,e=0):
    sweep(b,[(0,y-h/2,0),(0,y+h/2,0)],r,c,l,n,e)
def box(b,p,s,c,l=S,bev=0,solid=False,e=0):
    b.box(p,s,l,c,bev,emit=e)
    if solid:b.colbox(p,s)
def block(b,r,y0,y1,n=4):
    for i in range(n):
        with spin(b,i,2*n):b.colbox((0,(y0+y1)/2,0),(2*r*sin(pi/(2*n)),y1-y0,2*r*cos(pi/(2*n))))
def lamp(b,p,k=1,c=flame,warm=False):
    with b.at(p,k=k):
        sweep(b,[(0,y,0) for y in (0,.16,.36,.48)],[.46,.48,.27,.32],dark,M,8)
        sweep(b,[(0,y,0) for y in (.46,.84,1.29)],[.29,.38,.24],c,P,8,.88)
        sweep(b,[(0,y,0) for y in (1.24,1.38,1.54,1.83)],[.46,.43,.2,.05],gold,M,8)
        with b.detail():
          for j in range(4):
            with spin(b,j,4):rod(b,(0,.4,.3),(0,1.3,.3),.06,dark,M,4)
        if warm:b.mark('warm',(0,.95,.55))

def tread(b,w,h,d,c,l,axis=False):
    # A worn nose with two chamfered edges. The original collision box stays square.
    a=d/2;t=min(.07,.2*d)
    prof=[(-a,-h),(a-t,-h),(a,-h+t),(a,-t),(a-t,0),(-a,0),(-a,-h)]
    def row(x,wear):
        return [(x,y-wear*(y>-.15),z) for z,y in prof]
    v=A([row(-w/2,0),row(.03*w,.054),row(w/2,0)])
    if axis:v=v[:,:,[2,1,0]][::-1]
    grid(b,v,c,l)
    for k in [0,-1]:
        p=v[k,[[0,1,2],[0,2,3],[0,3,4],[0,4,5]]]
        b.tri(p if k==0 else p[:,::-1],None,None,l,c)
def stair(b,p,yaw,w,h,d,c,l=S,depth=.52):
    with b.at(p,(0,yaw,0)):
        N=ceil(h/.28)
        for i in range(N):
            b.colbox((0,h*(i+1)/N-depth/2,-d*(i+.5)/N),(w,depth,d/N+.015))
            with b.at((0,h*(i+1)/N,-d*(i+.5)/N)):
                tread(b,w,depth,d/N+.015,fade(c,1+.08*sin(i*27)),l)
def spiral(b,r,w,h,turns,c,l,rail,phase=0):
    # radial treads, overlap measured at outside edge
    N=max(ceil(h/.28),ceil(turns*40))
    da=tau*turns/N
    H=h/N
    for i in range(N):
        y=(i+1)*H
        with b.at(O,(0,phase+degrees((i+.5)*da),0)):
            width=2*(r+w/2)*math.tan(da/2)+.018
            b.colbox((0,y-.38,r),(width,.76,w))
            with b.at((0,y,r)):tread(b,w,.76,width,c,l,True)
            if i%5==0:
                box(b,(0,y+.36,r+w/2-.14),(.25,1.73,.26),rail,M)
    for R in (r-w/2+.12,r+w/2-.14):
        path=[polar(R,h*t,tau*turns*t+math.radians(phase)) for t in np.linspace(0,1,ceil(turns*48)+1)]
        tube(b,[p+[0,-.68,0] for p in path],.26,rail,M,5)
        if R>r:tube(b,[p+[0,1.24,0] for p in path],.12,gold,M,6,0)
def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
def clean(k):
    # Collapse zero-area pole triangles before the light bake and export.
    for ds in k.values():
        for d in ds:
            p=d['p']
            keep=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=-1)>1e-7
            if not keep.all():
                for key in d:d[key]=d[key][keep]

def build(f):
    name='lm_'+f.__name__
    parts={}
    for far in [False,True]:
        def part(s='',p=O):
            if not far:
                parts[s]=B(71)
                if s:parts[''].mark(s,p)
            b=parts[s];b.cur=b.farv if far else b.k
            return b
        f(part,far)
    hi=lo=0
    for s,b in parts.items():
        b.cur=b.k
        weather(b,f.__name__,s)
        for k in (b.k,b.detv,b.farv):clean(k)
        hi+=count(b.k)+count(b.detv);lo+=count(b.farv)
        b.even();b.save(name+('_'+s if s else ''),0 if draft else 11,16,ground=not s)
    print(name,hi,lo,len(parts[''].col),'boxes',flush=True)
    if not draft:assert hi<=126000 and lo<=1600,(name,hi,lo)

def weather(b,name,part):
    # Height wash and broken highlights applied before ambient occlusion.
    rng=np.random.default_rng(387)
    b.crisp()
    for group in (b.k,b.detv,b.farv):
        for kind,ds in group.items():
            for d in ds:
                x,y,z=d['p'].transpose(2,0,1)
                h=np.clip(y/38,0,1)
                light=.96+.16*h+.05*np.sin(x*1.1+z*.59+y*.9)+rng.uniform(-.075,.075)
                if not part:light*=.62+.38*np.clip((y+.5)/5,0,1)
                light+=.22*(d['u2'][...,0]%1>.1)
                if d['u2'][0,0,1]==0:d['c'][...,:3]*=light[...,None]

def talus(b,p,r,c,l='cliff',n=12):
    x,y,z=p
    for i in range(n):
        a=b.r.uniform(0,tau);d=b.r.uniform(.4,1)*r
        w=r*(.14+.26*b.r.random())*(1.4-d/r)
        b.rock((x+sin(a)*d,y-.1*w,z+cos(a)*d),(1.6*w,w*b.r.uniform(.6,1.3),w),l,fade(c,b.r.uniform(.62,1.18)),1)
def boss(b,p,r,c=gold):
    with b.detail():gem(b,p,(r,r,r),c,M,0,6,3)

def silk(b,p,length,w,c,tail=0,phase=0):
    with b.at(p):
        rows=[]
        for t in np.linspace(0,1,10):
            row=[]
            for j,u in enumerate(np.linspace(-1,1,7)):
                x=length*(t-t**8*(.17*(1-abs(u))+.08*sin(j*19+phase)**2))
                y=w*(u*.5*(1-.31*t)-.35+sin(t*6+phase)*t*.32)-tail*t*t
                z=w*(sin(t*9+phase)*.32*t+.09*sin(u*7+t*5)*(.5+t))
                row.append((x,y,z))
            rows.append(row)
        cloth(b,rows,c)
        for j in (0,6):
            tube(b,[p[j] for p in rows],.052,fade(c,1.7),F,3)
        with b.detail():
            for j in range(0,7,2):
                p=rows[-1][j]
                rod(b,p,A(p)+[length*b.r.uniform(.02,.11),-.54,.14],[.075,.015],ivory,F,3)

def wheel(b,r,n,c,accent,far):
    with b.at(O,(90,0,0)):
        band(b,r,0,r*.14,r*.26,c,n=12 if far else 48)
        disk(b,r*.23,0,r*.46,c,M,6 if far else 16)
        if not far:
            for s in (-1,1):
                band(b,r,s*r*.13,r*.055,.2,accent,P,48,0)
                disk(b,r*.16,s*r*.236,.52,dark,M)
                gem(b,(0,s*r*.27,0),(r*.13,r*.11,r*.13),accent,P,0)
    for i in range(n):
        with b.at(O,(0,0,360*i/n)):
            if far:box(b,(0,r*.6,0),(r*.12,r,.9),accent,P,e=0);continue
            for s in (-1,1):
                sweep(b,[(0,r*.17,0),(s*r*.15,r*.61,0),(0,r,0)],[.64,.47,.32],c,M,7,steps=3)
            rod(b,(0,r*.19,0),(0,r*.96,0),.33,accent,P,5,0)
            box(b,(0,r,0),(r*.18,r*.23,r*.34),c,M,.32)
            gem(b,(0,r,r*.17),(.68,1,.68),accent,P,0,6,3)


def rope(b,y,r,n=3):
    # contiguous hitches
    a=np.linspace(0,n*tau,15*n+1)
    sweep(b,[polar(r,y+.32*(t/tau-n/2),t) for t in a],.18,'b79569','leather',5)
    for s in (-1,1):rod(b,(s*.46,y-.57,r),(s*.22,y+.52,r),.21,oak,'leather')

def slab(b,p,size,c,l=S):
    # Relieved masonry with a fractured, chamfered face and embedded back.
    x,y,z=p;w,h,d=A(size)*.5
    q=min(h,w)*b.r.uniform(.09,.26)
    u=b.r.random()*q*1.7
    pts=A([(-w,-h+q),(-w+q,-h),(w,-h),(w,h-q),(w-u,h),(-w,h)])
    v=np.c_[pts,np.full(6,-d)]
    f=np.c_[pts*(1-q*.46/A([w,h])),np.full(6,d)]
    grid(b,A([[v[j%6],f[j%6]] for j in range(7)])+p,c,l)
    b.tri(f[[[0,1,2],[0,2,3],[0,3,4],[0,4,5]]]+p,None,None,l,c)
def courses(b,w,y0,y1,z,c,l=S,stone=5,height=2.4,depth=.62):
    y=y0
    while y<y1-.01:
        h=min(y1-y,b.r.uniform(.76,1.22)*height)
        if y1-y-h<height*.45:h=y1-y
        x=-w/2
        while x<w/2-.01:
            a=min(w/2-x,b.r.uniform(.57,1.24)*stone)
            if w/2-x-a<stone*.38:a=w/2-x
            slab(b,(x+a/2,y+h/2,z),(a-.059,h-.049,depth*b.r.uniform(.74,1.23)),fade(c,b.r.uniform(.71,1.17)),l)
            x+=a
        y+=h

def fleece(b,top,wide,x0,x1,y0,hem,out,c,locks=12,nx=6,nt=12,seed=0,back=.5):
    # One side of a long coat, as a single sheet: it lies over the back, hangs down the flank, and parts into locks as it goes.
    g=np.random.default_rng(seed);n=locks*nx;x=np.linspace(x0,x1,n+1)[:,None];t=np.linspace(0,1,nt+1)[None,:]**.92
    root,under,tip,rime=[hexc(k) for k in c]
    k=(x-x0)/(x1-x0)*locks;k=k+.30*np.sin(t*3.1+k*1.7)*t+.16*np.sin(t*7+k*2.9)*t;j=np.clip(np.floor(k).astype(int),0,locks-1);q=np.sin(pi*(k-np.floor(k)));L=np.clip(q,0,1)**.6
    long_=g.uniform(-1,1,locks);lift=g.uniform(0,1,locks);warm=g.uniform(.86,1.16,locks)
    W=np.vectorize(wide)(x)+out;S=np.vectorize(top)(x)+out*.8;bot=hem+long_[j]*.75+(1-q**.8)*1.7;u=np.clip(t/.52,0,1);d=np.clip((t-.52)/.48,0,1);f=u*pi/2
    bump=(.10+.36*t)*L*(.75+.5*lift[j])+.05*np.sin(k*pi*8+t*9)*t
    z=(W+bump)*np.sin(f)+d*.16-.34*d**3*(1-q)+.10*d*lift[j];y=np.where(d>0,y0+(bot-y0)*d,y0+(S-y0+bump)*np.cos(f));X=x-back*d**1.4-.15*np.sin(k*2.1)*d
    v=np.stack([X,y,z],-1);nn=np.cross(*np.gradient(v,axis=(0,1)));nn=norm(np.where((nn[...,1:2]*np.cos(f)[...,None]+nn[...,2:]*np.sin(f)[...,None])<0,-nn,nn))
    a=(.30+.70*L)[...,None];m=np.clip(t*1.1-.15,0,1)[...,None]*np.ones_like(a);col=(under*(1-a)+(root*(1-m)+tip*m)*a)*warm[j][...,None]
    w=(np.clip((t-.86)/.14,0,1)*q*(.35+.65*lift[j])*.75+np.clip(1-t/.16,0,1)*.55)[...,None];col=np.clip(col*(1-w)+rime*w,0,1)
    p=v[:2,:2];flip=np.cross(p[1,0]-p[0,0],p[1,1]-p[0,0])@nn[0,0]<0
    if flip:v,nn,col=[i[::-1] for i in (v,nn,col)]
    surface(b,v,col,'fur',normals=nn)

def ox(b,s,far):
    coat='6e5242';mane='46352f';frost='92acb6';fur='fur';tusk='c6b290'
    if far:
        sweep(b,[(-6,6,0),(0,7,0),(4,9,0),(8,7,0)],[1.6,4.7,4,1.5],coat,fur,6)
        for j in (-1,1):
            rod(b,(3*j,-1,0),(3*j,6,0),2.6,mane,fur,4)
            tube(b,[(4,10,2*j),(1,15,3*j),(5,18,3*j)],[1.45,1,.1],tusk,M,4)
            tube(b,[(6,7,2*j),(8,3,2*j),(10,6,3*j)],[1,.6,.05],tusk,M,3)
        rod(b,(7,7,0),(8,1,0),[1.7,.55],coat,fur,4)
        return
    b.colbox((0,5.8,0),(10,6,6))
    gem(b,(-.32,6.5,0),(6.26,4.34,3.67),coat,fur,0,16,8)
    gem(b,(2.5,8.55,0),(4.23,4.42,3.62),mane,fur,0,14,8)
    gem(b,(5.52,8.17,0),(2.69,3.1,2.65),'59423a',fur,0,13,7)
    sweep(b,[(6.3,8.9,0),(7.48,7,0),(7.72,5,0),(7.4,2.4,.3*s),(8.4,1.64,.4*s),(9,2.32,0)],[1.48,1.54,1.04,.78,.64,.55],'554548','leather',12,steps=3)
    for j in (-1,1):
        for k in (-1,1):b.colbox((3.42*k+.81*j*k*s,-2.3,j*1.88),(2.1,7.4,2))
        with b.at(k=(1,1,j)):
            for k in (-1,1):
                x=3.42*k;shift=.81*j*k*s
                gem(b,(x,6.28,2),(2.21,3.47,1.66),'523f39',fur,0,9,5)
                sweep(b,[(x,6,1.88),(x+.32,4,2),(x+shift,1.4,1.88),(x+shift,-1,1.88)],[1.77,1.52,1.21,1.46],mane,fur,10,steps=2)
                talus(b,(x+shift,0,2),2.17,ice,'snow',4)
                ring=x+shift
                sweep(b,[(ring,-.52,1.88),(ring,.81,1.88),(ring,1.53,1.88)],[1.84,1.38,1.21],frost,'snow',8,colors=[ice,'778993',mane])
                A_=np.linspace(0,tau,31);H_=[];C_=[]
                for h in np.linspace(0,1,5):
                    f_=np.abs(np.sin(A_*2.5+h*.5+k));R_=(1.26+.62*h**1.3)*(1+.16*h*f_);H_.append(np.stack([x*(1-h)+ring*h+.1+R_*np.cos(A_),4.3-h*(3.3+.55*f_),1.95+R_*np.sin(A_)],1));C_.append(np.array([np.clip(hexc(mane)*(1-h)*(.7+.4*q)+hexc('8a6c58')*h*(.55+.5*q)+(hexc(ice)*.5*q if h==1 else 0),0,1) for q in f_]))
                H_=A(H_);N_=norm(np.cross(*np.gradient(H_,axis=(0,1))));o_=H_-A([(x+ring)/2,2,1.95]);N_=np.where((N_*o_).sum(-1,keepdims=True)<0,-N_,N_);C_=A(C_)
                p_=np.cross(H_[1,0]-H_[0,0],H_[1,1]-H_[0,0])@N_[0,0]<0
                if p_:H_,N_,C_=H_[::-1],N_[::-1],C_[::-1]
                surface(b,H_,C_,fur,normals=N_)
            sweep(b,[(3.9,10.21,1.62),(3,12,3),(1,14,3.4),(2,16,3.2),(5,17.92+.39*sin(b.M[0,3]+s),2.7)],[1.61,1.3,.88,.55,.024],tusk,'marble',10,steps=3,colors=[mane,'866855',tusk,ivory,'564642'])
            sweep(b,[(6,7.21,1.4),(6.83,5,2),(8,3.8,2.42),(9.34,4,2.67),(10,6.29,2.56)],[.84,.74,.54,.38,.02],ivory,'marble',9,steps=3,colors=['907252',tusk,ivory,'ded2b9',ivory])
            gem(b,(6.83,8.6,2.02),(.78,.52,.46),ink,'leather')
            gem(b,(7.06,8.58,2.34),(.31,.16,.16),'d88033',P,.56,7,4)
            tube(b,[(7.6,8.88,1.32),(6.7,9.29,2.3),(5.21,9.43,2.65)],[.15,.58,.27],mane,fur,8)
            # the coat: a long skirt, and a mantle over the shoulders with the rime on its ends
            q_=lambda x,c,w:np.sqrt(max(0,1-((x-c)/w)**2));sd=int(abs(b.M[0,3])*7+j*3+s*5+50)
            fleece(b,lambda x:max(6.5+4.3*q_(x,-.3,6.5),8.5+4.35*q_(x,2.5,4.5)),lambda x:max(3.62*q_(x,-.3,6.7),3.5*q_(x,2.5,4.6)),-6.55,6.3,7.2,1.9,.14,['73564a','2c2120','8d705c','c6d6d8'],13,6,11,sd,.7)
            fleece(b,lambda x:8.7+4.35*q_(x,3.1,4.2),lambda x:3.62*q_(x,3.1,4.3),-.7,6.95,8.1,4.9,.42,['5b443c','241b1c','a08069','d2dfe0'],8,7,10,sd+1,.55)
            tube(b,[(-3,7,3.86),(1,7.3,4.13),(3.4,8,3.96)],.34,'802e28','leather')
            gem(b,(1,7.32,4.24),(.65,.65,.24),gold,M)
            tube(b,[(1,6.7,4.28),(.7,5.72,4.3),(1,4.7,4.23)],[.26,.31,.55],copper,M,8)
            # hammered tusk ferrule and its pin
            rod(b,(6.5,5.74,1.81),(6.81,5.02,1.99),.827,'9a7546',M,10)
            boss(b,(6.72,5.43,2.75),.17,'583627')
    for k in range(6):
        x=1.7+.78*k
        tube(b,[(x,11.8,.7),(x+.1,10.51,2-k*.77),(x+1.6,9.83,1.76-k*.7)],[.96,.8,.08],coat,fur,6)

def frostmarch(part,far):
    b=part();m=part('lantern',(-30,29,0))
    iron='404752';pitch='473736';wine='842f2b';snow='c3d8db'
    for s in (-1,1):
        with b.at((0,0,s*9)):
            path=[(-47,8,0),(-43,3,0),(-36,1.5,0),(-12,1.5,0),(-6,3,0),(-4,7,0),(-6,10,0),(-9,9,0)]
            sweep(b,path,1.6,iron,M,4 if far else 20,steps=1 if far else 4)
            if far:continue
            sweep(b,[A(p)+[0,0,1.48*s] for p in path],.24,'839298',M,7,steps=4)
            for x in (-40,-29,-17):
                box(b,(x,4.2,0),(3.5,6,2.4),iron,M,.32,True)
                for j in (-1,1):rod(b,(x,3,0),(x+5*j,7.7,0),.62,oak,W,9)
                boss(b,(x,4.12,1.19*s),.47)
            box(b,(-26,-2.1,0),(36,8,2.86),iron,M,.31,True)
            for x in range(-43,-8,4):
                talus(b,(x,0,s*2),3.7,snow,'snow',9)
                rod(b,(x,-1,s*3),(x+.76,b.r.uniform(1,4),s*4),[1.2,.04],ice,'marble',6)
    box(b,(-28,8,0),(36,5,21),pitch,W,0 if far else .64,not far)
    box(b,(-42,16,0),(6,16,20.75),pitch,W,0 if far else .52,not far)
    for s in (-1,1):
        if far:
            rod(b,(-42,16,s*8),(-42,31,s*8),.4,oak,W,3)
            cloth(b,[[(-42,31,s*8),(-42,26,s*8)],[(-53,30,s*8),(-52,26,s*8)]],wine,F,0,True)
            with b.at((0,0,s*10)):b.extr([(-44,9),(-44,24),(-15,14),(-11,10)],2,W,pitch)
            for x in (-42,-38,-34):
                box(b,(x,15.18,s*11.5),(1.5,1.72,.24),flame,P,e=.74)
            rod(b,(-16,10,s*10),(37,7,s*10),.53,oak,W,3)
            continue
        with b.at(k=(1,1,s)):
            rim=[(-45,24),(-40,23),(-29,16),(-19,14),(-14,15),(-10,18)]
            for (u,h),(v,k) in zip(rim,rim[1:]):
                with b.at((0,0,10.3)):b.extr([(u,9),(u,h),(v,k),(v,9)],2,W,pitch)
                for i in range(10):
                    y=9.3+i*1.42
                    if y+.66>min(h,k):break
                    box(b,((u+v)/2,y,11.34),(v-u-.04,1.36,.52),b.r.choice(['765140','674636','815947']),W,.09)
            sweep(b,[(x,y,10.4) for x,y in rim],.86,iron,M,12,steps=4)
            for x in range(-44,-9,4):
                y=np.interp(x,*A(rim).T)
                box(b,(x,(y+6)/2,11.54),(.78,y-5,1),iron,M,.11)
                for h in (8,12,y-.12):boss(b,(x,h,12.04),.29,'9a8368')
            for y in (6.46,8.1,13.7):rod(b,(-45,y,11.26),(-10,y,11.26),.41,iron,M,9)
            for x in (-42,-38,-34):
                box(b,(x,15.18,11.42),(2.39,2.34,.55),ink,M,.14)
                for dx in (-.5,.5):box(b,(x+dx,15.18,11.72),(.64,1.58,.12),flame,P,e=.74)
            for i in range(22):
                x=-45+i*1.6;y=np.interp(x,*A(rim).T)
                if s>0 or i>16:
                    gem(b,(x,y+.35,10.67),(1.67,.79,1.04),snow,'snow',0,8,4)
                    rod(b,(x,y+.14,11.44),(x-.2,y-b.r.uniform(1,4),11.74),[.36,.01],ice,'marble',6)
            sweep(b,[(-33,9,10),(-30,26,5),(-30,31,0)],[.88,.69,.64],iron,M,10,steps=4)
            rod(b,(-42,23,8),(-42,32,8),.28,oak,W)
            silk(b,(-42,31,8),-11,5,wine,1,s)
            for x in (-39,-15):lamp(b,(x,15 if x==-15 else 23,8),1.54,flame,True)
            tube(b,[(-16,11,10),(-4,8,10),(9,7,10),(23,7,10),(38,8,10)],.33,'784435','leather')
    for x in (() if far else (-42,-30,-18)):
        sweep(b,[(x,14,-10),(x,24,-8),(x,29,0),(x,24,8),(x,14,10)],.46,oak,W,8,steps=4)
    def hide(x,t):
        return (x,29-8*t*t-1.38*sin((x+42)*pi/12)**2+.37*sin(t*14+x*.38)-abs(t)**8*b.r.uniform(0,3),9*t)
    cloth(b,[[hide(x,t) for t in np.linspace(-1,1,5 if far else 17)] for x in np.linspace(-42,-18,2 if far else 28)],'805948','leather')
    rod(m,O,(0,-4,0),.38,dark)
    gem(m,(0,-7,0),(3.1,4.4,3.1),flame,P,.76,5 if far else 24,3 if far else 10)
    if not far:
        for y in (-10,-4):disk(m,2.65,y,1.3,gold,M,24)
        for i in range(6):
            with spin(m,i,6):sweep(m,[(0,-10,2),(0,-7,3.15),(0,-4,2)],.22,dark,steps=3)
        for x in (-34,-24):box(b,(x,11,0),(3,2.3,17),wine,F,.4,True)
    for i in range(3):
        for s in (-1,1):
            with b.at((4+i*15,0,s*6),(0,-3*s,0)):ox(b,s,far)

def sleeper(b):
    sand='aa835d';clay='74452d'
    gem(b,(-1,2,0),(6.5,3,3.62),sand,'marble',0,10,6)
    b.colbox((-1,1,0),(11,6,6))
    b.colbox((5,1,0),(5,5,6))
    for j in range(3):
        with b.at((4+j*.61,5.21,-.01),(0,0,-21)):
            gem(b,O,(.52,.41,1.23-j*.26),gold,M,0,6,3)
    for s in (-1,1):
        gem(b,(4,.8,2*s),(3.7,1.39,1.38),sand,'marble')
        gem(b,(-4,1.5,2*s),(2.84,2.52,1.74),clay,'marble')
        for j in range(3):
            gem(b,(7,.61,2*s+(j-1)*.65),(.82,.82,.43),ivory,'marble',0,6,3)
    for i in range(11):
        with b.at((3,3,0),(360*i/11,0,0)):
            tube(b,[(1,1,0),(0,3,0),(-1.64,4,0)],[1.4,1.15,.08],clay,'marble',6)
    gem(b,(4.42,3,0),(2.6,2.44,2.83),sand,'marble',0,10,6)
    gem(b,(6.4,2,0),(1.37,1.4,1.63),ivory,'marble')
    gem(b,(7.5,2.7,0),(.54,.5,.92),dark,'marble',0,6,3)
    for s in (-1,1):
        tube(b,[(6.79,3.42,.71*s),(6.56,3.27,1.43*s),(6,3.62,2.18*s)],.14,ink,'obsidian',6)
        sweep(b,[(4,4,1.43*s),(4.5,5,2.3*s),(4,6.3,3.22*s),(2,7,3.39*s)],[.91,.75,.46,.08],gold,steps=3)
    sweep(b,[(-6,3,0),(-8,1.4,1),(-7,1,4),(-4,1,5),(0,1.2,4)],[.84,.65,.57,.46,.3],sand,'marble',steps=3)
    gem(b,(0,1.2,4),(1.6,1,1.1),clay,'marble')
    for s in (-1,1):
        for j in range(5):
            z=s*(1.47+j*.24)
            sweep(b,[(4,4.2,z*.72),(3.1,4.6,z),(2.7,3.4,z*1.45),(1.29,1.58+j*.51,z*1.41)],[.57,.64,.44,.02],clay,'marble',6,steps=2)
        gem(b,(5.57,4,2*s),(.74,.31,.4),sand,'marble')
        for j in range(3):
            with b.detail():gem(b,(7.17-j*.28,2.11-.17*j,1.27*s),(.086,.094,.096),ink,'marble',0,5,2)
    lamp(b,(5.8,0,4.7),1.22)


def suncradle(part,far):
    b=part();m=part('sun',(0,58,0))
    bronze='81462a';jade='47574a'
    gem(m,O,(16.93,)*3,'ffac34',M,.55,12 if far else 32,6 if far else 16)
    if not far:
        # courses of repoussé plates over the incandescent core
        for j in range(10):
            h=-pi/2+j*pi/10
            N=round(19*cos(h+pi/20))+2
            for i in range(N):
                a=tau/N*(i+.46*(j%2));r=m.r.uniform(17.16,17.39)
                def pt(u,v):
                    t=h+v*pi/10;R=r+.23*sin(pi*u)*sin(pi*v)
                    return polar(R*cos(t),R*sin(t),a+u*tau/N)
                c=m.r.choice(['e99728','eeac42','c87e29','e99e38'])
                cloth(m,[[pt(u,v) for v in np.linspace(.024,.978,4)] for u in np.linspace(.018,.98,4)],c,M,.22,False)
                if j==4:boss(m,pt(.13,.14),.34,honey)
    b.lathe([(15,-6),(17,1),(12,5),(8,17),(15,24),(13,29)],'redrock','895532',10 if far else 36)
    if not far:
        block(b,15,-6,4);block(b,10,4,24)
        for r,y in ((17,1),(13,5),(10,16),(15,23),(14,28)):
            shell(b,[(r-3,y-1.5),(r,y-.8),(r+.28,y+.31),(r,y+.73),(r-3,y+.85)],jade,M,36)
            band(b,r+.19,y,.52,.58,gold,M,36)
        for j in range(16):
            with spin(b,j,16):
                sweep(b,[(0,-2,18),(0,3,14),(1,7,12),(2,13,10),(1,19,10),(0,27,15)],[1.86,1.6,1.27,.72,.86,.33],bronze,'bark',6,steps=1)
                talus(b,(0,0,16),4.4,'936342','redrock',7)
    for i in range(8):
        with spin(b,i,8,22.5):
            path=[(6,8,2),(16,16,5),(32,21,10),(39,34,13),(40,49,12),(37,59,8),(29,66,3),(26,72,.55),(28,72.5,.21)]
            if i%2==0:path=[(z+(j/7)*10,y*.72,w) for j,(z,y,w) in enumerate(path)]
            def pt(p,u,off=0):
                z,y,w=p
                f=u*w
                return A((f+sin(i+y*.11)*w*.12,y+u*sin(y*.12+i)*w*.14,z+(1-u*u)*w*.32+off+.05*w*cos(u*13+y*.081)))
            if far:
                if i%2==0:gem(b,(0,2,26),(8,4,5),'aa835d','marble',0,5,3)
                for s,col in ((1,bronze),(-1,'bb6726')):
                    grid(b,[[pt(p,u*s,s*.62) for p in path] for u in (-1,-.5,0,.5,1)],col,M,.09 if s<0 else 0)
                continue
            stations=spline(path,4)
            def pos(t,u,depth):
                k=min(31,int(t));return pt(stations[k]+(t-k)*(stations[k+1]-stations[k]),u,depth)
            for side in (1,-1):
                us=np.linspace(-side,side,15 if side>0 else 9)
                v=[[pt(p,u,side*.61) for p in stations] for u in us]
                shades=[[fade((bronze if i%2 else '925737') if side>0 else 'cf7020',(.62+.56*k/32)*(.87+.19*cos(u*13+k*.13)+.26*u**8)) for k in range(33)] for u in us]
                cloth(b,v,A(shades),M,.22 if side<0 else 0,False)
            for f in (-1,1):
                sweep(b,[pt(p,f,0) for p in stations[::2]],.73,'b47d40',M,7)
            sweep(b,[pt(p,0,1.07) for p in stations],np.linspace(1.19,.09,33),'693922','bark',7)
            for s in (-1,1):
                for j in range(6):
                    t=4+j*3+b.r.uniform(-1,1)
                    pts=[pos(t+u*6,s*u,.65) for u in np.linspace(0,1,8)]
                    sweep(b,pts,np.linspace(.46,.036,8),'aa6b32',M,5)
                    with b.detail():
                        for u in (.53,):
                            tube(b,[pos(t+u*6+v*2.8,s*(u+v*.16),.68) for v in (0,.33,.66,1)],[.153,.14,.09,.01],gold,M,4)
                for j in range(4):
                    t=b.r.uniform(9,26)
                    tube(b,[pos(t-k*.62,s*(1-.088*k+.03*sin(k*6+i)),.71) for k in range(5)],[.43,.3,.22,.12,.02],'3d241c','bark',4)
            if i%2==0:
                with b.at((0,0,26),(0,25,0)):sleeper(b)
                talus(b,(0,0,26),7.8,'b58152','dirt',18)
            else:
                lamp(b,(0,0,22),2.4,flame,True)
                for j in range(7):
                    with b.at((j*1.4-4.2,0,17.4+.19*(j-3)**2)):
                        h=1.5+sin(j*pi/6)*3.4
                        sweep(b,[(0,-6,0),(0,h-.81,0),(0,h,0)],[1.3,.58,.44],jade,M,9)
                        gem(b,(0,h,0),(.56,1.31,.56),gold,M,0,7,4)
                        b.colbox((0,h/2,0),(1,h,1))

def kite(b,c,far):
    p=A([(0,11,0),(-8,2,0),(0,-13,0),(8,2,0)])
    for i in range(4):
        a=p[i];d=p[(i+1)%4];o=A((0,1,2.4))
        if far:
            b.tri([[a,d,o],[d,a,o]],None,None,F,c);continue
        def panel(u,t):
            return o+((a*(1-u)+d*u)-o)*t+[0,0,1.3*sin(t*pi)*sin(u*pi)]
        cloth(b,[[panel(u,t) for t in np.linspace(0,1,4)] for u in np.linspace(0,1,4)],fade(c,.84 if i%2 else 1.22))
        rod(b,o,a,.16,oak,W)
        rod(b,a,d,.21,gold,W)
        tube(b,[panel(.5,t) for t in np.linspace(0,1,6)],.081,ivory,F,4)
    if not far:
        for i in (1,):
            with b.at((0,-12,0),(0,i*22,64+i*8)):
                silk(b,O,-22,2.1,c,4,i)
        gem(b,(0,1,2.5),(1.3,1.9,.8),gold,M)
def violet(part,far):
    b=part();m=part('wheel',(0,39,25));q=part('kite',(0,70,34))
    purple='624562';red='9f3941'; lilac='ab8057';blue='435366'
    wheel(m,12,10,oak,gold,far);kite(q,red,far)
    rod(b,(11,63,30),(0,70,34),.15,honey)
    for i in range(9):
        a=tau*(i+.5)/9;h=60+9*cos(a*3);x,y,z=polar(32,h,a)
        col=[purple,red,blue][i%3]
        with b.at((x,0,z)):
            sweep(b,[(0,-6,0),(0,10,0),(.49,21,-.25),(-.37,39,.2),(0,h,0)],[3.7,2.1,1.94,1.55,1.04],oak,'bark',5 if far else 24,steps=1)
            rod(b,(-9,h-7,0),(9,h-7,0),.58,gold,M,4 if far else 8)
            if i:
                with b.at((0,h+1,0),(0,28*sin(a),-16*sin(3*a)),.78):
                    kite(b,col,far)
            if far:
                for x0 in (-7,7):
                    cloth(b,[[(x0+u-20*t,h-7-t*31+.36*u,t*t*5) for u in (-2,2)] for t in (0,.4,.72,1)],col)
                disk(b,4,2,7,'544649',S,5)
                continue
            b.lathe([(5,-6),(5,1),(4,2),(2.5,9)],'castle','524851',24)
            block(b,4,-6,6)
            for k,r in [(2,4.17),(7,3),(12,2.1),(h-7,1.42)]:
                rope(b,k,r,2)
            for j in range(8):
                with spin(b,j,8):
                    sweep(b,[(0,-1,4.76),(0,2,4.06),(-.17,5,3.33),(.26,9,2.45)],[.7,.68,.57,.18],b.r.choice(['675049','736052','4d4246']),'bark',7,steps=2)
                    if j in (1,2,4):
                        tube(b,[(0,7,3.28),(.36,6,3.61),(-.13,4,4.12)],[.31,.24,.08],red,F)
                        boss(b,(0,7.1,3.36),.23)
            talus(b,O,5.77,'755b57','cliff',13)
            for j in range(4):
                with spin(b,j,4):
                    sweep(b,[(0,-2,4),(0,3,3.33),(.36,10,1.94),(.19,19,1.48)],[1.25,.97,.52,.23],oak,'bark',7)
                    if j%2==0:rod(b,(0,7,3),(0,5,3.57),[.28,.15],red,F)
            for s in (-1,1):
                rod(b,(0,h-16,0),(s*8,h-7,0),.24,oak)
                with b.at((s*7,h-7,0),(0,16,80 if i==0 else 49)):
                    silk(b,O,-33,4.6,col,7,s+i)
            for j in range(3):
                with spin(b,j,3):
                    rod(b,(0,0,7),(0,16,1),[.65,.24],gold)
                    if j==0:lamp(b,(0,0,7),1.56,flame,i in (0,3,5,8))
        if far:continue
        for j in (1,):
            t=a+j*tau/9
            other=polar(32,53+9*cos(t*3),t)
            path=[polar(32,y-7,a)*(1-u)+other*u+[0,-sin(pi*u)*8,0] for u in np.linspace(0,1,12)]
            tube(b,path,.18,oak,W,5,0)
    # taut warp and interlaced, folded weft
    if far:
        for i in range(9):
            a=tau*(i+.5)/9
            rod(b,polar(32,53+9*cos(a*3),a),polar(32,53+9*cos((a+tau/9)*3),a+tau/9),.6,gold,M,3)
        grid(b,[[(-24,52,-4),(24,52,-4)],[(-22,22,-4),(22,22,-4)]],purple,F,0,True)
        return
    for i in range(5):
        with b.at((6*(i-2),0,6-abs(i-2)*2)):
            disk(b,2.24,-2.67,6.66,oak,W,10)
            block(b,1.88,-6,4,2)
            disk(b,1.61,2,3.5,[red,purple,lilac,blue,red][i],F,10)
            for j in range(3):disk(b,1.69,1+j*.91,.21,gold,M,8,0)
            disk(b,2.24,3.8,.46,oak,W,10)
            lamp(b,(0,4,0),.95)
    for s in (-1,1):
        sweep(b,[(s*32,-1,5),(s*30,12,5),(s*30,23,-5)],[1.54,1.12,.88],oak,W,12)
    for y in (22,56):
        rod(b,(-34,y,-5),(34,y,-5),.95,gold)
    for i in range(17):
        x=2.65*(i-8)
        rod(b,(x,22,-5),(x,56,-5),.28,ivory,F,5,0)
    for j in range(11):
        y=23+j*2.9
        pts=[(2.65*(i-8),y,-5+.84*(-1)**(i+j)) for i in range(17)]
        cloth(b,[[p,A(p)+[0,2.64,0]] for p in spline(pts,2)],[blue,purple,red][j//4],F,0,True)
    rod(b,(0,39,-6),(0,39,25),1.1,gold)
    for s in (-1,1):
        rod(b,(s*30,12,5),(s*30,55,-5),.66,oak,W)
        rod(b,(s*30,54,-5),(0,39,12),.36,gold)


def highwinter(part,far):
    b=part(); m=part('wheel',(-3,66,4.5))
    stone='343844'; snow='d4e1df'; blue='72a4b1'
    wheel(m,13.4,12,'4e636c','946f4c',far)
    for s in (-1,1):
        x=s*30
        if far:box(b,(x,42,0),(16,96,18.8),stone)
        else:
            with b.at((x,0,0)):
                box(b,(0,37,0),(15.8,86,19),stone,'castle',.7,True)
                for face in range(4):
                    with spin(b,face,4):
                        courses(b,15.8 if face%2==0 else 19,1,91,9.5 if face%2==0 else 7.9,'474951','castle',7,4.6)
                talus(b,O,10.22,snow,'snow',28)
                for y in range(0,91,15):
                    box(b,(0,y,0),(18,2,21),dark,'castle',.28)
                    box(b,(0,y+1,0),(18.4,.81,21.3),snow,'snow',.19)
                    if y>=75:continue
                    for j in (-1,1):
                        box(b,(j*6.1,y+7.5,0),(2.6,14,21), '4b5059','castle',.32)
                        with b.at((0,y+7,9.77*j),k=(1,1,j)):
                            box(b,O,(4,10,.54),ink,'castle',.16)
                            for side in (-1,1):box(b,(side*1.73,0,.42),(1.29,10,1.48),stone,'castle',.21)
                            box(b,(0,-4.7,.62),(5,.73,2),snow,'snow',.13)
                            box(b,(0,0,.31),(1.33,7,.17),flame if y in (0,45) else ice,P,e=.72 if y in (0,45) else .04)
                            rod(b,(0,-3.6,.62),(0,3.6,.62),.12,dark)
                for i in range(8):
                    with spin(b,i,8):
                        with b.at((0,0,12),(12,0,0)):
                            H=10+i%3*2.7
                            for q in range(5+i%3): # a stand of clear ice, every face of it flat and every one catching something else
                                w=q*2.4+i;L=H*(1. if q==0 else b.r.uniform(.28,.72));d=0 if q==0 else b.r.uniform(1.5,3.3)
                                crystal(b,(d*sin(w),-2.2,d*cos(w)*.6),(.16*d*sin(w)+b.r.normal()*.05,1,.10*d*cos(w)+.10),L+2.2,(1.35 if q==0 else .62+.055*L),['9ccfe4','c6ecf8','7fb6d2','b2dcee'][(i+q)%4],.10,6)
                            b.rock((.3,-.6,.5),(3.4,1.5,2.1),'snow',snow,2)
                block(b,13,-6,5)
        for i in range(2 if far else 9):
            t=i/(2 if far else 9);a=t*pi/2;u=(i+1)*pi/(4 if far else 18)
            def arch(r,d):return (s*r*cos(d),73+r*sin(d))
            b.extr([arch(22,a),arch(22,u),arch(32,u),arch(32,a)],20, 'castle',stone if i%2 else '4a5058')
            if not far:
                for j in (-1,1):
                    with b.at((0,0,10*j)):
                        for R,w,c in [(22,2.6,'62636b'),(25,.56,ice),(30,1.4,dark)]:
                            b.extr([arch(R,a),arch(R,u),arch(R+w,u),arch(R+w,a)],.93,M,c,emit=0)
    for s in (-1,1):
        # spandrel between arch, buttress and trough
        b.extr([(s*24,93),(s*30,73),(s*38,73),(s*38,93)],19.5,'castle',stone)
    box(b,(-6,99,0),(88,12,20.65),stone,'castle',0 if far else .65,not far)
    box(b,(-5,106,0),(87,2.4,21),snow,'snow')
    if not far:
        rod(b,(-3,66,-3),(-3,66,7.8),2.34,dark)
        for s in (-1,1):
            rod(b,(-3,66,-2),(-3+s*11,96,-2),[1.2,2],dark)
            rod(b,(-3,66,-.86),(-3+s*11,96,-.86),.27,ice,P,6,0)
        for i in range(13):
            x=-46+6.7*i
            box(b,(x,108,-9),(6,4+sin(i)*1.8,3),stone,'castle',.35)
            box(b,(x,110+sin(i)*.9,-9),(6.23,.76,3.42),snow,'snow',.18)
            if x>0:box(b,(x,110.24,9),(6.32,.72,3.42),snow,'snow',.2)
            if x>0:box(b,(x,108,9),(6,4,3),stone,'castle',.35)
            rng=b.r
            for j in range(3):
                rod(b,(x+j*1.6,106,10),(x+j*1.6,104-rng.uniform(3,15),10),[1.35,.06],snow,P)
        with b.at((33,0,-1)):
            spiral(b,21,6,90,3.75,'adbec4','snow',stone,180)
            for i in range(60):
                a=pi+i*pi/8;y=1.5*i
                rod(b,polar(8,y-5,a),polar(22,y-.9,a),[1.45,.58],dark)
        with b.at((33,0,-1)):
            box(b,(17,89,-3.94),(12,2,8),stone,S,.16,True)
            lamp(b,(13,90,-4),1.72)
        for j in range(6):
            with b.at((7+1.66*j,0,13-1.3*j),(0,37,0)):
                crystal(b,(0,-.6,0),(.08*sin(j*2.),1,.06*cos(j*3.)),3.6+j*.76,.62,ice,.10,6);crystal(b,(.7,-.5,.3),(.3,1,.16),1.9+j*.2,.36,'c6ecf8',.10,6);crystal(b,(-.6,-.5,.35),(-.28,1,.2),1.5,.33,'9ccfe4',.10,6)
                b.colbox((0,1,0),(1.72,3,1.76))
        for j in range(5):
            box(b,(-50-j*.8,94+2.5*j,0),(4+j*1.5,2.55,19-j),stone,'castle',.24)
            rod(b,(-51-j*1.8,105,4),(-52-j*1.8,93-3*j,4),[2,.09],ice,P,6,.03)
        for x in (-38,-33,0,5):lamp(b,(x,0,30),1.65,flame,True)
        with b.at((30,0,11)):
            talus(b,O,4,'c1d3d4','snow',14)
            for j in (-1,1):
                lamp(b,(j*3.84,.13,1.58),1.44)
                b.rock((j*3.84,0,1.58),(1.4,.73,1.25),'snow',snow,1)
    # Split frozen fan. Its crest folds over the near parapet.
    for i in range(6 if far else 19):
        t=i/(5 if far else 18);x=-34+29*t;z=16+2.7*sin(i*2.1)
        path=[(x,106,2),(x,106,10),(x,101,z),(x-1,78,z+2),(x-4,28,z+5),(x*1.18,8,z+10),(x*1.25,-6,z+18)]
        if far:sweep(b,path,[5,5,5,5,5,8,11],blue,P,5,steps=2)
        else:
            r=b.r.uniform(1.48,2.62)
            col=['64919f','9abac0','47788a','b7ced1','7cabb2'][i%5]
            sweep(b,path,[r,r*1.18,r,r*.83,r*1.2,r*1.67,r*2.5],col,'marble',10,.035,steps=3,colors=[snow,snow,ice,col,col,ice,snow])
            if i%3==0:
                sweep(b,[A(p)+[0,0,.71] for p in path],[r,r*1.1,r,r*.93,r*1.2,r*1.5,r*2.3],ice,P,6,steps=2,kind='g')
            for j in range(3):
                y=100-j*31+b.r.uniform(-6,3);u=z+4+(100-y)*.13
                fall=rng.uniform(9,32)
                sweep(b,[(x-j,y+6,u-4),(x-j,y,u-1.28),(x-j-.2,y-3,u),(x-j-1,y-fall,u+1)],[.45,r*.68,r*.64,.025],col,'marble',6,.04,colors=[col,ice,col,snow])
            b.rock((x*1.25,1,z+12),(6,6,7),'snow',snow)
            b.colbox((x*1.25,0,z+11),(6,9,10))
    if not far:
        for y in range(0,100,10):b.colbox((-21,y+4,24-y*.08),(34,10,8))
    else:
        tube(b,[A((33,0,-1))+polar(21,90*t,pi+tau*3.75*t) for t in np.linspace(0,1,54)],2.11,'8598a3',S,3)


def bonewhite(part,far):
    b=part();m=part('censer',(0,41,0))
    bone='c9b994';shadow='6c5441';ruby='945637';lapis='536760';peach='c89154'
    def rib(x,s):
        u=1-.33*(x/70)**2
        return [A((x+q,y*u,s*z*u)) for q,y,z in [(0,-9,24),(-1,3,22),(-2,12,24),(-1,23,23),(1,32,18),(2,40,8),(0,45,0)]]
    for i in range(13):
        x=-66+i*11
        for s in (-1,1):
            p=rib(x,s)
            if far:
                if i%2==0 or i in (1,5,7,11):tube(b,p,[3,3,2.6,2.4,2.45,2,2.8],bone,'marble',3)
                if i<12 and i not in (0,5,6,11):grid(b,[[row[k] for k in (1,2,3,4,5,6)] for row in (p,rib(x+11,s))],peach if i%3 else ruby,P,.14,True)
                continue
            # Flared joints turn into a narrow keel at the crown.
            rr=[3.77,3.05,2.24,2.11,1.94,1.6,2.54]
            sweep(b,p,rr,bone,'marble',12,steps=4,colors=[shadow,'846343','c5aa7b','d6c39b',bone,'af946d','d9c6a0'])
            sweep(b,[p[0]+[0,0,6*s],p[1]+[0,2,5*s],p[2],p[3]+[0,4,s*4]],[2.72,2.19,1.4,.06],bone,'marble',10,steps=4,colors=[shadow,'ae926e',bone,'73624c'])
            talus(b,p[1]*[1,0,1]+[0,0,s*3],4.92,'806248','dirt',9)
            # Fissures and marrow pits clustered toward the porous joint
            with b.detail():
                for j in range(2):
                    a=b.r.uniform(-1.7,1.7)
                    pts=[p[1]+[a+.24*sin(t*9+j),t*7,s*(2.9+t*1.13-.18*a*a)] for t in np.linspace(0,1,7)]
                    tube(b,pts,np.linspace(.19,.012,7),shadow,'marble',4)
                for j in range(5):
                    x1=b.r.uniform(-1.64,1.64)
                    y1=b.r.uniform(-1.55,2.5)
                    u=b.r.uniform(.076,.21)
                    gem(b,p[1]+[x1,y1,s*(3.01-.196*x1*x1+.07*y1)],(u,u*1.8,.15),shadow,'marble',0,5,2)
            b.colbox(p[1],(4,15,5))
            b.colbox(p[1]+[0,-1,5*s],(4,9,4))
            if i in (0,5,6,11,12):
                if i<12:
                    d=rib(x+11,s)
                    sweep(b,[p[3],p[4],(p[5]+d[5])/2,d[4],d[3]],[1,1.24,1.46,1.24,1],bone,'marble',7,steps=3)
                    rod(b,(p[5]+d[5])/2,(p[3]+d[3])/2,.13,gold)
                    gem(b,(p[3]+d[3])/2,(1.36,2.71,1.35),peach,P,.41,8,4)
                continue
            d=rib(x+11,s)
            # glass set in stepped lozenges, one radiant eye per bay
            def pt(t,h):
                k=min(5,int(h));f=h-k
                return (p[k]*(1-t)+d[k]*t)*(1-f)+(p[k+1]*(1-t)+d[k+1]*t)*f
            for k in range(1,6):
                for j in range(2):
                    h=k+j*.5
                    for u in range(4):
                        patched=b.r.random()<.14
                        col=b.r.choice([shadow,lapis,'817159']) if patched else b.r.choice([peach,'ba8244','d5ac70','976135'])
                        grid(b,[[pt(t,v) for t in (u/4,(u+1)/4)] for v in (h,h+.5)],col,'leather' if patched else P,0 if patched else (.23 if i==3 or i==9 else .053),True)
                        if patched and u in (1,2):
                            for v in (h+.11,h+.36):boss(b,pt((u+.2)/4,v),.18,gold)
                            rod(b,pt(u/4,h),pt((u+1)/4,h+.5),.099,dark,M,4)
            for j in (1,2,3,4,5):
                rod(b,p[j],d[j],.23,shadow,M,5)
            for t in (.25,.75):
                tube(b,[pt(t,h) for h in range(1,7)],.21,gold,M,5)
            for h in (1.5,2.5,3.5,4.5,5.5):
                rod(b,pt(0,h),pt(1,h),.12,shadow,M,4)
            box(b,pt(.5,1)-[0,3,0],(11,6,2),shadow,'marble',0,True)
            if i%3==0:lamp(b,pt(.5,1)-[0,2.23,3*s],1.44)
    path=[rib(x,1)[-1] for x in range(-66,67,11)]
    sweep(b,path,3,shadow,'marble',4 if far else 24,steps=1 if far else 2)
    rod(m,O,(0,-22,0),.31,gold)
    gem(m,(0,-25,0),(3.4,4.4,3.4),flame,P,.9,5 if far else 10,3 if far else 6)
    if far:return
    for y,r in ((-28,2.5),(-26,3.61),(-23,3.46),(-21,1.62)):disk(m,r,y,1,gold,M,12)
    for i in range(6):
        with spin(m,i,6):
            tube(m,[(0,-29,1),(0,-25,3.4),(0,-22,3),(0,-15,0)],.25,shadow,M,5)
    for s in (-1,1):
        with b.at((s*66,21,0),(0,90*s,0)):
            with b.at(O,(90,0,0)):
                for R in (4,10):band(b,R,0,.78,1.25,bone,'marble',24)
            for j in range(12):
                with b.at(O,(0,0,30*j)):
                    gem(b,(0,6,0),(1.53,4.42,.61),[ruby,peach,lapis][j%3],P,.14,6,2)
                    rod(b,O,(0,10,-.52),.23,gold)
            gem(b,O,(3.61,3.61,1.43),flame,P,.7)
            for j in (-1,1):
                tube(b,[(0,10,0),(j*10,7,0),(j*15,0,0),(j*18,-13,0)],1.4,bone,'marble')
                rod(b,(j*10,1,0),(j*16,1,0),.66,gold)
    for p in path:
        gem(b,p,(4.5,4.68,5),bone,'marble',0,10,5)
        for s in (-1,1):sweep(b,[p,p+[0,1,s*4],p+[0,6,s*6]],[1.9,1.24,.05],bone,'marble',7,steps=2)
    # Spine processional path through the nave
    for i in range(25):
        x=(i-12)*5.4
        box(b,(x,-2.43,0),(5.38,7.14,8),bone,'marble',.12,True)
        for s in (-1,1):
            with b.detail():box(b,(x,1.15,s*3.51),(5.38,.067,.33),gold,M)
            with b.at((x,1.12,2.86*s)):
                for j in (-1,1):
                    rod(b,(0,.024,-s*.19),(1.55*j,.024,s*.19),.036,shadow,M,4)
            if i%5==0:talus(b,(x,0,s*15),3.14,'74543c','dirt',9)
            if i%3==0:
                box(b,(x,.44,s*9),(2,1.7,7),shadow,'marble',.21,True)
                if i in (3,9,15,21):lamp(b,(x,0,s*5),1.55,flame,i in (9,15))
    for s in (-1,1):stair(b,(s*70,0,0),90*s,7.8,1.14,2.55,bone,'marble')



def hut(b,p,k=1):
    with b.at(p,k=k):
        box(b,(0,2.5,0),(6,5,6),'905842',W,.13,True)
        b.extr([(-4,4.9),(0,9.2),(4,4.9)],7.5,'slate','324964')
        box(b,(2,7,-1),(1,4,1),dark,'castle',.1)
        for j in (-1,1):
            for k in range(4):
                t=(k+.5)/4
                with b.at((4*j*t,9.34-4.3*t,0),(0,0,-47*j)):
                    box(b,O,(1.56,.34,7.81),b.r.choice(['3b494d','31404a','42505e']),'slate',.09)
        for s in (-1,1):
            for j in (-1,1):
                rod(b,(0,9.25,3.76*s),(j*4.32,4.6,3.76*s),.26,gold)
                box(b,(2.75*j,2.5,3*s),(.4,5,.36),oak,W)
                box(b,(1.87*j,2.6,3.07*s),(1.03,1.46,.18),flame,P,e=.74)
                box(b,(2.99*s,2.6,j*1.4),(.2,1.84,1.43),honey,P,e=.26)
            box(b,(0,1.6,3.07*s),(1.56,3.22,.24),dark,W,.09)
            gem(b,(0,6,3.8*s),(.68,.68,.19),copper,M,0)
        lamp(b,(1.24,0,3.58))
def skerrow(part,far):
    b=part();m=part('boat',(28,44,5))
    iron='39434a'; rust='834830'
    with b.at((0,85,0),(90,0,0)):
        band(b,11,0,6,8,iron,n=12 if far else 40)
        if not far:
            for s in (-1,1):
                band(b,11,s*4,.84,.36,gold,n=40)
                for i in range(16):
                    with spin(b,i,16):gem(b,(0,s*4,11),(.68,.37,.68),copper,M,0,8,4)
    box(b,(0,36,0),(12,84,12),iron,M,0 if far else .82,not far)
    box(b,(0,66,0),(59,7,10),iron,M,0 if far else .72,not far)
    for s in (-1,1):
        with b.at(k=(s,1,1)):
            path=[(0,6,0),(13,8,0),(26,14,0),(37,23,0),(42,32,0)]
            sweep(b,path,6,iron,M,5 if far else 24,steps=1 if far else 5)
            b.extr([(31,32),(46,46),(51,24)],10,M,iron)
            if far:continue
            for z in (-1,1):
                sweep(b,[(x,y,5.75*z) for x,y,_ in path],.47,rust,M,8,steps=5)
                with b.at((0,0,z*5)):
                    b.extr([(35,31),(45,41),(48,26)],.57,M,green)
                    b.extr([(40,31),(45,38),(45,28)],.69,M,rust)
            for x,y in [(12,9),(23,14),(33,21),(42,28)]:
                b.colbox((x,y/2-1,0),(10,y+10,10))
            for t in (-1,1):
                with b.at((0,0,0),k=(1,1,t)):
                    for x in (8,12,16,22,26):
                        slab(b,(x,66,5),(3.94,6.54,.76),iron,M)
                        for y in (64.13,67.84):boss(b,(x+1.05,y,5.44),.39,rust)
                    for x,y,z0 in spline(path,4)[2:-1:2]:
                        boss(b,(x,y+1.04,5.9),.4,'997355')
            for x in (19,27):
                box(b,(x,66,0),(2.1,8.2,11),rust,M,.31)
            box(b,(19,21,0),(20,1.3,14),oak,W,.2,True)
            for x in (12,19,26):
                for j in (-1,1):rod(b,(x,20.5,6*j),(x-3,9,3*j),.46,oak,W)
            hut(b,(14,21.65,-1),1.15);hut(b,(23,21.65,-2),.92)
            for x in (10,27):lamp(b,(x,21.65,6),1.31,flame,x==10)
            for i in range(5):
                x=22+i*6
                b.rock((x,-1,-1),(9,4+2*i,8),'cliff','54616b')
                b.colbox((x,-3+i,0),(6,7+2*i,11))
    # Chain falls across the back in alternating planes
    for i in range(9):
        x=-5-i*5;y=93-11.6*i;z=-7-i*5
        # The link's long axis points to the next crown, independent of the twist.
        with b.at((x,y,z),(degrees(atan2(5,11.6)),0,-degrees(atan2(5,math.hypot(5,11.6))))):
            with b.at(O,(0,90*(i%2),0)), b.at(O,(90,0,0),(1,1,1.52 if far else 1)):
                if far:band(b,5.4,0,2.6,3.2,rust if i%3 else iron,n=10)
                else:
                    sweep(b,[(5.4*sin(t),0,8.34*cos(t)) for t in np.linspace(0,tau,41)],1.57,rust if i%3 else iron,M,12,cap=False)
                    for j in (-1,1):
                        sweep(b,[(5.4*j,0,z) for z in (-1.1,-.75,.5,.94)],[1.5,1.84,1.83,1.5],iron,M,12)
        if i>=7 and not far:b.colbox((x,y,z),(9,13,9))
    if far:
        rod(b,(28,66,5),(28,44,5),.62,gold,M,3)
        rod(m,O,(0,-5,0),.61,gold,M,3)
        for s in (-1,1):
            if s==1:
                with b.at((18,10.8,26.5),(33.2,0,0)):box(b,O,(4.8,1.37,39.6),oak,W)
                for z in (14,22,30):
                    rod(b,(18,0,z),(18,(43-z)*.65,z),.85,oak,W,4)
                cloth(b,[[(-28,4,11),(-28,6.8,15.5),(-28,4.5,21)],[(-10,4,11),(-10,6.8,15.5),(-10,4.5,21)]],green)
                for x in (-27,-11):rod(b,(x,0,15.5),(x,6.8,15.5),.44,oak,W,4)
            gem(b,(s*33,1,-1),(19,8,8),'54616b','cliff',0,7,4)
            box(b,(s*19,21,0),(19,2,13),oak,W)
            for x in (14,23):
                box(b,(s*x,24,0),(7,5,7),oak,W,e=0)
                box(b,(s*x,24.3,3.55),(1.4,1.58,.26),flame,P,e=.7)
                b.extr([(s*x-4,26),(s*x,31),(s*x+4,26)],8,'slate',dark)
    if not far:
        for y in (6,14,53,61,71,75):
            box(b,(0,y,0),(13,2,13),rust,M,.32)
            box(b,(0,y+.38,0),(13.2,.25,13.2),gold,M)
        for s in (-1,1):
            for axis in (0,1):
                with b.at(O,(0,90*axis+90*(1-s),0)):
                    for i in range(9):
                        y=4.3+i*7
                        if 17<y<23:continue
                        for j in (-1,1):
                            slab(b,(j*2.91,y,6),(5.78,6.94,.42),b.r.choice([iron,'465057','373d42']),M)
                            for a in (1.2,4.52):
                                boss(b,(j*a,y+2.59,6.27),.33,rust)
                                if b.r.random()<.72:
                                    rod(b,(j*a,y+2.38,6.21),(j*a+.23,y-b.r.uniform(0,3),6.19),[.25,.02],rust,M,5)
                    for j in range(12):
                        x=b.r.uniform(-5,5)
                        y=b.r.uniform(.53,5)
                        r=b.r.uniform(.3,.81)
                        gem(b,(x,y,6.32),(r,r,r*.68),'a99174','cliff',0,7,4)
                        gem(b,(x,y,6.32+r*.6),(r*.5,r*.6,r*.25),dark,'cliff',0,6,3)
                        sweep(b,[(x,y,6.47),(x+.24,y-1,6.7),(x-.28,y-2.24,6.72),(x-.17,y-3.51,6.56)],[.19,.28,.18,.03],'516143','leather',5,steps=2)
            for i in range(26):
                x=i-12.5;y=21.58-2.05*cos(x*pi/25)
                box(b,(x,y-.21,9*s),(.96,.42,4.4),'896344',W)
                b.colbox((x,y-.21,9*s),(1.006,.42,4.4))
                if i%4==0:box(b,(x,y+.48,10.92*s),(.23,1.6,.23),oak,W)
            for z in (7.14,10.92):
                tube(b,[(x,22.81-2.05*cos(x*pi/25),z*s) for x in range(-13,14)],.14,gold)
            for x in (-14,14):box(b,(x,21.1,7.5*s),(4,1,6),oak,W,.12,True)
        rod(b,(28,66,5),(28,44,5),.29,gold)
        stair(b,(18,0,43),0,4.6,21.58,33,'a1714e',W)
        box(b,(18,21,8),(6,1.16,5),oak,W,.14,True)
        for s in (-1,1):
            x=18+2.16*s
            for y in (1.22,-.49):rod(b,(x,y,43),(x,y+21.58,10),.14 if y>0 else .38,gold if y>0 else oak,W)
            for j in range(12):
                z=43-3*j;y=21.58*j/11
                box(b,(x,(y-4.62)/2,z),(.47,y+7.38,.47),oak,W,0,True)
                if j in (1,10):lamp(b,(x,y+1.38,z),.82)
                if j:rod(b,(x,y-6,z),(x,y-2.4,z+3),.21,oak,W)
        # Net shed beneath the western village, with a line of barrel hoops
        for s in (-1,1):
            x=-19+s*8.6
            box(b,(x,1.2,15.5),(.55,14.4,.56),oak,W,.09,True)
            lamp(b,(x,8.4,15.5),1.03)
            tube(b,[(x,6.3,15.5),(x,4.5,20.5),(x,1.4,23)],.17,oak)
            box(b,(x,.2,23),(.66,3,.67),oak,W,.09,True)
        for j in range(9):
            x=-28+j*2
            grid(b,[[(u,4.2,11),(u,6.8,15.5),(u,4.52,20.5),(u,3.93,20.63)] for u in (x,x+2)],fade(green,.91+.12*sin(j)),F,0,True)
        for z,y in ((11,4.2),(15.5,6.68),(20.5,4.46)):rod(b,(-28,y,z),(-10,y,z),.18,oak,W)
        # A drying net hanging from the front stringer
        def net(u,v):
            return (-27+u,4.48-v*(2.1+.59*sin(.62*u))-.17*sin(u),20.68-.65*v+.21*sin(u))
        with b.detail():
            for u in range(15):
                for s in (-1,1):
                    tube(b,[net(u+v*s*1.3,v) for v in np.linspace(0,1,6)],.054,'b08b66','leather',4)
            for v in (0,.5,1):tube(b,[net(u,v) for u in np.linspace(0,14,25)],.08,oak,'leather',5)
        for u in range(0,15,3):
            gem(b,net(u,1),(.29,.48,.32),rust,'leather',0,7,4)
        lamp(b,(-12,.04,19),1.32,flame,True)
        lamp(b,(-26,0,21),1.37,flame,True)
        for j in range(4):
            x=-25+j*4
            for k in range(2):
                with b.at((x,0,14+k*3)):
                    b.lathe([(.94,-6),(.93,0),(1.12,1),(.93,2.15),(.84,2.35)],W,oak,16)
                    b.colbox((0,0,0),(1.81,4.6,1.81))
                    for y in (.33,1.72):disk(b,1.14,y,.21,iron,M,14)
        b.rock((0,-1,0),(12,7,11),'cliff',dark)
        block(b,11,-6,5)
        talus(b,O,13,'56605a','cliff',36)
        for x in (-24,-12):talus(b,(x,0,14),3.6,'726354','gravel',14)
    # Lifeboat suspended at the sling apex
    m.loft([((-8,-3,0),.12,.2),((-5,-5,0),2.2,2.6),((4,-5,0),2.2,2.6),((8,-2,0),.14,.2)],W,oak,5 if far else 24,True)
    if not far:
        for s in (-1,1):
            for j in (-1,1):rod(m,O,(5*s,-4,1.69*j),.16,gold)
        box(m,(0,-3.25,0),(10,.55,4.3),gold,M,.17)
        for x in (-3,3):lamp(m,(x,-3,0),1.26)



def causeway(b,i): # six-sided columns, as a lava flow leaves them, stepping up to the foot of a pillar from every side but the one the stair goes through; they can be climbed
    R=1.34
    for u in range(-13,14):
        for w in range(-14,15):
            x=(u+.5*(w%2))*R*1.732;z=30+w*R*1.5;d=(x*x+((z-31)*.92)**2)**.5
            if d<9 or d>21 or abs(x)<5 and z<26 or z<17 or x*x+z*z<23**2:continue
            n=.5+.5*sin(x*.7+i*2.1)*cos(z*.55-i)
            if d>13+8*n:continue
            h=max(.28,round((7.2*(1-(d-9)/(4.5+7.5*n))**1.5 if d<13.5+7.5*n else .3)+b.r.uniform(-.5,.5),1));m=b.r.random();c=fade(['6b6873','5c5a66','77717b','686a62'][int(m*4)],b.r.uniform(.86,1.14));t=b.r.uniform(-.05,.05)
            with b.at((x,0,z)):
                shell(b,[(R*.97,-3.5),(R*.97,h-.16),(R*.84,h)],c,'basalt',6);shell(b,[(R*.84,h),(.02,h-.05)],fade('7d8058' if m>.62 else c if isinstance(c,str) else '7b7780',1.),'mossrock' if m>.62 else 'basalt',6)
            if h>.4:b.colbox((x,h*.5-.6,z),(R*1.66,h+1.2,R*1.66))
def stormcrown(part,far):
    b=part();m=part('heart',(0,86,0));q=part('orbit',(0,86,0))
    arc='889cbd'; core='bf98de'; black='57535f'
    gem(m,O,(16,21,16),core,P,.55,8 if far else 32,4 if far else 18)
    with q.at(O,(29,0,0)):
        band(q,25,0,2,2.1,gold,n=10 if far else 48,e=0)
        if not far:
            band(q,26,0,.3,.77,arc,P,48,.44)
            for i in range(12):
                with spin(q,i,12):
                    gem(q,(0,0,25),(1.78,4,1.78),copper,M,0,7,3)
                    gem(q,(0,0,26),(1.22,1.8,1.35),arc,P,.18,6,3)
    if not far:
        for i in range(7):
            with spin(m,i,7):
                sweep(m,[(0,-23,1),(2,-12,12),(0,0,15),(-2,12,12),(0,23,1)],[.3,4.78,6.38,4.75,.3],black,'obsidian',11,steps=4)
                sweep(m,[(0,-17,9),(-1,0,19.1),(-2,16,10)],.35,core,P,5,.65,steps=5)
                gem(m,(0,0,18.85),(1.7,4,1.7),gold,M,0,8,4)
    for i in range(7):
        with spin(b,i,7,180):
            h=130-23*sin(pi*i/7)
            path=[(0,-6,29),(0,15,31),(0,47,34),(0,h-31,45),(0,h-14,51),(0,h,51)]
            sweep(b,path,[11,8,4,4.25,2.64,.1],copper,M,6 if far else 24,steps=1 if far else 3,colors=[black,black,'694739',copper,'a87653','ccae78'])
            if far:
                with spin(m,i,7):sweep(m,[(0,-21,1),(2,-12,12),(0,0,15),(-2,12,12),(0,21,1)],[.3,4.78,6.38,4.75,.3],black,'obsidian',5)
                tube(b,path[:3],[12.3,9.3,5.9],black,'basalt',4)
                gem(b,(0,h-11,51),(3.44,6,3.44),green,M,0,4,2)
                continue
            sweep(b,path[:3],[11,9.6,5.4],black,'basalt',24,steps=4)
            with b.at((0,0,30)):
                for j in (0,1,2,3,7,8,9):
                    with spin(b,j,10):
                        H=b.r.uniform(12,28)
                        sweep(b,[(0,-4,10),(0,4,9),(0,H*.73,8),(0,H,6)],[3.41,3.2,2.32,.3],black,'basalt',7,steps=2,colors=['4b4853','6b6774','7a7480','a98a6c'])
                        if j%3==1:
                            sweep(b,[(0,-2,12),(0,4,12),(0,9,10)],[.91,.63,.07],copper,M,8)
                            boss(b,(0,4,12.53),.56,gold)
            b.colbox((0,7,30),(15,26,16))
            for s in (-1,1):
                sweep(b,[(s*9,-6,35),(s*8,7,34),(s*4,22,33),(s*3,49,36),(s*3,h-30,48),(s*7,h-16,54),(s*8,h-9,55)],[4.2,3,2.5,1.65,1.9,1.1,.08],'896649',M,8,steps=3)
                sweep(b,[(s*8,-3,26),(s*8,6,27),(s*3,21,26),(s*3,43,30),(s*3,h-29,41)],[1.2,1,.67,.62,.32],green,M,6,0,steps=2)
            for y,z,r in [(4,30,11.9),(16,31,10.4),(46,34,6.8),(h-29,46,6.5),(h-18,50,4.75)]:
                with b.at((0,y,z),(9,0,0)):
                    shell(b,[(r-2,-1.9),(r,-1.31),(r+.17,-.92),(r+.17,.73),(r,1.32),(r-2,1.95)],green,M,24)
                    sweep(b,[(0,.43,0),(0,.94,0)],r+.27,'907655',M,24,cap=False)
                    sweep(b,[(0,-.95,0),(0,-.62,0)],r+.24,'907655',M,24,cap=False)
                    for k in range(18):
                        with spin(b,k,18):gem(b,(0,-.1,r+.2),(.34,.46,.16),arc if k%3==0 else '2f6a60',P if k%3==0 else M,.35 if k%3==0 else 0,6,3)
            gem(b,(0,h-10,51),(3.18,6,3.18),green,M,0,9,4)
            for s in (-1,1):
                with b.at((s*8,0,39),(0,s*22,0)):
                    b.lathe([(1.46,-6),(1.32,2),(.76,4),(.54,6)],M,green,12)
                    gem(b,(0,6,0),(.85,2.4,.86),arc,P,.14,7,3)
                    b.colbox((0,1,0),(2,7,2))
                    for k in (1.3,3.5,5.4):disk(b,1.35-.1*k,k,.43,gold,M,8)
            causeway(b,i)
            for s in (-1,0,1): # the storm runs down the pillars when it has to
                pts=[(s*2.5+.35*sin(y*.31+s+i),y,z+.1) for y,z in [(9,41.3),(14,40.9),(21,39.6),(28,38.4),(36,38.0),(44,38.6),(h-44,42.9),(h-33,47.2)]]
                sweep(b,pts[:6] if s else pts,[.05,.20,.27,.27,.20,.05] if s else [.05,.24,.34,.34,.34,.34,.25,.05],'a566e0',P,6,.34,steps=3)
            for j in range(6):
                with b.at((0,5,30),(9,0,0)),spin(b,j,6):
                    for k in (-1,1):boss(b,(k*1.4,-.7,11.97),.47,'917655')
            if i in (2,4):lamp(b,(0,0,44),1.87,flame)
    for i in range(7):
        a=pi+tau*i/7;d=pi+tau*(i+1)/7
        def pt(t):
            return polar(46,130-23*sin(pi*t/7)-30,pi+tau*t/7)
        if far:
            tube(b,[pt(i),polar(42,60,(a+d)/2),pt(i+1)],1.65,gold,M,3,0);continue
        for j in range(2):
            path=[(1-t)*pt(i)+t*pt(i+1)+polar(j*3,(-18+j*8)*sin(pi*t)+.62*sin(4*pi*t),a+t*(d-a)) for k,t in enumerate(np.linspace(0,1,11))]
            tube(b,path,1.38-j*.68,gold if j==0 else black,M,7,.03*j)
            if j==0:tube(b,[p+polar(1.15,.2,a+k*(d-a)/10) for k,p in enumerate(path)],.34,arc,P,5,.05)
    if far:
        disk(b,18,-2,8,black,'basalt',12)
        gem(b,(0,9,0),(4,3.7,4),core,P,.28,7,4)
        for i in range(7):
            with spin(b,i,7):rod(b,(0,2,6),(0,14,6),[1.27,.13],copper,M,4)
        return
    disk(b,18,-2,8,black,'basalt',28);block(b,18,-6,2,8)
    for r in (17,13,9):
        band(b,r,2,.63,.18,gold,n=32)
        band(b,r-.58,2,.16,.16,arc,P,32,.12)
    for i in range(7):
        with spin(b,i,7):
            stair(b,(0,0,23),0,6,2,6,'97889e')
            sweep(b,[(0,2,6),(0,5,6),(0,10,8),(0,14,6)],[1.1,1,.6,.06],copper,M,8,steps=3)
            gem(b,(0,10,8),(.87,1.6,.92),green,M,0,9,5)
            with b.at((0,10,8)):
                band(b,.92,0,.24,.49,gold,M,12)
                boss(b,(0,0,.96),.23,ivory)
    sweep(b,[(0,y,0) for y in (2,2.6,3.4,5.8,7.1,7.7,8)],[4,4,2.82,2.38,4.44,5,4.9],green,M,32)
    band(b,4.92,7.78,.33,.42,gold,M,32)
    block(b,3,2,8)
    gem(b,(0,9,0),(4,3.7,4),core,P,.29,18,9)
    for i in range(4):
        with spin(b,i,4):lamp(b,(0,2,11),1.55,flame,True)


def bowl(b,r,c,far):
    n=8 if far else 32
    shell(b,[(.07,-6),(.52*r,-5),(r,0),(r,.94)] if far else [(.07,-6),(4,-5.52),(5.3,-5),(7,-3.83),(8.78,-2.22),(9.67,-.92),(r,0),(r,.94)],c,M,n)
    disk(b,r*.99,.36,.48,'639994',P,n,.06)
    if not far:
        for y,w,h,col in ((.85,1.15,1.27,c),(-1.44,.62,.57,green),(-4.59,.78,.7,green)):
            band(b,r*(1+min(0,y)*.096),y,w,h,col,M,n)
        band(b,r+.55,.87,.26,.36,gold,M,n,0)
        for j in range(12):
            with spin(b,j,12):
                sweep(b,[(0,-4.67,.59*r),(0,-3,.81*r),(0,.4,r)],[.43,.26,.47],green if j%3 else copper,M,6,steps=2)
                boss(b,(0,.81,r+.54),.31,gold)
                for a in (-1,1):
                    t=b.r.uniform(.27,1)
                    sweep(b,[(a,.42,10),(a,-.7,9.84),(a*.94,-1.71,9.17),(a*.87,-1.78-t*1.7,9.14-t*1.71)],[.32,.37,.21,.016],b.r.choice(['43675c','57917d','715638']),M,4)
def copperfall(part,far):
    b=part();m=part('basin',(0,84,17))
    teal='385652'; verd='548574'
    b.lathe([(16,-6),(12,6),(8,34),(8,83),(5,90)],'cliff','374545',8 if far else 32)
    if not far:
        block(b,12,-6,9);block(b,9,9,83)
        for i in range(12):
            with spin(b,i,12):
                sweep(b,[(0,-6,14),(0,8,12),(0,32,8),(0,82,8),(0,90,5)],[2.67,1.59,1.03,1.1,.5],copper if i%2 else verd,M,12,steps=3)
                for j in range(5):
                    y=12+j*15
                    rod(b,(0,y-3,10 if y<27 else 8.91),(0,y+8,9 if y<27 else 8.91),[.09,.61],verd if i%2 else copper)
        for y,r in [(5,13),(29,9.5),(53,9.5),(78,9.5),(86,7.54)]:
            disk(b,r,y,1.46,copper,M,32)
            disk(b,r+.25,y,.51,green,M,32,0)
    for i in range(9):
        y=84-9.45*i;a=pi*i/3;pos=polar(18 if i else 17,y,a)
        c=['a66540','915135','ad6945'][i%3]
        if far and i==0:
            for j in range(6):
                with spin(b,j,6):
                    rod(b,(0,1,14),(0,84,7),1.41,copper,M,4)
                    gem(b,(0,0,14),(8,5,6),'496458','mossrock',0,5,3)
        if i==0:bowl(m,10,c,far)
        else:
            with b.at(pos):bowl(b,10,c,far)
        if far:
            rod(b,polar(7,y-12,a),pos,.96,teal,M,3)
            if i<8:
                with spin(b,i,6):rod(b,(9,y+.5,13),(11,y-9,13),1.3,ice,P,3,.14)
            continue
        with spin(b,i,6):
            for s in (-1,1):
                sweep(b,[(s*3,y-13,8),(s*4,y-6,15),(s*6,y-2,20)],[1.8,1.16,.63],teal,M,9,steps=3)
                rod(b,(s*5,y-3,17),(s*8,y-.43,19),.52,gold)
            if i==8:
                b.colbox((0,3,18),(14,8,14))
            if i<8:
                # overlapping rims, spill towards the following vessel
                for j in range(5):
                    u=(j-2)*.85
                    v=17 if i==0 else 18
                    def spill(t,h):
                        return (15.59*t+.52*u,y+h,v*(1-t)+9*t+.85*u)
                    sweep(b,[spill(.31,.43),spill(.53,1.77),spill(.65,.24),spill(.68,-3.6),spill(.71,-9.14)],[.56,.71,.53,.45,.78],['6e9e9b','a6c2c0','497f81'][j%3],P,7,.09,steps=3)
                    gem(b,spill(.71,-8.83),(1.44,.5,1.28),ice,P,.09,8,4)
            else:
                for j in range(-3,4):
                    x=j*1.12
                    sweep(b,[(x,y+.5,24),(x,y+1,26),(x,y-.2,27),(x*1.4,-1,29)],[.71,.83,.7,1],ice,P,9,.13,steps=4)
    if not far:
        for i in range(6):
            with spin(b,i,6):
                for j in (-1,1):
                    b.rock((4*j,0,14),(4.65,4.88,5),'mossrock','496458')
                    talus(b,(4*j,0,14),5.48,'587063','mossrock',11)
                    b.colbox((4*j,-1.44,14),(7,8,7))
                lamp(b,(0,0,20),1.9,flame,i<4)
                if i!=2:
                    with b.at((0,0,16)):
                        for j in range(5):
                            with spin(b,j,5):
                                rod(b,(0,.12,2.45),(.3,b.r.uniform(.48,1.34),2.59),[.24,.024],'5b764b','mossrock',4)
                        disk(b,2.26,1.42,2.86,teal,M,24)
                        band(b,2.33,2.72,.32,.4,gold,M,24)
                        disk(b,2.15,2.94,.23,ice,P,24,.07)
                        block(b,2.2,-6,3,2)
                        sweep(b,[(0,6,-4),(0,6,-2),(0,5.41,-.5),(0,2.91,.1)],.34,ice,P,8,.12,steps=4)
                        for j in range(8):
                            with spin(b,j,8):
                                sweep(b,[(0,.05,2.15),(.12,1,2.29),(0,2.6,2.27)],[.21,.17,.27],copper,M,6)
                                boss(b,(0,2.49,2.43),.16,honey)


def thornwick(part,far):
    b=part();m=part('chimes',(0,48,0))
    bark='574035'; moss='566340'; jade='76a483'
    # oblique conical bell, a rising ellipse tipped to the morning
    def v(a,t,off=0):
        r=6+27*t**2.65+off
        return polar(r,18+43*t-9*t**3*cos(a),a)+[0,0,4*t*t]
    def skin(t0,t1,off,c,l=M,e=0,reverse=False):
        cloth(b,[[v(a,t,off) for t in (t0,t1)] for a in np.linspace(0,tau,9 if far else 49)],c,l,e,reverse)
    if far:
        b.lathe([(17,-6),(8,9),(6,20)],'bark',bark,8,smooth=False)
        for i in range(4):skin(i/4,(i+1)/4,0,green if i<3 else copper,reverse=True)
        for a in np.linspace(0,tau,9)[:-1]:rod(b,polar(22,-3,a),polar(5,22,a),3,moss,'bark',4)
        band(m,31,0,2,2,green,n=18)
        tube(b,[polar(21,39*t,pi/10+3*pi*t) for t in np.linspace(0,1,33)],1.64,'956740',W,4)
        tube(b,[v(a,1) for a in np.linspace(0,tau,17)],1.4,gold,M,3)
        for i in range(12):
            with spin(m,i,12):m.lathe([(1.6,-12+3*(i%2)),(.35,0)],M,gold,4,(0,0,31),emit=0)
        return
    b.lathe([(15,-6),(12,1),(8,8),(6,16),(6,20)],'bark',bark,32)
    block(b,10,-6,5);block(b,7,5,23);block(b,10,23,38)
    for i in range(14):
        t=i/14;u=(i+1)/14
        skin(t,u,0,['385950','426059','42554d'][i%3] if i<11 else copper)
        skin(u,t,-.85,['593b32','654336','8f5738','ab764d'][i//4],M,.025)
    for t,w,c,e in ((.25,.35,gold,0),(.54,.44,gold,0),(.73,.35,gold,0),(.92,.8,gold,0),(1,1.52,'987041',0)):
        tube(b,[v(a,t) for a in np.linspace(0,tau,49)],w,c,M,8,e,cap=False)
    for i in range(12):
        a=i*tau/12
        foot=polar(18+3*sin(a*3),-6,a)
        root=[foot,polar(15,0,a),polar(10,3,a+.2),polar(7,9,a+.38),polar(6,15,a+.21),v(a,0)]
        sweep(b,root,[3.8,3.3,3,2.6,2,1.7],('72513d',bark,'694433')[i%3],'bark',24,steps=3)
        with spin(b,i,12):
            talus(b,(0,0,13),3.57,'756446','dirt',11)
            for j in range(4):
                u=(j-1.5)*.59
                pts=[polar(r,y,t) for r,y,t in [(17,-1,u*.1),(17,1,u*.12),(13,4,.19+.14*u),(9,9,.34+.24*u),(7.36,15,.22+.19*u),(7,20,.28*u)]]
                sweep(b,pts,[.65,.85,.63,.48,.28,.21],b.r.choice([oak,'503a2e','79533b',moss]),'bark',6,steps=2)
            for j in range(4):
                x=b.r.uniform(-2.2,2.2)
                gem(b,(x,b.r.uniform(.12,1.27),16.6),(1.27,.68,1.43),moss,'mossrock',0,7,4)
        with spin(b,i,12):
            b.colbox((0,-1,14),(5,6,6))
            if i%2==0:
                sweep(b,[(0,4,11),(-1,2,17),(-3,1,21),(-4,-3,25)],[1.8,1.5,1,.3],moss,'bark',9,steps=3)
                if i in (4,8):lamp(b,(-2,1.67,19.6),1.35,flame)
        for s in (-1,1):
            path=[v(a+s*t*.89,t,.45+s*.48*sin(t*10.7)) for t in np.linspace(0,1,14)]
            tube(b,path,np.linspace(1,.32,14),bark if s<0 else '7b5c42','bark',6)
        tube(b,[v(a,t,.67) for t in np.linspace(.53,1,10)],np.linspace(.24,.76,10),gold,M,6)
        tube(b,[v(a,t,-1) for t in np.linspace(.3,1,11)],.21,gold,M,5,0)
        gem(b,v(a,1),(1.48,2.35,1.48),green,M)
        gem(b,v(a,1,1),(1,1.35,1),moss,M,0)
        rod(b,v(a,.84),polar(31,49,a),.36,gold)
        with spin(m,i,12):
            y=-10-5*(i%3)
            for j in (-1,1):rod(m,(j*1.8,0,31),(0,-3,31),.21,dark)
            m.lathe([(1.85,y),(1.9,y+.55),(1.21,y+1.5),(.91,-4),(.65,-3),(.2,-2.6)],M,'885d39',24,(0,0,31))
            with m.at((0,0,31)):
                band(m,1.56,y+1.16,.38,.42,green,M,24)
            rod(m,(0,y,31),(0,y-2.5,31),.21,gold)
            gem(m,(0,y-2.45,31),(.76,1.65,.76),copper,M,0,8,4)
    band(m,31,0,1.6,1.4,green,n=48);band(m,31.8,0,.2,.41,gold,n=48,e=0)
    with b.at(polar(21,0,pi/10),(0,18,0)):
        b.colbox((-2,-3,0),(6,6,6))
        for j in range(6):
            box(b,(-4.5+j,-2.98,0),(.99,6,6),fade(oak,.88+.15*sin(j*23)),W,.081)
        for s in (-1,1):lamp(b,(-4,0,2.63*s),1.27)
    with b.at(polar(21,39,1.6*pi),(0,288,0)):
        box(b,(2,-.65,0),(5,1.3,6),oak,W,.18,True)
        for s in (-1,1):
            lamp(b,(4,0,s*2.61),1.15,jade)
            rod(b,(4,-1,s*2),(0,-7,-10),.54,oak,W)
        tube(b,[(3,0,0),(3,1,0),(4,1.5,0),(5.3,1.68,0)],[.4,.23,.37,.98],gold)
        rod(b,(5.2,1.68,0),(5.33,1.7,0),.8,jade,P,8,.06)
    spiral(b,21,5,39,1.5,'956740',W,green,18)
    for i in range(18):
        a=pi/10+i*pi/6;y=39*i/18
        rod(b,polar(7,max(-5,y-6),a),polar(22,y-.8,a),[1.13,.48],bark,'bark')
    for i in range(4):
        with spin(b,i,4,32):lamp(b,(0,0,25),1.6,flame,True)


def awning(b,p,yaw,col):
    with b.at(p,(0,yaw,0)):
        for s in (-1,1):
            for z in (-2,2):box(b,(3.8*s,2,z),(.24,5,.24),oak,W,0,True)
        for i in range(7):
            x=-4.55+i*1.3
            c=fade(col,.94+.09*sin(i*6.3))
            grid(b,[[(u,y,z) for y,z in ((4.35,-3),(4.9,-1),(5.55,0),(4.95,1),(4.32,3),(3.62,3.1))] for u in (x,x+1.31)],c,F,0,True)
            gem(b,(x+.65,3.67,3.1),(.66,.56,.09),c,F,0,6,3)
        box(b,(0,.57,1),(7,1.14,1.71),oak,W,.08,True)
        for i in range(5):
            gem(b,(1.27*(i-2),1.21,1),(.6,.64,.61),[gold,flame,green][i%3],'plaster',0,6,4)
        lamp(b,(3,1.14,1),.9)
def ochre(part,far):
    b=part();m=part('sun',(29,85,14))
    red='9c5135'; clay='aa623b'; wine='723e31'
    # A long stair on the hypotenuse, horizontal strata cut by the same plane
    def x(y):return -71+1.09*(y-6)
    for i in range(4 if far else 24):
        step=114/(4 if far else 24);y=6+i*step
        b.extr([(x(y),y),(63-.04*(y-6),y),(63-.04*(y+step-6),y+step),(x(y+step),y+step)],16,'redrock',fade(red,.91+.12*sin(i*2.71)))
        if not far:
            # The dressed face stops just below the raking stair.
            start=x(y+step)+.45
            end=63-.04*(y+step-6)-.36
            for s in (-1,1):
                with b.at((0,0,0),k=(1,1,s)):
                    u=start
                    while end-u>.8:
                        length=min(b.r.uniform(6.1,11.38),end-u)
                        if end-u-length<3:length=end-u
                        slab(b,(u+length/2,y+step/2,8),(length-.09,step-.13,b.r.uniform(.7,1.3)),b.r.choice([red,'925139','aa5c39','9d5036']),'redrock')
                        if i%5==1 and length>7 and b.r.random()<.51:
                            for j in (-1,1):
                                rod(b,(u+length/2,y+.87,8.61),(u+length/2+j*1.81,y+3.64,8.61),.22,wine,'redrock',5)
                            rod(b,(u+length/2+j*1.81,y+3.64,8.61),(u+length/2+j*2.48,y+2.38,8.61),.19,gold,M,5)
                        u+=length
            b.colbox(((x(y+step)+63-.04*(y+step-6))/2,y+step/2,0),(63-.04*(y+step-6)-x(y+step),step,16))
    for i in range(3):
        y=i*2
        disk(b,91-i*9,y-2,8,[wine,clay,red][i],'redrock',24 if far else 48)
        if not far:
            block(b,91-i*9,-6,y+2,12)
            band(b,91-i*9,y+.87,.56,.76,'70452f',M,48)
            r=91-i*9
            for j in range(48):
                a=j*tau/48
                grid(b,[[polar(radius,H,t) for radius,H in [(r+.28,y+.17),(r+.46,y+1.71),(r-.02,y+1.99)]] for t in (a+.001,a+tau/48-.001)],fade([wine,clay,red][i],b.r.uniform(.78,1.23)),'redrock')
            for j in range(4):
                with spin(b,j,4):
                    stair(b,(0,y,96-i*9),0,10,2,6,'bc8355')
    if not far:
        for j in range(32):
            if j%8==0:continue
            with spin(b,j,32):talus(b,(0,0,91),5.16,'ae6945','redrock',7)
    for i in range(12):
        with spin(b,i,12,15):
            if far:
                box(b,(0,13,65),(6,16,6),red,'redrock')
                gem(b,(0,21,65),(3.5,4,3.5),gold,M,0,5,3)
                continue
            disk_y=11+i%3*2
            box(b,(0,7,65),(8,2,8),wine,'redrock',.33,True)
            box(b,(0,disk_y+2,65),(6,2*disk_y-12,6),red,'redrock',.51,True)
            gem(b,(0,disk_y*2-2,65),(3.26,4,3.28),gold,M,0,12,5)
            for s in (-1,1):
                box(b,(0,disk_y+1,65+3*s),(2.5,6,.25),wine,'redrock',.11)
                gem(b,(0,disk_y+1,65+3.25*s),(.91,2.55,.32),gold,M,0,6,3)
            for s in (-1,1):
                for x0 in (-2.48,2.48):
                    box(b,(x0,disk_y+1,65+s*2.98),(.52,disk_y*2-14,.41),wine,'redrock',.1)
            for y in (8.5,disk_y*2-4.42):
                box(b,(0,y,65),(6.77,1.11,6.77),clay,'redrock',.19)
            box(b,(0,6.035,37),(.48,.08,49),gold,M,e=0)
    with m.at(O,(90,0,0)):
        disk(m,14,0,2.6,gold,M,10 if far else 40,0)
        if not far:
            band(m,16,0,1.26,1.6,gold,n=40)
            disk(m,11,1.36,.46,wine,M,40)
            gem(m,(0,2,0),(8,3,8),flame,P,1,16,4)
            for i in range(16):
                with spin(m,i,16):gem(m,(0,0,17),(1.87,4,1.61),honey,M,0,7,3)
    rod(m,O,(0,-32,0),1.14,gold,M,4 if far else 10)
    gem(m,(0,-31,0),(5,7,4),green,'marble',0,5 if far else 10,3 if far else 5)
    if far:
        with m.at(O,(90,0,0)):
            gem(m,(0,2,0),(8,3,8),flame,P,1,10,4)
        rod(b,(-71,6,0),(53,120,0),3,ivory,S,4)
        for i in range(12):
            with b.at(O,(0,0,30*i)):gem(m,(0,16,0),(2.5,4.3,1.91),gold,M,0,4,2)
        return
    # Concentric calibration tracks broken up by the twelve larger hour stones.
    for r in (48,54,69):
        band(b,r,6,.56,.16,gold,M,72,0)
    for i in range(60):
        with spin(b,i,60,15):
            if i%5:
                box(b,(0,6.06,66),(1.1,.12,5 if i%5 in (2,3) else 3),gold,M,e=0)
            else:
                gem(b,(0,6.05,51),(1.72,.1,3.84),gold,M,0,4,2)
    for side in (-1,1):
        with b.at((29,85,side*8.11),(90,0,0)):
            for r in (22.4,24):
                grid(b,[[polar(u,.27*side,a) for u in (r-.41,r+.41)] for a in np.linspace(-.92,2.4,30)],wine,M,0,True)
            for i in range(-3,10):
                with spin(b,i,24):
                    gem(b,(0,0,25.6),(1.29,.58,2.67 if i%3 else 4.1),gold,M,0,4,2)
            if side<0:
                disk(b,8.91,0,.33,wine,M,32)
                gem(b,O,(7.2,1.4,7.2),copper,M,0,12,4)
        for j in (-1,1):
            with b.at((j*33,6,side*15)):
                rod(b,(0,0,0),(0,9,0),.25,gold)
                b.colbox((0,4,0),(.55,8,.55))
                gem(b,(0,9,0),(.51,1.41,.51),gold,M,0,6,2)
                with b.at((0,8,0),(0,0,78)):
                    silk(b,O,-6,2.8,green)
    rod(b,(29,85,7),(29,85,14),2.3,gold)
    stair(b,(-71,6.01,0),-90,7.6,114,124.26,'d19b69','marble',.67)
    for s in (-1,1):
        z=8.18*s
        tube(b,[(-71,5,z),(53,118,z)],1.09,gold)
        tube(b,[(-65,5,z),(53,113,z)],.51,wine,M,8,0)
        for j in range(34):
            h=6+114*j/34
            rod(b,(x(h),h-.38,s*3.51),(x(h),h+1.45,s*3.51),.16,gold)
        rod(b,(-71,7.4,s*3.51),(53.26,121.4,s*3.51),.15,gold)
        for j in range(7):
            with b.at((-38+j*12,6,s*22)):
                b.lathe([(.9,0),(1.16,1.06),(.72,2.22),(.81,2.32)],'plaster',clay,8,smooth=False)
                disk(b,1.18,1,.23,green,M,8)
                b.colbox((0,1,0),(1.66,2.21,1.66))
        for j in range(5):
            awning(b,((j-2)*12,6,s*15),0 if s>0 else 180,['49665e','8e422d'][j%2])
        for j in (-1,1):lamp(b,(j*32,6,18*s),1.86,flame,True)




jobs=[frostmarch,suncradle,violet,highwinter,bonewhite,skerrow,stormcrown,copperfall,thornwick,ochre]
if __name__=='__main__':
    for job in jobs:
        if not set(args)-{'draft'} or job.__name__ in args:build(job)
