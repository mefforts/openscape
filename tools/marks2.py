"""The ten wayfinders. Run in background Blender. Optional args after --
are country names, --quick (skip bake for studies), --shots=hero,foot,far,night.
--review reuses existing models. --sheets refreshes all four contact sheets."""
import os,sys,math,contextlib,runpy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,mathutils
from kit import B,rot,frame,norm,np,GAME
from math import sin,cos,radians as rad,pi,sqrt,atan2,degrees
from PIL import Image
A=np.array
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=os.path.join(GAME,'..','pictures')
W='planks'; M='brushed'; P='paint'; G='gold'; F='fabric'; S='flagstone'
oak='d89963'; dark='583245'; ink='273043'; brass='efad54'; lit='ffad41'; honey='ffe994'
jobs={}
def site(fn):
    jobs[fn.__name__]=fn
    return fn
@contextlib.contextmanager
def piece(key='',p=(0,0,0)):
    global b
    old=b
    if key not in parts: parts[key]=(B(512+len(parts)),p)
    b=parts[key][0]
    if far:
        with b.far(): yield
    else: yield
    b=old
def at(*a,**kw): return b.at(*a,**kw)
def yaw(d,p=(0,0,0)): return b.at(p,(0,d,0))
def point(d,r,y=0): return (r*sin(rad(d)),y,r*cos(rad(d)))
def box(p,s,c,l=M,v=0,e=0,col=False,t=1):
    b.box(p,s,l,c,0 if far else v,emit=e,taper=t)
    if col and not far: b.colbox(p,s)
def block(p,s):
    if not far:b.colbox(p,s)
def rod(a,z,r,c,l=M,t=None,n=8,e=0,cap=True):
    b.cyl(a,z,r,t,l,c,n,False,emit=e,cap=cap)
def spin(p,pr,c,l=M,n=16,e=0,cap=True):
    b.lathe(pr,l,c,n,p,False,emit=e,cap=cap)
def tube(seq,c,l=M,n=10,e=0,cap=True,smooth=False,sq=1):
    b.loft([(p[:3],p[3],p[-1]) for p in seq],l,c,n,smooth,emit=e,cap=cap,sq=sq)
    # A coiling path can double back past the starting tangent. Orient
    # its first strip by the local section centre rather than the far cap.
    data=b.cur['s'][-1]
    first=data['p'][:2*n]
    ctr=(b.M @ np.r_[.5*(A(seq[0][:3])+seq[1][:3]),1])[:3]
    area=np.cross(first[:,1]-first[:,0],first[:,2]-first[:,0])
    if (area*(first.mean(1)-ctr)).sum()<0:
        for key,v in data.items():
            if key in ('p','n','uv','u2','c','j','w'):
                v=v.copy()
                rows=2*n*(len(seq)-1)
                v[:rows]=v[:rows,::-1]
                if key=='n' and not smooth:v[:rows]*=-1
                data[key]=v
def oval(p,s,c,l=M,n=12,e=0,smooth=False):
    x,y,z=p;w,h,d=s
    tube([(x,y+h*i,z,w*j,d*j) for i,j in [(-1,.12),(-.78,.63),(-.34,.94),(.23,.98),(.72,.7),(1,.09)]],c,l,n,e,smooth=smooth)
def beam(a,z,w,d,c,l=W,v=0,e=0,col=False):
    a=A(a);z=A(z);u=z-a
    with at((a+z)/2,(-degrees(atan2(u[1],math.hypot(u[0],u[2]))),degrees(atan2(u[0],u[2])),0)):
        box((0,0,0),(w,d,np.linalg.norm(u)),c,l,v,e,col)
def ring(p,r,w,h,c,l=M,n=24,e=0,vertical=False):
    # Rectangular rim with four continuous bands
    with at(p,(90 if vertical else 0,0,0)):
        V=[point(i*360/n,r+a*w/2,d*h/2) for a,d in [(1,-1),(1,1),(-1,1),(-1,-1)] for i in range(n)]
        b.poly(V,[(j*n+i,j*n+(i+1)%n,((j+1)%4)*n+(i+1)%n,((j+1)%4)*n+i) for j in range(4) for i in range(n)],l,c,emit=e,orient=False)
def disc(p,r,d,c,l=M,n=16,e=0):
    x,y,z=p;rod((x,y,z-d/2),(x,y,z+d/2),r,c,l,n=n,e=e)
def gem(p,s,c=lit,e=1,l=P):
    with at(p,(0,0,45)):box((0,0,0),(s,s,s*.36),c,l,e=e)
def stairs(p,h,length,width,c,l=S,angle=0):
    if far:return
    with yaw(angle,p):
        N=math.ceil(h/.28)
        for i in range(N):
            y=h*(i+1)/N
            if i%2==0:box((0,y-.048,-length*i/N), (width,.08,.064),brass,M)
            box((0,y/2-.12,-length*(i+.5)/N),(width,y+.24,length/N+.025),c,l,col=True)
        for a in (-1,1):
            x=a*(width/2+.18)
            beam((x,0,0),(x,h,-length),.38,.48,brass,M,.07,col=True)
def light(p,k=1,c=lit,warm=False):
    if far:return
    with at(p,k=k):
        spin((0,0,0),[(.29,-.55),(.45,-.2),(.4,.35),(.26,.56)],c,P,8,1)
        for a in (-1,1):
            spin((0,a*.47,0),[(.43,-.11),(.46,.05),(.3,.15)],brass,M,8)
        if warm:b.mark('warm',(0,0,0))
def ladder(p,h,w,tilt=0):
    if far:return
    with at(p,(-tilt,0,0)):
        for a in (-1,1):box((a*w/2,h/2,0),(.22,h,.26),oak,W,.04)
        for y in np.arange(.38,h,.49):box((0,y,0),(w+.23,.13,.18),'f3ca82',W)
def wheel(r,d,wood,metal,num=12,paddles=False):
    if far:
        ring((0,0,0),r,1.7,d,wood,W,12,vertical=True)
        for a in range(0,180,45):
            with at(r=(0,0,a)):box((0,0,0),(1.25,2*r,d*.5),metal)
        return
    for a in (-1,1):
        ring((0,0,a*d*.42),r,1.45,.64,wood,W,32,vertical=True)
        ring((0,0,a*(d*.42+.32)),r+.24,.36,.18,metal,n=32,vertical=True)
    disc((0,0,0),r*.23,d+1.1,metal)
    disc((0,0,0),r*.15,d+1.6,wood,W)
    disc((0,0,0),r*.065,d+1.9,brass)
    for i in range(num):
        with at(r=(0,0,360*i/num)):
            box((0,r*.5,0),(.8,r,d*.5),wood,W,.1)
            beam((0,r*.54,0),(r*sin(2*pi/num),r*cos(2*pi/num),0),.42,d*.4,metal,M)
            box((0,r+.42,0),(1.35,1.65,d+1) if not paddles else (2,2.9,d+1.8),wood,W,.09)
            disc((0,r,d*.5+.15),.3,.4,metal,n=8)
            gem((0,r*.68,d*.25),.49,lit,.65)
def cottage(p,w,h,d,c,roof,angle=0):
    with yaw(angle,p):
        box((0,h/2,0),(w,h,d),c,'plaster',.12,col=True)
        b.extr([(-w*.5,h-.1),(w*.5,h-.1),(0,h+w*.43)],d,W,oak)
        for a in (-1,1):
            beam((0,h+w*.45,0),(a*w*.64,h-w*.1,0),d+1.7,.67,roof,'shingle',.09)
            box((a*w*.45,h*.5,d*.5),(.4,h,.4),dark,W)
        box((w*.28,h+w*.39,-d*.22),(1.1,3.6,1.2),'88524a','brick',.09)
        box((w*.28,h+w*.39+1.7,-d*.22),(1.5,.52,1.55),ink)
        for a in (-1,1):
            with yaw(a*90+90):
                for x in (-w*.24,w*.24):
                    box((x,h*.54,d*.5+.06),(w*.25,h*.55,.3),dark,W)
                    for j in (-1,1):box((x+j*w*.053,h*.54,d*.5+.22),(w*.085,h*.43,.16),lit,P,e=.82)
                gem((0,h+w*.14,d*.5+.06),.94,honey,.7)

