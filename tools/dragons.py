"""Two watchers of the blossom valley. Blender -b -P dragons.py [-- proof]
Construction coordinates are (right, up, metres aft). B mirrors aft to -Z.
The proof pass re-reads the GLBs. The flight deformation never touches the assets.
"""
import sys, ast, types, math, json, struct
from math import sin, cos, pi, sqrt, ceil
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
try:
    import PIL
except ModuleNotFoundError:
    tree=ast.parse((here/'textures.py').read_text(encoding='utf-8-sig'))
    sys.modules['textures']=types.SimpleNamespace(LAYERS=next(ast.literal_eval(q.value) for q in tree.body if isinstance(q,ast.Assign) and getattr(q.targets[0],'id','')=='LAYERS'))
from kit import B, norm, hexc, rot
out=here.parent/'game'/'models'
pic=here.parent/'pictures'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
A=np.asarray
tau=2*pi
ink='100f23'
gold='ffbf59'
ivory='fff2cd'

def palette(elder):
    global deep,body,jade,foam,light,fire,bone,shade,silk,lip,spark
    deep,body,jade,foam,light,fire,bone,shade,silk,lip,spark=(
        '21183f 493678 9651ac ffa3bf ff659e ffc5b5 e3eeff 8289b4 ffe0ec 392047 9deaff' if elder else
        '082640 096072 149e9e 99eff2 37fbe1 ffd674 ffdf98 ba7638 ddfff0 123440 ff8850').split()

def mix(a,c,t):
    return hexc(a)*(1-t)+hexc(c)*t

def gradient(stops,t):
    u=np.clip(t,0,1)*(len(stops)-1)
    i=min(len(stops)-2,int(u))
    return mix(stops[i],stops[i+1],u-i)

def surface(v,faces,c,e=0,normal=None,layer='paint'):
    v=A(v,float).reshape(-1,3)
    f=A(faces,int)
    p=v[f]
    q=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    good=np.linalg.norm(q,axis=1)>1e-8
    f=f[good]
    if not len(f):return
    n=None if normal is None else A(normal).reshape(-1,3)[f]
    color=A(c).reshape(-1,3)[f] if np.ndim(c)>=2 else c
    b.tri(v[f],n,None,layer,color,emit=0 if np.ndim(e)>=2 else e)
    if np.ndim(e)>=2:
        last=(b.detv if b.det and not far else b.cur)['s'][-1]
        last['u2']=last['u2'].copy()
        last['u2'][...,1]=A(e).ravel()[f]

def grid(V,C,e=0,loop=True,caps=False,soft=.84,layer='paint'):
    V=A(V); m,n=V.shape[:2]
    I=np.arange(m*n).reshape(m,n)
    j=I if loop else I[:,:-1]
    k=np.roll(I,-1,axis=1)[:,:j.shape[1]]
    F=np.concatenate([np.stack(q,-1).reshape(-1,3) for q in
        [(j[:-1],k[:-1],k[1:]),(j[:-1],k[1:],j[1:])]])
    if caps:
        F=np.vstack([F,[[r[0],r[i],r[i+1]] for r in (I[0,::-1],I[-1]) for i in range(1,n-1)]])
    if not soft:
        surface(V,F,C,e,layer=layer)
        return
    p=V.reshape(-1,3)[F]
    q=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    ns=np.zeros((m*n,3))
    for i in range(3):np.add.at(ns,F[:,i],q)
    ns=norm(ns)
    if soft==1:
        surface(V,F,C,e,ns,layer)
    else:
        nn=norm(soft*ns[F]+(1-soft)*q[:,None,:])
        surface(p,np.arange(F.size).reshape(-1,3),A(C).reshape(-1,3)[F] if np.ndim(C)>=2 else C,
                A(e).ravel()[F] if np.ndim(e)>=2 else e,nn,layer)

def sweep(rows,col,n=7,e=0,axis=False,sq=1,cap=True,soft=.86,layer='paint',guide=None,flute=0):
    # Perpendicular transport on horns and digits. Axial rings on fins and streamers.
    r=A([(*a[:4],a[-1]) for a in rows],float)
    if axis:
        rr=[]
        for a,d in zip(r,r[1:]):
            rr.extend(np.linspace(a,d,max(1,ceil(abs(d[2]-a[2])/1.93)),endpoint=False))
        r=np.vstack([rr,r[-1]])
    P=r[:,:3]
    t=tau*np.arange(n)/n
    x,y=[np.sign(u)*abs(u)**sq for u in (np.cos(t),np.sin(t))]
    if axis:
        u=0 if axis is True else axis
        X=np.tile([cos(u),sin(u),0],(len(P),1))
        Y=np.tile([-sin(u),cos(u),0],(len(P),1))
    else:
        D=norm(np.diff(P,axis=0))
        D=np.vstack([D[0],norm(D[1:]+D[:-1]),D[-1]])
        l=np.eye(3)[np.argmin(abs(D[0]))] if guide is None else A(guide)
        X=[]
        for d in D:
            l=norm(l-(l@d)*d)
            X.append(l)
        X=A(X);Y=np.cross(D,X)
    V=P[:,None]+np.outer(r[:,3],x)[:,:,None]*X[:,None]+np.outer(r[:,4],y)[:,:,None]*Y[:,None]
    a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    a/=a[-1]
    C=A([gradient(col,u) for u in a]) if isinstance(col,tuple) else np.tile(hexc(col),(len(P),1))
    C=C[:,None,:]*(1-flute*(.5-.5*np.cos(t*2)))[None,:,None]
    if isinstance(e,tuple):e=np.repeat(np.interp(a,np.linspace(0,1,len(e)),e)[:,None],n,axis=1)
    grid(V,C,e,True,cap,soft,layer)

def orb(pos,rad,c,n=9,m=5,e=0,frame=None):
    t=tau*np.arange(n)/n
    V=A([np.stack([np.cos(t)*sin(a),np.sin(t)*sin(a),-cos(a)*np.ones(n)],1) for a in np.linspace(0,pi,m+1)])*rad
    if frame is not None:V=V@A(frame)
    grid(V+pos,c,e,soft=1)

def both():
    for s in [1,-1]:
        with b.at(k=(s,1,1)):yield s

