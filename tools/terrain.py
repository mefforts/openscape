"""Bakes the island: height, ground-cover weights and a map image.
Erosion amplifies the last bit of every float, so another compiler grows another island. The land in game/world is therefore kept as it is, and only what
is derived from it gets rebuilt; pass --reshape to erode it anew (then rerun layout.py, farlight.py and flight.py, and read the test results closely)."""
from common import *
import ctypes,subprocess,zlib,sys
from PIL import Image
KEEP='--reshape' not in sys.argv and os.path.exists(GAME+'/world/height.bin')
win=os.name=='nt';so=CACHE+('/erode.dll' if win else '/erode.so'); subprocess.check_call(([sys.executable,'-m','ziglang','cc'] if win else ['gcc'])+['-O3','-ffast-math','-shared',*([] if win else ['-fPIC']),'-o',so,ROOT+'/tools/erode.c',*([] if win else ['-lm'])]); lib=ctypes.CDLL(so)
rng=np.random.default_rng(7)
ax=(np.arange(N)+.5)*CELL-SIZE/2; X,Z=np.meshgrid(ax,ax); X=X.astype('f4');Z=Z.astype('f4')
def vnoise(x,z,seed):
    g=np.random.default_rng(seed).random((256,256),dtype='f4'); xi=np.floor(x).astype(int); zi=np.floor(z).astype(int); fx=x-xi; fz=z-zi
    fx=fx*fx*fx*(fx*(fx*6-15)+10); fz=fz*fz*fz*(fz*(fz*6-15)+10); a=lambda i,j:g[(zi+j)&255,(xi+i)&255]
    return (a(0,0)*(1-fx)+a(1,0)*fx)*(1-fz)+(a(0,1)*(1-fx)+a(1,1)*fx)*fz
def fbm(scale,oct=6,seed=0,ridge=False,x=X,z=Z):
    s=0;amp=1;t=0;f=1/scale;w=1
    for o in range(oct):
        c,si=np.cos(o*.6),np.sin(o*.6); n=vnoise((x*c-z*si)*f+17*o,(x*si+z*c)*f+31*o,seed+o)
        if ridge: n=(1-np.abs(2*n-1))**2; n=n*np.clip(w,0,1); w=n*2
        s=s+n*amp;t+=amp;amp*=.5;f*=2.03
    return s/t
def dist(p): return np.hypot(X-p[0],Z-p[1])
def polydist(pts):
    c=catmull(pts,4); from_=np.full(X.shape,1e9,'f4'); idx=np.zeros(X.shape,'i4')
    for i,(px,pz) in enumerate(c):
        x0=int((px+SIZE/2-190)/CELL);z0=int((pz+SIZE/2-190)/CELL);sl=np.s_[max(z0,0):max(z0+190,0),max(x0,0):max(x0+190,0)]
        d=np.hypot(X[sl]-px,Z[sl]-pz);m=d<from_[sl];from_[sl][m]=d[m];idx[sl][m]=i
    return from_,idx,c
