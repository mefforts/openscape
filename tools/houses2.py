"""Seven streets. Blender -b --factory-startup --python-exit-code 1 --python houses2.py
After -- pass style or style_suffix to build a subset, check for dry-run counts, or audit to verify GLBs.
For pictures run -- neighbours, then -- view day night far street. Comparisons stay outside game/.
"""
import os, sys, json, struct
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit, houses as H
from kit import B
from math import pi, sin, cos, radians, degrees, atan2
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
PIC=ROOT/'pictures'
STYLES='down north sand lamp kiln glow steppe'.split()
S=(-1,1)
oak='ffdaab'; ash='f5c092'; ink='372e42'; iron='4c455c'; gold='f4b952'
ivory='dfd5c1'; brick='ca6541'; red='d94435'; sky='357cc3'; plum='663c6d'
mint='8cfff0'; fire='ffca79'; copper='cf7546'; jade='269b91'
# wall, layer, trim, accent, roof
palette=[
('dfcead','plaster','995338','208f86','efd089'),
('f5c591','planks','734136','217c94','90b452'),
('efbb7f','plaster','ad4f35','23aac4','27b6c9'),
(ivory,'plaster','cc3929','268887','435e85'),
('948993','basalt','53495a','cc392e',copper),
('d6c5dd','plaster',plum,'299998','9051ad'),
(ivory,'fabric','c73d2d',sky,ivory)]
box=H.box
beam=H.beam
rod=H.rod
pane=H.pane
turn=H.turn
def solid(x,y,z,w,h,d,t=oak,l='planks',be=.07):
    box(x,y,z,w,h,d,t,l,be)
    if not far:b.colbox((x,y,z),(w,h,d))

def ring(prof,t,l='paint',n=12,cap=True,e=0,smooth=False,phase=None):
    b.lathe(prof,l,t,n,smooth=smooth,cap=cap,phase=pi/n if phase is None else phase,emit=e)
def gem(x,y,z,w,h,d,t,l='paint',e=0,sub=1):
    b.rock((x,y,z),(w,h,d),l,t,sub,.12,.92,1,emit=e)
def disc(x,y,z,r,d,t,l='paint',n=10,e=0):
    b.cyl((x,y,z-d/2),(x,y,z+d/2),r,r,l,t,n,False,emit=e)
def kite(x,y,z,w,h,t,l='paint',e=0):
    with b.at((x,y,z)):
        b.extr([(-w/2,0),(0,h/2),(w/2,0),(0,-h/2)],.046,l,t,emit=e)
def pipe(path,r,t,l='brushed',n=7):
    if l=='brushed' and t==copper and not far:
        for a,c in zip(path,path[1:]):rod(a,c,r,t,l,n=n)
        for p in path[1:-1]:gem(*p,r*1.14,r*1.14,r*1.14,t,l)
    else:b.loft([(p,r,r) for p in path],l,t,n,smooth=False)
def lamp(x,y,z,k=1):
    if far:return
    glow=style==5
    H.light(x,y,z,.22*k,mint if glow else fire,style==3)
    with b.at((x,y,z),k=k):
        beam((0,.4,-.04),(0,.12,-.51),.085,trim,'paint')
        if style!=3:
            for v in S:turn(0,0,[(.22,v*.145),(.228,v*.145+.045)],gold,'brushed',8,cap=False)
def window(x,y,z,w=1,h=1.24,a=0,fancy=False):
    with b.at((x,y,z),(0,a,0)):
        lit=[fire,fire,'ffcf74','ffcd81','ff993c',mint,'ffbd61'][style]
        if far:
            pane(0,0,.073,w,h,lit,e=.76)
            if suffix_now in 'ce':
                box(0,0,-.113,w+.16,h+.16,.361,trim,'paint')
        elif style in (4,5):
            with b.at(k=(w,h,1)):
                disc(0,0,.015,.676,.39,trim,'brushed' if style==4 else 'paint')
                disc(0,0,.216,.56,.068,gold if style==4 else 'c782b2')
                disc(0,0,.257,.48,.035,lit,n=10,e=.79)
                with b.detail():
                    for s in S:
                        beam((0,s*.49,.29),(.28,0,.29),.054,trim,'paint')
                        beam((0,s*.49,.29),(-.28,0,.29),.054,trim,'paint')
        else:
            H.win(0,0,0,w,h,0,trim if style in (2,3) else oak,lit,'arch' if style in (2,6) else 'paper' if style==3 else '',accent if fancy else None)
            box(0,-h*.5-.19,.12,w+.29,.13,.32,trim,'paint',.027)
            if style in (0,1,6):
                box(0,h*.5+.13,.11,w+.34,.16,.28,trim,'paint',.03)
def entry(x,z,side=1,main=True):
    if main and not far: doors.append((x,z))
    with b.at((x,0,z)):
        color=accent if main else trim
        if far:
            box(0,1.16,.046,1.62,2.32,.45,color,'paint')
            return
        arched=style in (0,2,4,5)
        def panel(w,h,z,d,c):
            if arched:H.arch(0,-.03,z,w,h,d,c)
            else:box(0,h/2-.03,z,w,h,d,c,'paint',.044)
        panel(1.85,2.54,.025,.32,trim if main else ash)
        panel(1.51,2.33,.184,.094,ink)
        panel(1.3,2.21,.249,.106,color)
        if not arched:
            box(0,2.45,.18,2.12,.24,.42,trim,'paint',.05)
            box(0,2.58,.16,2.28,.09,.5,gold if style!=1 else oak,'brushed')
        box(0,.014,.4,1.89,.226,.91,'c5aba1','flagstone',.055)
        for s in S:
            box(s*.843,.246,.114,.29,.54,.354,iron if style==4 else ash,'brushed' if style==4 else 'planks',.047)
            box(s*.84,1.63,.128,.28,.136,.35,gold,'brushed',.025)
        for v in (.38,1.39):
            box(0,v,.315,1.3,.116,.072,ink,'brushed')
            with b.detail():
                for s in S:disc(s*.51,v,.365,.042,.043,gold,'gold',6)
        with b.detail():
            for u in [-.32,0,.32]:box(u,.965,.306,.019,1.67,.013,ink,'paint')
            kite(0,1.81,.331,.54,.56,gold)
            kite(0,1.81,.36,.369,.384,mint if style==5 else fire,e=.72)
            disc(.416,1,.36,.115,.126,gold,'gold',8)
        if main:
            # Local joinery at hand height
            if style==0:
                for u in [-1,0,1]:
                    with b.at((.416*u,2.429-.117*abs(u),.176),(0,0,-29*u)):
                        box(0,0,0,.223,.33,.197,ivory,'cobble',.036)
            elif style==1:
                for s in S:
                    beam((s*.571,.519,.335),(0,.832,.335),.074,oak)
                    beam((s*.571,.793,.335),(0,1.106,.335),.074,oak)
                kite(0,2.466,.409,.462,.515,accent)
                kite(0,2.466,.439,.225,.33,gold)
            elif style==2:
                for a in range(-4,5):
                    with b.at((.872*sin(a*.339),1.75+.652*cos(a*.339),.196),(0,0,-a*19.43)):
                        box(0,0,0,.186,.21,.135,ivory if a%2 else accent,'tile',.029)
            elif style==3:
                for s in S:
                    for j in range(2):
                        box(s*(.576-.117*j),1.793,.339,.051,.721,.058,ink,'paint')
                    box(s*.483,2.052,.344,.331,.046,.069,gold,'paint')
            elif style==4:
                for a in range(-4,5):
                    disc(.837*sin(a*.341),1.76+.631*cos(a*.341),.177,.079,.145,gold,'brushed',6)
                box(0,.226,.317,1.271,.226,.086,iron,'brushed',.021)
            elif style==5:
                for s in S:
                    pipe([(s*.832,.428,.237),(s*.834,1.417,.261),(s*.713,1.94,.241),(s*.372,2.311,.229),(0,2.504,.191)],.076,'ca78ab','paint',5)
                gem(0,2.496,.207,.133,.237,.092,mint,e=.61)
            else:
                for i in range(5):
                    kite((i-2)*.259,.636,.338,.242,.256,gold if i%2 else ivory,'fabric')
        if side:lamp(side*1.127,1.94,.454)
def bench(x,z,w=2.05):
    with b.at((x,0,z)):
        solid(0,.464,0,w,.164,.61,oak,'planks',.04)
        if far:
            box(0,.272,0,w*.89,.48,.45,trim,'paint')
            return
        for s in S:
            box(w*.37*s,.206,0,.185,.54,.54,trim,'paint',.044)
            beam((w*.37*s,.34,-.19),(w*.37*s,1.1,-.38),.116,ash)
        box(0,.846,-.302,w,.286,.148,accent,'paint',.035)
        for u in S:kite(.37*w*u,.84,-.216,.16,.168,gold)
def boots(x,z):
    if far:return
    for i in S:
        with b.at((x+i*.157,0,z+i*.06),(0,11+i*17,0)):
            box(0,.113,.099,.24,.202,.445,'874432','leather',.048)
            turn(0,0,[(.123,.094),(.113,.267),(.15,.448)],'a55237','leather',7)
            turn(0,0,[(.159,.386),(.17,.469)],gold,'leather',7)
            turn(0,0,[(.126,.468),(.126,.478)],ink,n=7)
