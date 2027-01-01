"""Curbside fleet. Y up, +Z is the nose. Run in background Blender from tools."""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from math import pi, cos, sin, atan2, degrees
import numpy as np
from kit import B, hexc, norm

# width, length, height including fittings, belt, tyre, axle stations,
# cabin foot and eaves stations (rear to front), roof crown, enamel, trim
specs = {
'a':(2,4.6,1.50,.932,.354,-1.42,1.43, -1.63,-.90,.30,1.10,1.50,'b32641','ffcba0'),
'b':(2,4.1,1.55,.963,.355,-1.32,1.30, -1.89,-1.47,.33,1.14,1.55,'2166cd','fff8e0'),
'c':(2.1,4.7,2.10,1.01,.36,-1.49,1.52, -2.17,-2.13,.99,1.75,1.774,'ffe3ac','e65331'),
'd':(2,4.6,1.60,.963,.354,-1.45,1.46, -1.81,-1.19,.44,1.19,1.415,'ffa815','fff2be'),
'e':(2.1,4.6,1.85,1.108,.436,-1.282,1.44, -1.88,-1.78,.57,1.08,1.715,'485263','ff9531'),
'f':(2.1,4.8,1.80,1.123,.425,-1.58,1.55, -.40,-.31,.68,1.31,1.8,'86a888','ffd475'),
'g':(2,4.7,1.60,.958,.36,-1.49,1.48, -2.13,-1.76,.23,1.08,1.45,'f5efdc','2f9f9a'),
'h':(2,4.5,1.25,.836,.35,-1.385,1.37, -1.52,-.74,.09,1.03,1.25,'e85417','ffbc48'),
'i':(2.1,4.8,2.30,1.08,.365,-1.56,1.61, -2.22,-2.19,1.42,2.025,2.30,'65d7b3','ff7999'),
'j':(1.7,3.2,1.60,.922,.335,-.961,.954, -1.384,-.635,.315,1.35,1.60,'0bb4ac','fcdf78')}
ink='151e2c'; rubber='202532'; iron='374355'; steel='abbccd'; bright='e4edf0'
sun='fff4c3'; tail='ff3141'; ice='85c9e6'; glass='5897b5'; pink='ff7999'
X=(1,0,0); Y=(0,1,0); Z=(0,0,1)
def tint(c,k):
    return hexc(c)*k

def face(pts,col,out=X,light=0,kind='s',layer='paint'):
    v=np.array(pts,float)
    if np.dot(np.cross(v[1]-v[0],v[2]-v[0]),out)<0: v=v[::-1]
    b.tri([[v[0],v[j],v[j+1]] for j in range(1,len(v)-1)],None,None,layer,col,kind,light)

def box(x,y,z,dx,dy,dz,col,cut=0,light=0,layer='paint'):
    if cut and dz<.26 and not light and (layer=='leather' or dx<.26 or dy<.082):
        padded(x,y,z,dx,dy,dz,col,cut,layer)
    else:
        b.box((x,y,z),(dx,dy,dz),layer,col,cut,emit=light)

def padded(x,y,z,dx,dy,dz,col,cut,layer='paint'):
    # chamfered face extruded fore-aft
    with b.at((x,y,z)):
        b.extr(cham(0,0,dx,dy,cut),dz,layer,col)

def pipe(a,c,r,col,n=6,cap=False):
    b.cyl(a,c,r,layer='paint',tint=col,n=n,cap=cap)

def strip(p,q,width,col,out=X,light=0):
    v=norm(np.cross(out,np.subtract(p,q)))*width/2
    face([p+v,q+v,q-v,p-v],col,out,light)

def cham(cx,cy,w,h,k):
    l=cx-w/2; r=cx+w/2; u=cy+h/2; d=cy-h/2
    k=min(k,w*.48,h*.48)
    return [(l+k,d),(r-k,d),(r,d+k),(r,u-k),(r-k,u),(l+k,u),(l,u-k),(l,d+k)]

def panel(coords,depth,col,light=0,side=False):
    face([(depth,y,x) if side else (x,y,depth) for x,y in coords],col,X if side else Z,light)

def tile(x,y,w,h,depth,col,cut=.02,light=0,side=False):
    panel(cham(x,y,w,h,cut) if cut else [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],depth,col,light,side)

