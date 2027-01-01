"""Places everything. Output: instances.bin (x y z qx qy qz qw scale) grouped by asset+cell, world.json."""
from common import *
import json,zlib,os
D=dict(np.load(CACHE+'/terrain.npz'));rng=np.random.default_rng(11)
def smp(a,x,z):
    u=np.clip((np.asarray(x)+SIZE/2)/CELL-.5,0,N-1.001);v=np.clip((np.asarray(z)+SIZE/2)/CELL-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);fx=u-i;fz=v-j;return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fz)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fz
H=lambda x,z:smp(D['h'],x,z)
# asset table: cell, view distance, far lod start, impostor start, trunk collision radius, collision: r|mesh|none, gather
A={}
def asset(n,cell,view,far=0,imp=0,r=0,col='',g='',shadow=1): A[n]=dict(cell=cell,view=view,far=far,imp=imp,r=r,col=col,g=g,shadow=shadow)
for n,r in dict(oak_a=.42,oak_b=.55,maple=.42,birch=.25,blossom=.34,pine_a=.42,pine_b=.55,pine_c=.3).items(): asset(n,96,2600,75,240,r,'r','wood')
asset('arch_red',1,2400,190,col='mesh');asset('hoodoo_a',256,1300,95,col='mesh');asset('hoodoo_b',256,900,75,col='mesh')
for n,v in dict(kelp=95,coral_a=60,coral_b=80,coral_c=60).items(): asset(n,48,v,shadow=int(n=='kelp'))
asset('banana',64,380,38,0,.2,'r');asset('heliconia',48,95);asset('orchids',48,75,shadow=0);asset('giantroot',96,700,col='mesh')
asset('temple',4096,2600,330,col='mesh');asset('kingtomb',4096,2800,col='mesh');asset('sleeper',4096,2600,col='mesh');asset('seagate',4096,1500,col='mesh');asset('wreck',4096,1200,col='mesh');asset('ice_shrine',4096,2600,col='mesh');asset('ice_a',256,1100,col='mesh');[asset('watch_'+q,4096,1000,col='mesh') for q in 'abcd'];asset('ice_b',256,600,col='mesh')
asset('kapok',128,2600,66,240,1.35,'r');asset('palm_a',96,900,80,0,.3,'r','wood');asset('palm_b',96,900,80,0,.3,'r','wood');asset('deadtree',96,420,0,0,.36,'r','wood');asset('cactus',64,260,0,0,.35,'r');[asset(n,64,v,shadow=int(n in('prickly','ocotillo'))) for n,v in dict(barrel=80,prickly=110,yucca=95,ocotillo=170,sage=120,sage_b=130,bones=120).items()]
for n,v in dict(fern=70,bigleaf=95,bush=130,berry=90,flowers_a=70,flowers_b=70,flowers_c=70,reeds=110,lily=100,mushrooms=80).items(): asset(n,48,v,shadow=int(n in('bush','bigleaf','berry')))
for n,v in dict(rock_a=260,rock_b=220,rock_c=300,rock_red=300,log=170,stump=120,crag_a=1500,crag_b=1100,crag_red=1500).items(): asset(n,96 if v<400 else 256,v,250 if n[:4]=='crag' else 0,col='mesh')
for n in('ore_gold','ore_azure','ore_ember'): asset(n,96,260,col='mesh',g='ore')
for n,v in dict(shelter=170,scooters=110,terminal=130,roadworks=140,vent=120,rubbish=90,cables=300).items(): asset(n,100,v,col='mesh' if n!='cables' else '',shadow=int(n!='cables'))
_r3=np.random.default_rng(31)
asset('larkwalk',4096,520,col='mesh',shadow=0);asset('ring_seg',256,9000,700,col='mesh');asset('ring_shard',4096,9000,col='mesh')
asset('castle_within',4096,300,110,col='mesh') # the carved work inside the throne hall
for n in('castle_walls','castle_hall','castle_library','castle_west','castle_tower','castle_court','castle_spires','castle_garden','castle_terrace','castle_village','castle_market','castle_front'): asset(n,4096,3200,0 if n=='castle_library' else 360,col='mesh')
for n,v in dict(bridge=1600,ruin_ring=600,ruin_wall=350,camp=250).items(): asset(n,4096,v,col='mesh')
for i in 'abcdefghij': asset('tw_'+i,1,4500,150,0,0,'mesh')
ROOMS={(-1,0):(1,-1),(-4,-1):(1,1),(1,-4):(-1,-1),(2,3):(1,1),(-2,4):(1,1),(4,2):(-1,1),(-5,0):(1,-1),(2,1):(-1,1)} # the lots with doors that open, each in place of a row of old houses
LOTS=['lot_row_a','lot_row_b','lot_row_c','lot_garage','lot_market','lot_theatre','lot_shrine','lot_court','lot_site','lot_clock','lot_park','lot_plaza','lot_pods']
for n in LOTS+["lot_rooms"]: asset(n,1,3000 if n in('lot_site','lot_clock','lot_pods') else 1500,150,col='mesh')
for n,v in dict(block=900,block_b=900,block_c=900,quay=500,canalbridge=900,grocery=190,mono_track=1300,house_a=480,house_b=480,house_c=480).items(): asset(n,1 if n[:5]!='block' else 256,v,col='mesh')
for n,v in dict(lamp=330,signal=200,vending=110,stall=150,bench=110,bin=80,hydrant=70,streettree=300,holo_0=350,holo_1=350,holo_2=350,holo_3=350,fence=170,mailbox=100,swing=140,hedge=170,yardlamp=240).items(): asset(n,100,v,col='mesh' if n in('lamp','vending','stall','bench','streettree','hedge') else '')
for n in 'abcd': asset('car_'+n,100,260,38,col='mesh')
for n,v in dict(rn_chapel=1500,rn_tower=1900,rn_arcade=1100,rn_gate=1100,colossus=2600,greatsword=1700,aq_full=1900,aq_stub=1900,aq_pier=1900).items(): asset(n,4096 if n[:2]!='aq' else 256,v,col='mesh')
for n,v in dict(bluff_a=1300,bluff_b=1700,bluff_c=700).items(): asset(n,256,v,400 if n!='bluff_c' else 260,col='mesh')
for n,v in dict(mourner=420,wayshrine=260,graves_a=240,graves_b=240,drywall=230,drywall_b=230,battlefield=200).items(): asset(n,96,v,col='mesh' if n!='battlefield' else '')
for n in('mourner_b','mourner_c','mourner_d','mourner_e'): asset(n,96,420,col='mesh')
for n in('wayshrine_b','wayshrine_c'): asset(n,96,260,col='mesh')
for n in('rampart','rampart_b','rampart_c','rampart_d','rampart_e','rampart_f'): asset(n,256,1500,col='mesh')
for n,v in dict(sidewalk=200,driveway=170,lanedash=150).items(): asset(n,96,v,col='mesh' if n!='lanedash' else '',shadow=0)
for n in 'ramen flowers records robots bakery arcade tailor lobby garage blank'.split(): asset('fr_'+n,100,150,col='mesh')
for n,v in dict(ck_noodle=170,ck_kiosk=170,ck_phone=110,ck_courier=120,ck_fountain=260,ck_sign_a=380,ck_sign_b=380,ck_sign_c=380,ck_sign_d=380).items(): asset(n,100,v,col='mesh' if n in('ck_noodle','ck_kiosk','ck_phone','ck_fountain') else '')
for n,v in dict(rk_drain=60,rk_manhole_a=80,rk_manhole_b=80,rk_stud=130,rk_expansion=110,rk_bollard=170,rk_island=260).items(): asset(n,100,v,col='mesh' if n in('rk_bollard','rk_island') else '',shadow=int(n in('rk_bollard','rk_island')))
for n,v in dict(cw_a=1900,cw_b=1900,cw_c=1900,cw_tower=3200,cw_gate=2400,cw_sluice=2400).items(): asset(n,256,v,col='mesh')
for n,v in dict(bandstand=600,duckpond=420,ringfall=1400,watertower=1500,playset=260,allotment=220,shed=260,washline=130,picnic=150,stepping=110,lanecorner=190,waking=260,oldpave_a=230,oldpave_b=210,oldpave_c=170,crown_a=95,crown_b=95).items(): asset(n,96 if v<700 else 4096,v,col='mesh' if n not in('washline','stepping','oldpave_a','oldpave_b','oldpave_c','crown_a','crown_b') else '',shadow=int(n!='stepping' and n[:3] not in('old','cro')))
for n in('bluff_red','bluff_red_b'): asset(n,256,2000,480,col='mesh')
for n in('fig_a','fig_b'): asset(n,128,2600,51,195,.55 if n=='fig_a' else .4,'r','wood')
asset('elder',1,2600,160,520,1.7,'r');asset('gnarltree',96,900,70,0,.45,'r','wood')
I={n:[] for n in A}
def quat(yaw,ux=0,uz=0): # yaw then lean toward surface normal
    y=np.asarray(yaw)/2;q=np.stack([0*y,np.sin(y),0*y,np.cos(y)],-1);t=np.stack([np.asarray(uz)/2+0*y,0*y,-np.asarray(ux)/2+0*y,1+0*y],-1);t/=np.linalg.norm(t,axis=-1,keepdims=True);a,b=t,q
    x1,y1,z1,w1=a.T;x2,y2,z2,w2=b.T;return np.stack([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2],-1)
def put(n,x,z,yaw=0.,s=1.,y=None,sink=0.,lean=0.):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));yy=H(x,z) if y is None else np.broadcast_to(y,x.shape);e=2.;ux=(H(x-e,z)-H(x+e,z))/(2*e)*lean;uz=(H(x,z-e)-H(x,z+e))/(2*e)*lean;s=np.broadcast_to(s,x.shape);yaw=np.broadcast_to(yaw,x.shape)
    I[n].append(np.column_stack([x,yy-sink*s,z,quat(yaw,ux,uz),s]))
def jit(step,x0=-2000,x1=2000,z0=-2040,z1=2000):
    gx,gz=np.meshgrid(np.arange(x0,x1,step),np.arange(z0,z1,step));gx=gx.ravel()+rng.random(gx.size)*step*.95;gz=gz.ravel()+rng.random(gz.size)*step*.95;return gx,gz
def vn(x,z,sc,seed):
    g=np.random.default_rng(seed).random((128,128));u=(x/sc)%128;v=(z/sc)%128;i=u.astype(int);j=v.astype(int);f=u-i;h=v-j;f=f*f*(3-2*f);h=h*h*(3-2*h);a=lambda p,q:g[(j+q)%128,(i+p)%128];return (a(0,0)*(1-f)+a(1,0)*f)*(1-h)+(a(0,1)*(1-f)+a(1,1)*f)*h
