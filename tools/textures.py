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
    if name in('grass','jungle','thatch'):
        n,l,w=dict(grass=(5200,.09,2),jungle=(1800,.10,6),thatch=(3800,.22,2))[name];b,i=blades(sd,n,l,w,.7 if name!='thatch' else .12,.8 if name!='thatch' else .1);h=b*.85+f*.15;ns=5
        pal=dict(grass=((38,58,24),(84,116,44),(128,152,66),(166,176,92)),jungle=((18,40,24),(36,84,44),(66,122,56),(112,150,70)),thatch=((74,54,28),(142,110,58),(186,152,88),(216,188,124)))[name];c=ramp(b*.62+i*.22+(f-.5)*.5,*pal);rough=.82-.1*i
    elif name=='forest':
        d,e,i=vor(26,sd);d2,e2,i2=vor(17,sd+3);leaf=np.where(i2>.45,sm(.42,.1,d2)*(.5+.5*i2),0);leaf=np.maximum(leaf,sm(.45,.1,d)*i*.7);h=leaf*.6+f*.4
        c=ramp(f*.6+g*.4,(44,32,20),(86,64,38));lc=ramp(np.where(leaf>.3,i2,i),(70,78,34),(126,92,40),(158,96,42),(92,60,34));k=sm(.12,.3,leaf)[...,None];c=c*(1-k)+lc*k
    elif name=='redrock':
        s=fb(3,sd,5,U,V+f*.06,22);h=s*.7+g*.3;c=ramp(s*.8+g*.2,(118,52,32),(182,92,52),(206,124,74),(226,162,108));ns=6
    elif name=='sand':
        w=.5+.5*np.sin((V*14+(f-.5)*3.2+U*2)*2*np.pi);h=w*.5+f*.5;c=ramp(w*.3+f*.5+fi*.2,(180,150,102),(220,196,146),(238,220,176));ns=2.2;rough=.88
    elif name=='dirt':
        d,e,i=vor(30,sd);st=sm(.36,.20,d*(1+.9*(1-i)))*(i>.74);h=f*.5+g*.25+st*.5;c=ramp(f*.6+g*.4,(82,58,38),(128,94,62),(160,126,88));c=c*(1-st[...,None])+ramp(np.mod(i*13.7,1),(92,76,60),(118,102,86),(142,128,112))*st[...,None]
    elif name in('pavers','flagstone','castle','plasterbrick'):
        nx,ny,mt,wb,pal=dict(pavers=(6,6,.05,.002,((98,100,112),(126,128,138),(150,152,158))),flagstone=(4,5,.06,.014,((92,88,84),(128,122,112),(156,150,138))),castle=(5,8,.10,.012,((104,98,92),(142,134,122),(176,168,150))))[name]
        m,i,_,_=bricks(nx,ny,sd,mt,wb);chip=sm(.62,.75,g)*.35;h=m*(.62+.25*i+.2*f)-chip*m*.4;c=ramp(i*.55+f*.35+fi*.1,*pal)*(.42+.58*m[...,None])
        if name=='castle': mo=sm(.58,.72,f)*sm(1,.4,m*.6);c=c*(1-mo[...,None]*.55)+np.array((78,88,52))*mo[...,None]*.55
        rough=.86-.18*i*(name=='pavers');ns=5
    elif name=='snow': h=f*.8+fi*.2;c=ramp(f*.7+fi*.3,(214,226,244),(238,244,252),(255,255,255));ns=1.6;rough=.55+.3*fi
    elif name in('cliff','mossrock','ore','ring'):
        d,e,i=vor(5,sd,U+(f-.5)*.25,V+(g-.5)*.12,8);cr=sm(0,.10,e);st=fb(4,sd+5,5,U,V+f*.1,18);h=cr*(.4+.4*i)+st*.35+g*.1;ns=6
        pal=dict(cliff=((82,78,80),(126,120,118),(164,156,148)),mossrock=((78,80,74),(118,118,108),(150,148,134)),ore=((62,58,66),(98,92,100),(130,122,128)),ring=((196,186,170),(224,216,200),(240,234,222)))[name];c=ramp(i*.4+st*.6,*pal)*(.62+.38*cr[...,None])
        if name=='mossrock': m=sm(.45,.62,f*.7+g*.3)[...,None];c=c*(1-m)+ramp(g,(62,86,34),(112,134,56))*m;h=h+m[...,0]*.15
        if name=='ring': gl=np.exp(-(e/.03)**2)[...,None];c=c*(1-gl*.7)+np.array((196,150,70))*gl*.7;rough=.42+.2*g-.2*gl[...,0];ns=2.5
    elif name=='planks':
        n=6;ro=np.floor(U*n).astype(int);fx=U*n-ro;o=np.random.default_rng(sd).random(n)[ro];gr=fb(24,sd+4,4,U,(V+o)%1,3);ed=sm(.0,.05,np.minimum(fx,1-fx));vv=(V+o)%1;ed=ed*sm(0,.006,np.minimum(vv,1-vv));h=ed*(.6+.3*gr);c=ramp(gr*.7+o*.35,(76,50,30),(126,86,52),(164,120,76))*(.35+.65*ed[...,None]);rough=.72+.15*gr
    elif name in('bark','junglebark'):
        d,e,i=vor(9 if name=='bark' else 5,sd,U+(f-.5)*.1,V+(g-.5)*.05,3 if name=='bark' else 2);h=sm(0,.28,e)*.7+g*.3;pal=((44,32,24),(92,70,50),(134,108,80)) if name=='bark' else ((66,58,46),(116,104,82),(152,140,112));c=ramp(h*.8+fi*.2,*pal);ns=7
        if name=='junglebark': m=sm(.5,.65,f)[...,None]*.7;c=c*(1-m)+np.array((74,98,48))*m
    elif name in('slate','rooftile'):
        m,i,fx,fy=bricks(8,10,sd,.03,.004);cv=np.sin(fx*np.pi)**.5 if name=='rooftile' else 1;h=(.25+.6*fy)*m*cv+.1*i;pal=((52,62,82),(78,92,114),(108,122,140)) if name=='slate' else ((126,54,36),(170,82,52),(198,116,74));c=ramp(i*.7+g*.3,*pal)*((.45+.55*m)*(.7+.3*fy))[...,None];rough=.55+.25*i;ns=6
    elif name=='plaster': cr=sm(.02,.0,vor(4,sd,U+f*.2,V+g*.1)[1]);h=f*.4+fi*.3-cr*.4;c=ramp(f*.7+fi*.3,(204,194,176),(232,224,208),(246,240,228))*(1-.25*cr[...,None]);ns=1.6
    elif name=='concrete':
        jx=np.minimum(U%.5,.5-U%.5);jy=np.minimum(V%.5,.5-V%.5);j=sm(0,.006,np.minimum(jx,jy));h=f*.3+fi*.2+j*.4;streak=fb(24,sd+7,3,U,V,2);c=ramp(f*.4+fi*.15+streak*.45,(128,130,136),(166,168,172),(196,196,196))*(.6+.4*j[...,None]);ns=2.5;rough=.78
    elif name=='asphalt': h=fi*.7+f*.3;cr=sm(.03,0,vor(3,sd,U+f*.3,V+g*.2)[1]);c=ramp(fi*.6+f*.4,(44,45,50),(70,71,77),(96,96,100))*(1-.5*cr[...,None]);h=h-cr*.4;rough=.80-.25*sm(.5,.7,f);ns=2.5
    elif name=='paint': sc=sm(.70,.78,g*.6+fi*.4);h=.6+fi*.05-sc*.15;c=ramp(f,(224,224,226),(246,246,248))*(1-.45*sc[...,None]);rough=.38+.35*sc+.1*f;ns=1.5
    elif name=='brushed': b=fb(3,sd,4,U,V,128);h=b*.3+f*.2;c=ramp(b*.6+f*.4,(168,172,180),(206,210,216));rough=.30+.25*b;ns=.8
    elif name=='fabric': a=np.sin(U*2*np.pi*64);b=np.sin(V*2*np.pi*64);h=(np.where((np.floor(U*64)+np.floor(V*64))%2>0,np.abs(a),np.abs(b)))*.6+f*.4;c=ramp(h*.7+f*.3,(196,196,196),(240,240,240));ns=2;rough=.95
    elif name=='gold': d,e,i=vor(10,sd);h=sm(0,.5,d)*.4+f*.4;c=ramp(f*.6+i*.4,(212,160,70),(246,206,112));rough=.25+.25*g;ns=1.4
    elif name=='leather': d,e,i=vor(34,sd);h=sm(0,.2,e)*.5+f*.5;c=ramp(h*.6+f*.4,(168,168,168),(226,226,226));rough=.6+.2*f;ns=2.5
    elif name in('feather','fur'):
        b,i=blades(sd,900 if name=='feather' else 5000,.13 if name=='feather' else .08,8 if name=='feather' else 1,.22,.15);h=b;c=ramp(b*.6+i*.4,(150,150,150),(214,214,214),(246,246,246));ns=4;rough=.8
    elif name=='skin': h=fi*.3+f*.4;c=ramp(f*.7+fi*.3,(228,222,218),(248,244,240));rough=.55;ns=.6
    elif name=='glassdark': h=f*.05;c=ramp(f,(34,42,54),(48,58,72));rough=.06+.05*f;ns=.2
    h=(h-h.min())/(np.ptp(h)+1e-6);gx=(np.roll(h,-1,1)-np.roll(h,1,1))*ns;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*ns;l=np.sqrt(gx*gx+gy*gy+1)
    bl=sum(np.roll(np.roll(h,a,0),b,1) for a in(-6,0,6) for b in(-6,0,6))/9;ao=np.clip(1-(bl-h)*1.6,.35,1);R=np.clip(np.broadcast_to(rough,h.shape)+(1-h)*.06,.04,1)
    q=lambda *a:(np.clip(np.stack(a,-1),0,1)*255+.5).astype('u1');return q(c[...,0]/255,c[...,1]/255,c[...,2]/255,h),q(.5-gx/l*.5,.5+gy/l*.5,R,ao)
