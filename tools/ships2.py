"""The long crossing. Shared shipwright's patterns in the station coordinates of ships.py.
Run in background Blender. Optional arguments after -- are 'proof' or 'measure'.
"""
import os, sys, runpy
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
from math import sin, cos, pi, ceil, sqrt, degrees, atan2, hypot
import numpy as np
import ships as legacy
from kit import B, hexc, norm, frame

W,M,F,P='planks','brushed','fabric','paint'
tar,iron,patina,brass,edge='241f20','343539','655140','996c43','c1955d'
wood,oak,light,hemp='51362c','795036','a87950','917458'
amber='ffa249'
both=(-1,1)
A=np.asarray
up=A([0.,1,0])
stations=legacy.stations
Z,X,H=A(stations).T
def width(z):return np.interp(z,Z,X)
def rgb(c):return hexc(c) if isinstance(c,str) else A(c)
def mix(a,b,t):return rgb(a)*(1-t)+rgb(b)*t
def count(b):return [sum(len(d['p']) for st in sets for d in st.get('s',[])) for sets in ((b.k,b.detv),(b.farv,))]

# Strips are wound across the section first, then down the length.
def strip(b,Q,l,c,flip=False,N=None,UV=None):
    Q=A(Q)
    a=np.arange(len(Q)*len(Q[0])).reshape(Q.shape[:2])
    idx=np.stack([a[:-1,:-1],a[:-1,1:],a[1:,1:],a[1:,:-1]],2).reshape(-1,4)
    idx=idx[:,[0,1,2,0,2,3]].reshape(-1,3)
    if flip:idx=idx[:,::-1]
    if np.ndim(c)==3:c=A(c).reshape(-1,3)[idx]
    b.tri(Q.reshape(-1,3)[idx],None if N is None else N.reshape(-1,3)[idx],
          None if UV is None else UV.reshape(-1,2)[idx],l,c)

def close(b,ring,l,c,reverse=False):
    v=A(ring)[::-1] if reverse else A(ring)
    b.tri([[v[0],a,d] for a,d in zip(v[1:],v[2:])],None,None,l,c)

def beam(b,a,d,w,c=wood,h=None,l=W,bevel=False,cap=True):
    a,d=A(a),A(d)
    x,y,_=frame(d-a)
    h=h or w
    k=min(w,h)*.16
    u,v=w*.5,h*.5
    prof=[(u,-v+k),(u,v-k),(u-k,v),(-u+k,v),(-u,v-k),(-u,-v+k),(-u+k,-v),(u-k,-v)] if bevel else [(u,-v),(u,v),(-u,v),(-u,-v)]
    r=A([x*i+y*j for i,j in prof+prof[:1]])
    strip(b,[a+r,d+r],l,c)
    if cap:
        close(b,a+r[:-1],l,c,True)
        close(b,d+r[:-1],l,c)

def rod(b,p,q,r,c=tar,n=5,l='leather',r2=None,cap=False):
    b.cyl(p,q,r,r2,l,c,n,cap=cap)
def tube(b,ps,r,c=tar,n=5,l='leather',cap=False):
    b.loft([(p,t,t) for p,t in zip(ps,np.broadcast_to(r,len(ps)))],l,c,n,cap=cap)
def ring(b,p,r,t,c=brass,l=M,n=24,side=False,m=6):
    tube(b,[A(p)+(r*cos(a),r*sin(a) if side else 0,0 if side else r*sin(a)) for a in np.linspace(0,2*pi,n+1)],t,c,m,l)
def band(b,p,r,h,c=iron,n=12):
    rod(b,A(p)-h*.5*up,A(p)+h*.5*up,r,c,n,M)
def tie(b,p,q,r=.051,sag=.2,c=tar,n=4):
    tube(b,[A(p)*(1-t)+A(q)*t-4*t*(1-t)*sag*up for t in (0,.333,.667,1)],r,c,n)
def bolt(b,p,d,r=.055):
    d=A(d)
    x,y,_=frame(d)
    close(b,[A(p)+d*.029+r*(cos(a)*x+sin(a)*y) for a in np.arange(5)*pi*.4],M,edge)

def clinch(b,p,d,r=.054):
    x,y,z=frame(d)
    ring=A([r*(cos(a)*x+sin(a)*y) for a in np.linspace(0,2*pi,5)])
    strip(b,[p+ring-z*.013,p+ring*.79+z*.022],M,brass)
    close(b,(p+ring*.79+z*.022)[:-1],M,edge)

def inherited(b,sky):
    # Keep the actual closed deck prisms, rail spans, inclined ramp boxes and
    # fittings. Discard the temporary render mesh and its old light anchors.
    old=B()
    with old.at(k=.81 if sky else (1,1,.958)):
        legacy.big_hull(old,sky)
        legacy.fittings(old,sky)
        for z,y in ([(-1,4)] if sky else [(-13.65,7),(-2,4),(10,4)]):
            old.colbox((0,y+2,z),(.77,4,.77))
    b.col=old.col

