"""Bakes the second island: the Vilemarch in the east, where the ground itself has been turned, and the Everkiln in the west, where it burns.
Same scale and same files as terrain.py, on a second tile beside the first: its middle is 4096 m west. The game joins the two when it loads.
As with the first, the land in game/world is kept unless --reshape is given, and only what is derived from it is rebuilt."""
from ground import *
import zlib
from PIL import Image
KEEP='--reshape' not in sys.argv and os.path.exists(GAME+'/world/height2.bin')
_fbm=fbm;os.makedirs(CACHE+'/noise',exist_ok=True)
def fbm(scale,oct=6,seed=0,ridge=False,x=None,z=None): # plain noise fields are kept in the cache: they are most of the time this takes
    if x is not None: return _fbm(scale,oct,seed,ridge,x,z)
    f=f'{CACHE}/noise/{scale}_{oct}_{seed}_{int(ridge)}.npy'
    if os.path.exists(f): return np.load(f)
    a=_fbm(scale,oct,seed,ridge).astype('f4');np.save(f,a);return a
# ---- outline: a bitten, clawed coast, and one long headland reaching for the bridge
wx=(fbm(400,4,1050)-.5)*300; wz=(fbm(400,4,1060)-.5)*300; Xw,Zw=X+wx,Z+wz
r=np.hypot(Xw/1.04,Zw*1.0)+(fbm(620,5,1077)-.5)*760*smooth(800,1600,np.hypot(X,Z))+(fbm(150,4,1078,True)-.4)*210
coast=smooth(1840,1560,r); hd=smooth(250,120,np.hypot(np.maximum(1180-X,0)+np.maximum(X-1530,0),(Z+800)*1.25)+(fbm(90,4,1079)-.5)*110); coast=np.maximum(coast,hd)
kiln=smooth(-60,-560,X+.22*Z+(fbm(380,4,1200)-.5)*520+(fbm(60,3,1201)-.5)*90) # 0 fel, 1 fire
fel=1-kiln
# ---- the Vilemarch: a plain broken into plates, a ring of torn peaks round a sunken throne
C=THRONE;rr=np.hypot(X-C[0],Z-C[1])+(fbm(150,4,1100)-.5)*130; an=np.arctan2(Z-C[1],X-C[0])
gap=lambda a,w:np.exp(-(((an-a+np.pi)%(2*np.pi)-np.pi)/w)**2)
G1,G2=np.arctan2(-900-C[1],1180-C[0]),np.arctan2(330-C[1],-560-C[0]); pas=np.clip(gap(G1,.20)+gap(G2,.20),0,1)
land=7+coast*13+(fbm(560,5,1001)-.45)*40*coast
tn=fbm(360,5,1301,False,X+wx*.6,Z+wz*.6)+(fbm(38,4,1302)-.5)*.05; st=lambda a,H_:smooth(a-.010,a+.010,tn)*H_
land+=fel*(st(.44,16)+st(.54,20)+st(.63,26)-14)+hd*18
teeth=fbm(330,7,1310,True,Xw,Zw); ring=np.exp(-((rr-650)/165)**2)*(1-pas*.97)
far_t=smooth(.60,.74,fbm(520,4,1320))*smooth(700,950,rr)*(1-smooth(260,120,np.abs(Z+800))*(X>600)) # lone clusters of teeth out on the plain
land+=fel*coast*(ring*(70+teeth**1.5*820)+far_t*(20+teeth**1.5*420))
# ---- the Everkiln: a mountain that never went out, and plateaus of cooled columns standing in its overflow
V=KILN;rv=np.hypot(X-V[0],Z-V[1]);av=np.arctan2(Z-V[1],X-V[0]);gul=fbm(1.,5,1400,True,av*2.6+20+rv*.0016,rv*.0032+9)
cone=470*np.clip(1-rv/820,0,1)**1.75+smooth(820,300,rv)*(gul-.5)*95*smooth(70,260,rv); cone=np.where(rv<130,np.minimum(cone,352+(fbm(40,3,1401)-.5)*22),cone); crater=smooth(104,58,rv+(fbm(50,3,1402)-.5)*26); cone=cone*(1-crater)+284*crater
pn_=fbm(300,5,1410,False,Xw,Zw); plate=smooth(.485,.502,pn_)*20+smooth(.555,.57,pn_)*26+smooth(.625,.64,pn_)*38
base=1+plate+(fbm(90,3,1411)-.5)*5*(plate>4)
land=land*(1-kiln)+kiln*(base*coast+4*coast); land=np.maximum(land,land*(1-kiln)+(cone+8)*kiln*coast) # the cone stands on it
h=np.where(coast<.999,land*coast-34*(1-coast),land).astype('f4')
# ---- weather it: gullies on the peaks and on the cone, and little on the plates
mask=np.clip(.10+fel*(ring+far_t)*.45+kiln*smooth(780,600,rv)*smooth(120,170,rv)*.9,0,1).astype('f4'); flow=np.zeros_like(h); h=np.ascontiguousarray(h,dtype='f4');mask=np.ascontiguousarray(mask,dtype='f4');h0=h.copy()
if not KEEP: lib.erode(P(h),P(mask),P(flow),N,700000,ctypes.c_float(CELL)); lib.thermal(P(h),P(mask),N,8,ctypes.c_float(CELL),ctypes.c_float(2.1))
h=np.maximum(h,h0-60)
# cooled basalt stands in columns: every cell takes one height, so an edge is a stair of hexagons
def cells(sz,seed):
    q=np.random.default_rng(seed);jx,jz,rn=(q.random((256,256)).astype('f4') for _ in range(3));u,v=X/sz,Z/sz;i0,j0=np.floor(u).astype(int),np.floor(v).astype(int);bd=np.full(X.shape,9e9,'f4');cx=np.zeros_like(X);cz=np.zeros_like(X);cr=np.zeros_like(X)
    for a in(-1,0,1):
        for b in(-1,0,1):
            i,j=i0+a,j0+b;px=(i+.5+(jx[j&255,i&255]-.5)*.7+.5*(j&1))*1.;pz=j+.5+(jz[j&255,i&255]-.5)*.6;d=(px-u)**2+(pz-v)**2;m=d<bd;bd[m]=d[m];cx[m]=px[m]*sz;cz[m]=pz[m]*sz;cr[m]=rn[j&255,i&255][m]
    return cx,cz,cr
