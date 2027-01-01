"""Halls at the seven seats. Blender -b --factory-startup -P halls2.py
After -- give any subset of the country names, --stats, --review=1/2/3 or --pictures.
"""
import os, sys, math
from math import pi, sin, cos, atan2, hypot, tan, radians, degrees
from contextlib import nullcontext
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
import numpy as np
import kit
from kit import B, hexc, norm
# Explicit bevels and hewn profiles. Keep the room datums and collider corners exact.
kit.CRISP=False
S=(-1,1)
plans={ # wall centre, top of old wall, number of faces, outer light depth
 'down':(10.6,9.9,4,.24),'north':(9.7,9.64,4,.24),'lamp':(9,9.45,8,-1.11),
 'sand':(10.5,12,4,.24),'glow':(8.62,10.6,8,-1.49),'kiln':(10.7,11.04,4,.24),
 'steppe':(9.45,10.63,8,-.66)}
oak='boards','4b3930'
tar='planks','30292a'
cut='boards','826044'
cedar='boards','79513b'
iron='brushed','38353a'
edge='brushed','70655a'
bronze='brushed','ac8051'
stone='ashlar','736e65'
dark='crag','494643'
lime='plaster','bbab8e'
roof='slates','434651'
moss='lightmoss','61623a'
black='paint','160f11'
amber='paint','efaa60'
rope='leather','987751'
rust='brushed','78402a'
snow='snow','c6ccd1'
peat='peat','443a2f'
bark='palebark','584437'
clay='lightearth','b07a55'
basalt='basalt','47444a'
felt='fabric','a69479'
hide='leather','704631'
live='paint','bdde92'
def tint(m,k):
    return m[0],hexc(m[1])*k
