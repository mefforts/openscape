"""The cider country. Run in background Blender, optionally -- barn mill ..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from math import pi, sin, cos, atan2, degrees, hypot, sqrt
from kit import B, np, norm, hexc

W,P,M,F,G,S,H='planks','paint','brushed','fabric','gold','flagstone','thatch'
oak,wood,dark='f7c184','c48155','8f5141'
ink,iron,brass='442f37','394055','ffbd50'
cream,red,rust,teal,blue='ffecbf','c54431','942f29','299c93','21536a'
hay,straw,light='ffbd42','ffe17e','ffae43'
stone,ash='d8c6a7','948c87'
sides=(-1,1)
jobs={}

def asset(name,budget,ao):
    def assign(fn):
        jobs[name]=(fn,budget,ao)
        return fn
    return assign

class Farm(B):
    def boxy(b,x,y,z,w,h,d,t,l=W,k=1,v=0,e=0):
        b.box((x,y,z),(w,h,d),l,t,v,emit=e,taper=k)
    def beam(b,a,c,w,d,t=wood,z=0,l=W,ext=.008):
        x,y=a
        u,v=c
        with b.at(((x+u)/2,(y+v)/2,z),(0,0,degrees(atan2(v-y,u-x)))):
            b.boxy(0,0,0,hypot(u-x,v-y)+ext,w,d,t,l)
    def rod(b,a,c,r,t,l=W,n=5,end=None,cap=True):
        b.cyl(a,c,r,end,l,t,n,False,cap=cap)
    def turn(b,p,prof,t,l=M,n=8,cap=True,phase=0,e=0):
        # Bottom to top, optionally returning down the inside of a hollow part.
        v=[(p[0]+r*cos(a),p[1]+h,p[2]+r*sin(a)) for r,h in prof
           for a in np.arange(n)*(2*pi/n)+phase]
        f=[(i+j,i+n+j,i+n+(j+1)%n,i+(j+1)%n)
           for i in range(0,len(v)-n,n) for j in range(n)]
        if cap:f.extend([tuple(range(n)),tuple(range(len(v)-1,len(v)-n-1,-1))])
        b.poly(v,f,l,t,orient=False,emit=e)
    def disc(b,x,y,z,r,d,t,l=M,n=8,e=0):
        with b.at((x,y,z),(90,0,0)):
            b.turn((0,0,0),[(r,-d/2),(r,d/2)],t,l,n,e=e)
    def cut(b,q,z,d,t,l=W,e=0):
        with b.at((0,0,z)):b.extr(q,d,l,t,emit=e)
    def face(b,q,t,l=P,e=0,two=False):
        f=tuple(range(len(q)))
        b.poly(q,[f],l,t,orient=False,emit=e)
        if two:b.poly(np.array(q)-.002*norm(np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]))),[f[::-1]],l,t,orient=False,emit=e)
    def patch(b,x,y,z,w,h,t,l=P,e=0):
        b.face([(x+w*u/2,y+h*v/2,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],t,l,e)
    def lamp(b,x,y,z,r=.19):
        with b.at((x,y,z),k=r):
            b.turn((0,0,0),[(.65,-1.24),(1,.25),(.89,.9)],light,P,6,e=.88)
            b.turn((0,0,0),[(1.3,.9),(.45,1.66)],iron,M,6)
            b.turn((0,0,0),[(.42,-1.68),(.93,-1.1)],brass,G,6)
            b.mark('warm',(0,0,1.4))

def mirror(b):
    for s in sides:
        with b.at(k=(s,1,1)):yield s

def build():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for name,(fn,budget,ao) in jobs.items():
        if args and name not in args:continue
        b=Farm(117)
        fn(b)
        groups=(b.k,b.detv,b.farv)
        counts=[sum(len(d['p']) for ds in g.values() for d in ds) for g in groups]
        p=np.vstack([d['p'].reshape(-1,3) for g in groups[:2] for ds in g.values() for d in ds])
        print(name,counts,'bounds',p.min(0).round(3),p.max(0).round(3),'left',budget-sum(counts),flush=True)
        assert counts[2] and sum(counts)<=budget and np.isfinite(p).all(),name
        if name in plots:
            assert counts[2]<=60 and bool(b.col)==(name=='pumpkin')
            assert abs(p[:,0]).max()<=6.00001 and abs(p[:,2]).max()<=2.00001
        if name=='mill_sails':
            assert not b.col and p[:,2].min()+HUB[2]>3.65
        if name in ('wall','fence','gate','vines'):
            assert np.allclose(p[:,0].min(),-p[:,0].max())
        for g in groups:
            for ds in g.values():
                for part in ds:
                    assert all(np.isfinite(part[k]).all() for k in ('p','n','uv','u2','c'))
        b.save('fa_'+name,ao,24,ground=name!='mill_sails')

def sheaf(b,x,y,z,w=1.8,h=1.04,d=1.17,t=hay):
    with b.at((x,y,z)):
        b.extr([(-w/2,.11),(.14-w/2,0),(w/2-.11,0),(w/2,.1),(w/2,h-.18),(w/2-.17,h),(.18-w/2,h),(-w/2,h-.16)],d,H,t)
        for s in sides:
            x=s*w*.29
            for a,c in (((0,d/2+.012),(h+.011,d/2+.012)),((h+.011,d/2+.012),(h+.011,-d/2-.012)),((h+.011,-d/2-.012),(0,-d/2-.012))):
                b.face([(x-.05,*a),(x+.05,*a),(x+.05,*c),(x-.05,*c)],'a96330',F)

@asset('barn',6000,2.)
def barn(b):
    # Broad front with bent rafters. Half loft leaves the wagon bay open.
    path=[(0,9.52),(1.6,9.28),(3.05,8.74),(4.22,7.86),(5.34,6.43),(6.42,5.45),(7.59,4.83),(8.74,4.57)]
    def gable(back):
        if back:
            b.boxy(0,2.32,0,16,4.64,.32,red,P)
        else:
            for s in sides:b.boxy(5.4*s,2.32,0,5.2,4.64,.32,red,P)
        for i in range(len(path)-1):
            x,y=path[i]
            u,v=path[i+1]
            for s in sides:
                b.cut([(x*s,4.62),(u*s,4.62),(u*s,v-.09),(x*s,y-.09)],0,.31,rust if i%2 else red,P)
    for rear in (False,True):
        with b.at((0,0,-5.34 if rear else 5.34),(0,180 if rear else 0,0)):
            gable(rear)
            b.boxy(0,4.54,.18,16.35,.38,.39,oak)
            b.boxy(0,4.31,.22,16.3,.13,.3,dark)
            if rear:
                b.colbox((0,4,0),(16,8,.3))
                b.boxy(0,.35,0,16,.7,.55,ash,'cobble')
                b.disc(0,6.72,.21,1.24,.26,wood,W,12)
                b.disc(0,6.72,.36,.95,.12,light,P,12,.62)
                for i in range(4):
                    with b.at((0,6.72,.46),(0,0,i*45)):b.boxy(0,0,0,.12,2,.11,dark)
            for s in mirror(b):
                if not rear:
                    b.colbox((5.4,2.25,0),(5.2,4.5,.33))
                    b.boxy(5.4,.36,0,5.2,.72,.55,ash,'cobble')
                for x in (2.96,7.81):
                    b.boxy(x,2.36,.14,.37,4.71,.54,cream,W)
                    b.boxy(x,.36,.14,.56,.76,.68,stone,S,.83)
                b.boxy(2.94,6.53,.19,.3,4.18,.3,oak)
                b.beam((3,4.69),(4.71,7.14),.26,.23,cream,.23)
                b.beam((3,6.16),(5.5,6.16),.2,.25,oak,.2)
                if rear:
                    for x,w in ((0,2.96),(2.96,4.83)):
                        b.beam((x,.73),(x+w,4.39),.26,.18,oak,.2)
                        b.beam((x,4.39),(x+w,.73),.26,.15,oak,.24)
                else:
                    # Heavy swung doors with ivory rails, black iron straps.
                    with b.at((2.96,0,.39),(0,-26,0)):
                        with b.collide():b.boxy(1.41,2.17,0,2.82,4.12,.21,rust,P)
                        for j in range(5):
                            b.boxy(.29+.56*j,2.18,.105,.535,3.91,.075,[red,'dc5436','bc3528'][j%3],P)
                        for x in (.12,2.7):b.boxy(x,2.16,.14,.23,4.11,.16,cream,W)
                        for y in (.27,4.06,2.16):b.boxy(1.42,y,.145,2.8,.22,.17,cream,W)
                        for y in (.4,3.94):
                            b.beam((.21,y),(2.65,2.16),.2,.13,cream,.155)
                            b.cut([(-.11,y-.1),(1.07,y-.07),(1.32,y),(1.07,y+.07),(-.11,y+.1)],.251,.06,iron,M)
                            with b.detail():
                                for x in (.2,1):b.disc(x,y,.29,.055,.034,brass,G,5)
                        b.boxy(2.61,2.16,.27,.29,.47,.12,iron,M)
                        b.disc(2.61,2.16,.37,.11,.14,brass,G)
                    b.boxy(6.78,3.16,.41,.18,.18,.62,wood)
                    b.lamp(6.78,2.7,.68,.205)
                    with b.at((2.33,0,0),(0,90,0)):
                        b.beam((-.23,4.28),(-1.28,4.84),.24,.25,wood)
            if not rear:
                b.colbox((0,6.54,0),(5.6,4,.33))
                b.boxy(0,6.32,.19,4.23,3.37,.14,ink)
                for s in sides:
                    b.boxy(2.08*s,6.45,.29,.29,3.53,.3,cream,W)
                    b.beam((1.94*s,7.09),(1*s,8),.21,.22,wood,.36)
                b.boxy(0,8.09,.32,4.67,.31,.4,oak)
                b.boxy(0,4.84,.69,5.21,.28,1.55,wood)
                sheaf(b,-1,4.97,.77)
                sheaf(b,1,4.97,.71,t=straw)
                sheaf(b,.38,6.01,.66,t='f5a83e')
                b.boxy(0,8.28,1.56,.43,.43,3.41,wood,v=.06)
                b.rod((0,7.83,.32),(0,8.21,2.21),.15,oak)
                for z in (.68,2.91):b.boxy(0,8.28,z,.48,.51,.17,iron,M)
                with b.at((0,7.92,2.95),(0,90,0)):
                    b.disc(0,0,0,.34,.49,iron,M,10)
                    b.disc(0,0,0,.15,.61,brass,G)
                b.rod((0,7.99,3.25),(0,5.76,3.25),.06,oak,F)
                b.turn((0,5.55,3.25),[(.12,0),(.2,.2),(.1,.35)],iron,M,6)
                with b.detail():
                    b.loft([((x,y,3.25),r,r) for x,y,r in [(0,5.59,.07),(-.08,5.31,.07),(.12,5.25,.07),(.26,5.45,.016)]],M,brass,5,False)
    for s in mirror(b):
        with b.at((7.84,0,0),(0,90,0)):
            with b.collide():b.boxy(0,2.29,0,10.69,4.65,.32,red,P)
            b.boxy(0,.35,0,10.71,.71,.53,ash,'cobble')
            b.boxy(0,4.44,.14,11,.34,.48,oak)
            for x in (-3.53,0,3.53):
                b.boxy(x,2.72,.2,2.34,1.52,.22,dark)
                b.boxy(x,2.72,.33,1.98,1.16,.07,light,P,e=.64)
                b.boxy(x,1.97,.33,2.49,.2,.48,oak)
                for u in (-.5,0,.5):b.boxy(x+u,2.76,.39,.12,1.27,.1,wood)
            for x in sides:
                b.boxy(1.76*x,2.28,.18,.29,4.52,.34,cream,W)
                b.beam((1.76*x,3.1),(2.87*x,4.4),.21,.23,oak,.24)
        for j,((x,y),(u,v)) in enumerate(zip(path,path[1:])):
            def course(z,d,a,h,t,l):
                verts=[(X,Y+dy,Z) for Z in (z-d/2,z+d/2) for X,Y,dy in
                       ((x,y,a),(u,v,a),(u,v,h),(x,y,h))]
                faces=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6)]
                if j==6:faces.append((1,2,6,5))
                b.poly(verts,faces,l,t)
            course(0,12.35,-.23,.19,['396577','396479','345775','304f69','335776','396478','417486'][j],'slate')
            for z in sides:
                course(6.19*z,.34,-.36,.09,wood,W)
                course(6.2*z,.37,.08,.25,cream,W)
                course(3.95*z,.14,.17,.26,teal,M)
        b.boxy(8.56,4.39,0,.31,.29,12.46,oak)
        for z in (-3.6,0,3.6):
            with b.collide():b.boxy(3.32,2.29,z,.4,4.6,.42,wood)
            b.beam((3.32,3.18),(2,4.49),.29,.36,oak,z)
            if not z:b.boxy(3.32,4.28,0,.33,.37,10.7,dark)
            b.beam((3.32,4.51),(0,8.93),.28,.35,wood,z)
        for j in range(3):
            with b.at((s*.11,0,-3.4+3.16*j),(0,5-j*6,0)):
                for i in range(3-j%2):sheaf(b,4.51,i*1.04,0,t=straw if i==1 else hay)
        b.colbox((4.51,1.4,-.25),(2.02,2.8,7.58))
    for s in sides:
        b.boxy(1.86*s,4.02,3.62,.11,.76,.11,iron,M)
        b.lamp(1.86*s,3.36,3.62,.18)
    for j in range(3):
        for i in range(2+(j==1)):sheaf(b,1.86*(j-1),i*1.04,-4.4,t=straw)
    b.colbox((0,1.12,-4.4),(5.52,2.24,1.19))
    with b.collide():b.boxy(0,4.55,-2.72,15.64,.26,5.1,wood)
    b.boxy(0,4.47,3.59,15.9,.33,.42,oak)
    b.boxy(0,9.56,0,.56,.4,12.86,teal,M)
    # Tie plates
    with b.detail():
        for s in sides:
            for z in sides:
                b.boxy(2.95*s,4.52,5.738*z,.47,.5,.072,iron,M)
                with b.at((2.95*s,4.52,5.79*z),(0,0,45)):
                    b.boxy(0,0,0,.19,.19,.07,brass,G)
    # Mortised overhang brackets beneath the long eaves
    for s in mirror(b):
        for z in (-5.28,-1.76,1.76,5.28):
            b.beam((7.94,3.73),(8.56,4.36),.2,.26,wood,z)
    # Louvered cupola
    with b.at((0,9,-1.6)):
        b.boxy(0,.89,0,2,1.78,2,dark,k=.89)
        for i in range(4):
            with b.at(r=(0,90*i,0)):
                b.boxy(.89,1.13,.9,.2,1.45,.21,cream)
                for j in range(3):b.boxy(0,.94+.27*j,.957,1.66,.14,.16,oak)
        b.turn((0,0,0),[(1.94,1.8),(1.94,2),(.92,2.42),(.14,3.21)],teal,'slate',4,phase=pi/4)
        b.rod((0,3,0),(0,4.21,0),.075,brass,G)
        b.cut([(-1,3.81),(-.48,3.52),(-.48,4.1)],0,.11,brass,G)
        b.boxy(.14,3.8,0,1.45,.11,.11,brass,G)
        b.cut([(.47,3.78),(.91,3.51),(.91,4.12)],0,.11,brass,G)
    with b.far():
        b.boxy(0,2.3,0,16,4.6,11,red,P)
        b.patch(0,2.25,5.52,5.6,4.5,ink)
        for s in sides:
            b.boxy(5.48*s,2.21,6.682,.19,3.99,.077,cream)
            b.boxy(4.26*s,2.22,6.676,2.64,.217,.096,cream)
        b.boxy(0,4.5,0,16.4,.37,11.4,oak)
        b.boxy(0,6.4,0,4,3.1,11.6,dark)
        b.boxy(0,5.26,5.95,3.7,1.04,1.3,hay,H)
        b.boxy(0,8.3,6.72,.39,.38,3.72,wood)
        b.boxy(0,10,-1.6,1.91,1.7,1.91,oak)
        b.boxy(0,11.45,-1.6,2.7,1.4,2.7,teal,M,.07)
        for s in mirror(b):
            b.boxy(4.28,2.2,6.08,2.65,4.15,1.14,rust,P)
            b.boxy(2.96,2.24,5.8,.4,4.45,.3,cream)
            for z in (-3.53,0,3.53):b.boxy(8,2.7,z,.12,1.2,1.98,light,P,e=.64)
            for j,k in [(0,2),(2,3),(3,5),(5,7)]:
                x,y=path[j]
                u,v=path[k]
                b.cut([(x,4.5),(u,4.5),(u,v),(x,y)],0,11,red,P)
                b.beam(path[j],path[k],.39,12.5,'356076',0,'slate',.12)





HUB=(0,9.44,4.08)
def arch(b,w,h,d,z,t,l,e=0):
    r=w/2
    b.cut([(-r,0),(r,0)]+[(r*cos(i*pi/6),h-r+r*sin(i*pi/6)) for i in range(7)],z,d,t,l,e)
def pennant(b,p,s=1):
    with b.at(p,k=s):
        b.rod((0,-.32,0),(0,1.16,0),.067,brass,G)
        b.turn((0,1.13,0),[(.07,0),(.14,.09),(.03,.24)],brass,G,6)
        for x,X,y,Y,z,Z,t in ((0,.23,.9,.94,0,-.04,hay),(.23,.85,.94,.75,-.04,.23,red),(.85,1.38,.75,.83,.23,.18,'df5330')):
            b.face([(x,y-.46,z),(X,Y-.46,Z),(X,Y,Z),(x,y,z)],t,F,two=True)
        for a in (0,.31):
            b.face([(1.38,.37+a,.18),(2.06-a,.13+a*1.44,-.1),(1.38,.59+a*.78,.18)],red,F,two=True)

@asset('mill',5000,1.6)
def mill(b):
    c=(0,0,0)
    def band(prof,t,l=W,n=16,cap=False):
        b.turn(c,prof,t,l,n,cap,pi/n)
    with b.collide():
        band([(3.06,-.08),(2.84,.85),(2.26,5.06),(1.97,8.41)],'ffe7bf','castle',cap=True)
    band([(3.18,-.07),(3.12,.54),(2.94,.8)],ash,'cobble')
    band([(3.01,.61),(3.02,.79),(2.84,.98)],stone,S)
    band([(2.58,3.28),(2.6,3.47),(2.45,3.58)],wood)
    band([(2.33,5.13),(2.29,5.52)],rust,P)
    band([(2.11,7.97),(2.35,8.24),(2.35,8.55)],wood)
    band([(2.4,8.43),(2.4,8.59)],oak)
    # Two laps of shingles over a swollen timber cap
    band([(2.29,8.5),(2.25,9.97),(1.6,10.86)],red,P,12,True)
    band([(2.76,9.95),(2.76,10.18),(2.11,10.71),(1.56,11.32)],blue,'slate',16,True)
    band([(2.79,10.04),(2.79,10.18)],teal,M)
    band([(1.97,11.04),(1.31,11.64),(.69,11.91),(.27,12.26)],'317886','slate',16,True)
    band([(.45,12.09),(.38,12.29),(.13,12.52)],brass,G,8,True)
    pennant(b,(0,12.36,0),.65)
    for j in range(12):
        with b.at(r=(0,30*j,0)):
            b.boxy(0,9.24,2.19,.18,1.62,.24,oak)
            if j%3:
                with b.at(r=(0,15,0)):
                    b.beam((-.55,8.58),(.55,9.88),.15,.2,oak,2.2)
    # Tapered footings and brass pins on the handrail
    for i in range(4):
        with b.at(r=(0,45+i*90,0)):
            with b.at((0,0,2.84),(-8,0,0)):
                b.boxy(0,1.35,0,.65,2.8,.63,stone,'castle',.59)
                b.boxy(0,2.76,0,.49,.24,.53,ash,S,.72)
                b.boxy(0,.39,0,.81,.82,.86,ash,S,.8)
    with b.detail():
        for j in range(16):
            with b.at(r=(0,22.5*j+11.25,0)):
                b.patch(0,6.1,3.51,.091,.093,brass,G)
    # Picked-out limestone amongst the coursed masonry
    for i in range(16):
        with b.at(r=(0,i*22.5,0)):
            for y in ((1.26,2.94) if i%3 else (1.56,1.91,2.85)):
                if not i:continue
                with b.at((0,y,2.9-.136*y),(-8,0,0)):
                    b.boxy(b.r.uniform(-.32,.32),0,0,b.r.uniform(.34,.72),.265,.14,b.r.choice([stone,'ecd6ac','f6eccd']),S,.93)
            if i%4:
                y=7.59 if i%2 else 5.94
                with b.at((0,y,2.48-.086*y),(-5,0,0)):
                    b.boxy(.13,0,0,.48,.265,.12,stone,S)
    # Journal and axle
    b.boxy(0,9.36,2.29,1.61,1.61,.73,dark,v=.13)
    b.disc(0,9.44,2.71,.74,.34,iron,M,12)
    b.disc(0,9.44,3.27,.38,1.38,wood,W,10)
    for z in (2.96,3.66):b.disc(0,9.44,z,.48,.16,brass,G,10)
    b.mark('hub',HUB)
    with b.collide():band([(3.51,4.84),(3.62,5.12)],wood,W,16,True)
    band([(3.63,5.01),(3.64,5.13)],oak)
    for y,t in [(5.51,wood),(6.11,red)]:
        r=3.49
        band([(r-.14,y-.073),(r,y-.073),(r,y+.073),(r-.14,y+.073),(r-.14,y-.073)],t,P if y>6 else W)
    for j in range(16):
        with b.at(r=(0,22.5*j+11.25,0)):
            b.boxy(0,5.63,3.41,.14,1.23,.16,oak)
            if j%2==0:
                with b.at(r=(0,11.25,0)):
                    for s in sides:b.beam((0,5.15),(.61*s,5.98),.105,.128,oak,3.34)
            if j%2==0 or j in (3,7,11,15):
                with b.at(r=(0,90,0)):
                    b.beam((-2.42,3.48),(-3.39,4.92),.224,.25,dark)
            if j%2==0:
                b.boxy(0,6.27,3.41,.23,.19,.23,brass,M,.65)
    # Deep sills and amber arched lights on the inward leaning walls
    for level in range(2):
        for ang in ([67.5,135,225,292.5] if not level else [0,90,180,270]):
            with b.at(r=(0,ang,0)):
                if ang==180:
                    with b.at((0,5.11,2.14),(-5,0,0)):
                        arch(b,1.52,2.55,.33,0,dark,W)
                        arch(b,1.19,2.36,.14,.19,teal,P)
                        b.disc(.35,1,.28,.1,.16,brass,G)
                        b.disc(0,1.79,.28,.28,.1,light,P,8,.71)
                    continue
                with b.at((0,5.92,2.13) if level else (0,1.62,2.72),(-5 if level else -8,0,0)):
                    arch(b,1.24,1.77,.28,0,dark,W)
                    arch(b,.9,1.57,.085,.16,light,P,.79)
                    b.boxy(0,.68,.24,.115,1.71,.11,wood)
                    b.boxy(0,.96,.237,1.05,.12,.12,wood)
                    b.boxy(0,0,.13,1.45,.23,.48,stone,S,.91)
    with b.at((0,.09,2.83)):
        arch(b,2.29,3.12,.64,0,stone,S)
        arch(b,1.9,2.86,.26,.31,dark,W)
        arch(b,1.58,2.65,.18,.42,teal,P)
        for i in range(7):
            with b.at((0,1.95,.33),(0,0,30*i)):
                b.cut([(.96,-.237),(1.22,-.293),(1.22,.293),(.96,.237)],0,.21+(i==3)*.16,oak if i==3 else 'f5ddbc',S)
        for s in sides:
            for j in range(4):b.boxy(1.1*s,.23+.48*j,.32,.36,.46,.35,stone if j%2 else 'e4d4bb',S)
            b.boxy(1.55*s,2.28,-.13,.15,.17,1.69,wood)
            b.lamp(1.55*s,1.9,.62,.19)
            with b.at((1.55*s,0,0),(0,90,0)):
                b.beam((.96,1.64),(-.39,2.26),.14,.15,wood)
        for y in (.44,1.53):b.boxy(-.35,y,.545,.94,.15,.09,iron,M)
        b.disc(.49,1.05,.58,.13,.19,brass,G)
        b.disc(0,2.02,.53,.38,.12,iron,M)
        b.disc(0,2.02,.61,.285,.08,light,P,8,.7)
        b.boxy(0,2,.68,.07,.59,.07,wood)
        b.boxy(0,0,.58,2.49,.22,.93,ash,S,.92)
        b.colbox((0,1.45,.27),(2.29,2.9,.53))
    with b.far():
        band([(3.13,0),(1.91,8.46)],'ffe7bf','castle',10,True)
        band([(3.51,4.84),(3.62,5.15)],wood,W,10,True)
        band([(3.49,5.96),(3.49,6.16)],red,P,10)
        band([(2.37,8.27),(2.23,10.2)],red,P,10,True)
        band([(2.83,10),(1.46,11.57),(.09,12.56)],blue,'slate',10,True)
        b.boxy(0,9.44,2.98,.8,.8,1.91,wood)
        b.boxy(0,1.34,2.98,1.89,2.68,.71,teal,P)
        for i in range(4):
            with b.at(r=(0,90*i,0)):
                b.boxy(0,5.59,3.37,.17,1.12,.18,oak)
                with b.at((0,6.61,2.16),(-8,0,0)):
                    b.boxy(0,0,-.116,.98,1.52,.343,dark)
                    b.patch(0,0,.071,.83,1.31,light,P,.74)
                with b.at(r=(0,67.5,0)):
                    with b.at((0,2.31,2.8),(-8,0,0)):
                        b.boxy(0,0,-.137,.98,1.54,.4,dark)
                        b.patch(0,0,.08,.86,1.42,light,P,.74)

@asset('mill_sails',1200,.7)
def sails(b):
    # Hub is local zero. Each leech billows out ahead of its spar.
    for i in range(4):
        with b.at(r=(0,0,31+90*i)):
            b.boxy(0,3.14,0,.32,6.61,.28,wood,W,.54)
            b.boxy(-.16,3.97,-.02,.103,5.11,.14,oak)
            for j in range(8):
                y=1.52+.682*j
                r=.86+.123*y
                b.boxy((r-.34)*.5,y,-.09,r+.34,.104,.12,oak)
            for y in (.81,1.22,6.16):
                b.boxy(0,y,0,.39 if y<2 else .25,.17,.35 if y<2 else .26,brass if y!=1.22 else iron,M)
            def at(u,y):
                return (.06+(.72+.123*y)*u,y-.12*u,.011+.325*sin(pi*u)-.041*u)
            for a,d,t in [(1.55,2,red),(2,2.14,hay),(2.14,5.47,cream),(5.47,5.79,teal),(5.79,6,cream),(6,6.31,red)]:
                for k in range(3):
                    u=k/3
                    v=(k+1)/3
                    b.face([at(u,a),at(v,a),at(v,d),at(u,d)],t,F,two=True)
            b.rod(at(1,1.53),at(1,6.32),.046,wood,W,4,cap=False)
    b.disc(0,0,0,.72,.64,iron,M,12)
    b.disc(0,0,.32,.57,.18,brass,G,12)
    b.disc(0,0,.46,.41,.17,red,P,8)
    b.disc(0,0,.56,.225,.16,brass,G,6)
    with b.far():
        b.disc(0,0,0,.66,.69,iron,M,6)
        for i in range(4):
            with b.at(r=(0,0,31+90*i)):
                b.boxy(0,3.21,0,.25,6.42,.22,wood)
                for a,d,t in ((1.55,5.9,cream),(5.9,6.31,red)):
                    b.face([at(0,a),at(1,a),at(1,d),at(0,d)],t,F,two=True)
def ridge(b,z,profile,t,l='dirt',n=1,wave=0):
    # Ordered from +Z to -Z, with periodic end heights for adjacent plots
    def row(i):
        return [(-6+12*i/n,y+wave*sin(2*pi*i*5/n+z)*min(1,y/.4),z+r) for r,y in profile]
    for i in range(n):
        a,c=row(i),row(i+1)
        for j in range(len(a)-1):
            b.face([a[j],c[j],c[j+1],a[j+1]],t[j] if isinstance(t,list) else t,l)

def spike(b,x,y,z,dx,h,dz,r,t,n=4,l=P):
    # A folded spear with a bright tip
    v=[(x,y,z),(x+dx,y+h,z+dz)]+[(x+.64*dx+r*cos(i*2*pi/n),y+.64*h,z+.64*dz+r*sin(i*2*pi/n)) for i in range(n)]
    b.poly(v,[(j,2+i,2+(i+1)%n) for i in range(n) for j in (0,1)],l,t)

def leaf(b,x,y,z,w,h,r,a,t):
    c,s=cos(a),sin(a)
    v=[(x,y,z),(x+c*r*.55-s*w,y+h,z+s*r*.55+c*w),(x+c*r,y+h*.72,z+s*r),(x+c*r*.55+s*w,y+h,z+s*r*.55-c*w)]
    b.face(v,t,P,two=True)

plots={'wheat':(4,15,1.03,'efb33c'),'lavender':(4,13,.64,'966abc'),
       'corn':(4,10,1.47,'92b538'),'cabbage':(4,9,.49,'7bbe58'),
       'pumpkin':(3,6,.54,'f48325')}
def plot(b,name):
    rows,n,height,t=plots[name]
    u=2/rows
    rng=b.r.uniform
    for j in range(rows):
        z=-2+u*(1+2*j)
        ridge(b,z,[(u,.012),(.66*u,.132),(-.66*u,.132),(-u,.012)],['995532','af6740','874729'])
        with b.far():
            ridge(b,z,[(u,.012),(0,.12),(-u,.012)],'995533')
            width={'corn':.39,'pumpkin':.35,'cabbage':.45}.get(name,.56)
            cross=[(u*width*1.36,.06),(u*width,height),(-u*width,height),(-u*width*1.36,.06)]
            ridge(b,z,cross,t)
            for s in sides:
                b.face([(6*s,y,z+r) for r,y in cross[::-s]],t)
        if name in ('wheat','lavender'):
            wheat=name=='wheat'
            ridge(b,z,[(.26,.09),(0,.84 if wheat else .43),(-.26,.09)],
                  ['db9823','cb8b1e'] if wheat else ['785598','8665ba'],P,7,.115)
            for s in sides:
                b.face([(6*s,.09,z+s*.26),(6*s,.09,z-s*.26),(6*s,(.84 if wheat else .43)+.115*sin(z),z)],t)
        for i in range(n):
            x=-6+(i+.5)*12/n
            if name in ('wheat','lavender'):
                # Open-rooted tapered blades with a painted gradient from foot to ear
                for k in range(4 if wheat else 6):
                    side=(-1)**k
                    X=x+rng(-.18,.17)
                    Z=z+rng(.025,.23)*side
                    R=rng(.122,.162) if wheat else rng(.09,.146)
                    Y=rng(.87,1.39) if wheat else rng(.62,1.04)
                    a=rng(-pi,pi)
                    tip=(X+rng(-.04,.15),Y,Z+side*rng(.08,.25))
                    foot=[(X+R*1.35*cos(a+m*2*pi/3),.106,Z+R*sin(a+m*2*pi/3)) for m in range(3)]
                    V=[[foot[m],tip,foot[(m+1)%3]] for m in range(3)]
                    base=hexc('cf8114' if wheat else '745294')
                    flower=hexc(b.r.choice([straw,'ffd035','ffbb23','ffe076'] if wheat else ['e397ff','9d59ed','c873ff','b463ff']))
                    b.tri(V,None,None,P,np.array([[base,flower,base]]*3))
                    if wheat and k==0:
                        spike(b,tip[0]-.026,Y-.12,min(1.924,tip[2]),.09,.37,.016,.075,'ffe06c',3)
                for side in ((1,) if wheat else sides):
                    a=x+rng(-.108,.108)
                    Z=z+.24*side
                    y=rng(.66,1.03) if wheat else rng(.43,.63)
                    b.face([(a-.19,.118,Z),(a+.19,.118,Z),(a+.08,y,Z+side*.185)],hay if wheat else '548861',P,two=True)
            elif name=='cabbage':
                with b.at((x+rng(-.08,.08),.1,z+rng(-.04,.04)),(0,rng(0,360),0),rng(.93,1.04)):
                    b.turn((0,0,0),[(.18,0),(.327,.255),(.212,.452)],b.r.choice(['afe45b','90d763','b8e86b']),P,5,False)
                    b.face([(.212*cos(k*2*pi/5),.452,.212*sin(k*2*pi/5)) for k in reversed(range(5))],'ceef82')
                    for k in range(3):leaf(b,0,.024,0,.305,.27+.038*k,.47,k*2.094,'489755' if k else '77bf48')
            elif name=='corn':
                with b.at((x+rng(-.093,.093),.1,z),(0,rng(0,360),0),rng(.85,1.01)):
                    b.rod((0,0,0),(0,1.74,0),.084,'93b72f',P,3,.031,False)
                    for k in range(4):
                        leaf(b,0,.24+.31*k,0,.185,.42,.51,k*2.39,['539334','72ab27','9bcf3f','b0db49'][k])
                    spike(b,.055,.84,0,.18,.51,0,.119,'ffc327',3)
                    b.face([(-.08,1.58,0),(.13,1.76,0),(.04,2,0)],straw,P,two=True)
            else:
                with b.at((x+rng(-.22,.22),.113,z+rng(-.033,.033)),(0,rng(0,360),0),rng(.73,1.03)):
                    # Ribbed squash with alternating facets
                    for k in range(10):
                        def arc(i,r,h):
                            a=i*pi/5
                            r*=1 if i%2 else .86
                            return (cos(a)*r,h,sin(a)*r)
                        v=[(0,0,0),arc(k,.53,.214),arc(k+1,.53,.214),arc(k,.4,.583),arc(k+1,.4,.583),(0,.572,0)]
                        b.poly(v,[(0,1,2),(1,3,4,2),(3,5,4)],P,'ff9123' if k%2 else 'f56611',orient=False)
                    b.rod((0,.51,0),(.084,.84,.05),.098,'61732a',W,4,.06)
                    for k in range(2):leaf(b,0,.022,0,.31,.21,.6,k*pi,'56943d' if k%2 else '7bb438')
                    b.colbox((0,.28,0),(.74,.56,.74))
                for side in sides:
                    leaf(b,x,.15,z,.36,.27,.925,pi/2+side*1.02,'679333')

for crop in plots:
    asset(crop,1400,.47)(lambda b,crop=crop:plot(b,crop))
def ladder(b,p,angle,h,count,w=.7):
    with b.at(p,(angle,0,0)):
        for s in sides:b.boxy(s*w/2,h/2,0,.094,h,.14,oak)
        for j in range(count):
            b.boxy(0,(j+.74)*h/(count+.5),0,w+.128,.074,.105,wood)
        b.colbox((0,h/2,0),(w+.08,h,.13))

@asset('silo',2000,1)
def silo(b):
    origin=(0,0,0)
    for j in range(8):
        with b.at(r=(0,22.5+45*j,0)):
            b.turn((0,0,1.49),[(.36,-.035),(.216,.68)],ash,'cobble',7)
            b.turn((0,.57,1.49),[(.47,0),(.46,.15),(.28,.36)],stone,S,7)
            b.colbox((0,.46,1.49),(.51,.92,.52))
    with b.collide():
        b.turn(origin,[(1.86,.88),(2.03,1.15),(1.95,3.87)],oak,W,16,phase=pi/16)
    for y,r,col,h in [(.91,1.92,dark,.21),(1.24,2.075,iron,.18),(3.21,2.025,iron,.16),(3.66,2.08,red,.31)]:
        b.turn(origin,[(r,y),(r,y+h)],col,M if col==iron else W,16,False,pi/16)
    for i in range(8):
        with b.at(r=(0,45*i,0)):
            b.boxy(.74,2.46,1.83,.14,2.27,.18,wood)
            if i:
                b.boxy(0,2.58,1.96,.72,.85,.12,dark)
                for y in (2.42,2.69):b.boxy(0,y,2.046,.64,.118,.14,oak)
    b.boxy(0,2.31,2,1.37,1.83,.26,dark)
    b.boxy(0,2.31,2.15,1.11,1.63,.16,red,P)
    for y in (1.68,2.95):b.boxy(0,y,2.24,1.18,.16,.13,cream)
    b.beam((-.49,1.71),(.49,2.94),.14,.12,cream,2.23)
    b.boxy(0,1.39,2.27,1.5,.19,.81,wood)
    for s in sides:
        with b.at((s*.54,0,0),(0,90,0)):
            b.beam((-1.9,.97),(-2.61,1.33),.142,.15,dark)
    b.boxy(-.42,2.32,2.28,.35,.13,.105,iron,M)
    b.disc(-.46,2.32,2.38,.089,.124,brass,G,6)
    ladder(b,(0,.012,3.17),-21,1.58,4)
    b.turn(origin,[(2.41,3.79),(2.48,3.99),(1.41,4.81),(.21,5.79)],'367887','slate',16)
    for i in range(8):
        with b.at(r=(0,i*45,0)):b.rod((0,3.96,2.46),(0,5.81,.18),.051,teal,M,4,cap=False)
    b.turn(origin,[(2.45,3.71),(2.46,3.88)],red,P,16,False)
    for i in range(16):
        with b.at(r=(0,22.5*i+11.25,0)):
            b.cut([(-.204,3.78),(0,3.53),(.204,3.78)],2.33,.158,cream,W)
    b.turn(origin,[(2.5,3.86),(2.51,4.02)],teal,M,16,False)
    b.turn(origin,[(.44,5.64),(.24,5.89),(.09,6.15)],brass,G,8)
    with b.far():
        b.turn(origin,[(2,.87),(2,3.86)],oak,W,8)
        b.turn(origin,[(2.53,3.84),(.14,5.98)],'367887','slate',8)
        b.patch(0,2.28,2.09,1.26,1.76,red)
        for i in range(4):
            with b.at(r=(0,90*i,0)):b.boxy(0,.5,1.44,.55,1,.57,ash,S)

def blob(b,p,size,t,n=7,l=P):
    # Irregular dodecahedral cushions, each with its own highlight
    x,y,z=p
    w,h,d=size
    v=[(x,y-h,z),(x,y+h,z)]
    for j in sides:
        for i in range(n):
            a=pi*(2*i+.45*j)/n
            k=b.r.uniform(.81,1.08)
            v.append((x+w*k*cos(a),y+j*h*b.r.uniform(.28,.57),z+d*k*sin(a)))
    f=[]
    for i in range(n):
        a,c=2+i,2+(i+1)%n
        f.extend([(0,a,c),(a,c,a+n),(a+n,c,c+n),(1,a+n,c+n)])
    b.poly(v,f,l,t)

def apple(b,p,r,t,stem=False):
    b.turn(p,[(r*.54,-.87*r),(r,.17*r),(r*.69,.87*r)],t,P,5)
    if stem:
        x,y,z=p
        with b.detail():b.rod((x,y+.68*r,z),(x+.046,y+1.4*r,z),.022,dark,W,3,cap=False)

@asset('orchard',2500,.85)
def orchard(b):
    bark='bc7350'
    def limb(q,n=6):
        b.loft([(p[:3],p[3],p[3]) for p in q],'bark',bark,n,False)
    limb([(0,-.046,0,.47),(0,.14,0,.382),(-.18,.51,0,.29),(-.11,1.39,.08,.251),(.18,2.14,.03,.23),(.05,3.23,-.23,.149),(-.23,4.11,-.2,.09)],8)
    b.colbox((-.06,1.42,0),(.51,2.85,.51))
    for i in range(6):
        with b.at(r=(0,i*60,0)):b.rod((0,.39,0),(0,.03,b.r.uniform(.57,.89)),.21,bark,'bark',5,.046)
    for a,y,r in ((-73,1.39,1.56),(94,1.88,1.37),(21,2.12,1.11),(213,2.13,1.33),(144,2.54,1.21)):
        with b.at(r=(0,a,0)):
            limb([(0,y,0,.182),(-.14,y+.48,r*.69,.135),(0,3.22,r,.071)])
            b.rod((-.14,y+.49,r*.68),(.65,3.39,r*.71),.094,bark,'bark',5,.047)
    # Branches carry sprays of apples just under the outside of the crown.
    greens=['629f35','82b638','91c544','508b36','a4ce45']
    clumps=[(-.22,4.29,-.14,1.08,.78,4),(.81,3.95,.36,1,.75,2),(-1,3.73,.29,1.04,.86,1)]
    for i in range(9):
        a=i*2*pi/9+.19
        r=1.38+.16*sin(5*a)
        clumps.append((r*cos(a),3.18+.31*sin(3*a),r*sin(a),.94+.12*cos(a*4),.82,i%4))
    for i,(x,y,z,r,h,c) in enumerate(clumps):
        blob(b,(x,y,z),(r,h,r*.89),greens[c],6)
        a=atan2(z,x)
        for k in sides:
            t=a+.61*k
            X=x+.91*r*cos(t)
            Z=z+.81*r*sin(t)
            Y=y+h*(.24*k-.13)
            if i>2 and k<0:
                blob(b,(X-.23*cos(t),Y-.17,Z-.23*sin(t)),(.46,.39,.46),greens[(c+1)%4],5)
            apple(b,(X,Y+.035,Z),b.r.uniform(.154,.183),b.r.choice(['ff3825','d92221','ff6631']),True)
    with b.at((.57,0,0),(0,-11,0)):
        ladder(b,(0,.017,2.28),-23,3.36,9,.69)
    with b.at((-.96,0,1.23)):
        b.turn((0,0,0),[(.32,.02),(.45,.49),(.39,.49),(.31,.15)],oak,W,10)
        for y,r in ((.09,.35),(.42,.45)):b.turn((0,0,0),[(r,y),(r+.021,y+.07)],dark,W,10,False)
        for i in range(6):
            a=i*pi/3
            apple(b,(.27*cos(a),.5,.26*sin(a)),.138,red if i%2 else 'ffa225')
        apple(b,(0,.59,0),.15,'ea2522')
        b.loft([((.43*cos(i*pi/6),.46+.52*sin(i*pi/6),0),.033,.033) for i in range(7)],W,wood,4,False)
        b.colbox((0,.25,0),(.67,.5,.67))
    apple(b,(-.43,.12,1.66),.13,'e93b24')
    with b.far():
        b.rod((0,0,0),(0,3.42,0),.36,bark,'bark',5,.14)
        for x,y,z,r,h,c in clumps[::2]:blob(b,(x,y,z),(r*1.38,h*1.21,r*1.22),greens[c],5)
        for s in sides:b.rod((.17+.35*s,0,2.26),(.4+.35*s,3.09,1),.07,oak,W,4)
@asset('fence',200,.35)
def fence(b):
    # Half-bay at either end. Cut vertical joints through tilted timbers.
    for x in (-1.5,1.5):
        b.boxy(x,.68,0,.265,1.41,.25,wood,k=.84)
        b.boxy(x,1.42,0,.242,.122,.23,oak,k=.57)
        b.boxy(x,1.31,0,.24,.088,.24,iron,M)
    for j,y in enumerate((.48,1.09)):
        path=[(-3,y),(-1.5,y+.04*(1-j)),(.32,y-.06),(1.5,y+.04*j),(3,y)]
        for i,((x,h),(X,H1)) in enumerate(zip(path,path[1:])):
            v=[(u,y+a,z) for z in (.062,.196) for u,y,a in ((x,h,-.093),(X,H1,-.093),(X,H1,.093),(x,h,.093))]
            b.poly(v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6)]+([(0,3,7,4)] if i==0 else [(1,2,6,5)] if i==3 else []),W,oak if j else 'e6a262')
    with b.detail():
        for x in sides:
            for y in (.51,1.1):b.face([(1.5*x,y-.06,.199),(1.5*x+.062,y,.199),(1.5*x,y+.06,.199),(1.5*x-.062,y,.199)],iron,M)
    b.colbox((0,.62,.04),(6,1.25,.23))
    with b.far():
        for x in (-1.5,1.5):b.boxy(x,.71,0,.25,1.42,.24,wood)
        for y in (.48,1.09):
            b.face([(-3,y-.11,.153),(3,y-.11,.153),(3,y+.11,.153),(-3,y+.11,.153)],oak,W,two=True)

@asset('gate',300,.39)
def gate(b):
    for s in sides:
        x=1.352*s
        b.boxy(x,.735,0,.296,1.52,.291,wood,k=.89)
        b.boxy(x,1.52,0,.291,.15,.284,oak,k=.51)
        b.boxy(x,1.39,0,.28,.11,.29,iron,M)
        b.boxy(1.05*s,.725,.099,.152,1.14,.147,wood)
    for y in (.27,.72,1.17):
        b.boxy(0,y,0,2.34,.17,.123,oak)
        if y!=.72:b.boxy(-1.071,y,.169,.69,.114,.114,iron,M)
    b.beam((-1,.26),(1,1.17),.158,.147,wood,.09)
    b.boxy(1.21,1.09,.185,.55,.136,.12,iron,M)
    with b.detail():
        for y in (.27,1.17):
            for x in (-1.29,-.86):b.disc(x,y,.24,.046,.057,brass,G,5)
    b.disc(1.09,1.1,.29,.087,.138,brass,G,5)
    b.colbox((0,.71,0),(3,1.41,.24))
    with b.far():
        for s in sides:b.boxy(1.34*s,.755,0,.28,1.51,.28,wood)
        for y in (.27,.72,1.17):b.face([(-1.24,y-.1,0),(1.24,y-.1,0),(1.24,y+.1,0),(-1.24,y+.1,0)],oak,W,two=True)

@asset('wall',500,.47)
def wall(b):
    for j,breaks in enumerate([[-3,-1.52,-.42,1.05,2.24,3],[-3,-2.3,-.87,.45,1.63,3],[-3,-1.78,-.24,.87,2.21,3],[-3,-2.39,-1.15,.35,1.58,3]]):
        for i,(x,X) in enumerate(zip(breaks,breaks[1:])):
            y=j*.315-.026
            h=.362 if j<3 else b.r.uniform(.236,.365)
            w=(X-x)/2
            r=b.r.uniform(.059,.129)
            d=b.r.uniform(.29,.353)-.017*j
            p=[(-w+r,y),(w-.05,y),(w,y+r),(w-r*.45,y+h-.03),(w-.16,y+h),(-w+.132,y+h-.006),(-w,y+h-r)]
            with b.at(((x+X)/2,0,b.r.uniform(-.046,.046))):
                b.extr(p if j else p[:3]+p[4:],2*d,'mossrock' if j==3 else S,b.r.choice(['a49489','d2bf9d','bdb4a9','b9ac91','d7c9ae'] if j<3 else ['989762','bdb898','889665']))
    b.colbox((0,.567,0),(6,1.15,.57))
    with b.far():
        b.boxy(0,.52,0,6,1.04,.623,'beae97',S)
        b.boxy(0,1.1,0,6,.247,.531,'929363','mossrock')

@asset('vines',1200,.48)
def vines(b):
    for i in range(5):
        x=(i-2)*2.9
        b.boxy(x,.966,0,.194,1.974,.19,oak,k=.85)
        b.boxy(x,1.81,0,.192,.096,.2,iron,M)
    for y in (.72,1.41,1.71):
        b.rod((-6,y,.11),(6,y,.11),.023,iron,M,4)
    b.colbox((0,.84,0),(11.87,1.68,.33))
    for j in range(8):
        x=-5.25+1.5*j
        b.loft([((x,0,0),.108,.103),((x-.21,.72,.11),.092,.093),((x+.13,1.44,0),.067,.071)],'bark',wood,4,False)
        for k in sides:
            blob(b,(x+.25*k,1.47+.09*k+.115*cos(j*3+k),0),(.65 if 0<j<7 else .46,.54,.49),b.r.choice(['71ab39','4e9237','92bc36']),6)
            for s in sides:
                X=x+.31*k+.118*s
                y=1.27+.164*sin(x*3+k)
                spike(b,X,y-.303,.319*s,.01,.482,-.095*s,.2,'773589' if k==1 else '493676',5)
    with b.far():
        for i in range(5):b.boxy((i-2)*2.9,.956,0,.18,1.92,.18,wood)
        b.boxy(0,1.456,0,12,.86,.741,'71ab38',P)
@asset('hay',500,.53)
def haystack(b):
    c=(0,0,0)
    b.turn(c,[(1.38,.018),(1.14,1.47),(.86,2.38),(.27,2.89)],hay,H,11)
    for y,r,h in ((.51,1.43,1.63),(1.35,1.22,2.32),(2.06,.988,2.86)):
        b.turn(c,[(r,y),(r-.055,y+.167),(.31 if y>2 else r-.55,h)],straw if y>2 else 'ffd158',H,11,False)
        for j in range(14):
            with b.at(r=(0,j*360/14+y*40,0)):
                b.face([(-.16,y+.14,r-.124),(b.r.uniform(-.18,.18),y-b.r.uniform(.06,.26),r+.07),(.21,y+.16,r-.132)],straw if j%3 else hay,H,two=True)
    b.rod((0,2.79,0),(0,3.15,0),.099,wood)
    b.colbox((0,.94,0),(2.11,1.88,2.1))
    with b.at((.67,.004,1.41),(-14,0,7)):
        b.rod((0,.44,0),(0,2.06,0),.057,oak,W,6,.075)
        b.boxy(0,.51,0,.49,.094,.09,iron,M)
        b.rod((0,.42,0),(0,.72,0),.082,iron,M,6)
        for x in (-.2,0,.2):b.rod((x,.5,0),(x,.005,.123),.048,iron,M,4,.014)
        b.rod((0,1.94,0),(0,2.09,0),.089,red,P)
    with b.far():b.turn(c,[(1.42,0),(1.06,1.96),(.16,3)],hay,H,7)

@asset('bales',700,.45)
def bales(b):
    for x,y,z,a in ((-.704,.691,0,3),(.704,.691,-.09,-5),(0,1.894,.023,2)):
        with b.at((x,y,z),(90,a,0)):
            b.turn((0,0,0),[(.579,-.81),(.692,-.72),(.692,.72),(.579,.81)],'ffcd54' if x else straw,H,11)
            for s in sides:
                b.turn((0,0,0),[(.702,.44*s-.051),(.702,.44*s+.051)],dark,F,11,False)
                with b.at(k=(1,s,1)):
                    b.turn((0,0,0),[(.48,.815),(.39,.815)],'de9036',H,9,False)
                    b.turn((0,0,0),[(.235,.818),(.155,.818)],'eda33c',H,7,False)
            with b.far():b.turn((0,0,0),[(.68,-.78),(.68,.78)],hay,H,7)
    b.colbox((0,.644,0),(2.66,1.3,1.56))
    b.colbox((0,1.86,0),(1.28,1.28,1.49))

@asset('hives',900,.39)
def hives(b):
    for s in sides:
        for z in sides:b.boxy(1.04*s,.32,z*.289,.16,.68,.17,wood,k=.85)
        b.boxy(0,.493,.278*s,2.57,.144,.139,dark)
    b.boxy(0,.648,0,3.18,.149,.884,oak)
    b.colbox((0,.76,0),(3.1,1.52,.86))
    for i,col in enumerate((teal,hay,'d55237')):
        with b.at(((i-1)*1.01,.724,0),(0,(i-1)*-3,0)):
            for j in range(3):
                b.boxy(0,.116+.231*j,0,.799,.233,.704,col if j!=1 else cream,P,.96)
                b.boxy(0,.116+.231*j,.355,.33,.071,.037,dark)
            b.boxy(0,.046,.423,.636,.07,.281,oak)
            b.boxy(0,.751,0,.912,.124,.818,wood)
            for s in sides:b.beam((0,1.057),(.5*s,.809),.114,.908,blue,0,'slate',.065)
            b.boxy(0,1.065,0,.135,.114,.929,teal,M)
            b.boxy(0,.096,.37,.289,.061,.077,ink,M)
            b.cut([(-.43,.812),(0,1.055),(.43,.812)],0,.741,col,P)
            b.disc(0,.891,.387,.086,.071,brass,G,6)
            for s in sides:
                b.boxy(.336*s,.35,.341,.074,.7,.056,wood)
    with b.far():
        for s in sides:b.boxy(1.04*s,.31,0,.17,.62,.69,wood)
        b.boxy(0,.646,0,3.17,.16,.87,oak)
        for i,t in enumerate((teal,hay,'d55237')):
            b.boxy(i-1,1.09,0,.8,.76,.72,t,P)
            b.boxy(i-1,1.58,0,.968,.24,.85,blue,M,.45)

@asset('trough',700,.44)
def trough(b):
    for s in sides:
        b.boxy(.66*s,.14,0,.26,.31,1.17,dark,k=.87)
        b.boxy(0,.531,.463*s,2.46,.591,.129,oak)
        b.boxy(1.15*s,.531,0,.15,.591,.833,wood)
        for j in sides:b.boxy(.942*s,.536,.513*j,.134,.616,.079,iron,M)
        b.boxy(.942*s,.814,0,.139,.065,1.086,iron,M)
        b.boxy(0,.755,.467*s,2.49,.12,.156,'ffc87e',W)
        with b.detail():
            for j in sides:
                for y in (.346,.707):b.disc(.942*j,y,.561*s,.046,.048,brass,G,5)
    b.boxy(0,.277,0,2.33,.116,.911,wood)
    b.boxy(0,.543,0,2.17,.213,.804,'38b9be',P)
    b.colbox((0,.416,0),(2.44,.832,1.03))
    with b.at((-1.5,0,0)):
        b.colbox((0,.865,0),(.46,1.73,.54))
        b.turn((0,0,0),[(.391,-.025),(.37,.23),(.241,.35)],ash,S,8)
        b.turn((0,0,0),[(.252,.29),(.152,.96),(.198,1.16),(.188,1.75)],teal,M,8)
        for y in (.374,1.13,1.71):
            b.turn((0,0,0),[(.238,y),(.236,y+.087)],brass,M,8,False)
        b.turn((0,0,0),[(.269,1.78),(.079,1.935)],iron,M,8)
        b.loft([((x,y,0),r,r) for x,y,r in ((.11,1.46,.132),(.57,1.46,.106),(.73,1.33,.103),(.73,1.18,.134))],M,teal,7,False,False)
        b.turn((.73,0,0),[(.151,1.164),(.146,1.26)],brass,M,7,False)
        b.disc(0,1.63,0,.12,.49,brass,G,7)
        b.beam((0,1.63),(-.458,1.957),.108,.124,iron,0,M)
        b.beam((-.444,1.951),(-.82,1.5),.119,.131,iron,0,M)
        b.rod((-.8,1.526,0),(-1.057,1.211,0),.085,wood,W,6,.102)
    with b.far():
        b.boxy(0,.44,0,2.441,.75,1.019,oak)
        b.boxy(0,.815,0,2.17,.017,.801,'38b9be',P)
        b.boxy(-1.5,.926,0,.384,1.85,.39,teal,M)
        b.boxy(-1.14,1.41,0,.74,.194,.18,teal,M)
@asset('scare',1500,.34)
def scare(b):
    c=(0,0,0)
    b.rod((0,-.04,0),(0,2.08,0),.097,wood,W,6,.062)
    b.colbox((0,.871,0),(.272,1.78,.275))
    b.rod((-.99,1.355,0),(1.015,1.65,0),.054,oak)
    # Oversize work shirt tied around the stake
    b.loft([((0,y,0),r,d) for y,r,d in ((.81,.411,.262),(1.06,.207,.169),(1.39,.326,.237),(1.53,.266,.197),(1.645,.13,.131))],F,teal,9,False)
    b.turn(c,[(.24,1.012),(.232,1.114)],dark,W,9,False)
    b.boxy(.02,1.059,.222,.142,.103,.054,brass,G)
    for y in (1.21,1.395):b.disc(.009,y,.233,.034,.041,brass,G,5)
    with b.at((-.17,.933,.206),(0,-22,17)):b.boxy(0,0,0,.151,.135,.035,red,F)
    for j in range(9):
        a=j*2*pi/9
        spike(b,.374*cos(a),.61+.093*sin(3*a),.218*sin(a),-.102*cos(a),.314,-.05*sin(a),.108,straw if j%2 else hay,3,H)
    for s in mirror(b):
        with b.at((.117,1.51+.017*s,0),(0,0,8*s)):
            b.loft([((x,y,0),r,r) for x,y,r in ((0,-.042,.17),(.374,-.02,.115),(.611,0,.162))],F,teal,6,False)
            b.rod((.531,0,0),(.657,0,0),.172,blue,F,7,.164)
            for j in range(5):
                a=2*pi*j/5
                b.rod((.628,.074*cos(a),.076*sin(a)),(.897+.055*sin(a*2),.152*cos(a),.124*sin(a)),.055,straw if j%2 else hay,H,3,.015)
    b.turn(c,[(.196,1.55),(.283,1.62),(.231,1.731)],red,F,9)
    blob(b,(-.21,1.614,.114),(.13,.121,.122),'ec4924',5,F)
    for x,X,y,Y,z,Z,t in ((-.2,-.47,1.67,1.38,.192,.25,red),(-.47,-.73,1.38,1.3,.25,.32,'e23725'),(-.73,-1.11,1.3,1.36,.32,.18,red)):
        b.face([(x,y,z),(X,Y,Z),(X+.05,Y-.16,Z),(x+.05,y-.16,z)],t,F,two=True)
    with b.at((0,1.924,0),(0,-6,-12)):
        b.turn(c,[(.17,-.263),(.308,-.135),(.335,.116),(.227,.289)],'ffd98e',F,11)
        # Mismatched button and wink, carrot, wide stitched smirk
        with b.at((-.143,.043,.279),(0,-25,0)):
            b.disc(0,0,0,.087,.061,ink,M,9)
            b.disc(0,0,.034,.06,.021,brass,G,7)
            b.disc(0,0,.048,.028,.019,ink,M,6)
        b.beam((.07,.052),(.172,.098),.036,.056,ink,.305)
        b.beam((.169,.098),(.224,.042),.036,.052,ink,.285)
        b.rod((0,-.01,.289),(.046,-.049,.589),.078,'ff6517',P,6,.008)
        def seam(x,y):
            r=.322+.108*y
            # Intersect the vertical ray with the eleven canvas panels.
            z=min((r*cos(pi/11)-x*cos(a))/sin(a) for a in [(2*j+1)*pi/11 for j in range(5)])
            return (x,y,z+.009)
        smile=[seam(x,.94*x*x+.05*x-.109) for x in np.linspace(-.206,.217,9)]
        b.loft([(p,.014,.014) for p in smile],F,ink,4,False)
        with b.detail():
            for x,y,z in smile[1::2]:
                b.rod(seam(x-.013,y+.031),seam(x+.013,y-.031),.009,ink,F,4)
        with b.at((-.015,.217,-.046),(-10,0,7)):
            b.turn(c,[(.527,-.072),(.56,-.019),(.277,.06)],hay,H,12)
            b.loft([((x,y,0),r,r) for x,y,r in ((0,0,.318),(0,.235,.245),(-.084,.339,.171),(-.229,.382,.064))],H,straw,9,False)
            b.turn(c,[(.318,.04),(.283,.162)],red,F,10,False)
            b.disc(-.153,.104,.257,.068,.066,brass,G,6)
    # The tenant
    with b.at((.817,1.711,.016),(0,-19,0)):
        blob(b,(0,.11,0),(.175,.148,.137),'26314a',6)
        blob(b,(-.116,.249,0),(.118,.134,.115),iron,6)
        with b.detail():
            for s in sides:
                b.rod((.04*s,-.043,0),(.054*s,.049,0),.021,hay,P,4)
        b.rod((-.177,.246,0),(-.36,.205,0),.062,hay,P,4,.01)
        for s in sides:b.disc(-.136,.265,s*.106,.027,.027,straw,P,5)
        b.cut([(.064,.089),(.338,.189),(.267,.048)],0,.097,ink)
    with b.far():
        b.rod((0,0,0),(0,1.65,0),.079,wood,W,4)
        b.boxy(0,1.21,0,.57,.86,.42,teal,F)
        b.beam((-.902,1.337),(.913,1.63),.242,.29,teal,0,F)
        b.turn(c,[(.268,1.6),(.354,2.13)],straw,F,6)
        b.turn(c,[(.561,2.084),(.297,2.21),(.154,2.52)],hay,H,7)
        b.boxy(0,1.628,0,.572,.209,.516,red,F)

if __name__=='__main__':build()
