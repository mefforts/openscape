"""Stones of the outer countries. Run from Blender with no arguments to export all 48.
Optional -- [family ...] filters by family. Use -- study for modelling sheets,
-- plates to photograph exported GLBs and -- survey to assemble and verify the collection.
"""
import sys, math, random
from pathlib import Path
from math import pi,tau,sin,cos
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from kit import B,hexc,norm,np,rot
import bpy, bmesh
OUT=H.parent/'pictures'
OUT.mkdir(exist_ok=True)
(H.parent/'game/models').mkdir(parents=True,exist_ok=True)

# shadow, deep bed, body, broken edge, weathering, crown, accent
beds={
'chalk':(14,'625858 919395 c0bbae e8d9bc fff2d0 649042 b1ca57'),
'slate':(16,'15172b 22283f 35435d 586b80 8397a6 b85834 f1ecd9'),
'ice':(15,'132e68 14559e 2987d0 65cced a0edfa f6ffff cbf7ff'),
'basalt':(18,'181824 292939 3d4052 555c6c 807e82 9a998e d6ccae'),
'mesa':(20,'552338 8d3632 c05332 e4813f f8b965 ffe4a2 a43b2c'),
'bonestone':(13,'66473e a77758 ccaa83 eed6ac fdeccf fff9dd fff6eb'),
'honey':(12,'633427 9d562b cc823d e8aa4f ffd67e 588338 b3c548'),
'titan':(24,'233234 3d5252 607773 86998a aeb8a0 586c33 c0bc57'),
'rust':(14,'290f24 501c2a 89302c bc4c2a e48141 512535 fba857'),
'jade':(11,'092f38 07534d 108566 38b287 8be2ba f4ae35 ffe897'),
'mire':(12,'110f23 221e34 383248 575469 734045 658139 c6ff4c'),
'slag':(13,'140f1d 201b2a 342c39 56434a 8d6960 b58768 ff651c'),
'glimmer':(15,'0b1c33 11354a 15525c 318082 5dc1b0 37e2cb bbfff1'),
'fey':(10,'253a46 45595c 728c81 98b296 c5d2a7 7daa45 ff90ae'),
'kite':(17,'503b63 806689 a58ca9 c8b4cd ead8e3 fff1dc cd879a'),
'last':(12,'0d142c 152344 22355b 394f77 5c7898 f2a537 ffe887')}
def V(x=0,y=0,z=0): return np.array([x,y,z],float)
X,Y,Z=np.eye(3)
def unit(a,r=1,y=0): return V(r*cos(a),y,r*sin(a))
def C(k): return pal[k] if isinstance(k,int) else hexc(k)
def mix(a,b,t=.5): return (1-t)*C(a)+t*C(b)

def hull(*parts):
    """One welded low-complexity hull per collision island."""
    if far or size==2:return
    bm=bmesh.new()
    for p in np.unique(np.concatenate([np.array(p).reshape(-1,3) for p in parts]),axis=0):
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm,input=list(bm.verts))
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    b.col.append(np.array([[v.co[:] for v in f.verts] for f in bm.faces]))
    bm.free()

def surface(p,c,mat=None,e=0,soft=0):
    p=np.array(p)
    n=None
    if soft:
        fn=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        a,idx=np.unique(p.reshape(-1,3).round(5),axis=0,return_inverse=True)
        sm=np.zeros_like(a)
        np.add.at(sm,idx.reshape(-1),fn.repeat(3,0))
        n=norm((1-soft)*fn[:,None]+soft*norm(sm)[idx.reshape(-1,3)])
    b.tri(p,n,None,mat or layer,c,emit=e)

def skin(rings,colors,cap=True,base=False,soft=.13,mat=None,e=0,flip=False,close=True):
    # Looking down, a section runs from +X to +Z. Colour belongs to the interval above it.
    R=np.array(rings); n=len(R[0]); P=[];T=[]
    for i,(l,h) in enumerate(zip(R,R[1:])):
        k=colors[i]
        a,d=map(C,k) if isinstance(k,tuple) else (C(k)*.88,C(k)*1.04)
        for j in range(0 if close else 1,n):
            m=1+.062*sin(j*97.1+.61*i)
            P.extend([[l[j-1],h[j-1],l[j]],[l[j],h[j-1],h[j]]])
            T.extend([[m*a,m*d,m*a],[m*a,m*d,m*d]])
    for on,L,col in ((base,R[0],colors[0]),(cap,R[-1,::-1],colors[-1])):
        if on:
            col=C(col[int(on)-1] if isinstance(col,tuple) else col) if on==1 else C(on)
            for j in range(1,n-1):
                P.append([L[0],L[j],L[j+1]]);T.append([col]*3)
    p=np.array(P);t=np.array(T)
    if flip:p=p[:,::-1];t=t[:,::-1]
    surface(p,t,mat,e,soft)
    return R

def shape(n,sq=1,phase=0):
    a=np.arange(n)*tau/n+phase
    r=np.stack([np.cos(a),a*0,np.sin(a)],1)
    return np.sign(r)*np.abs(r)**sq

def cut(x,z,w,d,profile,colors,n=9,sq=.76,angle=0,slope=0,rough=.08,
        lod=None,lc=None,top=4,soft=.13,base=None,phase=0,mat=None):
    """Hand placed outlines. Each station is height, scale, optional lateral drift."""
    ids=list(range(len(profile)))
    if far:
        if not lod:return
        n,ids=lod[:2]
        if len(lod)>2: phase=lod[2]
        colors=lc if lc is not None else [colors[i-1] for i in ids[1:]]
    if base is None:base=profile[0][0]>-.8
    t=shape(n,sq,phase)
    matrot=rot(0,angle)
    R=[]
    for i in ids:
        y,s,*offset=profile[i]
        dx,dz=(offset+[0,0])[:2]
        a=np.arange(n)*tau/n
        f=x*7.3+z*3.1+w
        k=1+rough*(np.sin(3*a+f)+.48*np.cos(5*a-f+.8*i))
        q=t*V(w,0,d)*k[:,None]*s
        if y>-.95:
            q[:,1]=slope*t[:,0]+rough*min(w,d)*(.8*np.sin(2*a+f)+.46*np.sin(3*a+.54*i))
        R.append(q@matrot.T+V(x+dx,y,z+dz))
    return skin(R,colors,top,base,soft,mat)

def pipe(P,r,col,n=5,e=0,mat='paint',soft=.2):
    P=np.array(P,float)
    rings=[]; x=X
    for i,(p,d) in enumerate(zip(P,norm(np.gradient(P,axis=0)))):
        if abs(d@x)>.96:x=Y if abs(d@Y)<.8 else Z
        x=norm(x-(x@d)*d)
        z=np.cross(x,d)
        rings.append([p+r[i]*(x*cos(j*tau/n)+z*sin(j*tau/n)) for j in range(n)])
    return skin(rings,col if isinstance(col,list) else [col]*(len(P)-1),True,True,soft,mat,e)

def shard(p,d,r,c,t,e=0,n=5):
    p=np.array(p);d=np.array(d)
    y=norm(d);x=norm(np.cross(y,X if abs(y@X)<.9 else Z));z=np.cross(x,y)
    a=np.arange(n)*tau/n
    q=r*(np.outer(np.cos(a),x)+np.outer(np.sin(a),z))
    R=[p+q*.81,p+d*.69+q]
    skin(R,[(c,t)],False,True,.04,'paint',e)
    surface([[R[1][i-1],p+d,R[1][i]] for i in range(n)],C(t),'paint',e)
def chip(p,r,c,e=0,n=5):
    q=shape(n)*np.array(r)
    q[:,1]=np.sin(np.arange(n)*4)*r[1]*.17
    surface([[p+q[i-1],p+V(0,h*r[1]),p+q[i]][::h] for h in (-1,1) for i in range(n)],C(c),'paint',e,.2)

def line(R,j,r,c,e=0,mat='paint',n=4):
    P=R[:,j] if isinstance(j,int) else np.array([q[i] for q,i in zip(R,j)])
    pipe(P,np.linspace(r,r*.57,len(P)),c,n,e,mat)
def moss(P,s,flower=False,lit=False):
    for i,p in enumerate(P):
        r=s*(.7+.29*cos(i*8))
        chip(p,V(r*1.3,r*.62,r),5 if i%3 else (6 if not flower else 'a3c457'))
        if lit and i%2==0: chip(p+V(0,r*.42,r*.53),V(.47,.44,.54)*r,6,.5,4)
        if flower:
            for j in range(5):chip(p+V(.36*cos(j*tau/5),.55,.36*sin(j*tau/5))*r,V(.31,.24,.29)*r,6 if i%3 else 'ffd3cd',0,3)
            chip(p+Y*r*.69,V(.28,.23,.25)*r,'ffcb48',0,4)