def vary(m,spread=.25):return tint(m,U(1-spread,1+spread))
def box(x,y,z,w,h,d,m,be=0,emit=0):
    if be and not far and max(w,h,d)>min(w,h,d)*3.5:
        # Plane the long corners, keep the ends square where the joint bears.
        k=int(np.argmax([w,h,d]));a,t,c=np.roll([w,h,d],1-k)*.5
        v=min(be,a*.56,c*.56)
        f=[(-a,-c+v),(-a+v,-c),(a-v,-c),(a,-c+v),(a,c-v),(a-v,c),(-a+v,c),(-a,c-v)]
        V=np.roll([(i,j,l) for j in (-t,t) for i,l in f],k-1,axis=1)+[x,y,z]
        b.poly(V,[tuple(range(8)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],*m)
    else:b.box((x,y,z),(w,h,d),*m,0 if far else be,emit=emit)
def col(x,y,z,w,h,d):
    if not far:b.colbox((x,y,z),(w,h,d))
def beam(p,q,w,m=oak,d=None,be=0):
    dx,dy,dz=np.subtract(q,p)
    with b.at(np.add(p,q)/2,(degrees(atan2(hypot(dx,dz),dy)),degrees(atan2(dx,dz)),0)):
        box(0,0,0,w,math.dist(p,q),d or w,m,be)
def rod(p,q,r,m=iron,end=None,n=8,cap=True):
    b.cyl(p,q,r,end,*m,n,True,cap=cap)
def line(points,r,m,n=8,cap=True):
    b.loft([(p,t,t) for p,t in zip(points,r if isinstance(r,list) else [r]*len(points))],*m,n,cap=cap)
def turn(prof,m,n=24,cap=True,e=0):
    b.lathe(prof,*m,n,cap=cap,emit=e)
def flat(p,m,e=0):
    b.tri([[p[0],a,c] for a,c in zip(p[1:],p[2:])],None,None,*m,emit=e)
def panel(x,y,z,w,h,m,e=0):
    flat([(x+w*i/2,y+h*j/2,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],m,e)
def band(p,q,w,m):
    x,y,z=np.subtract(q,p)
    v=np.array([-y,x,0])*w/2/hypot(x,y)
    flat([p-v,q-v,q+v,p+v],m)
def taper(y,h,w,d,u,v,m):
    V=[(x*a,t,z*c) for t,a,c in [(y,w,d),(y+h,u,v)] for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    b.poly(V,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],*m)
def ring(r,w,y,h,m,n=32):
    # horizontal rolled collar, closed cross section
    turn([(r-w,y),(r-.06,y),(r,y+.055),(r,y+h-.05),(r-.06,y+h),(r-w,y+h)],m,n,False)
def block(x,y,z,w,h,d,m,wear=.14):
    # A chipped masonry face with sloped reveal, bedded into wall.
    a=w*.5;c=h*.5
    u,v,t,k=U(.32,1.6,4)*min(wear,h*.26,w*.19)
    f=[(-a,-c+u),(-a+u,-c),(a-v,-c),(a,-c+v),(a,c-t),(a-t,c),(-a+k,c),(-a,c-k)]
    P=np.array([(x+i,y+j,z+d*.5) for i,j in f])
    R=np.array([(x+i*(1+.035/a),y+j*(1+.026/c),z-d*.5) for i,j in f])
    T=[[P[0],P[i],P[i+1]] for i in range(1,7)]
    for i in range(8):T.extend([[P[i-1],R[i-1],R[i]],[P[i-1],R[i],P[i]]])
    b.tri(T,None,None,*m)
def course(x1,x2,y,z,h,m,span=1.75,d=.32):
    a=x1
    while x2-a>.25:
        w=U(.62,1.37)*span
        if x2-a-w<.65*span:w=x2-a
        block(a+w/2,y+U(-.024,.024),z+U(-.06,.05),w-.07,h-U(.035,.095),d,vary(m,.34))
        a+=w
def rivet(x,y,z,r=.085):
    rod((x,y,z-.045),(x,y,z+.063),r,edge,r*.74,6)
def crack(x,y,z,h,m=dark):
    p=np.array([x,y,z])
    for i in range(6):
        q=p+[U(-.16,.16)*h,-h/6,0]
        band(p,q,.03*h*(1-i*.15),m)
        if i==2:band(p,p+[.22*h,-.18*h,0],.014*h,m)
        p=q
def rag(x,y,z,w,h,m,fold=.12,n=8):
    # Heavy cloth hem, irregular tears, both faces.
    with b.at((x,y,z)):
        for i in range(n):
            a=w*(i/n-.5);c=a+w/n
            j=h*U(.79,1)
            p=[(a,0),(c,0),(c,-j),(a+w/n*.52,-j*U(.88,1.09)),(a,-j*.94)]
            b.extr(p,.072,*vary(m,.19))
            if i%3==1:beam((a,0,.02),(a+.02,-j*.91,.04),fold*.65,tint(m,.89),.041)
def lamp(x,y,z,paper=False):
    with b.at((x,y,z)):
        if far:
            panel(0,0,.2,.57,.86,amber,1.1)
            return
        if paper:
            turn([(.23,-.63),(.43,-.43),(.48,0),(.43,.42),(.24,.62)],('fabric','ed9954'),24,True,1.16)
            for i in range(-3,4):
                r=.496-.01*i*i
                turn([(r,i*.14),(r,i*.14+.023)],oak,24,False)
        else:
            turn([(.19,-.47),(.31,-.31),(.3,.34),(.17,.46)],live if style=='glow' else amber,24,True,1.18)
            for i in range(5):
                with b.at(r=(0,i*72,0)):box(0,0,.304,.055,.92,.065,iron)
        for s in S:
            with b.at(k=(1,s,1)):
                t=.53 if paper else .39
                turn([(.38,t),(.41,t+.065),(.27,t+.13),(.12,t+.28)],iron,24)
                turn([(.39,t+.04),(.409,t+.078)],bronze,16,False)
def window(x,y,z,w,h,frame=oak,arch=False):
    # A single upright glass polygon sits well behind the sill and hood
    # Keep the glass plumb even in the settled belfry.
    pitch=degrees(atan2(b.M[1,2],b.M[1,1]))
    with b.at((x,y,z),(pitch,0,0)):
        if far:
            panel(0,0,.105,w,h,amber,.8)
            return
        r=w*.5;t=h*.5
        if arch:
            pts=[(-r,-t),(r,-t),(r,t-r*.92),(.65*r,t-r*.27),(0,t),(-.65*r,t-r*.27),(-r,t-r*.92)]
        else:pts=[(-r,-t),(r,-t),(r,t),(-r,t)]
        box(0,0,-.096,w+.38,h+.36,.446,black)
        flat([(a,c,.134) for a,c in pts],amber,.8)
        for a,c in zip(pts,pts[1:]+pts[:1]):
            beam((*a,.263),(*c,.263),.16,frame,.36)
        box(0,-t-.12,.26,w+.62,.21,.72,frame)
        if w>1.25:box(0,0,.205,.105,h,.165,frame)
        box(0,.11*h,.20,w,.105,.16,frame)
        if style=='sand':
            for a in np.arange(-r+.2,r,.27):box(a,-.14*h,.36,.067,h*.68,.09,cut)
def outline():
    if style=='sand':return [(2.74,0),(2.56,.95),(1.87,1.89),(.92,2.61),(0,3.05)]
    if style in ['north','kiln','steppe','lamp']:return [(2.74,0),(1.86,1.61),(1.07,2.12),(0,2.12)]
    return [(2.74*cos(i*pi/14),2.12*sin(i*pi/14)) for i in range(8)]
def gate():
    spring=4.25 if style=='sand' else 5.18
    m=trim if style in ['north','glow','steppe'] else masonry
    if not far:
        col(0,(H+5.93)/2,0,5.48,H-5.93,.8)
    box(0,(H+7.44)/2,0,5.76,H-7.44,.8,wallmat)
    for s in S:
        with b.at(k=(s,1,1)):
            if far:
                box(3.21,3.12,0,.94,5.39,1.56,m)
                beam((2.89,5,0),(1.1,7.56,0),.84,m,1.55)
            if not far:
                p=outline()
                for i,((a,h),(c,j)) in enumerate(zip(p,p[1:])):
                    # Recess the backing wall clear of the dressed arch soffit.
                    if h+spring<7.299:
                        A,C=1.051*a,1.051*c
                        shape=[(A,spring+h+.09),(A,7.44),(C,7.44),(C,spring+j+.09)]
                        b.extr(shape,.8,*wallmat)
                    f=1.27+U(-.036,.035)
                    b.extr([(a,spring+h),(a*f,spring+h*f),(c*f,spring+j*f),(c,spring+j)],U(1.52,1.76),*vary(m))
                    beam((a*1.08,spring+h*1.08,.875),(c*1.08,spring+j*1.08,.875),.115,edge if style=='kiln' else trim,.146)
                for i in range(5):
                    h=(spring-.6)/5
                    box(3.13,.6+(i+.5)*h,0,.78,h+.006,U(1.51,1.69),vary(m),.055)
                for y in (1.08,spring-.22):
                    box(3.29,y,0,1.04,.42,1.92,trim,.05)
                    for x in [2.94,3.55]:rivet(x,y,.96,.105)
                box(3.39,4.25,1.18,.21,.22,1.81,iron,.036)
                beam((3.39,3.81,.66),(3.39,4.25,1.44),.14,iron)
                rod((3.39,4.32,1.89),(3.39,3.54,1.89),.057)
            lamp(3.39,3.08,1.89,style=='lamp')
    if not far:
        box(0,7.64,0,.86,.97,1.98,m,.088)
        box(0,7.7,1,.56,.61,.13,trim,.04)
        rivet(0,7.7,1.08,.155)

def gallery():
    # Cross frames and a projecting singers' loft, tenoned into the rear wall.
    h=H-3.4
    a=3.85 if N==8 else W-1.05
    z=-D+1.87
    box(0,h,z,2*a,.39,3,trim,.056)
    for x in np.linspace(-a+.2,a-.2,int(a*1.5)+1):
        box(x,h+.7,z+1.38,.155,1.56,.18,cut)
        if abs(x)<a-.9:beam((x,h-.19,z+1.33),(x,h-1.85,z-1.52),.244,trim)
    for y in [.32,1.33]:box(0,h+y,z+1.38,2*a,.18,.27,trim,.03)
    for s in S:
        x=s*3.4
        box(x,4.92,-6.39,.2,.28,4.51,trim)
        beam((x,4.92,-4.45),(x,h,z+1.32),.18,trim)
        rod((x,4.94,-4.45),(x,3.98,-4.45),.058)
        b.mark('warm',(x,3.54,-4.45))
        lamp(x,3.54,-4.45)
        box(s*a*.66,h+1,z+1.47,.21,.17,.43,trim)
        rag(s*a*.66,h+.94,z+1.59,1.66,3.08,cloth)
        box(s*a*.66,h+1,z+1.6,2.03,.13,.18,bronze)
        # Narrow applique in the colours of the local guild
        for u in S:
            band((s*a*.66+.54*u,h+.84,z+1.711),(s*a*.66,h-.28,z+1.711),.097,rope)
        band((s*a*.66,h+.84,z+1.712),(s*a*.66,h-1.42,z+1.712),.13,rope)
    for s in S:box(s*3.6,H-.19,0,.46,.48,2*D-.6,oak)
    for z in [-4.6,0,4.6]:
        span=W-.29 if N==4 else W-.8
        box(0,H-.52,z,2*span,.67,.6,trim,.048)
        for s in S:
            beam((s*(span-3.2),H-.5,z),(s*span,H-3.43,z),.49,trim,.5)



def wear_floor():
    # Replace just the upper face by a continuous tessellation. No rugs or extra
    # floor skins to interfere with furniture placement.
    d=b.k['s'][-1]
    keep=~(np.abs(d['p'][:,:,1]-.6)<1e-5).all(1)
    for k in d:d[k]=d[k][keep]
    r=D+(.58 if N==8 else .5)
    T=[]
    def row(z):
        a=W+.5 if N==4 else min(r,r*2**.5-abs(z))
        return [(x,.6,z) for x in np.linspace(-a,a,13)]
    Z=np.linspace(-r,r,13)
    if N==8:Z[3],Z[9]=-r*tan(pi/8),r*tan(pi/8)
    for z,t in zip(Z,Z[1:]):
        A,C=row(z),row(t)
        for j in range(12):
            T.extend([[A[j],C[j],C[j+1]],[A[j],C[j+1],A[j+1]]])
    x,z=np.array(T)[:,:,0],np.array(T)[:,:,2]
    wear=.76+.71*np.exp(-((x-.47*np.sin(z))**2)/4.8)+.12*np.sin(x*4+z*1.6)
    b.tri(T,None,None,floor[0],hexc(floor[1])*wear[:,:,None])
def hall():
    # Local origin is the centre of the old room, world z = -12.
    if not far:
        for s in S:b.mark('warm',(s*3.39,3.08,D+1.89))
    if N==4:
        box(0,-1.7,0,2*W+1,4.6,2*D+1,floor)
        if not far:wear_floor()
        col(0,-1.7,0,2*W+1,4.6,2*D+1)
        box(0,H+.23,0,2*W+1,.46,2*D+1,trim)
    else:
        for y,t,r,m in [(-4,.6,W+.58,floor),(H,H+.46,W+.46,trim)]:
            b.prism([(r*cos((i+.5)*pi/4)/cos(pi/8),r*sin((i+.5)*pi/4)/cos(pi/8)) for i in range(8)],y,t,*m)
            if y<0 and not far:wear_floor()
        for i in range(4):
            with b.at(r=(0,45*i,0)):col(0,-1.7,0,(W+.58)*.8284,4.6,(W+.58)*2)
    if N==8:
        for i in range(4):
            with b.at(r=(0,45*i,0)):col(0,H+.23,0,(W+.46)*.8284,.46,(W+.46)*2)
    else:col(0,H+.23,0,2*W,.46,2*D)
    t=D+(.58 if N==8 else .5)
    box(0,-1.7,(12+t)/2,8,4.6,12-t,floor)
    col(0,-1.7,(12+t)/2,8,4.6,12-t)
    if far:
        for i in range(3):
            box(0,.1*(i+1),14.33-.93*i,7.7,.2*(i+1),.94,floor)
    if not far:
        for i in range(4):
            y=.15*(i+1)
            box(0,y/2-1,14.45-i*.7,8-.28*i,y+2,.7,vary(floor),.038)
        with b.at((0,.30,13.4),(12.095,0,0)):col(0,-.1,0,7.53,.2,2.88)
        for s in S:
            box(s*3.84,-.08,11.87,.86,2.46,2.06,masonry,.06)
            box(s*3.84,1.18,11.87,1,.26,2.25,trim,.06)
        gallery()
    for i in range(N):
        a=W*tan(pi/8) if N==8 else (D if i%2 else W)
        z=W if i%2 else D
        with b.at(r=(0,i*360/N,0)):
            with b.at((0,0,z)):
                ends=[(-a,-2.74),(2.74,a)] if i==0 else [(-a,a)]
                if i==0:gate()
                for l,r in ends:
                    mid=(l+r)/2
                    reveal=0 if i else .14
                    box(mid+math.copysign(reveal*.5,mid),(H+.6)/2,0,r-l-reveal,H-.6,.8,wallmat)
                    col(mid,(H+.6)/2,0,r-l,H-.6,.8)
                    if far:
                        box(mid,H-.53,.54,r-l,.91,.56,trim)
                        if N==4:
                            for x in [l+.51,r-.51]:box(x,H*.5,.4,.73,H,.76,trim)
                            box(mid+math.copysign(reveal*.5,mid),1.19,.49,r-l-reveal,1.32,.46,masonry)
                        continue
                    if style in ['lamp','down','sand','kiln']:
                        for j in range(3 if style!='lamp' else 7):
                            course(l+(reveal if l>0 else 0),r-(reveal if r<0 else 0),1.06+j*.89,.46,.89,masonry,2.05,.34 if style!='lamp' else 1.05-j*.11)
                    if style=='north':
                        for j in range(13):box(mid+math.copysign(reveal*.5,mid),1+j*.68,.44,r-l-reveal,.68,.38,vary(oak),.102)
                    box(mid,H-.42,.51,r-l,.82,.54,trim,.036)
                    if r-l>2:box(mid+math.copysign(reveal*.5,mid),.96,.53,r-l-reveal,.67,.53,trim,.05)
                if not far:
                    x=a
                    box(x,(H-1)/2,.1,.83,H+1,.99,trim,.067)
                    if N==4:
                        for x in (-4.33,4.33) if not i else (-4.44,4.44):
                            box(x,H*.5,.55,.66,H,.71,trim,.06)
                            for s in S:beam((x,H-2.36,.53),(x+s*1.85,H-.47,.53),.36,trim)
                            box(x,H*.5,-.466,.58,H,.34,trim,.048)
                            for y in [1.58,H-2.44]:
                                box(x,y,.56,.74,.33,.81,iron,.035)
                                rivet(x,y,.98)
                    if i and N==8:
                        box(2.75,H*.5,-.43,.48,H,.34,trim,.05)
                        box(-2.75,H*.5,-.43,.48,H,.34,trim,.05)
                if not i and N==8:continue
                X=[0] if N==8 else [-6.98,6.98]+([0] if i else [])
                for x in X:
                    y=5.22 if style!='lamp' else 5.94
                    w=1.88 if style!='kiln' else 1.37
                    ar=style in ['sand','down','glow']
                    window(x,y,.82 if style=='lamp' else .63 if style=='north' else .414,w,3.29,trim,ar)
                    if not far:
                        with b.at((x,0,-.4),(0,180,0)):window(0,4.08,0,w,3.26,trim,ar)

def bell(y,r,m):
    with b.at((0,y,0),k=r):
        if far:turn([(1,0),(.63,.58),(.55,1.53),(.13,1.72)],m,10)
        else:
            turn([(.64,-.09),(.91,-.05),(1,0),(.985,.12),(.82,.24),(.65,.68),(.58,1.38),(.52,1.54),(.22,1.68),(.19,1.84)],m,32)
            turn([(.08,-.32),(.22,-.19),(.21,.01),(.085,.15),(.09,.69)],iron,24)
            ring(.65,.12,1.22,.15,bronze)
def dial(x,y,z,r):
    with b.at((x,y,z),(90,0,0),r):
        turn([(1.06,-.08),(1.06,.1),(.98,.16)],bronze,12 if far else 40)
        if far:turn([(.91,.152),(.91,.18)],iron,12)
        if not far:
            turn([(.945,.158),(.945,.179)],('brushed','373336'),40)
            ring(.7,.038,.177,.07,bronze,40)
            for i in range(12):
                with b.at(r=(0,30*i,0)):box(0,.207,.804,.049,.057,.185,('gold','d1a362'),.012)
            turn([(.114,.18),(.095,.34)],bronze,24)
        for a,l in [(-48,.58),(18,.81)]:
            with b.at(r=(0,a,0)):box(0,.265,(l-.18)/2,.082,.08,l+.18,('gold','dfb678'),.014)
def gable(w,d,y,h,m,wm,beast=False):
    b.extr([(-w+.43,y-.38),(w-.43,y-.38),(0,y+h-.13)],2*d-.93,*wm)
    for s in S:
        with b.at(k=(s,1,1)):
            # Kicked eave, lower pitch under the main rake
            pts=[(0,y+h),(.76*w,y+.176*h),(w,y)]
            if far:pts=[pts[0],pts[-1]]
            for (a,c),(u,v) in zip(pts,pts[1:]):
                b.extr([(a,c-.2),(u,v-.2),(u,v+.28),(a,c+.28)],2*d,*m)
                if not far:
                    for f in S:
                        beam((a,c+.03,f*d),(u,v+.03,f*d),.44,trim,.49)
                        beam((a,c+.29,f*d),(u,v+.29,f*d),.138,cut,.53)
                        if beast:beam((a,c+.46,f*d),(u,v+.46,f*d),.19,snow,.48,.04)
                    for i in range(int((u-a)*1.2)+1):
                        t=(i+.36)/(int((u-a)*1.2)+1)
                        for f in S:
                            with b.at((a+t*(u-a),c+t*(v-c)+.32,f*(d-.45)),(0,0,degrees(atan2(v-c,u-a)))):
                                box(0,0,0,.79,.15,U(.76,1.15),vary(m))
            if not far:
                box(w-.17,y-.24,0,.5,.58,d*2+.17,trim,.045)
                n=round(d*3.2)
                for i in range(n):
                    with b.at((w-.35,y+.35+.37*h/w,(i+.5)*2*d/n-d),(0,0,-degrees(atan2(.176*h,.24*w)))):
                        box(0,0,0,U(1.05,1.34),.17,2*d/n-.021,vary(m,.38),.018 if i%5==0 else 0)
                if beast:
                    for i in range(8):
                        box(w-.24,y+.41+U(0,.15),d*((i+.5)/4-1),.97,.29,d/4+.18,snow,.089)
    box(0,y+h+.19,0,.73,.72,d*2+.47,trim,.071)
    for f in S:
        with b.at(r=(0,90-90*f,0)):
            box(0,y-.04,d-.39,2*w-.4,.6,.59,trim,.05)
            if not far:
                for j in range(-3,4):
                    ht=h*(.985-abs(j)*.22)
                    box(j*w*.21,y+ht/2,d-.431,.34,ht,.36,trim)
                for s in S:
                    beam((0,y+.22,d-.21),(s*w*.48,y+h*.43,d-.21),.35,trim,.34)
            for s in S:
                window(s*w*.11,y+h*.35,d-.45,min(1.36,w*.133),h*.39,trim)
            if beast:
                with b.at((0,y+h+.14,d-(.59 if f<0 else .16)),k=min(1,w/5+.12)):
                    # Weathered horse-headed ridge finial
                    line([(0,0,-1.24),(0,.09,.14),(0,.71,.82),(0,1.67,.76),(0,2.15,1.02),(0,2.03,1.81)],
                         [.49,.47,.39,.32,.43,.23],oak,5 if far else 24)
                    if not far:
                        for s in S:
                            rod((.19*s,2,.91),(.27*s,2.74,.51),.178,cut,.049,12)
                            rod((.32*s,2.18,1.1),(.44*s,2.18,1.1),.1,bronze,n=12)
                            beam((.27*s,1.87,1.26),(.19*s,1.83,1.8),.118,cut)
                        line([(0,2.42,.86),(0,2.48,1.11),(0,2.23,1.72)],[.19,.25,.1],snow,12)

def down():
    hall()
    box(0,12.53,0,21.63,5.25,21.54,lime,.1)
    for i in range(4):
        with b.at(r=(0,i*90,0)):
            box(0,10.13,10.86,22.5,.87,.85,tar,.047)
            for j in range(-3,4):
                if far and j%2:box(j*3.5,12.7,10.81,.54,5.35,.54,tar)
                if not far:
                    x=j*3.51
                    box(x,12.63,10.78,.45,5.26,.49,tar,.043)
                    beam((x,8.62,10.5),(x,10.07,11.28),.47,oak,.48,.045)
                    if abs(j)==3:beam((x,10.48,10.87),(x-math.copysign(2.96,j),14.56,10.87),.32,tar)
                if j in [-1,0,1,2]:
                    window((j-.5)*3.51,12.54,10.835,1.54,2.83,oak)
            if not far:
                for x in [-8.46,8.47]:
                    crack(x,14.55,10.829,1.84)
                for x in (-8.79,8.57):
                    for j in range(4):
                        box(x,3.65+j*.89,10.82,1.08-.13*j,.81,.52,vary(stone),.06)
            if not far:box(0,14.68,10.81,21.97,.39,.53,tar,.05)
    with b.at(r=(0,90,0)):gable(11.46,11.54,15.01,10.64,roof,lime)
    for x in [-7.65,7.67]:
        with b.at((x,0,7.67)):
            box(0,16.48,0,4.51,3.53,5.87,lime)
            gable(2.59,3.02,18,4.5,roof,lime)
    with b.at((-.64,14.07,5.41),(.81,0,2.16)):
        taper(0,17.89,4.6,4.45,4.21,4.21,stone)
        for i in range(4):
            with b.at(r=(0,90*i,0)):
                if not far:
                    for s in S:
                        box(4.11*s,11,4.17,.61,14,.59,oak,.055)
                        window(1.37*s,9.45,4.339,1.25,3.83,oak,True)
                        for j in range(11):
                            box(s*3.94,5.2+j*1.1,4.31,.97 if j%2 else 1.34,1,.49,vary(stone),.07)
                if not far:
                    box(0,6.62,4.46,9.31,.49,.66,trim,.058)
                    box(0,6.96,4.53,9.45,.22,.79,stone,.037)
                    for x in [-3.87,-1.32,1.18,3.99]:
                        box(x,6.23,4.52,.46,.67,.56,trim,.05)
                    for x in [-2.92,2.62]:
                        crack(x,6.24,4.409,2.77)
                if far:
                    for s in S:
                        box(s*3.97,11.1,4.19,.82,14,.73,stone)
                        window(1.37*s,9.45,4.48,1.3,3.8)
                if i!=2 or not far:dial(0,14.46,4.31,3.12)
                if not far:box(0,17.96,4.37,9.47,.57,.87,oak,.05)
        for x in S:
            for z in S:box(x*3.66,20.06,z*3.66,.88,5.19,.88,tar,.065)
        bell(18.56,2.08,('brushed','776146'))
        box(0,22.52,0,9.37,.92,9.37,oak,.09)
        if not far:
            for i in range(4):
                with b.at(r=(0,90*i,0)):
                    for s in S:
                        beam((3.66*s,19.68,3.67),(1.17*s,22.22,3.67),.5,oak,.44,.04)
                        for j in range(4):box((3.66-j)*s,18.93,4.23,.17,1.3,.16,iron)
                    box(0,19.46,4.25,8.73,.19,.21,oak)
                    box(0,18.48,4.25,9.99,.33,1.86,oak,.044)
        for y,h,a,c in [(22.82,2.24,5.21,3.45),(25,8.84,3.5,1.34),(33.81,3.68,1.44,.22)]:
            taper(y,h,a,a,c,c,roof)
            if not far:
                for x in S:
                    for z in S:beam((a*x,y,a*z),(c*x,y+h,c*z),.22,edge)
        rod((0,36.6,0),(0,39.11,0),.17,bronze,.05,n=8)
        if not far:
            for x in S:
                for z in S:
                    with b.at((3.96*x,22.67,3.96*z)):
                        turn([(.49,0),(.49,1.83),(.65,1.91),(.07,4.19)],roof)
    for s in S:
        with b.at((s*7.68,0,10.64)):
            window(0,16.69,0,1.32,1.94,oak,True)
        if far:box(s*9,21,-6,1.7,7.48,1.84,stone)
        if not far:
            with b.at((s*9,0,-6)):
                box(0,21,0,1.69,7.22,1.79,stone,.11)
                for j in range(3):box(0,24.46+j*.41,0,2.11-j*.14,.32,2.11-j*.14,vary(stone),.054)

def north():
    hall()
    for j,(w,d,y,h) in enumerate([(11.91,10.46,9.6,12.25),(8.79,8.72,17.4,12.98),(6.44,6.26,25.15,12.53),(4.14,4.18,33.53,10.61)]):
        if far:
            for s in S:
                with b.at(r=(0,90-90*s,0)):
                    for t in S:
                        beam((t*w,y,d),(0,y+h,d),.49,snow)
                        box(t*.36*w,y+h*.27,d-.46,.48,.59*h,.56,tar)
        if j:box(0,y-1.42,0,2*w-1.63,3.17,2*d-1.8,oak)
        gable(w,d,y,h,('lightshingle','383339'),oak,True)
        if not far:
            for s in S:
                for x in np.linspace(-w+.87,w-.87,7):
                    box(x,y-.44,s*(d-.62),.37,1.83,.5,tar,.038)
    if not far:
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                for x in [-8.43,-4.41,4.42,8.32]:
                    box(x,7.24,10.33 if j%2 else 10.99,1.4,.23,1.01,oak,.063)
                    b.rock((x,7.4,10.33 if j%2 else 10.99),(.87,.25,.48),*snow,sub=1,smooth=True)
                if j%2==0:
                    for s in S:
                        line([(s*2.52,7.1,11.07),(s*3.45,8.08,11.06),(s*4.22,9.69,11.05)],[.27,.31,.49],oak,12)
                        beam((s*2.11,7.43,11.18),(0,8.42,11.18),.37,cut,.29,.048)
        for s in S:
            for f in S:
                with b.at((s*9.7,0,f*10.36)):
                    turn([(.79,-1.25),(.83,1),(.63,1.77),(.5,9.36),(.6,10)],oak)
                    for y in (1.89,7.74,8.1):ring(.68,.21,y,.26,iron,24)
            rag(5.15*s,8.8,11.31,1.23,5.92,cloth)
            box(5.15*s,8.92,11.18,1.78,.23,.76,cut)
        for x in [-8.2,-4.49,4.48,7.2]:
            b.rock((x,.55,11.25),(1.86,.51,.77),*snow,rough=.09,smooth=True)

def hip(w,d,y,u,v,h):
    # Curved hip roof in courses from tips up to the cap
    for j in range(4):
        with b.at(r=(0,j*90,0)):
            a,c,t,r=(w,d,u,v) if j%2==0 else (d,w,v,u)
            n=2 if far else 8
            def p(f,g,dy=0):
                return (f*(a+g*(t-a)),y+h*(.48*g+.52*g*g)+.97*f**4*(1-g)+dy,c+g*(r-c))
            levels=[0,.58,1] if far else [0,.24,.48,.73,1]
            for i in range(n):
                l=i*2/n-1;rr=(i+1)*2/n-1
                for g,k in zip(levels,levels[1:]):
                    flat([p(l,g),p(rr,g),p(rr,k),p(l,k)],roof if far else vary(roof,.16))
                    flat([p(l,g,-.47),p(l,k,-.47),p(rr,k,-.47),p(rr,g,-.47)],tar)
                flat([p(l,0,-.47),p(rr,0,-.47),p(rr,0),p(l,0)],iron)
            if far:continue
            for g,k in zip(levels,levels[1:]):
                beam(p(1,g,.13),p(1,k,.13),.45,iron,.49)
                for f in np.linspace(-.87,.87,5):beam(p(f,g,.04),p(f,k,.04),.14,edge)
            m=round(2*a/1.33)
            for i in range(m):
                f=(i+.5)*2/m-1
                with b.at(p(f,0,.04),(-0,0,degrees(atan2(3.88*f**3,a)))):
                    box(0,0,-.24,2*a/m-.018,.24,.83,vary(roof,.27))
            rod(p(1,0,-.05),p(1,0,.72),.22,edge,.11,n=12)
    box(0,y+h-.21,0,2*u,.44,2*v,roof)

def lamp_keep():
    hall()
    for i in range(8):
        with b.at(r=(0,45*i,0)):
            if far:
                box(3.61,4.77,9.4,1.64,10.29,1.61,masonry)
            else:
                for j in range(7):
                    block(3.74,1+j*1.24,9.43-j*.045,1.64+U(-.2,.15),1.22,1.74-j*.081,vary(masonry))
                for j in [-1,1]:
                    x=2.86*j
                    if i:
                        beam((x,.6,10.27),(x,8.6,9.56),.7,stone,.84,.08)
                    box(x,9.47,9.37,1.24,1.23,2.59,cedar,.07)
    for k,(w,d,y,u,v,h) in enumerate([(11.63,11.65,12,8.38,8.68,4.32),(11.14,10.64,21.3,7.5,7.26,4.01),(9.76,9.54,30.23,5.64,5.42,4.54),(8.13,7.96,40,2.34,2.5,6.43)]):
        a,c=w-1.91,d-2.01
        start=[9.86,15.75,24.81,34.24][k]
        box(0,(start+y)/2,0,2*a,y-start+1,2*c,('plaster','a89a82') if k else oak)
        if k==0:box(0,9.81,0,19.67,.68,19.67,stone)
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                A,C=(a,c) if j%2==0 else (c,a)
                box(0,y-1.05,C+.16,2*A+.9,.58,.63,tar,.039)
                for x in np.linspace(-A,A,5):
                    if not far:
                        box(x,(start+y)/2,C,.53,y-start+.73,.51,cedar)
                        for i in range(3):
                            box(x,y-1.11+.33*i,C+.49+i*.23,1.9-i*.37,.31,1.27+.31*i,oak if i%2 else cedar)
                        box(x,y-.28,C+1.44,.41,.51,1.02,tar)
                    elif abs(x)>=A-.1:box(x,y-1.6,C,.66,3.8,.66,oak)
                if k:
                    for x in [-A*.719,-A*.25,A*.25,A*.719]:
                        window(x,start+1.91,C+.017,A*.258,2.39,oak)
                    if not far:
                        box(0,start+.24,C+.28,2*A+.79,.42,.83,tar,.046)
                        for x in [-A*.43,A*.43]:box(x,start+1.84,C+.15,.19,3.32,.12,oak)
        hip(w,d,y,u,v,h)
        if far:box(0,start,0,2*a+.6,.63,2*c+.6,tar)
    if not far:
        for j in range(4):
            with b.at(r=(0,j*90,0)):
                for x in [-7.68,-5.31,-2.72,3.42,6.92]:
                    b.rock((x,12.02+.91*(x/11.6)**4,11.43),(.88,.23,.42),*vary(moss),sub=1,smooth=True)
    box(0,46.46,0,5.31,.5,5.55,oak,.08)
    with b.at((0,46.52,0)):
        turn([(1.38,0),(1.52,.65),(.56,1.46),(.31,3.94),(.04,6.34)],iron,8 if far else 24)
        if not far:
            for j in range(4):ring(1.28-.19*j,.98,1.46+j*.61,.27,bronze,24)
    if not far:
        for i in range(8):
            with b.at(r=(0,i*45,0)):
                for j in range(6):
                    x=U(-3.5,3.5)
                    if i==0 and abs(x)<3:continue
                    b.rock((x,1.45,10.12),(U(.39,.92),U(.23,.55),.39),*vary(moss),sub=1,smooth=True)

def dome():
    R=8.24
    n=12 if far else 40
    def p(i,j,off=0):
        a=2*pi*i/n;t=pi*.5*j/10
        return ((R+off)*cos(t)*sin(a),27.55+(11.27+off)*sin(t),(R+off)*cos(t)*cos(a))
    gold=('brushed','bd914e')
    for i in range(n):
        step=2 if far else 1
        for j in range(0,10,step):
            m=gold if (sin(2*pi*i/n*3+j*.38)+cos(i*4*pi/n-j*.91)+.21*j>1.36) else ('brushed','625246')
            q=[p(i,j),p(i+1,j),p(i+1,j+step)]
            if j+step<10:q.append(p(i,j+step))
            flat(q,m if far else vary(m,.26))
        if not far and i%4==0:
            line([p(i,j,.017) for j in range(11)],.09,bronze,8)
        if not far and i in (1,14,25,36):
            for j in range(6):
                x=i+.55*sin(j*3)
                y=i+.55*sin((j+1)*3)
                flat([p(x,j,.105),p(x+.22,j,.105),p(y+.19,j+1,.105),p(y,j+1,.105)],tar)
    turn([(.99,38.69),(.94,39.24),(.39,39.61),(.34,42.21),(.05,44.21)],bronze,8 if far else 24)
    if not far:ring(.74,.52,40.71,.27,edge)
def sand():
    hall()
    taper(12,5.28,10.99,10.92,10.34,10.33,clay)
    box(0,17.3,0,21.02,.5,21.02,cut,.05)
    turn([(8.95,17.42),(8.37,27.58)],('bricks','996746'),12 if far else 40)
    for i in range(12):
        with b.at(r=(0,i*30,0)):
            window(0,23.11,8.71,1.61,4.65,cut,True)
            if not far:
                beam((-2.06,17.48,8.48),(-2.06,27.66,8.04),.68,clay,.91,.063)
                for j in range(3):box(-1.1+1.1*j,26.52,8.55,.35,.39,1.36,oak)
    ring(8.72,.76,27.13,.6,cut,12 if far else 40)
    dome()
    for i in range(4):
        with b.at(r=(0,90*i,0)):
            for s in S:
                x=s*9.35
                with b.at((x,0,10.22)):
                    taper(-1.33,19.54,1.89,1.22,.98,.79,vary(clay))
                    if not far:
                        for j in range(4):
                            block(.05*sin(j),.69+j*1.04,1.12-j*.015,3.59-.12*j,1.03,.42,vary(masonry))
                        for j in range(3):
                            box(-.43+j*.48,9.85,1.005,.23,.67,.14,tar,.025)
                        with b.at((0,0,1.209),(-1.26,0,0)):
                            crack(-.11,8.9,.071,3.27,('lightearth','784b35'))
            if far:
                for x in [-3.7,0,3.7]:window(x,14.12,10.98,1.78,2)
                box(0,11.47,10.89,18,.39,1.52,oak)
            if not far:
                for x in range(-9,10):
                    box(x,11.44,10.89,.28,.31,1.78,vary(oak),.021)
                    box(x,16.96,10.44,.27,.38,1.81,cut)
                for j in range(3):
                    x=U(-6.8,6.8)
                    crack(x,10.93,10.765,U(.82,2.5),('lightearth','744935'))
                for j in [-1,0,1]:window(j*3.7,14.11,10.88,1.78,2.01,cut)
            # Unequal windcatchers with deeply recessed louvered crowns
            with b.at((8.64,0,8.58)):
                y=[27.8,22.42,29.48,21.27][i]
                taper(16.7,y-16.7,2.49,2.39,1.83,1.83,clay)
                box(0,y+2.53,0,3.48,5.19,3.48,tar)
                box(0,y+5.15,0,4.47,.56,4.47,clay,.12)
                for j in range(4):
                    with b.at(r=(0,90*j,0)):
                        for x in [-1.79,0,1.79]:
                            box(x,y+2.51,1.84,.47,5.08,.56,clay if x else cut,.046)
                        if not far:
                            for a in range(7):box(0,y+.41+a*.63,1.88,3.38,.145,.21,cut)
                            box(0,y,1.87,4.39,.57,.64,cut,.05)
    if far:
        for j in range(10):box((j-4.5)*.95,7.98,12.09,.95,.17,3.28,felt)
    if not far:
        for s in S:
            box(s*4.62,7.58,11.78,.22,.24,3.45,cut,.04)
            beam((s*4.62,5.33,10.91),(s*4.62,7.62,13.21),.17,oak)
            for j in range(7):box(s*3.93,1.81+.78*j,10.975,.48,.61,.16,vary(('tile','44435a')),.028)
        for i in range(12):
            x=(i-5.5)*.8
            with b.at((x,8.01+.019*x*x,12.09),(22,0,0)):
                box(0,0,0,.81,.129,3.45,vary(felt))
                box(0,-.12,1.66,.81,U(.37,.87),.12,vary(felt))
        box(0,7.48,13.47,9.78,.19,.2,oak)
        with b.at((-1.64,7.76,13.03),(22,0,0)):
            box(0,0,0,1.41,.22,.95,hide)
        # Archive loft. Slatted cupboards and bundles of vellum behind the rail
        for s in S:
            for j in range(2):
                x=s*(2.47+4.11*j)
                box(x,10.31,-9.43,3.46,2.96,.69,oak,.034)
                for y in [9.16,10.31,11.46]:
                    box(x,y,-9.07,3.68,.17,.69,cut)
                    if y<11:
                        for k in range(6):
                            box(x-1.33+k*.54,y+.48,-8.94,.4,U(.64,.92),.43,vary(felt,.38))

def shelf(x,y,z,r):
    with b.at((x,y,z),(U(-9,9),0,U(-12,12)),(r,r*.52,r*.85)):
        turn([(.23,-.47),(.94,-.18),(1,0),(.89,.086)],('crag','c9af86'),12)
        turn([(.93,.03),(.74,.31),(.25,.42)],('crag','845337'),12)
def trail(kind):
    # Successive bearing surfaces also supply a list of takeoff points for the checks.
    last=None
    for i in range(32 if kind=='root' else 37):
        if kind=='root':
            y=1.28+i*1.268+.087*sin(1.92*i)
            radius=np.interp(y,[0,9,11,13,17,24,34,38,41],[10.55,10.48,11.01,10.64,7.82,6.05,5.21,4.67,3.54])
            angle=39+16*min(11,i)+24*max(i-11,0)+7*max(i-20,0)
            x=0
            organic=i<12 or i in (18,19,26,30)
        else:
            y=1.28+i*1.325+.066*sin(1.48*i)
            if i<11:
                x=0
                angle=90 if i<6 else 180
                radius=11.41 if i==5 else 11.38 if i==6 else 11.29
            else:
                x=-3.69
                angle=178+27*(i-11)
                radius=np.interp(y,[15,21,30,42,49],[7.4,6.87,5.42,4.76,5.14])
            organic=False
        a=radians(angle)
        shift=(-2.3+2.48*i if i<5 else 9.34 if i==5 else -10.6+3.33*(i-6)) if kind=='slag' and i<11 else 0
        px=x+radius*sin(a)+shift*cos(a)
        pz=radius*cos(a)-shift*sin(a)-(2 if kind=="slag" and i>=11 else 0)
        if last:
            run=hypot(px-last[0],pz-last[2])
            assert run<4.01 and y-last[1]<=1.5,(style,i,run,y-last[1])
        last=(px,y,pz)
        with b.at((px,y,pz),(0,angle,0)):
            w=U(2.16,3.89)
            if kind=='slag' and i in (5,6):w=2.2 if i==5 else 2.22
            depth=1.24 if kind=='slag' and i<11 else 1.85
            col(0,-.253,-.16,w,.506,depth)
            if organic:
                with b.at((0,-.305,-.59),k=(w*.67,.66,1.42)):
                    turn([(.21,-1.63),(.54,-.69),(.88,-.39),(1,.18),(.85,.46)],vary(bark),12)
                shelf(w*.26,-.34,.27,.65)
            else:
                mat=oak if kind=='root' else iron
                if i%3==0:box(0,-.24,-.36,w+.24,.41,depth+.39,mat,.05)
                else:
                    for j in range(4):box(0,-.109,-.21+(j-1.5)*depth/4,w+U(-.13,.19),.218,depth/4-.009,vary(cut if kind=='root' else edge))
                for f in S:
                    box(.3*w*f,-.36,-.79,.22,.29,depth+1.28,mat)
                    beam((f*w*.3,-.44,.39),(f*w*.3,-1.65,-2.03),.21,mat)
                if i in (13,17,23,29,34):
                    box(0,.97,.54,w,.14,.13,mat)
                    for f in S:box(f*w*.4,.37,.54,.13,1.38,.14,mat)
def glow():
    hall()
    n=9 if far else 32
    turn([(9.75,10.61),(10.71,11.09),(10.35,12.56),(7.44,15.52),(5.31,20.06),(4.36,28.48),(3.72,36.71),(3.11,40.65)],bark,n)
    for i in range(8):
        angle=22.5+45*i+(8 if i==0 else -8 if i==7 else 0)
        with b.at(r=(0,angle,0)):
            line([(0,-1.33,10.46),(.21,2.44,10.15),(-.42,6.53,9.83),(.2,10.83,9.75),(.83,13.74,8.29),(.52,17.42,5.72),(0,22.13,4.26)],
                 [1.52,1.34,1.04,1.55,1.34,1.06,.56],bark if far else vary(bark),5 if far else 16)
            if not far:
                for s in ([1] if i==0 else [-1] if i==7 else S):
                    line([(s*1.92,-1.17,10.14),(s*1.66,2.15,10.26),(s*.67,4.57,10.55),(s*.44,8.94,10.51),(s*.93,11.8,10.23)],[.78,.51,.45,.37,.45],vary(bark),12)
                for j in range(3):shelf(U(-.79,.73),2.48+j*.57,11.14,U(.32,.86))
                for j in range(7):
                    b.rock((U(-1.16,1.22),U(.22,1.45),11.11),(1.05,.61,.72),*vary(moss),sub=1,smooth=True)
    for i in range(12):
        with b.at(r=(0,30*i,0)):
            h=45.84-2.46*(1+sin(i*2.36))
            points=[(.24,11.78,7.62),(-.54,17.46,5.85),(0,25.41,4.62),(.41,32.13,3.71),(-.27,39,3.04),(.63,h,3.49)]
            line(points,[1.49,.84,.78,1.07,.98,.09],vary(bark,.41),5 if far else 14)
            if i%3==1:
                y=21.23+i*1.33
                line([(0,y,3.33),(-.52,y+3.1,6.73),(.56,y+4.3,8.11),(1.52,y+7.71,9.71),(2.44,y+8.66,10.18)],[1.92,1.22,1,.57,.12],bark,6 if far else 24)
                if not far:
                    line([(.49,y+4.11,8.11),(-1.52,y+6.76,8.66),(-1.86,y+8.25,8.62)],[.81,.44,.032],bark,14)
                    for j in range(5):shelf(.74,y+1.94+j*.54,6.61+j*.41,U(.44,.99))
            y=17.79+(i*7%17)
            r=np.interp(y,[17,20,28.48,36.71],[6.8,5.37,4.4,3.72])
            with b.at((0,0,0),(0,13,0)):
                box(0,y,r-.03,1.66,2.61,1.4,tar,.075)
                window(0,y,r+.68,1.05,1.96,bark,True)
                if not far:
                    box(0,y+1.45,r+.52,2.11,.38,2.5,roof,.064)
                    b.rock((.27,y+1.65,r+1.03),(1.13,.41,1.03),*moss,sub=1,smooth=True)
    if not far:
        for j in range(24):
            with b.at(r=(0,15*j,0)):
                b.rock((0,12.06,9.46),(2.19,1.1,1.57),*vary(moss),sub=1,smooth=True)
                for i in range(3):
                    x=U(-1.19,1.19)
                    line([(x,12.27,10.38),(x+.13,11.44,10.89),(x-.13,U(7.96,10.94),10.77)],[.21,.13,.026],vary(moss),6)
        for j in range(16):
            with b.at(r=(0,22.5*j,0)):
                for s in S:
                    b.card((0,12.16,10.38),(s*.55,.86,.36),(1,0,0),1.21,1.91,'fern','849457',bend=.9,seg=4)
        for s in S:
            line([(s*3.32,5.53,9.46),(s*2.32,7.14,9.63),(s*.68,8,9.49),(s*.21,9.84,9.08)],[.39,.41,.27,.035],vary(bark),14)
            for j in range(3):
                shelf(s*(2.85+.19*j),7.54-.36*j,9.71,.42+j*.113)
        # Two adze-cut footbridges span fissures between the flutes
        for angle,y,r in [(4,19.1,6.14),(196,29.53,4.8)]:
            with b.at((0,y,0),(0,angle,0)):
                for j in range(15):
                    x=(j-7)*.48
                    box(x,.043*x*x,r,.457,.17,U(1.53,1.87),vary(cut))
                for f in S:
                    line([(x,.043*x*x-.18,r+.56*f) for x in range(-4,5)],.149,oak,6)
                    beam((f*3.42,.32,r+.5),(f*2.39,-2.16,r-2.62),.27,oak)
                    box(f*3.03,1.03,r+.7,.19,1.52,.19,oak)
                line([(x,1.11+.044*x*x,r+.7) for x in range(-3,4)],.07,rope,6)
        trail('root')
        for y,r in [(13,8.29),(18,6),(23,4.88),(28,4.19),(33,3.72),(38,3.01)]:
            col(0,y,0,r*1.61,5.16,r*1.61)
        col(0,40.38,0,4.47,.51,4.47)

def chain(p,q):
    v=np.subtract(q,p)
    with b.at(p,(degrees(atan2(hypot(v[0],v[2]),v[1])),degrees(atan2(v[0],v[2])),0)):
        for i in range(18):
            with b.at((0,(i+.5)*np.linalg.norm(v)/18,0),(0,90*(i%2),0)):
                line([(.156*cos(a),.34*sin(a),0) for a in np.linspace(0,2*pi,9)],.063,iron,5,False)
def kiln():
    hall()
    box(0,12.67,0,21.94,3.33,21.57,('clinker','642f26'),.11)
    fire='paint','d5421c'
    scale='brushed','414550'
    for i in range(4):
        with b.at(r=(0,i*90,0)):
            box(0,14.09,10.76,22.6,.61,.91,iron,.08)
            for j in range(-4,5):
                box(j*2.26,12.48,10.79,1.38,1.71,.33,black)
                panel(j*2.26,12.34,10.971,.74,1.15,fire,1.14)
                if not far:
                    box(j*2.26,12.48,11.04,.15,1.96,.17,iron)
                    box(j*2.26,13.48,10.95,1.69,.31,.77,scale,.045)
            for s in S:
                taper_x=9.64*s
                with b.at((taper_x,0,10.38)):
                    taper(-1.26,16.36,1.44,1.32,.79,.72,basalt)
                    if not far:
                        for j in range(6):
                            box(0,1.43+j*2.53,0,2.89-j*.18,.29,2.66-j*.17,scale,.04)
                            for f in S:rivet(.82*f,1.43+j*2.53,1.33-j*.085,.119)
    for hot in (True,False):
        h=48.93 if hot else 37.34
        k=1 if hot else .69
        with b.at((-3.69,0,-2) if hot else (5.84,0,-4.43),k=(k,1,k)):
            prof=[(7.16,14.01),(6.53,19.3),(5.28,24),(4.23,31),(3.91,h-6),(4.43,h-2),(4.58,h),(3.64,h),(3.46,h-3.3)]
            turn(prof[:-1],('bricks','653b32') if hot else basalt,10 if far else 36,False)
            nn=10 if far else 36
            def lip(k,rad,y):return (rad*sin(k*2*pi/nn),y,rad*cos(k*2*pi/nn))
            for k in range(nn):
                flat([lip(k,3.64,h),lip(k+1,3.64,h),lip(k+1,3.46,h-3.3),lip(k,3.46,h-3.3)],iron)
            turn([(3.61,h-3.42),(3.61,h-2.99)],fire if hot else black,10 if far else 36,True,2.1 if hot else 0)
            if hot:
                turn([(3.71,h-1.42),(3.81,h-.55)],fire,10 if far else 36,False,1.45)
                if far:
                    for j in range(12):
                        with b.at(r=(0,j*30,0)):panel(0,h-2.64,4.52,.78,2.12,fire,1.48)
            for y,r in [(15.62,7.31),(23.42,5.89),(30.6,4.76),(h-4.32,4.85),(h-.85,4.94)]:
                if far:turn([(r,y),(r,y+.79)],iron,10,False)
                else:
                    ring(r,1.13,y,.81,scale)
                    for j in range(12):
                        with b.at(r=(0,j*30,0)):
                            rivet(0,y+.42,r,.148)
                            if j%4==1:box(0,y+.43,r,.57,1.25,.18,rust)
            for j in range(12):
                with b.at(r=(0,j*30,0)):
                    box(0,h-.52,4.31,1.13,2.91,1.09,iron,.09)
                    if not far:
                        beam((0,14.39,7.15),(0,24.38,5.25),.51,scale,.64)
                        beam((0,24.2,5.32),(0,31,4.16),.51,rust,.64)
                        box(0,h-2.69,4.36,1.08,2.37,.55,black)
                        if hot:panel(0,h-2.79,4.65,.51,1.8,fire,1.4)
                        beam((0,h-4.4,4.32),(0,h-14.1,4.18),.2,iron)
            if not far:
                for y,r in [(17,5.8),(22,4.79),(27,3.91),((h+29.5)/2,3.21)]:
                    col(0,y,0,1.61*r,5 if y<29 else h-29.5,r*1.61)
                col(0,h-.24,0,7.01,.48,7.01)
    with b.at((3.26,0,7.26)):
        for s in S:
            box(s*3.92,20.04,0,1.04,12.31,1.41,scale,.075)
            beam((s*3.94,21.72,0),(s*1.67,24.79,0),.81,iron)
            if not far:
                chain((3.94*s,24,0),(6.9*s,14.19,-2.91))
                for j in range(3):box(3.92*s,15+j*4.52,0,1.39,.49,1.72,rust,.04)
        box(0,25,0,10.17,1.62,1.65,rust,.09)
        bell(18.19,3.46,('brushed','98633c'))
        box(0,24.2,0,1.56,1.73,1.16,iron,.034)
    if not far:
        col(0,12.75,0,21.86,3.08,21.51)
        trail('slag')
        for s in S:
            chain((s*4.36,9.86,11.21),(s*3.43,4.3,11.81))

def standard(y):
    # A heavy split-tail standard; each folded segment has a return edge.
    for i in range(5):
        l=[9.8,8.11,9.56,6.71,8.83][i]
        for j in range(8):
            def p(j,a):
                f=j/8
                return (f*l,y-a*.88-2.22*f*f+.36*sin(j*1.47),.72*sin(f*9)+.095*a)
            a,c,d,e=p(j,i),p(j+1,i),p(j+1,i+1.05),p(j,i+1.05)
            m=vary(cloth,.22)
            V=[(x,v,z+k*.041) for k in S for x,v,z in [a,c,d,e]]
            b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,3,7,4),(1,2,6,5)],*m)