@site
def amberwood():
    bark='895044'
    with piece():
        with at((0,0,-9)):
            tube([(0,-6,0,11),(0,2,0,9),(0,12,0,6.7),(-1,25,-1,6.4),(0,39,-2,7),(1,49,-3,4)],bark,'bark',7 if far else 16)
            if not far:
                block((0,13,0),(11.7,38,11.7))
                for i in range(10):
                    with yaw(36*i):
                        tube([(0,-5,5,3.2),(0,2,6,3.3),(0,11,5,2.4),(-1,22,5,.95),(1,36,4,.56)],'a36541','bark',7)
                for i in range(6):
                    with yaw(112+i*38):
                        tube([(0,8,5,3),(1,3,10,2.3),(3,.6,14,1.6),(3,-6,17,1)],bark,'bark',8)
                        block((1,-.6,11),(4,5,8))
                for a in (-1,1):
                    with yaw(a*23):
                        spin((0,0,15),[(1,-6),(1,.47),(.56,.65),(.43,2.5),(.88,2.7)],'7a3941',W,8)
                        block((0,-1.5,15),(1.4,8,1.4))
                        light((0,3.42,15),1.52)
                        for j in range(7):
                            x=a*(1.2+j*.68);z=14+b.r.uniform(-1,1)
                            oval((x,.38,z),(.58,.7,.59),'ff8124' if j%2 else 'cd4824',P,7)
                            rod((x,.89,z),(x+.1,1.3,z),.09,'899335')
                # cantilevered stair on a single full turn with a viewing deck
                for i in range(112):
                    with yaw(i*3.25):
                        y=(i+1)*.20
                        box((0,y-.16,11.9),(.83,.32,4.2),oak if i%4 else 'edbd73',W,col=True)
                        if i%4==0:
                            box((0,y+.45,13.8),(.21,1.65,.22),dark,W)
                            beam((0,y-2.4,6),(0,y-.3,13.8),.35,.53,oak)
                            beam((0,y+1.2,13.8),point(13,13.8,y+2),.19,.16,brass,M)
                            if i%12==0:light((0,y+1.58,13.8),.61,warm=i in (0,36,72))
                box((5,21.98,12),(8,.84,5),oak,W,.1,col=True)
                for x in (2,8):
                    beam((x*.6,15,4),(x,21.66,14),.63,.76,oak,W,.08)
                    box((x,23,14),(.38,1.8,.4),dark,W)
                    light((x,24.24,14),1.18)
                box((5,23.65,14),(6,.22,.28),brass)
                for j in range(9):
                    with yaw(j*40):
                        for h in (8,14,19):
                            with at((0,h,7.7-h*.079),(12,j*6,23)):
                                gem((0,0,0),.94,'fd8c28',.48)
        # antler-like fork and secondary broken boughs
        for a in (-1,1):
            y=62+a*4
            tube([(0,32,-10,6),(8*a,43,-11,5),(19*a,49,-8,4.4),(24*a,y-4,-5,3),(24*a,y+7,-2,2.2),(31*a,y+13,0,1)],bark,'bark',6 if far else 12)
            tube([(18*a,48,-8,3.6),(32*a,52,-6,2.7),(41*a,61,-9,1.5),(44*a,71,-12,.42)],bark,'bark',5 if far else 9)
            tube([(24*a,y,-4,2.9),(17*a,68,7,2.2),(9*a,71,15,1.7),(0,72,21,1.4)],'995335','bark',5 if far else 10)
            if far:continue
            for x,h,z in [(41,60,-9),(31,y+12,0),(24,y+4,-2),(34,54,-7),(14,69,10)]:
                for j in (-1,1):
                    q=b.r.uniform(3,7)
                    tube([(x*a,h,z,1.1),((x+5*j)*a,h+q*.38,z+4*j,.6),((x+6*j)*a,h+q,z+6*j,.14)],bark,'bark',7)
                    for k in range(4):
                        with at(((x+6*j)*a+b.r.uniform(-2,2),h+q-k*.76,z+6*j),(25,k*36,k*31)):
                            gem((0,0,0),1.22,['f67523','ffb825','d33e23'][k%3],.26)
            for j in range(4):
                x=(31+j*1.58)*a;h=51+j*1.8;z=-6-j*.54
                rod((x,h,z),(x,h-7-j%3*3,z),.08,brass)
                light((x,h-7-j%3*3,z),1.35)
        rod((0,70,21),(0,74,21),1.8,brass)
    with piece('lantern',(0,72,21)):
        rod((0,0,0),(0,-8,0),.55,ink)
        pr=[(7,-38),(12,-35),(15,-29),(16,-23),(14,-16),(10,-12),(6,-10)]
        spin((0,0,0),pr,'ff8720',F,10 if far else 24,.64,False)
        spin((0,0,0),[(17,-14),(10,-9),(3,-7),(1,-5)],'eca023',M,10 if far else 24)
        spin((0,0,0),[(1,-46),(2,-40),(9,-39),(11,-36)],'a93b1f',M,8 if far else 20)
        if not far:
            # gold petioles below the crown
            for j in range(12):
                with yaw(30*j+7.5):
                    for a in (-1,1):
                        tube([(0,-20,15.64,.15),(a*1.41,-19,15.37,.17),(a*1.68,-17,14.73,.16)],brass,M,5)
                    gem((0,-20,15.64),1.24,'ffed81',1.1)
            # inner lining and vertical ribs
            spin((0,0,0),[(r-.19,y) for r,y in pr],'ffdc67',P,24,1,False)
            inner=b.k['s'][-1]
            for key,v in inner.items():inner[key]=v[:,::-1]*(-1 if key=='n' else 1)
            for i in range(24):
                with yaw(i*15):
                    tube([(0,y,r,.36 if i%2 else .57) for r,y in pr],'a53517' if i%2 else '823024',M,7)
                    gem((0,-24,16),1.4,honey,1.7)
                    for k in range(3):
                        with yaw(7.5*(k%2)):
                            with at((0,-13.6+k*2,15.4-3.9*k),(-57,0,45)):
                                box((0,0,0),(3.55-.66*k,3.55-.66*k,.62),['ffc12c','f58013','ffde54'][(i+k)%3],M,.15)
                    if i%2==0:
                        rod((0,-36,10),(0,-41-i%5,10),.1,brass)
                        light((0,-41-i%5,10),1.3,honey)
            for r,y in [(11,-36),(14.9,-29),(14,-16),(3,-7),(6,-39)]:
                ring((0,y,0),r,.69,.69,brass,G)
            light((0,-45,0),2,honey,True)
    with piece('leaves',(0,44,21)):
        for i in range(12):
            with yaw(i*30):
                with at((0,2*sin(i*pi/3),21),(10,i*41,27)):
                    if far: gem((0,0,0),2.9,honey,1)
                    else:
                        for j in range(-2,3):
                            with at(r=(0,0,34*j)):
                                tube([(0,-1.4,0,.32,.11),(0,.4,0,1,.28),(0,3-abs(j)*.85,0,.06,.03)],['ff621a','ffb11c','ffdd46'][i%3],P,6,1.1)
                        rod((0,-2,0),(0,2,.3),.1,honey,P,e=2)