def card(kind,seed):
    """painted alpha cards for foliage: 256px each"""
    n=256;r=np.random.default_rng(seed);im=np.zeros((n,n,4));yy,xx=np.mgrid[0:n,0:n].astype(float)
    def leaf(cx,cy,a,L,W,shade,pw=1.):
        dx=xx-cx;dy=yy-cy;u=(dx*np.cos(a)+dy*np.sin(a))/L;v=(-dx*np.sin(a)+dy*np.cos(a))/W;p=np.sin(np.pi*np.clip(u,0,1)**pw);m=(u>0)&(u<1)&(np.abs(v)<p);s=shade*(.72+.4*u)*(1-.22*(np.abs(v)<.10))*(1-.12*np.sign(v));im[m]=np.stack([s,s,s,np.ones_like(s)],-1)[m]
    if kind=='broad':
        for k in range(120): a=r.random()*6.283;d=96*np.sqrt(r.random());leaf(128+d*np.cos(a),128+d*np.sin(a),a+r.normal()*.7,24+14*r.random(),8+4*r.random(),.55+.45*k/120)
    if kind=='pine':
        for t in np.linspace(0,1,34):
            for s in(-1,1): leaf(128,240-t*215,-np.pi/2+s*(1.15-.5*t),20+88*(1-t)**.8,3.4,.6+.4*r.random())
            leaf(128,240-t*215,-np.pi/2+r.normal()*.5,22,3,.8)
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
    if kind=='flower':
        leaf(128,255,-np.pi/2,140,2.5,.35)
        for k in range(8): leaf(128,96,k*np.pi/4+.2,62,17,.85+.15*(k%2))
        d=np.hypot(xx-128,yy-96)<15;im[d]=(1.,.78,.3,1)
    if kind=='vine':
        leaf(128,2,np.pi/2,252,3,.4)
        for t in np.linspace(.03,.94,19): leaf(128,6+t*230,np.pi/2+r.choice([-1,1])*(.7+.5*r.random()),40+22*r.random(),13,.6+.4*r.random())
    if kind=='bloom':
        for k in range(110): a=r.random()*6.283;d=98*np.sqrt(r.random());leaf(128+d*np.cos(a),128+d*np.sin(a),r.random()*6.28,17,8,.72+.28*k/110)
    a=im[...,3]>0;f=im[a][:,:3].mean(0);im[~a,:3]=f;return (np.clip(im,0,1)*255).astype('u1')
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex: res=list(ex.map(make,LAYERS))
    for k,nm in enumerate(('albedo','nra')):
        at=np.zeros((4*S,8*S,4),'u1')
        for i,x in enumerate(res): at[(i//8)*S:(i//8+1)*S,(i%8)*S:(i%8+1)*S]=x[k]
        Image.fromarray(at).save(f'{GAME}/textures/atlas_{nm}.png')
    K=['broad','pine','fern','palm','bigleaf','flower','vine','bloom'];Image.fromarray(np.hstack([card(k,i+5) for i,k in enumerate(K)])).save(GAME+'/textures/cards.png')
    a=Image.open(GAME+'/textures/atlas_albedo.png').convert('RGB').resize((1600,800));c=Image.open(GAME+'/textures/cards.png');q=np.array(c).astype(float);y=np.arange(q.shape[0]);q[...,3]*=np.clip(np.minimum(y,q.shape[0]-1-y)/7.-.25,0,1)[:,None];c=Image.fromarray(q.astype(np.uint8));c.save(GAME+'/textures/cards.png');q=np.array(c).astype(float);y=np.arange(q.shape[0]);q[...,3]*=np.clip(np.minimum(y,q.shape[0]-1-y)/7.-.25,0,1)[:,None];c=Image.fromarray(q.astype(np.uint8));c.save(GAME+'/textures/cards.png');b=Image.new('RGB',(1600,1000),(40,60,90));b.paste(a);c=c.resize((1600,200));b.paste(c,(0,800),c);b.save(CACHE+'/tex.png')