def steppe():
    hall()
    prof=[(11.6,10.66),(11.21,12.32),(8.49,15.57),(5.93,20.03),(3.91,26.34),(2.89,31.41)]
    turn(prof,('fabric','93816b'),14 if far else 40)
    for i in range(20):
        with b.at(r=(0,18*i,0)):
            if not far:
                line([(0,y,r+.03) for r,y in prof],.104,hide,7)
                for j,((r,y),(v,t)) in enumerate(zip(prof,prof[1:])):
                    if (j*7+i*3)%13 in [0,1,8]:
                        def p(a,c):return (a*sin(c),a*cos(c))
                        V=[(p(a+k,c)[0],h,p(a+k,c)[1]) for k in [-.17,.2] for a,h in [(r,y),(v,t)] for c in [.01,.29]]
                        b.poly(V,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(1,3,7,5),(0,2,6,4)],*vary(hide if i%4==0 else felt))
            if i in [0,1,19]:continue
            h=14.16+1.09*sin(2.38*i)
            rod((0,-1.49,10.49),(0,h,10.94),.41,oak,.24,5 if far else 14)
            if not far:
                for y in [3.37,9.56,11.26,h-.46]:
                    for j in range(3):rod((0,y+.13*j,10.54+.029*y),(0,y+.13*j+.12,10.54+.029*y),.48,rope,n=10)
                line([(0,26.66,3.77),(0,19.86,6.47),(0,h-.28,10.96),(0,4.24,11.42) ],.084,tar,7)
                b.rock((0,3.95,11.42),(.36,.63,.38),*stone,sub=2)
                if i%3:
                    rag(0,h-.27,11.17,1.38,4.57,hide,n=4)
                    box(0,h-.23,11.04,1.67,.14,.42,cut)
    for r,y in [(11.24,9.77),(8.56,15.38),(3.06,30.6)]:
        turn([(r+.41,y),(r+.42,y+.16),(r+.38,y+.41),(r-.22,y+.47)],tar,14 if far else 40,False)
    if not far:
        for j in (3,6,10,14,17):
            with b.at(r=(0,j*18,0)):
                rod((0,11.07,11.78),(0,4.12,11.64),.066,tar,n=7)
                for s in S:
                    line([(0,5.12,11.68),(s*.34,4.42,11.64),(s*.23,3.71,11.64),(0,3.58,11.64)],.05,rope,7)
                b.rock((0,4.17,11.57),(.47,.66,.41),*dark,sub=2)
        for j in range(7):
            with b.at(r=(0,45+j*45,0)):
                for f in S:
                    for t in range(3):
                        beam((2.53*f,1.37+t*1.85,9.01),(1.24*f,3.27+t*1.85,9.01),.124,cedar)
                        beam((2.53*f,3.27+t*1.85,9.01),(1.24*f,1.37+t*1.85,9.01),.124,cedar)
    rod((0,30,0),(0,43.16,0),.61,oak,.24,8 if far else 24)
    turn([(3.16,31.04),(2.83,32.18),(.69,33.77),(.58,34.23)],hide,12 if far else 32)
    standard(42.17)
    if far:
        for i in range(10):
            with b.at(r=(0,36*i,0)):
                beam((0,11.6,11.5),(0,19.86,6.74),.178,hide)
                beam((0,19.86,6.74),(0,30.86,3.19),.178,hide)
    if not far:
        for j in range(8):
            with b.at(r=(0,j*45,0)):
                for s in S:
                    beam((s*3.04,1.34,10.18),(s*3.79,10.82,10.09),.36,oak)
                    if j:
                        beam((s*1.38,2.33,10.08),(s*3.37,7.63,10.18),.19,cut)
                        for t in range(5):box(s*3.2,6.24+t*.11,10.18,.52,.09,.47,rope)
                with b.at((0,0,10.14)):
                    rag(0,10.76,0,7.95,2.4 if j else 2.72,hide,n=14)
                    box(0,10.56,.06,8.26,.19,.26,oak)
                    for s in S:
                        line([(s*3.86,9.91,.21),(s*2.26,8.45,.42),(s*.47,8.28,.31),(0,8.42,.22)],.089,tar)
                        if not j:
                            rod((s*4.42,-1.11,.52),(s*4.14,13.76,.52),.31,oak,.19,16)
                            rag(s*4.14,13.61,.71,1.16,5.01,cloth,n=6)
                            box(s*4.14,13.67,.58,1.29,.17,.53,cut)
    for s in S:
        with b.at((s*7.86,0,7.74)):
            rod((0,-1.31,0),(0,23.66,0),.32,cut,.18,6 if far else 16)
            turn([(.26,21.65),(.81,22.08),(.47,22.66),(.16,23.91)],bronze,6 if far else 24)
            turn([(1.26,17.16),(.86,20.93),(.53,22.02)],tar,6 if far else 24)
            if not far:
                for i in range(9):
                    with b.at(r=(0,i*40,0)):
                        line([(0,21.91,.44),(.27,19.5,.92),(.59,U(15.27,17.64),1.44)],[.22,.39,.04],vary(('fur','39302a'),.49),10)
                        if i%3==0:rag(0,21.24,1.09,.53,5.67,cloth,n=3)
                for y in (9.68,15.51,21.27):ring(.45,.29,y,.39,rope,24)

