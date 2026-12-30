"""Original tileable PBR layers, painted procedurally. atlas_albedo: rgb+height, atlas_nra: normal.xy, roughness, ao."""
from common import *
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
S=512; ax=(np.arange(S)+.5)/S; U,V=np.meshgrid(ax,ax)
LAYERS=['grass','forest','jungle','redrock','sand','dirt','pavers','snow','cliff','mossrock','castle','flagstone','planks','bark','junglebark','slate','rooftile','plaster','concrete','asphalt','paint','brushed','ring','fabric','gold','leather','feather','fur','skin','ore','glassdark','thatch']
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def pn(f,seed,u=U,v=V,fy=None):
    fy=fy or f; g=np.random.default_rng(seed).random((fy,f)); x=u*f;y=v*fy;xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);fx=x-xi;fz=y-yi;fx=fx*fx*(3-2*fx);fz=fz*fz*(3-2*fz)
    a=lambda i,j:g[(yi+j)%fy,(xi+i)%f]; return (a(0,0)*(1-fx)+a(1,0)*fx)*(1-fz)+(a(0,1)*(1-fx)+a(1,1)*fx)*fz
def fb(f,seed,o=5,u=U,v=V,fy=None):
    s=0;t=0
    for i in range(o): s=s+pn(f*2**i,seed+i,u,v,(fy or f)*2**i)*.5**i;t+=.5**i
    return s/t
def vor(n,seed,u=U,v=V,ny=None):
    ny=ny or n; r=np.random.default_rng(seed); jx=r.random((ny,n));jy=r.random((ny,n));idv=r.random((ny,n)); x=(u%1)*n;y=(v%1)*ny;xi=np.floor(x).astype(int);yi=np.floor(y).astype(int);d1=np.full(u.shape,9.);d2=d1.copy();cid=np.zeros(u.shape)
    for j in(-1,0,1):
        for i in(-1,0,1):
            a=(xi+i)%n;b=(yi+j)%ny;d=np.hypot(xi+i+jx[b,a]-x,yi+j+jy[b,a]-y);c=d<d1;d2=np.where(c,d1,np.minimum(d2,d));cid=np.where(c,idv[b,a],cid);d1=np.where(c,d,d1)
    return d1,d2-d1,cid
def bricks(nx,ny,seed,mort=.05,wob=.012,off=.5):
    u=(U+(fb(6,seed+90,3)-.5)*wob*2)%1;v=(V+(fb(6,seed+95,3)-.5)*wob*2)%1; row=np.floor(v*ny).astype(int); x=u*nx+(row%2)*off; col=np.floor(x).astype(int)%nx; fx=x-np.floor(x);fy=v*ny-row
    e=np.minimum(np.minimum(fx,1-fx)/nx,np.minimum(fy,1-fy)/ny)*ny; return sm(mort*.4,mort*1.8,e),np.random.default_rng(seed).random((ny,nx))[row%ny,col],fx,fy
def rdg(f,seed,o=5,u=U,v=V,fy=None):
    """ridged noise: creases and crack networks without cartoon cell outlines"""
    s=0;t=0;w=1.
    for i in range(o):
        n=(1-np.abs(2*pn(f*2**i,seed+i,u,v,(fy or f)*2**i)-1))**2*np.clip(w,0,1);w=n*1.8;s=s+n*.5**i;t+=.5**i
    return s/t
