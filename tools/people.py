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
        s.tri(T,NN,None,layer,tint,J=j,W=w4)
        if two: s.tri(T[:,::-1]-NN[:,::-1]*.004,-NN[:,::-1],None,layer,np.asarray(hexc(tint))*.6,J=j[:,::-1],W=w4[:,::-1])
def skull(y,a,g=0.):
    """a point on the head at height y, angle a (0 = straight ahead), g proud of the skin"""
    q=np.array(HEAD);rx,rz,z=[np.interp(y,q[:,0],q[:,i]) for i in(1,2,3)];return np.array([np.sin(a)*(rx+g),y+(g*.8 if y>1.80 else 0),z-np.cos(a)*(rz+g)])
def head(b,o):
    q=HEAD;b.T([((0,y,z),rx*o.get('jaw',1.) if y<1.60 else rx,rz,'head') for y,rx,rz,z in q],'skin',S_(.80),16,sq=.95)
    b.T([((0,1.40,.012),.062,.060,'chest'),((0,1.455,.008),.050,.052,{'chest':.6,'head':.4}),((0,1.545,-.002),.046,.052,'head')],'skin',S_(.72),10,cap=False)
    if b.lo:
        with b.on('head'): b.box((0,1.672,-.104),(.085,.014,.012),'paint','3a2a24')
        return
    with b.on('head'):
        for x in(-1,1):
            ex,ey=.0335,1.668
            b.loft([((x*(ex-.021),ey-.002,-.0965),.002,.002),((x*(ex-.012),ey,-.0985),.0085,.006),((x*ex,ey+.001,-.0975),.0110,.007),((x*(ex+.012),ey+.001,-.0915),.0085,.006),((x*(ex+.021),ey-.001,-.084),.002,.002)],'paint','f2efe8',8) # eyeball
            b.rock((x*(ex-.001),ey,-.1035),(.0102,.0112,.0034),'paint',o.get('eye','5a3a1e'),1 if b.lo else 2,0,2,0,smooth=True);b.rock((x*(ex-.001),ey,-.1062),(.0058,.0066,.0018),'paint','0a0808',1,0,2,0);b.rock((x*(ex-.001)+.0028,ey+.0036,-.1076),(.0021,.0024,.0009),'paint','ffffff',1,0,2,0,emit=.25)
            b.loft([((x*(ex-.022),ey-.001,-.0985),.0018,.0022),((x*(ex-.012),ey+.0085,-.1030),.0036,.0044),((x*ex,ey+.0108,-.1030),.0042,.0050),((x*(ex+.012),ey+.0088,-.0965),.0040,.0046),((x*(ex+.024),ey+.0010,-.0835),.0018,.0024)],'paint',o.get('lash','2a1c18'),5) # upper lid
            t=o.get('brow',.0);b.loft([((x*.014,1.6905+t,-.1045),.0030,.0042),((x*.030,1.6965,-.1045),.0040,.0050),((x*.046,1.6955,-.0975),.0034,.0042),((x*.060,1.688,-.0855),.0014,.0020)],'fur',H_(.42),5)
            b.loft([((x*.0825,1.700,.004),.006,.010),((x*.0950,1.694,.012),.006,.018),((x*.0960,1.668,.012),.006,.017),((x*.0890,1.642,.004),.007,.010),((x*.0830,1.632,.000),.002,.003)],'skin',S_(.74),7) # ear
            b.rock((x*.050,1.628,-.0795),(.020,.017,.012),'skin',S_(.84),1,0,2,0,smooth=True) # cheek
        b.loft([((0,1.686,-.1005),.0075,.006),((0,1.664,-.1110),.0088,.009),((0,1.644,-.1235),.0125,.011),((0,1.633,-.1215),.0150,.010),((0,1.626,-.1070),.0100,.006)],'skin',S_(.86),8)
        m=o.get('smile',.004);b.loft([((-.0245,1.5995+m,-.0835),.0014,.0016),((-.012,1.5985,-.0955),.0028,.0030),((0,1.5975,-.0990),.0030,.0032),((.012,1.5985,-.0955),.0028,.0030),((.0245,1.5995+m,-.0835),.0014,.0016)],'paint','6a2c28',5)
        b.loft([((-.015,1.5905,-.0905),.002,.003),((0,1.5885,-.0965),.0052,.005),((.015,1.5905,-.0905),.002,.003)],'skin',np.array([.70,0,0])*1.05 if not o.get('lips') else hexc(o['lips']),6)