palettes={
'down':(stone,oak,('lightcobble','847c6e'),('fabric','67312c'),('flags','766957')),
'north':(tar,tar,stone,('fabric','703c31'),('boards','80634b')),
'lamp':(dark,oak,('crag','716e61'),('fabric','8e462b'),('flags','8c7968')),
'sand':(clay,cut,('bricks','956044'),('fabric','444459'),('flags','ad8162')),
'glow':(peat,bark,peat,('fabric','69613b'),('boards','6f5742')),
'kiln':(basalt,iron,('clinker','555158'),('leather','713929'),('flagstone','575155')),
'steppe':(felt,oak,hide,('fabric','823f2d'),('boards','896b4b'))}
def count(k):return sum(len(d['p']) for v in k.values() for d in v)
def weather(b):
    # Broad stains along the grain. Age goes into vertex colours, leaving
    # emission, glass, painted surface indices and the AO channel untouched.
    for group in (b.k,b.farv):
        data=group['s']
        x,y,z=np.concatenate([d['p'] for d in data]).transpose(2,0,1)
        t=np.concatenate([d['u2'] for d in data])
        a=.93+.105*np.sin(3.64*x+1.42*z+.14*y)+.084*np.cos(z*4.4+x*1.36-.34*y)
        a+=.077*np.sin(13.72*z-8.73*x+y*.47)
        a*=1-.42*np.exp(-((y-.55)/1.52)**2)
        if style=='kiln':
            a*=1-.66*np.clip((y-32)/13,0,1)
        if style=='glow':a*=1+.14*np.sin(y*.39+z*.53)
        tinting=np.where((t[:,:,1]==0),a,1)
        k=0
        for d in data:
            n=len(d['p'])
            d['c'][:,:,:3]*=tinting[k:k+n,:,None]
            k+=n

