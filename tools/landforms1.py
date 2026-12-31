"""The sixteen horizons. Blender -b --factory-startup --python vistas1.py
Optional after -- : names, study, plates, check, verify, retake (build + plates)
Y up. Sections go from east towards south. Distances in metres.
"""
import sys, math, random, json, runpy
from pathlib import Path
from math import pi,tau,sin,cos,sqrt,ceil,atan2
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from kit import B,np,norm,hexc,rot,GAME
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from PIL import Image,ImageDraw
out=H.parent/'pictures'
models=Path(GAME)/'models'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# deep recess, wet stone, local colour, exposed rock, sun edge, soil, vegetation
lands={
'golden':('rolling downs','cliff','60565a 9e927d d6c9ab f7edd1 fff7df 947339 c0bc4b'),
'thorn':('black pinewood','mossrock','161628 2e2936 494453 645a58 a58369 34432d 778543'),
'bell':('cold coast','cliff','202739 364353 536368 898f88 c7c7aa 44603f 97b557'),
'salt':('salt flats','marble','74344f b85e75 e99b9a f6d2c3 fff9eb f1ddce fff7ed'),
'high':('snow mountains','marble','0d2a51 155888 389dc9 85e4f3 c7faff c6ddeb ffffff'),
'frost':('tundra','marble','14162b 273047 3f5d75 4dbac9 bdf6fa 86b6cf e7ffff'),
'storm':('black crags','basalt','141423 232233 38384c 53556b 8095a1 303141 817456'),
'fjord':('wet fjords','cliff','19232f 273741 465458 717c75 b4bcae 36543b 96ab55'),
'silver':('birch country','cliff','393a4d 656776 a5a6ab d6d6cc fff4db 797c55 b4bd6f'),
'violet':('lilac steppe','cliff','382345 60416a 935d86 c38a9c f9cdb3 8d577c e8a5cf'),
'ochre':('stepped mesas','redrock','572532 94382b c65c2f ea8e41 ffc670 ac4831 e9a850'),
'copper':('red canyons','redrock','451f32 722830 a43f2e d77139 fba661 195858 44b291'),
'bone':('white dunes','sand','624039 97654d c49a69 e0be87 f6d6a0 e2bd82 ffe3ad'),
'lion':('gold savannah','cliff','503336 754537 ab6440 d98948 fbc079 9e652b ebc74c'),
'amber':('October forest','cliff','301e2b 51313a 804843 ae6650 e79951 a34621 f99721'),
'blossom':('quiet terraces','mossrock','23323d 364952 59736e 819989 c5c9a6 43683a 99b858')}
A=np.array
X,Y,Z=np.eye(3)
def v(*p):return A(p,float)
def col(c):return pal[c] if isinstance(c,int) else hexc(c)
def mix(c,d,t):return col(c)*(1-t)+col(d)*t
def vec(a):return cos(a)*X+sin(a)*Z
def signed(q,e):return np.sign(q)*np.abs(q)**e
def tris(k):return sum(len(d['p']) for ds in k.values() for d in ds)
def skin(R,C,mat=None,cap=True,base=True,solid=True,soft=.16,reverse=False,emit=0):
    # Explicit normals on the facets with a small contribution from adjacent planes.
    R=A(R);m,n,_=R.shape
    I=np.arange(m*n).reshape(m,n);J=np.roll(I,-1,axis=1)
    f=np.stack([I[:-1],I[1:],J[1:],J[:-1]],2).reshape(-1,4)
    t=f[:,[0,1,2,0,2,3]].reshape(-1,3)
    if cap:t=np.vstack([t,[[I[-1,0],I[-1,j+1],I[-1,j]] for j in range(1,n-1)]])
    if base:t=np.vstack([t,[[0,j,j+1] for j in range(1,n-1)]])
    if reverse:t=t[:,::-1]
    p=R.reshape(-1,3)[t]
    cc=A(C)
    if cc.ndim==2:cc=np.repeat(cc[:,None],n,axis=1)
    colors=cc.reshape(-1,3)[t]
    N=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    valid=np.linalg.norm(N,axis=1)>1e-7
    N=norm(N)
    M=np.zeros((m*n,3))
    np.add.at(M,t.ravel(),N.repeat(3,0))
    N=(1-soft)*N[:,None]+soft*norm(M)[t]
    b.tri(p[valid],N[valid],None,mat or layer,colors[valid],emit=emit)
    if far and solid:b.col.append(p[valid])
    return R

def beds(rows,cs,n=9,sq=.78,tilt=0,phase=0,rough=.085,mat=None,cut=.0,twist=0,soft=.18,solid=True,flutes=0):
    """Stone sliced on bedding planes. Insert ledges and stress cracks only in close mesh."""
    seed=sum(rows[-1])*1.81+phase
    a=np.arange(n)*tau/n+phase
    r=1+rough*np.sin(35.32*a+seed)
    T=[];C=[]
    for i,(x,y,z,w,d) in enumerate(rows):
        u=a+twist*i/(len(rows)-1)
        dx=w*signed(np.cos(u),sq)*r;dz=d*signed(np.sin(u),sq)*r
        s=1+rough*.53*np.sin(a*22.1+seed+i)
        dy=(tilt*dx+rough*min(w,d)*(.8*np.sin(4.4*a+i*.36)+.55*np.cos(u*2))) if y>-22 else 0*dx
        T.append(v(x,y,z)+np.stack([dx*s,dy,dz*s],1))
        C.append(col(cs[i])[None]*(1+.11*np.sin(8.37*a+seed+.31*i))[:,None])
    if far or not cut:return skin(T,C,mat,base=rows[0][1]>-23,soft=soft,solid=solid)
    # Fractured arrises, occasional deeper vertical joints.
    T=A(T);C=A(C)
    if cut>0:
        k=3 if cut>=.75 else 2
        j=np.arange(n*k)//k
        f=((np.arange(n*k)%k)/k)[None,:,None]
        rr=T[:,j]*(1-f)+T[:,(j+1)%n]*f
        cc=C[:,j]*(1-f)+C[:,(j+1)%n]*f
        a=np.arange(n*k)[None,:,None]
        h=np.arange(len(T))[:,None,None]
        groove=np.sin(a*2.4+h*.62+seed)
        amt=(groove*.042-np.maximum(groove-.76,0)*.35)*(f>0)*cut
        T=rr+(rr-rr.mean(1,keepdims=True))*amt
        C=cc*(1+amt*3)
    U=[];D=[]
    for i in range(len(T)-1):
        U.append(T[i]);D.append(C[i])
        l=np.linalg.norm(T[i]-T[i+1],axis=1).mean()
        num=int(l/(10 if not flutes else 5.2))
        if rows[i][1]<-20:num=0
        for j in range(num):
            q=(j+.48+.16*sin(seed+i*29+j*3.7))/num
            for off,scale,tone in [(-.074,-.023,.66),(0,.018,1.18),(.119,.01,1.03)]:
                f=q+off/num
                r=T[i]*(1-f)+T[i+1]*f
                t=C[i]*(1-f)+C[i+1]*f
                U.append(r+(r-r.mean(0))*scale*abs(cut)*(flutes or 1))
                D.append(t*(1+(tone-1)*abs(cut)))
    return skin(U+[T[-1]],D+[C[-1]],mat,base=rows[0][1]>-23,soft=soft,solid=solid)

def sweep(rows,cs,n=7,mat=None,axis=None,sq=1,rough=.07,soft=.32,solid=True,phase=0):
    # A transported section for curved stems, wave crests, vaults and ribs.
    pts=A([r[:3] for r in rows],float)
    dirs=norm(np.gradient(pts,axis=0))
    a=np.arange(n)*tau/n+phase
    u=axis if axis is not None else (Z if abs(dirs[0,2])<.78 else X)
    T=[];C=[]
    for i,(p,h,row) in enumerate(zip(pts,dirs,rows)):
        u=norm(u-h*(u@h));w=np.cross(u,h)
        r=1+rough*np.sin(a*13.3+row[0]*.07+i*.4)
        T.append(p+np.outer(signed(np.cos(a),sq)*r*row[3],u)+np.outer(signed(np.sin(a),sq)*r*row[-1],w))
        C.append(col(cs[i])[None]*(1+.16*np.cos(41.23*a+phase))[:,None])
    return skin(T,C,mat,solid=solid,soft=soft)

def lump(p,w,h,d,c,n=6,mat=None,solid=False):
    x,y,z=p
    return beds([(x,y-h*.76,z,w*.63,d*.72),(x,y,z,w,d),(x+w*.12,y+h*.7,z,w*.76,d*.68),(x,y+h,z,w*.46,d*.52)],
                [col(c)*.6,col(c)*.9,c,col(c)*1.15],n,phase=x*.74,rough=.14,mat=mat,solid=solid)