def hair(b,o):
    k=o.get('hair','short')
    if k=='none': return
    m,n=(3,9) if b.lo else (8,34);g={'short':.016,'crop':.008,'bob':.026,'long':.022,'bun':.014,'pony':.014,'curl':.040}[k];lim={'short':(1.775,1.672,1.575),'crop':(1.780,1.690,1.590),'bob':(1.752,1.560,1.545),'long':(1.762,1.500,1.350),'bun':(1.765,1.670,1.590),'pony':(1.765,1.670,1.590),'curl':(1.765,1.610,1.560)}[k];F=[]
    for i in range(m):
        row=[];u=i/(m-1)
        for j in range(n):
            a=2*np.pi*j/(n-1);ca=np.cos(a);side=np.sin(a)**2;f=lim[0] if ca>.62 else lim[0]+(lim[1]-lim[0])*np.clip((.62-ca)/.42,0,1)**.7 if ca>.2 else lim[1]+(lim[2]-lim[1])*np.clip((.2-ca)/.9,0,1)
            if k in('bob','long') and .35<ca<.62: f=min(f,lim[0]-(.62-ca)/.27*(lim[0]-lim[1]))
            y=1.868-(1.868-f)*u**(1.25);part=o.get('part',.35);lock=.0055*np.cos(a*11+u*3)+.004*np.cos(a*17-u*5+1);gg=g*(1-.45*(u>.98))+lock*(0 if b.lo else 1)*min(1,u*2)+(.012*np.clip(ca,0,1)*np.sin(u*3.1)*(1+.6*np.sin(a+part)))
            yy=max(y,1.600);p=skull(min(yy,1.8449),a,gg)
            if y>1.845: s_=np.sqrt(max(0,(1.868-y)/.024));p=np.array([np.sin(a)*(.010+.030*s_),1.845+g+.010*(1-s_),.010-np.cos(a)*(.013+.040*s_)])
            if y<1.60: d=1.60-y;p=skull(1.60,a,gg);p[1]=y;p[2]+=.02*(ca<.3)+d*.10;p[0]*=1+d*(.25 if k=='long' else -.35)
            row.append(p)
        F.append(row)
    b.shell(F,'fur',H_(.62),cen=(0,1.70,0),two=k in('bob','long') and not b.lo,wt=None if k!='long' else lambda p:{'head':np.clip((p[1]-1.38)/.14,.35,1),'chest':1-np.clip((p[1]-1.38)/.14,.35,1)})
    with b.on('head'):
        if k=='bun': b.rock((0,1.800,.112),(.050,.048,.046),'fur',H_(.66),1 if b.lo else 2,.05,2,2,smooth=True)
        if k=='pony': b.loft([((0,1.765,.105),.018,.018),((0,1.775,.150),.030,.030),((0,1.715,.190),.034,.032),((0,1.620,.195),.028,.026),((0,1.535,.180),.004,.004)],'fur',H_(.60),b.n(9));b.loft([((0,1.768,.100),.023,.023),((0,1.772,.114),.023,.023)],'paint','c84a5a',b.n(9))
        if k=='curl' and not b.lo:
            for i in range(46): a=i*2.4;y=1.62+.235*((i*.618)%1);ca=np.cos(a);(ca<.45 or y>1.775) and b.rock(skull(min(y,1.84),a,.034),(.024,.024,.024),'fur',H_(.50+.22*b.r.random()),1,.1,2,1,smooth=True)
        if o.get('beard') and not b.lo:
            F=[[skull(1.622-.090*v+.020*np.cos(t*2.2),t,.010+.010*v) + np.array([0,-.018*v*np.cos(t),-.004*v]) for t in np.linspace(-1.75,1.75,17)] for v in np.linspace(0,1,5)];F=[[p if abs(np.sin(t))>.24 or i>1 else p+np.array([0,-.018,0]) for p,t in zip(r_,np.linspace(-1.75,1.75,17))] for i,r_ in enumerate(F)];b.shell(F,'fur',H_(.55),two=True,cen=(0,1.6,0))