def kitten(x,y,z,angle=0):
    if far:return
    with b.at((x,y,z),(0,angle,0)):
        gem(0,.21,0,.22,.301,.27,ink,'fur',sub=2)
        gem(.025,.478,.07,.223,.208,.21,ink,'fur',sub=2)
        gem(0,.213,.184,.125,.198,.097,ivory,'fur')
        pipe([(-.1,.087,0),(-.36,.054,.096),(-.504,.127,.18),(-.5,.298,.214)],.068,ink,'fur',5)
        for s in S:
            rod((.025+s*.108,.588,.07),(.025+s*.16,.76,.064),.101,ink,'fur',.012)
            gem(.026+s*.082,.502,.246,.038,.052,.023,fire,e=.67)
def laundry(start,end,count):
    if far:return
    def pt(f):return np.array(start)*(1-f)+np.array(end)*f-[0,.362*sin(f*pi),0]
    pipe([pt(i/12) for i in range(13)],.028,ash,'fabric',4)
    for i in range(count):
        with b.at(pt((i+1)/(count+1)),(0,7,(-1)**i*7)):
            w=.6 if i%2 else .45
            h=.68+.23*sin(4*i)
            t=accent if i%2 else ivory
            box(0,-h/2,0,w,h,.055,t,'fabric')
            box(0,.034,0,.071,.165,.112,ash)
            if i%2:
                box(0,-h+.127,0,w+.008,.065,.073,gold,'fabric')
            else:box(0,-.13,0,.8,.253,.051,t,'fabric')
def ladder(x,z,h):
    if far:return
    with b.at((x,0,z),(-14,0,-6)):
        for s in S:box(s*.33,h/2,0,.107,h+.16,.12,oak,'planks',.024)
        for y in np.arange(.25,h,.369):box(0,y,0,.745,.095,.115,ash)
    b.colbox((x+.21,h*.46,z-h*.12),(.63,h*.94,.41))
def spray(x,y,z,k=1,t=None):
    if far:return
    with b.at((x,y,z),k=k):
        for i in range(6):
            a=i*2.4
            with b.at((.185*cos(a),.135,.185*sin(a)),(0,-degrees(a),-35+i%3*13)):
                gem(0,0,0,.116,.344,.12,['41825c','89b749','599749'][i%3],'forest')
            if i%2:gem(.215*cos(a),.37+.107*sin(i*7),.215*sin(a),.125,.125,.125,t or gold)
def pots(x,z,k=1):
    if far:return
    with b.at((x,0,z),k=k):
        H.jar(0,0,0,.917,brick)
        H.jar(.48,0,.26,.53,accent)
        spray(0,.89,0,1.12)
def pennant(x,y,z,h=2):
    with b.at((x,y,z),(0,0,-6)):
        beam((0,-.27,0),(0,h+.1,0),.113,oak)
        def pt(f,u):return (f*1.64,h-.1-.16*f-u*(1-.45*f)-.22*sin(pi*f),.185*sin(f*6))
        if far:H.panels([(pt(f,0),pt(f,1)) for f in (0,.5,1)],accent)
        else:
            for i in range(5):
                H.panels([(pt(f,i/5),pt(f,(i+1)/5)) for f in np.linspace(0,1,8)],gold if i==3 else accent)
            gem(0,h+.112,0,.113,.227,.113,gold,'brushed')
def shield(x,y,z,k=1):
    with b.at((x,y,z),k=k):
        disc(0,0,.02,.55,.17,gold,'brushed',12)
        disc(0,0,.111,.47,.06,accent if abs(x)>1.5 or suffix_now!='d' else trim,n=12)
        kite(0,0,.162,.621,.85,ivory)
        disc(0,0,.21,.175,.164,iron,'brushed',8)
def stack(x,y,z,h,r=.49):
    with b.at((x,0,z)):
        if style==4:
            H.stackpipe(0,0,y,h,r)
        else:
            box(0,(y+h)/2,0,1.7*r,h-y,1.74*r,'c29881','brick',.067)
            box(0,h,0,2.21*r,.269,2.29*r,ivory,'cobble',.05)
            if not far:
                for s in S:turn(s*r*.45,0,[(.16,h),(.143,h+.39),(.19,h+.45),(.19,h+.56)],brick,'rooftile',7)
def fascia(x,y,z,w,d):
    box(x,y,z,w+.196,.245,d+.19,trim,'paint' if style!=4 else 'brushed',.038)
    if not far:
        box(x,y+.147,z,w+.25,.079,d+.252,gold if style>1 else oak,'brushed' if style>1 else 'planks')

def peak(w,d,y,h,lean=.26,sod=True):
    # Offset ridge and bowed rafters with boxed verge and a turned-up foot
    X=w*.5+.54
    Z=d*.5+.52
    mat='thatch' if not style else ('forest' if sod else 'shingle')
    t=roof if sod or not style else '70566a'
    for s in S:
        def pt(u):return (lean+(s*X-lean)*u,y+h*(1-u)*(1-.245*u))
        us=[0,.53,1] if far else [0,.21,.52,.815,1]
        for a,c in zip(us,us[1:]):
            p,q=pt(a),pt(c)
            with b.collide(not far):
                b.extr([p,q,(q[0],q[1]-.396),(p[0],p[1]-.396)],Z*2,mat,t)
            limit=(w/2-s*lean)/(X-s*lean)
            if a<limit:
                r=pt(min(limit,c))
                b.extr([(p[0],y-.75),(r[0],y-.75),(r[0],r[1]-.1),(p[0],p[1]-.1)],d-.024,wl,wall)
            if not far:
                for j in S:
                    beam((p[0],p[1]-.31,j*Z),(q[0],q[1]-.31,j*Z),.207,trim if not style else accent,'paint')
                if a>0:box(p[0],p[1]-.018,0,.128,.117,2*Z+.018,'f8da8f' if not style else t,mat)
        if not far:
            box(s*X,y-.253,0,.246,.228,Z*2+.14,ash,'planks',.05)
            for j in S:
                beam((s*(X-.66),y-.842,j*d*.48),(s*(X-.094),y-.312,j*d*.48),.194,trim,'paint')
                beam((s*w*.43,y-.17,j*d/2),(lean,y+h-.36,j*d/2),.204,trim,'paint')
    if not far:
        rod((lean,y+h-.049,-Z-.13),(lean,y+h-.049,Z+.13),.195,ash,'planks',n=8)
        box(lean,y+h*.43,d*.5,.17,h*.97,.18,trim,'paint')
    if style==1:
        for s in S:
            beam((lean+s*.58,y+h-.84,Z),(lean-s*.48,y+h+.59,Z),.18,accent,'paint')
            if not far:rod((lean-s*.48,y+h+.59,Z),(lean-s*.63,y+h+.914,Z),.139,ivory,'marble',.01)
        if not far:shield(lean,y+h-.042,Z+.11,.68)
def hip(w,d,y,h):
    if not far:
        H.hip(0,0,w,d,y,h,.41)
        return
    for i in range(4):
        with b.at(r=(0,i*90,0)):
            x,z=(w/2,d/2) if i%2==0 else (d/2,w/2)
            def row(t):
                return [(u*(x-(min(x,z)-.41)*t),y+h*t**1.66+.65*abs(u)**3*(1-t)**2,z-(min(x,z)-.41)*t) for u in (-1,-.56,.56,1)]
            for j in (0,.5):H.panels(list(zip(row(j),row(j+.5))),roof,'slate',False)
            H.panels([((u,v-.24,f),(u,v,f)) for u,v,f in row(0)],trim,'paint',False)
def dome(y,r,h):
    with b.at((0,y,0),k=(r,h,r)):
        with b.collide(not far):
            ring([(1,0),(1.04,.32),(.8,.7),(.094,1)] if far else [(1,0),(1.045,.22),(1,.43),(.82,.675),(.56,.846),(.22,.96),(.064,1)],roof,'tile',8 if far else 18,smooth=True)
        if not far:
            ring([(1.056,0),(1.077,.088),(1.034,.136)],'23628b','tile',18,False)
            ring([(1.068,.09),(1.057,.12)],gold,'brushed',18,False)
            for i in range(8):
                with b.at(r=(0,i*45,0)):
                    pipe([(0,v,r) for r,v in [(1.04,.1),(1.037,.22),(1,.43),(.82,.675),(.56,.846),(.22,.96),(.064,1)]],.021,gold,n=4)
    turn(0,0,[(.134,y+h-.17),(.19,y+h+.09),(.04,y+h+.62)],gold,'brushed',5 if far else 9)
def cap(y,r,h,angle,t):
    with b.at((0,y,0),(0,0,angle),k=(r,h,r)):
        n=9 if far else 18
        with b.collide(not far):
            ring([(.76,-.303),(1,0),(.78,.713),(.182,1)] if far else [(.24,-.236),(.76,-.181),(.987,-.044),(1,.1),(.915,.452),(.705,.78),(.355,.966),(.063,1)],t,'fabric',n,smooth=True)
        if far:return
        ring([(.25,-.244),(.76,-.196),(.996,-.05),(1.012,.052)],'fb99cb','fabric',n,False,.44,True)
        for i in range(18):
            with b.at(r=(0,20*i,0)):
                rod((0,-.228,.4),(0,-.096,.912),.032,plum,'paint',.012,4)
                v=(.25,.611,.47,.772,.357,.691)[i%6]
                a=np.interp(v,[.1,.452,.78],[1,.915,.705])
                with b.at((0,v,a-.023),(26,0,0)):
                    k=.107 if i%3 else .071
                    gem(0,0,0,k,k*1.15,.061,mint,e=.67)