cx,cz,cr=cells(9.,1500);hc=h[np.clip(((cz+SIZE/2)/CELL).astype(int),0,N-1),np.clip(((cx+SIZE/2)/CELL).astype(int),0,N-1)]+(cr-.5)*5.5
cw=kiln*coast*smooth(640,760,rv)*smooth(5,8,h); hexm=smooth(.35,.6,cw); h=h*(1-hexm)+np.maximum(hc,3.)*hexm
# steep fel rock breaks along slanting beds, so every tooth leans the same way
gz_,gx_=np.gradient(h,CELL);sl_=blur(np.hypot(gx_,gz_).astype('f4'),2);S_=13+9*fbm(240,3,1511);q_=(h+X*.42-Z*.16)/S_+(fbm(70,4,1512)-.5)*2.2;fr=q_-np.floor(q_);h+=((np.floor(q_)+smooth(.22,.70,fr))-q_)*S_*smooth(.35,.75,sl_)*fel*(1-pas*.6)
def flat(cx_,cz_,y,inner,outer):
    global h
    m=smooth(outer,inner,dist((cx_,cz_))+(fbm(30,3,int(abs(cx_))+77)-.5)*8); h=h*(1-m)+y*m
# ---- the throne: a basin, a lake of fel in it, a rock in the lake, and two causeways
b=smooth(560,470,rr); h=h*(1-b)+(np.minimum(h,27+(fbm(80,3,1600)-.5)*9))*b
FELY=12.; lk=smooth(336,318,rr)
mesa=smooth(150,136,dist(C)+(fbm(36,3,1601)-.5)*22)
h=h*(1-lk)+np.minimum(h,FELY)*lk; h=h*(1-mesa)+THRONE_Y*mesa
# ---- liquids. Everything that glows is ground lying flat at its own level; the shader makes it move
def pool(cx_,cz_,R,y,seed): # a crater: rim, wall, still surface
    global h
    d=dist((cx_,cz_))+(fbm(26,3,seed)-.5)*R*.35; h=h+smooth(R*2.1,R*1.05,d)*(d>R*.0)*R*.16; k=smooth(R*1.08,R*.90,d); h=h*(1-k)+y*k; return smooth(R*.98,R*.90,d)
