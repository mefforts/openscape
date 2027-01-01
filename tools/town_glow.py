"""Houses of the drowned wood. Blender -b --factory-startup --python town_glow.py
Optional arguments after -- : a list of model suffixes, or 'review' and a view.
"""
import os,sys,math,random
from math import pi,sin,cos,atan2,degrees,hypot
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
from kit import B,np,hexc,norm,frame,GAME

W='boards'; S='lightrock'; M='brushed'; T='palebark'; V='lightmoss'
oak='77533c'; heart='976e49'; dark='432f29'; soot='282427'; iron='39383a'
bone='e0c79a'; brass='bb8950'; glass='ffb55e'; moss='66703c'
stone=['777269','66635e','827862','747165','5e6061','8c816e']
roofcol=['4c5458','515963','414950','5c6262','525459','63686a']
wood=['704f3b','805d43','634534','886145','573e31']
greens=['636a37','545e34','828349','6c7741']
signs=(-1,1)
def shade(t,k):return np.minimum(hexc(t)*k,1)
def count(dic):return sum(len(d['p']) for ds in dic.values() for d in ds)

class Fen(B):
    def __init__(b,seed):
        super().__init__(seed)
        b.seed=seed
        b.economy=False
        b.rng=random.Random(seed)
        b.u=b.rng.uniform;b.pick=b.rng.choice
        b.lod=False
    def solidbox(b,p,size,t=oak,l=W,coll=False):
        b.box(p,size,l,t)
        if coll and not b.lod:b.colbox(p,size)
    def clip(b,p,size,t=oak,l=W,v=.04,rough=0):
        # hewn along the four long arrises, with independent corner cuts
        if b.lod or min(size)<.1:return b.box(p,size,l,t)
        a,h,d=np.array(size)*.5
        x,y,z=p
        v=min(v,a*.7,h*.7)
        q=[]
        for i,j in ((1,1),(-1,1),(-1,-1),(1,-1)):
            r=v*b.u(.48,1.6) if rough else v
            r=min(r,a*.86,h*.86)
            r1,r2=((0,r),(r,0)) if i*j>0 else ((r,0),(0,r))
            q.extend([(x+i*(a-e),y+j*(h-f)) for e,f in (r1,r2)])
        if rough or l==S:q=[q[i] for i in (0,1,2,4,5,6)]
        with b.at((0,0,z)): b.extr(q,d*2,l,t)
    def beam(b,a,c,w,d=None,t=oak,l=W,coll=False):
        # arbitrary endpoints, width across face and depth into wall
        a=np.array(a);c=np.array(c);dx,dy,dz=c-a;ln=np.linalg.norm(c-a)
        d=d or w
        with b.at((a+c)*.5,(degrees(atan2(-dy,hypot(dx,dz))),degrees(atan2(dx,dz)),0)):
            if w<.195 or b.lod:b.box((0,0,0),(w,d,ln+.025),l,t)
            else:b.clip((0,0,0),(w,d,ln+.035),t,l,min(w,d)*.17,1)
            if coll and not b.lod:b.colbox((0,0,0),(w,d,ln))
    def stick(b,a,c,r,t=heart,l=W,n=6,r2=None):
        b.cyl(a,c,r,r2,l,t,4 if b.lod else n,False)
    def rock(b,p,size,t=None,l=S):
        # one inset face and eight chipped shoulders
        if t is None:t=b.pick(stone)
        if b.economy and size[1]<.6:return b.clip(p,size,t,l,.07,1)
        if b.lod or min(size)<.1:return b.box(p,size,l,t)
        a,h,d=np.array(size)*.5
        cut=min(h*.42,a*.32,d*.46)
        q=[]
        for i,j in ((1,1),(-1,1),(-1,-1),(1,-1)):
            r=cut*b.u(.48,1.7)
            for e,f in (((0,r),(r,0)) if i*j>0 else ((r,0),(0,r))):
                q.append((i*(a-e),j*(h-f)))
        pts=[np.array(p)+(x,y,-d) for x,y in q]+[np.array(p)+(x,y,d-cut*.78) for x,y in q]
        pts.extend([np.array(p)+(i*(a-cut),j*(h-cut),d+b.u(-.012,.012)) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))])
        F=[range(8),range(16,20)]
        for i in range(8):F.append((i,(i+1)%8,(i+1)%8+8,i+8))
        for i in range(4):
            j=(i+1)%4
            F.extend([(8+i*2,9+i*2,16+i),(9+i*2,8+j*2,16+j,16+i)])
        b.poly(pts,F,l,t)
    def path(b,pts,t=oak,l=T,n=9,ridge=.1,cap=True,twist=.15):
        # variable section, continuous grain, fluted bark and dark clefts
        if b.lod:
            n=5 if n>=9 else 4
            if len(pts)>4 and not (b.economy and len(pts)==8):pts=[pts[0],pts[len(pts)//2],pts[-1]]
            return b.loft([(p[:3],p[3],p[-1]) for p in pts],l,t,n,False,cap)
        C=np.array([p[:3] for p in pts],float)
        D=norm(np.gradient(C,axis=0))
        X=frame(D[0])[0];A=np.arange(n)*2*pi/n
        rr=np.array([b.u(-.75,1) for i in range(n)])*ridge+1
        rr[1::3]-=ridge
        col=np.array([shade(t,r) for r in np.clip(1+2.5*(rr-1),.43,1.39)])
        Q=[];U=[];s=0
        for j,(c,u,p) in enumerate(zip(C,D,pts)):
            X=norm(X-u*(u@X));Y=np.cross(u,X)
            a=A+j*twist
            Q.append(c+(np.outer(np.cos(a)*p[3],X)+np.outer(np.sin(a)*p[-1],Y))*rr[:,None])
            if j:s+=np.linalg.norm(c-C[j-1])
            U.append(s/2.)
        Q=np.array(Q)
        normal=norm(np.cross(np.roll(Q,-1,1)-np.roll(Q,1,1),np.gradient(Q,axis=0)))
        k=np.arange(n);ix=np.array([[j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i] for j in range(len(C)-1) for i in k])
        ix=ix[:,[(0,1,2),(0,2,3)]].reshape(-1,3)
        uv=np.stack([(ix%n)/n,np.array(U)[ix//n]],-1)
        uv[:,:,0]=np.where((uv[:,:,0]==0)&(uv[:,:,0].max(1)[:,None]>.65),1,uv[:,:,0])*max(1,round(pts[0][3]*3))
        P=Q.reshape(-1,3)[ix];fn=norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
        b.tri(P,norm(normal.reshape(-1,3)[ix]*.68+fn[:,None,:]*.32),uv,l,col[ix%n])
        if cap:
            for end,sg in ((0,-1),(-1,1)):
                q=Q[end][::sg]
                b.tri([[q[0],q[i],q[i+1]] for i in range(1,n-1)],None,None,W,shade(t,1.35))
    def leaf(b,p,r=1,num=8):
        if b.lod:return
        with b.detail():
            for i in range(4 if b.economy else num):
                a=i*2.4;d=np.array([cos(a),0,sin(a)]);w=np.array([-sin(a),0,cos(a)])
                h=np.array([0,1.,0]);s=r*b.u(.53,1.15);v=b.u(.28,.94)
                q=np.array(p);m=q+(d*v*.45+h*(1-v*.4))*s;e=q+(d*v+h*(1.18-v))*s
                k=w*s*b.u(.065,.125);m1=m+h*.056*s
                b.poly([q,m-k,m1,m+k,e],[(0,2,1),(0,3,2),(2,4,1),(2,3,4)],'forest',b.pick(['7d873b','95a351','54652d','828e44']),orient=False)
    def turf(b,p,r=.6,fern=False):
        if b.lod:return
        b.rocky(p,r)
        if fern:b.leaf(p,r*1.21)
    def rocky(b,p,r):
        B.rock(b,p,(r,r*.36,r*.68),V,b.pick(greens),sub=1,cuts=2)
    def shelf(b,p,s=1,num=4):
        if b.lod:return
        with b.at(p,k=s):
            for i in range(num):
                r=b.u(.15,.318)
                with b.at((sin(i*4)*.21,-i*.21,b.u(-.04,.04)),(b.u(-9,9),0,b.u(-14,14))):
                    b.loft([((0,y*r,z*r),r*k,r*k*.77) for y,z,k in [(-.34,0,.35),(-.17,.14,.88),(-.04,.14,1),(.32,0,.66),(.4,-.1,.32)]],W,bone,8,False,tints=[bone,bone,'ac7040','693b25',dark])
    def jar(b,p,s=1,t='965938'):
        if b.lod:return
        with b.at(p,k=s):
            b.lathe([(.15,0),(.24,.18),(.22,.37),(.11,.45),(.12,.51),(.15,.53),(.14,.58),(.09,.58),(.08,.46)],'plaster',t,9,smooth=False)
    def lamp(b,p):
        with b.at(p):
            if not b.lod:
                b.mark('cool',(0,0,0))
                b.beam((0,.54,-.96),(0,.54,.09),.12,.13,dark)
                with b.detail():
                    b.stick((0,.28,0),(0,.59,0),.032,iron,M)
                    b.stick((0,.49,-.14),(0,.2,-.48),.04,iron,M)
                    for i in range(4):
                        a=(i+.5)*pi/2
                        b.stick((.16*cos(a),-.22,.16*sin(a)),(.18*cos(a),.21,.18*sin(a)),.022,brass,M,4)
            b.lathe([(.105,-.22),(.164,-.05),(.15,.18)],'paint','b6faca',6,emit=1.45,smooth=False)
            if not b.lod:
                for s in signs:
                    with b.at((0,s*.16,0),k=(1,s,1)):
                        b.lathe([(.17,0),(.21,.05),(.075,.15),(.055,.2)],M,iron,8,smooth=False)
    def chimney(b,x,z,y,h,w=.85):
        with b.at((x,y,z),(2,0,b.pick([-6,5,7]))):
            b.solidbox((0,h/2,0),(w*.9,h,w*.86),'47403a','ashlar',True)
            if not b.lod:
                n=round(h/.38)
                for i in range(n):
                    for a in (i%2*90,i%2*90+180):
                        with b.at((0,h*(i+.5)/n,0),(0,a,b.u(-3,3))):
                            b.rock((0,0,w*.236),(w*b.u(.98,1.1),h/n,w*.53),shade(b.pick(stone),1-.62*(i/n)**3))
            b.clip((0,h,0),(w*1.24,.22,w*1.19),'544c46',S,.06)
            b.stick((0,h+.08,0),(0,h+.42,0),w*.4,soot,'brick',8,w*.33)
            b.stick((0,h+.36,0),(0,h+.52,0),w*.43,'45403b',S,8)
            if not b.lod:b.stick((0,h+.515,0),(0,h+.528,0),w*.33,'100f12','ash',8)


    def arch(b,w,y,lift,z,th,d,t,n=8):
        pts=[(cos(i*pi/n)*w,y+lift*sin(i*pi/n),z) for i in range(n+1)]
        for a,c in zip(pts,pts[1:]):
            b.beam(np.array(a)*1.105-np.array(c)*.105,np.array(c)*1.105-np.array(a)*.105,th,d,t)
    def door(b):
        # wall plane z=0. jamb pockets cut out through 42cm of peat
        if b.lod:
            b.solidbox((0,1.15,.025),(1.47,2.3,.08),dark)
            return
        b.clip((0,1.22,-.3),(1.58,2.54,.155),soot)
        b.arch(.72,1.71,.72,-.07,.235,.5,dark)
        for s in signs:
            b.beam((s*.74,-.02,0),(s*.708,1.8,0),.26,.46,oak)
            b.rock((s*.8,.22,.06),(.45,.6,.56))
        for i in range(7):
            x=(i-3)*.182;h=1.71+math.sqrt(.66**2-x*x)
            b.clip((x,h*.5,-.188),(.179,h,.104),b.pick(['86502e','75462e','905738']),W,.023)
        with b.detail():
            for y in (.52,1.61):
                b.clip((-.13,y,-.113),(1.08,.115,.065),iron,M,.04)
                for x in (-.55,-.29,.305):b.stick((x,y,-.096),(x,y,-.06),.028,brass,M)
            b.clip((.385,1.15,-.115),(.16,.27,.065),iron,M,.055)
            b.stick((.385,1.17,-.11),(.385,1.17,-.015),.055,brass,M)
            with b.at((.385,1.06,-.03)):
                for i in range(8):
                    a=i*pi/4;b.stick((.105*sin(a),.105*cos(a),0),(.105*sin(a+.79),.105*cos(a+.79),0),.022,brass,M,5)
            # row of pierced antler tines
            for i in range(-2,3):
                x=i*.131;y=2.55-.05*abs(i)
                b.stick((x,y,.205),(x,2.28,.2),.014,dark)
                b.stick((x,2.37,.2),(x*.8,2.03+abs(i)*.068,.195),.045,bone,'plaster',5,.012)
            b.beam((-.43,2.46,.19),(.43,2.46,.19),.09,.08,heart)
        for i in range(2):
            with b.at((i*.075,.037-i*.08,.11+i*.58),(0,(-1)**i*4,0)):
                b.rock((0,-.085,0),(1.85-i*.25,.235,.75),'888275')
                b.colbox((0,-.12,0),(1.8-i*.24,.26,.72))
    def window(b,w,h,shut=False):
        z=.035 if b.lod else -.298
        b.tri([[(-w/2,0,z),(w/2,0,z),(w/2,h,z)],[(-w/2,0,z),(w/2,h,z),(-w/2,h,z)]],None,None,'paint',glass,emit=.80)
        if b.lod:return
        for s in signs:
            b.clip((s*(w*.5+.05),h*.5,-.097),(.155,h+.11,.52),oak)
        b.clip((0,-.065,.01),(w+.57,.18,.63),'897660',S)
        b.beam((-w*.5-.27,h+.084,.03),(w*.5+.27,h+.12,.03),.49,.21,heart)
        with b.detail():
            for x in ([0] if w<1.15 else [-w/6,w/6]):
                b.solidbox((x,h*.5,-.23),(.069,h,.11),dark)
            b.solidbox((0,h*.62,-.226),(w,.069,.104),dark)
            for s in signs:
                b.stick((s*(w/2+.065),h+.091,.23),(s*(w/2+.065),h+.091,.31),.039,dark)
            if shut:
                with b.at((-w/2-.16,h/2,.13),(0,31,-3)):
                    for i in range(3):b.clip((-.075-i*.145,0,0),(.141,h,.073),b.pick(wood))
                    for y in (-h*.29,h*.29):b.solidbox((-.21,y,.06),(.47,.082,.05),dark)
    def wall(b,w,h,ops,base=True,rich=True):
        # openings are (centre, sill, width, height), zero sill denotes entry
        def fill(left,right,lo,hi):
            if right-left>.005 and hi-lo>.005:
                b.solidbox(((left+right)*.5,(hi+lo)*.5,-.225),(right-left,hi-lo,.45),'89745a' if base else 'a08b69','peat' if base else 'plaster')
        cur=-w/2
        for x,y,a,d in sorted(ops):
            if not b.lod:
                fill(cur,x-a/2,-.04,h)
                fill(x-a/2,x+a/2,-.04,y-.01)
                fill(x-a/2,x+a/2,y+d,h)
                cur=x+a/2
            with b.at((x,y,0)):
                if y==0:b.door()
                else:b.window(a,d,rich and w>4)
        fill(cur,w/2,-.04,h)
        if base:
            b.solidbox((0,-.695,-.21),(w,1.69,.51),'504c44','ashlar')
            if not b.lod:
                for j in range(3 if rich else 2):
                    m=max(2,round(w/b.u(.8,1.05)/(1.41 if b.economy else 1)))
                    cuts=[-w/2]+[(i+b.u(-.24,.24))*w/m-w/2 for i in range(1,m)]+[w/2]
                    for a,c in zip(cuts,cuts[1:]):
                        for x,y,f,g in ops:
                            if y or c<x-f/2 or a>x+f/2:continue
                            if (a+c)*.5<x:c=x-f/2
                            else:a=x+f/2
                        if c-a<.16:continue
                        with b.at(((a+c)/2,j*.312+.036,b.u(-.08,.0)),(0,0,b.u(-4,4))):
                            (b.rock if rich else b.clip)((0,0,0),(c-a+.02,b.u(.291,.346),b.u(.34,.48)),b.pick(stone),S)
            b.clip((0,.865 if rich else .56,-.09),(w,.175,.33),dark) if not any(y==0 for x,y,a,d in ops) else None
        b.beam((-w*.5,h-.16,.016),(w*.5,h-.13,.016),.295,.32,dark)
        if b.lod:return
        for s in signs:
            x=s*(w*.5-.155)
            b.beam((x,.48 if base else -.03,.04),(x-.08*s,h,.04),.29,.31,b.pick(wood))
            if rich or (w>=4 and h>2.55):
                b.beam((x,h-1.24,.092),(x-s*.89,h-.155,.092),.19,.22,heart)
                if not rich and not ops:
                    b.beam((x,h-.17,.048),(x-s*(w*.46),.64 if base else .1,.048),.18,.19,oak)
                with b.detail():
                    for y in (h-.14,h-1.11):b.stick((x,y,.148),(x,y,.24),.055,dark)
    def body(b,x,z,w,d,y,h,openings,rich=(0,1),skip=()):
        with b.at((x,y,z)):
            for j in range(4):
                if j in skip:continue
                with b.at(r=(0,j*90,0)):
                    with b.at((0,0,(w if j%2 else d)*.5)):
                        b.wall(d if j%2 else w,h,openings.get(j,[]),y==0,j in rich)
            if not b.lod:
                b.colbox((0,h/2-(.77 if y==0 else 0),0),(w,h+(1.54 if y==0 else 0),d))
                b.solidbox((0,h-.07,0),(w,.16,d),dark)
            if y==0:
                b.solidbox((0,-.79,0),(w-.04,1.5,d-.04),'484237','ashlar')
                if not b.lod:
                    for i in signs:
                        for j in signs:
                            for a in range(2 if b.economy else 3):
                                with b.at((i*(w/2-.09),.195+a*.38,j*(d/2-.1)),(0,b.u(-9,9)+(180 if j<0 else 0),0)):
                                    b.rock((0,0,0),(.78-a*.071,.408,.73-a*.055))


    def roof(b,x,y,z,d,profile,over=.56,gable=True,density=1,th=.36):
        # profile runs from left eave through a displaced ridge to right eave
        with b.at((x,y,z)):
            D=d*.5+over
            peak=max(profile,key=lambda p:p[1])
            def sag(z):return .19*(z/D)**2+.052*z/D-.06
            for (a,u),(c,v) in zip(profile,profile[1:]):
                if gable and max(u,v)>.01:
                    poly=[(a,min(-.25,u-.1)),(c,min(-.25,v-.1)),(c,v+.06),(a,u+.06)]
                    b.extr(poly,d,W,'715642')
                length=hypot(c-a,v-u)
                for s in signs:
                    if not b.lod:
                        b.beam((a,u+th*.44,D*s),(c,v+th*.44,D*s),th+.07,th+.07,b.pick(wood))
                    if gable and not b.lod and min(u,v)>.35:
                        b.beam((a,u,s*d*.5),(c,-.04,s*d*.5),.19,.22,dark)
                ribs=[-D,0,D] if not b.lod else [-D,D]
                for f,g in zip(ribs,ribs[1:]):
                    P=[(i,j+sag(k)+l,k) for k in (f,g) for i,j in ((a,u),(c,v)) for l in (0,th)]
                    b.poly(P,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],'slates','485054')
                    if not b.lod:
                        with b.at(((a+c)/2,(u+v+th)/2+.04,(f+g)*.5),(0,0,degrees(atan2(v-u,c-a)))):
                            b.colbox((0,0,0),(length,th+.12,g-f))
                if b.lod:continue
                # staggered overlapping courses, clipped free corners
                if u>v:a,c,u,v=c,a,v,u
                m=max(1,round(length*density/.84));n=max(2,round(2*D*density/.64))
                def pos(r,k,h):
                    return (a+(c-a)*r,u+(v-u)*r+sag(k)+th+h,k)
                for i in range(m):
                    cuts=[-D-.118]+[-D+(j+(i%2)*.41+b.u(-.105,.105))*2*D/n for j in range(1,n)]+[D+.118]
                    for j,(f,g) in enumerate(zip(cuts,cuts[1:])):
                        if i and j not in (0,n-1) and b.u(0,1)<.045:continue
                        r=(i-b.u(.04,.19))/m;R=(i+1.04)/m;f+=.008;g-=.01
                        q=b.u(.09,.165)
                        pts=[pos(r,f+.055,q),pos(r,g-.063,q),pos(r+.075/m,g,q),pos(R,g,.045),pos(R,f,.045),pos(r+.072/m,f,q),pos(r,f+.055,q-.122),pos(r,g-.063,q-.122),pos(R,g,-.062),pos(R,f,-.062)]
                        b.poly(pts,[(0,1,2,3,4,5),(0,1,7,6),(1,2,3,8,7),(0,5,4,9,6),(3,4,9,8),(6,7,8,9)],'lightshingle' if j==n//2 and i==1 else 'slate',b.pick(roofcol) if not (j==n//2 and i==1) else oak)
                for i in range(max(1,round(length*d*(.063 if b.economy else .19)))):
                    r=b.u(.06,.91);k=b.u(-D*.94,D*.94)
                    with b.at(pos(r,k,.091),(0,0,degrees(atan2(v-u,c-a)))):
                        b.turf((0,0,0),b.u(.46,.91),True)
            if gable:
                for s in signs:
                    b.beam((peak[0],-.23,s*d/2),(peak[0],peak[1],s*d/2),.26,.23,oak)
            if not b.lod:
                for k in np.linspace(-D,D,round(d/.74)+2):
                    b.clip((peak[0],peak[1]+th+.038+sag(k),k),(.53,.255,.85),b.pick(roofcol),'slate',.112,1)
                for a,u in (profile[0],profile[-1]):
                    b.beam((a,u+.066,-D),(a,u+.066,D),.29,.32,dark)
    def tree(b,x,z,y,h,r,lean=0,fork=1):
        # lightning-split crown with helical strips of sapwood
        with b.at((x,y,z)):
            def C(f):return (lean*f+.22*r*sin(5*f),h*f,-r*.29*f)
            pts=[(*C(t),r*k) for t,k in [(0,1.45),(.43,1.12),(.73,.83),(.97,.71)]]
            b.path(pts,'51392f',T,16,.195,twist=.19)
            if b.lod and not b.economy:
                for i in (-1,1):
                    b.stick(np.add(C(.91),(.39*r*i,0,0)),np.add(C(1.102-.03*i),(.5*r*i,0,0)),r*.34,oak,T,4,.04)
            if not b.lod:
                b.colbox((lean/2,h*.47,0),(1.53*r,h*.94,1.5*r))
                for i in range(10):
                    a=i*.628;R=b.u(.955,1.139)
                    q=[(*np.add(C(t),(r*k*cos(a+t*.74),0,r*k*sin(a+t*.74))),r*w) for t,k,w in [(0,1.26,.38),(.47,.98,.23),(.72,.77,.25),(.94,.62,.19),(R,.58,.024)]]
                    b.path(q,b.pick([dark,oak,'634531','49302a']),T,6,.14)
                b.shelf(np.add(C(.82),(.12*r,0,.78*r)),1.17)
            for s in ([fork,-fork] if fork else []):
                ht=.65 if s==fork else .42
                span=.74+.26*(.5+.5*sin(b.seed*4+s))
                if s!=fork and b.seed in (153,155,156,157):span=.54
                q=np.array(C(ht))
                def P(a,j,k,w):return (* (q+np.array([a*s*span,j*(.78+.22*span),k])*r),w*r)
                b.path([P(0,0,0,.62),P(1.26,.8,.12,.43),P(1.77,1.83,.32,.32),P(2.47,2.18,.35,.21),P(2.75,3.08,.23,.034)],dark,T,9,.16)
                b.path([P(1.56,1.47,.27,.23),P(1.62,2.76,.32,.145),P(1.23,3.24,.36,.028)],oak,T,7,.12)
                if not b.lod:
                    b.path([P(1,.61,.1,.21),P(1.65,.96,1.16,.135),P(2.16,1.57,1.22,.025)],oak,T,7)
                    b.leaf(P(1.9,1.95,.31,0)[:3],.66)
    def root(b,pts,scale=1,fungi=False):
        pts=[(*p[:3],p[3]*scale) for p in pts]
        b.path(pts,'5d4132',T,12,.18)
        if b.lod:return
        for s in ((1,) if b.economy else signs):
            q=[(x+s*r*.64,y,z+r*.56,r*(.31+.12*sin(i*2+s))) for i,(x,y,z,r) in enumerate(pts)]
            b.path(q,dark if s==1 else oak,T,6,.1)
        if fungi:
            x,y,z,r=pts[len(pts)//2]
            b.shelf((x,y,z+r*.86),1)
        for i in range(1,len(pts)-1):
            x,y,z,r=pts[i]
            if i==1 or (i==len(pts)-2 and scale>1):
                b.turf((x,y+r*.27,z+r*.64),r*.79,True)
        for p,q in zip(pts,pts[1:]):
            x,y,z,r=p
            if y<3.9 and y>.03:
                b.colbox((np.array(p[:3])+q[:3])*.5,(r*1.41,abs(y-q[1])+.32,r*1.43))
    def knees(b,x,z,h,w,style=0):
        for s in signs:
            a=1.12+s*.07;f=w*.47
            b.root([(x+s*f,-1.02,z+.78,.34),(x+s*(a+.51),.24,z+.6,.56),(x+s*a,1.21,z+.34,.42),(x+s*(a+.08),2.15,z+.17,.37),(x+s*(.67+.18*style),2.79,z+.1,.45),(x+s*.13,h,z-.13,.47)],1,s==1)
    def earth(b,x,z,w):
        if b.lod:return
        for i in range(round(w*2)):
            a=b.u(-w*.5,w*.5)
            r=b.u(.29,.84)
            B.rock(b,(x+a,-.095,z),(r,.42*r+.08,r*.76),'lightearth',b.pick(['594939','554735','64533c']),sub=1)
            if i%2==0:b.turf((x+a,.055,z+.11),r*.64,True)
    def bench(b,x,z,w=1.55,h=.52):
        with b.at((x,0,z)):
            b.clip((0,h-.08,0),(w,.16,.59),heart)
            if b.lod:return
            b.colbox((0,h/2,0),(w,h,.58))
            for s in signs:
                b.beam((s*w*.39,-.19,0),(s*w*.32,h,0),.21,.44,oak)
            b.beam((-w*.38,.17,0),(w*.38,.17,0),.14,.14,dark)
            b.jar((-.31,h,0),.73)
    def pile(b,x,z,w=1.7,h=1.16):
        with b.at((x,0,z)):
            if b.lod:return b.box((0,h/2,0),(w,h,.86),W,oak)
            b.colbox((0,h*.46,0),(w,h*1.08,1))
            for i in range(round(h/.29)):
                n=round(w/.3)-i//3
                for j in range(n):
                    a=(j-(n-1)/2)*.301;r=b.u(.133,.174);k=b.u(.4,.56)
                    b.stick((a,.12+i*.273,-.51),(a,.12+i*.273,k),r,dark,T,7)
                    with b.detail():b.stick((a,.12+i*.273,k-.009),(a,.12+i*.273,k+.014),r*.84,b.pick([heart,'b28c61']),W,7)
    def ladder(b,x,z,h):
        with b.at((x,0,z),(-11,0,-4)):
            for s in signs:b.stick((s*.34,-.19,0),(s*.34,h,0),.079,heart)
            if not b.lod:
                with b.detail():
                    for y in np.arange(.26,h,.34):b.stick((-.41,y,0),(.41,y,0),.054,oak)
                b.colbox((0,h/2,0),(.78,h,.16))


entry=(0,0,1.47,2.46)
def win(x,sill=1,w=.94,h=1.16):return (x,sill,w,h)

def louvre(b,x,y,z,k):
    # Split oak slats over the smoke hole, mortised against the kingpost
    if b.lod:return
    with b.at((x,y,z),k=k):
        b.clip((0,.57,.135),(1.02,1.24,.16),soot,W,.31)
        for s in signs:
            b.beam((s*.63,-.06,.17),(s*.39,1.19,.17),.16,.17,heart)
            b.beam((s*.43,1.17,.17),(0,1.54,.17),.15,.19,oak)
        for j in range(5):
            with b.at((0,.09+j*.22,.24),(-21,0,0)):
                b.clip((0,0,0),(1.14-.076*j,.15,.19),wood[j],W,.03)
        b.clip((0,-.11,.15),(1.63,.18,.38),oak)
def shop(b):
    b.body(.45,-.34,6.24,5.52,0,3.26,{0:[entry,win(2.12,1,1.32,1.23)],1:[win(.12)],2:[win(-1.3)],3:[win(-.54)]})
    b.body(-.03,-.44,5.69,5.76,3.25,2.74,{0:[win(-1.21,.68),win(.78,.68)],1:[win(1.14,.7)]})
    b.roof(-.03,5.88,-.44,5.76,[(-3.56,-.17),(-1.42,1.29),(-.74,2.23),(.54,1.18),(3.87,-.34)])
    b.roof(3.06,3.06,-.18,5.66,[(-.61,.86),(1.5,-.42)],.51,False)
    b.tree(1.48,-1.23,1.56,8.62,1.38,-.52,-1)
    b.chimney(-1.97,-1.93,6.23,2.54)
    b.knees(.45,2.42,3.38,5.8)
    b.root([(-3.33,-.87,2.87,.49),(-2.95,.48,2.5,.81),(-2.25,2.49,2.55,.62),(-2.7,4.06,2.57,.69),(-2.55,5.92,1.78,.83),(-.45,7.79,.04,1.04),(.91,8.7,-1,.86)],1,True)
    b.root([(4.36,-.74,-2.91,.49),(3.79,.5,-2.67,.87),(3.46,2.96,-2.26,.66),(3.22,4.49,-2.48,.61),(2.69,6.56,-2.3,.89),(1.44,8,-1.42,.95)])
    b.root([(-2.97,-.65,-3.46,.47),(-2.68,.65,-3.14,.71),(-1.17,3.42,-3.19,.51),(.12,5.47,-3.41,.8),(1,7.97,-1.46,1)])
    b.lamp((-.57,2.11,3.23))
    b.bench(2.72,2.91,1.63, .83)
    b.jar((3.09,.83,2.93))
    b.jar((2.78,.83,3.02),.64,'6c674d')
    b.pile(-1.85,3.09,1.34,.89)
    b.earth(-2.07,2.89,2.53)
    with b.at((3.64,0,-.34),(0,90,0)):b.earth(0,0,4.81)
    with b.at((-.1,3.18,2.89)):
        b.clip((0,0,0),(5.92,.32,1.2),oak)
        if not b.lod:
            b.colbox((0,0,0),(5.92,.32,1.2))
            for x in (-2.69,-1.32,.05,1.5,2.68):
                b.beam((x,-.04,.49),(x,.99,.49),.139,.14,heart)
                b.beam((x,-.19,.4),(x,-.89,-.53),.21,.21,oak)
            b.beam((-2.83,.95,.49),(2.86,1.03,.49),.17,.18,oak)
            with b.detail():
                for x in np.arange(-2.56,2.7,.26):
                    b.beam((x,.12,.49),(x+.06,.94,.49),.065,.08,dark)
            b.jar((1.74,.16,.22),1.32)
            b.leaf((1.74,.86,.22),.77)
    if b.lod:
        b.beam((-2.93,4.13,3.38),(2.76,4.21,3.38),.2,.21,oak)
        for x in (-2.77,-1.1,.91,2.59):b.beam((x,3.15,3.38),(x,4.19,3.38),.18,.18,oak)
    b.ladder(3.89,3.58,3.48)
    with b.at((4.12,0,1.21),(0,90,0)):b.pile(0,0,1.67,1.53)

def out(b,name):
    # Small fixings and narrow trim are only needed in the close pass.
    for kind,parts in b.k.items():
        large=[]
        for item in parts:
            p=item['p'].reshape(-1,3)
            if np.sort(np.ptp(p,axis=0))[1]<.15 and not np.any(item['u2'][...,1]):
                b.detv.setdefault(kind,[]).append(item)
            else:large.append(item)
        b.k[kind]=large
    b.solids.clear()  # shoulders, arrises and bark are modelled directly
    b.even();b.save(name,0 if 'draft' in args else 1.45,14)
    P=np.concatenate([d['p'] for k in (b.k,b.detv) for a in k.values() for d in a]).reshape(-1,3)
    print('CHECK',name,count(b.k)+count(b.detv),count(b.farv),len(b.col),P.min(0).round(2),P.max(0).round(2),flush=True)

def build(fn,name,seed):
    b=Fen(seed)
    fn(b)
    b.lod=True
    with b.far():fn(b)
    out(b,name)





def rack(b,x,y,z,w):
    with b.at((x,y,z)):
        b.beam((-w*.5,0,0),(w*.5,.05,0),.11,.12,dark)
        if b.lod:return
        with b.detail():
            for s in signs:b.stick((s*w*.43,0,-.45),(s*w*.43,0,.07),.058,oak)
            for a in np.arange(-w*.44,w*.48,.3):
                k=b.u(.55,1)
                b.stick((a,.05,0),(a,-.25,0),.019,heart)
                b.path([(a,-.13,0,.04),(a-.035,-.52*k,.04,.13),(a,-.74*k,0,.075)],b.pick(['82733c','6a703e','766034']),'forest',7)
                b.stick((a,-.21,0),(a,-.24,0),.058,bone)
                b.leaf((a,-.42*k,0),.26,5)

def trap(b,x,z,k=1):
    # split willow creel with a narrow throat and three bindings
    with b.at((x,0,z),(0,16,0),k=k):
        b.stick((0,-.08,0),(0,.85,0),.34,dark,'thatch',8,.18)
        if b.lod:return
        with b.detail():
            for a in np.arange(12)*pi/6:
                b.stick((.345*cos(a),.01,.345*sin(a)),(.174*cos(a),.97,.174*sin(a)),.021,heart,W,4)
            for y in (.088,.54,.87):b.stick((0,y,0),(0,y+.056,0),.378-y*.18,'a68054','leather',12)
            b.stick((0,.89,0),(0,.932,0),.152,soot,'peat',9)
        b.colbox((0,.45,0),(.64,.9,.64))

def spire(b):
    b.body(-.21,-.21,4.87,4.67,0,3.51,{0:[entry],1:[win(.67)],3:[win(-.71)]})
    b.body(.08,-.29,4.49,4.4,3.48,3.05,{0:[win(-.22,.68,1.24,1.57)],2:[win(1)]})
    b.body(.37,-.36,3.94,3.85,6.51,2.68,{0:[win(.26,.58,.92,1.28)],1:[win(-.54,.71)]})
    b.roof(.37,9.09,-.36,3.85,[(-2.94,-.45),(-1.46,1.02),(.58,3.71),(1.47,1.57),(2.8,-.17)],.68,True,.85)
    b.roof(-.21,3.3,-.21,4.87,[(-3.26,-.42),(-1.54,.86),(1.64,.9),(3.29,-.57)],.53,False,.72)
    b.tree(-1.06,-.73,5.26,8.72,1.06,-.68,1)
    b.chimney(1.89,-1.26,9.76,2.27,.72)
    b.knees(-.21,2.12,3.58,4.95)
    for s in signs:
        b.root([(s*3.48,-.52,1.62,.34),(s*2.75,.63,1.39,.71),(s*2.14,3.47,1.54,.59),(s*1.94,4.81,1.93,.55),(s*1.83-.18,7.02,1.54,.64),(s*1.66,9.14,.98,.68),(-1.19,11.43,-.84,.77)],1,s<0)
        b.root([(s*2.83,-.7,-2.78,.53),(s*2.37,.65,-2.29,.68),(s*2.04,3.68,-2.23,.52),(s*1.53,7.14,-2.1,.69),(-1,11,-1,.82)])
    b.lamp((.89,2.04,2.93))
    b.earth(-2.08,2.24,1.87)
    b.bench(-2.09,2.71,1.28)
    trap(b,1.98,2.55)
    trap(b,2.51,2.21,.76)
    # high watch platform
    if b.lod:
        b.beam((-1.88,7.43,2.79),(2.15,7.54,2.79),.19,.19,oak)
        for x in (-1.59,0,1.86):b.stick((x,6.52,2.82),(x,7.61,2.76),.13,oak)
    b.clip((.22,6.42,2.24),(4.31,.29,1.37),oak)
    if not b.lod:
        b.colbox((.22,6.42,2.24),(4.31,.29,1.37))
        for x in (-1.59,-.51,.63,1.86):
            b.beam((x,5.25,1.8),(x,6.27,2.78),.22,.24,heart)
            b.stick((x,6.52,2.82),(x,7.61,2.76),.105,oak)
        for y in (6.89,7.43):b.beam((-1.88,y,2.79),(2.15,y+.11,2.79),.135,.15,oak)
    rack(b,.09,6.19,2.61,2.74)
    with b.at((-2.84,0,-.33),(0,-90,0)):b.pile(0,0,2.01)
    b.ladder(2.91,1.92,3.44)

def twins(b):
    # two hearths share a central snag and a party wall
    b.body(-2.82,-.32,3.57,4.62,0,3.72,{0:[entry],2:[win(0)],3:[win(.43)]},rich=(0,),skip=(1,))
    b.body(1.65,-.10,5.45,4.64,0,3.04,{0:[(-.82,*entry[1:]),win(1.43)],1:[win(.27)]},rich=(0,))
    b.body(1.83,-.13,5.16,4.91,3,2.47,{0:[win(-.86,.54),win(.85,.68)],2:[win(0,.74)]},rich=(0,))
    b.roof(-2.82,3.65,-.32,4.62,[(-2.28,-.09),(-.4,2.95),(1.93,.18)],.56,True,.81)
    b.roof(1.83,5.41,-.13,4.91,[(-2.89,.2),(-1.19,1.5),(.45,3.52),(2.94,-.22)],.56,True,.88)
    b.tree(-.57,-1.36,2.19,6.38,1.27,-.64,-1)
    b.chimney(3.43,-1.21,6.26,2.69)
    b.root([(-1.68,-.61,2.86,.33),(-1.22,.56,2.45,.73),(-1.36,2.35,2.34,.59),(-.94,3.46,2.25,.77),(-.91,5.66,1.84,.58),(-1.1,7.04,-.83,1.04)],1,True)
    b.root([(4.94,-.63,2.76,.42),(4.35,.46,2.49,.66),(4.13,2.55,2.19,.61),(3.87,4.17,2.23,.44),(4.38,5.66,1.1,.52),(2.12,7.91,-.56,.55)])
    b.root([(-4.86,-.75,2.3,.41),(-4.47,.61,2.15,.65),(-4.03,2.48,2.23,.41),(-3.91,3.77,1.85,.56),(-1.48,6.18,-.47,.78)],1,True)
    b.root([(-.13,-.6,-3,.54),(-.79,1.21,-2.42,.77),(-.36,2.96,-2.49,.74),(-1,6.86,-1.52,.77)])
    b.root([(2.15,-.51,2.79,.46),(1.87,1.46,2.47,.31),(1.53,2.57,2.42,.34),(-.99,3.64,2.26,.46)])
    b.lamp((-.29,2.04,3))
    louvre(b,2.26,6.41,2.35,.86)
    b.earth(-1.27,2.44,1.22)
    b.earth(4.07,2.39,1.64)
    b.bench(3.04,2.72)
    rack(b,-2.79,3.47,2.24,1.61)
    trap(b,-4.69,2.64,.84)
    with b.at((4.7,0,-.52),(0,90,0)):b.pile(0,0,1.91,1.09)


def shingle(b,x,z,y,w,d,slope=.88,posts=True):
    # shelter slants down to the front
    with b.at((x,0,z)):
        with b.at(r=(0,90,0)):
            b.roof(0,y,0,w-.6,[(-d/2,0),(d/2,slope)],.3,False,.86,.29)
        b.beam((-w*.49,y-.08,d*.43),(w*.49,y-.06,d*.43),.22,.25,dark)
        for s in signs:
            a=s*(w*.5-.32)
            if posts:
                b.beam((a+.12*s,-.58,d*.4),(a,y,d*.42),.26,.29,oak,coll=True)
                b.rock((a+s*.12,.12,d*.4),(.55,.62,.61),'736756')
                if not b.lod:b.beam((a,y-.85,d*.4),(a-.79*s,y-.08,d*.4),.19,.2,heart)
            elif not b.lod:b.beam((a,y-.12,d*.43),(a,y-1,-d*.41),.17,.19,oak)
def duck(b,x,z,w,d):
    with b.at((x,0,z)):
        if b.lod:return b.box((0,.05,0),(w,.1,d),W,oak)
        n=round(d/.29)
        for i in range(n):
            with b.at((b.u(-.06,.06),.07,(i+.5)*d/n-d*.5),(0,b.u(-1.4,1.4),b.u(-1,1))):
                b.clip((0,0,0),(w,.136,d/n-.012),b.pick(wood))
        b.colbox((0,.04,0),(w,.2,d))
        for s in signs:b.beam((s*w*.38,-.036,-d/2),(s*w*.38,-.036,d/2),.16,.16,dark)
def cottage(b):
    b.body(-.08,-.18,6.49,5.41,0,3.06,{0:[entry,win(-2.09),win(2.18)],1:[win(.74)],2:[win(-1.65)],3:[win(-.18)]})
    with b.at((-.08,0,-.18),(0,-90,0)):
        b.roof(0,2.97,0,6.49,[(-3.68,-.47),(-1.47,1.24),(-.44,2.39),(1.58,.8),(3.43,-.18)],.74,True,.91)
    b.tree(-.97,-.21,.03,6.86,1.34,.12,-1)
    b.chimney(2.56,-1.68,3.96,2.06,.91)
    b.knees(-.08,2.53,3.69,5.01,1)
    for s in signs:
        b.root([(s*4.32,-.66,3.07,.44),(s*3.44,.59,2.59,.73),(s*2.91,2.22,2.41,.66),(s*2.44,3.43,2.54,.54),(s*2.11,4.66,1.76,.61),(-.86,6.54,-.21,.91)],1,s<0)
        b.root([(s*4.16,-.55,-3.88,.28),(s*3.09,.34,-3.17,.84),(s*2.61,2.46,-2.86,.61),(s*1.15,4.82,-1.94,.96),(-.68,5.64,-.44,1)])
    shingle(b,-.08,3.18,2.75,3.77,1.65,.97,False)
    b.lamp((-1.14,2.02,3.35))
    b.earth(2.73,2.86,2.87)
    b.earth(-2.92,2.64,2.31)
    b.bench(-2.37,3.11,1.64)
    trap(b,2.31,3.47)
    trap(b,2.89,3.43,.72)
    duck(b,-.08,3.94,1.72,1.31)
    with b.at((3.61,0,-.72),(0,90,0)):b.pile(0,0,2.17,1.37)

def fence(b,x,z,w):
    with b.at((x,0,z)):
        n=math.ceil(w/1.55)
        for i in range(n+1):
            a=(i/n-.5)*w
            b.stick((a,-.52,0),(a+.07,1.36+.13*cos(i*5),.024),.123,oak,T,7,.091)
        for y in (.32,.92):
            b.beam((-w/2-.08,y,.09),(w/2+.12,y+.12,.09),.18,.14,heart)
        if not b.lod:
            b.colbox((0,.52,0),(w+.19,1.19,.26))
            b.earth(0,0,w*.68)
            with b.detail():
                for x in np.arange(-w*.5,w*.5,.24):
                    b.stick((x,-.06,.16),(x+b.u(-.17,.17),b.u(1,1.4),.19),.042,b.pick(wood),T,5,.021)
def yard(b):
    b.body(-1.73,-.31,5.68,4.79,0,2.95,{0:[(.49,*entry[1:]),win(-1.51)],1:[win(.64)],2:[win(-1.45)],3:[win(-.81)]})
    b.roof(-1.73,2.86,-.31,4.79,[(-3.58,-.29),(-1.62,.46),(.81,2.16),(2.17,.67),(3.45,-.16)],.57,True,1)
    b.tree(-3.22,-.88,.51,6.22,1.07,.21,1)
    b.chimney(.25,-1.35,3.52,2.44)
    b.knees(-1.24,2.08,3.19,4.34)
    b.root([(-5.17,-.42,2.54,.37),(-4.46,.58,2.26,.68),(-4.15,2.12,2.06,.53),(-4.32,3.42,1.87,.69),(-3.49,5.93,-.47,.98)],1,True)
    b.root([(2.13,-.58,-2.48,.4),(1.33,.74,-2.14,.76),(1.13,2.23,-2.69,.47),(.24,3.38,-2.61,.52),(-2.99,5.24,-1.07,.86)])
    b.root([(-5.23,-.41,-2.77,.49),(-4.12,.62,-2.58,.69),(-4.21,2.62,-2.31,.56),(-3.42,4.63,-.84,.85)])
    b.lamp((-2.39,2.05,2.89))
    b.bench(-3.62,2.76)
    b.earth(-3.41,2.31,2.68)
    fence(b,3.41,-2.68,4.47)
    with b.at((5.05,0,-.19),(0,-90,0)):fence(b,0,0,4.72)
    fence(b,4.19,2.21,2.05)
    shingle(b,3.23,-1.69,1.92,3.56,1.78,.65)
    b.pile(3.25,-1.83,2.53,1.44)
    b.ladder(1.65,2.13,3.03)
    trap(b,4.16,1.44)
    trap(b,3.61,1.75,.68)
    duck(b,2.51,.81,1.08,3.02)
    rack(b,3.54,1.94,-.85,2.39)

def workshop(b):
    b.body(-1.68,-.48,4.83,4.85,0,3.31,{0:[(.51,*entry[1:]),win(-1.33,1.04,.79,1.14)],1:[win(.71)],2:[win(.06)],3:[win(-.64)]})
    b.roof(-1.68,3.21,-.48,4.85,[(-3.08,-.34),(-1.92,1.21),(-.86,3.47),(.29,2.47),(3.11,.31)],.68,True,.94)
    b.tree(-.09,-1.27,1.38,6.97,1.27,.33,-1)
    b.chimney(-3.13,-1.68,4.55,3.14,.88)
    b.knees(-1.17,1.95,3.44,4.02)
    b.root([(-4.82,-.5,2.74,.38),(-4.03,.71,2.19,.64),(-3.71,2.63,2.09,.68),(-3.55,4.66,1.99,.51),(-2.37,6.02,.45,.61),(-.52,6.32,-.94,.88)],1,True)
    b.root([(1.79,-.57,-3.23,.45),(.86,1,-2.81,.76),(.86,3.93,-2.51,.77),(.12,6.77,-1.24,.88)])
    b.root([(-4.71,-.21,-3.25,.56),(-4.09,2.25,-2.86,.73),(-2.67,4.17,-2.66,.59),(-.1,6.47,-1.55,.79)])
    b.lamp((-.09,2.14,2.83))
    b.earth(-3.37,2.28,2.68)
    trap(b,-2.97,2.84)
    with b.at((.49,0,-.11),(0,90,0)):
        shingle(b,0,2.29,2.36,5.64,4.46,1.48)
        b.bench(.08,.71,3.23,.91)
        rack(b,-.71,2.14,.49,2.19)
        duck(b,0,2.06,3.92,3.39)
        b.pile(1.74,1.22,1.19,1.18)
        # hafts on the bench, mallet and a chopping stump
        b.stick((-1.28,-.51,2.54),(-1.26,.74,2.54),.379,oak,T,10,.32)
        b.stick((-1.26,.73,2.54),(-1.26,.76,2.54),.29,heart,W,10)
        if not b.lod:
            b.colbox((-1.28,.37,2.54),(.72,.75,.72))
            with b.detail():
                for i in range(4):b.stick((.32+i*.2,1,.99),(.4+i*.2,1,.45),.042,heart)
                b.stick((-1.23,.87,2.54),(-.61,1.25,2.54),.047,heart)
                b.beam((-1.19,.72,2.54),(-1.32,1.06,2.54),.19,.18,iron,M)
    b.ladder(4.39,3.12,2.95)
    b.pile(1.54,2.58,1.64,1.22)
    b.pile(3.23,2.61,1.59,1.46)
    louvre(b,-2.51,4.19,1.99,.92)


def loghouse(b):
    # Circular shell in bark staves. End grain turns into the hollow at each lip.
    b.body(0,-.24,8.18,5.18,0,3.01,{0:[entry,win(-2.49),win(2.63)],2:[win(-1.52)]},skip=(1,3))
    for s in signs:
        with b.at((4.06*s,0,-.24),(0,s*90,0)):
            b.wall(3.61,3.62,[win(.01,1.23,1.26,1.39)],True,True)
            b.stick((0,1.7,-.57),(0,1.7,-.48),2.74,'46332b',T,17)
    n=20 if not b.lod else 12
    for i in range(n):
        a0=i*2*pi/n;a1=(i+1)*2*pi/n
        mid=(a0+a1)/2
        if abs(sin(mid))<.5 and cos(mid)!=0:continue
        R=3.14+.09*sin(i*14.2)
        x0=-4.88+b.u(-.16,.14);x1=4.94+b.u(-.19,.19)
        def arc(x,a,r):
            return (x,1.63+sin(a)*r+.084*sin(x*1.2),-.24+cos(a)*r)
        rings=[(x0,2.44,R),(x0+.24,2.58,R+.09),(-1,2.66,R-.025),(2.31,2.61,R+.12),(x1,2.43,R)]
        if b.lod:rings=[rings[0],rings[-1]]
        for j,((x,f,r),(X,F,H)) in enumerate(zip(rings,rings[1:])):
            p=[arc(t,a,k) for t,g,h in ((x,f,r),(X,F,H)) for a in (a0-.012,a1+.012) for k in (g,h)]
            b.poly(p,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],T,b.pick(wood))
        if not b.lod:
            b.path([(*arc(x,mid,r-.02),b.u(.14,.24)) for x,g,r in rings],b.pick([dark,oak,'49362c']),T,7,.22)
            for s,x in ((-1,x0),(1,x1)):
                pts=[arc(x+s*dx,a,k) for dx in (-.092,.032) for a in (a0+.006,a1-.006) for k in (2.47,R-.103)]
                b.poly(pts,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],W,b.pick(['9d744e','896143','ae8053']))
            if sin(mid)>.45:
                with b.at(arc(0,mid,2.92),(degrees(mid)-90,0,0)):
                    b.colbox((0,0,0),(9.84,.79,1.06))
                for k in range(4):
                    p=arc(b.u(-4.56,4.52),mid,R+.11)
                    b.turf(p,b.u(.51,1.02),k%2==0)
        else:
            for s,x in ((-1,x0),(1,x1)):
                b.stick(arc(x,a0,2.79),arc(x,a1,2.79),.32,heart,W,4)
    # Stripped areas around the cross-cut mouths
    for s in signs:
        for t in signs:
            b.root([(s*4.73,-.53,t*2.39-.24,.42),(s*4.61,.81,t*2.56-.24,.53),(s*4.43,2.49,t*2.74-.24,.53),(s*4.23,3.51,t*2.01-.24,.61)],.93,t==1)
    b.tree(-1.84,-.67,3.38,3.76,1.04,-1.42,1)
    b.path([(1.37,4.23,-.87,.87),(2.46,5.16,-1.44,.64),(3.75,5.62,-1.28,.38),(4.31,6.54,-1.19,.19),(4.05,7.28,-1.24,.063)],dark,T,12,.19)
    b.path([(3.46,5.53,-1.34,.37),(4.55,5.76,-1.52,.21),(5.18,6.16,-1.37,.039)],oak,T)
    b.knees(0,2.35,3.86,5.21)
    b.lamp((1.12,2.07,3.19))
    b.chimney(1.46,.14,4.36,1.95,.74)
    shingle(b,0,2.84,2.77,4.76,1.57,1.2,False)
    b.bench(2.86,2.94)
    b.pile(-2.82,2.99,1.77,1.08)
    b.earth(2.63,2.51,2.37)
    with b.at((1.72,0,-2.91),(0,180,0)):
        b.pile(0,.55,2.16,1.41)
        b.earth(.06,.21,2.49)
    b.earth(-3.39,2.63,2.8)
    rack(b,2.99,2.87,2.73,1.46)

def hall(b):
    b.economy=True
    # long smoke hall and side aisles sheltered by the roots of a great pollard
    b.body(0,-.4,9.88,12.4,0,5.79,{0:[entry,win(-3.12,1.48,1.13,1.8),win(3.12,1.48,1.13,1.8)],2:[win(2.1,1.71),win(-2.1,1.71)]},rich=(0,))
    b.roof(0,5.68,-.4,12.4,[(-6.13,-.67),(-3.17,1.06),(-.46,5.7),(2.34,1.99),(6.08,-.62)],.94,True,.465,.53)
    b.tree(1.02,-2.61,1.58,10.04,2.31,-1.57,1)
    b.chimney(-3.59,2.02,6.36,3.68,1.33)
    for s in signs:
        with b.at((s*4.75,0,-.81),(0,s*90,0)):
            b.body(0,1.55,9.26,3.27,0,3.28,{0:[win(.52,1.05,1.48,1.42)]},rich=(),skip=(2,))
            with b.at(r=(0,90,0)):
                b.roof(-1.76,3.21,0,9.26,[(-2.32,-.31),(-.28,.4),(2.45,2.6)],.73,False,.49)
        b.root([(8.88*s,-.66,5.02,.61),(7.67*s,.92,4.03,1.13),(6.69*s,3.58,3.64,.89),(4.62*s,5.39,3.87,.91),(3.31*s,7.81,2.09,1.08),(.12,10.53,-1.53,1.76)],1.1,True)
        b.root([(s*5.91,-.61,7.18,.66),(s*4.91,.66,6.06,.94),(s*4.37,3.67,5.77,.64),(s*4.59,5.67,5.49,.69),(s*2.07,9.01,5.18,.71),(-.12,10.14,3.11,.69)],1.05,True)
        b.root([(s*8.21,-.66,-7.16,.87),(s*6.94,.67,-6.37,1.18),(s*4.65,4.91,-6.56,1.21),(.49,9.17,-3.81,1.84)])
        b.lamp((s*1.91,2.82,7.89))
        b.bench(3.46*s,6.32,1.86)
        b.earth(s*4.86,6.32,3.24)
    b.knees(0,5.81,4.71,6.26)
    louvre(b,-.45,7.05,5.84,1.65)
    with b.at((0,0,-6.62),(0,180,0)):louvre(b,.45,7.05,0,1.62)
    b.beam((-2.38,3.36,7.41),(2.38,3.36,7.41),.26,.38,dark)
    b.roof(0,3.81,6.72,2.01,[(-2.6,-.41),(-.13,2.28),(2.71,-.38)],.58,True,.89)
    for s in signs:
        b.beam((s*2.08,-1.54,7.18),(s*1.94,3.86,7.16),.47,.53,oak,coll=True)
        b.rock((s*2.02,.32,7.22),(.82,.91,.83))
        b.beam((s*1.93,3.13,7.19),(s*.12,5.78,7.23),.33,.32,heart)
    duck(b,0,7.93,3.46,2.48)
    rack(b,-3.36,4.15,6.06,2.72)


def bell(b,p,k):
    with b.at(p,k=k):
        prof=[(.19,.03),(.55,0),(.84,-.34),(.86,-1.01),(1.03,-1.36),(1.16,-1.44),(1.12,-1.58),(.94,-1.58),(.76,-1.04),(.62,-.54),(.06,-.45)]
        b.lathe(prof if not b.lod else [(.45,0),(.81,-.44),(1.14,-1.55)],M,'7d573c',6 if b.lod else 16,smooth=False)
        b.stick((0,.51,0),(0,-1.86,0),.103,iron,M)
        if b.lod:return
        b.stick((0,-1.68,0),(0,-1.98,0),.216,brass,M,9,.139)
        b.stick((0,-1.06,0),(0,-.98,0),.884,brass,M,16)
        b.stick((0,-.41,0),(0,-.33,0),.852,brass,M,16)
        with b.detail():
            for i in range(12):
                with b.at(r=(0,i*30,0)):
                    for s in signs:
                        b.beam((0,-.84,.86),(.142*s,-.56,.86),.065,.06,brass,M)
def offering(b,p,k=1):
    with b.at(p,k=k):
        if b.lod:return
        with b.detail():
            b.stick((0,.25,0),(0,-.97,0),.025,'b68b58')
            for j in range(3):
                a=-.31*j-.18
                b.stick((0,a+.06,0),(0,a-.16,0),.096,heart,W,7,.046)
            for i in range(-2,3):
                b.stick((0,-.82,0),(.17*i,-1.01,.02),.022,oak,W,5)
                b.stick((.17*i,-.99,.02),(.22*i,-1.72+.18*abs(i),.02),.084,bone,'plaster',6,.022)

def well(b):
    # The bell over the black spring. Stay within the central 4.6 m.
    b.stick((0,-1.55,0),(0,.15,0),2.19,'595749','ashlar',16,2.06)
    b.stick((0,.12,0),(0,.28,0),1.87,'746d5c',S,16)
    b.stick((0,.23,0),(0,.55,0),1.29,'293735','glassdark',16)
    if not b.lod:b.colbox((0,-.68,0),(3.27,1.67,3.27))
    for j in range(3):
        n=14 if not b.lod else 9
        for i in range(n):
            with b.at(r=(0,360*(i+j*.5)/n,0)):
                b.rock((0,.39+j*.278,1.31),(8.4/n,.295,.47 if j<2 else .61))
                if j==1 and not b.lod:
                    b.colbox((0,.54,1.31),(.61,1.08,.52))
                    if i%3==0:b.turf((0,.66,1.52),.38,True)
    for s in signs:
        with b.at(k=(s,1,1)):
            b.tree(1.34,-.35,-.28,6.42+s*.84,.604,-.43,0)
            b.path([(1.42,.03,-.18,.62),(1.39,2.37,-.32,.47),(1.67,4.33,-.32,.41),(1.29,5.45,-.26,.37),(.75,6.14,-.37,.29),(-.46,6.66,-.21,.13),(-1.17,7.52,-.29,.043)],oak,T,12,.17)
            b.path([(1.27,4.36,-.26,.44),(.45,5.49,-.46,.33),(-.72,5.79,-.33,.24),(-1.59,6.44,.06,.13),(-1.96,7.07,.35,.024)],dark,T,10,.16)
            b.root([(1.97,-.37,.65,.25),(1.56,.33,.89,.36),(1.32,1.68,.11,.42),(1.4,3.28,-.23,.57),(1.03,4.38,-.32,.43)],1,True)
            b.root([(.93,-.52,-1.61,.32),(1.46,.42,-1.06,.41),(1.32,1.37,-.53,.46),(1.33,2.79,-.27,.52)])
            b.beam((1.32,3.42,-.15),(.53,4.56,-.15),.19,.21,heart)
            if not b.lod:
                for j in range(4):
                    b.turf((1.64*cos(j*1.5),.29,1.58*sin(j*1.5)),.43,True)
                for i in range(3):offering(b,(1.26-.19*i,4.46,.15),1.02-.18*i)
                for i in range(4):
                    b.stick((1.31,2.32+i*.13,-.29),(1.31,2.43+i*.13,-.29),.715,'987043','leather',12)
    b.beam((-1.92,4.46,0),(1.99,4.55,0),.39,.43,dark,coll=True)
    bell(b,(0,4.17,0),.81)
    b.beam((0,4.51,-.12),(0,4.51,1.54),.19,.19,heart)
    b.lamp((0,3.93,1.47))
    b.jar((-.41,1.095,1.29),.73)
    b.jar((.54,1.095,1.27),.97,'64523e')
    if not b.lod:
        b.colbox((0,3.48,0),(1.46,1.46,1.46))
        for i in range(12):
            with b.at(r=(0,30*i+12,0)):
                b.rock((0,.145,1.87),(.92,.197,.59))
                if i%2==0:b.leaf((0,.22,1.62),.53)
def gate(b):
    b.economy=True
    for s in signs:
        with b.at(k=(s,1,1)):
            b.solidbox((4.87,.92,0),(2.14,4.88,2.79),'60584c','ashlar',True)
            for j in range(7 if not b.lod else 2):
                h=.49 if not b.lod else 1.72
                for f in signs:
                    b.rock((4.89,h*(j+.39),f*1.17),(2.57-.08*j,h+.03,.82))
                if not b.lod:
                    for a in signs:b.rock((4.87+a*(.99-j*.03),h*(j+.4),0),(.62,h+.04,1.67))
            b.clip((4.88,3.38,0),(2.58,.42,3.29),'75674f',S,.13)
            b.tree(4.91,-.29,1.43,8.62+s*.93,.91,.16,0)
            b.path([(4.93,2.63,-.39,1.1),(4.18,5.33,-.33,.83),(3.46,6.3,-.32,.72),(1.39,7.36,-.1,.55),(.05,8.43,-.18,.44),(-.51,10.34,.08,.29),(-1.77,11.72,.06,.13),(-2.51,12.94,.26,.028)],oak,T,11,.138)
            b.path([(1.73,7.21,-.1,.56),(2.34,8.59,-.04,.38),(3.15,9.48,-.28,.22),(3.92,11.12,-.45,.086)],dark,T,9)
            b.path([(4.66,6.33,-.34,.68),(5.52,8.19,-.57,.46),(6.09,8.9,-.66,.28),(6.32,10.32,-.42,.043)],dark,T,8)
            for a in signs:
                b.root([(6.17,-.72,2.33*a,.37),(5.72,.61,1.79*a,.52),(4.61,3.27,1.49*a,.63),(4.29,5.47,.86*a,.53),(4.91,7.69,-.18,.71)],1,a==1)
                b.beam((3.86,5.52,.62*a),(2.02,6.84,.62*a),.53,.49,dark,coll=True)
            b.beam((4.29,4.06,0),(4.13,6.87,0),.81,1.47,dark,coll=True)
            if not b.lod:
                for j in range(3):b.stick((4.31,4.54+.16*j,-.11),(4.31,4.68+.16*j,-.11),1.06,'8e6b46','leather',10)
                b.earth(4.92,1.62,2.04)
                for j in range(3):offering(b,(3.19-j*.28,6.75,1.02),.61-.08*j)
    b.beam((-5.59,6.88,0),(5.71,6.94,0),1.81,.82,oak,coll=True)
    b.beam((-5.62,7.48,0),(5.48,7.57,0),2.03,.42,dark,coll=True)
    for x in (-2.64,-1.92,0,1.92,2.64):
        b.solidbox((x,7.09,0),(.19,1.36,2.12),iron,M)
    bell(b,(0,6.65,0),.723)
    if b.lod:b.stick((0,6.46,0),(0,6.69,0),.46,brass,M)

def stall(b):
    if not b.lod:b.mark('stall',(0,2.4,1.7))
    shingle(b,.12,.26,2.54,5.92,2.38,.63)
    for s in signs:
        b.beam((s*2.52,-1.53,-.84),(s*2.63,3.19,-.82),.25,.31,dark,coll=True)
        b.root([(s*2.91,-.55,.96,.29),(s*2.66,.32,1.14,.39),(s*2.6,1.43,1.17,.25),(s*2.3,2.33,1.13,.24),(s*1.46,2.58,1.02,.21)],.84,s<0)
        b.beam((s*2.53,.98,-.85),(s*2.58,2.46,1.22),.16,.22,oak)
    b.solidbox((0,.41,.74),(4.92,.95,.77),dark,W,True)
    b.clip((0,.981,.74),(5.06,.19,1.03),heart)
    if not b.lod:
        for i in range(18):
            b.clip(((i-8.5)*.268,.46,1.14),(.255,.91,.11),b.pick(wood))
        b.beam((-2.49,.19,1.19),(2.53,.19,1.19),.135,.1,dark)
        for i in range(4):
            x=-1.79+i*1.17
            b.clip((x,1.12,.84),(1.11,.12,.72),oak)
            b.clip((x,1.21,1.16),(1.12,.21,.096),heart)
            for j in signs:b.clip((x+j*.535,1.21,.83),(.075,.21,.72),dark)
            if i==1:
                for j in range(6):
                    b.path([(x-.45+j*.17,1.26,1.16,.055),(x-.43+j*.17,1.32,.86,.104),(x-.46+j*.17,1.29,.58,.03),(x-.42+j*.17,1.33,.44,.093)],'898675','scales',7,.043)
            elif i==2:
                for j in range(3):b.jar((x+(j-1)*.33,1.18,.81),b.u(.52,.79))
            else:
                for j in range(13):
                    p=(x+b.u(-.39,.39),1.27+.145*(j//9),b.u(.63,1.01))
                    B.rock(b,p,(.174,.15,.162),'plaster',b.pick(['a37a42','946235','795038'] if i else greens),sub=1)
                    if j%4==0:b.leaf(p,.26,5)
    if b.lod:
        for i in range(4):
            x=-1.79+i*1.17
            b.solidbox((x,1.19,.82),(1.11,.24,.77),heart)
            for j in range(3):b.stick((x+.33*(j-1),1.28,.81),(x+.33*(j-1),1.54,.81),.16,[moss,'827e70','945334','855733'][i],W,4,.11)
        for j in range(9):b.stick((-1.94+.28*j,2.44,1.08),(-1.9+.28*j,1.83,1.08),.089,moss,W,4,.13)
        for j in range(6):
            b.solidbox((.09,2.87+.107*j,1.41-.439*j),(5.86,.21,.46),b.pick(roofcol),'slate')
    else:
        for j in range(5):b.colbox((-1.91+j*.97,1.2,.82),(.94,.34,.67))
        for s in signs:
            b.rock((s*2.57,.18,-.83),(.53,.54,.55))
            b.beam((s*2.41,-.21,-.87),(s*2.54,1.31,.21),.25,.26,oak)
        b.beam((-2.51,.8,.24),(2.51,.82,.24),.19,.14,heart)
    rack(b,-1.21,2.39,1.07,1.68)
    trap(b,2.37,1.45,.93)
    trap(b,1.85,1.53,.7)
    with b.at((-.14,0,-.93)):b.beam((-2.6,2.92,0),(2.71,2.92,0),.23,.26,oak)
    if not b.lod:
        for j in range(3):offering(b,(1.76+j*.26,2.53,1.16),.41+j*.041)

def review():
    import bpy,mathutils
    from PIL import Image
    V3=mathutils.Vector
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=5 if 'fine' not in args else 14
    sc.cycles.use_denoising=True
    sc.cycles.max_bounces=2
    sc.render.threads_mode='FIXED'
    sc.render.threads=6
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    outdir=os.path.join(HERE,'..','pictures')
    def new(obj,p):
        o=bpy.data.objects.new(obj.name,obj)
        sc.collection.objects.link(o)
        o.location=p
        return o
    def surface(o):
        m=bpy.data.materials.new('mud')
        m.use_nodes=True
        nt=m.node_tree
        def node(k):return nt.nodes.new('ShaderNode'+k)
        link=nt.links.new
        bs=nt.nodes['Principled BSDF']
        bs.inputs['Roughness'].default_value=.76
        if o is None:
            bs.inputs['Base Color'].default_value=(.083,.087,.071,1)
            return m
        c=node('VertexColor');c.layer_name=o.data.color_attributes[0].name
        uv=node('UVMap');uv.uv_map=o.data.uv_layers[1].name
        sep=node('SeparateXYZ');link(uv.outputs[0],sep.inputs[0])
        mult=node('Math');mult.operation='SUBTRACT';mult.inputs[0].default_value=1
        link(sep.outputs[1],mult.inputs[1])
        k=node('Math');k.operation='MULTIPLY';k.inputs[1].default_value=2.45 if night else .89
        link(mult.outputs[0],k.inputs[0])
        link(k.outputs[0],bs.inputs['Emission Strength'])
        link(c.outputs[0],bs.inputs['Emission Color'])
        mix=node('MixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.82
        link(c.outputs[0],mix.inputs[1]);link(c.outputs[1],mix.inputs[2])
        link(mix.outputs[0],bs.inputs['Base Color'])
        return m
    def setup(night):
        for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
        bpy.ops.mesh.primitive_plane_add(size=650)
        bpy.context.object.data.materials.append(surface(None))
        sc.world.use_nodes=True
        bg=sc.world.node_tree.nodes['Background']
        bg.inputs[0].default_value=(.063,.107,.23,1) if night else (.54,.67,.8,1)
        bg.inputs[1].default_value=.77 if night else .82
        l=bpy.data.lights.new('sun','SUN')
        l.energy=1.21 if night else 4.1
        l.color=(.49,.69,1) if night else (1,.88,.71)
        l.angle=.105
        new(l,(0,0,20)).rotation_euler=(.88,0,-.72)
        sc.camera=new(bpy.data.cameras.new('eye'),(0,0,0))
    def add(nm,x=0,y=0):
        old=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',nm+'.glb'))
        top=0
        for o in set(bpy.data.objects)-old:
            if not o.parent:o.location+=V3((x,y,0))
            if o.name.startswith('at_cool'):
                l=bpy.data.lights.new('lamp','POINT');l.color=(.53,1,.68);l.energy=84 if night else 23;l.shadow_soft_size=.31
                new(l,o.location+V3((0,-.23,0)))
            if o.type!='MESH':continue
            if o.name.split('.')[0] not in (['far'] if far else ['mesh','det']):
                o.hide_render=True;continue
            top=max(top,max((o.matrix_world@V3(v)).z for v in o.bound_box))
            mat=surface(o)
            for slot in o.material_slots:slot.material=mat
        return top
    def snap(title,pos,tar,w,h,span):
        cam=sc.camera;cam.location=pos
        delta=V3(tar)-V3(pos)
        cam.rotation_euler=delta.to_track_quat('-Z','Y').to_euler()
        cam.data.lens=36*delta.length/span
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.filepath=os.path.join(outdir,title+'.png')
        bpy.ops.render.render(write_still=True)
        return Image.open(sc.render.filepath).convert('RGB')
    if 'street' in args:
        # Aligned frontages on a 12 m pitch, with an extra half bay for the hall.
        # A parallel camera holds the same scale across both 108 m elevations.
        road=[('hs_glow_e',-45,2.1),('hm_glow_01',-33,2.42),('hs_glow_a',-21,2.12),
              ('hm_glow_02',-4,5.8),('hs_glow_c',13,2.22),('hm_glow_00',25,2.53),
              ('hs_glow_d',37,2.35),('hs_glow_b',49,1.95)]
        far=False
        rows=[]
        for night in (False,True):
            setup(night)
            for nm,x,y in road:add(nm,x,y)
            sc.camera.data.type='ORTHO'
            sc.camera.data.ortho_scale=110
            sc.cycles.samples=6
            rows.append(snap('street_'+('night' if night else 'day'),(2,-12,10.73),(2,0,8.21),3300,600,110))
        sheet=Image.new('RGB',(3300,1208),(16,16,18))
        for i,row in enumerate(rows):sheet.paste(row,(0,608*i))
        sheet.save(os.path.join(outdir,'street.jpg'),quality=96,subsampling=0)
        sheet.resize((1584,580),Image.Resampling.LANCZOS).save(os.path.join(outdir,'lineup.jpg'),quality=96)
    for view in ('close','hero','rear','eye','far','night'):
        if view not in args:continue
        far=view=='far';night=view=='night';ims=[]
        for nm in selected:
            setup(night)
            h=add(nm)
            r=10.6 if nm.endswith('02') else 7 if nm.startswith('tk') else 3.4 if nm.endswith(('03','04')) else 5.1
            t=(0,0,h*.451)
            span=max(r*3.02,h*1.59)
            if view=='close':p=(2,-9,1.69);t=(.5,-2.42,1.8);span=6.95
            if view=='hero':p=(r*2.42,-r*4.48,h*.78)
            if view=='rear':p=(-r*2.21,r*2.81,h*.92)
            if view=='eye' or view=='night':p=(-2.5,-10-r*.57,1.7)
            if view=='far':p=(17,-78,1.7);span=max(24,span)
            w=920 if view=='close' or 'fine' in args else 420
            ims.append(snap(nm+'_'+view,p,t,w,int(w*.81),span))
        cols=min(len(ims),3)
        sheet=Image.new('RGB',(w*cols,ims[0].height*math.ceil(len(ims)/cols)))
        for i,im in enumerate(ims):sheet.paste(im,(i%cols*w,i//cols*im.height))
        sheet.save(os.path.join(outdir,view+'.jpg'),quality=94)


jobs={'hm_glow_01':shop,'hs_glow_a':spire,'hs_glow_c':twins,'hm_glow_00':cottage,'hs_glow_e':yard,'hs_glow_b':workshop,'hs_glow_d':loghouse,'hm_glow_02':hall,'hm_glow_03':well,'tk_gate_glow':gate,'hm_glow_04':stall}
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
selected=[name for name in jobs if not any(a in [k.split('_')[-1] for k in jobs] for a in args) or name.split('_')[-1] in args]
if __name__=='__main__':
    if 'review' in args:review()
    else:
        for i,(name,fn) in enumerate(jobs.items()):
            if name in selected:build(fn,name,152+i)
