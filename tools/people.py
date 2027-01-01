"""Townsfolk. Every figure shares one set of thirteen joints and is posed on the graphics card (shaders/people.gdshader), so there are no
skeletons and no animation files. Output: game/models/people.bin, one near and one far mesh each. Cloth, hair and skin are left undyed: a tint
with one channel exactly nought marks what each person colours for themselves (see DYE)."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import json,struct,sys
JO=[('root',-1,(0,.98,0)),('chest',0,(0,1.12,0)),('head',1,(0,1.50,-.005)),('arm_l',1,(-.19,1.42,0)),('fore_l',3,(-.225,1.155,0)),('arm_r',1,(.19,1.42,0)),('fore_r',5,(.225,1.155,0)),('leg_l',0,(-.092,.94,0)),('shin_l',7,(-.098,.51,0)),('foot_l',8,(-.10,.085,.01)),('leg_r',0,(.092,.94,0)),('shin_r',10,(.098,.51,0)),('foot_r',11,(.10,.085,.01))]
IX={n:i for i,(n,_,_) in enumerate(JO)}
A_=lambda v=.8:np.array([v,0.,v]);B_=lambda v=.8:np.array([0.,v,v]);H_=lambda v=.8:np.array([v,v,0.]);S_=lambda v=.8:np.array([v,0.,0.]) # DYE: main cloth, second cloth, hair, skin
HEAD=[(1.500,.047,.050,.006),(1.538,.030,.030,-.048),(1.548,.046,.050,-.040),(1.566,.060,.070,-.028),(1.598,.073,.090,-.014),(1.640,.081,.101,-.006),(1.690,.086,.108,.0),(1.742,.085,.107,.004),(1.790,.073,.093,.008),(1.826,.048,.062,.010),(1.845,.010,.013,.010)]
class P(B):
    def __init__(s,seed,lo): super().__init__(seed);s.lo=lo
    def n(s,n): return max(4,int(n*.45+.5)) if s.lo else n
    def T(s,pts,layer,tint,n=8,sq=1.,**k):
        """pts: (pos, rx, rz, joint name or {joint: weight})"""
        if s.lo and len(pts)>4: pts=[pts[0],*pts[1:-1][::2],pts[-1]]
        W=[{IX[a]:v for a,v in (p[3].items() if isinstance(p[3],dict) else [(p[3],1.)])} for p in pts];s.loft([(p[0],p[1],p[2]) for p in pts],layer,tint,s.n(n),wts=W,sq=sq,**k)
    @contextlib.contextmanager
    def on(s,bone):
        n0={k:len(v) for k,v in s.k.items()};yield
        for k,v in s.k.items():
            for d in v[n0.get(k,0):]: d['j']=np.zeros(d['p'].shape[:2]+(4,));d['j'][...,0]=IX[bone];d['w']=np.tile([1.,0,0,0],d['p'].shape[:2]+(1,))
    def shell(s,F,layer,tint,wt=None,two=False,cen=None):
        """grid of points F[row][col], smooth, bound to the head unless wt(point) says otherwise"""
        F=np.array(F,float);m,n=F.shape[:2];du=np.gradient(F,axis=0);dv=np.gradient(F,axis=1);N=norm(np.cross(du,dv));c=F.reshape(-1,3).mean(0) if cen is None else np.array(cen);N*=np.where((N*(F-c)).sum(-1).mean()>0,1,-1);T=[];NN=[]
        for i in range(m-1):
            for k in range(n-1):
                for t in(((i,k),(i+1,k),(i+1,k+1)),((i,k),(i+1,k+1),(i,k+1))):
                    v=[F[q] for q in t];w=[N[q] for q in t]
                    if np.linalg.norm(np.cross(v[1]-v[0],v[2]-v[0]))<1e-9: continue
                    if np.cross(v[1]-v[0],v[2]-v[0])@sum(w)<0: v=v[::-1];w=w[::-1]
                    T.append(v);NN.append(w)
        T=np.array(T);NN=np.array(NN);j=np.zeros(T.shape[:2]+(4,));w4=np.zeros_like(j)
        if wt is None: j[...,0]=IX['head'];w4[...,0]=1
        else:
            for a in range(T.shape[0]):
                for e in range(3):
                    for q,(bn,x) in enumerate(list(wt(T[a,e]).items())[:2]): j[a,e,q]=IX[bn];w4[a,e,q]=x
        if callable(tint): t_=np.array([[tint(q) for q in t] for t in T]);tint=np.stack([t_,t_*0,t_*0],-1)
        s.tri(T,NN,None,layer,tint,J=j,W=w4)
        if two: s.tri(T[:,::-1]-NN[:,::-1]*.004,-NN[:,::-1],None,layer,np.asarray(hexc(tint))*.6,J=j[:,::-1],W=w4[:,::-1])
    def cloth(s,pts,layer,dye,fold,m=34,n=32,sq=1.,swap=False,hem=0.,seams=(),shade=20.,two=False):
        """a garment: the rings of T, made dense and given folds. fold(y,a) says in metres how far the cloth stands out at height y and angle a round it (0 = the front);
        what lies deep is darker. hem: how broad the turned-up edge at the last ring is; seams: angles"""
        C=np.array([p[0] for p in pts],float);R=np.array([(p[2],p[1]) if swap else (p[1],p[2]) for p in pts],float);s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];t=np.linspace(0,s0[-1],m);W=np.zeros((len(pts),len(JO)))
        for i,p in enumerate(pts):
            for b_,v in (p[3].items() if isinstance(p[3],dict) else [(p[3],1.)]): W[i,IX[b_]]=v
        I=lambda Q:np.stack([np.interp(t,s0,Q[:,k]) for k in range(Q.shape[1])],1)
        def soft(Q):
            for _ in range(2): Q[1:-1]=.25*Q[:-2]+.5*Q[1:-1]+.25*Q[2:]
            return Q
        c=soft(I(C));r=soft(I(R));w=I(W);D=norm(np.gradient(c,axis=0));Z=norm(np.array([0,0,1.])-D*D[:,2:3]);X=norm(np.cross(Z,D));a=np.linspace(0,2*np.pi,n+1);sa,ca=np.sin(a),-np.cos(a);sa,ca=np.sign(sa)*np.abs(sa)**sq,np.sign(ca)*np.abs(ca)**sq
        h=np.array([[fold(c[i,1],((q+np.pi)%(2*np.pi))-np.pi) for q in a] for i in range(m)]);lit=np.clip(1+shade*h,.62,1.14)
        for q in seams: g=np.exp(-(((a-q+np.pi)%(2*np.pi)-np.pi)/.07)**2);h=h-.0016*g;lit=lit*(1-.22*g)
        if hem: e=(s0[-1]-t)[:,None];h=h+.0028*(e<hem);lit=lit*(1-.30*np.exp(-((e-hem)/.006)**2))
        F=c[:,None]+(sa[None,:,None]*(r[:,:1]+h)[...,None])*X[:,None]+(ca[None,:,None]*(r[:,1:]+h)[...,None])*Z[:,None];s.sheet(F,layer,dye,lit,w,two)
    def sheet(s,F,layer,dye,lit,w,two=False,wrap=True):
        """points F[row][col] with a lightness each, rows bound by w[row][joint]"""
        m,n=F.shape[:2];du=np.gradient(F,axis=0);dv=np.gradient(F,axis=1)
        if wrap: dv[:,0]=dv[:,-1]=(F[:,1]-F[:,-2])*.5
        N=norm(np.cross(du,dv));o=F-F.mean(1,keepdims=True);N*=np.where((N*o).sum()>0,1,-1);o4=np.argsort(-w,axis=-1)[...,:4];w=np.broadcast_to(w[:,None],(m,n,w.shape[-1])) if w.ndim==2 else w;o4=np.argsort(-w,axis=-1)[...,:4];w4=np.take_along_axis(w,o4,-1);i,k=np.mgrid[0:m-1,0:n-1];i=i.ravel();k=k.ravel()
        q=np.concatenate([np.stack([i*n+k,(i+1)*n+k,(i+1)*n+k+1],1),np.stack([i*n+k,(i+1)*n+k+1,i*n+k+1],1)]);P_,N_=F.reshape(-1,3),N.reshape(-1,3);x=np.cross(P_[q[:,1]]-P_[q[:,0]],P_[q[:,2]]-P_[q[:,0]]);q=q[np.linalg.norm(x,axis=1)>1e-9];x=np.cross(P_[q[:,1]]-P_[q[:,0]],P_[q[:,2]]-P_[q[:,0]]);bad=(x*N_[q].sum(1)).sum(1)<0;q[bad]=q[bad][:,::-1]
        col=np.asarray(hexc(dye) if isinstance(dye,str) else dye)[None]*lit.reshape(-1,1);J_=o4.reshape(-1,4).astype(float);W_=w4.reshape(-1,4);s.tri(P_[q],N_[q],None,layer,col[q],J=J_[q],W=W_[q])
        if two: r=q[:,::-1];s.tri(P_[r]-N_[r]*.004,-N_[r],None,layer,col[r]*.55,J=J_[r],W=W_[r])
def rdg(t,p=.72): return abs(np.sin(np.pi*t))**p-.62 # cloth: round on top, sharp in the valley
def bell(y,c,w): return np.exp(-((y-c)/w)**2)
def f_arm(x,m=1.,lo=.95): # bunched in the crook of the elbow and above the cuff, pulled long from the shoulder. Few folds, and big ones
    def f(y,a):
        k=.50+.50*np.cos(a);return m*(.021*bell(y,1.160,.062)*k*rdg(y/.060+.35*np.sin(a*x+.6))+.013*bell(y,lo+.070,.045)*rdg(y/.050+.45*np.cos(a+1.1*x))+.013*bell(y,1.285,.075)*rdg(y*5.2+a*x*.62+.3))
    return f
def f_leg(x,k): # pulled from the crotch, creased behind the knee, stacked over the shoe or the boot
    def f(y,a):
        i_=.5-.5*np.sin(a)*x;bk=.5-.5*np.cos(a);h=.017*bell(y,.845,.075)*(.25+.75*i_)*rdg((y-.05*np.sin(a)*x)/.072+.5*np.cos(a))+.019*bell(y,.515,.062)*(.30+.70*bk)*rdg(y/.060+.35*np.cos(a+.7*x))+.009*bell(y,.68,.07)*rdg(y*4.6+a*.5*x+.4)
        if k=='tuck': return h+.016*bell(y,.405,.032)+.014*bell(y,.420,.050)*rdg(y/.052+.4*np.sin(a*x+.5))
        return h+.024*bell(y,.155,.070)*rdg(y/.066+.45*np.sin(a*x+1.))+.009*bell(y,.33,.08)*rdg(y*5+a*.6*x)
    return f
def f_body(W,belt,seed,open_): # drawn from the armpits across the chest and the back, and bloused over the belt
    mw=.55 if open_ else .24
    def f(y,a):
        sx=abs(np.sin(a));X=sx*W;dy=y-1.345;dx=W*.96-X;r=np.hypot(dx,dy);ps=np.arctan2(dx+.02,-dy+.001);mid=1-.95*np.exp(-(a/mw)**4);h=.017*np.exp(-(r/.125)**2)*rdg(ps*1.7+.15+.1*np.sin(seed))*np.clip(r/.03,0,1)
        h+=.015*bell(y,1.10,.050)*rdg(y/.062+.7*sx+.25*np.sin(a*2+seed))+.009*bell(y,1.20,.05)*rdg(y*5.5+a*1.1*(1 if a>0 else -1)+.3);return (h+(.013*bell(y,1.075,.028) if belt else 0))*mid
    return f
def skull(y,a,g=0.):
    """a point on the head at height y, angle a (0 = straight ahead), g proud of the skin"""
    q=np.array(HEAD);rx,rz,z=[np.interp(y,q[:,0],q[:,i]) for i in(1,2,3)];return np.array([np.sin(a)*(rx+g),y+(g*.8 if y>1.80 else 0),z-np.cos(a)*(rz+g)])
G_=lambda x,y,x0,y0,sx,sy: np.exp(-((x-x0)/sx)**2-((y-y0)/sy)**2)
def face(y,a,o):
    """a point on the front of the head: the skull, with a face carved into it. Planes and hollows are drawn a little stronger than life"""
    p=skull(y,a);x,f=p[0],np.clip(np.cos(a)*1.6,0,1);ax=abs(x);w=bool(o.get('lips'));jw=o.get('jaw',1.) if not w else .93;d=0.
    if y<1.63: p[0]*=1+(jw-1.03)*np.clip((1.63-y)/.05,0,1)
    d+=(.016 if not w else .012)*G_(x,y,0,1.553,.024*jw,.016)+(.006 if not w else .002)*G_(ax,y,.030,1.562,.020,.016)          # chin, jaw
    d+=(.0085 if not w else .0045)*G_(ax,y,.028,1.6985,.024,.0095)+.003*G_(x,y,0,1.735,.050,.024)                            # brow, forehead
    d-=.0170*G_(ax,y,.0355,1.669,.0215,.0165)                                                                              # the hollow the eye sits in
    k=np.clip((1.700-y)/.062,0,1);d+=(.004+.023*k**1.25)*np.exp(-(x/(.0070+.0055*k))**2)*np.clip((y-1.626)/.010,0,1)*np.clip((1.712-y)/.014,0,1)  # nose
    d+=.0085*G_(ax,y,.0125,1.6355,.0062,.0066)+(.0075 if not w else .0095)*G_(ax,y,.053,1.644,.020,.013)-.006*G_(ax,y,.050,1.602,.018,.018)     # nostrils, cheekbones, the hollow below
    m=o.get('smile',.004);yy=y-m*np.clip(ax/.024,0,1)**2
    d+=(.0058 if not w else .0078)*G_(x,yy,0,1.6035,.0180,.0046)+(.0068 if not w else .0088)*G_(x,yy,0,1.5895,.0150,.0058)-.0062*G_(x,yy,0,1.5970,.0240,.0020)-.0035*G_(x,y,0,1.5775,.018,.005) # mouth
    p[2]-=d*f;return p
def flesh(p): # how light the skin is, before anyone's own colour goes on
    x,y,z=p;ax=abs(x)
    if z>-.05: return .78
    return .80-.13*G_(ax,y,.035,1.671,.022,.013)+.05*G_(ax,y,.052,1.645,.018,.012)+.045*G_(x,y,0,1.645,.008,.02)-.15*G_(x,y,0,1.5968,.022,.0024)-.05*G_(x,y,0,1.596,.021,.012)-.20*G_(ax,y,.0075,1.6305,.0042,.0028)-.07*np.clip((1.552-y)/.02,0,1)
def head(b,o):
    b.T([((0,1.40,.012),.064,.062,'chest'),((0,1.455,.008),.052,.054,{'chest':.6,'head':.4}),((0,1.545,-.002),.049,.055,'head')],'skin',S_(.70),10,cap=False)
    w0=bool(o.get('lips'))
    if b.lo:
        b.T([((0,y,z),rx*o.get('jaw',1.) if y<1.60 else rx,rz,'head') for y,rx,rz,z in HEAD],'skin',S_(.80),16,sq=.95)
        with b.on('head'): [(b.box((x*.034,1.668,-.103),(.022,.011,.012),'paint','34261f'),b.box((x*.036,1.694,-.104),(.036,.008,.012),'fur',H_(.42))) for x in(-1,1)];b.box((0,1.597,-.0985),(.034,.006,.010),'skin',S_(.56) if not w0 else hexc(o['lips']));b.box((0,1.640,-.116),(.020,.040,.020),'skin',S_(.86))
        return
    w=bool(o.get('lips'));A=np.r_[np.linspace(-np.pi,-1.15,8)[:-1],np.linspace(-1.15,1.15,43),np.linspace(1.15,np.pi,8)[1:]];Y=np.r_[1.522,1.534,np.linspace(1.542,1.715,42),np.linspace(1.735,1.8449,7)]
    b.shell([[face(y,a,o) for a in A] for y in Y],'skin',flesh,cen=(0,1.68,0));b.T([((0,1.8445,.010),.011,.014,'head'),((0,1.8465,.010),.002,.003,'head')],'skin',S_(.8),8)
    if w: # lip colour, laid on the mouth itself
        L_=[[face(y+o.get('smile',.004)*min(abs(a)/.27,1)**2,a,o)+np.array([0,0,-.0007]) for a in np.linspace(-.25,.25,15)] for y in np.linspace(1.5845,1.6085,9)];c=(0,1.5965);keep=lambda q:abs(q[0])/.0255+(abs(q[1]-1.5965)/.0125)**1.4<1.0
        F=np.array(L_)
        for k in range(15): u=np.linspace(-1,1,9);h=.0118*np.sqrt(max(0,1-((k-7)/7.)**2))+.0006;yc=1.5965+o.get('smile',.004)*(abs(k-7)/7.)**2;a=(k-7)/7.*.255;F[:,k]=[face(yc+v*h,a,o)+np.array([0,0,-.0008]) for v in u]
        b.shell(F,'paint',o['lips'],cen=(0,1.5965,0))
    with b.on('head'):
        for x in(-1,1):
            c=np.array([x*.0355,1.6685,-.0745]);R=.0205 if not w else .0222
            b.rock(tuple(c),(R,R,R),'paint','e9e6df',2,0,.0,0,smooth=True)
            g=np.array([-x*.035,.0,-1.]);g/=np.linalg.norm(g);e=lambda q,h:tuple(c+g*(R+q)+np.array([0,h,0]))
            b.loft([(e(-.0032,-.0002),.0122,.0122),(e(.0004,-.0002),.0116,.0116),(e(.0010,-.0002),.0076,.0076)],'paint',o.get('eye','6a4626'),14,smooth=False);b.loft([(e(.0004,-.0002),.0122,.0122),(e(.0000,-.0002),.0131,.0131)],'paint','1a1210',14,cap=False)
            b.loft([(e(.0006,-.0002),.0064,.0064),(e(.0015,-.0002),.0059,.0059)],'paint','060505',10,smooth=False);b.rock(e(.0018,.0038)[0:1]+e(.0018,.0038)[1:],(.0029,.0032,.0012),'paint','ffffff',1,0,2,0,emit=.5)
            def lid(e0,e1,g_,n=12,m=5): # part of a slightly larger ball: elevations e0 at the back to e1 at the rim
                o_=[]
                for i in range(m):
                    row=[]
                    for t in np.linspace(-1.30,1.30,n):
                        rim=e1(t);el=e0+(rim-e0)*i/(m-1);ty=t*x;row.append(c+(R+g_)*np.array([np.sin(ty)*np.cos(el),np.sin(el),-np.cos(ty)*np.cos(el)]))
                    o_.append(row)
                return o_
            up=lambda t:.56-.20*(t-.10)**2*1.2+(.10*t if w else .03*t);dn=lambda t:-.52+.16*t*t
            U=lid(1.45,up,.0016);b.shell(U,'skin',lambda p:.70 if not w else .66,cen=tuple(c));b.shell(lid(-1.45,dn,.0012),'skin',lambda p:.74,cen=tuple(c))
            q=np.array(U[-1]);th=.0021 if w else .0015;b.loft([(p+np.array([0,.0002,-.0006]),th*k,th*k) for p,k in zip(q[1:-1],np.r_[.3,np.linspace(.8,1.25,len(q)-3)])] if x>0 else [(p+np.array([0,.0002,-.0006]),th*k,th*k) for p,k in zip(q[1:-1],np.r_[.3,np.linspace(.8,1.25,len(q)-3)])],'paint',o.get('lash','1c1210'),5)
            if w: p=q[-2];b.loft([(p,.0018,.0018),(p+np.array([x*.0060,.0034,.002]),.0002,.0002)],'paint','1c1210',5) # a flick at the corner
            t=o.get('brow',.0);H=.0074 if not w else .0048;B4=[face(y+t*(k<1.5)-.0,x*a,o)+np.array([0,0,-.0022]) for k,(a,y) in enumerate(((.13,1.6980),(.28,1.7035),(.47,1.7075),(.66,1.7030),(.82,1.6915)))]
            b.loft([(p,z*H,z*H*.8) for p,z in zip(B4,(.75,1.05,1.,.72,.12))],'fur',H_(.40),6)
            b.loft([((x*.0820,1.704,.002),.006,.010),((x*.0965,1.699,.012),.007,.020),((x*.0980,1.668,.012),.007,.019),((x*.0900,1.640,.004),.008,.011),((x*.0830,1.629,.000),.002,.003)],'skin',S_(.73),8) # ear
C0=np.array([0,1.715,.003]);RD=np.array([.088,.130,.110])
def on3(yaw,el,g): # a place on the scalp: yaw from straight ahead, elevation (past 90 is over the top and down the back), and how far proud
    a,e=np.radians(yaw),np.radians(el);d=np.array([np.sin(a)*np.cos(e),np.sin(e),-np.cos(a)*np.cos(e)]);return C0+d*RD+norm(d/RD)*g
def lock(b,Q,w,th,v,tip=.10,n=6,body=None,wt=None):
    """one thick lock of hair through the points Q, flat to the head"""
    Q=[np.array(q,float) for q in Q];P0=np.array([2*Q[0]-Q[1],*Q,2*Q[-1]-Q[-2]]);C=[]
    for i in range(1,len(P0)-2):
        for t in np.arange(3)/3: a,b_,c,d=P0[i-1:i+3];C.append(.5*(2*b_+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3))
    C.append(P0[-2]);m=len(C);pr=body or (.55,.95,1.,.92,.62,tip);k=np.interp(np.linspace(0,1,m),np.linspace(0,1,len(pr)),pr);R=[]
    for p,z in zip(C,k): nx=abs(norm((p-C0)/RD)[0])**1.5;R.append((p,z*(w*(1-nx)+th*nx),z*(th*(1-nx)+w*nx),'head' if wt is None else wt(p)))
    b.T(R,'fur',H_(v),n)
def hair(b,o):
    k=o.get('hair','short');hat=o.get('hat')
    if k=='none': return
    if hat in('coif','cowl','veil'): k='bun'
    m,n=(3,9) if b.lo else (8,30);g={'short':.010,'crop':.009,'bob':.018,'long':.016,'bun':.008,'pony':.008,'curl':.030}[k];lim={'short':(1.768,1.690,1.590),'crop':(1.772,1.692,1.590),'bob':(1.752,1.640,1.560),'long':(1.762,1.600,1.500),'bun':(1.766,1.672,1.590),'pony':(1.766,1.672,1.590),'curl':(1.765,1.640,1.580)}[k];F=[]
    if b.lo and k in('bob','long'): g+=.014;lim=(lim[0],1.560,1.545) if k=='bob' else (lim[0],1.500,1.380)
    for i in range(m): # what lies under the locks
        row=[];u=i/(m-1)
        for j in range(n):
            a=2*np.pi*j/(n-1);ca=np.cos(a);f=lim[0] if ca>.62 else lim[0]+(lim[1]-lim[0])*np.clip((.62-ca)/.42,0,1)**.7 if ca>.2 else lim[1]+(lim[2]-lim[1])*np.clip((.2-ca)/.9,0,1);y=1.868-(1.868-f)*u**1.25;gg=g*(1-.55*(u>.98));p=skull(min(max(y,1.600),1.8449),a,gg)
            if y>1.845: s_=np.sqrt(max(0,(1.868-y)/.024));p=np.array([np.sin(a)*(.010+.030*s_),1.845+g+.010*(1-s_),.010-np.cos(a)*(.013+.040*s_)])
            if y<1.60: d=1.60-y;p=skull(1.60,a,gg);p[1]=y;p[2]+=.02*(ca<.3)+d*.10;p[0]*=1-d*.35
            row.append(p)
        F.append(row)
    hw=lambda p:{'head':np.clip((p[1]-1.38)/.14,.35,1),'chest':1-np.clip((p[1]-1.38)/.14,.35,1)}
    b.shell(F,'fur',H_(.50),cen=(0,1.70,0),two=k in('bob','long') and not b.lo,wt=None if k!='long' else hw)
    if hat in('coif','cowl','veil'):
        if not b.lo:
            for x in(-1,1): lock(b,[on3(x*4,50,.006),on3(x*26,40,.012),on3(x*44,20,.013),on3(x*52,-8,.012),on3(x*54,-34,.010)],.022,.010,.58,tip=.2)
        return
    if b.lo:
        with b.on('head'):
            if k=='bun': b.rock((0,1.805,.118),(.058,.055,.052),'fur',H_(.62),1,.05,2,2,smooth=True)
            if k=='pony': b.loft([((0,1.775,.110),.02,.02),((0,1.76,.175),.048,.046),((0,1.62,.215),.040,.036),((0,1.50,.19),.004,.004)],'fur',H_(.58),4)
            if k=='short' and not hat: b.loft([((0,1.79,-.088),.050,.018),((0,1.850,-.080),.058,.026),((0,1.868,-.01),.052,.018)],'fur',H_(.60),5)
        if o.get('beard'):
            with b.on('head'): b.loft([((0,1.612,-.070),.058,.040),((0,1.56,-.068),.052,.046),((0,1.505,-.074),.012,.012)],'fur',H_(.50),6)
        return
    q=b.r;V=lambda i:.50+.16*((i*.618)%1);top=not hat
    under=lambda y,z,i,g1=.012: lock(b,[on3(y,24,g1),on3(y+(4 if y>0 else -4),6,g1+.006),on3(y+(8 if y>0 else -8),-12,g1+.004),on3(y+(10 if y>0 else -10),z,.002)],.021,.011,V(i))
    if k=='short':
        if top:
            for i,y in enumerate((-58,-40,-22,-5,12,29,46,62)): h=1.-abs(y-10)/95;lock(b,[on3(y,33,.000),on3(y+3,48,.024*h+.006),on3(y+7,68,.038*h+.004),on3(y+10,92,.026*h+.004),on3(y+12,114,.008)],.023,.017,V(i))
            for i,y in enumerate((150,180,210,125,235)): lock(b,[on3(y,82,.012),on3(y,56,.021),on3(y,28,.019),on3(y,2,.012),on3(y,-16,.002)],.030,.014,V(i+3))
        for i,y in enumerate((70,92,114,136,158,-70,-92,-114,-136,-158,180)): under(y,-26,i)
    if k=='crop' and top:
        for i,y in enumerate((-50,-30,-10,10,30,50)): lock(b,[on3(y,35,.002),on3(y,52,.016),on3(y,78,.018),on3(y,104,.012),on3(y,122,.004)],.022,.011,V(i),tip=.4)
    if k in('bob','long'):
        dn=1.545 if k=='bob' else 1.40
        for i,y in enumerate((52,74,96,118,140,162,180,-162,-140,-118,-96,-74,-52)):
            e=on3(y,-8,.026);z=dn+(.03 if abs(y)<60 else 0)-(.03 if k=='long' and abs(y)>120 else 0);out=np.array([np.sin(np.radians(y)),0,-np.cos(np.radians(y))]);mid=np.array([e[0],(e[1]+z)/2,e[2]])+out*(.010 if k=='bob' else .012);end=np.array([e[0],z,e[2]])-out*(.020 if k=='bob' else .004)
            lock(b,[on3(y,74 if top else 30,.010),on3(y,44 if top else 20,.024),on3(y,14,.030),e,mid,end],.030,.015,V(i),tip=.18,wt=hw if k=='long' else None)
        if top:
            for i,y in enumerate((-44,-26,-8,10,28,46)): lock(b,[on3(y*.7-8,74,.012),on3(y*.9-2,56,.026),on3(y+7,38,.022),on3(y+14,22+abs(y)*.10,.012)],.022,.012,V(i+2),tip=.2)
    if k in('bun','pony'):
        if top:
            for i,y in enumerate((-66,-48,-30,-12,6,24,42,62)): lock(b,[on3(y,33,.000),on3(y*.95,50,.014),on3(y*.85,76,.018),on3(y*.7,104,.015),on3(y*.4,132,.008)],.022,.012,V(i),tip=.5)
        for i,y in enumerate((74,98,122,146,-74,-98,-122,-146)): x_=np.sign(y);lock(b,[on3(y,-8+abs(y)*.02,.004),on3(y+x_*14,12,.012),on3(y+x_*34,28,.012),on3(180-x_*8,40,.008)],.022,.010,V(i),tip=.5)
        for x in(-1,1): lock(b,[on3(x*46,44,.004),on3(x*58,24,.016),on3(x*62,2,.016),on3(x*62,-22,.014)+[x*.004,0,-.004],on3(x*58,-38,.014)+[0,-.02,0]],.013,.008,.62,tip=.1)
        if k=='bun': b.r.random();[lock(b,[np.array([0,1.812,.122])+.058*np.array([np.cos(a)*np.cos(t)*1.05,np.sin(t),np.sin(a)*np.cos(t)*.8+.2]) for t in np.linspace(-1.1,1.3,4)],.026,.022,V(i)) for i,a in enumerate(np.linspace(-.4,3.6,6))]
        else:
            with b.on('head'): b.loft([((0,1.768,.100),.027,.027),((0,1.772,.126),.027,.027)],'paint','e85a4a',12)
            for i,(dx,l) in enumerate(((0,1.),(.026,.86),(-.026,.86),(.012,.72),(-.012,.72))): lock(b,[(dx*.4,1.772,.118),(dx*1.1,1.796-.010*(i>2),.165),(dx*1.7,1.735,.215+.012*(i>2)),(dx*1.6,1.66,.225),(dx*1.1,1.775-.27*l,.190)],.028,.024,V(i),tip=.08,body=(.5,.9,1.15,1.05,.7,.08))
    if k=='curl':
        with b.on('head'):
            for i in range(58): a=i*2.4;y=1.60+.262*((i*.618)%1);ca=np.cos(a);(ca<.40 or y>1.785) and b.rock(skull(min(y,1.84),a,.036+.012*((i*.37)%1)),(.034,.032,.034),'fur',H_(.44+.22*((i*.618)%1)),1,.06,2,1,smooth=True)
    if o.get('beard'):
        for i,a in enumerate(np.linspace(-1.35,1.35,11)):
            c=np.cos(a);p=skull(1.628,a,.004);p1=skull(1.592,a,.014);p2=np.array([p1[0]*.92,1.552+.012*(1-c),p1[2]*.98-.006*c]);p3=np.array([p1[0]*.62,1.520-.030*c**3+.03*(1-c),p1[2]*.92-.004]);lock(b,[p,p1,p2,p3],.017,.013,V(i)-.04,tip=.15)
        lock(b,[(-.045,1.6235,-.092),(-.030,1.6145,-.112),(-.010,1.6190,-.1235),(0,1.6200,-.1255)],.0085,.0075,.44,tip=.8,body=(.15,.8,1.,1.,.9,.8));lock(b,[(.045,1.6235,-.092),(.030,1.6145,-.112),(.010,1.6190,-.1235),(0,1.6200,-.1255)],.0085,.0075,.44,tip=.8,body=(.15,.8,1.,1.,.9,.8))
def hand(b,s,x,gl=None):
    t=S_(.80) if gl is None else gl;f='fore_'+s
    if b.lo: b.T([((x*.240,.925,0),.024,.030,f),((x*.244,.80,-.015),.020,.030,f)],'skin',t,6);return
    b.T([((x*.2385,.945,0),.0225,.0265,f),((x*.241,.905,-.003),.0205,.036,f),((x*.243,.866,-.007),.0185,.041,f),((x*.2435,.850,-.008),.013,.037,f)],'skin',t,9)
    for i in range(4): z=-.036+.0185*i;L_=[.058,.068,.064,.050][i];b.T([((x*.2435,.856,z),.0095,.0092,f),((x*.244,.856-L_*.5,z-.002),.0090,.0086,f),((x*.238,.856-L_,z-.004),.0055,.0055,f)],'skin',t,6)
    b.T([((x*.236,.905,-.034),.011,.011,f),((x*.231,.872,-.056),.0105,.0105,f),((x*.228,.842,-.062),.006,.006,f)],'skin',t,6)
def arms(b,o,W):
    t=o.get('sleeve','long');c=A_(.78);m=o.get('arm',1.)
    for s,x in(('l',-1),('r',1)):
        a,f='arm_'+s,'fore_'+s;R=[((x*(W-.085),1.415,0),.030,.052,'chest'),((x*(W-.052),1.411,0),.044,.063,{'chest':.8,a:.2}),((x*(W-.026),1.398,0),.046*m,.059*m,{'chest':.5,a:.5}),((x*(W-.008),1.380,0),.049*m,.060*m,{'chest':.3,a:.7}),((x*(W+.002),1.355,0),.051*m,.060*m,{'chest':.12,a:.88}),((x*(W+.009),1.320,0),.050*m,.057*m,a),((x*.222,1.20,0),.046*m,.050*m,{a:.75,f:.25}),((x*.227,1.12,-.001),.044*m,.048*m,{a:.25,f:.75}),((x*.233,1.02,-.002),.040*m,.043*m,f),((x*.238,.945,-.002),.034*m,.037*m,f)]
        if not b.lo and t!='none':
            C_=lambda q,l,mm=34,h_=.0,nn=28,tw=False: b.cloth(q,'fabric',c,f_arm(x,1.,l),mm,nn,swap=True,hem=h_,seams=(np.pi*.80*x,),two=tw)
            if t=='long': C_(R,.95,44);R=R[:3]
            elif t=='short': C_([*R[:6],((x*.217,1.262,0),.060*m,.064*m,a),((x*.2175,1.240,0),.061*m,.065*m,a)],1.19,24,.020);R=[*R[:3],*[R[2]]*3]
            elif t=='wide': C_([*R[:5],((x*.222,1.24,.002),.052,.056,a),((x*.228,1.12,.002),.056,.062,{a:.25,f:.75}),((x*.236,.99,.010),.070,.084,f),((x*.240,.93,.016),.078,.098,f)],1.02,40,.016,28,True)
        if t=='long': b.T(R if b.lo else R[:2],'fabric',c,10);b.T([((x*.2355,.995,-.002),.0400*m,.0430*m,f),((x*.236,.988,-.002),.0450*m,.0480*m,f),((x*.2385,.944,-.002),.0450*m,.0480*m,f),((x*.2387,.936,-.002),.0400*m,.0430*m,f)],'fabric',o.get('cuff',A_(.50)),10)
        elif t=='short':
            if b.lo: b.T([*R[:6],((x*.216,1.262,0),.058*m,.062*m,a),((x*.217,1.250,0),.061*m,.065*m,a),((x*.217,1.244,0),.055*m,.059*m,a)],'fabric',c,10)
            b.T([((x*.215,1.28,0),.041*m,.044*m,a),((x*.222,1.20,0),.036*m,.040*m,{a:.75,f:.25}),((x*.227,1.12,-.001),.035*m,.039*m,{a:.25,f:.75}),((x*.233,1.02,-.002),.031,.034,f),((x*.238,.935,-.002),.023,.026,f)],'skin',S_(.80),10)
        elif t=='wide':
            if b.lo: b.T([*R[:5],((x*.228,1.12,.002),.054,.060,{a:.25,f:.75}),((x*.236,.99,.010),.068,.082,f),((x*.240,.93,.016),.076,.096,f)],'fabric',c,11,cap=False)
            b.T([((x*.232,1.05,0),.030,.033,f),((x*.2385,.935,0),.025,.028,f)],'fabric',o.get('cuff','e8e0cc'),8)
        hand(b,s,x,o.get('glove'))
        if o.get('pad') and not b.lo:
            with b.on(a): b.loft([((x*(W-.050),1.485,0),.020,.030),((x*(W-.010),1.480,0),.058,.074),((x*(W+.030),1.430,0),.060,.076),((x*(W+.040),1.395,0),.050,.066)],'brushed',o['pad'],10)
def legs(b,o):
    k=o.get('legs','trousers')
    if k=='none': # only shoes under a gown
        pass
    for s,x in(('l',-1),('r',1)):
        l,h,f='leg_'+s,'shin_'+s,'foot_'+s;w=o.get('leg',1.)
        if k in('trousers','wide','tuck'):
            e=dict(trousers=(.060,.066),wide=(.082,.090),tuck=(.058,.064))[k];lo=.075 if k!='tuck' else .34
            Q_=([((x*.052,.955,0),.088*w,.098*w,'root'),((x*.076,.885,.002),.086*w,.099*w,{'root':.45,l:.55}),((x*.092,.76,.002),.082*w,.092*w,l),((x*.097,.60,-.002),.066*w,.074*w,{l:.85,h:.15}),((x*.098,.51,-.004),.061*w,.069*w,{l:.5,h:.5}),((x*.099,.41,.004),.060*w,.070*w,h),((x*.100,.24 if lo<.2 else .38,.006),e[0]*.95,e[1],h),((x*.100,lo+.03,.004),e[0]*.90,e[1]*.95,{h:.8,f:.2} if lo<.2 else h),((x*.100,lo,.002),e[0]*.93,e[1]*1.0,{h:.6,f:.4} if lo<.2 else h)])
            if b.lo: b.T(Q_,'fabric',B_(.78),11)
            else: b.cloth(Q_,'fabric',B_(.78),f_leg(x,k),52,30,hem=.022 if lo<.2 else 0,seams=(x*np.pi/2,))
        else: b.T([((x*.085,.80,0),.066,.074,l),((x*.096,.60,-.002),.052,.058,{l:.85,h:.15}),((x*.098,.51,-.004),.046,.052,{l:.5,h:.5}),((x*.099,.38,.010),.045,.054,h),((x*.100,.22,.008),.032,.038,h),((x*.100,.10,.004),.026,.031,{h:.5,f:.5})],'skin' if o.get('bare') else 'fabric',S_(.80) if o.get('bare') else hexc(o.get('hose','2c2830')),10)
        c=o.get('shoe','3a2a20');bt=o.get('boot',0)
        if bt: b.T([((x*.099,.38,.006),.062,.072,h),((x*.099,.36,.006),.058,.068,h),((x*.100,.20,.008),.045,.054,h),((x*.100,.11,.006),.044,.052,{h:.5,f:.5}),((x*.100,.05,.010),.044,.056,f)],'leather',c,10)
        b.T([((x*.100,.095,.028),.036,.034,f),((x*.100,.072,.018),.043,.052,f),((x*.101,.052,-.045),.046,.045,f),((x*.103,.044,-.115),.046,.036,f),((x*.104,.036,-.165),.034,.026,f),((x*.104,.032,-.185),.010,.012,f)],'leather',c,10)
        with b.on(f): b.box((x*.102,.015,-.058),(.098,.030,.262),'paint',o.get('sole','2c2622'),.012 if not b.lo else 0)
def leg_mix(p,k=1.): x=np.clip(p[0]/.12,-1,1);u=np.clip((.94-p[1])/.42,0,1)*k;return {'leg_l' if x<0 else 'leg_r':u*(.5+.5*abs(x)),'root':1-u*(.5+.5*abs(x))}
def skirt(b,y0,y1,r0,r1,tint,layer='fabric',fold=.012,n=30,nf=9,zk=.86):
    m=4 if b.lo else 8;n=11 if b.lo else n;rr=lambda u:r0+(r1-r0)*u**.8+.016*min(u*4,1)-.008
    F=[[np.array([np.sin(a)*(rr(u)+fold*u*np.cos(a*nf)),y0+(y1-y0)*u,np.cos(a)*(rr(u)*zk+fold*u*np.cos(a*nf))]) for a in np.linspace(0,2*np.pi,n)] for u in np.linspace(0,1,m)]
    wt=SKW
    if b.lo: b.shell(F,layer,tint,wt=wt,two=True,cen=(0,(y0+y1)/2,0));return
    ph=b.r.random()*6;am=max(fold,.009)*3.5
    def surf(y,a,g=0.):
        u=(y-y0)/(y1-y0);q=a+.16*np.sin(2*a+ph)+.07*np.sin(5*a+ph*2);k=.62+.38*np.sin(3*a+ph);h=am*(.30*min(max(u,0)*6,1)+.70*max(u,0)**.8)*k*rdg(nf*q/(2*np.pi)+.10*np.sin(u*3+a*2),.66)+.007*bell(u,.08,.06)*rdg(nf*2*q/(2*np.pi));return np.array([np.sin(a)*(rr(u)+h+g),y+.010*u*np.sin(3*a+ph),np.cos(a)*(rr(u)*zk+h+g)]),h
    b.surf,b.cols=surf,nf*10+1;A=np.linspace(0,2*np.pi,b.cols);U=np.r_[np.linspace(0,1-.034/abs(y0-y1),22),1-.028/abs(y0-y1),1-.014/abs(y0-y1),1];F=np.zeros((len(U),b.cols,3));L=np.ones((len(U),b.cols));WW=np.zeros((len(U),b.cols,len(JO)))
    for i,u in enumerate(U):
        e=(1-u)*abs(y0-y1)
        for j,a in enumerate(A):
            p,h=surf(y0+(y1-y0)*u,a,.0035 if e<.030 else 0);F[i,j]=p;L[i,j]=np.clip(1+14*h,.50,1.16)*(1-.28*np.exp(-((e-.031)/.006)**2))
            for bn,x in SKW(p).items(): WW[i,j,IX[bn]]=x
    b.sheet(F,layer,tint,L,WW,two=True)
def SKW(p):
    if 1:
        x=np.clip(p[0]/.09,-1,1);u=np.clip((.93-p[1])/.30,0,1);kn=np.clip((.56-p[1])/.40,0,1)*.55;s='l' if x<0 else 'r';w=u*(.42+.40*abs(x));return {'root':1-w,'leg_'+s:w} if kn<.25 else {'leg_'+s:1-kn,'shin_'+s:kn}
def torso(b,o):
    W=o.get('W',.190);w=o.get('waist',.145);hp=o.get('hip',.165);d=o.get('deep',1.);y=o.get('hem',.93);c=A_(.80);L_=o.get('layer','fabric');bust=o.get('bust',0)
    R=[((0,1.492,.008),.056,.056,'chest'),((0,1.468,.008),.092,.076,'chest'),((0,1.448,.006),.128,.090,'chest'),((0,1.415,.002),W-.022,.106*d,'chest'),((0,1.35,-.004-bust*.3),W-.008,.119*d+bust*.5,'chest'),((0,1.28,-.004-bust*.5),W*.93,.120*d+bust,'chest'),((0,1.18,0),(w+W*.9)/2,.110*d,{'chest':.8,'root':.2}),((0,1.08,0),w,.104*d,{'chest':.45,'root':.55}),((0,.99,0),(w+hp)/2,.112*d,'root'),((0,max(y,.93),0),hp,.122*d,'root')]
    b.R=R
    if b.lo: b.T(R,L_,c,16,sq=.90)
    else: b.cloth(R,L_,c,f_body(W,bool(o.get('belt')),b.r.random()*6,bool(o.get('shirt'))),50,64,sq=.90,hem=.0 if y<.93 else .03,seams=(np.pi/2,-np.pi/2))
    if y<.93: skirt(b,.965,y,hp+.012,o.get('flare',.215)+.008,c,L_,o.get('fold',.008))
    if b.lo: # what still reads from across a street
        zq=lambda y_:-np.interp(y_,[q[0][1] for q in R[::-1]],[q[2]-q[0][2] for q in R[::-1]])-.012
        if o.get('shirt'):
            vb=o.get('vee',1.24)
            with b.on('chest'): b.poly([(-.052,1.462,zq(1.462)),(.052,1.462,zq(1.462)),(.040,1.40,zq(1.40)),(-.040,1.40,zq(1.40)),(0,vb,zq(vb))],[(0,1,2,3),(3,2,4)],'fabric',o['shirt'],orient=False);b.poly([(-.052,1.462,zq(1.462)),(.052,1.462,zq(1.462)),(.040,1.40,zq(1.40)),(-.040,1.40,zq(1.40)),(0,vb,zq(vb))],[(3,2,1,0),(4,2,3)],'fabric',o['shirt'],orient=False);o.get('tie') and b.box((0,1.35,zq(1.35)-.004),(.030,.20,.008),'fabric',o['tie'])
        if o.get('belt'): b.T([((0,1.030,0),(w+hp)/2+.016,.132*d,'root'),((0,.990,0),(w+hp)/2+.020,.138*d,'root')],'paint',o['belt'],14,cap=False,sq=.9)
        if 'pipe' in o.get('t',()):
            with b.on('chest'): b.box((0,1.336,zq(1.336)-.004),(W*1.5,.014,.008),'paint',o.get('glow') or 'ffb050',emit=1.1)
        if o.get('stripe'):
            for y_ in o['stripe'][1:]: b.T([((0,y_+.022,-.003),W+.004,.140*d,'chest'),((0,y_-.022,-.003),W+.002,.140*d,'chest')],'fabric',o['stripe'][0],14,cap=False,sq=.9)
        if any(k in o.get('x',()) for k in('pack','box')):
            with b.on('chest'): [b.box((x*.112,1.36,zq(1.36)-.004),(.036,.20,.012),'fabric','2a2c34') for x in(-1,1)]
        return W
    zf=lambda y_:-np.interp(y_,[q[0][1] for q in R[::-1]],[q[2]-q[0][2] for q in R[::-1]])-.006
    if o.get('shirt'): # open at the neck: what is worn beneath, and the lapels
        vb=o.get('vee',1.24);ys=(1.484,1.462,1.446,1.40,(1.4+vb)/2,vb);hw=(.040,.050,.050,.040,.022,.0005);V=[(x*h,y_,zf(y_)-.005) for y_,h in zip(ys,hw) for x in(-1,1)];Fv=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(5)]
        with b.on('chest'):
            b.poly(V,Fv,'fabric',o['shirt'],orient=False);b.poly(V,[t[::-1] for t in Fv],'fabric',o['shirt'],orient=False)
            for x in(-1,1): q=[(x*.054,1.490,zf(1.49)-.006),(x*.092,1.440,zf(1.44)*.84-.006),(x*.074,1.385,zf(1.385)-.010),(x*.058,1.365,zf(1.365)-.014),(x*.006,vb-.015,zf(vb)-.008),(x*.044,1.40,zf(1.40)-.013)];b.poly(q,[(0,1,2,3,5),(5,3,4)],L_,A_(.44),orient=False);b.poly(q,[(5,3,2,1,0),(4,3,5)],L_,A_(.44),orient=False)
            if o.get('tie'): b.loft([((0,1.470,zf(1.47)-.010),.016,.010),((0,1.445,zf(1.445)-.012),.011,.008),((0,1.33,zf(1.33)-.010),.018,.004),((0,vb+.01,zf(vb)-.008),.014,.004)],'fabric',o['tie'],6)
    if o.get('collar',False) is not False: b.T([((0,1.452,.004),.082,.076,'chest'),((0,1.505,.012),.072,.070,{'chest':.7,'head':.3}),((0,1.515,.012),.064,.062,{'chest':.7,'head':.3})],L_,o['collar'] if not isinstance(o['collar'],bool) else A_(.60),14,cap=False)
    if o.get('zip'):
        with b.on('chest'): b.loft([((0,y_,zf(y_)-.007),.0055,.005) for y_ in(1.44,1.36,1.28,1.18,1.13)],'brushed','b8bcc0',4)
        with b.on('root'): b.loft([((0,y_,zf(y_)-.007),.0055,.005) for y_ in(1.13,1.05,.99,.945)],'brushed','b8bcc0',4)
    if o.get('buttons'):
        for y_ in np.arange(o.get('vee',1.24)-.02,max(y,.80),-.085):
            with b.on('chest' if y_>1.12 else 'root'): b.rock((.004,y_,zf(max(y_,.93))-.004-(.93-min(y_,.93))*.20),(.0085,.0085,.005),'gold' if o['buttons']=='gold' else 'paint','c8a860' if o['buttons']=='gold' else '241c18',1,0,2,0)
    if o.get('belt'): b.T([((0,1.030,0),(w+hp)/2+.014,.130*d,'root'),((0,.990,0),(w+hp)/2+.018,.136*d,'root')],'paint',o['belt'],16,cap=False,sq=.9)
    if o.get('belt'):
        with b.on('root'): b.box((0,1.010,-.134*d),(.056,.052,.014),'gold','c8a860',.005)
    if o.get('stripe'):
        for y_ in o['stripe'][1:]: b.T([((0,y_+.022,zf(y_)*0-.003),np.interp(y_,[1.08,1.28,1.36],[w,W*.93,W-.006])+.003,-zf(y_)+.003,'chest'),((0,y_-.022,-.003),np.interp(y_,[1.08,1.28,1.36],[w,W*.93,W-.006])+.003,-zf(y_)+.003,'chest')],'fabric',o['stripe'][0],16,cap=False,sq=.9)
    if o.get('pockets') :
        with b.on('root'): [b.box((x*.095,.985,-.100*d),(.070,.018,.018),L_,A_(.55),.004) for x in(-1,1)]
    return W
def trims(b,o):
    """the thick, readable pieces that tell you who someone is from across a square"""
    X=o.get('t',());lo=b.lo;W=o.get('W',.190);d=o.get('deep',1.);g=o.get('glow')
    if 'yoke' in X: b.T([((0,1.486,.008),.072,.066,'chest'),((0,1.468,.008),.100,.082,'chest'),((0,1.448,.006),.136,.097,'chest'),((0,1.415,.002),W-.013,.113*d,'chest'),((0,1.355,-.003),W+.002,.127*d,'chest'),((0,1.345,-.003),W-.004,.121*d,'chest')],'fabric',o.get('yoke',B_(.80)),16,sq=.9,cap=False)
    if 'pipe' in X and not lo: b.T([((0,1.342,-.004),W+.001,.126*d,'chest'),((0,1.330,-.004),W+.001,.126*d,'chest')],'paint',g or 'ffb050',16,sq=.9,cap=False,emit=1.1)
    if 'neck' in X: b.T([((0,1.448,.006),.098,.090,'chest'),((0,1.500,.014),.092,.088,{'chest':.7,'head':.3}),((0,1.532,.020),.086,.084,{'chest':.6,'head':.4}),((0,1.534,.020),.074,.072,{'chest':.6,'head':.4}),((0,1.47,.012),.070,.066,'chest')],o.get('layer','fabric'),o.get('ncol',A_(.58)),14,cap=False)
    if 'hood' in X: b.T([((-.105,1.470,-.055),.030,.030,'chest'),((-.118,1.480,.030),.042,.040,'chest'),((-.070,1.478,.105),.050,.050,'chest'),((0,1.470,.135),.056,.058,'chest'),((.070,1.478,.105),.050,.050,'chest'),((.118,1.480,.030),.042,.040,'chest'),((.105,1.470,-.055),.030,.030,'chest')],'fabric',A_(.66),8)
    if 'hem' in X: y=max(o.get('hem',.93),.90);b.T([((0,y+.060,0),o.get('hip',.165)+.004,.128*d,'root'),((0,y+.050,0),o.get('hip',.165)+.014,.138*d,'root'),((0,y+.004,0),o.get('hip',.165)+.014,.138*d,'root'),((0,y-.004,0),o.get('hip',.165)+.004,.128*d,'root')],'fabric',A_(.52),16,sq=.9,cap=False)
    for s,x in(('l',-1),('r',1)):
        if 'pads' in X:
            with b.on('arm_'+s):
                c=o['pad2'];b.loft([((x*(W-.062),1.496,0),.018,.040),((x*(W-.020),1.500,0),.070,.086),((x*(W+.028),1.452,0),.076,.092),((x*(W+.052),1.392,0),.066,.082),((x*(W+.050),1.384,0),.054,.070)],'brushed' if not isinstance(c,tuple) else c[1],c if not isinstance(c,tuple) else c[0],6 if lo else 12)
                if not lo: b.loft([((x*(W+.041),1.418+.0,z),.0075,.0075) for z in(-.075,-.04,0,.04,.075)] if 0 else [((x*(W+.058),1.398,.078*np.sin(a)),.0085,.0085) for a in np.linspace(-1.2,1.2,7)],'gold' if not g else 'paint','d8b060' if not g else g,5,emit=0. if not g else 1.2)
        if 'gaunt' in X:
            f='fore_'+s;c=o.get('gcol','4a3426');b.T([((x*.2385,.930,-.002),.034,.038,f),((x*.2370,.955,-.002),.046,.050,f),((x*.2320,1.050,-.002),.060,.066,f),((x*.2310,1.075,-.002),.063,.069,f),((x*.2310,1.078,-.002),.050,.056,f)],o.get('glay','paint'),c,10,sq=.9)
            if not lo:
                with b.on(f): b.box((x*.297,1.010,-.002),(.016,.080,.050),'gold' if not g else 'paint','c8a860' if not g else g,.005,emit=0. if not g else .9)
        if 'knees' in X:
            with b.on('shin_'+s): b.loft([((x*.099,.565,-.052),.030,.012),((x*.099,.545,-.074),.052,.020),((x*.099,.495,-.082),.056,.022),((x*.099,.445,-.070),.042,.016),((x*.099,.425,-.055),.020,.008)],o.get('glay','paint'),o.get('gcol','4a3426'),8,sq=.85)
        if 'pouch' in X and not lo:
            with b.on('root'):
                pc=np.asarray(hexc(o.get('pcol','5a3c28')))
                for cx,cz,w_,h_,t_,side in((x*(o.get('hip',.165)+.036),-.020,.046,.082,.074,1),(x*.108,-.140*d,.066,.072,.042,0)):
                    sx,sz=(t_/2,w_/2) if not side else (w_/2,t_/2);sx,sz=(w_/2,t_/2);b.loft([((cx,.945-h_*.02,cz),sx*.60,sz*.60),((cx,.952,cz),sx*.94,sz*.94),((cx,.975,cz),sx*1.08,sz*1.10),((cx,1.000,cz),sx,sz),((cx,1.018,cz),sx*.86,sz*.86)],'leather',pc*1.2,12,sq=.55)
                    b.loft([((cx,.984,cz),sx*1.20,sz*1.22),((cx,.992,cz),sx*1.24,sz*1.26),((cx,1.014,cz),sx*1.14,sz*1.14),((cx,1.024,cz),sx*.90,sz*.90)],'leather',pc*1.9,12,sq=.55);q=np.array([x*1.,0,0]) if side else np.array([0,0,-1.]);p=np.array([cx,.992,cz])+q*((sx if side else sz)*1.27);b.rock(tuple(p),(.0085,.0085,.0085),'gold','d0a860',1,0,2,0,smooth=True)
    if 'goggles' in X and not lo:
        with b.on('head'):
            b.loft([((np.sin(a)*.118,1.776,.004-np.cos(a)*.142),.005,.013) for a in np.linspace(0,2*np.pi,25)],'fabric','20242c',5,cap=False)
            for x in(-1,1): c=np.array([x*.038,1.778,-.136]);b.loft([(c+[0,0,.010],.034,.030),(c+[0,0,-.010],.034,.030),(c+[0,0,-.014],.028,.024)],'paint','30343c',10);b.loft([(c+[0,0,-.0145],.026,.022),(c+[0,.001,-.018],.018,.015)],'paint',g or '6ad8ff',10,emit=.9)
    def prof(y,g=0.): # how broad and how deep the body is at a height
        R=b.R[::-1];ys=[q[0][1] for q in R];return np.interp(y,ys,[q[1] for q in R])+g,np.interp(y,ys,[q[2] for q in R])+g,np.interp(y,ys,[q[0][2] for q in R])
    sg=lambda v,p:np.sign(v)*abs(v)**p
    def wtb(p): c_=float(np.clip((p[1]-1.03)/.16,0,1));return {'chest':c_,'root':1-c_} if 0<c_<1 else ({'chest':1.} if c_>=1 else SKW(p))
    def wrap(ya,yb,a0,a1,g_,layer,dye,fo=.0,edge=None,rows=18,cols=40,flare_=0.): # a piece of clothing laid over the body from angle a0 to a1
        rows,cols=(4,11) if lo else (rows,cols);ys=np.linspace(ya,yb,rows);F=np.zeros((rows,cols,3));L=np.ones((rows,cols));WW=np.zeros((rows,cols,len(JO)));fb=f_body(W,False,2.,False)
        for i,y in enumerate(ys):
            rx,rz,z0=prof(max(y,.93),g_);k_=max(0,.98-y)*flare_;rx+=k_;rz+=k_
            for j,a in enumerate(np.linspace(a0,a1,cols)):
                h=fo*fb(y,((a+np.pi)%(2*np.pi))-np.pi)+(.012*rdg(a*2.2)*np.clip((1.0-y)*6,0,1) if fo else 0);F[i,j]=(sg(np.sin(a),.9)*(rx+h),y,z0-sg(np.cos(a),.9)*(rz+h));L[i,j]=np.clip(1+18*h,.62,1.14)
                for bn,v in wtb(F[i,j]).items(): WW[i,j,IX[bn]]=v
        b.sheet(F,layer,dye,L,WW,two=True,wrap=False)
        if edge and not lo:
            E=[F[:,0],F[:,-1],F[-1]] if a1-a0<6.2 else [F[-1],F[0]]
            for e in E: b.loft([(p,edge[2],edge[2]) for p in e],edge[0],edge[1],6,wts=[{IX[bn]:v for bn,v in wtb(p).items()} for p in e])
        return F
    if 'vest' in X: # worn open over the shirt, laced or buttoned across
        op=o.get('open',.30);F=wrap(1.440,o.get('vestto',.93),op,2*np.pi-op,.020,o.get('vestlay','leather'),o.get('vestc',B_(.80)),.8,('paint' if o.get('vestedge') else 'gold',o.get('vestedge','c8a050'),.0062),26,54,.35)
        if not lo and o.get('lace',1):
            for i in range(5):
                y=1.335-.048*i;rx,rz,z0=prof(y,.022);s_=np.sin(op)*rx;zz=z0-np.cos(op)*rz
                with b.on('chest' if y>1.11 else 'root'):
                    for x in(-1,1): b.loft([((x*s_,y,zz-.004),.0040,.0040),((0,y-.020,zz-.014),.0044,.0044),((-x*s_,y-.040,zz-.004),.0040,.0040)],'fabric','efe4c8',5)
    if 'plate' in X: # a breastplate with a ridge down the middle, a back to it, and skirts of steel
        c_,l_=o.get('platec','c4c8cc'),o.get('platel','brushed')
        for a0,a1,fr in((-1.38,1.38,1),(np.pi-1.38,np.pi+1.38,0)):
            n,m=(7,4) if lo else (31,15);ys=np.linspace(1.425,1.085,m);F=np.zeros((m,n,3));WW=np.zeros((m,n,len(JO)))
            for i,y in enumerate(ys):
                rx,rz,z0=prof(y,.022)
                for j,a in enumerate(np.linspace(a0,a1,n)):
                    c0=a if fr else a-np.pi;bul=.020*np.exp(-((y-1.30)/.085)**2)*np.cos(c0)+(.013*np.exp(-(c0/.13)**2) if fr else -.008*np.exp(-(c0/.14)**2));F[i,j]=(sg(np.sin(a),.9)*(rx+bul*.3),y-.030*abs(np.sin(c0))**3*(y>1.38)-.035*np.cos(c0)*((1.14-y)/.055 if y<1.14 else 0)*fr,z0-sg(np.cos(a),.9)*(rz+bul));WW[i,j,IX['chest']]=1
            b.sheet(F,l_,c_,np.ones((m,n)),WW,two=True,wrap=False)
            if not lo:
                with b.on('chest'):
                    for e in(F[0],F[-1],F[:,0],F[:,-1]): b.loft([(p,.0068,.0068) for p in e],'gold',o.get('edgec','d8b060'),6)
                    if fr: [b.rock(tuple(F[2,k_]+[0,0,-.004]),(.0085,.0085,.006),'gold','d8b060',1,0,2,0,smooth=True) for k_ in(6,24)]
        for i in range(0 if lo else 3): # the steel over the hips, in three plates
            y0_=1.000-.052*i;rx,rz,z0=prof(.95,.030+.014*i);F=np.array([[(np.sin(a)*(rx+.012*u),y0_-.064*u,z0-np.cos(a)*(rz+.012*u)) for a in np.linspace(-1.9,1.9,31)] for u in(0,.5,1)]);WW=np.zeros((3,31,len(JO)))
            for p_,w_ in zip(F.reshape(-1,3),WW.reshape(-1,len(JO))):
                for bn,v in SKW(p_).items(): w_[IX[bn]]=v
            b.sheet(F,l_,c_,np.array([[.72]*31,[1.]*31,[1.06]*31]),WW,two=True,wrap=False)
    if 'mantle' in X: # a short cape right round the shoulders
        n,m=(13,3) if lo else (91,13);yb=o.get('mantleto',1.235);F=np.zeros((m,n,3));L=np.ones((m,n));WW=np.zeros((m,n,len(JO)))
        for i in range(m):
            u=i/(m-1)
            for j,a in enumerate(np.linspace(0,2*np.pi,n)):
                h=(.020*u*rdg(a*13/(2*np.pi)+.12*np.sin(3*a)) if not lo else 0);e=u**.62;rx=.078+(W+.078-.078)*e+.030*u;rz=.072+(.142*d-.072)*e+.040*u;y=1.492-(1.492-yb)*(u**1.35)-(.030*np.sin(a)**2*u)-(.022*abs(np.sin(a*6.5))*(u>.99) if o.get('scallop') else 0);F[i,j]=(np.sin(a)*(rx+h),y,.006-np.cos(a)*(rz+h));L[i,j]=np.clip(1+18*h,.60,1.14);sx=np.clip((abs(np.sin(a))-.55)/.40,0,1)*u*.45;WW[i,j,IX['chest']]=1-sx;WW[i,j,IX['arm_r' if np.sin(a)>0 else 'arm_l']]=sx
        b.sheet(F,o.get('mantlelay','fabric'),o.get('mantlec',B_(.80)),L,WW,two=True)
        if not lo:
            with b.on('chest'): b.loft([(p,.0065,.0065) for p in F[-1][::2]] if 0 else [((0,1.478,-.086),.020,.020),((0,1.478,-.094),.019,.019),((0,1.478,-.098),.010,.010)],'gold','d8b060',12)
            for e,r_ in((F[-1],.0060),): b.loft([(p,r_,r_) for p in e],'gold' if o.get('mantlegold',1) else 'fabric','d8b060' if o.get('mantlegold',1) else A_(.5),5,wts=[{IX[JO[q][0]]:float(w_[q]) for q in np.nonzero(w_)[0]} for w_ in WW[-1]])
    # the wide world's own dress
    if 'fur' in X: # a pelt round the shoulders, in tufts
        r=b.r;b.T([((0,1.500,.010),.084,.080,'chest'),((0,1.490,.008),.122,.108,'chest'),((0,1.452,.004),W+.004,.136*d,'chest'),((0,1.405,.0),W+.052,.152*d,'chest'),((0,1.365,-.002),W+.056,.150*d,'chest'),((0,1.352,-.002),W+.020,.128*d,'chest')],'fur',o.get('pelt','8a7a68'),14,sq=.94,cap=False)
        for i in range(9 if lo else 26):
            a=2*np.pi*(i+.5*(i%2))/(9 if lo else 26);s_,c_=np.sin(a),np.cos(a);y0=1.405-.012*(i%3);p=np.array([s_*(W+.052),y0,-c_*.150*d]);q_=np.array([s_*(W+.074),y0-.075-.03*((i*.618)%1),-c_*.172*d]);b.loft([(p,.034,.022),(p*.5+q_*.5,.030,.020),(q_,.003,.003)],'fur',hexc(o.get('pelt','8a7a68'))*(.72+.5*((i*.618)%1)),5,wts=[{IX['chest']:1.}]*3)
    if 'cape' in X: # down the back to the calves
        n=5 if lo else 15;m=4 if lo else 9;yb=o.get('capeto',.34);F=[]
        for i in range(m):
            u=i/(m-1);y=1.470-(1.470-yb)*u;row=[]
            for a in np.linspace(-1.25,1.25,n): R_=(W-.02)*(1+.42*u)+.020*u*np.cos(a*7);row.append(np.array([np.sin(a)*R_*1.02,y+(.05*u*(abs(a)/1.25)**2),(.100*d+.10*u)*np.cos(a*.92)+.022+.018*u*np.cos(a*7)]))
            F.append(row)
        b.shell(F,'fabric',o.get('capec',B_(.78)),wt=lambda p:{'chest':1.} if p[1]>1.12 else {'chest':np.clip((p[1]-.7)/.42,0,1)*.7,'root':1-np.clip((p[1]-.7)/.42,0,1)*.7},two=True,cen=(0,.9,-.4))
        if not lo: b.T([((0,1.478,-.085),.094,.018,'chest'),((0,1.462,-.092),.094,.018,'chest')],'gold','c8a860',10)
    if 'cross' in X and not lo: # one side of the robe laid over the other
        zq=lambda y_:-(np.interp(y_,[1.02,1.18,1.28,1.35,1.415,1.448,1.47],[.108,.112,.122,.121,.110,.094,.080])*d+.010)
        with b.on('chest'):
            for x,k in((1,.0),(-1,.004)): Q=[(x*.074,1.478),(x*.052,1.42),(x*.012,1.33),(-x*.040,1.23),(-x*.088,1.14)];b.loft([((px,py,zq(py)-k),.026,.007) for px,py in Q],'fabric',o.get('crossc',B_(.95)),6)
    if 'obi' in X: # a broad sash, and its knot behind
        w=o.get('waist',.145);b.T([((0,1.165,0),w+.022,.120*d,{'chest':.6,'root':.4}),((0,1.155,0),w+.034,.132*d,{'chest':.6,'root':.4}),((0,1.030,0),w+.036,.134*d,'root'),((0,1.020,0),w+.024,.122*d,'root')],'fabric',B_(.92),14,sq=.92,cap=False);b.T([((0,1.102,0),w+.040,.138*d,'root'),((0,1.086,0),w+.040,.138*d,'root')],'gold','d8b060',14,sq=.92,cap=False)
        with b.on('root'): b.box((0,1.10,.150*d),(.21,.17,.070),'fabric',B_(.80),.03 if not lo else 0);lo or [b.box((x*.055,.93,.150*d),(.075,.26,.018),'fabric',B_(.70),.006) for x in(-1,1)]
    if 'bib' in X: # a leather apron, with tools in it
        if lo:
            with b.on('chest'): b.box((0,1.285,-.134*d),(.215,.24,.014),'leather',o.get('bibc','6a4630'),.004)
        else:
            bc=np.asarray(hexc(o.get('bibc','6a4630')));m_,n_=14,23;F=np.zeros((m_,n_,3));WW=np.zeros((m_,n_,len(JO)))
            for i_,y in enumerate(np.linspace(1.395,1.03,m_)):
                rx,rz,z0=prof(y,.020);aw=np.interp(y,[1.03,1.14,1.24,1.395],[1.0,.95,.62,.50])
                for j_,a in enumerate(np.linspace(-aw,aw,n_)):
                    F[i_,j_]=(sg(np.sin(a),.9)*rx,y,z0-sg(np.cos(a),.9)*rz)
                    for bn,v in wtb(F[i_,j_]).items(): WW[i_,j_,IX[bn]]=v
            b.sheet(F,'leather',bc,np.ones((m_,n_)),WW,two=True,wrap=False)
            for e in(F[0],F[:,0],F[:,-1]): b.loft([(p,.0055,.0055) for p in e],'leather',bc*1.9,5,wts=[{IX[bn]:v for bn,v in wtb(p).items()} for p in e])
            with b.on('chest'):
                for x in(-1,1):
                    q=F[0,-2 if x>0 else 1];b.loft([(q+[0,-.012,-.006],.014,.006),(q+[x*.004,.03,.012],.014,.006),(np.array([x*.098,1.462,-.050]),.014,.006),(np.array([x*.086,1.492,.010]),.014,.006)],'leather',bc*.7,6);b.rock(tuple(q+[0,-.006,-.012]),(.011,.011,.006),'gold','d8b060',1,0,2,0,smooth=True)
                rx,rz,z0=prof(1.26,.028);b.loft([((0,1.215,z0-rz),.050,.008),((0,1.225,z0-rz-.004),.056,.014),((0,1.285,z0-rz-.004),.056,.014),((0,1.292,z0-rz-.002),.050,.008)],'leather',bc*1.35,12,sq=.5)
        b.shell([[np.array([np.sin(a)*(.212+.050*u),(1.16 if lo else 1.05)-(.56 if lo else .45)*u,-np.cos(a)*(.158*d+.062*u)]) for a in np.linspace(-.95,.95,5 if lo else 11)] for u in np.linspace(0,1,3 if lo else 7)],'leather',o.get('bibc','6a4630'),wt=SKW,two=True,cen=(0,.8,.1))
        if not lo:
            with b.on('root'): b.cyl((.09,.86,-.186*d),(.09,1.02,-.176*d),.012,.012,'planks','a87848',6);b.box((.09,1.035,-.176*d),(.07,.035,.035),'brushed','9a9ea4',.006);b.cyl((-.08,.88,-.186*d),(-.08,1.03,-.176*d),.008,.008,'gold','d89858',6)
    if 'beads' in X and not lo:
        with b.on('chest'): [b.rock((np.sin(a)*(.112+.018*i),1.425-.035*i-.040*np.cos(a),-.080-(.052+.012*i)*np.cos(a)),(.013,.013,.013),'gold' if (k_+i)%3==0 else 'paint',['d8a840','e04a38','3aa8a0'][(k_+i)%3],1,0,2,0,smooth=True) for i in range(2) for k_,a in enumerate(np.linspace(-1.25,1.25,13))]
    def band(ya,yb,layer,tint,g_=.011,**k): # a border that follows the folds of the skirt
        y0,y1,r0,r1,fo=.965,o.get('hem',.93),o.get('hip',.165)+.012,o.get('flare',.215)+.008,o.get('fold',.008);n=11 if lo else 46;F=[]
        if not lo:
            q_=[[b.surf(yy,a,g_)[0] for a in np.linspace(0,2*np.pi,b.cols)] for yy in np.linspace(ya,yb,2 if abs(ya-yb)<.03 else 7)];F=q_
        for yy in np.linspace(ya,yb,3) if lo else (): u=(yy-y0)/(y1-y0);R_=r0+(r1-r0)*u**.8+.016*min(u*4,1)-.008+g_+(.006 if lo else 0);F.append([np.array([np.sin(a)*(R_+fo*u*np.cos(a*9)),yy,np.cos(a)*(R_*.86+fo*u*np.cos(a*9))]) for a in np.linspace(0,2*np.pi,n)])
        n0=len(b.k['s']);b.shell(F,layer,tint,wt=SKW,cen=(0,(ya+yb)/2,0))
        if k.get('emit'):
            for q in b.k['s'][n0:]: q['u2']=q['u2'].copy();q['u2'][...,1]=k['emit']
    h_=o.get('hem',.93)
    if 'glowseam' in X: band(h_+.050,h_+.026,'paint',g or '6affd8',emit=1.3)
    if 'band' in X: band(h_+.150,h_+.035,'fabric',o.get('bandc',B_(.86)));lo or [band(h_+q_+.012,h_+q_,'gold',"d8b060",.015) for q_ in(.150,.026)]
def extras(b,o):
    X=o.get('x',());lo=b.lo
    if 'scarf' in X: b.T([((0,1.455,-.004),.094,.090,'chest'),((0,1.490,-.004),.100,.098,{'chest':.6,'head':.4}),((0,1.525,-.004),.082,.084,{'chest':.4,'head':.6})],'fabric',B_(.9),14,cap=False);b.T([((.055,1.475,-.090),.030,.014,'chest'),((.062,1.36,-.130),.034,.012,'chest'),((.066,1.22,-.128),.034,.010,'chest'),((.066,1.205,-.127),.030,.006,'chest')],'fabric',B_(.82),8)
    if 'pack' in X:
        with b.on('chest'):
            b.box((0,1.285,.185),(.27,.36,.135),'fabric',B_(.85),.045 if not lo else 0)
            if not lo: b.box((0,1.215,.262),(.20,.15,.040),'fabric',B_(.62),.018);b.box((0,1.40,.258),(.18,.012,.02),'brushed','c0c4c8');[b.loft([((x*.085,1.470,.125),.020,.010),((x*.100,1.503,.02),.020,.010),((x*.108,1.455,-.100),.020,.010),((x*.115,1.36,-.136),.020,.010),((x*.138,1.24,-.122),.018,.009),((x*.172,1.19,-.03),.016,.009),((x*.150,1.17,.10),.012,.008)],'fabric',B_(.50),6) for x in(-1,1)]
    if 'box' in X: # a courier's insulated box
        with b.on('chest'): b.box((0,1.33,.265),(.42,.44,.30),'paint',A_(.92),.03 if not lo else 0);lo or (b.box((0,1.33,.418),(.30,.10,.008),'paint','f4f0e6',.003),b.box((0,1.555,.265),(.40,.02,.28),'paint','20242c',.01),[b.box((x*.150,1.33,.418),(.012,.40,.006),'paint','d8f0ff',emit=.8) for x in(-1,1)],[b.loft([((x*.10,1.485,.11),.022,.010),((x*.11,1.503,.0),.022,.010),((x*.115,1.44,-.105),.022,.010),((x*.118,1.35,-.136),.022,.010),((x*.145,1.23,-.115),.018,.010),((x*.178,1.18,.0),.016,.010),((x*.15,1.17,.10),.014,.010)],'fabric','20242c',6) for x in(-1,1)])
    if 'tote' in X:
        with b.on('root'): b.box((-.245,.80,.0),(.075,.27,.30),'fabric',B_(.95),.02 if not lo else 0)
        if not lo: b.T([((-.245,.93,-.10),.010,.006,'root'),((-.225,1.18,-.075),.012,.006,{'root':.4,'chest':.6}),((-.155,1.482,-.015),.016,.007,'chest'),((-.215,1.20,.075),.012,.006,{'root':.4,'chest':.6}),((-.245,.93,.10),.010,.006,'root')],'leather','6a4630',5)
    if 'case' in X:
        with b.on('fore_r'): b.box((.246,.655,-.008),(.095,.27,.38),'leather','5a3422',.018 if not lo else 0);lo or (b.loft([((.246,.79,-.075),.009,.009),((.246,.835,-.055),.010,.010),((.246,.835,.035),.010,.010),((.246,.79,.055),.009,.009)],'leather','2e1c12',6),[b.box((.246,.755,z),(.10,.03,.022),'gold','c8a860',.004) for z in(-.12,.10)])
    if 'basket' in X:
        with b.on('fore_l'):
            b.loft([((-.262,.60,-.03),.115,.15),((-.262,.68,-.03),.140,.18),((-.262,.74,-.03),.150,.19)],'thatch',hexc('c8985a')*1.3,b.n(12),cap=True)
            if not lo:
                b.loft([((-.262,.742,-.03+.185*np.cos(a)),.010,.010) if 0 else ((-.262+.146*np.cos(a),.742,-.03+.186*np.sin(a)),.012,.012) for a in np.linspace(0,2*np.pi,15)],'thatch',hexc('a87840')*1.3,5);b.loft([((-.262,.74+.11*np.sin(t),-.03-.17*np.cos(t)),.010,.010) for t in np.linspace(0,np.pi,9)],'thatch',hexc('a87840')*1.3,5)
                for i in range(11): a=i*2.4;q=.10*np.sqrt((i+.5)/11);b.rock((-.262+q*np.cos(a),.765,-.03+1.3*q*np.sin(a)),(.036,.034,.036),'paint',['c83a2c','e8a030','78a040'][i%3],1,.05,2,2,smooth=True)
    if 'spear' in X:
        with b.on('fore_r'): b.cyl((.243,.03,-.040),(.243,2.32,-.040),.0135,.0125,'planks',hexc('8a6440')*1.5,b.n(7));b.poly([(.243,2.62,-.04),(.243-.042,2.42,-.04),(.243+.042,2.42,-.04),(.243,2.43,-.052),(.243,2.43,-.028),(.243,2.30,-.04)],[(0,1,3),(0,3,2),(0,4,1),(0,2,4),(5,3,1),(5,2,3),(5,1,4),(5,4,2)],'brushed','d8dce0');lo or b.poly([(.243,2.30,-.052),(.243,2.02,-.052),(.243,2.06,-.27),(.243,2.16,-.20),(.243,2.26,-.27)],[(0,1,2,3,4),(4,3,2,1,0)],'fabric',A_(.9),orient=False)
    if 'shield' in X:
        with b.on('fore_l'):
            Q=[(-.19,1.24),(0,1.27),(.19,1.24),(.19,1.02),(.12,.84),(0,.74),(-.12,.84),(-.19,1.02)];V=[(-.285-.05*(1-(q/.19)**2),y_,q) for q,y_ in Q]+[(-.262-.05*(1-(q/.19)**2),y_,q) for q,y_ in Q];b.poly(V,[tuple(range(8)),tuple(range(8,16))[::-1],*[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]],'paint',A_(.9))
            if not lo: b.loft([(V[i%8],.011,.011) for i in range(9)],'brushed','b8bcc0',5);b.loft([((-.345,1.02+.075*np.sin(t),.075*np.cos(t)),.009,.009) for t in np.linspace(-1.1,4.2,12)],'gold','e0b860',5)
    if 'apron' in X:
        y0,r0=1.03,o.get('waist',.145)+.014;y1,r1=o['skirt'][0],o['skirt'][1];sk=lambda y_:r0+(r1-r0)*np.clip((y0-y_)/(y0-y1),0,1)**.8;F=[[np.array([np.sin(a)*(sk(y_)+.040),y_,-np.cos(a)*(sk(y_)*.86+.040)]) for a in np.linspace(-1.0,1.0,5 if lo else 13)] for y_ in(1.09,1.0,.90,.80,.70,.60,.50,.42)];b.shell(F,'fabric','efe8d8',wt=lambda p:SKW(p),two=True,cen=(0,.8,.1));lo or b.T([((0,1.105,0),.155,.116,'root'),((0,1.075,0),.160,.119,'root')],'fabric','efe8d8',14,cap=False)
    if 'sash' in X and not lo: b.T([((-.150,1.455,-.045),.028,.008,'chest'),((-.08,1.37,-.128),.030,.008,'chest'),((.03,1.24,-.134),.030,.008,'chest'),((.12,1.10,-.098),.030,.008,{'chest':.5,'root':.5}),((.165,1.0,-.02),.030,.008,'root')],'fabric',B_(.95),5)
    with b.on('head'):
        if 'phones' in X:
            b.loft([((x_,y_,.006),.010,.016) for x_,y_ in [(np.sin(t)*.106,1.685+np.cos(t)*.190) for t in np.linspace(-1.45,1.45,5 if lo else 11)]],'paint','20242c',6)
            for x in(-1,1):
                with b.at((x*.106,1.672,.006),(0,0,90)): b.lathe([(.040,-.018),(.044,-.004),(.044,.008),(.034,.018)],'paint','e8ecf0',b.n(14))
        if 'glasses' in X and not lo:
            for x in(-1,1): b.loft([((x*.0345+.024*np.cos(a),1.667+.0185*np.sin(a),-.1115+.006*abs(x*.0345+.024*np.cos(a))/.05),.0022,.0022) for a in np.linspace(0,2*np.pi,15)],'paint','1c1a1c',4);b.loft([((x*.058,1.672,-.104),.0022,.0026),((x*.084,1.676,-.050),.0022,.0026),((x*.092,1.676,.010),.0022,.0026)],'paint','1c1a1c',4)
            b.loft([((-.011,1.670,-.115),.002,.002),((0,1.673,-.117),.002,.002),((.011,1.670,-.115),.002,.002)],'paint','1c1a1c',4)
        h=o.get('hat')
        dome=lambda y0,g,hgt,layer,t,m=6,front=None: b.shell([[(lambda p:np.array([p[0],y0+(hgt)*np.sin(u*np.pi/2),p[2]]))(np.array([np.sin(a)*(.088+g)*np.cos(u*np.pi/2)**.75,0,.004-np.cos(a)*(.110+g)*np.cos(u*np.pi/2)**.75])) for a in np.linspace(0,2*np.pi,9 if lo else 25)] for u in np.linspace(0,1,3 if lo else m+1)],layer,t,cen=(0,y0,0))
        def brim(y0,r,dr,layer,t,up=0.,only=None):
            n=9 if lo else 25;a_=np.linspace(0,2*np.pi,n) if only is None else np.linspace(-only,only,n);b.shell([[np.array([np.sin(a)*(.088+r+dr*u),y0+up*u*u,.004-np.cos(a)*(.110+r+dr*u*(1. if only is None else 1.2))]) for a in a_] for u in(0,.5,1)],layer,t,two=True,cen=(0,y0-.5,0))
        if h=='beanie': dome(1.735,.026,.150,'fabric',B_(.85));b.loft([((np.sin(a)*.116,1.742,.004-np.cos(a)*.138),.007,.022) for a in np.linspace(0,2*np.pi,9 if lo else 21)],'fabric',B_(.62),6,cap=False)
        if h=='cap': dome(1.742,.022,.128,'fabric',B_(.85));brim(1.748,.018,.075,'fabric',B_(.55),-.012,1.0)
        if h=='fedora': dome(1.752,.020,.130,'fabric',B_(.80));brim(1.756,.016,.062,'fabric',B_(.70),.010);b.loft([((np.sin(a)*.112,1.772,.004-np.cos(a)*.134),.003,.014) for a in np.linspace(0,2*np.pi,9 if lo else 21)],'fabric','241c1c',4,cap=False)
        if h=='straw': dome(1.756,.022,.110,'thatch',hexc('e0b868')*1.4);brim(1.758,.018,.125,'thatch',hexc('d8ac5c')*1.4,-.030);b.loft([((np.sin(a)*.113,1.772,.004-np.cos(a)*.135),.003,.013) for a in np.linspace(0,2*np.pi,9 if lo else 21)],'fabric',A_(.8),4,cap=False)
        if h=='kettle': dome(1.735,.024,.155,'brushed','b4b8bc');brim(1.738,.022,.055,'brushed','9ca0a6',-.026);lo or b.loft([((0,1.735+.160*np.sin(t),.004-.140*np.cos(t)),.006,.010) for t in np.linspace(.0,np.pi,11)],'brushed','d0d4d8',5)
        if h=='tall': dome(1.750,.020,.02,'fabric',B_(.7));b.loft([((0,1.752,.004),.112,.134),((0,1.80,.010),.120,.142),((0,1.845,.022),.130,.150),((0,1.868,.028),.110,.126),((0,1.874,.030),.02,.02)],'fabric',B_(.62),b.n(16));b.loft([((.118,1.77,-.03),.010,.004),((.165,1.86,.04),.026,.004),((.170,1.95,.15),.004,.002)],'feather','e8e0d0',5)
        fr=lambda y0,g_,r0,c,n0=22: [b.rock((np.sin(a)*(.088+g_),y0+.006*np.sin(a*5),.004-np.cos(a)*(.110+g_)),(r0,r0*(.95+.2*((k_*.618)%1)),r0),'fur',hexc(c)*(.8+.35*((k_*.618)%1)),1,.10,2,k_%7) for k_,a in enumerate(np.linspace(0,2*np.pi,(8 if lo else n0)+1)[:-1])] # a thick rim of fur
        if h=='furhat': dome(1.752,.026,.140,'leather',A_(.62));fr(1.766,.022,.034,o.get('pelt','8a7a68'));[b.loft([((x*.110,1.755,.010),.022,.044),((x*.118,1.68,.010),.020,.040),((x*.112,1.615,.004),.010,.022)],'fur',hexc(o.get('pelt','8a7a68'))*1.1,6) for x in(-1,1)]
        if h=='spire': dome(1.752,.024,.07,'fabric',A_(.9));b.loft([((0,1.785,.004),.108,.128),((0,1.86,.010),.080,.094),((0,1.95,.014),.040,.046),((0,2.03,.016),.012,.012),((0,2.05,.016),.004,.004)],'fabric',A_(.86),6 if lo else 16);fr(1.772,.018,.028,o.get('pelt','4a3426'));b.rock((0,2.065,.016),(.020,.026,.020),'gold','e0b860',1,0,2,0,smooth=True);lo or [b.loft([((np.sin(a)*.107,1.80,.006-np.cos(a)*.127),.007,.004),((np.sin(a)*.040,1.952,.014-np.cos(a)*.046),.005,.004)],'gold','d8b060',4) for a in np.arange(6)*np.pi/3]
        if h=='turban':
            for i,(y_,r_,t_) in enumerate(((1.765,.024,.030),(1.800,.026,.034),(1.835,.012,.033))): b.loft([((np.sin(a)*(.088+r_),y_+.020*np.cos(a+i*2.1),.004-np.cos(a)*(.110+r_)),t_,t_*.92) for a in np.linspace(0,2*np.pi,9 if lo else 23)],'fabric',B_(.80+.1*(i%2)),5 if lo else 8,cap=False)
            dome(1.835,.004,.062,'fabric',B_(.92));lo or (b.box((0,1.805,-.166),(.034,.044,.012),'gold','e0b860',.006),b.rock((0,1.805,-.174),(.012,.016,.008),'paint',o.get('gem','3ad0c8'),1,0,2,0,emit=1.2));b.loft([((.05,1.80,.120),.030,.012),((.066,1.70,.150),.042,.010),((.072,1.56,.160),.046,.008),((.076,1.44,.150),.040,.004)],'fabric',B_(.74),6)
        if h=='wrap': # cloth over hair, nose and mouth; only the eyes are out
            dome(1.735,.030,.150,'fabric',B_(.86));b.loft([((np.sin(a)*.118,1.752+.012*np.cos(a*2),.004-np.cos(a)*.140),.012,.028) for a in np.linspace(0,2*np.pi,9 if lo else 23)],'fabric',B_(.68),6,cap=False)
            b.shell([[skull(y_,a,.016+.010*u)+np.array([0,0,-.026*np.exp(-(a/.35)**2)*(1-u)]) for a in np.linspace(-2.6,2.6,9 if lo else 29)] for u,y_ in zip((0,.33,.66,1.),(1.645,1.61,1.565,1.53))],'fabric',B_(.80),two=True,cen=(0,1.60,.02));lo or b.loft([((np.sin(a)*.112,1.772,.004-np.cos(a)*.150),.0045,.0045) for a in np.linspace(-1.3,1.3,13)],'gold','e0b860',5)
        if h=='sedge': n=9 if lo else 29;b.shell([[np.array([np.sin(a)*r_,1.905-.150*(r_/.30)**1.12,.004-np.cos(a)*r_*1.02]) for a in np.linspace(0,2*np.pi,n)] for r_ in((.004,.15,.30) if lo else (.004,.05,.10,.16,.22,.27,.30))],'thatch',hexc('d8b070')*1.35,two=True,cen=(0,1.6,0));b.loft([((np.sin(a)*.300,1.756,.004-np.cos(a)*.306),.008,.008) for a in np.linspace(0,2*np.pi,n)],'thatch',hexc('8a5a30')*1.3,4,cap=False);b.rock((0,1.912,.004),(.022,.018,.022),'fabric',A_(.8),1,0,2,0,smooth=True);lo or [b.loft([((x*.105,1.80,-.02),.004,.004),((x*.096,1.66,-.035),.004,.004),((x*.040,1.545,-.070),.004,.004)],'fabric','a83028',4) for x in(-1,1)]
        if h=='pins': [b.cyl((x*-.10,1.80+.03*x,.115),(x*.13,1.875-.02*x,.105),.0045,.0035,'gold','e8c060',5) for x in(-1,1)];b.rock((.105,1.800,.030),(.034,.034,.030),'paint','f08aa8',1,.12,2,2);lo or ([b.rock((.105+.030*np.cos(a),1.800+.030*np.sin(a),.018),(.020,.020,.010),'paint','ffc0d0',1,.05,2,1) for a in np.arange(5)*1.257],[b.loft([((.112+.010*k_,1.775,.030),.003,.003),((.116+.012*k_,1.70-.02*k_,.032),.005,.005)],'paint',['f08aa8','ffe0a0'][k_%2],4) for k_ in range(3)])
        if h=='mask': # beaten copper, with a furnace behind the eyes
            b.shell([[skull(y_,a,.015)+np.array([0,0,-.016*np.exp(-(a/.30)**2)*np.clip((1.70-y_)/.08,0,1)]) for a in np.linspace(-1.45,1.45,9 if lo else 25)] for y_ in np.linspace(1.545,1.790,4 if lo else 13)],'gold',o.get('maskc','c8743c'),two=True,cen=(0,1.67,.0));gl=o.get('glow') or 'ff9040'
            for x in(-1,1): b.box((x*.036,1.672,-.128),(.046,.013,.012),'paint',gl,.004 if not lo else 0,emit=1.6)
            if not lo:
                [b.box((x_,1.592,-.126+.10*abs(x_)),(.007,.042,.010),'paint','241612') for x_ in(-.030,-.015,0,.015,.030)];b.loft([((0,1.800,-.110),.012,.010),((0,1.74,-.126),.016,.010),((0,1.655,-.142),.012,.012)],'gold','e8a060',6);[b.rock((x*.092,1.735,-.070),(.013,.013,.013),'gold','e8c080',1,0,2,0,smooth=True) for x in(-1,1)];b.loft([((np.sin(a)*.110,1.735,.004-np.cos(a)*.130),.004,.014) for a in np.linspace(1.3,2*np.pi-1.3,13)],'leather','3a2418',5)
        if h=='toque': dome(1.745,.026,.150,'fabric',B_(.70));b.loft([((np.sin(a)*.114,1.756,.004-np.cos(a)*.137),.010,.020) for a in np.linspace(0,2*np.pi,9 if lo else 21)],'leather','5a3a24',5,cap=False);lo or [(lambda c:(b.loft([(c+[0,0,.012],.034,.034),(c+[0,0,-.008],.036,.036),(c+[0,0,-.012],.028,.028)],'gold','c8743c',10),b.loft([(c+[0,0,-.0125],.026,.026),(c+[0,0,-.016],.018,.018)],'paint','ffb050',10,emit=.9)))(np.array([x*.040,1.795,-.142])) for x in(-1,1)]
        if h=='mushroom': # grown, not sewn
            n=9 if lo else 27;cp=o.get('capcol','c8505a');b.shell([[np.array([np.sin(a)*r_,y_+.012*np.cos(a*3),.010-np.cos(a)*r_*1.03]) for a in np.linspace(0,2*np.pi,n)] for r_,y_ in((.004,1.990),(.080,1.975),(.160,1.920),(.215,1.840),(.232,1.785))],'paint',cp,cen=(0,1.75,0));b.shell([[np.array([np.sin(a)*r_,y_+.012*np.cos(a*3),.010-np.cos(a)*r_*1.03]) for a in np.linspace(0,2*np.pi,n)] for r_,y_ in((.232,1.785),(.170,1.800),(.100,1.785))],'paint','f0dcc0',cen=(0,2.2,0))
            for i in range(6 if lo else 15): a=i*2.4;r_=.205*np.sqrt((i+.7)/16);y_=np.interp(r_,[0,.08,.16,.215],[1.990,1.975,1.920,1.840])+.012*np.cos(a*3);s_=.014+.014*((i*.618)%1);b.rock((np.sin(a)*r_,y_,.010-np.cos(a)*r_*1.03),(s_,s_*.55,s_),'paint',o.get('glow') or '8affe0',1,0,2,0,smooth=True,emit=.9)
        if h=='bellflower': # a flower worn upside down
            n=11 if lo else 31;b.shell([[np.array([np.sin(a)*r_*(1+.10*k_*np.cos(a*5)),y_-.020*k_*np.cos(a*5),.010-np.cos(a)*r_*1.10*(1+.10*k_*np.cos(a*5))]) for a in np.linspace(0,2*np.pi,n)] for r_,y_,k_ in((.006,1.965,0),(.060,1.940,0),(.106,1.880,.1),(.124,1.810,.4),(.150,1.755,1.))],'paint',o.get('capcol','8a78d8'),two=True,cen=(0,1.75,0));b.loft([((0,1.955,.010),.014,.014),((.010,2.00,.020),.010,.010),((.040,2.04,.040),.006,.006)],'paint','5a9a5a',5);lo or [b.loft([((x*.02,1.99,.02),.003,.003),((x*.07,2.04,-.02),.003,.003),((x*.10,2.02,-.05),.003,.003)],'paint','5a9a5a',4) or b.rock((x*.10,2.012,-.05),(.012,.016,.012),'paint',o.get('glow') or '8affe0',1,0,2,0,smooth=True,emit=1.4) for x in(-1,1)]
        if h=='crownhat': # a tall felt crown hung with beads
            b.loft([((0,1.750,.004),.110,.132),((0,1.80,.006),.112,.134),((0,1.90,.012),.094,.110),((0,1.99,.018),.066,.076),((0,2.005,.018),.02,.02)],'fabric',A_(.86),8 if lo else 18);b.loft([((np.sin(a)*.113,1.772,.004-np.cos(a)*.135),.006,.020) for a in np.linspace(0,2*np.pi,9 if lo else 21)],'gold','e0b050',5,cap=False);b.rock((0,2.02,.018),(.022,.022,.022),'paint','e04a38',1,0,2,0,smooth=True)
            for x in(-1,1):
                for k_ in range(1 if lo else 3): a=x*(1.15+.22*k_);[b.rock((np.sin(a)*.116,1.735-.034*q_,.004-np.cos(a)*.138),(.0115 if not lo else .02,.016,.0115 if not lo else .02),'gold' if q_%2 else 'paint',['e04a38','e0b050','3aa8a0'][(q_+k_)%3],1,0,2,0,smooth=True) for q_ in range(2 if lo else 6-k_)]
        if h=='furhood': # up over the head, with a deep rim of fur round the face
            n=9 if lo else 23;m=4 if lo else 9;F=[]
            for i in range(m):
                u=i/(m-1);row=[]
                for a in np.linspace(.70,2*np.pi-.70,n):
                    y=1.905-.42*u;q=skull(min(max(y,1.62),1.8449),a,.040+.012*np.sin(u*3))
                    if y>1.845: s_=np.sqrt(max(0.,(1.905-y)/.060));q=np.array([np.sin(a)*(.010+.066*s_),y,.010-np.cos(a)*(.013+.086*s_)])
                    elif y<1.62: d_=1.62-y;q[1]=y;q[0]*=1+d_*1.6;q[2]=q[2]*(1+d_*1.2)+.02
                    row.append(q)
                F.append(row)
            b.shell(F,'leather',A_(.60),two=True,cen=(0,1.66,0));Q=[f_[0] for f_ in F[1:]][::-1]+[np.array([x_,1.893-.35*abs(x_),-.075-.02*(1-abs(x_)/.09)]) for x_ in((0,) if lo else (.075,.04,0,-.04,-.075))]+[f_[-1] for f_ in F[1:]]
            Q=[Q[0],*[q_ for a_,c_ in zip(Q,Q[1:]) for q_ in([(a_+c_)/2,c_] if not lo else [c_])]]
            for k_,p_ in enumerate(Q): b.rock(tuple(np.array(p_)+[0,0,-.012]),(.036,.044,.034),'fur',hexc(o.get('pelt','8a7a68'))*(.90+.2*((k_*.618)%1)),1,.16,2,k_%5)
        if h in('coif','cowl','veil'): # cloth over the head, framing the face
            n=9 if lo else 41;m=4 if lo else 20;F=[];t=dict(coif='e8e0cc',cowl=A_(.72),veil=B_(.92))[h];g=dict(coif=.026,cowl=.036,veil=.034)[h];yb=dict(coif=1.575,cowl=1.47,veil=1.42)[h]
            for i in range(m):
                u=i/(m-1);row=[]
                for s_a in np.linspace(-1,1,n):
                    dn_=np.clip((1.62-(1.862+g-(1.862+g-yb)*u))/max(1.62-yb,.01),0,1);op=.62+dict(cowl=-.30,veil=.42,coif=.10)[h]*dn_;a=np.pi+s_a*(np.pi-op);bk=max(0,-np.cos(a))
                    y=1.862+g-(1.862+g-yb)*u;q=skull(min(max(y,1.62),1.8449),a,g+.010*np.sin(u*3))
                    if y>1.845: s_=np.sqrt(max(0.,(1.862+g-y)/(.017+g)));q=np.array([np.sin(a)*(.010+.062*s_),y,.010-np.cos(a)*(.013+.080*s_)])
                    elif y<1.62: d=1.62-y;nk=dict(cowl=.30,veil=.16,coif=.20)[h]*np.sin(np.pi*min(dn_*1.25,1));fl_=dict(cowl=.55,veil=.34,coif=0.)[h]*max(0,dn_-.55)/.45;hh=0 if lo else .014*min(dn_*3,1)*rdg(a*(3.5 if h!='coif' else 5)+.2*np.sin(3*a));q[0]=q[0]*(1-nk+fl_)+np.sin(a)*hh;q[2]=q[2]*(1-nk*.6+fl_)+.012*min(dn_*4,1)-np.cos(a)*hh+.045*bk*(h!='coif')*dn_;q[1]=y-(.20*bk*dn_ if h=='veil' else .05*bk*dn_ if h=='cowl' else 0)
                    row.append(q)
                F.append(row)
            if lo: b.shell(F,'fabric',t,two=True,cen=(0,1.66,0))
            else:
                F=np.array(F);WW=np.zeros((m,n,len(JO)));c_=np.clip((1.56-F[...,1])/.10,0,.9)*(h!='coif');WW[...,IX['head']]=1-c_;WW[...,IX['chest']]=c_;L=np.ones((m,n));L=L*np.clip(1+5*(np.linalg.norm(F[...,[0,2]],axis=-1)-np.linalg.norm(F[...,[0,2]],axis=-1).mean(1,keepdims=True)),.72,1.1)
                with contextlib.nullcontext():
                    b.sheet(F,'fabric',t,L,WW,two=True,wrap=False)
            if not lo:
                n_={k_:len(v) for k_,v in b.k.items()};R_=np.concatenate([F[::-1,0],F[1:,-1]]);b.loft([(p+np.array([0,0,-.003]),.0095,.0095) for p in R_],'fabric',t if isinstance(t,np.ndarray) else 'f4ecd8',7,wts=[{IX['head']:1-float(np.clip((1.56-p[1])/.10,0,.9))*(h!='coif')+1e-4,IX['chest']:float(np.clip((1.56-p[1])/.10,0,.9))*(h!='coif')} for p in R_])
def person(name,seed,**o):
    out=[]
    for lo in(False,True):
        b=P(seed,lo);W=torso(b,o);arms(b,o,W);head(b,o);hair(b,o)
        if o.get('skirt'): y1,fl,t,fo=o['skirt'];skirt(b,1.03,y1,o.get('waist',.145)+.014,fl,B_(.82) if t=='B' else A_(.80) if t=='A' else hexc(t),fold=fo,nf=o.get('nf',9))
        legs(b,o);trims(b,o);extras(b,o);out.append(pack(b,lo,W,bool(o.get('lips'))))
    print(f'{name:10s} near {len(out[0][1])//3:6d}  far {len(out[1][1])//3:5d} tris');return name,out
def pack(b,lo,W0=.19,fem=False):
    for d in b.k['s']: # the head sits lower and broader than it was drawn
        h=((d['j']==IX['head'])*d['w']).sum(-1)[...,None];q=(d['p']-[0,1.5,0])*[1.10,1.,1.06]+[0,1.452,0];d['p']=d['p']*(1-h)+q*h
        # drawn as mannequins, worn as characters: broad hands and boots, forearms and shins that widen on the way down, a narrower middle
        W_=lambda *n:sum(((d['j']==IX[i])*d['w']).sum(-1) for i in n);p=d['p'];y=p[...,1]
        for s,x in(('l',-1),('r',1)):
            f,a=W_('fore_'+s),W_('arm_'+s);ax=x*np.interp(y,[.80,.945,1.155,1.42],[.2435,.2385,.225,.19]);q=np.hypot(p[...,0]-ax,p[...,2]);near=np.clip((.115-q)/.02,0,1)
            k=1+(np.interp(y,[.78,.92,.95,.99,1.08,1.17],[.46,.46,.34,.30,.24,.12])*f+(.07 if not fem else .0)*a)*near;p[...,0]=ax+(p[...,0]-ax)*k;p[...,2]*=k;p[...,1]-=(np.clip(.945-y,0,.2)*.20)*f*near;p[...,0]+=x*(.017 if not fem else .004)*(f+a)
            l=W_('leg_'+s,'shin_'+s,'foot_'+s);ax=x*.0995;q=np.abs(p[...,0]-ax);near=np.clip((.11-q)/.02,0,1)*l;y=p[...,1];k=1+np.interp(y,[0,.10,.24,.40,.52,.72,.95],[.25,.27,.27,.19,.05,.05,.03])*near;p[...,0]=ax+(p[...,0]-ax)*k;p[...,2]=.004+(p[...,2]-.004)*k;p[...,1]=y*(1+np.interp(y,[0,.12,.30],[.22,.20,0.])*near);y=p[...,1]
        t=W_('chest','root');body=np.clip((W0+.075-np.abs(p[...,0]))/.02,0,1)*(np.abs(p[...,2])<.19)*t;k=1+np.interp(y,[.86,.98,1.09,1.17,1.29,1.40,1.47],[0,.03,.08,.06,.05,.055,0] if not fem else [0,.05,-.13,-.10,.02,.0,0])*body;p[...,0]*=k;p[...,2]*=1+(k-1)*.7;d['p']=p
    al={'s':b.k['s']};b.bake_ao(al,8 if lo else 26,.35,True);g={q:np.concatenate([d[q] for d in al['s']]).reshape(-1,al['s'][0][q].shape[-1]).astype('f4') for q in al['s'][0]}
    c=g['c'][:,:3];z=c<1e-6;slot=np.zeros(len(c));v=c.max(1);slot[z[:,1]&~z[:,0]&~z[:,2]]=1;slot[z[:,0]&~z[:,1]&~z[:,2]]=2;slot[z[:,2]&~z[:,0]&~z[:,1]]=3;slot[z[:,1]&z[:,2]&~z[:,0]]=4;col=np.where(slot[:,None]>0,v[:,None],c);j,w=g['j'],g['w'];o=np.argsort(-w,1)[:,:2];r=np.arange(len(w));ja,jb=j[r,o[:,0]],j[r,o[:,1]];wa,wb=w[r,o[:,0]],w[r,o[:,1]];wa=wa/(wa+wb)
    al=np.round(np.hstack([g['p'],norm(g['n']),g['uv'],g['u2'],np.clip(col,0,1),g['c'][:,3:4],np.stack([ja,np.where(wa>.999,ja,jb),wa,slot],1)]),4).astype('f4');u,inv=np.unique(al,axis=0,return_inverse=True);return u,inv.reshape(-1).astype('i4')
FOLK=[ # name, seed, what they wear. City first, then the castle
 ('jacket',1,dict(W=.204,zip=1,hem=.90,flare=.172,fold=0.,pockets=1,hair='short',sole='f0ece2',shoe='f0ece4',part=.5,t=('yoke','pipe','neck','hem'),glow='58e0ff',jaw=1.05)),
 ('hoodie',2,dict(W=.196,deep=1.06,arm=1.08,zip=1,hair='crop',legs='trousers',sole='f0ece2',shoe='d83a30',x=('pack','phones'),pockets=1,t=('hood','hem','pipe'),glow='ffa040',eye='3a2412')),
 ('coat',3,dict(W=.176,waist=.128,hip=.160,bust=.016,hem=.50,flare=.225,fold=.010,shirt='e8dccc',vee=1.26,buttons='dark',hair='bob',boot=1,shoe='2a1c1a',legs='tuck',x=('tote','scarf'),lips='a8443c',t=('neck','gaunt'),gcol='2a1c1a',eye='3f6a4a')),
 ('dress',4,dict(W=.168,waist=.120,hip=.150,bust=.018,sleeve='short',skirt=(.56,.265,'A',.018),hair='pony',legs='bare',bare=1,sole='f0ece2',shoe='f0ece4',belt='6a3a28',lips='c04a48',x=('glasses',),t=('neck',),ncol='f4efe4',eye='3a6a9a')),
 ('suit',5,dict(W=.202,hem=.86,flare=.180,fold=0.,shirt='f4f2ec',tie='8a2c34',vee=1.18,buttons='dark',hair='short',part=-.8,shoe='1c1614',sole='1c1614',x=('case',),jaw=1.10,t=('neck',),ncol='f4f2ec')),
 ('curl',6,dict(W=.172,waist=.126,hip=.168,bust=.018,sleeve='short',stripe=('f4efe4',1.30,1.20),hair='curl',legs='wide',sole='f0ece2',shoe='e8c040',x=('tote',),lips='8a3c38',t=('gaunt',),gcol='e8c040',glay='fabric',eye='4a2a14')),
 ('courier',7,dict(W=.194,zip=1,collar=A_(.6),hair='crop',hat='cap',legs='tuck',boot=1,shoe='2c3038',sole='f0a030',glove=hexc('24282e'),x=('box',),t=('pads','gaunt','knees','pouch','goggles','pipe'),pad2=('f0a030','paint'),gcol='2c3038',glow='6ad8ff',jaw=1.04)),
 ('elder',8,dict(W=.186,waist=.162,hip=.172,deep=1.10,hem=.72,flare=.205,fold=.004,buttons='dark',shirt='d8ccb4',vee=1.30,hair='crop',beard=1,hat='fedora',shoe='4a3020',x=('scarf','glasses'),brow=.002,t=('neck',),eye='5a7a8a')),
 ('beanie',9,dict(W=.180,waist=.140,hip=.162,bust=.012,deep=1.08,arm=1.10,hem=.88,flare=.180,fold=0.,hair='long',hat='beanie',legs='trousers',shoe='2c2c34',x=(),lips='b8544c',t=('neck','hem'),eye='7a5a2a')),
 ('smith',10,dict(bibc='5a3a28',W=.206,waist=.158,hip=.168,deep=1.06,sleeve='short',arm=1.16,belt='3a2418',hair='short',beard=1,legs='tuck',boot=1,shoe='4a3222',sole='2a1c14',hem=.84,flare=.190,x=(),jaw=1.14,t=('bib','gaunt','pouch','knees'),gcol='5a3a24',eye='4a6a7a')),
 ('goodwife',11,dict(vestc='6a3a2c',vestto=1.02,open=0.42,W=.172,waist=.130,hip=.165,bust=.018,skirt=(.07,.330,'B',.022),nf=11,hair='bun',hat='coif',legs='none',shoe='4a3222',sole='2a1c14',x=('apron','basket'),lips='a8504a',t=('vest','neck'),ncol='efe8d8',eye='6a4a2a')),
 ('merchant',12,dict(mantlelay='fur',mantlec='b8a48c',mantleto=1.3,W=.192,waist=.178,hip=.186,deep=1.20,sleeve='wide',hem=.16,flare=.270,fold=.014,belt='5a3420',buttons='gold',hair='short',beard=1,hat='tall',legs='none',shoe='3a2418',sole='2a1c14',x=(),t=('mantle','neck','pads'),pad2=('e0b050','gold'),ncol='e8dcc0')),
 ('guard',13,dict(W=.202,waist=.158,hip=.170,deep=1.06,hem=.58,flare=.215,fold=.010,belt='3a2418',collar='7a7c80',cuff=hexc('8a8e94'),glove=hexc('4a3426'),hair='crop',hat='kettle',legs='tuck',boot=1,shoe='3a2a20',sole='2a1c14',x=('spear','shield'),brow=-.003,smile=-.001,t=('plate','pads','gaunt','knees','pouch'),pad2='c4c8cc',gcol='9a9ea4',glay='brushed',jaw=1.10)),
 ('pilgrim',14,dict(mantlegold=0,mantleto=1.2,W=.184,waist=.156,hip=.170,sleeve='wide',hem=.10,flare=.285,fold=.016,belt='c8b080',hair='crop',hat='cowl',legs='none',shoe='5a4030',sole='2a1c14',x=(),t=('mantle','neck',))),
 ('maid',15,dict(vestto=1.04,open=0.36,vestlay='fabric',W=.166,waist=.120,hip=.155,bust=.017,sleeve='wide',cuff='f0e8d8',hem=.12,flare=.310,fold=.020,belt='b89048',hair='long',hat='veil',legs='none',shoe='4a3222',sole='2a1c14',x=(),lips='b8544c',t=('vest','neck',),ncol='d8b060',eye='3a7a5a')),
 # the wide world: two for each of the other six ways of living (towns.gd says who lives where)
 ('trapper',21,dict(W=.206,waist=.166,hip=.178,deep=1.12,hem=.60,flare=.230,fold=.008,belt='3a2418',hair='crop',beard=1,hat='furhood',legs='tuck',boot=1,shoe='4a3424',sole='2a1c14',glove=hexc('5a4030'),t=('fur','gaunt','knees','pouch','band'),gcol='6a4c34',glay='leather',pelt='9a8a78',jaw=1.10,eye='4a7a9a')),
 ('netwife',22,dict(vestto=0.9,open=0.4,vestc='7a5238',W=.178,waist=.140,hip=.170,bust=.016,deep=1.06,hem=.30,flare=.265,fold=.014,belt='5a3a24',hair='long',hat='furhat',legs='tuck',boot=1,shoe='4a3424',sole='2a1c14',lips='b0584e',x=('basket',),t=('vest','fur','gaunt','band'),gcol='7a5a40',glay='leather',pelt='d8d0c4',eye='4a8aa0')),
 ('caravaneer',23,dict(vestto=0.72,open=0.62,lace=0,vestlay='fabric',vestc='8a3a2c',W=.194,waist=.158,hip=.172,deep=1.04,sleeve='wide',hem=.14,flare=.275,fold=.018,shirt='f0e4cc',vee=1.20,hair='crop',beard=1,hat='turban',legs='none',shoe='8a5a34',sole='4a3020',x=(),t=('vest','obi','cape','band'),capeto=.42,gem='3ad0c8',eye='3a2412')),
 ('duneguide',24,dict(W=.172,waist=.126,hip=.158,bust=.016,hem=.66,flare=.200,fold=.012,belt='8a5a34',hair='bun',hat='wrap',legs='wide',shoe='8a5a34',sole='4a3020',lips='a8504a',x=('sash',),t=('beads','gaunt','pouch','cape'),capeto=.55,gcol='c8a050',glay='gold',eye='6a4a1a')),
 ('ferryman',25,dict(mantlelay='thatch',mantlec='c8a868',mantlegold=0,mantleto=1.22,W=.190,waist=.150,hip=.166,sleeve='wide',hem=.50,flare=.215,fold=.008,hair='crop',hat='sedge',legs='wide',shoe='3a2a24',sole='c8a870',x=(),t=('mantle','cross','obi','band'),jaw=1.02,eye='2a1c14')),
 ('teakeeper',26,dict(mantleto=1.3,scallop=1,W=.166,waist=.128,hip=.150,bust=.010,sleeve='wide',cuff='f4e8e0',hem=.09,flare=.235,fold=.008,hair='bun',hat='pins',legs='none',shoe='8a3040',sole='c8a870',lips='c8404a',x=(),t=('mantle','cross','obi','neck','band'),ncol='f4e8e0',eye='2a1a14')),
 ('founder',27,dict(W=.212,waist=.164,hip=.174,deep=1.10,sleeve='short',arm=1.18,hair='crop',hat='mask',legs='tuck',boot=1,shoe='3a3028',sole='c8743c',glove=hexc('4a3426'),x=(),t=('bib','gaunt','knees','pads','pipe'),pad2=('c8743c','gold'),gcol='c8743c',glay='gold',glow='ff9040',bibc='5a3a28',jaw=1.10)),
 ('stoker',28,dict(W=.176,waist=.134,hip=.164,bust=.014,sleeve='short',arm=1.06,hair='short',hat='toque',legs='wide',boot=0,shoe='3a3028',sole='c8743c',glove=hexc('4a3426'),lips='a04a40',x=(),t=('bib','gaunt','neck','pouch'),gcol='7a4a30',glay='leather',glow='ffb050',bibc='7a4c30',eye='8a5a20')),
 ('sporeling',29,dict(mantleto=1.24,scallop=1,mantlegold=0,W=.184,waist=.158,hip=.172,deep=1.08,hem=.46,flare=.235,fold=.016,belt='5a6a3a',hair='crop',beard=1,hat='mushroom',capcol='c8505a',legs='trousers',shoe='5a4a34',sole='2a1c14',x=(),t=('mantle','neck','glowseam','gaunt','cape'),capeto=.62,gcol='5a7a4a',glay='fabric',glow='7affe0',eye='3a9a7a')),
 ('lanternist',30,dict(mantleto=1.26,scallop=1,W=.166,waist=.120,hip=.152,bust=.014,sleeve='wide',hem=.14,flare=.300,fold=.024,hair='long',hat='bellflower',capcol='9a86e8',legs='none',shoe='4a5a44',sole='2a1c14',lips='a85a8a',x=(),t=('mantle','glowseam','neck','beads'),glow='8ad8ff',eye='6a5ac8')),
 ('falconer',31,dict(vestto=0.62,open=0.5,lace=0,W=.198,waist=.156,hip=.172,deep=1.06,hem=.36,flare=.255,fold=.012,buttons='gold',belt='6a3420',hair='short',beard=1,hat='spire',legs='tuck',boot=1,shoe='5a2c20',sole='2a1c14',t=('vest','cross','gaunt','pouch','neck','yoke','band'),gcol='6a3420',glay='leather',pelt='5a4030',jaw=1.06,eye='3a2412')),
 ('weaver',32,dict(vestto=1.03,open=0.4,vestlay='fabric',W=.170,waist=.130,hip=.162,bust=.016,sleeve='wide',cuff='e8b23c',hem=.12,flare=.300,fold=.018,belt='d8a840',hair='long',hat='crownhat',legs='none',shoe='8a2c28',sole='2a1c14',lips='b84a44',x=('sash',),t=('vest','beads','yoke','neck','band'),ncol='e8b23c',eye='4a2a14')),
]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    head_=[];blob=bytearray()
    for n,s,o in FOLK:
        _,L_=person(n,s,**o)
        for u,i in L_:
            head_.append([n,len(u),len(i),len(blob)]);Q=lambda q,k:blob.extend((np.round(q*k)/k).astype('<f4').tobytes())
            Q(u[:,0:3],8192);Q(u[:,3:6],256);Q(u[:,6:8],1024);Q(u[:,8:10],64);Q(u[:,10:14],256);Q(u[:,14:18],64);blob.extend(i.reshape(-1,3)[:,::-1].astype('<i4').tobytes())
    h=json.dumps(head_).encode();h+=b' '*(-len(h)%4);import zlib;z=zlib.compress(bytes(blob),9);open(GAME+'/models/people.bin','wb').write(struct.pack('<II',len(h),len(blob))+h+z);print('people.bin',len(z)//1024,'KB of',len(blob)//1024)