wx=(fbm(420,4,50)-.5)*260; wz=(fbm(420,4,60)-.5)*260; Xw,Zw=X+wx,Z+wz
r=np.hypot(Xw/1.02,Zw*.98); r=r+(fbm(760,5,77)-.5)*820*smooth(900,1700,r)*smooth(1500,900,X)*1.0+(fbm(170,4,78)-.5)*150; coast=smooth(1900,1560,r)
land=5+coast*18+(fbm(620,5,1)-.45)*46*coast+(fbm(130,4,9)-.5)*9*coast
# mountains: a northern wall that throws spurs toward the lake
mm=smooth(-620,-1250,Zw+.12*np.abs(X+300))*smooth(2000,1500,r)*smooth(1000,300,X-.0)
ridge=fbm(900,8,20,True,Xw,Zw); mount=mm*(90+ridge*760+fbm(260,5,28,True)*120)
h=land+mount
# western jungle: steep karst hills
jm=smooth(860,420,np.hypot(X-JUNGLE[0],(Z-JUNGLE[1])*.9)+wx*.5)
karst=smooth(.52,.70,fbm(230,4,33))*(48+fbm(90,4,37)*62); h+=jm*karst*smooth(2000,1650,r)
# mesas
me=smooth(720,380,np.hypot(X-MESA[0],Z-MESA[1])+wz*.6); mn=fbm(330,5,44); steps=smooth(.50,.545,mn)*62+smooth(.585,.62,mn)*52+smooth(.66,.69,mn)*38
h+=me*(steps+16)
h=np.where(coast<.999,h*coast-34*(1-coast),h).astype('f4')
# heartland relief: tablelands that break off in ragged scarps, hollows between them, and a few authored heights
lw=np.clip((1-mm*1.4)*(1-jm*.8)*(1-me*1.3),0,1)*coast; tn=fbm(470,5,301,False,X+wx*.7,Z+wz*.7)+(fbm(46,4,302)-.5)*.055; soft=fbm(210,3,303) # soft: where a scarp has collapsed into a slope you can walk
def step(a,H_): wd=.010+.085*smooth(.50,.64,soft); return smooth(a-wd,a+wd,tn)*H_
sc=step(.455,15)+step(.555,19)+step(.645,17); h+=lw*(sc-13+(fbm(190,4,304)-.5)*34)
sd_=dist((-172,176))+(fbm(75,4,305)-.5)*84+(fbm(24,3,308)-.5)*16; sw_=10+95*smooth(-.35,.95,((X+172)*.75+(Z-176)*.66)/(dist((-172,176))+1)); h=np.where(dist(SPAWN)<360,h*(1-smooth(300,150,dist(SPAWN)))+22*smooth(300,150,dist(SPAWN)),h); h+=19*smooth(88+sw_,88-sw_*.45,sd_) # the overlook you wake up on
vd=np.hypot((X+385)*1.15,(Z+175)*.8)+(fbm(130,4,306)-.5)*110; vk=smooth(300,150,vd); h=h*(1-vk)+(11+(fbm(150,4,307)-.5)*13)*vk # the king's valley, between the overlook and the crag
for (hx,hz,hr,hh) in ((330,-190,120,34),(-40,232,64,9),(180,820,130,30),(-700,880,110,26)): d_=dist((hx,hz))+(fbm(60,4,int(hx)+900)-.5)*40; h+=hh*smooth(hr,hr*.18,d_)*(.75+.25*smooth(hr*.62,hr*.5,d_)) # tors
scm=np.clip(np.hypot(*np.gradient(sc))*.5,0,1)*lw
mask=np.clip(mm+jm*.6+me*.45+scm*.55+.14,0,1).astype('f4'); flow=np.zeros_like(h)
fp=ctypes.POINTER(ctypes.c_float); P=lambda a:a.ctypes.data_as(fp)
h=np.ascontiguousarray(h,dtype='f4');mask=np.ascontiguousarray(mask,dtype='f4');h0=h.copy()
KEEP or lib.erode(P(h),P(mask),P(flow),N,900000,ctypes.c_float(CELL)); lib.thermal(P(h),P(mask),N,10,ctypes.c_float(CELL),ctypes.c_float(1.5))
h=np.maximum(h,h0-9-70*mm-14*me-20*jm)
def flat(cx,cz,y,inner,outer,sq=False,nz=0):
    global h
    d=(np.maximum(np.abs(X-cx),np.abs(Z-cz)) if sq else dist((cx,cz)))+nz; m=smooth(outer,inner,d); h=h*(1-m)+y*m; return m
