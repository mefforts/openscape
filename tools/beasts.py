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
def horn(s,P,r0,tint,layer='plaster',rings=0,n=7,both=True):
    P=np.array(P,float);m=len(P)
    for x in((-1,1) if both else (1,)):
        q=P*[x,1,1];t=np.linspace(0,1,m*3 if rings and not s.lo else m);pts=np.stack([np.interp(t,np.linspace(0,1,m),q[:,i]) for i in range(3)],1)
        s.T([(p,r0*(1-.92*u)*(1+(.16*(i%2) if rings and not s.lo else 0)),r0*(1-.92*u)*(1+(.16*(i%2) if rings and not s.lo else 0)),'head') for i,(p,u) in enumerate(zip(pts,t))],layer,tint,n)
def snout(s,nose,r,tint='3a2a28',gap=.35):
    with s.on('head'): s.rock(nose,(r*1.25,r*.8,r*.6),'leather',tint,1,0,3,0);[s.rock((nose[0]+x*r*gap*1.5,nose[1]+r*.1,nose[2]-r*.45),(r*.26,r*.2,r*.2),'leather','120c0c',1,0,2,0) for x in((-1,1) if not s.lo else ())]
def puff(s): # a round woolly thing with a dark face
    s.T([((0,.62,.52),.08,.10,'body'),((0,.63,.46),.26,.27,'body'),((0,.64,.26),.38,.37,'body'),((0,.66,0),.41,.39,'body'),((0,.66,-.24),.38,.37,'body'),((0,.68,-.44),.26,.27,'body'),((0,.70,-.52),.10,.12,'body')],'fur',A_(.95),14)
    if not s.lo:
        r=s.r
        with s.on('body'):
            for i in range(58):
                a=i*2.399;z=1-2*(i+.5)/58;q=np.sqrt(1-z*z);d=np.array((np.cos(a)*q,np.sin(a)*q,z))
                if d[1]<-.75: continue
                s.rock((d[0]*.37,.66+d[1]*.35,d[2]*.46),(.115,.105,.115),'fur',A_(.86+.14*r.random()),1,.16,int(i),0)
    s.neck([((0,.72,-.40),.17,.19),((0,.80,-.50),.14,.16),((0,.87,-.57),.11,.13),((0,.92,-.62),.10,.11)],'fur','4a3c3a',9)
    s.T([((0,.96,-.56),.05,.05,'head'),((0,.95,-.62),.10,.11,'head'),((0,.92,-.72),.092,.10,'head'),((0,.87,-.82),.068,.075,'head'),((0,.845,-.88),.045,.05,'head')],'fur','4a3c3a',10)
    with s.on('head'): [s.rock((x_,1.04+y_,-.60),(.075,.06,.07),'fur',A_(.98),1,.15,j,0) for j,(x_,y_) in enumerate(((0,.02),(-.06,0),(.06,0),(0,-.01)))]
    s.eye((.085,.945,-.74),.021);s.ears((.09,.97,-.60),(1,-.15,.15),.17,.05,'4a3c3a');snout(s,(0,.86,-.885),.034,'2a1e1e');horn(s,[(.06,1.02,-.58),(.13,1.05,-.52),(.18,.99,-.50),(.17,.91,-.55),(.14,.89,-.60)],.032,'d8c8a8',rings=1)
    s.legs(.17,-.26,.28,.46,.25,.07,.062,'241c1c',coat='4a3c3a',sock='3a2e2c',bend=.03,n=7);s.T([((0,.70,.50),.05,.05,'body'),((0,.64,.58),.07,.07,'tail'),((0,.55,.60),.03,.03,'tail')],'fur',A_(.95),7);s.piv['tail']=(0,.70,.50)
