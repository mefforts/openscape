"""The keeper of the last wick. Background Blender, millimetres, looking down -Z."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from hero import Maker,mix
from kit import hexc,norm
import numpy as np
from math import sin,cos,pi,exp
F,L,M,G='fabric','leather','brushed','gold'
ink='1c2029'; soot='302932'; tar='39292a'; oak='624131'; hide='865738'; rub='b47f51'
night='1e332f'; peat='2d5344'; fir='41785f'; wax='639278'; ash='849791'
steel='737e83'; iron='3e4c59'; edge='c4c4ad'; brass='bf8c49'; gilt='e2bf7c'
red='933732'; fold='5b2227'; worn='bd5741'; dust='827058'; linen='c4ae89'
def shade(c,k):return hexc(c)*k
def blend(c,d,f):return shade(c,1-f)+shade(d,f)
def weight(w):return {w:1} if isinstance(w,str) else w

class Keeper(Maker):
    def rings(self,bone,rows,c,n=10,layer='paint',sq=.8,cap=True,smooth=.65,tilt=(0,0),emit=0):
        super().rings(bone,rows,c,n,layer,sq,cap,smooth,tilt,emit)
        # Maker normally leaves blended end rings open. Cap these as well for
        # the exposed inside of the rolled sleeves and the mobile shoulders.
        if not cap:return
        for i in (0,-1):
            row=rows[i]
            if len(row)<6 or isinstance(row[5],str):continue
            x,y,z,w,h=row[:5];dx,dz=tilt if len(row)==6 else row[6]
            a=np.arange(n)*2*pi/n
            u,v=(np.sign(t)*abs(t)**sq for t in (np.cos(a),np.sin(a)))
            P=np.stack([x+w*u,y+dx*u+dz*v,z+h*v],1)
            self.mesh([row[5]]*n,P,[(0,j,j+1) for j in range(1,n-1)],c[i] if isinstance(c,list) else c,layer,flip=i==-1)
    def pin(self,b,p,r,d=(0,0,-1),c=brass,n=7):
        v=np.array(p);u=norm(np.array(d))*r
        self.path(b,[(*(v-u*.46),r,r),(*(v+u*.29),r,r),(*(v+u*.65),r*.55,r*.55)],
                  [oak,c,blend(c,'fff0bf',.38)],n,M)
    def band(self,b,y,x,z,w,h,H,c,lip,tilt=(0,0),layer=L,n=12,sq=.85):
        e=min(H*.21,5)
        self.rings(b,[(x,y+t,z,w+a,h+a) for t,a in [(-H/2,-e),(-H/2+e,1),(H/2-e,0),(H/2,-e)]],
                   [shade(c,.48),c,c,lip],n,layer,sq,tilt=tilt,smooth=.35)
    def shell(self,V,W,C,offset,back=night,trim=oak,flip=False,layer=F,s=.74,loop=False):
        V=np.array(V);Q=V+offset
        self.grid(W,V,C,loop,layer=layer,smooth=s,flip=flip)
        self.grid(W,Q,back,loop,layer=layer,smooth=.62,flip=not flip)
        for i in (0,-1):
            self.grid([W[i],W[i]],[V[i],Q[i]],trim,loop,layer=layer,flip=flip^(i==0))
            if not loop:self.grid(W,np.stack([V[:,i],Q[:,i]],1),trim,layer=layer,flip=flip^(i==-1))
    def face(self):
        H='head'
        self.rings('neck',[(0,1430,-8,85,76,'chest'),(0,1495,-13,72,68,mix('neck','chest',.28)),
             (0,1558,-13,64,67,mix('neck',H,.31)),(0,1644,-13,71,73,H)],['95563d','b97751','88462e','8f5643'],16,'skin')
        # Horizontal sections, from mental protuberance through philtrum, zygoma and temples.
        # Depth toward viewer at each station. The nose grows directly from the cheeks.
        rows=[
          (1537,42,'513126',[96,96,95,94,90,85,72,58,42,30]),
          (1548,63,'643c2b',[123,122,120,119,116,109,96,77,53,25]),
          (1566,79,'72432c',[133,133,132,130,125,114,96,78,58,19]),
          (1581,84,'90533a',[129,130,129,128,124,113,95,76,57,16]),
          (1591,86,'b57654',[131,132,131,130,125,114,98,78,59,15]),
          (1602,87,'ca8860',[133,134,132,130,126,115,101,82,61,14]),
          (1616,89,'d69262',[134,136,134,133,128,117,103,88,68,16]),
          (1623,91,'ae654a',[140,140,136,136,129,118,106,93,71,17]),
          (1629,92,'be7352',[156,153,144,141,129,120,110,96,75,18]),
          (1636,92,'df9367',[162,159,147,140,129,122,115,101,81,19]),
          (1643,93,'e69d72',[159,156,140,130,125,123,117,107,84,20]),
          (1661,94,'dc9066',[149,146,131,122,120,119,115,106,86,21]),
          (1672,94,'b26b52',[143,139,127,117,113,112,109,101,82,22]),
          (1684,93,'a26048',[137,135,125,116,111,110,108,99,80,23]),
          (1694,93,'bc7955',[134,133,129,125,120,116,111,100,78,22]),
          (1704,94,'e59d6e',[134,134,133,132,130,126,117,103,81,21]),
          (1717,95,'dc9063',[131,130,130,129,127,122,113,99,81,21]),
          (1742,96,'dc9366',[128,127,126,125,123,118,110,97,82,21]),
          (1768,96,'c27e54',[119,119,118,117,115,112,104,94,79,18]),
          (1801,76,'925737',[82,82,82,81,79,76,71,64,54,12]),
          (1818,48,'5b3626',[44,44,43,42,41,38,34,30,25,6])]
        X=[0,7,13,20,30,43,57,71,84,94]
        V=[];C=[]
        for i,(y,w,col,Z) in enumerate(rows):
            half=[];dyes=[]
            for j,(x,z) in enumerate(zip(X,Z)):
                lift=(x/94)**2*max(0,1610-y)*.51
                half.append((w*x/94,y+lift,-z))
                f=[1,.97,.92,.96,1.03,1.02,.95,.87,.73,.67][j]
                if i in (7,8,9,10,11,12,13,14):
                    col=blend(rows[i][2],'d58a60',min(1,max(0,(j-2)*.21)) if i<12 else (.57 if j in (0,1,7,8,9) else .13))
                pigment=shade(col,f)
                if i in (8,9,10,11) and j in (5,6):pigment=blend(pigment,'ce7350',.34)
                dyes.append(pigment)
            for k in range(1,9):
                t=k*pi/16
                half.append((w*cos(t),y+max(0,1640-y)*(.38+.31*sin(t)),-Z[-1]+sin(t)*min(121,(y-1515)*.94)))
                dyes.append(shade(col,.62))
            V.append(half+[(-x,y,z) for x,y,z in half[-2:0:-1]])
            C+=dyes+dyes[-2:0:-1]
        self.grid(H,V,C,True,layer='skin',flip=True,smooth=.88)
        for k in (0,-1):
            self.mesh(H,V[k],[(0,i,i+1) for i in range(1,len(V[k])-1)],tar,flip=k==-1)
        # Small ribbons curve around the orbit. Coordinates give x, lower and upper heights, depth.
        def stroke(points,c,relief=0,layer='skin'):
            R=[[(x,l,-z),(x,l*.38+h*.62,-z-relief),(x,h,-z)] for x,l,h,z in points]
            self.grid(H,R,c,smooth=.84,layer=layer)
        black='21171a'
        for s in [-1,1]:
            with self.b.at(k=(s,1,1)):
                stroke([(15,1680,1681,123),(23,1675,1689,121),(35,1673,1691,120),(48,1674,1690,117),(59,1681,1685,110),(64,1684,1685,107)],'693728',3)
                stroke([(16,1680,1681,124),(25,1676,1685,123),(36,1675,1686,123),(47,1677,1685,119),(54,1681,1683,113)],'c7a88a',2,'paint')
                stroke([(15,1681,1682,124),(25,1684,1688,124),(35,1685,1689,124),(47,1684,1688,120),(60,1681,1686,112),(65,1684,1685,108)],black,2)
                stroke([(16,1679,1680,124),(25,1672,1676,123),(37,1670,1675,122),(50,1673,1677,118),(60,1681,1682,111)],'d38a62',2.1)
                stroke([(20,1669,1670,121),(34,1665,1667,121),(48,1668,1669,118),(56,1673,1674,113)],'995644')
                for x,y,w,h,z,c in [(35,1681,7,5.8,126.2,black),(35,1680,5.9,4.7,126.6,'73806a'),(35,1682,4.2,4.2,127,black),(36+2.4*s,1684,1.85,1.72,127.8,'fff7df'),(36-3*s,1678,1,.7,127.4,'bec3a5')]:
                    P=[(x+w*cos(a),y+h*sin(a),-z+.14*w*cos(a)) for a in np.arange(12)*pi/6]
                    self.mesh(H,P,[(0,i,i+1) for i in range(1,11)],c,flip=True)
                stroke([(10,1702,1703,136),(17,1701,1711,135),(33,1703,1714,132),(52,1705,1713,123),(68,1703,1710,110),(79,1697,1698,95)],'44251e',3)
                stroke([(8,1627,1628,154),(13,1626,1630,149),(17,1627,1630,144),(20,1629,1630,141)],'673028',1)
                # Slightly sunburnt alae, folds at the outer canthus and broken brow hairs.
                stroke([(12,1631,1634,149),(16,1629,1637,144),(20,1630,1637,141),(23,1633,1634,134)],'cb805a',1.6)
                stroke([(57,1676,1677,115),(63,1676,1677.6,110),(71,1678,1678.4,103)],'b06c54')
                stroke([(56,1671,1671.4,115),(62,1669,1670.2,111),(68,1668,1668.6,107)],'b26e53')
                stroke([(19,1696,1697,128),(31,1697,1699,125),(47,1695,1697,120),(57,1691,1692,113)],'a05d43')
                for k in range(4):
                    x=15+k*6
                    stroke([(x,1702,1703,137-.18*k*k),(x+4,1707,1711,137-.22*k*k),(x+10,1714,1715,132-.3*k*k)],'563322',1)
                # Shallow lip planes and the narrow relaxed aperture.
                stroke([(0,1599,1605,136),(8,1599,1607,136),(20,1598,1603,132),(31,1596,1598,125)],'a65943',2)
                stroke([(0,1591,1599,135),(10,1591,1599,135),(21,1593,1598,131),(31,1596,1597,125)],'c77960',3)
                stroke([(0,1598,1600,139),(11,1598,1600,138),(21,1597,1599,134),(33,1597,1599,124)],'552c28',.7)
                # Beard edge breaks up into short tapered planes under the cheek.
                B=[];D=[]
                for x,y,z,u,v,w in [(0,1586,134,0,1536,101),(15,1586,134,14,1537,98),(26,1588,129,29,1542,97),(34,1596,124,43,1547,91),
                     (43,1604,118,55,1554,85),(54,1613,110,69,1566,73),(66,1624,101,77,1578,62),(77,1641,94,83,1586,47),
                     (85,1660,83,87,1592,37),(90,1691,66,87,1598,26),(95,1690,40,90,1601,8)]:
                    a=np.array([x,y,-z]);b=np.array([u,v,-w])
                    B.append([a,a*.87+b*.13+[int(x>0),0,-6],a*.46+b*.54+[3*int(x>0),0,-20],a*.17+b*.83+[2*int(x>0),0,-13],b,b+[0,4,18]])
                    D.extend(['92573f','623526','583122','48271d','36201d','301e1c'])
                self.grid(H,B,D,flip=True,smooth=.75)
                stroke([(0,1607,1614,138),(9,1605,1618,138),(19,1603,1615,135),(31,1599,1608,128),(40,1587,1602,122),(43,1583,1591,119)],'653827',3)
                for i in range(1,9):
                    a,b=np.array(B[i]),np.array(B[i+1])
                    for j in range(2):
                        v=.25+.41*j+.09*sin(i*7+j*4)
                        p=(a*(1-v)+b*v)
                        q=p[0]+[.8,1+2*sin(i*2+j),-1]
                        t=p[1]+[.8,-2+2*sin(i+j),-1.3]
                        self.mesh(H,[q,t,t+[1.3,1,1]],[(0,2,1)],'613726')
                # Concha inside a folded helix.
                ear=[(-13,1614),(-23,1634),(-26,1666),(-17,1688),(0,1692),(13,1682),(18,1660),(14,1640),(6,1617),(-3,1611)]
                E=[];D=[]
                for t,x,c in [(1,88,'9b5038'),(.99,105,'c77852'),(.81,113,'ec9b6e'),(.61,108,'a9563b'),(.38,103,'7c392b'),(.11,103,'aa533b')]:
                    E.append([(x+(y-1650)*.19-z*.21,1650+(y-1650)*t,z*t-5) for z,y in ear]);D.append(c)
                self.grid(H,E,D,True,layer='skin',smooth=.72)
                self.path(H,[(103,1620,-13,7,8),(106,1642,-17,9,8),(106,1654,-14,5,4)],['ac6047','d98355','bc6046'],8,'skin')
    def hair(self):
        H='head'
        # A low dense base under the directional locks. Sections travel up and back from the hairline.
        self.rings(H,[(0,y,z,w,r) for y,z,w,r in [(1579,53,53,34),(1620,54,87,65),(1670,44,99,94),(1712,21,107,116),
             (1756,8,104,121),(1788,7,96,120),(1819,6,78,97),(1837,9,41,67)]],
             ['35211e','44251d','512e20','4d2c20','623521','633722','74452b','553121'],20,'paint',.9)
        def lock(path,axis,tone=1):
            V=[];C=[]
            T=norm(np.gradient(np.array(path,float)[:,:3],axis=0))
            prev=np.array(axis)
            for i,(x,y,z,w,h) in enumerate(path):
                t=T[i];a=norm(prev-t*(prev@t));prev=a;b=np.cross(t,a)
                P=np.array([x,y,z])
                V.append([P+a*w*u+b*h*v for u,v in [(1,0),(.66,.8),(.14,1),(-.26,.88),(-.76,.63),(-1,0),(-.45,-.68),(.54,-.77)]])
                d=sin(pi*i/(len(path)-1))
                C.extend([shade(c,tone*(.46+.49*d)) for c in ['422318','6c3e27','875133','704022','63351f','39201b','37211b','3d241c']])
            self.grid(H,V,C,True,smooth=.74)
            # Split the broadest locks with a low tapering ridge along the sweep.
            if len(path)>5 and abs(path[2][0])<93:
                strip=[]
                for j,row in enumerate(np.array(V)[1:-1]):
                    k=.13+.15*sin(path[1][0]+j*.75)
                    p=row[2]*(1-k)+row[1]*k
                    d=row[1]-row[2]
                    h=norm(row[2]-row[6])
                    r=.05 if j in (0,len(path)-3) else .35
                    strip.append([p-r*d,p+h*r*5.5,p+r*d])
                self.grid(H,strip,[shade(c,tone) for _ in strip for c in ['502b1b','915331','582e1c']],smooth=.5,flip=True)
            for i in (0,-1):self.mesh(H,V[i],[(0,k,k+1) for k in range(1,7)],tar,flip=i==0)
        for i in range(-4,5):
            x=i*20;f=abs(i)/4;d=sin(i*4.3+1);p=x-16
            lock([(p*.85,1747-17*f+11*d,-118+38*f*f,6,4),(p*.9,1784-22*f+11*d,-124+51*f*f,18+d*3,14),
                (x-4,1821-31*f+10*d,-92+27*f,23,18),(x+18,1843-46*f+7*d,-36,24,19),
                (x+24,1841-54*f+5*d,32,23,15),(x+11,1822-42*f,103-21*f,22,13),(x-9,1769-48*f,146-23*f,2,2)],(1,0,0),.86+d*.18)
        for s in [-1,1]:
            with self.b.at(k=(s,1,1)):
                for i in range(3):
                    d=sin(i*5+s)
                    lock([(65+i*8,1756-i*24,-86+17*i,13,8),(92,1791-i*32,-56+8*d,24,13),(100,1794-i*33,5,27,14),
                       (92,1781-i*33,74,22,17),(79,1740-i*32,111,14,11),(67+12*d,1692-i*29,127,1,1)],(0,-1,0),.82-.09*i)
                lock([(87,1740,-52,20,12),(98,1718,-55,17,9),(97,1682,-54,13,8),(88,1647,-64,3,2)],(0,0,1),.65)
        # The whorl above the right ear sweeps diagonally down to the nape.
        for row in (0,1):
            for i in range(-5,6):
                d=sin(i*5+row+1);a=i*.28+row*.082+.057*d
                x=sin(a);z=cos(a)
                def p(ang,h,r,w,b):
                    return (r*sin(a+ang),h+11*d+7*cos(i),1.245*r*cos(a+ang)+4,w,b)
                lock([p(.45,1820-row*88,75,18,10),p(.36,1795-row*88,98,23,12),
                    p(.18,1760-row*91,108,24+5*d,13),p(.02,1715-row*89,106,23,13),
                    p(-.07,1683-row*81,98,16,11),p(-.13,1646-row*65+11*d,89,1,1)],(z,0,-x),.79-.17*row+.22*d)
        for x,y,z,h in [(-69,1726,-97,1),(-44,1748,-124,0),(53,1760,-114,1)]:
            lock([(x+23,1811,-69,6,7),(x+8,1807,-101+h*12,17,15),(x-7,1781,z-7,16,10),(x-9,y+17,z-8,10,8),(x,y,z-4,1,1)],(-1,0,0),.95)
        # Thinner locks cross the parting and fall over the hairline.
        for i in [-2,-1,0,1,2]:
            x=i*19
            lock([(x-15,1754+6*sin(i),-119+abs(i)*3,1,1),(x-13,1784,-125+abs(i)*4,12,11),
                  (x,1810+sin(i)*7,-115+abs(i)*6,13,9),(x+26,1825,-78,9,9),(x+36,1824,-39,1,1)],(1,0,0),.84+.16*sin(i*4))
    def cloak(self):
        # The upper selvage gathers into the roll. Below the shoulder blades,
        # broad deep flutes open into an asymmetric, turned-under hem.
        V=[];C=[];W=[]
        rows=[(1516,117,105,64),(1491,176,131,49),(1464,211,154,45),(1420,222,174,45),(1370,220,179,42),
            (1310,211,185,58),(1240,205,190,64),(1170,197,199,62),(1095,198,221,63),(1010,208,238,68),
            (930,221,257,74),(850,238,274,81),(760,250,293,91),(672,271,306,100),(590,294,320,110),
            (510,314,340,127),(437,327,351,132),(382,335,358,131),(351,339,364,130),(342,340,365,130),(334,339,365,130)]
        for i,(y,w,z,r) in enumerate(rows):
            R=[];v=(1516-y)/1182
            for k in range(45):
                u=(k-22)/22;a=u*pi
                phase=4.57*a+.85*sin(a*2+v*3)+1.26*v+.49*sin(a*1.5-v*4)
                roll=.65*cos(phase)+.41*sin(2.31*a-v*1.36)+.18*cos(phase*2.04+.3)+.13*sin(7*a+v*7)
                gather=sin(7*a+3*v)*exp(-v*7)
                fall=roll*(17+31*v)+16*v*sin(a*2+v*7)+gather*13
                hem=94*(abs(u+.08)**2)+21*sin(a*1.4+.56)+14*roll+34*u
                R.append((w*u+56*v**3+v*7*roll,y+hem*v**3-(1-v)**19*15*abs(u),
                    z-r*u*u+fall+15*v*sin(a+v*2.3)+v**1.5*(151+66*u+41*u*u)+156*v**2*exp(-((u-.51)/.32)**2)))
                c=blend('ac4535','882326',min(1,.06+v*1.44))
                dirt=np.clip((v-.79)*3.2+.12*sin(a*6)+.07*sin(a*12),0,.63)
                c=blend(c,'906044',dirt)
                if k in (0,44) or i==20:c=blend(c,'d48559',.16)
                if i==18:c*=.73
                C.append(c*(.91+.28*roll+.16*gather+.072*sin(k*1.4+i*.6)))
            V.append(R)
            t=np.clip((1410-y)/300-.25,0,3);b=min(2,int(t))
            # Ease into the root at the small of the back to limit forward sweep
            # in the backswing. Keep all four cloth springs active along the drop.
            w=mix('chest','cape0',[0,.04,.23,.57,.86][i]) if i<5 else mix('cape%d'%b,'cape%d'%(b+1),t-b)
            f=.115*min(1,(v/.58)**2)
            W.append({**{k:d*(1-f) for k,d in w.items()},'root':f})
        V=np.array(V)
        self.shell(V,W,C,[0,0,-9],'72282a','78312a',True,s=.81)
        for k in [0,-1]:
            P=V[:,k]
            self.path('chest',[(*p,5,5,b) for p,b in zip(P,W)],'983332',5,F)
        # Turned hem with a line of dark thread. The seam shares cape weights.
        for k in range(44):
            a,b=V[-3,k:k+2]
            self.cord(W[-3],[a*.81+b*.19+[0,0,1],a*.19+b*.81+[0,0,1]],1.35,'9e654c',4,F)
        # Continuous U-shaped rolled collar. Ends nest under the two iron studs.
        points=[(117,1420,-127,28,21),(138,1456,-97,43,36),(151,1482,-49,49,39),
            (150,1502,13,52,45),(126,1514,71,51,41),(79,1518,122,53,48),(0,1505,142,52,48)]
        path=points+[(-x,y-4,z,r,h) for x,y,z,r,h in points[-2::-1]]
        self.path('chest',path,['702429','99312b','b84739','b84634','b24537','ab3b33','a63a30','ac3b2e','b54536','c05240','ae4234','94302a','76252a'],14,F)
        self.path('chest',[(-142,1487,45,18,21),(-125,1492,103,21,24),(-75,1485,147,22,20),
               (-13,1472,158,21,25),(51,1475,151,22,23),(107,1483,121,21,23),(149,1487,65,18,19)],
               [red,'b64230','b43d2c','aa372b','ab3929','a0392b',red],12,F)
        for s in (-1,1):
            with self.b.at(k=(s,1,1)):
                self.path('chest',[(110,1413,-127,16,13),(114,1451,-112,25,20),(114,1494,-64,25,22),
                    (109,1524,4,26,24),(84,1540,61,23,22),(50,1530,106,16,17),(15,1518,118,7,7)],
                    [fold,red,worn,'c7543d','b04933',red,red],10,F)
                self.pin('chest',(116,1423,-146),24,(.25,.18,-1),iron,12)
                self.pin('chest',(119,1426,-157),18,(.25,.18,-1),steel,12)
        # Small loose doubled end of the roll. The two remote pivots need only
        # a light influence here since their rest positions are well beyond the cloth.
        V=[];W=[]
        for x,y,z,w,t in [(95,1529,76,19,0),(127,1510,109,23,.2),(143,1492,142,21,.37),(147,1476,189,21,.61),(149,1468,227,20,.81)]:
            V.append([(x+u*w,y-7*u+4*cos(4*u),z+u*4) for u in [-1,-.5,0,.5,1]])
            W.append({'neck':1-t,'scarf0':t*.84,'scarf1':t*.12,'scarf2':t*.04})
        self.shell(V,W,[red,worn,red,red,fold],[0,-6,-3],fold,red,True)
    def body(self):
        # Waist gathers are pinched by the belt. The upper planes run on
        # the bias toward each shoulder. Keep the placket quiet for the laces.
        V=[];C=[];W=[]
        rows=[(823,219,157,11,'365148'),(828,223,162,12,'64806a'),(844,222,161,11,'497463'),(852,220,158,11,'335448'),
            (921,216,155,5,fir),(993,195,151,3,peat),(1032,160,121,4,night),(1084,152,119,8,peat),
            (1103,167,132,11,fir),(1126,175,142,13,wax),(1148,162,133,10,peat),(1176,169,138,10,fir),
            (1225,175,139,7,fir),(1281,191,148,5,fir),(1352,211,159,6,'50866e'),(1394,211,149,9,'558974'),
            (1443,195,125,12,fir),(1480,154,101,8,wax),(1505,92,83,3,peat)]
        n=36
        for i,(y,w,h,big,col) in enumerate(rows):
            R=[]
            for j in range(n):
                a=j*2*pi/n;x=sin(a);z=-cos(a)
                pleat=.72*sin(a*8+.5*sin(y*.017)+.73)+.53*cos(a*12-y*.011)+.35*sin(a*4+y*.024)
                if i>=12:pleat=sin(a*8-abs(x)*y*.023)+.35*cos(a*14+2)
                d=big*pleat*(.2+.8*min(1,abs(x)*3))
                yy=y+(sin(a*3+.6)*9+x*8 if i<5 else (x*13+sin(4*a)*11)*min(1,big*.09))
                R.append(((w+d)*x,yy,(h+d)*z-6))
                C.append(shade(col,.93+.18*d/big+.06*cos(a*3)))
                if i<5:
                    f=[.9,.89,.83,.78,.45][i]
                    W.append({'root':1-f,'leg_r':f*np.clip(.5+x*2.25,0,1),'leg_l':f*np.clip(.5-x*2.25,0,1)})
                elif y<1190:W.append(mix('root','spine',np.clip((y-1056)/110,0,1)))
                else:W.append(mix('spine','chest',np.clip((y-1170)/130,0,1)))
            V.append(R)
        V=np.array(V);self.grid(W,V,C,True,layer=F,smooth=.8,flip=True)
        for i in (0,-1):
            P=V[i];Q=P*[.93,1,.93]
            Y=W[:n] if i==0 else W[-n:]
            self.grid(Y*3,[P,Q,Q+[0,19 if i==0 else -21,0]],[peat,night,night],True,layer=F,flip=i==0)
        self.rings('root',[(0,871,1,94,78),(0,928,0,145,105),(0,1027,-3,152,118)],['4a3026','62402d',tar],16,F)
        # Linen insert. Raised wool binding around the V.
        b='chest'
        panel=[(0,1291,161),(21,1330,172),(36,1384,166),(58,1440,144),(81,1481,112),(73,1507,95)]
        for side in [-1,1]:
            with self.b.at(k=(side,1,1)):
                P=[[(0,y,-z-4),(x*.64+1,y,-z-1),(x+2,y,-z+1)] for x,y,z in panel]
                self.grid(b,P,['846348','b6966d','c9b28d','d6c3a0','e2cba4','9a774f'],layer=F,flip=True)
                self.path(b,[(x+5,y,-z,9,8) for x,y,z in panel],[peat,fir,wax,wax,fir,peat],8,F,.72)
                for j,(x,y,z) in enumerate([(14,1316,171),(24,1350,176),(34,1385,171),(47,1420,157)]):
                    self.pin(b,(x,y,-z),6,c=oak,n=7)
                    if j:
                        X,Y,Z=[(14,1316,171),(24,1350,176),(34,1385,171)][j-1]
                        self.cord(b,[(x,y,-z-2),(0,(y+Y)/2,-(z+Z)/2-9-side*2),(-X,Y,-Z-2)],3.6,'775135',6,L)
        # Folded shirt edge, slightly asymmetrical like the front of the insert.
        self.path('chest',[(-70,1494,-101,9,8),(-52,1493,-111,9,8),(-21,1486,-124,9,8),
                   (14,1484,-125,9,9),(44,1489,-117,9,8),(70,1492,-105,9,8)],'ead1a3',7,F)
        # Fold the upper edge back to the neckline and cover the inner shoulder.
        self.rings(b,[(0,1430,-2,181,106),(0,1480,-4,145,97),(0,1502,-7,83,79)], [peat,peat,fir],18,F)
        # Repair in the left skirt panel. Follow the skinning of each corner.
        P=V[3:5,-5:-2]+[-2,1,-4]
        wt=np.array(W,dtype=object).reshape(-1,n)[3:5,-5:-2]
        self.grid(list(wt.flat),P,'517258',layer=F,flip=True)
        for k in [0,-1]:
            for j in range(5):
                a,b=P[:,k]
                verts=[]
                for t in [(j+.19)*.2,(j+.71)*.2]:
                    w={'leg_l':.78*(1-t)+.45*t,'root':.22*(1-t)+.55*t}
                    verts.append((*(a*(1-t)+b*t+[-1,0,-1]),1.45,1.45,w))
                self.path('root',verts,'b9a67e',4,F,cap=False)
        for i in (0,1):
            for k in range(2):
                a,d=P[i,k:k+2]
                self.path('root',[(*(a*.91+d*.09+[-1,0,-1]),1.7,1.7,wt[i,k]),(*(a*.09+d*.91+[-1,0,-1]),1.7,1.7,wt[i,k+1])],linen,5,F,cap=False)
    def kit(self):
        b='root'
        self.band(b,1043,0,-4,177,140,81,'69402c','b98352',(5,0),n=24)
        for y in (1010,1075):self.band(b,y,0,-4,178,141,8,'533124',hide,(5,0),n=24)
        self.badge(b,[(-50,1076,-144),(43,1076,-144),(50,1067,-144),(50,1011,-144),(-46,1011,-144),(-50,1016,-144)],(0,0,-11),steel,edge,.89,layer=M)
        self.badge(b,[(-38,1065,-155),(37,1065,-155),(37,1022,-155),(-38,1022,-155)],(0,0,-3),tar,oak,layer=L)
        self.cord(b,[(-5,1045,-158),(41,1040,-160),(47,1043,-152)],5,steel,7,M)
        for x in (-68,68):
            self.band(b,1044,x,-134,11,12,91,hide,rub,n=8,sq=.45)
        with self.b.at((.154,.965,-.119),(0,-40,6)):
            self.rings(b,[(0,-53,0,40,32),(0,-43,0,57,43),(0,17,0,60,42),(0,51,0,52,30),(0,69,3,48,24)],
                      [tar,oak,hide,tar,rub],12,L,.58)
            self.band(b,38,0,0,61,45,61,'72412a',rub,(6,0),n=12,sq=.62)
            self.cord(b,[(0,77,18),(0,74,-28),(0,45,-48),(0,-11,-46)],10,oak,6,L)
            self.pin(b,(0,6,-51),9)
        for k in range(4):
            a=.52+.17*k
            self.pin(b,(-178*sin(a)**.85,1040,-143*cos(a)**.85-4),4,(-sin(a),0,-cos(a)),tar,6)
        for y in [1017,1069]:
            for i in range(-7,8):
                if abs(i)<4:continue
                self.cord(b,[(178*sin(a)*abs(sin(a))**-.15,y,-6-141*cos(a)**.85) for a in (i*.107,i*.107+.074)],1.4,'a37048',4,L)
        # Soot at the vents, amber panes, wire cage and bail
        with self.b.at((-.205,.88,-.03)):
            self.rings(b,[(0,y,0,r,r) for y,r in [(-72,21),(-65,40),(-58,44),(-51,45),(-44,35),(-39,36)]],
                      [tar,brass,oak,gilt,tar,brass],10,M,1)
            self.rings(b,[(0,-41,0,31,31),(0,-8,0,37,37),(0,26,0,33,33),(0,42,0,29,29)],
                      ['e67b23','ffe794','ffba4e','c16020'],10,'paint',1,emit=1.08)
            self.rings(b,[(0,y,0,r,r) for y,r in [(35,36),(39,45),(45,44),(57,25),(66,21),(76,21),(80,14)]],
                      [tar,gilt,brass,oak,ink,brass,tar],10,M,1)
            for a in np.arange(5)*2*pi/5+.3:
                self.cord(b,[(r*cos(a),y,r*sin(a)) for y,r in [(-45,35),(-8,40),(42,34)]],3.6,oak,5,M)
            self.cord(b,[(-13,72,0),(-15,92,0),(0,109,0),(16,93,0),(13,72,0)],4,brass,6,M)
            self.cord(b,[(0,106,0),(17,153,-8),(56,190,-19)],10,oak,7,L)
        self.b.mark('lantern',(-.205,.88,-.03))
    def leg(self,s):
        a,b,c=['%s_%s'%(k,s) for k in ('leg','shin','foot')]
        rows=[(89,1000,0,81,101,'root'),(88,944,0,84,109,mix('root',a,.38)),(94,873,0,87,107,mix('root',a,.85)),
             (99,766,0,90,102),(102,680,0,78,92),(102,646,0,73,84,a,(-14,12)),(104,625,-1,78,89,a,(-12,8)),
             (104,612,-3,69,78,a,(-16,8)),(104,595,-1,74,80),(105,565,0,66,73,mix(a,b,.09),(8,-11)),
             (105,521,-6,65,72,mix(a,b,.5)),(105,477,6,69,75,mix(a,b,.9)),(105,420,9,71,78,b),
             (106,230,8,55,59,b),(105,118,3,52,56,mix(b,c,.16)),(105,72,0,50,58,c)]
        self.rings(a,rows[::-1],[tar,tar,'63402e','835539','7c5138','65432f','916346','5d3b2a','785039','60412f','80573f','573526',tar,tar,ink,ink][::-1],16,F,.91)
        self.rings(b,[(106,y,z,w,h,b,(t,q)) for y,z,w,h,t,q in [(108,4,59,70,0,0),(143,5,64,74,9,0),(153,6,75,88,9,9),
             (166,6,74,88,8,9),(177,8,61,73,5,9),(197,9,69,79,-5,-3),(206,10,64,75,-5,-5),
             (232,11,64,78,-7,4),(312,13,79,97,0,0),(382,14,82,102,0,0),(441,11,71,89,0,0)]],
             [tar,'422920','6a4734','60412d','38241e','694432','443129','513427','674334','573428',tar],16,L,.9)
        # Folded boot tops with a sloping edge and inset channel.
        self.rings(b,[(106,y,6,w,h) for y,w,h in [(366,83,101),(371,93,114),(383,92,113),(392,90,111),
              (444,86,102),(457,81,95),(460,74,85)]],[tar,'946343','6b422b','805135','935e3d','aa7750',tar],16,L,.9,tilt=(-19,9))
        # Wear along the doubled cuff at the high calf.
        for i in range(16):
            def lip(t):
                u,v=(np.sign(q)*abs(q)**.9 for q in (cos(t),sin(t)))
                return 106+91*u,383-19*u+9*v,6+113*v
            p,q=map(np.array,(lip(i*pi/8),lip((i+1)*pi/8)))
            for t in (.11,.57):
                self.cord(b,[p*(1-f)+q*f for f in [t,t+.28]],1.45,'b3815c',4,L)
        self.cord(b,[(170,205,10),(170,232,11),(185,312,13),(188,380,15)],4,'40281e',6,L)
        self.rings(c,[(106,0,-48,76,142),(106,8,-48,81,148),(106,28,-48,82,149),(106,34,-48,82,149),(106,40,-48,77,146)],
               [ink,'211e20',soot,dust,tar],12,L,.49,smooth=.23)
        self.rings(c,[(106,37,-47,77,145),(106,66,-46,79,144),(106,89,-32,74,124),(106,115,2,67,86),(105,157,4,59,70)],
               [tar,'523b31','392c28',oak,tar],12,L,.65)
        self.rings(c,[(106,40,-140,79,65),(106,49,-141,81,65),(106,74,-136,78,63),(106,89,-122,66,51)],
               [ink,'584639','685447',tar],10,L,.61,tilt=(0,8))
        self.rings(c,[(106,41,59,77,45),(106,77,56,74,46),(106,106,51,64,44)],
               [tar,'674934','3d2f2b'],10,L,.66)
        # Heel counter with a folded pull strap.
        self.badge(c,[(49,91,93),(104,102,97),(159,91,93),(151,51,99),(105,42,102),(60,51,99)],(0,0,7),'49332b',dust,layer=L)
        self.pin(c,(105,70,107),8,(0,0,1),hide)
        for z in [-84,-61]:
            self.cord(c,[(34,62,z),(54,91,z-3),(105,102,z),(156,91,z-3),(178,62,z)],5,'5e4131',6,L)
        for i in range(10):
            a=i*pi/10
            def seam(t):
                return (106+80*np.sign(cos(t))*abs(cos(t))**.61,53,-140-64*abs(sin(t))**.61)
            self.cord(c,[seam(a+.029),seam(a+.22)],1.65,'a47e57',4,L)
        for j in range(5):
            z=-154+50*j
            self.rings(c,[(106,0,z,67,14),(106,8,z,72,17)],'211f21',8,L,.52)
    def arm(self,s):
        a,b,c=['%s_%s'%(k,s) for k in ('arm','fore','hand')]
        self.path(a,[(118,1423,0,70,76,'chest'),(192,1421,0,82,88,mix('chest',a,.54)),
              (217,1360,0,85,95),(230,1262,0,68,74),(232,1199,2,59,65,mix(a,b,.1)),(235,1165,0,60,66,mix(a,b,.5)),
              (252,1117,1,66,72,mix(a,b,.94)),(266,1075,-6,74,76,b),(265,1029,-11,62,67,b),(268,964,-18,49,51,b),
              (269,922,-19,41,46,mix(b,c,.45)),(274,880,-21,35,42,c)],
              [peat,peat,fir,peat,peat,night,oak,'b56c45','c58256','bd7950','99623c','b47249'],16,'skin',.89)
        rows=[(248,1146,0,66,72,mix(a,b,.74),(5,-4)),(234,1172,0,69,75,mix(a,b,.4),(10,-7)),
            (236,1198,0,76,82,mix(a,b,.11),(12,-8)),(235,1213,0,68,76,a,(8,-8)),
            (233,1238,1,80,88,a,(-9,16)),(232,1253,0,74,81,a,(-13,14)),(229,1294,-3,84,94,a,(-21,0)),
            (228,1352,0,111 if s=="l" else 101,120 if s=="l" else 113),(219,1402,0,127 if s=="l" else 114,127 if s=="l" else 118),(214,1450,0,105,110,mix(a,'chest',.22)),
            (192,1489,0,68,75,mix(a,'chest',.55)),(182,1503,0,30,42,mix(a,'chest',.74))]
        rows[8]=(*rows[8],a,(-5,7))
        rows[9]=(*rows[9],(-12,4))
        rows[10]=(*rows[10],(-13,5))
        self.rings(a,rows,[peat,fir,wax,peat,wax,fir,'417b61','487b66','558771','648d77',fir,peat],16,F,.95,smooth=.8)
        # Topstitched shoulder. Follow the angled cap, then disappear into the yoke.
        for side in (-1,1):
            self.path(a,[(219,1402+side*7,side*rows[8][4],3,3),(214,1450+side*4,side*110,3,3,rows[9][5]),
                (192,1489+side*5,side*75,3,3,rows[10][5]),(182,1504,side*42,3,3,rows[11][5])],'396652',5,F,cap=False)
        self.rings(b,[(260,y,0,w,h,mix(a,b,v)) for y,w,h,v in [(1093,69,74,1),(1099,82,84,1),(1115,83,86,.96),
              (1145,79,86,.72),(1162,80,85,.54),(1171,69,73,.41)]],[peat,wax,'608e75','719680',wax,peat],16,F,.92,tilt=(7,-9))
        self.band(b,1134,262,0,84,88,26,wax,'80a18c',(-5,-5),F,n=16)
        # Leather windings taper into the heel of the hand.
        for i,(y,w,h,t) in enumerate([(935,52,55,5),(960,56,59,-6),(985,61,66,-8),(1008,66,70,-7)]):
            self.band(b,y,270-i,-20+i*2,w,h,40,[oak,hide,oak,'805333'][i],'a37149',(t,5),n=14)
        start=len(self.b.k['s'])
        self.rings(c,[(281,818,-23,34,55),(282,844,-21,40,61),(278,881,-21,39,59),(270,921,-19,38,50),(267,943,-19,38,46,mix(b,c,.34))],
             ['925033','c27b52','c88358','cc8a5a','a05d39'],12,'skin',.77)
        for i in range(4):
            z=-65+i*29;y=834+[2,-4,1,13][i];r=14.6-i*.55;l=[61,70,64,52][i];x=301-i*3
            self.path(c,[(x-5,y+28,z,r,r),(x,y+3,z,r*1.13,r),(x+1,y-9,z,r,r),
               (x-6,y-l*.64,z,r*.93,r),(x-13,y-l*.78,z,r,r*.95),(x-28,y-l,z-1,r*.92,r*.91),(x-48,y-l+1,z-3,r*.83,r*.84),
               (x-58,y-l+10,z-5,r*.51,r*.69)],
               ['b5744c','e29a6c','b46947','c78254','dc8e60','c1744c','d8875f','aa6745'],8,'skin',.82)
            self.badge(c,[(x-35,y-l-12,z-8),(x-35,y-l-12,z+5),(x-48,y-l-9,z+4),(x-53,y-l-6,z-6)],(0,-2,0),'e0a279','ebba91',layer='skin')
            self.path(c,[(301,y+64,z*.77-3,6,5),(313-i*2,y+31,z,8,9),(x+8,y+5,z,9,10),(x+6,y-7,z,5,7)],
                  ['b3744a','c88154','de9469','b46c44'],7,'skin')
        self.path(c,[(270,893,-51,27,25),(258,873,-64,27,26),(244,852,-79,23,21),
                     (235,829,-86,19,18),(241,807,-87,16,17),(246,800,-83,10,13)],
                     ['c78150','d88c60','bd724a','d38b5d','cd8157','ac6241'],10,'skin',.8)
        self.badge(c,[(227,826,-99),(241,828,-103),(249,809,-101),(235,806,-98)],(-2,0,-4),'e4ac86','f0bc92',layer='skin')
        if s=='l':
            for part in self.b.k['s'][start:]:
                p=part['p']
                p[...,0]-=.025*np.clip((.93-p[...,1])/.083,0,1)
def hero():
    m=Keeper()
    def part(fn,*args):
        n=len(m.b.k.get('s',[]))
        fn(*args)
        if fn==m.hair:
            for g in m.b.k['s'][n:]:
                p=g['p']
                p[...,0]*=1-.064*np.clip((abs(p[...,0])-.072)/.045,0,1)
                p[...,1]-=.002294*np.clip((p[...,1]-1.82)/.042,0,1)

        print(fn.__name__,sum(len(g['p']) for g in m.b.k['s'][n:]))
    for fn in (m.face,m.hair,m.body,m.cloak,m.kit):part(fn)
    for s,x in [('l',-1),('r',1)]:
        with m.b.at(k=(x,1,1)):
            part(m.leg,s);part(m.arm,s)
    # Keep winding consistent on tightly recurved sweeps.
    for g in m.b.k['s']:
        p=g['p']
        rev=np.sum(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*g['n'].mean(1),axis=1)<0
        if rev.any():
            for name,data in g.items():
                a=data.copy()
                a[rev]=a[rev,::-1]
                g[name]=a
    assert 20000 <= sum(len(g['p']) for g in m.b.k['s']) <= 28000
    # Abrasion, stains and dust in the game's vertex colour channel.
    from kit import L as layers
    for part in m.b.k['s']:
        p=part['p'];x,y,z=(p*1000).transpose(2,0,1)
        l=int(part['u2'][0,0,0])
        if l not in (layers[F],layers[L],layers[M]):continue
        c=part['c'][...,:3]
        grain=np.sin(x*.071+y*.11+z*.09)*np.cos(y*.076-x*.04)+.55*np.cos(z*.16+x*.31)
        metal=l==layers[M]
        c*=1+grain[...,None]*(.19 if metal else .145)
        if not metal:
            amount=(np.clip((128-y+grain*17)/86,0,1)*.17+np.clip((555-y+grain*39)/112,0,1)*.059)*(y>17)
            c[:]=c*(1-amount[...,None])+hexc('8c7453')*amount[...,None]
    m.b.save('hero',.16,22,m.joints,ground=False)
if __name__=='__main__':hero()