def way(x,z,end,y=17,dx=0,w=5,soil=5,angle=0):
    # The exposed spine of the trail, two shoulders and a pair of buried talus slopes.
    global route,post,walk
    route=[];T=[];D=[]
    length=z-end
    for j in range(9):
        f=j/8
        p=v(x+dx*f,.25+min(1,f/.75)*(y-.25),z-f*length)
        if angle:
            a=angle*f
            p=v(x*cos(a)+z*sin(a),p[1],z*cos(a)-x*sin(a))
            right=norm(p*XZ)
        else:right=X
        route.append(p)
        r=(max(w,4.95) if j==7 else w)*(1+.095*sin(j*4))*(1 if name=='amber' else 1+.18*sin(j*1.9))
        if j==7:r=max(4.25,r)
        k=min(12,length*.19)
        t=col(soil)
        T.append([p+Z*(.2 if j==0 and y<6 else .063 if j==0 and dx else (-.29 if j==8 and y<6 else 0))+right*u+Y*h for u,h in [(-r-k,-26-p[1]),(-r-k*.88,-p[1]+.06),(-r*1.25,-.8),(-r,0),(r,0),(r*1.34,-1.2),(r+k,-p[1]),(r+k,-26-p[1])]])
        D.append([col(0),col(1),col(2),t,t,col(2),col(1),col(0)])
    # Tangent points along -Z. The trail is level across its walkable width.
    sel=[0,3,6,8] if far else range(9)
    if name not in ('ochre','amber','blossom','frost'):
        tail=A(T[-1]);tail[:,2]-=max(11,y*1.55)
        tail[:,1]=np.where(tail[:,1]<-20,-26,-.08)
        tail[:,0]=x+(tail[:,0]-x)*.84+dx
        T.append(tail);D.append(D[-1])
        sel=list(sel)+[9]
    # Keep all tread edges in collision.
    if far:
        skin(T,D,solid=True)
        b.cur['s'].pop()
    skin([T[i] for i in sel],[D[i] for i in sel],'grass' if name in ('golden','bell','blossom') else 'gravel',soft=.08,solid=False)
    post=route[7]+right*3.16
    walk=route[:]
    if not far:
        for label,p in [('foot',route[0]),('ledge',route[7]),('sign',post)]:b.mark(label,p)
XZ=X+Z
def vi_golden():
    way(0,63,-36,18,soil=6)
    for s,h,w,z in [(-1,87,54,-4),(1,62,45,9)]:
        beds([(s*65,-26,z,58,65),(s*61,5,z,51,61),(s*56,h*.49,z,45,54),(s*52,h*.81,z,45,49),
              (s*45,h*.92,z,45,47),(s*46,h*.95,z,45,46),(s*47,h,z,35,39),(s*44,h+4,z,16,24)],
             [0,1,2,3,4,5,6,6],12,.61,tilt=-s*.22,cut=.87)
        for j in range(3):
            x=s*(32+j*10);a=z+j*16-19
            beds([(x,h-17,a,12,12),(x,h+4-j,a,10,10),(x,h+11-j*3,a,4,5)],[5,5,6],8,rough=.05)
def vi_thorn():
    way(0,62,-26,16)
    for s in [-1,1]:
        beds([(s*43,-26,0,36,64),(s*44,5,0,34,57),(s*38,32,-7,29,47),(s*27,52,-8,21,34),(s*21,58,-10,11,20)],[0,1,2,5,6],10,cut=.88)
    for j in range(6):
        z=-48+j*18
        h=107-abs(j-2)*13+8*sin(j*4.4)
        s=(-1)**j
        rows=[(s*71,-25,z,5),(s*70,6,z,6),(s*65,h*.56,z-4,4.3),(s*45,h*.9,z-7,4.5),(s*19-1.7*j,h,z-12+18*sin(j),4),(-s*18-1.4*j,h*.97,z+15*cos(j*2),4.1),(-s*45,h*.72,z+10,4),(-s*55,h*.35,z+6,4),(-s*62,1,z+4,5),(-s*64,-25,z+3,6)]
        sweep(rows,[0,1,1,2,3,2,2,1,1,0],6 if far else 12,'bark',phase=j)
        if not far:
            for i in range(1,len(rows)-2):
                p,q=A(rows[i][:3]),A(rows[i+1][:3])
                for k in range(7):
                    a=k*2.41+i
                    d=norm(Z*cos(a)+norm(np.cross(q-p,Z))*sin(a))
                    f=p+(q-p)*(k+.44)/7
                    sweep([(* (f+d*3.25),1.3),(*(f+d*4.7),.73),(*(f+d*6.8+norm(q-p)*1.1),.04)],[1,3,4],5,'bark')
def bridge(rows,cs,n=8,**kw):
    return sweep(rows,cs,n,sq=.68,axis=Z,**kw)
def vi_bell():
    way(-39,46,-26,3,dx=-5,soil=2)
    for x,h,w,z in [(-85,79,26,-5),(6,120,28,3),(85,67,22,-13)]:
        beds([(x,-26,z,w,31),(x,3,z,w*.89,21),(x,10,z,w*.72,18),(x,17,z,w,24),(x-3,h*.61,z,w*.93,24),(x-7,h*.91,z,w*.84,20),(x-10,h,z,w*.65,18),(x-11,h+3,z,w*.5,15)],[0,1,0,2,2,3,5,6],10,.72,tilt=.15,cut=1)
    for x,h,z in [(-39,63,0),(47,48,-7)]:
        bridge([(x-34,18,z,16,11),(x-29,h*.72,z+4,16,13),(x-14,h,z,16,11),(x+6,h+3,z-2,15,10),(x+24,h-7,z,14,11),(x+33,19,z,19,12)],[1,2,3,3,2,1],10)
def vi_salt():
    way(14,61,-19,3,dx=-5,soil=5)
    rows=[(-49,-26,0,62,38),(-48,6,0,61,34),(-40,31,-2,56,26),(-21,49,-6,51,16),(6,59,-8,43,10),(32,58,-6,36,8),(48,47,0,28,6),(50,36,6,19,4),(43,29,9,11,2)]
    R=sweep(rows,[0,1,2,3,4,4,3,2,4],16 if far else 40,sq=.67,rough=.055)
    if not far:
        for j in range(1,len(R[0]),2):
            P=R[:,j]
            sweep([(*p,r) for p,r in zip(P,[2,3,2.1,1.7,1.3,1,.8,.53,.16])],[1,2,3,4,4,3,4,4,4],6)
    for i in range(10):
        x=-60+8*sin(i*4);z=45*cos(i*1.6);h=31+23*sin(i*3.53)
        beds([(x,-26,z,10,12),(x,7,z,9,10),(x-15,h+3,z,6,7),(x-15,h+10,z,1,1)],[0,1,2,4],5,mat='marble')
def vi_high():
    way(0,64,-32,18,soil=6)
    for i,(x,z,r) in enumerate([(-43,32,22),(38,26,19),(-49,-22,29),(44,-22,26),(-15,-50,21),(20,-52,18)]):
        beds([(x,-26,z,r*1.32,r),(x,4,z,r*1.25,r),(x+3,30,z,r*.69,r*.8),(x,55,z,r,r*1.12),(x-4,76,z,r*1.14,r*1.08)],[0,2,1,3,4],8,.72,cut=.66)
    beds([(3,48,-16,45,39),(1,62,-5,68,62),(-6,86,-5,70,64),(-7,98,-10,68,61),(-9,107,-15,58,52),(-10,114,-30,34,26)],[0,2,3,5,6,6],12,.55,tilt=-.14,cut=1)
    for i in range(6):
        x=i*21-58;h=94+sin(i*4.11)*9
        beds([(x,54+i%3*6,36,14,15),(x,73,48,15,18),(x+3,h+7,42,12,16),(x+1,h+13,37,10,14)],[1,2,4,6],7,tilt=.26,cut=.66)
def vi_frost():
    way(0,45,-22,15,soil=5)
    beds([(-2,24,-5,23,18),(0,51,0,27,29),(-4,92,1,18,20),(4,128,0,9,8),(15,149,3,1,2)],[0,1,0,1,2],9,cut=.86,mat='basalt')
    for j in range(4):
        rows=[]
        for i in range(12):
            t=i/11;a=j*pi/2+.45+6.6*t**1.7;r=39*(1-t**1.45)
            p=vec(a)*r+v(31*t**6,(-26 if i==0 else (i-1)*16.9),7*t)
            rows.append((*p,17*(1-t**2)+.38,22*(1-t)+1))
        beds(rows,[0,1,2,3,4,3,3,4,3,4,4,6],7,cut=.55,phase=j,twist=1.3)