def moorback(s): # an ox the size of a cart, with a garden on its back
    c=A_(.62);d=A_(.42)
    s.T([((0,1.42,1.30),.14,.18,'body'),((0,1.40,1.16),.38,.44,'body'),((0,1.40,.80),.50,.56,'body'),((0,1.42,.30),.55,.62,'body'),((0,1.52,-.22),.56,.70,'body'),((0,1.62,-.68),.50,.70,'body'),((0,1.60,-1.02),.36,.52,'body'),((0,1.56,-1.18),.14,.24,'body')],'fur',c,16,sq=.95)
    s.neck([((0,1.60,-.90),.36,.50),((0,1.58,-1.16),.31,.42),((0,1.54,-1.36),.26,.33),((0,1.50,-1.50),.22,.26)],'fur',d,12)
    s.T([((0,1.60,-1.38),.12,.14,'head'),((0,1.58,-1.50),.24,.26,'head'),((0,1.48,-1.68),.22,.23,'head'),((0,1.34,-1.88),.17,.17,'head'),((0,1.25,-2.00),.15,.14,'head'),((0,1.22,-2.06),.08,.08,'head')],'fur',d,12,sq=.92)
    snout(s,(0,1.24,-2.06),.13,'5a4440');s.eye((.205,1.53,-1.70),.036);s.ears((.22,1.60,-1.50),(1,-.25,.25),.30,.085,d)
    horn(s,[(.16,1.72,-1.50),(.42,1.76,-1.46),(.66,1.70,-1.50),(.80,1.86,-1.62),(.78,2.10,-1.70)],.095,'e0d0b0',rings=1,n=8)
    for i in range(7 if s.lo else 22): # the fringe on its brow, its beard and its skirts
        a=i*2.4;s.tuft((np.cos(a)*.15,1.76-.02*(i%4),-1.52-.05*(i%3)),(np.cos(a)*.4,-1,-.35),.30,.05,'head',d*(.8+.5*s.r.random()))
    for i in range(10 if s.lo else 30): z=-1.0+2.0*(i//2)/(5 if s.lo else 15);x=(-1)**i;s.tuft((x*.46,1.18+.05*np.sin(i*3.),z),(x*.12,-1,.1),.42,.10,'body',c*(.75+.5*s.r.random()))
    for i in range(3 if s.lo else 6): s.tuft((.05*(i%3-1),1.24,-1.72+.05*i),(0,-1,.15),.36,.06,'head',d)
    with s.on('body'):
        for i in range(12 if s.lo else 30):
            a=s.r.random()*2-1;z=s.r.random()*1.9-.95;y=1.94+.30*np.clip((.2-z)/1.0,0,1)-.36*a*a-.10*max(z-.5,0);s.rock((a*.42,y,z),(.19,.085,.21),'mossrock',['8aa858','a8c068','6e9048'][i%3],1,.2,i,0)
        if not s.lo:
            for i in range(26): a=s.r.random()*1.5-.75;z=s.r.random()*1.7-.8;y=2.0+.24*np.clip((.2-z),0,1)-.3*a*a;s.cyl((a*.42,y-.05,z),(a*.45,y+.20,z),.010,.006,'mossrock','9ab868',4);s.rock((a*.45,y+.22,z),(.045,.03,.045),'fabric',['f6e0f0','f8e8a0','c8b0f0','ffffff'][i%4],1,.1,i,0)
    s.legs(.32,-.70,.86,1.18,.62,.16,.165,'3a302c',coat=c,sock=d,n=10);s.T([((0,1.62,1.26),.07,.07,'body'),((0,1.40,1.42),.05,.05,'tail'),((0,1.05,1.46),.045,.045,'tail'),((0,.84,1.47),.10,.10,'tail'),((0,.62,1.47),.02,.02,'tail')],'fur',d,7);s.piv['tail']=(0,1.62,1.28)
def fleet(s): # a runner of the open grass
    c=A_(.86);w='f0e4d0'
    s.T([((0,1.05,.62),.06,.08,'body'),((0,1.06,.54),.15,.18,'body'),((0,1.06,.30),.185,.215,'body'),((0,1.03,0),.175,.205,'body'),((0,1.02,-.28),.185,.245,'body'),((0,1.05,-.48),.14,.21,'body'),((0,1.08,-.58),.06,.10,'body')],'fur',c,14)
    s.T([((0,.90,.42),.10,.06,'body'),((0,.86,.05),.13,.07,'body'),((0,.83,-.28),.125,.08,'body')],'fur',w,8)
    s.neck([((0,1.12,-.40),.115,.17),((0,1.28,-.54),.085,.125),((0,1.44,-.64),.070,.095),((0,1.60,-.70),.066,.082)],'fur',c,10)
    s.T([((0,1.70,-.66),.04,.04,'head'),((0,1.69,-.72),.082,.088,'head'),((0,1.65,-.82),.074,.078,'head'),((0,1.59,-.94),.046,.052,'head'),((0,1.555,-1.02),.036,.036,'head')],'fur',c,10);snout(s,(0,1.555,-1.03),.028);s.eye((.072,1.675,-.80),.021);s.ears((.06,1.74,-.68),(.9,.7,.2),.20,.050,c)
    s.T([((-.05,1.735,-.76),.012,.012,'head'),((0,1.66,-.90),.022,.012,'head'),((0,1.60,-1.0),.012,.01,'head')],'fur',w,5)
    m=26;H_=[(.045+.05*np.cos(t*TAU*1.5)*(1-t*.6)+.09*t,1.76+.74*t,-.70+.05*np.sin(t*TAU*1.5)*(1-t*.6)+.16*t) for t in np.linspace(0,1,8 if s.lo else 16)];horn(s,H_,.027,'4a3c34','leather',rings=1,n=6)
    s.legs(.105,-.34,.42,.88,.48,.10,.068,'241c1a',coat=c,sock=w,bend=.09,n=8);s.T([((0,1.16,.58),.03,.03,'body'),((0,1.08,.70),.035,.03,'tail'),((0,.92,.74),.04,.035,'tail'),((0,.78,.75),.005,.005,'tail')],'fur',w,6);s.piv['tail']=(0,1.16,.60)
    for x in(-1,1): s.T([((x*.150,1.03,.34),.03,.05,'body'),((x*.176,.98,0),.02,.045,'body'),((x*.170,.95,-.30),.03,.05,'body')],'fur','4a2e22',6)
def frostelk(s):
    c=A_(.80);d=A_(.50);w='f4f0ea'
    s.T([((0,1.62,1.0),.10,.12,'body'),((0,1.62,.90),.25,.29,'body'),((0,1.60,.55),.30,.34,'body'),((0,1.57,.10),.29,.35,'body'),((0,1.58,-.35),.30,.42,'body'),((0,1.62,-.66),.22,.34,'body'),((0,1.64,-.80),.09,.16,'body')],'fur',c,14)
    s.neck([((0,1.70,-.56),.22,.33),((0,1.94,-.80),.19,.27),((0,2.20,-.98),.145,.19),((0,2.42,-1.08),.115,.135)],'fur',d,12)
    for i in range(14 if s.lo else 44): t=s.r.random();p=lp((0,1.62,-.80),(0,2.22,-1.10),t);a=(s.r.random()-.5)*2;s.tuft(p+[a*.17*(1.1-t*.4),0,.05*abs(a)],(a*.45,-1,-.30),.42-.12*t,.065,'neck' if t<.55 else 'neck2',w if i%3 else 'd8d4d0')
    s.T([((0,2.52,-1.02),.06,.06,'head'),((0,2.50,-1.12),.13,.14,'head'),((0,2.43,-1.28),.115,.12,'head'),((0,2.32,-1.48),.075,.085,'head'),((0,2.26,-1.60),.06,.062,'head')],'fur',c,11);snout(s,(0,2.26,-1.62),.05);s.eye((.112,2.46,-1.26),.030,'102030');s.ears((.10,2.56,-1.06),(1,.35,.2),.27,.07,c)
    beam=[(.07,2.60,-1.06),(.30,2.84,-.98),(.62,3.06,-.86),(.86,3.40,-.84),(.92,3.82,-.98)]
    for x in(-1,1):
        P=np.array(beam)*[x,1,1];s.T([(p,.052*(1-.75*i/4),.052*(1-.75*i/4),'head') for i,p in enumerate(P)],'marble','c8ecff',7,emit=.12)
        for k,(t,d_,L_) in enumerate(((.12,(.25*x,.35,-1),.42),(.38,(.2*x,.8,-.8),.48),(.60,(-.15*x,1,-.35),.60),(.80,(-.35*x,1,.1),.50),(.80,(.7*x,.8,.1),.36))):
            p=np.array([np.interp(t*4,range(5),P[:,j]) for j in range(3)]);v=norm(np.array(d_,float));s.T([(p,.034,.034,'head'),(p+v*L_*.5+[0,.03,0],.024,.024,'head'),(p+v*L_+[0,.10,0],.003,.003,'head')],'marble','d8f4ff',5,emit=.22)
    s.legs(.17,-.52,.70,1.34,.74,.16,.098,'2a2624',coat=c,sock=d,bend=.12,n=9);s.T([((0,1.76,.94),.05,.05,'body'),((0,1.70,1.08),.08,.07,'tail'),((0,1.52,1.12),.02,.02,'tail')],'fur',w,7);s.piv['tail']=(0,1.76,.96)
def dunehump(s): # a tall walker of the sands, soft feet, two humps, a fringe down its throat
    c=A_(.88);d=A_(.62)
    s.T([((0,1.86,1.02),.10,.12,'body'),((0,1.86,.90),.30,.34,'body'),((0,1.90,.55),.38,.42,'body'),((0,1.88,.05),.36,.42,'body'),((0,1.88,-.42),.38,.46,'body'),((0,1.84,-.78),.28,.36,'body'),((0,1.82,-.92),.10,.15,'body')],'fur',c,14)
    for z,h_ in((-.34,.62),(.48,.56)): s.T([((0,2.10,z),.27,.36,'body'),((0,2.32,z+.02),.24,.30,'body'),((0,2.32+h_*.42,z+.05),.15,.18,'body'),((.03,2.32+h_*.62,z+.09),.03,.04,'body')],'fur',c,11);[s.tuft((np.cos(a)*.07,2.32+h_*.55,z+.08+np.sin(a)*.09),(np.cos(a),.5,np.sin(a)),.17,.05,'body',d) for a in np.arange(3 if s.lo else 9)*.7]
    s.neck([((0,1.86,-.70),.22,.30),((0,1.74,-1.04),.16,.21),((0,1.86,-1.34),.125,.155),((0,2.16,-1.48),.105,.125),((0,2.42,-1.50),.10,.115)],'fur',c,11)
    for i in range(8 if s.lo else 24): t=i/(7 if s.lo else 23);p=lp((0,1.66,-1.0),(0,2.20,-1.58),t);s.tuft(p+[(-1)**i*.05,0,0],((-1)**i*.2,-1,-.15),.34,.055,'neck' if t<.5 else 'neck2',d)
    s.T([((0,2.54,-1.42),.06,.06,'head'),((0,2.54,-1.52),.13,.13,'head'),((0,2.50,-1.68),.12,.115,'head'),((0,2.42,-1.88),.09,.085,'head'),((0,2.37,-2.02),.085,.075,'head'),((0,2.35,-2.08),.04,.04,'head')],'fur',c,11);snout(s,(0,2.37,-2.08),.055,'6a5044');s.eye((.115,2.56,-1.68),.030);s.ears((.10,2.62,-1.48),(.8,.8,.3),.13,.045,c)
    s.legs(.20,-.60,.68,1.58,.86,.13,.118,'c8a888',hl='fur',coat=c,sock=c,bend=.10,n=9,fat=1.05);s.T([((0,2.02,.98),.05,.05,'body'),((0,1.78,1.10),.04,.04,'tail'),((0,1.44,1.13),.035,.035,'tail'),((0,1.26,1.13),.07,.07,'tail'),((0,1.08,1.13),.01,.01,'tail')],'fur',d,6);s.piv['tail']=(0,2.02,1.0)
    s.T([((0,1.88,.18),.375,.435,'body'),((0,1.88,-.10),.375,.435,'body')],'fabric','b8442e',14,cap=False);[s.T([((x*.36,1.50,z),.015,.03,'body'),((x*.37,1.36,z),.035,.035,'body'),((x*.37,1.22,z),.004,.004,'body')],'fabric','e8b84a',5) for x in(-1,1) for z in((.12,.0,-.08) if not s.lo else ())]
def cinderhog(s):
    c='5a5250';g='ff6a1c'
    s.T([((0,.86,.86),.10,.12,'body'),((0,.86,.74),.30,.32,'body'),((0,.88,.40),.40,.42,'body'),((0,.94,-.06),.45,.50,'body'),((0,1.0,-.46),.44,.52,'body'),((0,.98,-.76),.32,.40,'body'),((0,.94,-.90),.12,.18,'body')],'leather',c,14)
    s.neck([((0,.96,-.66),.32,.38),((0,.92,-.86),.28,.32),((0,.88,-1.0),.24,.27)],'leather',c,11)
    s.T([((0,.94,-.92),.12,.14,'head'),((0,.92,-1.02),.25,.26,'head'),((0,.82,-1.22),.20,.20,'head'),((0,.70,-1.42),.125,.125,'head'),((0,.66,-1.54),.11,.10,'head')],'leather',c,11);snout(s,(0,.66,-1.56),.092,'2c2220');s.eye((.19,.92,-1.20),.032,g);s.ears((.17,1.08,-1.0),(.8,.9,.1),.20,.07,'3a3432','c84a1c')
    horn(s,[(.10,.62,-1.46),(.20,.62,-1.54),(.25,.74,-1.60),(.22,.90,-1.58)],.040,'f0e0c0',n=6);horn(s,[(.15,.66,-1.34),(.27,.68,-1.38),(.32,.80,-1.42)],.032,'f0e0c0',n=6)
    with s.on('body'):
        for i in range(9 if s.lo else 17): # plates of basalt along the spine, light in the cracks between
            t=i/(8 if s.lo else 16);z=.74-1.5*t;y=1.20+.32*np.sin(np.pi*min(t*1.15,1.)*.62+.15)
            for x,k in((0,1.),(-.24,.78),(.24,.78)): s.rock((x,y-.10*(x!=0),z),(.16*k,.12*k,.085),'basalt','8a807c',1,.35,i*3+int(x*10),0)
            if not s.lo and i%2: s.box((0,y-.05,z+.045),(.62,.05,.025),'paint',g,emit=2.2)
        if not s.lo: [s.box((x*.43,.98+.10*np.sin(j*2.1),.42-.24*j),(.05,.22,.018),'paint',g,emit=1.8) for j in range(4) for x in(-1,1)]
    s.legs(.25,-.52,.52,.72,.38,.10,.125,'201a18',coat=c,sock='3a3230',bend=.05,n=9);s.T([((0,.98,.84),.03,.03,'body'),((0,.90,.98),.02,.02,'tail'),((0,.72,1.0),.018,.018,'tail'),((0,.60,1.0),.05,.05,'tail'),((0,.52,1.0),.01,.01,'tail')],'leather',c,5);s.piv['tail']=(0,.98,.86)
def lanternback(s): # slow and wide, under a shell that glows from within
    c='6a8078';g='7cf0d8'
    s.T([((0,.78,1.02),.12,.10,'body'),((0,.76,.88),.46,.26,'body'),((0,.76,.40),.66,.34,'body'),((0,.76,-.20),.66,.34,'body'),((0,.78,-.74),.44,.27,'body'),((0,.80,-.92),.14,.12,'body')],'leather',c,14)
    n=10 if s.lo else 18;s.T([((0,.86,0),.90,1.12,'body'),((0,.98,0),.92,1.14,'body'),((0,1.24,.02),.80,1.0,'body'),((0,1.52,.04),.56,.72,'body'),((0,1.68,.05),.28,.38,'body'),((0,1.74,.05),.05,.07,'body')],'mossrock','8a9a88',n)
    with s.on('body'):
        for i in range(7 if s.lo else 13): # the lights in the shell
            a=i*2.399;q=.25+.62*np.sqrt((i+.5)/13);x,z=np.cos(a)*q*.80,np.sin(a)*q*1.0;y=1.70-.72*q**2.4;s.rock((x,y,z),(.115,.08,.125),'paint',[g,'b0a0ff','a8ffe0'][i%3],1,.12,i,0,emit=1.5)
        for i,(x,z,h_,r_) in enumerate(((.10,.18,.70,.34),(-.34,-.22,.46,.24),(.42,-.34,.38,.20),(-.22,.56,.36,.19),(.36,.60,.28,.15))):
            y=1.62-.45*np.hypot(x,z*.8);s.loft([((x,y-.1,z),.055,.055),((x+.03,y+h_*.6,z),.04,.04),((x+.05,y+h_,z),.05,.05)],'plaster','d8e8dc',6);s.loft([((x+.05,y+h_-.05,z),r_,r_),((x+.05,y+h_+.02,z),r_*.94,r_*.94),((x+.05,y+h_+r_*.45,z),r_*.6,r_*.6),((x+.05,y+h_+r_*.62,z),.02,.02)],'fabric',['5a70e8','a060d8','3aa8b8'][i%3],6 if s.lo else 11,emit=.35)
    s.neck([((0,.80,-.78),.24,.20),((0,.84,-1.04),.19,.17),((0,.96,-1.26),.155,.145),((0,1.08,-1.40),.14,.135)],'leather',c,11)
    s.T([((0,1.16,-1.36),.08,.07,'head'),((0,1.14,-1.46),.17,.14,'head'),((0,1.10,-1.64),.17,.13,'head'),((0,1.04,-1.80),.12,.09,'head'),((0,1.02,-1.87),.04,.04,'head')],'leather',c,11,sq=.9);s.eye((.165,1.18,-1.58),.040,'203850')
    for x in(-1,1): s.T([((x*.07,1.26,-1.46),.018,.018,'head'),((x*.16,1.52,-1.56),.012,.012,'head'),((x*.22,1.62,-1.74),.012,.012,'head')],'leather',c,5);s.T([((x*.22,1.56,-1.76),.02,.02,'head'),((x*.22,1.61,-1.77),.06,.06,'head'),((x*.22,1.67,-1.77),.02,.02,'head')],'paint',g,7,emit=2.4)
    s.legs(.56,-.56,.56,.66,.36,.14,.19,'4a5a54',coat=c,sock=c,bend=.03,n=9);s.T([((0,.78,.94),.12,.10,'body'),((0,.66,1.22),.07,.06,'tail'),((0,.60,1.44),.01,.01,'tail')],'leather',c,7);s.piv['tail']=(0,.78,.98)
def hillwalker(s): # as tall as a church, and a wood has grown on it while it walked
    c='8a8478';m_='7c9a50'
    s.T([((0,13.4,7.6),1.0,1.1,'body'),((0,13.2,6.6),3.0,3.1,'body'),((0,13.4,3.6),4.2,4.3,'body'),((0,13.7,0),4.5,4.7,'body'),((0,13.8,-3.6),4.2,4.4,'body'),((0,13.6,-6.4),2.9,3.2,'body'),((0,13.5,-7.6),1.1,1.3,'body')],'leather',c,18)
    s.neck([((0,14.2,-5.6),2.4,2.8),((0,16.4,-8.4),1.75,2.1),((0,19.4,-10.6),1.35,1.6),((0,22.4,-12.0),1.10,1.3),((0,24.6,-13.0),1.0,1.1)],'leather',c,13)
    s.T([((0,25.6,-12.4),.5,.5,'head'),((0,25.4,-13.2),1.15,1.10,'head'),((0,24.9,-14.8),1.10,.95,'head'),((0,24.2,-16.6),.85,.70,'head'),((0,23.9,-17.6),.72,.55,'head'),((0,23.8,-18.0),.3,.25,'head')],'leather',c,12,sq=.9);snout(s,(0,24.0,-17.9),.42,'5a5048');s.eye((1.04,25.4,-14.7),.24,'e8b050')
    horn(s,[(.7,26.2,-13.2),(1.7,27.2,-12.4),(2.3,28.6,-12.8),(2.1,29.9,-13.9)],.34,'d8ccb0',rings=1,n=8)
    for i in range(6 if s.lo else 18): t=i/(5 if s.lo else 17);p=lp((0,16.0,-9.8),(0,23.2,-14.0),t);s.tuft(p+[(-1)**i*.5,-.4,0],((-1)**i*.15,-1,-.05),3.4-1.2*t,.42,'neck' if t<.5 else 'neck2',['7c9a50','98b060'][i%2],'mossrock')
    with s.on('body'):
        for i in range(16 if s.lo else 46):
            a=s.r.random()*2-1;z=s.r.random()*11-5.6;y=17.9-3.2*a*a-.055*(z)**2*.6;s.rock((a*3.5,y,z),(1.7,.75,1.8),'mossrock',[m_,'98b060','6a8844'][i%3],1,.22,i,0)
        for i in range(7 if s.lo else 13): # its wood
            a=np.sin(i*2.4)*2.2;z=-5.+10.4*((i*.618)%1.);y=17.8-.5*a*a*.6;h_=2.4+2.6*((i*.37)%1.);s.loft([((a,y-.6,z),.26,.26),((a+.1,y+h_*.6,z),.16,.16),((a+.15,y+h_,z),.07,.07)],'bark','b09878',6)
            for k in range(1 if s.lo else 3): s.rock((a+.15+(k-1)*.8*(k>0),y+h_+.3-(k>0)*.7,z+(k-1)*.5),(1.35-.25*k,1.05-.2*k,1.35-.25*k),'mossrock',['8cb050','b8c860','e8a8b8','d89048'][i%4],1,.28,i*5+k,0)
        for x in(-1,1): # vines and stones it has picked up
            for i in range(4 if s.lo else 11): z=-5.4+1.05*i*(2.6 if s.lo else 1.);L_=2.2+1.8*((i*.7)%1.);s.loft([((x*3.9,14.9,z),.16,.16),((x*4.45,13.6,z),.13,.13),((x*4.3,13.6-L_,z+.2),.05,.05)],'mossrock',['7c9a50','98b060'][i%2],5)
    s.legs(2.7,-4.9,5.0,11.6,6.2,1.0,1.35,'5a5448',coat=c,sock='7a7468',bend=.7,n=11);s.T([((0,14.6,7.0),.9,.9,'body'),((0,12.4,9.6),.6,.6,'tail'),((0,9.2,11.2),.4,.4,'tail'),((0,6.6,11.6),.08,.08,'tail')],'leather',c,8);s.piv['tail']=(0,14.4,7.3)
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
ALL=[puff,moorback,fleet,frostelk,dunehump,cinderhog,lanternback,hillwalker]
if __name__=='__main__':
    H=[];blob=bytearray()
    for k,f in enumerate(ALL):
        row=[]
        for lo in(False,True):
            s=Q(70+k,lo);f(s);u,i=done(s);piv=[[round(float(v),3) for v in s.piv.get(n,(0,s.piv['flu'][1],0))] for n in JN];H.append([f.__name__,len(u),len(i),len(blob),piv,round(float(u[:,1].max()),2),graze(s,u)]);blob.extend(u.tobytes());blob.extend(i.tobytes());row.append(len(i)//3)
        print(f'{f.__name__:12s} near {row[0]:6d} far {row[1]:5d} tris, {H[-1][5]} m, bends {H[-1][6]}')
    h=json.dumps(H).encode();h+=b' '*(-len(h)%4);open(GAME+'/models/beasts.bin','wb').write(struct.pack('<I',len(h))+h+bytes(blob));print('beasts.bin',len(blob)//1024,'KB')