def roundwall(r,y,h,n=12):
    n=8 if far else n
    with b.collide(not far):
        ring([(r,y),(r,h)],wall,wl,n,smooth=style==5)
    for v,t in [(max(0,y)+.29,trim if style!=6 else red),(h-.35,accent if style==6 else trim)]:
        ring([(r+.062,v-.13),(r+.062,v+.143)],t,'fabric' if style==6 else 'brushed' if style==4 else 'paint',n,False)
        if not far:
            ring([(r+.051,v+.149),(r+.078,v+.235)],gold if style!=5 else 'e488b2','brushed' if style==4 else 'fabric',n,False)
def radialwins(r,y,angles,w=.93,h=1.15,n=12):
    for a in angles:
        with b.at(r=(0,a,0)):window(0,y,r*cos(pi/n),w,h)
def tent(r,y,h,top=.24):
    n=8 if far else 16
    with b.collide(not far):
        ring([(1.115*r,y-.092),(r*top,y+h)] if far else [(1.115*r,y-.092),(1.091*r,y+.157),(.685*r,y+h*.605),(top*r,y+h)],ivory,'fabric',n)
    ring([(r*top+.056,y+h-.104),(r*top+.061,y+h+.175)],red,'paint',n)
    if far:return
    for i in range(n):
        with b.at(r=(0,i*360/n,0)):
            pipe([(0,y+.017,1.108*r),(0,y+.19,r*1.075),(0,y+h*.606,.68*r),(0,y+h+.03,top*r)],.052,red if i%2 else gold,'fabric',5)
            kite(0,y-.128,1.094*r,.327,.419,red if i%2 else sky,'fabric')
def forge(r,y,h):
    n=8 if far else 12
    with b.collide(not far):
        ring([(r*1.135,y-.22),(r*1.13,y+.09),(r*.396,y+h)],copper,'brushed',n)
    if not far:
        ring([(r*1.15,y-.218),(r*1.145,y-.055)],gold,'brushed',12,False)
        for i in range(12):
            with b.at(r=(0,30*i+15,0)):
                rod((0,y,r*1.13),(0,y+h,r*.397),.069,gold,'brushed',n=5)
    ring([(r*.46,y+h-.161),(r*.46,y+h+.112)],iron,'brushed',n)
def rect(w,d,h,base=-1.5):
    low=max(base,0)
    solid(0,(base+h)/2,0,w,h-base,d,wall,wl,.16)
    fascia(0,h-.17,0,w,d)
    if far:return
    box(0,low+.21,0,w+.17,.492,d+.154,'b69f91','cobble',.089)
    if style==2:
        for j in S:
            for u in np.arange(-w*.38,w*.433,.722):
                box(u,h-.58,j*(d*.5+.12),.175,.162,.49,ash)
            for y in (low+.65,h-.82):box(0,y,0,w+.04,.115,d+.04,brick,'tile')
        return
    for s in S:
        for j in S:
            box(s*(w/2-.086),(low+h)/2,j*(d/2-.054),.295,h-low,.282,trim,'paint',.042)
            if style==1:
                for y in np.arange(low+.58,h-.33,.48):
                    box(s*(w/2-.065),y,j*(d/2+.11),.335,.34,.371,ash)
            else:
                beam((s*(w/2-.152),h-1.23,j*d*.5),(s*(w/2-1.09),h-.21,j*d*.5),.169,trim,'paint')
def row():
    # Joined rooflines, common lintel height, staggered street edge
    for i,s in enumerate(S):
        x=s*2.343
        h=[[5.95,4.87],[5.15,4.47],[6.55,4.83],[6.23,4.92],[5.45,4.12],[6.27,4.26],[5.14,4.07]][style][i]
        z=-i*.29
        with b.at((x,0,z)):
            if style<4:
                rect(4.72,5.16,h)
                fascia(0,2.97,0,4.79,5.32)
                if style<2:peak(4.72,5.16,h,2.98-.91*i,-.43+s*.16,i==0)
                if style==2:
                    if not i:dome(h,1.91,2.55)
                    else:
                        with b.at((0,h,0)):
                            for a in S:
                                for c in S:box(a*1.83,.592,c*1.41,.208,1.28,.21,ash)
                            box(0,1.28,0,4.25,.214,3.51,accent,'fabric',.05)
                            if not far:
                                for u in np.arange(-1.91,2,.628):box(u,1.19,1.707,.301,.395,.136,ivory,'fabric')
                if style==3:
                    hip(5.97,6.34,h,2.12-i*.6)
                    if not i:hip(5.75,6.14,3.08,.82)
                window(-s*.12,4.34-i*.426,2.58,1.58 if not i else 1.17,1.435-i*.38,0,style==0)
                window(s*1.126,1.66,2.58,1.07,1.18)
                window(s*2.36,1.67,.43,1.21,1.25,s*90)
                window(0,1.62,-2.58,1.32,1.25,180)
                if not far:
                    window(s*2.36,4.25-i*.47,-.71,1.13,1.03,s*90)
                    window(0,4.25-i*.47,-2.58,1.11,1.03,180)
                    if style==1:shield(-.09,2.993,2.79,.79)
                    if style==0:window(-.31,h+.58,2.584,.59,.671)
                if style==0 and i:stack(1.34,h,-.94,7.49)
                if style==3 and not i:turn(0,0,[(.291,8.37),(.32,8.708),(.116,8.975),(.181,9.132),(.026,9.805)],gold,'brushed',6 if far else 9)
            else:
                r=2.542
                roundwall(r,-1.5,h)
                radialwins(r,1.56,[s*60,s*120,180])
                radialwins(r,h-1.15,[(-30 if style!=4 else 0) if i else 0,s*90,180],1.07 if i else 1.19,.86 if i else 1.14)
                if not far:
                    if i==0:
                        radialwins(r,1.59,[-30],.773,.992)
                        ring([(r+.068,2.97),(r+.117,3.076),(r+.068,3.201)],trim if style!=6 else red,'paint',12,False)
                    if style==6:
                        for angle in (-45,45,135,225):
                            with b.at(r=(0,angle,0)):
                                box(0,h*.512,r*.98,.14,h-.62,.12,red,'fabric')
                if style==4:
                    forge(r,h,1.94-i*.745)
                    stack(0,h+1,-.08,9.25-i*2.64,.62)
                if style==5:cap(h,r*1.23,2.8-i*.68,(-9,12)[i],['8848aa','c3508c'][i])
                if style==6:
                    tent(r,h,1.69-.36*i)
                    if i==0:pennant(0,h+1.77,0,2.2)
                if not far:
                    box(.816,1.36,2.211,2.01,2.83,.7,wall,wl,.15)
                    if style==4:
                        for a in [s*30,s*90,s*150]:
                            with b.at(r=(0,a,0)):box(0,h/2,r-.04,.176,h,.222,iron,'brushed')
    entry(-1.526,2.59,1)
    entry(3.165,2.306,-1,False)
    bench(.781,3.189,2.12)
    if far:return
    if style in (0,2,6):
        for x in (-2.01,2.37):beam((x,3.26,2.17),(x,3.79,3.41),.098,oak)
        laundry((-2.01,3.78,3.4),(2.37,3.78,3.4),5)
    if style==0:
        H.flowers(-3.539,.802,2.917,1.568)
        for s in S:box(s*2.334,5.846 if s<0 else 4.762,-2.743 if s<0 else -3.023,1.1,.184,.289,ash)
    if style==1:
        stack(1.12,4.62,-1.697,7.446)
        for s in S:
            beam((s*4.474,.52,2.606 if s<0 else 2.319),(s*3.51,1.163,2.606 if s<0 else 2.319),.192,trim,'paint')
        shield(-3.516,3.02,2.774,.716)
        shield(3.516,3.02,2.45,.716)
    if style==2:
        for s in S:
            box(-2.344+s*1.367,4.315,2.683,.111,1.756,.132,accent,'tile')
            kite(-2.344+s*1.367,3.56,2.773,.378,.529,accent,'tile')
        H.rug(3.625,5.025,2.484,1.252,1.47,accent)
    if style==3:
        H.rail(-2.341,3.425,2.944,3.471,trim)
        box(-2.341,3.394,2.749,3.84,.172,.588,trim,'paint',.04)
    if style==4:
        for v in [3.31,3.69,4.4,5.11]:turn(.61,2.96,[(.197,v),(.196,v+.114)],gold,'brushed',8)
        shield(-1.5,3.111,2.627,.821)
    if style==5:
        for i in range(5):
            a=-3.751+i*.512
            z=(2.51**2-(a+2.341)**2)**.5
            y=3.187+.228*sin(i*1.4)
            turn(a,z,[(.118,y-.42),(.061,y)],ivory,'plaster',6)
            turn(a,z,[(.197,y-.109),(.294,y),(.083,y+.228)],'ec80af','fabric',8,.31)
            gem(a,y-.459,z-.006,.422,.187,.262,'439e89','forest')
    if style in (0,3,5):kitten(.51,.544,3.26,14)
    if style in (1,4,6):boots(-2.827,3.137)
    if style==2:pots(-4.177,2.97)
    if style==3:
        for u in (-4.4,4.373):
            H.turn(u,2.91,[(.22,3.18),(.324,3.38),(.3,3.92),(.16,4.06)],'ff8050','paint',8,.76)
            beam((u,4,2.91),(u,5.06 if u>0 else 6.422,2.91),.086,ink,'paint')
    if style==4:
        pipe([(-2,5.18,2.42),(-2,5.24,2.96),(-1.61,5.62,2.96),(.2,5.62,2.96),(.61,5.26,2.96),(.61,3.38,2.96),(.84,3.137,2.54),(1.23,3.137,2.12)],.15,copper)
    if style in (4,5,6):
        for x in [-.27,1.87]:pots(x,2.51,.81)