def lock(points,colors=None,angle=0,n=6,e=(0,.05,.38),flute=.46):
    sweep(points,colors or (deep,jade,foam,silk),3 if far else n,e,
          axis=angle or True,cap=False,soft=.66,flute=flute)

def count(k):return sum(len(d['p']) for d in k.get('s',[]))

# Width stations shared by relief, light and the two skins
stations=A([(8.2,2.65),(10,2.4),(13,2.25),(17,2.25),(21,2.53),(26,3.23),(30,3.5),
            (34,3.48),(44,3.23),(56,3.06),(70,2.96),(81,3.04),(86,3.12),(90,3.04),
            (98,2.81),(108,2.31),(118,1.7),(126,1.09),(132,.68),(135,.48),(137,.05)])
def radius(d):return np.interp(d,*stations.T)
def skin(d,a,h=0):
    r=radius(d)+h
    return [r*cos(a),.96*r*sin(a),d]

def hide(d):
    return gradient((body,body,jade,foam),d/142)

def trunk():
    n=10 if far else 24
    D=np.linspace(8.2,137,82 if far else 109)
    V=[];C=[];E=[]
    for d in D:
        pts=[];tints=[];glow=[]
        for j in range(n):
            a=tau*j/n
            pts.append(skin(d,a))
            c=hide(d)*(1-.52*max(0,sin(a)))
            if sin(a)<-.76:c=mix(bone,shade,.27)
            tints.append(c);glow.append(.028+.23*(d/137)**4)
        V.append(pts);C.append(tints);E.append(glow)
    grid(V,C,E,caps=True,soft=1)
    if far:
        for d in np.arange(10,133,1.58):
            V=[[skin(d+t+.29*cos(u*3),u-pi/2,.148) for u in np.linspace(-.74,.74,5)] for t in [0,.168]]
            grid(V,light,.82,False)
        return
    # Keel scutes. Stepped lips with a band of light recessed between adjacent plates.
    D=np.arange(9,133,1.57)
    for i,d in enumerate(D):
        V=[];C=[];E=[]
        for offset,height,color,em in [(0,.01,shade,.04),(.135,.18,light,1.66),(.29,.19,shade,.04),(.42,.185,bone,.07),(1.46,.24,ivory if not old else silk,.11),(1.57,.085,shade,.02)]:
            a=np.linspace(-.80,.80,9)
            V.append([skin(d+offset+.46*cos(u*3),u-pi/2,height*min(1,radius(d)*.5)) for u in a])
            C.append([hexc(color)*(.68+.32*cos(2*u)) for u in a]);E.append([em]*len(a))
        grid(V,C,E,False)
    # Overlapping enamel leaves with a raised central arris
    for side in both():
        for row,ang in enumerate([-.62,-.28,.06,.40,.74,1.08,1.42]):
            for i,d in enumerate(np.arange(9.5+.72*(row%2),129,1.48)):
                fine=d<35
                if not fine and row==2:continue
                c=hide(d)*(.73+.25*cos(row*1.1+i*.67))
                c=mix(c,deep,.29*max(0,sin(ang)))
                tip=mix(c,foam,.10 if fine else .067)
                h=min(1,radius(d)*.45)
                pts=[(0,0,-.08),(.67,-.218,-.04),(1.54,-.148,.066),(2.32,0,.21),(1.54,.148,.066),(.67,.218,-.04),(1.25,0,.22)]
                V=[skin(d+l,ang+w,h*t) for l,w,t in pts]
                F=[[6,(j+1)%6,j] for j in range(6)]
                if fine:
                    V.extend([skin(d+l,ang+w,-.03) for l,w,t in pts[2:5]])
                    F.extend([[2,3,7],[7,3,8],[3,4,8],[8,4,9]])
                N=norm(A(V)*[1,1,0])
                C=[c*.68,c*.62,c,tip,c,c*.62,c*1.33]+[c*.4]*3
                if d<27:surface(V,F,C,.03,N)
                else:
                    with b.detail():surface(V,F,C,.03+.14*(d/132)**4,N)

def stream(points,col,e,base=.18):
    # Stroke on the cylinder. Local coords are distance and latitude.
    p=A(points)
    if not far and len(p) in (4,5):
        # Hermite midpoints for the smaller tributaries
        slope=np.gradient(p,axis=0)
        mids=.5*(p[1:]+p[:-1])+.125*(slope[:-1]-slope[1:])
        p=np.vstack([np.stack([p[:-1],mids],1).reshape(-1,3),p[-1]])
    D=norm(np.gradient(p[:,:2]*[1,2.8],axis=0))
    V=[]
    for (d,a,w),(u,v) in zip(p,D):
        V.append([skin(d-w*v*t,a+w*u*t/radius(d),base) for t in (-1,1)])
    grid(V,col,e,False,soft=1)
    if not far and len(p)>10:
        # Set the two principal streams into the scales with dark enamel shoulders.
        for j,sign in enumerate((-1,1)):
            strip=[]
            for i,((d,a,w),(u,v)) in enumerate(zip(p,D)):
                edge=skin(d-w*v*sign*1.34,a+w*u*sign*1.34/radius(d),-.045)
                strip.append([edge,V[i][j]] if j==0 else [V[i][j],edge])
            with b.detail():grid(strip,mix(deep,col,.21),.14,False,soft=.9)