KEEP=[(TOMB[0]+np.sin(TOMB_YAW)*q,TOMB[1]+np.cos(TOMB_YAW)*q,r_) for q,r_ in((-20,46),(16,40),(45,32),(70,26))]+[(SPAWN[0],SPAWN[1],15),(BRIDGE[0],BRIDGE[1],62),(CASTLE[0],CASTLE[1],152),(512,585,72)]+[(x,z,33) for x,z in catmull(ROADS['lane'],9.)]+[(x,z,31) for x,z in catmull(ROADS['east'],9.) if x>415]+[(x,z,dict(colossus=58,elder=46,chapel=40,arcade=34,sword=24,gate=16,gate2=16,field1=26,field2=26).get(k,18)) for k,(x,z,_,_) in SITES.items()]
CW=catmull(ROADS['castle'],9.);KEEP+=[(x,z,9.5) for x,z in CW]+[(-379,-97,9),(-385,-105,8),(-1172,508,24),(-1142,476,24),(-1116,450,20),(-1180,592,31),(-92,-196,12),(-100,-180,12)] # nothing grows across the king's road
CAMP=(-178.,172.);RUINS=[(-820,-180),(620,-420),(-700,900)];WALLS=[]
FALLEN=[(-60,395,14,-.5,1.),(-930,-420,10,.9,.9),(360,-420,6,2.1,1.),(-360,860,5,1.2,1.)]
def clear(x,z,pad=0):
    m=smp(D['city'],x,z)<.9
    for a,b,r in KEEP: m&=np.hypot(x-a,z-b)>r+pad
    for a,b in RUINS: m&=np.hypot(x-a,z-b)>13+pad
    for a,b in WALLS: m&=np.hypot(x-a,z-b)>8+pad
    return m&(smp(D['road'],x,z)<.05)
def scatter(step,names,prob,smin,smax,sink=.05,lean=0.,pad=0.,p=None,ss=0.):
    x,z=jit(step);h=H(x,z);ok=(h>1.2);x,z,h=x[ok],z[ok],h[ok];sl=smp(D['slope'],x,z);pr=prob(x,z,h,sl)*clear(x,z,pad)
    k=rng.random(x.size)<pr;x,z,sl=x[k],z[k],sl[k];w=rng.choice(len(names),x.size,p=p)
    for i,n in enumerate(names): m=w==i;m.any() and put(n,x[m],z[m],rng.random(m.sum())*6.283,smin+(smax-smin)*rng.random(m.sum()),sink=sink+ss*sl[m],lean=lean)
c=lambda k,ch:(lambda x,z:smp(D[k][...,ch],x,z));gr,fo,ju,me=[c('A',i) for i in range(4)];snd,pth,pav,sno=[c('B',i) for i in range(4)];S=lambda a,b,x:smooth(a,b,x)
flat=lambda s,a=.75:(s<a)
cold=lambda x,z,h:S(-420,-760,z+h*-.6)*(1-me(x,z))
# broken cliffs shoulder the waterfall; jungle hangs off every ledge
_r=np.random.default_rng(77)
for sx in(-1,1):
    for i in range(9):
        x=-1180+sx*(11+i*9.5+_r.random()*4)
        for tier,(hh,sc) in enumerate(((3,1.5),(20,1.7),(38,1.3),(52,.8))):
            zz=np.arange(440.,640.,1.);hs=H(np.full(zz.size,x),zz);ok=np.where((hs[:-1]>=hh)&(hs[1:]<hh)&(zz[:-1]>500))[0]
            if not len(ok): continue
            z=zz[ok[0]]+(_r.random()-.5)*3;s_=sc*(.75+.6*_r.random());put(('crag_a','crag_b')[(i+tier)%2],x,z,_r.random()*6.28,s_,y=float(hh)-1.5-s_*1.5)
            for k in range(3): put(('fern','bigleaf','bush')[k],x+_r.normal()*4,z+_r.normal()*3,_r.random()*6.28,1.2+.8*_r.random(),lean=.4)
            if tier in(1,2) and i%2: put('palm_a',x+_r.normal()*3,z-2,_r.random()*6.28,.8+.4*_r.random())
for k in range(16): a=_r.random()*3.14;put('rock_%s'%'abc'[k%3],-1180+np.cos(a)*(8+_r.random()*10),float(566+_r.random()*14),_r.random()*6.28,1.+2.2*_r.random(),sink=.3)
def pick(n,rmin,ok,seed,box=(-1750,1500,-1500,1800)):
    """blue-noise picks: points at least rmin apart that satisfy ok()"""
    r=np.random.default_rng(seed);out=[];x=r.uniform(box[0],box[1],n*60);z=r.uniform(box[2],box[3],n*60);k=ok(x,z)>r.random(x.size)
    for a,b in zip(x[k],z[k]):
        if all((a-p)**2+(b-q)**2>rmin*rmin for p,q in out): out.append((a,b))
        if len(out)>=n: break
    return out
def grove():
    """a mother tree, her children thinning downwind, scrub on the shaded skirt, flowers drifting off the sunny side"""
    r=np.random.default_rng(404);ok=lambda x,z:gr(x,z)*(H(x,z)>3)*(smp(D['slope'],x,z)<.45)*(1-cold(x,z,H(x,z)))*S(.35,.1,me(x,z))*clear(x,z,14)
    for i,(x,z) in enumerate(pick(120,74,ok,5)):
        kind=['oak_b','oak_a','birch','maple','oak_b','blossom','birch','oak_a'][i%8];mum={'oak_a':'oak_b'}.get(kind,kind);put(mum,x,z,r.random()*6.28,1.25+.3*r.random(),sink=.15);n=[0,3,5,7,9][i%5];wd=.6+r.normal()*.35
        for k in range(n):
            q=7+k*3.6+r.random()*3;a=wd+r.normal()*.75;xx,zz=x+np.cos(a)*q,z+np.sin(a)*q
            if clear(np.array([xx]),np.array([zz]),3)[0] and smp(D['slope'],xx,zz)<.6: put('oak_a' if kind=='oak_b' else kind,xx,zz,r.random()*6.28,1.12-.05*k-.12*r.random(),sink=.1)
        for k in range(4+n): a=wd+np.pi*.5+r.normal()*.9;q=3+r.random()*11;xx,zz=x+np.cos(a)*q,z+np.sin(a)*q;clear(np.array([xx]),np.array([zz]),1)[0] and put(['bush','berry','fern','bush'][k%4],xx,zz,r.random()*6.28,.7+.8*r.random(),lean=.5)
        i%3==0 and put(['log','stump'][i%2],x-5,z+3,r.random()*6.28,1.1,lean=.9)
def outcrops():
    """bedrock breaks through where the ground already falls away; boulders trail downhill from it"""
    r=np.random.default_rng(405);ok=lambda x,z:(H(x,z)>4)*(1-me(x,z))*(1-ju(x,z)*.6)*(H(x,z)<240)*S(.38,.6,smp(D['slope'],x,z))*S(1.5,.95,smp(D['slope'],x,z))*clear(x,z,20)
    for i,(x,z) in enumerate(pick(105,58,ok,6)):
        e=6.;gx=float(H(x+e,z)-H(x-e,z));gz=float(H(x,z+e)-H(x,z-e));th=np.arctan2(-gz,-gx);yw=2.77-th;n=['bluff_b','bluff_a','bluff_a','bluff_c'][i%4];s_=.8+.55*r.random();dx,dz=np.cos(th),np.sin(th);put(n,x-dx*2,z-dz*2,yw,s_,y=float(min(H(x+dx*5,z+dz*5),H(x,z)))-.3)
        if n!='bluff_c': a=th+1.3;R_=15 if n=='bluff_a' else 22;put('bluff_c',x+np.cos(a)*R_,z+np.sin(a)*R_,yw+.5,.8+.5*r.random(),sink=.4)
        for k in range(9): q=8+k*2.6+r.random()*4;a=th+r.normal()*.55;xx,zz=x+np.cos(a)*q,z+np.sin(a)*q;clear(np.array([xx]),np.array([zz]),2)[0] and put('rock_'+'abc'[k%3],xx,zz,r.random()*6.28,max(.5,2.4-k*.2)*(.7+.5*r.random()),sink=.25,lean=.6)
        if i%3==0: a=th+np.pi;put('gnarltree' if i%2 else 'pine_b',x+np.cos(a)*9,z+np.sin(a)*9,r.random()*6.28,1.+.3*r.random(),sink=.1)
outcrops()
# woods: thick hearts, ragged edges, real clearings
scatter(8.2,['oak_a','oak_b','birch','maple'],lambda x,z,h,s:fo(x,z)*flat(s)*(1-cold(x,z,h))*S(.30,.50,vn(x,z,34,1))*.95*S(.4,.12,me(x,z)),.75,1.3,p=[.42,.26,.2,.12],sink=.1)
scatter(7.6,['pine_a','pine_b','pine_c'],lambda x,z,h,s:np.clip(fo(x,z)*.7+gr(x,z)*.35+.25*(h>70),0,1)*(s<1.0)*cold(x,z,h)*(h<330)*(me(x,z)<.2)*S(.28,.52,vn(x,z,40,2)),.75,1.35,p=[.4,.35,.25],sink=.15)
grove()
ju0=ju;ju=lambda x,z:S(.42,.72,ju0(x,z)) # the jungle keeps to itself: no stray palms in the oak country
scatter(17,['kapok'],lambda x,z,h,s:ju(x,z)*flat(s,.8)*.75,.7,1.25,sink=.2);scatter(11,['palm_a','palm_b'],lambda x,z,h,s:np.clip(ju(x,z)*.35+snd(x,z)*(z>200)*.5,0,1)*flat(s),.8,1.25,sink=.1)
scatter(4.2,['bigleaf','fern'],lambda x,z,h,s:ju(x,z)*flat(s,.9)*S(.25,.55,vn(x,z,13,3))*.8,.8,1.7,lean=.6);scatter(6.5,['fern','bush','mushrooms'],lambda x,z,h,s:fo(x,z)*flat(s)*.65,.7,1.3,lean=.7,p=[.62,.3,.08])
scatter(5.2,['heliconia','bigleaf','orchids'],lambda x,z,h,s:ju(x,z)*flat(s,.9)*S(.40,.60,vn(x,z,21,8))*.85,.8,1.5,lean=.5,p=[.45,.35,.20]);scatter(9.5,['banana'],lambda x,z,h,s:ju(x,z)*flat(s,.7)*S(.42,.62,vn(x,z,34,9))*.8,.8,1.35);scatter(38,['giantroot'],lambda x,z,h,s:ju(x,z)*flat(s,.5)*.75,.75,1.35,sink=.15)
scatter(11,['bush','berry'],lambda x,z,h,s:gr(x,z)*flat(s)*S(.5,.7,vn(x,z,22,4))*.7,.7,1.3,p=[.75,.25],lean=.5)
for i,n in enumerate(('flowers_a','flowers_b','flowers_c')): scatter(3.4,[n],lambda x,z,h,s:np.clip(gr(x,z)+(.5*ju(x,z) if i==2 else 0),0,1)*flat(s,.5)*S(.66,.78,vn(x*.55+z*.35,z*.9,38,5+i))*(1-cold(x,z,h)*.8)*.8,.8,1.4,lean=.5)
scatter(24,['rock_a','rock_b','rock_c'],lambda x,z,h,s:(1-me(x,z))*(.02+.55*S(.4,.9,s)),.5,1.9,sink=.15,lean=.7);scatter(19,['rock_red','rock_c'],lambda x,z,h,s:me(x,z)*.35,.5,2.2,sink=.15,lean=.7,p=[.85,.15])
scatter(62,['crag_a','crag_b'],lambda x,z,h,s:(1-me(x,z))*(.004+.42*S(.65,1.2,s)),.6,1.8,sink=1.,lean=.5,ss=4.);scatter(64,['crag_red'],lambda x,z,h,s:me(x,z)*.42,.7,2.3,sink=1.,lean=.2,ss=4.)
scatter(34,['cactus','deadtree'],lambda x,z,h,s:me(x,z)*flat(s,.5)*.6,.8,1.4,p=[.6,.4],sink=.05);scatter(46,['log','stump'],lambda x,z,h,s:(fo(x,z)+ju(x,z)*.6)*flat(s,.45)*.55,.8,1.2,lean=.9,p=[.6,.4])
scatter(58,['ore_gold','ore_azure','ore_ember'],lambda x,z,h,s:np.clip(.10+.6*S(.4,.8,s)+.3*me(x,z),0,1)*(s<1.2)*.62,.9,1.5,sink=.1,lean=.8,p=[.4,.33,.27])
# shorelines
x,z=jit(3.2);h=H(x,z);rv=np.minimum(D['river'].min()*0+smp(D['river'],x,z),np.minimum(np.hypot(x-LAKE[0],z-LAKE[1])-130,np.hypot(x-LAGOON[0],z-LAGOON[1])-70));m=(h>-.55)&(h<.35)&(rv<120)&(vn(x,z,12,9)>.45)&(rng.random(x.size)<.7)&(smp(D['city'],x,z)<.01)&(np.hypot(x-BRIDGE[0],z-BRIDGE[1])>14);put('reeds',x[m],z[m],rng.random(m.sum())*6.28,.8+.5*rng.random(m.sum()))
m=(h>-2.6)&(h<-.6)&(rv<90)&(vn(x,z,15,10)>.60)&(rng.random(x.size)<.35);put('lily',x[m],z[m],rng.random(m.sum())*6.28,.8+.8*rng.random(m.sum()),y=0.)
def buttress(n,seed): # columns of caprock standing proud of the canyon walls, at the foot of the steepest faces
    r=np.random.default_rng(seed);K=[];rd_=catmull(ROADS['mesa'],6.);AR=[(860,-560),(720,-640),(1000,-505),(790,-520),(1392,-690),(1205,-985)]
    x=r.uniform(420,1700,n);z=r.uniform(-1560,-360,n);m=(me(x,z)>.8)&(smp(D['slope'],x,z)>1.15)&(H(x,z)<92);x,z=x[m],z[m]
    for a,b_ in zip(x,z):
        e=6.;g=np.array([float(H(a+e,b_)-H(a-e,b_)),float(H(a,b_+e)-H(a,b_-e))]);L_=np.hypot(*g)
        if L_<8 or any((a-u)**2+(b_-v)**2<(15*s0+9)**2 for u,v,s0 in K) or np.hypot(rd_[:,0]-a,rd_[:,1]-b_).min()<22 or min(np.hypot(a-u,b_-v) for u,v in AR)<38: continue
        d=-g/L_;up=float(H(a-d[0]*9,b_-d[1]*9));dn=float(H(a+d[0]*9,b_+d[1]*9));big=up-dn>17;s_=np.clip((up-dn+2.)/(21. if big else 12.),.62,1.5);put('bluff_red' if big else 'bluff_red_b',a-d[0]*3*s_,b_-d[1]*3*s_,2.77-np.arctan2(d[1],d[0])+r.normal()*.2,s_,y=dn-1.);K.append((a,b_,s_))
    print('buttresses',len(K))