def ivy(P,r):
    P=np.array(P)
    pipe(P,np.linspace(r,r*.22,len(P)),'573123',5)
    for i,(a,d) in enumerate(zip(P,P[1:])):
        for j in range(4):
            s=(-1)**j
            p=a+(d-a)*(j+.3)/4+Z*r*.55
            v=V(s,-1,.35)*r*(1.8+.45*sin(5*i+j));k=V(1,s,.25)*r*1.24
            surface([[p,p+v*.46-k,p+v],[p,p+v,p+v*.46+k]],C(6 if j==2 else 5),'paint')

def ledge(x,z,w,d,a,h,dx=0,angle=0,cap=4,tilt=0,lod=None,box=.56,rough=.07):
    e=min(w*.19,(h-a)*.18)
    profile=[(a,.81),(a+e,1,dx*.13),(h-e*1.25,.96,dx),(h,.81,dx)]
    return cut(x,z,w,d,profile,[1,(2,3),cap],8,box,angle,tilt,rough,lod,[(1,3)],cap,phase=pi/8)

def arch():
    ice=country=='ice'; golden=country=='honey'
    for side in [-1,1]:
        x=side*(5.65 if side<0 else 5.22)
        z=side*.38
        if golden:
            for i,(y,h,w,off) in enumerate([(-1,2.44,2.12,.26),(2.28,6.79,1.88,0),(6.6,8.71,2.29,-.48)]):
                R=ledge(x+off*side,z,w,2.44,y,h,side*.16,side*(8-i*5),4,.1*side,(4,[0,2],pi/4),.36)
                if not far:hull(R[[0,2]])
        else:
            w=2.55 if side<0 else 2.15
            profile=[(-1,1.14),(.76,1.03), (1.34,.91), (3.5,.86,.31*side),
                     (3.85,.98,.24*side),(6.3,.99), (7.12,1.09,-.25*side),
                     (8.5,1.21,-.81*side),(10.4,1.07,-.64*side)]
            R=cut(x,z,w,2.7,profile,[1,2,(1,3) if ice else (2,3),1,2,3,2,3],11,.66,-4*side,.25*side,.066,
                (6,[0,5,8]),[(1,2),(2,3)],3)
            if not far:
                hull(R[[0,3,5]])
                hull(R[[5,7,8]])
        # Coastal buttresses and storm-shattered outer teeth
        for j,(dx,dz,r,h) in enumerate([(2.18,-.5,1.81,10.8 if side<0 else 6.2),(1.39,1.75,1.38,4.7),(3.52,.6,1.2,2.3)]):
            if golden and not j: h=5.4
            if ice and not j:h*=1.22 if side>0 else 1.08
            h*=.85 if golden else 1
            R=cut(x+side*dx,z+dz,r,1.56,[(-1,1.18),(.46*h,1),(.5*h,.89),(.86*h,.92,-side*.36),(h,.65,-side*.45)],
                  [1,3,2,5 if ice else 4],7,.72,15*side,.24*side,.084,
                  (4,[0,4],pi/4) if j==0 else None,[(1,3)],5 if ice else 4)
            if not far and not ice and not golden:
                moss(R[-1,1:5],.39)
            if ice and not far:
                for k in (1,2,4):shard(R[2,k]*V(1,.48,1),V(-side*.74,h*.83,.41),.62,1,4)
    if golden:
        for j,(x,w,y,h) in enumerate([(-4.7,2.45,8.28,10.93),(.06,3.07,8.04,12),(4.93,2.31,8.32,10.31)]):
            R=ledge(x,0,w,2.56,y,h,-.2,5-j*5,4,.16,(4,[0,3],pi/4),.34)
            if not far:
                for k in (1,2,6):
                    p=R[-1,k];q=R[-2,k]
                    ivy([p,q,q+V(.19,-1.1,.13),q+V(-.05,-1.74,.19),q+V(.21,-2.46-.47*j,.08)],.21)
        if not far:
            # Lintel rests on two broad, continuous jambs
            b.col=[]
            for s in (-1,1):
                b.colbox((s*5.83,3.61,.22*s),(4.91,9.22,4.48))
                b.colbox((s*7.63,1.74,.2),(2.5,5.45,3.23))
                p=V(s*5.74,8.85,2.08)
                ivy([p,p+V(-.7,-2,.34),p+V(.22,-3.7,.58),p+V(-.13,-5,.51),p+V(s*1.6,-6.3,.43),p+V(s*2,-8.86,.88)],.27)
            b.colbox((0,9.26,0),(13.45,2.19,4.4))
            b.colbox((0,11,0),(4.9,1.62,4.13))
        return
    cap=5
    roof=[(8.31,.72),(9.1,.95),(10.34,1), (10.66,.954),(11.6,.99),(12.23,.88), (12.58,.91),(13.1,.82)]
    R=cut(-.36,0,7.39,2.87,roof,[1,(2,3),4,2,3,cap,6 if not ice else 5],
        16,.46,3,-.52,.085,(8,[0,2,5,7]),[2,3,5],cap,phase=pi/16)
    if not far:
        hull(R[[0,2,6]][:,::2])
        for i in range(16):
            p=R[-2,i]
            if ice:
                for k in range(2):
                    q=p+(R[-2,i-1]-p)*k/2
                    shard(q,V(.12,-1.3-2.23*abs(sin(i*4+k*2)),.07),.19+.13*sin(k+1),4,3)
            else:
                moss([p,(p+R[-2,i-1])/2],.58)
        if ice:
            for i in range(11):shard(V((i-5)*.54,8.93,.72),V(.05,-1.34-.53*cos(7*i),.09),.34,3,6)
    if ice:
        for i in range(4):
            x=-4.83+i*2.19
            ledge(x,-.42,1.83,2.02,11.4,14.73-i*.64+.49*cos(i*3),.6,8,5,-.32,(4,[0,3],pi/4) if i==0 else None)
    else:
        ledge(-3.57,-.4,3.65,2.36,11.12,13.98,-.49,4,5,-.27,(4,[0,3],.76))


