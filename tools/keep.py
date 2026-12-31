"""Hollow Keep | Blender -b --factory-startup --python keep.py -- [sections] [--draft] [--pictures] [--verify]"""
import sys,os,math,runpy,random
from math import sin,cos,pi,tau,radians as rad,degrees as deg,sqrt,atan2,ceil
H=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,H)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='--draft' in args
if draft:os.environ['BLUNT']='1'
else:os.environ.pop('BLUNT',None)
import bpy,mathutils
from kit import B,np,rot,hexc,GAME
from PIL import Image,ImageDraw
A=np.array
out=os.path.join(GAME,'..','pictures')
S='castle';L='flagstone';R='cliff';M='brushed';G='gold';F='fabric';W='planks';K='basalt'
pale='ded0b1';ash='acaa99';stone='b9ad94';dust='978875';slate='64666a';soot='353638'
dark='292931';steel='55555a';iron='423937';rust='89482e';ore='916940';gold='c49757'
bronze='5d5843';green='40605b';patina='658077';bone='efdbaf';red='6e2821';lit='ffc16a'
pm=(-1,1)
def at(*a,**kw):return b.at(*a,**kw)
def yaw(d,p=(0,0,0)):return at(p,(0,d,0))
def pt(d,r,y=0):return (r*sin(rad(d)),y,r*cos(rad(d)))
def col(p,s):
    if not far:b.colbox(p,s)
def box(p,s,c=stone,l=S,C=False,t=1,e=0):
    b.box(p,s,l,c,taper=t,emit=e)
    if C:col(p,s)
def slab(x,y,z,w,h,d,c=stone,l=S,C=False,t=1):
    box((x,y+h/2,z),(w,h,d),c,l,C,t)