buttress(26000,17)
# Embermesa: arches and hoodoo gardens on the red basin
for x,z,yw,s_ in((860,-560,.5,1.15),(720,-640,1.5,.8),(1000,-505,-.35,.7),(790,-520,2.3,.55),(1392,-690,.9,1.0),(1205,-985,1.15,1.5)): put('arch_red',x,z,yw,s_,y=float(min(H(x+np.cos(yw)*21*s_,z-np.sin(yw)*21*s_),H(x-np.cos(yw)*21*s_,z+np.sin(yw)*21*s_)))-.4)
_h=np.random.default_rng(5);_n=0
while _n<120:
    x=620+_h.random()*860;z=-1100+_h.random()*640
    if me(x,z)>.6 and smp(D['slope'],x,z)<.45 and vn(np.array([x]),np.array([z]),46,71)[0]>.52 and clear(np.array([x]),np.array([z]),4)[0]>.9: put('hoodoo_a' if _h.random()<.55 else 'hoodoo_b',x,z,_h.random()*6.28,.7+.9*_h.random(),sink=.8);_n+=1
# the Shallow Sea: reefs on shelves, kelp in the drop-off, boulders to swim around
_r2=np.random.default_rng(77)
def sea(step,names,lo,hi,sc,sd,t0,pr,smin,smax,p=None,sink=.05,lean=.8):
    g=np.arange(-2000,2000,step);x,z=[a.ravel() for a in np.meshgrid(g,g)];x=x+_r2.random(x.size)*step;z=z+_r2.random(x.size)*step;h=H(x,z);m=(h>lo)&(h<hi);x,z=x[m],z[m];m=(vn(x,z,sc,sd)>t0)&(_r2.random(x.size)<pr)&(smp(D['city'],x,z)<.01)&(np.hypot(x-LAKE[0],z-LAKE[1])>230)&(np.minimum(H(x+9,z),np.minimum(H(x-9,z),np.minimum(H(x,z+9),H(x,z-9))))<lo+9);x,z=x[m],z[m];w=_r2.choice(len(names),x.size,p=p)
    for i,n in enumerate(names): q=w==i;q.any() and put(n,x[q],z[q],_r2.random(q.sum())*6.283,smin+(smax-smin)*_r2.random(q.sum()),sink=sink,lean=lean)
sea(4.2,['coral_a','coral_b','coral_c'],-9,-2.1,30,81,.50,.72,.6,1.7,[.38,.27,.35]);sea(5.6,['kelp'],-14,-6.2,38,82,.52,.8,.65,1.15,lean=.1);sea(21,['rock_a','rock_b','rock_c'],-14,-1.6,50,83,.40,.45,.8,2.6,sink=.25)
# the Drowned Road: a court walked into the sea by lantern light, and the reef has kept their places
RD=950.;GZ=1262.;_r7=np.random.default_rng(78);_sx=lambda z:RD+3.2*np.sin((z-1118)*.030)
for n in('coral_a','coral_b','coral_c','kelp','rock_a','rock_b','rock_c'):
    I[n]=[a[~(((np.abs(a[:,0]-_sx(a[:,2]))<(4.6 if n[0]!='r' else 9))&(a[:,2]>1105)&(a[:,2]<1290))|(np.hypot(a[:,0]-908,a[:,2]-1206)<(9 if n[0]!='r' else 19))|((np.abs(a[:,0]-RD)<30)&(np.abs(a[:,2]-GZ)<(5 if n[0]!='r' else 14))))] for a in I[n]]
for i,z_ in enumerate(np.arange(1112.,1256.,4.)): x_=_sx(z_);put(['oldpave_a','oldpave_b','oldpave_c'][i%3],x_,z_,np.arctan(.096*np.cos((z_-1118)*.030)),1.25,sink=.02) if _r7.random()<.86 else None
for i,z_ in enumerate(np.arange(1121.,1252.,11.5)):
    for s_ in(-1,1):
        x_=_sx(z_)+s_*6.4
        if (i,s_) in((3,1),(8,-1)): put('graves_b',x_,z_,s_*1.5,.9,sink=.2);continue # someone turned back
        put('mourner',x_,z_,.12*_r7.normal(),1.05+.30*_r7.random(),sink=.25+.35*_r7.random());[put(['coral_a','coral_c','coral_b'][(i+q)%3],x_+s_*(1.6+1.1*_r7.random()),z_+_r7.normal()*1.8,_r7.random()*6.28,.7+.8*_r7.random(),sink=.05) for q in range(3)]
put('seagate',RD+3.2*np.sin(144*.03),GZ,np.pi,1.,y=-9.1);put('wreck',908.,1206.,.55,1.,y=float(H(908.,1206.))-.5)
# road furniture: ruins, camp
[put('ruin_ring',a,b,rng.random()*6.28,1.) for a,b in RUINS];put('camp',CAMP[0],CAMP[1],.4)
put('ore_gold',-150,160,1.,1.2);put('ore_azure',-148,170,2.,1.2)
def skirt(cx,cz,y0,y1,step,smin,smax,seed,rmax,avoid=None):
    """rock faces wrapped round a height: walk outward on each bearing to where the ground passes y, and seat a bluff there"""
    r=np.random.default_rng(seed);a=0.
    while a<6.283:
        q=np.arange(8.,rmax,1.);hh=H(cx+np.cos(a)*q,cz+np.sin(a)*q);y=y0+(y1-y0)*r.random();i=np.where(hh<y)[0]
        if len(i):
            R_=q[i[0]];x,z=cx+np.cos(a)*R_,cz+np.sin(a)*R_
            if smp(D['road'],x,z)<.02 and (avoid is None or avoid(x,z)):
                s_=smin+(smax-smin)*r.random();put(['bluff_b','bluff_a'][int(r.random()<.4)],x-np.cos(a)*3*s_,z-np.sin(a)*3*s_,2.77-a+r.normal()*.2,s_,y=float(H(x+np.cos(a)*7*s_,z+np.sin(a)*7*s_))-1.)
            a+=step/max(R_,10)*(.75+.5*r.random())
        else: a+=.05
_cr=catmull(ROADS['castle'],2.);near=lambda nm,x,z:min(np.hypot(p[0]-x,p[1]-z) for p in catmull(ROADS[nm],4.));nr=lambda x,z:np.hypot(_cr[:,0]-x,_cr[:,1]-z).min()>27
skirt(CASTLE[0],CASTLE[1],58,74,25,1.5,2.3,61,300,nr);skirt(CASTLE[0],CASTLE[1],84,96,21,1.0,1.6,62,300,nr)
skirt(330,-190,float(H(330,-190))-13,float(H(330,-190))-8,14,.7,1.15,63,140);skirt(-506,262,float(H(-506,262))-12,float(H(-506,262))-6,15,.8,1.3,64,120,lambda x,z:near('jungle',x,z)>24)
skirt(-172,176,27,33,24,.6,1.0,65,190,lambda x,z:nr(x,z) and np.hypot(x+190,z-150)>34 and near('jungle',x,z)>18 and near('east',x,z)>18)
# ---- sites. Local frame: +z is the way the thing faces
_s=np.random.default_rng(909)
def at(site):
    x,z,yw,_=SITES[site];c_,s_=np.cos(yw),np.sin(yw);return lambda n,dx,dz,dy=0.,s=1.,**k:put(n,x+dx*c_+dz*s_,z-dx*s_+dz*c_,yw+dy,s,**k)
def footed(n,site,s=1.,r=6,sink=.3): x,z,yw,_=SITES[site];a=np.linspace(0,6.28,12);put(n,x,z,yw,s,y=float(H(x+np.cos(a)*r,z+np.sin(a)*r).min())-sink)
q=at('gate');q('rn_gate',0,0,y=float(H(*SITES['gate'][:2]))-.1);q('mourner',-6.5,7,.3);q('mourner',6.5,7,-.3);q('wayshrine',5.6,-7);q('gnarltree',-13,-6,1.,1.1)
footed('colossus','colossus',1.32,16,.4);q=at('colossus')
for i in range(5): q('mourner',-19,14+i*9,np.pi/2);q('mourner',19,14+i*9,-np.pi/2) # an avenue of mourners leads up to him
for a,b,c_ in((-24,4,.3),(25,-3,.5),(-13,22,1.),(12,38,2.),(-4,52,2.6)): q('battlefield',a,b,c_)
q('graves_a',-31,24,.1);q('graves_b',32,22,-.1);q('graves_b',-32,42,.0);q('gnarltree',-27,-12,0,1.35);q('gnarltree',30,8,2.,1.1);q('wayshrine',-7,58);q('wayshrine',7,58)
q=at('chapel');q('rn_chapel',0,0,y=float(H(*SITES['chapel'][:2])));q('graves_a',14.5,-2,np.pi/2);q('graves_b',14.5,12,np.pi/2);q('graves_a',-15,-9,-np.pi/2);q('gnarltree',17,-15,1.,1.3);q('oak_b',-19,8,2.,1.3);q('mourner',5.5,20,-.2);q('mourner',-5.5,20,.2);q('wayshrine',0,31)
for i in range(9):
    for sx,dz_ in((-23,-19+i*5),(23,-19+i*5)): q('drywall_b' if (i*3+(sx>0))%4==0 else 'drywall',sx,dz_,np.pi/2,lean=1.)
    if i<4: q('drywall',-20.5+i*5,25,0,lean=1.);q('drywall',5.5+i*5,25,0,lean=1.)