subm=flat(*SUBURB,SUBURB_Y,165,260)
cdist=city_dist(X[::4,::4],Z[::4,::4]);cdist=np.asarray(Image.fromarray(cdist.astype('f4')).resize((N,N),Image.BILINEAR)); citym=smooth(26+90*smooth(1200,700,X)+70*smooth(1000,1300,X),25,cdist-1); h=h*(1-citym)+CITY_Y*citym; subm=subm*(1-citym)
# castle crag: sheer sides, flat crown
cd=np.maximum(np.abs(X-CASTLE[0]),np.abs(Z-CASTLE[1]-0)) ; cd=cd*.6+dist(CASTLE)*.4+(fbm(60,4,80)-.5)*26
h=np.where(cd<260,np.maximum(h,(CASTLE_Y-14)*smooth(250,142,cd)),h); m=smooth(142,128,cd); h=h*(1-m)+CASTLE_Y*m; castm=m
# bedrock: steep ground is cut into strata, so hills end in ledges and faces rather than domes
gz_,gx_=np.gradient(h,CELL);sl_=np.hypot(gx_,gz_)
for _ in range(3): sl_=(sl_+np.roll(sl_,2,0)+np.roll(sl_,-2,0)+np.roll(sl_,2,1)+np.roll(sl_,-2,1))/5
S_=6.2+5.5*fbm(260,3,311)+7*mm; q_=h/S_+(fbm(88,4,312)-.5)*2.6+(X*.0021+Z*.0013); fr=q_-np.floor(q_); st_=(np.floor(q_)+smooth(.28,.62,fr))*S_-(q_*S_-h)
tw=smooth(.24,.55,sl_)*(1-castm)*(1-me)*(.35+.65*smooth(.40,.55,fbm(140,3,313)))*(1-smooth(.02,.25,mm)); h=h*(1-tw)+st_*tw
# no needle-pointed hills in canyon country: anything too narrow to carry a caprock has long since worn away
def _mm(a,r,f):
    for ax in(0,1):
        o=a.copy();k=1
        while k<=r: o=f(o,f(np.roll(a,k,ax),np.roll(a,-k,ax)));k+=1
        a=o
    return a
_op=_mm(_mm(h,11,np.minimum),11,np.maximum)
for _ in range(2): _op=(_op+np.roll(_op,2,0)+np.roll(_op,-2,0)+np.roll(_op,2,1)+np.roll(_op,-2,1))/5
_op=_op+2.4*(fbm(46,3,323)-.5);_ow=smooth(.15,.45,me)*(1-castm);h=h*(1-_ow)+np.minimum(h,_op)*_ow
# Embermesa: caprock, cliff, talus, cliff. Beds of uneven thickness, with buttresses and alcoves cut into every face
_mb=h+(fbm(34,3,321)-.5)*15*smooth(.30,.8,sl_)+(X*.010-Z*.006); _bd=np.cumsum(np.r_[-60,np.random.default_rng(4).uniform(9,21,24)]); _k=np.clip(np.searchsorted(_bd,_mb.ravel())-1,0,23).reshape(h.shape); _a=_bd[_k];_t=(_bd[_k+1]-_a);_f=np.clip((_mb-_a)/_t,0,1)
_g=.30*_f/.42*(_f<.42)+(.30+.60*smooth(.42,.60,_f))*(_f>=.42)+.10*np.clip((_f-.60)/.40,0,1); _s=_a+_g*_t-(_mb-h); _tm=smooth(.22,.50,sl_)*smooth(.35,.75,me)*(1-smooth(84,125,h)); h=h*(1-_tm)+_s*_tm
# water bodies
rd,ri,rc=polydist(RIVER); w=17+np.clip(ri/len(rc),0,1)*26+(fbm(70,3,90)-.5)*10
bank=smooth(w+85,w+4,rd); h=h*(1-bank)+np.minimum(h,3.2+rd*.03)*bank; bed=smooth(w+5,w*.35,rd); h=np.minimum(h,h*(1-bed)-6.5*bed)
def basin(c,R,depth,seed):
    global h
    d=dist(c)+(fbm(110,4,seed)-.5)*R*.7; b=smooth(R+120,R,d); h=h*(1-b)+np.minimum(h,3+np.maximum(d-R,0)*.09)*b; k=smooth(R+6,R*.35,d); h=h*(1-k)-depth*k