def hull(b,sky,far):
    zz=sorted(set(Z))
    if not far:zz=sorted(set(zz+[-14,-8,-2,1,5.5,13,16.5]))
    def section(z):
        w=width(z)
        k=max(0,abs(z)-13)
        a=np.sign(z)*k
        d=z-k*(.53 if z>0 else -.36)
        return A([(w,4,z),(w*1.035,2.54,z),(w*1.024,.92,z-.07*a),
                  (w*.89,-.62,z-.20*a),(w*.54,-2.56+.18*k,d),(.18,-3.46+.21*k,d)])
    # A stepped rabbet on every strake. The raised lower lip casts a long tar line.
    def surf(z,t,off=0):
        j=min(int(t),4)
        a,d=section(z)[j:j+2]
        return a+(d-a)*(t-j)+norm(A([a[1]-d[1],d[0]-a[0],0]))*off
    rows=[0,1,3,5] if far else [0,.33,.67,1,1.33,1.67,2,2.33,2.67,3,3.25,3.5,3.75,4,4.5,5]
    for s in both:
        with b.at(k=(s,1,1)):
            for i,(a,d) in enumerate(zip(rows,rows[1:])):
                wet=not sky and a>=2.33
                c=mix(wood,'302728',a/5) if not wet else mix('555339','272622',min(1,(a-2.33)*.55))
                if far:
                    strip(b,[[surf(z,a),surf(z,d)] for z in zz],W,c,True)
                    continue
                Q=[];C=[]
                for z in zz:
                    v=c*b.r.uniform(.74,1.24)*(1+.12*sin(5.2*i))
                    if wet and i in (7,8):v=mix(v,'747045',b.r.uniform(.03,.72))
                    Q.append([surf(z,a,.005),surf(z,d-.036,.094),surf(z,d-.016,.084),surf(z,d,.005)])
                    C.append([v*.64,v,v*1.38,rgb(tar)])
                strip(b,Q,W,C,True)
            for i in ([] if far else [0,3,6,10]):
                t=rows[i]
                Q=[]
                for z in zz:
                    Q.append([surf(z,t,-.01),surf(z,t,.22),surf(z,t+.16,.22),surf(z,t+.16,-.01)])
                strip(b,Q,M if i==3 else W,brass if i==3 else '392a25',True)
            if not far:
                for z in [-17,-11,-5,1,8,15,18]:
                    # Wrought floors wrap below the turn of the bilge
                    q=[]
                    for t in (0,1,2,3,4,5):
                        q.append([surf(z+dz,t,o) for dz,o in [(-.17,.01),(-.17,.19),(.17,.19),(.17,.01),(-.17,.01)]])
                    strip(b,q,M,patina)
                    for t in (.55,1.92,2.91,3.97):
                        p=surf(z,t,.2)
                        rod(b,p,p+norm(p-surf(z,t))*.06,.109,brass,5,M,.086,True)
            for start,stop,y in [(-20,-11,7),(11,20,5.6)]:
                sectionZ=[z for z in zz if start<=z<=stop]
                strip(b,[[(width(z),4,z),(width(z),y,z)] for z in sectionZ],W,wood)
                if not far:
                    for z,j in zip(sectionZ,sectionZ[1:]):
                        beam(b,(width(z),4,z),(width(j),4,j),.39,iron,.32,M)
                        if start>0:
                            beam(b,(width(z),4,z),(width(z),y,z),.29,patina,.31,M)
    strip(b,[[section(z)[-1]*[-1,1,1],section(z)[-1]] for z in zz],W,tar)
    for z,s,y in [(-20,-1,7),(20,1,5.6)]:
        q=section(z)
        q=np.vstack([[width(z),y,z],q])
        strip(b,[[p*[-1,1,1],p] for p in q],W,wood,s>0)
    if not far:
        for z,d in zip(zz,zz[1:]):
            beam(b,section(z)[-1]*[0,1,1],section(d)[-1]*[0,1,1],.49,iron,.41,M,False,False)
        if sky:
            b.loft([((0,y,z),w,h) for z,y,w,h in [(-15,-2.67,.16,.2),(-10,-3.38,.57,.59),(-3,-3.56,.61,.81),(7,-3.4,.42,.56),(14,-3,.14,.18)]],M,patina,10)
    # The deck substrate also closes the raised ends at the stair landings.
    for (z,w,y),(d,v,Y) in zip(stations,stations[1:]):
        if z==d:
            b.box((0,(y+Y)*.5,z),(w*2,abs(y-Y),.1),W,wood)
        else:
            strip(b,[[(-w,y if far else y-.052,z),(w,y if far else y-.052,z)],
                     [(-v,y if far else y-.052,d),(v,y if far else y-.052,d)]],W,light if far else tar,True)

def planking(b):
    # Split fore-and-aft boards at staggered butts, clip them at the sheer.
    for lo,hi,y in [(-20,-11,7),(-11,11,4),(11,20,5.6)]:
        for s in both:
            with b.at(k=(s,1,1)):
                for i in range(14):
                    x=i*.415+.009
                    cuts=[lo]+list(np.arange(lo+b.r.uniform(1.3,5.7),hi-.66,5.85))+[hi]
                    for a,d in zip(cuts,cuts[1:]):
                        zset=[a+.012]+[z for z in sorted(set(Z)) if a+.012<z<d-.012]+[d-.012]
                        cuts_at=[]
                        for z0,z1 in zip(zset,zset[1:]):
                            for edge_x in (x+.056,x+.396):
                                if (width(z0)-edge_x)*(width(z1)-edge_x)<0:
                                    cuts_at.append(z0+(z1-z0)*(edge_x-width(z0))/(width(z1)-width(z0)))
                        zset=sorted(zset+cuts_at)
                        Q=[];C=[]
                        worn=np.exp(-((x-3.07)/1.24)**2)
                        c=mix('76513b','be9770',worn*.77+.16)*b.r.uniform(.81,1.16)
                        for z in zset:
                            w=width(z)
                            u=min(x,w)
                            v=min(x+.396,w)
                            if v-u<.01:continue
                            Q.append([(u,y-.052,z),(u+.014,y,z),(v-.02,y,z),(v,y-.052,z)])
                            C.append([c*.43,c*1.15,c,c*.57])
                        if len(Q)>=2:
                            strip(b,Q,W,C,True)
                            with b.detail():
                                for j in range(int(2*worn+b.r.random())):
                                    Z0=b.r.uniform(a+.02,d-.02)
                                    end=min(d-.02,Z0+b.r.uniform(.13,1.4))
                                    xx=x+b.r.uniform(.041,.33)
                                    if xx+.03<min(width(Z0),width(end)):
                                        close(b,[(xx,y+.003,Z0),(xx+.003,y+.003,end),(xx+.022,y+.003,Z0+.06)],W,c*b.r.choice([.49,1.36]))
                        if len(Q)>=2 and x+.4<width(a) and a!=lo:
                            with b.detail():
                                bolt(b,(x+.17,y-.026,a+.117),up,.038)
                                if b.r.random()<.47:
                                    close(b,[(x+.13,y+.004,a+.025),(x+.15,y+.004,a+b.r.uniform(.27,.99)),(x+.16,y+.004,a+.025)],W,tar)
                # Cover the cut ends with margin boards following the hull.
                for (z,w,Y),(d,v,Y2) in zip(stations,stations[1:]):
                    if Y==y and z!=d:
                        beam(b,(w-.22,y-.024,z),(v-.22,y-.024,d),.52,oak,.088)

def rails(b,sky):
    h=1.54 if sky else 1.22
    def span(p,q,stairs=False):
        p,q=A(p),A(q)
        if not stairs:
            beam(b,p+up*.22,q+up*.22,.32,wood,.54)
            beam(b,p+up*.46,q+up*.46,.35,oak,.1)
        surf_index=len(b.k['s'])
        beam(b,p+up*h,q+up*h,.26,light,.15,W,True)
        # The long handrail loses its stain at the bevels.
        surf=b.k['s'][surf_index]
        surf['c'][::2,:,:3]*=1.22
        surf['c'][1::2,:,:3]*=1.13
        surf['u2']=surf['u2'].copy()
        surf['u2'][::4,:,0]+=.25
        surf['u2'][1::4,:,0]+=.25
        beam(b,p+up*(h-.15),q+up*(h-.15),.17,iron,.15,M,False,False)
        m=ceil(np.linalg.norm(p-q)/1.32)
        for t in np.arange(m+int(stairs))/m:
            v=p+(q-p)*t
            beam(b,v,v+up*(h-.06),.17,wood,.19,W,False,False)
            if t==0 or stairs:
                _,normal,tangent=frame(q-p)
                shift=.12 if t==0 else (-.12 if t==1 else 0)
                clinch(b,v+up*h+normal*.075+tangent*shift,normal,.056)
                beam(b,v+up*(h-.31),v+up*(h-.08),.225,patina,.227,M,False,False)
                if not stairs:beam(b,v+up*.1,v+up*.6,.245,iron,.25,M,False,False)
    for s in both:
        with b.at(k=(s,1,1)):
            for (z,w,y),(d,v,Y) in zip(stations,stations[1:]):
                if d!=z:span((w,y,z),(v,y,d))
                else:
                    y=max(y,Y)
                    span((0,y,z),(2.35,y,z))
                    span((w-.51,y,z),(w,y,z))
                    run,N=(4.75,14) if z<0 else (2.85,8)
                    base=z-np.sign(z)*run
                    for x in (2.36,w-.51):
                        span((x,4,base),(x,y,z),True)
                        beam(b,(x,3.91,base),(x,y-.09,z),.2,wood,.32)
                    for i in range(N):
                        dz=(z-base)/N
                        z0=base+(i+.5)*dz
                        Y=4+(y-4)*(i+1)/N
                        beam(b,(2.35,Y-.106,z0),(w-.51,Y-.106,z0),abs(dz)+.017,mix(oak,light,b.r.uniform(.23,.95)),.212,W,True)
                        for x in (2.54,w-.7):
                            bolt(b,(x,Y-.026,z0),up)
            span((0,7,-20),(3.25,7,-20))
    beam(b,(-.23,5.6+h,20),(.23,5.6+h,20),.28,oak,.16)