def blades():
    kite=country=='kite'
    if kite:
        plan=[(-4.86,-1,13.6,2.28,2.23,4.7),(-.94,.13,17,2.41,3.61,6.21),(3.12,1.25,9.7,1.74,2.4,4.32)]
    else:
        plan=[(-5.4,-.9,10.5,1.21,3,4.6),(-3.5,.32,16,1.1,3.55,6.32),(-1.72,-.7,14.8,.81,3,6.42),
              (-.14,-.4,11.5,1,3.71,5.34),(1.88,.19,8,1.12,2.85,3.57),(3.74,.8,4.1,1.34,2.48,2.16)]
    for i,(x,z,h,w,d,l) in enumerate(plan):
        if kite:
            pr=[(-1,1.31),(.14,1.23),(.18,1.12),(.32,.8),(.52,.84),(.54,.8),(.67,.81),(.72,.71),(.87,.65),(.96,.56),(1,.35)]
            cols=[1,3,2,(2,3),4,3,2,3,4,5]
            lod=(6,[0,3,7,9]);lc=[(1,2),(2,3),(3,4)]
        else:
            pr=[(-1,1.1),(.23,1.04),(.28,.96),(.55+.05*sin(i*7),.96),(.57+.05*sin(i*7),.91),(.69,.94),(.93,.97),(.98,.91),(1,.69)]
            cols=[(1,2),5 if i%2 else 1,2,6,1,(2,3),3,4]
            lod=(5,[0,3,7],.47);lc=[(1,mix(2,5,.11 if i%2 else .045)),(2,3)]
        prof=[(-1,s,-.38) if t<0 else (t*h,s,l*(t**1.38 if kite else t),.34*t) for t,s in pr]
        R=cut(x,z,w,d,prof,cols,10,.73 if kite else .34,(-1)**i*6,
              (.65 if kite else -.48),.072,lod,lc,4,phase=.29)
        if far:
            if not kite:
                right,left=R[1,:2]+Z*.046
                t=V(.056,h*.018,.025)
                surface([[right,right+t,left],[left,right+t,left+t]],C(6))
            continue
        hull(R[[0,len(pr)//2,-2]][:,::2])
        if kite:
            for side in (1,-1):
                j=2 if side==1 else 7
                p=R[2,j]
                ledge(p[0]-.48,p[2],1.26,.71,-1,h*.22,.79,13,3,.24)
            for k in (1,3,5,8):
                line(R[2:-1],k,.115,4 if k%3 else 6)
            ledge(x-.91,z+d*.5,1.41,d*.65,-1,h*.37,l*.26,-12,4,.44)
        else:
            for k in (1,2,6):
                line(R[1:4],k,.11,5)
                line(R[4:7],k,.053,6)
            ledge(x+.05,z+d*.79,w*.8,d*.4,-1,h*(.37+.16*sin(i*3.7)),l*.4,7,3,-.38)

def wave():
    i=0
    for row,hs in enumerate([[9,14,18,16,12],[5,9,13.7,10,6],[2.3,4.7,6.8,3]]):
        for j,h in enumerate(hs):
            x=(j-2)*2.45+(row%2)*1.23-1.23; z=(row-1)*2.12
            pr=[]; cols=[]
            for t in [-1,.22,.52,.55,.77,.86,.97,1]:
                y=t*h if t>0 else -1
                dx=5.43*(max(0,y)/18)**3.37
                pr.append((y,.78 if t==1 else .94 if t==.52 else 1,dx,-dx*.31))
            R=cut(x,z,1.81 if far else 1.44,1.68 if far else 1.44,pr,[(0,2),2,1,2,3,2,4],6,1,0,.14*cos(i*78),.012,
                 (4,[0,4,7],pi/4) if row==0 else ((4,[0,7],pi/4) if row==2 or j in (1,3) else None),
                 [(1,2),(2,3)] if row==0 else [(1,3)],5,phase=pi/6)
            if not far:
                if row==0 and j in (0,2,4):hull(R[[0,4,6]],R[[0,4]]+X*(1.8 if j<4 else -1.45))
                if row==1 and j in (0,2,4):hull(R[[0,4,6]],R[[0,1]]+Z*1.65-X*1.12)
                if i%3!=1:line(R[1:7],2,.06,4)
                if i%2:moss(R[-1,1:3],.29)
            i+=1

def mesa():
    for i,(x,w,d,prof,col,ids,lc) in enumerate([
      (-.48,5.3,4.43,[(-1,1.13),(1.88,1),(2.17,.87),(2.71,.92),(3.11,.88),(4.59,.64),(4.73,.58),(6,.54),(6.52,.57),(7.07,.52),(8.17,.45),(8.68,.46),(9,.42),(10.28,.47),(11.46,.64),(11.83,.66),(12.43,.79),(13.15,.71)],
       [1,3,2,4,(3,2),0,2,4,3,2,1,5,2,1,3,2,0],[0,3,7,12,16],[2,3,2,1]),
      (.39,7.78,5.37,[(11.91,.54),(13.49,.74),(13.79,.8),(14.49,.92),(15.4,.95),(15.64,.94),(16.64,1),(16.87,.98),(17.47,.99),(18.85,.89),(19.34,.8),(19.97,.65)],
       [0,2,1,2,5,3,1,2,3,4,3],[0,3,6,9,11],[1,2,3,4])]):
        R=cut(x,0,w,d,[(y,s,.58*sin(y*.41),.28*cos(y)) for y,s in prof],col,
              15,.71,10,-.59 if i else .33,.081,(8,ids),lc,4)
        if far:continue
        hull(R[ids[:3] if not i else ids][:,::3])
        if not i:hull(R[[7,12,16]][:,::3])
        for k in [1,4,7,10,12]:
            j=2+(k%3)
            ledge(*R[j,k,[0,2]]*.87,w*.17,1.04,R[j,k,1]-.42 if i else -1,R[j+2,k,1],-.22,30,3,-.16)
    if not far:
        for j in range(5):
            a=j*1.24
            ledge(5*cos(a),4*sin(a),1.9,1.39,-1,1.47+1.6*abs(sin(4*a)),.1,41*j,4,.21)

def eye(x,y,z,w,h,depth,radius,n,lodn,off=0,twist=0):
    """An unbroken tunnel and its flared rim. Rings run counterclockwise on the XY plane."""
    if far:n=lodn
    if not n:return
    jade=country=='jade';fey=country=='fey';bone=country=='bonestone'
    R=[]
    stations=[(1,-.72),(1.06,-1),(.65,-1.12),(.14,-.91),(0,-.58),(0,.39),
              (.09,.76),(.22,.94),(.53,1.13),(.87,1.01),(1,.73),(1.03,.12),(1,-.72)]
    colors=[3,2,3,2,1,2,4,3,2,3,2,2]
    if jade:colors=[2,3,2,3,1,3,5,3,2,3,1,2]
    if far:stations=[(1,-.87),(.0,-.87),(.0,.9),(1,.9),(1,-.87)];colors=[3,1,3,2]
    for t,d in stations:
        ring=[]
        for j in range(n):
            a=tau*j/n+(.54 if size and far else 0)
            f=(1+(.075 if bone else .016)*sin(a*3+x)+t*(.064 if not jade else .017)*cos(a*5+y))
            ring.append(V(x+cos(a)*w*(radius+(1-radius)*t)*f+off*(1-t)+twist*sin(a),
                          y+sin(a)*h*(radius+(1-radius)*t)*f,
                          z+depth*(d+.08*sin(2*a+x)+.054*cos(5*a))))
        R.append(ring)
    return skin(R,colors,False,False,.52 if not bone else .38,flip=False)
def gate():
    jade=country=='jade'
    R=eye(0,4.06 if jade else 3.86,0,7 if jade else 6.53,6.84 if jade else 6.15,1.61 if jade else 1.48,.773 if jade else .815,30,14)
    if not far:
        for i,(a,c) in enumerate([(-4,0),(0,5),(5,8),(8,11),(11,15),(15,19)]):
            ids=np.arange(a,c+1)%30
            foot=[]
            if i in (0,5):
                foot=[[V((1 if i==0 else -1)*x,y,z) for x in (4.21,7.74) for y in (-1,1.46) for z in (-1.72,1.72)]]
            hull(R[[1,3,5,9]][:,ids],*foot)
        if jade:
            for j in (2,7,12,16,22,27):
                line(R,[j,j,j-1,j,j,j+1,j+1,j,j,j-1,j-1,j,j],.144,6,mat='gold',n=5)
                line(R[7:10],[j,j+1,j+2],.067,5,mat='gold')
        else:
            for j in range(1,16,3):spiral(R[8,j],.57,1)
            moss(R[10,1:16:2],.62,True)
    if far and jade:
        for j in (0,2,4,6,8,12):
            a1,a2=R[2,j]+Z*.04,R[3,j]+Z*.04
            w=norm(np.cross(Z,a2-a1))*.13
            surface([[a1-w,a2-w,a1+w],[a1+w,a2-w,a2+w]],C(5),'gold')
    for s in (-1,1):
        for i in range(3):
            R=ledge(6.12*s-s*.12*i,.15,2.27-.36*i,2.39-i*.39,-1 if not i else .88*i,(2.47 if far else .96+i*.92),-.19,18*i,3,.1,(5,[0,2]) if not i else None,.87)
            if not far and not jade and i==1:moss(R[-1,1:3],.54,True)
def spiral(p,r,sign):
    from mathutils.bvhtree import BVHTree
    body=b.k['s'][0]['p'].reshape(-1,3)
    tree=BVHTree.FromPolygons(body.tolist(),np.arange(len(body)).reshape(-1,3).tolist())
    # Seat the incised line on the curved face, including its outer tail.
    for scale in (1,.88,.74,.64):
        P=[]
        for t in np.linspace(.06,1,20):
            a=t*9.52
            pt=p+V(sign*cos(a)*r*t*scale,sin(a)*r*t*scale,2)
            q=tree.ray_cast(pt,-Z)[0]
            if q is None:break
            P.append(np.array(q)-Z*r*.03)
        if len(P)==20:break
    if len(P)>3:pipe(P,[r*.109]*len(P),0,3)
def bone():
    if far:return fossil_lod()
    for i,(x,y,w,h,r,tw) in enumerate([(-8.1,3.51,3.76,4.95,.55,.73),(-3.51,5.4,3.69,6.72,.52,.54),
      (1.47,3.09,3.75,4.73,.53,-.34),(6.33,4.69,3.65,6.19,.56,-.76),(1.28,9.67,3.32,3.35,.49,0)]):
        R=eye(x,y,.33*sin(x),w,h,2.04-.16*(i%3),r,17,4 if i<3 else 3,.09,tw)
        if far:continue
        # narrow spurs descending from the sockets
        ledge(x-2.43,.06,1.1,2.37,-1,y*1.24,.32,7,3,.18)
        for j in (2,4,6):chip(R[9,j],V(.43,.44,.4),4)
    if not far:
        for i,x in enumerate([-10.47,-5.84,-1.01,3.97,8.94]):
            b.colbox((x,3.43,0),(1.82,8.86,3.53))
        b.colbox((-.2,9.34,0),(15.32,2.1,3.37))


def titan():
    for i,(x,z,w,d,y,h,angle) in enumerate([(-.36,0,6.61,5,-1,8.91,0),(.68,-.62,5.84,4.4,8.71,16.49,-13),(-.66,.44,6.14,4.78,16.23,24,4)]):
        # Eight-sided squared sections. Leave a panel out of the heel for the thumbprint.
        t=np.array([(1,.75),(.8,1),(-.8,1),(-1,.75),(-1,-.74),(-.82,-1),(.79,-1),(1,-.8)])
        R=[]
        for k,(a,s) in enumerate([(y,.88),(y+.43,.978),(y+.68,1),(h-.79,.985),(h-.36,.96),(h,.891)]):
            R.append([V(x,a+.14*u*i,z)+rot(0,angle)@V(u*w*s,0,v*d*s) for u,v in t])
        R=np.array(R)
        if far:
            skin(R[[1,3,5] if i else [0,3,5]],[(1,2),5],4,bool(i))
            if not i:
                lip=[]
                for scale in (1.14,.91):
                    ring=[]
                    for j in range(8):
                        a=j*tau/8
                        y=4.76+2.03*scale*sin(a)
                        ring.append(V(1.08+scale*(1.26*cos(a)+.41*sin(a)),y,4.492+.05757*y))
                    lip.append(ring)
                skin(lip,[3],True,False,0,flip=True)
                b.farv['s'][-1]['c'][-6:,:,:3]=C(0)*.37
            continue
        skin(R,[1,3,(2,3),2,5],4,bool(i))
        if i==0:
            # Replace one quad with a bevelled recessed face.
            k=b.k['s'][-1]
            for a in k:k[a]=np.delete(k[a],[36,37],0)
            p=V(1.08,4.76,4.97)
            wall=[R[2,1],R[3,1],R[3,2],R[2,2]]
            edge=[]
            for a,c in zip(wall,wall[1:]+wall[:1]):
                edge.extend(a+(c-a)*u for u in (0,.33,.67))
            A=[edge]
            for s,d in [(1.24,.086),(1,.015),(.88,-.51),(.54,-.99),(.24,-1.14)]:
                A.append([p+V(cos(a)*s*1.26+sin(a)*.41,sin(a)*s*2.03,d) for j in range(12) for a in [(j-1.5)*tau/12]])
            skin(A,[2,3,1,1,0],1,False,.34,flip=True)
        hull(R[[1,3,5]] if i else R[[0,3,5]])
        for j in range(8):
            if j in (1,3,5,7):
                p=(R[4,j]+R[4,(j+1)%8])*.5
                moss([p,(p+R[4,j])*.5,(p+R[4,(j+1)%8])*.5],.69)
                q=(R[3,j]+R[3,(j+1)%8])*.5
                pipe([p,q,q-Y*(1.22+.56*i)], [.48,.31,.065],5)
            p=R[-2,j]
            moss([p,(p*3+R[-2,j-1])*.25],.63)
            if (j+i)%3:
                q=R[3,j]
                line(np.array([[p],[q],[q-Y*(1.27+1.14*sin(j*8))]]),0,.26,5)
        if i==0:
            for j in (1,3,6):ledge(*R[1,j,[0,2]],1.61,1.4,y,y+2.7+j*.41,.22,6,3,.15,None,.27)
def iron():
    for i,(x,z,w,d,h,l) in enumerate([(0,-.5,3.82,3.13,14,-1.74),(-3.3,.18,1.86,2.11,6,-1.14),(2.89,.21,1.8,2.45,8.21,.82),(.21,2.51,2.16,1.23,4.62,-.4)]):
        R=cut(x,z,w,d,[(-1,1.09),(h*.29,.91),(h*.36,.82),(h*.6,1,l*.7),(h*.66,.94,l*.72),(h*.87,.92,l),(h*.94,.74,l),(h,.48,l)],
              [1,4,2,1,2,3,4],9,.53,24,-.67,.09,(6,[0,2,5,7]) if not i else (5,[0,3,7],.39),[(1,2),2,3] if not i else [(1,2),(2,3)],3)
        if not far:
            hull(R[[0,3,5,7]][:,::2])
            for j in (2,4,7):line(R[1:6],j,.13,5)
            if not i:
                for j in (0,1,3,4,7,8):
                    p=R[3,j]
                    compass(p+norm((p-V(-1,0,-.5))*V(1,0,1))*1.02,.49)
        if i:iron_chips(R)
        else:
            for j in (0,1,2,3,4,5,6,7,8):
                if far and j%2:continue
                q=R[-1,j%len(R[0])]
                compass(q,.79+sin(j*6.84)*.26)
def iron_chips(R):
    if not far:
        for j in (1,3,6):compass(R[-2,j],.46)
def compass(q,r):
    # +Z is south. Short copper tail, long dark north point.
    p=q+Y*(r*.92+(.18 if not size else .094))
    n=3 if far else 5
    a=shape(n)@rot(90).T*r*.79
    surface([[p+a[j-1],p+a[j],p-Z*r*2.26] for j in range(n)],C(3),'paint')
    surface([[p+a[j],p+a[j-1],p+Z*r*.69] for j in range(n)],C(4),'paint')

def claw():
    for i,(x,z,w,h,l) in enumerate([(-4.41,0,2.02,10.31,3.26),(-1.33,-2.54,2.33,12,2.92),(2.41,-2,1.96,9.03,-2.5),(4.28,1,1.77,6.6,-2.13),(-1,1.54,2.93,3.71,1.12)]):
        R=cut(x,z,w,w*.89,[(-1,1.17),(.19*h,1.09,-.16*l),(.44*h,.88,-.35*l),(.48*h,.79,-.36*l),
              (.69*h,.72,-.26*l),(.87*h,.65,l*.24),(.97*h,.48,l*.67),(h,.26,l)],
              [0,1,5,2,1,2,3],9,.8,0,.24,.078,(4,[0,3,5,7],.68),[1,2,2],5)
        if far:
            p=R[-2,0]
            surface([[p+Y*.44,p-X*.45,p+Z*.43],[p+Y*.44,p+Z*.43,p+X*.45],
                     [p+Y*.44,p+X*.45,p-X*.45],[p+Z*.43,p-X*.45,p+X*.45]],C(6),'paint',.5)
            continue
        hull(R[[0,3,5,7]][:,::2])
        for j in (0,3,6):
            line(R,[j,(j+1)%9,(j+2)%9,(j+2)%9,(j+3)%9,(j+4)%9,(j+4)%9,(j+5)%9],.39,4,n=5)
            moss(R[5,j:j+1],.67,lit=True)
        moss(R[-1,1:5],.38,lit=True)
def shell():
    gem=country=='glimmer'
    # Open to +Z. Five lobes spring from a crescent, with a broad hollow between.
    for i in range(5):
        
        a=pi*1.5+(i-2)*(1.01 if not gem else .91)
        h=([6.52,11.1,13,9.44,4.64] if not gem else [11.4,15,11.2,13.8,7.26])[i]
        R=[]
        for j,(t,s) in enumerate([(-1,4.85),(.22,5.72),(.44,5.91),(.51,5.93),(.71,5.71),(.87,5.15),(1,4.25)]):
            y=h*t if t>0 else -1
            if gem:s=4.67+(s-4.8)*1.47
            w=3 if gem else 3.43
            q=shape(8,.58,.39)
            q[:,1]=(q[:,0]*.71*(-1)**i+q[:,2]*.79)*max(t,0)
            R.append(q*V(w*(.74 if j==6 else 1),1,2.21 if j<5 else 1.8)@rot(0,90-math.degrees(a)).T+unit(a,s,y))
        R=np.array(R)
        if far:
            R[:,[0,2,4,6]]=R[:,[0,2,4,6]]*.88+R[:,[1,3,5,7]]*.12
            skin(R[[0,3,6]][:,[0,2,4,6]],[(1,2),2],4 if not gem else 3)
        else:
            skin(R,[1,2,1,2,1,3],4)
            hull(R[[0,3,6]])
        if not gem and far:
            for j in (0,4):
                # Follow an actual edge of each decimated shell, including the dogleg.
                for l,h in [(0,3),(3,6),(3,3)]:
                    k=(j+2)%8
                    p,q=R[l,j],R[h,j] if l!=h else R[h,k]
                    v=R[h,k] if l!=h else R[0,k]
                    N=norm(np.cross(q-p,v-p))*.039
                    x=norm(v-(p+q)/2)*.267
                    surface([[p+N,q+N,p+N+x],[p+N+x,q+N,q+N+x]],C(6),'paint',.8)
        if gem:
            for k in range(7 if not far else 1):
                p=R[[2,3,1,4,2,5,1][k],[5,6,6,5,7,6,5][k]]
                l=2.36+1.27*cos(8*k+i) if not far else 3.53
                if far:p=R[2,6]
                else:p=p+unit(a)*.32-Y*.22
                shard(p,(-unit(a)*.79+Y*(1.28-.1*k)+X*.32*sin(k*7))*l,1.39 if far else .77 if k<3 else .53,3,6 if k%3 else 5,.7,3 if far else 5)
                if far and i==2:
                    shard(R[1,6],V(.16,2.94,1.84),1.12,3,6,.7,3)
                if not far and k<3:
                    shard(p+X*.43,(-unit(a)*.36+Y*.98+X*.24)*l,.38,2,5,.7)
        elif not far:
            for j in (1,3,5,7):
                line(R,[j,j,(j+1)%8,(j+1)%8,j,(j-1)%8,j],.148,6,.8)
            for j,p in enumerate(R[-1]):
                chip(p,V(.86,.48,.79),4 if j%3 else 5)
                chip(p+V(.36,.16,.17),V(.34,.37,.44),3)
    if not far:
        for i in range(5):
            a=i*.59+.4 if gem else [.32,.61,2.5,2.82,3.19][i]
            p=unit(a,5)
            cut(p[0],p[2],1.36,1.12,[(-1,1),(.64,1),(.85,.74)],[2,3],6)
def stairs():
    # Asymmetrical stairs at the last shore. A single vein travels over the risers.
    for i in range(12):
        h=i+1
        x=(i-5.5)*1.61
        z=sin(i*.49)*.92
        w=2.47+.31*cos(6.76*i)
        R=cut(x,z,.897,w,[(-1,1.07),(.49*h,1.03),(.56*h,.95),(.62*h,1),(h-.17,1),(h,.89)],
              [1,0,2,(1,3),4],8,.24,0,0,.014,(4,[0,5],pi/4),[(1,3)],4,phase=pi/8)
        if not far:
            if i%2:hull(prev[[0,5]],R[[0,5]])
            prev=R
            if i%3==2:ledge(x,z-w,.93,1.21,-1,h*.81,.17,0,3,.15)
            P=[R[-2,2],R[-1,2],R[-1,2]*.4+R[-1,5]*.6,R[-1,1]*.4+R[-1,6]*.6,R[-1,1]]
            P[2]=V(x-.53,h+.01,z+sin(i*4.32)*1.07)
            P[3]=V(x+.19,h+.01,z+.78*cos(i*5.17))
            if i:P=[end,V(x-.87,h-.23,end[2]),V(x-.69,h+.014,end[2])]+P[2:]
            P[-1]=V(x+.61,h+.01,z+sin(i*5.41)*.66)
            pipe(P,np.linspace(.112,.085,len(P)),6,5,mat='gold')
            end=V(x+.85,h+.01,P[-1][2] if i==11 else z+sin((i+1)*4.32)*1.07)
            pipe([P[-1],end],[.087,.109],6,5,mat='gold')
            if i%3!=0:
                ledge(x+.07,z+w*.89,.75,.57,-1,.45*h+.38,0,4,3,.06,None,.39)


def outcrop():
    k=country
    if size==1:
        plans={
          'slate':[(-1.38,0,.61,1.34,2.56,1.08),(-.36,-.18,.59,1.52,3.24,1.46),(.83,.37,.71,1.16,1.95,.86)],
          'kite':[(-1.39,0,.83,1.42,3,1.33),(.04,-.24,.66,1.17,2.44,1.15),(1.17,.28,.56,1,1.39,.73)],
          'basalt':[(-1.15,0,.87,.87,2.24,.13),(.17,-.49,1,1,3.33,.29),(1.27,.33,.93,.93,1.66,.11),(-.28,.85,.82,.82,1.09,0)],
          'titan':[(-.64,0,1.56,1.61,2.85,0),(1.33,.13,1.09,1.14,1.71,.04),(-1.48,1.21,.78,.82,.81,0)],
          'ice':[(-.67,-.21,1.38,1.24,2.96,.32),(1.1,.18,1.04,1.07,1.94,-.36),(-1.63,.69,.85,.76,1.53,.42)],
          'mire':[(-.86,-.12,1.13,1.42,2.86,.33),(1.16,-.1,1,1.21,2.2,-.4),(-.02,.88,1.14,.88,1.13,.13)],
          'glimmer':[(-.82,0,1.39,1.29,2.94,-.38),(1.26,.19,1,1.24,2.27,.39),(.12,.81,.84,.83,.84,-.04)],
          'last':[(-1.5,.1,.89,1.11,1.09,0),(0,0,.89,1.26,1.96,0),(1.42,-.24,.92,1.48,2.8,0)]}
        plan=plans.get(k,[(-.59,-.2,1.67,1.44,2.68,-.14),(1.21,.39,1.09,1.14,1.56,.19),(-1.63,.91,.81,.66,.84,-.21)])
    else:
        plan=[(-.26,-.19,.47,.43,.52,-.06),(.54,.04,.42,.34,.33,.04),(-.66,.36,.31,.24,.21,-.04)]
    for i,(x,z,w,d,h,l) in enumerate(plan):
        main=i==0;big=size==1
        if not big:
            if k in ('kite','slate','ice'):l=.21;w*=.76
            elif k in ('basalt','titan','last'):z+=.17*i;x-=.06*i
            elif k in ('mire','jade','rust','bonestone'):z*=-1;x*=-1
            else:z+=.12*sin(list(beds).index(k)+i*3.1)
            if k=='kite':w*=.82;l=.28
            if k=='basalt':w*=.89;d*=.84
            if k=='last':h*=1-.16*i
        n=9 if big else 6
        square={'slate':.33,'honey':.43,'titan':.27,'last':.29,'ice':.69,'fey':.93,'jade':.9}.get(k,.71)
        rough=.088
        angle=[-9,17,-27,6][i]
        phase=.24
        profile=[(-1,1.12),(.16,1.03),(.44,1),(.53,.94),(.84,.86),(1,.59)]
        col=[1,(1,2),3,2,3];top=4
        if k=='mesa':
            profile=[(-1,1),(.13,.86),(.34,.67),(.49,.76),(.57,.9),(.76,1),(.86,.94),(1,.71)]
            col=[1,2,3,1,2,5,3]
        if k in ('fey','jade','bonestone'):
            profile=[(-1,.89),(.18,1),(.53,1),(.81,.84),(1,.56)]
            col=[1,2,3,3];rough=.051
        if k in ('slate','kite'):col=[1,2,6 if k=='slate' else 4,2,4]
        if k in ('titan','honey','last','basalt'):
            profile=[(-1,1.04),(.52,1),(.57,.97),(.91,.99),(1,.86)]
            col=[1,1,2,3];rough=.025;phase=pi/8;n=8 if big else 6
            if k=='basalt':square=1;phase=pi/6;angle=0;n=6
        if k in ('chalk','ice','titan'):col[-1]=top=5
        if k=='chalk':col[1:4]=[2,4,3]
        if k=='ice':col[1:4]=[2,3,4]
        if k=='last':top=3
        if k=='slag':col[-1]=4
        if k=='mire':top=5
        if k=='rust':col[2]=4
        if k=='glimmer':top=3
        if k=='fey' and main and big:h=1.49
        if far:profile[-1]=(1,.87 if not big else .83)
        if k=='bonestone' and big and main:
            R=eye(x,1.13,z,1.84,1.82,1.22,.38,14,4,.25,.19)
            if not far:
                b.colbox((x,.89,z),(2.85,3.24,2.09))
            continue
        if not big and i==2:profile=[profile[0]]+profile[-2:];col=[2,col[-1]]
        prof=[(-1,s) if t<0 else (t*h,s,l*t) for t,s in profile]
        lod=(4 if main else 3,[0,len(profile)-1],.65 if main else .24)
        lc=[(1,3 if k!='ice' else 4)]
        if big:
            if main and len(plan)==3 and k!='fey':
                lod=(6,[0,len(profile)//2,len(profile)-1])
                lc=[(1,2),3 if k in ('chalk','ice') else (2,3)]
            else:lod=(4,[0,len(profile)-1],pi/4)
        if big and k=='bonestone':lod=(3,[0,len(profile)-1],.28)
        if big and k=='glimmer' and main:lod=(4,[0,2,5],.67)
        R=cut(x,z,w,d,prof,col,n,square,angle,(-.1 if k!='last' else 0)*h,rough,lod,lc,top,.34 if k in ('fey','jade','bonestone') else .12,phase=phase)
        if far:
            if k=='glimmer' and main and big:shard(R[-2,1],V(.35,.91,.36),.39,3,6,.7,3)
            if k=='slate' and main and big:
                right,left=R[1,:2]+Z*.041
                t=V(.03,.1,.048)
                surface([[right,right+t,left],[left,right+t,left+t]],C(6))
            if k=='fey' and main and big:chip(V(-.57,2,-.21),V(1.32,1,.92),3,n=4)
            continue
        if big and i<2:hull(R[[0,-2,-1]])
        if i>=2 or (i and not big):continue
        if k in ('jade','last','slag','slate','kite'):
            for j in ([1,3,6] if big and k!='last' else [1]):
                line(R[1:],[j if u!=2 else j+1 for u in range(len(R)-1)],w*.038 if big else .024,
                     5 if k=='slate' else 4 if k=='kite' else 6,.8 if k=='slag' else 0,
                     'gold' if k in ('jade','last') else 'paint')
        if k=='mire':
            for j in ([0,4] if big else [0]):
                line(R,[j,j+1,j+2,j+2,j+3,j+4],w*.16,4,n=5 if big else 3)
            moss(R[-1,1:4 if big else 2],w*.29,lit=True)
        if k=='honey':ivy(R[-1:0:-1,1],.1*w)
        if k in ('ice','glimmer'):
            for j in range(4 if big else 2):
                p=R[-2,j]
                shard(p,(V(.12,-.69,.18) if k=='ice' else V(.31*cos(j*4),.79,.36))*w*(.53+.43*sin(j*5+1)),.133*w,3,6,.7 if k=='glimmer' else 0,4)
        if k=='rust':
            for j in range(3 if big else 1):compass(R[-1,j],w*.19)
        if k in ('slag','titan','chalk') and big:
            for p in R[-1,:6]:chip(p,V(.23,.14,.2)*w,5 if k!='slag' else 4)
        if k=='fey' and main:
            if big:
                ledge(-.61,-.21,1.31,1.1,1.31,2.41,.06,-11,3,-.13,None,.83)
                ledge(-.76,-.21,.81,.77,2.31,2.94,-.12,21,4,.08,None,.92)
                spiral(R[2,2],.47,1)
            moss(R[-1,1:4 if big else 2],.24*w,True)

families=[arch,blades,arch,wave,mesa,bone,arch,titan,iron,gate,claw,shell,shell,gate,blades,stairs]

def build(k,s):
    global country,size,b,far,pal,layer
    country=k;size=s
    height,scheme=beds[k]
    pal=list(map(hexc,scheme.split()))
    layer='marble' if k in ('jade','ice','last','mire','slag','glimmer','fey') else 'paint' if k in ('rust','slate','basalt') else 'snow'
    b=B(113)
    def draw():
        if size:outcrop()
        else:families[list(beds).index(k)]()
    far=False;draw()
    far=True
    with b.far():draw()
    name='st_'+k+'_'+'abc'[s]
    def P(m):return np.concatenate([item['p'] for item in m['s']])
    p=P(b.k);f=P(b.farv)
    lo,hi=p.min((0,1)),p.max((0,1))
    h=height if not s else 2.93 if s==1 else .54
    center=(lo+hi)*V(.5,0,.5)
    factor=V(1,h/hi[1],1)
    for a in [d['p'] for m in (b.k,b.farv) for d in m['s']]+b.col:
        a-=center
        a[:,:,1]*=np.where(a[:,:,1]<0,1,factor[1])
    # Fit the hand-drawn proxy to the visible extent of its full resolution counterpart.
    p=P(b.k);f=P(b.farv)
    stretch=np.ptp(p,axis=(0,1))/np.ptp(f,axis=(0,1))
    stretch[1]=h/f[:,:,1].max()
    offset=(p.min((0,1))-f.min((0,1))*stretch)*V(1,0,1)
    for d in b.farv['s']:
        q=d['p']
        q[:]=np.where((q<0)&(Y==1),q,q*stretch+offset)
    for a in b.col:
        a[:]=a*.998+a.mean((0,1))*.002
    for m in (b.k,b.farv):
        for d in m['s']:
            d['n']=norm(d['n']/(factor if m is b.k else factor*stretch))
    for m in (b.k,b.farv):
        low=P(m)[:,:,1].min()
        if low<-1:
            for d in m['s']:
                y=d['p'][:,:,1]
                y[y<0]/=-low
    p=P(b.k);f=P(b.farv)
    w,h0,d=np.ptp(p,axis=(0,1))
    ok=len(p)<=[2600,700,260][s] and len(f)<=[150,50,24][s] and len(b.col)<=[6,2,0][s]
    print(name,len(p),len(f),len(b.col),np.round([w,h,d],2),'OK' if ok else 'OVER',flush=True)
    if 'study' not in args:
        assert ok and np.isfinite(p).all() and np.isfinite(f).all()
        assert all(abs(a[:,:,1].min()+1)<1e-5 and abs(a[:,:,1].max()-h)<1e-5 for a in (p,f))
        b.save(name,h*.14,16,ground=False)
    return b,f'| {name} | {w:.2f} x {h:.2f} x {d:.2f} | {len(p)} / {len(f)} | {len(b.col)} |'



def study(models):
    from PIL import Image, ImageDraw
    for s in range(3):
        if s and 'main' in args:continue
        width=344 if not s else 265
        for view,angle,tilt in [('front',.24,.115),('back',3.87,.39),('far',.24,.115),('side',1.48,.16)]:
            if s and view not in ('front','far'):continue
            cols=4
            sheet=Image.new('RGB',(width*cols,width*((len(models)+3)//4)),(26,33,50))
            for i,(k,M) in enumerate(models.items()):
                m=M[s]
                ds=(m.farv if view=='far' else m.k)['s']
                p,n,c,u=[np.concatenate([d[x] for d in ds]) for x in ('p','n','c','u2')]
                a=angle
                t=tilt if not s else .32 if s==1 else .58
                cam=V(sin(a)*cos(t),sin(t),cos(a)*cos(t))
                ex=V(cos(a),0,-sin(a))
                basis=np.stack([ex,np.cross(ex,cam),cam]).T
                ref=np.concatenate([d['p'] for d in m.k['s']])
                ref[:,:,1]=np.maximum(0,ref[:,:,1])
                ref=ref@basis
                lo=ref.min((0,1));hi=ref.max((0,1))
                scale=width*.89/(hi-lo)[:2].max()
                q=(p@basis-(hi+lo)*.5)*scale+width*.5
                sun=norm(cam*.45-ex*.83+Y*.84)
                light=np.clip(n@sun,0,1)
                col=c[:,:,:3]*(.39+light[:,:,None]*1.01+u[:,:,1:]*1.35)
                colors=(np.clip(col.mean(1),0,1)**.455*255).astype('uint8')
                frame=np.full((width,width,3),[159,185,198],'uint8')
                zbuf=np.full((width,width),-1e5)
                for j in np.flatnonzero((n.mean(1)@cam>0)&(p[:,:,1].max(1)>0)):
                    tri=q[j]
                    (x,y),(x1,y1)=[r[:2] for r in [np.maximum(tri.min(0).astype(int),0),np.minimum(tri.max(0).astype(int)+1,width)]]
                    if x1<=x or y1<=y:continue
                    A,B,D=tri
                    B=B-A;D=D-A
                    det=B[0]*D[1]-D[0]*B[1]
                    if abs(det)<.0001:continue
                    dx=np.arange(x,x1)-A[0];dy=np.arange(y,y1)[:,None]-A[1]
                    v=(dx*D[1]-dy*D[0])/det;w=(dy*B[0]-dx*B[1])/det
                    z=A[2]+v*B[2]+w*D[2]
                    old=zbuf[y:y1,x:x1]
                    h=p[j,:,1]
                    on=(v>=-1e-6)&(w>=-1e-6)&(v+w<=1.000001)&(z>old)&(h[0]+(h[1]-h[0])*v+(h[2]-h[0])*w>=0)
                    frame[y:y1,x:x1][on]=colors[j]
                    old[on]=z[on]
                im=Image.fromarray(frame)
                ImageDraw.Draw(im).text((9,8),k,fill=(27,47,65))
                sheet.paste(im,(width*(i%cols),width*(i//cols)))
            sheet.save(OUT/(str(s)+view+'.png'))


def fossil_lod():
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    border=[(-11.4,-1),(9.89,-1),(9.69,5.8),(8.1,10.3),(5.98,10.94),(4.64,10.08),(2.51,13),(.02,12.9),(-3.66,11.94),(-5.82,10.65),(-8.55,8.28),(-11.44,5.67)]
    loops=[border]
    for x,y,w,h,n in [(-8,3.51,1.96,2.59,4),(-3.47,5.4,1.95,3.43,5),(1.48,3.09,1.96,2.54,4),(6.39,4.69,2.08,3.55,4),(1.32,9.67,1.74,1.79,4)]:
        loops.append([(x+w*cos(a),y+h*sin(a)) for a in [-i*tau/n+.71 for i in range(n)]])
    q=np.array([p for loop in loops for p in loop])
    tris=tessellate_polygon([[Vector(p) for p in loop] for loop in loops])
    for s in (-1,1):
        P=np.column_stack([q,s*(1.99+.22*np.cos(.61*q[:,0]))])[tris]
        c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,2]*s<0
        P[c]=P[c,::-1]
        surface(P,C(3))
    for i,loop in enumerate(loops):
        skin([[V(x,y,s*(1.99+.22*cos(.61*x))) for x,y in loop] for s in [-1,1]],[1 if i else 3],False,False,flip=True)


def check_gate(m):
    # Clip each triangle against the sides of a six metre tall passage.
    for label,P in [('near',np.concatenate([d['p'] for d in m.k['s']])),('far',np.concatenate([d['p'] for d in m.farv['s']])),('collision',np.concatenate(m.col))]:
        def test(y):
            edges=P[np.logical_and(P[:,:,1].min(1)<=y,P[:,:,1].max(1)>=y)]
            A=edges.reshape(-1,3)
            B=np.roll(edges,1,1).reshape(-1,3)
            t=(y-A[:,1])/(B[:,1]-A[:,1]+1e-10)
            x=A[:,0]+t*(B[:,0]-A[:,0])
            return min(abs(x[(t>=0)&(t<=1)]),default=50)
        clear=min((test(y),y) for y in np.linspace(.0001,6,121))
        print('passage',country,label,round(clear[0]*2,2),'at',round(clear[1],2))
        assert clear[0]>=2.5

def plates(selected):
    """Photograph the actual GLBs. All camera distances measured on the ground."""
    import bpy, mathutils, runpy
    from PIL import Image,ImageDraw,ImageFont
    sys.argv=['preview.py','--']
    cfg=runpy.run_path(str(H/'preview.py'))
    S=cfg['S']
    S.render.threads_mode='AUTO'
    S.cycles.samples=3
    S.cycles.max_bounces=0
    S.cycles.use_denoising=True
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB'
    S.view_settings.look='AgX - Medium High Contrast'
    S.view_settings.exposure=.06
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    def add(data):
        o=bpy.data.objects.new('stage',data)
        S.collection.objects.link(o)
        return o
    cam=add(bpy.data.cameras.new('portrait'))
    S.camera=cam
    cam.data.sensor_fit='HORIZONTAL'
    sun=add(bpy.data.lights.new('key','SUN'))
    sun.data.energy=4.6
    sun.data.angle=.085
    sun.data.color=(1,.843,.668)
    sun.rotation_euler=(.91,0,-.87)
    bpy.ops.mesh.primitive_plane_add(size=1000)
    ground=bpy.context.object
    m=bpy.data.materials.new('soil')
    m.use_nodes=True
    ground.data.materials.append(m)
    bs=m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=(.134,.16,.145,1)
    bs.inputs['Roughness'].default_value=.95
    S.world.use_nodes=True
    nt=S.world.node_tree
    bg=nt.nodes['Background']
    bg.inputs[1].default_value=.73
    sky=nt.nodes.new('ShaderNodeTexCoord')
    xyz=nt.nodes.new('ShaderNodeSeparateXYZ')
    rampnode=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(sky.outputs['Generated'],xyz.inputs[0])
    nt.links.new(xyz.outputs['Z'],rampnode.inputs[0])
    nt.links.new(rampnode.outputs[0],bg.inputs[0])
    r=rampnode.color_ramp
    r.elements[0].color=(.78,.91,1,1)
    r.elements[1].position=.74
    r.elements[1].color=(.084,.22,.54,1)
    r.elements.new(.23).color=(.32,.56,.86,1)
    def surface(mat):
        # Use the kit's baked shade as soft indirect illumination under the crowns.
        n=mat.node_tree
        b=n.nodes['Principled BSDF']
        col=b.inputs['Base Color'].links[0].from_socket
        glow=b.inputs['Emission Strength'].links[0].from_socket
        ambient=n.nodes.new('ShaderNodeMath')
        ambient.operation='ADD'
        n.links.new(glow,ambient.inputs[0])
        ambient.inputs[1].default_value=.21
        n.links.new(ambient.outputs[0],b.inputs['Emission Strength'])
        n.links.new(col,b.inputs['Emission Color'])
        return mat
    # A 1.8 m traveller for scale. Never exported with the stones.
    person=add(None)
    def segment(a,d,ra,rd,color):
        a,d=np.array(a),np.array(d)
        bpy.ops.mesh.primitive_cone_add(vertices=9,radius1=ra,radius2=rd,depth=np.linalg.norm(d-a),location=(a+d)/2)
        o=bpy.context.object
        o.rotation_euler=mathutils.Vector(d-a).to_track_quat('Z','Y').to_euler()
        m=bpy.data.materials.new('traveller')
        m.use_nodes=True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*hexc(color),1)
        o.data.materials.append(m)
        o.parent=person
    for f in [-1,1]:
        segment((.15*f,.07*f,.02),(.11*f,0,.89),.066,.098,'252134')
        segment((.15*f,.07*f,.07),(.15*f,.07*f+.13,.078),.078,.067,'251c24')
        segment((.31*f,.13,.92),(.19*f,0,1.39),.057,.097,'4d2b2e')
    segment((0,0,.77),(0,0,1.4),.226,.208,'402233')
    segment((0,-.084,.7),(0,0,1.46),.32,.17,'c34423')
    segment((0,0,1.35),(0,0,1.5),.275,.14,'ffb537')
    segment((0,0,1.48),(0,0,1.71),.114,.148,'4a2829')
    segment((0,0,1.71),(0,0,1.8),.147,.073,'4a2829')
    segment((.335,.13,.0),(.335,.14,1.69),.019,.026,'553623')
    segment((.335,.14,1.68),(.335,.14,1.77),.055,.017,'f4a644')
    def font(s,bold=False):
        try:return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',s)
        except OSError:return ImageFont.load_default(size=s)
    for path in [OUT/'frames']:path.mkdir(exist_ok=True)
    
    for country in selected:
        stem='st_'+country
        folder=H.parent/'pictures'
        allobjs=[]
        def load(suffix):
            bpy.ops.import_scene.gltf(filepath=str(H.parent/'game'/'models'/(stem+suffix+'.glb')))
            obs={o.name.split('.')[0]:o for o in bpy.context.selected_objects}
            for key,o in obs.items():
                allobjs.append(o)
                o.hide_render=True
                if key not in ('mesh','far'): continue
                cfg['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
                o.material_slots[0].material=surface(cfg['material']('s'))
            return obs
        A,B0,D=[load('_'+s) for s in 'abc']
        for part in ('mesh','far'):
            B0[part].location=(-1.08,.11,0)
            D[part].location=(2.69,-.79,0)
        bpy.context.view_layer.update()
        def points(o):
            return np.array([tuple(o.matrix_world@p.co) for p in o.data.vertices])
        def shoot(group,dist,w,h,az,low=False):
            label=('a' if len(group)==1 else 'bc')+'_'+str(dist)+'m'+('_far' if low else '')
            path=OUT/'frames'/(stem+'_'+label+'.png')
            if path.exists() and ('resume' in args or ('refresh' in args and stem+'_'+label not in args)):
                return Image.open(path).convert('RGB')
            visible=[d['far' if low else 'mesh'] for d in group]
            for o in allobjs:o.hide_render=o not in visible
            P=np.concatenate([points(o['mesh']) for o in group])
            P[:,2]=np.maximum(0,P[:,2])
            P=P[P[:,2]>=0]
            C=np.array([dist*sin(az),-dist*cos(az),1.68])
            if len(group)==1:
                pos=[0,-.43,0] if country in ['ice','honey','fey','jade','chalk'] else [-.82,-min(5.89,.39-P[:,1].min()),0]
                if country in ('slag','glimmer'):pos=[0,-1.46,0]
                if country=='bonestone':pos=[1.32,-2.61,0]
                if country=='titan':pos=[1.03,-5.41,0]
                if country=='last':pos=[-1.4,-4.46,0]
                if country=='mesa':pos=[-1.71,-6.27,0]
            else:pos=[1.43,-1.27,0]
            person.location=pos
            person.rotation_euler[2]=-.41
            P=np.vstack([P,pos,np.array(pos)+Z*1.8])
            Q=P-C
            dep=Q@V(-sin(az),cos(az),0)
            right=Q@V(cos(az),sin(az),0)
            slope=np.arctan2(Q[:,2],dep)
            pitch=(slope.max()+slope.min())*.5
            cam.location=C
            cam.rotation_euler=(pi*.5+pitch,0,az)
            denom=np.maximum(.09,dep*cos(pitch)+Q[:,2]*sin(pitch))
            xx=right/denom
            yy=(Q[:,2]*cos(pitch)-dep*sin(pitch))/denom
            zoom=.89*36/max(np.ptp(xx),np.ptp(yy)*w/h)
            close=dist==8 and len(group)==1
            cam.data.lens=max(16,zoom) if close else zoom
            if close and country=='last':
                cam.rotation_euler=(pi*.5+.27,0,az)
            if close and country=='mesa':
                cam.rotation_euler=(pi*.5+.06,0,az)
                cam.data.lens=12.5
            cam.data.shift_x=0 if close else (xx.min()+xx.max())*.5*cam.data.lens/36
            S.render.resolution_x=w;S.render.resolution_y=h
            S.render.resolution_percentage=100
            S.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            return Image.open(path).convert('RGB')
        a={'rust':.59,'last':-.51,'glimmer':.14,'slag':-.16,'honey':.23,'bonestone':.17,'mire':-.32,'jade':.28}.get(country,.36)
        board=Image.new('RGB',(1600,964),'#101d28')
        draw=ImageDraw.Draw(board)
        def tile(im,x,y,label):
            board.paste(im,(x,y))
            draw.rectangle((x,y,x+len(label)*8+26,y+28),fill='#192934')
            draw.text((x+10,y+4),label,font=font(14,True),fill='#ebede5')
        num=list(beds).index(country)+1
        draw.text((18,9),f'{num:02d}    /    {country.upper()}',font=font(32,True),fill='#f0e6cf')
        draw.text((1580,31),f'{beds[country][0]} m    /    FORMATION               2.93 m    /    COVER               0.54 m    /    SCATTER             +     TRAVELLER   1.80 m',font=font(16,True),fill='#b9d9dd',anchor='rm')
        tile(shoot([A],25,720,584,a),0,62,'A    25 m')
        tile(shoot([A],8,510,584,-.19 if country not in ('slag','glimmer') else .044),726,62,'A    8 m')
        for j in range(2):
            tile(shoot([A],90,358,289,a,j),1242,62+j*295,'A    90 m    /    '+['NEAR','FAR'][j])
        for j,dist in enumerate([8,25,90,90]):
            tile(shoot([B0,D],dist,395,268,[.24,-.32,.14,.14][j],j==3),401*j,652,'B + C    '+str(dist)+' m'+('    /    '+['NEAR','FAR'][j-2] if j>1 else ''))
        draw.text((17,932),'STONE    /    '+stem+'      +      1.68 m eye height      /      matched lenses at 90 m',font=font(15),fill='#c6dad9')
        board.save(OUT/(stem+'_plate.png'))
        print('Finished',stem,flush=True)
        for o in allobjs:bpy.data.objects.remove(o,do_unlink=True)



def survey():
    from PIL import Image,ImageDraw,ImageFont
    def face(n,bold=True):
        try:return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib' if bold else 'segoeui')+'.ttf',n)
        except OSError:return ImageFont.load_default(size=n)
    W,H=488,396
    board=Image.new('RGB',(4*(W+10)+22,4*(H+52)+118),'#101d28')
    draw=ImageDraw.Draw(board)
    draw.text((20,13),'STONES    /    FIELD SURVEY',font=face(44),fill='#f1ebd7')
    draw.text((1992,52),'16 LANDMARKS      /      25 m      /      1.8 m TRAVELLER',anchor='rm',font=face(21),fill='#b4d3d8')
    for i,(k,(h,_)) in enumerate(beds.items()):
        x=16+i%4*(W+10);y=98+i//4*(H+52)
        im=Image.open(OUT/'frames'/('st_'+k+'_a_25m.png')).convert('RGB')
        board.paste(im.resize((W,H),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+3,y+H+5),f'{i+1:02}     {k.upper()}',font=face(21),fill='#f1ebd7')
        draw.text((x+W-4,y+H+20),str(h)+' m',font=face(21),anchor='rm',fill='#b4d3d8')
    board.save(OUT/'Survey.png')


def verify():
    import struct,json
    for k in beds:
        for i,suffix in enumerate('abc'):
            name='st_'+k+'_'+suffix
            data=(H.parent/'game/models'/(name+'.glb')).read_bytes()
            L=struct.unpack_from('<I',data,12)[0]
            doc=json.loads(data[20:20+L])
            def acc(index):
                a=doc['accessors'][index]
                v=doc['bufferViews'][a['bufferView']]
                dtype={5126:'<f4',5125:'<u4',5121:'u1'}[a['componentType']]
                return np.frombuffer(data[28+L+v['byteOffset']:][:v['byteLength']],dtype).reshape(a['count'],-1)
            assert [o['name'] for o in doc['nodes']]==(['mesh','far'] if i==2 else ['mesh','far','col'])
            for obj in doc['nodes']:
                m=doc['meshes'][obj['mesh']]['primitives'][0]
                attr=m['attributes']
                tri=acc(m['indices']).reshape(-1,3)
                q=acc(attr['POSITION'])[tri]
                assert np.isfinite(q).all()
                near=obj['name']=='mesh'
                if obj['name']!='col':
                    assert len(q)<=((2600,700,260) if near else (150,50,24))[i]
                    assert abs(q[:,:,1].min()+1)<.001
                    assert abs(q[:,:,1].max()-(beds[k][0],2.93,.54)[i])<.001
                    n=acc(attr['NORMAL'])
                    assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.002),name
                    intensity=acc(attr['TEXCOORD_1'])[:,1]
                    assert np.all(np.isclose(intensity,0)|np.isclose(intensity,{'glimmer':.7,'mire':.5,'slag':.8}.get(k,0)))
                if not i and k in ('chalk','ice','honey','jade','fey'):
                    # Exact separating-axis test against an infinite Z passage.
                    points=q[:,:,:2]-[0,3]
                    edge=np.roll(points,1,axis=1)-points
                    axes=np.concatenate((np.tile(np.eye(2),(len(q),1,1)),edge[:,:,::-1]*[1,-1]),axis=1)
                    project=points@axes.transpose(0,2,1)
                    limit=abs(axes)@[2.5,3]
                    separated=((project.min(1)>=limit)|(project.max(1)<=-limit))&(np.linalg.norm(axes,axis=2)>1e-8)
                    assert separated.any(1).all(),(name,obj['name'])
    print('Verified 48 saved models including five clear 5 x 6 m passageways.',flush=True)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    selected=[k for k in beds if k in args] or list(beds)
    if 'survey' in args:
        survey()
        verify()
    elif 'plates' in args:
        plates(selected)
    else:
        models={};rows=[]
        for k in selected:
            models[k]=[]
            for s in range(3):
                m,row=build(k,s)
                if s==0 and k in ['jade','fey','chalk','honey','ice']:check_gate(m)
                models[k].append(m);rows.append(row)
        if 'study' in args:study(models)
        elif len(selected)==16:(OUT/'stats.txt').write_text('\n'.join(rows))