def ashlar(rows,cols,seed,mort=.006,chip=.010,uneven=.35,rough_edge=.004,jog=0.):
    """coursed masonry: every course its own height, every block its own width, edges chipped by noise. returns mask, id, edge distance, face tilt"""
    r=np.random.default_rng(seed);hs=1+uneven*(r.random(rows)-.5)*2;hs=np.cumsum(hs/hs.sum());top=np.r_[0,hs[:-1]]
    u=(U+(fb(9,seed+90,4)-.5)*rough_edge*3)%1;v=(V+(fb(9,seed+95,4)-.5)*rough_edge*3)%1
    row=np.minimum(np.searchsorted(hs,v.ravel(),'right').reshape(v.shape),rows-1);dy=np.minimum(v-top[row],hs[row]-v);idv=np.zeros_like(U);dx=np.zeros_like(U);tl=np.zeros_like(U)
    for k in range(rows):
        n=cols+r.integers(-1,2);ws=1+uneven*1.5*(r.random(n)-.5)*2;ws=np.cumsum(ws/ws.sum());st=np.r_[0,ws[:-1]];m=row==k;uu=(u[m]+r.random())%1;c=np.minimum(np.searchsorted(ws,uu,'right'),n-1);dx[m]=np.minimum(uu-st[c],ws[c]-uu);idv[m]=r.random(n)[c];tx=(r.random(n)-.5)[c];ty=(r.random(n)-.5)[c];tl[m]=tx*(uu-st[c])/(ws[c]-st[c])+ty*(v[m]-top[k])/(hs[k]-top[k])
    e=np.minimum(dx,dy);corner=np.hypot(np.maximum(.03-dx,0),np.maximum(.03-dy,0));e=e-chip*sm(.55,.80,fb(14,seed+70,4))*2-np.maximum(corner-.028,0)*.9
    return sm(mort*.35,mort*1.5,e),idv,e,tl
def ramp(t,*c):
    c=np.array(c,float); t=np.clip(t,0,1)*(len(c)-1); i=np.minimum(t.astype(int),len(c)-2); f=(t-i)[...,None]; return c[i]*(1-f)+c[i+1]*f
def blades(seed,count,lx,wd,ang=.6,curve=.3):
    """splat strokes -> height field, used for grass, straw, fur and feathers"""
    r=np.random.default_rng(seed); H=np.zeros((S,S));ID=np.zeros((S,S))
    for k in range(count):
        x,y=r.random(2)*S;a=-np.pi/2+r.normal()*ang;L=lx*S*(.6+.8*r.random());n=int(L);t=np.arange(n)/n;aa=a+t*curve*r.normal()
        px=x+np.cumsum(np.cos(aa));py=y+np.cumsum(np.sin(aa));z=.25+.75*k/count;i=r.random()
        for o in range(-wd,wd+1):
            w=wd*(1-t*.9)+.5;ok=abs(o)<=w;nx=np.cos(aa+np.pi/2);ny=np.sin(aa+np.pi/2);q=((py+o*ny).astype(int)%S,(px+o*nx).astype(int)%S);hh=z*(.55+.45*t)*(1-.35*np.abs(o)/(wd+1))
            H[q]=np.where(ok&(hh>H[q]),hh,H[q]);ID[q]=np.where(ok,i,ID[q])
    return H,ID