felm=smooth(328,320,rr)*(1-smooth(168,156,dist(C)+(fbm(36,3,1601)-.5)*22)); lava=np.zeros_like(h)
r_=np.random.default_rng(1700);POOLS=[]
for k in range(400):
    x,z=(r_.random(2)-.5)*3200;R=14+r_.random()**2*40;i,j=int((x+2048)/2),int((z+2048)/2)
    if len(POOLS)>=26 or fel[j,i]<.9 or coast[j,i]<.98 or not 5<h[j,i]<70 or np.hypot(x-C[0],z-C[1])<760 or np.hypot(x-1500,(z+800))<220 or any(np.hypot(x-a,z-b_)<q+R*2.4 for a,b_,q in POOLS) or any(np.hypot(x-a,z-b_)<R*2.2+q for a,b_,_,q,_ in SITES2.values()) or min(np.hypot(p[:,0]-x,p[:,1]-z).min() for p in(catmull(v,8) for v in ROADS2.values()))<R*2.1+14: continue
    POOLS.append((x,z,R));felm=np.maximum(felm,pool(x,z,R,max(float(h[j,i])-R*.10,3.),int(k)))
for nm,pts in FELRIVERS.items():
    d,i,c=polydist(pts);t=np.clip(i/len(c),0,1);w=9+11*t+(fbm(40,3,1710)-.5)*7;gi=np.clip(((c+SIZE/2)/CELL).astype(int),0,N-1);prof=np.minimum.accumulate(np.minimum(h[gi[:,1],gi[:,0]],FELY+18));prof=np.minimum.accumulate(np.convolve(np.pad(prof,20,'edge'),np.ones(41)/41,'valid'));prof=np.maximum(prof-3.,-3.);y=prof[i]
    k=smooth(w+34,w+2,d);h=h*(1-k)+np.minimum(h,y+np.maximum(d-w,0)*.75)*k;b=smooth(w+1.5,w-1.5,d);h=h*(1-b)+y*b;felm=np.maximum(felm,smooth(w+.5,w-2.5,d)*(h>-1.2))
# cracks in the plates, lit from below
fz=np.abs(fbm(210,4,1720)-.5)+np.abs(fbm(40,3,1721)-.5)*.05; cr_=smooth(.0115,.005,fz)*fel*coast*smooth(6,12,h)*smooth(.5,.25,sl_)*(rr>560)*smooth(70,130,dist((1500,-800)))
# the overflow of the mountain: everything low in the west, four rivers and the crater
LAVY=4.; sea_=kiln*smooth(.985,1.,coast)*smooth(700,760,rv)*(h<8.5); sea_=(blur(sea_.astype('f4'),2)>.55); m=blur(sea_.astype('f4'),2); h=np.where(m>.02,h*(1-smooth(.05,.6,m))+LAVY*smooth(.05,.6,m),h); lava=np.maximum(lava,smooth(.55,.85,m))
lava=np.maximum(lava,smooth(62,54,rv+(fbm(50,3,1402)-.5)*26)); kk=smooth(66,58,rv+(fbm(50,3,1402)-.5)*26); h=h*(1-kk)+284*kk
for nm,pts in LAVARIVERS.items():
    d,i,c=polydist(pts);t=np.clip(i/len(c),0,1);w=7+13*t+(fbm(36,3,1730)-.5)*6;gi=np.clip(((c+SIZE/2)/CELL).astype(int),0,N-1);prof=np.minimum.accumulate(h[gi[:,1],gi[:,0]]);prof[:14]=284.;prof=np.minimum.accumulate(np.convolve(np.pad(prof,6,'edge'),np.ones(13)/13,'valid'));prof=np.maximum(prof-3.5,LAVY);y=prof[i]
    k=smooth(w+26,w+2,d);h=h*(1-k)+np.minimum(h,y+np.maximum(d-w,0)*.8)*k;b=smooth(w+1.5,w-1.5,d);h=h*(1-b)+y*b;lava=np.maximum(lava,smooth(w+.5,w-2.5,d))