def wheel(radius,style):
    # +X is the outboard face. Moulded tyre, polished lip, recessed barrel.
    n=16
    with b.at(k=radius):
        a=np.arange(n)*2*pi/n
        circle=np.stack([np.zeros(n),np.cos(a),np.sin(a)],1)
        def ring(x,s): return circle*s+[x,0,0]
        def sweep(u,v,c,smooth=0):
            f=np.array([[i,(i+1)%n,(i+1)%n+n] for i in range(n)]+[[i,(i+1)%n+n,i+n] for i in range(n)])
            N=None
            if smooth:
                q=norm(circle*smooth+[1-abs(smooth),0,0])
                N=np.vstack([q,q])[f]
            b.tri(np.vstack([u,v])[f],N,None,'paint',c)
        rim=.58 if t in 'ef' else .715 if t=='h' else .65
        profile=[(-.65,.94),(-.56,1),(-.10,1),(0,.89),(.013,rim+.04),(.045,rim),(.044,rim-.076),(-.038,rim-.12)]
        # reverse ring sequence for radial outward normals
        for j,(c,m) in enumerate(zip([ink,rubber,'2b3039','252937',iron,bright,steel],[-.57,1,.52,.1,.4,0,-.45])):
            sweep(ring(*profile[j]),ring(*profile[j+1]),c,m)
        face(ring(*profile[0]),rubber,(-1,0,0))
        face(ring(*profile[-1]),ink)
        count={'a':7,'b':4,'c':6,'d':5,'e':6,'f':5,'g':8,'h':5,'i':4,'j':3}[t]
        for i in range(count):
            with b.at(r=(360*i/count,0,0)):
                R=rim-.045
                w=.51/count
                skew=.14 if t in 'adhgj' else 0
                panel([(-w,.07),(w,.07),(w+skew,R-.05),(skew-w*.7,R)],.027,steel if t in 'efh' else bright,side=True)
                panel([(-w,.09),(skew-w*.7,R),(skew-w*1.45,R-.03),(-w*1.36,.15)],.026,iron,side=True)
        face(ring(.048,.215)[::2],iron if t!='j' else col)
        face(ring(.056,.111)[::2],accent if t in 'defghij' else bright)
        if t not in 'efi':
            with b.detail():
                for j in range(5):
                    a=j*2*pi/5
                    tile(.167*cos(a),.167*sin(a),.053,.053,.051,steel,0,side=True)

def body():
    global F,R
    F=L-.045; R=L-(.289 if t=='e' else .045)
    # Shadow pan and wheel wells. Profile is shared by the openings and rolled lips.
    inner=w-.26
    box(0,low+.133,(F-R)/2,2*inner,.32,F+R-.12,ink)
    for s in (-1,1):
        with b.at(k=(s,1,1)):
            last=-R+.16
            for ax in (rear,front):
                with b.at((w+.014,r,ax)): wheel(r,t)
                u=r+.036; v=u+(.064 if t in 'ef' else .048 if t=='h' else .042)
                a=np.linspace(-pi/2,pi/2,11)
                def arch(rad,x):
                    return [(x,low,ax-rad)]+[(x,r+rad*cos(i),ax+rad*sin(i)) for i in a]+[(x,low,ax+rad)]
                well=arch(u,inner); lip=arch(u,w+(.076 if t=='h' else .051)); edge=arch(v,w)
                face(well,ink)
                flare=ink if t in 'efbij' else tint(col,1.24)
                for j in range(len(lip)-1):
                    k=j+1
                    d=(0,r-lip[j][1],ax-lip[j][2])
                    face([well[j],lip[j],lip[k],well[k]],ink,d)
                    face([lip[j],lip[k],edge[k],edge[j]],flare)
                    if 0<j<11:
                        face([edge[j],edge[k],(w,shoulder,edge[k][2]),(w,shoulder,edge[j][2])],col)
                flat(last,ax-v,inner)
                last=ax+v
            flat(last,F-.16,inner)
            # Upper shoulder and central deck
            a,bz=-R+.16,F-.16
            face([(w,shoulder,a),(w,shoulder,bz),(cw,belt,bz),(cw,belt,a)],tint(col,1.10),Y)
            if t!='f':
                face([(0,belt,a),(cw,belt,a),(cw,belt,bz),(0,belt,bz)],iron if t=='j' else col,Y)
            else:
                face([(0,belt,rb),(cw,belt,rb),(cw,belt,bz),(0,belt,bz)],col,Y)
                face([(cw-.083,belt,a),(cw,belt,a),(cw,belt,rb),(cw-.083,belt,rb)],ink,Y)
                face([(cw-.083,belt,a),(cw-.083,.69,a),(cw-.083,.69,rb),(cw-.083,belt,rb)],iron,(-1,0,0))
            for sign,end in ((1,F),(-1,R)):
                with b.at(k=(1,1,sign)):
                    # wrapped chamfered corners
                    A=end-.16
                    drop=(.095 if t in 'hj' else .046) if sign==1 else .02
                    p=[(w,low,A),(w,shoulder,A),(cw,belt,A)]
                    q=[(w-.153,low,end),(w-.133,shoulder-.024,end),(cw-.10,belt-drop,end-.014)]
                    for i in (0,1):
                        face([p[i],q[i],q[i+1],p[i+1]],col,(1,0,1))
                        face([q[i],(0,q[i][1],q[i][2]),(0,q[i+1][1],q[i+1][2]),q[i+1]],col,Z)
                    face([p[2],q[2],(0,q[2][1],q[2][2]),(0,belt,A)],col,Y)
                    face([p[0],q[0],(0,low,end),(0,low,A)],ink,(0,-1,0))
            # sills
            a=rear+r+.084; z=front-r-.084
            box(w-.022,low+.036,(z+a)/2,.095,.116,z-a,iron if t in 'abdg' else ink,.022)
            with b.detail():
                tile((z+a)/2,low+.058,z-a-.11,.022,w+.029,accent if t in 'defghj' else steel,.01,side=True)
    if t=='f':
        box(0,.69,(-R+rb+.113)/2,cw*2,.08,R+rb-.113,iron)
        box(0,.9,rb,2*cw,.446,.054,ink)
        box(0,.9,-R+.14,2*cw-.11,.437,.064,iron)

