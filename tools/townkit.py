"""Village landmarks. Run in background Blender, optionally -- down north ..."""
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B, np, norm
from math import pi, sin, cos, atan2, degrees
W='planks'; P='paint'; M='brushed'; F='fabric'; G='gold'; S='flagstone'
oak='e6af78'; dark='935944'; iron='384054'; gold='ffc465'; bone='fff0c6'
red='e34737'; sea='279c99'; fire='ff9a36'; ice='54ecff'
sides=(-1,1)
def both(b):
    for a in (0,180):
        with b.at(r=(0,a,0)): yield a
def mirror(b):
    for i in sides:
        with b.at(k=(i,1,1)): yield i
class Town(B):
    def block(b,x,y,z,w,h,d,t,l=W,v=0,k=1,e=0):
        b.box((x,y,z),(w,h,d),l,t,0 if b.lod else v,emit=e,taper=k)
    def beam(b,a,c,w,d,t=oak,l=W,z=0,v=0):
        x,y=a; X,Y=c
        with b.at(((x+X)/2,(y+Y)/2,z),(0,0,degrees(atan2(Y-y,X-x)))):
            b.block(0,0,0,math.hypot(X-x,Y-y)+.012,w,d,t,l,v)
    def rod(b,a,c,r,t,l=W,n=6,end=None,e=0,cap=True):
        b.cyl(a,c,r,end,l,t,4 if b.lod else n,False,emit=e,cap=cap)
    def pipe(b,pts,t,l=W,n=7,e=0):
        b.loft([(p[:3],p[3],p[3] if len(p)==4 else p[4]) for p in pts],l,t,4 if b.lod else n,False,emit=e)
    def turn(b,p,profile,t,l=M,n=10,e=0,cap=True,phase=0):
        # traced bottom to top up the outside, then down the inside for hollow vessels
        n=min(n,6 if n<=12 else 10) if b.lod else n
        V=[(p[0]+r*cos(a),p[1]+y,p[2]+r*sin(a)) for r,y in profile for a in (np.arange(n)*2*pi/n+phase)]
        fs=[(i+k,i+n+k,i+n+(k+1)%n,i+(k+1)%n) for i in range(0,len(V)-n,n) for k in range(n)]
        if cap: fs.extend([tuple(range(n)),tuple(range(len(V)-1,len(V)-n-1,-1))])
        b.poly(V,fs,l,t,orient=False,emit=e)
    def disk(b,x,y,z,r,d,t,l=M,n=12,e=0):
        with b.at((x,y,z),(90,0,0)):
            b.turn((0,0,0),[(r,-d/2),(r,d/2)],t,l,n,e)
    def ring(b,x,y,z,r,w,d,t,l=M,n=16,e=0):
        with b.at((x,y,z),(90,0,0)):
            b.turn((0,0,0),[(r-w,-d/2),(r,-d/2),(r,d/2),(r-w,d/2),(r-w,-d/2)],t,l,n,e,False)
    def cut(b,Q,z,d,t,l=W,e=0):
        with b.at((0,0,z)): b.extr(Q,d,l,t,emit=e)
    def gem(b,x,y,z,w,h,d,t,l=G,e=0):
        b.cut([(x-w/2,y),(x,y+h/2),(x+w/2,y),(x,y-h/2)],z,d,t,l,e)
    def lamp(b,p,r,t=fire,mark=True,trim=gold):
        with b.at(p,k=r):
            b.turn((0,0,0),[(.66,-1.26),(1,-.78),(1,.74),(.66,1.26)],t,P,8,.93)
            if b.lod:return
            b.turn((0,0,0),[(1.2,1),(.58,1.64),(.18,1.84)],iron,M,6)
            b.turn((0,0,0),[(.42,-1.7),(.97,-1.13)],trim,M,6)
            b.turn((0,0,0),[(1.21,.91),(1.21,1.08)],trim,M,6,cap=False)
            if mark:b.mark('warm',(0,0,1.35))
    def collider(b,x,y,z,w,h,d):
        if not b.lod:b.colbox((x,y,z),(w,h,d))
    def skin(b,q,t,l=F,e=0):
        f=list(range(len(q)))
        # Keep opposite cloth normals on distinct vertices after glTF import.
        normal=norm(np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0])))
        b.poly(q,[f],l,t,orient=False,emit=e)
        b.poly(np.array(q)-.003*normal,[f[::-1]],l,t,orient=False,emit=e)
    def trim(b,pairs,z,d,w,t,l=M):
        for a,c in zip(pairs,pairs[1:]):b.beam(a,c,w,d,t,l,z)
    def patch(b,x,y,z,w,h,t,l=P,e=0):
        # Front-facing rectangle on a distant model.
        b.poly([(x+u*w/2,y+v*h/2,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,2,3)],l,t,orient=False,emit=e)
    def stud(b,x,y,z,r=.09,t=gold):
        b.disk(x,y,z,r,.09,t,G,6)
def verify_gate(name,b):
    # The minimum height inside a vertical strip is at a vertex or
    # where a triangle edge crosses one of the two sides of the strip.
    for key,parts in [('near',b.k),('detail',b.detv),('far',b.farv),('collision',None)]:
        tris=b.col if parts is None else [d['p'] for d in parts.get('s',[])]
        if not tris:continue
        a=np.concatenate(tris).reshape(-1,3,3)
        x=a[:,:,0].ravel();y=a[:,:,1].ravel()
        X=np.roll(a[:,:,0],1,1).ravel();Y=np.roll(a[:,:,1],1,1).ravel()
        in_road=[y[np.abs(x)<2.99999]]
        for u in (-2.99999,2.99999):
            m=((x<u)&(X>=u))|((x>=u)&(X<u))
            in_road.append(y[m]+(Y[m]-y[m])*(u-x[m])/(X[m]-x[m]))
        h=np.concatenate(in_road).min(initial=100)
        assert h>=5.49999,(name,key,h)

def finish(name,fn,ao,budget):
    b=Town(348);b.lod=False;fn(b)
    with b.far():
        b.lod=True;fn(b)
    counts=[sum(len(q['p']) for ds in o.values() for q in ds) for o in (b.k,b.detv,b.farv)]
    p=np.vstack([q['p'].reshape(-1,3) for o in (b.k,b.detv) for q in o.get('s',[])])
    print(name,counts,'bounds',p.min(0).round(3),p.max(0).round(3),'left',budget-sum(counts),flush=True)
    if name.startswith('gate_'):verify_gate(name,b)
    assert sum(counts)<=budget and counts[2]>0,(name,counts)
    assert len([k for k in b.anchor if k.startswith('warm')])<=4
    for o in (b.k,b.farv,b.detv):
        for q in o.get('s',[]):
            assert np.isfinite(q['p']).all() and np.isfinite(q['n']).all()
    b.save('tk_'+name,ao,22,ground=name not in ('cart_wheel','waystone_core'))