def rivers():
    for s in both():
        def wave(d):return .012+.222*sin((d-12)*tau/15)+.071*sin((d-13)*tau/7.5)
        D=np.linspace(9,134,81 if far else 230)
        stream([(d,wave(d),(.24 if far else .117)*min(1,radius(d)*.67)) for d in D],light,1.65,.13 if far else .275)
        if far:
            for i,d in enumerate(np.arange(14,128,7.5)):
                k=(-1)**i
                stream([(d+t,k*y,w) for t,y,w in [(-3.4,-.1,.02),(-2.1,.26,.18),(-.62,.51,.24),(.65,.55,.23),(1.54,.33,.19),(1.37,.07,.13),(.72,.11,.03)]],bone,.56,.113)
            continue
        for i,d in enumerate(np.arange(14,128,7.5)):
            k=(-1)**i
            w=min(1,radius(d)*.62)
            def pt(t,y,r):return [d+t*w,k*y,r*w]
            # Reverse scroll set into the wave, and a smaller counter-current.
            pts=[pt(-4,-.19,.03),pt(-2.8,.16,.14),pt(-1.7,.43,.19),pt(-.6,.55,.21)]
            for t in np.linspace(0,pi*1.72,16):
                r=.37-.05*t
                pts.append(pt(.37+2.65*sin(t)*r,.21+cos(t)*r,.205-.031*t))
            stream(pts,bone,.28,.31)
            stream([pt(-3.7,-.16,.02),pt(-2,.04,.052),pt(-1,.29,.076),pt(.1,.39,.01)],fire,1.36,.33)
            stream([pt(.9,-.24,.01),pt(2.4,-.36,.055),pt(3.7,-.34,.10),pt(5.4,-.07,.045),pt(6.3,.20,.012)],foam,.84,.29)
            stream([pt(1.45,.53,.008),pt(2.33,.52,.20),pt(3.5,.4,.008)],fire,1.5,.30)

def crest():
    for i,d in enumerate(np.arange(11,132,3.0)):
        h=np.interp(d,[11,23,30,43,74,92,130],[3.7,5.1,4.9,3.7,2.7,3,.95])*(1+.12*cos(i*1.61))
        if old and i in [8,9]:h*=.23
        l=2.9+.6*h
        r=radius(d)*.96
        colors=(body,jade,foam,silk)
        V=[(0,r-.54,d,.36,.3),(0,r+.24*h,d+.96,.36,.34*h),
           (0,r+.54*h,d+.49*l,.26,.24*h),(.12*sin(i),r+.73*h,d+.76*l,.14,.125*h),
           (.18*sin(i),r+.87*h,d+l,0,0)]
        lock(V,colors,0,6,(.05,.08,.27,.71))
        if far:continue
        sweep([(0,r-.12,d,.28),(0,r+.46*h,d+1.1,.21),(0,r+.735*h,d+.51*l,.136),(0,r+.84*h,d+.8*l,.096),(0,r+h,d+l+.39,0)],
              (light,fire,bone),5,(1.45,.76,.56),True,cap=False)
        with b.detail():
            lock([(0,r-.25,d+1.15,.2,.12),(0,r+.21*h,d+2.74,.22,.29*h),(0,r+.39*h,d+4.25,.12,.18*h),(0,r+.46*h,d+5.42,0,0)],(deep,jade,light),0,4)
        for s in both():
            stream([(d-.34,1.56,.02),(d+.52,1.33,.105),(d+2.16,1.17,.012)],light,1.34,.24)

def plume():
    # Split swallow-tail, quick inner filaments and slower outer ribbons
    for i,(x,y,end,w,phase) in enumerate([(0,.7,150,1.6,0),(.4,4.9,147,1.52,.8),
           (-.8,-4.25,148,1.41,-1),(3.7,2.1,146,1.45,2),(-3.9,1.54,149,1.4,-.5),
           (-2.46,-2.6,145,1.15,1),(3.24,-2.6,147,1.26,-.65),
           (1,5.56,144,.63,2),(-1,-5.46,143,.68,-1.4),(1.24,-.9,149,.66,1.9)]):
        if far and i>=7:continue
        V=[];S=[]
        a=math.atan2(y,x)
        for t in np.linspace(0,1,11 if far else 17):
            d=132+(end-132)*t
            r=(.23+sin(pi*t)**.85)*(1-t**4)*w*(.89+.17*cos(12*t+phase))
            u=t+.24*sin(pi*t)
            X=x*u+1.4*sin(pi*t)*sin(t*tau+phase)
            Y=y*u+1.5*sin(pi*t)*sin(t*tau+phase+1.6)+.96*t*sin(9*t+phase)
            V.append((X,Y,d,r,.47*r))
            S.append((X+1.01*r*cos(a),Y+1.01*r*sin(a),d,.069*r,.069*r))
        lock(V,(body,jade,foam,silk) if i%3 else (deep,jade,light,foam),a,7,(.12,.16,.46,.8))
        if not far:
            with b.detail():
                lock(S,(light,fire,silk),a,4,1.23,0)
                if i<7:
                    lock([(x-.19*w*sin(a),y+.19*w*cos(a),d,w*.28,h*.92) for x,y,d,w,h in V],
                         (deep,body,jade,light),a,5,(.08,.36,.94))