def window(b,x,y,z,w,h,far,arch=True):
    # Local +Z points outboard. Only the front face of the recess is glass.
    with b.at((x,y,z)):
        r=w/2
        d=h-.31 if arch else h
        p=[(-r,0),(r,0),(r,d)]+([(r*.67,h-.11),(0,h),(-r*.67,h-.11)] if arch else [])+[(-r,d)]
        b.tri([[(0,h*.44,.061),(*a,.061),(*q,.061)] for a,q in zip(p,p[1:]+p[:1])],None,None,P,amber,emit=.80)
        if far:return
        for a,q in zip(p,p[1:]+p[:1]):
            beam(b,(*a,.087),(*q,.087),.19,oak,.102,W,False,False)
        beam(b,(0,.03,.157),(0,h-.03,.157),.082,iron,.074,M,False,False)
        beam(b,(-r,d*.68,.15),(r,d*.68,.15),.076,iron,.07,M,False,False)
        beam(b,(-r-.13,-.031,.085),(r+.13,-.031,.085),.36,patina,.13,M)

def gallery(b,far):
    outline=[(-4.39,-19.5),(-3.86,-20.91),(-2.18,-21.48),(2.18,-21.48),(3.86,-20.91),(4.39,-19.5),(3.39,-18.1),(-3.39,-18.1)]
    levels=[(3.1,.66),(4.32,1),(6.73,1),(6.99,1.061)] if far else [(3.1,.66),(3.9,.94),(4.22,1.032),(4.47,1.036),(4.58,1),(6.59,1),(6.7,1.068),(6.93,1.075),(6.996,1.045)]
    Q=[[(x*k,y,(z+19.6)*k-19.6) for x,z in outline+outline[:1]] for y,k in levels]
    for i in range(len(Q)-1):
        strip(b,Q[i:i+2],W if i!=2 else M,([wood,tar,oak] if far else [wood,oak,brass,patina,tar,oak,wood,light])[i],True)
    close(b,Q[-1][:-1],W,oak,True)
    close(b,Q[0][:-1],W,wood)
    for j in range(5):
        x,z=outline[j];X,D=outline[j+1]
        L=hypot(X-x,D-z)
        with b.at(((x+X)/2,4.72,(z+D)/2),(0,degrees(atan2(D-z,x-X)),0)):
            for u in ([-1.39,0,1.39] if j==2 else [0]):
                window(b,u,0,0,1.04,1.68,far)
                if far:continue
                for s in both:
                    a=u+s*.634
                    beam(b,(a,-.34,.04),(a,1.98,.04),.22,wood,.291,W,True)
                    beam(b,(a,-.16,.056),(a,.09,.056),.274,brass,.334,M)
    for s in both:
        with b.at(k=(s,1,1)):
            for z in [-17.84,-15.78,-14,-12.21]:
                ang=degrees(atan2(1,-(width(z+.55)-width(z-.55))/1.1))
                with b.at((width(z)+.024,0,z),(0,ang,0)):
                    window(b,0,4.68,.0,1.09,1.68,far)
                    if not far:
                        beam(b,(.83,4.06,0),(.83,7,0),.21,wood,.31,W,True)
            if far:continue
            for x in (1.94,3.36):
                tube(b,[(x*.65,.65,-19.44),(x*.92,2.85,-20.3),(x,3.7,-21.12),(x,4.46,-21.29)],[.27,.32,.22,.18],oak,8,W,True)
            # Swept relief, carved as a stack of overlapping pinions.
            for i in range(4):
                b.loft([((x,y,z),r,r*.54) for x,y,z,r in [(.15,7.06,-21.52,.15),(.92+i*.27,7.34-i*.08,-21.56,.184),(1.63+i*.79,8.45-i*.445,-21.47+i*.138,.032)]],M,brass if i%2==0 else patina,6,False)
    if not far:
        ring(b,(0,7.37,-21.53),.61,.11,brass,M,24,True)
        rod(b,(0,6.65,-21.53),(0,8.32,-21.53),.235,edge,7,M,.039,True)

def lamps(b,sky,far):
    for x,y,z,base in [(3.19,8.97,-20,7),(3.81,7.89 if sky else 7.55,15,5.6)]:
        for s in both:
            with b.at((s*x,y,z)):
                if far:
                    rod(b,(0,base-y,0),(0,-.2,0),.187,iron,4,M)
                if not far:
                    b.mark('warm',(0,0,0))
                    rod(b,(0,base-y,0),(0,-.32,0),.16,iron,8,M,.114)
                    b.lathe([(.17,-.52),(.37,-.29),(.37,-.22)],M,patina,8,smooth=False)
                    b.lathe([(.44,.26),(.43,.36),(.145,.59),(.09,.72)],M,iron,8,smooth=False)
                    for a in range(0,360,60):
                        with b.at(r=(0,a,0)):
                            rod(b,(.27,-.26,0),(.34,.3,0),.037,brass,4,M)
                b.cyl((0,-.255,0),(0,.3,0),.27,.341,P,amber,6 if not far else 4,cap=False,emit=1.42)

def coil(b,p,scale=1):
    with b.at(p,k=scale):
        ps=[]
        for a in np.linspace(0,pi*7.9,85):
            r=.19+.018*a
            ps.append((r*cos(a),.064+.016*sin(3*a),r*.87*sin(a)))
        tube(b,ps+[ (.84,.06,.31),(1.32,.06,.39),(1.65,.06,.31)],.061,hemp,5,'leather',True)