def flat(a,z,inner):
    face([(w,low,a),(w,low,z),(w,shoulder,z),(w,shoulder,a)],col)
    face([(inner,low,a),(w,low,a),(w,low,z),(inner,low,z)],ink,(0,-1,0))
    for i,k in ((a,-1),(z,1)):
        face([(inner,low,i),(w,low,i),(w,r,i),(inner,r,i)],ink,(0,0,k))

def cabin():
    # Each section runs from the centre rear, around the quarterlights to the centre front
    cargo=t in 'ci'
    roof='fffcf1' if t in 'bji' else ink if t in 'eh' else col
    inset=.065 if t in 'cefi' else .146 if t!='j' else .19
    top=H-.085 if t!='h' else H-.061
    def loop(u):
        d=u if t!='j' else 1-(1-u)**.5
        bulge=4*u*(1-u)
        x=cw-inset*d+(.008 if cargo else .023)*bulge
        a=rb+(rt-rb)*d; z=fb+(ft-fb)*d
        a-=bulge*min(.057,(rt-rb)*.15)
        z+=bulge*min(.065,(fb-ft)*.15)
        y=belt+(top-belt)*u
        k=.084 if t!='j' else .15
        return np.array([(0,y,a),(x-k,y,a),(x,y,a+k),(x,y,z-k),(x-k,y,z),(0,y,z)])
    for s in (-1,1):
        with b.at(k=(s,1,1)):
            cuts=[0,.052,.43,.761,.944,1] if t!='j' else [0,.055,.57,.86,.96,1]
            for j in range(len(cuts)-1):
                g,h=loop(cuts[j]),loop(cuts[j+1])
                rim=j==0 or j==len(cuts)-2
                for m in (0,1,3,4):
                    solid=m in (1,3) or (m==0 and cargo)
                    c=col if solid else ink if rim else glass
                    if t=='j' and m in (1,3): c=ink
                    face([g[m],g[m+1],h[m+1],h[m]],c,(1,0,-1 if m<2 else 1),kind='s' if solid or rim else 'g')
                def segment(row,f):
                    return row[2]+(row[3]-row[2])*f
                # side panes, division bars and solid rear quarters
                bars=[(0,1)]
                if cargo:
                    z=.39 if t=='c' else .64
                    bars=[(z,z+.08)]
                elif t in 'abdeg': bars=[(.475,.523)]
                elif t=='h': bars=[(.24,.28)]
                if t in 'beg': bars.append((.205,.235))
                def panes(row):
                    a=row[2][2]; l=row[3][2]-a
                    k=.046/l
                    p=[(0,col)]
                    if cargo: p.append(((bars[0][1]-a)/l,glass))
                    else:
                        p.append((k,glass))
                        for v,w0 in sorted(bars):
                            if v: p.extend([(v,ink),(w0,glass)])
                    p.extend([(1-k,col),(1,None)])
                    return [(segment(row,f),c) for f,c in p]
                u,v=panes(g),panes(h)
                for i,(p,c) in enumerate(u[:-1]):
                    if c==glass and rim: c=ink
                    face([p,u[i+1][0],v[i+1][0],v[i][0]],c,kind='g' if c==glass else 's')
            a=loop(1); mid=(rt+ft)/2
            e=a+[0,(H-top)*.55,0]; e[1:5,0]-=.009
            q=e.copy(); q[:,1]=H-.022; q[1:5,0]-=.047
            q[:3,2]+=.044; q[3:,2]-=.044
            q[0,1]=q[5,1]=H
            for j in range(5):
                out=(1,1,-1 if j<2 else 1)
                face([a[j],a[j+1],e[j+1],e[j]],roof,out)
                face([e[j],e[j+1],q[j+1],q[j]],roof,out)
            face([q[0],q[1],q[4],q[5]],roof,Y)
            face([q[1],q[2],q[3],q[4]],roof,Y)
            with b.detail():
                strip(loop(.055)[2]+[.003,0,0],loop(.055)[3]+[.003,0,0],.014,bright if not cargo else col)
    interior(top)

def interior(top):
    face([(-cw,belt+.002,rb),(cw,belt+.002,rb),(cw,belt+.002,fb),(-cw,belt+.002,fb)],ink,Y)
    y=belt-.044
    z=fb-(.925 if t in 'adgj' else .795)
    if t=='h': z=-.177
    if t=='f': z=.17
    box(0,belt-.012,fb-.263,2*cw-.15,.077,.305,ink,.032)
    box(.365,belt+.065,fb-.39,.415,.085,.16,iron,.04)
    box(0,belt+.073,fb-.412,.215,.135,.04,ink)
    box(0,belt+.073,fb-.437,.176,.092,.01,ice,light=.18)
    if t in 'ci':
        box(0,(belt+top)/2,.41 if t=='c' else .66,2*cw-.15,top-belt,.048,iron)
    for s in (1,-1):
        for zz in ([z,z-.83] if t in 'abdeg' else [z]):
            h=top-belt
            x=s*cw*.49
            with b.at((x,y,zz),(-12,0,0)):
                box(0,h*.22,0,.475,h*.64,.17,iron,.05,layer='leather')
                box(0,h*.65,0,.31,h*.30,.16,'90523c' if t in 'ag' else iron,.042,layer='leather')
                box(0,h*.405,.085,.33,.047,.012,accent)
    x=cw*.49; z=fb-(.784 if t=='h' else .635 if t in 'adg' else .546)
    pipe((x,y,fb-.19),(x,belt+.086,z),.043,ink)
    with b.at((x,belt+.086,z),(-24,0,0)):
        radius=.114 if t=='h' else .148
        for i in range(10):
            a=i*pi/5; d=a+pi/5
            pipe((radius*cos(a),radius*sin(a),0),(radius*cos(d),radius*sin(d),0),.017,ink,4)
        box(0,0,0,radius*2,.033,.035,steel)
        box(0,-.006,0,.102,.088,.055,ink)
        box(0,-radius*.6,0,.028,.12,.02,iron)