def legs():
    for rear,start in enumerate((26,84)):
        for side in both():
            d=start+.8*(side<0)
            def limb(rr,c,n=9,e=0):
                sweep([(x,y,d+t,w,h) for x,y,t,w,h in rr],c,4 if far else n,e,cap=False,guide=[1,0,0])
            knee=3.7 if rear else 3.18
            limb([(1.64,-.54,-1.18,1,1),(2.8,-1.48,.14,1.32,1.66),(3.58,-2.23,1.64,1.36,1.55),
                  (knee+.56,-3.36,2.69,1.07,.98),(knee+.65,-4.12,3.03,.93,.89),
                  (knee+.61,-4.93,3,.83,.86),(knee+.54,-5.58,3.11,.8,.79),
                  (knee+.44,-6.08,3.46,.84,.77),(knee+.32,-6.4,4.1,1,.71),
                  (knee+.26,-6.48,4.63,1.07,.69),
                  (knee+.18,-6.51,5.33,.85,.54),(knee+.15,-6.48,5.68,0,0)],(hide(d),body,jade,body,deep))
            if far:
                limb([(knee+.26,-6.57,4.83,.88,.55),(knee+.19,-6.9,6.35,.72,.33),(knee,-7.41,6.99,0,0)],bone)
            else:
                for j in range(4):
                    f=(j-1.5)
                    x=knee+.21+.59*f
                    y=-6.5-.12*abs(f)
                    t=5.93-.36*abs(f)
                    limb([(knee+.21+f*.36,-6.48,4.43,.37,.37),
                          (x,y,t-.39,.352,.39),(x+.06*f,y-.06,t+.13,.331,.35),
                          (x+.10*f,y-.17,t+.52,.217,.24),(x+.12*f,y-.29,t+.66,.08,.09)],
                          (body,jade,deep),7)
                    limb([(x+.08*f,y-.08,t+.26,.19,.21),(x+.11*f,y-.16,t+.48,.215,.23),
                         (x+.18*f,y-.32,t+.86,.18,.192),(x+.2*f,y-.64,t+1.17,.113,.14),
                         (x+.16*f,y-1.16,t+1.31,0,0)],(shade,bone,ivory),7,.12)
                    with b.detail():
                        orb((x,y-.293,d+t-.23),(.229,.133,.355),jade,8,4,.09)
                        orb((x,y+.22,d+t-.12),(.207,.12,.295),bone,6,3,.09)
                with b.detail():
                    orb((knee+.28,-7.04,d+4.25),(.67,.21,.68),body,10,5)
                    for j in range(4):
                        x=knee+1.16+.18*sin(j)
                        lock([(x-.42,-3.66-j*.61,d+2.21,.18,.18),
                              (x-.1,-3.88-j*.61,d+2.94,.35,.49),
                              (x,-4.18-j*.61,d+3.41,.22,.34),
                              (x+.2,-4.42-j*.61,d+4.32,0,0)],(deep,jade,foam),0,7)
                    for j in range(3):
                        x=3.4+j*.41+.16*rear
                        y=-1.56-.42*j
                        lock([(x-.72,y,d-.84+j*.57,.29,.45),(x,y,d+.41+j*.57,.64,.81),
                              (x+.19,y+.14,d+1.36+j*.57,.52,.82),(x+.58,y+.27,d+2.58+j*.57,0,0)],(deep,body,jade,foam),0,8)
                    sweep([(3.43,-2.07,d-.61,.015),(3.98,-2.35,d-.06,.09),
                           (4.64,-2.65,d+1.06,.114),(knee+1.56,-2.89,d+1.91,.081),
                           (knee+1.62,-3.29,d+2.73,.04),(knee+1.49,-3.74,d+3.43,0)],
                          (jade,light,fire),5,.92)
                orb((knee+.56,-4.09,d+3),(.93,.99,.94),body,10,6)
                for j in range(3):
                    x=knee+.54
                    with b.detail():
                        lock([(x,-4-.45*j,d+2.56,.55,.25),(x,-4.21-.47*j,d+2.93,.86,.71),(x,-4.9-.44*j,d+3.51,.39,.28),(x,-4.79-.43*j,d+4.18,0,0)],(deep,body,jade,foam),0,7)
            for j in range(1 if far else 3):
                x=knee+.59+.31*j
                lock([(x-.4,-3.26,d+2.51,.49,.5),(x,-3.45-j*.37,d+3.94,.56,.78),
                      (x+.43,-3.31-j*.74,d+5.71,.39,.68),(x+.73,-3.42-j*.93,d+7.28,.23,.39),
                      (x+.37,-2.72-j*1.29,d+9.96-j,0,0)],(deep,jade,foam,silk))

def crown(s):
    broken=old and s==1
    def horn(rr,col=None,n=9):
        sweep(rr,col or (shade,bone,ivory),4 if far else n,.105,soft=.74,flute=.24)
    stem=[(1.86,2.1,7.32,.83),(2.23,3.44,7.97,.69),(2.6,4.68,8.74,.53),(3.15,5.44,10,.5),
          (3.91,5.96,11.61,.43),(4.47,6.38,13.15,.315),(4.72,6.97,14.72,.238),
          (4.84,7.43,16.18,.15),(4.76,8.32,17.77,0)]
    horn(stem[:4] if broken else stem)
    if broken:
        horn([(2.84,5.06,9.35,.58),(2.93,5.22,9.55,.64),(3.28,5.56,10.32,.596),
              (3.39,5.66,10.55,.43),(3.47,5.74,10.7,0)],('be692a',gold,'ffdd72'),12)
        if not far:horn([(3.11,5.36,9.91,.631),(3.17,5.44,10.05,.632)],'ffe79c',12)
    else:
        horn([(3.74,5.79,11.37,.375),(3.94,6.92,11.89,.316),(4.08,8.12,12.42,.242),
              (4.37,9,13.34,.147),(4.73,9.78,14.66,0)])
        horn([(4.28,6.31,12.91,.27),(5.41,6.69,13.67,.23),(6.2,7.24,14.51,.175),(6.91,7.47,16.16,0)])
        if not far:horn([(4.02,7.73,12.27,.218),(3.57,8.52,12.36,.162),(3.24,9.34,12.93,0)])
    horn([(2.45,4.35,8.55,.43),(2.78,5.56,8.48,.32),(2.73,6.69,8.37,.224),(2.44,7.65,8.77,.138),(2.47,8.32,9.52,0)])
    if not far:
        horn([(2.72,5.99,8.44,.22),(3.52,6.78,8.72,.16),(3.97,7.55,9.38,0)])
        for t in [.15,.42,.8]:
            p=A(stem[0])*(1-t)+A(stem[1])*t
            horn([(*p[:3],p[3]+.11),(*(p[:3]+[.05,.18,.1]),p[3]+.08)],(shade,gold),10)

def eyes():
    # Tilt the plane toward the muzzle. Upper and lower lids meet in a long ink tail.
    cen=A([2.756,.945,5.98])
    u=A([-.49,0,-.872]);v=A([0,1,0]);w=np.cross(u,v)
    def pt(x,y,z):return cen+u*x+v*(y-.126*x)+w*z
    def gem(x,y,z,r,c,e=0,n=12,m=6):
        orb(pt(x,y,z),r,c,n,m,e,[u-.126*v,v,w])
    if far:
        gem(0,0,.21,(1,.45,.34),fire,1.55,6,3)
        return
    gem(0,0,-.06,(1.36,.739,.539),ink)
    gem(0,0,.15,(1.02,.468,.415),('ffbc31' if not old else '72e3ff'),1.02,16)
    gem(.23,0,.49,(.399,.406,.139),("f17614" if not old else "257fce"),.67)
    gem(.24,0,.603,(.143,.324,.047),ink)
    gem(.35,.14,.654,(.092,.083,.026),ivory,2.2,7,4)
    def line(pts,c,n=7,e=0):sweep([(*pt(x,y,z),r) for x,y,z,r in pts],c,n,e)
    for k in (1,-1):
        line([(1.15,-.06,.18,.018),(.84,.14*k,.39,.108),(.39,.29*k,.51,.116),
             (-.17,.35*k,.51,.141),(-.64,.30*k,.41,.13),(-1.12,.16*k,.26,.138),(-1.85,.58,.08,0)],ink)
        line([(1.18,-.14,.13,.06),(.78,.32*k,.29,.147),(.14,.498*k,.38,.147),
              (-.59,.461*k,.35,.161),(-1.19,.256*k,.22,.18),(-2.27,.81,-.15,0)],(jade,body,deep) if k>0 else (jade,foam,jade),8)
    with b.detail():
        line([(-.42,-.66,.25,.02),(-.9,-.67,.24,.063),(-1.37,-.48,.16,.08),(-1.84,-.1,.05,.01)],fire,5,1)
        for i in range(3):gem(-.44-i*.32,-.91+.039*i,.145,(.074,.085,.109),spark,.72,6,3)