for k,s_ in(('towerA',1.1),('towerB',1.),('towerC',1.25)): footed('rn_tower',k,s_,6,.4);q=at(k);q('gnarltree',10,8,1.,1.);q('battlefield',-3,-11,1.);q('wayshrine',8,-3,1.)
q=at('arcade');q('rn_arcade',0,0,y=float(H(*SITES['arcade'][:2]))-.1);q('rn_arcade',4,15,np.pi,s=.92,y=float(H(*SITES['arcade'][:2]))-.2);q('mourner',-13,7.5,np.pi/2);q('gnarltree',20,9,1.);q('bush',-18,2,0.,1.4);q('berry',17,-4,0.,1.2)
footed('greatsword','sword',1.25,3,.5);q=at('sword')
for i in range(9): a=i*.7;q('battlefield',np.cos(a)*(7+i*1.3),np.sin(a)*(7+i*1.3),a)
q('gnarltree',-14,-9,2.,1.2)
footed('elder','elder',1.,4,.2);q=at('elder')
for i in range(10): a=i*.6283;q('mourner',np.cos(a)*17,np.sin(a)*17,np.pi/2-a+np.pi);i%2 and q('wayshrine',np.cos(a+.31)*20,np.sin(a+.31)*20,-a)
for i in range(26): a=i*2.4;d_=6+1.1*i**.9;q('flowers_a',np.cos(a)*d_,np.sin(a)*d_,a,1.2)
q=at('gate2');q('rn_gate',0,0,y=float(H(*SITES['gate2'][:2]))-.1);q('mourner',6.5,6,-.3)
for k in('field1','field2'):
    q=at(k)
    for i in range(7): a=i*2.4;q('battlefield',np.cos(a)*3.4*i**.7,np.sin(a)*3.4*i**.7,a)
    q('gnarltree',9,-9,1.,1.15)
# the aqueduct walks out of the western tableland, crosses the king's valley and fails at the lake
p0=np.array([-742.,-352.]);p1=np.array([-196.,-281.]);dv=(p1-p0)/np.hypot(*(p1-p0));rdp=catmull(ROADS['castle'],2.);t_=(rdp-p0)@dv;off=np.abs((rdp-p0)@np.array([-dv[1],dv[0]]));tr=t_[off.argmin()];t0=(tr-9)%18;yw=np.arctan2(-dv[1],dv[0]);nq=int(np.hypot(*(p1-p0))//18);kr=int((tr-t0)//18)
for k in range(nq+4):
    p=p0+dv*(t0+18*k);n='aq_full' if k not in(kr+4,kr+5,kr+6,nq-1) and k<nq else 'aq_stub' if k in(kr+4,nq-1) else 'aq_pier'
    if k==kr+6: n='aq_full' if False else 'aq_pier'
    if k>=nq and k%2: continue
    put(n,p[0],p[1],yw,1.,y=15.5-.012*k)
# the causeway of mourners, up to the castle gate
cr=catmull(ROADS['castle'],2.)
def along(name,d0,d1,step,offs,fn):
    """walk a road and call fn(k, side, x, z, yaw facing the road)"""
    p=catmull(ROADS[name],1.);L_=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];d1=min(d1,L_[-1]-1)
    for k,d in enumerate(np.arange(d0,d1,step)):
        i=np.searchsorted(L_,d);t=p[min(i+3,len(p)-1)]-p[max(i-3,0)];t=t/np.hypot(*t);nn=np.array([-t[1],t[0]])
        for s_ in(-1,1): e=p[min(i,len(p)-1)]+nn*s_*offs;f=-nn*s_;fn(k,s_,e[0],e[1],np.arctan2(f[0],f[1]))
Lc=np.hypot(*np.diff(cr,axis=0).T).sum()
along('castle',Lc-175,Lc-8,17,5.0,lambda k,s_,x,z,y_:put('mourner',x,z,y_,1.05,sink=.35))
along('castle',150,Lc-230,74,6.2,lambda k,s_,x,z,y_:(k+(s_>0))%2 and put('wayshrine',x,z,y_,sink=.1))
for nm,a,b_ in(('east',40,900),('jungle',60,900),('mesa',50,900)): along(nm,a,b_,92,6.2,lambda k,s_,x,z,y_:(k+(s_>0))%2 and smp(D['city'],x,z)<.3 and np.hypot(x-BRIDGE[0],z-BRIDGE[1])>66 and put('wayshrine',x,z,y_,sink=.1))
def causeway():
    p=catmull(ROADS['castle'],1.);L_=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    for s_ in(-1,1):
        d=60.;k=0
        while d<L_[-1]-31:
            i=int(np.searchsorted(L_,d));t=p[min(i+4,len(p)-1)]-p[max(i-4,0)];t=t/np.hypot(*t);nn=np.array([-t[1],t[0]])*s_;c=p[i];e=c+nn*7.4;o=c+nn*16;y=float(H(*c))
            if y-min(float(H(*o)),float(H(*(o+t*4))),float(H(*(o-t*4))))>2.6: put('rampart'+['','_b','_c','','_f','_b','','_e','_d','','_b','_f','_d','_c','_e'][(k*(1 if s_>0 else 1)+(0 if s_>0 else 7))%15],e[0],e[1],np.arctan2(nn[0],nn[1]),1.,y=y+.05)
            d+=9.2;k+=1
causeway()
def fieldwall(name,a,b_,side,seed):
    r=np.random.default_rng(seed)
    def f(k,s_,x,z,y_):
        if (side and s_!=side) or r.random()<.10 or smp(D['city'],x,z)>.3 or np.hypot(x-BRIDGE[0],z-BRIDGE[1])<64 or H(x,z)<1.5 or any(np.hypot(x-u,z-v)<9 for u,v in((-217,101),(-640,397))): return
        put('drywall_b' if r.random()<.2 else 'drywall',x,z,y_,1.,lean=1.,sink=.08)
    along(name,a,b_,5.05,8.2,f)
fieldwall('castle',12,112,0,1);fieldwall('east',14,150,0,2);fieldwall('east',420,560,1,3);fieldwall('jungle',14,120,-1,4);fieldwall('mesa',20,110,1,5);
# the Ring
a=np.array(RING_A);bb=np.array(RING_B);mid=(a+bb)/2;d=bb-a;R=np.hypot(*d)/2;d/=2*R;K=1.65;cy=-70;n=int(np.pi*R/(100*K));yaw0=np.arctan2(-d[1],d[0])
def rq(yaw,roll): # yaw about y, then roll about local z
    cy_,sy,cr,sr=np.cos(yaw/2),np.sin(yaw/2),np.cos(roll/2),np.sin(roll/2);return [sy*sr,sy*cr,cy_*sr,cy_*cr]
ringpos=[]
for i in range(n):
    t=np.pi*(i+.5)/n;gap=i in(6,7,12);p=mid-d*np.cos(t)*R;y=cy+np.sin(t)*R;roll=np.pi/2-t
    if gap: 
        for k in range(3): I['ring_shard'].append(np.array([[p[0]+rng.normal()*34,y-rng.random()*70,p[1]+rng.normal()*34,*rq(rng.random()*6.28,rng.normal()*.5),1.0+1.1*rng.random()]]))
    else: I['ring_seg'].append(np.array([[p[0],y,p[1],*rq(yaw0,roll+(.05 if i in(5,8,11,13) else 0)*(1 if i%2 else -1)),K*1.012]]))
for x,z,sk,yw,s in FALLEN: hh=float(H(x,z));I['ring_seg'].append(np.array([[x,hh-sk*.1+1,z,*rq(yw,.13),s*.55]]))
for x,z in((-20,330),(-110,420),(330,-370),(-880,-380)): put('ring_shard',x,z,rng.random()*6,.32,sink=2)
for n_ in('castle_walls','castle_hall','castle_library','castle_west','castle_tower','castle_court','castle_spires','castle_garden','castle_terrace','castle_village','castle_market','castle_front','castle_within'): put(n_,CASTLE[0],CASTLE[1],y=CASTLE_Y+(0 if n_ in('castle_walls','castle_court','castle_garden','castle_village','castle_market','castle_front') else 12.4))
put('bridge',BRIDGE[0],BRIDGE[1],y=0.)
for x,z,n_ in((-30,30,'blossom'),(30,30,'blossom'),(-34,48,'oak_a'),(34,54,'maple'),(-44,72,'birch'),(46,78,'birch'),(-84,80,'pine_c'),(84,-30,'pine_a'),(-84,-60,'pine_a'),(80,-74,'pine_b'),(-60,-84,'pine_c')): put(n_,CASTLE[0]+x,CASTLE[1]+z,rng.random()*6,.85,y=CASTLE_Y)
# ---- Vantage City
rng=np.random.default_rng(2077) # own seed: planting changes must not reshuffle the city
hgt=dict(tw_a=150,tw_b=96,tw_c=128,tw_d=84,tw_e=190,tw_f=240,tw_g=62,tw_h=46,tw_i=120,tw_j=72);GY=CITY_Y;y0=GY+.18;holo=0;hp=np.pi/2
aside=lambda v,n:v if n=='vent' else (1 if v>0 else -1)*(2.7+abs(v)*.25) # rubbish leans on the walls and leaves the way clear
_cut={}
# what each block is about. Themes never sit beside themselves; what replaces a tower keeps off the blocks around it
_r9=np.random.default_rng(909);_th={};_lt={}
THEME=dict(towers=[],single=[None],pair=[None,None],old=['lot_row_a','lot_row_b',None],green=['lot_park','lot_plaza'],leisure=['lot_theatre','lot_garage','lot_court'],works=['lot_site','lot_pods'],quarter=['lot_row_c','lot_market','lot_shrine','lot_row_a'],civic=['lot_clock','lot_park','lot_row_b'])
def lots(i,j,k): # k: 1 in the middle of town, 0 at the wall
    P=dict(towers=1.5*k+.12,single=2.0,pair=.8,old=.55-.3*k,green=.6,leisure=.40-.2*k,works=.45,quarter=.40-.3*k,civic=.24);nb=[(i-1,j),(i,j-1),(i-1,j-1),(i-1,j+1)];ns=list(P);w=np.array([P[n]*(.04 if n in [_th.get(q) for q in nb] else 1) for n in ns]);t=ns[_r9.choice(len(ns),p=w/w.sum())];_th[i,j]=t;used=[l for q in nb for l in _lt.get(q,())];L=[]
    for n in THEME[t]:
        if n is None or (n in used and _r9.random()<.8): c=[q for q in LOTS if q not in used and q not in L and q not in THEME[t]];c=c or [q for q in LOTS if q not in L and q not in used] or LOTS;n=c[_r9.integers(len(c))]
        L.append(n)
    _lt[i,j]=L;slot=[(1,1),(1,-1),(-1,-1),(-1,1)];_r9.shuffle(slot);return dict(zip(map(tuple,slot),L)),t
