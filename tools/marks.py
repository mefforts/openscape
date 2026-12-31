"""The ten signal places. Run in background Blender, optional -- [country ...] [draft]."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, norm, hexc
import numpy as np
from math import sin,cos,pi,tau,sqrt,atan2,degrees,ceil
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
A=np.array
O=(0,0,0)
M='brushed'; P='paint'; W='planks'; S='flagstone'; F='fabric'; G='gold'
gold='ffbd59'; honey='ffdc87'; copper='d47644'; green='348982'; dark='283443'
ink='202032'; oak='90503b'; flame='ffad46'; ice='80efff'; ivory='ffe4b0'
def polar(r,y,a):return A((r*sin(a),y,r*cos(a)))
def spin(b,i,n,phase=0):return b.at(O,(0,phase+360*i/n,0))
def tube(b,pts,r,c,l=M,n=7,e=0,flat=True,cap=True):
    rs=[r]*len(pts) if np.isscalar(r) else r
    b.loft([(p,t,t) for p,t in zip(pts,rs)],l,c,n,not flat,emit=e,cap=cap)
def rod(b,p,q,r,c=gold,l=M,n=6,e=0):
    tube(b,[p,q],r,c,l,n,e)
def gem(b,p,size,c,l=P,e=0,n=8,m=5):
    x,y,z=p;w,h,d=size
    b.loft([((x,y-h*cos(pi*i/m),z),w*sin(pi*i/m),d*sin(pi*i/m)) for i in range(m+1)],l,c,n,False,emit=e,cap=False)
def grid(b,v,c,l=M,e=0,back=False):
    a=A(v);p=np.stack([a[:-1,:-1],a[1:,:-1],a[1:,1:],a[:-1,1:]],2).reshape(-1,4,3)
    t=p[:,[0,1,2,0,2,3]].reshape(-1,3,3)
    if back:t=np.concatenate([t,t[:,::-1]])
    b.tri(t,None,None,l,c,emit=e)
def shell(b,profile,c,l=M,n=32,e=0):
    # From outer foot up the wall, across the lip, back down inside
    grid(b,[[polar(r,y,a) for r,y in profile] for a in np.linspace(0,tau,n+1)],c,l,e)
def band(b,r,y,w,h,c=gold,l=M,n=32,e=0):
    a=r-w/2;d=r+w/2;u=y-h/2;v=y+h/2
    shell(b,[(d,u),(d,v),(a,v),(a,u),(d,u)],c,l,n,e)
def disk(b,r,y,h,c,l=S,n=16,e=0):
    b.lathe([(r,y-h/2),(r,y+h/2)],l,c,n,smooth=False,emit=e)
def box(b,p,s,c,l=S,bev=0,solid=False,e=0):
    b.box(p,s,l,c,bev,emit=e)
    if solid:b.colbox(p,s)
def block(b,r,y0,y1,n=4):
    for i in range(n):
        with spin(b,i,2*n):b.colbox((0,(y0+y1)/2,0),(2*r*sin(pi/(2*n)),y1-y0,2*r*cos(pi/(2*n))))
def lamp(b,p,k=1,c=flame,warm=False):
    with b.at(p,k=k):
        b.lathe([(.46,0),(.48,.16),(.27,.36),(.32,.48)],M,dark,8,smooth=False)
        b.lathe([(.29,.46),(.38,.84),(.24,1.29)],P,c,8,smooth=False,emit=.95)
        b.lathe([(.46,1.24),(.43,1.38),(.2,1.54),(.05,1.83)],M,gold,8,smooth=False)
        for j in range(4):
            with spin(b,j,4):rod(b,(0,.4,.3),(0,1.3,.3),.043,dark,M,4)
        if warm:b.mark('warm',(0,.95,.55))
def stair(b,p,yaw,w,h,d,c,l=S,depth=.52):
    with b.at(p,(0,yaw,0)):
        N=ceil(h/.28)
        for i in range(N):
            box(b,(0,h*(i+1)/N-depth/2,-d*(i+.5)/N),(w,depth,d/N+.015),c,l,0,True)
def spiral(b,r,w,h,turns,c,l,rail,phase=0):
    # radial treads, overlap measured at outside edge
    N=max(ceil(h/.28),ceil(turns*40))
    da=tau*turns/N
    H=h/N
    for i in range(N):
        y=(i+1)*H
        with b.at(O,(0,phase+degrees((i+.5)*da),0)):
            box(b,(0,y-.38,r),(2*(r+w/2)*math.tan(da/2)+.018,.76,w),c,l,0,True)
            if i%5==0:
                box(b,(0,y+.36,r+w/2-.14),(.25,1.73,.26),rail,M)
                if i%20==0:gem(b,(0,y+1.37,r+w/2-.14),(.25,.41,.25),honey,P,1,5,2)
    for R in (r-w/2+.12,r+w/2-.14):
        path=[polar(R,h*t,tau*turns*t+math.radians(phase)) for t in np.linspace(0,1,ceil(turns*48)+1)]
        tube(b,[p+[0,-.68,0] for p in path],.26,rail,M,5)
        if R>r:tube(b,[p+[0,1.24,0] for p in path],.12,gold,M,5,.26)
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
        for k in (b.k,b.detv,b.farv):clean(k)
        hi+=count(b.k)+count(b.detv);lo+=count(b.farv)
        b.save(name+('_'+s if s else ''),0 if draft else 11,16,ground=not s)
    print(name,hi,lo,len(parts[''].col),'boxes',flush=True)
    assert hi<=32000 and lo<=1000, (name,hi,lo)

def thornwick(part,far):
    b=part();m=part('chimes',(0,48,0))
    bark='643439'; moss='45735b'; jade='61ffbb'
    # oblique conical bell, a rising ellipse tipped to the morning
    def v(a,t,off=0):
        r=6+27*t**2.65+off
        return polar(r,18+43*t-9*t**3*cos(a),a)+[0,0,4*t*t]
    def skin(t0,t1,off,c,l=M,e=0,reverse=False):
        grid(b,[[v(a,t,off) for t in (t0,t1)] for a in np.linspace(0,tau,9 if far else 49)],c,l,e,reverse)
    if far:
        b.lathe([(17,-6),(8,9),(6,20)],'bark',bark,8,smooth=False)
        for i in range(4):skin(i/4,(i+1)/4,0,green if i<3 else copper,reverse=True)
        for a in np.linspace(0,tau,9)[:-1]:rod(b,polar(22,-3,a),polar(5,22,a),3,moss,'bark',4)
        band(m,31,0,2,2,gold,n=12)
        tube(b,[polar(21,39*t,pi/10+3*pi*t) for t in np.linspace(0,1,33)],1.64,'bc8453',W,4)
        tube(b,[v(a,1) for a in np.linspace(0,tau,17)],1.4,gold,M,3)
        for i in range(12):
            with spin(m,i,12):m.lathe([(1.6,-12+3*(i%2)),(.35,0)],M,gold,4,(0,0,31),emit=.32)
        return
    b.lathe([(15,-6),(12,1),(8,8),(6,16),(6,20)],'bark',bark,16,smooth=False)
    block(b,10,-6,5);block(b,7,5,23);block(b,10,23,38)
    for i in range(14):
        t=i/14;u=(i+1)/14
        skin(t,u,0,['36796c','449987','337268'][i%3] if i<11 else copper)
        skin(u,t,-.85,['783833','9b4832','c36938','ee9945'][i//4],M,.08)
    for t,w,c,e in ((.25,.35,gold,0),(.54,.44,honey,.45),(.73,.35,gold,0),(.92,.8,gold,.25),(1,1.52,gold,.15)):
        tube(b,[v(a,t) for a in np.linspace(0,tau,49)],w,c,M,8,e,cap=False)
    for i in range(12):
        a=i*tau/12
        foot=polar(18+3*sin(a*3),-6,a)
        root=[foot,polar(15,0,a),polar(10,3,a+.2),polar(7,9,a+.38),polar(6,15,a+.21),v(a,0)]
        tube(b,root,[3.8,3.3,3,2.6,2,1.7],('794039',bark,'864334')[i%3],'bark',9)
        with spin(b,i,12):
            b.colbox((0,-1,14),(5,6,6))
            if i%2==0:
                tube(b,[(0,4,11),(-1,2,17),(-3,1,21),(-4,-3,25)],[1.8,1.5,1,.3],moss,'bark')
                lamp(b,(-2,1.67,19.6),1.35,jade)
        for s in (-1,1):
            path=[v(a+s*t*.89,t,.45+s*.48*sin(t*10.7)) for t in np.linspace(0,1,14)]
            tube(b,path,np.linspace(1,.32,14),bark if s<0 else '92503a','bark',6)
        tube(b,[v(a,t,.67) for t in np.linspace(.53,1,10)],np.linspace(.24,.76,10),gold,M,6)
        tube(b,[v(a,t,-1) for t in np.linspace(.3,1,11)],.21,jade,P,5,.86)
        gem(b,v(a,1),(1.48,2.35,1.48),green,M)
        gem(b,v(a,1,1),(1,1.35,1),jade,P,.8)
        rod(b,v(a,.84),polar(31,49,a),.36,gold)
        with spin(m,i,12):
            y=-10-5*(i%3)
            for j in (-1,1):rod(m,(j*1.8,0,31),(0,-3,31),.14,dark)
            m.lathe([(1.85,y),(1.9,y+.55),(1.21,y+1.5),(.91,-4),(.65,-3),(.2,-2.6)],M,gold,10,(0,0,31),smooth=False)
            m.lathe([(1.38,y+.8),(1.26,y+1.32)],P,jade,10,(0,0,31),emit=1)
            rod(m,(0,y,31),(0,y-2.5,31),.17,gold)
            gem(m,(0,y-2.45,31),(.76,1.65,.76),jade,P,.9,6,2)
    band(m,31,0,1.6,1.4,green,n=48);band(m,31.8,0,.2,.41,gold,n=48,e=.55)
    with b.at(polar(21,0,pi/10),(0,18,0)):
        box(b,(-2,-3,0),(6,6,6),oak,W,.14,True)
        for s in (-1,1):lamp(b,(-4,0,2.63*s),1.27)
    with b.at(polar(21,39,1.6*pi),(0,288,0)):
        box(b,(2,-.65,0),(5,1.3,6),oak,W,.18,True)
        for s in (-1,1):
            lamp(b,(4,0,s*2.61),1.15,jade)
            rod(b,(4,-1,s*2),(0,-7,-10),.54,oak,W)
        tube(b,[(3,0,0),(3,1,0),(4,1.5,0),(5.3,1.68,0)],[.4,.23,.37,.98],gold)
        rod(b,(5.2,1.68,0),(5.33,1.7,0),.8,jade,P,8,1)
    spiral(b,21,5,39,1.5,'bc8453',W,green,18)
    for i in range(18):
        a=pi/10+i*pi/6;y=39*i/18
        rod(b,polar(7,max(-5,y-6),a),polar(22,y-.8,a),[1.13,.48],bark,'bark')
    for i in range(4):
        with spin(b,i,4,32):lamp(b,(0,0,25),1.6,flame,True)

def wheel(b,r,n,c,accent,far):
    with b.at(O,(90,0,0)):
        band(b,r,0,r*.14,r*.26,c,n=12 if far else 48)
        disk(b,r*.23,0,r*.46,c,M,6 if far else 16)
        if not far:
            for s in (-1,1):
                band(b,r,s*r*.13,r*.055,.2,accent,P,48,1.1)
                disk(b,r*.16,s*r*.236,.52,dark,M)
                gem(b,(0,s*r*.27,0),(r*.13,r*.11,r*.13),accent,P,.85)
    for i in range(n):
        with b.at(O,(0,0,360*i/n)):
            if far:box(b,(0,r*.6,0),(r*.12,r,.9),accent,P,e=.4);continue
            for s in (-1,1):
                tube(b,[(0,r*.17,0),(s*r*.15,r*.61,0),(0,r,0)],[.64,.47,.32],c,M,6)
            rod(b,(0,r*.19,0),(0,r*.96,0),.33,accent,P,5,.98)
            box(b,(0,r,0),(r*.18,r*.23,r*.34),c,M,.32)
            gem(b,(0,r,r*.17),(.68,1,.68),accent,P,.9,6,2)

def highwinter(part,far):
    b=part(); m=part('wheel',(-3,66,4.5))
    stone='546886'; snow='edfaff'; blue='35a0cd'
    wheel(m,13.4,12,'619ec1',ice,far)
    for s in (-1,1):
        x=s*30
        if far:box(b,(x,42,0),(16,96,18.8),stone)
        else:
            with b.at((x,0,0)):
                box(b,(0,37,0),(15.8,86,19),stone,'castle',.7,True)
                for y in range(0,91,15):
                    box(b,(0,y,0),(18,2,21),dark,'castle',.28)
                    box(b,(0,y+1,0),(18.4,.81,21.3),snow,'snow',.19)
                    if y>=75:continue
                    for j in (-1,1):
                        box(b,(j*6.1,y+7.5,0),(2.6,14,21), '8797ad','castle',.32)
                        box(b,(0,y+7,j*9.53),(5,10,.4),dark,'castle',.18)
                        box(b,(0,y+7,j*9.82),(1,7,.28),ice,P,e=.86)
                        gem(b,(0,y+10,j*9.9),(1.36,2,.56),honey,P,.85,6,2)
                for i in range(8):
                    with spin(b,i,8):
                        with b.at((0,0,12),(12,0,0)):
                            b.lathe([(3,-7),(3.6,2),(1.62,8+i%3*3),(.1,11+i%3*3)],P,'91e1fa',6,smooth=False)
                block(b,13,-6,5)
        for i in range(2 if far else 9):
            t=i/(2 if far else 9);a=t*pi/2;u=(i+1)*pi/(4 if far else 18)
            def arch(r,d):return (s*r*cos(d),73+r*sin(d))
            b.extr([arch(22,a),arch(22,u),arch(32,u),arch(32,a)],20, 'castle',stone if i%2 else '7285a0')
            if not far:
                for j in (-1,1):
                    with b.at((0,0,10*j)):
                        for R,w,c in [(22,2.6,'9aacc3'),(25,.56,ice),(30,1.4,dark)]:
                            b.extr([arch(R,a),arch(R,u),arch(R+w,u),arch(R+w,a)],.93,M,c,emit=.87 if c==ice else 0)
    for s in (-1,1):
        # spandrel between arch, buttress and trough
        b.extr([(s*24,93),(s*30,73),(s*38,73),(s*38,93)],19.5,'castle',stone)
    box(b,(-6,99,0),(88,12,20.65),stone,'castle',0 if far else .65,not far)
    box(b,(-5,106,0),(87,2.4,21),snow,'snow')
    if not far:
        rod(b,(-3,66,-3),(-3,66,7.8),2.34,dark)
        for s in (-1,1):
            rod(b,(-3,66,-2),(-3+s*11,96,-2),[1.2,2],dark)
            rod(b,(-3,66,-.86),(-3+s*11,96,-.86),.27,ice,P,6,.74)
        for i in range(13):
            x=-46+6.7*i
            box(b,(x,108,-9),(6,4+sin(i)*1.8,3),stone,'castle',.35)
            if x>0:box(b,(x,108,9),(6,4,3),stone,'castle',.35)
            rng=b.r
            for j in range(3):
                rod(b,(x+j*1.6,106,10),(x+j*1.6,104-rng.uniform(3,15),10),[1.35,.06],snow,P)
        with b.at((33,0,-1)):
            spiral(b,21,6,90,3.75,'b5d7ec','snow',stone,180)
            for i in range(60):
                a=pi+i*pi/8;y=1.5*i
                rod(b,polar(8,y-5,a),polar(22,y-.9,a),[1.45,.58],dark)
        with b.at((33,0,-1)):
            box(b,(17,89,-3.94),(12,2,8),stone,S,.16,True)
            lamp(b,(13,90,-4),1.72)
        for j in range(6):
            with b.at((7+1.66*j,0,13-1.3*j),(0,37,0)):
                rod(b,O,(0,3+j*.76,0),[1.13,.06],'8aeaff',P,5,.26)
                b.colbox((0,1,0),(1.72,3,1.76))
        for j in range(5):
            box(b,(-50-j*.8,94+2.5*j,0),(4+j*1.5,2.55,19-j),stone,'castle',.24)
            rod(b,(-51-j*1.8,105,4),(-52-j*1.8,93-3*j,4),[2,.09],ice,P,5,.24)
        for x in (-38,-33,0,5):lamp(b,(x,0,30),1.65,flame,True)
    # Split frozen fan. Its crest folds over the near parapet.
    for i in range(4 if far else 19):
        t=i/(3 if far else 18);x=-34+29*t;z=16+2.7*sin(i*2.1)
        path=[(x,106,2),(x,106,10),(x,101,z),(x-1,78,z+2),(x-4,28,z+5),(x*1.18,8,z+10),(x*1.25,-6,z+18)]
        if far:tube(b,path,[6,6,6,6,6,9,12],blue,P,4)
        else:
            r=b.r.uniform(1.48,2.62)
            col=['6ecffc','baeeff','3c9ad6','e8ffff','8bdbee'][i%5]
            tube(b,path,[r,r*1.18,r,r*.83,r*1.2,r*1.67,r*2.5],col,P,7,.28 if i%4==1 else .06)
            for j in range(3):
                y=100-j*31+b.r.uniform(-6,3);u=z+4+(100-y)*.13
                rod(b,(x-j,y,u-2),(x-j-1,y-b.r.uniform(9,32),u+1),[r*.78,.05],col,P,5,.52 if i%5==0 else .13)
            b.rock((x*1.25,1,z+12),(6,6,7),'snow',snow)
            b.colbox((x*1.25,0,z+11),(6,9,10))
    if not far:
        for y in range(0,100,10):b.colbox((-21,y+4,24-y*.08),(34,10,8))
    else:
        tube(b,[A((33,0,-1))+polar(21,90*t,pi+tau*3.75*t) for t in np.linspace(0,1,54)],1.8,stone,S,3)

def band_at(b,p,r,c):
    with b.at(p):band(b,r,0,4,2,c,n=8)

def silk(b,p,length,w,c,tail=0,phase=0):
    # wavy pennon with a contrast selvage, tapering into a fork
    def pt(i,u):
        t=i/12;z=sin(t*9+phase)*w*.32*t
        return A((length*t-abs(length)*.13*(1-abs(u))*max(0,6*t-5)*np.sign(length),w*(u*.5*(1-.28*t)-.35+sin(t*6+phase)*t*.32)-tail*t*t,z))
    with b.at(p):
        for a,d,col in [(-1,-.78,gold),(-.78,.75,c),(.75,1,ivory)]:
            grid(b,[[pt(i,k) for k in (a,d)] for i in range(13)],col,F,.14,True)
def frostmarch(part,far):
    b=part();m=part('lantern',(-30,29,0))
    rock='52617c';pale='adc5cd';wine='9c223e'
    for s in (-1,1):
        with b.at((0,0,s*9)):
            path=[(-47,8,0),(-43,3,0),(-36,1.5,0),(-12,1.5,0),(-6,3,0),(-4,7,0),(-6,10,0),(-9,9,0)]
            tube(b,path,1.6,rock,'marble',4 if far else 9)
            if far:continue
            tube(b,[A(p)+[0,0,1.46*s] for p in path],.25,gold,M,6,.35)
            for x in (-40,-29,-17):
                box(b,(x,4.2,0),(3.5,6,2.4),dark,M,.32,True)
                for j in (-1,1):rod(b,(x,3,0),(x+5*j,7.7,0),.62,gold)
            box(b,(-26,-2.1,0),(36,8,2.86),rock,'marble',.31,True)
            with b.at((0,0,s*1.3)):
                rim=[(-45,24),(-40,23),(-29,16),(-14,14),(-10,18)]
                for (u,h),(v,k) in zip(rim,rim[1:]):
                    b.extr([(u,9),(u,h),(v,k),(v,9)],2,'marble',rock)
                tube(b,[(-45,25,0),(-39,23,0),(-30,16,0),(-17,15,0),(-12,18,0)],1.05,gold)
                for j in range(3):
                    with b.at((-41,17.2+j*1.64,s*1.15),(0,0,-19),1-j*.17):
                        gem(b,O,(3.26,.68,.24),gold,M,.19,8,3)
                for y in (9.62,14.38):rod(b,(-44,y,s*1.01),(-12,y,s*1.01),.24,gold)
                for i in range(7):
                    x=-41+4.25*i
                    with b.at((x,12,1.15*s),(0,0,45)):
                        box(b,O,(2.85,2.85,.44),gold,M,.14)
                        box(b,(0,0,.29*s),(2.28,2.28,.32),wine,F)
                        gem(b,(0,0,.45*s),(.57,.57,.31),honey,P,.8,6,3)
            for j in range(7):
                x=-42+j*5
                b.rock((x,-1,s*2),(4,4,4),'snow','bdedff')
                rod(b,(x,-2,s*3),(x+1,3+j%3,s*5),[1.42,.07],ice,P,6,.18)
    box(b,(-28,8,0),(36,5,21),pale,'marble',0 if far else .64,not far)
    box(b,(-42,16,0),(6,16,20.75),rock,'marble',0 if far else .52,not far)
    for s in (-1,1):
        if far:
            rod(b,(-42,16,s*8),(-42,31,s*8),.4,gold,M,3)
            grid(b,[[(-42,31,s*8),(-42,26,s*8)],[(-53,30,s*8),(-52,26,s*8)]],wine,F,.25,True)
            rod(b,(-44,24,s*10),(-15,13,s*10),1,gold,M,3)
            rod(b,(-16,10,s*10),(37,7,s*10),.53,gold,M,3)
        tube(b,[(-33,9,10*s),(-30,26,5*s),(-30,31,0)],[.88,.69,.64],gold,M,5)
        if not far:
            tube(b,[(-36,23,8*s),(-29,26,8*s),(-26,29,6*s),(-30,31,0)],.53,gold)
            rod(b,(-42,23,8*s),(-42,32,8*s),.28,gold)
            silk(b,(-42,31,8*s),-11,5,wine,1,s)
            for x in (-39,-15):lamp(b,(x,15 if x==-15 else 23,s*8),2,flame,True)
            tube(b,[(-16,11,s*10),(-4,8,s*10),(9,7,s*10),(23,7,s*10),(38,8,s*10)],.38,gold,'leather')
    rod(m,O,(0,-4,0),.38,dark)
    gem(m,(0,-7,0),(3.1,4.4,3.1),flame,P,.95,5 if far else 10,3 if far else 6)
    if not far:
        for y in (-10,-4):disk(m,2.65,y,1.3,gold,M)
        for i in range(6):
            with spin(m,i,6):tube(m,[(0,-10,2),(0,-7,3.15),(0,-4,2)],.22,dark)
        for x in (-34,-24):
            box(b,(x,11,0),(3,2.3,17),wine,F,.4,True)
    for i in range(3):
        for s in (-1,1):
            with b.at((4+i*15,0,s*6),(0,-3*s,0)):
                if far:
                    box(b,(0,6,0),(10,5,6),pale)
                    box(b,(5,9,0),(5,6,5),rock)
                    for j in (-1,1):
                        rod(b,(4,11,j*2),(3,17,j*3),[1.6,.1],gold,M,3)
                        box(b,(3.6*j,2,0),(2.9,5,4),rock)
                    rod(b,(7,8,0),(9,4,0),[1.66,.36],ivory,M,3)
                    continue
                # carved musk-oxen with blade tusks and a layered stone ruff
                gem(b,(0,6,0),(6.5,4.2,3.68),pale,'marble',12,7)
                b.colbox((0,5.8,0),(10,6,6))
                for j in (-1,1):
                    for k in (-1,1):
                        x=3.42*k;z=j*1.88;shift=.81*j*k*s
                        tube(b,[(x,6,z),(x+.4,3,z),(x+shift,.9,z),(x+shift,-1,z)],[1.66,1.14,.86,1.21],rock,'marble')
                        box(b,(x+shift,-2.3,z),(2.1,7.4,2),dark,'marble',.19,True)
                        rod(b,(x+shift,1,z),(x+shift,1.46,z),1.22,gold)
                    tube(b,[(4,10,j*1.65),(3,12,j*3),(1,14,j*3.4),(2,16,j*3.2),(5,18,j*2.7)],[1.35,1.16,.92,.61,.04],gold,M,7)
                    tube(b,[(6,8,j*1.45),(7,5,j*2),(9,4,j*2.33),(10,6,j*2.5)],[.86,.67,.39,.05],ivory,'marble')
                    for k in range(4):
                        tube(b,[(2-k,10-k*.38,j*1.46),(2-k,8-k*.25,j*3.52),(1-k,4,j*3.45)],[1.5,1.09,.05],rock,'marble',6)
                    gem(b,(6.18,10,j*2.12),(1.02,.65,.51),dark,'obsidian',0,6,3)
                    gem(b,(6.38,10,j*2.32),(.76,.29,.41),flame,P,1,6,3)
                    rod(b,(-2,6,j*3.56),(1,7,j*3.62),.33,wine,'leather')
                    lamp(b,(-1,6,j*3.58),.92)
                gem(b,(3,9,0),(3.9,4.4,3.51),rock,'marble',10,6)
                gem(b,(5.35,9.65,0),(2.41,2.6,2.56),pale,'marble')
                gem(b,(7,7.66,0),(1.55,1.47,1.88),dark,'marble')
                for k in range(3):
                    with b.at((3.8-k*1.4,11.92-k*.34,0),(0,0,24)):
                        gem(b,O,(1.4,1.85,.52),gold,M,0,6,3)
                for j in (-1,1):
                    rod(b,(j*3.42,1,j*1.88),(j*4.2,-5,j*2.55),[1.35,2.23],ice,P,5,.24)
                with b.at((0,6,0),(0,0,90)):
                    band(b,4.12,0,.48,1.55,wine,F,12)
                    band(b,4.37,0,.16,.36,gold,M,12)


def stormcrown(part,far):
    b=part();m=part('heart',(0,86,0));q=part('orbit',(0,86,0))
    arc='81edff'; core='ae83ff'; black='31314e'
    gem(m,O,(16,21,16),core,P,.98,6 if far else 12,3 if far else 7)
    with q.at(O,(29,0,0)):
        band(q,25,0,2,2.1,gold,n=10 if far else 48,e=.42)
        if not far:
            band(q,26,0,.3,.77,arc,P,48,1.8)
            for i in range(12):
                with spin(q,i,12):
                    gem(q,(0,0,25),(1.78,4,1.78),copper,M,6,2)
                    gem(q,(0,0,26),(1.22,1.8,1.35),arc,P,6/5,6,2)
    if not far:
        for i in range(7):
            with spin(m,i,7):
                tube(m,[(0,-23,1),(2,-12,12),(0,0,15),(-2,12,12),(0,23,1)],[.3,3,4.2,3,.3],black,'obsidian',6)
                tube(m,[(0,-17,9),(-1,0,19.1),(-2,16,10)],.48,arc,P,5,1.7)
                gem(m,(0,0,18.85),(1.7,4,1.7),gold,M,6/10,6,2)
    for i in range(7):
        with spin(b,i,7,180):
            h=130-23*sin(pi*i/7)
            path=[(0,-6,29),(0,15,31),(0,47,34),(0,h-31,45),(0,h-14,51),(0,h,51)]
            tube(b,path,[11,8,4,4.25,2.64,.1],copper,M,5 if far else 10)
            if far:
                tube(b,path[:3],[12.3,9.3,5.9],black,'basalt',4)
                gem(b,(0,h-11,51),(3.44,6,3.44),arc,P,1.2,4,2)
                continue
            tube(b,path[:3],[11,9.6,5.4],black,'basalt',9)
            b.colbox((0,7,30),(15,26,16))
            for s in (-1,1):
                tube(b,[(s*9,-6,35),(s*8,7,34),(s*4,22,33),(s*3,49,36),(s*3,h-30,48),(s*7,h-16,54),(s*8,h-9,55)],[4.2,3,2.5,1.65,1.9,1.1,.08],gold,M,6)
                tube(b,[(s*8,-3,26),(s*8,6,27),(s*3,21,26),(s*3,43,30),(s*3,h-29,41)],[1.2,1,.67,.62,.32],arc,P,5,1.5)
            for y,z,r in [(4,30,11.9),(16,31,10.4),(46,34,6.8),(h-29,46,6.5),(h-18,50,4.75)]:
                with b.at((0,y,z),(9,0,0)):
                    disk(b,r,y*0,2.5,green,M,10)
                    for s in (-1,1):disk(b,r+.14,1.35*s,.39,gold,M,10)
                    band(b,r+.11,0,.31,.59,arc,P,10,1.4)
            gem(b,(0,h-10,51),(3.18,6,3.18),arc,P,1.2,7,2)
            for s in (-1,1):
                with b.at((s*8,0,39),(0,s*22,0)):
                    b.lathe([(1.46,-6),(1.32,2),(.76,4),(.54,6)],M,green,7,smooth=False)
                    gem(b,(0,6,0),(.85,2.4,.86),arc,P,1.1,6,2)
                    b.colbox((0,1,0),(2,7,2))
                    for k in (1.3,3.5,5.4):disk(b,1.35-.1*k,k,.43,gold,M,8)
            for j in range(3):
                b.rock((j*6-6,1,38),(6,5+j,6),'basalt',black)
            lamp(b,(0,0,44),1.87,arc)
    for i in range(7):
        a=pi+tau*i/7;d=pi+tau*(i+1)/7
        def pt(t):
            return polar(46,130-23*sin(pi*t/7)-30,pi+tau*t/7)
        if far:
            tube(b,[pt(i),polar(42,60,(a+d)/2),pt(i+1)],1.65,arc,P,3,1.32);continue
        for j in range(2):
            path=[(1-t)*pt(i)+t*pt(i+1)+polar(j*3,(-18+j*8)*sin(pi*t)+(-1)**k*3*sin(pi*t),a+t*(d-a)) for k,t in enumerate(np.linspace(0,1,11))]
            tube(b,path,1.38-j*.68,gold if j==0 else core,M,6,.51+j*.86)
            if j==0:tube(b,[p+polar(1.15,.2,a+k*(d-a)/10) for k,p in enumerate(path)],.52,arc,P,5,2.2)
    if far:return
    disk(b,18,-2,8,black,'basalt',28);block(b,18,-6,2,8)
    for r in (17,13,9):
        band(b,r,2,.63,.18,gold,n=42)
        band(b,r-.58,2,.16,.16,arc,P,42,1)
    for i in range(7):
        with spin(b,i,7):
            stair(b,(0,0,23),0,6,2,6,'97889e')
            tube(b,[(0,2,6),(0,5,6),(0,10,8),(0,14,6)],[1.1,1,.6,.06],copper)
            gem(b,(0,10,8),(.9,1.6,.92),core,P,1)
    b.lathe([(4,2),(3,3),(2,6),(5,8)],M,green,14,smooth=False)
    block(b,3,2,8)
    gem(b,(0,9,0),(4,3.7,4),arc,P,.95)
    for i in range(4):
        with spin(b,i,4):lamp(b,(0,2,11),1.55,flame,True)

def hut(b,p,k=1):
    with b.at(p,k=k):
        box(b,(0,2.5,0),(6,5,6),'bb6441',W,.13,True)
        b.extr([(-4,4.9),(0,9.2),(4,4.9)],7.5,'slate','324964')
        box(b,(2,7,-1),(1,4,1),dark,'castle',.1)
        for s in (-1,1):
            for j in (-1,1):
                rod(b,(0,9.25,3.76*s),(j*4.32,4.6,3.76*s),.26,gold)
                box(b,(2.75*j,2.5,3*s),(.4,5,.36),oak,W)
                box(b,(1.87*j,2.6,3.07*s),(1.03,1.46,.18),flame,P,e=.9)
                box(b,(2.99*s,2.6,j*1.4),(.2,1.84,1.43),honey,P,e=.8)
            box(b,(0,1.6,3.07*s),(1.56,3.22,.24),dark,W,.09)
            gem(b,(0,6,3.8*s),(.68,.68,.19),honey,P,.9)
        lamp(b,(1.24,0,3.58))
def skerrow(part,far):
    b=part();m=part('boat',(28,44,5))
    iron='315165'; rust='bb6339'
    with b.at((0,85,0),(90,0,0)):
        band(b,11,0,6,8,iron,n=12 if far else 40)
        if not far:
            for s in (-1,1):
                band(b,11,s*4,.84,.36,gold,n=40)
                for i in range(16):
                    with spin(b,i,16):gem(b,(0,s*4,11),(.68,.37,.68),gold,M,.49,6,3)
    box(b,(0,36,0),(12,84,12),iron,M,0 if far else .82,not far)
    box(b,(0,66,0),(59,7,10),iron,M,0 if far else .72,not far)
    for s in (-1,1):
        with b.at(k=(s,1,1)):
            path=[(0,6,0),(13,8,0),(26,14,0),(37,23,0),(42,32,0)]
            tube(b,path,6,iron,M,5 if far else 10)
            b.extr([(31,32),(46,46),(51,24)],10,M,iron)
            if far:continue
            for z in (-1,1):
                tube(b,[(x,y,5.75*z) for x,y,_ in path],.47,rust,M)
                with b.at((0,0,z*5)):
                    b.extr([(35,31),(45,41),(48,26)],.57,M,green)
                    b.extr([(40,31),(45,38),(45,28)],.69,M,gold,emit=.3)
            for x,y in [(12,9),(23,14),(33,21),(42,28)]:
                b.colbox((x,y/2-1,0),(10,y+10,10))
            for j in range(3):
                for t in (-1,1):
                    gem(b,(9+j*3.8,66,5*t),(1.5,1.82,.62),rust,M,0,6,2)
                    gem(b,(9+j*3.8,66,5.55*t),(.51,.83,.22),honey,P,.67,6,2)
            for x in (19,27):
                box(b,(x,66,0),(2.1,8.2,11),rust,M,.31)
            box(b,(19,21,0),(20,1.3,14),oak,W,.2,True)
            for x in (12,19,26):
                for j in (-1,1):rod(b,(x,20.5,6*j),(x-3,9,3*j),.46,oak,W)
            hut(b,(14,21.65,-1),1.15);hut(b,(23,21.65,-2),.92)
            for x in (10,27):lamp(b,(x,21.65,6),1.31,flame,True)
            for i in range(5):
                x=22+i*6
                b.rock((x,-1,-1),(9,4+2*i,8),'cliff','54616b')
                b.colbox((x,-3+i,0),(6,7+2*i,11))
    # Chain falls across the back in alternating planes
    for i in range(9):
        x=-5-i*5;y=93-11.6*i;z=-7-i*5
        with b.at((x,y,z),(22,0,20)):
            with b.at(O,(0,90*(i%2),0)), b.at(O,(90,0,0),(1,1,1.52)):
                band(b,5.4,0,2.6,3.2,rust,n=6 if far else 16)
        if i>=7 and not far:b.colbox((x,y,z),(9,13,9))
    if far:
        rod(b,(28,66,5),(28,44,5),.62,gold,M,3)
        rod(m,O,(0,-5,0),.61,gold,M,3)
        for s in (-1,1):
            box(b,(s*19,21,0),(19,2,13),oak,W)
            for x in (14,23):
                box(b,(s*x,24,0),(7,5,7),rust,W,e=.23)
                b.extr([(s*x-4,26),(s*x,31),(s*x+4,26)],8,'slate',dark)
    if not far:
        for y in (6,14,53,61,71,75):
            box(b,(0,y,0),(13,2,13),rust,M,.32)
            box(b,(0,y+.38,0),(13.2,.25,13.2),gold,M)
        for s in (-1,1):
            box(b,(0,37,6*s),(3,40,.57),green,M,.18)
            for y in range(20,57,6):gem(b,(0,y,6.4*s),(1.45,2.6,.48),honey,P,.69,6,2)
            for i in range(26):
                x=i-12.5;y=21.58-2.05*cos(x*pi/25)
                box(b,(x,y-.21,9*s),(.96,.42,4.4),'b98051',W)
                b.colbox((x,y-.21,9*s),(1.006,.42,4.4))
                if i%4==0:box(b,(x,y+.48,10.92*s),(.23,1.6,.23),oak,W)
            for z in (7.14,10.92):
                tube(b,[(x,22.81-2.05*cos(x*pi/25),z*s) for x in range(-13,14)],.14,gold)
            for x in (-14,14):box(b,(x,21.1,7.5*s),(4,1,6),oak,W,.12,True)
        rod(b,(28,66,5),(28,44,5),.29,gold)
        stair(b,(18,0,43),0,4.6,21.58,33,'c78958',W)
        box(b,(18,21,8),(6,1.16,5),oak,W,.14,True)
        for s in (-1,1):
            x=18+2.16*s
            for y in (1.22,-.49):rod(b,(x,y,43),(x,y+21.58,10),.14 if y>0 else .38,gold if y>0 else oak,W)
            for j in range(12):
                z=43-3*j;y=21.58*j/11
                box(b,(x,(y-4.62)/2,z),(.47,y+7.38,.47),oak,W,0,True)
                if j%3==1:lamp(b,(x,y+1.38,z),.82)
                if j:rod(b,(x,y-6,z),(x,y-2.4,z+3),.21,oak,W)
        # Net shed beneath the western village, with a line of barrel hoops
        for s in (-1,1):
            x=-19+s*8.6
            box(b,(x,1.2,15.5),(.55,14.4,.56),oak,W,.09,True)
            lamp(b,(x,8.4,15.5),1.03)
            tube(b,[(x,6.3,15.5),(x,4.5,20.5),(x,1.4,23)],.17,gold)
            box(b,(x,.2,23),(.66,3,.67),oak,W,.09,True)
        for j in range(9):
            x=-28+j*2
            grid(b,[[(u,4.2,11),(u,6.8,15.5),(u,4.52,20.5),(u,3.93,20.63)] for u in (x,x+2)],green if j%2 else iron,F,.09,True)
        for z,y in ((11,4.2),(15.5,6.68),(20.5,4.46)):rod(b,(-28,y,z),(-10,y,z),.18,oak,W)
        for j in range(4):
            x=-25+j*4
            for k in range(2):
                with b.at((x,0,14+k*3)):
                    b.lathe([(1,-6),(1.12,1),(.84,2.35)],W,oak,9,smooth=False)
                    b.colbox((0,0,0),(1.81,4.6,1.81))
                    for y in (.33,1.72):disk(b,1.14,y,.21,rust,M,9)
        b.rock((0,-1,0),(12,7,11),'cliff',dark)
        block(b,11,-6,5)
    # Lifeboat suspended at the sling apex
    m.loft([((-8,-3,0),.12,.2),((-5,-5,0),2.2,2.6),((4,-5,0),2.2,2.6),((8,-2,0),.14,.2)],W,rust,5 if far else 10,False)
    if not far:
        for s in (-1,1):
            for j in (-1,1):rod(m,O,(5*s,-4,1.69*j),.16,gold)
        box(m,(0,-3.25,0),(10,.55,4.3),gold,M,.17)
        for x in (-3,3):lamp(m,(x,-3,0),1.26)


def kite(b,c,far):
    p=A([(0,11,0),(-8,2,0),(0,-13,0),(8,2,0)])
    for i in range(4):
        a=p[i];d=p[(i+1)%4];o=A((0,1,2.4))
        if far:
            b.tri([[a,d,o],[d,a,o]],None,None,F,c,emit=.3);continue
        for u,v,col in [(0,.26,honey),(.26,.46,'392956'),(.46,.68,c),(.68,.78,ivory),(.78,.95,c),(.95,1,gold)]:
            grid(b,[[o+(k-o)*t for k in (a,d)] for t in (u,v)],col,F,.63 if col==honey else .13,True)
        rod(b,o,a,.16,gold)
    if not far:
        for i in (-1,1):
            with b.at((0,-12,0),(0,i*22,64+i*8)):
                silk(b,O,-22,2.1,c,4,i)
        gem(b,(0,1,2.5),(1.3,1.9,.8),flame,P,1)
def violet(part,far):
    b=part();m=part('wheel',(0,39,25));q=part('kite',(0,70,34))
    purple='8134af';red='f54079'; lilac='cf94ff';blue='2993ba'
    wheel(m,12,10,gold,lilac,far);kite(q,red,far)
    rod(b,(11,63,30),(0,70,34),.15,honey)
    for i in range(9):
        a=tau*(i+.5)/9;h=60+9*cos(a*3);x,y,z=polar(32,h,a)
        col=[purple,red,blue][i%3]
        with b.at((x,0,z)):
            tube(b,[(0,-6,0),(0,10,0),(0,h,0)],[3.7,2,1.04],oak,W,4 if far else 10)
            rod(b,(-9,h-7,0),(9,h-7,0),.58,gold,M,4 if far else 8)
            if i:
                with b.at((0,h+1,0),(0,28*sin(a),-16*sin(3*a)),.78):
                    kite(b,col,far)
            if far:
                grid(b,[[(-8,h-6,0),(-3,h-6,0)],[(-21,h-29,0),(-17,h-33,0)]],col,F,.24,True)
                continue
            b.lathe([(5,-6),(5,1),(4,2),(2.5,9)],'marble','504274',10,smooth=False)
            block(b,4,-6,6)
            for k in (2,7,12,h-12,h-7,h-.5):
                r=4.28 if k==2 else 3.24 if k==7 else 2.4 if k==12 else 1.67
                disk(b,r,k,1.45,gold,M,10)
                disk(b,r+.12,k,.63,lilac,P,10,1)
            for s in (-1,1):
                rod(b,(0,h-16,0),(s*8,h-7,0),.24,oak)
                with b.at((s*7,h-7,0),(0,16,80 if i==0 else 49)):
                    silk(b,O,-33,4.6,col,7,s+i)
            for j in range(3):
                with spin(b,j,3):
                    rod(b,(0,0,7),(0,16,1),[.65,.24],gold)
                    lamp(b,(0,0,7),1.23,flame,i%3==1 and j==1)
        if far:continue
        for j in (1,3):
            t=a+j*tau/9
            other=polar(32,53+9*cos(t*3),t)
            path=[polar(32,y-7,a)*(1-u)+other*u+[0,-sin(pi*u)*8,0] for u in np.linspace(0,1,12)]
            tube(b,path,.18,gold,M,5,.48)
            if j==1:
                for k in (2,5,8):gem(b,path[k]+[0,-1,0],(.76,1.6,.76),honey,P,.91,6,2)
    # taut warp and interlaced, folded weft
    if far:
        for i in range(9):
            a=tau*(i+.5)/9
            rod(b,polar(32,53+9*cos(a*3),a),polar(32,53+9*cos((a+tau/9)*3),a+tau/9),.6,gold,M,3)
        grid(b,[[(-24,52,-4),(24,52,-4)],[(-22,22,-4),(22,22,-4)]],purple,F,.25,True)
        return
    for i in range(5):
        with b.at((6*(i-2),0,6-abs(i-2)*2)):
            disk(b,2.24,-2.67,6.66,oak,W,10)
            block(b,1.88,-6,4,2)
            disk(b,1.61,2,3.5,[red,purple,lilac,blue,red][i],F,10)
            for j in range(3):disk(b,1.69,1+j*.91,.21,gold,M,8,.35)
            disk(b,2.24,3.8,.46,oak,W,10)
            lamp(b,(0,4,0),.95)
    for y in (22,56):
        rod(b,(-34,y,-5),(34,y,-5),.95,gold)
    for i in range(17):
        x=2.65*(i-8)
        rod(b,(x,22,-5),(x,56,-5),.28,honey,M,5,.52)
    for j in range(11):
        y=23+j*2.9
        pts=[(2.65*(i-8),y,-5+.84*(-1)**(i+j)) for i in range(17)]
        grid(b,[[p,A(p)+[0,2.46,0]] for p in pts],[red,lilac,purple,blue][j%4],F,.17,True)
    rod(b,(0,39,-6),(0,39,25),1.1,gold)
    for s in (-1,1):
        rod(b,(s*30,12,5),(s*30,55,-5),.66,oak,W)
        rod(b,(s*30,54,-5),(0,39,12),.36,gold)

def awning(b,p,yaw,col):
    with b.at(p,(0,yaw,0)):
        for s in (-1,1):
            for z in (-2,2):box(b,(3.8*s,2,z),(.24,5,.24),oak,W,0,True)
        for i in range(7):
            x=-4.55+i*1.3
            c=ivory if i%2 else col
            grid(b,[[(u,y,z) for y,z in ((4.35,-3),(4.9,-1),(5.55,0),(4.95,1),(4.32,3),(3.62,3.1))] for u in (x,x+1.31)],c,F,.09,True)
            gem(b,(x+.65,3.67,3.1),(.66,.56,.09),c,F,0,5,2)
        box(b,(0,.57,1),(7,1.14,1.71),oak,W,.08,True)
        for i in range(5):
            gem(b,(1.27*(i-2),1.21,1),(.6,.64,.61),[gold,flame,green][i%3],'plaster')
        lamp(b,(3,1.14,1),.9)
def ochre(part,far):
    b=part();m=part('sun',(29,85,14))
    red='ba5231'; clay='e98950'; wine='773037'
    # A long stair on the hypotenuse, horizontal strata cut by the same plane
    def x(y):return -71+1.09*(y-6)
    for i in range(4 if far else 24):
        step=114/(4 if far else 24);y=6+i*step
        b.extr([(x(y),y),(63-.04*(y-6),y),(63-.04*(y+step-6),y+step),(x(y+step),y+step)],16,'redrock',[red,clay,wine,red,'d96132','ffac63'][i%6])
        if not far:
            b.colbox(((x(y+step)+63-.04*(y+step-6))/2,y+step/2,0),(63-.04*(y+step-6)-x(y+step),step,16))
    for i in range(3):
        y=i*2
        disk(b,91-i*9,y-2,8,[wine,clay,red][i],'redrock',16 if far else 48)
        if not far:
            block(b,91-i*9,-6,y+2,12)
            band(b,91-i*9,y+.87,.56,.76,gold,M,48)
            for j in range(4):
                with spin(b,j,4):
                    stair(b,(0,y,96-i*9),0,10,2,6,'ffc386')
    for i in range(12):
        with spin(b,i,12,15):
            if far:box(b,(0,11,65),(5,12,5),gold,M,e=.29);continue
            disk_y=11+i%3*2
            box(b,(0,7,65),(8,2,8),wine,'redrock',.33,True)
            box(b,(0,disk_y+2,65),(6,2*disk_y-12,6),gold,M,.51,True)
            gem(b,(0,disk_y*2-2,65),(3.26,4,3.28),honey,M,.46,8,2)
            for s in (-1,1):
                box(b,(0,disk_y+1,65+3*s),(2.5,6,.25),wine,'redrock',.11)
                gem(b,(0,disk_y+1,65+3.25*s),(.91,2.55,.32),flame,P,.94,6,2)
            box(b,(0,6.04,37),(.48,.08,49),gold,M,e=.31)
    with m.at(O,(90,0,0)):
        disk(m,14,0,2.6,gold,M,10 if far else 40,.49)
        if not far:
            band(m,16,0,1.26,1.6,gold,n=40)
            disk(m,11,1.36,.46,wine,M,40)
            gem(m,(0,2,0),(8,3,8),flame,P,1,16,4)
            for i in range(16):
                with spin(m,i,16):gem(m,(0,0,17),(1.87,4,1.61),honey,M,.4,6,2)
    rod(m,O,(0,-32,0),1.14,gold,M,4 if far else 10)
    gem(m,(0,-31,0),(5,7,4),green,'marble',0,5 if far else 10,3 if far else 5)
    if far:
        rod(b,(-71,6,0),(53,120,0),3,ivory,S,4)
        for i in range(12):
            with b.at(O,(0,0,30*i)):gem(m,(0,16,0),(2.5,4.3,1.91),gold,M,.34,4,2)
        return
    # Concentric calibration tracks broken up by the twelve larger hour stones.
    for r in (48,54,69):
        band(b,r,6,.56,.16,gold,M,72,.19)
    for i in range(60):
        with spin(b,i,60,15):
            if i%5:
                box(b,(0,6.08,66),(1.1,.12,5 if i%5 in (2,3) else 3),honey,M,e=.16)
            else:
                gem(b,(0,6.19,51),(1.72,.24,3.84),honey,M,.26,4,2)
    for side in (-1,1):
        with b.at((29,85,side*8.11),(90,0,0)):
            for r in (22.4,24):
                grid(b,[[polar(u,.27*side,a) for u in (r-.41,r+.41)] for a in np.linspace(-.92,2.4,30)],wine,M,0,True)
            for i in range(-3,10):
                with spin(b,i,24):
                    gem(b,(0,0,25.6),(1.29,.58,2.67 if i%3 else 4.1),gold,M,.27,4,2)
            if side<0:
                disk(b,8.91,0,.33,wine,M,32)
                gem(b,O,(7.2,1.4,7.2),copper,M,.23,12,4)
        for j in (-1,1):
            with b.at((j*33,6,side*15)):
                rod(b,(0,0,0),(0,9,0),.25,gold)
                b.colbox((0,4,0),(.55,8,.55))
                gem(b,(0,9,0),(.51,1.41,.51),honey,M,.78,6,2)
                with b.at((0,8,0),(0,0,78)):
                    silk(b,O,-6,2.8,green)
    rod(b,(29,85,7),(29,85,14),2.3,gold)
    stair(b,(-71,6.01,0),-90,7.6,114,124.26,'ffe5a6',S,.67)
    for s in (-1,1):
        z=8.18*s
        tube(b,[(-71,5,z),(53,118,z)],1.09,gold)
        tube(b,[(-65,5,z),(53,113,z)],.51,honey,P,6,.83)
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
            awning(b,((j-2)*12,6,s*15),0 if s>0 else 180,[green,'c32f44'][j%2])
        for j in (-1,1):lamp(b,(j*32,6,18*s),1.86,flame,True)



def bowl(b,r,c,far):
    n=8 if far else 32
    shell(b,[(.07,-6),(.52*r,-5),(r,0),(r,.94)],c,M,n)
    disk(b,r*.99,.36,.48,'55ddd5',P,n,.49)
    if not far:
        for y,w,h,col in ((.85,1.15,1.27,gold),(-1.44,.62,.57,green),(-4.59,.78,.7,gold)):
            band(b,r*(1+min(0,y)*.096),y,w,h,col,M,n)
        band(b,r+.55,.87,.26,.36,honey,P,n,.78)
        for j in range(12):
            with spin(b,j,12):
                tube(b,[(0,-4.67,.54*r),(0,-3,.73*r),(0,.4,r)],[.49,.29,.59],green)
                gem(b,(0,-.78,r*.98),(.55,.84,.4),honey,P,.82,6,2)
def copperfall(part,far):
    b=part();m=part('basin',(0,84,17))
    teal='207776'; verd='51b093'
    b.lathe([(16,-6),(12,6),(8,34),(8,83),(5,90)],'cliff','316464',6 if far else 12,smooth=False)
    if not far:
        block(b,12,-6,9);block(b,9,9,83)
        for i in range(12):
            with spin(b,i,12):
                tube(b,[(0,-6,14),(0,8,12),(0,32,8),(0,82,8),(0,90,5)],[2.67,1.59,1.03,1.1,.5],copper if i%2 else verd)
                for j in range(5):
                    y=12+j*15
                    rod(b,(0,y-3,10 if y<27 else 8.91),(0,y+8,9 if y<27 else 8.91),[.09,.61],verd if i%2 else gold)
        for y,r in [(5,13),(29,9.5),(53,9.5),(78,9.5),(86,7.54)]:
            disk(b,r,y,1.46,copper,M,12)
            disk(b,r+.25,y,.51,honey,P,12,.58)
    for i in range(9):
        y=84-9.45*i;a=pi*i/3;pos=polar(18 if i else 17,y,a)
        c=['d77643','b75833','eb9053'][i%3]
        if i==0:bowl(m,10,c,far)
        else:
            with b.at(pos):bowl(b,10,c,far)
        if far:
            rod(b,polar(7,y-12,a),pos,.96,teal,M,3)
            if i<8:
                with spin(b,i,6):rod(b,(9,y+.5,13),(11,y-9,13),1.3,ice,P,3,.64)
            continue
        with spin(b,i,6):
            for s in (-1,1):
                tube(b,[(s*3,y-13,8),(s*4,y-6,15),(s*6,y-2,20)],[1.8,1.16,.63],teal)
                rod(b,(s*5,y-3,17),(s*8,y-.43,19),.52,gold)
            if i==8:
                b.colbox((0,3,18),(14,8,14))
            if i<8:
                # overlapping rims, spill towards the following vessel
                for j in range(5):
                    x=9.2+.48*j;z=11+j*.98
                    tube(b,[(5, y+.45,z+5),(x-1,y+.94,z),(x,y-.61,z),(x+.5,y-8.65,z-1)],[.57,.67,.6,.83],['64efe6','a8fffa','32c8cf'][j%3],P,5,.52)
            else:
                for j in range(-3,4):
                    x=j*1.12
                    tube(b,[(x,y+.5,24),(x,y+1,26),(x,y-.2,27),(x*1.4,-1,29)],[.71,.83,.7,1],ice,P,6,.61)
    if not far:
        for i in range(6):
            with spin(b,i,6):
                for j in (-1,1):
                    b.rock((4*j,0,14),(4.65,4.88,5),'mossrock','45927d')
                    b.colbox((4*j,-1.44,14),(7,8,7))
                lamp(b,(0,0,20),1.9,flame,i<4)
                if i!=2:
                    with b.at((0,0,16)):
                        disk(b,2.26,1.42,2.86,teal,M,10)
                        band(b,2.33,2.72,.32,.4,gold,M,10)
                        disk(b,2.15,2.94,.23,ice,P,10,.7)
                        block(b,2.2,-6,3,2)
                        tube(b,[(0,6,-4),(0,6,-2),(0,5.41,-.5),(0,2.91,.1)],.34,ice,P,6,.7)

def bonewhite(part,far):
    b=part();m=part('censer',(0,41,0))
    bone='fce3b9';shadow='ac7762';ruby='e22e55';lapis='3752bc';peach='ff8954'
    def rib(x,s):
        u=1-.33*(x/70)**2
        return [A((x+q,y*u,s*z*u)) for q,y,z in [(0,-9,24),(-1,3,22),(-2,12,24),(-1,23,23),(1,32,18),(2,40,8),(0,45,0)]]
    for i in range(13):
        x=-66+i*11
        for s in (-1,1):
            p=rib(x,s)
            if far:
                if i%2==0 or i in (1,5,7,11):tube(b,p[::2],[3,2.6,2.45,2.8],bone,'marble',3)
                if i<12 and i not in (0,5,6,11):grid(b,[[row[k] for k in (1,3,5,6)] for row in (p,rib(x+11,s))],lapis if i%2 else ruby,P,.55,True)
                continue
            tube(b,p,[3.7,2.87,2.34,2.16,2.15,1.84,2.53],bone,'marble',8)
            tube(b,[u+[0,0,s*1.6] for u in p[1:]],.29,gold,M,5,.45)
            tube(b,[p[0]+[0,0,6*s],p[1]+[0,2,5*s],p[2],p[3]+[0,4,s*4]],[2.72,2.19,1.4,.06],bone,'marble',7)
            b.colbox(p[1],(4,15,5))
            b.colbox(p[1]+[0,-1,5*s],(4,9,4))
            if i in (0,5,6,11,12):
                if i<12:
                    d=rib(x+11,s)
                    tube(b,[p[3],p[4],(p[5]+d[5])/2,d[4],d[3]],[1,1.24,1.46,1.24,1],bone,'marble',6)
                    rod(b,(p[5]+d[5])/2,(p[3]+d[3])/2,.13,gold)
                    gem(b,(p[3]+d[3])/2,(1.5,3.2,1.46),flame,P,.95,6,2)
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
                        col=[lapis,'6442b4',ruby,peach,honey][max(0,4-int(abs(u-1.5)+abs(h-3)*1.6))]
                        if i%2:col={ruby:'2389af',peach:'46d7da',lapis:'442486'}.get(col,col)
                        grid(b,[[pt(t,v) for t in (u/4,(u+1)/4)] for v in (h,h+.5)],col,P,.63,True)
            for j in (1,2,3,4,5):
                rod(b,p[j],d[j],.23,shadow,M,5)
            for t in (.25,.75):
                tube(b,[pt(t,h) for h in range(1,7)],.21,gold,M,5)
            tube(b,[pt(t,h) for t,h in ((.5,1),(.09,3),(.5,5),(.91,3),(.5,1))],.37,bone,M,5)
            box(b,pt(.5,1)-[0,3,0],(11,6,2),shadow,'marble',0,True)
            if i%3==0:lamp(b,pt(.5,1)-[0,2.23,3*s],1.44)
    path=[rib(x,1)[-1] for x in range(-66,67,11)]
    tube(b,path,3,shadow,'marble',4 if far else 8)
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
                    gem(b,(0,6,0),(1.53,4.42,.61),[ruby,peach,lapis][j%3],P,.85,6,2)
                    rod(b,O,(0,10,-.52),.23,gold)
            gem(b,O,(3.61,3.61,1.43),honey,P,.97)
            for j in (-1,1):
                tube(b,[(0,10,0),(j*10,7,0),(j*15,0,0),(j*18,-13,0)],1.4,bone,'marble')
                rod(b,(j*10,1,0),(j*16,1,0),.66,gold)
    for p in path:
        gem(b,p,(4.5,4.68,5),bone,'marble',0,8,4)
        for s in (-1,1):tube(b,[p,p+[0,1,s*4],p+[0,6,s*6]],[1.9,1.24,.05],bone,'marble')
    # Spine processional path through the nave
    for i in range(25):
        x=(i-12)*5.4
        box(b,(x,-2.43,0),(5.38,7.14,8),bone,'marble',.12,True)
        for s in (-1,1):
            box(b,(x,1.15,s*3.51),(5.38,.067,.33),gold,M,e=.48)
            if i%3==0:
                box(b,(x,.44,s*9),(2,1.7,7),shadow,'marble',.21,True)
                lamp(b,(x,0,s*5),1.67,flame,i in (9,15))
    for s in (-1,1):stair(b,(s*70,0,0),90*s,7.8,1.14,2.55,bone,'marble')


def sleeper(b):
    sand='ebbe7b';clay='b76335'
    gem(b,(-1,2,0),(6.5,3,3.62),sand,'marble',0,10,6)
    b.colbox((-1,1,0),(11,6,6))
    b.colbox((5,1,0),(5,5,6))
    for j in range(3):
        with b.at((4+j*.61,5.21,-.01),(0,0,-21)):
            gem(b,O,(.52,.41,1.23-j*.26),gold,M,.21,6,3)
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
        tube(b,[(4,4,1.43*s),(4.5,5,2.3*s),(4,6.3,3.22*s),(2,7,3.39*s)],[.91,.75,.46,.08],gold)
    tube(b,[(-6,3,0),(-8,1.4,1),(-7,1,4),(-4,1,5),(0,1.2,4)],[.84,.65,.57,.46,.3],sand,'marble')
    gem(b,(0,1.2,4),(1.6,1,1.1),clay,'marble')
def suncradle(part,far):
    b=part();m=part('sun',(0,58,0))
    bronze='b95b31';jade='276768'
    gem(m,O,(17,17,17),'ffab34',P,1,10 if far else 28,5 if far else 16)
    if not far:
        for i in range(12):
            with spin(m,i,12):
                tube(m,[polar(17.08*sin(a),17.08*cos(a),.44*cos(a)) for a in np.linspace(.22,pi-.22,16)],.26,honey,P,5,1.28)
                gem(m,(0,0,17.5),(1.9,3.72,.85),honey,M,.81,6,2)
        for y in (-11,11):band(m,13.1,y,.47,1.22,gold,M,36,.48)
    b.lathe([(15,-6),(17,1),(12,5),(8,17),(15,24),(13,29)],'marble','c57746',8 if far else 24,smooth=False)
    if not far:
        block(b,15,-6,4);block(b,10,4,24)
        for r,y in ((17,1),(13,5),(10,16),(15,23),(14,28)):
            disk(b,r,y,1.66,jade,M,24)
            band(b,r,y,.52,.58,gold,M,24,.46)
    for i in range(8):
        with spin(b,i,8,22.5):
            path=[(6,8,2),(16,16,5),(32,21,10),(39,34,13),(40,49,12),(37,59,8),(29,66,3),(26,72,.24)]
            if i%2==0:path=[(z+(j/7)*10,y*.72,w) for j,(z,y,w) in enumerate(path)]
            def pt(p,u,off=0):
                z,y,w=p
                return A((u*w,y,z+(1-u*u)*w*.23+off))
            if far:
                if i%2==0:gem(b,(0,2,26),(8,4,5),ivory,'marble',0,5,3)
                tube(b,[pt(p,0,1.4) for p in path[::2]],1.16,jade,M,3)
                grid(b,[[pt(p,u) for u in (-1,0,1)] for p in path],bronze if i%2 else copper,M,.16,True)
                continue
            for u,v,c in [(-1,-.87,gold),(-.87,-.18,bronze),(-.18,.18,copper),(.18,.87,bronze),(.87,1,gold)]:
                for h in (-1,1):
                    grid(b,[[pt(p,t,h*.69) for t in ((u,v) if h<0 else (v,u))] for p in path],c if h>0 else 'ffae49',M,.05 if h>0 else .28)
            for s in (-1,1):
                tube(b,[pt(p,s) for p in path],.89,gold,M,7,.13)
                tube(b,[pt(p,s*.71,.89) for p in path[1:]],.29,honey,P,5,.88)
            tube(b,[pt(p,0,1.21) for p in path],[1.2,1.4,1.64,1.43,1.24,1,.65,.06],jade,M,7)
            gem(b,pt(path[3],0,2),(2.6,6,1.57),gold,M,.18,8,2)
            gem(b,pt(path[3],0,3),(1.51,3.55,1.16),flame,P,.95,8,2)
            if i%2==0:
                with b.at((0,0,26),(0,25,0)):sleeper(b)
            else:
                lamp(b,(0,0,22),2.4,flame,True)
                for j in range(7):
                    with b.at((j*1.4-4.2,0,17.4+.19*(j-3)**2)):
                        h=1.5+sin(j*pi/6)*3.4
                        rod(b,(0,-6,0),(0,h,0),[1.3,.48],jade,M)
                        gem(b,(0,h,0),(.56,1.31,.56),honey,P,.86,6,2)
                        b.colbox((0,h/2,0),(1,h,1))

jobs=[thornwick,highwinter,frostmarch,stormcrown,skerrow,violet,ochre,copperfall,bonewhite,suncradle]
if __name__=='__main__':
    for job in jobs:
        if not set(args)-{'draft'} or job.__name__ in args:build(job)










