"""Original tileable PBR layers, painted procedurally. atlas_albedo: rgb+height, atlas_nra: normal.xy, roughness, ao."""
import os
from common import *
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
S=512; ax=(np.arange(S)+.5)/S; U,V=np.meshgrid(ax,ax)
LAYERS=['grass','forest','jungle','redrock','sand','dirt','pavers','snow','cliff','mossrock','castle','flagstone','planks','bark','junglebark','slate','rooftile','plaster','concrete','asphalt','paint','brushed','ring','fabric','gold','leather','feather','fur','skin','ore','glassdark','thatch',
    'brick','cobble','rubble','shingle','gravel','tile','corrugated','marble',
    'ash','basalt','obsidian','felrock','sinew','hellsteel','clinker','holystone',
    'loam','moss','crack','scree','litter','heath','needles','peat',
    'ashlar','flags','boards','slates','bricks','crag','scales','cinders',
    'palebark','paleroot','lightmoss','lightrock','lightthatch','lightshingle','lightcobble','lightearth'] # one row of eight is one row of the atlas: slices/vertical in both .import files, and METAL in surface.gdshader, follow this list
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
    elif name=='brick': # fired stock brick in running bond: burnt headers, spalled faces, lime mortar that has washed out here and there
        m,i,fx,fy=bricks(8,24,sd,.085,.006);spl=sm(.62,.80,fb(30,sd+40,3))*sm(.5,.9,fb(7,sd+41,3)+.15);ws=fb(5,sd+42,4,U,V,2);h=m*(.55+.18*i)+fi*.16+g*.06-spl*.22*m;c=ramp(i*.62+g*.18+fi*.20,(88,54,45),(122,76,61),(144,96,77),(160,117,96));c=mu(c,(i>.90)*m,.46);mo_=ramp(fi*.5+g*.5,(120,112,100),(162,154,140));c=c*m[...,None]+mo_*(1-m[...,None]);c=mu(c,sm(.55,.8,ws),.16);c=c*(1-spl[...,None]*.4)+np.array((166,134,112))*spl[...,None]*.4;rough=.90;ns=4.5
    elif name=='cobble': # rounded setts, sunk unevenly, sand and moss between
        m,i,fx,fy=bricks(9,11,sd,.10,.02);dm=np.clip(1-((fx-.5)**2*2.6+(fy-.5)**2*2.6),0,1);h=m*(.30+.42*dm+.22*i)+fi*.08;c=ramp(i*.6+g*.2+fi*.2,(92,90,88),(122,118,112),(152,146,136));jo=ramp(fi*.6+g*.4,(62,60,44),(104,94,72));c=c*m[...,None]+jo*(1-m[...,None]);c=mu(c,1-dm,.30);rough=.84-.18*dm;ns=6
    elif name=='rubble': # field stones laid dry, no two alike
        wu=(U+(g-.5)*.030)%1;wv=(V+(fb(14,sd+44,3)-.5)*.030)%1;d,e,i=vor(7,sd,wu,wv,11);m=sm(.035,.15,e);d2,e2,i2=vor(24,sd+4);pit=sm(.60,.82,fb(34,sd+33,3));h=m*(.45+.26*i+.20*sm(0,.4,e))+fi*.14+g*.12-pit*.08+(1-m)*sm(.10,.3,e2)*.16;c=ramp(i*.60+g*.2+fi*.2,(104,98,90),(134,126,114),(162,154,140));c=mu(c,1-m,.55);li=sm(.62,.74,fb(16,sd+36,4))*sm(.4,.7,f);c=c*(1-li[...,None]*.4)+np.array((150,152,116))*li[...,None]*.4;rough=.93;ns=7.5
    elif name=='shingle': # split oak shingles gone silver
        m,i,fx,fy=bricks(14,10,sd,.03,.014);gr=fb(60,sd+4,4,U,V,3);sp=sm(.84,.96,rdg(40,sd+5,2,U,V,3));h=(.20+.55*fy)*m+.20*i+gr*.12-sp*.12;c=ramp(i*.5+gr*.35+fi*.15,(74,68,62),(112,106,98),(150,145,136))*((.55+.45*m)*(.74+.26*fy))[...,None];c=mu(c,sp,.35);ms=sm(.62,.78,f*.55+g*.45);c=c*(1-ms[...,None]*.5)+np.array((84,88,56))*ms[...,None]*.5;rough=.90;ns=6
    elif name=='gravel': # raked in straight furrows
        fu=.5+.5*np.sin(V*2*np.pi*14+(f-.5)*.5);d,e,i=vor(74,sd);h=fu*.45+sm(.6,.1,d)*.35+fi*.1;c=ramp(i*.6+fi*.4,(148,142,130),(182,177,164),(208,204,192));c=mu(c,1-fu,.22);c=mu(c,sm(.12,.0,e),.18);ns=4.5;rough=.95
    elif name=='tile': # glazed wall tile, hand dipped, a few crazed
        m,i,fx,fy=bricks(8,16,sd,.035,.0015);cz=sm(.90,.98,rdg(26,sd+5,3))*(i>.72);h=m*(.70+.05*i)+f*.06-cz*.05;c=ramp(i*.75+fi*.25,(206,206,204),(230,230,228),(246,246,244));c=c*m[...,None]+np.array((128,124,116))*(1-m[...,None]);c=mu(c,cz,.22);dr=sm(.60,.80,fb(18,sd+7,4,U,V,2));c=mu(c,dr*m,.10);rough=.16+.10*i+.6*(1-m);ns=2.4
    elif name=='corrugated': # sheet iron, paint going, rust coming from the laps
        w=.5+.5*np.sin(U*2*np.pi*16);lap=sm(.02,.0,np.abs(V-.5));ru=sm(.52,.74,fb(9,sd+3,5,U,V,4)*.7+fi*.3+lap*.16);h=w*.8+fi*.06+lap*.12;c=ramp(f*.5+fi*.5,(176,178,180),(214,215,216));c=c*(1-ru[...,None])+ramp(fi*.6+g*.4,(96,52,32),(146,84,50))*ru[...,None];c=mu(c,1-w,.20);rough=.46+.42*ru;ns=5
    elif name=='ash': # wind-combed grit over clods, with charred flecks
        rp=fb(9,sd+3,3,U+(f-.5)*.25,V,26);cl,e_,ci=vor(20,sd+5);fk=sm(.80,.93,fb(70,sd+6,2));h=rp*.42+g*.28+sm(.5,.1,cl)*.22*ci+fi*.12;c=ramp(rp*.40+g*.30+fi*.30,(44,42,42),(74,70,69),(108,102,98),(134,127,120));c=mu(c,fk,.55);rough=.95;ns=3.4
    elif name=='basalt': # a face of standing columns: long flutes, cross joints at odd heights, stained and chipped
        r_=np.random.default_rng(sd);n_=7;ww=np.cumsum(1+.5*(r_.random(n_)-.5));ww=np.r_[0,ww/ww[-1]];uu=(U+(fb(5,sd+90,3)-.5)*.012)%1;k_=np.clip(np.searchsorted(ww,uu.ravel(),'right').reshape(uu.shape)-1,0,n_-1);fx=(uu-ww[k_])/(ww[k_+1]-ww[k_]);nj=r_.integers(3,6,n_);of=r_.random(n_);yy=(V+of[k_])*nj[k_]+.05*np.sin(fx*3.1);fy=yy-np.floor(yy);jid=np.random.default_rng(sd+1).random((n_,64))[k_,np.floor(yy).astype(int)%nj[k_]]
        ed=np.minimum(fx,1-fx)*2;fc=np.where(fx<.34,.55+.9*fx,np.where(fx<.70,.86,.86-1.1*(fx-.70)));jo=sm(.0,.045,np.minimum(fy,1-fy));gr=sm(.0,.16,ed);h=gr*(.35+.45*fc+.14*jid)*(.72+.28*jo)+fi*.07+g*.05;c=ramp(jid*.35+fc*.35+fi*.2+g*.1,(38,37,41),(62,60,64),(90,86,88),(116,109,106));c=mu(c,1-gr,.70);c=mu(c,1-jo,.5);c=mu(c,sm(.55,.8,fb(10,sd+7,3,U,V,2)),.25);rough=.72+.2*fi;ns=8
    elif name=='obsidian': # black glass, broken in shells
        d1,e1,i1=vor(6,sd,U+(f-.5)*.10,V+(g-.5)*.05);d2,e2,i2=vor(13,sd+5);sh=.5+.5*np.sin((d1*26+f*7));h=i1*.45+d1*.35+i2*.10+sh*.035*sm(.02,.12,e1);c=ramp(i1*.5+d1*.5+fi*.12,(13,12,17),(26,24,33),(48,44,60));c=mu(c,sm(.05,.0,e1),.5);c=c+np.array((40,36,52))*(sm(.03,.0,e1)*sm(.45,.7,g))[...,None];rough=.10+.16*i2+.25*sm(.05,0,e1);ns=5
    elif name=='felrock': # split slabs. The splits are the lowest thing in the height channel: that is where the ground shines through
        d1,e1,i1=vor(5,sd,U+(fb(7,sd+3,4)-.5)*.16,V+(fb(7,sd+4,4)-.5)*.16);d2,e2,i2=vor(13,sd+6,U+(g-.5)*.07,V+(f-.5)*.07);ck=sm(.0,.075,e1);c2=sm(.0,.06,e2)*.5+.5;h=np.clip(.10+ck*(.42+.26*i1)*(.70+.30*c2)+fi*.10+g*.10*ck,0,1);h=np.where(e1<.05,h*(.25+15*e1),h);c=ramp(i1*.40+fi*.30+g*.30,(46,46,43),(72,73,66),(101,100,90),(126,122,110));c=mu(c,1-ck,.72);c=mu(c,1-c2,.40);rough=.88;ns=7
    elif name=='sinew': # what grows over the rock afterwards: cords and membranes
        w1=U+(fb(4,sd+3,4)-.5)*.30;st=rdg(7,sd+4,5,w1,V+(f-.5)*.12,3);s2=rdg(19,sd+9,4,w1,V,7);pt=sm(.30,.08,vor(11,sd+12)[0]);h=st*.60+s2*.25+f*.12-pt*.22;c=ramp(st*.65+s2*.2+fi*.15,(38,22,30),(76,38,48),(122,64,70),(166,108,98));c=c*(1-pt[...,None]*.5)+np.array((66,74,30))*pt[...,None]*.5;rough=.42+.3*fi;ns=7
    elif name=='hellsteel': # beaten plate, seams, square rivets, heat bloom
        m,i,fx,fy=bricks(3,4,sd,.028,.002);rv=np.minimum(np.abs(fx-.5)-.40,.0)+0;px,py=np.abs(fx-.5),np.abs(fy-.5);rx=sm(.030,.016,np.hypot(np.abs(px-.43)*1.33,np.abs(py-.40)));ry=sm(.030,.016,np.hypot(np.abs(((fx*5)%1)-.5)*.27,np.abs(py-.40)));dn=vor(17,sd+4)[0];sc_=sm(.80,.95,rdg(30,sd+8,3,U,V+(f-.5)*.2,5));h=m*(.48+.10*i)+sm(.5,.1,dn)*.07+np.maximum(rx,ry)*.30*m-sc_*.05;c=ramp(i*.3+fi*.3+g*.4,(44,43,49),(72,69,74),(104,98,98));c=mu(c,1-m,.7);hb_=sm(.55,.78,f);c=c*(1-.35*hb_[...,None])+np.array((92,66,52))*.35*hb_[...,None];c=c*(1+.5*np.maximum(rx,ry)*m)[...,None];rough=.38+.35*g;ns=5
    elif name=='clinker': # skin on slow lava: ropes and rafts, black on top, open underneath
        d1,e1,i1=vor(7,sd,U+(fb(6,sd+3,4)-.5)*.14,V+(fb(6,sd+4,4)-.5)*.14);rp=.5+.5*np.sin((V+.10*np.sin(U*6.283*(1+0))+.12*(f-.5)+i1)*6.283*19);ck=sm(.0,.10,e1);h=np.clip(ck*(.40+.22*i1+.16*rp*ck)+fi*.12+g*.10*ck,0,1);h=np.where(e1<.05,h*(.2+16*e1),h);c=ramp(i1*.3+rp*.2+fi*.25+g*.25,(28,25,26),(48,43,43),(74,66,63),(98,87,80));c=mu(c,1-ck,.65);rough=.80+.12*fi;ns=7
    elif name=='holystone': # pale ashlar with gold run into the joints
        m,i,e,tl=ashlar(5,3,sd,.007,.002,.28,.0015);v1=rdg(4,sd+3,5,U+(g-.5)*.12,V);h=m*(.66+.06*i)+f*.05+(1-m)*.46;c=ramp(i*.45+f*.25+fi*.30,(206,198,182),(228,221,206),(243,238,226));c=mu(c,sm(.80,.97,v1),.16);gd=np.array((206,160,78))*(.75+.5*g[...,None]);c=c*m[...,None]+gd*(1-m[...,None]);rough=.40+.2*g-.12*(1-m);ns=2.6
    elif name=='loam': # broken earth: clods with crumbs between, a few stones pressed in, dead stalks
        d1,e1,i1=vor(9,sd,U+(g-.5)*.09,V+(f-.5)*.09);d2,e2,i2=vor(27,sd+3,U+(fi-.5)*.02,V);d3,e3,i3=vor(17,sd+6);cl=sm(.02,.34,e1)*(.55+.45*i1);cr=sm(.05,.30,e2)*(.4+.6*i2);st=sm(.46,.30,d3*(1+.7*(1-i3))+(g-.5)*.9+(fi-.5)*.25)*(i3>.72);b,i=blades(sd,260,.07,1,3.1,.7);h=np.maximum(cl*.42+cr*.22+fi*.13+g*.10,st*(.62+.2*i3));h=np.maximum(h,(b>.02)*.62*(b>.0))
        c=ramp(cl*.35+cr*.25+g*.2+fi*.25,(52,42,33),(88,72,55),(118,99,76),(142,122,96));sc=ramp(np.mod(i3*13.7,1),(98,94,88),(126,120,110),(152,146,134))*(.8+.35*fi[...,None]);c=c*(1-st[...,None])+sc*st[...,None];k=((b>.02)&(st<.5))[...,None];c=np.where(k,ramp(i,(116,98,66),(168,146,102)),c);ns=8
    elif name=='moss': # cushions grown into one another, furred all over; no edges anywhere
        cu=fb(6,sd,3,U+(g-.5)*.05,V+(f-.5)*.05);c2=fb(17,sd+4,3);fz=fb(70,sd+7,3);b,i=blades(sd,9000,.013,1,3.1,.6);b2,i2=blades(sd+5,500,.045,1,3.1,.8);dm=sm(.28,.72,cu);d2=sm(.30,.70,c2);h=dm*.42+d2*.26+b*.20+fz*.14;up=b2>.05;h=np.where(up,np.maximum(h,.62+.2*b2),h)
        c=ramp(dm*.34+d2*.26+b*.30+(fz-.5)*.35+.05,(34,36,20),(66,76,36),(104,116,54),(146,154,80),(190,190,120));c=np.where(up[...,None],ramp(i2,(110,84,54),(168,140,92)),c);ns=9;rough=.95
    elif name=='crack': # mud or clay that dried: plates with curled rims, a finer net inside them
        w1,w2=U+(fb(9,sd+3,4)-.5)*.07,V+(fb(9,sd+4,4)-.5)*.07;d1,e1,i1=vor(6,sd,w1,w2);d2,e2,i2=vor(15,sd+5,w1,w2);k1=sm(.0,.07,e1);k2=sm(.0,.045,e2);rim=sm(.30,.06,e1)*k1;h=k1*(.46+.14*i1+.20*rim)*(.74+.26*k2)+fi*.06+g*.07;c=ramp(i1*.3+rim*.3+g*.25+fi*.2,(120,104,82),(158,140,112),(190,174,144),(214,200,172));c=mu(c,1-k1,.66);c=mu(c,(1-k2)*k1,.34);ns=8
    elif name=='scree': # flakes of broken stone, big ones lying on small ones, each tipped its own way
        h=fi*.12+g*.10;c=ramp(fi*.6+g*.4,(66,62,58),(98,92,85))
        for n_,p_,z_ in((30,.0,.22),(17,.25,.38),(9,.52,.56),(5,.72,.74)):
            wu,wv=U+(g-.5)*.02,V+(f-.5)*.02;d1,e1,i1=vor(n_,sd+n_,wu,wv);an=i1*61.;tl=(np.cos(an)*np.sin(U*n_*2*np.pi*.0+d1*2)+np.sin(an)*(d1-.4));m=sm(.05,.11,e1)*(np.mod(i1*7.3,1)>p_);hh=z_+.10*tl+.05*fi+.08*np.mod(i1*3.1,1);cc=ramp(np.mod(i1*5.7,1)*.55+fi*.25+tl*.25,(84,80,75),(120,114,106),(154,148,138),(180,174,162));cc=mu(cc,sm(.20,.06,e1),.32);w=(m*(hh>h))[...,None];c=c*(1-w)+cc*w;h=np.where(m>.5,np.maximum(h,hh*m),h*(1-.25*m))
        ns=8;rough=.86
    elif name=='litter': # what broad trees let fall, in every state from bright to earth
        b,i=blades(sd,2100,.052,7,3.1,.55);b2,i2=blades(sd+9,420,.05,6,3.1,.5);t_,ti=blades(sd+3,120,.16,1,3.1,.3);h=np.maximum(b*.72,0)+fi*.10;up=b2>.55;h=np.where(up,np.maximum(h,b2*.95),h);i=np.where(up,i2,i);c=ramp(np.mod(i*9.1,1),(74,54,36),(112,78,46),(148,102,56),(128,84,58),(172,134,80));c=c*(.55+.62*np.clip(h,0,1))[...,None];c=np.where((h<.16)[...,None],ramp(g,(44,36,28),(70,56,42)),c);k=t_>.05;h=np.where(k,np.maximum(h,.80),h);c=np.where(k[...,None],ramp(ti,(84,68,52),(120,102,80)),c);ns=5
    elif name=='heath': # low wiry stuff: heather, lichen and crowberry on thin soil
        b,i=blades(sd,5200,.030,1,3.1,1.1);d1,e1,i1=vor(8,sd+2,U+(g-.5)*.16,V+(f-.5)*.16);cu=sm(.0,.5,e1)*(.5+.5*i1);d3,_,i3=vor(46,sd+8);bl=sm(.42,.20,d3)*(i3>.60)*(cu>.35);h=b*.44+cu*.34+fi*.10+bl*.22;c=ramp(cu*.4+b*.42+(i-.5)*.2,(38,32,26),(76,66,46),(108,98,64),(142,130,92));li=sm(.60,.72,fb(11,sd+36,4));c=c*(1-li[...,None]*.5)+np.array((170,172,150))*li[...,None]*.5*(.5+.7*b[...,None]);c=c*(1-bl[...,None]*.6)+np.array((150,96,122))*bl[...,None]*.6;ns=6;rough=.95
    elif name=='needles': # the floor of a pine wood: needles, scales, a cone or two, twigs
        b,i=blades(sd,11500,.036,1,3.1,.25);t_,ti=blades(sd+3,90,.15,2,3.1,.5);d3,_,i3=vor(13,sd+5);cn=sm(.30,.22,d3)*(i3>.86);h=b*.55+g*.22+fi*.08;h=np.where(t_>.05,np.maximum(h,.55+.3*t_),h);h=np.maximum(h,cn*(.75+.2*fb(60,sd+7,2)));c=ramp(np.mod(i*5.3,1)*.7+b*.35,(62,44,30),(98,68,42),(134,96,60),(160,122,78));c=np.where((t_>.05)[...,None],ramp(ti,(70,58,48),(108,92,76)),c);c=c*(1-cn[...,None])+ramp(fb(60,sd+7,2),(58,42,32),(120,90,64))*cn[...,None];ns=5
    elif name=='peat': # black wet ground with roots standing out of it, rotted leaves, and water in the low places
        low=fb(4,sd+1,4);rt=rdg(3,sd+3,4,U+(g-.5)*.10,V+(f-.5)*.10);r2=rdg(7,sd+8,4,U+(g-.5)*.07,V+(f-.5)*.05);b,i=blades(sd,700,.05,5,3.1,.6);b2,i2=blades(sd+2,420,.12,1,3.1,.7);ro=np.maximum(sm(.62,.90,rt),sm(.72,.95,r2)*.7);h=low*.42+g*.16+fi*.10;h=np.where(b>.3,h+.10*b,h);h=np.maximum(h,ro*(.62+.2*fb(30,sd+6,2)));h=np.where(b2>.05,np.maximum(h,.55+.15*b2),h);w=sm(.33,.27,h);h=np.maximum(h,.27)
        c=ramp(h,(26,23,19),(52,43,33),(92,76,56),(140,118,88));c=np.where(((b>.3)&(ro<.3))[...,None],ramp(np.mod(i*7.7,1),(60,44,30),(98,74,46))*(.6+.6*b[...,None]),c);c=np.where((b2>.05)[...,None],ramp(i2,(92,78,56),(142,122,86)),c);c=c*(1-.55*w[...,None]);ns=8;rough=.92-.80*w
    elif name=='marble': v1=rdg(3,sd+3,6,U+(f-.5)*.3,V+(g-.5)*.12);v2=rdg(6,sd+13,5,U+(g-.5)*.2,V);h=.5+f*.05;c=ramp(f*.6+g*.4,(216,212,205),(238,235,229));c=mu(c,sm(.72,.97,v1),.42);c=mu(c,sm(.80,.98,v2),.20);rough=.24+.18*g;ns=.5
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
    # the low plants (shaders/cover.gdshader): each grows up from the middle of the lower edge
    if kind=='frond': # bracken: side fronds in pairs, each set with leaflets, air between them
        leaf(128,255,-np.pi/2,248,2.2,.42)
        for i,q in enumerate(np.linspace(.10,.985,21)):
            for s in(-1,1):
                L=104*(1-q)**.62*(.35+.65*min(1,q*4.5));a=-np.pi/2+s*(1.22-.35*q);x0,y0=128,255-q*246;leaf(x0,y0,a,L,1.3,.5)
                for w in np.linspace(.08,.97,max(4,int(L/5))):
                    for s2 in(-1,1): leaf(x0+np.cos(a)*L*w,y0+np.sin(a)*L*w,a+s2*1.05,(4.+7.5*(1-w))*(.6+.4*(1-q)),2.3,.62+.30*q+.08*r.random(),.8)
    if kind=='heather':
        for k in range(17):
            a=-np.pi/2+(k-8)*.085+r.normal()*.05;L=150+96*r.random();x0=128+(k-8)*3.2;leaf(x0,254,a,L,1.5,.30)
            for w in np.linspace(.16,.99,int(L/4.4)):
                bl=w>.42;c=x0+np.cos(a)*L*w;d=254+np.sin(a)*L*w;leaf(c,d,a+r.choice([-1,1])*(.7+.5*r.random()),(8. if bl else 6.)*(1.15-.5*w),(3.1 if bl else 1.3),(.74+.26*r.random()) if bl else .36+.1*r.random(),.7)
    if kind=='clover':
        for k in range(15):
            a=-np.pi/2+(k-7)*.13+r.normal()*.06;L=90+140*r.random();x0=128+(k-7)*4;x1,y1=x0+np.cos(a)*L,254+np.sin(a)*L;leaf(x0,254,a,L,1.4,.38);b0=r.random()*6.28
            for j in range(3): leaf(x1,y1,b0+j*2.094,17+8*r.random(),8.5,.60+.34*r.random(),.55)
    if kind=='twigs': # dry, wiry, nearly bare
        def grow(x,y,a,L,w,n_):
            leaf(x,y,a,L*1.12,w,.45+.2*r.random());x1,y1=x+np.cos(a)*L,y+np.sin(a)*L
            if n_:
                for s in(-1,1): grow(x+np.cos(a)*L*(.55+.4*r.random()),y+np.sin(a)*L*(.55+.4*r.random()),a+s*(.25+.45*r.random()),L*(.62+.2*r.random()),w*.72,n_-1)
            elif r.random()<.8: leaf(x1,y1,a+r.normal()*.8,8,2.8,.85)
        for k in range(6): grow(128+(k-2.5)*5,254,-np.pi/2+(k-2.5)*.17,66+30*r.random(),2.3,4)
    if kind=='dock': # broad leaves with veins and torn edges
        leaf(128,254,-np.pi/2,250,2.6,.5,1.)
        u=(254-yy)/250;v=(xx-128-6*np.sin(u*3));wd=52*np.sin(np.pi*np.clip(u,0,1)**.8)*(.92+.08*np.sin(u*47))*(1-.10*np.abs(np.sin(u*23+np.sign(v))));m=(u>.10)&(u<1)&(np.abs(v)<wd);vn=np.abs(((u*13-np.abs(v)*.055)%1)-.5)<.07;s=(.72-.16*np.sign(v)*.5+.18*u)*(1-.20*vn)*(1-.25*(np.abs(v)<2.2))*(.93+.07*np.cos((u*13-np.abs(v)*.055)*6.28));im[m]=np.stack([s,s,s,np.ones_like(s)],-1)[m]
    if kind=='plume': # tall grasses gone to seed
        for k in range(9):
            a=-np.pi/2+(k-4)*.10+r.normal()*.04;L=190+52*r.random();x0=128+(k-4)*4
            for w in np.linspace(0,1,34): aa=a+(k-4)*.05*w*w;leaf(x0+np.cos(aa)*L*w,254+np.sin(aa)*L*w,aa,9,.9+.8*(1-w),.50)
            for w in np.linspace(.66,1,24): aa=a+(k-4)*.05*w*w;leaf(x0+np.cos(aa)*L*w,254+np.sin(aa)*L*w,aa+r.choice([-1,1])*.45,14*(1.25-w),2.6,.78+.22*r.random())
        for k in range(26): a=-np.pi/2+r.normal()*.42;leaf(128+r.normal()*13,254,a,90+90*r.random(),2.6,.34+.3*r.random(),.6)
    if kind=='nettle': # an upright stem with toothed leaves in pairs, smaller and lighter towards the top
        for k,x0,h_ in((0,128,1.),(1,92,.72),(2,166,.80)):
            a=-np.pi/2+(x0-128)*.0035;L=244*h_;leaf(x0,254,a,L,2.2,.42)
            for q in np.linspace(.14,.98,9):
                for s in(-1,1):
                    c,d=x0+np.cos(a)*L*q,254+np.sin(a)*L*q;aa=a+s*(1.25-.5*q);l_=(46*(1-q)+13)*h_;leaf(c,d,aa,l_,l_*.23,.56+.38*q,.62)
                    for w in np.linspace(.2,.85,6): leaf(c+np.cos(aa)*l_*w,d+np.sin(aa)*l_*w,aa+s*.9,l_*.26*(1-w*.5),2.,.56+.38*q);leaf(c+np.cos(aa)*l_*w,d+np.sin(aa)*l_*w,aa-s*.9,l_*.26*(1-w*.5),2.,.50+.38*q)
    if kind=='sedge':
        for k in range(46):
            a0=-np.pi/2+r.normal()*.34;L=(150+95*r.random());x,y=128+r.normal()*9,254;cv=(a0+np.pi/2)*1.6+r.normal()*.25;sh=.42+.5*k/46
            for w in np.linspace(0,1,26): aa=a0+cv*w*w;leaf(x,y,aa,L/26*1.7,2.9*(1-w)**.6+.35,sh*(.7+.4*w),.5);x+=np.cos(aa)*L/26;y+=np.sin(aa)*L/26
    a=im[...,3]>0;f=im[a][:,:3].mean(0);im[~a,:3]=f;return (np.clip(im,0,1)*255).astype('u1')