def dress(n,x,z,yw): # living things and loose things, which have models and distances of their own
    c_,s_=np.cos(yw),np.sin(yw);at_=lambda a,b_:(x+a*c_+b_*s_,z-a*s_+b_*c_);y=CITY_Y+.32
    T=dict(lot_park=[('maple',-13,-1,.8),('oak_a',4,13.6,.75),('birch',14,7,.8),('blossom',-6,-13,.9),('birch',-15.5,10.5,.7),('blossom',15,-3,.85),('maple',-4.5,14.,.7)],lot_plaza=[('maple',14.6,14.6,.62),('birch',-7.6,14.8,.6),('birch',-4.4,14.8,.55),('blossom',14.8,3,.62)],lot_shrine=[('blossom',12.6,-13.4,1.),('pine_c',-14.4,-14.,.7),('maple',13.6,13.4,.7),('blossom',-14.2,14.2,.75)],lot_row_a=[('birch',-8,-12.,.7)],lot_row_b=[('maple',-9,-13.,.75)],lot_row_c=[('blossom',-9,-5.,.8)],lot_clock=[('maple',12.6,14.6,.6),('maple',-12.6,14.6,.6)],lot_theatre=[],lot_court=[],lot_rooms=[('maple',-7.,.4,.8)])
    for t,a,b_,s in T.get(n,()): put(t,*at_(a,b_),_r9.random()*6.28,s,y=y-.1)
    if n=='lot_garage':
        for k in range(6):
            for i in range(10):
                for r_ in(0,1):
                    a=-14.2+2.6*i
                    if _r9.random()<.42 and not(r_ and i>8) : put('car_'+'abcd'[_r9.integers(4)],*at_(a,-7.4 if r_==0 else 14.2),yw+(0 if r_==0 else np.pi),1.,y=CITY_Y+.18+.15+3.05*k)
    if n=='lot_park': [put('bench',*at_(a,b_),yw+q,1.,y=y-.14) for a,b_,q in((2.6,9.6,np.pi),(-10.4,-1.5,hp),(10.6,-3.,-hp),(-10.4,11.2,.7))];[put('lamp',*at_(a,b_),yw+q,.72,y=y-.14) for a,b_,q in((9.4,11.6,-2.3),(-9.6,5.6,2.4),(6.2,-6.5,0.))]
    if n=='ck_fountain': [put('bench',*at_(a,b_),yw+q,1.,y=y0) for a,b_,q in((0,8.6,np.pi),(0,-8.6,0),(8.6,0,-hp),(-8.6,0,hp))];[put('streettree',*at_(a,b_),0,.8,y=y0) for a in(-12.5,12.5) for b_ in(-12.5,12.5)];put('ck_kiosk',*at_(-13.,0.),yw+hp,1.,y=y0);put('ck_noodle',*at_(0,-14.4),yw,1.,y=y0);[put('lamp',*at_(a,b_),yw+q,.8,y=y0) for a,b_,q in((7.4,7.4,-2.36),(-7.4,-7.4,.79))]
    if n=='lot_plaza': [put('lamp',*at_(a,b_),yw+q,.8,y=y-.14) for a,b_,q in((-2,16.,np.pi),(16.,-1.6,-hp))]
_tw=[];_pz=0;SIGN={}
for i in range(-7,7):
    for j in range(-7,7):
        if _cut: # a block outside the wall: planned with the rest so the dice fall the same, then taken away
            for n_ in I: I[n_]=I[n_][:_cut[n_]]
            _cut={}
        if (i,j)==(-6,1): _cut={n_:len(I[n_]) for n_ in I}
        cx,cz=CITY[0]+i*100+50,CITY[1]+j*100+50;r=np.hypot(cx-CITY[0],cz-CITY[1])
        if r>585 or cz>1000: continue
        canal=i==0 and cz>180
        if canal: put('quay',cx,cz,y=GY);put('canalbridge',cx,cz-50,y=GY+.05);[put('bench',cx+s*36,cz+q,-s*hp,1.,y=y0) for s in(-1,1) for q in(-24,0,24)];[put('streettree',cx+s*33,cz+q,0,1.,y=y0) for s in(-1,1) for q in(-36,-12,12,36)];[put('stall',cx+s*28.5,cz+q,s*hp,1.,y=y0) for s in(-1,1) for q in(-20,20) if rng.random()<.6];[put('lamp',cx+s*20.5,cz+q,s*hp,1.,y=y0) for s in(-1,1) for q in(-21,21)];continue
        put(['block','block_b','block_c'][(i*2+j*3+(i*j)%2)%3],cx,cz,y=GY);plaza=(i,j)==(-1,-1);shop=(i,j)==(-4,0)
        if plaza:
            put('streettree',[cx-28,cx+28,cx-28,cx+28,cx,cx],[cz-28,cz-28,cz+28,cz+28,cz-30,cz+30],0,1.4,y=y0);put('tw_e',cx,cz,0,1.,y=y0);[put('stall',cx+np.cos(a)*30,cz+np.sin(a)*30,-a+hp,1.,y=y0) for a in np.arange(8)*.785+.39]
        elif shop: put('grocery',cx,cz-24,np.pi,1.,y=y0);put('tw_h',cx-20,cz+24,0,1.,y=y0);put('tw_g',cx+22,cz+22,hp,1.,y=y0)
        else:
            k=np.exp(-(r/300)**2);LT,_t9=lots(i,j,k)
            if (i,j) in ROOMS: LT[ROOMS[i,j]]='lot_rooms'
            for u in(-1,1):
                for v in(-1,1):
                    tgt=36+215*k*rng.random()**.6+30*rng.random();names=[q for q in hgt];w=np.array([np.exp(-((hgt[q]-tgt)/22)**2)+1e-4 for q in names]);q=names[rng.choice(len(names),p=w/w.sum())];sz=dict(tw_c=(43,24),tw_f=(38,38),tw_j=(39,27),tw_a=(34,34)).get(q,(33,30))
                    ox=u*(42-sz[0]/2-2.6);oz=v*(42-sz[1]/2-2.6)
                    if abs(ox)*2<sz[0]+1 and u>0 and sz[0]>41: pass
                    s=1. if sz[0]<=38 else 38/sz[0];s=s*(.95+.05*rng.random())
                    if (u,v) in LT: yw={(1,1):0.,(1,-1):hp,(-1,-1):np.pi,(-1,1):-hp}[u,v];_pz+=LT[u,v]=='lot_plaza';LT[u,v]='ck_fountain' if LT[u,v]=='lot_plaza' and _pz%2 else LT[u,v];put(LT[u,v],cx+u*21,cz+v*21,yw,1.,y=GY+.12 if LT[u,v][:2]!='ck' else y0);dress(LT[u,v],cx+u*21,cz+v*21,yw)
                    else:
                        put(q,cx+u*21,cz+v*21,(np.pi if v<0 else 0),s,y=y0);_tw.append((cx+u*21,cz+v*21,u,v,sz[0]*s/2,sz[1]*s/2,q,r))
        for s in(-1,1):
            for q in(-28,0,28): put('lamp',cx+s*40.8,cz+q,s*hp,1.,y=y0);q and put('lamp',cx+q,cz+s*40.8,0 if s>0 else np.pi,1.,y=y0)
            for q in(-14,14): rng.random()<.6 and put('streettree',cx+q,cz+s*40.6,0,.8,y=y0);rng.random()<.5 and put('streettree',cx+s*40.6,cz+q,0,.8,y=y0)
            for q in(-34,-20,8,21,35):
                if rng.random()<.42: put('car_'+'abcd'[rng.integers(4)],cx+s*44.2,cz+q,0 if s>0 else np.pi,1.,y=GY)
                if rng.random()<.22: put('car_'+'abcd'[rng.integers(4)],cx+q,cz+s*44.2,hp*s,1.,y=GY)
            if _r3.random()<.45: put('shelter',cx+s*40.2,cz+_r3.choice([-15,14]),s*hp,1.,y=y0)
            for n_,p_,o_ in(('scooters',.5,40.6),('terminal',.55,41.)): _r3.random()<p_ and put(n_,cx+s*o_,cz+_r3.uniform(-37,37),s*hp,1.,y=y0);_r3.random()<p_ and put(n_,cx+_r3.uniform(-37,37),cz+s*o_,0 if s>0 else np.pi,1.,y=y0)
            if not(shop or plaza): # the alleys between towers collect steam and rubbish
                for n_,p_,w_ in(('rubbish',.8,1.3),('vent',.6,.6),('rubbish',.5,1.4)): _r3.random()<p_ and put(n_,cx+s*_r3.uniform(12,38),cz+aside(_r3.uniform(-w_,w_),n_),_r3.random()*6.28,1.,y=y0);_r3.random()<p_ and put(n_,cx+aside(_r3.uniform(-w_,w_),n_),cz+s*_r3.uniform(12,38),_r3.random()*6.28,1.,y=y0)
            if _r3.random()<.16: put('roadworks',cx+s*44.4,cz+_r3.uniform(-30,30),s*hp,1.,y=GY)
            for q in(-22,8,26):
                if s>0 and _r3.random()<.6: put('cables',cx+50,cz+q+_r3.uniform(-4,4),0,1.,y=GY)
                if s>0 and _r3.random()<.45: put('cables',cx+q+_r3.uniform(-4,4),cz+50,hp,1.,y=GY)
            for n_,p_ in(('vending',.5),('bin',.8),('hydrant',.6),('bench',.6)): rng.random()<p_ and put(n_,cx+s*40.8,cz+rng.integers(-36,36),s*hp,1.,y=y0)
            if rng.random()<.35 and r<420: put(f'holo_{holo%4}',cx+s*38.7,cz+rng.integers(-30,30),s*hp,1.,y=y0+.2);holo+=1
        for s,t in((1,1),(-1,-1)): put('signal',cx+s*41,cz+t*41,0 if s>0 else np.pi,1.,y=y0)
# the newer street pieces, with dice of their own so that everything above falls as it always has
_r6=np.random.default_rng(4242);_sg=0;_sgn={}
for x,z,u,v,hx_,hz_,q,r in _tw: # neon beasts over the ways in
    if r<430 and _r6.random()<.45: put('ck_sign_'+'abcd'[_sg%4],x,z+v*(hz_+SIGN.get(q,.4)),0 if v>0 else np.pi,1.15,y=y0+6.2);_sg+=1
for i in range(-7,7):
    for j in range(-7,7):
        cx,cz=CITY[0]+i*100+50,CITY[1]+j*100+50;r=np.hypot(cx-CITY[0],cz-CITY[1])
        if r>560 or cz>1000: continue
        if i==0 and cz>180: [put('ck_noodle',cx+s*29.2,cz,-s*hp,1.,y=y0) for s in(-1,1) if _r6.random()<.75];[put('ck_kiosk',cx+s*28.6,cz+q,s*hp,1.,y=y0) for s in(-1,1) for q in(-33,33) if _r6.random()<.35];continue
        for s in(-1,1):
            if _r6.random()<.35: put('ck_phone',cx+s*40.9,cz+_r6.uniform(-34,34),-s*hp,1.,y=y0)
            if _r6.random()<.30: put('ck_courier',cx+s*43.1,cz+_r6.uniform(-36,36),0 if s>0 else np.pi,1.,y=GY)