def deckhouse(b,sky):
    with b.at((0,4,-10.933)):
        b.box((0,1.48,.015),(4.68,2.97,.16),W,'372721')
        for s in both:
            with b.at(k=(s,1,1)):
                for i in range(4):
                    x=.145+i*.265
                    beam(b,(x,.025,.125),(x,2.367,.125),.252,mix(wood,oak,b.r.random()),.17)
                for y in (.31,1.45,2.235):
                    beam(b,(.24,y,.233),(1.11,y,.233),.078,iron,.116,M,True)
                    for x in (.318,.94):bolt(b,(x,y,.248),(0,0,1))
                for x in (1.183,2.19):
                    beam(b,(x,0,.131),(x,2.97,.131),.192,oak,.31,W,True)
                    for y in (.31,2.6):beam(b,(x,y-.09,.137),(x,y+.09,.137),.228,patina,.358,M)
                window(b,1.696,1.01,.089,.564,1.17,False)
                window(b,.55,1.621,.214,.675,.46,False,False)
                rod(b,(.19,1.16,.177),(.19,1.16,.389),.092,brass,8,M,cap=True)
                ring(b,(.19,1.06,.36),.112,.025,edge,M,12,True,4)
        for y,c,w in [(2.42,oak,2.61),(2.66,wood,3.1),(2.91,patina,4.77)]:
            beam(b,(-w/2,y,.184),(w/2,y,.184),.38,c,.217,W,True)
    # Hatch, compass, fore capstan and line bitts
    b.box((0,4.026,3.28),(3.46,.086,4.52),W,tar)
    for i in range(-5,6):
        beam(b,(-1.69,4.09,3.28+i*.39),(1.69,4.09,3.28+i*.39),.127,patina,.08,M,False,False)
    for i in range(-4,5):
        beam(b,(i*.36,4.118,1.16),(i*.36,4.118,5.4),.15,iron,.079,M,False,False)
    for s in both:
        beam(b,(s*1.71,4.09,1),(s*1.71,4.09,5.56),.22,oak,.194,W,True)
        beam(b,(-1.63,4.09,3.28+s*2.19),(1.63,4.09,3.28+s*2.19),.22,oak,.194,W,True)
        for z,x,y in [(-18.12,3.24,7),(15.21,2.81,5.6)]:
            b.lathe([(.29,0),(.179,.13),(.18,.64),(.28,.7),(.286,.86)],M,iron,8,(s*x,y,z),False)
    with b.at((0,7,-16.55)):
        b.lathe([(.76,0),(.76,.21),(.39,.34),(.37,1.05),(.64,1.24),(.63,1.44)],W,wood,12,smooth=False)
        ring(b,(0,1.44,0),.614,.073)
        b.lathe([(.54,1.44),(.52,1.56),(.32,1.8),(.08,1.88)],M,patina,24)
        ring(b,(0,1.45,0),.748,.051,brass,M,24,True)
    with b.at((0,5.6,13.42)):
        b.lathe([(.79,0),(.82,.23),(.52,.39),(.46,1.12),(.79,1.24),(.8,1.52),(.61,1.6)],W,oak,12,smooth=False)
        for y in (.213,1.52):ring(b,(0,y,0),.783,.075,patina)
        for a in (0,90):
            with b.at((0,1.35,0),(0,a,0)):
                beam(b,(-1.825,0,0),(1.825,0,0),.16,light,.16,W,True)
                for s in both:
                    rod(b,(s*1.46,0,0),(s*1.609,0,0),.113,patina,8,M)
        tube(b,[(.538*cos(a),.44+.021*a,.538*sin(a)) for a in np.linspace(0,9*pi,82)],.068,hemp)
    for p,scale in [((3.82,4,-3.85),.98),((-4.41,4,5.36),1.13),((-2.71,7,-17.95),.78)]:
        coil(b,p,scale)

def common_ship(b,sky,far):
    hull(b,sky,far)
    gallery(b,far)
    lamps(b,sky,far)
    if far:
        for s in both:
            # Tapered bulwarks, plus the ends and bracing of the shrouds
            with b.at(k=(s,1,1)):
                q=[[(w-.24,y,z),(w+.11,y,z),(w,y+.97,z),(w-.24,y,z)] for z,w,y in stations]
                strip(b,q,W,wood)
                if sky:
                    for z in (-8.6,7.9):
                        rod(b,(8.7,10.91,z),(0,16,-1),.103,tar,3)
                        rod(b,(8.7,10.91,z),(8.7,7.77,z),.163,tar,3)
                        rod(b,(8.7,7.87,z),(8.7,6.4,z),.28,oak,4,F,.59,True)
    if not far:
        planking(b)
        rails(b,sky)
        deckhouse(b,sky)

def heron(b,far):
    # The breast grows out of the stem. Sweep the neck through a deep S.
    def carve(profile,c,n=12,l=W):
        b.loft([((0,y,z),w,h) for z,y,w,h in profile],l,c,n,cap=not far)
    carve([(18,1.1,.44,.35),(19.59,3.5,.99,.93),(20.54,4.58,.81,.86),(20.95,5.26,.57,.53),
           (20.73,5.89,.42,.394),(20.26,6.58,.328,.35),(20.34,7.065,.327,.37),
           (20.88,7.55,.42,.43),(21.51,7.71,.47,.44),(22,7.71,.26,.23)],'b69467',5 if far else 16)
    carve([(21.74,7.69,.316,.218),(22.46,7.65,.25,.179),(24.06,7.49,.025,.022)],brass,4 if far else 8,M)
    if far:return
    for s in both:
        with b.at(k=(s,1,1)):
            b.loft([((x,y,z),w,h) for x,y,z,w,h in [(.43,4.56,20.67,.12,.17),(.87,4.92,19.55,.447,.82),(1.88,4.36,18.02,.44,.77),(3.01,3.68,16.01,.1,.16)]],M,patina,10)
            for i in range(5):
                b.loft([((x,y,z),w,h) for x,y,z,w,h in [(.725,5.12-.191*i,20.47-.067*i,.086,.124),(1.48,5.41-.294*i,19.35,.233,.297),(2.78,5.18-.36*i,17.85,.21,.248),(4.39-.165*i,5.52-.587*i,15.1+.33*i,.018,.03)]],M,brass if i%2==0 else '806044',7,False)
            b.loft([((x,y,z),r,r*.74) for x,y,z,r in [(.254,7.73,21.92,.14),(.364,7.85,21.32,.22),(.344,7.94,20.5,.118),(.245,7.79,19.73,.08),(.36,7.94,18.91,.01)]],M,iron,8)
            rod(b,(.34,7.817,21.61),(.492,7.817,21.61),.154,edge,12,M,.13,True)
            rod(b,(.479,7.817,21.61),(.521,7.817,21.61),.086,tar,10,M,.063,True)
            tube(b,[(.284,7.67,21.91),(.249,7.62,22.48),(.042,7.49,23.87)],.026,tar)
            tube(b,[(.3,5.86,20.89),(.4,5.35,21.39),(.63,4.62,21.04),(.82,4.07,20.16)],[.064,.115,.096,.014],edge,6,M)
    carve([(17.78,.06,.17,.15),(19.67,2.69,.376,.372),(20.92,3.96,.34,.364),(21.32,5.03,.167,.16)],patina,8,M)