def nostril():
    # Flared rolled lip with a recessed throat
    center=A([1.29,.645,.91])
    w=norm(A([.62,.54,-.57]));u=norm(np.cross([0,1,0],w));v=np.cross(w,u)
    t=np.arange(14)*tau/14
    V=[];C=[]
    for h,r,c in [(-.48,1.08,body),(.12,1.12,deep),(.36,.93,jade),(.44,.75,bone),(.42,.65,lip),(.22,.58,ink),(.145,0,ink)]:
        V.append(center+w*h+np.outer(.62*r*np.cos(t),u)+np.outer(.51*r*np.sin(t),v))
        C.append([hexc(c)]*len(t))
    grid(V,C,soft=.83)

def face():
    def skull(prof,c,n=16):
        sweep([(0,y,d,x,h) for d,y,x,h in prof],c,8 if far else n,axis=True,sq=.76,soft=.91)
    skull([(0,-.15,.94,.52),(.22,-.06,1.65,.89),(.75,-.09,1.96,1.14),
        (1.51,-.19,2.01,1.07),(2.67,-.28,1.92,.941),(3.73,-.034,2.08,1.18),
        (4.82,.32,2.52,1.65),(6,.46,2.95,2.26),(7.3,.36,3.39,2.77),
        (8.41,.28,3.42,2.75),(9.73,.19,3.07,2.52),(11.55,0,2.31,2.21)],(deep,body,jade,body,deep),20)
    skull([(.31,-1.08,1.13,.21),(.66,-1.31,1.74,.45),(1.66,-1.55,1.92,.58),
           (3.02,-1.56,1.81,.62),(4.31,-1.6,2.14,.67),(5.81,-1.38,2.73,.96),
           (7.49,-1.17,3.05,1.37),(9.07,-1.01,2.75,1.32),(10.61,-.62,2.36,.92)],(shade,bone,ivory,bone,shade))
    for s in both():
        crown(s)
        eyes()
        if not far:
            nostril()
            smile=[(.05,-.83,.19,.112),(1.24,-.89,.39,.14),(1.74,-.958,.95,.155),(1.85,-1.07,1.6,.137),
                   (1.79,-1.12,2.66,.135),(1.91,-1.06,3.71,.13),(2.22,-1,4.63,.156),(2.6,-.84,5.46,.197),
                   (2.89,-.52,6.21,.18),(3.25,-.17,6.95,0)]
            sweep(smile,ink,8)
            sweep([(x+.012,y-.169,d+.082,r*.83) for x,y,d,r in smile],(shade,ivory,bone),7)
            sweep([(1.76,-.93,1.31,.21),(1.91,-1.29,1.36,.182),(1.98,-1.57,1.51,.119),(1.96,-1.77,1.69,0)],ivory,8)
            with b.detail():
                for i in range(3):
                    sweep([(.2,.82+i*.18,2.11+.78*i,.03),(.81,.71+i*.164,2.36+.78*i,.108),
                         (1.42,.46+i*.139,2.66+.78*i,.098),(1.77,.072+i*.14,3.22+.78*i,0)],(jade,foam,jade),6)
        # Eyebrow, cheek and pointed ear
        lock([(1.11,1,3.83,.19,.16),(1.96,1.52,4.39,.54,.4),(2.67,1.94,5.29,.68,.52),
              (3.16,2.27,6.37,.69,.6),(3.28,2.31,7.55,.52,.58),(3.39,2.76,8.84,.32,.41),
              (3.98,3.51,10.35,0,0)],(body,jade,foam,silk),.48,9,(0,.04,.14))
        if not far:
            lock([(2.03,1.33,4.02,.094,.07),(2.83,1.66,4.86,.19,.16),(3.36,1.91,5.63,.23,.179),
                  (3.81,2.01,6.66,.2,.21),(3.92,2.54,7.94,.145,.14),(4.08,3.35,8.79,0,0)],(shade,bone,ivory),0,7,.16)
        lock([(2.53,-.49,5.99,.4,.39),(3.14,-.26,7.18,.7,.91),(3.68,.49,8.61,.89,1.05),
              (4.29,.89,10.25,.61,.83),(5.3,1.34,12.43,0,0)],(deep,body,jade,foam),.38,8)
        lock([(2.57,1.56,7.63,.54,.49),(3.67,1.92,8.75,.83,.58),(4.9,2.23,10.02,.86,.51),
              (5.94,2.88,11.12,.5,.31),(6.64,3.54,12.45,0,0)],(deep,body,jade,deep),.36,7)
        if not far:
            lock([(3.31,1.88,8.26,.2,.17),(4.31,2.46,9.34,.64,.18),(5.38,2.78,10.51,.57,.15),(6.54,3.49,12.24,0,0)],(shade,spark,bone),.32,6)
    if not far:
        for s in both():
            with b.detail():
                sweep([(2.06,-.21,4.41,.02),(2.52,-.28,5.26,.069),(2.95,-.47,6.15,.12),
                       (3.55,-.39,7.07,.156),(4.1,-.1,8.03,.12),(4.46,.59,9.08,.025)],
                      (body,jade,light,bone),6,(0,.27,.94))
                sweep([(1.69,.054,1.23,.09),(1.96,.115,1.94,.118),(1.94,.13,2.46,.071),
                       (1.8,.18,3.05,0)],(foam,jade,body),6,.19)
                for j in range(3):
                    orb((1.92-j*.043,-.46,.18*j+1.99),(.066,.065,.071),bone,6,3,.31)
        for i in range(4):
            d=3.26+i*1.22;y=np.interp(d,[3.26,4.82,6,7.3],[.73,1.92,2.74,3.13])
            lock([(0,y-.14,d,.28,.28),(0,y+.34,d+.63,.69,.37),(0,y+.83,d+1.15,.48,.29),
                  (0,y+1.44,d+2.36,0,0)],(deep,jade,foam) if i!=1 else (shade,gold,ivory),0,8)

