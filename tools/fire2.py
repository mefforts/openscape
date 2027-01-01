"""Everkiln, second casting. Run with Blender in background mode.
Coordinates, including the swept profiles, are in the game's Y-up space.
"""
import os,sys,json
from math import sin,cos,pi,radians,atan2,sqrt
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, L, GAME, norm, hexc, stairs
from mathutils.bvhtree import BVHTree
from mathutils import Vector

# Frozen gameplay surfaces from the supplied kiln.glbs. In particular these
# include the random cut planes of the seated body and the little step caps.
ref=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kiln_reference.npz'))
BA,OB,CK,BR,ST,PT='basalt','obsidian','clinker','brushed','hellsteel','paint'
jet='28252a'
coal='393436'
iron='494044'
rock='655956'
dust='948172'
brass='bb814d'
wear='dcac70'
copper='905032'
patina='475958'
rust='683a2c'
hot='ff661a'
twopi=2*pi
def out(b,name):
    b.col=[ref[name+'_col']]
    b.anchor=json.loads(str(ref[name+'_marks']))
    split={'hall':6,'smith':6,'gate':5,'anvil':5,'circle':5,'shrine':5}.get(name,0)
    ao={'hall':6,'smith':8,'bowl':2,'stele':.8}.get(name,5 if split else 4)
    # Remove zero-area triangles at axis points.
    for mesh in (b.k,b.detv,b.farv):
        for ds in mesh.values():
            for d in ds:
                p=d['p']
                m=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-8
                if not m.all():d.update({k:v[m] for k,v in d.items()})
    b.even();b.save('kn_'+name,ao,16,split=split)
    def count(*meshes):
        return sum(len(d['p']) for mesh in meshes for ds in mesh.values() for d in ds)
    p=np.concatenate([d['p'] for m in (b.k,b.detv) for ds in m.values() for d in ds])
    print('RESULT',name,count(b.k,b.detv),count(b.farv),p.min((0,1)).round(2),p.max((0,1)).round(2),flush=True)

def moving(b,name):
    get=lambda tag:ref[name+'_'+tag]
    p=get('POSITION')
    u=get('TEXCOORD_1')
    for strength in np.unique(u[:,:,1]):
        mask=u[:,0,1]==strength
        c=get('COLOR_0')[mask,:,:3]/255 if name=='circle' else hexc(hot)
        points=p[mask]
        normals=get('NORMAL')[mask]
        uv=get('TEXCOORD_0')[mask]
        # Closed lofts in the legacy orbit paths sometimes wound inward.
        face=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
        reverse=(face*normals.mean(1)).sum(1)<0
        for arr in (points,normals,uv,c):
            if arr.ndim==3:arr[reverse]=arr[reverse,::-1]
        b.tri(points,normals,uv,PT,c,'e',float(strength))

def radial(b,a,r=0,y=0):
    return b.at((r*sin(a),y,r*cos(a)),(0,np.degrees(a),0))

def shade(b,c,s=.14):
    return hexc(c)*b.r.uniform(1-s,1+s)