def verify(b,name,p):
    from mathutils.bvhtree import BVHTree
    half,top,back={'down':(12,53.4,23.8),'north':(12.5,47.4,24),
      'lamp':(11.9,54.9,23.9),'sand':(11.6,44.7,23.6),'glow':(12.2,47,23.9),
      'kiln':(11.9,50.7,23.9),'steppe':(12,43.4,24)}[style]
    assert np.all(p.min(0)>=[-half-.3,-4.1,-back-.3]) and np.all(p.max(0)<=[half+.3,top+.3,3.1]),name
    marks=[[s*3.39,3.08,plans[style][3]] for s in S]+[[s*3.4,3.54,-16.45] for s in S]
    for m in marks:assert any(np.allclose(m,v) for v in b.anchor.values())
    for group in [b.k,b.farv]:
        for d in group['s']:
            layer,e=d['u2'][0,0]
            if .7<=e<=.9:
                assert layer==kit.L['paint'] and e==.8 and abs(d['n'][:,:,1]).max()<1e-5
    for coll in [True,False]:
        verts=np.concatenate(b.col if coll else [d['p'] for d in b.k['s']]).reshape(-1,3)
        tree=BVHTree.FromPolygons(verts.tolist(),np.arange(len(verts)).reshape(-1,3).tolist(),all_triangles=True)
        for x in [-2.69,-1,0,1,2.69]:
            for h in [.71,1.51,2.19,3.78]:
                assert tree.ray_cast((x,h,3),(0,0,-1),10)[0] is None,(name,x,h,coll)
            for z in np.linspace(-16,2.79,86):
                hit=tree.ray_cast((x,1.88,z),(0,-1,0),2)[0]
                assert hit is not None and abs(hit.y-(.6 if z<=0 else .6*(1-z/2.8)))<.166,(name,x,z,hit,coll)
    print('verified',name,flush=True)