def cloth(b,pt,n,m,c,far=False,patch=1):
    # Parametric broadcloth with two skins and a bound edge. Slight variation
    # across the bolt widths, dark hems, contrasting rectangular darns.
    u=np.linspace(0,1,n+1);v=np.linspace(0,1,m+1)
    Q=A([[pt(x,t) for x in u] for t in v])
    N=norm(np.cross(np.gradient(Q,axis=1),np.gradient(Q,axis=0)))
    C=np.ones_like(Q)*rgb(c)
    if far:
        C*=np.linspace(1.08,.67,m+1)[:,None,None]
    if not far:
        C*=b.r.uniform(.84,1.16,(1,n+1,1))*np.linspace(1.21,.82,m+1)[:,None,None]
        C[[0,-1]]*=.71
        C[:,[0,-1]]*=.72
    thick=.027
    for s in (1,-1):
        strip(b,Q+s*thick*N,F,C,s<0,N*s)
        D=b.cur['s'][-1]
        if far:continue
        if s<0:
            D['c'][...,:3]=paint[:,::-1]
            continue
        paint=D['c'][...,:3]
        for j in range(patch):
            i=b.r.integers(1,n-1)
            k=b.r.integers(1,m-1)
            t=(k*n+i)*2
            length=2 if j%2 else 4
            paint[t:t+length]*=b.r.choice([.67,1.37,.73])
            if j==0:
                with b.detail():
                    for r in range(4):
                        a=(r+.5)*.25
                        p=Q[k,i]*(1-a)+Q[k+1,i]*a
                        v=norm(Q[k,i+1]-Q[k,i])*.094
                        rod(b,p-v,p+v,.039,hemp,3,F)
        # Seams and thick repair welts follow the actual mesh edges.
        for j in range(2,n,3):
            tube(b,Q[:,j],.043,mix(c,tar,.64),4,F)
        for line in [Q[-1],Q[:,0],Q[:,-1]]:
            tube(b,line,.065,hemp,5,'leather')
    if not far:
        strip(b,[Q[0]-thick*N[0],Q[0]+thick*N[0]],F,c)

def fan(b,paths,cols,far,small=False):
    for i,path in enumerate(paths):
        if not far or i in (0,len(paths)-1):
            r=.223 if i==0 else .154
            tube(b,path,[r*1.43,r,r*.44],oak if not small else wood,4 if far else 9,W,not far)
        if not far:
            a,d,e=map(A,path)
            for p,q in [(a,a+(d-a)*.082),(d-(d-a)*.038,d+(e-d)*.033),(e-(e-d)*.127,e)]:
                rod(b,p,q,r*1.57 if (p==a).all() else r*1.22,patina,8,M,r*.76)
            rod(b,e-.035*(e-d),e+norm(e-d)*.39,r*.72,edge,6,M,.022,True)
        if not i:continue
        def pt(u,t):
            a=A(paths[i-1])*(1-u)+A(path)*u
            k=int(t>.5);f=2*t-k
            return a[k]*(1-f)+a[k+1]*f+sin(pi*u)*A([.57*sin(pi*t)-1.84*t**4,
                .93*sin(t*pi)-1.45*t**3+.078*sin(5*pi*u)*sin(pi*t),1.67*t**3])
        n,m=(2,2) if far else ((4,6) if small else (6,10))
        cloth(b,pt,n,m,cols[i-1],far,1 if small else 3)

def mast(b,z,y,top,nest,far):
    rod(b,(0,y,z),(0,top,z),.425,wood,5 if far else 24,W,.146)
    if far:
        for s in both:rod(b,(s*4.93,y+.62,z-1.9),(0,nest,z),.093,tar,3)
        if top>30: tube(b,[(0,top-.4,z),(.33,top-.19,z-2.5),(-.11,top-.48,z-5)], [.49,.36,.06],'793e30',4,F)
        return
    for Y,r,h in [(y+.27,.58,.58),(y+.71,.47,.16),(y+1.36,.446,.19),(nest-.9,.378,.36),(top-.24,.18,.26)]:
        band(b,(0,Y,z),r,h,patina)
    b.lathe([(.35,-.87),(1.24,-.18),(1.27,.29)],W,wood,12,(0,nest,z),False)
    ring(b,(0,nest+.29,z),1.243,.092,brass,M,20,False,5)
    for s in both:
        topP=A([s*.34,nest-.55,z])
        base=A([s*(4.64 if y>5 else 5.35),y+.31,z-1.35])
        for d in [-1.19,0,1.19]:
            rod(b,base+[0,0,d],topP,.064,tar)
        with b.detail():
            for t in np.arange(.065,.933,.049):
                p=topP*t+base*(1-t)
                a=A([0,0,1.24])*(1-t)
                rod(b,p-a,p+a,.039,'554335',3)
    def point(u,t):
        return (sin(t*7)*.49,top-.02-u*(1.02-.49*t)+.17*sin(t*10),z-5.73*t+1.1*t**4*sin(u*pi))
    cloth(b,point,3,7,'793e30',False,0)

def sack(b,x,y,z,k):
    with b.at((x,y,z),k=k):
        b.lathe([(.245,-1.32),(.47,-1.16),(.48,-.73),(.38,-.36),(.134,-.114),(.212,.014)],F,b.r.choice(['84684a','967955','6c5746']),9,smooth=False)
        band(b,(0,-.144,0),.182,.095,tar,7)
        for a in (0,90):
            with b.at(r=(0,a,0)):
                tube(b,[(-.12,-.13,0),(-.49,-.77,0),(-.395,-1.24,0),(0,-1.32,0),(.395,-1.24,0),(.49,-.77,0),(.12,-.13,0)],.037,tar,4)

def flight(b,far):
    mast(b,-1,4,21,16,far)
    rod(b,(0,1.9,-19.32),(0,1.9,-22.83),1.16,iron,6 if far else 24,M,.55)
    if not far:
        for z,r in [(-20.23,1.05),(-21.32,.889),(-22.47,.655)]:
            ring(b,(0,1.9,z),r,.137,patina,M,24,True)
    for s in both:
        with b.at(k=(s,1,1)):
            for z in (-8.6,7.9):
                p=(8.7,8.32,z)
                beam(b,(4.16,1.1,z),(8.7,5.7,z),.61,wood,.78,W,not far)
                with b.at(p,(0,90,0)):
                    ring(b,(0,0,0),2.63,.294,patina,M,8 if far else 24,True,3 if far else 7)
                    if not far:
                        ring(b,(0,0,0),2.31,.091,brass,M,24,True,4)
                        for a in (0,90,180,270):
                            with b.at(r=(0,0,a)):
                                beam(b,(0,2,0),(0,3.02,0),.88,iron,.65,M,True)
                                rod(b,(0,2.54,-.42),(0,2.54,.46),.226,brass,8,M,cap=True)
                        for i in range(8):
                            with b.at((0,1.93-.309*i,0),(0,90*i,0)):
                                tube(b,[(.127*cos(a),.219*sin(a),0) for a in np.linspace(0,2*pi,9)],.054,iron,3,M)
                        sack(b,0,-.36,0,1.32)
                if not far:
                    for d in both:
                        beam(b,(width(z+d*2.2)-.19,3.69,z+d*2.2),(8.7,8.32,z+d*2.59),.306,patina,.37,M)
                    tie(b,(5.48,4,z),(8.7,10.97,z),.085)
                    tie(b,(8.7,10.97,z),(0,16,-1),.081)
                    tie(b,(8.7,10.97,z),(0,20.42,-1),.066)
            beam(b,(8.7,10.91,10.6),(8.7,10.91,-11.15),.51,wood,.59,W,not far)
            fan(b,[[(8.7,11,10.4),(13.7,17.6,8.6),(19.85,22.94,-1)],
                   [(8.7,11,6),(14.79,16.5,1),(21.21,20.83,-8.64)],
                   [(8.7,11,1),(14.99,15.47,-5.87),(20.38,17.86,-15.56)],
                   [(8.7,11,-4.4),(14.19,13.56,-12.5),(17.7,14.94,-21.47)],
                   [(8.7,11,-11),(11.83,12.12,-16.32),(13.82,12.11,-24.5)]],
                ['c8ac7f','b89a70','a88964','8b6e53'],far)
            fan(b,[[(4.69,2,8.3),(8.9,1.31,4),(12.32,2.36,-3)],
                   [(5,1.8,2.45),(8.51,.47,-2.8),(12.3,-1.79,-11)],
                   [(4.61,1.4,-4.41),(7.35,-.17,-9.3),(10.13,-3.56,-16.67)]],
                ['776251','59483e'],far,True)
            if not far:
                for i in range(3):
                    z=-3.4+1.13*i
                    sack(b,6.31,3.87,z,b.r.uniform(.84,1.18))
                    rod(b,(5.49,4.25,z),(6.31,3.76,z),.085,hemp)
                tie(b,(0,20.54,-1),(2.81,5.8,16.11),.07)
    fan(b,[[(0,10,-1),(0,15,-1),(0,20.05,-1)],
           [(0,10,-5.2),(0,13.59,-7.41),(0,17.26,-11.5)],
           [(0,10,-11.7),(0,11.72,-14.8),(0,14,-20.9)]],['887765','9d876b'],far,True)
    rod(b,(0,10,-1),(0,10,-12),.16,wood,6,W)
    rod(b,(0,10,-11.82),(0,6.88,-13.1),.18,oak,6,W)