# ---- places and the road between them
for nm,(x,z,yaw,R,y) in SITES2.items():
    if R: y_=y if y is not None else float(np.median(h[dist((x,z))<R]));flat(x,z,max(y_,LAVY+3.),R,R*1.45+8);m=smooth(R*1.2,R,dist((x,z)));felm*=1-m;lava*=1-m;cr_*=1-m
road=np.zeros_like(h)
for name,pts in ROADS2.items():
    d,i,c=polydist(pts);gi=np.clip(((c+SIZE/2)/CELL).astype(int),0,N-1);prof=np.maximum(h[gi[:,1],gi[:,0]],LAVY+4.);prof=np.where(np.hypot(c[:,0]-C[0],c[:,1]-C[1])<172,THRONE_Y,prof);k=61;h0,h1=[float(h[gi[e,1],gi[e,0]]) for e in(0,-1)];prof=np.convolve(np.pad(prof,k//2,'edge'),np.ones(k)/k,'valid')
    G=.24;s_=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))];pin=[(0.,h0)] if name!='pilgrim' else [(0.,h0)];pin+=[(s_[-1],h1)] if name!='south' else [];th=np.flatnonzero(np.hypot(c[:,0]-C[0],c[:,1]-C[1])<150);pin+=[(s_[k_],THRONE_Y) for k_ in(th[0],th[-1])] if len(th) else []
    for q in(1,-1): # no steeper than a horse will climb: cut down to the line from every low point
        for k_ in range(1,len(c))[::1]: a_,b_=(k_,k_-1) if q>0 else (len(c)-1-k_,len(c)-k_);prof[a_]=min(prof[a_],prof[b_]+G*abs(s_[a_]-s_[b_]))
    for q0,y0 in pin: prof=np.clip(prof,y0-G*np.abs(s_-q0),y0+G*np.abs(s_-q0))
    prof=np.convolve(np.pad(prof,8,'reflect',reflect_type='odd'),np.ones(17)/17,'valid')
    if len(th): prof[th]=THRONE_Y
    y=prof[i];bank=smooth(8,24,d)*smooth(90,34,d);lim=y+np.maximum(d-8,0)*(.42+.9*fbm(70,3,1741))+(fbm(34,4,1742,True)-.35)*13*bank+(fbm(11,3,1743)-.5)*3*bank;cut=smooth(110,60,d);h=np.where(d<110,h*(1-cut)+np.minimum(h,np.maximum(lim,y))*cut,h);mk=smooth(15,7,d);h=h*(1-mk)+y*mk;felm*=1-smooth(11,8,d);lava*=1-smooth(11,8,d);cr_*=1-smooth(9,6,d);road=np.maximum(road,smooth(6.4,3.2,d+(fbm(9,3,1740)-.5)*3.6))