def doors():
    cargo=t in 'ci'
    for s in (1,-1):
        with b.at(k=(s,1,1)):
            end=min(fb-.196,front-r-.09) if t!='j' else .673
            mid=(rb+fb)/2
            start=.43 if t=='c' else .68 if t=='i' else -.32 if t=='f' else max(rb+.34,rear+.30) if t!='j' else -.646
            seams=[start,end]
            if t in 'abdeg': seams.insert(1,mid)
            with b.detail():
                for i,z in enumerate(seams):
                    a=max(z,rear+r+.10) if i==0 else min(z,front-r-.10)
                    q=[(w+.006,shoulder-(.11 if t in 'dci' else 0),z),(w+.006,shoulder-.128,z),
                       (w+.006,low+.22,a),(w+.006,low+.108,a-.044*(1 if i else -1))]
                    for p,k in zip(q,q[1:]): strip(p,k,.014,ink)
                    if i==len(seams)-1: continue
                    h=shoulder-(.174 if t in 'dci' else .088)
                    pos=z+.194
                    tile(pos,h,.228,.057,w+.009,ink,.022,side=True)
                    box(w+.026,h+.009,pos,.04,.032,.158,bright)
                strip((w+.006,low+.108,max(start,rear+r+.10)),(w+.006,low+.108,min(end,front-r-.10)),.013,ink)
            y=shoulder-.074
            if t=='d':
                y=shoulder-.056
                tile(.0,y,3.68,.092,w+.005,'ffe18a',0,side=True)
                for i in range(40):
                    for j in (0,1):
                        tile(-1.84+(i+.25+.5*j)*.092,y+(j-.5)*.046,.046,.046,w+.007,ink,0,side=True)
            if t=='c':
                tile(-.24,y,3.77,.114,w+.012,accent,0,side=True)
                tile(-.24,y-.09,3.77,.036,w+.012,'269398',0,side=True)
            if t=='i': tile(0,y,4.23,.119,w+.012,pink,0,side=True)
            if t=='h':
                panel([(-.967,.355),(-.96,.616),(-.3,.565),(-.75,.36)],w+.011,ink,side=True)
                for j in range(3):
                    strip((w+.016,.4,-.89+.078*j),(w+.016,.558,-.83+.078*j),.026,iron)
            if t in 'ef':
                box(w+.007,low-.025,0,.125,.084,1.56,steel,.018)
            if t!='h':
                # stamped crease in the doors
                a=rear+r+.147; d=front-r-.134
                c=low+.18
                panel([(a,c+.093),(d,c),(d,c-.014),(a+.141,c+.012)],w+.004,tint(col,.73),side=True)
                strip((w+.005,c+.092,a),(w+.005,c,d),.012,tint(col,1.39))
            if t in 'ci':
                # centre closure on the two rear cargo doors
                a=np.array([.008,belt,rb-.007])
                d=np.array([.008,H-.085,rt-.007])
                strip(a,d,.013,ink,(0,0,-1))
                for y0 in (belt+.148,H-.244):
                    e=rb+(rt-rb)*(y0-belt)/(H-belt)
                    box(.597,y0,e-.009,.147,.047,.045,iron)
            if t=='c':
                with b.at((cw-.021,1.355,-.835),(0,0,5.14)):
                    for j in range(3):
                        zz=.168*j
                        panel([(zz-.288,-.185),(zz-.114,-.185),(zz+.105,.0),(zz-.114,.184),(zz-.288,.184),(zz-.063,0)],.009,accent if j!=1 else '238a92',side=True)
                    for j in range(3):
                        tile(-.611-.057*j,(j-1)*.079,.338-.053*j,.04,.009,'238a92',0,side=True)
            # cantilever and two-tone mirror, inset rear face
            z=fb-.32
            y=belt+(.165 if cargo or t=='e' else .116)
            pipe((cw-.048,belt-.026,z+.05),(w+.039,y,z),.029,ink,5)
            x=W/2-.098
            box(x,y,z,.194,.12,.158,ink,.033)
            box(x,y+.022,z+.016,.196,.092,.135,roofcap(),.026)
            with b.at((x,y,z-.082),(0,180,0)):
                tile(0,.001,.147,.079,0,ice,.016)
            with b.detail(): box(x,y+.005,z+.085,.125,.015,.009,sun,light=.32)

def roofcap():
    return bright if t in 'bg' else accent if t in 'eij' else col

