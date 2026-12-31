"""Starter mounts and shared sculpting primitives. All distances are metres."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from creatures import J,quad
from math import sin,cos,pi
os.makedirs(GAME+'/models',exist_ok=True)
V=lambda *a:np.array(a,float)
def mix(a,b,f):return {a:1-f,b:f}
def skin(b,ix,j):
    if isinstance(j,str): j={j:1}
    return [(ix[k],w) for k,w in j.items() if w>0]

class Sculpt:
    def __init__(self,b,ix):
        self.b=b
        self.ix=ix
    def tube(self,j,c,P,n=8,mat='fur',axis=None,sq=.88,flat=.54,colors=None,e=0,cap=True,phase=0,pattern=None):
        """Parallel transported ellipses, or directed sections, with explicit joint blends.
        P rows x,y,z,width[,depth[,weight]]. Negative depths are not used."""
        b=self.b
        C=np.array([p[:3] for p in P],float)
        D=norm(np.gradient(C,axis=0))
        a=np.arange(n)*2*pi/n+phase
        shape=lambda v:np.sign(v)*abs(v)**sq
        u,v=shape(np.cos(a)),shape(np.sin(a))
        X=[];Z=[]
        x=V(1,0,0)
        for i,d in enumerate(D):
            if axis=='y':x,z=V(1,0,0),V(0,0,1)
            elif axis=='z':x,z=V(1,0,0),V(0,1,0)
            elif axis=='x':x,z=V(0,1,0),V(0,0,1)
            else:
                if abs(x@d)>.97:x=V(0,1,0) if abs(d[1])<.8 else V(0,0,1)
                x=norm(x-d*(x@d));z=np.cross(x,d)
            X.append(x);Z.append(z)
        A=np.array([p[3] for p in P])[:,None]
        B_=np.array([p[4] if len(p)>4 else p[3] for p in P])[:,None]
        R=C[:,None,:]+(A*u)[:,:,None]*np.array(X)[:,None,:]+(B_*v)[:,:,None]*np.array(Z)[:,None,:]
        # Edge-first winding. Fixed section planes follow the sign of travel.
        flip=np.cross(X[0],Z[0])@(D[0] if axis is None else C[-1]-C[0])<0
        m=len(P)
        t=np.arange((m-1)*n);r=t//n;k=t%n;l=(k+1)%n
        q=np.stack([t,r*n+l,r*n+l+n,t+n],1)
        tri=q[:,[0,1,2,0,2,3]].reshape(-1,3)
        if flip:tri=tri[:,::-1]
        side=len(tri)
        if cap:
            f=np.array([(0,i,i+1) for i in range(1,n-1)])
            # ring winding points along travel for flip=False
            if flip:f=f[:,::-1]
            tri=np.vstack((tri,f[:,::-1],f+(m-1)*n))
        T=R.reshape(-1,3)[tri]
        FN=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
        SN=np.zeros((m*n,3))
        for i in range(3):np.add.at(SN,tri[:side,i],FN[:side])
        N=norm(flat*FN[:,None]+(1-flat)*norm(SN)[tri])
        N[side:]=FN[side:,None]
        jw=np.zeros((m,2,4))
        for i,p in enumerate(P):
            for h,(id_,w) in enumerate(skin(b,self.ix,p[5] if len(p)>5 else j)):jw[i,:,h]=id_,w
        w=jw[tri//n]
        if pattern:
            cc=np.array([hexc(pattern(i,k)) for i in range(m-1) for k in range(n)])
            cc=np.repeat(cc,2,0)
            if cap:cc=np.vstack([cc,[hexc(pattern(i,0)) for i in (0,m-2) for _ in range(n-2)]])
            c=np.repeat(cc[:,None],3,axis=1)
        elif colors is not None:c=np.array([hexc(a) for a in colors])[tri//n]
        b.tri(T,N,None,mat,c,emit=e,J=w[:,:,0],W=w[:,:,1])
    def orb(self,j,c,p,size,n=8,mat='fur',e=0,flat=.6,sq=.85,m=4):
        x,y,z=p;w,h,d=size
        self.tube(j,c,[(x,y-h*cos(a),z,w*max(.09,sin(a))**sq,d*max(.09,sin(a))**sq) for a in np.linspace(0,pi,m+1)],n,mat,'y',sq,flat,e=e,phase=pi/n)
    def jewel(self,j,p,r,side=0):
        x,y,z=p
        for i,(s,d,c,mat,e) in enumerate([(1,0,gold,'gold',0),(.77,.19,ink,'paint',0),(.51,.34,lit,'paint',1.2)]):
            q=(x+d*r*side,y,z if side else z-d*r)
            self.orb(j,c,q,((.28 if side else .83)*s*r,s*r,(.83 if side else .28)*s*r),4,mat,e,1,1,2)
    def eye(self,j,p,r,sd,iris='ffb337',glow=0):
        x,y,z=p
        for a,h,d,w,k,l,c,em in [(0,0,0,.57,.95,1.23,ink,0),(.29,-.05,-.22,.46,.81,.88,iris,.16+glow),(.48,.04,-.36,.33,.56,.44,'100e22',0),(.76,.34,-.44,.16,.19,.2,'fffef6',1)]:
            self.orb(j,c,(x+sd*a*r,y+h*r,z+d*r),(w*r,k*r,l*r),8 if r>.039 else 6,'paint',em,.26,1,3)
    def lock(self,j,c,p,q,r,w,mat='fur',n=5,thin=.48,tip=None):
        self.tube(j,c,[(*p,w*.48,w*thin*.7),(*q,w,w*thin),(*r,w*.035,w*.035)],n,mat,flat=.83,colors=[c,c,tip] if tip is not None else None)

gold='ffce6b';bronze='bd692c';teal='0d7080';lagoon='29bdbe';ink='19172d';lit='72ffff';rus='c34422';tan='9e4826';cream='ffefd3';leather='482139'
H='head';C='chest';B_='hips';N='neck1';U='neck2'
def rig(g):
    if g:
        R=[('hips','',(0,1.42,.62)),('chest','hips',(0,1.46,-.10)),('neck1','chest',(0,1.66,-.62)),('neck2','neck1',(0,1.95,-.84)),('head','neck2',(0,2.22,-.98)),('jaw','head',(0,2.14,-1.12)),('tail0','hips',(0,1.44,1.12)),('tail1','tail0',(0,1.34,1.52)),('tail2','tail1',(0,1.24,1.92))]
        quad(R,1.26,-.55,.74,.23)
        for s,q in(('l',-1),('r',1)):
            R+=[('w0'+s,'chest',(q*.26,1.72,-.28)),('w1'+s,'w0'+s,(q*1.15,1.80,-.16)),('w2'+s,'w1'+s,(q*2.15,1.82,-.42)),('w3'+s,'w2'+s,(q*3.05,1.80,-.22))]
    else:
        R=[('hips','',(0,1.32,.55)),('chest','hips',(0,1.34,-.05)),('neck1','chest',(0,1.48,-.62)),('neck2','neck1',(0,1.80,-.88)),('head','neck2',(0,2.10,-1.05)),('jaw','head',(0,2.02,-1.12)),('tail0','hips',(0,1.44,.98)),('tail1','tail0',(0,1.18,1.14)),('tail2','tail1',(0,.86,1.20))]
        quad(R,1.16,-.52,.66)
    return J(R)
def body(a,g):
    t=a.tube
    c='e29649' if g else 'c15c30';d='9d482d' if g else '853336'
    t(C,c,[(0,y+.11*g,z*(1+.12*g),w*(1+.14*g),h*(1+.09*g),j) for y,z,w,h,j in [
        (1.32,1.035,.10,.14,B_),(1.29,.95,.236,.278,B_),(1.28,.77,.314,.35,B_),(1.265,.60,.32,.353,B_),(1.25,.40,.295,.315,mix(B_,C,.34)),(1.22,.18,.303,.33,mix(B_,C,.72)),(1.208,-.11,.33,.376,C),(1.235,-.37,.337,.416,C),(1.25,-.55,.312,.407,C),(1.28,-.72,.235,.318,C),(1.32,-.83,.105,.198,C)]],16,axis='z',flat=.37,
        pattern=lambda i,k: ('894033' if g else '883031') if k in (10,11,12,13) else (c if i<7 or not g else '73322a'))
    for s,o in [('l',-1),('r',1)]:
        x=o*(.23 if g else .17)
        for hind in (0,1):
            i,k,l=[('h' if hind else 'f')+str(m)+s for m in (1,2,3)]
            j=B_ if hind else C
            z=(.66+.08*g) if hind else -.52-.03*g
            rows=[(1.54,.015,.103,.141,j),(1.4,.05,.154,.246,mix(j,i,.14)),(1.18,.02,.168,.239,mix(j,i,.46)),(1.02,-.053,.149,.203,mix(j,i,.88)),(.88,-.065,.098,.151,i),(.72,.042,.078,.1,mix(i,k,.24)),(.655,.104,.068,.096,mix(i,k,.55)),(.58,.117,.056,.065,mix(i,k,.87)),(.43,.101,.045,.056,k),(.33,.086,.059,.071,mix(k,l,.28)),(.27,.07,.055,.065,mix(k,l,.66)),(.16,.026,.061,.067,l),(.09,.009,.064,.07,l)] if hind else [
            (1.545,.06,.077,.149,j),(1.37,-.022,.132,.211,mix(j,i,.14)),(1.18,-.034,.141,.187,mix(j,i,.46)),(.99,.033,.117,.147,mix(j,i,.9)),(.836,.032,.082,.109,i),(.704,-.005,.063,.072,mix(i,k,.15)),(.64,-.024,.065,.074,mix(i,k,.54)),(.56,-.013,.048,.052,mix(i,k,.92)),(.4,.012,.04,.049,k),(.298,.011,.05,.06,mix(k,l,.25)),(.24,-.006,.051,.058,mix(k,l,.68)),(.16,-.036,.056,.057,l),(.09,-.056,.063,.07,l)]
            fe=g and not hind
            t(j,c,[(x*(.72 if v==0 else 1),y*(1+.095*g),z+dz,w*(1+.16*g),h*(1+.1*g),bone) for v,(y,dz,w,h,bone) in enumerate(rows)],10,axis='y',flat=.4,
             colors=(['944527','994627','8a3122','74322c',ink,ink,bronze]+['efa237']*6 if fe else [c,c,c,c,c,d,d]+([c]*6 if g else [ink,ink,cream,cream,cream,cream])))
            if not g:
                zz=z+(.022 if hind else -.044)
                t(l,ink,[(x,y,zz+dz,w,h) for y,dz,w,h in [(0,-.035,.086,.107),(.025,-.038,.097,.116),(.108,-.012,.078,.087),(.14,.006,.06,.067)]],10,'leather','y',.68,colors=[ink,'382539','503546',ink])
                for v in range(9):
                    f=v*2*pi/9;u,b=cos(f),sin(f)
                    a.lock(l,[cream,'ead3c2','ffdba4'][v%3],(x+.039*u,.28,zz+.03+.049*b),(x+.068*u,.17,zz+.017+.076*b),(x+.102*u,.074+.022*sin(3*f),zz+.124*b+.03),.051,n=6,thin=.67)
                for y,r,cc in [(.315,.067,leather),(.336,.068,gold),(.294,.068,bronze)]:
                    t(k,cc,[(x,y+dy,z+(.086 if hind else .011),r,r*1.14) for dy in (-.013,.013)],10,'leather' if cc==leather else 'gold','y')
            elif hind:
                a.orb(l,c,(x,.112,z-.018),(.128,.112,.19),9,sq=.68)
                for v in (-1,0,1):a.orb(l,'ffca79',(x+.078*v,.064,z-.16+.033*abs(v)),(.061,.064,.09),7,sq=.73,m=3)
            else:
                for v in range(4):
                    dx=(v-1)*.104 if v<3 else 0;dz=-.22+.05*abs(v-1) if v<3 else .145
                    t(l,gold,[(x+dx*f,y,z-.05+dz*f,w,w) for f,y,w in [(0,.13,.065),(.46,.086,.055),(.82,.063,.051),(.97,.068,.042),(1.19,.054,.03),(1.36,.004,.004)]],7,'leather',colors=['da8025','ffbb44','e9902e',ink,'312236',ink])
                for v in range(3):
                    y=.385+.074*v
                    t(k,'ffcf5a',[(x,y-.031,z-.04,.046,.035),(x,y,z-.04,.057,.037),(x,y+.034,z-.04,.052,.032)],6,'leather')
                for v in range(8):
                    f=v*pi/4;u,b=cos(f),sin(f)
                    a.lock(i,'833622' if v%2 else 'b65324',(x+.065*u,1.21,z+.1*b),(x+.117*u,1.06,z+.15*b),(x+.137*u,.804+.06*b,z+.19*b+.08),.078,'feather',tip=ink)
    return c

def tack(a,g):
    t=a.tube
    y=1.66+.16*g;w=.326+.048*g
    # Double faced saddle blanket, woven border, split skirt flaps
    t(C,leather,[(0,y+h,z,r,d) for h,z,r,d in [(-.10,.42,.21,.05),(-.06,.36,.23,.07),(-.085,.16,.21,.06),(-.075,-.06,.19,.065),(-.005,-.16,.10,.06),(.04,-.19,.03,.03)]],12,'leather',colors=[leather,tan,'71352a','893e26',tan,leather])
    for o in (-1,1):
        x=w*o
        for v,(dc,cc) in enumerate([(0,ink),(.01,gold),(.022,teal)]):
            h=v*.028
            t(C,cc,[(.14*o,y-.12,.16,.056,.34-h),(.27*o,y-.174,.17,.059,.37-h),(x+dc*o,y-.34,.19,.034,.376-h),(x*1.04+dc*o,y-.60+h,.24,.03,.303-h),(x*1.07+dc*o,y-.737+h*1.6,.29,.018,.064)],8,'fabric' if v!=1 else 'gold','y',.48)
        t(C,bronze,[(o*.18,y-.014,.389,.029),(.232*o,y-.063,.33,.026),(.21*o,y-.062,.115,.017),(.174*o,y-.04,-.08,.023),(.069*o,y+.011,-.164,.025)],6,'gold')
        t(C,leather,[(o*.157,y-.041,.04,.037,.05),(x*1.13,y-.26,.04,.027,.05),(x*1.23,y-.536,.034,.019,.036)],7,'leather')
        t(C,gold,[(x*1.23,y+h,z,.015) for h,z in [(-.53,.04),(-.609,.127),(-.707,.113),(-.707,-.054),(-.609,-.065),(-.53,.04)]],6,'gold')
        for z in (.17,.32,.47):a.jewel(C,(x*1.183,y-.492,z),.066 if z==.32 else .042,o)
        # Breast collar follows the blade of the shoulder
        for delta,r,cc in [(0,.064,leather),(.059,.014,gold),(-.059,.014,bronze)]:
            t(C,cc,[(o*u*(1+.21*g),h+.11*g+delta,z-.08*g,r*.63,r) for u,h,z in [(.236,1.55,-.24),(.34,1.36,-.407),(.309,1.238,-.653),(.216,1.21,-.79),(.05,1.162,-.846)]],7,'gold' if delta else 'leather')
        if not g:
            t(B_,tan,[(o*.349,1.39,.64,.065,.154),(o*.399,1.338,.65,.091,.17),(o*.406,1.126,.65,.084,.148),(o*.4,1.08,.65,.064,.122)],8,'leather','y',.47,colors=[leather,'a05129','793228',leather])
            t(B_,'aa5030',[(o*.345,1.386,.64,.092,.15),(o*.41,1.346,.64,.093,.179),(o*.473,1.251,.64,.04,.17),(o*.479,1.208,.64,.028,.074)],8,'leather','y',.57)
            a.jewel(B_,(o*.509,1.235,.64),.053,o)
    a.jewel(C,(0,1.17+.107*g,-.877-.086*g),.141)
    t(C,rus,[(-.362,y+.004,.524,.08),(-.32,y+.004,.524,.103),(.32,y+.004,.524,.103),(.362,y+.004,.524,.08)],12,'fabric',axis='x',flat=.65)
    for o in (-1,1):
        for x,r,w_,cc in [(.206,.11,.028,leather),(.178,.111,.007,gold),(.33,.103,.012,bronze)]:
            t(C,cc,[(o*(x+v),y+.004,.524,r) for v in (-w_,w_)],10,'leather' if cc==leather else 'gold')
    a.b.mark('seat',(0,1.82,.14) if g else (0,1.66,.12))

def horse(a,c):
    t=a.tube;dk='261c33';md='43243b';light='703443'
    t(C,c,[(0,y,z,w,h,j) for y,z,w,h,j in [(1.26,-.526,.27,.29,C),(1.46,-.598,.247,.332,mix(C,N,.38)),(1.6,-.692,.208,.31,N),(1.79,-.796,.174,.264,mix(N,U,.48)),(1.973,-.876,.153,.218,U),(2.11,-.975,.127,.175,mix(U,H,.26)),(2.186,-1.04,.104,.092,mix(U,H,.72))]],14,axis='y',flat=.39)
    # Large cheek and tapering bridge, inset dark lip and moving mandible
    t(H,c,[(0,y,z,w,h) for y,z,w,h in [(2.102,-.919,.078,.10),(2.09,-1.031,.15,.186),(2.064,-1.134,.151,.182),(2.043,-1.241,.126,.14),(1.998,-1.332,.092,.106),(1.929,-1.44,.081,.092),(1.863,-1.536,.098,.082),(1.837,-1.599,.087,.069),(1.828,-1.63,.056,.044)]],14,axis='z',flat=.36,pattern=lambda i,k:(cream if k in ((2,3,4) if i in (2,3) else (3,)) and i<7 else (dk if i>=6 else 'eb9146' if k in (1,2,3,4,5) else c)))
    t('jaw',tan,[(0,1.97,-1.07,.117,.103),(0,1.913,-1.21,.114,.081),(0,1.857,-1.373,.081,.061),(0,1.78,-1.527,.085,.057),(0,1.777,-1.594,.062,.028)],11,axis='z',colors=[c,c,tan,'563143',dk])
    for o in (-1,1):
        a.orb(H,c,(o*.101,2.014,-1.11),(.07,.134,.12),10,flat=.42,m=5)
        a.eye(H,(o*.131,2.105,-1.236),.040,o,'ffb03a')
        t(H,'9d3821',[(o*.11,2.168,-1.14,.029,.021),(o*.147,2.15,-1.222,.043,.023),(o*.101,2.119,-1.294,.017,.009)],7,colors=[tan,'ee9948','eb9146'])
        a.orb(H,'120e23',(o*.084,1.864,-1.58),(.02,.026,.032),8,'leather')
        t(H,ink,[(o*.059,1.779,-1.615,.007),(o*.092,1.788,-1.533,.009),(o*.079,1.849,-1.393,.004)],6)
        for v,cc in enumerate([c,md,'d57254']):
            t(H,cc,[(o*.076,2.19+.027*v,-1.024-.022*v,.041-.01*v,.038-.011*v),(o*.11,2.314,-1.012-.022*v,.058-.014*v,.039-.014*v),(o*.139,2.39,-1.034-.016*v,.033-.009*v,.027-.01*v),(o*.133,2.445-.017*v,-1.077,.006)],8)
        for d,r,cc in [(0,.025,leather),(.015,.007,gold)]:
            t(H,cc,[(o*x,y+d,z,r) for x,y,z in [(.092,2.235,-1.012),(.167,2.122,-1.105),(.168,2.024,-1.165),(.142,1.977,-1.245),(.099,1.886,-1.443)]],7,'leather' if d==0 else 'gold')
        a.jewel(H,(o*.178,2.039,-1.16),.057,o)
        a.jewel(H,(o*.111,1.89,-1.447),.038,o)
        t(H,leather,[(o*.14,2.152,-1.125,.022),(o*.118,2.192,-1.207,.022),(0,2.206,-1.256,.027)],7,'leather')
    t(H,leather,[(0,1.925,-1.432,.099,.111),(0,1.897,-1.477,.103,.108)],14,'leather',axis='z')
    t(H,gold,[(0,1.897,-1.47,.105,.111),(0,1.889,-1.482,.105,.109)],14,'gold',axis='z')
    a.jewel(H,(0,2.197,-1.267),.057)
    # Layered windswept crest, cut in broad S curves
    for v in range(10):
        f=v/9;y=2.198-.658*f+.014*sin(4*v);z=-.983+.543*f
        j=mix(U,N,min(1,max(0,(f-.25)*1.48)))
        t(j,dk,[(0,y-.061,z-.035,.079,.092),(-.009,y+.114,z+.064,.09,.105),(-.038,y+.126+.036*sin(v*2),z+.168,.056,.067),(-.05,y+.132+.073*sin(v*2),z+.356-.17*f,.005)],7,colors=[dk,md,dk,ink])
        for o in (-1,1):
            x=o*(.16+f*.064);h=.306+.1*sin(2*v)+.121*(o<0)
            t(j,dk,[(o*.014,y+.044,z+.012,.055,.076),(.65*x,y+.078,z+.087,.071,.093),(x,y-.029,z+.12,.057,.111),(x*1.21,y-h*.66,z+.111,.043,.067),(x*1.55,y-h,z+.302+.061*sin(v),.004)],7,colors=[dk,[md,dk,light][v%3],md if v%3 else dk,dk,ink])
    for v in range(4):
        x=(v-1.35)*.042
        t(H,dk,[(x,2.22,-1.027,.05),(x-.025,2.297,-1.134,.057),(x-.05,2.27,-1.214,.043),(x-.082,2.155+.025*v,-1.276,.004)],7,colors=[dk,md,dk,ink])
    for o in (-1,1):
        for dy,cc,r in [(0,leather,.037),(.03,gold,.009)]:
            t(B_,cc,[(o*u,y+dy,z,r) for u,y,z in [(.339,1.38,.62),(.326,1.332,.788),(.267,1.302,.935),(.168,1.278,1.018),(.035,1.287,1.057)]],7,'leather' if not dy else 'gold')
        a.jewel(B_,(o*.259,1.294,.964),.07,o)
        for v in range(3):
            zz=.886+.047*v
            t(B_,[teal,rus,gold][v],[(o*(.292-.032*v),1.28,zz,.014),(o*(.298-.032*v),1.21,zz,.036),(o*(.312-.03*v),1.087+.032*v,zz+.036,.003)],6,'fabric')
        for i in range(5):
            f=i/5
            t(mix(U,N,f),'804340',[(o*(.105+.048*f),2.258-.591*f,-.938+.533*f,.031),(o*(.18+.045*f),2.159-.591*f,-.876+.533*f,.041),(o*(.256+.07*f),1.959-.591*f,-.769+.533*f,.004)],6,colors=['8f483c','6d3544',dk])
    for v in range(12):
        f=v*pi/6;x=.093*cos(f);z=.086*sin(f);h=.117*sin(f*4)
        t('tail0',dk,[(x*.38,1.503,.944+z*.44,.053,.057,mix(B_,'tail0',.56)),(x*.62,1.484,1.081+z*.56,.059,.072,'tail0'),(x,1.284,1.174+z,.078,.09,mix('tail0','tail1',.35)),(x*1.19-.044,1.041,1.224+z,.078,.093,'tail1'),(x*1.22-.05,.767,1.23+z,.072,.085,mix('tail1','tail2',.78)),(x*1.31+.047,.5+h,1.322+z,.054,.07,'tail2'),(x*1.55+.091,.316+h,1.407+z,.004,.004,'tail2')],7,colors=[ink,md,dk,[md,dk,light][v%3],dk,dk,ink])

def wings(a,o,s):
    t=a.tube
    def span(x):
        y,z=[np.interp(x,[.26,1.15,2.15,3.05,3.73],p) for p in ([1.72,1.80,1.82,1.80,1.73],[-.28,-.16,-.42,-.22,.19])]
        j=C
        for i,m in enumerate([.26,1.15,2.15,3.05]):
            h=.224 if i else .15;k='w'+str(i)+s
            if x<m+h:
                if x>m-h:j=mix(j,k,(x-m+h)/(2*h))
                break
            j=k
        return y,z,j
    for l in (0,1):
        P=[]
        for x in [.145,.33,.58,.92,1.15,1.38,1.73,1.93,2.15,2.37,2.81,3.05,3.28,3.6,3.84]:
            y,z,j=span(x);w=np.interp(x,[.14,.47,1.7,3.23,3.84],[.1,.39,.55,.42,.02])
            P.append((o*x,y-.045*l,z+w*l*.82,(.14-.03*x)*(.26 if l else 1),w*.84 if l else .21-.046*x,j))
        t(C,'843323' if l else 'ac4e26',P,8,'feather','x')
    # Deep primaries, scalloped coverts and mantle. Each vane has a closed keel.
    for row,(cnt,dy,wd) in enumerate([(21,-.028,.189),(21,.055,.179),(19,.106,.168)]):
        for i in range(cnt):
            f=i/(cnt-1);x=.36+3.34*f;y,z,j=span(x)
            ang=-.12+1.39*max(0,(f-.42)/.58)**1.47
            L=np.interp(f,[0,.3,.55,.76,.9,1],[.92,1.19,1.44,1.753,1.82,1.57])*[1,.651,.35][row]
            w=wd*(.72+.28*sin(pi*f))*(1.24 if row==0 and f>.52 else 1)
            cc=[['30213c','402844','241c39'][i%3],['a44425','b94c23','973420'][i%3],['f59639','e57a28','ffb748'][i%3]][row]
            P=[]
            for u,r in [(0,.51),(.4,1),(.72,.97),(.85,.8),(1,.022)]:
                P.append((o*(x+sin(ang)*L*u),y+dy-.169*f*u*u+.068*sin(u*pi)-.042*u,z+cos(ang)*L*u,w*r,.042*r))
            t(j,cc,P,4,'feather',flat=.94,pattern=lambda v,k: ([cc,cc,'df974a' if f>.55 else '693442',ink] if row==0 else [cc,cc,cc,'ffcd79' if row==1 else cream])[v])
def griffin(a,c):
    t=a.tube
    t(C,cream,[(0,1.43,-.53,.327,.39,C),(0,1.619,-.684,.332,.392,mix(C,N,.34)),(0,1.88,-.79,.26,.301,mix(N,U,.3)),(0,2.078,-.904,.22,.247,U),(0,2.256,-.991,.17,.178,mix(U,H,.61))],13,'feather','y')
    for i,(y,z,w,d,j,n) in enumerate([(1.636,-.649,.348,.397,mix(C,N,.26),15),(1.852,-.777,.291,.329,N,14),(2.047,-.886,.243,.26,mix(N,U,.84),13),(2.22,-.962,.199,.211,mix(U,H,.73),12)]):
        for v in range(n):
            f=2*pi*(v+i*.5)/n;x=cos(f);k=sin(f)
            p=V(x*w,y,z+k*d)
            a.lock(j,[['913321','743029'],['e89642','f9b75e'],[cream,'f2d4ad'],[cream,'fff6dc']][i][v%2],p*.94+V(0,.17,0),p+V(.045*x,-.083,.033*k+.024),p+V(x*.149,-.299+.07*k+.045*cos(v*3),.132*k+.202),.144-i*.013,'feather',5,.57)
    t(H,cream,[(0,2.26,-.8,.099,.132),(0,2.269,-.926,.202,.219),(0,2.273,-1.08,.207,.203),(0,2.246,-1.213,.169,.164),(0,2.238,-1.298,.095,.099)],12,'feather','z',flat=.4)
    t(H,gold,[(0,2.232,-1.233,.126,.111),(0,2.244,-1.339,.123,.115),(0,2.236,-1.454,.086,.093),(0,2.182,-1.536,.063,.067),(0,2.108,-1.554,.043,.038),(0,2.026,-1.521,.005)],10,'leather',colors=['dd7f22','ffcd44','ffac21','cb5721',ink,ink])
    t('jaw',bronze,[(0,2.157,-1.186,.095,.067),(0,2.112,-1.35,.096,.059),(0,2.104,-1.473,.042,.019)],9,'leather')
    for s,o in [('l',-1),('r',1)]:
        wings(a,o,s)
        a.orb(H,ink,(o*.105,2.279,-1.387),(.014,.019,.031),6)
        t(H,ink,[(o*.115,2.153,-1.243,.01),(o*.1,2.146,-1.34,.013),(o*.054,2.137,-1.5,.009)],5)
        t(H,'47223a',[(o*.122,2.263,-1.279,.041),(o*.169,2.289,-1.203,.088,.076),(o*.2,2.339,-1.081,.048,.044),(o*.254,2.393,-.91,.006)],7,'feather')
        a.eye(H,(o*.169,2.282,-1.245),.071,o,'ffbc19')
        t(H,cream,[(o*.07,2.309,-1.326,.029,.03),(o*.175,2.353,-1.237,.071,.034),(o*.211,2.39,-1.092,.079,.043),(o*.242,2.418,-.946,.005)],7,'feather')
        for i in range(3):
            a.lock(H,cream,(o*.135,2.222-.04*i,-1.225),(o*.201,2.22-.054*i,-1.11),(o*(.298-.016*i),2.276-.085*i,-.866),.061,'feather',6,.87,tip='e49444')
            t(H,'d4692d',[(o*(.066+.037*i),2.383,-1.112+.047*i,.055),(o*(.107+.046*i),2.49,-1.019+.068*i,.068,.081),(o*(.136+.062*i),2.602-.032*i,-.844+.102*i,.054),(o*(.167+.08*i),2.767-.055*i,-.708+.138*i,.004)],6,'feather',colors=[cream,'efae43','aa4424',ink])
    t(B_,c,[(0,1.464,1.081,.088,.088,B_),(0,1.398,1.33,.067,.069,'tail0'),(0,1.335,1.538,.047,.05,mix('tail0','tail1',.65)),(0,1.207,1.79,.041,.04,'tail1'),(0,1.22,1.96,.045,.041,mix('tail1','tail2',.8)),(0,1.301,2.163,.047,.05,'tail2')],8)
    for i in range(10):
        f=i*.628
        a.lock('tail2',[ink,'9f4024','da6f26'][i%3],(0,1.245,2.001),(.111*cos(f),1.344+.098*sin(f),2.224),(.166*cos(f),1.524+.181*sin(f),2.515+.055*sin(3*f)),.091,'feather',tip=ink)

def build(g):
    b=B(2+g);bones,ix=rig(g);a=Sculpt(b,ix)
    def count():return sum(len(d['p']) for d in b.k['s'])
    c=body(a,g);print('body',count())
    tack(a,g);print('with tack',count())
    (griffin if g else horse)(a,c)
    for d in b.k['s']:d['p'][...,1]=np.maximum(d['p'][...,1],0)
    b.save('griffin' if g else 'horse',0 if 'quick' in sys.argv else .48,16,bones)
if __name__=='__main__':
    build(False)
    build(True)