def propeller(b,far):
    # Four twisted airfoils, narrow edge folded back around both faces.
    b.loft([((0,0,z),r,r) for z,r in [(-.78,.198),(-.67,.481),(-.41,.676),(.26,.66),(.51,.435)]],M,iron,12 if far else 32)
    if not far:
        for z,r in [(-.47,.626),(.24,.631)]:ring(b,(0,0,z),r,.104,edge,M,24,True,5)
        ring(b,(0,0,-.746),.228,.039,patina,M,24,True,4)
        rod(b,(0,0,-.791),(0,0,-.676),.185,edge,12,M,.271,True)
    for a in range(0,360,90):
        with b.at(r=(0,0,a+24)):
            rows=[(.39,0,.17,.117,.128),(.76,-.05,.233,.198,.139),(1.15,-.118,.345,.248,.157),
                  (1.86,-.051,.512,.237,.143),(2.5,.216,.636,.173,.124),(2.98,.532,.562,.119,.098),
                  (3.28,.805,.386,.087,.074),(3.414,.977,.232,.057,.062),(3.482,1.046,.082,.022,.036)]
            if far:rows=rows[::2]
            uv=[(-1,0),(-.83,-.55),(-.23,-1),(.58,-.68),(.724,-.573),(1,0),(.724,.708),(.29,1),(-.6,.77),(-.9,.49),(-1,0)]
            Q=A([[((x+w*u)*.966,y*.966,f*u+h*v) for u,v in uv] for y,x,w,f,h in rows])
            for i in range(10):
                l,c=(M,brass if i==4 else edge) if i in (4,5) else (W,['633e29','885433','9c643e','855035','875637','805337','76503a','946041','855236','563728'][i])
                strip(b,Q[:,i:i+2],l,c,True)
            close(b,Q[-1,:-1],M,patina,True)
            if not far:
                b.lathe([(.161,.643),(.34,.662),(.357,.829),(.168,.856)],M,brass,24,(-.044,0,0),cap=False)
                for j in range(2):
                    with b.at(r=(0,0,45*j)):
                        rod(b,(0,.387,-.654),(0,.387,-.74),.065,brass,5,M,.051,True)
                for j in range(1,7):
                    for k in (4,5):
                        p,q,r=Q[j,k],Q[j,k+1],Q[j+1,k+1]
                        v=.5*p+.22*q+.28*r
                        normal=norm(np.cross(r-p,q-p))
                        bolt(b,v-.025*normal,normal,.032)

def ports(b):
    for s in both:
        with b.at(k=(s,1,1)):
            for z in [-14,-10,-6,-2,2,6,10,14]:
                with b.at((width(z)*1.036,1.8,z),(0,degrees(atan2(1,(width(z-1)-width(z+1))*.5)),0)):
                    beam(b,(-.79,0,.102),(.79,0,.102),.226,wood,1.238)
                    beam(b,(-.621,0,.221),(.621,0,.221),.058,tar,.952,P)
                    with b.at((0,.65,.667),(-18,0,0)):
                        beam(b,(-.752,0,0),(.752,0,0),1.142,oak,.15)
                        for u in (-.47,.47):beam(b,(u,.087,-.552),(u,.087,.57),.105,iron,.077,M)
                    b.loft([((0,0,d),r,r) for d,r in [(.136,.329),(.83,.24),(.88,.281),(1,.288),(1,.17),(.62,.151)]],M,iron,12,cap=False)
            # Barnacled, ragged fringe near the water
            for i in range(105):
                z=b.r.uniform(-15.6,15.6)
                y=b.r.uniform(-.37,.26)
                x=width(z)*(.944+y*.087)+.068
                h=b.r.uniform(.09,.54);w=b.r.uniform(.04,.29)
                c=b.r.choice(['545334','7a7747','45472d'])
                root=(x-.16,y+.18,z)
                lower=(x-.31*h,y-h,z+.14)
                b.poly([root,(x+.063,y,z-w),(x+.073,y,z+w),lower],
                       [(0,1,2),(0,2,3),(1,3,2),(0,3,1)],'moss',c,uv=[(.5,0),(0,.35),(1,.35),(.7,1)])

def square(b,y,z,w,h,angle,c,far):
    with b.at((0,y,z+.48),(0,angle,0)):
        rod(b,(-1.11*w,0,0),(1.11*w,0,0),.184,wood,4 if far else 12,W,cap=not far)
        def pt(u,t):
            x=u*2-1
            return (w*x*(1+.035*t-.105*sin(pi*t)), -h*t+.153*h*t*(1-x*x)-.099+.084*sin(13*x)*t**6,
               .059+h*(.062*t+.278*sin(pi*t))*(1-.55*x*x)+.115*sin(u*12*pi)*sin(pi*t))
        cloth(b,pt,4 if far else 12,3 if far else 8,c,far,4)
        if far:return
        for s in both:
            a=(w*s*1.064,0,0)
            tie(b,(0,1.58,-.47),a,.064,.16)
            tie(b,a,pt(.5+.5*s,1),.058,.24)
            rod(b,(w*s,0,0),a,.227,patina,8,M)
            for t in [.5,.75]:
                for j in range(1,12):
                    p=A(pt(j/12,t))
                    tube(b,[p,p+(.03,-.13,.116*s),p+(.123,-.39,.179*s)],.034,'5f4832',3)
        for t in [.5,.75]:tube(b,[pt(j/12,t) for j in range(13)],.049,mix(c,tar,.47),4,F)

