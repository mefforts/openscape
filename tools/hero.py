"""The lamplighter. Design dimensions below in mm. Build with background Blender."""
import os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from creatures import B, J, stick, tube, hexc, norm, np, rot
from math import sin, cos, pi

def skeleton():
    rows=[('root','',(0,1.,0)),('spine','root',(0,1.12,0)),('chest','spine',(0,1.30,0)),
          ('neck','chest',(0,1.50,0)),('head','neck',(0,1.58,-.01))]
    for s,x in (('l',-1),('r',1)):
        rows.extend([('arm_'+s,'chest',(x*.195,1.435,0)),('fore_'+s,'arm_'+s,(x*.235,1.165,0)),
            ('hand_'+s,'fore_'+s,(x*.25,.925,-.02)),('leg_'+s,'root',(x*.095,.97,0)),
            ('shin_'+s,'leg_'+s,(x*.105,.52,0)),('foot_'+s,'shin_'+s,(x*.105,.09,.01))])
    for i in range(4): rows.append((f'cape{i}','chest' if not i else f'cape{i-1}',(0,1.42-.30*i,.13+.025*i)))
    return J(rows+[('scarf0','neck',(.13,1.49,.09)),('scarf1','scarf0',(.19,1.42,.32)),('scarf2','scarf1',(.19,1.36,.56))])

ink='202135';coal='303046';blue='414662';tin='828797';steel='bbb9b6';light='fff0c9'
teal='197987';sea='38a5a4';deep='103950';rust='c15a32';red='d03331';wine='741c31'
umber='482935';hide='834533';tan='c27541';gold='ffbf54';amber='ba6931';ice='73faff'
def mix(a,b,f):return {a:1-f,b:f}
def point(p):return np.asarray(p)*.001