def corner(head,end,cy,tone):
    # Running light folded round the nose, and a continuous dark return on the chin.
    z=end-.16
    outward=(1,0,1)
    dz=.093 if t in 'ej' else .18
    a=end-.16-dz
    a=max(a,(front if head else -rear)+r+.106)
    if a>=z: a=z-.006
    p=[(w+.006,a),(w+.006,z),(w-.126,end+.015)]
    for i in range(2):
        u,v=p[i],p[i+1]
        def band(yy,hh,c,offset=0,light=0):
            l,h=yy-hh*.5,yy+hh*.5
            f=lambda q,y:(q[0]+offset,y,q[1]+offset)
            face([f(u,l),f(v,l),f(v,h),f(u,h)],c,outward,light)
        band(low+.043,.133,ink)
        band(low+.103,.027,iron if t in 'ef' else tint(col,.75),.003)
        band(cy+.011, .084 if head else .106,ink)
        band(cy+.018,.029 if head else .05,'ffb249' if head else tone,.005,.53)
    if head and t in 'adgh':
        x=w-.254
        panel([(x-.103,cy-.11),(x+.056,cy-.11),(x+.073,low+.15),(x+.002,low+.15)],end+.007,iron)
        tile(x+.017,cy-.156,.045,.066,end+.013,ink,.011)
    if t in 'ef':
        box(w-.149,low+.092,end-.094,.168,.224,.255,ink,.026)

def ends():
    for sign,end in ((1,F),(-1,R)):
        head=sign==1
        rugged=t in 'ef'
        with b.at(k=(1,1,sign)):
            # chin, air dam & satin skid plate
            y=low+.055
            width=w*2-.204
            box(0,y,end-.068,width,.154,.226,ink,.044)
            box(0,y+.075,end-.033,width-.067,.074,.15,iron if rugged else col,.031)
            box(0,y-.032,end+.024,width*(.63 if rugged else .76),.065,.042,steel if rugged else iron,.013)
            if head:
                h=shoulder-.182-y
                tile(0,y+.106+h*.275,w*1.17,h*.57,end+.006,ink,.051)
                with b.detail():
                    for j in range(2):
                        tile(0,y+.106+h*(.19+.18*j),w*(1-.09*j),.018,end+.009,iron,.007)
            else:
                tile(0,y+.181,.65,.12,end+.005,tint(col,.46),.046)
                tile(0,y+.215,.23,.025,end+.009,bright,0)
            cy=shoulder-.135
            if head and t in 'bdij': cy-=.016
            if t in 'ef': cy-=.034
            tone=sun if head else tail
            if (head and t in 'adefh') or (not head and t in 'adghj'):
                tile(0,cy,1.59 if W>=2 else 1.28,.164,end+.006,ink,.045)
                tile(0,cy,.80,.025,end+.011,steel if head else 'ae2236',0,0 if head else .35)
            for s in (-1,1):
                with b.at(k=(s,1,1)):
                    corner(head,end,cy,tone)
                    x=w-.346
                    if head and t in 'bcij':
                        for rad,dep,c,lit in ((.137,.009,ink,0),(.113,.013,steel,0),(.094,.017,iron,0),(.078,.021,tone,.86)):
                            panel([(x+rad*sin(k*pi/6),cy+rad*cos(k*pi/6)) for k in range(12)],end+dep,c,lit)
                        tile(x-.181,cy,.057,.115,end+.01,sun,.019,.62)
                    elif t in 'ef' and head:
                        tile(x,cy,.409,.225,end+.01,ink,.04)
                        for j in (-1,1):
                            tile(x+j*.091,cy,.14,.125,end+.015,sun,.026,.92)
                        tile(x,cy+.091,.30,.016,end+.018,accent,0,.52)
                    elif t in 'cefi' and not head:
                        tile(x+.08,cy-.062,.179,.328,end+.012,ink,.032)
                        for j,c in enumerate([tail,sun,tail]):
                            tile(x+.08,cy+.024-j*.09,.133,.059,end+.015,c,.014,.85 if j!=1 else .13)
                    else:
                        # swept lamp cassette with a luminous brow and separate projector
                        a=x-.211; z=x+.187; q=cy; h=.055 if t=='h' else .082
                        panel([(a-.04,q+h*.8),(a,q-h),(z-.032,q-h),(z,q-h*.56),(z,q+h),(z-.05,q+h*1.22)],end+.013,ink)
                        panel([(a,q+h*.36),(a+.04,q-.006),(z-.028,q+.012),(z-.028,q+h*.81)],end+.016,tone,1)
                        tile(z-.111,q-h*.45,.146,.032,end+.017,tone,.01,.77)
                        tile(a+.103,q-h*.48,.054,.027,end+.017,tone,0,.72)
                    with b.detail():
                        tile(w-.25,y+.16,.159,.068,end+.01,ink,.018)
                        tile(w-.25,y+.162,.102,.024,end+.017,tone,.008,.59)
                        tile(.09,cy,.038,.06,end+.015,accent,0)
            if head:
                # stamped bonnet creases and edge
                for s in (-1,1):
                    with b.at(k=(s,1,1)):
                        strip((cw-.138,belt+.003,fb+.005),(cw-.255,belt+.003,F-.16),.012,tint(col,.43),Y)
                        strip((cw-.172,belt+.004,fb+.005),(cw-.289,belt+.004,F-.16),.017,tint(col,1.28),Y)
                strip((-cw+.12,belt+.004,fb+.012),(cw-.12,belt+.004,fb+.012),.013,ink,Y)
            elif t in 'cfgi':
                strip((0,low+.24,end+.012),(0,shoulder-.04,end+.012),.014,ink,Z)