def make(name):
    sd=1000+LAYERS.index(name)*50;f=fb(4,sd);g=fb(16,sd+10,4);fi=fb(64,sd+20,3);h=f;rough=.9;ns=4.;c=None
    mu=lambda c,t,a:c*(1-(t*a)[...,None])
    if name in('grass','jungle','thatch'):
        n,l,w=dict(grass=(7600,.065,1),jungle=(3400,.07,3),thatch=(5200,.20,1))[name];b,i=blades(sd,n,l,w,.9 if name!='thatch' else .10,.9 if name!='thatch' else .1);h=b*.8+fi*.2;ns=5
        pal=dict(grass=((50,48,30),(92,92,52),(134,128,76),(176,162,108)),jungle=((22,30,18),(44,62,34),(72,90,46),(108,118,66)),thatch=((58,48,34),(112,94,64),(150,130,92),(184,166,126)))[name];c=ramp(b*.55+i*.34+(fi-.5)*.3,*pal);rough=.9-.1*i
    elif name=='forest':
        d,e,i=vor(34,sd);d2,e2,i2=vor(23,sd+3);leaf=np.where(i2>.5,sm(.46,.2,d2+(g-.5)*.3)*(.5+.5*i2),0);leaf=np.maximum(leaf,sm(.45,.15,d+(fi-.5)*.3)*i*.6);tw=rdg(14,sd+8,3);h=leaf*.45+g*.35+sm(.80,.95,tw)*.3
        c=ramp(g*.5+fi*.5,(46,38,28),(84,70,50));lc=ramp(np.where(leaf>.3,i2,i),(70,62,42),(92,76,50),(104,80,52),(74,58,42));k=sm(.10,.35,leaf)[...,None]*.85;c=c*(1-k)+lc*k;ns=4
    elif name=='redrock':
        s_=fb(3,sd,6,U,V+(f-.5)*.10,20);r1=rdg(5,sd+3,6,U+(g-.5)*.05,V,3);h=s_*.55+r1*.35+fi*.12;c=ramp(s_*.75+fi*.25,(112,66,48),(152,92,64),(178,118,82),(200,150,112));c=mu(c,sm(.72,.95,r1),.30);ns=7;rough=.92
    elif name=='sand':
        w=.5+.5*np.sin((V*14+(f-.5)*3.2+U*2)*2*np.pi);h=w*.4+fi*.35+g*.25;c=ramp(w*.2+g*.3+fi*.5,(158,142,112),(190,174,142),(212,200,170));ns=2.4;rough=.92
    elif name=='dirt':
        d,e,i=vor(34,sd);st=sm(.34,.20,d*(1+.9*(1-i))+(fi-.5)*.2)*(i>.70);d3,_,i3=vor(80,sd+4);gv=sm(.40,.2,d3)*(i3>.55);h=g*.35+fi*.2+st*.5+gv*.22;c=ramp(g*.5+fi*.5,(76,64,50),(108,92,72),(134,118,94));c=c*(1-st[...,None])+ramp(np.mod(i*13.7,1),(96,88,78),(120,112,100),(144,136,122))*st[...,None];c=c*(1-.35*gv[...,None])+np.array((134,126,112))*.35*gv[...,None];ns=5
    elif name=='pavers': # sawn granite slabs, running bond, city grime in the joints and old chewing gum
        m,i,e,tl=ashlar(5,3,sd,.0045,.004,.10,.0015);d,_,gi=vor(26,sd+5);gum=sm(.17,.12,d)*(gi>.80);st=sm(.52,.78,f*.55+g*.45);cr=sm(.95,.995,rdg(4,sd+31,4));h=m*(.62+.05*i+.10*tl)+fi*.10-cr*.12*m+gum*.05;c=ramp(i*.62+g*.12+fi*.26,(96,97,101),(116,117,120),(138,138,139));c=mu(c,1-m,.52);c=mu(c,st*m,.20);c=mu(c,cr,.35);c=mu(c,gum*m,.45);rough=.80-.22*i+.10*st;ns=3.6
    elif name=='flagstone':
        m,i,e,tl=ashlar(4,3,sd,.007,.012,.5,.005);cr=sm(.90,.99,rdg(5,sd+31,4));pit=sm(.62,.8,fb(40,sd+33,3));h=m*(.55+.16*i+.16*tl)+fi*.10+g*.10-cr*.22*m-pit*.06;c=ramp(i*.45+g*.25+fi*.3,(104,100,94),(130,125,116),(154,148,136));c=mu(c,1-m,.30);c=mu(c,cr*m,.28);rough=.86-.12*i;ns=6
    elif name=='castle':
        m,i,e,tl=ashlar(7,4,sd,.0050,.008,.42,.005);pit=sm(.60,.82,fb(36,sd+33,3));tool=fb(6,sd+34,3,U,V,90);st=fb(5,sd+35,4,U,V,2);cr=sm(.93,.995,rdg(6,sd+31,4));face=sm(0,.035,e)
        h=m*(.50+.20*i+.22*tl+.10*face)+g*.16+tool*.06-pit*.10-cr*.2;c=ramp(i*.42+g*.22+tool*.16+fi*.2,(112,106,97),(140,133,121),(168,160,144));c=mu(c,1-m,.24);c=mu(c,sm(.55,.85,st)*.35+cr,.22);li=sm(.66,.74,fb(18,sd+36,4))*sm(.4,.7,f);c=c*(1-li[...,None]*.35)+np.array((170,168,140))*li[...,None]*.35;rough=.92-.1*i;ns=6.5
    elif name=='snow': h=g*.6+fi*.4;c=ramp(g*.5+fi*.5,(206,214,226),(228,233,240),(244,246,250));ns=1.6;rough=.55+.3*fi
    elif name in('cliff','mossrock','ore','ring'):
        wu,wv=U+(f-.5)*.16,V+(fb(4,sd+44,4)-.5)*.16;st=fb(3,sd+5,6,wu,wv,14);r1=rdg(4,sd+6,6,wu,wv,3);r2=rdg(9,sd+7,4,wu,wv,5);r3=rdg(7,sd+61,5,wu+(st-.5)*.05,wv,16);h=st*.50+(1-r1)*.30-sm(.62,.90,r2)*.16-sm(.66,.92,r3)*.14+fi*.14+g*.12;ns=9
        pal=dict(cliff=((92,89,86),(122,118,112),(152,147,138)),mossrock=((84,84,78),(114,112,102),(142,138,124)),ore=((70,66,70),(98,94,98),(128,122,124)),ring=((166,152,128),(196,182,156),(220,208,184)))[name];c=ramp(st*.55+g*.2+fi*.25,*pal);c=mu(c,sm(.66,.95,r1),.42);c=mu(c,sm(.68,.95,r2),.30);c=mu(c,sm(.70,.95,r3),.26);rough=.92
        if name=='mossrock': m=sm(.46,.66,f*.55+g*.45+(st-.5)*.2);mm=m[...,None]*.9;c=c*(1-mm)+ramp(fi*.6+g*.4,(58,66,34),(98,104,54))*mm;h=h+m*(.10+.12*fi)
        if name=='ring': gl=(sm(.86,.98,r1)*sm(.45,.6,f))[...,None];c=c*(1-gl*.8)+np.array((206,160,78))*gl*.8;rough=.62+.2*g-.35*gl[...,0];ns=5
    elif name=='planks':
        n=6;ro=np.floor(U*n).astype(int);fx=U*n-ro;o=np.random.default_rng(sd).random(n)[ro];gr=fb(24,sd+4,5,U,(V+o)%1,2);kn=sm(.12,.02,vor(6,sd+9,U,(V+o)%1,3)[0]);ed=sm(.0,.045,np.minimum(fx,1-fx)+(fi-.5)*.03);vv=(V+o)%1;ed=ed*sm(0,.006,np.minimum(vv,1-vv));sp=sm(.86,.97,rdg(20,sd+5,3,U,(V+o)%1,2));h=ed*(.55+.30*gr+.1*o)-sp*.15-kn*.1;c=ramp(gr*.6+o*.4,(78,64,50),(112,92,70),(146,122,94))*(.50+.50*ed[...,None]);c=mu(c,sp,.35);c=mu(c,kn,.4);rough=.86+.1*gr;ns=5
    elif name in('bark','junglebark'):
        k=name=='bark';wu=U+(fb(4,sd+3,4)-.5)*.10;r1=rdg(9 if k else 5,sd+6,5,wu,V,2);pl=fb(10 if k else 5,sd+8,4,wu,V,3);h=(1-r1)*.75+pl*.2+fi*.12;pal=((48,42,36),(84,74,63),(120,108,92)) if k else ((66,62,52),(104,97,82),(138,130,110));c=ramp((1-r1)*.55+pl*.25+fi*.2,*pal);ns=9;rough=.95
        m=sm(.55,.72,f*.6+g*.4)*(.35 if k else .75);c=c*(1-m[...,None])+ramp(fi,(62,68,38),(98,102,58))*m[...,None]
    elif name in('slate','rooftile'):
        m,i,fx,fy=bricks(9,12,sd,.02,.008);cv=np.sin(fx*np.pi)**.5 if name=='rooftile' else 1;chip_=sm(.60,.76,fb(18,sd+40,3))*sm(.55,1.,fy);h=(.25+.55*fy)*m*cv+.16*i-chip_*.2+fi*.06;pal=((66,70,76),(88,92,98),(112,115,118)) if name=='slate' else ((104,64,48),(134,84,62),(158,108,82));c=ramp(i*.55+g*.25+fi*.2,*pal)*((.62+.38*m)*(.78+.22*fy))[...,None];ms=sm(.60,.75,f*.6+g*.4);c=c*(1-ms[...,None]*.5)+np.array((86,88,58))*ms[...,None]*.5;rough=.75+.2*g;ns=6
    elif name=='plaster': cr=sm(.90,.99,rdg(4,sd+3,5));dm=sm(.56,.70,f*.5+g*.5);h=f*.2+fi*.3+g*.2-cr*.25-dm*.12;c=ramp(g*.6+fi*.4,(188,179,160),(202,193,174),(214,205,187));c=mu(c,cr,.18);c=mu(c,dm,.05);ns=2.6;rough=.93
    elif name=='concrete':
        jx=np.minimum(U%.5,.5-U%.5);jy=np.minimum(V%.5,.5-V%.5);j=sm(0,.006,np.minimum(jx,jy));streak=fb(24,sd+7,4,U,V,2);cr=sm(.93,.995,rdg(4,sd+9,5));h=g*.2+fi*.25+j*.35-cr*.2;c=ramp(g*.25+fi*.2+streak*.55,(108,109,112),(142,143,144),(172,171,168))*(.72+.28*j[...,None]);c=mu(c,cr,.3);ns=3;rough=.84
    elif name=='asphalt': h=fi*.7+g*.3;cr=sm(.90,.985,rdg(3,sd+4,5));c=ramp(fi*.6+g*.4,(48,48,51),(70,70,74),(92,92,94));c=mu(c,cr,.4);h=h-cr*.4;rough=.84-.2*sm(.5,.7,f);ns=2.8
    elif name=='paint': sc=sm(.70,.78,g*.6+fi*.4);h=.6+fi*.05-sc*.15;c=ramp(f,(224,224,226),(246,246,248))*(1-.45*sc[...,None]);rough=.38+.35*sc+.1*f;ns=1.5
    elif name=='brushed': b=fb(3,sd,4,U,V,128);h=b*.3+f*.2;c=ramp(b*.6+f*.4,(168,172,180),(206,210,216));rough=.30+.25*b;ns=.8
    elif name=='fabric': a=np.sin(U*2*np.pi*64);b=np.sin(V*2*np.pi*64);h=(np.where((np.floor(U*64)+np.floor(V*64))%2>0,np.abs(a),np.abs(b)))*.6+f*.4;c=ramp(h*.7+f*.3,(196,196,196),(240,240,240));ns=2;rough=.95
    elif name=='gold': d,e,i=vor(10,sd);h=sm(0,.5,d)*.4+f*.4;c=ramp(f*.6+i*.4,(212,160,70),(246,206,112));rough=.25+.25*g;ns=1.4
    elif name=='leather': d,e,i=vor(34,sd);h=sm(0,.2,e)*.5+f*.5;c=ramp(h*.6+f*.4,(168,168,168),(226,226,226));rough=.6+.2*f;ns=2.5
    elif name in('feather','fur'):
        b,i=blades(sd,900 if name=='feather' else 5000,.13 if name=='feather' else .08,8 if name=='feather' else 1,.22,.15);h=b;c=ramp(b*.6+i*.4,(150,150,150),(214,214,214),(246,246,246));ns=4;rough=.8
    elif name=='skin': h=.5+.04*f;c=ramp(f*.7+fi*.3,(240,235,231),(248,244,240));rough=.55;ns=.15
    elif name=='glassdark': h=f*.05;c=ramp(f,(34,42,54),(48,58,72));rough=.06+.05*f;ns=.2
    h=(h-h.min())/(np.ptp(h)+1e-6);gx=(np.roll(h,-1,1)-np.roll(h,1,1))*ns;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*ns;l=np.sqrt(gx*gx+gy*gy+1)
    bl=sum(np.roll(np.roll(h,a,0),b,1) for a in(-6,0,6) for b in(-6,0,6))/9;ao=np.clip(1-(bl-h)*1.6,.35,1);R=np.clip(np.broadcast_to(rough,h.shape)+(1-h)*.06,.04,1)
    q=lambda *a:(np.clip(np.stack(a,-1),0,1)*255+.5).astype('u1');return q(c[...,0]/255,c[...,1]/255,c[...,2]/255,h),q(.5-gx/l*.5,.5+gy/l*.5,R,ao)