basin(LAKE,150,15,95); basin(LAGOON,92,9,97)
# plunge pool under the falls, spilling into the lagoon through a gap in the beach
_pe=np.hypot((X+1180)/21,(Z-538)/15.5);_pc=np.hypot((X+1181+4*np.sin((Z-540)*.09))/9.5,np.clip(np.maximum(545-Z,Z-584),0,None)/8);_pk=np.maximum(smooth(1.22,.62,_pe),smooth(1.35,.55,_pc)*.8);h=np.minimum(h,h*(1-_pk)-4.6*_pk)
jr,_,_=polydist([LAGOON,(-1260,820),(-1240,1000),(-1330,1200),(-1400,1500)]); b=smooth(60,13,jr); h=h*(1-b)+np.minimum(h,2.5)*b; k=smooth(15,5,jr); h=np.minimum(h,h*(1-k)-4*k)
# waterfall cliff on the lagoon's north shore
wf=smooth(75,40,np.hypot((X+1180)*.8,(Z-478)*1.35)+(fbm(40,3,99)-.5)*18); h=h*(1-wf)+np.maximum(h,57)*wf
notch=smooth(8,3,np.abs(X+1180))*smooth(440,455,Z)*smooth(560,520,Z)*wf; h-=notch*2.5
# city canal to the bay
ca=smooth(17,13,np.abs(X-CITY[0]-50))*smooth(CITY[1]-160,CITY[1]-150,Z)*smooth(CITY[0]-60,CITY[0]-40,X); h=np.minimum(h,h*(1-ca)-7*ca)
bay=smooth(1010,1120,Z+(fbm(200,3,71)-.5)*70)*smooth(700,960,X+(fbm(240,3,72)-.5)*300); h=h*(1-bay)+np.minimum(h,-9)*bay
# roads: grade along the spline, blend into the land
road=np.zeros_like(h)
for name,pts in ROADS.items():
    d,i,c=polydist(pts); gi=np.clip(((c+SIZE/2)/CELL).astype(int),0,N-1); prof=np.maximum(h[gi[:,1],gi[:,0]],3.4)
    if name=='castle': prof[-22:]=CASTLE_Y; prof[-150:-22]=np.linspace(prof[-150],CASTLE_Y,128)
    if name=='east':
        b=np.hypot(c[:,0]-BRIDGE[0],c[:,1]-BRIDGE[1])<62; prof[b]=8.0
    k=41 if name!='mesa' else 85; prof=np.convolve(np.pad(prof,k//2,'edge'),np.ones(k)/k,'valid')
    if name=='castle': prof[-12:]=CASTLE_Y
    y=prof[i]; mk=smooth(26,5,d)
    if name=='castle': wd_=smooth(3.,9.,prof[i]-h); mk=mk*(1-wd_)+smooth(9.5,7.,d)*wd_ # where the road stands proud of the land it is a walled causeway, not a bank
    if name=='east': mk=mk*smooth(24,44,np.abs(X-BRIDGE[0])+ (np.abs(Z-BRIDGE[1])>60)*99) if True else mk
    mk*=1-citym; h=h*(1-mk)+y*mk; rw=(4.6,2.0) if name!='lane' else (5.5,2.6);road=np.maximum(road,smooth(rw[0]+.9*subm,rw[1]+.6*subm,d+(fbm(9,3,120)-.5)*3.4*(1-subm))*smooth(10,14,cdist))
for sx_,sz_,_,sr_ in SITES.values():
    if sr_: d_=dist((sx_,sz_));y_=np.median(h[d_<sr_]);m=smooth(sr_*1.7,sr_*.85,d_)*(1-road);h=h*(1-m)+y_*m
h=h+(fbm(16,3,130)-.5)*.7*(1-np.maximum.reduce([citym,castm,subm,road]))
# the tomb: a level court before it, and a notch in the cliff for the cut rock to sit in
_c,_s=np.cos(TOMB_YAW),np.sin(TOMB_YAW);_x,_z=X-TOMB[0],Z-TOMB[1];_u=_x*_s+_z*_c;_v=_x*_c-_z*_s;_near=(abs(_u)<200)&(abs(_v)<160)
_cl=smooth(-36,-50,_u)*smooth(75,45,abs(_v))*smooth(-120,-95,_u);h=np.where(_near,np.maximum(h,h*(1-_cl)+(TOMB_Y+62+(n0:=fbm(40,3,181)-.5)*26)*_cl),h)
_sd=smooth(33,42,abs(_v))*smooth(62,48,abs(_v))*smooth(6,-8,_u)*smooth(-70,-50,_u);h=np.maximum(h,h*(1-_sd)+(TOMB_Y+44+n0*22)*_sd)
_ct=np.where(_u>-6,smooth(38+10*n0,27+10*n0,abs(_v))*smooth(92,68,_u),smooth(39,33,abs(_v))*smooth(-44,-38,_u));h=h*(1-_ct)+TOMB_Y*_ct
h=np.round(h*128)/128; h=h.astype('f4')
if KEEP: h=np.frombuffer(zlib.decompress(open(GAME+'/world/height.bin','rb').read()),'<f4').reshape(N,N).copy()
gz,gx=np.gradient(h,CELL); slope=np.hypot(gx,gz)
# ground cover: A = grass, forest, jungle, redrock ; B = sand, dirt path, paving, snow
n1=fbm(150,4,140); n2=fbm(24,4,150)
forest=smooth(.47,.56,n1+.10*smooth(900,300,dist((-330,-120))))*(1-jm)
snow=smooth(105,200,h+(n1-.5)*130+(n2-.5)*50+np.clip(-900-Z,0,400)*.12)*smooth(1.7,1.0,slope)*(1-castm)*(1-me*.9)*(1-jm)
sand=np.maximum(smooth(3.6,1.4,h+(n2-.5)*2.4),0); redr=me
path=np.maximum(road,smooth(.66,.74,n2)*.55*smooth(.25,.7,slope));_in=smooth(1500,1150,np.hypot(X,Z))*smooth(-900,-650,X)*(1-me);path=np.maximum(path,sand*_in*.9);sand=sand*(1-_in) # inland banks are mud and shingle, not beach
path=path*(1-.62*smooth(.4,.9,me)) # in canyon country a road is only paler, harder red
A=np.stack([np.ones_like(h),forest,jm,redr],-1); B=np.stack([sand*(cdist>15),path,np.maximum(cdist<15,castm>.9).astype('f4'),snow],-1)
A[...,0]=np.clip(1-forest-jm-redr,0,1)
_c,_s=np.cos(.35),np.sin(.35);_x,_z=X+1140.,Z-380.;_lx,_lz=_x*_c-_z*_s,_x*_s+_z*_c # temple floor and forecourt
B[...,2]=np.maximum(B[...,2],np.clip((25.5-np.maximum(abs(_lx),abs(_lz)))/2,0,1));B[...,1]=np.maximum(B[...,1],.85*np.clip((7-abs(_lx))/3,0,1)*np.clip((_lz-24)/3,0,1)*np.clip((74-_lz)/8,0,1))
# the castle ward: earth trodden into the lanes, turf creeping back along the walls
_x,_z=X-CASTLE[0],Z-CASTLE[1];_dn,_tf=np.zeros_like(h),np.zeros_like(h);_ed=(n2-.5)*1.1+(fbm(9,3,171)-.5)*1.3
for x,z,rx,rz in((-79,70,4,14),(-79,54,4,8),(-70,79.5,10,3.4),(-50,83,13,3.2),(-79,30,4,10),(-79,-30,4.4,14),(-70,57.5,9,3),(79,76,4,10),(62,84,16,3.2),(80,-36,4.4,17),(-57,9,5,13),(-55,46,5,10),(58,64,5,9),(-46,68,12,10)): _dn=np.maximum(_dn,smooth(1.25,.55,np.hypot((_x-x)/rx,(_z-z)/rz)+_ed*.55))
for x0,z0,x1,z1 in((-94,18,-93,92),(-94,-60,-93,-14),(-92,96.5,-30,97.5),(30,96.5,92,97.5),(93,64,94,96),(93,-60,94,-18),(-76,74.5,-62,75),(-74,63,-63,63.5),(63,67.5,76,68),(63,78.5,76,79),(-60,-72,60,-70)): _tf=np.maximum(_tf,smooth(3.4,.8,np.hypot(np.maximum(np.maximum(x0-_x,_x-x1),0),np.maximum(np.maximum(z0-_z,_z-z1),0))+_ed*2.2))
_dn*=castm;_tf*=castm;B[...,2]*=(1-.92*_dn)*(1-_tf);B[...,1]=np.maximum(B[...,1]*(1-_tf),_dn*.95*(1-_tf));A[...,0]=np.maximum(A[...,0],_tf)
# gravel walks on the suburb green: one round, three in to the bandstand
_x,_z=X-512.,Z-588.;_r=np.hypot(_x,_z);_w=smooth(2.3,.9,abs(_r-30.))
for _a in(.5,2.45,4.3): _al=_x*np.sin(_a)+_z*np.cos(_a);_w=np.maximum(_w,smooth(2.0,.7,abs(_x*np.cos(_a)-_z*np.sin(_a)))*(_al>5)*(_al<30.5))
B[...,1]=np.maximum(B[...,1],_w*.95*subm)
B[...,1]=np.maximum(B[...,1],_ct*(_u>-2)*.35*(n2>.5));B[...,0]=np.maximum(B[...,0],_ct*.32*smooth(.45,.65,fbm(14,3,182)))
os.makedirs(GAME+'/world',exist_ok=True)
def save(name,a):
  if not KEEP: open(f'{GAME}/world/{name}.bin','wb').write(zlib.compress(a.tobytes(),9))
save('height',h); q=lambda a:(np.clip(a,0,1)*255+.5).astype('u1'); save('cover_a',q(A)); save('cover_b',q(B))
_d=((A[...,0]+A[...,1]+A[...,2]+A[...,3]*.3)*(1-B.max(-1).clip(0,1))>.06)&(h>.5);_m=_d.reshape(512,4,512,4).any((1,3));_m=_m|np.roll(_m,1,0)|np.roll(_m,1,1);save('grassmap',(_m*255).astype('u1'))
np.savez(CACHE+'/terrain.npz',h=h,slope=slope,A=A.astype('f4'),B=B.astype('f4'),flow=flow,road=road,city=citym,sub=subm,cast=castm,jungle=jm,mesa=me,river=rd,cdist=cdist)
# map
lx=np.clip(.55+(-gx*.6-gz*.6)*.45,.15,1.15)[...,None]; C=lambda *c:np.array(c,'f4')
col=A[...,:1]*C(118,142,72)+A[...,1:2]*C(66,98,56)+A[...,2:3]*C(38,104,62)+A[...,3:4]*C(178,98,62)
rk=smooth(.75,1.2,slope)[...,None]; col=col*(1-rk)+rk*(C(116,110,108)*(1-A[...,3:4])+C(150,74,46)*A[...,3:4])
for i,c in enumerate([(214,194,142),(158,128,90),(96,98,112),(238,243,250)]): col=col*(1-B[...,i:i+1])+B[...,i:i+1]*C(*c)
col*=lx; dw=smooth(0,-14,h)[...,None]; wat=C(70,150,160)*(1-dw)+C(20,54,92)*dw; col=np.where(h[...,None]<0,wat,col)
np.save(CACHE+'/map_base.npy',np.clip(col,0,255).astype('u1')) # layout.py inks the towns and roads over this
print('height',h.min(),h.max(),'land km2',(h>0).mean()*SIZE**2/1e6)
for k,p in dict(spawn=SPAWN,castle=CASTLE,city=CITY,suburb=SUBURB,ringA=RING_A,ringB=RING_B).items(): print(k,h[int((p[1]+SIZE/2)/CELL),int((p[0]+SIZE/2)/CELL)])