def hand(b,s,x,gl=None):
    t=S_(.80) if gl is None else gl;f='fore_'+s
    if b.lo: b.T([((x*.240,.925,0),.024,.030,f),((x*.244,.80,-.015),.020,.030,f)],'skin',t,6);return
    b.T([((x*.2385,.945,0),.0225,.0265,f),((x*.241,.905,-.003),.0205,.036,f),((x*.243,.866,-.007),.0185,.041,f),((x*.2435,.850,-.008),.013,.037,f)],'skin',t,9)
    for i in range(4): z=-.036+.0185*i;L_=[.058,.068,.064,.050][i];b.T([((x*.2435,.856,z),.0095,.0092,f),((x*.244,.856-L_*.5,z-.002),.0090,.0086,f),((x*.238,.856-L_,z-.004),.0055,.0055,f)],'skin',t,6)
    b.T([((x*.236,.905,-.034),.011,.011,f),((x*.231,.872,-.056),.0105,.0105,f),((x*.228,.842,-.062),.006,.006,f)],'skin',t,6)
def arms(b,o,W):
    t=o.get('sleeve','long');c=A_(.78);m=o.get('arm',1.)
    for s,x in(('l',-1),('r',1)):
        a,f='arm_'+s,'fore_'+s;R=[((x*(W-.085),1.415,0),.030,.052,'chest'),((x*(W-.050),1.408,0),.048,.064,{'chest':.8,a:.2}),((x*(W-.010),1.392,0),.058*m,.068*m,{'chest':.35,a:.65}),((x*(W+.012),1.33,0),.054*m,.061*m,a),((x*.222,1.20,0),.046*m,.050*m,{a:.75,f:.25}),((x*.227,1.12,-.001),.044*m,.048*m,{a:.25,f:.75}),((x*.233,1.02,-.002),.040*m,.043*m,f),((x*.238,.945,-.002),.034*m,.037*m,f)]
        if t=='long': b.T(R,'fabric',c,10);b.T([((x*.2365,.968,-.002),.0375*m,.0405*m,f),((x*.2385,.935,-.002),.0385*m,.0415*m,f)],'fabric',o.get('cuff',A_(.52)),10)
        elif t=='short': b.T([*R[:4],((x*.216,1.255,0),.057*m,.061*m,a)],'fabric',c,10);b.T([((x*.215,1.28,0),.041*m,.044*m,a),((x*.222,1.20,0),.036*m,.040*m,{a:.75,f:.25}),((x*.227,1.12,-.001),.035*m,.039*m,{a:.25,f:.75}),((x*.233,1.02,-.002),.031,.034,f),((x*.238,.935,-.002),.023,.026,f)],'skin',S_(.80),10)
        elif t=='wide': b.T([*R[:5],((x*.228,1.12,.002),.054,.060,{a:.25,f:.75}),((x*.236,.99,.010),.068,.082,f),((x*.240,.93,.016),.076,.096,f)],'fabric',c,11,cap=False);b.T([((x*.232,1.05,0),.030,.033,f),((x*.2385,.935,0),.025,.028,f)],'fabric',o.get('cuff','e8e0cc'),8)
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
            b.T([((x*.052,.955,0),.088*w,.098*w,'root'),((x*.076,.885,.002),.086*w,.099*w,{'root':.45,l:.55}),((x*.092,.76,.002),.082*w,.092*w,l),((x*.097,.60,-.002),.066*w,.074*w,{l:.85,h:.15}),((x*.098,.51,-.004),.061*w,.069*w,{l:.5,h:.5}),((x*.099,.41,.004),.060*w,.070*w,h),((x*.100,.24 if lo<.2 else .38,.006),e[0]*.95,e[1],h),((x*.100,lo+.03,.004),e[0]*.90,e[1]*.95,{h:.8,f:.2} if lo<.2 else h),((x*.100,lo,.002),e[0]*.93,e[1]*1.0,{h:.6,f:.4} if lo<.2 else h)],'fabric',B_(.78),11)
        else: b.T([((x*.085,.80,0),.066,.074,l),((x*.096,.60,-.002),.052,.058,{l:.85,h:.15}),((x*.098,.51,-.004),.046,.052,{l:.5,h:.5}),((x*.099,.38,.010),.045,.054,h),((x*.100,.22,.008),.032,.038,h),((x*.100,.10,.004),.026,.031,{h:.5,f:.5})],'skin' if o.get('bare') else 'fabric',S_(.80) if o.get('bare') else hexc(o.get('hose','2c2830')),10)
        c=o.get('shoe','3a2a20');bt=o.get('boot',0)
        if bt: b.T([((x*.099,.38,.006),.062,.072,h),((x*.099,.36,.006),.058,.068,h),((x*.100,.20,.008),.045,.054,h),((x*.100,.11,.006),.044,.052,{h:.5,f:.5}),((x*.100,.05,.010),.044,.056,f)],'leather',c,10)
        b.T([((x*.100,.095,.028),.036,.034,f),((x*.100,.072,.018),.043,.052,f),((x*.101,.052,-.045),.046,.045,f),((x*.103,.044,-.115),.046,.036,f),((x*.104,.036,-.165),.034,.026,f),((x*.104,.032,-.185),.010,.012,f)],'leather',c,10)
        with b.on(f): b.box((x*.102,.011,-.058),(.092,.022,.255),'paint',o.get('sole','2c2622'),.010 if not b.lo else 0)