@site
def blossom():
    red='a52c46'; black='472039'
    with piece():
        spin((0,0,0),[(16,-6),(16,3),(14,4)],'c79b89',S,8 if far else 24)
        if not far:
            for y in (.35,2.7,3.29):ring((0,y,0),16,.45,.24,red,W,24)
            stairs((0,0,23),4,8,7,'f8dac0')
            for j in range(12):
                with yaw(j*30):
                    block((0,-1,11),(8,10,8))
                    if j:
                        box((0,4.65,15),(.44,1.7,.44),red,W,.08)
                        light((0,5.72,15),1.12,warm=j in (1,11))
                        if j<11:beam((0,5,15),point(30,15,5),.3,.27,black)
            block((0,-1,0),(15,10,15))
        for i in range(9):
            h=4+i*8; r=10.8-i*.82
            spin((0,h,0),[(r,0),(r-.26,8.1)],'ffb578',P,8 if far else 16,.35)
            if far:continue
            spin((0,h,0),[(r+2,-.38),(r+2,.29),(r,.45)],red,W,16)
            ring((0,h+.22,0),r+2,.24,.2,brass,n=16)
            for j in range(16):
                if i and j%2:continue
                with yaw(22.5*j):
                    box((0,h+3.4,r),(.59,7.4,.62),red,W,col=i==0)
                    if i==0: block((0,h+3,r-.85),(4.6,6,1.75))
                    with yaw(11.25):
                        box((0,h+1.3,r*.98),(r*.39,1.9,.41),black,W)
                        box((0,h+4.6,r*.98),(.12,5,.23),black,W)
                        if i==0:
                            gem((0,h+4,r*.98+.1),1.14,red,0,W)
                            gem((0,h+4,r*.98+.35),.66,honey)
                    if j%2==0:beam((0,h+2,r),(0,h+6,r+5),.49,.65,red)
            for y in (2.3,5.8):ring((0,h+y,0),r*.99,.42,.25,red,W,16)
        spin((0,75,0),[(3,0),(1,3),(1.85,4),(1,5),(.14,10)],brass,M,6 if far else 12)
        if not far:
            for x in (-4,4):
                for k in range(4):
                    spin((x,0,20-k*1.5),[(.47,-.38),(.41,.37+k*.82),(.53,.64+k*.82)],black,W,8)
                    gem((x,.9+k*.82,20-k*1.5),.58,'ff6d74',.99)
                box((x,2,20),(.68,5,.68),red,W,.12,col=True)
                light((x,5,20),1.53,'ff8173',True)
            box((0,6.4,10.8),(4.3,4.8,.61),red,W,.09,col=True)
            for a in (-1,1):
                box((a,6.3,11.16),(1.8,4,.23),'582440',W,.07)
                disc((a*.37,6.1,11.34),.24,.19,brass)
            block((0,8,0),(15,8,15))
    for i in range(9):
        y=10+8*i;r=[25,21,22.7,17.9,19.8,15,16.6,11.5,13][i]
        c=['dd3655','ff9297','f65376','ffb3a0'][i%4]
        name={2:'rose',6:'peach'}.get(i,'')
        with piece(name,(0,y,0) if name else (0,0,0)):
            with at((0,0 if name else y,0)):
                if far:
                    spin((0,0,0),[(r,-.8),(r,0),(r*.21,4.4)],c,F,8)
                    continue
                # individual folded paper gores and scalloped valance
                for j in range(16):
                    with yaw(j*22.5):
                        V=[point(a,rr*r,hh+fold*f) for rr,hh,fold in [(1,-.9,-.48),(1,0,.18),(.68,2,.44),(.22,4.3,.1),(.09,4.45,0)] for a,f in [(0,0),(11.25,1),(22.5,0)]]
                        for k in range(4):
                            for m in range(2):
                                u=k*3+m;face=(u,u+1,u+4,u+3)
                                b.poly(V,[face,face[::-1]],F,brass if k==0 else (c if (j//2)%2 else ['ffceaf','ff7d95','ffe5ba'][i%3]),emit=.12,orient=False)
                        tube([(0,-.44,r+.22,.12),(0,0,r,.13),(0,2,r*.68,.17),(0,4.3,r*.22,.19)],black,W,4,cap=False)
                        if j%2==0:
                            beam((0,-2,r*.41),(0,1.7,r*.7),.25,.27,brass,M)
                            rod((0,0,r),(0,-2,r),.09,red)
                            rod((0,-2.5,r),(0,-1.5,r),.47,'ffae65',P,n=6,e=1)
                            rod((0,-2.4,r),(0,-3.75,r),.24,red,F,.08,5,cap=False)
                        with yaw(11.25):
                            gem((0,-.47,r*.996),.56,honey,.74)
                ring((0,4.3,0),r*.225,.57,.62,brass,n=24)

@site
def ironmoor():
    steel='414156';rust='aa5037';blue='376075'
    with piece():
        for a in (-1,1):
            for j in (-1,1):
                x=a*12;z=j*11;f=z+a*9
                box((x,-1,f),(12,10,16),steel,M,1,col=True,t=.79)
                knee=(x*1.14,17+a*j*3,z+8)
                for p in [(x,3,f),(x,30,z)]:
                    beam(p,knee,6,7,rust,M,.43,col=True)
                if far:continue
                for p in [knee,(x,5,f),(x,29,z)]:
                    with yaw(90,p):
                        disc((0,0,0),4.63,8.45,steel)
                        for s in (-1,1):
                            disc((0,0,s*4.31),3.53,.47,brass)
                            disc((0,0,s*4.66),2.55,.66,rust,n=8)
                            disc((0,0,s*5.02),1.18,.24,lit,P,8,.77)
                for t in (-1,0,1):
                    box((x+t*3.89,-1.5,f+8),(3.64,9,4.2),rust,M,.41,col=True,t=.7)
                    box((x+t*3.89,1.3,f+9.6),(2.2,.25,1.1),lit,P,e=.95)
                rod((x+a*2,7,f-2),(x+a*2,26,z-1),.79,brass)
                rod((x+a*2,7,f-2),(x+a*2,15,(f+z)/2-2),1.24,steel)
        box((0,31,0),(39,8,35),steel,M,.8)
        box((0,51,0),(32,37,28),rust,W,.48,t=.73)
        for i,y in enumerate([35,46,57,69]):
            r=19-i*1.4
            box((0,y,0),(r*2,1.6,r*2-3),steel,M,.23)
            if far:continue
            for j in range(4):
                with yaw(j*90):
                    z=r-(1.5 if j%2==0 else 0)
                    box((0,y+.38,z),(30,.45,.49),brass)
                    for a in (-1,1):
                        beam((a*(r-3),y-1,z-.4),(a*(r-7),y-6,z-3),.94,1,oak)
                        if i<3:
                            beam((a*(r-3),y,z-2),(-a*(r-4),y+11,z-3.6),1.05,1.25,dark)
                    if i<3:
                        for k in range(-2,3):
                            box((k*4.33,y+6,z-2.4),(3.28,4.7,1.7),steel,M,.13)
                            box((k*4.33,y+6,z-1.49),(1.3,3,.23),lit,P,e=.79)
                    for k in range(-4,5):
                        box((k*3.2,y+1.56,z),(.24,2,.24),rust)
                    box((0,y+2.37,z),(r*2,.2,.25),oak,W)
        for i,(x,y,z,w) in enumerate([(-9,70,6,9),(0,70,8,7),(8,70,4,8),(-6,70,-6,10),(6,70,-6,9),(-14,47,12,7),(14,58,11,8),(-16,36,-8,8),(15,47,-8,7)]):
            if far:
                with at((x,y,z)):
                    b.extr([(-w/2,0),(w/2,0),(w/2,6),(0,10),(-w/2,6)],w,W,oak)
            else:
                cottage((x,y,z),w,5+i%3,w,['efb878','ffda9a','bc7452'][i%3],blue if i%2 else '853e36',i*90 if i>4 else 0)
                ladder((x-w*.47,y-11,z+w*.5+2),12,1.36,9)
        for j in (-1,1):
            x=j*11
            rod((x,68,-10),(x,86+j*2,-10),1.74,steel,M,1.15,6)
            if not far:
                for k in range(4):rod((x,85+j*2-k*3,-10),(x,86+j*2-k*3,-10),1.61,rust)
                for y in (38,51,62):
                    for x in (-12,15):
                        beam((x*.78,y-5,12*j),(x,y+8.3,j*16),.34,.43,oak)
                    for k in range(9):
                        a=-12+3*k;h=y+4+a*a*.018
                        beam((a,h,16*j),(a+3,y+4+(a+3)**2*.018,16*j),.08,.09,ink)
                        with at((a+1.45,h-1,16*j),(j*15,0,a*1.85)):
                            box((0,0,0),(1.95,2+k%3*.38,.11),['edce8a','c84d35','43a4af'][k%3],F)
        if not far:
            for k in range(-3,4):
                box((k*4.6,26.5,0),(1,1,34),rust,M,.1)
                for j in (-1,1):
                    box((k*4.6,26,j*11),(1.2,.5,7),lit,P,e=.8)
                    box((k*4.6,31,j*17.6),(2.4,5,.58),blue,M,.19)
                    disc((k*4.6,31,j*18),.58,.34,brass,n=8)
            # repair station inside the stride
            for a in (-1,1):
                cottage((a*6,-.3,2),5,3.7,5,'efae71',blue)
                light((a*4,2.6,5),.89,lit,True)
                box((a*6,-3,2),(5,6,5),steel,col=True)
                for j in range(3):
                    spin((a*4,-.25,6+j*1.65),[(.78,0),(.9,.83),(.78,1.68)],oak,W,10)
                    for y in (.23,1.23):ring((a*4,y,6+j*1.65),.84,.11,.13,steel,n=10)
            for a in (-1,1):
                with yaw(90*a):
                    for j in range(7):
                        x=(j-3)*4.71
                        box((x,31,19.6),(4.11,6.23,.71),rust,M,.19)
                        gem((x,31,20),2.19,steel,0)
                        gem((x,31,20.54),.83,lit,.72)
            disc((0,36,20),2,8,steel)
    with piece('fly',(0,36,22)):
        wheel(12,3.8,steel,brass,16)
    with piece('crane',(-3,78,-2)):
        rod((0,-9,0),(0,12,0),1.34,steel)
        beam((-11,5,0),(37,10,0),2,2.35,rust,M,.24)
        box((-9,3,0),(6,6,6),steel,M,.49)
        if not far:
            for x in [-10,18,37]:
                beam((0,12,0),(x,6+x*.1,0),.32,.36,ink)
            for i in range(11):
                beam((3*i,7+i*.3,0),(3*i+3,9+i*.3,0),.42,.5,brass)
            beam((0,9,0),(36,12.6,0),.62,.65,steel,M)
            rod((36,10,0),(36,-15,0),.18,ink)
            for a in (-1,1):beam((36,-15,0),(36+a*2.5,-19,0),.14,.14,ink)
            box((36,-21,0),(6,5,5),oak,W,.28)
            for a in (-1,1):box((36+a*2,-21,0),(.55,5.3,5.3),steel)
            light((36,13,0),1.59)
            light((36,-24,0),1.64)
            for j in range(6):gem((j*5,6.4+j*.52,1.14),.84,lit,.84)



@site
def mossgrave():
    pine='644642';verd='459580';mist='86ff9c';patina='255057'
    def bell(r):
        pr=[(.96,-1.42),(1,-1.29),(.79,-1.06),(.64,-.48),(.61,-.18),(.42,.05),(.22,.13)]
        with at(k=r):
            spin((0,0,0),pr[::2] if far else pr,verd,M,6 if far else 20,cap=False)
            if far:return
            for h,r0 in [(-1.4,.99),(-1.23,.95),(-.41,.65),(-.23,.64)]:
                ring((0,h,0),r0,.06,.057,brass,n=20)
            ring((0,-1.11,0),.82,.034,.05,mist,P,20,1)
            rod((0,.42,0),(0,-1.6,0),.085,ink)
            oval((0,-1.59,0),(.18,.23,.18),brass,n=8)
            for i in range(10):
                with yaw(36*i):gem((0,-.8,.735),.155,mist,1)
    with piece():
        for x in (-14,0,14):
            for z in (-9,9):
                beam((x*1.31,-6.4,z*1.44),(x,21,z),2.55,2.45,pine,W,.17,col=True)
                if not far:
                    for y in (2,4,16):
                        box((x*(1.24-y*.011),y,z*(1.34-y*.015)),(3.26,.62,3.16),verd,M,.09)
                    if x:beam((0,19,z),(x*1.19,3,z*1.3),1.14,1.12,oak,W,.13,col=True)
        box((0,20,0),(38,3,26),pine,W,.24)
        with at((0,20,0),(0,0,6)):
            for x in (-14,0,14):
                for z in (-9,9):
                    box((x,15,z),(1.7,33,1.75),pine,W,.14)
            for y in (2,16,30):
                box((0,y,0),(34,1.65,23),pine,W,.2)
                if not far:
                    for s in (-1,1):
                        for a in (-1,1):
                            beam((a*14,y-6,s*9),(a*9,y,s*9),1,1,'a77349',W,.12)
                            if y!=2:beam((a*14,y-14,s*9),(a*14,y,0),1,1,oak,W)
                        box((0,y,s*11.6),(35,.41,.55),verd)
            for a in (-1,1):
                beam((0,44,0),(a*21,28,0),28,2.2,patina,'slate',.28)
                beam((0,42,0),(a*19,28,0),25,1.8,pine,W)
                if not far:
                    for j in range(6):
                        beam((a*j*3.57,45-j*2.72,0),(a*(j+1)*3.57,42.3-j*2.72,0),29,.54,[verd,'377575',patina][j%3],'slate',.12)
                    beam((0,44,14),(a*22,27.4,14),.81,1.6,oak)
            for x,y in [(-7,14),(7,14),(-7,28),(7,28),(0,40)]:
                if (x,y)!=(7,14):
                    with at((x,y,1)):bell(5 if x else 5.75)
                if not far:
                    box((x,y+1,1),(3.5,2,17),pine,W,.2)
                    for z in (-7,7):
                        box((x,y+1,z),(7,1,1),brass,M)
            if not far:
                for y in (2,16,30):
                    for x in (-14,0,14):
                        light((x,y+1,11.8),2,mist)
                        for j in range(10):
                            z=11.9;xx=x+b.r.uniform(-3.4,3.4);u=b.r.uniform(2,10)-abs(xx-x)
                            tube([(xx,y+.6,z,.44),(xx-.3,y-u*.66,z+.17,.36),(xx+.17,y-u,z,.055)],['71913e','376746','94a84f'][j%3],'forest',5)
                for a in (-1,1):
                    for j in range(24):
                        z=b.r.uniform(-13,13);u=b.r.uniform(1.5,12)
                        tube([(a*20,29,z,.66),(a*20.2,27,z,.52),(a*20,27-u,z,.12)],['627b37','3e784d'][j%2],'forest',5)
                oval((0,20,-7),(3,9,2),mist,P,10,1.6)
                for j in range(36):
                    x=-16+j*.9;h=30 if j%3 else 16
                    z=-11.6
                    tube([(x,h+.53,z,.69),(x+.21,h-2,z-.58,.41),(x-.48,h-b.r.uniform(3,11),z-.3,.08)],['648039','447754','709838'][j%3],'forest',6)
                for a in (-1,1):
                    beam((a*14,16,-9),(0,30,-9),.83,.91,oak)
                    beam((a*14,2,-9),(0,16,-9),.83,.91,oak)
        if not far:
            disc((-14,28,14),2,11,pine,W)
            box((0,2,17),(29,1,7),oak,W,.09,col=True)
            stairs((6,0,25.5),2.5,5,4,oak,W)
            for j in range(8):
                x=-14+j*4
                for z in (14,20):
                    if z==20 and x==6:continue
                    box((x,-1.14,z),(.72,9.9,.73),pine,W,.07,col=True)
                    light((x,4.1,z),.87,mist,warm=z==20 and x in (-14,-6,2,14))
                    if j<7 and not (z==20 and x==2):
                        beam((x,3.5,z),(x+4,3.5,z),.2,.29,verd)
            for j in range(-3,4):
                box((j*5.5,18.5,0),(.65,1.2,26.6),oak,W,.09)
                for a in (-1,1):
                    h=6+sin(j*13+a)*3
                    rod((j*5.5,18.5,a*12),(j*5.5,18.5-h,a*12),.085,brass)
                    light((j*5.5,18.5-h,a*12),1.39,mist)
            for a in (-1,1):
                x=6+2.23*a
                beam((x,1.2,25.5),(x,3.8,20.5),.21,.22,oak)
                for j in range(3):box((x,.66+j*.63,25.5-j*2.45),(.33,1.55,.33),pine,W)
            ladder((0,2.5,14),19,1.38,6)
            for j in range(60):
                x,z=b.r.uniform(-21,21,2)
                if abs(x)<12:continue
                rod((x,-.4,z),(x+.4,b.r.uniform(1,3),z),.14,'98ad52','grass',.08,5)
    with piece('wheel',(-14,28,17)):
        wheel(12.2,4,'976446',verd,16,True)
    with piece('bell',tuple(rot(0,0,6)@A((7,14,1))+A((0,20,0)))):
        with at(r=(0,0,6)):bell(5)

@site
def jadewater():
    jade='278977';moss='75c870';t='30ffed';cream='ffe595';petal='fe7296'
    with piece():
        # River in ascending bowls, the body running continuously around their lips
        for i,(y,r,x,z) in enumerate([(5,27,0,0),(16,22,-3,-3),(27,16,-7,-6),(38,10,-10,-8)]):
            spin((x,0,z),[(r*.93,-6 if not i else y-14),(r,y-.5)],'226459','mossrock',7 if far else 32)
            rod((x,y-.6,z),(x,y,z),r-.1,t,P,n=7 if far else 32,e=.6)
            if far:continue
            block((x,y-6,z),(1.39*r,12,1.39*r))
            for j in range(16):
                with yaw(j*22.5,(x,0,z)):
                    block((0,y-6,.78*r),(.375*r,12,.382*r))
                    if j in (1,2,3,4):
                        for k in range(3):
                            h=b.r.uniform(.2,.68)
                            spin((b.r.uniform(-2,2),y,.84*r-k*.65),[(.76,0),(.61,h),(.04,h+.34)],petal if k%2 else moss,P,6,.2)
            for j in range(7):
                xx=x+4+(j-3)*.67
                tube([(xx,y-.12,z+r-1,.39),(xx,y+.02,z+r+.4,.4),(xx,y-2,z+r+1.3,.37),(xx,y-12,z+r+1.9,.46)],'53fff4',P,6,.74)
        def curve(u):
            d=rad(120+u*360)
            return A([-u*3.2+(27-5.1*u)*sin(d),1+11*u,-u*2.7+(27-5.1*u)*cos(d)])
        m=3.16
        body=[(*curve(u),min(5,1+u*12)) for u in np.linspace(0,m,30 if far else 121)]
        body+=[(-19,43,-12,5),(-17,51,-7,5.7),(-9,57,-4,6),(5,58,-5,6.2),(13,64,-7,6.4),(12,72,-6,6),(5,78,-2,6.7),(1,81,2,7)]
        tube(body,jade,'marble',5 if far else 16,smooth=True)
        if not far:
            for a in (-1,1):
                spine=[]
                for x,y,z,r in body[119:]:
                    spine.append((x,y,z+a*r*.964,.51))
                tube(spine,cream,M,8,.22)
                for k,(p,q) in enumerate(zip(body[120:],body[121:])):
                    for j in range(3):
                        x,y,z,r=A(p)+(A(q)-p)*(j+.5)/3
                        gem((x,y,z+a*r*.99),1.33,cream,.6)
                    if k>0 and a<0:
                        tube([(p[0],p[1],p[2]-p[3]+3,1.61),(p[0]-2,p[1]+1,p[2]-p[3]-2,2),(p[0]-5,p[1]+3,p[2]-p[3]-4,.1)],moss,'marble',7)
            for i,p in enumerate(body[:-1]):
                q=body[i+1]
                if p[1]<9:block(p[:3],(1.43*p[3],1.48*p[3],1.43*p[3]))
                a=A(p[:3]);z=A(q[:3]);f=norm(z-a)
                v=norm([a[0]+i*.084,0,a[2]+i*.071]) if i<120 else A([0.,0.,1.])
                v=norm(v-f*(f@v))
                for j in (-1,0,1):
                    u=v*cos(.54*j)+np.cross(v,f)*sin(.54*j)
                    center=a+p[3]*.98*u
                    with yaw(degrees(atan2(u[0],u[2])),center):
                        with at(r=(-degrees(math.asin(u[1])),0,0)):
                            gem((0,0,0),1.99 if j else 2.41,cream if i%6==0 else ('52bfa0' if j else '42d3ad'),.18 if i%6==0 else 0,'marble')
                if i%3==0:
                    tube([(*a,p[3]*1.023),(*(a+f*.53),p[3]*1.023)],brass,M,16,cap=False)
            spin((0,0,29),[(8,-6),(8,4.1),(9,4.5),(9,4.88)],'2b877b','marble',16)
            rod((0,4.88,29),(0,5,29),8.75,t,P,n=16,e=.54)
            ring((0,4.91,29),8.85,.49,.21,cream,n=16)
            block((0,-.5,29),(12.5,11,12.5))
            for j in range(12):
                with yaw(j*30,(0,0,29)):
                    block((0,-.5,6.95),(4.43,11,3))
                    if j in (2,3,9,10):
                        for k in range(7):
                            with yaw(k*360/7,(0,5,6.51)):
                                tube([(0,0,0,.45,.23),(0,1,1,.72,.32),(0,2.32,1.51,.05,.06)],petal,P,7,.21)
                        light((0,5.95,6.51),1.6,honey)
            stairs((0,0,47.6),5,10,6,'c4e499')
            for a in (-1,1):
                for j in range(3):
                    with at((a*4,1.7*j,45.6-3.1*j)):
                        spin((0,0,0),[(.91,-7),(.86,.3),(.48,.57),(.42,1.9),(1,2.19)],jade,'marble',8)
                        light((0,2.92,0),1.4,t,j==0)
                        block((0,-2.2,0),(1.27,9,1.27))
        with at((1,81,4)):
            tube([(0,0,-8,4,4),(0,1,-2,10,7),(0,0,6,9,5),(0,-1,14,6,3),(0,-2,17,4,2)],jade,'marble',6 if far else 16,smooth=True)
            if not far:
                oval((0,-5,7),(7.4,2.4,10.4),'93da92','marble')
                for a in (-1,1):
                    tube([(5*a,2,0,3),(10*a,5,-5,2),(14*a,12,-12,.18)],brass,M)
                    with yaw(a*49,(a*7.6,1.47,7)):
                        oval((0,0,0),(2.65,2,1.28),ink)
                        oval((0,0,.6),(2.04,1.53,1.08),honey,P,12,1.4)
                        oval((0,0,1.56),(.4,1.26,.32),ink)
                        beam((-3,2.7,0),(3,1.9,0),2,1.4,moss,M,.23)
                    oval((a*2.8,-.64,16),(1.15,.63,1),ink)
                    rod((a*4,-2.4,13),(a*4,-7,14),.88,cream,M,.08)
            spin((0,0,0),[(7,5),(11,6.3),(10,7.2)],cream,M,7 if far else 20)
            if not far:
                for i in range(8):
                    with yaw(45*i):
                        spin((0,7,6),[(1,0),(.55,1),(.38,6.5),(1,7.3)],brass,M,8)
                oval((0,11,0),(2.35,4,2.35),honey,P,12,1.5)
            spin((0,0,0),[(8,14),(3,16),(.13,19)],brass,M,7 if far else 16)
    with piece('lotus',(1,88,4)):
        for i in range(8 if far else 16):
            with yaw(i*(45 if far else 22.5)):
                if far:
                    with at((0,0,11),k=(1,1,1)):b.extr([(-4,0),(0,8),(4,0)],10,P,petal)
                else:
                    u=i%2
                    tube([(0,-.7,8,1.5,.56),(0,1.6,11,3.82,1.45),(0,4+u*2,14-u*2,3.19,1.24),(0,6+u*5,18-u*3,.12,.08)],'ff9caa' if u else petal,P,10,.27)
                    tube([(0,0,9,.22),(0,1,12,.22),(0,3+u*2,15-u*2,.2),(0,6+u*5,18-u*3,.07)],cream,P,6,.9)

def anvil(c,hot):
    box((0,.32,0),(6,.64,4),c,M,.16,t=.85)
    box((0,1.32,0),(3.54,1.65,2.67),c,M,.16,t=.75)
    box((0,2.68,0),(6.75,1.53,3.72),c,M,.19,t=1.13)
    rod((3,2.88,0),(7,3.26,0),.96,c,M,.11,8)
    box((0,3.52,0),(7.6,.33,4.17),hot,P,.09,.96)
@site
def emberfall():
    iron='353048';coal='201d31';red='ff4a0b';fire='ffac19';copper='b75429'
    with piece():
        box((0,-1,0),(52,10,34),iron,'basalt',1.3,col=True,t=.9)
        box((0,10,0),(31,14,22),coal,'basalt',1.2,col=True,t=.77)
        box((0,19,0),(58,10.19,31),iron,'basalt',1.25,col=True,t=1.15)
        rod((26,19,0),(51,22,0),7.5,iron,M,.56,7)
        if not far:
            for j in (-1,1):
                for y,z in [(0,16.54),(15,15.82)]:
                    for k in range(6):
                        x=k*9-23
                        x+=b.r.uniform(-1.6,1.6)
                        for u in range(4 if y else 2):
                            offset=b.r.uniform(-2.38,2.38)
                            a=(x,y+u*2,j*(z+u*(.49 if y else -.43)))
                            x+=offset
                            q=(x,y+(u+1)*2,j*(z+(u+1)*(.49 if y else -.43)))
                            if u%2:beam(a,(x-offset*2.41,y+(u+.45)*2,q[2]),.36,.35,red,P,e=1)
                            beam(a,q,.68,.46,red,P,e=1.2)
                            beam(A(a)+[0,0,j*.32],A(q)+[0,0,j*.32],.3,.24,fire,P,e=1.8)
                for i in range(7):
                    box((i*7.5-22.5,22,j*16.46),(6.6,1.28,.6),coal,M,.19)
                    gem((i*7.5-22.5,22,j*16.92),.87,fire,1)
                for i in range(9):
                    x=(i-4)*6.1
                    block((x+.5,1,j*18),(1.87,3.7,1.78))
                    rod((x,0,j*18),(x+2,b.r.uniform(1.1,5.4),j*17.5),1.25,coal,'obsidian',.16,6)
                    for k in range(5):
                        gem((x+b.r.uniform(-2,2),b.r.uniform(.54,7.8),j*b.r.uniform(18,21)),b.r.uniform(.12,.51),fire,1.6)
        if not far:
            for a in (-1,1):
                for j in range(4):
                    with yaw(90*a):
                        x=j*6-9
                        gem((x,9,14),2.56,red,1.24)
                beam((0,4,11*a),(0,14,9*a),1.2,1.4,fire,P,e=1.2)
                for x in (-9,-6,6,9):
                    beam((x,4,11*a),(x,14,9*a),.49,.72,red,P,e=1)
        # poll and head
        with yaw(0,(0,39,0)):
            with at(r=(0,0,90)):
                if not far:
                    for a in (-1,1):
                        y=32 if a>0 else -31
                        for rad0,c,w in [(12,copper,1.7),(10,red,.52),(6,brass,1.1)]:
                            ring((0,y,0),rad0,w,.72,c,P if c==red else M,12,.92 if c==red else 0)
                        for j in range(12):
                            with yaw(j*30):
                                box((0,y,8),(1.61,1,1.62),coal,M,.16)
                                box((0,y+.52*a,8),(.52,.2,.52),fire,P,e=1.53)
                        spin((0,y,0),[(3.74,-1.06),(4.5,.09),(3.83,1.18)],copper,M,8)
                spin((0,0,0),[(15,-31),(16,-29),(16,-21),(12,-18),(12,17),(16,21),(16,30),(14,32)],iron,M,8 if far else 12)
                if not far:
                    for a in (-1,1):
                        for x,r,w,c in [(29,16,1,brass),(26,16,.72,red),(21,16,1.4,copper),(16,12.1,1,fire),(13,12.1,3,coal)]:
                            ring((0,a*x,0),r,.82,w,c,P if c in (red,fire) else M,12,1 if c in (red,fire) else 0)
            box((0,0,0),(22,30,30),copper,M,1.64)
            if not far:
                for a in (-1,1):
                    with yaw(90-90*a,(0,0,15*a)):
                        disc((0,0,.04),10,2,coal,n=8)
                        ring((0,0,1.2),8,.85,.7,brass,n=8,vertical=True)
                        for i in range(8):
                            with at(r=(0,0,45*i)):
                                gem((0,6.19,1.34),1.56,red,1.35)
                        gem((0,0,1.55),5.4,fire,1.3)
                        gem((0,0,2.55),3.1,coal,0)
        spin((0,53,0),[(11,0),(10,6),(6,11),(5,45),(7,52),(10,57),(9,64),(1,67)],'803335',W,8 if far else 16)
        if not far:
            for j in range(13):
                ring((0,64+j*2.81,0),6.2-j*.082,.61,.84,coal,n=16)
            for j in range(8):
                with yaw(j*45):
                    beam((0,60,8),(0,104,5.6),.77,.84,brass,M)
                    gem((0,113,9.5),3,fire,1.3)
            for y,r in [(54,11),(59,10),(63,8),(101,6.4),(105,7.3),(109,10),(117,9)]:
                ring((0,y,0),r,1.43,1.6,copper if y%2 else brass,n=16)
        for i in range(4):
            with yaw(45+i*90):
                box((0,.2,52),(9,13,10),iron,'basalt',.75,col=True,t=.66)
                if far:beam((0,80,5),(0,5,52),1.6,1.75,iron,M)
                else:
                    # alternating planes share the chord between adjoining link centres
                    for j in range(27):
                        with at((0,80-j*2.86,5+j*1.78),(-31.9,j*0,0)):
                            with yaw(j*90):
                                with at(k=(1,1.34,1)):
                                    ring((0,0,0),1.51,.66,.72,copper if j%4==0 else iron,n=8,vertical=True)
                    ring((0,6.6,52),3.34,.76,.86,copper,n=12,vertical=True)
                    for j in (-1,1):light((j*2.39,5.9,54.71),1.49,red)
                    for j in range(12):
                        x=b.r.uniform(-5,5);z=57+b.r.uniform(0,3)
                        rod((x,-1,z),(x+.42,b.r.uniform(.52,3),z),.45,coal,'obsidian',.08,5)
                    b.mark('warm',(0,3,57))
    with piece('anvils',(0,63,0)):
        for i in range(7):
            with yaw(i*360/7):
                with at((0,0,36),k=1.49):
                    if far:
                        box((0,2,0),(8,3.2,4),red,P,e=.65)
                    else:
                        anvil(copper,fire)
                        for j in range(5):gem((j*.89-2,-b.r.uniform(1,5),0),.43,red,1.47)
angles_extra=dict(mossgrave=(66,23,(10,32,-2,12,10)),jadewater=(100,29,(6,54,0,8,32)),emberfall=(120,26,(8,33,0,14,15)))


@site
def cinder():
    steel='353045';coal='171729';flame='ff511a';corona='ffb737'
    center=(0,55,0)
    with piece():
        if far:
            oval(center,(22,22,22),flame,P,6,.77)
        else:
            import bmesh
            bm=bmesh.new()

            bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
            oval(center,(20,20,20),flame,P,32,1.36,True)
            # Separate plates of crust with light visible down in the seams
            for face in bm.faces:
                vs=A([v.co[:] for v in face.verts])
                mid=vs.mean(0)
                r=b.r.uniform(20.6,22.1)
                tri=(vs-mid)*b.r.uniform(.79,.981)+mid
                V=np.vstack((tri*18,tri*r))+center
                b.poly(V,[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'clinker',b.r.choice(['8f2820','bd361a','491c2a','ef4a16','ff7514']),emit=b.r.uniform(.24,.97))
            bm.free()
            for j in range(95):
                gem(point(j*137.5,b.r.uniform(18,27),55+b.r.uniform(-17,19)),b.r.uniform(.16,1.08),corona,1.82)
        # Throne of iron and an equatorial grate
        for i in range(6):
            with yaw(30+60*i):
                box((0,-1,40),(8,10,12),steel,'basalt',.7,col=True,t=.71)
                beam((0,2,40),(0,24,32),5,6,steel,M,.52,col=True)
                if not far:
                    beam((0,1,43),(0,24,34),1.34,1.28,flame,P,.08,1)
                    for j in range(3):
                        z=39-j*3.1
                        box((0,6+j*8,z),(6.54,1.33,7.75),'894135',M,.21)
                    disc((0,5,43),2.35,1,coal)
                    disc((0,5,43.57),1.72,.44,corona,P,e=1)
        ring((0,23,0),31,5,2.6,coal,n=12 if far else 48)
        for i in range(12):
            with yaw(i*30):
                with at((0,22,35)):
                    with yaw(90):
                        b.extr([(-14,29),(-6,20),(0,0),(5,-3),(1,18)],1.8, M,steel)
                if far:continue
                for a in (-1,1):
                    beam((a*.97,22,35),(a*.97,51,49),.43,.45,flame,P,e=1.1)
                disc((0,26,37),1.59,.65,'b87847')
                gem((0,27,37.6),1,corona)
        if not far:
            ring((0,24,0),32,4,.54,flame,P,48,.86)
            for i in range(24):
                with yaw(15*i):
                    beam((0,23,31),(0,15,14),.91,1.13,steel,M)
                    beam((0,15,14),(0,21,4),1.12,1.62,coal,M)
                    gem((0,15,14),1.24,flame)
            ring((0,15,0),14,4,1.03,steel,n=24)
            for j in range(8):
                with yaw(45*j):
                    for k in range(4):
                        gem((0,18+k*2,12.9-k*2),.72,corona,.94)
            # Crosswalks leading into the furnace
            for j in range(4):
                with yaw(90*j):
                    stairs((0,0,49),4,8,5,steel,M)
                    for a in (-1,1):
                        x=a*3
                        box((x,-.5,48),(1.29,11,1.25),steel,M,.13,col=True)
                        box((x,4.11,48.65),(.42,1.21,.17),flame,P,e=1.1)
                        light((x,5.43,48),1.55,corona)
                        beam((x,2.,49),(x,5.5,41),.15,.21,brass,M)
                    box((0,3.5,23),(5,1,36),steel,M,.12,col=True)
                    for x in (-2.35,2.35):
                        box((x,5.23,23),(.18,.21,36),brass,col=True)
                        box((x,4,23),(.16,.07,36),corona,P,e=1)
                        for k in range(9):
                            z=6+k*4.23
                            box((x,4.55,z),(.25,1.59,.28),coal)
                            if k%2==0:
                                box((x,-1,z),(.72,10,.72),steel,col=True)
                                gem((x,5.54,z),.39,flame,1.52)
                    for k in range(42):
                        box((0,4,5.5+k*.85),(4.21,.07,.62),'60536a')
                    b.mark('warm',(0,5,39))
            box((0,3.45,0),(11,1.1,11),steel,M,.27,col=True)
            spin((0,4,0),[(2.3,0),(2.3,.5),(1.17,.96),(1.17,2),(2.3,2.32)],'884836',M)
            light((0,7,0),1.82,corona)
            block((0,5,0),(3,2,3))
    for j in range(2):
        with piece(['ecliptic','meridian'][j],center):
            with at(r=(30 if j==0 else 76,23 if j==0 else -25,0)):
                r=[36,42][j]
                ring((0,0,0),r,2.84,3.8,steel,n=16 if far else 64)
                if not far:
                    for a in (-1,1):
                        ring((0,a*1.85,0),r,.56,.46,corona,P,64,1.13)
                        ring((0,a*.94,0),r+1.45,.33,.29,brass,n=64)
                    for i in range(24):
                        with yaw(15*i):
                            box((0,0,r),(1.38,4.78,3.48),'9c5439',M,.18)
                            gem((0,0,r+1.89),1.25,flame,1.3)
                            if i%6==0:
                                disc((0,0,r+1.89),2.6,.92,brass)
                                disc((0,0,r+2.44),1.94,.34,coal)
                                gem((0,0,r+2.64),1.57,corona,1.14)
@site
def hollow():
    lawn='659738';sand='fabc7d';red='a44533';cream='fff2bb'
    with piece():
        for i in range(7):
            y=5.8*i;r=32-i*2.49
            z=15-i*1.3
            # Sod roofs, the front cut off on a chord
            profile=[(x*r,u*r) for x,u in [(-.97,.45),(-1,-.08),(-.78,-.63),(-.4,-.91),(0,-1),(.4,-.91),(.78,-.63),(1,-.08),(.97,.45)]]
            profile[0]=(-r*.97,z-3);profile[-1]=(r*.97,z-3)
            b.prism(profile,-6 if not i else y-.14,y+5.5,'grass',['598635','749e45','679638'][i%3])
            box((0,y+2.66,z-1.5),(r*1.86,5.5,3.14),sand,'plaster',.18,col=i==0)
            if far:
                box((0,y+2.54,z+.14),(r*1.55,2.2,.41),lit,P,e=.65)
                box((0,y+5.45,z),(r*2,1.11,3),lawn,'grass')
                continue
            if not i:
                block((0,0,-2),(57,11,32))
                block((0,0,-21),(39,11,15))
            for a in (-1,1):
                box((0,y+2.8+a*2.46,z+.19),(r*1.91,.41,.59),dark,W)
            for j in range(-int((r-2)/6.6),int((r-2)/6.6)+1):
                with at((j*6.6,y,z)):
                    door=i==0 and j==0
                    c=red if (j+i)%2 else '36705a'
                    if door:
                        disc((0,2.33,.41),2.58,.85,dark,W,20)
                        disc((0,2.33,.89),2.23,.22,c,W,20)
                        disc((.87,2.25,1),.23,.31,brass)
                        disc((0,3.27,1),.61,.21,lit,P,12,.81)
                        block((0,2,.5),(4.6,4,1))
                        continue
                    disc((0,2.69,.12),2.21,.46,c,W,16)
                    disc((0,2.69,.41),1.86,.16,lit if j%3 else honey,P,16,.83)
                    for a in (-1,1):
                        box((a*2.93,2.7,.32),(.23,5.4,.5),oak,W)
                        box((a*.73,2.68,.52),(.13,3.5,.16),dark,W)
                    box((0,2.8,.52),(3.85,.17,.18),dark,W)
                    box((0,.91,.61),(4.21,.31,1.12),oak,W)
                    # tiny collections on the sills
                    if (j+i)%2:
                        for k in range(3):box((-.7+k*.38,1.43,.89),(.31,.85+k*.11,.41),[red,ink,lawn][k],W)
                    else:
                        rod((.22,1,.94),(.22,1.65,.94),.31,red,M,.49,6)
                        for a in (-1,1):rod((.29,1.6,.94),(.29+a*.45,2.08,.94),.21,lawn,'grass',.04,5)
            box((0,y+5.8,z-.61),(r*1.98,.79,5.21),lawn,'grass',.24)
            for a in (-1,1):
                for j in range(6):
                    x=a*r*cos(rad(j*18));zz=min(z-2,-r*sin(rad(j*18))+4)
                    oval((x*.98,y+3,zz),(5.88,4.16,6.14),['7eab42','568639',lawn][(i+j)%3],'grass',7)
                    if not i:block((x,1,zz),(6,6,7))
            if not far:
                edge=[(xx*1.05,zz*1.04) for xx,zz in profile]
                b.prism(edge,y+4.62,y+5.8,'grass','8db547')
                for j in range(7):
                    x=b.r.uniform(-r*.71,r*.71)
                    oval((x,y+6,z+.79),(1.53,.65,1.22),'74a937','grass',5)
        oval((0,40,-4),(19,4.5,14),lawn,'grass',7 if far else 16)
        for a,h in [(-1,57),(1,54),(0,59)]:
            x=a*8
            tube([(0,39,-3,4),(1,48,-4,3),(x,51,-3,2),(x+a,h,-3,1.6)],red,'brick',6 if far else 12)
            spin((x+a,h,-3),[(2.3,-1),(2.31,.19)],dark,W,6 if far else 12)
            if not far:
                for j in range(2):
                    tube([(x,51,-3,1.36),(x+a*4+3,53,-6+j*6,.92),(x+a*4+3,56-j,-6+j*6,.91)],'d46943','brick',8)
                    ring((x+a*4+3,56-j,-6+j*6),.96,.34,.63,brass,n=8)
        if not far:
            for a in (-1,1):
                for j in range(6):
                    with at((0,2.33,16),(0,0,a*(j+.5)*16)):
                        box((0,2.63,0),(.68,.34,.43),'bc7431',W,.06)
                box((a*2,5.17,16.6),(4.11,.46,2.1),dark,W,.09)
                light((a*3.13,2.68,15.91),1.38,lit,True)
                for j in range(8):
                    with at((a*(4+j*.54),0,18+j)):
                        box((0,.14,0),(.27,2.15,.22),oak,W,.07,col=True)
                        if j<7:beam((0,.65,0),(.54*a,.65,1),.16,.19,oak)
                        for k in range(3):
                            rod((a,.1,k*.29),(a,.96,k*.29),.06,lawn,n=4)
                            gem((a,.98,k*.29),.35,['ffd135','f9927b',cream][k],.2)
            disc((21,9,17),1.41,11,oak,W)
            box((21,.09,22),(18,.23,9),'62babc',P,.08,.34)
            block((21,.05,22),(18,.26,9))
            for x in (12,30):box((x,-.33,22),(.66,1.48,10),'896046',W,.16,col=True)
    with piece('mill',(21,9,21)):wheel(8.51,3,'974839',brass,12,True)
    with piece('vane',(0,57,-3)):
        rod((0,-1,0),(0,6,0),.36,brass)
        beam((-11,4,0),(12,4,0),.36,.41,brass,M)
        b.extr([(9,2),(13,4),(9,6)],.56, M,brass)
        # Explicit fans on both sides keep the swallowtail notch open.
        tail=[(-10,4),(-12,7),(-4,6),(-4,2),(-12,1)]
        panels=[(s,s+j,s+j+1) for s in (0,5) for j in range(1,4)]
        edges=[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
        b.poly([(x,y,z) for z in (-.235,.235) for x,y in tail],panels+edges,M,'378679')
        if not far:
            for i in range(4):gem((-5-1.4*i,4,.28),1,brass,.47)
            disc((0,4,0),1.1,.84,brass)
            disc((0,4,.45),.61,.16,honey,P,e=1)
angles_extra.update(cinder=(95,24,(6,57,0,12,35)),hollow=(64,17,(4,27,0,4,15)))


@site
def greywater():
    slate='475778';silver='a9c8d2';ice='ddf6ee';blue='274663';copper='de8945'
    with piece():
        # Long folded shank and splayed mooring toes
        leg=[(-7,-6,0,4),(-7,3,0,3.1),(-11,22,0,2.23),(-10,25,0,3.37),(-4,46,0,3.24)]
        tube(leg,slate,M,6 if far else 12)
        if not far:
            for p,q in zip(leg,leg[1:]):beam(p[:3],q[:3],p[3]*1.61,p[3]*1.61,slate,M,col=True)
            for j in [-1,0,1,3]:
                with yaw(90+j*36,(-7,0,0)):
                    tube([(0,1,0,2),(0,1,9,1.31),(1,.27,17,.88),(1,-6,18,.28)],blue,M,8)
                    block((0,-.68,8),(2.3,4,16))
                    for z in (6,11):light((0,2.36,z),.87,'ffbe57')
            oval((-10.5,24,0),(3.67,4,3.6),blue)
            for j in (-1,1):disc((-10.5,24,j*3.28),1.86,.55,brass)
            for y in (3,4.5,6):ring((-7,y,0),3.22,.36,.44,copper,n=12)
            tube([(-2,44,1,2.8),(8,35,1,2.18),(-5,32,2,1.89),(-21,36,3,1.32),(-27,42,4,.54)],slate,M,10)
        tube([(-41,49,0,1,2),(-27,51,0,7,9),(-10,51,0,12,14),(4,49,0,13,11),(13,51,0,7,8),(16,54,0,4,4)],silver,M,7 if far else 18,smooth=True)
        neck=[(5,50,0,9),(14,55,0,7.1),(16,61,0,6),(13,66,0,5.55),(5,73,0,4.6),(4,80,0,4.49),(9,87,0,4.72),(16,89,0,5.5)]
        tube(neck,ice,M,6 if far else 16,smooth=True)
        oval((17,89,0),(10,5.8,5.46),silver,M,6 if far else 16)
        tube([(21,89,0,3.42,3.1),(29,88,0,2.69,2.35),(50,85,0,.17,.16)],copper,M,5 if far else 12)
        tube([(15,92,0,3.62),(5,94,0,1.7),(-11,90,0,.16)],blue,'slate',5 if far else 10)
        if not far:
            tube([(25,88,0,2.77),(34,87,0,1.99),(50,85,0,.14)],brass,M,8)
            for a in (-1,1):
                tube([(25,88,a*2.73,.23),(35,86.79,a*1.79,.2),(50,85,a*.14,.09)],ink,n=5)
                tube([(22,91,a*4,1.2),(16,91,a*4.8,1.39),(6,91,a*3,1.16),(-8,85,a*3,.05)],blue,'slate',8)
                for r,z,c,e in [(2,5,blue,0),(1.39,5.31,brass,.77),(.76,5.58,ink,0)]:
                    disc((19,89.5,a*z),r,.55,c,P,e=e)
                gem((19.27,90,a*5.94),.39,ice)
                for i in range(8):
                    x,y,z,r=neck[i]
                    tube([(x-1,y,a*r*.89,.72),(x-4,y-3,a*r*.9,1.09),(x-6,y-6,a*r*.79,.09)],silver,M,6)
                tube([(x,y,z+a*r*.94,.26) for x,y,z,r in neck],silver,M,8)
                for j in range(8):
                    x,y,z,r=neck[j]
                    gem((x,y,z+a*r*1.03),.76,'acffff',.68)
                # imbricated slate flight feathers
                for row in range(3):
                    for i in range(11-row*2):
                        x=-24+i*2.79+row*3;y=51+row*3;z=(10.7+row+3*sin(pi*i/11))*a
                        u=15-row*3;d=5+i*.63-row*.96
                        tube([(x+3,y+3,z*.76,2,1.56),(x,y,z,3,1.81),(x-u*.63,y-d*.68,z,2.22,1.22),(x-u,y-d,z*.8,.16,.22)],[blue,slate,'7396ae','88abba'][row+i%2],'slate',8)
                        tube([(x,y,z+1.6*a,.26),(x-u*.63,y-d*.68,z+1.18*a,.17),(x-u,y-d,z*.8,.06)],silver,M,5,.22)
                for i in range(5):
                    tube([(-18,52,a*i*2,1.92),(-32,51,a*i*2.53,2.32),(-47+i,43+i,a*i*3,.12)],slate,'slate',7)
        box((-14,61,0),(27,2,20),blue,W,.3)
        if far:
            box((-15,65,0),(17,9,15),oak,W)
        else:
            cottage((-15,62,0),16,6.5,14,'f4d49b','396880')
            for a in (-1,1):
                box((-14,63.4,a*9.6),(27,.34,.31),brass)
                for k in range(8):
                    box((-27+k*3.7,62.7,a*9.6),(.33,1.6,.31),dark,W)
                    if k%2==0:light((-27+k*3.7,64,a*9.6),.86)
                for j in range(6):
                    x=8+j
                    tube([(x,54,a*5,1.08),(x+2,49,a*6,1.81),(x+1,42+abs(j-3),a*5,.14)],silver,M,7)
            rod((-24,61,-5),(-24,81,-5),.29,oak,W)

            with at((-24,0,-5)):b.extr([(0,80),(-10,78),(0,76)],.2,F,'e1593c')
            # dock, fenders, capstans & a narrow skiff
            box((-6,1,10),(24,1,5),oak,W,.13,col=True)
            stairs((1,0,16),1.5,3.5,4,oak,W)
            for i in range(7):
                x=-17+i*3.7
                box((x,-1.7,8),(.71,9,.71),dark,W,.11,col=True)
                light((x,3.17,8),.86,lit,i in (0,3,6))
                ring((x,2.32,8),.8,.26,.41,brass,n=10,vertical=True)
            for i in range(21):
                box((-17.42+1.14*i,1.51,10),(1.1,.08,5.2),oak if i%2 else 'ddad6a',W,.022)
            for a in (-1,1):
                x=1+a*3
                box((x,-.98,12),(.49,9.99,.5),blue,W,.05,col=True)
                beam((x,4,12),(x,4,14),.27,.31,oak)
                light((x,3.44,13.73),1.12)
                for j in range(3):ring((x,1.86+j*.23,12),.42,.17,.15,honey,W,10)
            for i in range(4):
                x=-7-i*1.56
                spin((x,1.52,10),[(.57,0),(.71,.87),(.56,1.56)],oak,W,10)
                for y in (1.73,2.86):ring((x,y,10),.66,.12,.11,blue,n=10)
                block((x,2.2,10),(1.1,1.6,1.1))
            with at((-11,0,15)):
                tube([(-6,1,0,.37,.15),(-3,.27,0,.77,1.41),(2,.27,0,.78,1.52),(5,1,0,.38,.14)],'a75231',W,10)
                for i in range(4):box((-3+i*1.65,1.05,0),(.52,.2,2.49),oak,W)
                block((0,.3,0),(9,1.7,2.34))
                beam((-2,.84,-2.36),(1,1.61,2.78),.12,.14,oak)
                beam((1,1.61,2.78),(1.7,1.79,3.96),.57,.14,copper)
    with piece('lamp',(43,86,0)):
        rod((0,0,0),(0,-11,0),.26,brass)
        spin((0,-15,0),[(2,-5),(3.6,-2),(3,3),(1,5)],lit,P,6 if far else 12,1.34)
        if not far:
            spin((0,-11,0),[(4,-1),(1,1),(.39,2)],blue,M)
            spin((0,-20,0),[(.27,-3),(2,-.4),(2.61,0)],brass,M)
            for i in range(6):
                with yaw(60*i):tube([(0,-20,2,.19),(0,-17,3.61,.19),(0,-12,3,.19)],blue,n=6)
            b.mark('warm',(0,-15,0))
    with piece('fish',(-24,40,0)):
        rod((0,2,0),(0,-9,0),.22,brass)
        for j in range(5):
            with yaw(j*72):
                h=-14-j*2.4
                beam((0,-8,0),(0,-8,9),.24,.22,brass)
                rod((0,-8,9),(0,h,9),.137,brass,n=5)
                with at((0,h,9)):
                    if far:box((0,0,0),(6,2,1),silver)
                    else:
                        oval((0,0,0),(3.8,1.6,.83),silver,M,10)
                        b.extr([(-5.4,-1.86),(-2.45,0),(-5.4,1.86)],.57,M,slate)
                        for a in (-1,1):
                            gem((2,.23,.78*a),.58,lit,1.1)
                            for k in range(3):gem((-1.75+k*.89,0,.76*a),.55,ice,.74)

@site
def kingsfold():
    hedge='346241';lime='80ac40';fern='4f8736';dusk='214941';rose='ec7463'
    with piece():
        for s in (-1,1):
            box((s*15,12,0),(20,36,33),hedge,'forest',1.37,col=True)
            if not far:
                for j in range(5):
                    box((s*15,3+j*6,0),(20.7,3.6,34),fern,'grass',.8)
        box((0,21,0),(13,18,33),hedge,'forest',1.1,col=True)
        for x,z,r,h in [(-24,15,8,39),(24,15,8,36),(-21,-12,9,48),(21,-12,9,43),(0,-10,11,38)]:
            spin((x,0,z),[(r,-6),(r,h-7),(r+1,h-5),(r+1,h)],fern,'forest',6 if far else 16)
            if far:continue
            block((x,h*.5-3,z),(r*1.73,h+6,r*1.73))
            for y in (2,5,h-8,h-5,h):
                ring((x,y,z),r if y<h-6 else r+.94,.9,1.19,lime,'grass',16)
            for j in range(8):
                with yaw(45*j,(x,0,z)):
                    box((0,h+1.57,r-.4),(4.1,4.6,3.81),hedge,'forest',.56)
                    box((0,h+3.62,r-.4),(4.3,1,4.1),lime,'grass',.34)
                    for y in (11,h-12):
                        box((0,y,r),(2,4,.52),dusk,W,.13)
                        box((0,y,r+.29),(.71,3.23,.14),lit,P,e=.83)
                        gem((0,y+1.49,r+.22),.94,honey,.83)
                    for y in range(7,int(h-8),6):
                        b.rock((1.5,y,r-.15),(1.31,2,.87),'grass',hedge,1,cuts=0)
        if not far:
            for x in range(-16,17,4):
                box((x,31,16),(2.9,3.5,3.12),lime,'grass',.46)
                for y in (17,25):
                    gem((x,y,16.5),2.53,dusk,0,'grass')
                    gem((x,y,17),1.26,brass,.42)
            for a in (-1,1):
                for j in range(6):
                    y=11+2.3*j
                    oval((a*(5.3-j*.79),y-j*1.24,16.8),(1.86,2.11,1.7),lime,'grass',7)
                for z in (-14,-6,2,10,17):
                    box((a*4.81,6,z),(.68,12,.95),dusk,W,.12,col=True)
                    light((a*4.16,3.5,z),1.35,lit,z in (2,17))
                ladder((a*13,0,24.6),34,2,14)
                for k in range(6):
                    z=21+k*2.3;x=a*(5.5+k*.67)
                    oval((x,.74,z),(1.55,1.59,1.67),fern,'forest',8)
                    block((x,.68,z),(2.3,2,2))
                    for j in range(6):
                        with yaw(j*60,(x,1.66,z)):
                            b.rock((0,.2,1.02),(.47,.53,.52),P,rose if k%2 else 'ffcc66',1,cuts=0)
            # Giant pair of hedge shears, handles down
            with at((-23,0,30),(-19,0,-8)):
                for a in (-1,1):
                    beam((a*4,1,0),(0,11,0),.87,1.24,'9c5023',W,.13,col=True)
                    with at((a*4,2,0),k=(.75,1.37,1)):
                        ring((0,0,0),1.61,.68,.85,brass,n=12,vertical=True)
                    with at((0,0,a*.48)):
                        b.extr([(-a,10),(a,11),(-a*4,25),(-a*2,13)],.81,M,'c7e8cc')
                disc((0,11,0),1.31,2.3,brass)
                disc((0,11,1.21),.62,.41,ink)
            for z in (-15,-6,2,10,16):
                box((0,11.63,z),(10.5,.87,.93),dark,W,.09)
                for a in (-1,1):
                    beam((a*4.76,7.99,z),(a*2.32,11.62,z),.56,.78,oak,W)
            for j in range(8):
                with at((0,0,28-j*5),(0,j%2*6-3,0)):
                    box((0,.049,0),(6.62,.18,4.52),'d6c1a0',S,.06,col=True)
        # Curled stag bedded down on the parapet
        oval((0,37,5),(20,9,10),lime,'grass',6 if far else 16)
        tube([(9,37,7,7),(12,47,7,6),(8,51,9,4)],fern,'forest',6 if far else 12)
        oval((5,51,11),(8,5.2,5.2),lime,'grass',6 if far else 12)
        oval((-1,48,13),(5.4,3,3.61),fern,'forest',6 if far else 12)
        if not far:
            oval((-5,48,13),(2,1.98,3),dusk,'forest')
            for a in (-1,1):
                tube([(18,38,5+a*5,3.43),(9,36,5+a*9,2.82),(-1,36,5+a*9,1.2)],fern,'grass')
                tube([(0,51,11+a*4,.23),(3,50,11+a*5.18,.4),(5,51,11+a*5.14,.21)],dusk,'forest',7)
                tube([(10,52,11+a*3,1.4),(15,54,11+a*5,2.2),(18,57,11+a*7,.11)],lime,'grass',7)
            oval((-12,37,11),(7.8,6.8,5.7),fern,'grass')
            tube([(-16,39,5,3),(-22,43,6,2),(-25,47,6,.17)],lime,'grass')
            for i in range(10):
                gem((11+1.5*sin(i*.43),42+i*.56,13.1),.83,honey,.83)
        for a in (-1,1):
            tube([(8,53,11+a*2,1.61),(6+a*4,59,11+a*5,1.29),(5+a*10,63,10+a*8,1.08),(5+a*14,70,10+a*10,.16)],brass,M,5 if far else 10)
            for j in range(3):
                x=6+a*(4+j*3);y=59+j*2;z=11+a*(5+j*1.5)
                rod((x,y,z),(x-a*1.7,y+6,z+a*2),.83,brass,M,.13,4 if far else 8)
                if not far:light((x-a*1.7,y+6,z+a*2),.97,honey)
    with piece('clip',(23,29,24)):
        disc((0,0,-2),3.14,6,dusk,n=6 if far else 16)
        if not far:
            disc((0,0,-5.2),2.72,.82,brass)
            disc((0,0,-5.66),1.88,.43,ink)
            gem((0,0,-6),1.36,lit)
        beam((0,0,0),(10,9,0),1.6,1.76,brass,M,.16)
        beam((10,9,0),(17,-5,0),1.5,1.76,'944728',M,.16)
        if not far:
            for x,y in [(0,0),(10,9),(17,-5)]:
                disc((x,y,0),2.13,2.42,ink)
                disc((x,y,1.38),1.6,.51,brass)
                gem((x,y,1.66),1.03,lit,1)
                for j in range(12):
                    with at((x,y,0),(0,0,j*30)):box((0,2.16,0),(.66,.79,2.23),brass)
            for a in (-1,1):
                with at((17,-5,a*.29)):b.extr([(-a,0),(a,0),(a*4,-10),(a*.46,-5)],.57,M,'d4e0cd')
angles_extra.update(greywater=(96,14,(5,24,-7,6,6)),kingsfold=(71,15,(3,36,0,7,17)))

# ---- review and export
def count(k):
    return sum(len(d['p']) for ds in k.values() for d in ds)
def study(country,shots):
    # Use the supplied preview shader and Blender glTF importer. Assemble at rest
    # before aiming the camera, and put the preview ground at actual grade.
    argv=sys.argv
    sys.argv=['preview.py','--']
    module=runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'))
    sys.argv=argv
    scene=bpy.context.scene
    quick='--quick' in args
    scene.cycles.samples=3 if quick else 5
    scene.cycles.max_bounces=2
    scene.render.threads_mode='AUTO'
    scene.render.image_settings.file_format='PNG'
    scene.view_settings.look='AgX - Medium High Contrast'
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    objects=[]
    for key,(obj,p) in parts.items():
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',filename(key)+'.glb'))
        for o in bpy.context.selected_objects:
            if o.type!='MESH':continue
            base=o.name.split('.')[0]
            if base not in ('mesh','far','det'):
                o.hide_render=True
                continue
            o.location=(p[0],-p[2],p[1])
            module['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for s in o.material_slots:s.material=module['material']('surface')
            objects.append((o,base=='far'))
    bpy.ops.mesh.primitive_plane_add(size=5000)
    g=bpy.context.object;mat=bpy.data.materials.new('Ground');mat.use_nodes=True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.102,.12,.12,1);g.data.materials.append(mat)
    world=bpy.data.worlds.new('Sky');scene.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('light','SUN');sun.angle=.065
    ob=bpy.data.objects.new('light',sun);scene.collection.objects.link(ob);ob.rotation_euler=(rad(44),0,rad(-33))
    cam=bpy.data.cameras.new('Camera');co=bpy.data.objects.new('Camera',cam);scene.collection.objects.link(co);scene.camera=co
    h,ang,foot=angles[country]
    for v in shots:
        night=v=='night'
        for o,f in objects:o.hide_render=f!=(v=='far')
        world.node_tree.nodes['Background'].inputs[0].default_value=(.019,.032,.081,1) if night else (.38,.51,.76,1)
        sun.energy=.37 if night else 3.65
        sun.color=(.5,.68,1) if night else (1,.92,.8)
        w=(360 if quick else 640 if v in ("hero","night") else 448) if v!='far' else 160
        scene.render.resolution_x=scene.render.resolution_y=w
        d={'back':ang+158,'side':ang+81,'front':0,'night':ang-28}.get(v,ang)
        radius=600 if v=='far' else 80 if v=='front' else 80+max(0,h-75)*.51
        altitude=h*(.65 if v=='back' else .43) if v!='far' else 1.7
        if v=='foot':
            x,z,xx,yy,zz=foot
            co.location=(x,-z,1.72);target=(xx,-zz,yy);cam.lens=19
        else:
            x,y,z=point(d,radius,altitude)
            co.location=(x,-z,y);target=(0,0,h*.49)
            cam.lens=(.78 if v=="side" and country in ("greywater","amberwood","cinder") else 1)*36*radius/(h*(4 if v=='far' else dict(ironmoor=1.61,amberwood=1.76,cinder=2.04,hollow=1.79,kingsfold=1.96,jadewater=1.91,emberfall=1.94,mossgrave=1.61).get(country,1.49)))
        if v=='front' and country in ('jadewater','emberfall','cinder'):
            cam.lens*=.76
        if v=='hero' and country in ('emberfall','jadewater','cinder','ironmoor'):
            cam.lens*=.88 if country=='emberfall' else .95
        co.rotation_euler=(mathutils.Vector(target)-co.location).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath=os.path.join(out,filename('')+'_'+v+'.png')
        bpy.ops.render.render(write_still=True)
angles=dict(amberwood=(82,20,(6,13,0,9,-6)),blossom=(85,24,(6,29,0,8,10)),ironmoor=(91,33,(4,28,0,13,5)))
angles.update(angles_extra)
def filename(key):
    return 'lm_'+country+('_'+key if key else '')
if __name__=='__main__':
    shots=next((x.split('=')[1].split(',') for x in args if x.startswith('--shots=')),[])
    for country,fn in jobs.items():
        if any(not x.startswith('--') for x in args) and country not in args:continue
        parts={};b=None
        for far in (False,True):fn()
        near=sum(count(q.k)+count(q.detv) for q,p in parts.values())
        low=sum(count(q.farv) for q,p in parts.values())
        print('COUNTS',country,near,low,sum(len(q.col) for q,p in parts.values()),flush=True)
        assert sum(len(q.anchor) for q,p in parts.values())<=4
        assert all(len(c)==12 for q,p in parts.values() for c in q.col)
        for key,(q,p) in parts.items():
            for mesh in [q.k,q.farv]:
                assert all(np.isfinite(d[k]).all() for d in mesh['s'] for k in ('p','n','uv','u2','c'))
        if '--check' in args:continue
        if '--quick' not in args:assert near<=32000 and low<=1000
        for key,(q,p) in parts.items():
            assert count(q.farv)>0
            pos=np.concatenate([d['p'] for d in q.k['s']]).reshape(-1,3)
            print('BOUNDS',filename(key),pos.min(0).round(1)+p,pos.max(0).round(1)+p,count(q.k),count(q.farv),flush=True)
            if "--review" not in args:q.save(filename(key),0 if '--quick' in args else (7 if key else 11),16,ground=not key)
        if shots:study(country,shots)
    if '--sheets' in args or ('hero' in shots and not any(not x.startswith('--') for x in args)):
        for view in ('hero','night','far','foot'):
            if view not in shots and '--sheets' not in args:continue
            w=160 if view=='far' else 384
            sheet=Image.new('RGB',(w*5,w*2))
            for i,country in enumerate(jobs):
                with Image.open(os.path.join(out,filename('')+'_'+view+'.png')) as im:
                    sheet.paste(im.resize((w,w),Image.Resampling.LANCZOS),(i%5*w,i//5*w))
            sheet.save(os.path.join(out,'all_'+view+'.jpg'),quality=95)