def hair():
    for s in both():
        # long barbels rise away from the muzzle then describe a wave on either side
        pts=[(1.37,-.36,.88,.25),(2.4,-.44,1.32,.218),(3.68,-.74,1.9,.19),
             (5.07,-1.41,2.96,.167),(6.47,-2.1,4.6,.15),(7.46,-2.42,6.47,.135),
             (8.41,-2.31,8.36,.127),(9.22,-1.78,10.23,.12),(9.73,-.76,12.04,.111),
             (9.88,.49,13.95,.104),(9.75,1.81,15.79,.092),(9.22,2.95,17.59,.087),
             (8.47,3.75,19.5,.082),(7.42,4.07,21.38,.067),(6.23,3.86,23.27,.056),
             (5.47,3.21,25.15,.047),(5.37,2.49,26.86,0)]
        sweep([(x,y+.24*s*sin(d*.38),d,r*(1.5 if far else 1)) for x,y,d,r in pts],(gold,bone,ivory,light),3 if far else 7,(.18,.53,1.58),axis=True,cap=False)
        if not far:
            orb((1.92,-.44,1.24),(.39,.37,.44),shade,10,5)
            orb((2.2,-.44,1.29),(.223,.274,.291),fire,8,4,1.1)
        for j in range(1 if far else 3):
            d=1.14+j*1.21
            x=.71+.47*j
            dep=1.32 if old else 1
            lock([(x,-1.57,d,.52,.28),(x+.14,-2.33,d+.61,.63,.7),
                  (x+.19,-3.04*dep,d+1.52,.59,.68),(x+.46,-3.87*dep,d+3.1,.48,.64),
                  (x+.88,-(4.49-.6*j)*dep,d+5.82,.38,.54),(x+1.39,-(5.31-.74*j)*dep,d+8.13,.26,.34),
                  (x+.97,-(4.73-.45*j)*dep,d+11.3-j*.98+4*old,0,0)],(shade,bone,ivory,silk),0,7)
        for j in range(3):
            for i in range(1 if far else 3):
                a=(-.45,.25,1.11)[j]+.16*i
                d=6.5+j*1.25+i*1.72
                r=radius(d)+.68
                def p(t,h,w,v):
                    return (cos(a)*(r+h),sin(a)*(r+h)+v,d+t,w*.78,w*1.32)
                lock([p(0,-.7,.54,0),p(1.43,.35,1.06,-.16),p(3.21,1.12,1.07,-.81),
                      p(5.34,1.59,.85,-1.2),p(7.82,1.52,.56,-.98),p(9.31,2,.36,-.36),
                      p(11.86+.72*sin(i+j),2.64,0,.46)],(deep,body,jade,foam,silk),a,7)
        if not far:
                    with b.detail():
                        lock([p(.8,.56,.13,.3),p(2.31,1.71,.21,.06),p(4.13,2.32,.23,-.74),
                              p(6.24,2.61,.16,-1.12),p(9.17,2.33,.09,-.17),p(12.9,3.47,0,.95)],
                             (body,jade,foam,silk),a,5,(.08,.27,.69))
        for i in range(2 if far else 5):
            d=13.6+i*2.32
            a=.36+.52*(i%2)
            r=radius(d)
            lock([(r*.71,.73,d,.52,.52),(r+.87,1.89,d+1.79,.84,1.53),
                  (r+1.6,1.59,d+3.64,.68,1.44),(r+2,1.77,d+6.7,.46,.84),
                  (r+2.29,3.15,d+9.3,0,0)],(deep,body,jade,foam),a,7)
        for j in range(2 if far else 4):
            d=6+j*1.86
            y=j*1.33-1.45
            lock([(2.5,y,d,.13,.18),(3.65,y+.52,d+1.66,.46,.66),
                  (4.83,y+.28,d+3.36,.41,.75),(5.61,y-.8,d+5.3,.37,.69),
                  (6.16,y-1.07,d+7.13,.29,.52),(6.43,y-.57,d+9,.21,.353),
                  (6.58,y+.83,d+10.85,.146,.29),(6.27,y+1.63+.63*sin(j*2),d+12.42+1.3*cos(j*3),0,0)],
                 (deep,jade,foam,silk) if j%2 else (body,foam,silk,foam),.35,6,(0,.1,.41))
        if not far:
            sweep([(2.21,-1.34,5.12,.11),(3.82,-1.22,6.76,.2),(4.63,-1.61,8.46,.17),
                  (5.46,-2.75,10.22,.13),(6.18,-3.32,12.02,.11),(6.68,-3.57,13.87,.09),
                  (6.99,-3.46,15.69,.07),(7.33,-2.91,17.43,.046),(7.38,-1.66,19.47,0)],
                  (shade,bone,fire,light),6,(.15,.29,1.43),axis=True)
            for j in range(2):
                with b.detail():
                    lock([(1.23,-1.84,1.24+1.4*j,.17,.09),(1.78,-2.49,1.84+1.4*j,.23,.19),
                          (1.82,-3.51*dep,3.63+1.24*j,.2,.28),(2.02,-4.24*dep,5.12+1.43*j,.175,.26),
                          (2.35,-4.78*dep,6.99+1.31*j,.15,.23),(2.63,-4.97*dep,8.82+j,.13,.189),
                          (2.86,-4.82*dep,10.6+j,.1,.14),(2.63,-4.1*dep,13+3*old+j,0,0)],
                         (bone,ivory,foam,silk),0,6,(0,.21,.68))
    lock([(0,-1.78,1.51,.69,.37),(0,-2.86,2.38,1,.71),(0,-4.48,4.23,.87,.91),
          (0,-5.46,6.62,.62,.64),(0,-5.96,9.65,.41,.51),(0,-6.74,13.67+old*5,0,0)],(shade,bone,silk,foam))