LOW=['frond','heather','clover','twigs','dock','plume','nettle','sedge'] # in this order in shaders/cover.gdshader
def cover(): Image.fromarray(np.hstack([card(k,i+31) for i,k in enumerate(LOW)])).save(GAME+'/textures/cover.png')
# the last row: eight of the dark ones over again in light grey, so that what is painted in teal or cream comes out teal or cream. Made from the finished atlas
LIGHT=dict(ashlar='castle',flags='flagstone',boards='planks',slates='slate',bricks='brick',crag='cliff',scales='rooftile',cinders='clinker',palebark='junglebark',paleroot='bark',lightmoss='mossrock',lightrock='redrock',lightthatch='thatch',lightshingle='shingle',lightcobble='cobble',lightearth='dirt')
def light():
    for nm in('albedo','nra'):
        f=f'{GAME}/textures/atlas_{nm}.png';a=np.array(Image.open(f).convert('RGBA'));n=-(-len(LAYERS)//8)*S;o=np.zeros((n,8*S,4),'u1');o[:min(n,len(a))]=a[:n]
        for k,q in LIGHT.items():
            i,j=LAYERS.index(q),LAYERS.index(k);c=o[(i//8)*S:(i//8+1)*S,(i%8)*S:(i%8+1)*S].copy()
            if nm=='albedo':
                l=(c[...,:3]/255.)**2.2;g=l@np.array([.3,.5,.2]);m=g.mean();hue=l/np.maximum(g,1e-4)[...,None];v=.64*np.clip(g/m,0,9)**.85;v=np.minimum(v,.70+.25*np.tanh((v-.70)/.25)*(v>.70)) if k!='cinders' else .60*np.clip(g/m,.05,1.6)**.5
                c[...,:3]=np.clip((v[...,None]*(1+(hue-1)*.18)),0,1)**(1/2.2)*255
            o[(j//8)*S:(j//8+1)*S,(j%8)*S:(j%8+1)*S]=c
        Image.fromarray(o).save(f+'.new.png');os.replace(f+'.new.png',f)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(make,[q for q in LAYERS if q not in LIGHT]))
    for k,nm in enumerate(('albedo','nra')):
        at=np.zeros((-(-len(LAYERS)//8)*S,8*S,4),'u1')
        for i,x in enumerate(res): at[(i//8)*S:(i//8+1)*S,(i%8)*S:(i%8+1)*S]=x[k]
        Image.fromarray(at).save(f'{GAME}/textures/atlas_{nm}.png')
    light()
    K=['broad','pine','fern','palm','bigleaf','flower','vine','bloom'];Image.fromarray(np.hstack([card(k,i+5) for i,k in enumerate(K)])).save(GAME+'/textures/cards.png')
    cover()
    a=Image.open(GAME+'/textures/atlas_albedo.png').convert('RGB').resize((1600,1000));c=Image.open(GAME+'/textures/cards.png');q=np.array(c).astype(float);y=np.arange(q.shape[0]);q[...,3]*=np.clip(np.minimum(y,q.shape[0]-1-y)/14.-.25,0,1)[:,None];c=Image.fromarray(q.astype(np.uint8));c.save(GAME+'/textures/cards.png');b=Image.new('RGB',(1600,1200),(40,60,90));b.paste(a);c=c.resize((1600,200));b.paste(c,(0,1000),c);b.save(CACHE+'/tex.png')