def leg_mix(p,k=1.): x=np.clip(p[0]/.12,-1,1);u=np.clip((.94-p[1])/.42,0,1)*k;return {'leg_l' if x<0 else 'leg_r':u*(.5+.5*abs(x)),'root':1-u*(.5+.5*abs(x))}
def skirt(b,y0,y1,r0,r1,tint,layer='fabric',fold=.012,n=30,nf=9,zk=.86):
    m=4 if b.lo else 8;n=11 if b.lo else n;rr=lambda u:r0+(r1-r0)*u**.8+.016*min(u*4,1)-.008
    F=[[np.array([np.sin(a)*(rr(u)+fold*u*np.cos(a*nf)),y0+(y1-y0)*u,np.cos(a)*(rr(u)*zk+fold*u*np.cos(a*nf))]) for a in np.linspace(0,2*np.pi,n)] for u in np.linspace(0,1,m)]
    wt=SKW
    b.shell(F,layer,tint,wt=wt,two=True,cen=(0,(y0+y1)/2,0))
def SKW(p):
    if 1:
        x=np.clip(p[0]/.09,-1,1);u=np.clip((.93-p[1])/.30,0,1);kn=np.clip((.56-p[1])/.40,0,1)*.55;s='l' if x<0 else 'r';w=u*(.42+.40*abs(x));return {'root':1-w,'leg_'+s:w} if kn<.25 else {'leg_'+s:1-kn,'shin_'+s:kn}