def neighbours():
    # The staged hamlet file obtains the kit names via ruins in the full game.
    sys.modules.setdefault('ruins',kit)
    import hamlet
    kit.GAME=str(PIC/'comparison')
    Path(kit.GAME,'models').mkdir(parents=True,exist_ok=True)
    for s in STYLES:
        for j in range(2):
            getattr(hamlet,s)(j)
            H.build(getattr(H,s+'_'+'ab'[j]))

def build(i,suffix,draft=False,check=False):
    global b,far,style,wall,wl,trim,accent,roof,doors,suffix_now
    suffix_now=suffix
    style=i
    wall,wl,trim,accent,roof=palette[i]
    name='hs_'+STYLES[i]+'_'+suffix
    H.b=b=B(729+i)
    doors=[]
    fn=globals()[dict(c='row',d='odd',e='yard')[suffix]]
    H.far=far=False
    fn()
    with b.far():
        H.far=far=True
        fn()
    def pts(*kk):return np.concatenate([o['p'] for k in kk for o in k['s']])
    p=pts(b.k,b.detv)
    lo,hi=p.min((0,1)),p.max((0,1))
    off=(lo+hi)*[.5,0,.5]
    for k in [b.k,b.detv,b.farv]:
        for o in k['s']:
            o['p']-=off
            assert o['u2'][...,0].min()>0
            white=o['c'][...,:3].min(-1)>.69
            o['c'][white,:3]=np.minimum(o['c'][white,:3],.75)
    b.anchor={k:(v-off).tolist() for k,v in b.anchor.items()}
    b.col=[a-off for a in b.col]
    w,_,d=hi-lo
    h=hi[1]
    x,z=doors[0]
    n,f,c=len(p),len(pts(b.farv)),sum(map(len,b.col))
    marks=' / '.join(' '.join('%.2f'%q for q in v) for v in b.anchor.values())
    stats=f'| {name} | {w:.2f} x {d:.2f} x {h:.2f} | {n} | {f} | {c} | {x-off[0]:.2f}, {z-off[2]:.2f} | {marks} |'
    print(stats,round(hi[2]-z,2),flush=True)
    if check:return
    if not draft:
        W,D,L,U=dict(c=(13,8,7,10),d=(11,10,8,13),e=(12,11,4,6.5))[suffix]
        assert w<=W and d<=D and L<=h<=U and abs(x-off[0])<=w/6
        assert np.isclose(lo[1],-1.5) and 1<=len(b.anchor)<=2
        assert 6000<=n<=30000 and f<2600
    b.save(name,0 if draft else 1.48,16)
    return stats
def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    if 'neighbours' in args:return neighbours()
    names=[s+'_'+j for s in STYLES for j in 'cde']
    chosen=[n for n in names if any(a in [n,n[:-2],n[-1]] for a in args)] or names
    if 'audit' in args:return audit(chosen)
    if 'catalogue' in args:return catalogue(args)
    if 'view' in args:
        if len(chosen)==21 and 'test' not in args and (PIC/'stats.txt').exists():
            audit(chosen)
        pictures(chosen,args)
        if len(chosen)==21 and 'test' not in args: catalogue(args)
        return
    rows=[]
    for name in chosen:
        rows.append(build(STYLES.index(name[:-2]),name[-1],'draft' in args,'check' in args))
    if len(rows)==21 and not ('check' in args or 'draft' in args):
        (PIC/'stats.txt').write_text('\n'.join(rows))
    elif 'check' not in args and 'draft' not in args and (PIC/'stats.txt').exists():
        old=(PIC/'stats.txt').read_text().splitlines()
        for label,row in zip(chosen,rows):
            old[names.index(label)]=row
        (PIC/'stats.txt').write_text('\n'.join(old))