[put('ck_kiosk',CITY[0]-50+np.cos(a)*24.,CITY[1]-50+np.sin(a)*24.,-a+hp,1.,y=y0) for a in(.79,3.93)]
# what is let into the road: every stretch between two crossings once
_r5=np.random.default_rng(977);_seen=set()
for i in range(-7,7):
    for j in range(-7,7):
        cx,cz=CITY[0]+i*100+50,CITY[1]+j*100+50
        if np.hypot(cx-CITY[0],cz-CITY[1])>585 or cz>1000: continue
        for mx,mz,ax in((cx+50,cz,0),(cx-50,cz,0),(cx,cz+50,1),(cx,cz-50,1)): # middle of the stretch; ax 1: it runs along x
            if (mx,mz) in _seen: continue
            _seen.add((mx,mz));B_=lambda u,v:(mx+(v if ax else u),mz+(u if ax else v));yw=hp*ax;canal=ax and i==0 and cz>180
            for v in(-1,1):
                for k in range(6):
                    if not canal: [put('rk_stud',*B_(u,v*(30.5-6*k)),yw,1.,y=GY+.004) for u in(0.,)]
                if canal: continue
                _r5.random()<.55 and put('rk_island',*B_(0.,v*38.85),yw,1.,y=GY)
                for u in(-1,1):
                    put('rk_drain',*B_(u*7.73,v*_r5.uniform(8,30)),yw+hp,1.,y=GY+.004)
                    for q in(-2.55,2.55): put('rk_bollard',*B_(u*8.62,v*38.85+q),yw,1.,y=y0)
            if canal: continue
            put('rk_manhole_a',*B_(_r5.choice([-2.,2.]),_r5.uniform(-28,28)),_r5.random()*6.28,1.,y=GY+.004);put('rk_manhole_b',*B_(_r5.choice([-6.,6.]),_r5.uniform(-28,28)),yw,1.,y=GY+.004)
# two things cannot stand in one place: whatever matters less gives way
_ps=[(n_,k_,r_) for n_,r_ in(('ck_noodle',2.6),('ck_kiosk',1.9),('ck_phone',.8),('shelter',1.9),('grocery',0),('stall',2.1),('bench',1.0),('vending',.6),('terminal',.6),('scooters',1.2),('streettree',1.15),('bin',.35),('hydrant',.3)) if r_ for k_ in range(len(I[n_]))];_pt=[];_gone=0
for n_,k_,r_ in _ps:
    a_=I[n_][k_];ok_=[]
    for q_ in a_:
        ok_.append(q_[1]>7.5 or all(abs(q_[0]-t_[0])>t_[2]+r_ or abs(q_[2]-t_[1])>t_[2]+r_ or np.hypot(q_[0]-t_[0],q_[2]-t_[1])>t_[2]+r_ for t_ in _pt))
        if ok_[-1]: _pt.append((q_[0],q_[2],r_))
    _gone+=len(a_)-sum(ok_);I[n_][k_]=a_[np.array(ok_)]
print('street furniture taken away',_gone)
for q in range(8):
    u=-200+25+q*50
    for s in(-1,1): put('mono_track',CITY[0]+u,CITY[1]+s*200,0,1.,y=GY+14);put('mono_track',CITY[0]+s*200,CITY[1]+u,hp,1.,y=GY+14)
# the containment wall: it follows the street grid, with a gate wherever a road wants through
_w=np.random.default_rng(9);_sn=set()
for kd_,x,z,yw in city_wall():
    if kd_=='cw_tower':
        if (round(x),round(z)) in _sn: continue
        _sn.add((round(x),round(z)))
    put({'cw_bay':'cw_'+'aabcac'[_w.integers(6)]}.get(kd_,kd_),x,z,yw,1.,y=CITY_Y)
# ---- Larkspur suburb
used=[];hi=0;pts=np.vstack([catmull(ROADS['lane'],2.),catmull(ROADS['east'],2.)]);nl=len(catmull(ROADS['lane'],2.))
for idx in range(6,len(pts)-6,2):
    if abs(idx-nl)<7: continue
    p=pts[idx]
    if np.hypot(*(p-SUBURB))>172: continue
    t=pts[idx+2]-pts[idx-2];t/=np.hypot(*t);nn=np.array([-t[1],t[0]])
    for s in(-1,1):
        c=p+nn*s*16.5
        if np.hypot(pts[:,0]-c[0],pts[:,1]-c[1]).min()<13.5 or any(np.hypot(*(c-u))<18.5 for u in used) or smp(D['cdist'],*c)<42: continue
        used.append(c);f=-nn*s;yw=np.arctan2(f[0],f[1]);y=float(H(*c));L=lambda a,b_:c+t*a+f*b_;put('house_'+'abc'[hi%3],*c,yw,1.,y=y+.02);hi+=1;ty=np.arctan2(-t[1],t[0])
        q=L(7.6,9.2);put('mailbox',*q,yw);q=L(6.9,6.6);put('driveway',*q,yw);q=L(6.9,3.0);put('car_'+'abcd'[hi%4],*q,yw+np.pi,.95) if hi%3 else put('blossom',*q,0,.6);q=L(-6.6,7.);put('yardlamp',*q,0);[put('hedge',*L(a,8.6),ty,1.) for a in(-5.6,)];[put('fence',*L(a,-9.5),ty,1.) for a in(-6,-2,2,6)];[put('fence',*L(s2*8.1,b_),ty+hp,1.) for s2 in(-1,1) for b_ in(-7.5,-3.5)];hi%2 and put('swing',*L(-3.5,-7),ty);put(['oak_a','maple','birch'][hi%3],*L(5,-7.4),hi,.62);[put('flowers_'+'abc'[(hi+k)%3],*L(-3+k*1.2,6.4),k,.8) for k in range(3)]
    q=L(-5.4,-7.6);far_=lambda q:np.hypot(pts[:,0]-q[0],pts[:,1]-q[1]).min()>12;hi%2==0 and far_(q) and put('shed',*q,yw+hp);hi%3!=1 and far_(L(.6,-8.2)) and put('washline',*L(.6,-8.2),ty,.9)
# the green: bandstand in the middle, paths out to the houses, a water tower to steer home by
GR=np.array([512.,588.]);put('bandstand',*GR,.5);put('watertower',466.,566.,.9)
put('duckpond',531.5,573.,1.9,1.)
for a in(.5,2.45,4.3): [put('yardlamp',GR[0]+np.sin(a)*q+np.cos(a)*2.1*s,GR[1]+np.cos(a)*q-np.sin(a)*2.1*s,a) for q,s in((11,1),(20,-1),(27,1))]
for k in range(15): # an avenue of trees round the walk, broken where the paths come in
    a=k*2*np.pi/15+.25;q=34.6 if k%2 else 25.6
    if min(abs((a-o+np.pi)%(2*np.pi)-np.pi) for o in(.5,2.45,4.3))<.15 or np.hypot(GR[0]+np.sin(a)*q-531.5,GR[1]+np.cos(a)*q-573)<13.5 or np.hypot(GR[0]+np.sin(a)*q-466,GR[1]+np.cos(a)*q-566)<11: continue
    put(['oak_a','maple','birch','oak_b'][k%4],GR[0]+np.sin(a)*q,GR[1]+np.cos(a)*q,k*1.7,.72+.12*(k%3))
for a in(1.0,3.0,3.75,5.0): put('bench',GR[0]+np.sin(a)*32.3,GR[1]+np.cos(a)*32.3,a+np.pi)
put('ringfall',489.,602.,.9,1.) # a piece of the ring came down here long before the houses; they built round it
put('playset',556,590,-.5);put('allotment',542,622,.35);put('allotment',530,628,.35);put('shed',553,616,.35)
for x,z,a in((497,566,.4),(519,612,1.2),(480,590,.2)): put('picnic',x,z,a)
for a in(1.4,3.4,5.3): put('bench',GR[0]+np.sin(a)*8.5,GR[1]+np.cos(a)*8.5,a+np.pi)
for x,z,n_,s_ in((484,580,'oak_a',1.05),(530,604,'maple',1.),(500,632,'oak_b',.9),(538,548,'birch',1.),(476,612,'maple',.9),(560,590,'blossom',1.)): put(n_,x,z,x,s_)
for a in np.arange(16)*.3927+.2: put('flowers_'+'abc'[int(a*3)%3],GR[0]+np.sin(a)*5.6,GR[1]+np.cos(a)*5.6,a,.8)
lp,ep=catmull(ROADS['lane'],2.),catmull(ROADS['east'],2.)
def kerbs(p,other,keep):
    L_=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    for d in np.arange(3.,L_[-1]-2,4.):
        i=int(np.searchsorted(L_,d));t=p[min(i+2,len(p)-1)]-p[max(i-2,0)];t=t/np.hypot(*t);nn=np.array([-t[1],t[0]])
        if not keep(p[i]) or smp(D['cdist'],*p[i])<24: continue
        for s in(-1,1):
            e=p[i]+nn*s*4.15
            if np.hypot(other[:,0]-e[0],other[:,1]-e[1]).min()>7.4: pass
        if int(d/4)%2==0 and np.hypot(other[:,0]-p[i][0],other[:,1]-p[i][1]).min()>7: put('lanedash',p[i][0],p[i][1],np.arctan2(t[0],t[1]),1.,lean=1.)
insub=lambda q:np.hypot(q[0]-SUBURB[0],q[1]-SUBURB[1])<176
kerbs(lp,ep,insub);kerbs(ep,lp,insub);put('larkwalk',*SUBURB,y=0.)
_near=lambda p,q:np.hypot(p[:,0]-q[0],p[:,1]-q[1]).min()
_dd=np.array([_near(ep,q) for q in lp]);_cr=[i for i in range(len(lp)) if _dd[i]<1.5 and _dd[i]==_dd[max(0,i-12):i+13].min() and insub(lp[i])];_cn=[]
for i in _cr: # where the two lanes meet, every corner of grass gets a flower bed and a finger post
    for a in np.arange(0,2*np.pi,.05):
        for q in np.arange(5.,17.,.5):
            c=lp[i]+q*np.array([np.cos(a),np.sin(a)])
            if min(_near(lp,c),_near(ep,c))>5.9:
                if abs(_near(lp,c)-_near(ep,c))<.35 and all(np.hypot(*(c-o))>7 for o in _cn): _cn.append(c);put('lanecorner',c[0],c[1],a,1.)
                break
print('corners',len(_cn),[tuple(np.round(c)) for c in _cn])
# landmarks away from the beaten track: the drowned-green temple, the frozen shrine and its icefields
put('kingtomb',*TOMB,TOMB_YAW,1.,y=TOMB_Y+.05);SLP=(-95.,-400.);put('sleeper',*SLP,.12,1.,y=0.);put('mourner',SLP[0]+30.,SLP[1]+4.,.9,.8,y=.55);put('gnarltree',SLP[0]+23.,SLP[1]-4.,.7,1.05,y=.9);TEMPLE=(-1140.,380.);SHRINE=(-728.,-1202.);put('temple',*TEMPLE,.35,1.,y=float(H(*TEMPLE)));put('ice_shrine',*SHRINE,.6,1.,y=float(H(*SHRINE))+1.6)
# the watch itself: a ring of them facing out, an avenue facing in, one place empty
_w=0;WA=.555
for i in range(14):
    a_=WA+(i+.5)*2*np.pi/14
    if i in(0,13): continue
    x_,z_=SHRINE[0]+np.sin(a_)*20.5,SHRINE[1]+np.cos(a_)*20.5;put('watch_'+('d' if i==4 else 'abacb'[_w%5]),x_,z_,a_,1.,y=float(min(H(x_+u,z_+v) for u in(-1.2,0,1.2) for v in(-1.2,0,1.2)))+.25);_w+=1