def beam(a,q,w,d,c=stone,l=S,C=False,e=0):
    a=A(a);q=A(q);v=q-a
    with at((a+q)/2,(-deg(atan2(v[1],math.hypot(v[0],v[2]))),deg(atan2(v[0],v[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(v)),c,l,C,e=e)
def rod(a,q,r,c=stone,l=L,t=None,n=7,e=0):
    b.cyl(a,q,r,t,l,c,n,False,emit=e)
def poly(prof,z,d,c=stone,l=L,e=0):
    with at((0,0,z)):b.extr(prof,d,l,c,emit=e)
def vary(c,a=.86,h=1.09):return hexc(c)*rng.uniform(a,h)
def sculpt(rows,c=stone,l=L,n=12,sq=1,flute=0,phase=0,hues=None,rift=0):
    # Horizontal sections. Radius modulation cuts longitudinal arrises.
    T=[];D=[];Q=[];cs=[]
    for j,row in enumerate(rows):
        x,y,z,w,*r=row;d=r[0] if r else w
        V=[]
        for i in range(n):
            a=phase+tau*i/n;f=1-flute*(i%2)
            x0=math.copysign(abs(cos(a))**sq,cos(a));z0=math.copysign(abs(sin(a))**sq,sin(a))
            V.append([x+w*f*x0,y+(rift*sin(13*a+1.4) if j==len(rows)-1 else 0),z+d*f*z0])
        Q.append(V);cs.append(hexc(hues[j] if hues else c))
    for i in range(n):
        k=(i+1)%n
        tint=1 if far else rng.uniform(.81,1.08)
        for j in range(len(rows)-1):
            a,h=Q[j],Q[j+1];u,v=cs[j]*tint,cs[j+1]*tint
            T.extend([[a[i],h[i],h[k]],[a[i],h[k],a[k]]]);D.extend([[u,v,v],[u,v,u]])
        T.extend([[rows[0][:3],Q[0][i],Q[0][k]],[rows[-1][:3],Q[-1][k],Q[-1][i]]])
        D.extend([[cs[0]]*3,[cs[-1]]*3])
    b.tri(T,None,None,l,A(D))
def pipe(rows,c=stone,l=R,n=9,sq=1,hues=None):
    b.loft([(q[:3],q[3],q[-1]) for q in rows],l,c,n,False,sq=sq,tints=hues)
    # Correct the initial tangent test in loft for folded paths.
    d=b.cur['s'][-1];p=d['p'][:2*n];ctr=(b.M@np.r_[.5*(A(rows[0][:3])+rows[1][:3]),1])[:3]
    if ((p.mean(1)-ctr)*d['n'][:2*n,0]).sum()<0:
        m=2*n*(len(rows)-1)
        for k,val in d.items():
            a=val.copy();a[:m]=val[:m,::-1];d[k]=a
        d['n'][:m]*=-1
def loop(x,y,z,rx,ry,w,d,c=iron,l=M,n=16,straight=0,e=0):
    # Continuous polygonal band in XY. straight elongates into a forged link.
    vs=[]
    for i in range(n):
        a=tau*(i+.5)/n
        vs.append([(x+(rx+s*w/2)*cos(a),y+(ry+s*w/2)*sin(a)+math.copysign(straight,sin(a)),z+t*d/2) for s,t in [(1,1),(-1,1),(-1,-1),(1,-1)]])
    T=[]
    for i,v in enumerate(vs):
        u=vs[i-1]
        for j in range(4):T.extend([[u[j-1],v[j-1],v[j]],[u[j-1],v[j],u[j]]])
    b.tri(T,None,None,l,c,emit=e)
def lancet(x,y,z,r,h,w,d,c=stone,l=L,m=5,cut=1):
    for s in pm:
        last=None
        for j in range(m+1):
            f=j/m
            if f>cut:break
            q=(x+s*r*(1-f*f),y+h*(1.38*f-.38*f*f),z)
            if j:beam(last,q,d,w,c,l)
            last=q
def pin(x,y,z,w,h,c=stone,l=L):
    sculpt([(x,y,z,w),(x,y+h,z,.14)],c,l,4 if far else 8,phase=pi/4)
def spire(x,y,z,r,h):
    slab(x,y,z,r*1.6,h*.33,r*1.6,ash,S)
    pin(x,y+h*.32,z,r*1.22,h*.68,green,M)
    if far:return
    # crockets, lucarnes and clustered shafts
    for d in range(0,360,90):
        with yaw(d,(x,y,z)):
            slab(0,0,r*.804,r*.7,h*.27,r*.14,dark,K)
            lancet(0,h*.22,r*.9,r*.37,h*.09,r*.13,r*.2,pale,m=3)
            slab(r*.76,-h*.03,r*.76,r*.38,h*.4,r*.38,pale,L)
            pin(r*.76,h*.36,r*.76,r*.34,h*.21,ash)
            beam((0,h*.32,r*1.14),(0,h*.98,0),r*.09,r*.1,ore,M)
    for f in [.07,.31,.34]:slab(x,y+h*f,z,2*r,h*.017,2*r,pale,L)
    rod((x,y+h*.91,z),(x,y+h,z),.38,gold,G,.08)
def chips(x,z,w,d,m=24,s=2,c=dust,y=0,solid=False):
    for j in range(m):
        a=rng.uniform(-w,w)+x;u=rng.uniform(-d,d)+z;r=rng.uniform(.18,1)**2*s
        with at((a,y,u),(rng.uniform(-30,30),rng.uniform(-90,90),rng.uniform(-35,35))):
            box((0,.16*r,0),(1.5*r,r,1.22*r),vary(c,.53,1.18),R,solid and r>1.1,t=rng.uniform(.54,1))


import struct,json
coal='181a20';oak='96684b';wine='942e32';blue='394a61';lime='cbbfa7'
def marks(y,**kw):
    for tag,pts in kw.items():
        for x,z in pts:b.mark(tag,(x,y,z))
def block(x1,x2,z1,z2,y,h,c=stone,l=S,C=True):
    slab((x1+x2)/2,y,(z1+z2)/2,x2-x1,h,z2-z1,c,l,C)
def pave(x1,x2,z1,z2,y,c=ash,base=-35,sz=4):
    block(x1,x2,z1,z2,base,y-base-.12,slate,K,False)
    col(((x1+x2)/2,(y+base)/2,(z1+z2)/2),(x2-x1,y-base,z2-z1))
    m=ceil((z2-z1)/sz);d=(z2-z1)/m
    for j in range(m):
        n=ceil((x2-x1)/(sz*1.33))+(j%2 if x2-x1>6 else 0);w=(x2-x1)/n
        for k in range(n):
            slab(x1+w*(k+.5),y-.17,z1+d*(j+.5),w-.012,.17,d-.014,vary(c,.78,1.03),L)
def stair(x,y,z,deg_,w,h,d,n,base=0):
    with yaw(deg_,(x,y,z)):
        a=atan2(h,d);m=.32
        with at((0,h/2-m*cos(a),-d/2-m*sin(a)),(deg(a),0,0)):
            col((0,0,0),(w,m*2,math.hypot(h,d)+.025))
        for j in range(n):
            t=h*(j+1)/n;u=-d*(j+.5)/n
            slab(0,base-.09,u,w,t-base+.09,d/n+.008,vary(lime),L)
            slab(0,t-.115,u+d/n*.44,w+.04,.11,.11,ash,L)
        for s in pm:
            beam((s*(w/2+.17),.17,0),(s*(w/2+.17),h+.17,-d),.38,.56,dust,L)
def band(x,y,z,r,a,c=lime,n=16,l=L):
    sculpt([(x,y,z,r*.95),(x,y+a*.4,z,r),(x,y+a,z,r)],c,l,n)
def stonepier(x,y,z,r,h,c=stone):
    with at((x,y,z),k=r):
        u=h/r
        sculpt([(0,0,0,1.4),(0,.72,0,1.4),(0,1.2,0,1),(0,u-1.2,0,.8),(0,u-.35,0,1.4),(0,u,0,1.42)],c,S,10,.8)
        for yy in (1.12,u-1.55,u-.5):band(0,yy,0,1.48 if yy>u-1 else 1.1,.3,pale,10)
        col((0,u/2,0),(2,u,2))
def slit(x,y,z,w,h,trim=True):
    poly([(x-w,y),(x+w,y),(x+w,y+h*.8),(x,y+h),(x-w,y+h*.8)],z,.15,coal,K)
    if trim:
        for s in pm:
            slab(x+s*w,y,z+.09,.21,h*.81,.42,ash,L)
            beam((x+s*w,y+h*.8,z+.09),(x,y+h,z+.09),.42,.25,lime,L)
        slab(x,y-.2,z,.6+w*2,.25,.74,lime,L)
        if w>.7:slab(x,y,z+.1,.13,h,.16,bronze,M)
def portal(x,y,z,r,h,d=1):
    for s in pm:
        stonepier(x+s*(r+.55),y,z,.53,h-2)
        slab(x+s*(r+.6),y,z,1.4,.55,1.7,pale,L)
    lancet(x,y+h-2,z,r+.62,3.3,.95,d,lime,L,6)
    lancet(x,y+h-2,z+.18,r+.14,2.72,.24,d,ore,M)
    poly([(x-.28,y+h+.3),(x+.28,y+h+.3),(x+.66,y+h+2),(x-.66,y+h+2)],z,d+.18,pale,L)
def rag(x,y,z,w,h,c=wine):
    # draped scroll with double-sided, split trailing edge
    with at((x,y,z),k=(w,h,w)):
        rod((-.65,0,0),(.65,0,0),.037,bronze,M)
        def point(i,f):
            return (i/12-.5+.045*sin(f*6),-f,.04*sin(i*2.2+f*2)+.085*sin(f*4)+.09)
        for i in range(12):
            e=rng.uniform(.67,1)-abs(i-6)*.014
            a=0
            for t in (.065,.24,.5,e):
                v=[point(i,a),point(i+1,a),point(i+1,t),point(i,t-.06 if t==e else t)]
                b.poly(v,[(0,1,2,3),(3,2,1,0)],F,ore if t==.065 or i in (0,11) else vary(c),orient=False);a=t
    with at((x,y-h*.29,z+w*.27),k=w):
        loop(0,0,0,.216,.216,.038,.024,ore,M,12)
        for i in (-1,0,1):
            poly([(i*.09-.024,.09),(i*.09+.026,.09),(i*.09,-.45+abs(i)*.25)],0,.026,gold,M)
def wheel(x,y,z,r,c=oak):
    loop(x,y,z,r,r,r*.14,r*.25,c,W)
    loop(x,y,z,r*1.04,r*1.04,r*.052,r*.29,iron,M)
    for i in range(4):
        with at((x,y,z),(0,0,i*45)):box((0,0,0),(r*.11,r*2,r*.13),oak,W)
    rod((x,y,z-r*.27),(x,y,z+r*.27),r*.2,bronze,M)
def chain(x,y,z,n,r):
    for i in range(n):
        with yaw(i*90,(x,y-i*r*2.65,z)):loop(0,0,0,r,r,.5*r,.5*r,iron if i%3 else bronze,M,8,.72*r)
def braz(x,y,z,lit_=True,k=1):
    with at((x,y,z),k=k):
        sculpt([(0,0,0,.65),(0,.25,0,.63),(0,.49,0,.34),(0,1.28,0,.25),(0,1.63,0,.78),(0,1.9,0,.8)],iron,M,10)
        for u,r in [(.28,.56),(1.33,.47),(1.86,.87)]:band(0,u,0,r,.115,ore,10,M)
        for a in range(0,360,60):
            with yaw(a):rod((0,1.3,.34),(0,2.26,.88),.093,bronze,M,.046,5)
        col((0,.9,0),(1.1,1.8,1.1))
        if lit_:
            b.mark('warm',(0,2.25,0));b.flame((0,1.91,0),1.4,1.9)
            for i in range(7):
                with yaw(i*52):
                    rod((0,1.9,.27),(.14,2.32+rng.random()*.92,.34),.32,lit if i%2 else 'ff7423','paint',.02,5,1.6)
        else:
            for i in range(7):
                with yaw(i*52):beam((.37,1.9,-.47),(-.42,2,.48),.16,.16,soot,W)
def rockfoot(x,z,r,h=-1):
    for i in range(9):
        with yaw(i*40,(x,0,z)):
            u=rng.uniform(-9,h)
            sculpt([(0,-35,r*.98,r*.58,r*.64),(0,u-7,r,r*.42,r*.43),(.8,u,r*.86,r*.38,r*.26)],vary(slate),K,7,rift=2)
def drum(x,z,r,h,broken=False,west=False):
    with at((x,0,z)):
        rockfoot(0,0,r,-4)
        pierced=broken and x>0
        if pierced:
            sculpt([(0,-35,0,r*1.22),(0,-5,0,r*1.11),(0,-.18,0,r)],dust,S,16,phase=pi/16)
            sculpt([(0,5.14,0,r),(0,h-3,0,r)],stone,S,16,phase=pi/16)
            for s in pm:
                slab(0,-.22,3.04*s,6.77,5.5,2.67,dust,S,True)
                slab(0,-.22,2.18*s,8.2,5.5,.94,ash,L)
                with yaw(s*90,(s*3.86,0,0)):
                    for k in pm:
                        slab(2.04*k,0,0,.71,4.36,1.24,stone,L)
                        slab(2.04*k,4,0,.84,.37,1.38,lime,L)
                    lancet(0,4.27,0,2.08,1.65,.59,1.36,lime,L)
            col((0,7.55,0),(8,4.8,8))
        else:sculpt([(0,-35,0,r*1.22),(0,-5,0,r*1.11),(0,3,0,r),(0,12 if west else h-3,0,r)],stone,S,16,phase=pi/16)
        if west:
            sculpt([(0,19,0,r),(0,h-3,0,r)],stone,S,16,phase=pi/16)
            slab(0,12,3.9,r*1.58,7,8,slate,S,True)
            slab(1,12,-7.6,7,7,2.5,dust,S,True)
            col((0,20,0),(13,2,13))
        for j in range(8):
            if not pierced:
                with yaw(j*22.5):col((0,-11.5,0),(r*.38,47,r*1.95))
        for y in [3,10,h-4,h-2]+([21,31] if h>35 else []):
            if not pierced or y>4:band(0,y,0,r+(1.1 if y>h-5 else .36),.66,pale,16)
        if h>19:sculpt([(0,h-4,0,r),(0,h-2,0,r+1.1),(0,h-1.8,0,r+1.1)],dust,S,16)
        for j in range(16):
            with yaw(j*22.5):
                u=h-1.84
                if broken:u-=rng.uniform(0,3)
                slab(0,u,r-.05,r*.29,h-1.8-u+1.8,1.58,vary(ash),S)
                slab(0,h-4.1,r,.86,2.22,1.63,dust,L,False,.68)
                for yy in ([5,14,24,33] if h>35 else [4]):
                    if yy+5<h and not(west and yy==14):slit(0,yy+(1.8 if pierced else 0),r*.982,.43 if yy<20 else .7,4.45)
                if j%2==0:
                    if not pierced or j not in (4,12):slab(0,-22,r-.45,2,32,1.65,dust,S,False,.68)
                    if h>32:slab(0,20,r-.46,1.4,h-23,1.48,ash,L)
def gate():
    marks(0,approach=[(0,170)],read=[(-2,98)])
    pave(-8,8,150,176,0,dust,sz=3)
    pave(-4.5,4.5,92,150,0,ash,-2,2)
    for j in range(5):
        z=92+14.5*j
        slab(0,-35,z,10,33,3,dust,S,True)
        for s in pm:
            slab(s*4.72,-35,z,2.5,33,3.7,ash,S,False,.54)
            if j<4:
                with yaw(90,(s*4,-12,z+7.25)):
                    lancet(0,0,0,6.3,9.7,1.36,2.3,lime,m=6)
        if j<4:
            with yaw(90,(0,0,z+7.25)):
                for s in pm:poly([(s*6,-12),(s*6,-2),(0,-2),(s*4,-6)],0,8.85,stone,S)
    for s in pm:
        for j in range(31):
            z=93+j*1.85
            if (s==1 and 115<z<121) or (s<0 and 128<z<136) or j in [8,10,25,26,27]:continue
            h=rng.uniform(.72,1.62)
            slab(s*4.21,0,z,.64,h,1.8,vary(stone),S,True)
            slab(s*4.21,h,z,.86,.19,1.91,pale,L)
        drum(s*9,118,4.8,13 if s==1 else 17,True)
        drum(s*12,82,8.5,46,west=s<0)
        slab(s*12,-35,82,17,35,20,dust,S,False)
        block(3.5*s-8.5+8.5*s,3.5*s+8.5+8.5*s,72,92,0,10,stone,S)
        for j in range(5):
            z=73.9+4*j
            slab(s*3.68,0,z,.32,10,3.93,vary(ash),L)
        for z in (73.3,80,86,91):
            slab(3.42*s,0,z,.46,9,1,lime,L)
            slab(3.42*s,8.55,z,.85,1,1.53,pale,L)
        for j in [-1,0,1]:
            with yaw(j*38,(12*s,0,82)):rag(0,36,8.96,2.75,15,wine if j==0 else blue)
        braz(s*4.9,0,93.4)
    pave(-3.5,3.5,72,92,0,slate,sz=2)
    for a,d in [(72,75.44),(76.56,92)]:pave(-19,12,a,d,12,ash,10)
    block(-20.5,-19,72,82,10,2)
    for u,v in [(-19,-4),(4,12)]:block(u,v,75.44,76.56,10,2,ash,L)
    block(-4.5,5,88,92,12,14)
    block(-7,7,72,89,22,4)
    for j in range(-3,4):slab(j*1.92,26,90,1.27,2,3,ash)
    for h in (10,12,19,25.5):slab(0,h,92,16,.55,1.2,pale,L)
    with at((0,15,92.84)):
        sculpt([(0,-3,0,1.2,.85),(0,-1.6,0,2.37,1.42),(0,1.3,0,2.81,1.64),(0,3,0,2.3,1.2)],ash,R,10,.7,rift=.4)
        for s in pm:
            beam((0,.43,1.53),(2.2*s,.94,1.2),.62,.54,dust,L)
            poly([(.5*s,-.23),(2.24*s,.26),(1.35*s,-1.86)],1.29,.46,lime,R)
        poly([(-.36,-1.02),(.44,-.91),(.19,.7),(-.19,.82)],1.66,.86,stone,R)
        for i in range(-3,4):
            u=i*.87
            poly([(u-.54,2),(u+.54,2),(u,5.9-abs(i)*.65)],1.38-.065*i*i,.9,green,M)
        band(0,1.77,0,3,.51,ore,12,M)
        for i in range(19):b.rock((rng.uniform(-2,1),rng.uniform(-2,.25),1.51),(.42,.46,.21),R,vary(dust),1)
    # barrel and ratchets over the drop slot
    rod((-5,16,76),(5,16,76),1.35,oak,W,n=12)
    for s in pm:
        slab(s*4.6,12,76,.75,4.55,1.6,oak,W,True)
        with yaw(90,(s*4.99,16,76)):wheel(0,0,0,2.63)
        for i in range(5):rod((s*(2+i*.24),16,76),(s*(2.18+i*.24),16,76),1.44,iron,M,n=12)
        chain(2.58*s,15,76,9,.22)
    marks(12,lever_gate=[(0,80)],chest=[(-3,85)])
    braz(3,12,81)
    # broken landings around the south-east bastion
    for a,c,u,v in [(4.5,21,116.5,119.5),(18,21,99,116.5),(21,74,99,102),(71,74,28.5,99),(65,71,28.5,31.5)]:
        pave(a,c,u,v,0,dust,-2,2.6)
        n=ceil(max(c-a,v-u)/4)
        for j in range(n):
            f=(j+.5)/n;x=a+(c-a)*(f if c-a>3 else .5);z=u+(v-u)*(f if v-u>3 else .5)
            sculpt([(x,-35,z,6.2),(x,-8,z,3.57),(x,-1.32,z,2.73)],vary(slate),R,6)
            chips(x,z,1.5,1.5,5,.22)
    for x,z in [(22,102.98),(70.04,63)]:slab(x,-35,z,2,35,2,dust);braz(x,0,z)
    # collapsed siege engine
    with at((-12,-20,132),(0,-5,-13)):
        for s in pm:
            for t in pm:
                slab(s*3,0,t*3,.56,21,.55,oak,W)
                with yaw(90,(s*3.5,1,t*3)):wheel(0,0,0,1.88)
            for i in range(4):
                for t in pm:beam((-3*t,5*i,s*3),(3*t,5*i+5,s*3),.42,.33,oak,W)
        for i in range(5):slab(0,i*5,0,7,.47,7,oak,W)
        for i in range(13):slab(-3.7,14,i*.52-3,.33,rng.uniform(4,9),.48,vary(oak),W)
    for j in range(9):beam((-6.9,-.35,130+j*.5),(-3.86,.12,130+j*.5),.49,.23,vary(oak),W)
    chips(-3.5,132,.6,4,32,.55);chips(3.7,141,.4,4,26,.46)


def curtain(x,z,y,d,length,h=22,width=5):
    with yaw(d,(x,y,z)):
        block(-length/2,length/2,-width/2,width/2,-35-y,35+y+h,stone,S)
        for j in (1,7,13,h-1.15):
            if j<h:slab(0,j,0,length,.46,width+.6,lime,L)
        n=ceil(length/7.9)
        for j in range(n):
            u=length*((j+.5)/n-.5)
            for s in pm:
                slab(u,-20,s*width/2,1.35,h+19,1.31,vary(dust),S,False,.66)
                if h>=20:slit(u+1.84,15,s*width/2,.36,3,False)
            slab(u,h-.48,0,length/n,.6,width+.68,ash,L)
        n=ceil(length/3.1)
        for j in range(n):
            u=length*((j+.5)/n-.5)
            if rng.random()<.15:continue
            slab(u,h,0,1.65,rng.uniform(1,2),width-.4,vary(ash))
def broken(x,z,y,h,w,d,n):
    for i in range(n):
        with at((x+rng.uniform(-w,w),y,z+rng.uniform(-d,d)),(rng.uniform(-9,9),rng.uniform(0,90),rng.uniform(-9,9))):
            slab(0,-.8,0,1.7,rng.uniform(.36,h)+.8,1.8,vary(ash),R,False,.67)
    chips(x,z,w+1,d+1,25,1.1,y=y)
def stable():
    with at((-31,0,43)):
        block(-12,12,-7,-6,0,4,soot)
        block(-12,-11,-6,6,0,3,dust)
        for i in range(7):
            x=i*3.75-11
            for s in pm:
                h=6 if i in (0,1,5) else rng.uniform(1,5.5)
                slab(x,0,s*5,.45,h,.45,soot,W,True)
                if h==6:beam((x,6,5*s),(x,9,0),.38,.49,iron,W)
            slab(x,0,-3,.28,1.34,6,iron,W,True)
            if i in (0,1,4):
                for j in range(3):slab(x+1.9,j*.4,-.27,3.77,.22,.16,oak,W)
                loop(x+1.9,1.26,0,.28,.28,.064,.08,bronze,M,9)
        for i in range(19):
            x=rng.uniform(-11,11)
            beam((x,.11,rng.uniform(1,7)),(x-2,rng.uniform(.2,2),-3),.25,.3,vary(soot),W)
        chips(0,0,12,6,59,.7,soot)
        with yaw(15,(-9,0,6)):wheel(0,1.15,0,1.26,iron)
def smith():
    with at((25,0,56)):
        block(-9,9,6,7,0,6)
        block(8,9,-6,6,0,6)
        for x in (-8,0,8):
            slab(x,0,-5,.56,5,.56,oak,W,True)
            beam((x,5,-6),(x,7,7),.46,.5,oak,W)
        for i in range(18):
            if i in (2,4,5):continue
            beam((i-8.5,5.25,-6),(i-8.5,7.25,7),.94,.2,steel,'slate')
        slab(3,0,3,5,1.3,4,dust,'brick',True)
        slab(3,1.3,2,4,.08,2,coal,'ash')
        for s in pm:slab(3+s*2,1.3,3,.84,2.4,4,slate,'brick',True)
        slab(3,3.6,3,5.4,4,4.5,soot,'brick',False,.54)
        slab(3,7.6,3,2.6,7,2.6,dust,'brick')
        slab(3,14,3,3.2,.47,3.1,pale)
        slab(-4,0,4,6,1,1.5,oak,W,True)
        for i in range(10):
            with at((-6.53+i*.56,1,4),(0,0,6)):
                poly([(-.1,0),(.1,0),(.09,1.44),(0,1.77),(-.1,1.46)],0,.09,ash,M)
                slab(0,0,0,.39,.11,.19,bronze,M)
        slab(-4,2,4,6,.19,.32,oak,W)
        for x in (-6.9,-1.1):slab(x,1,4,.21,1.2,.42,oak,W)
        slab(1,0,-2,1,.8,1,oak,W,True)
        slab(1,.8,-2,1.6,.42,.57,steel,M)
        rod((1.77,1.1,-2),(2.5,1.11,-2),.28,steel,M,.04)
def chapel():
    with at((42,0,9)):
        block(-10,10,-10,-9,0,12)
        for s in pm:
            block(s*6-3.99,s*6+3.99,9,10,0,7)
            block(s*10-.55,s*10+.55,-9,9,0,2.3)
            for z in (-8,-.2,8):
                stonepier(s*10,2.3,z,.8,8)
                if z<8:
                    with yaw(90,(10*s,9.7,z+4)):lancet(0,0,0,4,4,.62,1)
            slit(s*4,3,-9,.98,7)
        portal(0,0,10,2,7)
        loop(0,8,-8.76,2.3,2.3,.37,.34,green,M)
        slab(0,0,-7.3,6,1.55,2,ash,L,True)
        slab(0,1.55,-7.3,6.5,.25,2.35,pale,L)
        for j in range(7):
            with at((rng.uniform(-1.6,1.4),.45+.55*j,8.9-.38*j),(rng.uniform(-50,50),rng.uniform(-39,29),rng.uniform(-22,18))):
                slab(0,0,0,5,.22,.96,oak,W);slab(0,0,-.42,5,.92,.18,iron,W)
                for s in pm:slab(2*s,-.52,0,.36,.52,.81,oak,W)
        col((0,1.84,8),(6,3.68,3.8))
        broken(7,4,0,3,1,3,8);chips(-7,-4,2,3,38,.8)
        braz(-4,0,-7)
def engine():
    with yaw(-14,(-7,0,54)):
        for s in pm:
            for z in (-4,4):
                with yaw(90,(3.65*s,1.65,z)):wheel(0,0,0,1.65)
                beam((s*2.8,1,z),(s*2.8,7,0),.54,.64,oak,W)
            slab(s*2.8,1,0,.68,.8,12,oak,W)
            slab(0,1.4,s*4,7,.52,.61,iron,M)
        rod((-4,7,0),(4,7,0),.66,oak,W)
        beam((0,4,4),(0,11,-6),1.1,.88,oak,W)
        slab(0,2.3,4,3,2.2,3,slate,R)
        for i in range(6):slab(0,2.45+i*.35,4,3.2,.12,3.2,bronze,M)
        for s in pm:rod((s*2,1,-5),(0,11,-6),.1,dust,W)
        col((0,2.6,0),(9,5.2,12))
def ward():
    pave(-60,60,-10,72,0,dust,sz=5)
    for s in pm:curtain(40.25*s,74.5,0,0,39.5)
    curtain(-62.5,31,0,90,82)
    curtain(62.5,8.5,0,90,37);curtain(62.5,52.5,0,90,39)
    pave(60,65,27,33,0,dust)
    for s in pm:
        broken(62.4,30+5*s,0,9,2,1.6,13)
        for k in range(5):
            with at((62,5+k*3,30+s*(3.7+.2*k)),(14*s,0,-8)):box((0,0,0),(6,3.54,2.6),vary(stone),S)
    drum(60,73,8,40)
    drum(-60,-8,7,33)
    spire(-60,31,-8,5,21)
    with at((-62,0,74)):
        block(-7,-5,-7,7,-35,79)
        block(-5,7,5,7,-35,74)
        for j in range(5):
            slab(-1,j*8,1,12,.62,11,dust,W)
            for i in range(4):slab(i*3-5,j*8-.5,1,.4,.52,12,oak,W)
        broken(-5,-4,41,6,1,2,9)
        rockfoot(0,0,7)
    stair(-54,0,8,180,4,12,24,48)
    pave(-56,-52,32,72,12,ash,10)
    pave(-52,-20.5,68,72,12,ash,10)
    pave(-20.5,-16.5,68,72,12,ash,10)
    block(-19,-16.5,72,75.44,10,2,ash,L,False)
    for z in range(32,72,6):
        slab(-54,0,z,2.3,10,2,stone,S,True)
        slab(-55.87,12,z+3,.32,1.36,5.99,lime,L,True)
    for x in range(-51,-24,6):slab(x,0,70,1.7,10,2,dust,S,True)
    stable();smith();chapel();engine()
    with at((8,0,20)):
        for j in range(14):
            with yaw(j*360/14):
                slab(0,0,2.37,1.07,1.42,.8,vary(stone),L)
                slab(0,1.42,2.37,1.11,.18,1,pale,L)
        col((0,.8,0),(5,1.6,5))
        for s in pm:slab(s*2.27,0,0,.53,6,.56,oak,W)
        rod((-3,5.8,0),(3,5.8,0),.49,iron,M)
        chain(0,5.8,0,6,.42)
        rod((0,0,0),(0,.13,0),2,coal,K,n=14)
    for x in (-13,12):
        slab(x,0,64,.56,7,.6,iron,W,True)
        slab(x+1.44,6,64,4.56,.44,.5,oak,W)
        beam((x,4,64),(x+2,6,64),.37,.37,oak,W)
        chain(x+3,6,64,6,.15)
        loop(x+3,3.2,64,.36,.52,.1,.1,oak,W)
    for x,z in [(-26,14),(24,32)]:
        block(x-6,x+6,z-2,z+2,0,4,dust)
        stair(x,0,z+10,0,4,4,8,16)
        marks(4,shoot=[(x,z)])
        broken(x+5,z,4,2,1,.9,4)
    for x,z in [(57,34),(16,32),(-49,12),(-28,1),(3,66)]:braz(x,0,z)
    marks(0,rest=[(55,26)],cens=[(42,9)],guard=[(48,34),(39,42),(49,57),(16,42),(-5,33),(-33,28),(-39,55),(-12,10),(15,5)],hound=[(44,50),(11,37),(-26,57),(-36,19)],big=[(-25,61)],chest=[(-38,45),(30,67)],read=[(8,25),(42,5)])
    marks(12,shoot=[(-54,46)])


def helm(x,y,z,a=0,k=1):
    with at((x,y,z),(0,a,0),k):
        sculpt([(0,0,0,.32,.32),(0,.16,0,.26,.29),(0,.46,0,.275,.3),(0,.6,0,.17,.2),(0,.68,0,.036)],steel,M,8,.81)
        band(0,.38,0,.314,.06,ore,8,M)
        slab(0,.286,.282,.4,.091,.065,coal,K)
        poly([(-.06,.42),(.06,.42),(0,.066)],.338,.086,bronze,M)
def penitent():
    # The shoulders tilt forward over gauntlets held palm up.
    slab(0,0,-1,13,1.1,12,dust,S,True)
    slab(0,1.1,-1,13.7,.41,12.7,lime,L,True)
    sculpt([(0,1.45,-2,5.7,4.6),(0,7,-1,4.84,3.93),(0,12,0,3.9,3),(0,18,1,5.2,3.6),(0,21,1.4,6,3.67),(0,22.4,1.6,3.67,2.75)],stone,R,16,.8)
    sculpt([(0,21,2,2.5),(0,23.46,2.45,2.04)],ash,R,13,rift=.54)
    col((0,10,0),(10,20,7))
    for a in range(-6,7):
        x=a*.89;z=.17*abs(a)
        pipe([(x,1.35,-6+z,.96),(x*.88,8,-4+z,.87),(x,19,-2+z,.73),(x,21,.37,.47)],vary(dust),R,6)
    for s in pm:
        sculpt([(s*3,1.47,1,2.43,4.7),(s*3,4,2,2.7,4.5),(s*2.4,8,.6,2.41,3.38)],lime,R,10,.76)
        for i in range(3):
            sculpt([(s*3,3+i*.84,4.25,2.43,2.6),(s*3,4.2+i*.84,4,2.26,2.41)],ash,L,9)
        pipe([(s*5.6,19,1.1,2.3),(s*7,14,1.9,1.9),(s*7.2,10.75,3.54,1.78),(s*6,11.22,7.47,1.43)],lime,R,10)
        for i in range(3):
            y=16.74+i*1.58
            sculpt([(s*5.56,y,.78,3.42-i*.16,3.39),(s*5.54,y+.46,.78,3.58-i*.16,3.5),(s*5.36,y+2.38,.78,2.85-i*.29,2.8)],ash if i<2 else lime,L,10,.78)
            band(s*5.56,y,.78,3.62-i*.15,.34,bronze,10,M)
        with yaw(-s*17,(6*s,11.16,7)):
            for j in range(3):rod((0,0,j*.43),(0,0,j*.43+.42),1.89-j*.16,green if j==1 else ore,M,n=12)
            sculpt([(0,-.87,2,1.19,1.7),(0,-.22,2.2,1.83,2.1),(0,.44,2.31,1.74,1.85)],pale,R,9,.72)
            for j in range(4):
                a=(j-1.5)*.82;d=6.73-abs(j-1)*.55
                pipe([(a,-.29,3,.51),(a*1.1,-.06,d-1.2,.48),(a*1.14,.78,d-.4,.399),(a,1.37,d-.48,.32)],lime,R,7)
            pipe([(-s,0,1.4,.77),(-s*2,.54,2.36,.56),(-s*2.41,1.61,3.44,.44)],lime,R,8)
        for i in range(6):
            with at((s*(.58+i*.78),16.4+i*.78,4.53-i*.18),(0,s*i*6,0)):
                loop(0,0,0,.59,.48,.19,.23,ore,M,9)
    loop(0,16,4.74,1.15,1.15,.36,.42,bronze,M)
    for i in range(-3,4):
        u=i*.72
        pipe([(u,1.48,5.64,.65),(u,7,4.21,.57),(u,12,2.65,.44)],ash,R,5)
    chips(-6,6,2,1,36,.68,y=0)
def drowned(x,z):
    with at((x,0,z)):
        slit(0,1.2,0,2.68,13.6)
        sculpt([(0,.3,1.57,2.09),(0,8,1.29,1.23),(0,11,1.39,2.04),(0,11.9,1,1.25)],green,M,10)
        sculpt([(0,11,1.39,1.19),(0,12.82,1.95,1.27),(0,13.46,1.4,.63)],patina,M,8)
        for j in range(-3,4):
            rod((j*.64,.42,3-.13*abs(j)),(j*.41,8,2.51-.23*abs(j)),.42,patina,M,.22,5)
        for s in pm:pipe([(s*1.68,10.93,1.34,.54),(s*1.76,8.62,2.2,.48),(s*.48,11.83,3.02,.48)],patina,M,7)
        slab(0,0,1.77,5.6,1.2,4.54,ash,L,True)
        for j in range(12):
            x=rng.uniform(-2.3,2.3)
            rod((x,1,3.37),(x+.2,rng.uniform(1.43,3.58),3.17),.18,green,M,.025,5)
def rise():
    pave(-50,-29,-50,-10,16)
    pave(-29,-19,-50,-36,16)
    pave(-19,50,-50,-12,16)
    for x1,x2 in [(-60,-29),(-19,26),(34,60)]:
        curtain((x1+x2)/2,-11,0,0,x2-x1,26,2)
    for x in [-48,-36,-13,-1,11,21,41,53]:drowned(x,-9.88)
    for x in [-54,-42,-30,-18,-7,5,16,25,35,47,57]:
        slab(x,0,-9,2.67,26,4,dust,S,True,.67)
        for y in (1,7,15,21,25):slab(x,y,-9,2.84,.55,4.24,lime,L)
        spire(x,25,-9,1.52,6)
    stair(-24,0,-4,0,10,8,14,28)
    pave(-29,-19,-22,-18,8,lime,-35,2)
    stair(-24,8,-22,0,10,8,14,28,-8)
    for x in (-29.58,-18.42):
        block(x-.6,x+.6,-36,-12,0,16,stone,S,False)
        for j in range(6):
            z=-14-j*4
            slab(x,0,z,1.2,17.34,1.39,pale,L,True)
            pin(x,17.34,z,.86,1.66,green,M)
            slab(x,15.96,z,1.4,.64,4,dust,L)
        braz(x,16,-34)
    for s in pm:
        curtain(s*51.5,-30,16,90,40,14,3)
        curtain(s*35,-51.5,16,0,30,14,3)
    for x in [26.5,33.5]:
        block(x-.5,x+.5,-13,-5,0,30,slate,S)
        for z in (-12.5,-5.5):
            slab(x,0,z,1.4,36,1.39,oak,W)
            pin(x,36,z,1,3,green,M)
    block(27,33,-13,-12,0,16)
    block(27,33,-13,-12,23,7)
    block(27,33,-6,-5,7,23)
    block(27,33,-12,-10,-35,35,dust)
    for z in (-5.1,-12.9):
        for y in (7,15,23,29,35):slab(30,y,z,8,.61,1,oak,W)
    for x in (28,32):
        with yaw(90,(x,37,-9)):wheel(0,0,0,1.9)
    rod((25,37,-9),(35,37,-9),.72,iron,M)
    with at((0,16,-36)):penitent()
    for i in range(-6,7):
        for j in range(3):
            if (i+j)%9==2:continue
            helm(i*1.57,16,-17-j*2,180-i*3,1.25)
    for s in pm:
        for z in (-19,-30,-41):braz(s*11,16,z,False,1.32)
    for j in range(6):
        z=-15-6.25*j
        stonepier(39,16,z,1.1,10)
        slab(44,26,z,11.73,.82,2.22,dust,L)
        if j<5:
            with yaw(90,(39,25,z-3.125)):lancet(0,0,0,3.125,3.8,.7,1.32)
    block(38,50,-48,-14,29,.78,ash,L,False)
    for x in (-41,21):
        block(x-3,x+3,-45,-38,16,4,dust)
        stair(x,16,-30,0,4,4,8,16)
        marks(20,shoot=[(x,-41)])
        braz(x-2.2,20,-44)
    marks(16,guard=[(-36,-32),(-14,-41),(13,-24),(27,-32),(45,-36),(-37,-20)],big=[(-15,-27),(15,-34)],cens=[(-6,-24),(6,-24)],rest=[(-7,-46)],lever_lift=[(34,-16)],read=[(0,-25)],chest=[(46,-46),(-44,-15)])


def rose():
    for i in range(32):
        a=i*pi/16;v=[]
        for u in (a,a+pi/16):
            x=cos(u);y=sin(u);r=9/max(abs(x),abs(y))
            v.append([(x*7.53,y*7.53),(x*r,y*r)])
        poly(v[0]+v[1][::-1],0,2,vary(ash),S)
    for r,w,c in [(7.73,.64,pale),(7.28,.22,ore),(2.05,.45,lime),(1.62,.23,bronze),(.52,.32,ore)]:loop(0,0,0,r,r,w,2.56 if r>7 else .85,c,L,32)
    for i in range(12):
        with at(r=(0,0,30*i)):
            if i in (7,8,9):continue
            loop(0,4.63,0,1.16,2.63,.31,1.15,lime,L,14)
            loop(0,5.87,0,.72,.72,.2,1.2,green,M,10)
            rod((0,1.7,0),(0,5.19,0),.19,ore,M,.1)
            rod((0,.48,0),(0,1.54,0),.136,bronze,M)
def suit():
    for s in pm:
        slab(s*.23,0,.1,.34,.27,.65,iron,M)
        pipe([(s*.23,.17,0,.18),(s*.24,.74,.035,.137),(s*.2,1.23,0,.22)],steel,M,7)
        pipe([(s*.47,1.84,0,.22),(s*.64,1.19,.11,.16),(s*.17,1.26,.5,.153)],steel,M,7)
        for j in range(2):band(.52*s,1.66+j*.17,0,.34-j*.03,.22,slate,7,M)
    sculpt([(0,.94,0,.56,.39),(0,1.32,0,.39,.29),(0,1.86,0,.62,.41),(0,2,0,.28)],slate,M,9)
    band(0,1.24,0,.45,.17,ore,8,M)
    helm(0,1.97,0)
    slab(0,0,.55,.13,1.52,.11,ash,M)
    slab(0,1.17,.55,.76,.093,.14,ore,M)
def throne():
    with at((0,17.25,-98.12)):
        slab(0,0,0,3.76,1.49,2.17,iron,W,True)
        slab(0,1.46,.07,3.55,.33,1.93,wine,F)
        for i in range(-4,5):
            slab(i*.32,.07,1.1,.307,1.28,.12,vary(oak),W)
        for y in (.14,1.2):slab(0,y,1.17,3.2,.14,.13,bronze,M)
        loop(0,.73,1.2,.38,.38,.1,.11,ore,M,12)
        for i in range(-3,4):
            h=9.2-abs(i)*1.44
            with at((i*.78,0,-.8+.14*abs(i)),(0,-i*8,-i*4)):
                for j in range(4):slab(j*.21-.313,0,0,.2,h,.32,vary([oak,green,iron,red][abs(i)]),W)
                for y in (.61,h*.66,h-.47):
                    slab(0,y,0,.99,.22,.48,ore,M)
                    for s in pm:rod((s*.28,y+.1,.23),(s*.28,y+.1,.31),.063,gold,G,n=5)
                loop(0,h*.66-.39,.25,.25,.33,.09,.12,bronze,M,10)
                poly([(-.47,h),(.47,h),(0,h+.79)],0,.45,ore,M)
        for s in pm:
            slab(s*1.79,0,.13,.48,2.28,2.48,green,M)
            slab(s*1.79,2.2,.13,.64,.29,2.69,ore,M)
            helm(s*1.79,2.43,1.16)
        col((0,3,-.49),(6,6,1))
def hall():
    pave(-20,20,-104,-50,16,ash,sz=3.3)
    for s in pm:
        block(s*11.75-8.25,s*11.75+8.25,-104,-102.7,16,33)
        block(s*11.75-8.25,s*11.75+8.25,-52,-50,16,12)
        block(s*14.5-5.5,s*14.5+5.5,-52,-50,28,22)
        block(s*19.5-1,s*19.5+1,-101,-52,16,25,dust)
        for z in range(-99,-50,8):
            slab(21*s,-35,z,3,80,2,stone,S,False,.62)
            beam((22*s,43,z),(27*s,16,z),2.3,2.5,dust)
            pin(s*21,44,z,1.38,6)
        spire(s*16,47,-51,3,16)
        for x in (11.7,17.8):
            slab(x*s,16,-50,1.6,35,1.84,pale,L)
            pin(x*s,51,-50,1.38,7)
        slit(s*14.78,23,-49.91,1.4,18)
        rag(s*9,35,-49,3.4,16)
        for j in range(7):
            z=-52-8*j
            stonepier(16*s,16,z,1.1,20,dust)
            for x,t in ((-1,0),(0,1),(0,-1)):
                stonepier((16+x*.93)*s,16,z+t*.9,.44,20,lime)
            if j==6:continue
            with yaw(-90*s,(18.44*s,16,z-4)):
                slit(0,0,0,2.76,10)
                portal(0,0,.28,2.26,9)
                slab(0,0,.88,4.6,.65,1.96,lime,L,True)
                if not (s==1 and j==4):
                    with at((0,.65,1.12),k=1.36):suit()
                if j%2==0:rag(0,28,3.33,4.5,18,wine if s<0 else blue)
                lancet(0,19,.43,4,5,.87,1.26,dust)
            if j in (1,3,4):
                with at((s*15.67,16,z-4),(5,s*5,18*s)):
                    slab(0,1.34,0,2.47,.24,6.4,oak,W,True)
                    for t in pm:
                        for v in pm:slab(t,0,v*2.65,.31,1.45,.36,iron,W)
                    for i in range(5):rod((.51,1.58,i-2),(.51,1.67,i-2),.29,bronze,M,n=9)
    block(-3.5,3.5,-52,-50,27,1)
    block(-3.5,3.5,-104,-102.7,26,23)
    block(-9,9,-52,-50,46,4)
    with at((0,37,-51)):rose()
    for z,a,h in [(-49.68,0,11),(-52.34,180,11),(-103.05,0,10)]:
        with yaw(a,(0,16,z)):portal(0,0,0,3.5,h,1.5)
    poly([(-20,50),(0,60),(20,50)],-51,2,lime,S)
    for s in pm:
        beam((0,60,-51),(20*s,50,-51),2.8,.86,pale,L)
        for x in (7,12,17):slit(s*x,28,-102.65,1.63,16)
    for j in range(7):
        z=-52-8*j
        if j!=3:lancet(0,35,z,16,15,1.21,1.33,lime,m=9)
        if j==6:continue
        for s in pm:
            for i in range(8):
                if j in (2,3) and i>(0 if s<0 else 1):continue
                def pt2(u):return (s*16*(1-u*u),35.47+15*(1.38*u-.38*u*u))
                p,q=pt2(i/8),pt2((i+1)/8)
                poly([p,q,(q[0]*1.09,q[1]+1.27),(p[0]*1.09,p[1]+1.27)],z-4,8.03,vary(slate),S)
                if j not in (2,3):
                    for t in pm:beam((*p,z-4+t*(4-i*.5)),(*q,z-4+t*(3.5-i*.5)),.52,.64,ash,L)
            if j in (2,3):chips(16*s,z-4,1.25,4,32,1.06,y=16)
    stair(0,16,-92,0,10,1.25,2,5)
    block(-5,5,-99.15,-94,16,1.25,lime,L)
    throne()
    for z in (-56,-78,-93):
        for s in pm:braz(s*(7 if z!=-78 else 14.16),16,z)
    marks(16,boss=[(0,-87)],chest=[(12,-98)],read=[(-7,-98)])
    marks(17.25,prize=[(0,-95.51)])


def radius(f):return 13.75-3.65*f
def helix(outside):
    n=210 if outside else 120
    def data(i):
        f=i/n
        return (255-420*f,radius(f),41+47*f) if outside else (15+240*f,9.7,16+25*f)
    for j in range(n):
        a,r,y=data(j);e,t,h=data(j+1)
        w=3.52 if outside else 4.15
        q=[pt(a,r-w/2),pt(a,r+w/2),pt(e,t+w/2),pt(e,t-w/2)]
        b.prism([(x,z) for x,_,z in q],h-.79,h,L,vary(lime))
        if j%3==0:
            a,r,y=data(j);e,t,h=data(j+3)
            # Sloped chord boxes. Extend their ends to overlap at the outer corners.
            v=A(pt(a,r,y));u=A(pt(e,t,h));l=np.linalg.norm(u-v);f=(u-v)/l
            g=np.cross(f,[0,1,0]);g/=np.linalg.norm(g)
            sink=np.cross(f,g)*.35
            with at((v+u)*.5+sink,(-deg(math.asin(f[1])),deg(atan2(f[0],f[2])),0)):
                col((0,0,0),(w+.12,.7,l+.42))
        if j%2==0:
            a,r,y=data(j);s=1 if outside else -1
            if not outside or sin(j*.19)+sin(j*.61)>.04:
                with yaw(a+( -2 if outside else 2),pt(a+(-2 if outside else 2),r+s*w/2,y)):
                    slab(0,-.24,0,.35,1.62,.85,vary(ash),S,True)
                    slab(0,1.38,0,.49,.16,.88,pale,L)
            elif j%4==0:
                with yaw(a,pt(a,r+w/2,y)):slab(0,-.26,0,.28,.43,.34,dust,R)
        if j%6==0:
            a,r,y=data(j)
            with yaw(a):
                if outside:
                    beam((0,y-(1.45 if j<30 else 5),r-(1.72 if j<30 else 3.16)),(0,y-.43,r+1.35),.79,.86,dust,L)
                    slab(0,y-.92,r-(.14 if j<30 else .6),.9,.63,4.15 if j<30 else 5.7,ash,L)
                else:beam((0,y-4,5),(0,y-.5,10),.9,1,dust)
def tower():
    with at((0,0,-119)):
        rockfoot(0,0,14)
        sculpt([(0,-35,0,16),(0,16,0,15)],slate,K,24,phase=pi/24)
        col((0,15,0),(22,2,22))
        slab(0,15,12,8,1,6,ash,L,True)
        sculpt([(0,16,0,5.93),(0,23,0,5.42),(0,42,0,5),(0,46,0,6)],dust,S,20)
        for i in range(24):
            a=15*i
            with yaw(a):
                if i!=0:
                    slab(0,16,13.53,3.96,19,2.94,vary(stone),S,True)
                    slit(0,21,15,.66,9)
                else:
                    slab(0,26,13.53,4,9,2.94,stone,S,True)
                    portal(0,16,11.94,2,9)
                if i not in (17,18,19):
                    slab(0,35,13.53,4,6,2.94,ash,S,True)
                    slab(0,39,13.55,4.2,.56,3.72,pale,L)
                else:
                    slab(0,35,13.53,4,5.99,2.94,ash,S)
                if i%2==0:
                    if i:slit(0,20,12,.73,10)
                    slab(0,-34,14.76,2.29,74,2.86,dust,S,False,.56)
                    slab(0,16,5.56,1.22,26,1.24,stone,L)
                for h in (22,29,36):slab(0,h,5.66,1.64,.43,1.36,lime,L)
        helix(False)
        with yaw(255):
            block(-.045,4.5,7.68,15.61,40.18,.82,ash,L)
        helix(True)
        # The surviving shaft is open on its north-east face.
        sculpt([(0,41,0,6),(0,88,0,4.7)],soot,K,14)
        for j in range(24):
            with yaw(j*15):
                h=55+5*sin(j*7) if 5<=j<=10 else 87.8
                def wid(y):return 11.89-3.65*(y-41)/47
                v=wid(h)
                prof=[]
                bottom=46 if 14<=j<=18 else 41
                for y in (bottom,h):
                    r=wid(y)
                    for x,z in [(-1,-1),(1,-1),(1,0),(-1,0)]:prof.append((x*r*.135,y,r+z*2.8))
                b.poly(prof,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,i+4) for i in range(4)],S,vary(stone))
                for y in range(bottom,int(h)-1,4):
                    height=min(h-y,4)
                    col((0,y+height/2,wid(y)-1.57),(wid(y)*.267,height,2.84))
                if h<80:
                    broken(0,v-1.3,h,5,.33,.43,4)
                    continue
                with at((0,41,11.92),(-4.44,0,0)):
                    for y in (3,15,27,37):slit(0,y,0,.49,7,False)
                    if j%2==0:slab(1,0,-.1,.49,46,.58,lime,L)
                if j in (4,11):rag(0,85,8.56,2.9,19)
        for i in (31,119,189):
            a,h,r=255-i*2,41+47*i/210,radius(i/210)+2.24
            with yaw(a):
                slab(0,h-.61,r-.57,1.26,.61,2,lime,L)
                braz(0,h,r,True,.7)
        # lantern floor and arrival
        sculpt([(0,84.8,0,7.77),(0,87,0,8.44),(0,88,0,8.44)],lime,L,24)
        for i in range(6):
            with yaw(30*i):col((0,87.47,0),(5.52,1.06,16.16))
        with yaw(195):block(-4,.04,6.8,11.89,87.12,.88,ash,L)
        for j in range(12):
            with yaw(j*30+15):
                if j!=6:stonepier(0,88,7.98,.66,14,ash)
                if j not in (4,5,11):slab(2,88,7.55,3.89,.81,.44,dust,S,True)
                pts=[(2.88 if j==6 else 0,87,7.6),(0,96,9.46),(0,106,8.58),(0,115,5.45),(0,121,0)]
                for p,q in zip(pts,pts[1:]):beam(p,q,1.19,1.13,lime,L)
                beam((2.88 if j==6 else 0,85,7.17),(0,104,11.06),.91,.94,dust,L)
                pin(0,103,10.86,1.14,11 if j%2 else 16,green,M)
                with yaw(15):lancet(0,101,7.84,2.1,7,.58,.66,pale)
                if j%2:chain(0,108,7,11,.21)
        for y,r in [(101,9.1),(103,9.46),(116,5.61),(122,4.95),(127,4.8)]:
            if y>110:band(0,y,0,r,1.15,ore,16,M)
            else:
                with at((0,y,0),(90,0,0)):loop(0,0,0,r,r,.65,.81,bronze,M,24)
        sculpt([(0,117,0,5.2),(0,122,0,4.36),(0,127,0,4.45),(0,143,0,2.21),(0,165,0,.045)],green,M,24,flute=.19)
        for j in range(8):
            with yaw(j*45):
                slit(0,119,4.42,.63,7)
                beam((0,127,4.42),(0,162,.29),.22,.27,ore,M)
                pin(0,126,4.5,.87,10,lime,L)
        for y,r in [(141,2.5),(148,1.99),(155,1.36)]:band(0,y,0,r,.69,bronze,12,M)
        for j in range(24):
            with yaw(15*j):beam((0,88,1.5),(0,90.4,2.44),.24,.2,iron,M)
        for y,r in [(88.1,1.57),(88.8,1.81),(90,2.29)]:
            with at((0,y,0),(90,0,0)):loop(0,0,0,r,r,.19,.24,bronze,M,24)
        rod((0,88,0),(0,88.04,0),1.5,soot,'ash',n=20)
        marks(88,fire=[(0,0)],vantage=[(0,6.22)],chest=[(-4.1,-2)],read=[(4.5,0)])


def port():
    for i in range(-5,6):
        x=i*.706
        slab(x,.66,0,.39,9.34,.43,oak,W)
        poly([(x-.23,1.16),(x+.23,1.16),(x,0)],0,.49,iron,M)
        for s in pm:slab(x,.86,s*.22,.22,9.14,.06,steel,M)
    for i in range(7):
        y=1.37+i*1.3
        slab(0,y,0,7.6,.41,.56,iron,M)
        for j in range(-5,6):
            x=j*.706
            box((x,y+.2,0),(.47,.48,.65),bronze,M)
            rod((x,y+.2,-.39),(x,y+.2,.39),.096,ore,M,n=6)
    col((0,5,0),(7.6,10,.7))
def lift():
    for i in range(14):slab(i*.4-2.6,-.38,0,.391,.38,5.6,vary(oak),W)
    for s in pm:
        slab(0,-.55,s*2.61,5.6,.55,.32,iron,M)
        slab(s*2.62,-.55,0,.32,.55,5.6,steel,M)
        beam((-2.6,-.51,2.6*s),(2.6,-.51,-2.6*s),.27,.24,iron,M)
        for t in pm:
            chain(2.49*s,19.79,t*2.49,60,.126)
            band(2.49*s,0,2.49*t,.3,.24,ore,8,M)
    col((0,-.3,0),(5.6,.6,5.6))
def door():
    for i in range(8):slab(.2+i*.4,0,0,.394,7,.35,vary(oak),W)
    for x in (.16,3.04):slab(x,0,0,.32,7,.52,green,M)
    for y in (0,.61,2.29,5.71,6.7):
        slab(1.6,y,0,3.2,.29,.58,iron,M)
        for i in range(7):rod((.26+i*.45,y+.15,-.34),(.26+i*.45,y+.15,.34),.068,ore,M,n=6)
    for s in pm:
        loop(1.6,4,s*.23,1.18,1.18,.14,.17,bronze,M,20)
        for i in range(12):
            with at((1.6,4,s*.25),(0,0,30*i)):poly([(-.17,1),(.17,1),(0,.32)],0,.13,ore,M)
        loop(2.57,2.02,s*.36,.26,.32,.09,.1,ore,M)
    col((1.6,3.5,0),(3.2,7,.5))
def lever():
    band(0,0,0,.45,.22,iron,10,M)
    for s in pm:slab(s*.25,.2,0,.13,.25,.51,bronze,M)
    rod((-.4,.41,0),(.4,.41,0),.16,ore,M)
    rod((0,.42,0),(0,1.32,.38),.085,iron,M)
    rod((-.36,1.27,.36),(.36,1.27,.36),.13,wine,'leather')
    for s in pm:rod((s*.31,1.27,.36),(s*.4,1.27,.36),.13,ore,M)
def lamp():
    band(0,0,0,.41,.17,bronze,8,M)
    pipe([(0,0,0,.19),(0,.38,0,.1),(.14,1.24,0,.076),(.09,1.91,0,.071),(-.16,2.12,0,.068),(-.54,2,0,.063),(-.59,1.86,0,.055)],iron,M,8)
    loop(-.55,1.83,0,.09,.11,.035,.04,ore,M)
    for y in (1.12,1.6):band(-.55,y,0,.25,.095,green,6,M)
    rod((-.55,1.66,0),(-.55,1.78,0),.26,bronze,M,.09,6)
    rod((-.55,1.2,0),(-.55,1.6,0),.149,lit,'paint',.14,6,1.12)
    for i in range(6):
        with yaw(i*60,(-.55,0,0)):slab(0,1.2,.18,.04,.45,.04,iron,M)
    b.mark('warm',(-.55,1.42,0))
def coffer(opened):
    slab(0,0,0,1.2,.11,.72,iron,M)
    for s in pm:
        slab(0,.1,s*.32,1.2,.47,.08,oak,W)
        slab(.55*s,.1,0,.1,.47,.68,oak,W)
    with at((0,.56,-.36),(-105 if opened else 0,0,0)):
        slab(0,0,.36,1.2,.2,.72,oak,W)
        for i in (-1,0,1):
            slab(i*.43,.2,.36,.1,.04,.72,bronze,M)
            slab(i*.43,0,.722,.1,.22,.033,bronze,M)
    for i in (-1,0,1):
        for s in pm:
            slab(i*.43,0,s*.36,.11,.56,.055,iron,M)
            with b.detail():
                for y in (.16,.4):rod((i*.43,y,s*.36),(i*.43,y,s*.403),.024,ore,M,n=6)
    box((0,.49,.4),(.21,.19,.075),ore,M)
    col((0,.32,0),(1.2,.64,.73))
def chest():coffer(False)
def chest_open():coffer(True)


sections=[gate,ward,rise,hall,tower]
props=[port,lift,door,lever,lamp,chest,chest_open]
def count(mesh):return sum(len(d['p']) for ds in mesh.values() for d in ds)
def build(fn):
    global b,rng,far
    from kit import coarse
    far=fn.__name__=='distant';name='ck_'+('far' if far else fn.__name__)
    b=B(110);rng=random.Random(212);fn()
    if fn in sections:
        with at((0,0,-119 if fn==tower else 0)):finish(fn)
    if far:b.solids=[]
    if fn in sections:
        # reserve the edge pass for silhouettes, floor edges and major dressed blocks
        available=max(0,(84600-count(b.k)-count(b.detv))//32)
        b.solids=[q for q in b.solids if np.ptp(q[2],axis=0).min()>.19][:available]
    b.crisp()
    if far or fn in sections:wash(b.k)
    # Fit dressed objects to their nominal interchange bounds after edge rounding.
    if fn in props:
        ds=b.k['s']+b.detv.get('s',[])
        points=np.concatenate([d['p'] for d in ds]).reshape(-1,3)
        lo,hi=points.min(0),points.max(0)
        dims={port:(7.6,10,0),lift:(5.6,20,5.6),door:(3.2,7,0),lever:(0,1.4,0),lamp:(0,2.2,0),chest:(1.2,0,0),chest_open:(1.2,0,0)}
        for axis,extent in enumerate(dims[fn]):
            if not extent:continue
            low=lo[axis];target=-extent/2
            if axis==1 or fn==door:target=0
            if fn==lift and axis==1:low=0
            for d in ds:
                x=d['p'][...,axis]
                x[:]=np.where(x<low,x,target+(x-low)*extent/(hi[axis]-low))
    if fn in [port,lift,door,lamp]:b.farv=coarse(b,.32 if fn!=lamp else .08)
    print('CHECK',name,count(b.k),count(b.detv),len(b.col),flush=True)
    joints=None
    if fn==lever:
        joints=[('foot',-1,(0,0,0)),('handle',0,(0,.41,0))]
        for i,d in enumerate(b.k['s']):
            d['j']=d['j'].copy();d['w']=d['w'].copy()
            d['w'][...,0]=1;d['j'][...,0]=int(i>=4)
    if fn in sections:assert count(b.k)+count(b.detv)<=85000
    if far:assert count(b.k)<=9000
    b.save(name,0 if draft else (6 if fn in sections else 1.1),10,joints=joints)
def main():
    names=[a for a in args if not a.startswith('--')]
    if '--verify' not in args:
        for f in sections+props+[distant]:
            if not names or f.__name__ in names:build(f)
    check()
    if '--pictures' in args:draw()



def fileof(n):return os.path.join(GAME,'models','ck_'+n+'.glb')
def parse(n):
    raw=open(fileof(n),'rb').read();size=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+size]);geo={};marks={}
    def array(i,t):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
        return np.frombuffer(raw,t,v['byteLength']//4,28+size+v['byteOffset'])
    for o in j['nodes']:
        k=o['name']
        if 'mesh' not in o:marks[k[3:]]=o['translation'];continue
        p=j['meshes'][o['mesh']]['primitives'][0]
        geo[k]=array(p['attributes']['POSITION'],'<f4').reshape(-1,3)[array(p['indices'],'<u4').reshape(-1,3)]
    return geo,marks
def spiral(i,outer):
    n=210 if outer else 120;f=i/n
    x,y,z=pt(255-f*420 if outer else 15+240*f,radius(f) if outer else 9.7,41+47*f if outer else 16+25*f)
    return (x,y,z-119)
def eye(p):return (p[0],p[1]+1.68,p[2])
views={
 'approach':((0,1.68,150),(0,16,84),19),
 'ward':((51,1.68,38),(-13,8,28),15),
 'stair':((-15,1.68,13),(-22,14,-11),17),
 'court':((-16,17.68,-21),(0,25,-42),15),
 'king':((2,17.68,-14),(0,26,-36),16),
 'nave':((0,17.68,-56),(0,29,-93),15),
 'rose':((0,17.68,-91),(0,32,-51),16),
 'ascent':(eye(spiral(124,True)),(19,59,-91),16),
 'lantern':((0,89.68,-112.48),(0,12,6),24),
 'keep':((1200,1.68,1600),(0,68,0),212),
 'high':((198,131,270),(0,40,7),28),
 'night':((-17,1.68,32),(-23,10,-8),20),
 'far':((1200,1.68,1600),(0,68,0),212),
 'throne':((4,17.68,-86),(0,21,-98),21),
 'winch':((-9,13.68,80),(0,15,77),16),
 'crown':((0,89.68,-125),(0,94,-116),14),
 'breach':((68,1.68,30),(30,5,28),16),
 'chapel':((48,1.68,13),(41,4,-1),19),
 'smith':((22,1.68,51),(25,1.76,60),19),
 'altar':((2,17.68,-70),(18,22,-80),19),
 'ditch':((19.5,1.68,105),(0,13,89),17)
}
def draw():
    save=sys.argv;sys.argv=['preview.py','--'];m=runpy.run_path(os.path.join(H,'preview.py'));sys.argv=save
    S=bpy.context.scene;S.render.threads_mode='AUTO';S.cycles.samples=2 if draft else (3 if '--quick' in args else 4);S.cycles.max_bounces=2
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.52
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    def v(p):return mathutils.Vector((p[0],-p[2],p[1]))
    W=bpy.data.worlds.new('sky');W.use_nodes=True;S.world=W
    def light(kind,loc,w,c):
        d=bpy.data.lights.new(kind,kind);o=bpy.data.objects.new(kind,d);S.collection.objects.link(o);o.location=v(loc);d.energy=w;d.color=c;return o
    sun=light('SUN',(0,0,0),4,(1,.91,.79));sun.rotation_euler=(rad(42),0,rad(40));sun.data.angle=.072
    groups=[];spawns=[]
    def add(n,p=(0,0,0),angle=0):
        bpy.ops.import_scene.gltf(filepath=fileof(n))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            if o.name.split('.')[0] not in ['mesh','det']:o.hide_render=True;continue
            o.location=v(p);o.rotation_mode='XYZ';o.rotation_euler.z=rad(angle)
            m['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=m['material']('s')
            groups.append((o,n=='far'))
    for fn in sections:
        n=fn.__name__;add(n)
        for name,p in parse(n)[1].items():
            tag=name.split('#')[0]
            if tag=='warm':light('POINT',A(p)+[0,.51,0],w=1620,c=(1,.29,.058)).data.shadow_soft_size=.74
            if tag in ('lever_gate','lever_lift','rest','chest'):spawns.append((dict(rest='lamp',chest='chest').get(tag,'lever'),p))
    for n,p in spawns:add(n,p)
    add('port',(0,0,76));add('lift',(30,0,-9));add('door',(-3.5,16,-51),90);add('door',(3.5,16,-51),90)
    if os.path.exists(fileof('far')):add('far')
    cam=bpy.data.cameras.new('camera');cam.clip_end=10000;cam.clip_start=.07
    co=bpy.data.objects.new('eye',cam);S.collection.objects.link(co);S.camera=co
    bpy.ops.mesh.primitive_plane_add(size=15000,location=(0,0,-31))
    ground=bpy.context.object;mat=bpy.data.materials.new('ash');mat.use_nodes=True;mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.085,.102,.124,1);ground.data.materials.append(mat)
    idx=next((x.split('=')[1] for x in args if x.startswith('--round=')),'final')
    images=[]
    for k,(p,t,lens) in views.items():
        if any(u.startswith('--shots=') and k not in u[8:].split(',') for u in args):continue
        if k=='far' and not os.path.exists(fileof('far')):continue
        if draft and k in ('throne','winch','crown','ditch') and '--extra' not in args:continue
        for o,f in groups:o.hide_render=f!=(k=='far')
        night=k=='night';sun.data.energy=.32 if night else 4
        W.node_tree.nodes['Background'].inputs[0].default_value=(.026,.054,.12,1) if night else (.39,.52,.74,1)
        cam.lens=lens;co.location=v(p);co.rotation_euler=(v(t)-co.location).to_track_quat('-Z','Y').to_euler()
        ground.location.z=-.42 if k in ('far','keep') else -31
        w=432 if draft else (900 if '--quick' in args else 1000)
        S.render.resolution_x=w;S.render.resolution_y=int(w*.6);S.render.filepath=os.path.join(out,'ck_'+idx+'_'+k+'.png')
        bpy.ops.render.render(write_still=True)
        im=Image.open(S.render.filepath).convert('RGB');im.thumbnail((432,259));images.append(im)
        sheet=Image.new('RGB',(1296,260*ceil(len(images)/3)))
        for j,r in enumerate(images):sheet.paste(r,(432*(j%3),260*(j//3)))
        sheet.save(os.path.join(out,'round_'+idx+'.png'))
    if idx=='final':
        sheet=Image.new('RGB',(1296,260*ceil(len(views)/3)))
        for j,k in enumerate(views):
            name=os.path.join(out,'ck_final_'+k+'.png')
            if os.path.exists(name):
                im=Image.open(name).convert('RGB');im.thumbnail((432,259))
                sheet.paste(im,(432*(j%3),260*(j//3)))
        sheet.save(os.path.join(out,'round_final.png'))



def routes():
    def flat(y,*pts):return [(x,y,z) for x,z in pts]
    return {
    'Ditch and breach':flat(0,(0,170),(0,150),(0,118),(6,118),(19.5,118),(19.5,100.5),(72.5,100.5),(72.5,30),(66,30),(54,30),(35,30),(35,25),(16,25),(0,26),(-46,26),(-46,5),(-54,5),(-54,8)),
    'Winch and return (retrace)': [(-54,0,8)]+flat(12,(-54,32),(-54,70),(-18.5,70),(-18.5,78),(-10,78),(-9,78),(-8,80),(0,80)),
    'Open port shortcut':flat(0,(0,150),(0,76),(0,35),(0,26)),
    'Kings Stair':flat(0,(-54,8),(-54,5),(-46,4),(-24,4),(-24,-4))+flat(8,(-24,-18),(-24,-22))+flat(16,(-24,-36),(-24,-40),(-15,-45),(0,-46)),
    'Lift approach':flat(0,(35,25),(27,20),(26,14),(29,1),(30,-9)),
    'Lift exit':flat(16,(30,-9),(30,-16),(34,-16),(30,-16),(30,-26),(29,-46),(0,-46)),
    'Hall':flat(16,(0,-46),(0,-50),(0,-87),(0,-92))+flat(17.25,(0,-94),(0,-95.51),(0,-94))+flat(16,(0,-92),(0,-90),(10,-90),(10,-97),(6,-101.13),(0,-101.13),(0,-104),(0,-109.3)),
    'Inner turn':[(0,16,-109.3)]+[spiral(i,False) for i in range(121)],
    'Outer turn':[spiral(120,False)]+[spiral(i,True) for i in range(211)],
    'Lantern':flat(88,(-2.615,-128.76),(-.48,-129.33),(0,-124),(4,-122),(4,-116),(0,-112.78))}
def check():
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    allcol=[];stats=[];locs=[]
    for n in [f.__name__ for f in sections+props]+['far']:
        if not os.path.exists(fileof(n)):raise FileNotFoundError(fileof(n))
        g,m=parse(n);p=g['mesh'].reshape(-1,3);c=g.get('col',[])
        assert len(c)%12==0 and np.isfinite(p).all()
        stats.append((n,np.ptp(p,0),len(g['mesh']),len(g.get('det',[])),len(g.get('far',[])),len(c)//12))
        if n in [f.__name__ for f in sections]:
            allcol.append(c);locs.append((n,m))
    def tree(parts):
        v=np.concatenate(parts).reshape(-1,3)
        return BVHTree.FromPolygons(v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),all_triangles=True,epsilon=.0001)
    base=tree(allcol)
    visual=tree([parse(fn.__name__)[0]['mesh'] for fn in sections]) if '--inspect' in args else None
    lift=parse('lift')[0]['col'];port=parse('port')[0]['col']
    rts=routes();summary=[];fail=0
    for key,path in rts.items():
        clips=[];edges=[]
        tr=base
        if key=='Hall':
            leaf=parse('door')[0]['col']@rot(0,90,0).T
            tr=tree(allcol+[leaf+[s*3.5,16,-51] for s in pm])
        if key.startswith('Lift'):tr=tree(allcol+[lift+[30,path[0][1],-9]])
        if 'port' in key:tr=tree(allcol+[port+[0,9,76]])
        def ray(p,d,l):return tr.ray_cast(Vector(p),Vector(d),l)[0]
        points=[]
        for a,u in zip(path,path[1:]):points.extend(np.linspace(a,u,ceil(np.linalg.norm(A(a)-u)/.5),endpoint=False))
        points.append(A(path[-1],float));errors=[];step=0;prev=None
        for i,p in enumerate(points):
            hit=ray(p+[0,.67,0],(0,-1,0),1.32)
            if hit is None or abs(hit.y-p[1])>.35:errors.append(('floor',p.round(2),hit and round(hit.y,3)));continue
            q=A([p[0],hit.y,p[2]])
            if prev is not None:
                d=q-prev;dy=abs(d[1]);d[1]=0;step=max(step,dy)
                if dy>.35:errors.append(('step',q.round(2),dy))
                for h in (.47,1.2,1.77):
                    if ray(prev+[0,h,0],d,np.linalg.norm(d)+.002) is not None:errors.append(('forward',prev.round(2),h))
            if ray(q+[0,.1,0],(0,1,0),3.898) is not None:errors.append(('headroom',q.round(2)))
            if visual:
                for offset in ([0,-1.42,1.42] if '--wide' in args else [0]):
                    d=A(points[min(i+1,len(points)-1)])-points[max(i-1,0)]
                    r=np.cross(d,[0,1,0]);r/=np.linalg.norm(r)+1e-6
                    a=q+r*offset
                    if offset and not ray(a+[0,.53,0],(0,-1,0),1.05):edges.append(a.round(1))
                    z=visual.ray_cast(Vector(a+[0,.37,0]),Vector((0,1,0)),3.62)[0]
                    if z is not None:clips.append((a.round(1).tolist(),round(z.y-a[1],1).item()))
            prev=q
        if clips:
            print('mesh',key,len(clips),clips[::max(1,len(clips)//15)])
            if '--wide' not in args:fail+=len(clips)
        if edges:print('edges',key,len(edges),edges[:3])
        line=f'{key} | {len(points)} samples | max step {step:.3f} m | {len(errors)} faults'
        print(line,errors[:3],flush=True);summary.append(line);fail+=len(errors)
    from collections import Counter
    expected=dict(guard=15,shoot=5,big=3,hound=4,cens=3,rest=2,chest=7,read=6,lever_gate=1,lever_lift=1,boss=1,prize=1,fire=1,vantage=1,approach=1)
    placed=Counter(k.split('#')[0] for n,m in locs for k in m if not k.startswith('warm') and 'x' not in k)
    assert placed==expected,(placed,expected)
    assert all(sum(k.startswith('warm') for k in m)<=6 for n,m in locs)
    print('RAY WALK',fail,'faults / marks',dict(placed),flush=True)
    for n,m in locs:
        for key,p in m.items():
            if key.startswith('warm') or 'x' in key:continue
            ray=base.ray_cast
            if not ray(Vector(A(p)+[0,.3,0]),Vector((0,-1,0)),.35)[0]:print('mark floor',n,key,p)
            for i in range(24):
                if ray(Vector(A(p)+[0,.6,0]),Vector(pt(i*15,1)),1.49)[0] is not None:
                    print('mark clearance',n,key,p);break
    if not draft:notes(stats,locs,rts,summary)
    if not draft:assert fail==0



def wash(mesh):
    from kit import L as layers
    for d in mesh['s']:
        if d['u2'][0,0,1]>0:continue
        x,y,z=d['p'].transpose(2,0,1)
        a=np.sin(.3*x+.44*z+.021*y)+np.sin(.64*x-.32*z+.078*y)
        damp=np.clip(1-(y+np.sin(x*.3)*3+np.cos(.24*z)*4)/31,0,1)
        f=.65+.109*a+.063*np.cos(.65*y+.09*x)-.22*damp
        if int(d['u2'][0,0,0]) in (layers[M],layers[G],layers[F]):f=.93+.13*a
        d['c'][...,:3]*=f[...,None]*(1+damp[...,None]*A([-.15,.01,.1]))
def inlay(x,y,z,r):
    with at((x,y+.009,z),(90,0,0)):
        for a,t,c in [(1,.041,bronze),(.93,.017,ore),(.46,.028,bronze)]:
            loop(0,0,0,r*a,r*a,r*t,.016,c,M,36)
        for i in range(16):
            with at(r=(0,0,i*22.5),k=(r,r,1)):
                poly([(-.067,.56),(0,.44),(.067,.56),(0,.88 if i%2==0 else .69)],0,.015,dust if i%2 else green,L)
def finish(fn):
    patrol(fn)
    if fn==gate:
        for s in pm:
            for h in (1,4,7):
                for j in range(6):
                    slab(s*3.49,h,73.65+j*3.32,.17,.24,3.25,ash,L)
            for j in range(12):
                z=j*4.6+94
                chips(3.32*s,z,.41,2.1,8,.28)
            for j in range(4):
                x=s*(5.24+3.64*j)
                slab(x,0,92.1,1.44,9,1.52,ash,S)
                slab(x,0,92,2.21,1.36,2.3,lime,L)
                slit(x,3,92.86,.48,4.75)
            for u in (1,8.9):
                slab(12*s,u,92.27,16,.52,1.3,dust,L)
        for h in (17,21):slab(0,h,92,10,.52,.92,ash,L)
        for j in range(-2,3):slit(j*2,21.65,92.07,.53,2.97)
        inlay(0,0,99,3.3)
    elif fn==ward:
        for s in pm:
            for z in range(-5,70,6):
                if s==1 and abs(z-30)<6:continue
                chips(58.5*s,z,1.26,3,16,.78)
                for i in range(4):
                    slab(s*60,.2+1.56*i,z,1,1.54,5.97,vary(ash),S)
                if z%12==7:
                    with yaw(-90*s,(s*59,0,z)):rag(0,17,0,2.85,12,blue if z%24==7 else wine)
        for x,z in [(-26,14),(24,32)]:
            for s in pm:
                for i in range(4):
                    slab(x-4.5+3*i,.99*s+2,z+s*2,2.97,.44,.47,ash,L)
            for j in (-5,-3,3,5):
                slab(x+j,0,z,1.22,4.22,4.62,vary(ash),L)
            chips(x,z-2.8,5,.77,28,.44)
        for x,z in [(45,42),(-26,59),(1,36)]:inlay(x,0,z,5)
        for s in pm:
            for j in range(3):
                slab(42+s*6,.5+j*2,19.1,7.8,.27,.57,ash,L)
            for x in (42+s*3.5,42+s*8.5):slit(x,2,19.37,.87,4.3)
        for j in range(8):
            x=rng.uniform(-49,48);z=rng.uniform(5,66)
            chips(x,z,4,3,19,.26,ash)
    elif fn==rise:
        for x in (-47,-36,-13,-1,11,21,41):
            for s in pm:
                slab(x+s*2.88,0,-9.58,.53,12,.81,lime,L)
            lancet(x,11.6,-9.48,2.88,4,.77,.85,lime,L)
            chips(x,-5.56,3,.94,22,.51,slate)
        for x in (-29,-19):
            for j in range(8):
                z=-16-2.64*j
                slab(x,0,z,.22,16,2.61,vary(dust),S)
                slab(x,11,z,.39,.57,2.64,ash,L)
                if j%3==0:slit(x,11,-9.18,.49,5)
        for s in pm:
            for j in range(6):
                x=s*(2.9+j*.61);y=31.2+.84*j;z=-31.74-.26*j
                rod((x,y,z),(x,y,z+1.01),.21,ore,M,.11,8)
            for j in range(9):
                x=s*(3+j*1.64);chips(x,-42,.96,1,7,.32,y=16)
        for x in (-33,31):inlay(x,16,-25,4)
        for i in range(6):
            x=-44+15*i
            if abs(x+24)<7 or abs(x-30)<6:continue
            with yaw(180,(x,16,-12.67)):slit(0,2,0,2,7)
    elif fn==hall:
        inlay(0,16,-75,10)
        for s in pm:
            for j in range(13):
                slab(12*s,16.01,-54-3.6*j,.44,.019,3.48,bronze,M)
                slab(12.59*s,16.01,-54-3.6*j,.1,.02,3.48,ore,M)
            for x in (10,15):
                slab(x*s,16,-102.53,.92,31,.83,ash,L)
                slab(x*s,16,-52.14,1.32,11,.89,ash,L)
            for h in (17,22,26,44,47):
                slab(11.74*s,h,-102.31,16.5,.43,.84,lime,L)
            rag(9*s,42,-101.6,3.84,18)
            rag(14*s,39,-52.89,4.28,18,blue)
        loop(0,36,-102.1,5.3,5.3,.42,.58,ore,M,24)
        for i in range(16):
            with at((0,36,-102.13),(0,0,i*22.5)):
                poly([(-.64,5.15),(.64,5.15),(0,7.81)],0,.47,bronze,M)
                poly([(-.43,4.94),(.43,4.94),(0,1.7)],0,.52,green,M)
        for z in (-49.68,-52.44):
            loop(0,37,z,8.32,8.32,.43,.58,ash,L,32)
    elif fn==tower:
        for i in range(0,210,2):
            f=i/210
            with yaw(255-420*f):
                slab(0,41+47*f+.12,radius(f),.15,.11,3.54,dust,L)
                if i%6==0:
                    slab(0,41+47*f-.7,radius(f)+1.74,.95,.64,.53,stone,L)
        for j in range(12):
            with yaw(30*j+15):
                if j==6:continue
                for y in (88.6,90,99,101):
                    band(0,y,7.98,.89,.21,ore,10,M)
                if j%2==0:rag(0,101,8,2,7,blue)
        inlay(0,88,0,6.89)




def distant():
    # Match the stone envelopes and roof lines. Preserve voids in the crown.
    def mass(x,z,w,d,h,c=stone,y=-35):
        slab(x,y,z,w,h-y,d,c,S)
    def window(x,y,z,w,h):
        b.poly([(x-w,y,z),(x+w,y,z),(x+w,y+h*.8,z),(x,y+h,z),(x-w,y+h*.8,z)],[(0,1,2,3,4)],K,coal,orient=False)
    mass(0,31,120,82,0,dust)
    mass(0,-31,100,38,16,ash)
    mass(0,-77,40,54,16,ash)
    mass(0,163,16,26,0);mass(0,121,9,58,0,dust,-2)
    for j in range(5):mass(0,92+14.5*j,10,3,0)
    for s in pm:
        mass(s*40.25,74.5,39.5,5,22)
        mass(s*51.5,-30,3,40,30)
        for x in (11.7,17.8):pin(s*x,51,-50,1.38,7)
        mass(s*35,-51.5,30,3,30)
        for j in range(12):mass(s*(21.3+j*3.2),74.5,1.67,4.6,23.7,ash,21.9)
        mass(s*12,82,17,20,10)
        for j in range(6):window(s*(21+6*j),15,77.1,.53,3.8)
    for x,z,h in [(-62.5,31,82),(62.5,8.5,37),(62.5,52.5,39)]:
        mass(x,z,5,h,22)
        with yaw(90 if x>0 else -90,(x,0,z)):
            for j in range(int(h//3)):
                mass(3*j-h/2+1.5,0,1.72,4,23.72,ash,21.9)
                if j%2:window(3*j-h/2+1.5,14,2.61,.64,4.3)
    for x,z,r,h in [(-12,82,8.5,46),(12,82,8.5,46),(-9,118,4.8,17),(9,118,4.8,13),(60,73,8,40),(-60,-8,7,33)]:
        with at((x,0,z)):
            sculpt([(0,-35,0,r*1.2),(0,3,0,r),(0,h-4,0,r),(0,h-2,0,r+1.1),(0,h-1.8,0,r+1.1)],stone,S,16,phase=pi/16)
            for i in range(16):
                with yaw(i*22.5):
                    mass(0,r,r*.29,1.6,h,ash,h-2)
                    for y in range(5,h-5,10):window(0,y,r*.99,.67,4)
            if z==82:
                for a in [-38,0,38]:
                    with yaw(a):mass(0,9.27,2.7,.2,36,wine if a==0 else blue,23)
    mass(0,82,14,20,26,stone,10);mass(0,76,7,.5,10,coal,0)
    for i in range(7):mass(i*1.92-5.76,90,1.27,3,28,ash,26)
    mass(-68,74,2,14,47);mass(-62,80,14,2,41)
    mass(-2+(-62),81.56,3,.2,38,wine,26)
    for x in (-67,-64,-61):
        for y in range(1,40,8):window(x,y,81.16,.76,5)
    for i in range(5):mass(-63,75,12,11,i*8+.62,dust,i*8)
    spire(-60,31,-8,5,21)
    for a,u,z,w in [(12.75,16.5,118,3),(19.5,3,108,17),(47.5,53,100.5,3),(72.5,3,63.75,70.5),(68,6,30,3)]:mass(a,z,u,w,0,slate)
    with at((-12,-20,132),(0,-5,-13)):mass(0,0,7,7,21,iron,0)
    for a,w in [(-44.5,31),(3.5,45),(47,26)]:mass(a,-11,w,2,26)
    for x in [-54,-42,-30,-18,-7,5,16,25,35,47,57]:
        mass(x,-9,2.67,4,26,dust,0);spire(x,25,-9,1.52,6)
    mass(30,-9,8,8,30,slate,0)
    for s in pm:
        for t in pm:mass(30+s*3.5,-9+t*3.5,1.4,1.4,38,oak,30)
    mass(0,-36,12,10,38,ash,16)
    for s in pm:
        mass(s*5.5,-35,6,6,40,ash,32)
        mass(s*6,-28,4,8,28,ash,26)
    mass(44,-31,12,34,30,ash,26)
    mass(-31,43,23,12,5,soot,0);mass(25,56,18,12,6,iron,0);mass(28,59,3,3,14.5,dust,0)
    mass(42,0,20,2,12,stone,0);mass(42,18,20,2,7,stone,0)
    for x in (32,52):
        mass(x,9,1,18,2.5)
        for z in (1,9,17):mass(x,z,1.6,1.6,11,stone,0)
    mass(0,-51,40,2,50,ash,16)
    poly([(-20,50),(0,60),(20,50)],-51,2,lime)
    rod((0,37,-50),(0,37,-49.66),7.44,coal,K,n=14)
    loop(0,37,-49.36,7.8,7.8,.61,.61,pale,L,16)
    window(0,16,-49.87,3.5,11)
    mass(0,-103,40,2,49,stone,16)
    for s in pm:
        spire(s*16,47,-51,3,16)
        mass(s*19.5,-77,2,50,41,dust,16)
        for z in range(-99,-50,8):
            mass(21*s,z,3,2,45,stone,16)
            beam((22*s,43,z),(27*s,16,z),2.3,2.5,dust)
            pin(21*s,44,z,1.38,6)
        for z,d in [(-60,16),(-92,16)]:
            poly([(0,51.7),(s*13,45),(s*17.4,35),(0,35)],z,d,slate,S)
    with at((0,0,-119)):
        sculpt([(0,-35,0,16),(0,41,0,15)],stone,S,24)
        sculpt([(0,41,0,6),(0,88,0,4.7)],soot,K,10)
        for j in range(24):
            with yaw(j*15):
                if j%2==0:
                    mass(0,14.8,2,2.4,40,dust)
                    window(0,21,16.08,.73,9)
                h=55+5*sin(j*7) if 5<=j<=10 else 88
                with at((0,41,11.92),(-4.44,0,0)):
                    slab(0,0,-1.27,3.25,h-41,2.74,stone)
                    for y in range(3,int(h-46),11):window(0,y,.23,.6,6)
        for h,r in [(122,4.95),(127,4.8),(141,2.5),(148,1.99),(155,1.36)]:rod((0,h,0),(0,h+.9,0),r,bronze,M,n=10)
        for i in range(42):
            f=i/42;r=radius(f)
            with yaw(250-f*420):
                beam((r*.09,47*f+40.78,r),(-r*.09,47*(f+1/42)+40.78,r),3.54,1.18,ash)
        band(0,85,0,8.44,3,ash,12)
        for i in range(12):
            with yaw(i*30+15):
                beam((0,86,7.6),(0,105,8.6),1.3,1.38,lime)
                beam((0,105,8.6),(0,121,0),1.44,1.33,lime)
                beam((0,85,7.17),(0,104,11.06),.91,.94,dust)
                pin(0,103,10.86,1.14,11 if i%2 else 16,green,M)
        with at((0,102,0),(90,0,0)):loop(0,0,0,9.5,9.5,.8,2.5,bronze,M,12)
        sculpt([(0,116,0,5.6),(0,127,0,4.8),(0,143,0,2.21),(0,165,0,.05)],green,M,12)
        for i in range(8):
            with yaw(45*i):pin(0,126,4.5,.87,10,lime)



def plaque(x,y,z,ang):
    with yaw(ang,(x,y,z)):
        slab(0,0,0,1.38,.27,.82,dust,L)
        with at((0,.33,0),(-47,0,0)):
            box((0,0,0),(1.22,.96,.15),green,M)
            with b.detail():
                for i in (-1,0,1):
                    for j in range(3):
                        with at((i*.27,.23-j*.22,.084),(0,0,(-1)**(i+j)*28)):
                            slab(0,-.083,0,.035,.17,.025,ore,M)
                            slab(0,.014,0,.135,.032,.025,ore,M)
def patrol(fn):
    if fn==gate:
        plaque(-3.36,0,96.48,0)
        for s in pm:
            slab(0,13,76+s*.72,8,.23,.25,iron,M)
            for i in range(-2,3):slab(i*1.9,12,76+s*.72,.23,1.32,.24,bronze,M)
            for j in range(5):
                z=98+j*12
                for h in (.3,.77):
                    if j in (0,2,4):slab(4.16*s,h,z,1.05,.25,1.17,ash,L)
        for j in range(7):
            with at((-6.8,-.65,129.62+j*.8),(rng.uniform(-23,18),0,14)):
                slab(-.04,0,0,.38,rng.uniform(.6,3.98),.47,soot,W)
        for x in (-10,10):
            for i in range(4):
                with yaw(-20+i*12,(x,0,82)):
                    slab(0,38,8.46,.79,4,1.1,ash,L)
                    slab(0,41.5,8.51,1.22,.52,1.6,lime,L)
    elif fn==ward:
        plaque(42,0,2.9,0);plaque(8,0,23.34,0)
        with at((-62,0,74)):
            for j in range(5):
                y=j*8
                for i in range(4):
                    x=-4+i*2.38
                    slab(x,y,5,.54,8,.62,iron,W)
                    if i==3:beam((x,y+1,5),(x-3,y+7,5),.42,.46,oak,W)
                slab(-1,y,5,12,.55,1.3,ash,S)
                for i in range(3):
                    slit(i*3-4,y+1.6,7.08,.71,4.68)
                chips(-2,-2,4,2,12,.85,y=y+.62)
            for j in range(5):slab(-6,37,j*2.5-6,2.35,rng.uniform(5,12),2.4,vary(ash))
            for j in range(3):slab(-4+j*3.5,38,6,2.8,rng.uniform(1,5),2,dust)
            rag(-2,38,7.5,3,14)
        for x,z in [(-43,51),(24,44),(16,10),(34,35)]:
            with yaw(rng.uniform(-55,55),(x,0,z)):
                for j in range(5):
                    beam((j*.6,0,.5),(j*.6+.44,rng.uniform(.45,1.79),-.46),.28,.27,soot,W)
                beam((-.3,.32,0),(3,.51,0),.27,.31,oak,W)
                chips(1,0,2,1.3,23,.34,slate)
        for s in pm:
            for j in range(12):
                x=s*(22+3*j)
                slab(x,1.3,77.45,2.98,2,1.21,vary(slate),K)
                slab(x,3.3,77.35,2.97,.38,1.69,lime,L)
            for j in range(4):
                x=s*(24+j*9)
                with yaw(180,(x,0,71.43)):slit(0,4,0,1.31,5.32)
    elif fn==rise:
        for s in pm:
            for z in (-18,-22,-32):
                with yaw(90*s,(-24+4.87*s,0,z)):
                    slab(0,0,0,1.21,16,.48,ash,L)
                    slab(0,15.4,0,1.84,.56,.87,pale,L)
            for i in range(3):
                with at((s*(1.25+1.56*i),16,-21.97),(0,-s*7,0)):
                    slab(0,0,0,.43,.13,1.27,iron,M)
                    slab(0,.14,-.3,.92,.09,.15,ore,M)
            for x in (17,35):
                chips(x*s,-13,2.5,.82,27,.51,y=16)
        for j in range(14):
            x=-24+rng.uniform(-4,4);z=rng.uniform(-21.78,-18.2)
            with at((x,8,z),(0,rng.uniform(-45,45),0)):
                slab(0,0,0,.51,.018,.21,bronze,M)
        plaque(0,16,-27,0)
        for j in range(3):
            for x in (-32,-5,15):
                rag(x+j*1.3,25,-8.35,1.27,7.6,blue if j==1 else wine)
    elif fn==hall:
        plaque(-9,16,-98,90)
        for s in pm:
            for j in range(6):
                z=-56-j*8
                with yaw(-s*90,(s*17.48,16,z)):
                    for a in pm:
                        rod((a*2,0,.28),(a*2,5.7,.28),.105,bronze,M,n=6)
                        pin(a*2,5.7,.28,.26,1.1,ore,M)
            for i in range(5):
                h=15.95+.08*sin(i*2.1)
                with at((s*(15.35+.38*cos(i)),h,-67-i*2),(5+11*i,6+i*15,-18*s)):
                    slab(0,0,0,1.84,1.46,1.48,vary(slate),R,False,.76)
            for j in range(6):
                with at((s*(1.21+.12*j),18.4+.04*j,-97.077),(0,0,0)):
                    rod((0,0,0),(0,0,.133),.079,ore,M,n=6)
        for s in pm:
            with yaw(0,(1.79*s,17.25,-96.86)):
                for i in range(4):
                    slab(0,.24+i*.59,0,.65,.17,.32,ore,M)
                    for j in pm:rod((.23*j,.32+i*.59,0),(.23*j,.32+i*.59,.21),.064,gold,M,n=6)
    elif fn==tower:
        plaque(6.23,88,0,-90)
        for i in range(17):
            with yaw(i*137):
                rod((-.85,88.11+i*.013,-.51),(.98,88.23+i*.013,.24),.16,vary(soot),W,.13,6)
        for j in range(12):
            with yaw(30*j+15):
                if j not in (5,6):
                    for s in pm:
                        beam((s*.21,88.2,8),(s*.27,93,8),.14,.24,green,M)
                        pin(s*.27,93,8,.21,1.41,ore,M)
        for i in range(5,11):
            with yaw(i*15):
                y=55+5*sin(i*7)
                for j in range(5):
                    with at((rng.uniform(-1,1),y-.5,9),(rng.uniform(-14,14),18,13)):
                        slab(0,0,0,1.14,rng.uniform(.8,4.55),1.32,slate,K)
        for j in range(10):
            with yaw(j*36):
                slab(0,25,5.37,1.17,17,1.48,vary(ash),L)
                rag(0,39,6.02,1.76,11,wine if j%3==0 else blue)





def notes(stats,locs,rts,summary):
    def fmt(v):return ('%.3f'%v).rstrip('0').rstrip('.') or '0'
    def point(p):return '('+','.join(map(fmt,p))+')'
    lines=['# The Hollow Keep  /  placement sheet',
    'Metres, XYZ with Y up. South is +Z. Place all five sections at (0,0,0). Swap them together for ck_far. Bounds include buried stone to -35 m. Each collision box uses twelve additional triangles.',
    '', '|Model|Size X x Y x Z|Mesh + detail|Far|Boxes|Placement and motion|','|---|---|---:|---:|---:|---|']
    use={
    'gate':'Ditch, approach and winch','ward':'Lower court and west walk','rise':'Retaining wall, shaft and upper court','hall':'Great hall and throne','tower':'Crown and beacon','far':'1-30 km, same origin',
    'port':'(0,0,76) slide +Y 9 m at 2 m/s','lift':'(30,0,-9) slide Y 0-16 at 3 m/s',
    'door':'(-3.5,16,-51) mirror X at +3.5. Swing inward about Y by +/-90 deg at 55 deg/s',
    'lever':'Lever marks. Rotate handle joint -46 deg around X at 120 deg/s. Pivot (0,.41,0)',
    'lamp':'Rest marks. Local warm (-.55,1.42,0)','chest':'Chest marks. Exchange on use','chest_open':'Same foot as shut coffer'}
    for n,sz,nm,dt,fr,co in stats:
        lines.append('|ck_'+n+'|'+' x '.join(f'{s:.2f}' for s in sz)+f'|{nm:,} + {dt:,}|{fr:,}|{co}|'+use[n]+'|')
    lines+=['','Motion rates are suggested. Drive the pieces from gameplay. Start the lift at grade and call it from above once unlocked. Stair collision uses overlapping ramp boxes.',
    '', '## Walk in order',
    'Retrace the gallery after releasing the port. The lift joins the two courts independently. For the helical runs take consecutive indices in degrees. P(a,r,y) = (r sin a,y,-119+r cos a).']
    for k,pts in rts.items():
        if k=='Inner turn':v='From (0,16,-109.3) to P(15+2i,9.7,16+25i/120), i = 0..120'
        elif k=='Outer turn':v='From P(255,9.7,41) to P(255,13.75,41), then P(255-2i,13.75-3.65i/210,41+47i/210), i = 1..210'
        else:v=' '.join(point(p) for p in pts)
        lines.append('- **'+k+'** '+v)
    lines+=['','## Marks in export order',
    'All points use XYZ. Warm and flame points are above the paving. Local lamp light is in the table.']
    for n,m in locs:
        grouped={}
        for key,p in m.items():grouped.setdefault(key.split('#')[0],[]).append(point(p))
        lines.append('- **ck_'+n+'** '+' / '.join(chr(96)+k+chr(96)+' '+' '.join(ps) for k,ps in grouped.items()))
    lines+=['','## After the surrender',
    '- **Ditch and winch.** The besiegers lowered their bridge as the timber frame rolled against the causeway. The chain drum still holds the gate the guards locked behind them.',
    '- **Lower ward.** They fired the stalls with the tack still up. The blades stood unhafted when the smith fled. In the chapel the last congregation piled benches inside the door. A siege chain disappears into the well. The gibbets are empty and the engine has been turned on the keep.',
    '- **Stair and parade.** The bronze mourners cover their eyes. The companies laid down their helmets before the king. His palms survived the blow that took his head. The lift guard left the gear engaged.',
    '- **Hall.** The roof came through during the feast. The tables were heaved to the walls. One harness is gone. The throne keeps the hinges and knockers of the cities whose rulers surrendered.',
    '- **Crown.** The watch climbed past its old colours to find the outer wall torn away. The last beacon was stacked and ready. Nobody struck the spark.',
    '', '## Verification',
    'Run tools/keep.py in Blender background mode. Use --verify --inspect to read the saved GLBs or --verify --pictures for assembled views. Down rays and forward knee, chest and head rays at intervals of at most 0.5 m, plus overhead clearance to 4 m. Lift endpoints and raised port tested separately. See pictures/walk.txt for each run. This geometric check excludes game controller and terrain behaviour. Broken parapets leave exposed drops. The distant model simplifies masonry and small breaks. Blender previews show vertex colours and baked shade without the game texture array.']
    with open(os.path.join(H,'..','NOTES.md'),'w',encoding='utf-8') as fp:fp.write('\n'.join(lines)+'\n')
    with open(os.path.join(out,'walk.txt'),'w') as fp:fp.write('\n'.join(summary)+'\n')
if __name__=='__main__':main()