def torso(b,o):
    W=o.get('W',.190);w=o.get('waist',.145);hp=o.get('hip',.165);d=o.get('deep',1.);y=o.get('hem',.93);c=A_(.80);L_=o.get('layer','fabric');bust=o.get('bust',0)
    R=[((0,1.492,.008),.056,.056,'chest'),((0,1.468,.008),.092,.076,'chest'),((0,1.448,.006),.128,.090,'chest'),((0,1.415,.002),W-.022,.106*d,'chest'),((0,1.35,-.004-bust*.3),W-.008,.119*d+bust*.5,'chest'),((0,1.28,-.004-bust*.5),W*.93,.120*d+bust,'chest'),((0,1.18,0),(w+W*.9)/2,.110*d,{'chest':.8,'root':.2}),((0,1.08,0),w,.104*d,{'chest':.45,'root':.55}),((0,.99,0),(w+hp)/2,.112*d,'root'),((0,max(y,.93),0),hp,.122*d,'root')]
    b.T(R,L_,c,16,sq=.90)
    if y<.93: skirt(b,.965,y,hp+.012,o.get('flare',.215)+.008,c,L_,o.get('fold',.008))
    if b.lo: return W
    zf=lambda y_:-np.interp(y_,[q[0][1] for q in R[::-1]],[q[2]-q[0][2] for q in R[::-1]])
    if o.get('shirt'): # open at the neck: what is worn beneath, and the lapels
        vb=o.get('vee',1.24);V=[(-.052,1.470,-.066),(.052,1.470,-.066),(.040,1.40,zf(1.40)-.004),(-.040,1.40,zf(1.40)-.004),(.022,(1.4+vb)/2,zf((1.4+vb)/2)-.005),(-.022,(1.4+vb)/2,zf((1.4+vb)/2)-.005),(0,vb,zf(vb)-.003)]
        with b.on('chest'):
            b.poly(V,[(0,1,2,3),(3,2,4,5),(5,4,6)],'fabric',o['shirt'],orient=False);b.poly(V,[(3,2,1,0),(5,4,2,3),(6,4,5)],'fabric',o['shirt'],orient=False)
            for x in(-1,1): q=[(x*.060,1.492,-.052),(x*.092,1.440,zf(1.44)*.80-.004),(x*.074,1.385,zf(1.385)-.010),(x*.058,1.365,zf(1.365)-.014),(x*.006,vb-.015,zf(vb)-.008),(x*.044,1.40,zf(1.40)-.013)];b.poly(q,[(0,1,2,3,5),(5,3,4)],L_,A_(.44),orient=False);b.poly(q,[(5,3,2,1,0),(4,3,5)],L_,A_(.44),orient=False)
            if o.get('tie'): b.loft([((0,1.455,-.075),.012,.008),((0,1.44,-.088),.010,.007),((0,1.33,zf(1.33)-.010),.018,.004),((0,vb+.01,zf(vb)-.008),.014,.004)],'fabric',o['tie'],6)
    if o.get('collar',False) is not False: b.T([((0,1.452,.004),.082,.076,'chest'),((0,1.505,.012),.072,.070,{'chest':.7,'head':.3}),((0,1.515,.012),.064,.062,{'chest':.7,'head':.3})],L_,o['collar'] if not isinstance(o['collar'],bool) else A_(.60),14,cap=False)
    if o.get('zip'):
        with b.on('chest'): b.loft([((0,y_,zf(y_)-.004),.0045,.004) for y_ in(1.44,1.36,1.28,1.18,1.13)],'brushed','b8bcc0',4)
        with b.on('root'): b.loft([((0,y_,zf(y_)-.004),.0045,.004) for y_ in(1.13,1.05,.99,.945)],'brushed','b8bcc0',4)
    if o.get('buttons'):
        for y_ in np.arange(o.get('vee',1.24)-.02,max(y,.80),-.085):
            with b.on('chest' if y_>1.12 else 'root'): b.rock((.004,y_,zf(max(y_,.93))-.004-(.93-min(y_,.93))*.20),(.0085,.0085,.005),'gold' if o['buttons']=='gold' else 'paint','c8a860' if o['buttons']=='gold' else '241c18',1,0,2,0)
    if o.get('belt'): b.T([((0,1.030,0),(w+hp)/2-.003,.115*d,'root'),((0,.990,0),(w+hp)/2+.004,.121*d,'root')],'leather',o['belt'],16,cap=False,sq=.9)
    if o.get('belt'):
        with b.on('root'): b.box((0,1.010,-.122*d),(.042,.036,.010),'gold','c8a860',.005)
    if o.get('stripe'):
        for y_ in o['stripe'][1:]: b.T([((0,y_+.022,zf(y_)*0-.003),np.interp(y_,[1.08,1.28,1.36],[w,W*.93,W-.006])+.003,-zf(y_)+.003,'chest'),((0,y_-.022,-.003),np.interp(y_,[1.08,1.28,1.36],[w,W*.93,W-.006])+.003,-zf(y_)+.003,'chest')],'fabric',o['stripe'][0],16,cap=False,sq=.9)
    if o.get('pockets') :
        with b.on('root'): [b.box((x*.095,.985,-.100*d),(.070,.018,.018),L_,A_(.55),.004) for x in(-1,1)]
    return W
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
        y0,r0=1.03,o.get('waist',.145)+.014;y1,r1=o['skirt'][0],o['skirt'][1];sk=lambda y_:r0+(r1-r0)*np.clip((y0-y_)/(y0-y1),0,1)**.8;F=[[np.array([np.sin(a)*(sk(y_)+.030),y_,-np.cos(a)*(sk(y_)*.86+.030)]) for a in np.linspace(-1.0,1.0,5 if lo else 13)] for y_ in(1.09,1.0,.90,.80,.70,.60,.50,.42)];b.shell(F,'fabric','efe8d8',wt=lambda p:SKW(p),two=True,cen=(0,.8,.1));lo or b.T([((0,1.105,0),.155,.116,'root'),((0,1.075,0),.160,.119,'root')],'fabric','efe8d8',14,cap=False)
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
        if h in('coif','cowl','veil'): # cloth over the head, framing the face
            n=9 if lo else 23;m=4 if lo else 9;F=[];t=dict(coif='e8e0cc',cowl=A_(.72),veil=B_(.92))[h];g=dict(coif=.026,cowl=.036,veil=.034)[h];yb=dict(coif=1.575,cowl=1.47,veil=1.42)[h]
            for i in range(m):
                u=i/(m-1);row=[]
                for a in np.linspace(.62,2*np.pi-.62,n):
                    y=1.862+g-(1.862+g-yb)*u;q=skull(min(max(y,1.62),1.8449),a,g+.010*np.sin(u*3))
                    if y>1.845: s_=np.sqrt(max(0.,(1.862+g-y)/(.017+g)));q=np.array([np.sin(a)*(.010+.062*s_),y,.010-np.cos(a)*(.013+.080*s_)])
                    elif y<1.62: d=1.62-y;q[1]=y;q[0]*=1+d*1.6;q[2]=q[2]*(1+d*1.2)+.02
                    row.append(q)
                F.append(row)
            b.shell(F,'fabric',t,two=True,cen=(0,1.66,0))