def pictures(chosen,args):
    import bpy, mathutils
    from PIL import Image
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=4 if 'test' in args else (10 if 'street' in args else 7)
    scene.cycles.max_bounces=2
    scene.cycles.use_denoising=True
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.world.use_nodes=True
    skybg=scene.world.node_tree.nodes['Background']
    def add(obj,pos):
        o=bpy.data.objects.new('studio',obj)
        scene.collection.objects.link(o)
        o.location=pos
        return o
    def mat(o,night):
        m=bpy.data.materials.new('preview')
        m.use_nodes=True
        n=m.node_tree.nodes
        l=m.node_tree.links.new
        p=n['Principled BSDF']
        p.inputs['Roughness'].default_value=.67
        v=n.new('ShaderNodeVertexColor')
        v.layer_name=o.data.color_attributes[0].name
        uv=n.new('ShaderNodeUVMap')
        uv.uv_map=o.data.uv_layers[1].name
        sep=n.new('ShaderNodeSeparateXYZ')
        l(uv.outputs[0],sep.inputs[0])
        mix=n.new('ShaderNodeMixRGB')
        mix.blend_type='MULTIPLY'
        mix.inputs[0].default_value=.86
        l(v.outputs[0],mix.inputs[1])
        l(v.outputs[1],mix.inputs[2])
        l(mix.outputs[0],p.inputs['Base Color'])
        l(v.outputs[0],p.inputs['Emission Color'])
        val=n.new('ShaderNodeMath')
        val.operation='MULTIPLY_ADD'
        l(sep.outputs[1],val.inputs[0])
        val.inputs[1].default_value=-2.4 if night else -.24
        val.inputs[2].default_value=2.4 if night else .24
        l(val.outputs[0],p.inputs['Emission Strength'])
        for slot in o.material_slots:slot.material=m
    def render(names,mode,path):
        night=mode=='night'
        street=mode=='street'
        far=mode=='far'
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.object.delete(use_global=False)
        for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
        width=height=0
        keep=[]
        for nm in names:
            p=(ROOT/'game' if nm.startswith('hs') and nm[-1] in 'cde' else PIC/'comparison')/'models'/(nm+'.glb')
            bpy.ops.import_scene.gltf(filepath=str(p))
            objs=[]
            for o in list(bpy.context.selected_objects):
                base=o.name.split('.')[0]
                if o.type=='MESH' and (base=='far' if far else base in ['mesh','det']):
                    mat(o,night)
                    objs.append(o)
                elif night and base.startswith('at_'):
                    bulb=bpy.data.lights.new('lantern','POINT')
                    bulb.energy=61
                    bulb.shadow_soft_size=.39
                    bulb.color=(.3,1,.91) if 'cool' in base else (1,.477,.167)
                    add(bulb,o.location)
                else:o.hide_render=True
            pts=np.array([o.matrix_world@mathutils.Vector(c) for o in objs for c in o.bound_box])
            a,bb=pts.min(0),pts.max(0)
            height=max(height,bb[2])
            for o in objs:
                o.location.x+=width-a[0]
                if street:o.location.y-=a[1]+4.5
                keep.append(o)
            width+=bb[0]-a[0]+1.12
        width-=1.12
        for o in keep:o.location.x-=width/2
        bpy.ops.mesh.primitive_plane_add(size=560,location=(0,0,-.001))
        gm=bpy.data.materials.new('road')
        gm.diffuse_color=(.22,.196,.174,1)
        bpy.context.object.data.materials.append(gm)
        skybg.inputs[0].default_value=(.052,.109,.293,1) if night else (.48,.679,.94,1)
        skybg.inputs[1].default_value=.49 if night else .78
        sun=bpy.data.lights.new('sun','SUN')
        sun.energy=.54 if night else 3.7
        sun.color=(.56,.69,1) if night else (1,.87,.705)
        sun.angle=.076
        add(sun,(0,0,20)).rotation_euler=(.871,0,-.65 if mode!='back' else 2.42)
        cam=bpy.data.cameras.new('eye')
        loc=(3.2,-(144-3.2**2)**.5,1.7)
        if mode=='front':loc=(0,-12,1.7)
        if mode=='night':loc=(-2.76,-(144-2.76**2)**.5,1.7)
        if mode=='back':loc=(-10,16,11)
        if mode=='hero':loc=(10,-17,9.7)
        if far:loc=(14,-(6400-14**2)**.5,1.7)
        if street:loc=(4,-88,14)
        co=add(cam,loc)
        scene.camera=co
        co.rotation_euler=(mathutils.Vector((0,-.8 if not street else 0,height*.435))-co.location).to_track_quat('-Z','Y').to_euler()
        W,H=(2688,576) if street else ((432,368) if 'test' in args else (550,460) if far else (720,608))
        if street:cam.lens=36*88/(width+8)
        elif far:cam.lens=157
        elif mode in ['hero','back']:cam.lens=36*19/max(width*1.42,height*1.59,15)
        else:cam.lens=36*11.6/max(width*1.529,height*1.69,15.82)
        scene.render.resolution_x=W
        scene.render.resolution_y=H
        scene.render.filepath=str(PIC/(path+'.png'))
        bpy.ops.render.render(write_still=True)
    for m in ['front','day','hero','back','night','far','street']:
        if m not in args:continue
        if m=='street':
            for s in STYLES:
                if any(a.startswith(s) for a in chosen):
                    render(['hm_'+s+'_0'+j for j in '01']+['hs_'+s+'_'+j for j in 'abcde'],m,'street_'+s)
            continue
        names=['hs_'+a for a in chosen]
        for name in names:render([name],m,name+'_'+m)
        for j in range(0,len(names),9):
            group=names[j:j+9]
            sheet=Image.new('RGB',(1260,360*((len(group)+2)//3)))
            for k,name in enumerate(group):
                im=Image.open(PIC/(name+'_'+m+'.png'))
                im.thumbnail((418,358))
                sheet.paste(im,(420*(k%3),360*(k//3)))
            sheet.save(PIC/(m+'_'+group[0][3:]+'.png'))




def mill():
    # The old axle is pinned into the wall. Three splintered spars and one surviving ladder.
    with b.at((-1,0,-.52)):
        n=9 if far else 16
        with b.collide(not far):
            ring([(3.17,-1.5),(3.17,1.1),(2.44,7.38),(2.57,8.12)],'d8bc96','cobble',n)
            ring([(2.99,7.94),(2.71,8.58),(.87,10.49),(.21,10.77)],roof,'thatch',n)
        ring([(3.04,7.814),(3.04,8.186)],trim,'paint',n)
        radialwins(2.74,4.76,[-45,-90,-135,180,90],.86,1.12,16)
        radialwins(3.15,1.7,[-45,-90,-135,180],.9,1.07,16)
        if not far:
            for r,y in [(3.25,.4),(2.97,3.12),(2.65,6.28),(2.9,8.31),(1.42,10)]:
                ring([(r,y-.115),(r+.08,y),(r,y+.138)],ash if y<8 else oak,'planks',16,False)
            for j in range(16):
                with b.at(r=(0,j*22.5,0)):
                    beam((0,6.33,2.53),(0,7.876,2.941),.161,trim,'paint')
            H.turn(0,0,[(.18,10.45),(.37,10.76),(.073,11.41)],trim,'paint')
        with b.at((0,7.31,3.69),(0,0,32)):
            disc(0,0,-.61,.43,1.65,ash,'planks')
            for i,h in enumerate((4.31,1.79,2.555,3.76)):
                with b.at(r=(0,0,90*i)):
                    box(0,h/2,0,.273,h,.326,trim,'paint',.05)
                    if i!=1:
                        box(-.91,h/2+.56,0,.122,h-1.08,.147,ash)
                        for v in np.linspace(1.22,h-.075,2 if far else int(2*h)):
                            box(-.47,v,.02,1.26,.094,.181,oak)
                        if i!=2:
                            H.panels([[(-1.074,1.56,.112),(-.123,1.34,.085)],[(-1.26,h*.713,-.1),(-.116,h*.713,-.08)],[(-.883,h-.19,0),(-.09,h-.13,0)]],ivory)
                            if not far:box(-.534,h-.528,.038,.93,.256,.07,accent,'fabric')
                    if not far:box(0,h-.42,0,.33,.153,.364,iron,'brushed')
            if not far:
                disc(0,0,.178,.58,.199,accent)
                disc(0,0,.316,.293,.21,gold,'brushed')
    with b.at((2.146,0,.007)):
        rect(4.2,5.41,3.58)
        peak(4.2,5.41,3.58,2.88,.37)
        stack(1.37,3.34,-1.28,6.38)
        window(.486,4.19,2.71,.84,.88)
        window(.692,1.65,2.71,1.14,1.24,0,True)
        window(2.1,1.58,.03,1.16,1.21,90,True)
        window(.47,1.67,-2.71,1.18,1.19,180)
    solid(.224,1.032,2.225,2.36,3.15,.972,wall,wl)
    entry(.185,2.724,-1)
    if far:return
    ladder(-3.048,2.89,4.381)
    pots(1.618,3.03)
    boots(-1.243,3.33)
    for j in range(12):
        a=.69+.22*sin(j*.94)
        v=2.39+j*.321
        gem(a,v,2.78-.11*max(v-3,0),.418,.49,.358,'689343','forest')
def longship():
    rect(7.48,5.27,4.86)
    entry(-.461,2.654)
    fascia(0,3,0,7.49,5.37)
    for s in S:
        window(2.426*s,1.62,2.65,1.16,1.198,0,True)
        window(3.754*s,1.68,0,1.45,1.396,s*90,True)
        window(1.888*s,1.74,-2.65,1.38,1.187,180)
    # Inverted clinker hull, plank courses meet the keel high at each stem.
    stations=[(-5,.065,6.78),(-4.36,1.61,5.62),(-3.42,2.98,4.71),(0,3.55,4.34),(3.42,2.98,4.71),(4.36,1.61,5.62),(5,.065,6.78)]
    def hull(s,t):
        return [(x,lo+(7.66-lo)*t+.85*(abs(x)/5)**4,s*w*(1-t**1.71)) for x,w,lo in stations]
    for s in S:
        us=[0,.21,.69,1] if far else [0,.108,.198,.386,.564,.719,.869,1]
        for j,(a,c) in enumerate(zip(us,us[1:])):
            with b.collide(not far):
                H.panels(list(zip(hull(s,a),hull(s,c))),[accent,trim,ash,oak,ash,oak,ash][j] if not far else [accent,ash,oak][j],'paint' if not j else 'planks',True)
            if not far:pipe(hull(s,a),.078 if j else .137,trim if j else gold,'paint' if j else 'brushed',5)
        H.panels(list(zip(hull(s,0),[(x,y,0) for x,y,z in hull(s,0)])),trim,'paint',True)
        with b.at((s*4.91,0,0),k=(s,1,1)):
            path=[(-.21,6.61,0),(.087,7.69,0),(.09,8.934,0),(-.546,9.75,0),(-1.294,9.34,0),(-1.861,9.32,0)]
            b.loft([(p,r,r) for p,r in zip(path,[.21,.37,.316,.414,.31,.178])],'paint',accent,5 if far else 9,smooth=False)
            if not far:
                rod((-.41,9.72,0),(.086,10.64,0),.185,ivory,'marble',.018)
                for q in S:disc(-.757,9.64,.32*q,.093,.121,gold,'gold',7)
                turn(.095,0,[(.38,8.352),(.382,8.598)],gold,'brushed',8)
    pipe(hull(1,1),.206,accent,'paint',5)
    if far:
        for j in range(7):
            x=(j-3)*1.041
            disc(x,4.327+.31*abs(x)/3,3.58-.17*abs(x),.516,.153,accent if abs(x)>1.5 else trim,n=5)
        return
    for j in range(7):
        x=(j-3)*1.041
        shield(x,4.327+.31*abs(x)/3,3.58-.17*abs(x),.949)
        beam((x,3.94,2.593),(x,4.36,3.57-.17*abs(x)),.16,ash)
    for s in S:
        beam((3.62*s,3.08,2.63),(4.167*s,5.57,1.31),.265,ash)
        window(s*3.747,3.799,0,1.46,.85,90*s)
        window(2*s,3.69,-2.65,1.44,.764,180)
    for x in [-1.84,0,1.84]:
        window(x,3.574,2.667,1.058,.47)
    boots(-1.657,3.21)
    bench(2.29,3.262)
    kitten(2.399,.546,3.3)
def oasis():
    with b.at((-2.03,0,-.55)):
        rect(5.16,6.2,4.956)
        dome(4.94,2.42,3.333)
        window(-1.024,1.66,3.106,1.23,1.6)
        window(-.594,3.468,3.106,.781,1.056)
        for s in S:
            window(-2.583,1.63,s*1.53,.916,1.47,-90)
            window(s*1.33,1.72,-3.113,1.18,1.46,180)
    entry(-.928,2.563,-1)
    with b.at((2.536,0,-1.756)):
        rect(4.071,3.908,3.743)
        dome(3.74,1.814,2.26)
        for s in S:window(s*.824,1.59,1.963,.724,1.482)
        window(2.04,1.61,0,.812,1.405,90)
        window(.1,1.75,-1.963,1.071,1.57,180)
    with b.at((.69,0,-2.283)):
        solid(0,6.81,0,2.081,7.91,2.338,'d59765','plaster',.145)
        fascia(0,8.061,0,2.29,2.44)
        box(0,10.74,0,2.571,.415,2.711,wall,wl,.091)
        for i in range(4):
            with b.at(r=(0,90*i,0)):
                box(0,9.377,1.166 if i%2==0 else 1.051,1.621,1.942,.069,ink,'paint')
                if not far:
                    for s in S:
                        box(.262*s,9.35,1.17,.121,2.19,.43,wall,wl,.028)
                        box(.934*s,10.81,1.1,.268,.923,.278,brick,'tile')
                    box(0,8.36,1.186,1.91,.154,.335,accent,'tile')
    H.shade(2.761,3.524,-.036,4.185,3.825,.633,accent,ivory)
    solid(2.712,-.575,2.029,3.765,1.85,2.954,'bb6944','tile',.124)
    box(2.712,.39,2.029,3.57,.106,2.744,'2caeba','tile',.046,.23)
    if far:return
    for s in S:
        box(2.712+s*1.774,.437,2.03,.288,.243,3.113,ivory,'marble',.059)
        box(2.712,.437,2.03+1.421*s,3.549,.242,.288,ivory,'marble',.059)
    for i in range(7):
        x=1.454+.401*i
        turn(x,1.413+.61*sin(i*4),[(.196,.44),(.18,.48)],'619442',n=7)
        if i%2:gem(x,.539,1.413+.61*sin(i*4),.13,.18,.13,'f57670')
    for s in S:
        x=2.761+1.961*s
        for y in (.36,2.553):box(x,y,3.677,.24,.339,.241,brick,'tile',.049)
        beam((x,1.967,3.679),(x-.642*s,2.809,3.679),.115,ash)
    lamp(2.536,1.937,.626)
    pots(-4.127,2.983,1.25)
    H.jar(.48,0,3.231,1.154,accent)
    H.jar(.109,0,3.671,.56,brick)


def garden():
    rect(2.72,5.746,3.811)
    entry(0,2.888,1)
    solid(0,3.854,0,8.65,.584,6.812,trim,'paint',.106)
    with b.at((0,0,-.62)):
        rect(7.265,4.776,7.385,4.04)
        hip(9.655,7.034,7.356,2.44)
        with b.at((-1.234,0,0)):
            hip(5.213,4.258,9.201,1.592)
            turn(0,0,[(.316,10.75),(.368,11.13),(.118,11.38),(.181,11.67),(.026,12.68)],gold,'brushed',6)
        for s in S:
            window(s*2.246,5.916,2.402,1.356,1.986)
            window(s*3.642,5.83,.167,1.54,1.83,s*90)
            window(s*1.728,5.81,-2.395,1.612,1.566,180)
        window(0,5.825,2.404,1.409,2.32)
    for s in S:
        for j in S:
            x,z=s*3.733,j*2.826
            solid(x,1.156,z,.428,5.312,.428,trim,'paint')
            if not far:
                box(x,.326,z,.693,.81,.697,iron,'flagstone',.121)
                box(x,3.291,z,.769,.363,.798,ash,'planks',.061)
                beam((x,2.214,z),(x-s*1.268,3.697,z),.24,trim,'paint')
                beam((x,2.214,z),(x,3.697,z-j*1.268),.24,trim,'paint')
    if far:
        box(0,4.539,3.226,8.18,.848,.192,trim,'paint')
        for s in S:
            for j in S:
                box(s*(2.477+.5*j),1.103+.433*j,1.92,.53,.682,.53,fire,'paint',e=.84)
                h=.814+.433*j
                box(s*(2.477+.5*j),h/2,1.92,.224,h,.23,iron,'flagstone')
        return
    H.rail(0,4.104,3.224,8.11,trim)
    for s in S:
        for j in range(3):
            x=s*(1.91+j*.692)
            y=[1.082,1.987,1.436][j]+s*.216
            z=1.947-.56*j
            turn(x,z,[(.302,0),(.186,.19),(.113,y-.293)],iron,'flagstone',6)
            turn(x,z,[(.288,y-.323),(.35,y),(.27,y+.311)],fire if j!=1 else 'ff8453','paint',8,.91)
            turn(x,z,[(.469,y+.267),(.241,y+.432),(.056,y+.603)],roof,'slate',7)
            spray(x,.08,z+.172,1.09)
        box(s*2.54,.056,1.209,2.17,.19,3.378,'609348','forest',.041)
        for j in S:
            x=s*(2.704+j*.62)
            v=5.924+.325*j*s
            beam((x,v,2.49),(x,7.771,2.49),.047,ink,'paint')
            turn(x,2.49,[(.183,v-.362),(.292,v-.12),(.292,v+.132),(.177,v+.356)],'ff7043','paint',8,.769)
    window(0,1.72,-2.887,1.42,1.55,180)
    for s in S:window(1.365*s,1.74,-.161,1.464,1.527,90*s)
    boots(-1.087,3.39)
def bell():
    # A widening split follows the changing radius, with the furnace visible in the gap
    r=3.782
    roundwall(r,-1.5,3.47,16)
    radialwins(r,1.597,[-45,45,-90,90,-135,135,180],1.078,1.352,16)
    entry(0,3.736,-1)
    prof=[(4.582,3.064,23),(4.729,3.32,21),(4.681,3.639,20),(4.034,4.016,14),(3.671,4.671,24),(3.25,5.841,16),(3.04,7.376,29),(2.893,8.272,23),(2.608,8.929,19),(1.917,9.484,19),(.613,9.852,19)]
    if far:prof=[prof[i] for i in (0,2,4,6,8,10)]
    count=10 if far else 32
    def point(i,f,offset=0):
        R,y,a=prof[i]
        gap=max(.24,3.45-i*.381)
        u=radians(20+360*f+((a-20)+gap*(1-2*f))*(abs(2*f-1)**3))
        return ((R+offset)*sin(u),y,(R+offset)*cos(u))
    for i in range(len(prof)-1):
        t=gold if not far and i in (1,7) else copper
        with b.collide(not far):
            H.panels([(point(i,f),point(i+1,f)) for f in np.linspace(0,1,count+1)],t,'brushed',False)
        for f in (0,1):
            H.panels([(point(i,f,v),point(i+1,f,v)) for v in (0,-.249)],ink,'brushed')
        H.panels([(point(i,f,-.241),point(i+1,f,-.241)) for f in (0,1)],'ff7433','paint',e=.97)
    ring([(4.591,3.057),(4.592,3.062)],iron,'brushed',count)
    ring([(.87,9.626),(.81,10.041)],iron,'brushed',count)
    with b.at((0,10.594,0),(90,0,0)):
        # Closed cast suspension eye. Cross section swept about the horizontal axis.
        path=[(1.072,-.322),(1.727,-.322),(1.727,.322),(1.072,.322),(1.072,-.322)]
        if not far:path=[(1.02,-.21),(1.176,-.392),(1.579,-.392),(1.795,-.201),(1.795,.197),(1.579,.392),(1.176,.392),(1.02,.21),(1.02,-.21)]
        for j,((r,y),(s,v)) in enumerate(zip(path,path[1:])):
            def torus(a,R,Y):return (R*sin(a),Y,R*cos(a))
            H.panels([(torus(a,r,y),torus(a,s,v)) for a in np.linspace(0,2*pi,11 if far else 21)],gold if j==5 else copper,'brushed',False)
    if far:return
    for a in [0,45,-45,-90,90,135,-135,180]:
        with b.at(r=(0,a,0)):
            with b.at((0,6.706,3.132),(-9,0,0)):window(0,0,0,1.066,1.51)
            kite(0,8.576,2.861,.464,.712,gold,'brushed')
    for j in range(24):
        with b.at(r=(0,j*15,0)):
            disc(0,3.421,4.736,.122,.106,iron,'brushed',6)
    for s in S:
        with b.at(r=(0,s*22.5,0)):
            box(0,1.576,3.716,.337,3.131,.374,iron,'brushed',.074)
            for v in (.381,2.76):box(0,v,3.758,.501,.247,.46,gold,'brushed',.04)
    for u in [-1,1]:
        with b.at(r=(0,u*67.5,0)):
            pipe([(0,1.002,3.666),(0,1.011,4.037),(0,1.352,4.273),(0,2.841,4.273),(0,3.093,4.092)],.146,copper)
            for y in [1.619,2.497]:turn(0,4.273,[(.189,y),(.185,y+.145)],gold,'brushed',8)
    # The bronze worker's hammer and an offcut
    turn(1.389,4.119,[(.478,-.09),(.413,.681)],ash,'bark',9)
    with b.at((1.34,.862,4.151),(0,20,-16)):
        box(0,0,0,.345,.37,.691,iron,'brushed',.059)
        box(.55,0,0,1.16,.11,.13,oak)
def loghome():
    bark='ab6751'
    with b.at((0,2.767,-.315),(0,0,7)):
        with b.at(r=(0,0,-90)):
            n=9 if far else 18
            with b.collide(not far):
                ring([(3.037,-4.152),(3.14,-2.916),(2.857,2.21),(3.14,4.193)],bark,'bark',n)
            if not far:
                for i in range(17):
                    with b.at(r=(0,i*360/17,0)):
                        pipe([(0,-4.113,3),(.121,-2.911,3.09),(-.11,.53,2.91),(.12,2.24,2.803),(0,4.133,3.121)],.137 if i%2 else .089,'79424b' if i%3 else 'd3825d','bark',5)
        for s in S:
            with b.at((4.153*s,0,0),(0,90*s,0)):
                disc(0,0,.136,3.127,.342,ash,'bark',n)
                disc(0,0,.318,2.263,.046,ink,'bark',n)
                if not far:
                    for i in range(18):
                        with b.at(r=(0,0,i*20)):
                            box(0,2.643,.527,.941,.763,.607+.273*sin(i*3.76),ash,'bark',.056 if i%2 else 0)
                            box(0,2.643,.768,.918,.091,.237,bark,'bark')
                    window(0,0,.35,2.45,2.45)
    solid(0,.274,-.375,7.683,3.548,4.141,plum,'mossrock')
    solid(-.514,.986,2.571,2.927,4.972,1.38,wall,wl,.23)
    entry(-.513,3.281,-1)
    with b.at((-.563,0,2.619),k=(1,1,.771)):cap(3.343,2.119,1.28,-9,roof)
    with b.at((1.386,0,-.076),(0,0,-11)):
        rod((0,4.557,0),(0,8.072,0),.992,wall,wl,1.136,10)
        cap(7.816,2.224,1.919,3,'bc498e')
        window(0,6.688,1.025,.913,1.063)
    for x in (-2.339,1.74):window(x,3.103+.116*x,-3.438,1.41,1.34,180)
    window(-3.107,2.488,2.722,1.315,1.296)
    if far:
        for i in range(6):
            x=1.798+i*.421+.734*sin(i*.936)
            y=.345+i*.527
            z=3.32-i*.23
            box(x,y/2,z,.39,y,.38,wall,wl)
            box(x,y,z,1.129,.297,1.06,roof,'fabric')
        return
    for i in range(7):
        x=1.798+i*.34+.734*sin(i*.78)
        y=.345+i*.439
        z=3.32-i*.19
        turn(x,z,[(.27,-.23),(.156,y-.118),(.544,y)],wall,wl,7)
        turn(x,z,[(.442,y-.167),(.646,y),(.573,y+.118),(.32,y+.163)],['ce5c9d',roof][i%2],'fabric',9)
        turn(x,z,[(.526,y-.131),(.641,y-.027)],mint,'paint',9,.651,False)
        b.colbox((x,y-.151,z),(.948,.544,.864))
    for j in range(7):
        x=-3.78+j*.784
        y=5.476+x*.109
        gem(x,y,.02,.83,.42,.854,'5b9862','forest')
        if j%2:spray(x,y+.282,0,1.424,mint)
    window(3.036,4.24,2.547,.892,1.065)
    boots(-1.888,3.829)
def cart():
    solid(0,.012,0,6.84,3.024,5.53,ash,'planks')
    solid(0,1.786,0,8.713,.547,6.29,red,'paint',.116)
    for x in S:
        for z in S:
            with b.at((x*2.945,1.316,z*3.265),(0,90-90*z,0)):
                if far:
                    disc(0,0,0,1.412,.339,sky,n=10)
                    if z>0:
                        disc(0,0,.173,1.04,.081,oak,n=7)
                        pane(0,0,.25,.619,.619,red)
                else:
                    with b.at(r=(90,0,0)):
                        ring([(1.17,-.132),(1.414,-.131),(1.414,.166),(1.17,.166)],sky,'paint',16,False)
                        ring([(1.208,.167),(1.302,.174)],gold,'brushed',16,False)
                    for i in range(6):
                        with b.at(r=(0,0,i*30)):box(0,0,0,.129,2.486,.188,oak)
                    disc(0,0,.084,.39,.58,red)
                    disc(0,0,.393,.241,.177,gold,'brushed')
                    b.colbox((0,0,0),(2.471,2.485,.406))
    roundwall(3.318,1.978,5.115,16)
    radialwins(3.318,3.521,[-45,45,90,-90,135,-135,180],.917,1.31,16)
    tent(3.318,5.115,1.274,.649)
    roundwall(2.146,6.253,8.746,16)
    radialwins(2.146,7.454,[0,90,-90,180],1.254,1.253,16)
    tent(2.146,8.746,1.54)
    pennant(0,10.33,0,2.064)
    solid(0,.795,3.175,2.63,3.93,1.079,ivory,'fabric')
    box(0,2.797,3.209,2.96,.306,1.39,sky,'paint',.067)
    entry(0,3.734,-1)
    if far:return
    for s in S:
        for v in (1.591,1.982):
            box(0,v,s*3.157,8.632,.09,.074,gold,'paint')
        for i in range(8):
            kite((i-3.5)*1.093,1.797,3.183*s,.366,.273,sky)
        beam((s*4.087,1.91,2.221),(s*4.449,6.695,2.221),.137,ash)
        with b.at((s*4.449,6.695,2.221),k=(-s,1,1)):
            H.rug(.635,-.16,0,1.181,2.023,sky)
            box(.591,0,0,1.49,.179,.141,oak)
            gem(0,.142,0,.142,.368,.138,gold)
    H.rug(0,4.669,3.373,1.823,1.619,sky)
    boots(1.192,4.29)
def odd():
    [mill,longship,oasis,garden,bell,loghome,cart][style]()

def hen(x,z,a,k,t):
    with b.at((x,0,z),(0,a,0),k=k):
        for s in S:
            rod((s*.082,0,0),(s*.082,.214,0),.033,gold,'paint',n=4)
            gem(s*.156,.328,-.066,.091,.124,.228,ash,'feather')
        gem(0,.311,0,.21,.212,.313,t,'feather',sub=2)
        gem(0,.552,.205,.144,.179,.14,t,'feather')
        gem(0,.741,.204,.064,.101,.137,red)
        gem(0,.496,.32,.062,.1,.058,red)
        rod((0,.556,.295),(0,.536,.461),.078,gold,'paint',.014,5)
        for s in S:
            gem(.108*s,.608,.267,.029,.031,.04,ink)
            rod((0,.29,-.17),(.092*s,.554,-.423),.128,trim,'feather',.018,5)
def orchard():
    # Crown shapes and growth habits vary by climate.
    x=[-4.698,-4.832,-4.473,-4.587,-4.75,-4.852,-4.62][style]
    top=[5.43,4.73,5.76,5.524,5.271,5.261,5.221][style]
    with b.at((x,0,1.412 if style!=2 else .721)):
        vine=style in (4,5,6)
        t='519355' if vine else 'c4946b'
        p=[(.24,2.37,0),(.11,3.779,0),(-.307,4.659,0),(-.196,5.415,0) if style==1 else (0,top,.197)]
        b.loft([(q,r,r) for q,r in zip(p,[.307,.316,.237,.161])],'forest' if vine else 'bark',t,6 if far else 9)
        if style==2:
            for i in range(8):
                with b.at(r=(0,i*45,0)):
                    v=4.588+.191*(i%3)
                    a=[(0,top,.2),(-.191,6.167,.788),(0,5.773,1.34),(0,v,1.867)]
                    for s in S:
                        H.panels([(q,np.add(q,[s*w,-.099,0])) for q,w in zip(a,[.026,.373,.269,.012])],'66a34f' if i%2 else '3b8760','forest')
            if not far:
                for i in range(5):gem(.34*sin(i*1.31),5.54,.271+.317*cos(i*1.31),.216,.302,.221,brick,'bark')
        elif style==1:
            for j in range(3):
                turn(-.196,0,[(1.444-j*.379,4.371+.547*j),(.072,5.177+.579*j)],['397565','489046','739846'][j],'forest',8,flat=True)
        elif style in (0,3):
            for i,(u,y,z,r) in enumerate([(-.91,5.01,.067,.948),(.91,5.211,-.341,1.15),(.263,5.236,.696,.968),(-.318,5.784,.026,1.077)]):
                c=['589344','8ba83f','70aa41','a6bc39'] if not style else ['b73852','e45966','dc3859','f77f7b']
                if not far:rod((-.213,4.17,0),(u,y,z),.191,t,'bark',.091)
                gem(u,y,z,r,r*.618,r*.87,c[i],'forest',sub=1 if far else 2)
                if not far:
                    for j in range(3):gem(u+.58*sin(j*2),y-.244+.189*j,z+.62*cos(j*2),.135,.161,.15,gold if not style else 'ffacac')
        else:
            with b.at((0,top,.19),(-12,0,14)):
                if far:
                    gem(0,0,0,1.159,1.132,.449,gold if style==4 else 'ca55be' if style==5 else red)
                    pane(0,0,.438,.798,.797,mint if style==5 else gold if style==6 else trim)
                else:
                    for i in range(9):
                        with b.at(r=(0,0,i*40)):
                            gem(0,.633,0,.312,.624,.259,[gold,'ee8532'][i%2] if style==4 else ['ca55be','f984bb'][i%2] if style==5 else [red,'fa7b37'][i%2])
                    disc(0,0,.205,.476,.412,trim if style==4 else mint if style==5 else gold,e=.69 if style==5 else 0)
            if not far:
                for s in S:
                    with b.at((s*.612,4.643,.036),(0,0,s*28)):gem(0,0,0,.962,.324,.423,'6dac41','forest',sub=2)
def gate():
    a=1.133
    end=5.086
    for j,x in enumerate([a,3.357,end]):
        solid(x,.228,3.329,.243,3.456,.24,trim,'paint',.041)
        if not far:
            box(x,1.266,3.329,.316,.161,.32,accent,'paint',.033)
            box(x,1.966,3.329,.339,.149,.34,gold,'brushed',.031)
    # The gate is swung right back against the outer return.
    if far:
        if style in (1,3,4,6):
            for x in [a,3.357]:box(x,2.261,3.33,.203,1.171,.204,trim,'paint')
            box(2.249,2.671,3.33,3.203,.31,.433,accent,'paint')
        box(4.23,.668,3.361,1.754,.926,.146,ash)
        box(end,.664,-.254,.151,.979,7.19,ash)
        box(2.801,.68,-3.683,4.76,1.064,.155,ash)
        return
    b.colbox((4.22,.61,3.39),(1.76,1.215,.192))
    b.colbox((end,.619,-.134),(.146,1.274,6.939))
    b.colbox((2.803,.619,-3.686),(4.797,1.271,.18))
    for i in range(6):
        box(3.489+i*.298,.711,3.415,.261,1.115+.098*sin(i*1.482),.11,oak,'planks')
    for y in (.383,1.01):
        box(4.26,y,3.527,1.789,.135,.121,trim,'paint')
        box(end,y,-.182,.151,.182,7.131,ash)
        box(2.753,y,-3.684,4.703,.179,.15,ash)
    beam((3.463,.311,3.555),(5.03,1.087,3.555),.123,accent,'paint')
    for z in [-3.685,-1.352,.965]:box(end,.527,z,.171,1.681,.217,trim,'paint')
    for x in [.434,2.82]:box(x,.544,-3.68,.212,1.675,.18,trim,'paint')
    if style in (1,3,6):
        for x in [a,3.357]:box(x,2.212,3.33,.183,1.12,.194,trim,'paint')
        box(2.249,2.671,3.33,3.203,.244,.428,accent,'paint',.044)
        if style==3:
            for s in S:
                with b.at((2.248+s*.8,2.924,3.33),(0,0,-12*s)):
                    box(0,0,0,1.768,.197,.893,roof,'slate',.047)
            box(2.248,3.125,3.33,.27,.256,1.021,trim,'paint',.043)
        if style==1:
            for s in S:beam((2.25+s*.92,2.57,3.33),(2.25+s*1.51,3.13,3.33),.189,oak)
            shield(2.25,2.731,3.534,.722)
        if style==6:
            for j in range(5):kite(1.49+j*.37,2.566,3.57,.272,.607,red if j%2 else gold)
    elif style==4:pipe([(a,1.97,3.328),(a,2.49,3.328),(1.521,2.856,3.328),(2.876,2.856,3.328),(3.361,2.37,3.328),(3.361,1.93,3.328)],.156,copper)
    elif style==5:
        for j,x in enumerate((a,3.357)):
            turn(x,3.329,[(.346,1.958),(.41,2.046),(.22,2.438-.127*j),(.03,2.467-.114*j)],roof,'fabric',8)
            turn(x,3.329,[(.354,1.958),(.411,2.041)],mint,'paint',8,.741,False)
def yard():
    with b.at((-2.377,0,-.037)):
        if style<4:
            rect(5.667,5.667,3.303)
            if style<2:peak(5.667,5.667,3.336,2.041,.479)
            if style==2:dome(3.294,1.813,2.347)
            if style==3:hip(6.884,6.887,3.31,1.766)
            window(-1.271,1.619,2.849,1.185,1.197,0,style<2)
            for s in S:
                window(2.846*s,1.691,-.296,1.372,1.235,90*s)
                window(s*1.33,1.694,-2.847,1.124,1.234,180)
            if style==0:
                window(.426,3.769,2.835,.656,.682)
                stack(1.791,3.08,-1.172,5.663,.417)
            if style==1 and not far:shield(-1.28,2.861,2.947,.885)
        else:
            roundwall(2.936,-1.5,3.16)
            radialwins(2.936,1.658,[-30,-90,90,-150,150],.966,1.229)
            solid(1.23,.513,2.376,2.433,4.026,.96,wall,wl,.146)
            if style==4:
                forge(2.936,3.192,1.795)
                stack(.317,4.821,0,6.082,.648)
            if style==5:cap(3.133,3.49,1.798,-6,roof)
            if style==6:tent(2.936,3.138,1.637)
    entry(-1.223,2.84,1)
    orchard()
    gate()
    if far:
        box(4.057,.64,-.261,1.421,.633,5.378,'759745','forest')
        box(4.211,1.103,3.452,1.71,.178,.196,accent,'paint')
        if style==2:
            box(2.987,2.72,-2.167,3.98,.259,2.23,accent,'fabric')
            for x in [1.121,4.852]:
                for z in [-3.212,-1.178]:box(x,1.328,z,.204,2.688,.201,oak)
        if style==4:
            for i in range(2):box(3.11+i*.948,1.28-i*.394,-3.06,.57,2.77-.736*i,.59,brick,'brick')
        if style==6:
            with b.at((.899,0,-2.948)):
                box(0,1.46,0,.132,3.164,.149,oak)
                pennant(0,2.998,0,1.517)
        return
    # A different use for each return wall
    if style==0:
        H.flowers(-3.698,.851,3.089,1.567)
        for j in range(4):spray(4.93,.961,-2.644+j*1.326,1.192,'ed6673')
    if style==1:
        for j in range(3):
            with b.at((5.192,.979,-2.077+j*1.822),(0,90,0)):shield(0,0,0,.817)
        bench(-3.742,3.433,1.784)
    if style==2:
        H.shade(2.986,2.874,-3.251,3.965,2.08,.423,accent,ivory,7)
        for x in (1.121,4.852):
            solid(x,.938,-3.268,.17,3.956,.169,oak,'planks',.02)
        H.rug(4.143,1.462,3.715,1.183,1.16,accent)
    if style==3:
        for v in [1.584,2.903]:
            turn(v,3.33,[(.134,1.715),(.262,1.87),(.266,2.146),(.124,2.294)],'ff8644','paint',8,.782)
            rod((v,2.276,3.33),(v,2.634,3.33),.046,trim,'paint')
        pots(-4.37,3.199)
    if style==4:
        for j in range(3):
            stack(2.973+j*.78,0,-3.038,2.844-j*.61,.342)
        shield(2.23,2.82,3.467,.861)
    if style==5:
        for j in range(4):
            z=-3.181+j*1.78
            x=4.826
            h=1.43+.422*sin(j*2)
            rod((x,.32,z),(x,h,z),.159,wall,wl)
            turn(x,z,[(.409,h-.033),(.466,h+.126),(.238,h+.478),(.038,h+.56)],'c3589f','fabric',9)
            turn(x,z,[(.444,h-.056),(.467,h+.092)],mint,'paint',9,.68,False)
    if style==6:
        H.rug(4.262,1.423,3.662,1.236,1.114,red)
        with b.at((.899,0,-2.948)):
            box(0,1.46,0,.132,3.164,.149,oak)
            pennant(0,2.998,0,1.517)
    # A raised bed and a stack of split logs seen end-on.
    solid(4.077,-.086,-.327,1.412,.988,5.162,ash,'planks',.057)
    box(4.077,.412,-.327,1.26,.071,5.018,'856047','dirt')
    for i in range(6):
        spray(4.087+.214*sin(i*3.8),.476,-2.431+i*.815,1.517 if i%2 else 1.172,gold if style!=5 else mint)
    for j in range(3):
        for i in range(4-j):
            x=1.334+i*.361+j*.18
            y=.184+.311*j
            z=-1.643+.058*sin(j*2+i)
            rod((x,y,-3.149),(x,y,z),.179,'bf8863','bark',n=7)
            disc(x,y,z,.142,.028,oak,'planks',7)
    b.colbox((1.912,.5,-2.409),(1.575,1.061,1.617))
    for i in range(2):
        box(1.813+i*.39,.014,2.192-1.455*i,1.124,.094,.887,'c1aa91','flagstone',.023)
    hen(2.131,2.244,27,1.127,ivory)
    hen(2.764,1.37,-49,.861,brick)
    if style in (0,3,5):kitten(-2.517,0,3.356,28)
    else:boots(-2.531,3.36)
    if style in (0,2,4):pots(-4.683,3.143,.943)

def audit(chosen):
    # Read the actual shipped accessors, including collision. Cast level rays towards
    # the door from the street to check for stray blocking triangles.
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    stats=(PIC/'stats.txt').read_text().splitlines()
    for label in chosen:
        name='hs_'+label
        row=next(line.split('|') for line in stats if name in line)
        x,z=map(float,row[6].split(','))
        raw=(ROOT/'game'/'models'/(name+'.glb')).read_bytes()
        magic,version,total,jlen=struct.unpack_from('<4sIII',raw)
        assert (magic,version,total)==(b'glTF',2,len(raw))
        js=json.loads(raw[20:20+jlen])
        def read(ix):
            a=js['accessors'][ix]
            v=js['bufferViews'][a['bufferView']]
            data=np.frombuffer(raw,{5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']],offset=28+jlen+v['byteOffset'],count=v['byteLength']//{5126:4,5125:4,5121:1}[a['componentType']])
            return data.reshape(a['count'],-1)
        counts={}
        degenerate=0
        bad=0
        for node in js['nodes']:
            if 'mesh' not in node:continue
            part=node['name']
            pr,=js['meshes'][node['mesh']]['primitives']
            att=pr['attributes']
            pos=read(att['POSITION'])
            ind=read(pr['indices']).reshape(-1,3)
            counts[part]=len(ind)
            assert np.isfinite(pos).all()
            if part=='col':
                tree=BVHTree.FromPolygons(pos.tolist(),ind.tolist(),all_triangles=True)
                for vx in np.linspace(x-.5,x+.5,5):
                    for vy in [.22,.6,1.1,1.67,1.97]:
                        hit=tree.ray_cast(Vector((vx,vy,z+4)),Vector((0,0,-1)),3.928)
                        assert hit[0] is None,(name,vx,vy,hit[0])
                continue
            u2=read(att['TEXCOORD_1'])
            assert np.isfinite(u2).all() and u2[:,0].min()>=1 and u2[:,0].max()<len(kit.L)
            assert u2[:,1].max()<=1
            normals=read(att['NORMAL'])
            assert np.isfinite(normals).all()
            v=pos[ind]
            face=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
            degenerate+=int((np.linalg.norm(face,axis=1)<1e-8).sum())
            bad+=int(((normals[ind].mean(1)*face).sum(1)<-1e-5).sum())
            if part=='mesh':assert np.isclose(pos[:,1].min(),-1.5)
        assert [counts['mesh']+counts['det'],counts['far'],counts['col']]==[int(row[i]) for i in [3,4,5]]
        assert 1<=sum(q['name'].startswith('at_') for q in js['nodes'])<=2
        assert not degenerate and not bad, (label,degenerate,bad)
        print(name,'passed',counts,'degenerate',degenerate,'reversed normals',bad,flush=True)
def catalogue(modes):
    from PIL import Image,ImageDraw,ImageFont
    font=ImageFont.load_default(size=18)
    for mode in ['day','night','far']:
        if mode not in modes:continue
        sheet=Image.new('RGB',(7*436,3*410),'#152031')
        draw=ImageDraw.Draw(sheet)
        for i,s in enumerate(STYLES):
            for j,k in enumerate('cde'):
                name='hs_'+s+'_'+k
                view=Image.open(PIC/(name+'_'+mode+'.png')).convert('RGB')
                view.thumbnail((432,366),Image.Resampling.LANCZOS)
                x=i*436+218
                y=j*410
                sheet.paste(view,(x-view.width//2,y+183-view.height//2))
                draw.text((x,y+383),name,anchor='mm',font=font,fill='#f5e6c8')
        sheet.save(PIC/('Houses2_'+mode+'.png'))
    if 'street' in modes:
        sheet=Image.new('RGB',(1400,7*310),'#152031')
        for i,s in enumerate(STYLES):
            im=Image.open(PIC/('street_'+s+'.png'))
            im.thumbnail((1400,304))
            sheet.paste(im,(0,310*i))
        sheet.save(PIC/'Streets.png')

if __name__=='__main__':main()