def pearl():
    global b,far
    b=B()
    for far in (False,True):
        b.cur=b.farv if far else b.k
        orb([0,0,0],1.22 if far else .93,'ffda8c',8 if far else 16,5 if far else 9,1.35)
        core=b.cur['s'][0]
        p=core['p']
        field=np.clip(.45+.5*p[...,1]+.18*np.sin(6*p[...,2]+2*p[...,1]),0,1)
        core['c'][...,:3]=hexc('ffa647')+field[...,None]*(hexc('c8fffa')-hexc('ffa647'))
        for side in range(6):
            R=([rot(0,t) for t in (0,90,180,270)]+[rot(90),rot(-90)])[side]
            def scroll():
                Q=[]
                for t in np.linspace(0,1,4 if far else 25):
                    a=.785+t*(4.31 if far else 7.31)
                    r=1.38*(1-t)**2+.13
                    x,y=r*cos(a),r*sin(a)
                    p=norm(A([x,y,1]))@R.T
                    width=(.197 if far else .181)*(.4+.57*sin(pi*t)**.7-.38*t**7)
                    Q.append((*(p*1.344),width,width*.81))
                sweep(Q,('995529','e69436','ffe496','58eedb'),3 if far else 7,(.01,.06,.39),cap=not far,flute=.36)
                if not far:
                    orb(Q[-1][:3],.117,'81ffec',7,4,1)
                    orb(Q[0][:3],.164,'bc7624',7,3,.07)
                    orb(A(Q[0][:3])*1.088,.103,'fff3aa',6,3,.93)
            scroll()
        V=np.concatenate([q['p'] for q in b.cur['s']])
        lo,hi=V.min((0,1)),V.max((0,1))
        for q in b.cur['s']:q['p']=(q['p']-(lo+hi)*.5)*3/(hi-lo)
    print('pearl',count(b.k),count(b.farv))
    return b

def split_z(k):
    # Bisect the longest axial edge first, including its mate on the adjacent face.
    for d in k.get('s',[]):
        while True:
            z=d['p'][...,2]
            wide=np.ptp(z,axis=1)>1.99999
            if not wide.any():break
            j=np.argmax(abs(z[wide]-np.roll(z[wide],-1,axis=1)),axis=1)
            idx=(j[:,None]+np.arange(3))%3
            for key,v in d.items():
                q=v[wide][np.arange(len(j))[:,None],idx]
                m=.5*(q[:,0]+q[:,1])
                d[key]=np.concatenate([v[~wide],np.stack([q[:,0],m,q[:,2]],1),np.stack([m,q[:,1],q[:,2]],1)])
def dragon(elder):
    global old,b,far
    old=elder
    palette(old);b=B()
    for far in (False,True):
        b.cur=b.farv if far else b.k
        with b.at(k=(1,1,-1)):
            for make in (trunk,rivers,crest,legs,plume,face,hair):
                make()
                print(make.__name__,count(b.k),count(b.detv),count(b.farv))
        split_z(b.cur)
    split_z(b.detv)
    for k in (b.k,b.detv,b.farv):
        p=np.concatenate([d['p'] for d in k['s']])
        print(len(p),p.min((0,1)),p.max((0,1)),np.ptp(p[:,:,2],axis=1).max())
    return b