for i in range(5):
    for s_ in(-1,1): q_=26+i*9.5;x_,z_=SHRINE[0]+np.sin(WA)*q_+np.cos(WA)*7.2*s_,SHRINE[1]+np.cos(WA)*q_-np.sin(WA)*7.2*s_;put('watch_'+'babac'[(i+(s_>0)*2)%5],x_,z_,WA-np.pi/2*s_,.92,y=float(min(H(x_+u,z_+v) for u in(-1.2,0,1.2) for v in(-1.2,0,1.2)))+.25)

for i,(a,q,s_) in enumerate(((2.2,33,.8),(4.0,36,.95),(5.4,38,.85),(1.2,42,.9))): put('kapok',TEMPLE[0]+np.cos(a)*q,TEMPLE[1]+np.sin(a)*q,a,s_)
_r4=np.random.default_rng(41);x=_r4.uniform(-1050,420,9000);z=_r4.uniform(-1700,-960,9000);h=H(x,z);sl=smp(D['slope'],x,z);m=(h>205)&(sl<.75)&(vn(x,z,60,91)>.56)&(np.hypot(x-SHRINE[0],z-SHRINE[1])>32)&~((abs(x-SHRINE[0]-.62*(z-SHRINE[1]))<15)&(z>SHRINE[1])&(z<SHRINE[1]+90));x,z=x[m],z[m];ia=_r4.random(x.size)<.4
put('ice_a',x[ia],z[ia],_r4.random(ia.sum())*6.28,.6+1.1*_r4.random(ia.sum()),sink=.5);put('ice_b',x[~ia],z[~ia],_r4.random((~ia).sum())*6.28,.5+1.1*_r4.random((~ia).sum()),sink=.4)
_k=rng;rng=np.random.default_rng(606);scatter(10.5,['fig_a','fig_b'],lambda x,z,h,s:ju(x,z)*flat(s,.8)*S(.22,.40,vn(x,z,30,12))*.80,.75,1.25,p=[.6,.4],sink=.15,pad=6.5);rng=_k # the storey under the giants; its own dice, so nothing else moves
NAT=[n for n in A if A[n]['r']>0 or n in('fern','bigleaf','bush','berry','heliconia','orchids','giantroot','flowers_a','flowers_b','flowers_c','mushrooms','log','stump','rock_a','rock_b','rock_c','crag_a','crag_b','deadtree','gnarltree','ore_gold','ore_azure','ore_ember')]
for n in NAT: # built after planting, so clear what already grew there
    if I[n]: a=np.vstack(I[n]);kp='kapok'==n;q=np.hypot(a[:,0]-TEMPLE[0],a[:,2]-TEMPLE[1]);k=(q>(32 if kp else 30+6*(A[n]['r']>0)))&(n[:5]=='watch' or (np.hypot(a[:,0]-SHRINE[0],a[:,2]-SHRINE[1])>(31 if A[n]['r']>0 else 23)))&~((n[:5]!='watch')&(abs(a[:,0]-SHRINE[0]-.62*(a[:,2]-SHRINE[1]))<11)&(a[:,2]>SHRINE[1])&(a[:,2]<SHRINE[1]+75));cs,sn=np.cos(.35),np.sin(.35);lx=(a[:,0]-TEMPLE[0])*cs-(a[:,2]-TEMPLE[1])*sn;lz=(a[:,0]-TEMPLE[0])*sn+(a[:,2]-TEMPLE[1])*cs;k&=~((abs(lx)<16+4*kp)&(lz>0)&(lz<72));I[n]=[a[k]]
for n in NAT: I[n]=[a[~((np.abs(a[:,0]+1180)<(27 if A[n]['r']>0 or n=='giantroot' else 12))&(a[:,2]>524)&(a[:,2]<650))] for a in I[n]] # nothing stands between the falls and whoever is looking
for n in('fern','mushrooms','berry','flowers_a','flowers_b','flowers_c','crag_a','crag_b','rock_a','rock_b','bigleaf'): I[n]=[a[me(a[:,0],a[:,2])<.42] for a in I[n]] # nothing green or grey strays into canyon country
for n in('flowers_a','flowers_b','flowers_c','fern','berry'): I[n]=[a[smp(D['B'][...,3],a[:,0],a[:,2])<.35] for a in I[n]]
for k in range(26): # wet boulders round the plunge pool and the mouth of the channel
    a=np.pi*(k/25)*1.25-.4;q=1.05+.22*_r4.random();x_,z_=-1180+np.cos(a)*22*q,538+np.sin(a)*17*q
    if abs(x_+1181)>11 or z_<548: put('rock_%s'%'abc'[k%3],x_,z_,_r4.random()*6.28,.7+1.5*_r4.random()**2,sink=.35)
SITES_ON=[(SITES[k][0],SITES[k][1]) for k in('gate','colossus','gate2','bridgeward','field1')]+[(-480,-640)];_r6=np.random.default_rng(67);_nc=0
for name,pv in(('castle',1.),('east',.55),('jungle',.42),('mesa',.25)): # the old paving: whole near the works of the king, a rumour everywhere else, cart ruts in between
    p=catmull(ROADS[name],1.);L_=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];_pv=np.array([[x,z] for x,z in SITES_ON])
    for d in np.arange(6.6 if name=='castle' else 7.,L_[-1]-3,4.5):
        i=int(np.searchsorted(L_,d));q=p[i];t=p[min(i+2,len(p)-1)]-p[max(i-2,0)];t=t/np.hypot(*t)
        if np.hypot(q[0]-BRIDGE[0],q[1]-BRIDGE[1])<64 or smp(D['city'],*q)>.05 or smp(D['cdist'],*q)<20 or np.hypot(q[0]-SUBURB[0],q[1]-SUBURB[1])<180 or np.hypot(q[0]-CASTLE[0],q[1]-CASTLE[1])<136 or H(*q)<2.2: continue
        near_=np.exp(-(np.hypot(_pv[:,0]-q[0],_pv[:,1]-q[1]).min()/46.)**2);f=pv*(.40+.75*vn(q[0],q[1],34,77))+near_*.7-.08;yw=np.arctan2(t[0],t[1]);n_='oldpave_a' if f>.74 else 'oldpave_b' if f>.50 else 'oldpave_c' if f>.33 else ''
        if n_: put(n_,q[0],q[1],yw+np.pi*int(_r6.integers(2)),1.,lean=1.,sink=-.015);_nc+=1
        if n_ in('','oldpave_c') and me(np.array([q[0]]),np.array([q[1]]))[0]<.5: put('crown_a' if _r6.random()<.5 else 'crown_b',q[0]+_r6.normal()*.1,q[1],yw,1.+.15*_r6.random(),lean=1.)
# canyon country in flower: sage in drifts, the thorny things in company, a clear floor between. A generator of its own, so that nothing planted above moves
_rk=rng;rng=np.random.default_rng(606);_ds=lambda x,z,h,s,a: S(.55,.85,me(x,z))*flat(s,a)*(1-S(.15,.45,sno(x,z)))
scatter(3.6,['sage','sage_b'],lambda x,z,h,s:_ds(x,z,h,s,.7)*S(.46,.72,vn(x*.8+z*.3,z,31,61))*.85,.7,1.35,lean=.8,p=[.62,.38])
scatter(7.4,['prickly','barrel','yucca'],lambda x,z,h,s:_ds(x,z,h,s,.6)*S(.44,.68,vn(x,z,44,62))*.8,.75,1.35,lean=.3,p=[.28,.34,.38])
scatter(15.,['ocotillo','cactus'],lambda x,z,h,s:_ds(x,z,h,s,.55)*S(.46,.66,vn(x,z,58,63))*.6,.8,1.35,p=[.72,.28]);scatter(74,['bones'],lambda x,z,h,s:_ds(x,z,h,s,.3)*.5,.9,1.3,lean=.8);rng=_rk
put('waking',SPAWN[0],SPAWN[1],0.,1.,sink=.02);print('paving',_nc)
# the film path has right of way: loose trees and stones step aside for the camera, set pieces do not
if os.path.exists(GAME+'/world/tour.json'):
    _tp=np.vstack([np.array(c['path'])[:,:3] for c in json.load(open(GAME+'/world/tour.json'))]);_cut=0
    for n,rad,top in [(n,3.4,24) for n in A if A[n]['r']>0]+[('crag_a',9,14),('crag_b',7,9),('crag_red',9,14),('rock_a',2.6,3),('rock_b',2.6,3),('rock_c',2.8,3),('rock_red',2.8,3),('bush',2.2,2.4),('hoodoo_a',5,20),('hoodoo_b',4,14),('sage',1.7,1.5),('sage_b',1.9,1.6),('prickly',1.8,2),('yucca',1.6,2.6),('ocotillo',2.6,4.5)]:
        for k,a in enumerate(I[n]):
            d=np.full(len(a),1e9)
            for s_ in range(0,len(_tp),400): q=_tp[s_:s_+400];dd=np.hypot(a[:,0:1]-q[:,0],a[:,2:3]-q[:,2]);dd[(q[:,1]-a[:,1:2])>top*a[:,7:8]]=1e9;d=np.minimum(d,dd.min(1))
            m=d>(rad if A[n]['r']>0 else rad*a[:,7]);_cut+=int((~m).sum());I[n][k]=a[m]
    print('cleared for the camera',_cut)
# casting: one role, several actors. Neighbours never get the same one
CAST=dict(mourner=('mourner','mourner_b','mourner_c','mourner_d','mourner_e'),wayshrine=('wayshrine','wayshrine_b','wayshrine_c'),oak_a=('oak_a','oak_c','oak_d'),oak_b=('oak_b','oak_e'),maple=('maple','maple_b','maple_c'),birch=('birch','birch_b','birch_c'),pine_a=('pine_a','pine_e'),pine_b=('pine_b','pine_d','pine_f'),pine_c=('pine_c','pine_g'),kapok=('kapok','kapok_b','kapok_c'),
    bush=('bush','bush_b','bush_c'),rock_a=('rock_a','rock_d','rock_e'),rock_b=('rock_b','rock_f'),rock_c=('rock_c','rock_g'),rock_red=('rock_red','rock_red_b','rock_red_c'),crag_a=('crag_a','crag_c'),crag_b=('crag_b','crag_d'),crag_red=('crag_red','crag_red_b'),
    tw_d=('tw_d','tw_k'),tw_g=('tw_g','tw_l','tw_m'),tw_h=('tw_h','tw_n','tw_o'),tw_j=('tw_j','tw_p','tw_q'),tw_b=('tw_b','tw_r'),car_a=('car_a','car_e','car_g'),car_b=('car_b','car_h','car_j'),car_c=('car_c','car_f','car_i'),house_a=('house_a','house_d','house_g','house_j'),house_b=('house_b','house_e','house_h','house_k'),house_c=('house_c','house_f','house_i','house_l'))