def identity():
    with b.detail():
        for s in (-1,1):
            with b.at(k=(s,1,1)):
                if t in 'dh':
                    # twin cowl vents
                    z=fb+.147
                    x=cw-.322
                    face([(x-.123,belt+.005,z),(x+.087,belt+.005,z),(x+.063,belt+.005,z+.117),(x-.086,belt+.005,z+.117)],iron,Y)
                    for j in range(3):
                        strip((x-.082,belt+.009,z+.031*j+.022),(x+.062,belt+.009,z+.031*j+.022),.014,ink,Y)
                if t=='h':
                    # charcoal longitudinal bonnet flashes
                    x=.208
                    for i,d in enumerate([.092,.026]):
                        a=x+.116*i
                        face([(a,belt+.007,fb+.019),(a+d,belt+.007,fb+.019),(a+d-.077,belt+.007,F-.164),(a-.077,belt+.007,F-.164)],ink,Y)
                    with b.at(k=(1,1,-1)):
                        tile(.426,low+.177,.28,.076,R+.009,steel,.025)
                        tile(.426,low+.177,.235,.054,R+.012,ink,.019)
                if t in 'abg':
                    y=shoulder-.059
                    tile(front+.212,y,.183,.051,w+.011,iron,.015,side=True)
                    tile(front+.216,y,.124,.023,w+.014,'ffb34b',.008,.47,side=True)
                if t=='d':
                    # On-demand service beacon glyph, echoed on the front doors
                    for j in range(2):
                        z=.527-.132*j
                        for k in (-1,1):
                            strip((w+.014,.539,z+.039),(w+.014,.539+.074*k,z-.053),.036,ink)
                    tile(.298,.539,.027,.149,w+.013,ink,0,side=True)
                    tile(.209,.694,.113,.017,F+.018,sun,0,.5)
                    tile(.209,.664,.113,.011,F+.018,iron,0)
                if t=='g':
                    tile(.0,low+.153,1.96,.03,w+.012,accent,.014,side=True)
                if t in 'bj':
                    for j in range(3):
                        strip((w+.012,low+.248,-.44+.093*j),(w+.012,low+.146,-.502+.093*j),.039,roofcap())
                if t in 'ef':
                    for j in range(3):
                        tile(front-.228-.066*j,shoulder-.061,.029,.069,w+.015,ink,.014,side=True)
                if t in 'ag':
                    with b.at(k=(1,1,-1)):
                        tile(.541,low+.176,.201,.059,R+.012,iron,.018)
                        tile(.541,low+.176,.158,.036,R+.014,ink,.012)
    if t in 'abdghj':
        # rear-view mirror hanging from the header
        box(0,H-.181,ft+.008,.214,.063,.036,ink)
        box(0,H-.128,ft,.03,.085,.033,iron)

def props():
    if t in 'bg':
        box(0,H-.058,rt-.036,1.293,.071,.206,roofcap() if t=='b' else col,.029)
        with b.at((0,H-.062,rt-.141),(0,180,0)):
            tile(0,0,.52,.035,0,tail,.011,.76)
    if t=='d':
        box(0,H+.02,-.19,.77,.066,.264,ink,.025)
        b.box((0,H+.101,-.19),(.683,.168,.214),'paint','ffe086',.032,emit=.85,taper=.81)
        for s in (-1,1):
            with b.at((0,H+.107,-.19),k=(s,1,s)):
                for i in range(3):
                    z=(i-1)*.16
                    for k in (-1,1):
                        strip((z-.048,k*.037,.112),(z+.01,0,.112),.024,ink,Z)
                    strip((z+.047,-.046,.112),(z+.047,.046,.112),.02,ink,Z)
    if t in 'cg':
        for z in (-1.1,.04):
            box(0,H+.025,z,1.45,.046,.087,iron)
            for s in (-1,1): box(.602*s,H+.01,z,.115,.088,.121,ink)
    if t=='g':
        # surfboard, tapered stringer and two webbing ties
        b.loft([((.112,y,z),x,.05) for z,x,y in [(-1.969,.146,1.55),(-1.51,.271,1.541),(-.55,.334,1.541),(.37,.239,1.541),(.71,.13,1.545),(.805,.025,1.55)]],'paint','ff8548',10,sq=.74)
        box(.112,1.593,-.57,.072,.012,2.61,sun)
        for z in (-1.1,.04): box(.112,1.555,z,.663,.09,.054,ink)
    if t=='c':
        for x in (-.684,.684): box(x,H+.069,-.6,.037,.068,2.349,iron)
        for i,(x,z,dx,dz,h) in enumerate([(-.314,-1.23,.61,.8,.273),(.31,-1.138,.54,1,.221),(-.234,-.411,.77,.66,.192),(.376,-.22,.39,.674,.26),(-.182,.24,.67,.46,.205)]):
            y=H+.049+h/2
            box(x,y,z,dx,h,dz,['d78a49','be7144','ffba64','be6740','de9251'][i],.02)
            box(x,y,z,.075,h+.006,dz+.004,'ffda95')
            box(x+.145,y+h/2,z+.073,.119,.008,.166,sun)
        for z in (-1.318,-.29):
            box(0,2.088,z,1.29,.021,.052,iron)
            for s in (-1,1): pipe((s*.64,2.08,z),(s*.68,1.83,z),.022,iron,4)
    if t=='e':
        box(0,.98,-2.001,.29,.34,.20,ink)
        with b.at((0,.997,-2.276536),(0,90,0)): wheel(.419,t)
        box(0,H+.065,.362,1.237,.14,.16,ink,.032)
        for j in range(-4,5):
            tile(j*.127,H+.065,.095,.067,.447,sun,.01,.88)
    if t=='f':
        for x,z,angle,h in [(-.348,-1.70,6,.687),(.336,-1.61,-7,.532),(.18,-.873,0,.59)]:
            with b.at((x,.725,z),(0,angle,0)):
                box(0,h/2,0,.593,h,.571,'a56138')
                for s in (-1,1):
                    for j in (0,1):
                        box(s*.26,h/2,.259*(2*j-1),.075,h+.022,.072,'f5b765')
                        box(0,.055+j*(h-.11),s*.292,.592,.073,.042,'e29b50')
                    with b.at((0,h/2,s*.30),(0,0,s*39)): box(0,0,0,.651,.056,.025,'ffbd64')
                box(0,h+.012,0,.597,.05,.597,'d78e4d')
        for s in (-1,1):
            q=[(-.833,1.12,-1.62+.23*s),(-.66,1.465,-1.62+.177*s),(-.05,1.465,-1.62+.013*s),(.638,1.31,-1.62-.165*s),(.837,1.12,-1.62-.23*s)]
            for a,c in zip(q,q[1:]): pipe(a,c,.026,'ffe09b',6)
    if t=='h':
        for s in (-1,1):
            with b.at((.564*s,1,-1.871),(-24,0,0)): box(0,0,0,.062,.345,.144,ink)
            box(s*.86,1.143,-1.936,.041,.144,.295,col)
        box(0,1.15,-1.936,1.716,.079,.279,ink,.025)
    if t=='i': kiosk()