def skin(b,rows,l,c,caps=True,flip=False,smooth=0,emit=0,closed=True):
    # A sequence of perimeter loops. For horizontal loops go from +z towards +x.
    v=np.array(rows,float)
    h,n=v.shape[:2]
    j=np.arange(n if closed else n-1)
    i=(np.arange(h-1)*n)[:,None]
    a=(i+j).ravel()
    d=(i+(j+1)%n).ravel()
    t=np.stack([a,d,d+n,a,d+n,a+n],1).reshape(-1,3)
    if caps:
        f=np.array([[0,k+1,k] for k in range(1,n-1)])
        t=np.vstack([t,f,f[:,::-1]+(h-1)*n])
    if flip:t=t[:,::-1]
    p=v.reshape(-1,3)[t]
    ns=None
    if smooth:
        N=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        avg=np.zeros((v.size//3,3))
        for k in range(3): np.add.at(avg,t[:,k],N)
        ns=norm(N[:,None,:]*(1-smooth)+smooth*norm(avg)[t])
    b.tri(p,ns,None,l,c,emit=emit)

def arc(b,prof,l,c,n=32,a=0,z=twopi,emit=0):
    # positive (counter-clockwise) radius / height profile, including return
    rows=[[(r*sin(t),y,r*cos(t)) for r,y in prof] for t in np.linspace(a,z,n+1)]
    skin(b,rows,l,c,z-a<twopi-.001,True,emit=emit)

def band(b,r,y,w,h,l,c,n=32,a=0,z=twopi,e=0):
    arc(b,[(r-w,y),(r,y),(r,y+h),(r-w,y+h)],l,c,n,a,z,e)

def stack(b,levels,l,c,n=10,sq=1,smooth=0,phase=0,emit=0):
    rows=[]
    for y,rx,rz,*off in levels:
        x,z=off or (0,0)
        f=lambda a:np.sign(a)*abs(a)**sq
        rows.append([(x+rx*f(sin(a)),y,z+rz*f(cos(a))) for a in np.arange(n)*twopi/n+phase])
    skin(b,rows,l,c,smooth=smooth,emit=emit)

def bar(b,p,q,w,d,l,c,bev=.08):
    v=np.subtract(q,p)
    with b.at(np.add(p,q)*.5,(0,0,np.degrees(atan2(-v[0],v[1])))):
        b.box((0,0,0),(w,np.linalg.norm(v),d),l,c,bev)
def stud(b,x,y,z,r=.19,c=brass):
    with b.at((x,y,z),(90,0,0)):
        stack(b,[(-.45*r,r,r),(.32*r,r,r),(.64*r,.69*r,.69*r)],BR,c,6)
def chips(b,p,s,n=8):
    for j in range(n):
        a=b.r.uniform(0,twopi)
        u=b.r.uniform(.25,1)*s
        b.rock(np.add(p,(cos(a)*s*b.r.uniform(.1,2),u*.1,sin(a)*s*b.r.uniform(.1,2))),(u,.56*u,u*.86),CK,shade(b,rock,.42),1,.32,.9,4)

def brazier(b,p,size,full=False,far=False):
    with b.at(p,k=size):
        if far:
            stack(b,[(0,.98,.98),(.55,.55,.55),(1.4,.45,.45),(2.1,1.46,1.46),(2.37,1.46,1.46)],BR,rust,12)
            return
        n=32 if full else 12
        stack(b,[(0,1,1),(.15,1,1),(.52,.7,.7),(.58,.68,.68)],BA,rock,8)
        stack(b,[(.5,.6,.6),(.71,.55,.55),(1.26,.38,.38),(1.65,.72,.72)],OB,coal,8)
        arc(b,[(.35,1.35),(.94,1.55),(1.4,2.04),(1.44,2.32),(1.35,2.43),(1.18,2.43),(1.02,2.07),(.35,1.69)],BR,rust,n)
        band(b,1.47,2.24,.25,.13,BR,brass,n)
        band(b,.66,.51,.2,.2,BR,copper,n if full else 8)
        stack(b,[(1.93,1,1),(2.17,1.1,1.1)],PT,hot,n,emit=1.35)
        if not full:return
        for y,r in [(.12,1.03),(.7,.55),(1.22,.52),(1.51,.95),(2.01,1.41)]:
            band(b,r,y,.12,.072,BR,brass if y!=.12 else rust,24)
        for j in range(12):
            with radial(b,j*pi/6):
                if j%3==0:
                    with b.at(r=(0,-90,0)):
                        b.extr([(.51,1.1),(1.76,1.86),(1.91,2.56),(1.73,2.82),(1.41,2.79),(1.29,2.15)],.29,BR,copper,bev=.065)
                    stud(b,0,2.45,1.87,.125,wear)
                else:stud(b,0,2.13,1.425,.071)
                with b.at((0,1.73,1.05),(44,0,0)):
                    b.box((0,0,0),(.12,.79,.13),BR,brass,.03)
        for j in range(29):
            a=j*2.4
            r=.17*sqrt(j)
            b.rock((r*sin(a),2.15+b.r.uniform(-.07,.09),r*cos(a)),(.29,.18,.31),CK,shade(b,coal,.5),1,.33,.85,3)


def disk(b,R,Y,bottom,n,l,c,phase=0,pitch=3.8):
    # courses interpolate along the exact polygon sides. Keep diagonals
    # below the AO split threshold even near the centre of large floors.
    N=int(np.ceil(R/pitch))
    angles=np.arange(n)*twopi/n+phase
    corners=np.stack([np.sin(angles),np.zeros(n),np.cos(angles)],1)
    for y,rev in [(Y,False)]:
        prev=np.zeros((n,1,3))+[0,y,0]
        for k in range(1,N+1):
            r=R*k/N
            m=max(1,int(np.ceil(twopi*r/n/pitch)))
            v=np.linspace(corners,np.roll(corners,-1,axis=0),m,endpoint=False,axis=1)*r+[0,y,0]
            t=[]
            for i in range(n):
                a=list(prev[i])+[prev[(i+1)%n,0]]
                d=list(v[i])+[v[(i+1)%n,0]]
                u=w=0
                while w<m or u<len(a)-1:
                    if w<m and (u==len(a)-1 or (w+1)/m <= (u+1)/(len(a)-1)):
                        t.append([a[u],d[w],d[w+1]])
                        w+=1
                    else:
                        if k>1:t.append([a[u],d[w],a[u+1]])
                        u+=1
            b.tri(np.array(t)[:,::-1] if rev else t,None,None,l,shade(b,c,.085))
            prev=v
    edge=prev.reshape(-1,3)
    skin(b,[edge-[0,Y-bottom,0],edge],l,c,False)

def bearer(b):
    # low relief in the negative space of one bay, seen from the hearth
    with b.at((0,0,.06)):
        b.extr([(-.8,-.65),(-.53,.86),(.48,.94),(.74,.25),(.42,-.65)],.32,BA,dust)
        b.extr([(-.45,.86),(-.5,1.38),(-.26,1.64),(.34,1.54),(.48,1.19),(.17,.7)],.35,BR,brass)
        for p,q,w,d in [((-.3,-.4),(-.98,-1.58),.46,.26),((.15,-.4),(.74,-1.58),.46,.26),
                      ((-.48,.6),(-1.32,.22),.39,.41),((-1.2,.22),(-1.63,1),.32,.38),
                      ((.45,.62),(1.21,-.18),.4,.44),((1.1,-.18),(1.79,.25),.34,.4),
                      ((-1.96,-.64),(-1.52,1.19),.17,.52),((-2.45,1.38),(-.81,1.04),.55,.55)]:
            v=np.subtract(q,p)
            with b.at((*(np.add(q,p)*.5),.04),r=(0,0,-np.degrees(atan2(*v)))):
                h=np.linalg.norm(v)*.5
                stack(b,[(-h,w*.58,d*.62),(h,w*.52,d*.57)],BA,dust if w>.3 else brass,4,phase=pi/4)

# Meridional stations for the dome. Each roof field is bent between ribs.
DOME=[(44,28),(43.6,33),(42.1,38),(39.7,42.7),(36,47),(31.4,50.9),(26,54),(20,56.3),(14,57.6),(9,58)]
def roof(b,far):
    heights=[1,0,3,8,9,8,7,4,2,4,7,9,9,8,6,3,1,5,8,5]
    for i,h in enumerate(heights):
        a=radians(9+18*i)
        end=9 if max(h,heights[i-1])>=5 else max(h,heights[i-1])+1
        if far:
            path=DOME[0:end:3]+[DOME[end]]
            with radial(b,a):
                skin(b,[[(-1.2,y-1,r-1),(-1.2,y+1,r+1),(1.2,y+1,r+1),(1.2,y-1,r-1)] for r,y in path],BR,copper)
            if h:
                for k in range(0,h,3):
                    r,y=DOME[k]
                    s,v=DOME[min(h,k+3)]
                    arc(b,[(r-1,y-1),(r,y),(s,v),(s-1,v-1)],BR,rust,1,a,a+pi/10)
            continue
        for k in range(h):
            r,y=DOME[k]
            s,v=DOME[k+1]
            o=.26*(k%2)
            # hammered lap, outward kick at the lower edge
            prof=[(r-.78,y-.55),(r+.28+o,y-.3),(s+o,v+.23+o),(s-.72,v-.46)]
            arc(b,prof,BR,shade(b,[rust,'784130','584342',patina,'874934'][int(b.r.integers(5))],.21),3,a,a+pi/10)
            if k==h-1:
                arc(b,[(r-.19,y-.36),(r+.43,y-.42),(r+.36,y+.02),(r-.31,y+.04)],BR,copper,3,a,a+pi/10)
        with radial(b,a):
            rows=[]
            for j,(r,y) in enumerate(DOME[:end+1]):
                # cross-section normal turns from radial to vertical
                t=j*pi/18
                w=1.68-.078*j
                rows.append([(x*w,y+d*sin(t),r+d*cos(t)) for x,d in [(-.8,-1.85),(.8,-1.85),(1,-1.55),(1,1.38),(.74,1.78),(-.74,1.78),(-1,1.38),(-1,-1.55)]])
            skin(b,rows,BR,'764834',flip=True)
            for j,(r,y) in enumerate(DOME[:end]):
                with b.at((0,y,r),(-10*j,0,0)):
                    if j in (0,3,6):
                        stack(b,[(-.6,2.25-.1*j,2.5),(.6,2.25-.1*j,2.5)],BR,iron,4,.5,phase=pi/4)
                        for side in (-1,1):stud(b,side*(1.24-.06*j),0,2.12,.28)
            # raised crown along outside edge
            skin(b,[[(x*.4,y+d*sin(j*pi/18),r+d*cos(j*pi/18)) for x,d in [(-1,1.5),(1,1.5),(.7,2.04),(-.7,2.04)]] for j,(r,y) in enumerate(DOME[:end+1])],BR,brass,flip=True)
    band(b,11,56,3.7,3.5,BR,copper,16 if far else 40)
    if not far:
        band(b,11.35,59,4.4,.63,BR,brass,40)
        band(b,11.25,55.7,4.1,.74,BR,iron,40)

def chain(b,p,count,scale):
    # interlocking forged oval links, alternate axes
    for j in range(count):
        with b.at(np.add(p,(0,-j*1.45*scale,0)),(90,90*(j%2),0),(scale*.73,scale,scale*1.25)):
            arc(b,[(.51,-.12),(.8,-.12),(.8,.12),(.51,.12)],ST,shade(b,iron,.25),10)
def hall():
    b=B(4)
    band(b,60,-4,1,5,BA,coal,80)
    band(b,59,0,5,1,BA,iron,80)
    for r,y in [(55,2),(50,3)]:
        # continuous returns down the risers, closed by the foundation
        arc(b,[(r-5.05,y-1.1),(r,y-1.1),(r,y-.2),(r-.23,y),(r-5,y)],BA,rock,80)
    disk(b,45.08,3,1,80,'flagstone','574948')
    for i in range(4):
        with radial(b,i*pi/2):
            b.col=[]
            stairs(b,(0,-.6,69),0,16,3.7,19,12,BA,'71605a')
    for i in range(20):
        a=radians(9+18*i)
        with radial(b,a,44):
            stack(b,[(3,2.86,2.9),(4.5,2.72,2.8),(5.4,2.16,2.3)],BA,iron,8,.7)
            for j in range(3):
                y=5.26+5.48*j
                w=2.19-.155*j
                stack(b,[(y,w-.13,w),(y+.19,w,w+.16),(y+5.3,w-.11,w),(y+5.5,w-.29,w-.12)],BA,shade(b,rock,.32),8,.72)
            for y,w in [(5,2.43),(21,2.13)]:
                stack(b,[(y,w,w+.2),(y+.96,w,w+.2)],BR,copper,8,.7)
            stack(b,[(21.8,2.2,2.4),(23.8,4.1,3.35),(24.4,4.1,3.35)],BA,coal,8,.52)
            stack(b,[(5.35,.96,.54,0,2.07),(21.6,.68,.41,0,1.77)],OB,coal,4,.5,phase=pi/4)
            b.box((0,22.6,2.91),(2.5,3.2,1.35),BR,copper,.22)
            stud(b,0,22.74,3.6,.55)
        z=a+pi/10
        for y,r,d,h,c in [(23.9,47.38,6.7,.91,iron),(24.78,46.76,5.5,3.46,rock),(28.18,47.6,7.3,.99,copper)]:
            arc(b,[(r-d,y),(r-.22,y),(r,y+.2),(r,y+h-.18),(r-.24,y+h),(r-d,y+h)],BA if c!=copper else BR,shade(b,c),3,a,z)
        with radial(b,a+pi/20,41.25*cos(pi/20),26.5):
            with b.at(r=(0,180,0)):
                bearer(b)
    roof(b,False)
    for i,n in [(0,9),(2,5),(12,4)]:
        with radial(b,radians(9+18*i)):
            chain(b,(0,32 if i==0 else 37,43 if i==0 else 42),n,.82)
    for j in range(8):
        with radial(b,(j+.5)*pi/4,11.05):
            for s in [-1,1]:
                with b.at((s*1.14,6.96,1.39),(14,0,s*-13)):
                    b.box((0,0,0),(.31,2.94,.54),BR,brass,.11)
            chips(b,(0,3,2.21),.59,4)
    for a in np.arange(5)*twopi/5+pi/2-pi/20:
        brazier(b,(36*sin(a),3,36*cos(a)),1.5)
    # basalt firewell, scalloped cheeks, slag and deep radial runnels
    arc(b,[(9,3),(13,3),(12.8,4.3),(11.6,6.2),(9,6.2)],BA,coal,36)
    band(b,12.5,5,1.7,.61,BR,brass,36)
    disk(b,9.3,5.4,3,20,CK,'652e24')
    for j in range(8):
        with radial(b,(j+.5)*pi/4,11.05):
            stack(b,[(5.4,2.54,1.38),(7,2.41,1.62),(8.2,1.8,1.05,0,.8),(8.6,1.49,.89,0,.83)],BR,shade(b,rust),8,.52)
            stud(b,0,7.05,1.66,.48)
            chips(b,(0,5.4,-3),1.14,5)
    for a in np.arange(6)*pi/3+.3:
        with radial(b,pi/2-a):
            for s in [-1,1]:b.box((s*.47,3.26,27.5),(.65,.54,29),OB,jet,.11)
    moving(b,'hall')
    with b.far():
        stack(b,[(-4,60,60),(3,53,53)],BA,rock,20)
        stack(b,[(3,13,13),(9,10,10)],BR,rust,10)
        for j in range(4):
            with radial(b,j*pi/2):
                with b.at((0,1.25,59),(11,0,0)): b.box((0,0,0),(16,1,19),BA,rock)
        for i in range(20):
            with radial(b,radians(9+i*18),44):
                b.box((0,13.8,0),(4.5,22,4.8),BA,rock)
        band(b,47.5,24,6.8,5,BA,rock,20,pi/20,twopi+pi/20)
        roof(b,True)
    out(b,'hall')

def bowl_():
    b=B(1)
    brazier(b,(0,-.1,0),1.2,True)
    with b.far():
        brazier(b,(0,-.1,0),1.2,far=True)
        band(b,1.78,2.55,.32,.22,BR,brass,12)
        for j in range(4):
            with radial(b,j*pi/2,1.91,2.66): b.box((0,0,-.08),(.41,1.05,.72),BR,copper,taper=.69)
        band(b,1.68,2.35,.34,.15,BR,copper,12)
        stack(b,[(2.72,1.4,1.4),(2.89,1.3,1.3)],CK,coal,12)
    out(b,'bowl')

def carve(b,levels,c=rock,n=20,sq=.84,rough=.035,l=BA,smooth=.46):
    # Closely spaced contour cuts carry the bedding around each sculpted mass.
    rows=[]
    theta=np.arange(n)*twopi/n
    shift=b.r.uniform(0,6)
    for k,(y,rx,rz,x,z) in enumerate(levels):
        scale=1+rough*(np.sin(theta*3+shift)+b.r.uniform(-.65,.65,n))
        f=lambda a:np.sign(a)*abs(a)**sq*scale
        rows.append(np.stack([x+rx*f(np.sin(theta)),y+rough*min(rx,rz)*(np.sin(theta*2+shift)+.5*np.sin(theta*5+k)),z+rz*f(np.cos(theta))],1))
    skin(b,rows,l,c,smooth=smooth)
    d=b.cur['s'][-1]
    P=d['p']
    y=P[:,:,1]
    grain=.95+.072*np.cos(y*2.6+P[:,:,0]*.29+P[:,:,2]*.68)+.045*np.cos(y*7+P[:,:,0]*.56)
    d['c'][:,:,:3]*=grain[...,None]
    if l==BA:
        a=(np.maximum(0,d['n'][:,:,1])**5*.42)[...,None]
        d['c'][:,:,:3]=d['c'][:,:,:3]*(1-a)+a*hexc('b09e86')

def fissure(b,lines,width,light=True,flow=False):
    # Breaks follow the actual sculpture. Cast short, tapered wedge sections
    # against the front; refuse to bridge a discontinuity between two limbs.
    T=np.concatenate([d['p'] for d in b.k['s']])
    material=np.concatenate([d['u2'][:,0,0] for d in b.k['s']]).astype(int)
    tree=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(T.size//3).reshape(-1,3).tolist(),all_triangles=True)
    for points in lines:
        P=[]
        for p,q in zip(points,points[1:]):
            P.extend(np.linspace(p,q,max(2,int(np.linalg.norm(np.subtract(p,q))/.27)),endpoint=False))
        P=np.array(P+[points[-1]])
        P+=b.r.uniform(-.29,.29,P.shape)*width
        side=norm(np.gradient(P,axis=0))[:,::-1]*[1,-1]
        last=None
        for k,(p,v) in enumerate(zip(P,side)):
            w=width*(.07+.93*sin(k*pi/(len(P)-1))**.55)*b.r.uniform(.72,1.15)
            hit,_,index,_=tree.ray_cast(Vector((*p,70)),Vector((0,0,-1)))
            if hit is None or (flow and material[index]==L[BR]):last=None;continue
            z=hit[2]
            slope=tree.ray_cast(Vector((*(p+w*v),70)),Vector((0,0,-1)))[0]
            dz=np.clip(slope[2]-z if slope else 0,-2*w,2*w)
            row=np.array([[*(p+t*v*w),z+dz*t+off*w] for t,off in [(-1,-.28),(-.68,.14),(-.13,.08),(.13,.08),(.6,.17),(1,-.35)]])
            if last is not None and abs(z-last[2,2])<1:
                for i in range(5):
                    q=np.array([last[i],last[i+1],row[i+1],row[i]])
                    if np.cross(q[1]-q[0],q[2]-q[0])[2]<0:q=q[::-1]
                    lit=light and i==2 and .18<k/len(P)<.74
                    idx=[[0,1,2],[0,2,3]]
                    if flow and lit:
                        uv=np.array([(0,k/32),(1,k/32),(1,(k+1)/32),(0,(k+1)/32)])
                        b.tri(q[idx],None,uv[idx],PT,hot,'e',emit=1.26)
                    else:
                        b.tri(q[idx],None,None,PT if lit else OB,hot if lit else (jet if i in (1,2,3) else iron),emit=1.26 if lit else 0)
            last=row

def helm(b):
    # separate shell, burnished brow hoop and a thick sagittal comb
    stack(b,[(1.1,7.72,7.74),(2.2,7.96,7.96),(4.1,7.5,7.55),(6.15,6.33,6.46),(7.63,4.68,4.72),(8.4,2.4,2.52),(8.68,.66,.8)],BR,'694035',36,smooth=.68)
    for r,y,w,h,c in [(8.21,1.14,.95,1.43,iron),(8.37,1.15,1,.28,brass),(8.16,2.49,.83,.31,copper),(7.82,3,.97,.21,brass)]:
        band(b,r,y,w,h,BR,c,40)
    with b.at(r=(0,0,90)):
        arc(b,[(7,-.79),(8.25,-.79),(9.44,-.53),(9.65,0),(9.44,.53),(8.25,.79),(7,.79)],BR,copper,28,.09,pi+.32)
        arc(b,[(9.44,-.25),(9.75,-.2),(9.75,.2),(9.44,.25)],BR,brass,28,.09,pi+.32)
    for i in range(24):
        with radial(b,i*pi/12):
            stud(b,0,1.96,8.21,.32,wear)
            if i%3==0:
                for j in range(3):
                    with b.at((0,3.63+j*1.32,7.66-.37*j-.264*j*j),(-17-14*j,0,0)):
                        b.box((0,0,0),(.45,1.58,.38),BR,copper,.1)
    for s in (-1,1):
        with b.at((s*7,.2,0),(0,s*90,0)):
            b.extr([(-3.8,1.45),(-3.24,-4.3),(-1.83,-7.1),(1.3,-6.2),(3.1,-1.38),(2.81,1.37)],1.2,BR,rust,bev=.21)
            with b.at((0,-.65,.49),(90,0,0)):
                stack(b,[(0,2.5,2.5),(.62,2.35,2.35),(.84,1.91,1.91)],BR,iron,24)
                band(b,2.26,.61,.35,.25,BR,brass,24)
                stack(b,[(.7,1.31,1.31),(1.29,1.09,1.09)],BR,copper,8)
            for x in [-1,0,1]:stud(b,x,-4+.32*x,.6,.21)

def visage(b):
    face='8c7767'
    with b.at((0,48.32,6.03),(21,-6,0)):
        carve(b,[(-7,3.84,4.9,0,.5),(-5,5.28,5.97,0,.2),(-2.8,6.13,6.15,0,.16),(-1,6.72,6.43,0,0),(.2,6.68,6.48,0,0),(2.8,6.82,6.61,0,0),(4.9,5,5,0,-.1)],face,28,.74,.018)
        for s in [-1,1]:
            with b.at(k=(s,1,1)):
                # raised inner brows, closed lids, cheekbone plane, lower fold
                carve(b,[(-4.9,1.2,.72,3.72,4.74),(-3.12,1.89,1.07,3.88,4.96),(-1.97,2.03,1.21,3.75,5.17),(-1.53,1.6,.82,3.36,5.49)],face,14,.76)
                b.loft([((.6,.44,6.28),.44,.6),((1.69,.42,6.8),.79,.91),((3.45,.11,6.25),.69,.92),((5.27,-.05,5.01),.32,.63)],BA,'766252',10,False)
                b.loft([((1.08,-.97,6.36),.09,.2),((2.2,-1.19,6.54),.23,.31),((3.26,-1.18,6.25),.2,.38),((4.58,-.83,5.46),.09,.17)],OB,jet,8,False)
                b.loft([((1.05,-.65,6.38),.29,.28),((2.11,-.61,6.43),.53,.56),((3.22,-.67,6.18),.45,.58),((4.5,-.51,5.44),.24,.36)],BA,'ab8c72',10,False)
                b.loft([((1.26,-1.59,6.38),.12,.13),((2.43,-1.75,6.49),.21,.3),((3.67,-1.55,6.21),.2,.21),((4.68,-1.09,5.39),.085,.12)],BA,dust,8,False)
                for j in range(4):
                    x=.58+j*.55
                    b.loft([((x,-3.92-j*.19,6.81-j*.18),.48,.56),((x+1.1,-4.42-j*.37,7.26-j*.22),.64,.81),((x+2.11,-5.67-j*.51,7.16-j*.21),.55,.76),((x+2.24,-7.34-j*.21,6.73-j*.18),.18,.27)],BA,shade(b,'554941'),7,False)
        carve(b,[(-4.19,.68,.65,0,7.26),(-3.61,1.41,1.47,0,7.31),(-3.03,1.09,1.54,0,7.23),(-.26,.74,.9,0,6.53),(1.32,.82,.5,0,6.31)],'a98c74',12,.63,.013)
        for s in [-1,1]:
            carve(b,[(-4.08,.46,.47,s*1.06,6.83),(-3.56,.78,.87,s*1.14,6.94),(-2.96,.45,.32,s*1.13,6.54)],face,10)
        helm(b)
    # uneven, broken locks with thin metal ferrules
    for j in range(-7,8):
        x=j*.91
        z=11.7-abs(j)**1.52*.24
        y=26.1+.89*abs(j)+b.r.uniform(-.86,.86)
        w=b.r.uniform(.59,.91)
        carve(b,[(y,.48,.53,x*.79,z+1.17),(y+.66,w,.84,x*.84,z+1.29),(34.5,w*1.17,1.02,x*1.01,z+1.46),(39.1,w*1.24,1.32,x*1.03,z+.88),(42.05+.46*abs(j),w,1.17,x*.94,z-1.93)],shade(b,'504444',.36),7,.85,.039,smooth=.12)
        if j in (-5,-2,2,6):
            with b.at((x*.95,34.72,z+1.31)):
                stack(b,[(-.69,1.1,1.21),(.42,1.16,1.26)],BR,copper,8)
                stack(b,[(.02,1.18,1.29),(.29,1.18,1.29)],BR,brass,8)


def maul(b,far=False):
    # axis along Z
    if far:
        b.box((0,0,0),(12.8,10.2,10.9),ST,iron)
        for z in [-4,4]:b.box((0,0,z),(13.2,10.65,1.4),BR,copper)
        return
    with b.at(r=(90,0,0)):
        stack(b,[(y,w,h) for y,w,h in [(-5.5,5.9,4.63),(-5,6.36,5),(-3.6,6.36,5),(-2.9,5.9,4.67),(2.8,5.97,4.72),(3.6,6.44,5.14),(5.1,6.44,5.14),(5.65,5.95,4.65)]],ST,'514849',16,.34)
        for s in [-1,1]:
            y=s*3.48
            stack(b,[(y-.6,6.54,5.27),(y-.47,6.78,5.46),(y+.47,6.78,5.46),(y+.6,6.54,5.27)],BR,copper,16,.34)
            stack(b,[(y-.16,6.85,5.57),(y+.16,6.85,5.57)],BR,brass,16,.34)
            for x in (-4.1,-2,0,2,4.1): stud(b,x,y,5.24,.38)
    for s in [-1,1]:
        with b.at((0,0,5.59*s),(0,90*(1-s),0)):
            for k in range(3):
                for side in [-1,1]:
                    bar(b,(0,2.45-1.29*k,0),(side*(2.7-k*.47),.84-1.29*k,0),.32,.38,OB,jet)
            for x in [-4.1,4.1]:stud(b,x,0,0,.61,copper)

def smith():
    b=B(5)
    carve(b,[(-.67,14.9,9.36,0,0),(3.7,16,10,0,0),(12,15.5,10.56,0,0),(18,13.6,9.7,0,0),(23.6,12.8,9.45,0,.28),(27,14.8,10.45,0,.14),(34,19.7,11.23,0,0),(38.33,18.79,10.2,0,-.46),(41.15,13.62,8.9,0,0),(44.48,7.5,6.6,0,1),(47,6.2,6.1,0,1.75)],'665651',32,.8,.036)
    for s in [-1,1]:
        with b.at(k=(s,1,1)):
            # bent legs and sweep of the lap apron
            carve(b,[(-.55,5.54,11.27,10.6,15),(1.24,6.35,12.5,10.78,15),(5.74,6.62,12.78,10.89,14.74),(10.34,6.39,11.22,11.43,13.32),(11.6,5.83,9.82,11.41,13.8),(12.52,4.54,7.63,11.31,14.51),(12.9,2.7,5.9,11.3,15)],'766557',22,.73)
            carve(b,[(.35,3,5,11.6,18.4),(3.4,4.8,5.66,11.48,19.1),(7.92,5.33,5.6,11.31,18.33),(11.66,4.36,5.1,11.55,17.14)],'685955',16,.62)
            # sloping clavicle and pectoral shelf
            carve(b,[(27.47,3.42,1.66,9.47,8.19),(28.33,6.5,2.43,8.7,8.11),(31.7,7.87,3.5,8.65,8.01),(35.11,7.44,3.14,9.4,7.6),(38.54,6.95,2.01,10.58,6.04),(40.76,3.6,1.44,10.1,4.21)],'756359',18,.76)
            carve(b,[(15,3.86,4,24.13,5.7),(18,5.6,5.22,24.29,4.36),(23,5.08,5.39,24.37,3.44),(29.75,6.11,6.5,23.06,2.58),(34.9,6.17,6.46,21.83,.84),(38.66,4.17,4.9,20.68,.72)],'695952')
            carve(b,[(28.7,4.43,5.38,22.6,1.57),(32.62,6.51,7.07,22.41,1.6),(36.6,7.64,8.26,20.96,.51),(39.46,7.05,7.19,19.68,.22),(42.57,5.26,5.76,18.53,.42),(43.04,3.66,4.07,18.3,.32)],'766359',22,.81,.05)
            # Vambrace with inset ribs and a hinge. Forearm from elbow to wrist.
            with b.at((23.6,16.18,10.38),(108,-12,0)):
                carve(b,[(-8.69,3.52,2.76,0,0),(-6,5.11,4.81,0,0),(-1.9,5.72,5.48,0,0),(1.2,5.54,5.51,0,0),(5.8,4.12,4.29,0,0),(9.7,3.61,3.71,0,0)],rock)
                stack(b,[(2.3,5.67,5.69),(3.1,5.72,5.74),(6.69,4.71,4.93),(7.4,4.5,4.7)],BR,rust,24)
                for y,r in [(2.31,5.93),(3.37,5.63),(6.61,5.09)]:
                    band(b,r,y,.82,.56,BR,brass if y!=3.37 else iron,24)
                for j in range(12):
                    with radial(b,j*pi/6):stud(b,0,4.6,5.31,.38)
            with b.at((23,25.25,3.25),(9,0,7)):
                for y,r in [(0,6.2),(.46,6.24),(1.86,6.23)]:band(b,r,y,.91,1.4 if y==.46 else .47,BR,copper if y else brass,24)
            # palm, knuckles and four curled fingers with separate nail beds
            carve(b,[(6.3,3.64,2.86,21.87,20.73),(9.3,4.86,4.66,21.43,20.36),(12.87,4.65,4.51,21.43,20.17),(14.89,3.36,3.84,21.67,19.22),(16.22,2.66,2.41,21.92,18.62)],'827060')
            for j in range(4):
                x=18.37+j*2.14
                h=[.48,0,.56,1.6][j]
                z=26.78-.4*(j-1.31)**2
                carve(b,[(3.6+h,.67,.84,x-.48,z-.61),(4.43+h,.93,1.28,x-.36,z),(6.76+h,1.09,1.31,x-.13,z+.22),(7.2+h,1.06,1.29,x-.1,z+.14),(9.41+h,1.21,1.74,x,z-1.14),(11.44+h*.7,1.24,2.42,x,z-2.76),(12.55+h*.48,.94,1.42,x,z-3.67)],shade(b,'827060'),12,.75)
                carve(b,[(4.54+h,.44,.22,x-.34,z+1.19),(4.91+h,.64,.22,x-.32,z+1.21),(6.22+h,.61,.21,x-.21,z+1.45),(6.54+h,.41,.17,x-.17,z+1.45)],dust,8,.65)
            carve(b,[(7.1,1.15,.88,16.35,22.54),(8.82,1.49,1.86,16.6,22.34),(11.6,1.81,2.6,17.27,21.22),(13.6,1.8,2.03,18.87,19.45)],'89715f',12)
            for j in range(5):
                x=15.56+j*1.82
                chips(b,(x,42.41-max(0,j-2)*.94,2),.77,6)
            chips(b,(12,.25,26),1.38,10)
    # scaled apron, plates settle into a widening fan on the lap
    # apron folds down over the knees
    stack(b,[(.05,6.27,2.6,0,22.34),(1.8,6.83,2.97,0,22.44),(8.8,6.12,2.89,0,20.7),(14,6.19,4.6,0,17),(16.44,7,5.5,0,12.5),(19.73,7.71,4,0,9.73),(22.12,6.79,3.17,0,8.2)],'leather','553532',16,.56)
    for j in range(2):
        y=16.42+j*2.86
        with b.at((0,y,15.92-j*3.5),(48,0,0)):
            b.box((0,0,0),(12.22-j*.77,4.72,2.47),ST,iron,.34,taper=.91)
            b.box((0,-1.51,1.11),(12.16-j*.77,.52,.43),BR,copper,.15)
            for s in [-1,1]:stud(b,s*(5.02-j*.38),.08,1.24,.37)
    for s in [-1,1]:
        with b.at(k=(s,1,1)):
            b.loft([((5.54,1,24.04),.34,.41),((5.44,8.54,22.78),.34,.45),((5.11,13.6,20.34),.39,.41),((5.2,16.54,16.4),.36,.3)],BR,copper,8,False)
            # steel torque, segmented in overlapping lames
            b.loft([((0,24.67,11.82),1.76,1.23),((7.1,27.41,11.08),1.66,1.1),((13.92,34.18,10),1.51,1.1),((16.4,38.6,7.8),1.58,1.4),((15.54,42,2.31),1.39,1.5),((13.61,41.86,-4.83),1.7,1.46),((8.6,37.6,-9.47),1.53,1.21),((0,35.56,-10.47),1.66,1.4)],BR,rust,12,False,sq=.68)
            for x,y,z,a in [(4,26.18,12.15,22),(7.4,27.84,11.96,36),(10.31,30.66,11.5,46),(13.35,33.75,10.78,46),(15.7,37.11,9.3,61)]:
                with b.at((x,y,z),(0,12,a)):
                    b.box((0,0,0),(2.94,4.05,1.16),BR,copper,.28)
                    stud(b,0,0,.55,.54,brass)
            for j in range(5):
                with b.at((0,0,.1)):
                    bar(b,(0,4.07+j*1.64,24.18-j*.47),((3.95-.16*j),5.83+j*1.64,24.21-j*.47),.46,1.25,BR,rust if j%2 else brass)
    with b.at((0,23.98,11.33),(90,0,0)):
        stack(b,[(-3,3.5,3.5),(1.61,4.05,4.05),(2.1,3.8,3.8)],BR,iron,32)
        band(b,3.74,1.98,.65,.42,BR,brass)
        stack(b,[(2,2.61,2.61),(2.46,2.61,2.61)],OB,jet,24)
        stack(b,[(2.4,1.96,1.96),(2.52,1.96,1.96)],PT,hot,24,emit=1.22)
        for x in [-1.55,-.55,.55,1.55]:
            b.box((x,2.61,0),(.68,.5,4.72),BR,copper,.14)
    visage(b)
    with b.at((-20,6,29)):maul(b)
    
    A=np.array([-14,4,30])
    D=np.array([22,-2,3])
    b.cyl(A,A+D,1.49,1.38,ST,iron,24)
    for j in [.04,.13,.51,.55,.59,.63,.67,.71,.75,.79,.94,.98]:
        b.cyl(A+D*j,A+D*(j+.032),1.62,1.62,BR,brass if j<.2 or j>.88 else copper,20)
    fissure(b,[[(-24,40),(-21,37),(-21.45,35),(-17,32),(-16.9,29.21)],[(-21,37),(-18.16,37.5),(-16,39)],[(11.22,38.41),(9.7,35.63),(10,33.55),(7,31.55),(7.44,29.67),(6.43,28.3)],[(9.9,33.3),(11.14,32.7),(13.23,31.25)],[(26.4,23.44),(24.5,21.62),(25,19.22),(22,18.38)],[(6.41,10.72),(9.72,9.36),(10.8,6.17),(13.29,4.19),(13.29,1.77)],[(-24,9.22),(-22.28,7.04),(-23.8,5.58),(-21.62,2.87)]],.42,flow=True)
    for s in (-1,1):
        with b.at(k=(s,1,1)):
            for j in range(16):
                r=b.r.uniform(.61,2.26)
                b.rock((10+j*.97,0,26-j*.56+b.r.uniform(-1.77,1.77)),(r,.54*r,1.34*r),CK,shade(b,coal,.46),2,.45,.81,4)
    # Ash lichens over the upward facing bedding planes
    T=np.concatenate([d['p'] for d in b.k['s']])
    rocktree=BVHTree.FromPolygons(T.reshape(-1,3).tolist(),np.arange(T.size//3).reshape(-1,3).tolist(),all_triangles=True)
    for x,z in [(-20,2),(22,-1),(18.5,4.5),(-12,17),(11,16),(13,19),(-21,28),(-16,-4),(24,7)]:
        for j in range(32):
            u,v=b.r.normal([x,z],[1.82,1.22])
            hit,N,_,_=rocktree.ray_cast(Vector((u,70,v)),Vector((0,-1,0)))
            if hit and N.y>.52:
                w=b.r.uniform(.17,1.06)
                b.rock(tuple(hit),(w,w*.25,w*.81),'ash',shade(b,'958471',.39),1,.42,.84,5)
    # A bed of clinker below the striking head supports the weight of the maul.
    for j in range(26):
        u=b.r.uniform(.71,2.1)
        b.rock((-20+b.r.uniform(-5.8,5.8),.04,29+b.r.uniform(-3,4)),(1.16*u,.89*u,u),CK,shade(b,iron,.37),2,.4,.61,5)
    with b.far():
        stack(b,[(0,6,3,0,22),(13,6,4,0,17),(22,7,3,0,9)],'leather',rust,8)
        with b.at((0,24,11),(90,0,0)):stack(b,[(-2,3,3),(2.5,4,4)],BR,copper,10)
        for side in [-1,1]:
            b.loft([((0,24.67,11.82),1.8,1.44),((7.1*side,27.41,11.08),1.72,1.44),((16.4*side,38.6,7.8),1.58,1.4),((15.54*side,42,2.31),1.39,1.5)],BR,copper,6,False)
        stack(b,[(-.67,14,10),(24,13,10),(36,21,11),(42,11,9)],BA,rock,12)
        stack(b,[(39,6,6,0,6),(50,7.7,7.8,0,6),(55,5.7,6,0,6)],BA,dust,12)
        stack(b,[(28,3,1,0,13),(36,7,3,0,11),(44,6,3,0,10)],BA,iron,10)
        with b.at((0,48.32,6.03),(21,-6,0)):
            stack(b,[(1,8.24,8.24),(3,8.24,8.24),(7,5.78,5.78),(9,1,1)],BR,copper,14)
            band(b,8.48,1.35,.7,.87,BR,brass,14)
            b.box((0,-1,7),(1.74,5,2),BA,dust)
        for s in [-1,1]:
            with b.at(k=(s,1,1)):
                stack(b,[(0,6,12,11,15),(8,7,13,11,14),(13,6,9,11,13)],BA,rock,10)
                stack(b,[(6,4,5,21,21),(14,5,8,22,17),(19,6,7,24,7),(33,7,7,22,1),(39,8,8,20,0),(43,5,5,18,0)],BA,'766557',12)
                with b.at((23.6,16.18,10.38),(108,-12,0)):
                    stack(b,[(2,6,6),(7.45,5,5)],BR,copper,10)
                for j in range(4):
                    x=18.4+j*2.14
                    stack(b,[(4,.96,1.19,x,26),(9,1.2,1.57,x,25),(12,1.16,2.63,x,22)],BA,dust,6)
        with b.at((-20,6,29)):
            maul(b,True)
            b.box((0,-5.42,0),(11.88,2,9.45),CK,iron)
        with b.at((0,24,13.51),(90,0,0)):
            stack(b,[(0,3.4,3.4),(.43,3.19,3.19)],OB,jet,10)
            stack(b,[(.41,2.09,2.09),(.61,2.09,2.09)],PT,hot,10,emit=1.14)
            for x in [-1,0,1]:b.box((x,.67,0),(.6,.48,4.24),BR,rust)
        with b.at((0,48.32,6.03),(21,-6,0)):
            for s in [-1,1]:
                b.box((s*2.69,-1,6.37),(3.1,.54,1.27),OB,jet)
                b.box((s*2.69,-.09,6.43),(3.44,1.04,1.49),BA,rock)
        for j in [-2,-1,0,1,2]:
            b.box((j*1.8,35,13.74-abs(j)*.28),(1.09,12-abs(j),1),BA,'594944')
        b.cyl(A+D*.51,A+D*.86,1.63,1.63,BR,rust,7)
        b.cyl(A,A+D,1.6,1.41,BR,copper,8)
    out(b,'smith')


def basalt(b,x,z,y,h,r,tilt=(0,0),facets=6,far=False,flame=False,step=False):
    # Horizontal cooling fractures with a pinched, dark glass bed between
    # courses. Upper corners spall away around a level, walkable central face.
    dx,dz=tilt
    a=np.arange(facets)*twopi/facets
    rad=r*b.r.uniform(.92,1.09,facets)
    col=shade(b,b.r.choice(['534b49','73645b','514b4c','655955','484347','554848']),.23)
    yaw=0 if step and facets==6 else b.r.uniform(-.31,.31)
    bend=b.r.uniform(-.23,.23)*r
    def row(t,w,loss=0):
        angle=a+yaw+.079*(1-t)
        R=rad*w
        f=t*t if not step else t
        return np.stack([x+R*np.sin(angle)+dx*f+bend*sin(pi*t),np.full(facets,y+t*(h-y))-loss,z+R*np.cos(angle)+dz*f-.6*bend*sin(pi*t)],1)
    if far:
        skin(b,[row(0,1),row(.61,1.02),row(1,.94)],BA,col)
        return
    m=min(3 if step else 4,1+int((h-y)/(r*2.4)))
    rows=[row(0,1.045)]
    joints=[]
    for j in range(1,m):
        t=(j+b.r.uniform(-.24,.24))/m
        u=r*.053/(h-y)
        lip=np.sin(a+b.r.uniform(0,6.28))*r*.17+b.r.uniform(-.045,.045,facets)*r
        w=b.r.uniform(.93,1.09)
        joints.append(len(rows))
        rows.extend([row(t-u,w,lip),row(t,.94*w,lip),row(t+u,w,lip)])
    rows.extend([row(1,.986,r*b.r.uniform(.061,.49,facets)),row(1,.87,r*b.r.uniform(.035,.095,facets)),row(1,.73)])
    skin(b,rows,BA,col)
    d=b.cur['s'][-1]
    for k in joints:
        start=2*facets*(k-1)
        d['c'][start:start+2*facets,:,:3]*=.71
        d['c'][start+2*facets:start+4*facets,:,:3]*=.34
    d['c'][-(facets-2):,:,:3]=hexc(dust)*.87
    d['c'][2*facets*(len(rows)-2):2*facets*(len(rows)-1),:,:3]*=1.31
    # longitudinal spalls with one or two still-hot cracks
    i=int(b.r.integers(facets))
    paths=[]
    offset=b.r.uniform(.22,.58)
    for j,line in enumerate(rows[:-1]):
        v=line[i]
        w=line[(i+1)%facets]
        normal=norm(np.cross(w-v,[0,1,0]))
        a0=offset+.11*sin(2.4*j)
        paths.append([(1-f)*v+f*w+normal*r*depth for f,depth in [(a0-.064,-.01),(a0-.029,.019),(a0+.025,.017),(a0+.067,-.01)]])
    skin(b,paths,OB,jet,False,closed=False)
    if flame and joints:
        k=joints[0]
        skin(b,[[p[1]+normal*.005,p[2]+normal*.005] for p in paths[:k+1]],PT,hot,False,emit=1.24,closed=False)
    if step:
        # fractured top seam, wedge edge in the same plane as the lip
        mid=rows[-1].mean(0)
        p=rows[-1][i]
        q=rows[-1][(i+facets//2)%facets]
        for a0,a1 in [(p,mid+.13*(p-mid)),(mid+.13*(p-mid),q*.58+mid*.42)]:
            side=norm(np.cross(a1-a0,[0,1,0]))*r*.024
            skin(b,[[a0-side,a0+[0,.0003,0],a0+side],[a1-side,a1+[0,.0003,0],a1+side]],OB,coal,False,flip=False,closed=False)

def columns(i):
    b=B(42+i)
    s=[1.5,2,1.3,2.6][i]
    clouds=ref[f'column_{i}_col']
    # Each original loft is six quads followed by two fans of six triangles.
    data=[]
    k=0
    while k<len(clouds):
        p=clouds[k:k+24]
        assert abs(p[:,:,1].min()+3)<.001
        x,_,z=p[-1,0]
        h=p[:,:,1].max()
        k+=24
        if k<len(clouds) and clouds[k:k+24,:,1].min()>-2.99:
            h=clouds[k:k+24,:,1].max()
            k+=24
        data.append((x,z,h,s*b.r.uniform(.9,1.085),int(b.r.choice([5,6,6,6,7]))))
    for j,(x,z,h,w,n) in enumerate(data):
        basalt(b,x,z,-3,h,w,facets=n,flame=j%7==1,step=True)
        if j%(7 if i==1 else 3)==0:
            with b.at((x,0,z),(0,j*146,0)):
                basalt(b,0,w*.86,-3,h-s*.71,w*.41,(0,.14*w),5)
    if i!=1:
        for x,z,h,w,n in data[1::(5 if i==2 else 3)]:
            basalt(b,x+.75*w,z,-3,h-.79*w,.35*w,(.15*w,.21*w),5)
    with b.far():
        for x,z,h,w,n in data:basalt(b,x,z,-3,h,w,facets=n,far=True)
    out(b,'column_'+str(i))

def fgate():
    b=B(3)
    old=np.random.default_rng(3)
    pillars=[]
    for s in [-1,1]:
        for k in range(14):
            a=k*2.4
            d=1.75*sqrt(k)*1.35
            x,z=cos(a)*d,s*17+sin(a)*d
            h=30-d*2.6+4*old.random()
            t=-s*(5.5-d*.2)
            pillars.append((x,z,-4,h,1.83,(-.1*x,t),int(b.r.integers(5,8))))
    for j,p in enumerate(pillars):
        basalt(b,*p,flame=j%6==1)
    for s in [-1,1]:
        brazier(b,(0,0,s*8.6),1.5)
        for y,r,h in [(19.66,6.45,1.27),(20.96,7.41,2),(23,6.93,.73)]:
            with b.at((0,y,s*13.68),k=(1,1,.89)):
                stack(b,[(0,r-.32,r-.32),(.22,r,r),(h-.16,r,r),(h,r-.25,r-.25)],BR if y!=20.96 else BA,brass if y==23 else (rust if y<20 else iron),12)
        for side in [-1,1]:
            with b.at((0,0,s*13.65),(0,90*side,0)):
                b.box((0,23.1,5.49),(4.73,6.87,2.06),BR,rust,.44,taper=.73)
                for x in (-1.55,1.55): stud(b,x,21.41,6.56,.46)
        for j in range(7):
            a=j*pi/3.5
            chips(b,(6.95*sin(a),0,s*17+6.95*cos(a)),1.16,6)
    # Arch faces down the road (X). Three structural layers of voussoirs.
    with b.at((0,22.25,0),(0,0,90)):
        for i in range(15):
            lo,hi=i*pi/15,(i+1)*pi/15
            r=15.05+b.r.uniform(-.36,.61)
            for R,W,H,l,c in [(r,5.91,3.8,BA,shade(b,rock,.3)),(10.11,1.21,4.02,BR,copper),(r-.76,1.12,4.03,OB,coal)]:
                arc(b,[(R-W,-H+.25),(R-W+.22,-H),(R-.29,-H),(R,-H+.28),(R,H-.28),(R-.29,H),(R-W+.22,H),(R-W,H-.25)],l,c,2,lo,hi)
    for s in [-1,1]:
        with b.at(r=(0,s*90,0)):
            if s==1:b.extr([(-4.1,39),(-3.54,29),(-1.76,26.86),(1.76,26.86),(3.54,29),(4.1,39)],8.28,BR,iron,bev=.4)
            for j in range(1,14):
                a=(j+.5)*pi/15
                if abs(j-7)>1:stud(b,12.24*cos(a),22.25+12.24*sin(a),3.83,.49)
            with b.at((0,32.27,3.93),(90,0,0)):
                stack(b,[(0,3.82,3.82),(.5,3.74,3.74),(.92,3.25,3.25)],BR,rust,32)
                band(b,3.44,.68,.46,.46,BR,brass,32)
                stack(b,[(.91,2.79,2.79),(1.05,2.76,2.76)],OB,jet,24)
                stack(b,[(1,2.21,2.21),(1.09,2.14,2.14)],PT,hot,24,emit=1.55)
                for x in np.arange(-2,2.1,1):
                    b.box((x,1.25,0),(.63,.61,5.53-.28*x*x),ST,iron,.15)
            for X in [-1,1]:
                chain(b,(X*7.9,29.11,2.15),7+(2 if X==s else 0),.76)
    # stone launders surround the original animated pour
    for s in [-1,1]:
        for side in [-1,1]:
            path=[(3.6,27,12.6),(5.4,18,13.8),(6.2,8,14.6),(8,1.4,14.5),(13,.3,13.6)] if side>0 else [(3.6,25,12.6),(5.4,16,13.8),(6.6,6,14.6),(9,.5,14)]
            for shift in [-.72,.72]:
                b.loft([((side*(x-.22),y-.23,s*(z+shift)),.47,.47) for x,y,z in path],OB,iron,7,False)
            for x,y,z in path[1:-1]:
                with b.at((side*x,y,s*z),(0,90*side,0)):
                    b.box((0,0,-.13),(2.86,.59,1.68),BR,copper,.16)
                    for q in [-.87,.87]:stud(b,q,0,.73,.24)
        with b.at(r=(0,s*90,0)):
            for j in [-1,1]:
                b.box((j*3.41,34.14,4.15),(.51,8.44,.73),BR,copper,.14)
            b.box((0,37.8,4.13),(8.57,1.15,.96),BR,copper,.19)
            for x in (-3,-1,1,3):stud(b,x,37.8,4.64,.26)
    moving(b,'gate')
    with b.far():
        for p in pillars:basalt(b,*p,far=True)
        for s in [-1,1]:
            with b.at((0,19.6,13*s)):stack(b,[(0,7,6),(4,7,6)],BR,copper,8)
            brazier(b,(0,0,s*8.6),1.5,far=True)
        with b.at((0,22.25,0),(0,0,90)):
            band(b,15,-3.87,6,7.74,BA,rock,14,0,pi)
            band(b,10.4,-4,1.36,8,BR,copper,14,0,pi)
        b.box((0,33,0),(8.41,12,7),BR,iron)
        for s in [-1,1]:
            with b.at((4*s,32,0),(0,0,-90*s)):
                stack(b,[(0,3.58,3.58),(1.1,3.22,3.22)],BR,copper,12)
                stack(b,[(1,1.94,1.94),(1.2,1.89,1.89)],PT,hot,10,emit=1.12)
                for x in [-1,0,1]:b.box((0,1.25,x),(4.13,.5,.61),ST,iron)
        # flows read inside the cooling stone, also at range
        for s in [-1,1]:
            for side in [-1,1]:
                b.loft([((side*x,y,s*z),.32,.32) for x,y,z in [(3.6,25,12.6),(5.51,17,13.86),(6.54,7,14.64),(8,1,14.52)]],PT,hot,4,False,emit=1.16)
    out(b,'gate')

def anvil():
    b=B(6)
    for far in [True,False]:
        # The drop-forged waist and flared feet are one continuous section.
        b.cur=b.farv if far else b.k
        stack(b,[(-1,8.56,6.47),(1.26,8.56,6.47),(2.16,8,6),(4.94,5.85,4.38),(6.38,4.96,3.68),(8,4.79,3.61),(9.29,5.41,3.89),(10.8,8.97,5.36), (11.65,10.32,5.47)],ST,'584f50',10 if far else 24,.42,smooth=.25)
        stack(b,[(10.64,9.56,5.16),(11.32,10.81,5.57),(13.76,11.51,5.56),(15.79,11.51,5.53)],ST,'514847',12 if far else 20,.26)
        # horn with a flat table and rolled, tapering underside
        with b.at((10,0,0),(0,0,-90)):
            stack(b,[(0,2.86,4.91,-13.36,0),(2,2.46,4.59,-13.76,0),(5,1.91,3.68,-14.24,0),(8,.95,2.52,-15.02,0),(11.5,.54,1.17,-15.44,0),(13.5,.11,.12,-15.82,0)],ST,'817574',10 if far else 28,.85,.65)
        if far:
            b.box((0,15.94,0),(23.2,1,11.1),ST,dust)
            b.box((0,2.41,0),(16.5,1,12.45),BR,copper)
            b.box((0,11.54,0),(21.99,.65,11.41),BR,copper)
            b.box((-2,16.55,0),(12,.37,2.22),OB,rust)
        else:
            # Through mortise in the thick face with a dark, sunken floor.
            for x,w,z,d in [(-10.77,1.5,0,11.14),(1.75,19.49,0,11.14),(-9,2,-3.35,4.46),(-9,2,3.35,4.46)]:
                b.box((x,15.99,z),(w,.9,d),ST,'968579',.16)
            b.box((-9,15.63,0),(2.17,.34,2.3),OB,jet,.08)
            for s in [-1,1]:
                with b.at(r=(0,90*(1-s),0)):
                    for x in [-6.2,6.2]:
                        b.box((x,1,5.48),(4.18,4.13,2.69),BA,iron,.42,taper=.78)
                        b.box((x,2.55,5.83),(3.55,1.4,2.29),BR,copper,.23)
                        stud(b,x,2.57,7,.43)
                    for y,w in [(12.43,9.37),(14.65,10.51)]:
                        for x in [-w,-w*.51,0,w*.51,w]:stud(b,x,y,5.48,.34)
                    # anchor plates for the draped chains
                    for x in [-7.74,7.74]:
                        b.box((x,11.41,5.18),(1.65,2.12,1.02),BR,rust,.24)
                        stud(b,x,11.31,5.65,.55)
                    for x in [-4,4]:
                        bar(b,(x*1.37,2.72,4.54),(x,5.44,4.54),1.26,2.38,BR,rust,.21)
                    chain(b,(-7.74,11.55,5.21),8,.78)
            for y,w,d,c in [(2.38,8.19,6.14,copper),(5.34,5.83,4.47,rust),(9.68,7.61,4.83,rust),(11.33,11.25,5.67,copper)]:
                stack(b,[(y,w,d),(y+.58,w,d)],BR,c,16,.33)
            for k in range(51):
                x,z=b.r.uniform([-7,-4.8],[10,4.8])
                w=b.r.uniform(.13,.61)
                with b.at((x,16.416,z),(0,b.r.uniform(-40,40),0)):
                    stack(b,[(-.1,w,.16),(.05,w*.75,.081)],OB,shade(b,iron),6)
            # the blank, with a narrow incandescent edge below the scale
            with b.at((-2,16.56,0),(0,-12,0)):
                b.box((0,0,0),(11.76,.36,2.02),OB,rust,.12)
                b.box((0,-.02,.98),(11.45,.11,.09),PT,hot,emit=1.25)
                for j in range(13):
                    x=b.r.uniform(-5,5)
                    b.rock((x,.12,b.r.uniform(-.8,.8)),(.47,.11,.28),CK,iron,1)
            fissure(b,[[(-9.25,16.31),(-8.45,15.3),(-9,13.41),(-7.06,11.46)],[(7.3,15.74),(6.66,14.32),(7.24,13.54),(5.77,11.18)],[(1.86,11.45),(.11,9.41),(.61,7.47),(-1.8,5.42)]],.23)
        with b.at((-19,0,9),(0,30,-38)):
            b.cyl((0,-3,0),(0,31,0),1.03,1.13,BA,coal,8 if far else 24)
            with b.at((0,31,0),k=(.55,.74,1.15)):maul(b,far)
            if not far:
                for y in [2,2.91,4,5,6,7,8,9,10,11,12,19,24,26.52]:
                    band(b,1.28,y,.51,.71,BR,brass if y in (2,12,26.52) else copper,24)
                for j in range(5):
                    with radial(b,j*twopi/5,1.04,23):
                        b.box((0,0,0),(.37,7.76,.27),BR,rust,.09)
        for a in (.6,2.4,3.9,5.5):
            brazier(b,(cos(a)*25,0,sin(a)*25),1.7,far=far)
            if not far:
                with b.at((cos(a)*25,0,sin(a)*25),k=1.7):
                    for j in range(17):
                        b.rock((.21*sqrt(j)*sin(j*2.4),2.19,.21*sqrt(j)*cos(j*2.4)),(.36,.21,.36),CK,coal,1,.27,.85,3)
        if far:
            with b.at((-19,0,9),(0,30,-38)):
                b.cyl((0,2,0),(0,13,0),1.28,1.28,BR,copper,8)
        if not far:
            for j in range(8):
                chips(b,(7.85*cos(j*pi/4),0,6.61*sin(j*pi/4)),.72,6)
    out(b,'anvil')

def circle():
    b=B(7)
    # Forge signs read in silhouette at the threshold of each stream.
    emblems=[
        [[(-1,-1.25),(-1.49,-.21),(-.61,.95),(-.38,.21),(.48,1.87),(.53,.68),(1.42,-.35),(.97,-1.25)], [(-.53,-1.51),(0,-.45),(.5,-1.51)]],
        [[(-1.47,y),(-.75,y+.42),(.35,y-.39),(1.39,y+.08)] for y in [-.95,0,.95]],
        [[(-1.62,0),(-.39,.1),(1,1.39),(.31,1.72),(-.11,1.37)], [(-1.27,-.86),(-.18,-.61),(1.16,.41),(1.61,.04),(1.16,-.32)], [(-.37,-1.56),(1,-.94)]],
        [[(-1.6,-.68),(-.61,1.31),(.11,.17),(.82,.97),(1.56,-.65)], [(-1.26,-1.24),(1.26,-1.24)]]]
    colors=[('843f31','f19852'),('355465','7cced5'),('777676','ded9c2'),('765434','d8ad5f')]
    disk(b,31,.5,-3,18,BA,'564b46',pi/2,3.16)
    band(b,30.51,.47,.65,.14,BR,copper,54)
    for r in (8.56,18,24.6):band(b,r,.49,.37,.087,BR,brass,48)
    stack(b,[(.38,7,7),(1.62,6.4,6.4),(2,6,6)],OB,iron,16)
    band(b,6.49,1.39,.55,.38,BR,brass,24)
    orbits=ref['orbit']
    for i in range(4):
        a=pi/4-i*pi/2
        tc,edge=colors[i]
        with radial(b,a,22):
            with b.at(r=(0,180,0)):
                b.box((0,1.46,0),(8.51,2.52,6.56),BA,iron,.37,taper=.89)
                stack(b,[(2.49,3.89,2.92),(3.43,3.77,2.71),(4.75,3.63,2.64),(11.5,3.01,1.97),(14,2.78,1.96),(18.71,2.41,1.62,0,.36),(21.54,1.36,.99,.43,.49),(23,.51,.44,.86,.49)],CK,tc,9,.69,phase=.2+i)
                for j in [-1,1]:
                    basalt(b,j*2.31,-.26,2.57,15.78+j*1.83,1.45,(-j*.51,-.09),6)
                for y,w,d in [(3.41,4.26,2.97),(5.03,4.07,2.8),(15.44,3.19,2.47)]:
                    stack(b,[(y,w,d),(y+.69,w-.11,d-.09)],BR,copper,10,.62)
                for s in [-1,1]:
                    with b.at((0,10.95,1.61*s),(0,90*(1-s),0)):
                        with b.at(r=(90,0,0)):
                            stack(b,[(-.94,2.9,2.9),(.76,2.78,2.78),(1,2.51,2.51)],OB,jet,24)
                            band(b,2.88,.47,.53,.61,BR,brass,24)
                        for seg in emblems[i]:
                            for p,q in zip(seg,seg[1:]):bar(b,(*p,1.03),(*q,1.03),.33,.46,BR,edge,.09)
                        for j in range(6):stud(b,2.59*cos(j*pi/3),2.59*sin(j*pi/3),1.09,.17)
                b.box((0,3,3.14),(2.82,1.34,1.49),BR,rust,.24)
                with b.at((0,3,3.76),(90,0,0)):
                    stack(b,[(0,.67,.67),(.27,.64,.64)],OB,jet,12)
                    band(b,.76,.12,.22,.29,BR,brass,12)
                for s in [-1,1]:
                    for y in [4.49,15.76]:
                        stud(b,1.91*s,y,2.12,.29)
                    for j in range(3):
                        chips(b,(s*(2.36+j*.53),.52,2.65),.49,4)
        with radial(b,a+pi/4,27):
            for j in [-1,0,1]:basalt(b,j*3.1,0,.43,4.21-abs(j)*1.61,1.43,(-j*.5,.24),5)
    # Original satellite and core triangles plus the original shader orbits.
    groups=orbits.reshape(-1,20,3,3)
    for g in groups:
        x,y,z=g.mean((0,1))
        j=int(round((pi/4-atan2(x,z))/(pi/2)))%4
        b.tri(g,None,None,OB if abs(x)+abs(z)<6 else CK,jet if abs(x)+abs(z)<6 else colors[j][1])
    moving(b,'circle')
    with b.far():
        stack(b,[(-3,31,31),(.5,31,31)],BA,rock,18,phase=pi/2)
        stack(b,[(.4,7,7),(2,6,6)],OB,iron,8)
        for j in range(4):
            with radial(b,pi/4-j*pi/2,22):
                b.box((0,1.52,0),(8.53,2.52,6.56),BA,iron)
                stack(b,[(2,3.97,2.84),(15,3.26,2.12),(22.98,.56,.53,-.82,-.56)],CK,colors[j][0],7)
                for s in [-1,1]:
                    with b.at((0,11,s*1.68),(90*s,0,0)):
                        stack(b,[(0,2.81,2.81),(1,2.58,2.58)],BR,brass,8)
                        stack(b,[(.95,2.14,2.14),(1.14,2.14,2.14)],OB,jet,8)
            with radial(b,pi/4-j*pi/2):
                b.loft([((0,3,18.6),.21,.21),((0,6.5,13),.21,.21),((0,9,0),.16,.16)],PT,colors[j][1],4,False,emit=1.16)
        b.tri(orbits,None,None,OB,iron)
        for i in range(2):
            with b.at((0,10,0),(90,90*i,0)):band(b,3.95,-.14,.29,.28,PT,colors[i][1],16,e=1.25)
    out(b,'circle')

def shrine():
    b=B(8)
    for k in range(4):
        r,y=25-k*4.4,(k+1)*1.3
        a=pi/2-(k%2)*.12
        disk(b,r,y,-3 if k==0 else k*1.3-.1,6,OB if k%2 else BA,iron if k%2 else rock,a,3.1)
        band(b,r+.06,y-.44,.31,.25,BR,copper,6,a,a+twopi)
    for j in range(6):
        with radial(b,pi/2-.3-j*pi/3):
            # continuous bent basalt with a strip of black glass behind the pour
            path=[(15,1,2.43),(16.65,8,2.31),(17,14,2.1),(16.36,19,2),(14.77,23,1.82),(12.51,27,1.52),(8.64,31.41,1.18),(4,35,.78)]
            stack(b,[(y,w*1.35,w*.86,0,r) for r,y,w in path],BA,shade(b,rock,.2),8,.61)
            for s in [-1,1]:
                b.loft([((s*w*.79,y,r-.31),w*.3,w*.88) for r,y,w in path],BR,rust,6,False)
            for j in (-1,1):
                with b.at((j*1.26,11.76,18.43),(2,0,-j*8)):
                    b.box((0,0,0),(.59,5.97,1.03),BR,copper,.17)
            with b.at((0,17.49,18.24),(-6,0,0)):
                b.box((0,0,0),(1.77,5.14,1.2),OB,iron,.31)
                for y in [-1.24,0,1.24]:stud(b,0,y,.55,.49)
            for y,r,w in [(6.6,16.31,2.66),(14.6,16.97,2.39),(24.91,13.74,1.91)]:
                stack(b,[(y,w*1.42,w,0,r),(y+1.04,w*1.42,w,0,r-.23 if y>14 else r)],BR,copper,10,.51)
                stud(b,0,y+.54,r+w-.14,.44)
    # heavy smoke bell. Legacy moving core is seen through the hanging bars.
    for r,y,h,c in [(5,33.51,1.62,iron),(5.43,34.85,.71,brass),(2.94,29,4.63,rust)]:
        band(b,r,y,1.62,h,BR,c,24)
    for j in range(3):
        with radial(b,j*twopi/3,2.11):
            chain(b,(0,29,0),7,.81)
    stack(b,[(19.63,4.81,4.81),(20.44,4.66,4.66),(21.33,3.62,3.62),(22.6,2.83,2.83)],BR,rust,24)
    for j in range(12):
        with radial(b,j*pi/6):
            stack(b,[(11.27,.59,.51,0,4.17),(12.22,.64,.66,0,4.42),(15.52,.82,.61,0,4.75),(19.71,.54,.51,0,4.21)],ST,iron,6)
            stud(b,0,15.51,5.28,.41)
    for r,y,w,h,c in [(5.05,19.03,1.79,.86,brass),(5.14,11.28,2,.87,copper),(4.74,10.72,2.47,.56,iron),(3.27,5.11,1.56,.54,copper)]:
        band(b,r,y,w,h,BR,c,24)
    for j in range(12):
        with radial(b,j*pi/6,4.82,19.47):
            stud(b,0,0,.24,.31)
    # Closed tuyere hides the tip of the old animated core inside the bell
    stack(b,[(8.11,1.38,1.38),(8.64,1.5,1.5),(9.14,2.32,2.32),(10.53,3.46,3.46),(11.25,4.17,4.17)],ST,iron,24)
    band(b,1.64,8.43,.62,.44,BR,brass,24)
    for y,r in [(13.44,5.16),(17.34,5.16)]:
        band(b,r,y,1.67,.73,BR,rust,24)
    for j in range(12):
        with radial(b,(j+.5)*pi/6,4.57):
            b.box((0,15.39,0),(.51,7.56,.6),BR,rust,.11)
    moving(b,'shrine')
    with b.far():
        for k in range(4):
            r,y=25-k*4.4,(k+1)*1.3
            stack(b,[(-3 if not k else y-1.38,r,r),(y,r,r)],BA,rock if k%2==0 else iron,6,phase=pi/2-(k%2)*.12)
        for j in range(6):
            with radial(b,pi/2-.3-j*pi/3):
                stack(b,[(y,w*1.37,w,0,r) for r,y,w in path],BA,rock,6)
        stack(b,[(29,2.91,2.91),(35.4,5.31,5.31)],BR,copper,12)
        stack(b,[(8.14,1.51,1.51),(11.38,4.15,4.15),(11.21,4.5,4.5),(15,5,5),(22.34,3.3,3.3)],BR,rust,12)
        band(b,5.07,14,1.41,2.57,PT,hot,12,e=1.16)
        band(b,5.24,19.2,2,.82,BR,brass,12)
        for j in range(9):
            with radial(b,twopi*j/9,4.53):b.box((0,15.64,0),(1.6,8.4,1.54),ST,iron)
        for j in range(3):
            with radial(b,j*twopi/3,2.11):b.box((0,25.67,0),(.67,7.68,.67),BR,iron)
    out(b,'shrine')

def kn_stele():
    b=B(92)
    for far in [True,False]:
        b.cur=b.farv if far else b.k
        stack(b,[(-.5,.64,.32,0,0),(.46,.63,.2,0,0),(1.89,.56,.17,-.03,.03),(2.22,.48,.14,-.01,.07),(2.49,.31,.14,.11,.13),(2.72,.051,.051,.22,.15)],BA,rock,8,.48)
        b.box((0,1.37,.2),(1.01,1.62,.09),OB,jet,0 if far else .021)
        for s in [-1,1]:
            b.box((s*.513,1.36,.214),(.062,1.73,.13),BR,copper,0 if far else .017)
        for j in range(5):
            with radial(b,j*1.257+pi/2):
                r=.64 if j in (0,2,3) else .47
                b.rock((0,.05,r),(.34,.31,.31),CK,shade(b,iron),1 if far else 2)
        if far:
            for j in range(7):
                for x in [-.22,0,.22]:b.box((x,2.02-.205*j,.249),(.125+.034*(j%3),.041,.025),BR,brass)
            continue
        for y in [.47,2.17]:
            b.box((0,y,.236),(1.09,.094,.14),BR,brass,.021)
            for x in [-.44,0,.44]:stud(b,x,y,.31,.036)
        # Transfer every impressed stroke without changing the old x or y.
        for p in ref['writing'].reshape(-1,12,3,3):
            b.tri(p,None,None,BR,shade(b,wear,.22))
        for j in [-1,1]:
            basalt(b,j*.59,.09,-.22,.56-.14*j,.175,(j*.08,0),6)
        with b.at((.086,2.388,.207),(90,0,0)):
            stack(b,[(-.07,.153,.153),(.053,.14,.14)],OB,jet,24)
            band(b,.149,.047,.026,.026,BR,brass,24)
            for i in (-1,0,1):
                b.box((i*.053,.063,0),(.024,.027,.166-.053*abs(i)),BR,wear,.006)
        for y in [.46,2.18]:
            with b.at((0,y,.02)):
                stack(b,[(-.068,.62,.224),(.052,.598,.22)],BR,rust,10,.55)
        for j in range(5):
            chips(b,(cos(j*1.257)*.63,.03,sin(j*1.257)*.43),.104,5)
    out(b,'stele')


if __name__=='__main__':
    hall()
    smith()
    fgate()
    anvil()
    circle()
    shrine()
    for variant in range(4):
        columns(variant)
    bowl_()
    kn_stele()