class Maker:
    def __init__(self):
        self.b=B(31)
        self.joints,self.ix=skeleton()

    def path(self,bone,rows,c,n=8,layer='paint',sq=1,cap=True,smooth=True,emit=0):
        pts=[(point(r[:3]),r[3]*.001,r[4]*.001,r[5] if len(r)>5 else bone) for r in rows]
        tube(self.b,self.ix,pts,layer,c if isinstance(c,str) else 'ffffff',n,sq,cap=cap,
             smooth=smooth,tints=None if isinstance(c,str) else c,emit=emit)

    def mesh(self,bone,V,F,c,layer='paint',smooth=0,emit=0,flip=False):
        V=point(V);F=np.array(F)
        if flip:F=F[:,::-1]
        T=V[F];nn=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
        N=None
        if smooth:
            vn=np.zeros_like(V)
            for i in range(3):np.add.at(vn,F[:,i],nn)
            N=norm((1-smooth)*nn[:,None]+smooth*norm(vn)[F])
        if isinstance(c,list):c=np.array([hexc(v) for v in c])[F]
        if isinstance(bone,str):stick(self.b,self.ix,bone,lambda:self.b.tri(T,N,None,layer,c,emit=emit))
        else:
            j=np.zeros((len(V),4));w=j.copy()
            for i,d in enumerate(bone):
                for k,(key,f) in enumerate(({d:1} if isinstance(d,str) else d).items()):
                    j[i,k]=self.ix[key];w[i,k]=f
            self.b.tri(T,N,None,layer,c,emit=emit,J=j[F],W=w[F])

    def grid(self,bone,V,c,loop=False,**kw):
        V=np.asarray(V);m,n=V.shape[:2];F=[]
        for i in range(m-1):
            for k in range(n-int(not loop)):
                a=i*n+k;b=i*n+(k+1)%n
                F.extend([(a,b,b+n),(a,b+n,a+n)])
        if not isinstance(bone,str) and len(bone)==m:bone=[x for x in bone for _ in range(n)]
        if isinstance(c,list) and len(c)==m:c=[x for x in c for _ in range(n)]
        self.mesh(bone,V.reshape(-1,3),F,c,**kw)

    def rings(self,bone,rows,c,n=10,layer='paint',sq=.8,cap=True,smooth=.65,tilt=(0,0),emit=0):
        # Planar sections with independent cant, useful for boot soles and articulated cuffs.
        a=np.arange(n)*2*pi/n
        u,v=np.sign(np.cos(a))*abs(np.cos(a))**sq,np.sign(np.sin(a))*abs(np.sin(a))**sq
        V=[];W=[]
        for r in rows:
            x,y,z,w,h=r[:5];dx,dz=r[6] if len(r)>6 else tilt
            V.append(np.stack([x+w*u,y+dx*u+dz*v,z+h*v],1))
            W.append(r[5] if len(r)>5 else bone)
        C=c if isinstance(c,list) else [c]*len(rows)
        self.grid(W,V,C,True,layer=layer,flip=True,smooth=smooth,emit=emit)
        if cap:
            for i in (0,-1):
                if not isinstance(W[i],str):continue
                self.mesh(W[i],V[i],[(0,j,j+1) for j in range(1,n-1)],C[i],layer,emit=emit,flip=i==-1)

    def badge(self,bone,V,d,c,edge=None,bevel=.84,emit=0,layer='paint'):
        # Outer arris, bright bevel and a folded face, along a common relief vector.
        V=np.array(V,float);d=np.array(d);o=V.mean(0);n=len(V)
        Q=np.concatenate([V-d*.48,V,o+(V-o)*bevel+d*.52,[o+d]])
        flip=np.cross(V[1]-V[0],o-V[0])@d<0
        F=[(i,(i+1)%n,(i+1)%n+n) for i in range(n)]+[(i,(i+1)%n+n,i+n) for i in range(n)]
        self.mesh(bone,Q,F,hexc(c)*.45,flip=flip)
        self.mesh(bone,Q,np.array(F)+n,edge or hexc(c)*1.24,layer,flip=flip,emit=emit)
        self.mesh(bone,Q,[(2*n+i,2*n+(i+1)%n,3*n) for i in range(n)],c,layer,.28,emit,flip)
        self.mesh(bone,V,[(0,i,i+1) for i in range(1,n-1)],hexc(c)*.46,flip=not flip)

    def jewel(self,bone,p,w,h,c,side=False,emit=0,depth=5):
        # Seat small fittings on the actual folded surface, including mounted
        # stones on top of other fittings. Ray in the local modelling frame.
        d=np.array([1.,0,0] if side else [0,0,-np.sign(depth)])
        x,y,z=self.seat(p,d)
        if side and bone.startswith('fore_') and w==32:x+=4
        V=[(x if side else x+u,y+v,z+u if side else z) for u,v in [(0,h),(w,0),(0,-h),(-w,0)]]
        self.badge(bone,V,(depth,0,0) if side else (0,0,-depth),c,emit=emit)

    def seat(self,p,axis):
        b=self.b
        R=b.M[:3,:3]
        pos=R@point(p)+b.M[:3,3]
        direction=R@axis
        T=np.concatenate([q['p'] for q in b.k['s']])
        sel=((T.max(1)>pos-.034)&(T.min(1)<pos+.034)).all(1)
        T=T[sel]
        a=T[:,0]-pos
        u=T[:,1]-T[:,0];v=T[:,2]-T[:,0]
        n=np.cross(u,v)
        denom=n@direction
        denom=np.where(abs(denom)>1.e-12,denom,np.nan)
        x=(np.cross(v,a)@direction)/denom
        y=(np.cross(a,u)@direction)/denom
        depth=(n*a).sum(1)/denom
        hits=depth[(x>=-1.e-6)&(y>=-1.e-6)&(x+y<=1.000001)&(abs(depth)<.031)]
        return np.array(p)+axis*(max(hits)*1000-1.1 if len(hits) else 0.)

    def cord(self,bone,pts,r,c,n=5,layer='paint'):
        self.path(bone,[(*p,r,r) for p in pts],c,n,layer,cap=False,smooth=False)

    def hood(self):
        H=[(238,1560,12,14),(205,1592,66,78),(160,1634,104,128),(90,1660,120,152),(15,1668,124,152),(-50,1676,126,158),(-100,1684,122,156),(-128,1690,114,150)]
        V=[]
        for i,(z,y,w,h) in enumerate(H):
            row=[]
            for k in range(20):
                a=k*pi/10;u=sin(a);v=cos(a)
                peak=(22 if k==0 else -7 if .45<abs(u)<.9 and v>0 else 0) if i>=3 else 0
                row.append((u*w,y+v*h*(1 if v>0 else 1.22)+peak,z-(30*v if z<0 else 0)+30*max(0,-v)*(z<50)))
            V.append(row)
        V=np.array(V)
        self.mesh('head',V[0],[(0,i,i+1) for i in range(1,19)],deep,flip=True)
        self.grid('head',V,[deep,deep,teal,teal,teal,sea,teal,deep],True,layer='fabric',smooth=.69)
        self.grid('head',(V-[0,1674,0])*[.935,.95,.94]+[0,1674,0],rust,True,layer='fabric',flip=True,smooth=.7)
        # Turn the edge of the hood back on itself. A pale seam follows the peak.
        lip=V[-1];out=norm((lip-[0,1680,-112])*[1,1,0])
        self.grid('head',[V[-2]+out,lip+out*4,lip+out*4-[0,0,7],lip-out-[0,0,10],lip-out*6-[0,0,8],lip-out*10+[0,0,8]],
                  [teal,deep,amber,gold,light,rust],True,smooth=.28)
        for k in (1,19,4,16):
            seam=V[2:,k]
            self.cord('head',seam,2.6,'277180')
        start=len(self.b.k['s'])
        self.face()
        # Pull the hairline inside the crown without shrinking the jaw.
        for part in self.b.k['s'][start:]:
            p=part['p']
            f=np.clip((p[...,1]-1.697)/.105,0,1)
            p[...,0]*=1-.22*f
            p[...,1]-=.017*f*f
            p[...,2]+=.013*f*f

    def face(self):
        # Half sections, chin to crown. Denser under the eyes and around the smile.
        rows=[(1570,24,-119,-96,'a45742'),(1584,42,-134,-91,'d58960'),
              (1598,58,-137,-75,'eeab78'),(1616,69,-137,-63,'e89a6a'),
              (1633,77,-136,-53,'eea471'),(1657,86,-134,-44,'ffb27d'),
              (1672,89,-132,-43,'e28b62'),(1685,91,-130,-43,'bc6a50'),
              (1699,91,-138,-40,'f1a571'),(1715,92,-138,-39,'ffb779'),
              (1759,89,-129,-33,'e99a64'),(1791,68,-106,-27,'af6144'),(1810,36,-71,-23,'853f33')]
        V=[];C=[]
        for i,(y,w,z,side,c) in enumerate(rows):
            row=[]
            for j,(a,f) in enumerate([(0,0),(.16,.012),(.32,.04),(.49,.088),(.65,.16),(.81,.30),(.94,.55),(1,1),(.88,1.74),(0,2.12)]):
                sculpt=(-4 if i in (5,6) and j in (3,4) else 4 if i==7 and j in (2,3,4) else 0)
                row.append((a*w,y+(4*a if i<4 else 0),z+(side-z)*f+sculpt))
                C.append(hexc(c if not (i==5 and j in (3,4,5)) else 'ff9167')*(1-.32*a**3))
            V.append(row)
        hair='38202b';lash='271823'
        for s in [-1,1]:
            with self.b.at(k=(s,1,1)):
                self.grid('head',V,C,layer='skin',smooth=.88,flip=True)
                def patch(rows,colors):
                    P=[[(x,y,z),(x,Y,z+.1)] for x,y,Y,z in rows]
                    self.grid('head',P,colors,smooth=.93)
                # Dark socket, upper lash, and a warm bounce under the eyes
                patch([(12,1674,1676,-134),(20,1668,1685,-134),(33,1665,1689,-132),
                       (48,1667,1689,-129),(61,1671,1685,-121),(69,1684,1685,-115)],lash)
                patch([(14,1674,1675,-135),(22,1669,1682,-135),(34,1666,1686,-134),
                       (48,1669,1685,-131),(58,1672,1682,-125),(63,1677,1679,-122)],'fff0d5')
                patch([(17,1665,1666,-135),(29,1660,1663,-134),(44,1661,1664,-131),(57,1667,1668,-124)],'c26a50')
                # Limbal rim, iris, pupil and two tiny reflected lights
                for x,y,z,w,h,c in [(36,1676,-136.6,11,10.2,lash),(36,1676,-137.3,9.7,9.9,'208284'),
                    (36,1674,-138.1,8.5,7,'51cec0'),(36,1678,-138.8,6.5,7.4,'121628'),
                    (36+s*4,1682,-140,2.95,2.95,'ffffff'),(36-s*5,1671,-139,1.6,1.6,'fff8c4')]:
                    n=14 if w>4 else 7
                    P=[(x+w*cos(a),y+h*sin(a),z+.18*w*cos(a)) for a in np.arange(n)*2*pi/n]
                    self.mesh('head',P,[(0,i,i+1) for i in range(1,n-1)],c,flip=True)
                b=2*s
                patch([(12,1697,1702,-140),(19,1696,1705,-140),(43,1699+b,1709+b,-135),
                       (55,1700+b,1708+b,-130),(73,1694,1696,-116)],hair)
                for x,y,z,r in [(55,1658,-129,1.6),(63,1661,-123,1.3),(49,1653,-131,1.2),(38,1656,-135,1)]:
                    self.mesh('head',[(x-r,y,z-1),(x,y+r,z),(x+r,y,z+1),(x,y-r,z)],[(0,1,2),(2,3,0)],'ac5942')
                # Nose bridge, nostril, cupid's bow and the two corners at different heights
                self.grid('head',[[(0,1640,-145),(9,1643,-141),(16,1646,-135)],
                    [(0,1648,-158),(9,1648,-151),(16,1649,-135)],
                    [(0,1655,-157),(7,1654,-147),(12,1656,-135)],
                    [(0,1683,-134),(7,1683,-131),(11,1684,-128)],
                    [(0,1697,-138),(7,1697,-137),(12,1697,-134)]],
                    ['9c493d','e48354','ffc08a','f7ac77','ef9a6e'],layer='skin',smooth=.7,flip=True)
                patch([(6,1643,1644,-146),(11,1642,1646,-143),(16,1646,1647,-137)],'73312d')
                patch([(0,1614,1624,-142),(8,1615,1625,-142),(19,1617,1623,-139),
                       (31,1622+s,1623+s,-133)],['ce7055','e28062','c26855','aa5642'])
                patch([(0,1619,1622,-143),(11,1619,1622,-142),(23,1621,1623,-138),
                       (32,1624+s,1625+s,-133)],'642633')
                self.path('head',[(74,1750,-84,24,25),(83,1697,-84,20,24),(80,1656,-80,14,21),(69,1624,-94,3,5)],
                          [hair,'572d2b',hair,'291a24'],8)
        self.rings("head",[(0,1729,-50,93,91),(0,1755,-45,95,93),(0,1794,-40,79,72),(0,1818,-35,49,56)], [hair,"532729",hair,hair],16)
        for i,(x,end,y) in enumerate([(-62,-84,1684),(-40,-69,1711),(-17,-48,1700),(12,-23,1717),
                (20,14,1727),(26,56,1701),(45,80,1688)]):
            self.path('head',[(x,1780,-88,22,17),(x,1761,-127+abs(x)*.34,29,22),
                ((x+end)*.5,1736,-141+abs(x)*.31,22,14),(end,y,-149+abs(end)*.34,2,3)],
                [hair,'47212a','582831',hair],8,sq=.72)

    def cloak(self):
        V=[];W=[];C=[]
        for i,(y,w,z,curve,weight) in enumerate([
            (1490,133,122,91,'chest'),(1410,205,151,94,mix('chest','cape0',.46)),
            (1290,188,163,86,mix('cape0','cape1',.35)),(1130,176,206,63,'cape1'),
            (968,185,250,55,mix('cape1','cape2',.5)),(815,216,280,75,'cape2'),
            (705,275,308,115,mix('cape2','cape3',.5)),(545,309,345,144,'cape3')]):
            row=[]
            for k in range(21):
                t=k/10-1;f=i/7
                pleat=cos(t*pi*5+.32)*.7+sin(t*pi*2-.17)
                cut=(max(-t,0)*175+abs(t)*70-75+abs(t+.16)*45+([0,12,34,9][k%4]))*f**5
                row.append([w*t+f**3*69, y+cut,z-curve*t*t+pleat*(4+f*18)])
                C.append(hexc([deep,teal,teal,teal,teal,"126177","12506a",deep][i])*(.91+.215*pleat))
            V.append(row);W.append(weight)
        V=np.array(V)
        self.grid(W,V,C,layer='fabric',flip=True,smooth=.58)
        self.grid(W,V-[0,0,4],rust,layer='fabric',smooth=.5)
        self.embroidery(V,W)
        # Shoulder capelet. Keep the centre free for the back socket.
        M=[]
        for i,(w,z,y) in enumerate([(122,110,1503),(199,170,1449),(235,190,1389),(248,218,1333)]):
            row=[]
            for k in range(17):
                a=(k-8)*1.44/8;fold=8*cos(k*pi/2)*i/3
                row.append(((w+fold)*sin(a),y-(i/3)**2*(42*cos(a*3)+19*cos(k*pi/2)),(z+fold)*cos(a)))
            M.append(row)
        M=np.array(M);M=np.concatenate([M[:-1], [M[-1]*.78+M[-2]*.22],M[-1:]])
        mw=['chest','chest',mix('chest','cape0',.22),mix('chest','cape0',.33),mix('chest','cape0',.36)]
        mw[2:]=[mix("chest","cape0",q) for q in (.44,.86,.92)]
        self.grid(mw,M,[deep,teal,sea,teal,deep],layer='fabric',flip=True,smooth=.29)
        self.grid(mw,M*[.99,1,.985],rust,layer='fabric')
        self.grid(mw[-2:],[M[-2]*[1.01,1,1.014],(.64*M[-2]+.36*M[-1])*[1.01,1,1.014]],[gold,light],flip=True)
        # Winds of the scarf pass one another under the chin
        for i,sg in enumerate((1,-1)):
            self.rings('neck',[(0,1447+i*42,-16,144-i*5,130-i*4,mix('neck','chest',.75)),
                (0,1462+i*43,-17,162-i*6,147-i*5,mix('neck','chest',.62)),
                (0,1495+i*43,-16,165-i*8,151-i*7,mix('neck','chest',.4)),
                (0,1514+i*45,-16,159-i*12,145-i*9,mix('neck','chest',.24)),
                (0,1528+i*47,-14,122,120)], [wine,'aa2130',red,'ff5837',wine],
                16,'fabric',sq=.9,tilt=(sg*23,11))
        self.rings('neck',[(5,1514,0,145,143),(0,1563,-5,137,133),(0,1580,-6,112,113)],
                   [wine,red,'ff6742'],14,'fabric',tilt=(9,-4))
        tail=[];W=[]
        for x,y,z,w,t,bone in [(105,1518,84,34,0,'neck'),(143,1500,195,55,.43,'scarf0'),
            (199,1448,334,60,.87,'scarf1'),(263,1429,473,55,1.2,mix('scarf1','scarf2',.5)),
            (341,1409,606,57,1.42,'scarf2'),(389,1344,727,52,1.04,'scarf2'),(405,1258,837,42,.63,'scarf2')]:
            tail.append([(x+w*u*cos(t)-v*12*sin(t),y+w*u*sin(t)+v*12*cos(t),z+(u*55+v*28 if z>800 else -u*14)) for u,v in [(-1,0),(-.31,1),(.46,.3),(1,0),(.46,-.5),(-.31,.2)]])
            W.append(bone)
        # Gold stitching turns around the free end of the scarf.
        for a,b in [(.53,.60),(.72,.88)]:
            strip=[];P=np.array(tail[-2:])
            for t in (a,b):
                ring=P[0]*(1-t)+P[1]*t
                strip.append(ring+norm(ring-ring.mean(0))*[2,2,1]+np.array([-2,2,0]))
            self.grid("scarf2",strip,[gold,light],True,flip=True)
        self.grid(W,tail,[wine,red,'eb442b',red,'ff6040',red,wine],True,layer='fabric',smooth=.46,flip=True)
        self.mesh('scarf2',tail[-1],[(0,i,i+1) for i in range(1,5)],wine,flip=True)

    def embroidery(self,V,W):
        # Clip embroidery against each triangle of the cloth in panel space. Each
        # clipped vertex inherits the same barycentric blend of cape joints.
        tris=[];weights=[];colors=[]
        def applique(poly,c,rise=2.4):
            poly=np.array(poly,float)
            lo=np.floor(poly.min(0)).astype(int);hi=np.ceil(poly.max(0)).astype(int)
            for i in range(lo[1],hi[1]):
                for k in range(lo[0],hi[0]):
                    for f in [[(k,i),(k+1,i+1),(k+1,i)],[(k,i),(k,i+1),(k+1,i+1)]]:
                        inv=np.linalg.inv(np.array([[x,y,1] for x,y in f]))
                        q=np.c_[poly,np.ones(len(poly))]@inv
                        for dim in range(3):
                            if len(q)<3:break
                            out=[]
                            for a,b in zip(q,np.roll(q,-1,axis=0)):
                                if a[dim]>=0:out.append(a)
                                if a[dim]*b[dim]<0:out.append(a+(b-a)*a[dim]/(a[dim]-b[dim]))
                            q=out
                        for j in range(1,len(q)-1):
                            A=np.array([q[0],q[j],q[j+1]])
                            if abs(np.linalg.det(A))<1e-6:continue
                            if np.linalg.det(A)<0:A=A[::-1]
                            tris.extend(A@np.array([V[y,x] for x,y in f])+[0,0,rise])
                            colors.extend([c]*3)
                            for row in A:
                                d={}
                                for (_,y),v in zip(f,row):
                                    for key,w in ({W[y]:1} if isinstance(W[y],str) else W[y]).items():
                                        d[key]=d.get(key,0)+max(0,v)*w
                                weights.append(d)
        for base,width,c in [(6.56,.065,gold),(6.74,.19,gold),(6.93,.069,deep)]:
            applique([(0,base),(20,base),(20,base+width),(0,base+width)],c)
        # Broken solar disc, floating wick, sparks. Longer point faces the hem.
        def arc(a,r):return (10+5.35*r*sin(a),4.62-.705*r*cos(a))
        for a,b in [(.44,2.48),(2.69,3.60),(3.83,5.84)]:
            angles=np.linspace(a,b,1+round((b-a)*5))
            for l,r in zip(angles,angles[1:]):
                applique([arc(l,1),arc(r,1),arc(r,.795),arc(l,.795)],gold)
        for a,h in [(0,1.44),(.98,1.27),(1.57,1.44),(2.55,1.27),(pi,1.83),(3.7,1.27),(4.71,1.44),(5.30,1.27)]:
            applique([arc(a,h),arc(a-.107,1.1),arc(a,.96),arc(a+.107,1.1)],light if h<1.3 else gold)
        applique([(10.4,3.63),(10.96,4.38),(9.8,4.84),(8.25,4.49)],light)
        applique([(11,4.24),(12.33,4.57),(10,5.04),(9.6,4.77)],gold)
        for k in (2,5,15,18):
            applique([(k,6.05),(k+.55,6.28),(k,6.48),(k-.55,6.28)],gold)
        self.mesh(weights,tris,np.arange(len(tris)).reshape(-1,3),colors,'fabric',.12)

    def torso(self):
        self.path('root',[(0,872,5,115,98),(0,967,4,162,125),(0,1060,1,146,109),
            (0,1150,2,133,104,'spine'),(0,1230,0,159,117,mix('spine','chest',.55)),(0,1370,0,195,132,'chest'),
            (0,1440,5,180,111,'chest'),(0,1495,-6,91,79,mix('chest','neck',.35)),(0,1570,-27,61,66,'neck')],coal,12,'fabric',.83)
        # The cuirass is open at the armholes. An articulated plackart rides the spine.
        for y,w,z in [(1123,147,116),(1176,151,125)]:
            self.rings('spine',[(0,y,-4,w,z),(0,y+6,-4,w+5,z+5),(0,y+56,-4,w+4,z+7)],
                       [ink,tin,blue],12,cap=False)
        for s in [-1,1]:
            with self.b.at(k=(s,1,1)):
                self.badge('chest',[(0,1428,-139),(99,1442,-118),(160,1392,-87),(167,1320,-75),
                    (137,1268,-98),(0,1214,-140)],(0,0,-38),steel,'f7d499',.91)
                self.badge('chest',[(0,1240,-154),(150,1307,-97),(134,1212,-93),(5,1169,-135)],
                           (0,0,-16),tin,steel,.87)
                self.cord('chest',[(0,1232,-162),(81,1268,-150),(152,1303,-102)],5,gold)
        self.jewel('chest',(0,1338,-166),32,95,blue,depth=17)
        self.jewel('chest',(0,1360,-182),24,43,gold,depth=9)
        self.jewel('chest',(0,1360,-191),13,26,ice,emit=1.2)
        # Sash bound under a heavy waist belt
        self.rings('root',[(0,989,1,171,137),(0,1002,0,179,141),(0,1045,0,172,132),
            (0,1058,0,161,126)], [wine,red,'ff6241',wine],14,'fabric',tilt=(-15,0))
        self.rings('root',[(0,1031,-2,166,134),(0,1037,-2,172,138),(0,1091,-2,163,129),(0,1098,-2,155,124)],
            [umber,tan,hide,umber],14,'leather',tilt=(9,0))
        self.jewel('root',(0,1063,-142),59,42,gold,depth=13)
        self.jewel('root',(0,1063,-155),34,24,umber)
        self.jewel('root',(0,1063,-160),18,14,light)
        for x,h in [(-34,728),(27,814)]:
            bn='leg_l' if x<0 else 'leg_r'
            self.rings('root',[(x*1.45,h,-153,4,4,mix('root',bn,.24)),(x*1.46,h+36,-154,33,6,mix('root',bn,.19)),
                (x*1.35,917,-151,30,9,mix('root',bn,.11)),(x,1018,-140,25,10)],
                [wine,red,'f3432b',wine],6,'fabric',tilt=(10,0))

    def fittings(self):
        # Oiled shoulder strap with brass keepers
        V=[];W=[]
        for x,y,z,bn in [(144,1474,-64,'chest'),(129,1436,-128,'chest'),(112,1398,-154,'chest'),
            (95,1342,-177,'chest'),(75,1277,-178,'chest'),(51,1211,-169,mix('chest','spine',.63)),
            (20,1157,-145,'spine'),(-12,1084,-136,mix('spine','root',.5))]:
            V.append([(x+u*23,y-u*10,z+u*6+d) for u,d in [(-1,4),(-1,0),(-.78,-4),(.78,-4),(1,0),(1,4)]])
            W.append(bn)
        self.grid(W,V,[hexc(c) for _ in W for c in (umber,tan,hide,hide,tan,umber)],layer='leather')
        self.grid(W,np.array(V)[:,[0,-1]],umber,layer='leather',flip=True)
        for x,y,z in [(90,1326,-183),(79,1299,-184)]:
            self.cord('chest',[(x-24,y+10,z-5),(x+25,y-10,z+6)],5,gold,6,'gold')
        # Brooch fastening the loop, a little battered around its outer rim
        self.jewel('chest',(-104,1467,-140),43,49,amber,depth=15)
        self.jewel('chest',(-104,1467,-155),36,40,gold,depth=9)
        self.jewel('chest',(-104,1467,-164),25,30,deep,depth=6)
        self.jewel('chest',(-104,1467,-170),13,22,ice,emit=1.2)
        for x in (-114,105):
            self.cord('root',[(x,1023,-119),(x,1053,-123),(x,1099,-113)],10,umber,6,'leather')
            self.jewel('root',(x,1060,-133),7,9,gold)
        # Low, asymmetric tinder bag behind the right hip, clear of the wardrobe anchor
        with self.b.at((.151,.998,.094),(0,17,-8)):
            self.rings('root',[(0,-84,0,64,37),(0,-72,0,80,48),(0,32,0,81,46),
                     (0,54,0,68,37)],[umber,hide,tan,umber],8,'leather',.48,smooth=.3)
            self.rings('root',[(0,-13,4,76,45),(0,-6,4,86,51),(0,39,4,86,51),(0,58,4,71,39)],
                      [umber,tan,hide,tan],8,'leather',.51,tilt=(-9,0))
            self.cord('root',[(0,49,-33),(0,65,24),(0,39,55),(0,-49,52),(0,-68,42)],13,umber,6,'leather')
            self.jewel('root',(0,-12,67),20,21,gold,depth=-8)
            self.jewel('root',(0,-12,75),11,12,umber,depth=-6)
        # Crown gusset wraps around the seam at the nape
        self.grid('head',[[(-6,1708,172),(0,1712,172),(6,1708,172)],
                  [(-19,1650,193),(0,1653,204),(19,1650,193)],
                  [(-24,1600,225),(0,1600,237),(24,1600,225)],
                  [(-13,1570,238),(0,1561,244),(13,1570,238)]],
                  [teal,deep,deep,teal],layer='fabric',flip=True)
        self.jewel('head',(0,1606,236),17,26,gold,depth=-7)
        self.jewel('head',(0,1606,243),9,15,deep,depth=-4)

    def lantern(self):
        p=-205
        def lamp(rows,col,em=0):
            self.rings('root',[(p,y,-30,r,r) for y,r in rows],col,8,sq=1,smooth=0,emit=em)
        lamp([(816,20),(826,39),(836,43),(845,33)],[umber,amber,gold,ink])
        lamp([(841,31),(877,37),(918,29)],['ffa332','fff6a0','ffb339'],.98)
        lamp([(915,40),(922,42),(944,20),(958,14)],[ink,gold,amber,gold])
        for a in np.arange(4)*pi/2+pi/4:
            self.cord('root',[(p+r*cos(a),y,-30+r*sin(a)) for r,y in [(35,837),(40,877),(33,923)]],4,umber)
        self.cord('root',[(-205,951,-30),(-198,986,-42),(-160,1030,-52)],9,tan)

    def leg(self,s):
        leg,shin,foot=['%s_%s'%(n,s) for n in ('leg','shin','foot')]
        self.path(leg,[(85,1030,2,71,91,'root'),(90,950,5,89,116,mix('root',leg,.34)),
            (97,875,1,95,115,mix('root',leg,.85)),(101,766,-4,91,107),(98,670,3,75,84),(102,605,2,65,74),
            (105,561,-4,62,65,mix(leg,shin,.12)),(105,520,-3,63,67,mix(leg,shin,.5)),
            (105,474,7,58,60,mix(leg,shin,.87)),(105,394,18,69,73,shin)],blue,10,'fabric',.91)
        self.rings(shin,[(105,90,7,56,61,mix(shin,foot,.65)),(105,158,10,57,64),
            (106,198,13,54,62),(109,317,18,79,87),(110,380,15,80,91),(105,451,7,67,73)],
            [umber,hide,umber,hide,tan,umber],10,'leather',cap=False)
        self.rings(shin,[(106,389,14,83,94),(106,400,14,88,97),(105,448,7,82,86),(105,455,7,77,83)],
            [ink,hide,'a95c37',tan],10,'leather',tilt=(13,-3))
        self.rings(shin,[(106,130,5,69,77),(106,146,6,76,82),(106,169,9,73,78),(106,183,9,62,68)],
            [umber,hide,tan,umber],10,'leather',tilt=(-12,3))
        self.badge(shin,[(105,452,-97),(183,417,-66),(174,316,-57),(149,191,-58),
            (105,154,-81),(63,192,-58),(39,332,-58),(30,416,-66)],(0,0,-31),tin,steel,.88)
        self.badge(shin,[(105,422,-111),(130,367,-105),(106,205,-102),(82,367,-105)],(0,0,-10),steel)
        # Pointed knee cop and side pivot
        self.badge(shin,[(105,585,-68),(164,545,-43),(173,492,-49),(105,434,-97),(38,492,-49),
            (46,545,-43)],(0,0,-41),steel,gold,.85)
        self.jewel(shin,(105,510,-103),22,34,blue,depth=11)
        self.jewel(shin,(105,510,-115),10,17,gold)
        self.jewel(shin,(167,510,0),42,58,blue,True,depth=15)
        self.jewel(shin,(181,510,0),19,24,gold,True)
        # Heel, welt and a lifted, capped toe
        sole=[(106,0,-48,77,143),(106,10,-48,81,149),(106,31,-48,82,149),(106,39,-48,78,147)]
        self.rings(foot,sole,[ink,ink,umber,tan],12,'leather',.51,smooth=.18)
        self.rings(foot,[(106,36,-48,76,143),(106,70,-47,78,141),(106,92,-32,74,120),
            (105,116,1,67,88),(105,152,9,60,64)], [umber,hide,'985430',hide,umber],12,'leather',.62)
        self.rings(foot,[(106,41,-142,79,64),(106,52,-143,83,65),(106,83,-139,79,61),(106,100,-125,69,51)],
                   [blue,tin,steel,tin],10,sq=.6,tilt=(0,7))
        self.rings(foot,[(106,42,57,75,42),(106,68,55,73,44),(106,105,54,65,36)],
                   [blue,tin,blue],8,sq=.6,tilt=(0,7))
        self.cord(foot,[(27,64,-79),(51,109,-84),(111,121,-83),(161,111,-77),(185,62,-71)],10,umber,6,'leather')
        # Rear spats, layered wrappings and bright heel strikes
        self.badge(shin,[(46,386,91),(103,397,114),(166,387,91),(146,215,76),
                   (105,185,84),(64,215,76)],(0,0,20),umber,tan,.88,0,'leather')
        for j,(y,z,w,h) in enumerate([(238,25,71,87),(339,32,86,100)]):
            self.rings(shin,[(106,y,z,w,h),(106,y+6,z,w+3,h+3),(106,y+28,z,w+2,h+2),
                 (106,y+32,z,w,h)],[ink,tan if j else hide,hide,umber],10,'leather',.87,cap=False,tilt=((1-2*j)*17,0))
            self.jewel(shin,(106+w+1,y+16+(1-2*j)*17,z),19,19,gold,True)
            self.jewel(shin,(114+w,y+16+(1-2*j)*17,z),10,10,umber,True)
        self.jewel(shin,(105,299,112),16,27,gold,depth=-14)
        self.jewel(foot,(106,74,99),34,27,amber,depth=-8)
        self.jewel(foot,(106,74,107),23,17,gold,depth=-5)
        self.jewel(foot,(106,74,112),11,9,coal,depth=-5)
        self.rings(foot,[(105,20,-48,83,150),(105,26,-48,83,150)],amber,12,sq=.52,cap=False,smooth=0)
        for z in (-145,-96,-50,5,53):
            with self.b.at((.106,.011,z*.001)):
                stick(self.b,self.ix,foot,lambda:self.b.box((0,0,0),(.161,.022,.021),'leather',ink))
        self.jewel(shin,(105,353,-112),12,21,gold if s=='l' else blue,depth=6)
        # Split coat and thigh leathers. Keep the front clear of the saddle.
        self.rings(leg,[(100,667,0,82,94),(100,678,0,87,98),(100,723,0,94,111),(99,736,0,92,109)],
                   [ink,hide,hide,tan],10,'leather',tilt=(24,2))
        self.rings(leg,[(99,762,0,98,115),(99,779,0,103,120),(96,867,1,100,125,mix(leg,'root',.12)),
                       (88,969,1,91,122,mix(leg,'root',.66))],[teal,deep,blue,coal],10,'fabric',tilt=(-26,0),cap=False)
        self.badge(leg,[(68,814,-136),(141,838,-129),(207,822,-63),(206,719,-60),(133,684,-118),(65,709,-128)],
                   (8,0,-14),blue if s=='l' else tin,steel,.88)
        for x,y,z in [(91,794,-142),(150,805,-133)]:self.jewel(leg,(x,y,z),8,10,gold,depth=11)
        if s=='r':
            for j in range(3):
                self.cord(leg,[(77+j*14,732-j*4,-136),(87+j*14,740-j*4,-142),(93+j*14,749-j*4,-136)],3,tan,4)

    def arm(self,s):
        arm,fore,hand=['%s_%s'%(n,s) for n in ('arm','fore','hand')]
        self.path(arm,[(132,1438,0,60,78,'chest'),(195,1430,2,77,84,mix('chest',arm,.56)),
            (218,1363,0,72,82),(229,1281,-4,67,71),(232,1202,5,53,56,mix(arm,fore,.1)),
            (235,1166,6,55,58,mix(arm,fore,.5)),(241,1121,0,56,62,fore),(249,1010,-14,44,49,fore),(253,933,-20,38,43,fore)],blue,10,'fabric')
        # A padded shoulder with overlapping splints on just the sword side
        heavy=s=='l'
        self.rings(arm,[(228,1268,0,70,76),(228,1290,0,76,84),(218,1360,0,84,92),
            (209,1432,1,87,91),(195,1480,0,55,64)],
            [ink,tan,hide,umber,coal] if heavy else [wine,red,wine,red,wine],10,'fabric',tilt=(-9,0))
        for i in range(2 if heavy else 1):
            y=1353-i*69
            V=[(169,y+45,-81),(236,y+49,-108),(302,y+38,-77),
               (325,y+20,0),(302,y+38,77),(236,y+49,108),(169,y+45,81)]
            self.grid(arm,[V,[(x+7,y0-48,z) for x,y0,z in V],[(x+6,y0-57,z*.98) for x,y0,z in V]],
                      [coal,tin,light],smooth=.25)
        k=1.06 if heavy else .91
        V=[]
        for i,(radius,y,dx) in enumerate([(1,1352,8),(1.035,1362,8),(1,1375,6),(.91,1442,0),(.64,1484,-12),(.34,1500,-18)]):
            row=[]
            for u,v in [(-.69,-.75),(.03,-1),(.64,-.91),(1,-.48),(1.13,0),(1,.48),(.64,.91),(.03,1),(-.69,.75),(-.87,0)]:
                row.append((221+dx+u*103*radius*k,y+(1-radius)*(-12 if not heavy else 8)+u*(38-i*8),v*118*radius*k))
            V.append(row)
        self.grid(arm,V,[ink,gold,amber,steel,light,steel] if heavy else [ink,tan,umber,teal,sea,deep],
                  True,smooth=.16,flip=True)
        self.grid(arm,[V[0],[(218+(x-218)*.59,y+3,z*.61) for x,y,z in V[0]]],[amber,umber],True,flip=True)
        self.mesh(arm,V[-1],[(0,i,i+1) for i in range(1,9)],tin if heavy else teal,flip=True)
        self.jewel(arm,(223,1415,-109*k),39,43,blue,depth=20)
        self.jewel(arm,(223,1415,-129*k),22,28,gold,depth=7)
        self.rings(arm,[(234,1211,0,57,63),(234,1220,0,61,66),(232,1246,0,68,72),(232,1255,0,66,70)],
                   [umber,hide,hide,tan],9,'leather',tilt=(8,0))
        self.jewel(arm,(286,1168,7),60,68,blue,True,depth=25)
        self.jewel(arm,(308,1168,7),33,35,tin,True,depth=12)
        # Gauntlet, flared towards elbow, with a contrasting leather inner wrist
        self.rings(fore,[(257,936,-20,53,58),(257,957,-18,55,58),(256,994,-9,51,55),
            (252,1063,-3,69,73),(247,1113,1,68,74),(245,1123,2,60,65)],
            [umber,tan,hide,hide,umber,tan],10,'leather',tilt=(12,2))
        self.badge(fore,[(291,1122,-83),(327,1151,-41),(330,1157,38),(294,1118,81),
            (285,978,53),(304,939,0),(292,960,-71)],(26,0,0),steel if heavy else tin,gold,.89)
        self.jewel(fore,(325,1066,0),32,75,blue,True,depth=17)
        self.jewel(fore,(342,1066,0),14,48,ice if heavy else gold,True,1.15 if heavy else 0)
        self.rings(fore,[(256,933,-20,55,62),(256,941,-20,59,65),(256,963,-18,58,64),(256,970,-18,56,62)],
                   [amber,gold,tin,light],10,tilt=(1,4))
        # The repaired bracer has three brass staples. The other still lights.
        if not heavy:
            for j in range(3):
                self.cord(fore,[(308+j*5,983+j*22,-44),(329+j*5,985+j*22,-34),(315+j*5,987+j*22,-24)],4,gold,4)
        self.jewel(arm,(245,1408,111*k),25,32,amber if heavy else gold,depth=-15)
        self.jewel(arm,(245,1408,126*k),13,17,light,depth=-5)
        self.glove(hand)

    def glove(self,bone):
        self.rings(bone,[(278,828,-24,34,56),(281,850,-21,40,62),(277,880,-20,38,60),
            (262,920,-18,35,49),(253,953,-19,37,44)],[umber,hide,hide,umber,ink],10,'leather',.7)
        self.badge(bone,[(310,912,-51),(308,898,21),(318,845,41),(325,837,-60)],(10,0,0),tin,steel)
        for i in range(4):
            z=-68+30*i;y=837+[3,-4,0,12][i];r=15.4-i*.64;l=[58,65,60,49][i]
            self.path(bone,[(300-i*3,y+16,z,r,r),(303-i*3,y-7,z,r*1.07,r),
                (294-i*3,y-l*.66,z,r*.98,r),(266,y-l,z-3,r*.94,r*.89),
                (236,y-l+9,z-6,r*.87,r*.85),(225,y-l+26,z-7,r*.67,r*.71)],
                [umber,tan,hide,umber,hide,umber],7,'leather',.77)
            self.jewel(bone,(315-i*3,y,z),12,16,steel,True)
        self.path(bone,[(273,888,-52,25,23),(250,866,-77,24,23),(227,843,-84,20,20),
                        (220,817,-83,18,18),(228,803,-79,12,13)],[hide,tan,hide,umber,hide],8,'leather',.79)

def hero():
    m=Maker()
    m.torso();m.fittings();m.lantern();m.hood();m.cloak()
    for s,x in [('l',-1),('r',1)]:
        with m.b.at(k=(x,1,1)):
            m.arm(s);m.leg(s)
    m.b.mark('lantern',(-.205,.88,-.03))
    m.b.save('hero',.19,20,m.joints,ground=False)
if __name__=='__main__':hero()