def card(kind,seed):
    """painted alpha cards for foliage: 256px each"""
    n=512;r=np.random.default_rng(seed);im=np.zeros((n,n,4));yy,xx=np.mgrid[0:n,0:n].astype(float)/2
    def leaf(cx,cy,a,L,W,shade,pw=1.):
        dx=xx-cx;dy=yy-cy;u=(dx*np.cos(a)+dy*np.sin(a))/L;v=(-dx*np.sin(a)+dy*np.cos(a))/W;p=np.sin(np.pi*np.clip(u,0,1)**pw);m=(u>0)&(u<1)&(np.abs(v)<p);s=shade*(.72+.4*u)*(1-.22*(np.abs(v)<.10))*(1-.12*np.sign(v));im[m]=np.stack([s,s,s,np.ones_like(s)],-1)[m]
    if kind=='broad': # twigs radiating from the stalk, each carrying small leaves; gaps let the sky through
        tw=[]
        for k in range(26):
            a=k*2.4+r.normal()*.3;L=70+48*r.random();x0,y0=128+4*np.cos(a),128+4*np.sin(a)
            for t in np.linspace(.06,1,int(L/6.5)): aa=a+.5*np.sin(t*2+k)*t;tw.append((x0+np.cos(aa)*L*t,y0+np.sin(aa)*L*t,aa,k))
            leaf(x0,y0,a,L*.9,1.1,.30)
        tw+=[(128+r.normal()*20,128+r.normal()*20,r.random()*6.28,0) for _ in range(46)];r.shuffle(tw)
        for q,(x,y,a,k) in enumerate(tw): leaf(x,y,a+r.choice([-1,1])*(.5+.6*r.random()),13+8*r.random(),4.2+2.*r.random(),(.46+.40*q/len(tw))*(.85+.3*r.random()))
    if kind=='pine': # a bough: twigs off a stem, each twig fringed with needles, some of them lost
        for t in np.linspace(0,.97,15):
            for s in(-1,1):
                if r.random()<.07 and t>.1: continue
                L_=(20+92*(1-t)**.75)*(.72+.38*r.random());a0=-np.pi/2+s*(1.18-.50*t+r.normal()*.07);x0,y0=128,244-t*220;n=int(L_/4.2)
                for i in range(n):
                    q=i/n;a1=a0-s*.28*q;x=x0+np.cos(a1)*L_*q;y=y0+np.sin(a1)*L_*q
                    for z in(-1,1): leaf(x,y,a1+z*(.62-.25*q),15*(1-.45*q)*(.8+.4*r.random()),2.5,.46+.42*r.random()+.12*q)
                leaf(x,y,a1,13,2.6,.95)
        for t in np.linspace(0,1,46): leaf(128,244-t*222,-np.pi/2+r.normal()*.55,17,2.6,.55+.35*r.random())
    if kind=='fern':
        for t in np.linspace(0,1,24):
            for s in(-1,1): leaf(128,250-t*236,-np.pi/2+s*(1.2-.4*t),(14+84*np.sin(np.pi*(t*.82+.14))),7*(1-t*.5),.6+.35*t,.7)
    if kind=='palm':
        leaf(128,254,-np.pi/2,250,3,.6)
        for t in np.linspace(.04,1,30):
            for s in(-1,1): leaf(128,250-t*240,-np.pi/2+s*(.95-.45*t),26+78*np.sin(np.pi*(t*.8+.14)),5,.65+.3*r.random(),.6)
    if kind=='bigleaf':
        leaf(128,252,-np.pi/2,246,84,.9,.72)
        for t in np.linspace(.1,.85,11):
            for s in(-1,1): leaf(128,250-t*240,-np.pi/2+s*.9,66*np.sin(np.pi*t)**.6,1.6,.62)
    if kind=='flower': # a loose stand of stems with small heads
        for k in range(13):
            x0=128+r.normal()*26;tx=128+(k-6)*15+r.normal()*6;ty=40+90*r.random();a=np.arctan2(ty-254,tx-x0);leaf(x0,254,a,np.hypot(ty-254,tx-x0),1.0,.36)
            for j in range(3): t=.2+.2*j;leaf(x0+(tx-x0)*t,254+(ty-254)*t,-np.pi/2+r.choice([-1,1])*.6,30,2.4,.38)
            for j in range(6): leaf(tx,ty,j*1.047+k,9.5+2*r.random(),3.8,.80+.18*(j%2))
            d=np.hypot(xx-tx,yy-ty)<2.4;im[d]=(.62,.46,.16,1)
    if kind=='vine':
        leaf(128,2,np.pi/2,252,3,.4)
        for t in np.linspace(.03,.94,19): leaf(128,6+t*230,np.pi/2+r.choice([-1,1])*(.7+.5*r.random()),40+22*r.random(),13,.6+.4*r.random())
    if kind=='bloom':
        for k in range(300): a=r.random()*6.283;d=104*np.sqrt(r.random());leaf(128+d*np.cos(a),128+d*np.sin(a),r.random()*6.28,8.5,3.8,.62+.36*k/300)
    a=im[...,3]>0;f=im[a][:,:3].mean(0);im[~a,:3]=f;return (np.clip(im,0,1)*255).astype('u1')
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(make,LAYERS))
    for k,nm in enumerate(('albedo','nra')):
        at=np.zeros((4*S,8*S,4),'u1')
        for i,x in enumerate(res): at[(i//8)*S:(i//8+1)*S,(i%8)*S:(i%8+1)*S]=x[k]
        Image.fromarray(at).save(f'{GAME}/textures/atlas_{nm}.png')
    K=['broad','pine','fern','palm','bigleaf','flower','vine','bloom'];Image.fromarray(np.hstack([card(k,i+5) for i,k in enumerate(K)])).save(GAME+'/textures/cards.png')
    a=Image.open(GAME+'/textures/atlas_albedo.png').convert('RGB').resize((1600,800));c=Image.open(GAME+'/textures/cards.png');q=np.array(c).astype(float);y=np.arange(q.shape[0]);q[...,3]*=np.clip(np.minimum(y,q.shape[0]-1-y)/14.-.25,0,1)[:,None];c=Image.fromarray(q.astype(np.uint8));c.save(GAME+'/textures/cards.png');b=Image.new('RGB',(1600,1000),(40,60,90));b.paste(a);c=c.resize((1600,200));b.paste(c,(0,800),c);b.save(CACHE+'/tex.png')