h=h-cr_*5.5; felm=np.maximum(felm,smooth(.55,.9,cr_)*.95)
h=h+(fbm(15,3,1750)-.5)*.8*(1-np.maximum.reduce([felm,lava,road,mesa]))*(1-hexm)
h[:3]=h[-3:]=-34.;h[:,:3]=h[:,-3:]=-34.
h=(np.round(h*128)/128).astype('f4')
if KEEP: h=np.frombuffer(zlib.decompress(open(GAME+'/world/height2.bin','rb').read()),'<f4').reshape(N,N).copy()
# ---- ground cover. A = ash, broken fel rock, corrupted sinew, basalt ; B = fel, path, paving, lava
gz,gx=np.gradient(h,CELL);slope=np.hypot(gx,gz);n1=fbm(130,4,1800);n2=fbm(22,4,1801)
rock=np.clip(smooth(.28,.55,slope)+smooth(.52,.60,n1)*.8,0,1);vein=smooth(.56,.63,fbm(170,5,1802)+(n2-.5)*.12)*smooth(420,520,rr)
bas=smooth(.35,.65,kiln+(n2-.5)*.4);A=np.stack([(1-rock)*(1-vein),rock*(1-vein),vein,np.zeros_like(h)],-1)*(1-bas)[...,None];A[...,3]=bas
pave=np.maximum.reduce([smooth(R,R-5,dist((x,z))+(n2-.5)*14) for nm,(x,z,yaw,R,y) in SITES2.items() if nm in('landing','kilnhall','throne','firegate')]+[np.zeros_like(h)]);B=np.stack([felm,road*(1-pave),pave,lava],-1)
# ---- light that comes up off the liquid, spread into the air above it: rgb, square-rooted, at 4 m
q2=lambda a:a.reshape(1024,2,1024,2).mean((1,3)).astype('f4')
def spread(m): return np.clip(blur(m,2)*.75+blur(m,7)*.85+blur(m,22)*.80+blur(m,60)*.55,0,1.6)/1.6
gf,gl=spread(q2(np.clip(felm,0,1)*(h>-1))),spread(q2(np.clip(lava,0,1)));glow=np.stack([gf*.20+gl*1.,gf*1.+gl*.34,gf*.10+gl*.05],-1);glow=np.concatenate([np.sqrt(np.clip(glow,0,1)),q2(kiln)[...,None]],-1)
q=lambda a:(np.clip(a,0,1)*255+.5).astype('u1')
def save(name,a): open(f'{GAME}/world/{name}.bin','wb').write(zlib.compress(a.tobytes(),9))
KEEP or save('height2',h);KEEP or save('cover2_a',q(A));KEEP or save('cover2_b',q(B));KEEP or save('glow2',q(glow))
np.savez(CACHE+'/vile.npz',h=h,slope=slope.astype('f4'),A=A.astype('f4'),B=B.astype('f4'),kiln=kiln.astype('f4'),ring=ring.astype('f4'),road=road.astype('f4'),pools=np.array(POOLS))
# ---- for the chart, and for looking at
lx=np.clip(.62+(-gx*.6-gz*.6)*.45,.2,1.2)[...,None];K=lambda *c:np.array(c,'f4');col=A[...,:1]*K(84,82,74)+A[...,1:2]*K(66,72,60)+A[...,2:3]*K(104,54,64)+A[...,3:4]*K(74,58,54)
for i,c in enumerate([(120,235,70),(140,118,98),(120,104,110),(255,120,30)]): m=np.clip(B[...,i:i+1],0,1);col=col*(1-m)*(lx if i==0 else 1)+m*K(*c)
wat=K(58,120,118)*(1-smooth(0,-14,h)[...,None])+K(18,44,72)*smooth(0,-14,h)[...,None];col=np.where((h<0)[...,None]&(B[...,:1]<.3)&(B[...,3:4]<.3),wat,col);np.save(CACHE+'/map_vile.npy',np.clip(col,0,255).astype('u1'));Image.fromarray(np.clip(col,0,255).astype('u1')).resize((1024,1024),Image.LANCZOS).save(CACHE+'/vile.png')
print('height',h.min(),h.max(),'land km2',(h>0).mean()*SIZE**2/1e6,'fel',felm.mean(),'lava',lava.mean(),'pools',len(POOLS))
for k,(x,z,*_) in SITES2.items(): print(k,round(float(h[int((z+2048)/2),int((x+2048)/2)]),1),end='; ')