_c5=np.random.default_rng(515)
for n,V in CAST.items():
    if not I[n]: continue
    a=np.vstack(I[n]);R_=dict(oak=14,map=14,bir=11,pin=12,kap=26,cra=60,tw_=70,hou=45).get(n[:3],20.);W_=np.empty(len(a),int);G_={}
    for i in np.lexsort((a[:,2],np.floor(a[:,0]/R_))):
        x,z=a[i,0],a[i,2];cx,cz=int(x//R_),int(z//R_);sc=_c5.random(len(V))*.45
        for p in(-1,0,1):
            for q in(-1,0,1):
                for x1,z1,w in G_.get((cx+p,cz+q),()): sc[w]+=1/(1+np.hypot(x-x1,z-z1)/R_*3)
        W_[i]=k=int(np.argmin(sc));G_.setdefault((cx,cz),[]).append((x,z,k))
    for k,v in enumerate(V):
        if v!=n: A[v]=dict(A[n])
        I[v]=[a[W_==k]] if (W_==k).any() else []
for n in [k for k in I if k[:4]=='car_']: I[n]=[np.column_stack([a_[:,:3],-a_[:,5],a_[:,6],a_[:,3],-a_[:,4],a_[:,7:]]) for a_ in I[n]] # the cars of tools/cars.py face +z, the way they were parked was for ones that faced -z
_ft={}
def foot(n): # how far out a tower's wall stands at street level, along each of its four sides: {side: [(middle of an 8 m stretch, distance)]}
    if n in _ft: return _ft[n]
    import json,struct
    d=open(f'{GAME}/models/{n}.glb','rb').read();k=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+k]);bn=d[28+k:];T=[]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']];m={'SCALAR':1,'VEC3':3}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(bn,dt,a['count']*m,o).reshape(-1,m)
    for m in j['meshes']:
        if not m['name'].endswith('_mesh'): continue
        for p in m['primitives']: P=acc(p['attributes']['POSITION']);T.append(P[acc(p['indices']).ravel()].reshape(-1,3,3).astype(float) if 'indices' in p else P.reshape(-1,3,3).astype(float))
    T=np.concatenate(T);T=T[(T[...,1].min(1)<5.5)&(T[...,1].max(1)>.3)];out={}
    def hit(ax,sg,u,y): # outermost wall met by a line coming in at u, y
        U=T[...,2 if ax==0 else 0];D=T[...,ax]*sg;a,b,c=[np.stack([U[:,q],T[:,q,1]],1) for q in range(3)];p=np.array([u,y]);den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]);ok=np.abs(den)>1e-9;den=np.where(ok,den,1)
        l=((b[:,1]-c[:,1])*(p[0]-c[:,0])+(c[:,0]-b[:,0])*(p[1]-c[:,1]))/den;m=((c[:,1]-a[:,1])*(p[0]-c[:,0])+(a[:,0]-c[:,0])*(p[1]-c[:,1]))/den;k=ok&(l>=-1e-6)&(m>=-1e-6)&(l+m<=1+1e-6);return (l*D[:,0]+m*D[:,1]+(1-l-m)*D[:,2])[k].max() if k.any() else -99
    for ax in(0,2):
        for sg in(-1,1):
            E_=np.abs(T[...,2 if ax==0 else 0]).max();cnt=int((2*E_-.5)//8);L=[]
            for q in range(cnt):
                m=(q-(cnt-1)/2)*8.;h=np.array([[hit(ax,sg,m+a,y) for a in(-3.7,-1.9,.1,1.9,3.7)] for y in(.9,2.6,4.4)])
                if h.max()-np.median(h)<.72 and h.min()>h.max()-2.4 and h.min()>5: L.append((m,h.max()))
            out[(ax,sg)]=L
    _ft[n]=out;return out
_fr=0;_fk=['ramen','lobby','records','flowers','blank','robots','bakery','garage','arcade','tailor'];_lot={(round(float(t_[0]),1),round(float(t_[1]),1)):t_ for t_ in _tw}
for q in sorted(n_ for n_ in I if n_[:3]=='tw_' and I[n_]): # shops along the feet of the towers, on the two sides that face a street. After the casting, so each stands against the wall that is really there
    w_=foot(q)
    for a_ in list(I[q]):
        for t in np.atleast_2d(a_):
            x,yt,z,s=t[0],t[1],t[2],t[7];l_=_lot.get((round(float(x),1),round(float(z),1)))
            if l_ is None: continue
            u,v=l_[2],l_[3];yw=2*np.arctan2(t[4],t[6]);c_,s_=np.cos(yw),np.sin(yw)
            for (ax,sg),L in w_.items():
                nx,nz=(sg,0) if ax==0 else (0,sg);wx,wz=nx*c_+nz*s_,-nx*s_+nz*c_
                if not(round(wx)==u or round(wz)==v): continue
                for m,d in L:
                    k=_fk[(_fr*7+int(_r6.integers(3)))%10];_fr+=1
                    if _r6.random()<.10: continue
                    lx,lz=(sg*(d+.03),m) if ax==0 else (m,sg*(d+.03));px,pz=x+(lx*c_+lz*s_)*s,z+(-lx*s_+lz*c_)*s;cx_,cz_=x-u*21,z-v*21
                    if max(abs(px-cx_)*(round(wx)!=0),abs(pz-cz_)*(round(wz)!=0))>39.3: continue
                    put('fr_'+k,px,pz,np.arctan2(wx,wz),s,y=y0)
print('shopfronts',sum(len(a_) for n_ in I if n_[:3]=='fr_' for a_ in I[n_]),'of',_fr)
# ---- where the wind finds snow to carry: crests that stand clear of the ground on either side, across the wind (game/shaders/spindrift.gdshader)
_wd=np.array([-.949,.316]);_x,_z=np.meshgrid(np.arange(-1900,1500,14.),np.arange(-1950,-600,14.));_h=H(_x,_z);_q=np.minimum.reduce([_h-H(_x+_wd[0]*d,_z+_wd[1]*d) for d in(-46,46)]);_ok=(_h>215)&(_q>13)&(me(_x,_z)<.4);_c=np.column_stack([_x[_ok],_h[_ok],_z[_ok],_q[_ok]]);_c=_c[np.argsort(-(_c[:,1]+_c[:,3]*3))];_g=[]
for c_ in _c:
    if all(np.hypot(c_[0]-g_[0],c_[2]-g_[2])>44 for g_ in _g): _g.append(c_)
    if len(_g)==64: break
json.dump([[round(float(q),1) for q in g_[:3]] for g_ in _g],open(GAME+'/world/crests.json','w'));print('crests',len(_g),'from',round(_g[-1][1]) if _g else 0,'to',round(_g[0][1]) if _g else 0)
# ---- the other island, and the way over. `west.py` alone redoes this part, from what is kept here
import pickle;pickle.dump((A,I),open(CACHE+'/layout.pkl','wb'))
import west;west.place(asset,I);west.write(A,I)
# ---- the chart: the land from terrain.py, with everything people built inked over it
from PIL import Image,ImageDraw
_b=Image.fromarray(np.load(CACHE+'/map_base.npy'));MW=2048;_b=_b.resize((MW*2,MW*2),Image.BICUBIC);dr=ImageDraw.Draw(_b);mp=lambda x,z:(float(x)/SIZE+.5)*MW*2;ml=MW*2/SIZE
def foot(x,z,yaw,w,d,fill,line=None): c,s=np.cos(yaw),np.sin(yaw);dr.polygon([(mp(x+a*c+b_*s,0),mp(z-a*s+b_*c,0)) for a,b_ in((-w,-d),(w,-d),(w,d),(-w,d))],fill=fill,outline=line)
ink=(44,32,24);cz_=D['city'];_cm=np.array(Image.fromarray((np.clip(cz_,0,1)*255).astype('u1')).resize((MW*2,MW*2),Image.BICUBIC))>128;_a=np.array(_b);_sea=(_a[...,2].astype(int)-np.maximum(_a[...,0],_a[...,1]))>18;_a[_cm&~_sea]=(150,140,132);_b=Image.fromarray(_a);dr=ImageDraw.Draw(_b)
for k_ in ROADS: P_=catmull(ROADS[k_],6.);dr.line([(mp(x,0),mp(z,0)) for x,z in P_],fill=ink,width=int(12*ml));dr.line([(mp(x,0),mp(z,0)) for x,z in P_],fill=(206,182,140),width=int(7*ml))
yaws=lambda a:2*np.arctan2(a[:,4],a[:,6])
for n,w_,d_,f_ in [(q,42,42,(172,160,146)) for q in('block','block_b','block_c')]+[('lot_park',18,18,(128,140,96)),('lot_shrine',18,18,(166,150,118)),('lot_court',15,9,(160,96,72)),('lot_plaza',18,18,(196,186,166)),('lot_garage',17,17,(120,112,108)),('lot_market',12,17,(96,120,112)),('lot_theatre',15,15,(132,70,62)),('lot_clock',15,11,(140,92,72)),('lot_site',12,12,(190,140,80)),('lot_pods',14,10,(150,130,118)),('lot_rooms',18,18,(168,112,72))]+[('lot_row_'+q,18,18,(140,88,70)) for q in 'abc']+[('grocery',17,13,(150,60,48)),('house_a',7.5,6,(140,70,52)),('house_b',7.5,6,(120,64,54)),('house_c',7.5,6,(150,84,58))]+[('house_d',7.5,6,(112,118,96)),('house_e',7.5,6,(146,84,62)),('house_f',7.5,6,(104,110,112))]+[('tw_'+q,14,13,(74,66,72)) for q in 'abcdefghijklmnopqr']+[('cw_a',25,3,ink),('cw_b',25,3,ink),('cw_c',25,3,ink),('cw_tower',9,9,ink),('cw_gate',25,5,ink),('cw_sluice',25,4,ink),('mono_track',25,1.6,(186,92,60)),('rampart',14,2.6,ink),('rampart_b',14,2.6,ink),('ring_seg',11,3.4,(214,170,84)),('aq_full',9,2.4,ink),('aq_stub',9,2.4,ink),('rn_chapel',8,14,ink),('rn_tower',7,7,ink),('rn_arcade',12,3,ink),('rn_gate',8,3,ink),('temple',26,26,ink),('ice_shrine',14,14,ink),('watertower',6,6,ink),('bandstand',5,5,ink)]:
    if I.get(n):
        a=np.vstack(I[n])
        for r_,yw in zip(a,yaws(a)): foot(r_[0],r_[2],yw,w_*r_[7],d_*r_[7],f_)
kx,kz=CASTLE[0],CASTLE[1];KEEPPLAN=[(-106,-104,106,104,0),(-13,-46,13,1,1),(14,-42,41,-3,1),(-41,-42,-14,-3,1),(55,30,69,58,1),(-68,39,-60,53,1)];KEEPTOWERS=[(x,z,9,0) for x in(-106,106) for z in(-104,104)]+[(-106,-10,7,0),(106,-10,7,0),(0,-104,7,0),(-11,104,7.5,0),(11,104,7.5,0),(0,-58,11,0)]
for x0,z0,x1,z1,w_ in KEEPPLAN: dr.rectangle([mp(kx+x0,0),mp(kz+z0,0),mp(kx+x1,0),mp(kz+z1,0)],fill=(120,98,78) if w_ else None,outline=ink,width=int(5*ml))
for a_ in KEEPTOWERS: r_=a_[2];dr.ellipse([mp(kx+a_[0]-r_,0),mp(kz+a_[1]-r_,0),mp(kx+a_[0]+r_,0),mp(kz+a_[1]+r_,0)],fill=ink)
_b.resize((MW,MW),Image.LANCZOS).save(CACHE+'/map_east.png');west.chart(I)