def person(name,seed,**o):
    out=[]
    for lo in(False,True):
        b=P(seed,lo);W=torso(b,o);arms(b,o,W);head(b,o);hair(b,o)
        if o.get('skirt'): y1,fl,t,fo=o['skirt'];skirt(b,1.03,y1,o.get('waist',.145)+.014,fl,B_(.82) if t=='B' else A_(.80) if t=='A' else hexc(t),fold=fo,nf=o.get('nf',9))
        legs(b,o);extras(b,o);out.append(pack(b,lo))
    print(f'{name:10s} near {len(out[0][1])//3:6d}  far {len(out[1][1])//3:5d} tris');return name,out
def pack(b,lo):
    for d in b.k['s']: # the head sits lower and broader than it was drawn
        h=((d['j']==IX['head'])*d['w']).sum(-1)[...,None];q=(d['p']-[0,1.5,0])*[1.10,1.,1.06]+[0,1.452,0];d['p']=d['p']*(1-h)+q*h
    al={'s':b.k['s']};b.bake_ao(al,8 if lo else 22,.35,True);g={q:np.concatenate([d[q] for d in al['s']]).reshape(-1,al['s'][0][q].shape[-1]).astype('f4') for q in al['s'][0]}
    c=g['c'][:,:3];z=c<1e-6;slot=np.zeros(len(c));v=c.max(1);slot[z[:,1]&~z[:,0]&~z[:,2]]=1;slot[z[:,0]&~z[:,1]&~z[:,2]]=2;slot[z[:,2]&~z[:,0]&~z[:,1]]=3;slot[z[:,1]&z[:,2]&~z[:,0]]=4;col=np.where(slot[:,None]>0,v[:,None],c);j,w=g['j'],g['w'];o=np.argsort(-w,1)[:,:2];r=np.arange(len(w));ja,jb=j[r,o[:,0]],j[r,o[:,1]];wa,wb=w[r,o[:,0]],w[r,o[:,1]];wa=wa/(wa+wb)
    al=np.round(np.hstack([g['p'],norm(g['n']),g['uv'],g['u2'],np.clip(col,0,1),g['c'][:,3:4],np.stack([ja,np.where(wa>.999,ja,jb),wa,slot],1)]),4).astype('f4');u,inv=np.unique(al,axis=0,return_inverse=True);return u,inv.reshape(-1).astype('i4')