def carvings(b):
    # Paired scrolls under the gallery and a knuckled cutwater.
    for s in both:
        with b.at(k=(s,1,1)):
            for p in [[(.11,4.27,-21.55),(.66,3.89,-21.37),(1.31,3.73,-21.28),(1.54,4.03,-21.55),(1.37,4.22,-21.63),(1.18,4.08,-21.63)],
                      [(1.6,4.28,-21.56),(2.09,3.87,-21.42),(2.79,3.75,-21.09),(3.17,4.12,-21.16),(2.91,4.27,-21.35),(2.72,4.14,-21.36)]]:
                tube(b,p,[.083,.142,.135,.116,.083,.049],brass,9,M,True)
            for i in range(3):
                x=1.72+.56*i
                tube(b,[(x,4.42,-21.54+.14*i),(x*.84,3.44,-20.94),(x*.51,2.64,-20.09)],[.16,.127,.054],oak,8,W)
            # Broken oak chafing boards along the rail, patched in iron.
            for z in (-9.66,-1.63,4.79,12.86):
                a=degrees(atan2(1,(width(z-.89)-width(z+.89))/1.78))
                with b.at((width(z)*1.021,3.16,z),(0,a,0)):
                    for i in range(2):
                        y=i*.264
                        beam(b,(-1,y,.125),(.89+.09*i,y,.125),.223,oak if i else wood,.251,W,True)
                    for x in (-.76,.643):
                        beam(b,(x,-.22,.258),(x,.46,.258),.093,iron,.175,M)
                        for y in (-.08,.323):bolt(b,(x,y,.288),(0,0,1),.063)
            for i in range(3):
                tube(b,[(0,7.7-.37*i,21.15),(.63,7.17-.37*i,21.22),(1.06,6.44-.42*i,20.12),(1.92,5.75-.54*i,18.44)],
                    [.164,.153,.116,.044],patina if i else brass,8,M)
    for y in (6.69,7.41,7.92):band(b,(0,y,21.14),.411,.18,patina,16)

def shrouds(b,z,base,nest,top):
    # Outboard channels, chainplates and paired deadeyes with lanyards.
    for s in both:
        with b.at(k=(s,1,1)):
            x=4.64 if base>5 else 5.35
            beam(b,(x,base+.19,z-2.96),(x,base+.19,z+.26),.88,wood,.25,W,True)
            for u in (-2.54,-1.35,-.16):
                d=z+u
                beam(b,(width(d),base-1.26,d),(x+.34,base+.21,d),.157,iron,.198,M)
                for y in (.48,1.16):
                    rod(b,(x-.09,base+y,d),(x+.115,base+y,d),.192,oak,10,W,cap=True)
                    for dz in (-.069,.069):
                        bolt(b,(x+.092,base+y,d+dz),(1,0,0),.045)
                for dz in (-.125,0,.125):
                    rod(b,(x+.087,base+.46,d+dz),(x+.087,base+1.21,d+dz),.038,hemp,4)
                p=A([x,base+.3,d]);peak=A([.34,nest-.55,z])
                rod(b,(x,base+1.16,d),p*.86+peak*.14,.061,tar)
            tie(b,(x,base+.4,z-2.93),(0,top-.48,z),.057,.49)
            for y in (.76,1.17):
                beam(b,(.14,nest-.78,z),(y,nest-.08,z),.17,patina,.225,M)
            for u in (-1,1):
                rod(b,(1.12,nest+.31,z+u*.41),(.113,top-.87,z),.055,tar)
    for t in range(8):
        with b.at((0,nest,z),(0,t*45,0)):
            beam(b,(.37,-.85,0),(1.3,.28,0),.12,patina,.11,M)
    for y in (base+.66,base+1.23):
        ring(b,(0,y,z),.459,.057,hemp,'leather',24,False,5)

def ocean(b,far):
    rod(b,(0,5.72,16),(0,10.67,26.32),.296,oak,5 if far else 18,W,.131,not far)
    tube(b,[(0,-.4,18.51),(0,3.8,20.44),(0,6.1,21.01),(0,8.32,21.26)],[.36,.51,.39,.21],wood,5 if far else 10,W,not far)
    if far:
        for s in both:
            rod(b,(s*3.77,5.61,14.72),(0,10.62,26.24),.093,tar,3)
            for z in (-10,-6,-2,2,6,10):
                x=s*width(z)
                rod(b,(x,1.85,z),(x*1.19,1.85,z),.535,iron,4,M,.31,True)
        tube(b,[(0,7.89,-19.88),(0,25,-13.65),(0,36.4,-2),(0,30,10)],.091,tar,3)
    if not far:
        ports(b)
        carvings(b)
        for s in both:
            for i in range(3):
                tube(b,[(s*.31,6.64-i*.71,21),(s*1.51,5.14-i*.61,19.11),(s*3.97,5.63-i*.51,14.8)],[.189,.24,.058],brass if i==0 else oak,7,M)
            tie(b,(s*3.77,5.61,14.72),(0,10.62,26.24),.079,.39)
        for t in [.12,.36,.69,.93]:
            p=A([0,5.72,16])+A([0,4.95,10.32])*t
            rod(b,p,p+[0,.11,.23],.337-.148*t,patina,10,M)
        tube(b,[(0,7.89,-19.88),(0,25,-13.65),(0,36.4,-2),(0,30,10)],.074)
    for z,base,top,nest,sails in [
        (-13.65,7,25.2,16.68,[(22.7,5,5.57,27,'a19178'),(16.12,6.31,6.71,27,'93704a')]),
        (-2,4,36.7,21.3,[(34.32,5.43,5.82,12,'ad8a59'),(28,7.83,6.4,12,'b0a28b'),(20.74,10.26,11.26,12,'ae8049')]),
        (10,4,30.41,18.94,[(28.2,5.63,8.55,14,'a27849'),(18.43,8.36,9.87,14,'a19786')])]:
        mast(b,z,base,top,nest,far)
        if not far: shrouds(b,z,base,nest,top)
        for y,w,h,ang,c in sails:
            square(b,y,z,w,h,ang,c,far)
            for s in both:
                r=ang*pi/180
                a=(s*w*1.066*cos(r),y,z+.48-s*w*1.066*sin(r))
                end=(s*min(width(z-3.46),5.34),base+.36,z-3.46)
                if not far:tie(b,a,end,.059,.56)
                elif h>8:rod(b,a,end,.089,tar,3)
    rod(b,(0,30.34,10),(0,30.32,12.44),.14,wood,5,W)
    for i in range(2):
        a=A([0,30.32,12.38-i*.63])
        d=A([0,10.61-i*1.88,26.25-i*3.8])
        q=A([0,10.05-i*1.42,20.4-i*2.17])
        def jib(u,t):
            v=.022+.978*t
            return a*(1-v)+v*(q*(1-u)+u*d+A([1.56 if not i else -1.36,.74,0])*sin(pi*u))
        if not far:tube(b,[a,d,q,(0,6,17)],.077)
        cloth(b,jib,2 if far else 6,2 if far else 9,['b3a48d','92714f'][i],far,2)