def roof(b,w,d,y,rise,th,t,l,trim,power=1.4,sag=.24,tip=.12):
    # Curved ridge, lifted hips. Ridge runs along x.
    n,m=(2,1) if b.lod else (6,3)
    for side in mirror_z(b):
        def p(i,j,h=0):
            x=2*i/n-1;u=j/m
            return (w*x,y+rise*(1-u)**power-sag*(1-x*x)+tip*x**4*u+h,d*u)
        for i in range(n):
            for j in range(m):
                V=[p(a,c,h) for h in (-th,0) for a,c in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
                f=[(0,1,2,3),(4,5,6,7)]
                if not i:f.append((0,3,7,4))
                if i==n-1:f.append((1,2,6,5))
                if j==m-1:f.append((2,3,7,6))
                b.poly(V,f,l,t)
        if not b.lod:
            b.pipe([(*p(i,m,-th*.9),th*.4) for i in range(n+1)],trim,W,4)
            for i in (0,n):b.pipe([(*p(i,j,-th*.82),th*.42) for j in range(m+1)],trim,W,4)
    if not b.lod:b.pipe([(*p(i,0),th*.56) for i in range(n+1)],trim,l,5)
def mirror_z(b):
    for i in sides:
        with b.at(k=(1,1,i)): yield i

def down(b):
    # The grain loft
    cream='ffe9bc'; hay='ffcf69'; tim='995138'
    b.collider(0,6.97,0,10.1,2.94,2.85)
    b.block(0,6.95,0,10,2.3,2.84,cream,'plaster',.09)
    b.block(0,5.8,0,10.65,.6,3.13,tim,W)
    for s in mirror(b):
        b.collider(4.12,2.8,0,2.24,5.6,3.38)
        b.block(4.12,.81,0,2.24,1.62,3.38,'c6b49c','cobble',.13,.87)
        b.block(4.12,3.58,0,1.72,4.02,2.8,cream,'plaster',.1)
        if b.lod:
            for f in mirror_z(b):
                b.patch(3,6.95,1.46,1.2,1.21,'ffb14c',P,.69)
                b.patch(4.12,3.05,1.58,.45,.81,'ffb14c',P,.94)
                for x in (3.32,4.92):
                    b.patch(x,3.21,1.43,.32,3.04,tim,W)
        b.cut([(3,5.55),(5.18,5.55),(5.18,4.45),(3.77,4.45)],0,2.94,tim)
        if b.lod:continue
        for y,h,w,d,t in ((.24,.48,2.24,3.54,'928780'),(1.64,.26,2.2,3.47,'e6cdae'),(4.67,.27,2.15,3.22,oak)):
            b.block(4.12,y,0,w,h,d,t,S if y<2 else W,.055 if y<.5 else 0)
        for x in (3.32,4.92):
            for f in sides:b.block(x,3.25,1.37*f,.32,3.06, .31,tim)
        for z in sides:
            b.beam((3.92,4.39),(3.08,5.67),.3,.36,tim,z=1.34*z)
            b.beam((4.56,4.29),(5.26,5.73),.24,.38,tim,z=1.34*z)
            b.block(4.12,3.84,1.89*z,.16,.18,.99,oak)
            b.rod((4.12,3.84,2.21*z),(4.12,3.42,2.21*z),.05,iron,M,5)
            b.lamp((4.12,3.05,2.21*z),.245,'ffaf40')
        with b.at((5.04,0,0),(0,90,0)):
            for q in mirror(b):
                b.beam((0,2.07),(1.42,4.58),.2,.18,tim)
                b.beam((0,6.21),(1.42,7.91),.21,.22,tim)
                b.block(1.31,7,0,.22,2.1,.22,tim)
    roof(b,5.94,2.4,8.23,2.52,.51,hay,'thatch','b97136',1.45,.29,.24)
    b.block(3.53,9.94,-.45,.87,3.92,.83,'bb5942','brick',0,.76)
    b.block(3.53,11.84,-.45,1.04,.35,1.06,'743f37','brick',.06)
    for s in mirror(b):
        with b.at((4.92,8.,0),(0,90,0)):
            b.cut([(-1.52,-.13),(0,2.36),(1.52,-.13)],0,.14,cream,'plaster')
            if not b.lod:
                b.block(0,1,0,.23,2.49,.31,tim)
                b.block(0,0,0,3.35,.26,.32,tim)
    for a in both(b):
        b.cut([(-1.59,7.77),(0,10.61),(1.59,7.77)],1.45,2.18,cream,'plaster')
        b.block(0,7.08,1.89,3.15,1.94,1.32,cream,'plaster')
        with b.at((0,0,1.53),(0,90,0)):roof(b,1.5,2,8.08,2.84,.36,hay,'thatch',tim,1.14,.08)
        b.disk(0,8.07,2.61,.87,.22,tim,W,12)
        b.disk(0,8.07,2.75,.65,.1,'ffb844',P,12,.76)
        if b.lod:continue
        b.block(0,6.16,1.51,10.34,.2,.31,oak)
        b.block(0,7.98,1.54,10.47,.24,.27,tim)
        b.gem(0,6.96,2.57,.49,.63,.14,sea,P)
        b.gem(0,6.96,2.68,.26,.38,.11,gold)
        b.block(0,6.19,2.45,3.59,.34,.54,tim)
        for i in range(4):
            with b.at((0,8.07,2.82),(0,0,45*i)):b.block(0,0,0,.083,1.36,.09,tim)
        b.stud(0,8.07,2.9,.22)
        for s in mirror(b):
            b.block(1.47,7.08,2.55,.23,2,.23,tim)
            b.beam((1.74,7.76),(0,10.54),.24,.2,tim,z=2.65)
            b.beam((.81,6.11),(1.41,6.88),.22,.19,tim,z=2.62)
            for x in (2,3.98,4.92):b.block(x,7.03,1.5,.2,1.97,.23,tim)
            b.beam((4,6.14),(4.93,7.93),.18,.17,tim,z=1.53)
            b.block(3,7.04,1.47,1.16,1.47,.29,tim)
            b.block(3,7.04,1.64,.91,1.15,.06,'ffb04c',P,e=.77)
            b.block(3,7.04,1.69,.087,1.2,.08,tim)
            b.block(3,7.19,1.69,1,.09,.07,tim)
            for x in (2.29,3.71):b.block(x,7,1.61,.33,1.27,.16,sea,P)
            b.block(3,6.26,1.99,1.83,.37,.68,'b96640',W,k=1.13)
            for j in range(5):
                b.rock((2.33+j*.33,6.48+.11*sin(j*4),2.04),(.31,.28,.3),'forest','6a9b34' if j%2==0 else 'ff5558',1)


jobs={}
def build():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name,(fn,ao,budget) in jobs.items():
        if not args or name in args:finish(name,fn,ao,budget)
jobs['gate_down']=(down,1.6,5000)

def north(b):
    snow='edfaff';pine='84513c'; blue='257e93'
    b.collider(0,6,0,10,.99,2.4)
    b.rod((0,11.26,-2.16),(0,11.26,2.16),.36,snow,'snow',8)
    b.block(0,5.86,0,10.8,.72,2.65,pine,W,.07)
    b.cut([(-4.98,6.18),(0,10.86),(4.98,6.18)],0,2.43,'bb7744')
    for i in mirror(b):
        b.collider(4.15,2.78,0,2.3,5.56,2.6)
        b.block(4.15,.77,0,2.3,1.54,2.93,'79889a','mossrock',.15,.83)
        b.turn((4.15,0,0),[(1.04,1.4),(.88,5.91)],pine,W,8,phase=pi/8)
        path=[(0,10.95),(2.78,7.97),(4.55,6.67),(6.21,6.12)]
        if b.lod:
            path=path[::2]+path[-1:]
            for f in mirror_z(b):
                b.disk(4.15,3.48,1.08,.88,.34,blue,P,6)
                b.gem(4.15,3.48,1.27,.98,1.14,.12,gold,M)
                if i>0:b.gem(0,8.08,1.36,1.7,2.36,.12,'ff992b',P,.85)
        else:
            for f in mirror_z(b):
                b.block(4.15,5.39,1.84,.18,.18,1.37,pine)
                b.rod((4.15,5.37,2.38),(4.15,4.91,2.38),.047,iron,M,5)
                b.lamp((4.15,4.565,2.38),.215,'ff9243')
        for j,(a,c) in enumerate(zip(path,path[1:])):
            b.beam(a,c,.79,4.28,pine)
            b.beam((a[0],a[1]+.45),(c[0],c[1]+.45),.62,4.19,snow,'snow',v=.12)
        if not b.lod:
            for z in sides:
                b.rod((4.15,1.1,z*1.04),(4.15,6.08,z*1.04),.4,oak,W,8)
                b.beam((3.17,4.93),(4.25,3.32),.25,.35,pine,z=z*1.15)
            for y in (1.52,2,4.93,5.38):
                b.block(4.15,y,0,2.14,.28,2.97,iron if y in (2,4.93) else blue,M)
            with b.at((5.03,0,0),(0,90,0)):
                b.gem(0,3.49,0,1.29,2.42,.23,blue,P)
                b.gem(0,3.49,.16,.91,1.88,.13,bone,'marble')
                b.gem(0,3.49,.28,.54,1.33,.16,pine)
                for j in sides:b.block(j*.85,3.5,0,.24,3.04,.35,pine,W,.04)
            b.block(4.15,1.66,0,2.18,.15,3.03,gold,M)
            b.block(4.15,1.35,0,2.29,.18,3.03,snow,'snow',.04)
        for a in mirror_z(b):
            b.beam((-3.3,7.39),(1.14,12.11),.41,.34,pine,z=2.17)
            b.cut([(.62,11.49),(.73,12.38),(1.32,12.77),(1.94,12.38),(1.5,11.89)],2.17,.48,oak)
            b.cut([(1,12.41),(.29,13.29),(1.17,12.97),(1.41,12.49)],2.17,.32,bone,'marble')
            if b.lod:continue
            b.cut([(1.38,12.43),(2.41,12.28),(2.25,11.84),(1.41,11.9)],2.17,.47,oak)
            b.stud(1.36,12.39,2.44,.132,iron)
            b.cut([(1.95,12),(2.07,11.51),(2.22,11.97)],2.17,.27,bone,'marble')
            b.beam((-3.3,7.39),(.9,11.85),.106,.09,blue,P,2.36)
            b.trim(path[1:],2.17,.28,.39,blue,P)
            for j in range(5):
                x=4.68+.3*j;y=6.29-.1*j
                b.rod((x,y,1.9),(x,y-.32-.71*abs(sin(j*4)),1.9),.135,'bfeeff','snow',5,.012)
            b.disk(4.15,3.48,1.5,.92,.28,iron,M)
            b.disk(4.15,3.48,1.66,.79,.14,blue,P)
            for q in mirror_local(b,(4.15,3.48,1.76)):
                b.beam((0,-.56),(.5,.25),.125,.08,bone,P)
                b.beam((0,.56),(.5,-.25),.125,.08,bone,P)
            b.stud(4.15,3.48,1.86,.26)
            b.beam((.36,6.16),(2.69,7.65),.29,.29,pine,z=1.31)
    if b.lod:return
    for a in both(b):
        b.beam((-4.44,6.25),(4.44,6.25),.19,.22,blue,P,1.61)
        for j in (-1,1):
            b.beam((j*1.53,6.31),(j*1.53,9.21),.24,.31,pine,z=1.36)
            for k in range(3):
                b.gem(j*(2+.53*k),6.75,1.41,.32,.49,.12,oak)
        b.block(0,6.28,1.33,10.32,.2,.34,oak)
        b.block(0,8.46,1.25,.44,4.55,.45,pine)
        b.gem(0,8.08,1.51,2.78,3.45,.35,blue,P)
        b.gem(0,8.08,1.73,2.13,2.88,.18,iron,M)
        b.gem(0,8.08,1.84,1.71,2.36,.12,'ff992b',P,.9)
        b.block(0,8,1.95,.135,2.32,.12,pine)
        b.block(0,8,1.95,1.85,.15,.14,pine)
        b.stud(0,10.91,2.42,.31)
        
def mirror_local(b,p):
    with b.at(p):yield from mirror(b)

def canopy(b,x,y,z,w,d,h,n,t,u):
    for i in range(n):
        X=x-w/2+w*i/n;K=X+w/n;C=t if i%2==0 else u
        pp=[(z,y),(z+d*.55,y-h*.68),(z+d,y-h)]
        for (a,c),(f,g) in zip(pp,pp[1:]):b.skin([(X,c,a),(K,c,a),(K,g,f),(X,g,f)],C)
        Y=y-h;Z=z+d
        b.skin([(X,Y,Z),(K,Y,Z),(K,Y-.2,Z),((X+K)*.5,Y-.32,Z),(X,Y-.2,Z)],C)
def sand(b):
    clay='ed995d';tile='1871bc'; chalk='ffe2a8'
    # tapered towers and pointed salt-stone arch
    b.block(0,8.23,0,9,1.06,2.48,clay,'plaster',.1)
    b.collider(0,8.2,0,8.92,1.08,2.48)
    for s in mirror(b):
        path=[(3.,5.5),(2.84,6.26),(2.32,6.96),(1.12,7.52),(0,8.35)]
        for j,(a,c) in enumerate(zip(path,path[1:])):
            b.cut([a,c,(c[0],8.6),(a[0],8.6)],0,2.46,chalk,'plaster')
            if not b.lod:
                b.collider((a[0]+c[0])/2,(a[1]+8.5)/2,0,a[0]-c[0],8.5-a[1],2.35)
                for f in sides:
                    b.beam((a[0],a[1]+.08),(c[0],c[1]+.08),.24,.24,tile,'tile',f*1.28)
                    b.beam((a[0],a[1]+.31),(c[0],c[1]+.31),.12,.15,gold,M,f*1.28)
        x=4.31
        b.collider(x,4.59,0,2.62,9.18,3)
        b.block(x,4.46,0,2.62,8.92,3.29,clay,'plaster',.16,.9)
        b.block(x,.58,0,2.62,1.16,3.48,'c96547','brick',.1)
        b.block(x,9,0,2.92,.66,3.54,chalk,'plaster',.13)
        b.turn((x,9.23,0),[(1.19,0),(1.34,.66),(1.12,1.34),(.72,1.81),(.25,2.13)],tile,'tile',12)
        if b.lod:
            for f in mirror_z(b):
                b.patch(x,3.17,1.68,1.05,2.01,'ff9f38',e=.75)
                b.patch(x,6.97,1.63,1.34,1.15,tile,'tile')
                b.block(x,4.9,2.11,2.4,.49,1.33,'cc3543',F)
        b.turn((x,11.26,0),[(.31,0),(.18,.47),(.29,.65),(.04,1.43)],gold,M,6)
        if b.lod:continue
        for y,h,t in ((1.18,.28,chalk),(1.51,.3,tile),(5.32,.34,chalk),(8.44,.5,tile),(8.68,.12,gold)):
            b.block(x,y,0,2.62,h,3.45,t,'tile' if t==tile else 'plaster')
        with b.at((5.52,0,0),(0,90,0)):
            for y in (3.41,6.96):
                b.gem(0,y,0,1.85,2.33,.22,chalk,'plaster')
                b.gem(0,y,.15,1.51,1.87,.15,tile,'tile')
                b.gem(0,y,.25,.92,1.24,.13,'ffaf54',P,.68)
        for j in range(6):
            with b.at((x,9.23,0),(0,60*j,0)):
                b.pipe([(0,0,1.21,.052),(0,.66,1.36,.062),(0,1.34,1.14,.057),(0,1.81,.74,.048),(0,2.13,.25,.04)],'6bdbef','tile',4)
        for f in both(b):
            X=x if not f else -x
            for w,y,z,t in ((.76,2,1.64,chalk),(.58,2.14,1.71,'843942'),(.42,2.31,1.77,'ffa536')):
                b.cut([(X-w,y),(X+w,y),(X+w,y+1.48),(X+w*.68,y+1.85),(X,y+2.18),(X-w*.68,y+1.85),(X-w,y+1.48)],z,.11,t,P if t=='ffa536' else 'plaster',.71 if t=='ffa536' else 0)
            for j in (-1,0,1):
                b.block(X+j*.26,3.23,1.87,.085,1.89,.1,oak)
                b.gem(X+j*.54,6.94,1.58,.44,1.38,.12,tile,'tile')
                b.gem(X+j*.54,6.94,1.68,.21,.85,.11,'ffbd54',P,.72)
            canopy(b,X,5.28,1.67,2.39,1.16,.64,7,'c42d53','ffbb46')
            for j in sides:b.rod((X+j,3.94,1.58),(X+j,4.586,2.755),.064,oak,W,5)
            b.rod((X,4.71,2.64),(X,4.13,2.64),.037,gold,M,4)
            b.lamp((X,4.06,2.64),.19)
    b.block(0,8.84,0,6.36,.34,2.97,chalk,'plaster',.07)
    b.turn((0,8.99,0),[(.68,0),(.66,.32),(.36,.72),(.07,.94)],tile,'tile',10)
    b.ring(0,10.35,0,.66,.18,.23,gold,M)
    b.gem(0,10.35,0,.43,.77,.2,ice,P,.6)
    if not b.lod:
        for f in both(b):
            for j in range(-4,5):
                b.gem(j*.56,8.39,1.33,.49,.49,.14,tile,'tile')
                b.gem(j*.56,8.39,1.42,.22,.22,.07,gold)

jobs['gate_north']=(north,1.6,5000)
jobs['gate_sand']=(sand,1.6,5000)

def hip(b,y,w,d,h):
    # rectangular swept eaves on a narrow ridge
    n=2 if b.lod else 6
    def p(j,i):
        t=j/3;x=i*2/n-1
        return (x*(w-t*1.81),y+h*t**2+(1.02*abs(x)**4-.18)*(1-t),d*(1-t)+.09*t)
    for s in mirror_z(b):
        for j in range(3):
            for i in range(n):
                b.skin([p(j,i),p(j,i+1),p(j+1,i+1),p(j+1,i)],'535080' if j else '393662','slate')
        for i in (0,n):
            def q(j):x,v,z=p(j,i);return x-.4*x/w,v,0
            for j in range(3):b.skin([p(j,i),p(j+1,i),q(j+1),q(j)],'454676','slate')
            if not b.lod:
                b.pipe([(*p(j,i),.125) for j in range(4)],gold,M,4)
                x,v,z=p(0,i);b.rod((x,v,z),(x+x/w*.47,v+.67,z+.09),.16,gold,M,6,.024)
                b.rod((x,v,z),q(0),.14,red,P,5)
        b.pipe([(*p(0,i),.15) for i in range(n+1)],'b6354b',P,4)
    b.block(0,y+h,0,2*w-3.1,.36,.44,'643c67','slate')
def lamp(b):
    plum='492948';lac='aa3142'
    hip(b,7.63,6.51,2.19,1.87)
    hip(b,9.61,4.14,1.64,1.96)
    b.collider(0,6.57,0,10,2.12,2.4)
    b.block(0,6.22,0,10.8,.54,2.04,lac,P)
    b.block(0,7.08,0,10.2,1.14,2.21,plum)
    b.block(0,8.94,0,5.45,1.58,1.94,plum)
    b.turn((0,11.62,0),[(.38,0),(.19,.4),(.33,.69),(.06,1.62)],gold,M,6)
    for s in mirror(b):
        x=4.05
        b.collider(x,3,0,2.1,6,2.4)
        b.block(x,.58,0,2.1,1.16,2.4,'726085','flagstone',.14,.86)
        b.turn((x,0,0),[(.9,1),(.67,6.64)],lac,P,8)
        if b.lod:
            for f in mirror_z(b):
                b.patch(x,3.25,1.3,.72,1.15,'ff6727',e=.9)
                b.patch(x,4.36,1.29,.121,1.31,plum)
        if b.lod:continue
        for v,r,h,t in ((1.03,1,.43,plum),(1.43,.94,.12,gold),(1.78,.87,.11,gold),(4.81,.93,.13,gold),(5.09,1.02,.41,plum),(5.52,1.04,.18,gold)):
            b.turn((x,0,0),[(r,v),(r,v+h)],t,M,8,cap=False)
        for f in mirror_z(b):
            b.beam((3.54,5.22),(2.62,6.12),.24,.21,lac,z=.36)
            b.beam((4.38,5.22),(5.42,6.17),.24,.21,lac,z=.36)
            b.block(x,4.48,.99,.21,.2,1.39,plum)
            b.rod((x,4.48,1.48),(x,3.73,1.48),.062,gold,M,5)
            b.lamp((x,3.25,1.48),.43,'ff5726')
            b.rod((x,2.61,1.48),(x,1.97,1.48),.079,red,F,6,.13)
            b.block(x,6.93,1.29,4,.22,.22,lac)
            b.block(x,7.05,1.22,.31,1.43,.23,lac)
            b.beam((4.14,6.56),(5.73,7.59),.22,.28,lac,z=1.24)
            b.rod((6.39,8.37,2.17),(6.39,7.08,2.17),.044,gold,M,5)
            b.turn((6.39,6.71,2.17),[(.18,-.44),(.29,0),(.18,.42)],'ff792f',P,5,.93)
    for a in both(b):
        for i in range(-2,3):
            if b.lod:b.patch(i*.92,8.93,1,.74,.92,'ff7632',e=.79)
            else:b.block(i*.92,8.93,1,.74,.92,.11,'ff7632',P,e=.79)
            if not b.lod:b.block(i*.92,8.95,1.08,.083,1.02,.11,plum)
        if b.lod:
            for j in range(-4,5):
                y=6.27+.68*(j/4)**2
                b.patch(j*1.26,y,2.16,.55,.67,'ff4951' if j%2 else fire,e=.94)
                b.patch(j*1.26,(y+7.66)/2,2.14,.075,7.66-y,plum)
        b.block(0,6.87,1.25,3.16,1.07,.39,gold,M)
        if b.lod:continue
        b.block(0,6.87,1.49,2.98,.93,.17,'331f48',P)
        for i in (-1,0,1):
            b.gem(i*.86,6.87,1.61,.63,.76,.11,gold)
            b.gem(i*.86,6.87,1.69,.31,.43,.07,'ff5724',P,.8)
        for j in range(-4,5):
            x=j*1.26;y=6.27+.68*(j/4)**2
            b.block(x,(y+7.42+.59*(j/4)**4)/2,2.16,.06,7.42+.59*(j/4)**4-y,.06,plum)
            b.turn((x,y,2.16),[(.18,-.34),(.31,-.15),(.31,.15),(.18,.34)],'ff3951' if j%2 else 'ff9c28',P,5,.94)
            b.block(x,y-.34,2.16,.31,.088,.32,gold,M)
            if j==0:b.block(x,5.723,2.16,.113,.407,.112,red,F)

def kiln(b):
    coal='514f5d';bronze='cd7335';lava='ff5d10'
    b.collider(0,6.87,0,10,2.72,2.81)
    b.block(0,7.15,0,9.38,2.25,2.88,coal,'basalt',.2)
    b.block(0,5.82,0,9.45,.63,3.11,bronze,M,.09)
    for s in mirror(b):
        x=4.68
        b.collider(x,3.35,0,3.36,6.7,3.59)
        b.block(x,.7,0,3.36,1.4,3.82,coal,'basalt',.19,.94)
        b.block(x,3.93,0,3.04,5.47,3.37,'716879','basalt',.26,.84)
        b.turn((x,0,0),[(2,5.72),(1.95,6.56),(1.45,7.62),(1.14,8.2),(1.11,10.69),(1.51,11.52),(1.51,11.97),(1.02,11.97),(1.02,11.65)],coal,'basalt',10,phase=pi/10)
        if b.lod:
            for f in mirror_z(b):
                b.patch(x,3.58,1.8,1.07,2.49,lava,e=.83)
                if f==1:b.turn((x,10.13,0),[(1.17,0),(1.17,.38)],lava,P,6,.91,False)
        b.turn((x,11.71,0),[(1.06,0),(1.06,.06)],fire,P,10,1.)
        if b.lod:continue
        for y,r,h,t in ((6,2.08,.49,bronze),(7.56,1.57,.2,gold),(8.1,1.29,.32,bronze),(10.14,1.16,.37,lava),(10.59,1.25,.26,bronze),(11.51,1.61,.36,bronze)):
            b.turn((x,y,0),[(r,0),(r,h)],t,P if t==lava else M,10,.95 if t==lava else 0,False,pi/10)
        for j in range(5):
            with b.at((x,0,0),(0,72*j,0)):
                b.beam((0,8.42),(0,10.6),.23,.19,bronze,M,1.09)
                b.block(0,9.27,-1.07,.136,1.43,.13,lava,P,e=.95)
        with b.at((6.05,0,0),(0,90,0)):
            b.block(0,3.67,0,2.34,3.82,.31,iron,M,.075)
            for j in range(5):
                b.block(0,2.43+j*.59,.2,1.41,.25,.18,lava,P,e=.75)
                b.block(0,2.62+j*.59,.32,1.88,.19,.39,bronze,M,.03)
            for j in sides:b.block(j*1.04,3.66,.21,.18,4.03,.21,bronze,M)
        b.block(x,.39,0,3.35,.21,3.88,bronze,M,.04)
        b.block(x,1.36,0,3.3,.31,3.86,bronze,M,.07)
        for f in mirror_z(b):
            b.block(x,3.55,1.64,2.05,3.91,.47,bronze,M,.11)
            b.block(x,3.61,1.88,1.59,3.2,.15,iron,M)
            for j in (-1,0,1):
                b.block(x+j*.43,3.52,1.99,.27,2.42-.67*abs(j),.09,lava,P,e=1)
            for j in sides:
                b.block(x,3.6+j*.67,2.1,1.78,.16,.19,iron,M)
                b.stud(x+j*.7,5.33,1.95,.127)
            b.mark('warm',(x,3.4,2.36))
            b.beam((1.33,6.1),(3.68,8.56),.51,.46,bronze,M,1.52)
    # Great casting with hot seam
    b.disk(0,8.37,0,2.25,3.12,iron,M,20)
    for a in both(b):
        b.disk(0,8.37,1.59,1.72,.19,lava,P,18,1)
        if b.lod:
            with b.at((0,8.33,1.89),(0,0,-34)):
                b.patch(0,-.35,0,.31,2.14,iron,M)
                b.patch(0,.62,0,1.93,.82,iron,M)
            continue
        b.ring(0,8.37,1.77,2.12,.49,.45,bronze,M,24)
        for j in range(12):
            with b.at((0,8.37,1.72),(0,0,j*30)):
                b.block(0,2.26,0,.58,.65,.51,bronze,M,k=.74)
                b.stud(0,1.89,.32,.107)
        with b.at((0,8.33,1.89),(0,0,-34)):
            b.block(0,-.35,0,.26,2.14,.26,iron,M,.05)
            b.block(0,.62,0,1.93,.82,.49,iron,M,.09)
            for s in mirror(b):b.block(.78,.61,0,.12,.86,.51,gold,M)

jobs['gate_lamp']=(lamp,1.6,5000)
jobs['gate_kiln']=(kiln,1.6,5000)

def mushroom(b,p,r,t,spots=True,lean=0):
    with b.at(p,(0,0,lean),r):
        n=12 if spots else 8
        prof=[(.22,-.21),(.91,-.12),(1,0)]
        b.turn((0,0,0),prof,'43ffe3',P,n,.65,False)
        b.turn((0,0,0),[(1,0),(.96,.21),(.76,.51),(.45,.66),(.012,.71)] if not b.lod else [(1,0),(.68,.53),(.012,.7)],t,F,n,cap=False)
        b.turn((0,0,0),[(.013,.699),(.013,.711)],t,F,5)
        
        if b.lod or not spots:return
        for j in range(8):
            with b.at(r=(0,j*45,0)):
                v=.29 if j%2 else .5
                with b.at((0,v,.94 if j%2 else .75),(-degrees(atan2(.2,.3)),0,0)):
                    b.disk(0,0,0,.055 if j%2 else .114,.049,'a9fff0',P,5,.69)
def glow(b):
    violet='a254d7';mint='27fadb';bark='77628d'
    b.collider(0,7.28,0,7.47,1.89,1.68)
    for s in mirror(b):
        x=4.52
        b.collider(x,3.29,0,2.87,6.58,2.47)
        b.pipe([(x,0,0,1.5),(4.22,1.36,0,1.17),(4.81,4.18,0,1.06),(4.31,5.93,0,1.13),(3.17,7.14,0,1.01),(1.58,7.7,0,.89),(-.08,7.68,0,.88)],bark,'bark',10)
        h=8.84 if s==1 else 8.13
        b.pipe([(4.38,4.28,0,.77),(4.76,6.58,0,.72),(4.57,h,0,1.02)],'d49bc6','bark',8)
        mushroom(b,(4.57,h,0),2.36 if s==1 else 2.09,'be498f' if s==1 else violet,True,12)
        if b.lod:continue
        for f in mirror_z(b):
            b.pipe([(5.95,.34,f*.19,.51),(5.11,.75,.79,.54),(4.01,2.7,.74,.43),(4.18,4.37,.75,.32),(4.67,5.88,.85,.25),(4.41,h-.3,.76,.37)],'bb93bc','bark',6)
            b.pipe([(3.62,.09,1.31,.57),(4.23,1.78,.91,.44),(5.11,3.41,.86,.38),(4.84,5.16,.85,.29),(3.41,6.78,.84,.41),(1.63,7.4,.78,.32),(-.02,7.14,.74,.17)],'9972ae','bark',7)
            b.pipe([(3.65,.73,1.25,.08),(4.43,1.98,1.23,.072),(5.17,3.5,1.19,.067),(4.56,5.54,1.13,.054),(3.53,6.85,1.23,.045),(1.52,7.46,1.09,.024)],mint,P,5,.96)
            for i in range(3):
                X=1.19+i*.76;Y=6.32+.31*sin(i*2)
                b.rod((X,7.38,.89),(X,Y,.91),.051,'377380','bark',5)
                b.turn((X,Y,.91),[(.027,-.39),(.19,-.04),(.13,.21),(.04,.32)],mint,P,6,.79)
            for j in range(2):
                X=4.35+j*1.1;Y=1.41+j*.86
                b.rod((X-.21,Y-.88,.69),(X,Y,1.42),.13,'d6b6f3','bark',6,.21)
                mushroom(b,(X,Y,1.42),.71-j*.14,'ff78af' if j else '8559d3',False,11)
            
        for j in range(4):
            z=1.2-j*.83
            b.pipe([(4.81,.23,z,.32),(5.96,.87,z,.45),(6.37+.27*sin(j),2.62+.62*cos(j*5),z-.21,.025)],'318994' if j%2 else sea,'forest',5)
    b.pipe([(0,7.44,0,.79),(-.36,8.59,0,.51),(.12,10.51,0,.84)],'ddbbec','bark',9)
    mushroom(b,(0,10.42,0),2.93,'794eca',True,-7)
    for f in both(b):
        b.gem(0,7.24,1.09,1.27,3.44,.6,'385379',M)
        b.gem(0,7.24,1.48,.87,2.84,.31,mint,P,.82)

def pennant(b,x,y,z,w,h,t):
    def v(i,d):
        return (x+i*w/4,y+.18*sin(i*2)-.103*i-h*d*(1-.125*i),z+.31*sin(i*1.63))
    for i in range(4):
        b.skin([v(i,0),v(i+1,0),v(i+1,1),v(i,1)],t)
def steppe(b):
    blue='1562b3';sun='ffab13';roan='d93823'
    # felt drums, tall standards and a suspended patchwork mantle
    for s in mirror(b):
        x=4.93
        b.collider(x,2.91,0,3.86,5.82,3.16)
        b.turn((x,0,0),[(1.59,0),(1.53,4.47),(1.86,4.58),(1.59,4.98),(.64,5.92),(.56,6.14)],bone,F,12)
        b.turn((x,0,0),[(.52,5.84),(.26,10.83),(.05,11.48)],oak,W,8)
        b.turn((x,10.47,0),[(.1,0),(.46,.48),(.06,1.68)],sun,M,6)
        pennant(b,x,10.59,0,3.45,1.01,roan)
        if b.lod:
            b.turn((x,4.53,0),[(1.9,0),(1.9,.34)],red,F,6,cap=False)
            b.turn((x,.26,0),[(1.68,0),(1.68,.41)],blue,F,6,cap=False)
            for f in mirror_z(b):
                b.patch(x,2.08,1.59,.81,1.94,roan,F)
                b.patch(3.81,5.59,1.66,.49,.82,'ffb33d',e=.82)
                b.patch(3.81,6.36,1.655,.083,1.16,dark)
            continue
        for f in mirror_z(b):
            b.rod((3.81,6.93,1.72),(3.81,5.93,1.72),.041,oak,W,5)
            b.turn((3.81,5.57,1.72),[(.11,-.42),(.31,0),(.11,.4)],'ffb53d',P,6,.9)
            b.turn((3.81,5.57,1.72),[(.29,.25),(.085,.48)],gold,M,6)
            b.mark('warm',(3.81,5.57,1.87))
        pennant(b,x,9.34,0,2.61,.34,sun)
        pennant(b,x,8.94,0,3.74,.39,blue)
        for y,r,h,t in ((.04,1.61,.44,blue),(.66,1.61,.15,sun),(3.46,1.59,.44,roan),(4.08,1.59,.19,blue),(4.47,1.88,.31,roan),(5.97,.71,.28,blue),(9.93,.35,.41,blue)):
            b.turn((x,y,0),[(r,0),(r,h)],t,F,12,cap=False)
        for j in range(8):
            with b.at((x,0,0),(0,45*j,0)):
                b.rod((0,4.74,1.78),(0,5.98,.61),.088,blue if j%2 else sun,F,5)
                b.gem(0,2.12,1.54,.86,1.98,.14,blue if j%2 else roan,F)
                b.gem(0,2.12,1.64,.47,1.12,.09,sun,F)
        for f in mirror_z(b):
            b.rod((x,0,1.78),(x,8.11,1.24),.155,oak,W,7,.107)
            b.rod((x,6.13,1.38),(x,7.31,0),.108,oak,W)
            b.rod((x,7.72,1.27),(x,7.85,0),.1,oak,W)
            b.rod((x,4.12,1.47),(x,3.6,1.14),.12,oak,W)
            for y in (1.21,3.44,6.24):
                b.turn((x,y,1.78-.067*y),[(.21,0),(.21,.26)],roan,F,7)
    b.collider(0,6.23,0,9.43,1.16,2.49)
    b.rod((-5.12,6.55,0),(5.12,6.55,0),.34,dark,W,8)
    for f in mirror_z(b):
        def q(i,j):
            a=i/6
            return (4.93*a,6.49+1.33*a*a+([1.26,.43,0,-.45][j])+(.35*(1-a*a) if j==0 else 0),[0,1.03,1.68,1.72][j])
        for i in range(-6,6):
            for j in range(3):
                b.skin([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],(bone if i%2 else roan) if j<2 else blue)
            if not b.lod:
                x,y,z=q(i,3);X,Y,Z=q(i+1,3)
                b.skin([(x,y,z),(X,Y,Z),((x+X)/2,(y+Y)/2-.49,z+.073)],sun if i%2 else roan)
        if not b.lod:
            b.pipe([(*q(i,2),.094) for i in range(-6,7)],sun,F,5)
    b.disk(0,8.88,0,1.36,.65,blue,P,18)
    if b.lod:b.disk(0,8.88,0,.64,.9,'ffd16a',P,6,.77)
    for s in mirror(b):
        b.pipe([(.81,8.64,0,.43),(1.76,8.72,0,.39),(2.56,9.18,0,.33),(2.71,9.93,0,.21),(2.35,10.94,0,.024)],bone,'marble',8)
    if not b.lod:
        for f in both(b):
            b.ring(0,8.88,.37,1.32,.19,.21,sun,M)
            for j in range(8):
                with b.at((0,8.88,.38),(0,0,j*45)):b.gem(0,.72,0,.32,.71,.13,bone,F)
            b.disk(0,8.88,.51,.52,.26,'ffbe42',P,12,.8)

jobs['gate_glow']=(glow,1.6,5000)
jobs['gate_steppe']=(steppe,1.6,5000)

bluefire='60ccff'
def waystone(b):
    stone='838ca4';slate='424764';ivory='ded4bb'
    b.collider(0,.39,0,3.24,.78,1.87)
    b.collider(0,2.37,0,3.28,3.22,.83)
    with b.at(k=(1,1,.65)):
        b.turn((0,0,0),[(1.96,0),(1.96,.22),(1.64,.43),(1.5,.75)],stone,S,10)
        b.turn((0,.41,0),[(1.75,0),(1.75,.14)],gold,M,10)
        b.turn((0,.71,0),[(1.71,0),(1.54,.22)],slate,'marble',10)
    with b.at((0,2.43,0),(90,0,0)):
        if b.lod:b.turn((0,0,0),[(1.15,-.33),(1.86,-.33),(1.86,.33),(1.15,.33),(1.15,-.33)],stone,S,16,cap=False)
        else:
            b.turn((0,0,0),[(1.13,-.29),(1.22,-.42),(1.77,-.42),(1.86,-.31),(1.86,.31),(1.77,.42),(1.22,.42),(1.13,.29),(1.13,-.29)],stone,S,16,cap=False)
            b.turn((0,0,0),[(1.12,-.11),(1.12,.11),(1.15,.11),(1.15,-.11),(1.12,-.11)][::-1],bluefire,P,16,.88,False)
    for s in mirror(b):
        b.cut([(1.12,.32),(1.85,.32),(2.09,2.01),(1.67,1.82)],0,1.13,slate,'marble')
        if not b.lod:
            b.cut([(1.52,.85),(1.84,.85),(2.05,1.84),(1.89,1.67)],0,1.21,gold,M)
            b.gem(1.82,2.39,0,.61,1.18,1.02,ivory,'marble')
    b.gem(0,4.05,0,.98,1.02,1.11,slate,'marble')
    for a in both(b):
        if not b.lod and a==0:
            for i in mirror(b):
                with b.at((1.87,2.43,0),(0,90,0)):
                    b.gem(0,0,.18,.63,.79,.13,slate,'marble')
                    b.gem(0,0,.26,.35,.57,.08,bluefire,P,.82)
                b.gem(1.51,1.09,.52,.24,.43,.19,bluefire,P,.65)
        b.gem(0,4.05,.58,.56,.78,.14,bluefire,P,.82)
        if b.lod:b.ring(0,2.43,.34,1.3,.14,.084,bluefire,P,16,.8)
        if b.lod:continue
        b.ring(0,2.43,.441,1.32,.094,.083,bluefire,P,16,1)
        b.ring(0,2.43,.43,1.75,.064,.064,gold,M,16)
        for i in range(16):
            with b.at((0,2.43,.45),(0,0,(i+.5)*22.5)):
                b.beam((-.16,1.43),(.025,1.61),.069,.067,slate,P)
                b.beam((.025,1.61),(.16,1.41),.069,.067,slate,P)
                if i%2:b.gem(0,1.46,.041,.081,.12,.05,bluefire,P,.82)
        for s in mirror(b):b.gem(1.82,2.4,.55,.29,.65,.15,slate,'marble')
    if not b.lod:b.mark('core',(0,2.43,0))
def waystone_core(b):
    b.turn((0,0,0),[(.016,-.89),(.47,-.17),(.47,.21),(.016,.89)],bluefire,P,6,.95)
    if b.lod:return
    for j in range(3):
        with b.at(r=(0,j*120,0)):
            b.pipe([(0,-.71,.12,.048),(0,-.17,.51,.066),(0,.16,.51,.067),(0,.73,.12,.04)],gold,M,5)
            b.gem(0,0,.63,.27,.78,.14,'354e89',M)
            b.gem(0,0,.74,.16,.49,.09,'b6ffff',P,1)
def cask(b,x,y,z,k=1,water=False):
    with b.at((x,y,z),k=k):
        b.turn((0,0,0),[(.39,0),(.48,.32),(.47,.68),(.4,.98)],oak,W,9)
        if b.lod:return
        for h,r in ((.14,.455),(.74,.473),(.93,.43)):b.turn((0,h,0),[(r,0),(r,.087)],iron,M,9,cap=False)
        if water:b.turn((0,.985,0),[(.37,0),(.37,.01)],'2797b7',P,9,.16)
def forge(b):
    stone='867987';coal='463948';copper='ce6e39'
    # firebox, hood and chimney
    b.collider(-1.05,1.45,-.79,2.43,2.9,1.93)
    b.block(-1.07,.45,-.73,2.37,.9,2.03,stone,'brick',.09)
    b.block(-1.07,.91,-.73,2.59,.21,2.22,coal,S,.055)
    b.block(-1.07,1.63,-1.46,2.22,1.37,.54,coal,'brick')
    for i in sides:b.block(-1.07+i*.95,1.6,-.91,.39,1.41,1.59,stone,'brick',.057)
    b.block(-1.07,2.68,-.85,2.46,1.28,2.03,copper,M,.08,.48)
    b.block(-1.07,2.09,-.85,2.59,.22,2.16,iron,M,.04)
    b.block(-1.07,3.91,-.86,1.15,1.97,1.08,stone,'brick',.05,.72)
    b.block(-1.07,4.84,-.86,1.11,.32,1.09,coal,S,.06)
    b.block(-1.07,1.09,-.53,1.52,.16,1.14,'ff4d10',P,e=1)
    for j in range(5):
        x=-1.74+j*.32
        b.pipe([(x,1.08,-.63,.21),(x+.11*cos(j*3),1.29,-.57,.18),(x-.095,1.57+.17*cos(j*4),-.67,.097),(x+.08*sin(j*3),1.88-.14*abs(2-j),-.64,.012)],'ff9d18' if j%2 else 'ff6017',P,5,.99)
    # lean-to 
    for x in (-2.34,2.34):
        for f in sides:
            z=f*1.42
            b.collider(x,1.44,z,.27,2.88,.27)
            b.block(x,1.5,z,.24,3.03,.24,dark,W,.035)
            if not b.lod:
                b.block(x,.25,z,.43,.5,.43,stone,S,.054,.82)
                b.beam((x,2.17),(.69*x,2.91),.16,.18,oak,z=z)
        b.block(x,2.94,0,.29,.25,3.69,oak)
        with b.at((x,0,0),(0,90,0)):
            b.block(0,3.45,0,.19,.91,.21,dark)
            for i in mirror(b):
                b.beam((0,3.81),(1.21,3.02),.16,.18,oak)
                b.beam((1.39,2.29),(.76,2.92),.15,.19,oak)
        if not b.lod:b.block(x,.51,-1.41,.33,.118,.36,copper,M)
    b.block(0,2.9,0,5.31,.22,3.28,dark)
    b.collider(0,3.09,0,5.52,.59,3.91)
    roof(b,2.87,2.12,3.23,.91,.21,'475573','slate',copper,1.1,.04)
    # tool wall 
    b.block(1.2,1.54,-1.56,2.28,2.25,.25,oak)
    b.collider(1.2,1.4,-1.56,2.28,2.8,.25)
    for y in (.63,1.48,2.44):b.block(1.16,y,-1.37,2.42,.16,.2,dark)
    if not b.lod:
        for j in range(5):
            x=.41+j*.41
            if j%2:
                b.rod((x,.54,-1.12),(x,2.13,-1.12),.068,dark,W)
                b.block(x,1.99,-1.13,.4,.25,.33,iron,M,.035)
            else:
                b.cut([(x, .58),(x-.12,.96),(x-.1,1.87),(x+.1,1.87),(x+.12,.96)],-1.14,.11,'acc2d7',M)
                b.block(x,1.88,-1.14,.37,.083,.21,gold,M)
                b.block(x,2.11,-1.14,.105,.48,.11,'7d3425','leather')
                b.stud(x,2.34,-1.11)
        for j in range(3):
            b.block(.43+j*.747,1.63,-1.73,.131,2.28,.14,dark)
        b.beam((.39,.63),(1.96,2.54),.16,.13,dark,z=-1.75)
        b.block(-1.07,1.98,-1.79,2.48,.17,.14,copper,M)
        for x in (-1.96,-.18):
            b.block(x,1.27,-1.76,.24,1.62,.29,coal,'brick',.034)
            b.beam((x,2.15),(x*.61-.41,3.18),.144,.14,gold,M,.19)
        b.turn((-1.07,4.987,-.86),[(.391,0),(.391,.016)],'ff7138',P,8,.8)
        # bellows on bench, nozzle toward the coals
        b.block(.73,.76,-.29,1.27,.2,.76,dark,W,.03)
        for i in sides:b.block(.73+i*.51,.35,-.29,.16,.72,.58,oak)
        for y,w,t in ((.88,.82,oak),(.99,.72,'772e25'),(1.1,.85,'b0522e'),(1.21,.72,'772e25'),(1.32,.82,oak)):
            b.prism([(-.17,-.32),(.88,-.32-w/2),(1.22,-.51),(1.22,-.13),(.88,-.32+w/2)],y,y+.113,W if t==oak else 'leather',t)
        for y in (.93,1.36):b.block(1.41,y,-.31,.62,.1,.12,oak)
        b.rod((-.09,1.08,-.32),(-.33,1.17,-.32),.17,iron,M,6,.08)
        for j in range(13):
            b.rock((-1.68+j%5*.3,1.16,-.19-j//5*.29),(.22,.14,.19),'basalt',coal if j%3 else 'ff5e20',1,emit=.7 if j%3==0 else 0)
        b.mark('warm',(-1,1.52,.17))
        for x in (-2,2):
            b.rod((x,3.24,1.77),(x,2.56,1.77),.038,iron,M,5)
            b.lamp((x,2.3,1.77),.169)
    b.collider(.69,.57,-.29,1.46,1.14,.8)
    cask(b,1.68,0,1.02,1.03,True)
    b.collider(1.68,.51,1.02,.92,1.02,.91)
    with b.at((-.52,0,1.14),(0,-16,0)):
        b.collider(0,.57,0,1.12,1.14,.78)
        b.turn((0,0,0),[(.49,0),(.41,.69)],oak,'bark')
        b.turn((0,.48,0),[(.46,0),(.46,.1)],iron,M)
        b.block(0,.77,0,.81,.19,.62,iron,M,.04,.56)
        b.block(0,.94,0,.31,.26,.34,iron,M,k=1.67)
        b.block(0,1.16,0,1.03,.23,.41,'617994',M,.034)
        b.rod((-.46,1.14,0),(-1.05,1.23,0),.18,'708ca5',M,8,.019)
        if not b.lod:
            b.block(.04,1.3,0,.61,.061,.12,'ff8a2b',P,e=.82)
            b.rod((.14,.08,.53),(.36,1.03,.33),.054,oak,W)
            b.block(.36,1.08,.33,.39,.21,.25,iron,M,.035)

jobs['waystone']=(waystone,0.61,3500)
jobs['waystone_core']=(waystone_core,0.17,500)
jobs['forge']=(forge,0.75,5000)

def quest(b):
    ink='7f4035'
    b.collider(0,1.39,0,2.36,1.37,.32)
    for i in mirror(b):
        b.block(1.04,1.19,0,.19,2.38,.27,dark,W,.035)
        b.collider(1.04,.45,0,.26,.9,.29)
        b.block(1.04,.23,0,.37,.46,.38,'988483',S,.04,.74)
        with b.at((1.04,0,0),(0,90,0)):b.cut([(-.53,2.04),(.53,2.04),(0,2.41)],0,.17,dark)
        b.block(1.04,.5,0,.26,.13,.31,iron,M)
    for s in mirror_z(b):
        with b.at((0,2.29,.285),(31,0,0)):
            b.block(0,0,0,2.98,.148,.73,'21777b','shingle',.026)
            if not b.lod:b.block(0,-.08,.32,3.04,.126,.15,oak)
    b.block(0,2.5,0,3.06,.172,.21,dark,W,.04)
    b.block(0,1.39,0,2.14,1.31,.16,'9b5735')
    for y in (.81,2.03):b.block(0,y,0,2.52,.145,.28,oak,W,.022)
    if b.lod:
        for x in (-.5,.1,.63):b.patch(x,1.39,.097,.43,.68,bone,F)
        b.patch(1.08,1.56,.51,.29,.45,fire,e=.9)
        b.patch(1.08,1.96,.49,.06,.46,iron)
        return
    for j in range(6):b.block(-.79+j*.314,1.43,.08,.299,1.07,.045,('bf7b53','aa673f')[j%2])
    for i in mirror(b):
        b.beam((.61,.81),(1.06,.39),.124,.18,dark)
        b.stud(1.04,.81,.14,.063)
        b.beam((.36,.89),(.93,1.92),.11,.08,oak,z=-.113)
    for i,(x,y,w,h,r,t) in enumerate([(-.64,1.49,.41,.59,8,bone),(-.23,1.62,.34,.47,-4,'e6bd83'),(.2,1.39,.55,.81,-7,'ffeabc'),(.67,1.62,.31,.49,11,'edbc78'),(-.31,1.16,.42,.31,-13,'fff2d4'),(.7,1.14,.32,.34,-6,bone)]):
        with b.at((x,y,.118+.009*i),(0,0,r)):
            b.block(0,0,0,w,h,.013,t,F)
            b.stud(0,h*.4,.018,.036,red if i%2==0 else iron)
            with b.detail():
                if i%2:b.gem(0,h*.095,.013,w*.47,h*.33,.009,ink,P)
                else:b.disk(0,h*.093,.015,w*.17,.012,red,P,7)
                for j in range(2):b.block(-.022,-h*(.19+.13*j),.013,w*(.72-.17*j),.019,.009,ink,P)
    b.block(1.08,1.93,.31,.094,.1,.68,iron,M)
    b.rod((1.08,1.95,.56),(1.08,1.73,.56),.028,gold,M,5)
    b.lamp((1.08,1.56,.56),.123)
    b.gem(0,2.31,.67,.58,.58,.13,dark)
    b.gem(0,2.31,.76,.35,.4,.08,gold)

def cart_wheel(b):
    with b.at(r=(0,90,0)):
        b.ring(0,0,0,.62,.127,.16,'a25a30',W,12)
        b.disk(0,0,0,.159,.33,iron,M,7)
        for i in range(2 if b.lod else 4):
            with b.at(r=(0,0,45*i)):b.block(0,0,0,.085,1.06,.1,oak)
        if not b.lod:
            for f in sides:b.disk(0,0,f*.185,.086,.055,gold,M,6)
def cart(b):
    b.collider(0,.9,-.66,1.77,1.22,2.08)
    b.block(0,.76,-.66,1.56,.18,2.06,dark,W,.03)
    b.rod((-1,.62,-.67),(1,.62,-.67),.09,iron,M)
    for s in mirror(b):
        if not b.lod:b.mark('wheel',(.94,.62,-.67))
        b.block(.56,.61,.16,.13,.15,3.18,oak)
        b.collider(.56,.62,1.05,.13,.15,1.4)
        b.block(.71,1.08,-.66,.11,.41,2.01,sea,P)
        b.block(0,1.04,-.66+s*.96,1.47,.36,.1,oak)
        if b.lod:continue
        for z in (-1.58,.23):
            b.block(.744,1.1,z,.136,.7,.17,dark)
            b.block(.744,1.39,z,.157,.14,.19,gold,M)
        b.block(.71,1.31,-.66,.13,.086,2.18,oak)
        b.block(.56,.29,.2,.118,.58,.11,dark)
        b.block(.56,.08,.2,.166,.151,.17,iron,M)
        b.block(.56,.62,.01,.16,.162,.2,gold,M)
        b.block(.56,.61,1.61,.142,.16,.29,iron,M)
    cask(b,-.34,.83,-1.13,.86)
    b.turn((.31,.83,-1.1),[(.24,0),(.34,.46),(.28,.83),(.117,.94),(.19,1.1)],'f6d798',F,7)
    if b.lod:
        for x in (-.57,.57):b.block(x,1.65,-1.53,.083,1.28,.086,oak)
        for j in range(5):
            x=(j-2)*.35
            with b.at((x,2.118,-1.091),(18,0,0)):
                b.block(0,0,0,.35,.102,1.06,red if j%2==0 else bone,F)
        b.block(0,1.34,-.212,1.36,.284,.65,'e98537',P)
    if not b.lod:
        b.turn((.31,1.73,-1.1),[(.16,0),(.16,.064)],red,F,7)
        for i in range(3):
            x=-.64+i*.72
            b.block(x,1.26,-.22,.053,.24,.77,dark)
        for z in (-.59,.167):b.block(.07,1.27,z,1.47,.21,.075,'bf7244')
        for j in range(12):
            b.rock((-.39+(j%3-.9)*.19+(j//6)*.74,1.42+.06*sin(j*4),-.4+(j//3%2)*.29),(.163,.162,.16),P,'e73e27' if j<6 else 'ecb426',1,.08,.9,2)
        for x in (-.57,.57):
            b.block(x,1.65,-1.53,.083,1.28,.086,oak)
            b.rod((x,1.41,-1.56),(x,1.955,-.625),.036,dark,W,5)
        b.block(0,1.949,-.63,1.752,.07,.079,oak)
        b.block(0,2.26,-1.58,1.752,.069,.079,dark)
        for z in (-1.696,.376):
            b.block(0,1.2,z,1.41,.071,.079,dark)
            b.gem(0,1.03,z,.51,.413,.09,sea,P)
            b.gem(0,1.03,z+.073*np.sign(z),.29,.26,.075,gold)
        for i in mirror(b):
            b.block(.814,1.074,-1.26,.068,.074,.372,gold,M)
            b.block(.814,1.074,-.128,.068,.074,.372,gold,M)
        for i in range(5):
            x=-.46+i*.219
            b.rock((x,1.58,-.19+.036*sin(i*4)),(.143,.14,.143),P,'f85a32' if i<3 else 'ffcf47',1)
        canopy(b,0,2.28,-1.58,1.75,.97,.31,7,'d63132',bone)

def well(b):
    stone='a7a1a1'
    b.collider(0,.47,0,2.16,.94,2.16)
    b.turn((0,0,0),[(1.33,0),(1.33,.15),(1.18,.27),(1.18,.86),(.84,.86),(.84,.31)],stone,'cobble',12,cap=False)
    b.turn((0,.49,0),[(.87,0),(.87,.03)],'218fa5',P,12,.16)
    for j in range(6 if b.lod else 12):
        a=pi/(6 if b.lod else 12)
        with b.at(r=(0,degrees(2*j*a),0)):
            b.prism([(i*r*sin(a*.97),r*cos(a*.97)) for i,r in ((-1,.81),(1,.81),(1,1.28),(-1,1.28))],.84,1.04,S,('dcc9ad','c9b49d','ebdeca')[j%3])
    for i in mirror(b):
        b.collider(1,1.69,0,.23,1.39,.24)
        b.block(1,1.69,0,.21,1.58,.23,dark,W,.031)
        if b.lod:continue
        b.block(1,1.19,0,.29,.16,.3,gold,M)
        b.beam((1,1.96),(.55,2.43),.128,.18,oak)
    b.rod((-1.21,1.9,0),(1.27,1.9,0),.096,oak,W)
    b.block(0,2.41,0,2.94,.17,.28,oak)
    for s in mirror(b):
        with b.at((1,0,0),(0,90,0)):
            b.cut([(-.66,2.39),(0,2.868),(.66,2.39)],0,.2,dark)
            if not b.lod:
                b.beam((-.83,2.29),(0,2.81),.11,.18,oak,z=.09)
                b.beam((.83,2.29),(0,2.81),.11,.18,oak,z=.09)
                b.stud(0,2.6,.2,.11)
        if not b.lod:
            for j in range(3):
                with b.at(r=(0,60*j,0)):
                    b.gem(0,.54,1.18,.36,.44,.105,'358083',M)
                    b.gem(0,.54,1.245,.18,.26,.075,gold)
    if not b.lod:
        b.turn((0,.22,0),[(1.22,0),(1.22,.1)],'917969',S,12,cap=False)
        b.turn((0,.726,0),[(1.19,0),(1.22,.134)],'8e8178',S,12,cap=False)
    for s in mirror_z(b):
        with b.at((0,2.59,.51),(29,0,0)):
            b.block(0,0,0,3,.16,1.27,'20847e','shingle',.035)
            if b.lod:continue
            b.block(0,-.03,.62,3.13,.182,.14,dark)
            for j in range(-3,4):b.block(j*.44,.07,0,.052,.074,1.29,'44b4a0','shingle')
    if b.lod:
        b.block(0,1.63,.14,.05,.57,.05,bone)
        b.block(0,1.11,.14,.39,.42,.39,oak)
    b.block(0,2.91,0,3.24,.21,.25,'c57035',W,.04)
    if b.lod:return
    b.rod((-.29,1.9,0),(.29,1.9,0),.155,bone,'thatch',9)
    with b.detail():
        for i in range(-3,4):b.rod((i*.08,1.9,0),(i*.08+.03,1.9,0),.166,'ac6e32','thatch',8,cap=False)
    b.rod((0,1.9,.14),(0,1.47,.14),.033,oak,'thatch',5)
    b.turn((0,.89,.14),[(.18,0),(.25,.42),(.21,.42),(.158,.09)],oak,W,8,cap=False)
    b.turn((0,1.23,.14),[(.247,0),(.255,.07)],iron,M,8,cap=False)
    b.turn((0,1.19,.14),[(.2,0),(.21,.034)],'218fa5',P,8)
    for s in mirror(b):b.rod((0,1.51,.14),(.21,1.29,.14),.027,iron,M,5)
    b.block(1.25,1.69,0,.087,.54,.14,iron,M)
    b.rod((1.23,1.46,0),(1.58,1.46,0),.056,oak,W)

jobs['quest']=(quest,0.39,1500)
jobs['cart']=(cart,0.4,1900)
jobs['cart_wheel']=(cart_wheel,0.16,300)
jobs['well']=(well,0.47,2000)
def proof():
    # Preview articulated pairs with the same transforms as the game.
    from common import GAME
    import runpy
    extra=sys.argv[sys.argv.index('--proof')+1:]
    paths=[]
    try:
        for name,body,part,key in [('tk_loaded',cart,cart_wheel,'wheel'),('tk_travel',waystone,waystone_core,'core')]:
            b=Town(348);b.lod=False;body(b)
            for k,p in list(b.anchor.items()):
                if k.startswith(key):
                    with b.at(p):part(b)
            with b.far():
                b.lod=True;body(b)
                for k,p in list(b.anchor.items()):
                    if k.startswith(key):
                        with b.at(p):part(b)
            path=os.path.join(GAME,'models',name+'.glb')
            assert not os.path.exists(path)
            paths.append(path)
            b.save(name,.5,12)
        sys.argv=sys.argv[:sys.argv.index('--')+1]+['tk_loaded','tk_travel']+extra
        runpy.run_path(os.path.join(os.path.dirname(__file__),'preview.py'))
    finally:
        for path in paths:
            if os.path.isfile(path):os.unlink(path)


def statue(b):
    # Keeper of the night road. Weathered bronze with polished contact edges.
    patina='4d938d';deep='274353';pale='9fc5ad'; brass='edb866';mid='44737a'
    b.collider(0,.61,0,3.32,1.22,2.74)
    b.collider(0,2.88,0,2.29,3.34,1.48)
    with b.at(k=(1,1,.84)):
        b.turn((0,0,0),[(1.98,0),(1.98,.21),(1.63,.43),(1.51,1.1),(1.73,1.18),(1.73,1.34)],'777687',S,10,phase=pi/10)
        if not b.lod:
            for h,r in ((.35,1.81),(1.11,1.69)):
                b.turn((0,h,0),[(r,0),(r,.095)],brass,M,10,phase=pi/10)
            for j in range(10):
                with b.at(r=(0,j*36,0)):
                    b.gem(0,.745,1.51,.69,.51,.14,deep,'marble')
                    b.gem(0,.745,1.6,.44,.29,.09,brass)
    # offset greaves, planted feet
    for s in mirror(b):
        z=-s*.23
        with b.at((.47,1.34,z),(0,16,0)):
            b.loft([((0,0,.12),.267,.416),((0,.15,.12),.263,.415),((0,.32,0),.196,.2)],M,mid,7,False)
            if not b.lod:
                b.loft([((0,.036,.15),.27,.424),((0,.105,.15),.284,.44)],M,brass,8,False,cap=False)
        b.pipe([(.47,1.52,z,.178),(.44,2.14,z+.07,.269),(.417,2.43,z+.08,.221),(.29,3.04,0,.32)],mid,M,8)
        if not b.lod:
            b.gem(.424,2.35,z+.305,.53,.68,.164,brass,M)
            b.gem(.424,2.36,z+.4,.34,.45,.085,patina,M)
            b.cut([(.414,1.58),(.259,2.2),(.596,2.2)],z+.236,.106,pale,M)
    # weighted cloak. Double faces let its trailing folds show through below the elbows.
    n=6 if b.lod else 16
    def hem(i,j):
        u=i*2/n-1
        return (u*(.86+.45*j/3)+.52*(j/3)**2,[4.51,3.93,2.72,1.46][j]+u*u*(-.16+.24*j)+.13*sin(i*1.63)*j/3,[-.19,-.5,-.76,-1.02][j]+.4*u*u+.098*cos(i*pi))
    for i in range(n):
        for j in range(3):
            b.skin([hem(i,j),hem(i+1,j),hem(i+1,j+1),hem(i,j+1)],'2f6067' if i%4 in (0,3) else mid,M)
    if not b.lod:
        b.pipe([(*hem(i,3),.052) for i in range(n+1)],brass,M,5)
        for j in (0,n):b.pipe([(*hem(j,i),.047) for i in range(4)],brass,M,5)
    # cuirass and lamellar skirt
    b.loft([((0,2.52,0),.81,.535),((0,3.25,0),.496,.358),((0,3.63,0),.5,.35),((0,4.18,0),.83,.464),((0,4.43,0),.72,.355),((0,4.58,0),.31,.252)],M,patina,10,False)
    if not b.lod:
        for i in range(3):
            r=.8-.092*i
            b.loft([((0,2.55+i*.228,0),r+.072,r*.7+.04),((0,2.72+i*.228,0),r,r*.7)],M,mid,10,False)
        b.turn((0,3.3,0),[(.551,0),(.567,.19)],deep,M,10)
        b.gem(0,3.42,.56,.52,.36,.16,brass)
        b.cut([(-.28,3.31),(.28,3.31),(.31,2.49),(0,2.21),(-.31,2.49)],.566,.099,deep,M)
        b.gem(0,2.75,.65,.26,.73,.1,brass)
        for i in mirror(b):
            for j in range(3):
                b.beam((.025,3.58+.18*j),(.56+.052*j,3.88+.16*j),.125,.138,pale if j<2 else brass,M,.36)
            b.beam((.02,4.01),(.69,4.45),.14,.165,deep,M,.39)
            b.stud(.54,4.33,.52,.14)
        b.gem(0,4.07,.51,.41,.66,.21,brass)
        b.gem(0,4.09,.63,.235,.39,.092,'ffb743',P,.67)
    # arms with elbow cops, flared bracers and closed hands
    for s in mirror(b):
        high=s<0
        el=(1.12,3.94,.095) if high else (.98,3.66,0)
        hand=(1.57,4.39,.74) if high else (1.06,3.34,.56)
        b.rod((.737,4.25,0),el,.26,deep,M,8,.23)
        b.rod(el,hand,.244,patina,M,8,.16)
        b.turn((.806,4,0),[(.463,0),(.49,.21),(.369,.46),(.156,.58)],mid,M,8)
        b.rock(hand,(.222,.212,.217),M,patina,2 if not b.lod else 1,.09,.89,3)
        if b.lod:continue
        b.turn((.806,4,0),[(.49,0),(.51,.11)],brass,M,8)
        b.gem(.874,4.29,.421,.43,.444,.136,patina,M)
        b.gem(.874,4.29,.508,.235,.29,.093,brass)
        b.rock(el,(.31,.28,.29),M,deep,1)
        for u in (.25,.72):
            b.rod(np.array(el)*(1-u)+np.array(hand)*u,np.array(el)*(.89-u)+np.array(hand)*(u+.11),.29-.11*u,brass,M,8)
        for j in range(3):
            b.block(hand[0]+.097*(j-1),hand[1]-.021,hand[2]+.141,.089,.186,.142,pale,M,.02)
    # crested owl helm
    b.turn((0,4.4,0),[(.35,0),(.316,.34),(.48,.67),(.422,.98),(.197,1.157)],deep,M,10)
    with b.at((0,5.074,0),(8,-17,0)):
        b.loft([((0,-.48,0),.245,.268),((0,.02,0),.477,.438),((0,.316,0),.409,.393),((0,.54,0),.159,.219)],M,mid,9,False)
        for s in mirror(b):
            b.cut([(.159,.216),(.433,.169),(.716,.917),(.351,.556)],0,.261,brass,M)
            b.cut([(.02,.01),(.413,.224),(.401,-.133),(.207,-.426)],.323,.214,deep,M)
            if not b.lod:
                b.beam((.009,.049),(.49,.274),.123,.165,pale,M,.441)
                b.cut([(.096,-.023),(.35,.075),(.294,.128),(.093,.061)],.483,.047,'ffce64',P,.94)
                for j in range(3):
                    b.cut([(.25+j*.099,-.16+j*.07),(.47+j*.049,.064+j*.08),(.37+j*.073,-.444+j*.097)],.196,.22,patina,M)
        b.gem(0,-.086,.49,.235,.677,.159,brass,M)
        b.gem(0,.381,.34,.224,.632,.16,brass,M)
        if not b.lod:
            b.turn((0,0,0),[(.488,.099),(.478,.175)],brass,M,10,cap=False)
            b.gem(0,.014,-.475,.292,.478,.115,brass,M)
            b.gem(0,.014,-.544,.172,.311,.066,deep,M)
            b.gem(0,.381,.44,.096,.346,.045,'ffb73b',P,.75)
    # shield of folded wings
    with b.at((1.07,2.861,.846),(-9,18,-5)):
        for k,z,t in ((1,0,brass),(.89,.111,deep)):
            with b.at((0,0,z),k=k):
                b.cut([(-.812,.774),(0,1.142),(.812,.774),(.73,-.26),(0,-1.32),(-.73,-.26)],0,.203,t,M)
        if b.lod:b.gem(0,-.01,.297,.404,1.936,.144,brass,M)
        if not b.lod:
            for s in mirror(b):
                for j in range(3):
                    y=.21-j*.276
                    b.cut([(.106,y),(.61-j*.056,y+.414),(.56-j*.05,y+.12),(.126,y-.24)],.218,.09,patina,M)
                for j in range(3):b.stud(.696,.61-j*.364,.188,.052)
            b.gem(0,-.01,.297,.404,1.936,.144,brass,M)
            b.disk(0,.136,.401,.316,.177,mid,M)
            b.gem(0,.136,.52,.279,.459,.081,brass)
    # road light
    b.lamp((-1.584,3.44,.755),.377,'ffb137')
    if b.lod:b.block(-1.59,4.09,.754,.166,.62,.17,brass,M)
    if not b.lod:
        b.rod((-1.59,4,.754),(-1.59,4.23,.754),.084,brass,M)
        b.turn((-1.584,3.44,.755),[(.438,-.394),(.438,-.333)],brass,M,10,cap=False)
        b.turn((-1.584,3.44,.755),[(.14,.584),(.152,.664)],brass,M,8)
        b.ring(-1.59,4.219,.754,.26,.061,.081,brass,M,10)
        for j in range(6):
            with b.at((-1.584,3.44,.755),(0,60*j,0)):
                b.rod((0,-.42,.37),(0,.394,.37),.037,brass,M,5)
        b.gem(-1.58,2.76,.748,.174,.465,.169,brass)

jobs['statue']=(statue,0.79,6000)
if __name__=='__main__':
    if '--proof' in sys.argv:proof()
    else:build()