FOLK=[ # name, seed, what they wear. City first, then the castle
 ('jacket',1,dict(W=.200,hem=.90,flare=.172,fold=0.,shirt='f0ece2',vee=1.16,collar=False,pockets=1,hair='short',sole='f0ece2',shoe='f0ece4',part=.5)),
 ('hoodie',2,dict(W=.196,deep=1.06,arm=1.08,zip=1,collar=A_(.62),hair='crop',legs='trousers',sole='f0ece2',shoe='d83a30',x=('pack','phones'),pockets=1)),
 ('coat',3,dict(W=.176,waist=.128,hip=.160,bust=.016,hem=.50,flare=.225,fold=.010,shirt='e8dccc',vee=1.26,buttons='dark',hair='bob',boot=1,shoe='2a1c1a',legs='tuck',x=('tote','scarf'),lips='a8443c')),
 ('dress',4,dict(W=.168,waist=.120,hip=.150,bust=.018,sleeve='short',skirt=(.56,.265,'A',.018),hair='pony',legs='bare',bare=1,sole='f0ece2',shoe='f0ece4',belt='6a3a28',lips='c04a48',x=('glasses',))),
 ('suit',5,dict(W=.202,hem=.86,flare=.180,fold=0.,shirt='f4f2ec',tie='8a2c34',vee=1.18,buttons='dark',hair='short',part=-.8,shoe='1c1614',sole='1c1614',x=('case',),jaw=1.06)),
 ('curl',6,dict(W=.172,waist=.126,hip=.168,bust=.018,sleeve='short',stripe=('f4efe4',1.30,1.20),hair='curl',legs='wide',sole='f0ece2',shoe='e8c040',x=('tote',),lips='8a3c38')),
 ('courier',7,dict(W=.194,zip=1,collar=A_(.6),hair='crop',hat='cap',legs='tuck',boot=1,shoe='2c3038',sole='f0a030',glove=hexc('24282e'),x=('box',))),
 ('elder',8,dict(W=.186,waist=.162,hip=.172,deep=1.10,hem=.72,flare=.205,fold=.004,buttons='dark',shirt='d8ccb4',vee=1.30,hair='crop',beard=1,hat='fedora',shoe='4a3020',x=('scarf','glasses'),brow=.002)),
 ('beanie',9,dict(W=.180,waist=.140,hip=.162,bust=.012,deep=1.08,arm=1.10,hem=.88,flare=.180,fold=0.,collar=A_(.66),hair='long',hat='beanie',legs='trousers',shoe='2c2c34',x=(),lips='b8544c')),
 ('smith',10,dict(W=.206,waist=.158,hip=.168,deep=1.06,sleeve='short',arm=1.16,belt='3a2418',hair='short',beard=1,legs='tuck',boot=1,shoe='4a3222',sole='2a1c14',hem=.84,flare=.190,x=('sash',),jaw=1.08)),
 ('goodwife',11,dict(W=.172,waist=.130,hip=.165,bust=.018,skirt=(.07,.330,'B',.022),nf=11,hair='bun',hat='coif',legs='none',shoe='4a3222',sole='2a1c14',x=('apron','basket'),lips='a8504a')),
 ('merchant',12,dict(W=.192,waist=.178,hip=.186,deep=1.20,sleeve='wide',hem=.16,flare=.270,fold=.014,belt='5a3420',buttons='gold',hair='short',beard=1,hat='tall',legs='none',shoe='3a2418',sole='2a1c14',x=())),
 ('guard',13,dict(W=.202,waist=.158,hip=.170,deep=1.06,hem=.58,flare=.215,fold=.010,belt='3a2418',collar='7a7c80',cuff=hexc('8a8e94'),glove=hexc('4a3426'),pad='b4b8bc',hair='crop',hat='kettle',legs='tuck',boot=1,shoe='3a2a20',sole='2a1c14',x=('spear','shield'),brow=-.003,smile=-.001)),
 ('pilgrim',14,dict(W=.184,waist=.156,hip=.170,sleeve='wide',hem=.10,flare=.285,fold=.016,belt='c8b080',hair='crop',hat='cowl',legs='none',shoe='5a4030',sole='2a1c14',x=())),
 ('maid',15,dict(W=.166,waist=.120,hip=.155,bust=.017,sleeve='wide',cuff='f0e8d8',hem=.12,flare=.310,fold=.020,belt='b89048',hair='long',hat='veil',legs='none',shoe='4a3222',sole='2a1c14',x=(),lips='b8544c')),
]
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    head_=[];blob=bytearray()
    for n,s,o in FOLK:
        _,L_=person(n,s,**o)
        for u,i in L_: head_.append([n,len(u),len(i),len(blob)]);blob.extend(u.tobytes());blob.extend(i.tobytes())
    h=json.dumps(head_).encode();h+=b' '*(-len(h)%4);open(GAME+'/models/people.bin','wb').write(struct.pack('<I',len(h))+h+bytes(blob));print('people.bin',len(blob)//1024,'KB')