def readback(tag):
    raw=(out/('sk_dragon_'+tag+'.glb')).read_bytes()
    n=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+n])
    def acc(j):
        a=doc['accessors'][j];v=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,{5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']],
            offset=28+n+v['byteOffset'],count=v['byteLength']//(1 if a['componentType']==5121 else 4)).reshape(a['count'],-1)
    data={}
    for o in doc['nodes']:
        g=doc['meshes'][o['mesh']]['primitives'][0];f=acc(g['indices']).reshape(-1,3)
        p,N,c,l=[acc(g['attributes'][key]).astype(float) for key in ('POSITION','NORMAL','COLOR_0','TEXCOORD_1')]
        assert np.isfinite(p).all() and np.isfinite(N).all()
        assert np.allclose(np.linalg.norm(N,axis=1),1,atol=1e-4)
        assert np.all((l[:,1]>=0)&(l[:,1]<=2.4))
        assert len(f)<=({'mesh':3000,'far':200} if tag=='pearl' else {'mesh':40000,'det':20000,'far':7000})[o['name']]
        assert tag=='pearl' or np.max(np.ptp(p[f,2],axis=1))<=2
        data[o['name']]=(p,N,c/255,l,f)
    if tag!='pearl':
        assert set(data)=={'mesh','det','far'}
        for k in ['mesh','far']:
            assert data[k][0][:,2].min()==-150 and data[k][0][:,2].max()==0
    return data

def bend(p,n,s):
    # Arc-length lookup. The older dragon banks in towards the pearl before crossing.
    u=np.linspace(0,170,1701)
    t=u*.049-.54
    r=14.8
    x=-s*r*np.sin(t)
    y=s*r*np.cos(t)
    z=sqrt(1-(r*.049)**2)*(75-u)+s*6
    if s<0:
        # Keep the muzzle and antler roots on one tangent.
        f=np.clip((u-11)/32,0,1)
        def lead(q,t0,t1,t2):
            k=430
            middle=(1-f)**2*((1+2*f)*t0+32*f*t1)+f*f*((3-2*f)*q[k]-32*(1-f)*t2)
            return np.where(u<11,t0+(u-11)*t1,np.where(u<43,middle,q))
        x=lead(x,6.1,-.19,0)
        y=lead(y,-14.2,-.15,.724)
        z=lead(z,z[110]+5,-1.05,-.688)+1
    line=np.stack([x,y,z],1)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    def sample(q):return np.stack([np.interp(-p[:,2],arc,a) for a in q.T],1)
    path=sample(line)
    front=norm(sample(-np.gradient(line,axis=0)))
    right=norm(np.cross([0,1,0],front));up=np.cross(front,right)
    def transform(v):return v[:,0:1]*right+v[:,1:2]*up+v[:,2:]*front
    return path+transform(p*[1,1,0]),transform(n)

def proof():
    for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.max_bounces=2
    S.cycles.use_denoising=True;S.render.use_persistent_data=True
    S.render.threads_mode='FIXED';S.render.threads=12
    S.view_settings.look='AgX - Medium High Contrast'
    S.render.image_settings.color_mode='RGB'
    def obj(data):
        o=bpy.data.objects.new('court',data);S.collection.objects.link(o);return o
    cam=obj(bpy.data.cameras.new('lens'));S.camera=cam
    cam.data.clip_end=5000;cam.data.sensor_fit='HORIZONTAL'
    S.world=bpy.data.worlds.new('sky');S.world.use_nodes=True
    sky=S.world.node_tree
    world=sky.nodes['Background']
    coords=sky.nodes.new('ShaderNodeTexCoord')
    split=sky.nodes.new('ShaderNodeSeparateXYZ')
    sky.links.new(coords.outputs['Window'],split.inputs[0])
    grad=sky.nodes.new('ShaderNodeMixRGB')
    sky.links.new(split.outputs['Y'],grad.inputs[0])
    sky.links.new(grad.outputs[0],world.inputs[0])
    key=obj(bpy.data.lights.new('key','SUN'));key.rotation_euler=(.91,0,.79);key.data.angle=.16
    rim=obj(bpy.data.lights.new('edge','SUN'));rim.rotation_euler=(-1.18,0,.98);rim.data.angle=.23;rim.data.color=(.51,.78,1)
    mat=bpy.data.materials.new('Game tint + emission');mat.use_nodes=True
    tree=mat.node_tree;bs=tree.nodes['Principled BSDF']
    for label,channel in [('Tint','Base Color'),('Emit','Emission Color')]:
        attr=tree.nodes.new('ShaderNodeVertexColor');attr.layer_name=label
        tree.links.new(attr.outputs[0],bs.inputs[channel])
    bs.inputs['Roughness'].default_value=.47;bs.inputs['Emission Strength'].default_value=2.2
    assets={k:readback(k) for k in ('a','b','pearl')}
    def clear():
        for o in list(S.objects):
            if o.type=='MESH':bpy.data.meshes.remove(o.data,do_unlink=True)
    def place(tag,offset=(0,0,0),fly=0,lod=False):
        for part,(p,n,c,l,f) in assets[tag].items():
            if (part=='far')!=lod:continue
            if fly:p,n=bend(p,n,fly)
            mesh=bpy.data.meshes.new(tag)
            mesh.from_pydata(((p+offset)[:,[0,2,1]]*[1,-1,1]).tolist(),[],f.tolist())
            mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
            mesh.normals_split_custom_set_from_vertices((n[:,[0,2,1]]*[1,-1,1]).tolist())
            for label,rgb in [('Tint',c[:,:3]*(.25+.75*c[:,3:])),('Emit',c[:,:3]*l[:,1:])]:
                a=mesh.color_attributes.new(label,'FLOAT_COLOR','POINT')
                a.data.foreach_set('color',np.c_[rgb,np.ones(len(p))].astype('f').ravel())
            mesh.materials.append(mat);obj(mesh)
    def shot(title,look,direction,width,height,span,night=False,dist=0):
        key.data.energy=.42 if night else 3.6;rim.data.energy=1.05 if night else 3.1
        key.data.color=(.52,.6,1) if night else (1,.90,.78)
        grad.inputs[1].default_value=(.036,.062,.147,1) if night else (.67,.74,.9,1)
        grad.inputs[2].default_value=(.002,.006,.035,1) if night else (.124,.282,.56,1)
        cam.data.type='PERSP' if dist else 'ORTHO';cam.data.ortho_scale=span
        if dist:cam.data.lens=36*dist/span
        def conv(q):return Vector((q[0],-q[2],q[1]))
        d=conv(direction).normalized()
        cam.location=conv(look)+d*(dist or 250);cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        scale=.54 if 'quick' in args else 1
        S.render.resolution_x=int(width*scale);S.render.resolution_y=int(height*scale)
        S.cycles.samples=2 if 'quick' in args or title.startswith('field') else 5
        S.render.filepath=str(pic/(title+'.png'));bpy.ops.render.render(write_still=True)
    if 'flight' not in args:
        for tag in ('a','b'):
            clear();place(tag)
            shot('head_'+tag,(0,1.18,-8.6),(1,.125,.83),1520,1024,30,False,40)
            shot('paws_'+tag,(3.85,-5.4,-30.7),(.6,-.91,-1),1220,810,11,False,27)
            shot('tail_'+tag,(0,0,-140),(1,-.43,.12),1300,780,25)
        clear();place('a',(0,10,0));place('b',(0,-10,0))
        shot('side',(0,1,-75),(1,0,0),2480,710,157)
        shot('below',(0,1,-75),(sqrt(3),-1,0),2480,750,157)
        clear();place('pearl')
        shot('pearl',(0,0,0),(.31,.177,1),920,810,4.05)
        shot('pearl_night',(0,0,0),(-.54,-.17,1),920,810,4.05,True)
        clear();place('a')
        shot('relief',(2.5,-.1,-40),(1,.18,.38),1380,750,21)
    for lod in (False,True):
        clear();place('a',fly=1,lod=lod);place('b',fly=-1,lod=lod)
        place('pearl',(13,7.3,62),lod=lod)
        for night in (False,True):
            time='night' if night else 'day'
            if 'quick' not in args:
                distance=2000 if lod else 300
                shot(f'field_{distance}m_'+time,(0,0,0),(1,-.22,0),1680,560,distance,night,distance)
            if lod:
                shot('far_'+time,(0,0,0),(1,-.22,0),1720,810,140,night,2000)
            else:
                shot('dance_'+time,(0,0,2),(1,-.22,0),1940,946,140,night,300)
                shot('pass_'+time,(4,12,51),(1,-.23,-.09),1560,970,39,night,40)

if __name__=='__main__':
    if 'only' not in args:
        for tag,make in [('pearl',pearl),('a',lambda:dragon(False)),('b',lambda:dragon(True))]:
            obj=make()
            if 'count' not in args:
                obj.save('sk_dragon_'+tag,0 if 'draft' in args else (.42 if tag=='pearl' else 2.45),16,ground=False)
                readback(tag)
    if 'proof' in args:proof()