def vi_storm():
    way(0,73,-27,16,soil=2)
    for i in range(9):
        a=(i+.08*sin(i*5))*tau/9+pi/2+pi/9
        h=104+33*sin(i*2.2)+17*cos(a+1.3)
        rows=[]
        for y,r,w,d in [(-26,58,17,18),(4,58,14,16),(.45*h,56,12,14),(.78*h,42,9,10),(.9*h,32,7,8),(h,20,1.5,2)]:
            rows.append((cos(a)*r,y,sin(a)*r,w,d))
        beds(rows,[0,1,2,3,0,'436079'],7,.54,tilt=.33,cut=.76,phase=a)
def vi_fjord():
    way(-9,68,-24,16)
    for s,h,w in [(-1,143,26),(1,126,34)]:
        beds([(s*53,-26,0,w+12,46),(s*49,4,0,w+9,43),(s*41,54,0,w+6,41),(s*37+8,95,2,w,38),(s*39+18,h-6,0,w,32),(s*39+16,h,0,w-2,31)],[0,1,2,2,5,6],10,.44,tilt=.33,cut=.9)
    beds([(8,51,-3,27,18),(13,75,0,43,32),(15,99,1,40,34),(14,102,1,36,33)],[0,1,3,5],9,.5,cut=.95)
    for j in range(1 if far else 5):
        w=2.2 if not j else .35
        x=12 if not j else 8+j*1.5
        sweep([(x,102.5,25,w,.6),(x,102,36,w,.55),(x,97,40,w,.52),(x-3,48,44,w*.83,.42),(x-6,-23,48,w*1.3,.44)],['eafaff']*5,4,'glassdark',X,rough=.01,solid=False)
        (b.farv if far else b.k).setdefault('g',[]).append((b.farv if far else b.k)['s'].pop())


