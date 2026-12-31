"""The animals of the wide world. Every kind shares one set of thirteen joints, posed on the graphics card (shaders/beasts.gdshader); only where the joints sit differs.
Output: game/models/beasts.bin, one near and one far mesh each, in the same form as people.bin. A tint with green and blue at nought is each animal's own coat. They face -z."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import json,struct,contextlib
JN=['body','neck','head','tail','flu','fll','fru','frl','hlu','hll','hru','hrl','neck2'];IX={n:i for i,n in enumerate(JN)}
A_=lambda v=.8:np.array([v,0.,0.]) # the coat
TAU=2*np.pi;lp=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
class Q(B):
    def __init__(s,seed,lo): super().__init__(seed);s.lo=lo;s.piv={}
    def T(s,pts,layer,tint,n=10,sq=1.,**k): # pts: (pos, rx, ry, joint or {joint: weight})
        if s.lo and len(pts)>4: pts=[pts[0],*pts[1:-1][::2],pts[-1]]
        W=[{IX[a]:v for a,v in (p[3].items() if isinstance(p[3],dict) else [(p[3],1.)])} for p in pts];s.loft([(p[0],p[1],p[2]) for p in pts],layer,tint,max(4,int(n*.5+.5)) if s.lo else n,wts=W,sq=sq,**k)
    @contextlib.contextmanager
    def on(s,bone):
        n0={k:len(v) for k,v in s.k.items()};yield
        for k,v in s.k.items():
            for d in v[n0.get(k,0):]: d['j']=np.zeros(d['p'].shape[:2]+(4,));d['j'][...,0]=IX[bone];d['w']=np.tile([1.,0,0,0],d['p'].shape[:2]+(1,))
    def tuft(s,p,d,L_,w,bone,tint,layer='fur',n=4): p=np.array(p,float);d=norm(np.array(d,float));s.T([(p,w,w*.6,bone),(p+d*L_*.5+[0,-.04*L_,0],w*.8,w*.5,bone),(p+d*L_,w*.08,w*.08,bone)],layer,tint,n)
    def eye(s,p,r,tint='1a1210',lid=None): # both sides
        for x in(-1,1):
            q=(p[0]*x,p[1],p[2])
            with s.on('head'):
                s.rock(q,(r*.62,r,r),'glassdark',tint,1,0,2,0)
                if not s.lo: s.rock((q[0]+x*r*.42,q[1]+r*.34,q[2]-r*.4),(r*.2,r*.24,r*.24),'paint','ffffff',1,0,2,0)
    def legs(s,x,zf,zh,top,knee,foot,r,hoof='2c2420',hl='leather',bend=.10,coat=None,sock=None,n=9,fat=1.):
        coat=A_(.74) if coat is None else coat;sock=A_(.5) if sock is None else sock
        for sd,q in(('l',-1),('r',1)):
            for f,z,b_ in(('f',zf,-1),('h',zh,1)):
                u,l=f+sd+'u'if 0 else f+('l' if q<0 else 'r')+'u',f+('l' if q<0 else 'r')+'l';kz=z+(bend*b_ if b_>0 else -bend*.25);s.piv[u]=(q*x,top,z);s.piv[l]=(q*x,knee,kz);rr=r*(1.18 if b_>0 else 1.)
                s.T([((q*x*.72,top+r*1.1,z),rr*1.15,rr*1.9*fat,'body'),((q*x,top-r*.2,z),rr*1.15,rr*1.7*fat,{'body':.35,u:.65}),((q*x,(top+knee)/2,z*.6+kz*.4),rr*.85,rr*1.05*fat,u),((q*x,knee,kz),rr*.62,rr*.70*fat,{u:.5,l:.5}),((q*x,(knee+foot)/2,kz*.75+z*.25),rr*.47,rr*.52*fat,l),((q*x,foot*1.3,z),rr*.55,rr*.6*fat,l),((q*x,foot*.9,z-.02),rr*.58,rr*.64*fat,l)],'fur',coat,n,tints=[coat,coat,coat,sock,sock,sock,sock])
                with s.on(l): s.loft([((q*x,0,z-foot*.35),rr*.80,rr*.95*fat),((q*x,foot*.6,z-foot*.12),rr*.72,rr*.84*fat),((q*x,foot*1.1,z),rr*.52,rr*.6*fat)],hl,hoof,5 if s.lo else 9)
    def ears(s,p,d,L_,w,tint,inner='d8a898'):
        for x in(-1,1):
            a=np.array((p[0]*x,p[1],p[2]),float);v=norm(np.array((d[0]*x,d[1],d[2]),float));s.T([(a,w*.6,w*.4,'head'),(a+v*L_*.45,w,w*.42,'head'),(a+v*L_,.004,.004,'head')],'fur',tint,6)
            if not s.lo: s.T([(a+v*L_*.12+[0,0,-w*.34],w*.35,w*.12,'head'),(a+v*L_*.5+[0,0,-w*.38],w*.6,w*.12,'head'),(a+v*L_*.86+[0,0,-w*.2],.004,.004,'head')],'fur',inner,5)
    def neck(s,pts,layer,tint,n=11,split=.5,**k): # pts from the chest up to the skull: (pos, rx, ry)
        m=len(pts);W=[]
        for i in range(m):
            t=i/(m-1);W.append({'body':1.} if t<.05 else {'body':1-t/.3,'neck':t/.3} if t<.3 else {'neck':1-(t-.3)/.4,'neck2':(t-.3)/.4} if t<.7 else {'neck2':1-(t-.7)/.3*.6,'head':(t-.7)/.3*.6})
        s.T([(*p,w) for p,w in zip(pts,W)],layer,tint,n,**k);s.piv.update(neck=pts[max(1,m//6)][0],neck2=pts[m//2][0],head=pts[-1][0])


from steeds import Sculpt,mix,V,pi,sin,cos
BODY='body';HEAD='head';N='neck';U='neck2';T='tail'
dark='271f33';ivory='ffedc9';clay='9f4831';mint='84fdd9';snow='e7faff';sea='13717b';pine='234f4b'
coat=A_();shade=A_(.43);high=A_(1.)
sides=(-1,1)
class Wild(Sculpt):
    def __init__(a,s,trunk,legs,neck,face,tail,*,mask=coat,chin=ivory,sock=shade,hoof=dark,ear=(1.28,.62,.13),iris='ffb739',eye=.235,heavy=0,nose=dark,belly=None,mark=False):
        super().__init__(s,IX);a.lo=s.lo;t=a.tube;o=a.orb
        y,w,h,front,back=trunk
        x,f,b,top,knee,r=legs
        a.r=r
        s.piv['body']=(0,top,0)
        # The upper leg sinks into the flank and shares its motion at the top.
        for q,sd in zip(sides,'lr'):
            for rear,z in enumerate([f,b]):
                j=('h' if rear else 'f')+sd
                u=j+'u';l=j+'l'
                kz=z+(1.08 if rear else -.21)*r
                s.piv[u]=(q*x,top,z);s.piv[l]=(q*x,knee,kz)
                base=z+(.28 if rear else -.43)*r
                a1=mix(BODY,u,.39);a2=mix(u,l,.5)
                p=[]
                for yy,zz,ww,dd,j1 in [
                    (min(top+2.55*r,y+.61*h),z,.82,1.23,BODY),
                    (top+.91*r,z,1.23,1.76,mix(BODY,u,.12)),
                    (top,z,1.19,1.57,a1),
                    (top*.56+knee*.44,z+(-.61 if rear else .29)*r,.94,1.31,mix(BODY,u,.93)),
                    (knee+(top-knee)*.19,kz-.28*r,.617,.84,mix(u,l,.13)),
                    (knee,kz,.61,.78,a2),
                    (knee*.82,kz+.06*r,.47,.56,mix(u,l,.93)),
                    (max(knee*.48,1.51*r),base+.42*r,.396,.46,l),
                    (min(1.32*r,knee*.61),base+.24*r,.501,.582,l),
                    (.69*r,base,.475,.57,l)]:
                    p.append((q*x*(.67 if not p else 1),yy,zz,r*(ww+.28*heavy)*(1.09 if rear else 1),r*(dd+.22*heavy),j1))
                if a.lo:
                    p=[p[i] for i in [0,2,5,7]]+[(q*x,0,base-.15*r,r*(.75+.24*heavy),r*(.88+.27*heavy),l)]
                    t(u,coat,p,4,axis='y',sq=.72,pattern=lambda i,k:coat if i<2 else sock if i==2 else hoof)
                else:
                    t(u,coat,p,8,axis='y',sq=.83,flat=.43,pattern=lambda i,k: (high if k in (5,6) else coat) if i<5 else (shade if i==5 else sock))
                    for d in sides:
                        t(l,hoof,[(q*x+d*r*dx*(1+.36*heavy),yy*r,base+r*dz,r*width*(1+.38*heavy),r*depth*(1+.28*heavy)) for dx,yy,dz,width,depth in [(.388,0,-.17,.33,.776),(.392,.195,-.217,.378,.889),(.264,.868,.018,.309,.589),(.21,1.01,.079,.241,.387)]],6,'leather','y',.64,colors=[dark,hoof,hoof,hoof])
                    a.lock(l,sock,(q*x,1.65*r,base+.28*r),(q*x,1.32*r,base+.57*r),(q*x,.8*r,base+.966*r),.34*r)
        data=[(-1,.31,.42,.11),(-.87,.72,.84,.035),(-.61,1.014,1.07,0),(-.29,.998,1.014,-.085),(.06,.955,.918,-.117),(.35,.93,.858,-.016),(.66,1,.939,.081),(.87,.8,.774,.075),(1,.326,.39,.108)]
        if a.lo:data=[data[i] for i in [0,2,4,6,8]]
        p=[(0,y+dy*h,zz*(back if zz>0 else front),ww*w,hh*h) for zz,ww,hh,dy in data]
        t(BODY,coat,p,6 if a.lo else 14,axis='z',flat=.38,sq=.83,pattern=lambda i,k:
           (belly if belly is not None else shade) if k in ([4] if a.lo else [9,10,11]) else high if k in [2,3,4] else coat)
        a.hide=s.k['s'][-1]
        jn=[BODY,mix(BODY,N,.43),N,mix(N,U,.5),U,mix(U,HEAD,.23),mix(U,HEAD,.75)]
        yy,zz,wr,dr=neck[-1];s.piv.update(neck=(0,neck[1][0],neck[1][1]),neck2=(0,*neck[3][:2]),head=(0,yy,zz))
        a.neckrows=[(0,*v,j) for v,j in zip(neck,jn)]
        t(BODY,coat,[a.neckrows[i] for i in ([0,2,4,6] if a.lo else range(7))],5 if a.lo else 11,flat=.43,
          pattern=lambda i,k:shade if k in [7,8] else high if k in [2,3] else coat)
        a.throat=s.k['s'][-1]
        # Local coordinates follow the brow. W is half the breadth of the skull.
        W,D,F,S,drop=face
        a.head=(yy,zz,W)
        p=[(0,yy+v*D-drop*f,zz-f*F,W*ww,D*hh) for f,v,ww,hh in [
         (-.3,.02,.46,.51),(-.1,.056,.909,.967),(.123,.08,1,1.04),(.33,.075,.934,.9),(.52,.01,.73+.21*S,.676+.13*S),(.766,0,S,.46+.18*S),(.934,0,S*1.04,.478+.11*S),(1.01,0,S*.731,.32)]]
        t(HEAD,mask,[p[i] for i in ([0,2,4,7] if a.lo else range(8))],5 if a.lo else 12,axis='z',sq=.77,flat=.39,pattern=lambda i,k:chin if k in [7,8,9,10] else ivory if mark and k in [2,3] and i>=2 else mask)
        if a.lo and ear and w<.72:
            for q in sides:
                dx,dy,dz=ear
                a.lock(HEAD,mask,(q*W*.68,yy+D*.45,zz),(q*W*(.68+.5*dx),yy+D*(.45+.5*dy),zz+W*.35),(q*W*(.68+dx),yy+D*(.45+dy),zz+W*dz),W*.39,n=3)
                if eye:o(HEAD,dark,(q*W*.963,yy+.31*D-drop*.334,zz-.351*F),(W*eye*.7,W*eye*1.3,W*eye*1.3),3,m=2)
        if not a.lo:
            if nose:o(HEAD,nose,(0,yy-drop+.047*D,zz-F),(.94*S*W,.355*D,.291*W),8,'leather',m=3,sq=.73)
            for q in sides:
                if eye:a.eye(HEAD,(q*W*.939,yy+.32*D-drop*.334,zz-.348*F),eye*W,q,iris)
                if eye:a.lock(HEAD,mask,(q*.969*W,yy+.469*D,zz-.17*F),(q*.94*W,yy+.56*D-drop*.318,zz-.327*F),(q*.746*W,yy+.33*D-drop*.49,zz-.528*F),W*.198,n=6)
                if nose:o(HEAD,'100f21',(q*W*S*.518,yy-drop+.13*D,zz-F-.214*W),(.146*W*S,.129*D,.066*W),5,'leather',m=3)
                if nose:t(HEAD,dark,[(q*W*S*.999,yy-drop*.783-.174*D,zz-.769*F,W*.029),(q*W*S*1.069,yy-drop-.148*D,zz-.936*F,W*.038),(0,yy-drop-.212*D,zz-F-.11*W,W*.024)],4)
                if ear:
                    dx,dy,dz=ear
                    for i,col in enumerate([mask,'e99077']):
                        t(HEAD,col,[(q*W*(.73+dx*f),yy+D*(.481+dy*f),zz+W*(.4+dz*f-.15*i),r*W*(1-i*.39),r*W*(.49-i*.33)) for f,r in [(0,.229),(.41,.414),(.78,.269),(1-.13*i,.024)]],6)
        s.piv[T]=tail[0][:3]
        t(T,coat,[(*v[:4],v[3],BODY if i==0 else mix(BODY,T,.84) if i==1 else T) for i,v in enumerate(tail) if not a.lo or i in [0,len(tail)//2,len(tail)-1]],3 if a.lo else 7,pattern=lambda i,k:shade if i>=2 else coat)
    def horn(a,pts,r,c=ivory,end=dark,n=7,both=True,e=0,j=HEAD):
        for q in (sides if both else [1]):
            p=[(q*x,y,z,r*(1-.96*(i/(len(pts)-1))**1.35)) for i,(x,y,z) in enumerate(pts)]
            if a.lo:p=[p[i] for i in (0,len(p)//2,-1)]
            a.tube(j,c,p,3 if a.lo else n,'paint',flat=.76,colors=[c]+[c]*(len(p)-2)+[end],e=e)
    def tuft(a,j,c,p,d,r,tip=None):
        p=np.array(p);d=np.array(d)
        a.lock(j,c,p,p+d*.49+V(0,r*.348,0),p+d,r,'fur',5,thin=.62,tip=tip)
    def grove(a,j,p,r,c):
        x,y,z=p
        for i in range(5):
            f=i*pi*.4
            a.tuft(j,c,p,(cos(f)*r,.39*r,sin(f)*r),.44*r,ivory)
        a.orb(j,'ffc336',(x,y+.23*r,z),(.27*r,.26*r,.27*r),5,m=2)
def curve(start,end,r,R,bow=0,arc=0):
    return [(y,z,ww,ww*(1.31-.34*f)) for f in np.linspace(0,1,7) for y,z,ww in [(*lp(start,end,f)+[arc*sin(pi*f),bow*sin(pi*f)],(r-R)*(1-f)**1.38+R)]]

def puff(s):
    a=Wild(s,(.65,.365,.359,.484,.506),(.163,-.257,.274,.399,.217,.073),curve((.657,-.342),(.825,-.619),.242,.147),(.184,.179,.284,.64,.086),[(0,.703,.46,.068),(0,.69,.564,.085),(0,.628,.633,.024)],mask='42293a',chin='94615a',sock=dark,ear=(1.29,-.522,-.694),eye=.33,iris='ffc65c')
    a.horn([(.086,.925,-.573),(.214,1.017,-.595),(.293,.899,-.674),(.225,.795,-.699),(.182,.805,-.75)],.065,'edb367',ivory)
    for i in range(3 if s.lo else 9):
        f=2*pi*i/(3 if s.lo else 9)
        a.orb(HEAD,high,(.13*cos(f),.976+.03*sin(2*f),-.64+.137*sin(f)),(.093,.089,.103),4 if s.lo else 7,m=2 if s.lo else 3)
    if s.lo:return
    a.orb(HEAD,high,(0,1.031,-.636),(.154,.101,.154),9)
    for i in range(43):
        z=1-2*(i+.5)/43;f=2.4*i;d=np.sqrt(1-z*z)
        if sin(f)*d<-.81 or z<-.62:continue
        r=.155+.009*cos(i*3)
        a.orb(BODY,A_(.865+.12*sin(i)),(.361*cos(f)*d,.657+.341*sin(f)*d,z*.429),(r*.89,r*.89,r*1.12),6,m=3,sq=.81)

def moorback(s):
    a=Wild(s,(1.503,.566,.684,1.207,1.31),(.316,-.703,.84,1.171,.601,.179),curve((1.592,-.69),(1.527,-1.504),.47,.269),(.33,.315,.611,.896,.269),[(0,1.6,1.21,.072),(0,1.395,1.394,.065),(0,.972,1.465,.043),(0,.749,1.468,.111),(0,.57,1.491,.008)],mask=shade,chin='753f32',ear=(1,-.59,.46),eye=.184,heavy=.69,nose='714041')
    a.horn([(.199,1.687,-1.437),(.429,1.724,-1.455),(.686,1.717,-1.498),(.796,1.811,-1.588),(.828,1.938,-1.714),(.784,2.145,-1.772)],.127,'ecc082','623437',9)
    for i in range(4 if s.lo else 11):
        f=i/(3 if s.lo else 10);z=-.812+f*1.731;x=sin(i*2.4)*.295;y=2.229-.212*f-.153*abs(x/.34)
        a.orb(BODY,['457351','87ad44','b8c953'][i%3],(x,y,z),(.35,.211,.369),4 if s.lo else 6,m=2 if s.lo else 3)
        if not s.lo and i%2:
            p=(x,y+.22,z)
            a.grove(BODY,p,.181,['fff6c9','f05442','ffa62f'][i%3])
            a.tuft(BODY,pine,(x,y,z),(.09,.343,.196),.085,'aaca58')
    if s.lo:return
    for q in sides:
        for i in range(8):
            z=-.923+.256*i
            a.tuft(BODY,coat,(q*(.445-.069*z*z),1.478,z),(q*.132,-.703+.171*sin(i*2),.214),.201,shade)
        for i in range(3):
            a.tuft(HEAD,shade,(q*.064*i,1.856,-1.491),(q*.049,-.324+.061*i,-.428),.097)
            a.tuft(HEAD,shade,(q*.043*i,1.329,-1.763+.06*i),(q*.041,-.441+.049*i,.178),.105)

def fleet(s):
    a=Wild(s,(1.042,.174,.224,.573,.617),(.099,-.346,.417,.891,.482,.061),curve((1.082,-.34),(1.637,-.711),.158,.079,-.068),(.104,.113,.329,.562,.095),[(0,1.154,.535,.039),(0,1.146,.674,.043),(0,1.196,.742,.062),(0,1.278,.791,.005)],ear=(1.43,1.086,1.1),eye=.272,belly=ivory,mark=True,sock=ivory)
    for q in sides:
        p=[(q*(.059+.086*f+.048*sin(f*3*pi)),1.701+.791*f,-.686+.125*f+.045*cos(f*3*pi),.036*(1-.944*f)) for f in np.linspace(0,1,5 if s.lo else 17)]
        a.tube(HEAD,dark,p,3 if s.lo else 7,'leather',pattern=lambda i,k:'d99444' if i in [2,4,6,12] else dark)
        if s.lo:continue
        for i in range(6):
            z=.372-i*.136
            a.tube(BODY,dark,[(q*.14,1.165,z+.104,.016,.031),(q*.167,1.053,z,.018,.042),(q*.151,.944,z-.028,.003)],5)
        for i in range(7):
            a.tuft(BODY,ivory,(q*.118,.925,.34-.103*i),(q*.041,-.055,.127),.073)
        a.tuft(HEAD,dark,(q*.084,1.621,-.821),(-q*.05,-.092,-.159),.024)
    if not s.lo:
        for i,p in enumerate(a.neckrows[1:]):a.tuft(p[5],dark,(0,p[1],p[2]+p[4]*.64),(0,.114,.162),.049,clay)

def frostelk(s):
    a=Wild(s,(1.596,.309,.391,.839,.991),(.166,-.529,.679,1.342,.739,.101),curve((1.642,-.449),(2.454,-1.076),.287,.148,-.081),(.172,.186,.537,.531,.197),[(0,1.74,.861,.049),(0,1.779,1.044,.091),(0,1.586,1.172,.009)],sock='33476b',ear=(1.418,.615,1.06),iris=mint,mark=True)
    ice='95e3ff'
    p=[(.076,2.566,-1.059),(.329,2.84,-.928),(.652,3.084,-.783),(.888,3.387,-.838),(.928,3.667,-.955),(1.064,4.028,-1.16)]
    a.horn(p,.086,'5093c7',snow,e=.22)
    for i,(x,y,z) in enumerate(p[1:-1]):
        a.horn([(x,y,z),(x-.059,y+.217,z-.188),(x-.105-.024*i,y+.411,z-.358),(x-.144,y+.41+(3-i)*.077,z-.417)],.062,ice,snow,6,e=.42)
        if not s.lo:a.horn([(x,y,z),(x+.149,y+.124,z+.067),(x+.186,y+.356,z+.13)],.041,ice,snow,e=.25)
    if s.lo:return
    for i,p in enumerate(a.neckrows[1:]):
        for f in np.linspace(-1.94,1.94,6):
            a.tuft(p[5],snow if i>2 else 'b5d2ed',(sin(f)*p[3]*.89,p[1],p[2]-p[4]*cos(f)*.68),(.122*sin(f),-.47+i*.029,-.119*cos(f)),.104,ice)
    for q in sides:
        for i in range(7):
            x=.308-.018*cos(i*3)
            a.orb(BODY,snow,(q*x,1.675+.059*sin(i*3),.571-.135*i),(.031,.059,.057),4,m=2)


def dunehump(s):
    a=Wild(s,(1.875,.369,.433,.933,1.032),(.201,-.637,.671,1.589,.812,.114),curve((1.88,-.572),(2.509,-1.523),.246,.142,-.214,-.366),(.175,.187,.533,.768,.148),[(0,2.012,.923,.057),(0,1.652,1.102,.043),(0,1.309,1.087,.072),(0,1.067,1.154,.012)],nose='743c32',ear=(.68,.842,.185),sock='a65833',hoof='6f3930',belly=ivory,eye=.228)
    for z in (-.352,.464):
        a.tube(BODY,coat,[(0,2.054,z,.29,.435),(0,2.329,z,.268,.353),(0,2.607,z+.054,.176,.241),(0,2.779-.114*z,z+.147,.034,.079)],5 if s.lo else 12,axis='y',colors=[coat,high,'b05529','59283a'])
        if s.lo:continue
        for i in range(8):
            f=i*pi*.25
            a.tuft(BODY,shade,(.133*sin(f),2.562,z+.076+.201*cos(f)),(.094*sin(f),-.156+.06*cos(f),.236*cos(f)),.106)
    if s.lo:return
    for q in sides:
        for i in range(5):
            a.tuft(HEAD,'60303a',(q*.157,2.599,-1.665+.022*i),(q*.063,.054,.087),.023)
            a.tuft(BODY,'faf1cd',(q*.327,1.93,.63-.273*i),(q*.029,-.242,.186),.085)
        for i,p in enumerate(a.neckrows[1:]):
            a.tuft(p[5],ivory,(q*.088,p[1]-.04,p[2]-.096),(q*.035,-.418+i*.025,.056),.095,'edb05d')
        a.tuft(HEAD,'7c4038',(q*.069,2.604,-1.527),(.027,.124,-.191),.061)

def cinderhog(s):
    a=Wild(s,(.924,.405,.467,.908,.863),(.231,-.516,.493,.709,.393,.118),curve((.983,-.532),(.935,-1.037),.337,.222),(.235,.241,.493,.623,.245),[(0,.936,.789,.052),(0,1.047,.954,.043),(0,1.131,.997,.069),(0,1.217,.981,.012)],mask=shade,chin='75262a',iris='ff5e12',ear=(.741,1.058,.642),heavy=.56)
    flame='ff541a'
    for v in range(2 if not s.lo else 1):
        a.horn([(.106,.638,-1.411+v*.108),(.25,.638,-1.534+v*.148),(.316,.769,-1.561+v*.154),(.273,.966-v*.079,-1.549+v*.15)],.064-.018*v,ivory,'ffa346')
    for i in range(4 if s.lo else 8):
        f=i/(3 if s.lo else 7);z=-.699+1.348*f;y=1.37-.153*f-.082*cos(pi*f*2)
        a.tube(BODY,'463347',[(0,y-.312,z,.356,.166),(0,y+.046,z+.043,.316,.145),(0,y+.207,z+.168,.211,.108),(0,y+.297+.062*sin(2*i),z+.309,.057,.021)],4 if s.lo else 8,'basalt','y',.68,pattern=lambda k,j:['4f3d51','2a2234','683436'][k])
        if not s.lo:
            for q in sides:
                a.tube(BODY,flame,[(q*.37,y-.435,z,.014,.021),(q*.368,y-.166,z+.046,.036,.032),(q*.327,y+.031,z+.082,.013,.029),(q*.139,y+.231,z+.179,.022,.026)],5,'paint',e=1.38)
                a.tuft(BODY,'4b3449',(q*.335,y-.189,z),(q*.103,-.27,.176),.117,'9b3c2b')
    if not s.lo:
        for q in sides:
            a.orb(HEAD,'722e30',(q*.028,.69,-1.532),(.148,.121,.085),8,'leather')
            a.orb(HEAD,dark,(q*.069,.704,-1.611),(.035,.053,.016),6)
            a.tuft(HEAD,'572536',(q*.159,1.083,-1.17),(q*.173,.103,.236),.094,flame)

def lanternback(s):
    a=Wild(s,(.769,.704,.328,.971,1.016),(.511,-.542,.545,.619,.363,.156),curve((.789,-.582),(1.049,-1.424),.264,.162,.024,-.15),(.213,.188,.424,.794,.041),[(0,.777,.929,.175),(0,.737,1.182,.129),(0,.554,1.453,.009)],mask=coat,chin='f7dc94',ear=None,iris=mint,eye=.287,heavy=1,nose='386974',hoof='395669')
    t=a.tube
    t(BODY,mint,[(0,.777,0,.812,1.046),(0,.94,0,.915,1.14),(0,1.322,.05,.763,.926),(0,1.656,.078,.418,.558),(0,1.741,.08,.144,.134)],7 if s.lo else 11,'paint',axis='y',e=.19 if s.lo else .62,pattern=(lambda v,k: '28847e' if v<3 else mint) if s.lo else None)
    if not s.lo:
        for i in range(11):
            f=(i+.5)*2*pi/11
            def row(y,r,w,d):
                return (r*.92*cos(f),y,1.145*r*sin(f),w,d)
            t(BODY,'25546c',[row(.776,.861,.217,.237),row(.97,.834,.244,.291),row(1.091,.804,.253,.299),row(1.383,.645,.204,.219),row(1.588,.39,.176,.189),row(1.673,.18,.068,.099)],6,'mossrock','y',colors=['132945','294160','226477','218982','5fa68d','9cc57c'])
            a.orb(BODY,mint,(.978*cos(f),1.101,1.22*sin(f)),(.058,.086,.062),4,'paint',.74,m=2)
    for q in sides:
        t(HEAD,pine,[(q*.091,1.144,-1.446,.023),(q*.19,1.454,-1.505,.018),(q*.269,1.566,-1.681,.015)],3 if s.lo else 6)
        a.orb(HEAD,'fff294',(q*.269,1.568,-1.681),(.066,.099,.066),4 if s.lo else 7,'paint',1.22,m=2 if s.lo else 4)
    for i,(x,y,z,r) in enumerate([(.087,2.293,.15,.352),(-.322,1.961,-.319,.253),(.361,1.855,-.436,.202),(-.285,1.763,.599,.171),(.407,1.842,.534,.207)]):
        if s.lo and i>=2:continue
        t(BODY,'b3ffd3',[(x,1.33,z,.082),(x+.029,y-.027,z,.046)],4 if s.lo else 7,'paint',e=.32)
        t(BODY,'6656ce',[(x,y-.119,z,.109),(x,y-.069,z,r),(x,y+.027,z,.93*r),(x,y+r*.474,z,.54*r),(x,y+.565*r,z,.056)],3 if s.lo else 10,'paint','y',pattern=lambda h,k:[mint,'163975',['666cff','c35ae5','457fd1'][i%3],'96cdff'][h],e=.34)
        if not s.lo:
            for k in range(5):
                f=2*pi*k/5
                a.orb(BODY,snow,(x+.614*r*sin(f),y+.367*r,z+.614*r*cos(f)),(r*.146,r*.142,r*.14),4,'paint',.64,m=2)

def hillwalker(s):
    a=Wild(s,(13.54,4.326,4.539,7.614,7.629),(2.58,-4.866,4.875,11.578,6.114,1.264),curve((14,-4.426),(24.86,-13.257),2.998,1.389,-1.139,-.99),(1.565,1.567,4.537,.629,1.017),[(0,14.322,6.566,1.106),(0,13.119,8.951,.945),(0,10.322,10.653,.612),(0,8.108,11.345,.715),(0,6.396,11.752,.094)],ear=(1.091,-.545,.327),iris='fff969',mark=True,heavy=.95,hoof='353948',nose='34404a')
    a.horn([(.92,25.699,-13.276),(1.938,26.722,-12.832),(2.625,27.693,-12.652),(2.752,28.975,-13.506),(2.348,29.993,-14.443)],.624,'987447',ivory,10)
    a.horn([(2.466,27.555,-12.832),(3.364,28.052,-12.095),(3.785,29.236,-12.672)],.277,ivory,mint)
    a.horn([(.883,23.76,-16.389),(1.596,23.057,-17.449),(1.849,23.663,-18.159),(1.807,24.376,-18.21)],.315,'d48948',ivory)
    moss=['1c625b','448455','8cab42','abcd56']
    for i in range(5 if s.lo else 7):
        z=-5.367+10.774*i/(4 if s.lo else 6);r=1-.0098*z*z
        a.orb(BODY,moss[i%3],(0,16.234-.031*z*z,z),(4.644*r,2.601,2.596),6 if s.lo else 8,'fur',m=2 if s.lo else 3,sq=.83)
    # Wind-trained crowns, one tall mother tree and its saplings
    for i,(x,z,y,h,r,c) in enumerate([(0,-.859,17.898,8.362,2.4,0),(-2.146,1.533,17.238,5.663,1.633,1),(1.91,2.87,17.089,4.9,1.81,2),(-1.627,-3.532,16.97,5.26,1.59,2),(1.6,-4.16,16.98,3.685,1.425,1),(.296,5.211,16.453,3.68,1.68,0),(-.426,3.585,16.987,4.485,1.578,0),(2.528,.125,17.162,4.772,1.314,0),(-2.069,-1.016,17.286,3.8,1.39,2)]):
        if s.lo and i>5:continue
        bark='553737';P=[(x,y-.44,z,.33*r),(x-.228,y+h*.451,z+.251,.211*r),(x+.232,y+h*.749,z+.556,.141*r),(x+.055,y+h,z+1.01,.051*r)]
        a.tube(BODY,bark,P,4 if s.lo else 7,'bark',flat=.82)
        palette=[['1a6556','398351','9bbd54'],['b4402d','f37532','ffc04d'],['295660','1d9382','85c886']][c]
        for k in range(1 if s.lo else (6 if not i else 3)):
            f=2.4*k;bx=x+sin(f)*r*1.046;bz=z+1.02+(cos(f)*r if k else 0);by=y+h-(.14+.085*(k%3))*h*bool(k)
            rr=r*(1-.075*k)
            if k:a.tube(BODY,bark,[P[1],(bx,by-.742,bz,.129*r),(bx,by,bz,.057*r)],5,'bark')
            a.tube(BODY,moss[0],[(bx,by+dy*rr,bz+db*rr,w*rr,1.12*w*rr) for dy,w,db in ([(-.41,.34,0),(.146,1.063,0),(.669,.43,.185)] if s.lo else [(-.475,.349,0),(-.11,.987,.017),(.262,1.061,.117),(.588,.726,.216),(.747,.288,.249)])],5,'mossrock','y',.693,pattern=lambda v,k:palette[min(v,2)])
    if s.lo:return
    for q in sides:
        for i in range(8):
            z=-5.36+1.536*i;x=q*(3.98-.041*z*z)
            a.orb(BODY,moss[(i%3)+1],(x,15.51+.42*cos(i*1.93),z),(1.16,1.54,1.59),5,'mossrock',m=2)
            f=i*2.57
            drop=2.328+2.618*(.5+.5*cos(f))
            edge=q*(4.693-.011*z*z)
            a.tube(BODY,moss[i%3],[(x,15.48,z,.342),(edge,14.487,z,.308),(edge+q*.04,14.316-drop*.52,z+.128,.201),(edge-q*.338,14.314-drop,z+.16,.039)],5,'mossrock')
            a.tuft(BODY,moss[3],(edge,14.321-drop*.52,z+.115),(.237*q,-.899,.698),.379)
        for i,p in enumerate(a.neckrows[1:]):
            for v in range(3):
                f=v*.64
                a.tuft(p[5],moss[(i+v)%3],(q*sin(f+.18)*p[3]*.95,p[1],p[2]-cos(f)*p[4]*.797),(.293*q,-4.36+.247*i,.526),.895,moss[3])
            a.tuft(p[5],ivory,(q*p[3]*.734,p[1],p[2]+.438*p[4]),(q*.794,1.508,1.679),.663,'c27838')
        for i in range(5):
            a.tuft(HEAD,'d6d6ab',(q*.436,24.56,-16.662+i*.706),(q*.416,-2.477-.638*sin(i),.923),.611)
        a.tuft(HEAD,moss[1],(q*.995,25.817,-14.442),(q*.873,.231,2.57),.811,moss[3])
        a.orb(HEAD,'fff37d',(q*1.579,24.977,-14.963),(.188,.173,.222),6,'paint',1.45)



def tideling(s):
    coral='ff6555'
    a=Wild(s,(1.124,.174,.215,.581,.608),(.109,-.361,.395,.987,.536,.054),curve((1.148,-.336),(1.694,-.809),.147,.102,-.148),(.127,.138,.391,.473,.131),[(0,1.193,.503,.046),(0,1.142,.699,.039),(0,1.252,.885,.077),(0,1.409,1.081,.005)],ear=(1.53,.26,1.25),eye=.259,iris='ff8242',sock=sea,belly=snow,hoof='374160',nose=sea)
    a.horn([(.045,1.738,-.755),(.088,1.842,-.746),(.233,1.895,-.692),(.277,2.058,-.653),(.362,2.173,-.732)],.046,coral,'ffdc97')
    for i,p in enumerate([(.128,1.855,-.732),(.278,2.029,-.672),(.212,1.899,-.707)]):
        x,y,z=p
        if not s.lo or i!=2:a.horn([p,(x-.02,y+.073,z-.099),(x+.01,y+.151,z-.134)],.031,coral,'ffbda2',5)
        if not s.lo:
            for q in sides:
                a.orb(HEAD,'ffa07a',(q*(x+.011),y+.148,z-.134),(.022,.025,.022),6,m=3)
                a.tuft(HEAD,'ef4848',(q*x,y,z),(q*.093,.121,.017),.026,'ffac65')
    for i,p in enumerate(a.neckrows[1:]):
        if s.lo and i%2:continue
        y,z,r=p[1:4];d=.254+.118*sin(i*.7)
        a.tube(p[5],sea,[(0,y,z,.041,.094),(0,y+.124,z+r*.99,.034,.146),(0,y+.153,z+d,.018,.108),(0,y+.266,z+d+.068,.006,.02)],3 if s.lo else 6,'paint',axis='z',colors=[sea,'227cad',mint,coral])
    if s.lo:return
    for q in sides:
        for i in range(7):
            z=.414-.124*i
            a.tuft(BODY,snow,(q*.148,1.151+.043*sin(i*2),z),(q*.049,-.104,.099),.036)
        a.tuft(HEAD,sea,(q*.079,1.634,-.97),(-q*.028,-.036,-.17),.029)
        a.tuft(T,coral,(0,1.203,.878),(q*.141,.088,.349),.074,'ffcb94')

def mirebuck(s):
    a=Wild(s,(1.179,.751,.628,1.316,1.438),(.439,-.763,.864,1.021,.54,.177),curve((1.253,-.641),(1.375,-1.548),.55,.371),(.453,.337,.621,1.091,.106),[(0,1.273,1.241,.169),(0,1.043,1.573,.103),(0,.737,1.663,.065),(0,.633,1.682,.016)],chin='ebdb85',nose='425536',ear=None,eye=0,heavy=.89,sock=pine,hoof='4c422a')
    a.horn([(.238,1.497,-1.364),(.411,1.752,-1.203),(.483,2.057,-1.223),(.676,2.296,-1.261),(.743,2.595,-1.168)],.106,'624032','a1c946')
    a.horn([(.476,2.052,-1.235),(.382,2.293,-1.388),(.416,2.462,-1.375)],.065,'735036','b1d754')
    for q in sides:
        a.orb(HEAD,high,(q*.291,1.644,-1.756),(.189,.219,.195),4 if s.lo else 9,m=2 if s.lo else 4)
        if s.lo:continue
        a.eye(HEAD,(q*.357,1.705,-1.902),.106,q,'ffcd42')
        a.tube(HEAD,dark,[(q*.41,1.326,-1.825,.024),(q*.5,1.247,-2.063,.022),(q*.372,1.236,-2.233,.035),(0,1.211,-2.267,.022)],6)
        for i in range(8):
            z=-1.04+.306*i;L=.417+.647*(.5+.5*sin(i*2.051))
            x=q*(.717-.112*z*z)
            a.tube(BODY,pine,[(x*.74,1.588,z,.168),(x,1.409,z,.141),(x*1.134,1.289-L*.422,z+.054,.117),(x*1.191,1.401-L,z+.186+.113*cos(i),.014)],5,'fur',colors=[pine,'427736','8da43d','d8db60'])
        for i in range(3):
            a.tuft(HEAD,'608432',(q*(.322+.057*i),1.413,-1.554-.154*i),(q*.112,-.524+.09*i,.143),.096,'ced757')
    for i in range(3 if s.lo else 9):
        f=i*2.4;x=.476*sin(f);y=1.807-.318*x*x;z=cos(f)*.815
        a.orb(BODY,'3e8547',(x,y,z),(.341,.084,.3),4 if s.lo else 7,m=2)
        if not s.lo and i%2==0:a.grove(BODY,(x,y+.044,z),.219,'ff8db2' if i else ivory)
    if not s.lo:
        a.orb(HEAD,'ffd472',(0,1.168,-1.991),(.491,.141,.263),9,sq=.74)

def prismback(s):
    a=Wild(s,(.676,.521,.389,1.038,1.13),(.349,-.583,.649,.536,.289,.109),curve((.693,-.533),(.622,-1.066),.279,.167),(.217,.208,.538,.383,.19),[(0,.73,.968,.18),(0,.583,1.312,.123),(0,.411,1.591,.07),(0,.313,1.804,.012)],mask=shade,chin='bb99ee',ear=None,heavy=1,iris=mint,nose='3a204c',hoof='443461')
    for i in range(4 if s.lo else 7):
        f=i/(3 if s.lo else 6);z=-.888+1.828*f;k=.64+.36*sin(pi*f)
        for h in range(1 if s.lo else 2):
            d=(.344 if s.lo else .185-.052*h)
            cc=['3a437c','6458b7','9576dc','bbadff']
            a.tube(BODY,mint,[(0,.556+y*k,z+dz,w*k,d*r) for y,w,dz,r in [(0,.633,0,.86),(.32,.742,.019,1),(.758,.524,.082,.942),(1.051,.121,.163,.63)]],5 if s.lo else 8,'paint','y',sq=.623,flat=1,pattern=lambda l,j:(cc[l+(j+i)%2] if h or s.lo else mint),e=.135 if h or s.lo else 1.21)
            if not s.lo and not h:
                for row in a.b.k['s'][-1:]:
                    row['p'][...,0]*=.912;row['p'][...,1]=.55+(row['p'][...,1]-.55)*.89
        if not s.lo:
            for q in sides:
                a.tuft(BODY,'81e4ff',(q*.538*k,.667,z),(q*.213*k,.302*k,.206),.094,'f2c7ff')
    if s.lo:return
    for q in sides:
        a.tuft(HEAD,'8580ec',(q*.164,.699,-1.293),(q*.189,.226,.253),.085,mint)
        for i in range(3):
            a.tuft(T,'724fa9',(q*.035,.614-.079*i,1.243+.153*i),(q*.092,.098,.221),.096,mint)

def petalhart(s):
    petal='ff86a0';bark='693540'
    a=Wild(s,(.907,.192,.234,.56,.64),(.102,-.354,.437,.757,.407,.057),curve((.974,-.31),(1.424,-.694),.169,.087,-.061),(.12,.133,.316,.519,.113),[(0,1.04,.543,.037),(0,1.095,.694,.093),(0,1.211,.757,.023)],mark=True,iris='87ffb4',ear=(1.258,.677,.75),belly=ivory,sock='ffe5c7',hoof=bark)
    p=[(.061,1.511,-.677),(.122,1.608,-.655),(.239,1.701,-.592),(.301,1.788,-.532),(.433,1.881,-.523)]
    a.horn(p,.034,bark,clay)
    for i,(x,y,z) in enumerate(p[1:]):
        if i<3 and (not s.lo or i==1):
            a.horn([(x,y,z),(x-.014,y+.091,z-.095),(x-.042,y+.148,z-.151)],.019,bark,'b36739',5)
        for q in sides:
            if s.lo and i==0:continue
            a.orb(HEAD,petal,(q*x,y,z),(.093,.072,.088),3 if s.lo else 6,m=2)
            if s.lo:continue
            if i<3:a.grove(HEAD,(q*(x-.042),y+.139,z-.147),.086,petal)
            a.tuft(HEAD,pine,(q*x,y,z),(q*.123,.068,-.042),.044,'c3d85b')
    if s.lo:return
    for q in sides:
        for i in range(8):
            z=-.448+.124*i;y=1.094+.031*cos(i*.9)
            a.tuft(BODY,['f3476d',petal,'ffcfc2'][i%3],(q*.047,y,z),(q*.176,-.108+.081*cos(i*3),.21),.098,'ffdfd2')
        for i in range(3):
            a.tuft(T,petal,(0,1.083,.632),(q*i*.055,.148-.048*i,.233),.081,ivory)
        for i in range(5):
            a.orb(BODY,ivory,(q*.185,.913+.046*cos(i*3),.34-.149*i),(.022,.029,.031),5,m=2)

def ironhorn(s):
    rust='b04427';slag='39293d'
    a=Wild(s,(1.427,.73,.775,1.499,1.522),(.464,-.911,.969,1.097,.602,.189),curve((1.525,-.777),(1.421,-1.778),.598,.39),(.452,.463,1.017,.823,.328),[(0,1.623,1.342,.139),(0,1.246,1.641,.085),(0,.752,1.728,.114),(0,.462,1.713,.032)],mask=shade,chin=slag,ear=(.478,.899,.71),sock=slag,heavy=1,nose=slag,hoof=slag)
    a.tube(HEAD,slag,[(0,1.318,-2.529,.273,.296),(0,1.615,-2.586,.272,.314),(0,1.852,-2.709,.193,.233),(0,2.024,-2.873,.09,.134),(0,2.112,-3.231,.016,.023)],5 if s.lo else 8,'basalt',sq=.559,colors=[slag,'673237','aa4730','eb9056','ffcb84'])
    a.horn([(0,1.681,-2.131),(0,1.93,-2.202),(0,2.271,-2.367)],.172,slag,'de8257',7,False)
    for i in range(3 if s.lo else 6):
        f=([.2,.55,.91][i] if s.lo else i/5);z=-1.25+2.282*f;k=.813+.24*sin(f*3.27+.476)
        h=2.24+.571*np.exp(-((f-.202)*5)**2)-.094*f
        a.tube(BODY,rust,[(0,1.309,z,.784*k,.172),(0,1.727,z,.881*k,.271),(0,h-.28,z+.076,.591*k,.276),(0,h,z+.23,.243*k,.127)],5 if s.lo else 9,'basalt','y',.58,pattern=lambda l,k:[slag,['7b3330','923529','b24527'][i%3],rust if k%3 else 'd36031'][l])
        if not s.lo:
            for q in sides:
                a.tuft(BODY,slag,(q*.635*k,1.738,z),(q*.335*k,-.644,.299),.277,rust)
                a.tuft(BODY,'dd6c3a',(q*.778*k,1.844,z-.174),(q*.103,-.412,.213),.079)
    if not s.lo:
        for q in sides:
            for i in range(3):
                a.tuft(HEAD,rust,(q*.29,1.707,-2.166+.153*i),(q*.25,.203,.306),.172,slag)
            a.tuft(HEAD,slag,(q*.324,1.534,-2.217),(q*.261,.116,.453),.164)

def duskmare(s):
    smoke='735eac'
    a=Wild(s,(1.207,.234,.305,.789,.959),(.138,-.487,.626,1.089,.61,.072),curve((1.236,-.48),(1.946,-1.055),.232,.122,.129),(.147,.169,.547,.613,.292),[(0,1.279,.821,.073),(0,1.199,1.143,.089),(0,.898,1.278,.067),(0,.496,1.548,.039),(0,.344,1.826,.012)],mask=shade,chin='746590',eye=0,iris=mint,ear=(.43,1.438,.01),sock='2c2443',hoof='af9edc',nose='18162f')
    for q in sides:
        a.orb(HEAD,mint,(q*.139,1.909,-1.252),(.026,.033,.055),4 if s.lo else 8,'paint',1.45,m=2 if s.lo else 3)
        if s.lo:continue
        for i in range(6):
            z=.391-.13*i
            a.tuft(BODY,'988bb6',(q*.203,1.332,z),(q*.031,-.239,.066),.037,'544172')
        a.tuft(HEAD,'aca7d4',(q*.125,1.934,-1.272),(q*.051,.083,.196),.031)
    for i,p in enumerate(a.neckrows[1:]):
        y,z=p[1:3]
        if s.lo and i%2:continue
        for q in ([1] if s.lo else sides):
            f=sin(i*2.375);x=q*(.227-.016*i)
            a.tube(p[5],smoke,[(0,y,z,.071,.093),(x*.739,y+.123,z+.143,.063,.094),(x,y+.077+.131*f,z+.369,.046,.094),(x*1.197,y+.058+.182*f,z+.637,.031,.057),(x*.729,y+.178+.164*f,z+.967+.174*f,.006)],3 if s.lo else 6,'fur','z',colors=['252041','433671',smoke,'7775bc','8efbee'],e=.146)
    if not s.lo:
        for v in range(7):
            p=a.neckrows[v]
            x=(-1)**v*.19
            y,z=p[1:3]
            a.tube(p[5],smoke,[(0,y,z,.041),(x,y+.042,z+.128,.048,.076),(x*1.329,y-.172,z+.273,.039,.064),(x*1.445,y-.211,z+.479,.033,.052),(x*1.601,y-.113,z+.588,.006)],6,'fur','z',colors=[dark,'372859','7f65c3','9f8eef',mint],e=.22)
        for i in range(6):
            x=.131*cos(i*2.4);f=sin(i*2.4)
            a.tube(T,smoke,[(0,1.29,.906,.055),(x,1.111,1.19,.077),(x*.89,.826+.139*f,1.434,.069,.123),(x*1.53,.594+.222*f,1.691,.055,.089),(x*.69,.62+.194*f,1.93+.221*f,.006)],6,'fur',colors=[dark,'332852',smoke,'4a468a',mint],e=.121)

def sunstrider(s):
    sun='ffbb23'
    a=Wild(s,(1.489,.244,.319,.702,.856),(.141,-.425,.521,1.306,.716,.069),curve((1.575,-.381),(2.899,-.936),.229,.116,-.074),(.159,.18,.444,.692,.087),[(0,1.538,.751,.037),(0,1.312,.914,.028),(0,.91,1.03,.064),(0,.729,1.089,.013)],chin=ivory,nose='69342f',ear=(1.271,.479,.648),sock='ffd481',hoof=dark,belly=ivory)
    for i,(r,d,cc) in enumerate([(.319,.061,('ffb62a' if s.lo else 'a23c25')),(.279,.078,sun),(.188,.087,'ff7422'),(.124,.094,'fff273')]):
        if i>0 and s.lo:break
        a.tube(HEAD,cc,[(x,3.079,-.831,r*f,r*f) for x,f in [(-d,.91),(0,1),(d,.91)]],9 if s.lo else 14,'paint','x',sq=1,flat=.91,e=.11*i)
    if s.lo:return
    for q in sides:
        for i,p in enumerate(a.neckrows[1:-1]):
            x,y,z,r,d,j=p
            a.tuft(j,clay,(0,y,z+.51*d),(q*.041,.127,.245),.089,sun)
        for i in range(7):
            f=i*.54+.17
            a.tuft(HEAD,'dd4a21',(q*.028,3.079+.241*sin(f),-.831+.241*cos(f)),(q*.049,.086*sin(f),.086*cos(f)),.031,sun)
    # Paint sunburst diamonds directly into the hide, following the skin weights.
    for d,n,m in [(a.hide,14,8),(a.throat,11,6)]:
        for u in range(m):
            for k in range(n):
                i=2*(u*n+k)
                if d is a.hide:
                    r=min(k,abs(7-k),14-k)
                    if r>2:continue
                    spot=(r==0 and u in (1,3,4,6)) or (r==1 and u in (2,4,5))
                else:
                    spot=(u+k//2)%3==1
                if spot:
                    d['c'][i:i+2-(u+k)%2,:,:3]=hexc(['ae3921','cd551c','7d2a25'][u%3])
    for q in sides:
        a.tuft(HEAD,ivory,(q*.126,2.825,-1.036),(q*.045,-.121,.097),.049)

def galecalf(s):
    a=Wild(s,(.953,.291,.357,.549,.644),(.153,-.314,.384,.708,.369,.074),curve((.995,-.326),(1.331,-.694),.214,.133,-.035),(.187,.174,.226,.549,.078),[(0,1.054,.493,.101),(0,1.131,.644,.105),(0,1.372,.849,.026)],chin=ivory,nose=None,ear=None,eye=.276,sock='ffcb77',iris='14e0df',hoof='343454')
    a.tube(HEAD,'ffd868',[(0,1.351,-.871,.112,.086),(0,1.313,-.991,.112,.093),(0,1.264,-1.091,.061,.055),(0,1.189,-1.102,.007)],5 if s.lo else 8,'leather',colors=['ffac31','ffd448','f08225',dark])
    for q in sides:
        a.tube(HEAD,sea,[(q*.047,1.432,-.659,.071,.061),(q*.111,1.564,-.581,.116,.081),(q*.182,1.743,-.388,.032,.034),(q*.211,1.799,-.221,.004)],4 if s.lo else 7,'feather',colors=[dark,sea,mint,ivory])
        if q>0:a.horn([(.149,1.411,-.637),(.269,1.443,-.466),(.321,1.281,-.398),(.321,1.17,-.48),(.286,1.186,-.58)],.078,'433758','ffa546')
        if s.lo:continue
        for i in range(5):
            for v in range(3):
                z=-.423+.163*i+.086*v;y=1.124-.122*v+.028*sin(i*2)
                a.tuft(BODY,[high,coat,shade][v],(q*(.204+.016*v),y,z),(q*.144,-.157,.295),.12,[ivory,'f4ae44',sea][v])
        for i in range(3):
            a.tuft(T,[sea,'277f8a',ivory][i],(0,1.058,.519),(q*.066*i,.369-.067*i,.419),.101,mint)
            a.tuft(HEAD,ivory,(q*.124,1.289,-.797+i*.054),(q*.094,-.156,.144),.067)
    if not s.lo:
        for i,p in enumerate(a.neckrows[1:5]):
            for q in sides:
                a.tuft(p[5],ivory,(q*.049,p[1],p[2]-p[4]*.702),(q*.127,-.356+.056*i,.023),.134,'ffc577')

def done(s): # as tools/people.py packs a figure
    for d in s.k['s']: d.setdefault('j',np.zeros(d['p'].shape[:2]+(4,)));d.setdefault('w',np.tile([1.,0,0,0],d['p'].shape[:2]+(1,)))
    al={'s':s.k['s']};top=max(d['p'][...,1].max() for d in al['s']);s.bake_ao(al,8 if s.lo else 22,.18*top,True);g={q:np.concatenate([d[q].reshape(-1,d[q].shape[-1]) for d in al['s']]).astype('f4') for q in('p','n','uv','u2','c','j','w')}
    c=g['c'][:,:3];z=c<1e-6;slot=(z[:,1]&z[:,2]&~z[:,0]).astype(float);col=np.where(slot[:,None]>0,c.max(1)[:,None],c);j,w=g['j'],g['w'];o=np.argsort(-w,1)[:,:2];r=np.arange(len(w));ja,jb=j[r,o[:,0]],j[r,o[:,1]];wa,wb=w[r,o[:,0]],w[r,o[:,1]];wa=wa/(wa+wb)
    al=np.round(np.hstack([g['p'],norm(g['n']),g['uv'],g['u2'],np.clip(col,0,1),g['c'][:,3:4],np.stack([ja,np.where(wa>.999,ja,jb),wa,slot],1)]),4).astype('f4');u,inv=np.unique(al,axis=0,return_inverse=True);return u,inv.reshape(-1).astype('i4')
def graze(s,u): # how far the neck must bend for the mouth to reach the grass
    P={n:np.array(s.piv[n][1:],float) for n in('neck','neck2','head')};h=u[(u[:,14]==IX['head'])&(u[:,16]>.99)];nose=h[np.argmin(h[:,2]),1:3].astype(float)
    R=lambda a:np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    best=(9e9,0)
    for a in np.linspace(0,1.25,126):
        q=nose
        for n,e in(('head',max(1.4*a-1.0,0.)),('neck2',-.4*a),('neck',-a)): q=R(e)@(q-P[n])+P[n]
        best=min(best,(q[0],a))
        if q[0]<.05*s.piv['head'][1]: break
    return [round(float(best[1]),3),round(max(0.,float(best[0]-.04*s.piv['head'][1])),3)] # how far, and how much the neck must stretch besides
ALL=[puff,moorback,fleet,frostelk,dunehump,cinderhog,lanternback,hillwalker,tideling,mirebuck,prismback,petalhart,ironhorn,duskmare,sunstrider,galecalf]
if __name__=='__main__':
    H=[];blob=bytearray()
    for k,f in enumerate(ALL):
        row=[]
        for lo in(False,True):
            s=Q(70+k,lo);f(s);u,i=done(s);piv=[[round(float(v),3) for v in s.piv.get(n,(0,s.piv['flu'][1],0))] for n in JN];H.append([f.__name__,len(u),len(i),len(blob),piv,round(float(u[:,1].max()),2),graze(s,u)]);blob.extend(u.tobytes());blob.extend(i.tobytes());row.append(len(i)//3)
        print(f'{f.__name__:12s} near {row[0]:6d} far {row[1]:5d} tris, {H[-1][5]} m, bends {H[-1][6]}')
    h=json.dumps(H).encode();h+=b' '*(-len(h)%4);open(GAME+'/models/beasts.bin','wb').write(struct.pack('<I',len(h))+h+bytes(blob));print('beasts.bin',len(blob)//1024,'KB')