def out(b,name):
    b.crisp()
    near,far=count(b)
    Pts=np.concatenate([d['p'] for d in b.k['s']+b.detv.get('s',[])]).reshape(-1,3)
    print(name,near,far,Pts.min(0).round(3),Pts.max(0).round(3),flush=True)
    # A closed sweep can fool the start-to-end winding test. Check every
    # triangle against its shading normals, including the mirrored hardware.
    for part in (b.k,b.detv,b.farv):
        for chunk in part.get('s',[]):
            p=chunk['p']
            cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            reverse=np.sum(cross*chunk['n'].mean(1),axis=1)<0
            if reverse.any():
                for k,v in chunk.items():
                    chunk[k]=v.copy()
                    chunk[k][reverse]=v[reverse,::-1]
    assert near <= (3000 if name.endswith('prop') else 60000) and far <= 1500
    if 'measure' not in sys.argv:
        b.even();b.save(name,.72 if name.endswith('prop') else 4.3,20,ground=False)

def vessel(sky):
    b=B(42 if sky else 76)
    inherited(b,sky)
    def model(far):
        common_ship(b,sky,far)
        if sky:
            heron(b,far)
            flight(b,far)
        else:ocean(b,far)
    with b.at(k=.81 if sky else (1,1,.958)):
        model(False)
        with b.far():model(True)
        if sky:b.mark('prop',(0,1.9,-22.8))
    out(b,'sh_skyship' if sky else 'sh_galleon')

def skyship():vessel(True)
def skyship_prop():
    b=B()
    propeller(b,False)
    with b.far():propeller(b,True)
    out(b,'sh_skyship_prop')
def galleon():vessel(False)

def proof(stage):
    """Inspect exported LODs through preview.py, in game coordinates."""
    import bpy
    from mathutils import Vector
    def vec(v):return Vector((v[0],-v[2],v[1]))
    def setup(sc,*args):
        cam=sc.camera
        sc.render.threads=10
        sc.cycles.samples=8 if stage==4 else (6 if stage==3 else 3)
        sc.cycles.max_bounces=2
        sc.render.filepath=sc.render.filepath.replace('pictures'+os.sep,'pictures'+os.sep+'pass'+str(stage)+os.sep)
        nm=os.path.basename(sc.render.filepath)
        sky='skyship' in nm
        screw='prop' in nm
        far='_far' in nm
        night='_night' in nm
        sc.view_settings.exposure=1.18 if night else .32
        sc.view_settings.look='AgX - Medium High Contrast'
        if night:
            for obj in list(sc.objects):
                if obj.name.startswith('at_warm') and not obj.children:
                    l=bpy.data.lights.new('candle','POINT')
                    l.energy=145
                    l.color=(1,.423,.154)
                    l.shadow_soft_size=.48
                    o=bpy.data.objects.new('candle',l)
                    sc.collection.objects.link(o)
                    o.parent=obj
        for o in sc.objects:
            if o.name.startswith('Plane'):o.hide_render=sky
        def view(target,d,dist,lens):
            cam.data.lens=lens
            cam.location=vec(target)+vec(d).normalized()*dist
            cam.rotation_euler=(vec(target)-cam.location).to_track_quat('-Z','Y').to_euler()
        k=.81 if sky else 1
        if screw:
            view((0,0,0),(-.32,.15,-1 if stage!=2 else 1),80 if far else 6,244 if far else 17)
        elif far:
            view((0,7,-1) if sky else (0,16,1),(.76,.25,-.84 if night else 1),80,47 if sky else 40)
        elif 'drive' in nm:
            view((0,2.68,-17.81),(-.53,.12,-1),13,28)
        elif 'top' in nm:
            if stage==2:
                view((2.88*k,6.22*k,15*k if sky else 14.37),(-.49,.18,-1),6,23)
            else:
                view((0,k*5.63,-10.9*k if sky else -10.44),(.22,.045,1),6,22)
        elif 'low' in nm:
            view((0,k*5.67,-21.42*k if sky else -20.54),(.36,.126,-1),6,20)
        elif 'front' in nm:
            if sky:view((0,5.46,16.97),(1,.21,.56),6,25)
            else:view((5.82,2,-1.71),(1,.2,.46),6,20)
        elif 'side' in nm:
            view((0,7,-1) if sky else (0,16,1),(1,.04,.54),71,40 if sky else 37)
        elif 'back' in nm:
            view((0,7,-1) if sky else (0,16,1),(-.65,.39,-1),67,36 if sky else 33)
        else:
            view((0,7,-1) if sky else (0,16,1),(.75,.31,1) if stage!=2 else (1,.08,.43),65,38 if sky else 33)
    bpy.app.handlers.render_init.append(setup)
    try:
        if stage==4:
            # Mount both exported meshes at the actual engine socket for inspection.
            for name,views in [('sh_skyship',['hero','back','drive']),('sh_galleon',['hero','side'])]:
                sys.argv=['preview.py','--',name,'--view=top','--size=1040']
                ctx=runpy.run_path(os.path.join(HERE,'preview.py'),run_name='__main__')
                sc=ctx['S']
                if name=='sh_skyship':
                    socket=next(o for o in sc.objects if o.name.startswith('at_prop'))
                    objects=set(sc.objects)
                    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,'..','game','models','sh_skyship_prop.glb'))
                    for o in set(sc.objects)-objects:
                        if o.type!='MESH':continue
                        o.hide_render=not o.name.startswith('mesh')
                        o.location=socket.matrix_world.translation
                        o.material_slots[0].material=ctx['keep'][0].material_slots[0].material
                else:
                    ctx['g'].location.z=0
                    shader=ctx['gm'].node_tree.nodes['Principled BSDF']
                    shader.inputs['Base Color'].default_value=(.042,.072,.084,1)
                    shader.inputs['Roughness'].default_value=.35
                for viewname in views:
                    ctx['lo_'].rotation_euler.z=2.36 if viewname in ('back','drive') else -.74
                    sc.render.filepath=os.path.join(ctx['OUT'],name+'_'+viewname+'.png')
                    bpy.ops.render.render(write_still=True)
            return
        for opts,views in [([],['hero','top']),(['--night'],['low']),(['--far'],['hero']),(['--night','--far'],['hero'])]:
            sys.argv=['preview.py','--','sh_skyship','sh_skyship_prop','sh_galleon','--size='+str((1050 if not opts else 710) if stage==3 else 550),'--view='+','.join(views)]+opts
            runpy.run_path(os.path.join(HERE,'preview.py'),run_name='__main__')
        sys.argv=['preview.py','--','sh_skyship']+(['sh_galleon','--size=890','--view=front,back,side,low'] if stage==3 else ['--size=700','--view=front,back'])
        runpy.run_path(os.path.join(HERE,'preview.py'),run_name='__main__')
    finally:bpy.app.handlers.render_init.remove(setup)

if __name__=='__main__':
    if 'proof' not in sys.argv:
        skyship()
        skyship_prop()
        galleon()
    if 'proof' in sys.argv or 'check' in sys.argv:
        proof(int(sys.argv[-1]))