def kiosk():
    for s in (-1,1):
        with b.at(k=(s,1,1)):
            x=cw-.013
            with b.at((x,1.597,-.772),(0,0,3.28)):
                box(0,0,0,.057,.834,2.372,ink,.023)
                box(.023,0,0,.038,.772,2.295,'ffefd3')
                for j in range(6):
                    tile(0,j*.113-.26,2.272,.012,.047,'d89685',0,side=True)
                box(.043,-.391,0,.11,.069,2.442,pink)
                for z in (-.906,.906): box(.069,-.342,z,.052,.141,.076,steel)
                for i in range(13):
                    z=-1.274+i*.196
                    c=pink if i%2==0 else sun
                    b.cyl((.074,.472,z),(.074,.472,z+.196),.085,layer='fabric',tint=c,n=6,cap=False)
                    panel([(z,.46),(z+.196,.46),(z+.196,.359),(z+.098,.331),(z,.359)],.151,c,side=True)
                for j in (-1,1):
                    pipe((.074,.472,j*1.25),(.074,.472,j*1.323),.096,iron,8,True)
                # scoop, cone and sprinkles
                panel([(-.17,-.026),(.17,-.026),(0,-.301)],.058,'e49750',side=True)
                for j in (-1,1):
                    panel([(j*.082+.139*cos(k*pi/6),.078+.14*sin(k*pi/6)) for k in range(12)],.063,pink,side=True)
                panel([(.119*cos(k*pi/6),.178+.119*sin(k*pi/6)) for k in range(12)],.065,'9e544a',side=True)
                for j in range(6): tile((j%3-1)*.101,.031+(j//3)*.085,.051,.021,.069,sun,0,side=True)


def distant():
    # Fixed topology for traffic. Opaque sky-tinted glass, 8-sided tyres and 4-sided hubs.
    sky='34576d'
    def row(y,x,a,z,d):
        return [(x-d,y,z),(x,y,z-d),(x,y,a+d),(x-d,y,a),(-x+d,y,a),(-x,y,a+d),(-x,y,z-d),(-x+d,y,z)]
    def skin(q,u,colors):
        for j,c in enumerate(colors):
            i=(j+1)%8
            face([q[j],q[i],u[i],u[j]],c,(q[j][0]+q[i][0],0,q[j][2]+q[i][2]) if j not in (1,5) else (q[j][0],0,0))
    p=row(low,w-.022,-R,F,.15); q=row(belt,cw,-R,F,.15)
    face(p,ink,(0,-1,0)); skin(p,q,[col]*8); face(q,col,Y)
    a=row(belt,cw,rb,fb,.1)
    u=row(H-.068,cw-(.065 if t in 'cefi' else .144),rt,ft,.1)
    v=row(H,u[1][0]-.032,rt+.014,ft-.014,.10)
    roof='ffffff' if t in 'bij' else ink if t in 'eh' else col
    cargo=t in 'ci'
    colors=[col,col if cargo else sky,col,col if cargo else sky,col,col if cargo else sky,col,sky]
    if t=='j':
        m=row(1.356,cw-.044,-1.157,1.064,.127)
        skin(a,m,colors); skin(m,u,colors)
    else: skin(a,u,colors)
    skin(u,v,[roof]*8);face(v,roof,Y)
    for s in (-1,1):
        with b.at(k=(s,1,1)):
            for ax in (rear,front):
                q=[(w+.02,r+r*cos(i*pi/4),ax+r*sin(i*pi/4)) for i in range(8)]
                face(q,rubber)
                for j in range(8):
                    m=q[j]; n=q[(j+1)%8]
                    face([m,n,(w-.211,n[1],n[2]),(w-.211,m[1],m[2])],rubber,(0,m[1]-r,m[2]-ax))
                face([(w+.023,r+.55*r*cos(i*pi/3),ax+.55*r*sin(i*pi/3)) for i in range(6)],steel)
            for k,z,c in [(1,F,sun),(-1,R,tail)]:
                with b.at(k=(1,1,k)): tile(w-.362,shoulder-.148,.297,.092,z+.012,c,0,.84)
            x=u[1][0]
            if cargo:
                face([(cw+.006,belt,.471),(cw+.006,belt,fb-.12),(x+.006,H-.068,ft-.117),(x+.006,H-.068,.471)],sky)
            elif t not in 'fj':
                mid=(fb+rb)/2
                face([(cw+.006,belt,mid),(cw+.006,belt,mid+.089),(x+.006,H-.068,mid+.089),(x+.006,H-.068,mid)],ink)
            tile((front+rear)*.5,low+.035,front-rear-2*r,.089,w-.016,ink,0,side=True)
            # Mirror silhouette and corner markers
            m=fb-.32
            face([(cw-.041,belt+.025,m),(W/2,belt+.071,m),(W/2,belt+.162,m),(cw-.041,belt+.162,m)],iron,Z)
            if t=='d':
                for i in range(5):
                    for k in (-1,1):
                        tile((i-2)*.756+.189*k,shoulder-.09+.026*k,.373,.054,w-.004,'ffcf55',0,side=True)
            if t=='h':
                face([(.566,belt,-1.82),(.566,belt,-1.7),(.566,1.17,-1.863),(.566,1.17,-1.981)],ink)
                face([(.566,belt,-1.82),(.503,belt,-1.82),(.503,1.17,-1.981),(.566,1.17,-1.981)],ink,(0,0,-1))
            if t in 'dic':
                tile(0,shoulder-.09,2*L-.61,.104,w-.009,{'d':iron,'i':pink,'c':accent}[t],0,side=True)
            if t=='i':
                face([(cw+.01,1.19,-1.97),(cw+.01,1.19,.416),(x+.025,2.03,.416),(x+.025,2.03,-1.97)],sun)
                box(x+.033,2.071,-.77,.134,.161,2.58,pink)
    for sign,end in ((1,F),(-1,R)):
        with b.at(k=(1,1,sign)):
            tile(0,low+.068,2*w-.34,.136,end+.008,ink,0)
            tile(0,shoulder-.148,2*w-.38,.173,end+.005,ink,0)
            if sign==1: tile(0,low+.232,w*1.14,.165,end+.005,ink,0)
    if t=='d': box(0,H+.089,-.19,.679,.191,.215,'ffe086',light=.79)
    if t=='c':
        box(0,H+.135,-.58,1.31,.27,2.18,'bf7a47')
        box(-.26,H+.162,-1.23,.631,.336,.83,'ebae5c')
    if t=='f':
        face([(-cw+.087,belt+.008,rb),(cw-.087,belt+.008,rb),(cw-.087,belt+.008,-2.123),(-cw+.087,belt+.008,-2.123)],ink,Y)
        box(0,1.2,-1.53,1.29,.374,.85,'d39353')
    if t=='e':
        box(0,H+.065,.362,1.237,.14,.16,ink)
        tile(0,H+.07,1.09,.063,.451,sun,0,.68)
        b.cyl((0,1,-2.29),(0,1,-1.98),.423,layer='paint',tint=rubber,n=6)
    if t=='g':
        b.prism([(-.083,-1.915),(.306,-1.915),(.429,-.52),(.327,.445),(.11,.769),(-.139,.445),(-.208,-.52)],1.474,1.60,'paint','ff8548')
    if t=='h': box(0,1.15,-1.936,1.737,.095,.279,ink)

def count(k):
    return sum(len(d['p']) for s in k.values() for d in s)

def car(key):
    global b,t,W,L,height,belt,r,rear,front,rb,rt,ft,fb,H,col,accent,w,cw,low,shoulder
    t=key
    W,length,height,belt,r,rear,front,rb,rt,ft,fb,H,col,accent=specs[t]
    L=length*.5
    w=W/2-.093; cw=w-.069
    low=.282 if t in 'ef' else .163 if t=='h' else .213
    shoulder=belt-(.046 if t=='h' else .072)
    b=B()
    body()
    cabin()
    doors()
    ends()
    props()
    identity()
    with b.far(): distant()
    b.colbox((0,.75,0),(2*w,1.4,length-.12))
    points=np.vstack([d['p'].reshape(-1,3) for k in (b.k,b.detv) for ds in k.values() for d in ds])
    print(t,'near',count(b.k)+count(b.detv),'far',count(b.farv),'min',points.min(0).round(4),'max',points.max(0).round(4),flush=True)
    assert count(b.k)+count(b.detv)<=9000 and count(b.farv)<520
    assert np.allclose([points.min(0),points.max(0)],[[-W/2,0,-L],[W/2,height,L]],atol=.0005)
    b.save('car_'+t,.48,20)

if __name__=='__main__':
    for key in specs: car(key)