def vi_silver():
    way(1,65,-43,21,dx=-2,soil=5)
    for i in range(18):
        s=(-1)**i
        x=s*(18+17*(i//6)+4*sin(i*7))
        z=(i//2%3-1)*39+sin(i*5.43)*9
        h=94+37*cos(i*2.3)-i*1.35
        w=7+i%3;d=13+5*sin(i*4)
        beds([(x,-26,z,w+5,d+5),(x,6,z,w+3,d+4),(x+1,h*.37,z,w,d),(x+3,h*.83,z-6,w*.71,d*.74),(x+5,h,z-8,1.8,d*.36)],[1,2,2,3,4],6,.52,tilt=.5,cut=.66,phase=.26)
def vi_violet():
    way(6,55,-15,4,dx=7,soil=5)
    rows=[(-85,-26,0,37,42),(-78,8,1,32,38),(-62,47,2,28,30),(-42,81,-2,25,26),(-15,102,-5,21,20),(20,107,-6,16,16),(52,91,-1,13,13),(60,60,4,14,13),(48,13,5,20,16),(39,-26,6,24,20)]
    bridge(rows,[0,1,2,3,3,4,3,2,2,1],12 if far else 22,soft=.52)
    for i in range(4):
        x=-78-i*8;h=72-i*11
        beds([(x,-26,-8,23,24),(x,3,-8,23,22),(x+21,h*.71,-8,18,16),(x+48,h,-9,5,7)],[0,1,2,3],7,cut=.72,flutes=2)
def vi_ochre():
    way(0,79,35,17,soil=3)
    rows=[(0,-26,0,52,43),(0,7,0,50,38),(0,17,0,39,31),(-3,24,0,28,24),(-5,35,0,27,23),(-6,42,0,32,26),
          (-5,46,0,31,24),(-5,53,1,36,27),(-1,60,1,52,39),(5,69,0,69,50),(7,85,-3,72,53),(9,91,-3,67,47),(9,96,-5,61,41)]
    beds(rows,[0,1,3,1,2,4,1,2,1,2,3,4,3],16,.75,tilt=.04,cut=1,flutes=1.8)
def vi_copper():
    way(-7,49,-24,3,dx=-7,soil=2)
    for s,h,w in [(-1,139,36),(1,113,29)]:
        x=s*66
        beds([(x,-26,0,w+8,39),(x,5,0,w,34),(x,38,2,w-4,31),(x-4,68,-3,w-3,27),(x-6,96,-6,w,27),(x-4,h-6,-5,w-5,23),(x-6,h,-4,w-9,20)],[0,1,2,2,1,3,4],10,.55,tilt=-.2,cut=.84)
    for h,z in [(45,12),(102,-9)]:
        bridge([(-57,h-32,z,21,18),(-40,h-8,z,16,14),(-16,h+3,z,12,10),(9,h+4,z-1,12,9),(33,h,z-4,15,13),(55,h-26,z-3,17,17)],[1,2,3,3,2,1],10)
def vi_bone():
    way(0,64,-31,5,soil=6)
    for s in [-1,1]:
        beds([(s*55,-26,0,47,49),(s*55,1,0,45,46),(s*49,15,0,34,38),(s*42,21,1,22,27)],[1,2,5,6],9,soft=.77)
    for i in range(10):
        x=-91+i*20;h=72-abs(i-4)**1.6*3.45
        z=9*sin(i*.78)
        c='f6dfb7' if i<6 else 'dfc398'
        p=v(x,h,z)
        def joint(k):
            return v(-91+20*k,72-abs(k-4)**1.6*3.45,9*sin(k*.78))
        sweep([(*(p*.37+joint(i-1)*.63),8),(*(p*.37+joint(i+1)*.63),7)],[c,3],4 if far else 10,axis=Z)
        if i in range(1,9):
            sweep([(*p,6),(*(p+Y*16-X*6),.81)],[2,c],3 if far else 8)
        if i in (0,9):continue
        for s in [-1,1]:
            r=(.77+.22*sin(i*1.3))*(1 if s>0 else .88)
            rows=[(*p,6),(x-1,h-3,z+s*23*r,5.2),(x-4,h*.71,z+s*44*r,4.4),(x-5,h*.33,z+s*47*r,3.8),(x-2,4,z+s*39*r,3),(x+2,-26,z+s*29*r,3)]
            sweep(rows,[2,c,c,3,2,1],4 if far else 9,axis=X)
def vi_lion():
    way(-6,51,-20,16,soil=5)
    for i,(x,y,z,w,h,d) in enumerate([(-37,11,2,26,27,31),(27,10,-6,26,31,27),(52,3,14,23,25,23),(-5,52,1,55,23,31),(1,83,-4,26,16,24),(17,111,1,39,18,28),(-2,136,2,17,12,17)]):
        L=[(x+w*u,y+h*a,z+w*t,w*r,d*r) for u,a,t,r in [(-.09,-1,0,.5),(-.03,-.85,.05,.78),(0,-.5,0,.97),(0,.18,0,1),(.09,.72,-.07,.87),(.12,.97,-.09,.55)]]
        if i<3:L.insert(0,(x,-26,z,w*.85,d*.78))
        beds(L,([0] if i<3 else [])+[1,2,2,2,3,4],10,.77,tilt=.15*sin(i*2),phase=i,rough=.065,soft=.64,cut=.36)
def vi_amber():
    # Petrified barrel with an annular, broken end grain, open all the way through.
    way(0,86,-81,16,w=3.7,soil=2)
    a=np.arange(12 if far else 28)*tau/(12 if far else 28)
    R=[];C=[]
    for j,z in enumerate([78,60,27,-14,-49,-79]):
        h=8+12*j/5
        f=1+.1*sin(j*2.7)
        r=15*f*(1+.09*np.cos(a*9))
        if j==0:r*=1.19
        center=v(0,h,z)
        R.append(center+np.stack([r*np.cos(a),r*np.sin(a),np.sin(a*5+j)*2.6],1))
        C.append(col(2)[None]*(.88+.3*np.sin(7*a))[:,None])
    for i in range(5,-1,-1):
        p=R[i].mean(0)
        R.append(p+(R[i]-p)*v(.67,.67,1.08))
        C.append(C[i]*(.82 if i in (0,5) else .43))
    skin(R+[R[0]],C+[C[0]],'bark',cap=False,base=False,reverse=True)
    for i in [-1,1]:
        beds([(i*18,-26,0,11,81),(i*17,4,0,10,76),(i*15,11,-10,7,67),(i*13,18,-31,4,42)],[0,1,2,5],8,cut=.8)
    for j in range(9):
        a=j*tau/9
        u=v(cos(a),sin(a),0)
        p=v(0,9,64)
        sweep([(*(p+u*13),6),(*(p+u*22+Z*11),4.3),(*(p+u*34+Z*15),2.7),(*(p+u*42+Z*5),.44)],[1,2,3,3],5 if far else 9,'bark')
def vi_blossom():
    for i,(x,z,w,h) in enumerate([(0,0,27,142),(-58,-21,18,106),(-39,27,13,67),(46,-23,18,94),(64,14,12,62),(-23,-51,17,121)]):
        beds([(x,-26,z,w+4,w+3),(x,4,z,w,w),(x-2,h*.27,z,w*.83,w*.87),(x-4,h*.67,z,w*.74,w*.84),(x-1,h*.89,z,w*.77,w*.8),(x+1,h-3,z,w*.69,w*.66),(x+1,h,z,w*.6,w*.64)],[0,1,2,3,2,5,6],9,.81,cut=.92,tilt=.11)
    stair()


def tree(p):
    q=p.reshape(-1,3)
    return BVHTree.FromPolygons(q.tolist(),np.arange(len(q)).reshape(-1,3).tolist(),all_triangles=True)
def pack(k):
    return np.concatenate([d['p'] for ds in k.values() for d in ds])
def rays(P,verbose=False,side=0):
    tr=tree(P);prev=None;bad=[];dist=0;steps=[]
    for p,q in zip(walk,walk[1:]):
        m=ceil(np.linalg.norm((q-p)*XZ)*2)
        for i in range(m+int(np.array_equal(q,walk[-1]))):
            pos=p+(q-p)*i/m
            pos+=(norm(pos*XZ) if name=='blossom' else norm(np.cross(q-p,Y)))*side
            hit=tr.ray_cast(Vector(pos+Y*.62),(0,-1,0),1.4)[0]
            step=abs(hit[1]-prev) if hit and prev is not None else 0
            if not hit or step>.3501 or abs(hit[1]-pos[1])>(.252 if name=='blossom' else .035):bad.append(('floor',pos.round(1).tolist()))
            if hit:prev=hit[1]
            for h in (.48,1.22,1.9):
                if any(tr.ray_cast(Vector(pos+Y*h),d,.53)[0] for d in (X,-X,Z,-Z)):
                    bad.append((h,pos.round(1).tolist()))
            steps.append(step)
            if verbose:print(('  %6.2f %6.2f %6.2f  floor %6.2f step %.3f  knee chest head '+('clear' if not bad else 'review'))%( *pos,prev if hit else -99,step))
    print('rays',len(steps),'max %.3f'%max(steps),'issues',len(bad),bad[:3])
    return not bad

def make(key):
    global name,b,layer,pal,far,rng
    name=key;b=B(102)
    place,layer,cs=lands[key];pal=[hexc(c) for c in cs.split()]
    for far in (True,False):
        rng=random.Random(733+list(lands).index(name))
        b.cur=b.farv if far else b.k
        globals()['vi_'+name]()
        detail()
    print(name,tris(b.k)+tris(b.detv),tris(b.farv),sum(map(len,b.col)),flush=True)
    return b
def study(k,a,W=325,t=.13):
    # Orthographic ray study in the modelling coordinate frame.
    ds=[d for g in k.values() for d in g]
    p,c,u=[np.concatenate([d[x] for d in ds]) for x in ('p','c','u2')]
    ref=pack(b.k);ref[:,:,1]=ref[:,:,1].clip(0)
    eye=vec(pi/2-a)*cos(t)+Y*sin(t);ex=vec(-a);ey=np.cross(eye,ex)
    Q=ref@A([ex,ey,eye]).T
    lo,hi=Q.min((0,1)),Q.max((0,1))
    span=(hi-lo)[:2].max()*1.09
    org=eye*390+ex*((lo[0]+hi[0]-span)*.5)+ey*((lo[1]+hi[1]+span)*.5)
    sun=norm(eye*.48-ex*.91+Y*.93)
    n=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    rgb=c[:,:,:3].mean(1)*(.32+np.maximum(n@sun,0)[:,None]*1.09+u[:,:,1].mean(1)[:,None])
    rgb=(rgb.clip(0,1)**.455*255).astype('uint8')
    tr=tree(p);pixels=np.empty((W,W,3),'uint8');pixels[:]=[157,182,193]
    d=Vector(-eye);step=Vector(ex*span/W)
    for j in range(W):
        q=Vector(org-ey*(span*j/W))
        for i in range(W):
            v0,nn,ix,dst=tr.ray_cast(q,d,700)
            if v0 and v0.y>=0:pixels[j,i]=rgb[ix]
            q+=step
    im=Image.fromarray(pixels)
    ImageDraw.Draw(im).text((7,5),name,fill=(22,43,55))
    return im
keys=[n for n in lands if n in args or 'vi_'+n in args] or list(lands)
def main():
    sheets={}
    for j,key in enumerate(keys):
        m=make(key)
        if 'check' in args or 'study' in args:
            for mesh in (np.concatenate(m.col),pack(m.k)):
                for side in (0,-1.5,1.5):rays(mesh,side=side)
            if 'study' in args:
                for mode,a,t in [('front',.22,.1),('side',1.99,.29),('far',.22,.1)]:
                    W=310
                    if mode not in sheets:sheets[mode]=Image.new('RGB',(4*W,ceil(len(keys)/4)*W))
                    sheets[mode].paste(study(m.farv if mode=='far' else m.k,a,W,t),((j%4)*W,(j//4)*W))
                    sheets[mode].save(out/(mode+'.jpg'),quality=94)
        else:
            assert tris(m.farv)<=1100 and tris(m.k)+tris(m.detv)<25900 and sum(map(len,m.col))<=1500
            m.save('vi_'+key,15,10)
            audit(key)


def stair():
    global route,post,walk
    # Radial cuts run clockwise around the limestone. Walk down the centre of each tread.
    route=[];D=[];T=[]
    for j in range(9):
        a=1.96*j/8;d=vec(pi/2-a)
        y=.18+min(6,j)*3
        route.append(d*32+Y*y)
        T.append([d*r+Y*h for r,h in [(16,-26),(16,y-.26),(35,y-.26),(37,y-2),(40,-26)]])
        D.append([col(0),col(1),col(2),col(1),col(0)])
    skin(T,D,solid=True,soft=.08)
    walk=[];faces=[];colors=[]
    for j in range(73):
        a=1.47*j/72
        d=vec(pi/2-a)
        h=.18+j*.25
        e=vec(pi/2-(a+1.47/72 if j<72 else 1.96))
        L=[d*27+Y*h,d*36+Y*h,e*36+Y*h,e*27+Y*h]
        for f,k in [([*L],3),([L[0]-Y*.31,L[1]-Y*.31,L[1],L[0]],1),([L[1],L[1]-Y*1.4,L[2]-Y*1.4,L[2]],2)]:
            faces.extend([[f[0],f[1],f[2]],[f[0],f[2],f[3]]])
            colors.extend([[col(k)*(1+.07*cos(5*j))]*3]*2)
        walk.append((d+e)*16+Y*h)
    if far:b.col.append(A(faces))
    else:b.tri(faces,None,None,'flagstone',A(colors))
    route[0]=walk[0];route[7]=walk[-1]
    post=walk[-1]+norm(walk[-1]*XZ)*3.22
    if not far:
        for label,p in [('foot',route[0]),('ledge',route[7]),('sign',post)]:b.mark(label,p)

def sapling(p,h,a):
    maple=name=='amber'
    c=['da481b','ff9328','ffbd32'] if maple else ['a44560','f68597','ffc8c3']
    q=p+vec(a)*h*.22+Y*h*.62
    bark='41232b'
    if far:
        sweep([(*p,h*.074),(*q,h*.04)],[bark,bark],3,'bark',solid=False)
        beds([(q[0],q[1]-.16*h,q[2],h*.49,h*.39),(q[0]+1,q[1]+h*.3,q[2],h*.33,h*.27)],[c[0],c[2]],5,solid=False)
        return
    sweep([(*(p-Y*1.2),h*.075),(*(p+Y*h*.33),h*.051),(*q,h*.035)],[0,bark,bark],7,'bark')
    for j in range(6):
        f=j/6;u=vec(a+j*2.39)
        t=q+u*h*(.4-.31*f)+Y*(f*.34-.05)*h
        o=p*(.44-.32*f)+q*(.56+.32*f)
        sweep([(*o,h*.032),(*(o+u*h*.2+Y*h*.09),h*.021),(*t,h*.009)],[bark]*3,5,'bark')
        for k in range(3):
            g=h*(.245 if not k else .14)
            lump(t+vec(k*2.56+j)*h*k*.071-Y*h*.03*k,g,g*(.8 if maple else .54),g*.84,c[(j+k)%3 if k else 1+j%2],6,'paint')
def trace(tr,p,d):
    q=tr.ray_cast(Vector(p),Vector(d))
    return A(q[0]) if q[0] else None
def flora(tr):
    if name=='blossom':
        sites=[(0,0,16),(-58,-21,13),(-39,27,9),(46,-23,12),(64,14,9),(-23,-51,12)]
    else:sites=[(-4,44,15),(4,21,21),(0,-6,13),(-6,-32,35),(3,-43,22),(-1,-61,16)]
    for j,(x,z,h) in enumerate(sites):
        p=trace(tr,v(x,200,z),-Y)
        if p is not None:sapling(p-Y*.8,h,j*3.5)
def detail():
    if name in ('amber','blossom'):flora(tree(pack(b.cur)))
    if name=='violet':
        # Wind abraded shelves. Paths follow the flow across, then around the blade.
        for j in range(6):
            y=13+j*11
            x=-75+j*4.7
            beds([(x,y-6,0,28,28),(x+3,y,0,36-j,37-j*1.1),(x+7,y+3,0,34-j,36-j*1.1)],[1,3 if j%2 else 2,4],8,.72,tilt=.07,soft=.51,cut=.67,flutes=2)
    if name in ('bell','copper'):
        for j in range(2):
            if name=='bell':x,h,z=[(-39,63,0),(47,48,-7)][j];w=28
            else:x,h,z=[(0,45,12),(0,102,-9)][j];w=47
            beds([(x,h,z,w,12),(x,h+12,z,w,14),(x-4,h+15,z,w*.78,11)],[2,3,6 if name=='bell' else 3],8,.59,tilt=.08,cut=.8)
    if name=='fjord':
        for s in [-1,1]:
            for j in range(3):
                x=s*(41+j*9);h=49+j*22+13*sin(s*j)
                z=34-j*5
                beds([(x,-26,z,18,21),(x,7,z,16,17),(x+7,h-6,z,12,12),(x+10,h,z,10,9)],[0,1,2,5],7,.5,tilt=.43,cut=.72)
    if name=='storm':
        for j in range(6):
            a=(j+.4)*tau/6;h=29+14*sin(j*4)
            x=72*cos(a);z=72*sin(a)
            if abs(x)<12:continue
            beds([(x,-26,z,14,17),(x,5,z,13,13),(.8*x,h,.8*z,6,7),(.71*x,h+9,.71*z,2,3)],[0,1,2,3],6,cut=.58)
    if name=='salt':
        for j in range(5):
            x=2+j*9;z=-56+j*7;h=8+4*sin(j*5)
            beds([(x,-26,z,18,19),(x,2,z,18,18),(x,h,z,13,9)],[1,2,4],7,cut=.83)
    if name=='amber':
        for j,z in enumerate([-34,-8,33]):
            s=(-1)**j
            sweep([(s*10,15,z,5),(s*22,29,z+4,3.7),(s*35,41+j*5,z-4,2),(s*37,47+j*5,z-9,.9)],[1,2,3,4],5 if far else 9,'bark')
    deposits()
    if far:return
    patina()
    shrine()


def shrine():
    # Roadside cairns. Different votives survive in each climate.
    p=post; x,y,z=p
    m=list(lands).index(name)
    fabric=['ba3422','b64123','e49935','1d7485','ba321b','d88436'][m%6]
    for j in range(7):
        u=vec(j*2.39)
        lump(p+u*.57,.43,.32,.36,1+j%3)
    for j,(dy,r) in enumerate([(.21,.65),(.53,.47),(.84,.41),(1.07,.35)]):
        lump(p+Y*dy+X*.085*sin(j*5),r,.27,r*.85,'867368' if j%2 else 'aea18c')
    if m%3==0:
        b.box(p+Y*1.82,(.51,1.74,.26),'slate','635452',.08,taper=.76)
        b.box(p+Y*2.56,(.68,.15,.45),'flagstone','b7ac8a',.06)
    else:
        sweep([(*(p-X*.31),.092),(*(p+Y*2.1-X*.29),.083),(*(p+Y*2.89-X*.36),.058)],['4b3730','937057','ad8969'],6,'bark')
        sweep([(*(p-X*.55+Y*2.47),.055),(*(p+X*.78+Y*2.42),.044)],['967253','bd9872'],5,'planks')
        for j in range(3):
            a=p+X*(j*.193-.1)+Y*2.45
            sweep([(*a,.082,.018),(*(a-Y*.43+Z*.09),.083,.02),(*(a-Y*(.91+.17*sin(j*4))+Z*.26+X*.065),.049,.014)],[fabric,fabric,'efb553'],4,'fabric',X,sq=.44)
    # sheltered votive lamp
    q=p+Y*.33+Z*.43-X*.34
    b.cyl(q,q+Y*.16,.16,.105,'brushed','482d25',8,False)
    b.cyl(q+Y*.16,q+Y*.36,.087,.082,'paint','ffac49',8,False,emit=.92)
    b.cyl(q+Y*.36,q+Y*.44,.13,.039,'brushed','68432a',8,False)
    b.mark('warm',q+Y*.26+Z*.14)
    with b.detail():
        for j in range(6):
            r=vec(tau*j/6)*.091
            b.cyl(q+r+Y*.12,q+r+Y*.37,.009,.009,'brushed','4d3328',4,False)
        for j in range(4):
            g=p+Y*(1.57+j*.18)+(Z*.14 if m%3==0 else -X*.304)
            if m%3==0:
                b.cyl(g-X*.124-Y*.045,g+X*.12+Y*.054,.017,.012,'paint','d4934c',5,False)
            else:b.cyl(g,g+Y*.053,.094,.096,'fabric',fabric,7,False)
def nearpath(p,d):
    for a,q in zip(route,route[1:]):
        u=(q-a)*XZ
        c=a+(q-a)*np.clip((p-a)@u/(u@u),0,1)
        if abs(c[1]-p[1])<d+3 and np.linalg.norm((p-c)*XZ)<d+3.8:return True
    return False
def slabs(p,u,l,h,c,soil=False):
    # A broken lip with a darker underside.
    x,y,z=p
    beds([(x,y-h,z,l*.54,l*.57),(x,y,z,l,l*.69),(x,y+h*.49,z,l*.82,l*.66),(x,y+h*.57,z,l*.74,l*.53)],[col(c)*.5,c,col(c)*1.09,6 if soil else col(c)*1.24],6,tilt=.075,phase=u,rough=.17)
def special(tr):
    if name=='ochre':
        for s in [-1,1]:
            for j in range(-5,6):
                x=j*3.88-4;y=25.3+.13*j+1.1*cos(.73*j)
                p=trace(tr,v(x,y+1,s*100),-s*Z)
                if p is None:continue
                p=p-Y*1.1+Z*s*.29
                slabs(p,0,3,.52,2)
                b.box(p+Y*1.53,(2.1,3.14,.37),'basalt','260f1a',.12,taper=.8)
                for k in [-1,1]:
                    b.box(p+Y*1.65+X*k*1.12-Z*s*.6,(.47,3.24,1.94),'redrock','bc653b',.11,taper=.9)
                b.box(p+Y*3.19-Z*s*.56,(3,.57,2.13),'redrock','df8746',.1)
    if name=='lion':
        # Hand stencils on a sheltered slab near the path.
        p=v(-1.71,16,-3.5)
        beds([(2,-26,-4,3.22,6),(2,16,-4,3.05,5),(2,21,-4,3.25,5),(2,24,-4,4,5)],[1,2,3,3],7)
        b.box(p+X*1.56,(3.66,6.4,8.6),'cliff','c18457',.31,taper=1.)
        for i in range(9):
            q=p-X*.284+Y*(.58+.43*sin(8*i))+Z*(i*.56-2.14)
            with b.at(q,(19*cos(i*43),0,0),1.28):
                ink='9a351a' if i%3 else '763024'
                with b.detail():
                    b.box((0,0,0),(.017,.131,.134),'paint',ink,.013,taper=1.12)
                    for j in range(4):
                        a=Z*(j-1.5)*.035
                        b.cyl(a+Y*.041,a*1.43+Y*[.129,.155,.172,.153][j],.015,.009,'paint',ink,5,False)
                    b.cyl(Z*.04-Y*.037,Z*.119+Y*.061,.023,.012,'paint',ink,5,False)
                    b.box((0,-.077,0),(.014,.058,.088),'paint',ink)
    if name=='frost':
        # Dark inclusions behind a turquoise veil.
        for j in range(7):
            y=54+j*6
            sweep([(-3,y,0,4),(-13,y+6,9,3),(-16,y+8,17,2),(1,y-5,24,.6)],['101327','0f1931','1d3045','32596a'],6,'obsidian')
    if name=='thorn':
        for j in range(18):
            s=(-1)**j;z=48*cos(j*4.12)
            p=v(s*66,16,z)
            p=trace(tr,v(s*112,15,z),-s*X)
            if p is None:continue
            f=p+v(s*9,12,4);g=p+v(s*11,27,11)
            sweep([(*p,2.4),(*f,1.8),(*g,.9),(*(g+v(-s*9,11,4)),.14)],[0,1,2,3],7,'bark')
            sweep([(*f,1.33),(*(f+v(9*s,7,-7)),.89),(*(f+v(10*s,14,-8)),.05)],[1,2,3],6,'bark')
    if name=='amber':
        for j in range(25):
            a=tau*j/25
            P=[]
            for i,z in enumerate([76,60,27,-14,-49,-77]):
                r=15*(1+.1*sin(i*2.7))*(1+.09*cos(a*9))*(1.19 if not i else 1)
                P.append((r*cos(a),8+12*i/5+r*sin(a),z,1.37+.55*cos(i*3.46+j)))
            sweep(P,[1,2,1,2,2,3],6,'bark')
    if name=='violet':
        for s in [-1,1]:
            for j in range(12):
                y=9+j*8.8
                for lo,hi in [(-128,4),(5,89)]:
                    P=[]
                    for x in np.arange(lo,hi,4.6):
                        p=trace(tr,v(x,y+.065*x+2*sin(x*.052+j*.1),s*95),-s*Z)
                        if p is None:continue
                        if P and np.linalg.norm(A(P[-1][:3])-p)>14:break
                        P.append((*p,.85,1.4))
                    if len(P)>4:
                        sweep(P,[2]+[3 if j%3 else 4]*(len(P)-2)+[2],6,axis=Y,soft=.67)
    if name=='bone':
        for i in range(10):
            p=v(-91+i*20,72-abs(i-4)**1.6*3.45,9*sin(i*.78))
            lump(p,8,10,11,'eaca98',8)
            for s in [-1,1]:
                sweep([(*p,5),(*(p+v(-3,4,s*10)),4),(*(p+v(-7,7,s*16)),.89)],[2,3,'f7dfac'],6)
    if name=='fjord':
        for i in range(11):
            p=v(6+sin(i*3.2)*4,.4,47+cos(i*4.3)*3)
            lump(p,3,1+.52*sin(i*4),3,'d7f4f7',5,'marble')
def patina():
    R=rng.uniform
    P=pack(b.k)
    tr=tree(P)
    special(tr)
    # Break the lower profile with fallen splinters, erosion fans and water-cut buttresses.
    grass=name in ('golden','thorn','bell','fjord','silver','blossom')
    ice=name in ('salt','high','frost')
    rain=name in ('copper','fjord','bell','blossom','golden','storm','frost','high')
    fans=[]
    for j in range(33 if name in ('thorn','fjord','silver','storm','blossom') else 46):
        d=vec(j*2.399);q=vec(j*2.399+pi/2)*R(-38,38)
        p=trace(tr,d*180+q+Y*R(2,9),-d)
        if p is None:continue
        r=R(2.6,10)
        p=p+d*R(-2,6);x,y,z=p
        h=R(3,16)
        if name in ('silver','storm','high','frost','blossom'):h*=1.58
        if nearpath(p,r) or (name=='blossom' and np.linalg.norm((p-route[0])*XZ)<r+9):continue
        x2=x-d[0]*r*.58;z2=z-d[2]*r*.58
        fans.append((r*h,x,z,x2,z2,r,h))
        beds([(x,-26,z,r*1.24,r*1.39),(x,2,z,r*1.23,r),(x2,h*.86,z2,r*.68,r*.81),(x2,h,z2,r*.37,r*.48)],[0,1,2,5 if grass else 3],6,.7,tilt=.19,phase=j)
        for k in range(2):
            g=p+d*R(r*.77,r*1.65)+vec(k*2.38)*r*.71
            a=R(.7,2.9);g[1]=.1
            if not nearpath(g,a) and not (name=='blossom' and np.linalg.norm((g-route[0])*XZ)<a+8):
                beds([(g[0],-26,g[2],a,a),(g[0],.3,g[2],a,a),(g[0],a*.73,g[2],a*.54,a*.56)],[1,2,3],5,phase=k)
    for _,x,z,x2,z2,r,h in sorted(fans,reverse=True):
        if tris(b.farv)+16>1100 and sum(map(len,b.col))+16>1500:break
        with b.far():
            keep=tris(b.farv)+16<=1100
            beds([(x,-26,z,r*1.43,r*1.53),(x,2,z,r*1.5,r*1.25),(x2,h,z2,r*.52,r*.6)],[0,1,3],3,solid=False)
            d=b.farv['s'][-1]
            if sum(map(len,b.col))+len(d['p'])<=1480:b.col.append(d['p'])
            if not keep:b.farv['s'].pop()
    # Deposits follow the vertical edges of steep triangles. Thin offset decals
    # stay inside a single face, including on the underside of a natural bridge.
    N=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
    area=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)
    ids=np.nonzero((abs(N[:,1])<.74)&(P.mean(1)[:,1]>6)&(area>9))[0]
    rand=np.random.default_rng(4)
    patches=[];pig=[];facing=[]
    for j,i in enumerate(rand.choice(ids,420,p=area[ids]/area[ids].sum())):
        n=N[i];g=P[i];p=g.mean(0)
        if j<(36 if name in ('blossom','silver','fjord') else 66) and name not in ('amber','bone','thorn','lion','salt') and not nearpath(p,7):
            r=R(1.7,6.7)
            if name in ('bell','blossom','fjord','golden','ochre','copper','silver'):
                slabs(p,j,r,r*.22,2+j%2,grass and j%3==0)
            elif ice:
                sweep([(*p,r*.39),(*(p+Y*r*.99),r*.28),(*(p+Y*r*1.54+X*.5),.066)],[2,3,4],5,'marble')
            elif name=='storm':
                sweep([(*p,r*.61),(*(p-Y*7),r*.29),(*(p-Y*11),.11)],[1,2,3],5,'obsidian')
        u,o,t=g[np.argsort(g[:,1])]
        a=R(.12,.79)
        p0=t*(1-a)+o*a
        q0=t*(1-a-.076)+o*(a+.076)
        L=R(.29,1)
        if name=='copper':c=[5,6,5,6,0][j%5]
        elif name=='frost':c=[2,4,6,1][j%4]
        elif grass:c=[5,1,0,2][j%4]
        elif name=='high':c=[2,4,6][j%3]
        else:c=[1,3,0,2][j%4]
        facing.append(n)
        patches.append([p0+n*.029,q0+n*.029,u*L+(p0+q0)*(.5-.5*L)+n*.029])
        pig.append([col(c)*.93,col(c),mix(c,2,.55)])
    F=A(patches);K=A(pig)
    # Orient the mineral films towards the air.
    flip=(np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0])*A(facing)).sum(1)<0
    F[flip]=F[flip,::-1];K[flip]=K[flip,::-1]
    b.tri(F,None,None,'paint',K)
    # Pebbles and rooted tufts on the walk, away from the centreline.
    for j in range(51 if name in ('thorn','fjord','silver','blossom','storm') else 86):
        i=rng.randrange(8)
        p=route[i]+(route[i+1]-route[i])*R(.01,.99)
        p+=X*R(2.67,5.8)*(-1)**j
        g=trace(tr,p+Y*1.34,-Y)
        if g is None or abs(g[1]-p[1])>1.56 or nearpath(g,-1.52):continue
        r=R(.11,.62)
        lump(g,r,r*.67,r*.88,2+j%2,5)
        if grass:
            for k in range(2):
                a=vec(k*2.39)
                q=g+a*r*.81-Y*.13
                sweep([(*q,.094),(*(q+a*.23+Y*R(.44,1.1)),.011)],[5,6],3,'grass')


def verdigris():
    # Intersect the runnels with individual rock facets. The stain follows
    # every fold of the cliff without standing proud of an undercut.
    P=pack(b.cur)
    N=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
    faces=[];shades=[]
    for j,x in enumerate([-82,-74,-52,-50,-46,42,46,51,73,77]):
        y=94+18*sin(j*2.45)-(12 if x>0 else 0)
        h=31+12*sin(4*j)
        for k in range(1 if far else 3):
            u=x+[0,-2.25,1.82][k]
            span=[2.26,.54,.62][k]
            top=y-4*k;bottom=top-h*(1+.16*sin(j+6*k))
            mask=(abs(N[:,2])>.34)&(P[:,:,0].min(1)<u+span)&(P[:,:,0].max(1)>u-span)&(P[:,:,1].min(1)<top)&(P[:,:,1].max(1)>bottom)
            for i in np.flatnonzero(mask):
                if far and len(faces)>369:break
                if len(faces)>4300:break
                poly=list(P[i])
                for a,d,c0 in [(0,1,-bottom),(0,-1,top),(1,.61*span/h,-u+span*.39-bottom*.61*span/h),(-1,.74*span/h,u+span*.26-bottom*.74*span/h)]:
                    if len(poly)<3:break
                    L=[]
                    for p,q in zip(poly,poly[1:]+poly[:1]):
                        m=a*p[0]+d*p[1]+c0;r=a*q[0]+d*q[1]+c0
                        if m>=0:L.append(p)
                        if (m>0 and r<0) or (m<0 and r>0):L.append(p+(q-p)*m/(m-r))
                    poly=L
                for l in range(2,len(poly)):
                    f=A([poly[0],poly[l-1],poly[l]])
                    if np.linalg.norm(np.cross(f[1]-f[0],f[2]-f[0]))<.001:continue
                    faces.append(f+N[i]*(.033+.014*k+.001*j))
                    shades.append([mix(6 if not k else 5,2,.13+.53*((top-q[1])/h)**2) for q in f])
    b.tri(faces,None,None,'cliff',A(shades))
def deposits():
    if name=='thorn' and far:
        tr=tree(pack(b.cur))
        for j in [0,1,3,4,6,7,9,10,12,13]:
            s=(-1)**j;z=48*cos(j*4.12)
            p=trace(tr,v(s*112,15,z),-s*X)
            if p is None:continue
            sweep([(*p,2.8),(*(p+v(s*11,27,11)),1.6),(*(p+v(s*2,38,15)),.15)],[1,2,3],3,'bark',solid=False)
    if name=='copper':
        verdigris()
    if name=='high' and not far:
        tr=tree(pack(b.cur))
        for j in range(65):
            x=50*sin(j*5.3);z=44*cos(j*.95)
            p=trace(tr,v(x,29,z),Y)
            if p is None or p[1]<42:continue
            l=4+10*abs(cos(j*2.9))
            sweep([(*(p+Y*2),2.2),(*(p-Y*3),1.54),(*(p-Y*l+X*.72),.15)],[1,3,4],5,'marble')
    if name=='storm':
        for i in range(9):
            a=(i+.08*sin(i*5))*tau/9+pi/2+pi/9
            h=104+33*sin(i*2.2)+17*cos(a+1.3)
            p=vec(a)*20+Y*h
            sweep([(*(vec(a)*30+Y*h*.9),7.4),(*p,2.1),(*(p-vec(a)*2+Y*2),.36)],['182039','406486','98dae3'],4 if far else 8,'obsidian',solid=False)
    if name=='lion':
        # Collision under the rock painting.
        if far:b.colbox((1,-2,-4),(6,48,9))
    if name=='salt' and not far:
        for i in range(26):
            z=sin(i*.93)*53;x=-62-13*sin(i)
            g=v(x,1,z);q=g+v(-8,19+13*cos(i*5.78),3)
            sweep([(*(g-Y*26),5),(*g,4),(*q,3),(*(q+v(-2,6,0)),.2)],[1,1,2,4],5,'marble')


def audit(key):
    raw=(models/('vi_'+key+'.glb')).read_bytes()
    n=int.from_bytes(raw[12:16],'little');doc=json.loads(raw[20:20+n])
    def read(i):
        a=doc['accessors'][i];off=doc['bufferViews'][a['bufferView']]['byteOffset']
        return np.frombuffer(raw,offset=28+n+off,dtype='<f4' if a['componentType']==5126 else '<u4',count=a['count']*(3 if a['type']=='VEC3' else 1))
    mesh={};marks={}
    for node in doc['nodes']:
        k=node['name']
        if 'mesh' in node:
            mesh[k]=np.concatenate([read(p['attributes']['POSITION']).reshape(-1,3)[read(p['indices']).reshape(-1,3)] for p in doc['meshes'][node['mesh']]['primitives']])
        else:marks[k[3:]]=node['translation']
    P=np.concatenate([mesh['mesh'],mesh['det']]);V=P.reshape(-1,3)
    size=np.ptp(V,axis=0);size[1]=V[:,1].max()
    radius=np.linalg.norm(V[V[:,1]<6][:,[0,2]],axis=1).max()
    counts=[len(P),len(mesh['far']),len(mesh['col'])]
    print('AUDIT',key,'size',size.round(1),'radius',round(radius,1),counts,marks,flush=True)
    assert all(i<=l for i,l in zip(counts,[26000,1100,1500]))
    ok=True
    for tag,T in [('collision',mesh['col']),('visible',P)]:
        for side in [0,-1.5,1.5]:
            print(key,tag,side)
            ok=rays(T,tag=='collision' and side==0,side) and ok
    print(key,'PASS' if ok else 'REVIEW',flush=True)
    (out/(key+'.json')).write_text(json.dumps([size.tolist(),float(radius),counts,marks,ok]))


def read_views(key):
    """Read the indexed vertex data back from the file, including the baked shade."""
    raw=(models/('vi_'+key+'.glb')).read_bytes()
    n=int.from_bytes(raw[12:16],'little');doc=json.loads(raw[20:20+n])
    def read(i):
        a=doc['accessors'][i];off=doc['bufferViews'][a['bufferView']]['byteOffset']
        k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        fmt={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
        return np.frombuffer(raw,offset=28+n+off,dtype=fmt,count=a['count']*k).reshape(-1,k)
    groups=[[],[]]
    for node in doc['nodes']:
        if node['name'] not in ['mesh','det','far']:continue
        for pr in doc['meshes'][node['mesh']]['primitives']:
            idx=read(pr['indices']).reshape(-1,3)
            p,nrm,c,m=[read(pr['attributes'][k])[idx] for k in ('POSITION','NORMAL','COLOR_0','TEXCOORD_1')]
            groups[int(node['name']=='far')].append((p,nrm,c/255,m))
    result=[]
    for g in groups:
        p,n,c,m=[np.concatenate(q) for q in zip(*g)]
        result.append((tree(p),p,n,c,m))
    return result
def inspect_view(key,group,tag,eye,at,width,lens,mode,soil):
    # Direct ray studies alongside the Cycles portraits. The long views use a
    # central crop so a 100 m formation at 12 km covers about 36 pixels.
    tr,p,n,c,m=group;h=width*2//3
    forward=norm(at-eye);right=norm(np.cross(forward,Y));up=np.cross(right,forward)
    scale=36/width/lens
    W=Vector(right*scale);U=Vector(-up*scale)
    D=Vector(forward)-W*((width-1)*.5)-U*((h-1)*.5)
    start=Vector(eye)
    dusk=mode=='dusk';night=mode=='night'
    sun=norm(v(-1,.21,.34) if dusk else v(-.84,.89,.52))
    sky=v(1,.56,.34) if dusk else v(.12,.17,.33) if night else v(.83,.92,1)
    direct=v(1,.46,.19)*.79 if dusk else v(.21,.27,.52) if night else v(1,.91,.76)
    amb=v(.155,.125,.19) if dusk else v(.037,.05,.101) if night else v(.31,.365,.46)
    idx=np.full((h,width),-1,int);hit=np.zeros((h,width,3));shadow=np.ones((h,width))
    ground=np.zeros((h,width),bool)
    s=Vector(sun)
    for j in range(h):
        d=D+U*j
        for i in range(width):
            pt,no,k,_=tr.ray_cast(start,d,30000)
            if pt and pt.y>=0:
                idx[j,i]=k;hit[j,i]=pt
                if no.dot(s)>0 and tr.ray_cast(pt+no*.016,s,350)[0]:shadow[j,i]=0
            elif d.y<0:
                ground[j,i]=True
                g=start-d*(start.y/d.y)
                if abs(g.x)<260 and abs(g.z)<260 and tr.ray_cast(g,s,360)[0]:shadow[j,i]=0
            d+=W
    j,i=np.indices((h,width))
    elev=(forward[1]+up[1]*(h/2-j)*scale).clip(0,1)
    rgb=sky*(1-elev[:,:,None]*v(.9,.62,.24))
    rgb[ground]=(.05+soil*.36)*(amb+shadow[ground][:,None]*direct*sun[1])
    mask=idx>=0
    k=idx[mask]
    g=p[k];a=g[:,1]-g[:,0];u=g[:,2]-g[:,0];q=hit[mask]-g[:,0]
    dot=lambda x,y:np.sum(x*y,axis=-1)
    N=np.cross(a,u)
    r=dot(np.cross(q,u),N)/(dot(N,N)+1e-15);t=dot(np.cross(a,q),N)/(dot(N,N)+1e-15)
    weights=np.stack([1-r-t,r,t],1).clip(0,1)
    interp=lambda data:(data[k]*weights[:,:,None]).sum(1)
    cols=interp(c)
    light=np.maximum(norm(interp(n))@sun,0)*shadow[mask]
    rgb[mask]=cols[:,:3]*((amb+light[:,None]*direct)*(.22+.78*cols[:,3:])+interp(m)[:,1:]*2.2)
    rgb=np.clip(rgb,0,1)**.455
    Image.fromarray((rgb*255).astype('uint8')).save(out/('vi_'+key+'_'+tag+'.png'))
def record(key):
    return json.loads((out/(key+'.json')).read_text())
def plates():
    """Shoot the exported model with the kit preview shader, clipping the skirt at grade."""
    import bpy
    sys.argv=['preview.py','--']
    cfg=runpy.run_path(str(H/'preview.py'))
    scene=cfg['S']
    scene.render.threads_mode='FIXED'
    scene.render.threads=4
    scene.cycles.samples=4
    scene.cycles.max_bounces=1
    scene.cycles.use_denoising=False
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    def add(data):
        o=bpy.data.objects.new('stage',data)
        scene.collection.objects.link(o)
        return o
    cam=add(bpy.data.cameras.new('cameras'));scene.camera=cam
    cam.data.clip_end=36000;cam.data.clip_start=.065
    cam.data.sensor_fit='HORIZONTAL'
    sun=add(bpy.data.lights.new('sun','SUN'))
    sun.data.angle=.06
    bpy.ops.mesh.primitive_plane_add(size=36000)
    ground=bpy.context.object
    mat=bpy.data.materials.new('ground');mat.use_nodes=True
    ground.data.materials.append(mat)
    soil=mat.node_tree.nodes['Principled BSDF']
    scene.world.use_nodes=True
    nt=scene.world.node_tree
    sky=nt.nodes.new('ShaderNodeTexCoord')
    xyz=nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp=nt.nodes.new('ShaderNodeValToRGB')
    bg=nt.nodes['Background']
    nt.links.new(sky.outputs['Generated'],xyz.inputs[0])
    nt.links.new(xyz.outputs['Z'],ramp.inputs[0])
    nt.links.new(ramp.outputs[0],bg.inputs[0])
    grad=ramp.color_ramp.elements;grad[1].position=.66
    mid=grad.new(.18)
    def light(mode):
        if mode=='dusk':
            grad[0].color=(1,.52,.36,1);mid.color=(.27,.19,.38,1);grad[-1].color=(.04,.07,.19,1)
            bg.inputs[1].default_value=.41
            sun.data.color=(1,.42,.2);sun.data.energy=2.45
            sun.rotation_euler=(1.42,0,-1.19)
        elif mode=='night':
            for q in grad:q.color=(.05,.08,.18,1)
            bg.inputs[1].default_value=.35
            sun.data.color=(.6,.75,1);sun.data.energy=.35
            sun.rotation_euler=(.83,0,-.66)
        else:
            grad[0].color=(.87,.95,1,1);mid.color=(.47,.69,.92,1);grad[-1].color=(.105,.29,.54,1)
            bg.inputs[1].default_value=.73
            sun.data.color=(1,.868,.69);sun.data.energy=4.5
            sun.rotation_euler=(.91,0,-.94)
    def world(p):
        return Vector((float(p[0]),-float(p[2]),float(p[1])))
    def shot(tag,eye,at,width,lens,quality=2,mode='day',lod=False):
        if tag!='hero' and 'cycles' not in args:
            inspect_view(key,trees[int(lod)],tag,eye,at,width,lens,mode,groundcolor)
            return
        for o in objs:o.hide_render=o.name.split('.')[0] not in (('far',) if lod else ('mesh','det'))
        light(mode)
        cam.location=world(eye)
        cam.rotation_euler=(world(at)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.lens=lens
        scene.render.resolution_x=width
        scene.render.resolution_y=width*2//3
        scene.cycles.samples=quality
        scene.cycles.use_denoising=quality>=5
        path=out/('vi_'+key+'_'+tag+'.png')
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        print('picture',path,flush=True)
    for key in keys:
        size,r,counts,marks,ok=record(key)
        bpy.ops.import_scene.gltf(filepath=str(models/('vi_'+key+'.glb')))
        objs=[o for o in bpy.data.objects if o.type=='MESH' and o!=ground]
        trees=read_views(key)
        for o in objs:
            if o.name.split('.')[0] in ['mesh','det','far']:
                opt=cfg['opt']
                opt['_col']=o.data.color_attributes[0].name
                opt['_uv']=o.data.uv_layers[1].name
                for slot in o.material_slots:slot.material=cfg['material']('rock')
        groundcolor=hexc(lands[key][-1].split()[5])
        soil.inputs['Base Color'].default_value=(*(.05+groundcolor*.36),1)
        h=size[1];span=max(size[0],size[2],h*1.5)
        pivot=Y*h*.46
        a={'amber':.81,'golden':.39,'bone':.45,'salt':.24,'frost':.76,'bell':.29,'copper':.2,'fjord':-.33,'violet':-.41,'blossom':.55}.get(key,.38)
        d=vec(pi/2-a)
        if 'survey' not in args:
            eye=d*span*1.44+Y*h*.62
            # Keep the closest overhang inside the frame, even at the highest point.
            verts=trees[0][1].reshape(-1,3)
            verts=verts[verts[:,1]>=-.6]
            view=norm(pivot-eye);u=norm(np.cross(view,Y));w=np.cross(u,view)
            q=verts-eye
            ratio=np.maximum(np.abs(q@u),np.abs(q@w)*1.5)/(q@view)
            lens=min(41.,16.26/float(ratio.max()))
            if 'reframe' not in args or lens<38.4:
                shot('hero',eye,pivot,660,lens,5)
        if 'hero' not in args:
            for j,tag in enumerate(['front','east','back','west']):
                shot(tag,vec((1-j)*pi/2)*400+Y*8,pivot,324,43,3)
            for dist,tag,width,lens in [(12000,'12km',156,950),(3000,'3km',204,343),(900,'near',324,96),(900,'far',324,96)]:
                shot(tag,d*dist+Y*5,pivot,width,lens,3,lod=tag!='near')
            for mode in ('dusk','night'):
                shot(mode,d*400+Y*10,pivot,324,43,3,mode,lod=mode=='night')
            f,l,s=[A(marks[k]) for k in ('foot','ledge','sign')]
            u=norm((l-f)*XZ)
            if key=='blossom':u=X
            shot('foot',f+Y*1.72-u*.6,f+u*22+Y*12,384,19,4)
            p=(f+l)*.5
            if key=='blossom':p=vec(pi/2-.82)*32+Y*10.3;u=norm(np.cross(Y,p*XZ))
            shot('passage',p+Y*2.65,p+u*22+Y*9,384,19,4)
            if key=='blossom':u=-Z
            shot('ledge',l+Y*1.74-u*1.16,s+Y*1.33+u*.9,384,20,5)
        if key=='lion' and 'hero' not in args:
            shot('stencils',v(-5.7,16.9,-2.58),v(-2,16.58,-3.5),568,30,6)
        if len(keys)>4 and (keys.index(key)+1)%4==0:proof()
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
def sheet(tags,stem,width=308,ncols=1):
    height=width*2//3
    for first in range(0,len(keys),4*ncols):
        batch=keys[first:first+4*ncols]
        M=Image.new('RGB',((width+3)*len(tags)*ncols,(height+23)*ceil(len(batch)/ncols)),(22,28,39))
        D=ImageDraw.Draw(M)
        for i,key in enumerate(batch):
            for j,tag in enumerate(tags):
                p=out/('vi_'+key+'_'+tag+'.png')
                if not p.exists():continue
                im=Image.open(p).convert('RGB')
                im=im.resize((width,height),Image.Resampling.LANCZOS)
                x=(i%ncols*len(tags)+j)*(width+3);y=i//ncols*(height+23)
                D.text((x+6,y+4),key.upper()+'    /    '+tag,fill=(221,224,216))
                M.paste(im,(x,y+20))
        M.save(out/(stem+str(1+first//(4*ncols))+'.jpg'),quality=94)
def proof():
    sheet(['hero'],'atlas',414,4)
    sheet(['front','east','back','west'],'quarters')
    sheet(['12km','3km','near','far','dusk','night'],'distance',240)
    sheet(['foot','passage','ledge'],'walk',384)
if __name__=='__main__':
    if 'plates' in args:plates();proof()
    elif 'retake' in args:
        main();plates()
        keys=[k for k in lands if k not in keys]
        args.extend(['hero','reframe'])
        plates()
        keys=list(lands);proof()
    elif 'finish' in args:
        main();plates();keys=list(lands);proof()
    elif 'proof' in args:proof()
    elif 'verify' in args:
        for key in keys:make(key);audit(key)
    else:main()