def out(b,name):
    p=np.concatenate([d['p'] for k in [b.k,b.detv,b.farv] for v in k.values() for d in v]).reshape(-1,3)
    a,c=count(b.k)+count(b.detv),count(b.farv)
    print('STAT',name,a,c,len(b.col),p.min(0).round(2),p.max(0).round(2),len(b.anchor),flush=True)
    verify(b,name,p)
    if '--stats' in args:return
    weather(b)
    if '--draft' not in args:
        assert a<=40000 and 1500<=c<=2500 and len(b.col)<=80 and len(b.anchor)==4
        assert np.isfinite(p).all()
    b.even();b.save(name,0 if "--draft" in args else 4.25,4 if '--draft' in args else 18)
class Hall(B):
    def bake_ao(self,k,rays=20,dist=3,ground=True):
        # Same local cosine hemisphere as the kit, batched frame construction
        # so each distinct position/normal needs only one set of BVH queries.
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        ds=k.get('s',[])
        if not ds:return
        P=np.concatenate([d['p'] for d in ds])
        N=np.concatenate([d['n'] for d in ds]).reshape(-1,3)
        v=P.reshape(-1,3)
        lo,hi=v.min(0),v.max(0)
        V=v.tolist()
        F=np.arange(len(v)).reshape(-1,3).tolist()
        if ground:
            V.extend([(x,lo[1]-.01,z) for x,z in [(lo[0]-9,lo[2]-9),(hi[0]+9,lo[2]-9),(hi[0]+9,hi[2]+9),(lo[0]-9,hi[2]+9)]])
            F.append(list(range(len(v),len(v)+4)))
        tree=BVHTree.FromPolygons(V,F)
        _,ix,inv=np.unique(np.hstack([v.round(2),N.round(1)]),axis=0,return_index=True,return_inverse=True)
        n=N[ix]
        seed=np.where((abs(n[:,1])>.9)[:,None],[1.,0,0],[0,1.,0])
        ax=norm(np.cross(seed,n))
        m=np.stack([ax,np.cross(n,ax),n],axis=1)
        z=(np.arange(rays)+.5)/rays
        a=np.arange(rays)*2.39996
        directions=np.stack([np.sqrt(1-z)*np.cos(a),np.sqrt(1-z)*np.sin(a),np.sqrt(z)],1)@m
        O=.94*v[ix]+.06*P.mean(1)[ix//3]+n*.015
        values=[]
        for eye,dirs in zip(O.tolist(),directions):
            o=Vector(eye)
            occlusion=0
            for vec in dirs.tolist():
                hit=tree.ray_cast(o,vec,dist)[3]
                if hit is not None:occlusion+=1-hit/dist*.7
            values.append(max(.18,1-1.05*occlusion/rays))
        ao=np.array(values)[inv].reshape(-1,3)
        i=0
        for d in ds:
            n=len(d['p'])
            d['c'][:,:,3]*=ao[i:i+n]
            i+=n

def build(name):
    global b,far,style,W,H,N,D,wallmat,trim,masonry,cloth,floor,U
    style=name
    W,H,N,_=plans[name]
    D=10.35 if N==4 else W
    wallmat,trim,masonry,cloth,floor=palettes[name]
    b=Hall(824)
    U=b.r.uniform
    for far in [False,True]:
        with b.far() if far else nullcontext():
            with b.at((0,0,-12)):(lamp_keep if name=="lamp" else globals()[name])()
    out(b,'gt_'+name)

def inspect(names,tag):
    import bpy,mathutils
    from PIL import Image
    sys.argv=['preview','--']
    import preview as pv
    sc=pv.S
    sc.render.threads_mode='AUTO'
    sc.cycles.samples=3 if tag!='3' else 6
    sc.render.use_persistent_data=True
    sc.render.resolution_percentage=100
    for nm in names:
        for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
        bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,'..','game','models','gt_'+nm+'.glb'))
        objs={}
        for o in list(bpy.data.objects):
            if o.name.startswith('at_warm'):
                l=bpy.data.lights.new('hearth','POINT')
                l.energy=820 if abs(o.matrix_world.translation.y)>10 else 460;l.color=(1,.42,.15) if nm!='glow' else (.64,1,.52)
                l.shadow_soft_size=.48
                ob=bpy.data.objects.new('hearth',l);sc.collection.objects.link(ob)
                ob.location=o.matrix_world.translation
            if o.type!='MESH':continue
            objs[o]=o.name.split('.')[0]
            if objs[o]=='col':o.hide_render=True;continue
            pv.opt.update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=pv.material('s')
        top=max((o.matrix_world@mathutils.Vector(p)).z for o in objs for p in o.bound_box)
        bpy.ops.mesh.primitive_plane_add(size=1800,location=(0,0,-.007))
        mat=bpy.data.materials.new('square');mat.diffuse_color=(.16,.132,.105,1)
        bpy.context.object.data.materials.append(mat)
        world=bpy.data.worlds.new('sky');sc.world=world
        if world.node_tree is None:world.use_nodes=True
        sky=world.node_tree.nodes['Background'].inputs
        l=bpy.data.lights.new('sun','SUN');l.angle=.09
        ob=bpy.data.objects.new('sun',l);sc.collection.objects.link(ob)
        ob.rotation_euler=(.9,0,-.72)
        cam=bpy.data.cameras.new('eye');co=bpy.data.objects.new('eye',cam);sc.collection.objects.link(co);sc.camera=co
        k=1 if tag in ('1','2') else 2
        sheet=Image.new('RGB',(1000*k,560*k))
        d=plans[nm][0] if plans[nm][2]==8 else 10.35
        eye={'check':(0,0,0),'1':(23,-37,9),'2':(-31,54,19),'3':(19,-38,4),'final':(21,-36,6)}[tag]
        views=[
        ('hall',eye,(0,12,top*.454),61,376,560,0,0),
        ('far',(-28,-63,1.73),(0,12,top*.46),39,207,285,376,0),
        ('night',(32,-61.3,1.73),(0,12,top*.46),39,207,285,583,0),
        ('room',(-2.84,6.07,2.41),(0,16,5.18),93,210,285,790,0),
        ('gate',(-1.11,6-d,1.69),(0,12-d,3.54),94,312,275,376,285),
        ('lit',(1.46,6-d,1.69),(0,12-d,3.24),94,312,275,688,285)]
        if tag=='check':
            k=1
            sheet=Image.new('RGB',(480,270))
            views=[('road',(93,-273.21,1.72),(0,12,top*.46),14,172,270,0,0),
                   ('door',(-1.34,6-d,1.69),(0,12-d,3.61),94,308,270,172,0)]
        for v,p,t,angle,w,h,x,y in views:
            night=v in ('lit','night')
            sky[0].default_value=(.055,.098,.21,1) if night else (.45,.595,.81,1)
            sky[1].default_value=.42 if night else .72
            l.energy=.48 if night else 4.12;l.color=(.55,.71,1) if night else (1,.87,.68)
            for o,part in objs.items():o.hide_render=part not in (['far'] if v in ('far','night','road') else ['mesh','det'])
            sc.render.resolution_x=w*k;sc.render.resolution_y=h*k
            cam.angle=radians(angle);co.location=p
            co.rotation_euler=(mathutils.Vector(t)-co.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=os.path.join(pv.OUT,'gt_'+nm+'_'+v+'.png')
            bpy.ops.render.render(write_still=True)
            with Image.open(sc.render.filepath) as im:sheet.paste(im,(x*k,y*k))
        sheet.save(os.path.join(pv.OUT,'gt_'+nm+'_'+tag+'.jpg'),quality=94)
        if tag=='check' and nm=='steppe' and all(os.path.isfile(os.path.join(pv.OUT,'gt_'+style+'_check.jpg')) for style in plans):
            road=Image.new('RGB',(4*480,2*270),(30,28,26))
            for j,style in enumerate(plans):
                with Image.open(os.path.join(pv.OUT,'gt_'+style+'_check.jpg')) as im:road.paste(im,(480*(j%4),270*(j//4)))
            road.save(os.path.join(pv.OUT,'Road_and_Door.jpg'),quality=95)
        if tag=='final':
            sheet.resize((1000,560),Image.Resampling.LANCZOS).save(os.path.join(pv.OUT,'gt_'+nm+'_proof.jpg'),quality=94)
            if nm=='steppe' and len(names)==1 and all(os.path.exists(os.path.join(pv.OUT,'gt_'+style+'_final.jpg')) for style in plans):
                spread=Image.new('RGB',(7*352,524+311))
                for j,style in enumerate(plans):
                    for v,t,w,h in [('hall',0,352,524),('lit',524,352,311)]:
                        with Image.open(os.path.join(pv.OUT,'gt_'+style+'_'+v+'.png')) as im:
                            spread.paste(im.resize((w,h),Image.Resampling.LANCZOS),(j*352,t))
                spread.save(os.path.join(pv.OUT,'Seven_Halls.jpg'),quality=95)
        print('reviewed',nm,tag,flush=True)

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names=[n for n in plans if n in args or not any(not a.startswith('--') for a in args)]
for name in names:
    if '--pictures' not in args:build(name)
    for arg in args:
        if arg.startswith('--review='):inspect([name],arg.split('=')[1])
