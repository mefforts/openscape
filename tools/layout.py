"""Places everything. Output: instances.bin (x y z qx qy qz qw scale) grouped by asset+cell, world.json."""
from common import *
import json,zlib
D=dict(np.load(CACHE+'/terrain.npz'));rng=np.random.default_rng(11)
def smp(a,x,z):
    u=np.clip((np.asarray(x)+SIZE/2)/CELL-.5,0,N-1.001);v=np.clip((np.asarray(z)+SIZE/2)/CELL-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);fx=u-i;fz=v-j;return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fz)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fz
H=lambda x,z:smp(D['h'],x,z)
# asset table: cell, view distance, far lod start, impostor start, trunk collision radius, collision: r|mesh|none, gather
A={}
def asset(n,cell,view,far=0,imp=0,r=0,col='',g='',shadow=1): A[n]=dict(cell=cell,view=view,far=far,imp=imp,r=r,col=col,g=g,shadow=shadow)
for n,r in dict(oak_a=.42,oak_b=.55,maple=.42,birch=.25,blossom=.34,pine_a=.42,pine_b=.55,pine_c=.3).items(): asset(n,96,2600,75,240,r,'r','wood')
asset('arch_red',1,2400,col='mesh');asset('hoodoo_a',256,1300,col='mesh');asset('hoodoo_b',256,900,col='mesh')
for n,v in dict(kelp=95,coral_a=60,coral_b=80,coral_c=60).items(): asset(n,48,v,shadow=int(n=='kelp'))
asset('banana',64,380,38,0,.2,'r');asset('heliconia',48,95);asset('orchids',48,75,shadow=0);asset('giantroot',96,700,col='mesh')
asset('temple',4096,2600,col='mesh');asset('ice_shrine',4096,2600,col='mesh');asset('ice_a',256,1100,col='mesh');asset('ice_b',256,600,col='mesh')
asset('kapok',128,2600,110,320,1.35,'r');asset('palm_a',96,900,80,0,.3,'r','wood');asset('palm_b',96,900,80,0,.3,'r','wood');asset('deadtree',96,420,0,0,.36,'r','wood');asset('cactus',64,260,0,0,.35,'r')
for n,v in dict(fern=70,bigleaf=95,bush=130,berry=90,flowers_a=70,flowers_b=70,flowers_c=70,reeds=110,lily=100,mushrooms=80).items(): asset(n,48,v,shadow=int(n in('bush','bigleaf','berry')))
for n,v in dict(rock_a=260,rock_b=220,rock_c=300,rock_red=300,log=170,stump=120,crag_a=1500,crag_b=1100,crag_red=1500).items(): asset(n,96 if v<400 else 256,v,col='mesh')
for n in('ore_gold','ore_azure','ore_ember'): asset(n,96,260,col='mesh',g='ore')
for n,v in dict(shelter=170,scooters=110,terminal=130,roadworks=140,vent=120,rubbish=90,cables=300).items(): asset(n,100,v,col='mesh' if n!='cables' else '',shadow=int(n!='cables'))
_r3=np.random.default_rng(31)
for n in('ring_seg','ring_shard'): asset(n,4096,9000,col='mesh')
for n in('castle_walls','castle_hall','castle_library','castle_west','castle_tower','castle_court','castle_spires','castle_garden','castle_terrace','castle_village'): asset(n,4096,3200,col='mesh')
for n,v in dict(bridge=1600,ruin_ring=600,ruin_wall=350,camp=250).items(): asset(n,4096,v,col='mesh')
for i in 'abcdefghij': asset('tw_'+i,1,4500,150,0,0,'mesh')
for n,v in dict(block=900,quay=500,canalbridge=900,grocery=190,mono_track=1300,house_a=480,house_b=480,house_c=480).items(): asset(n,1 if n not in('block',) else 256,v,col='mesh')
for n,v in dict(lamp=330,signal=200,vending=110,stall=150,bench=110,bin=80,hydrant=70,streettree=300,holo_0=350,holo_1=350,holo_2=350,holo_3=350,car_a=240,car_b=240,car_c=240,car_d=240,fence=170,mailbox=100,swing=140,hedge=170,yardlamp=240).items(): asset(n,100,v,col='mesh' if n in('lamp','vending','stall','bench','streettree','car_a','car_b','car_c','car_d','hedge') else '')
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
KEEP=[(SPAWN[0],SPAWN[1],15),(BRIDGE[0],BRIDGE[1],62),(CASTLE[0],CASTLE[1],152),(SUBURB[0],SUBURB[1],140)]
CAMP=(-205.,132.);RUINS=[(-330,-60),(-20,250),(-560,250),(330,-190),(-820,-180),(620,-420),(180,820),(-700,900)];WALLS=[(-120,40),(-420,-330),(260,300),(-300,520),(-640,20)]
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
# woods: thick hearts, ragged edges, real clearings
scatter(8.2,['oak_a','oak_b','birch','maple'],lambda x,z,h,s:fo(x,z)*flat(s)*(1-cold(x,z,h))*S(.30,.50,vn(x,z,34,1))*.95*S(.4,.12,me(x,z)),.75,1.3,p=[.42,.26,.2,.12],sink=.1)
scatter(7.6,['pine_a','pine_b','pine_c'],lambda x,z,h,s:np.clip(fo(x,z)*.7+gr(x,z)*.35+.25*(h>70),0,1)*(s<1.0)*cold(x,z,h)*(h<330)*S(.28,.52,vn(x,z,40,2)),.75,1.35,p=[.4,.35,.25],sink=.15)
scatter(26,['oak_a','birch','maple','blossom'],lambda x,z,h,s:gr(x,z)*flat(s,.5)*(1-cold(x,z,h))*.32*S(.35,.1,me(x,z))*S(-2,2,np.hypot(x-1050,(z+900)*.9)-560+60*vn(x,z,60,33)),.8,1.35,p=[.35,.25,.2,.2],sink=.1,pad=6)
scatter(17,['kapok'],lambda x,z,h,s:ju(x,z)*flat(s,.8)*.75,.7,1.25,sink=.2);scatter(11,['palm_a','palm_b'],lambda x,z,h,s:np.clip(ju(x,z)*.35+snd(x,z)*(z>200)*.5,0,1)*flat(s),.8,1.25,sink=.1)
scatter(4.2,['bigleaf','fern'],lambda x,z,h,s:ju(x,z)*flat(s,.9)*S(.25,.55,vn(x,z,13,3))*.8,.8,1.7,lean=.6);scatter(6.5,['fern','bush','mushrooms'],lambda x,z,h,s:fo(x,z)*flat(s)*.65,.7,1.3,lean=.7,p=[.62,.3,.08])
scatter(5.2,['heliconia','bigleaf','orchids'],lambda x,z,h,s:ju(x,z)*flat(s,.9)*S(.40,.60,vn(x,z,21,8))*.85,.8,1.5,lean=.5,p=[.45,.35,.20]);scatter(9.5,['banana'],lambda x,z,h,s:ju(x,z)*flat(s,.7)*S(.42,.62,vn(x,z,34,9))*.8,.8,1.35);scatter(38,['giantroot'],lambda x,z,h,s:ju(x,z)*flat(s,.5)*.75,.75,1.35,sink=.15)
scatter(11,['bush','berry'],lambda x,z,h,s:gr(x,z)*flat(s)*S(.5,.7,vn(x,z,22,4))*.7,.7,1.3,p=[.75,.25],lean=.5)
for i,n in enumerate(('flowers_a','flowers_b','flowers_c')): scatter(3.4,[n],lambda x,z,h,s:np.clip(gr(x,z)+(.5*ju(x,z) if i==2 else 0),0,1)*flat(s,.5)*S(.60,.76,vn(x,z,27,5+i))*(1-cold(x,z,h)*.8)*.75,.8,1.4,lean=.5)
scatter(24,['rock_a','rock_b','rock_c'],lambda x,z,h,s:(1-me(x,z))*(.16+.5*S(.4,.9,s)),.5,1.9,sink=.15,lean=.7);scatter(19,['rock_red','rock_c'],lambda x,z,h,s:me(x,z)*.35,.5,2.2,sink=.15,lean=.7,p=[.85,.15])
scatter(62,['crag_a','crag_b'],lambda x,z,h,s:(1-me(x,z))*(.03+.55*S(.55,1.1,s)),.6,1.8,sink=1.,lean=.5,ss=4.);scatter(64,['crag_red'],lambda x,z,h,s:me(x,z)*.42,.7,2.3,sink=1.,lean=.2,ss=4.)
scatter(34,['cactus','deadtree'],lambda x,z,h,s:me(x,z)*flat(s,.5)*.6,.8,1.4,p=[.6,.4],sink=.05);scatter(46,['log','stump'],lambda x,z,h,s:(fo(x,z)+ju(x,z)*.6)*flat(s,.45)*.55,.8,1.2,lean=.9,p=[.6,.4])
scatter(58,['ore_gold','ore_azure','ore_ember'],lambda x,z,h,s:np.clip(.10+.6*S(.4,.8,s)+.3*me(x,z),0,1)*(s<1.2)*.62,.9,1.5,sink=.1,lean=.8,p=[.4,.33,.27])
# shorelines
x,z=jit(3.2);h=H(x,z);rv=np.minimum(D['river'].min()*0+smp(D['river'],x,z),np.minimum(np.hypot(x-LAKE[0],z-LAKE[1])-130,np.hypot(x-LAGOON[0],z-LAGOON[1])-70));m=(h>-.55)&(h<.35)&(rv<120)&(vn(x,z,12,9)>.45)&(rng.random(x.size)<.7)&(smp(D['city'],x,z)<.01)&(np.hypot(x-BRIDGE[0],z-BRIDGE[1])>14);put('reeds',x[m],z[m],rng.random(m.sum())*6.28,.8+.5*rng.random(m.sum()))
m=(h>-2.6)&(h<-.6)&(rv<90)&(vn(x,z,15,10)>.60)&(rng.random(x.size)<.35);put('lily',x[m],z[m],rng.random(m.sum())*6.28,.8+.8*rng.random(m.sum()),y=0.)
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
# road furniture: ruins, camp
[put('ruin_ring',a,b,rng.random()*6.28,1.) for a,b in RUINS];[put('ruin_wall',a,b,rng.random()*6.28,1.,sink=.2) for a,b in WALLS];put('camp',CAMP[0],CAMP[1],.4)
put('ore_gold',-176,128,1.,1.2);put('ore_azure',-172,120,2.,1.2);put('oak_a',-216,158,0,1.);put('birch',-170,168,1.,1.);put('blossom',-226,120,2.,1.25)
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
for n_ in('castle_walls','castle_hall','castle_library','castle_west','castle_tower','castle_court','castle_spires','castle_garden','castle_terrace','castle_village'): put(n_,CASTLE[0],CASTLE[1],y=CASTLE_Y+(0 if n_ in('castle_walls','castle_court','castle_garden','castle_village') else 12.4))
put('bridge',BRIDGE[0],BRIDGE[1],y=0.)
for x,z,n_ in((-30,30,'blossom'),(30,30,'blossom'),(-34,48,'oak_a'),(34,54,'maple'),(-44,72,'birch'),(46,78,'birch'),(-84,80,'pine_c'),(84,-30,'pine_a'),(-84,-60,'pine_a'),(80,-74,'pine_b'),(-60,-84,'pine_c')): put(n_,CASTLE[0]+x,CASTLE[1]+z,rng.random()*6,.85,y=CASTLE_Y)
[put('flowers_'+'abc'[i%3],CASTLE[0]+np.cos(i)*7.4,CASTLE[1]+48+np.sin(i)*7.4,i,1.,y=CASTLE_Y) for i in range(24)]
# ---- Vantage City
rng=np.random.default_rng(2077) # own seed: planting changes must not reshuffle the city
hgt=dict(tw_a=150,tw_b=96,tw_c=128,tw_d=84,tw_e=190,tw_f=240,tw_g=62,tw_h=46,tw_i=120,tw_j=72);GY=CITY_Y;y0=GY+.18;holo=0;hp=np.pi/2
for i in range(-7,7):
    for j in range(-7,7):
        cx,cz=CITY[0]+i*100+50,CITY[1]+j*100+50;r=np.hypot(cx-CITY[0],cz-CITY[1])
        if r>585 or cz>1000: continue
        canal=i==0 and cz>180
        if canal: put('quay',cx,cz,y=GY);put('canalbridge',cx,cz-50,y=GY+.05);[put('bench',cx+s*36,cz+q,-s*hp,1.,y=y0) for s in(-1,1) for q in(-24,0,24)];[put('streettree',cx+s*33,cz+q,0,1.,y=y0) for s in(-1,1) for q in(-36,-12,12,36)];[put('stall',cx+s*28.5,cz+q,s*hp,1.,y=y0) for s in(-1,1) for q in(-20,20) if rng.random()<.6];[put('lamp',cx+s*20.5,cz+q,s*hp,1.,y=y0) for s in(-1,1) for q in(-21,21)];continue
        put('block',cx,cz,y=GY);plaza=(i,j)==(-1,-1);shop=(i,j)==(-4,0)
        if plaza:
            put('streettree',[cx-28,cx+28,cx-28,cx+28,cx,cx],[cz-28,cz-28,cz+28,cz+28,cz-30,cz+30],0,1.4,y=y0);put('tw_e',cx,cz,0,1.,y=y0);[put('stall',cx+np.cos(a)*30,cz+np.sin(a)*30,-a+hp,1.,y=y0) for a in np.arange(8)*.785+.39]
        elif shop: put('grocery',cx,cz-24,np.pi,1.,y=y0);put('tw_h',cx-20,cz+24,0,1.,y=y0);put('tw_g',cx+22,cz+22,hp,1.,y=y0)
        else:
            k=np.exp(-(r/300)**2)
            for u in(-1,1):
                for v in(-1,1):
                    tgt=36+215*k*rng.random()**.6+30*rng.random();names=[q for q in hgt];w=np.array([np.exp(-((hgt[q]-tgt)/22)**2)+1e-4 for q in names]);q=names[rng.choice(len(names),p=w/w.sum())];sz=dict(tw_c=(43,24),tw_f=(38,38),tw_j=(39,27),tw_a=(34,34)).get(q,(33,30))
                    ox=u*(42-sz[0]/2-2.6);oz=v*(42-sz[1]/2-2.6)
                    if abs(ox)*2<sz[0]+1 and u>0 and sz[0]>41: pass
                    s=1. if sz[0]<=38 else 38/sz[0];put(q,cx+u*21,cz+v*21,(np.pi if v<0 else 0),s*(.95+.05*rng.random()),y=y0)
        for s in(-1,1):
            for q in(-28,0,28): put('lamp',cx+s*40.8,cz+q,s*hp,1.,y=y0);q and put('lamp',cx+q,cz+s*40.8,0 if s>0 else np.pi,1.,y=y0)
            for q in(-14,14): rng.random()<.6 and put('streettree',cx+q,cz+s*40.6,0,.8,y=y0);rng.random()<.5 and put('streettree',cx+s*40.6,cz+q,0,.8,y=y0)
            for q in(-34,-20,8,21,35):
                if rng.random()<.42: put('car_'+'abcd'[rng.integers(4)],cx+s*44.2,cz+q,0 if s>0 else np.pi,1.,y=GY)
                if rng.random()<.22: put('car_'+'abcd'[rng.integers(4)],cx+q,cz+s*44.2,hp*s,1.,y=GY)
            if _r3.random()<.45: put('shelter',cx+s*40.2,cz+_r3.choice([-15,14]),s*hp,1.,y=y0)
            for n_,p_,o_ in(('scooters',.5,40.6),('terminal',.55,41.)): _r3.random()<p_ and put(n_,cx+s*o_,cz+_r3.uniform(-37,37),s*hp,1.,y=y0);_r3.random()<p_ and put(n_,cx+_r3.uniform(-37,37),cz+s*o_,0 if s>0 else np.pi,1.,y=y0)
            if not(shop or plaza): # the alleys between towers collect steam and rubbish
                for n_,p_,w_ in(('rubbish',.8,1.3),('vent',.6,.6),('rubbish',.5,1.4)): _r3.random()<p_ and put(n_,cx+s*_r3.uniform(12,38),cz+_r3.uniform(-w_,w_),_r3.random()*6.28,1.,y=y0);_r3.random()<p_ and put(n_,cx+_r3.uniform(-w_,w_),cz+s*_r3.uniform(12,38),_r3.random()*6.28,1.,y=y0)
            if _r3.random()<.16: put('roadworks',cx+s*44.4,cz+_r3.uniform(-30,30),s*hp,1.,y=GY)
            for q in(-22,8,26):
                if s>0 and _r3.random()<.6: put('cables',cx+50,cz+q+_r3.uniform(-4,4),0,1.,y=GY)
                if s>0 and _r3.random()<.45: put('cables',cx+q+_r3.uniform(-4,4),cz+50,hp,1.,y=GY)
            for n_,p_ in(('vending',.5),('bin',.8),('hydrant',.6),('bench',.6)): rng.random()<p_ and put(n_,cx+s*40.8,cz+rng.integers(-36,36),s*hp,1.,y=y0)
            if rng.random()<.35 and r<420: put(f'holo_{holo%4}',cx+s*38.7,cz+rng.integers(-30,30),s*hp,1.,y=y0+.2);holo+=1
        for s,t in((1,1),(-1,-1)): put('signal',cx+s*41,cz+t*41,0 if s>0 else np.pi,1.,y=y0)
for q in range(8):
    u=-200+25+q*50
    for s in(-1,1): put('mono_track',CITY[0]+u,CITY[1]+s*200,0,1.,y=GY+14);put('mono_track',CITY[0]+s*200,CITY[1]+u,hp,1.,y=GY+14)
# ---- Larkspur suburb
used=[];hi=0;pts=np.vstack([catmull(ROADS['lane'],2.),catmull(ROADS['east'],2.)]);nl=len(catmull(ROADS['lane'],2.))
for idx in range(6,len(pts)-6,2):
    if abs(idx-nl)<7: continue
    p=pts[idx]
    if np.hypot(*(p-SUBURB))>172: continue
    t=pts[idx+2]-pts[idx-2];t/=np.hypot(*t);nn=np.array([-t[1],t[0]])
    for s in(-1,1):
        c=p+nn*s*16.5
        if np.hypot(pts[:,0]-c[0],pts[:,1]-c[1]).min()<13.5 or any(np.hypot(*(c-u))<18.5 for u in used) or smp(D['city'],*c)>.93: continue
        used.append(c);f=-nn*s;yw=np.arctan2(f[0],f[1]);y=float(H(*c));L=lambda a,b_:c+t*a+f*b_;put('house_'+'abc'[hi%3],*c,yw,1.,y=y+.02);hi+=1;ty=np.arctan2(-t[1],t[0])
        q=L(7.6,9.2);put('mailbox',*q,yw);q=L(6.9,3.0);put('car_'+'abcd'[hi%4],*q,yw+np.pi,.95) if hi%3 else put('blossom',*q,0,.6);q=L(-6.6,7.);put('yardlamp',*q,0);[put('hedge',*L(a,8.6),ty,1.) for a in(-5.6,)];[put('fence',*L(a,-9.5),ty,1.) for a in(-6,-2,2,6)];[put('fence',*L(s2*8.1,b_),ty+hp,1.) for s2 in(-1,1) for b_ in(-7.5,-3.5)];hi%2 and put('swing',*L(-3.5,-7),ty);put(['oak_a','maple','birch'][hi%3],*L(5,-7.4),hi,.62);[put('flowers_'+'abc'[(hi+k)%3],*L(-3+k*1.2,6.4),k,.8) for k in range(3)]
# landmarks away from the beaten track: the drowned-green temple, the frozen shrine and its icefields
TEMPLE=(-1140.,380.);SHRINE=(-728.,-1202.);put('temple',*TEMPLE,.35,1.,y=float(H(*TEMPLE)));put('ice_shrine',*SHRINE,.6,1.,y=float(H(*SHRINE))+1.6)
for i,(a,q,s_) in enumerate(((2.2,33,.8),(4.0,36,.95),(5.4,38,.85),(1.2,42,.9))): put('kapok',TEMPLE[0]+np.cos(a)*q,TEMPLE[1]+np.sin(a)*q,a,s_)
_r4=np.random.default_rng(41);x=_r4.uniform(-1050,420,9000);z=_r4.uniform(-1700,-960,9000);h=H(x,z);sl=smp(D['slope'],x,z);m=(h>205)&(sl<.75)&(vn(x,z,60,91)>.56)&(np.hypot(x-SHRINE[0],z-SHRINE[1])>14);x,z=x[m],z[m];ia=_r4.random(x.size)<.4
put('ice_a',x[ia],z[ia],_r4.random(ia.sum())*6.28,.6+1.1*_r4.random(ia.sum()),sink=.5);put('ice_b',x[~ia],z[~ia],_r4.random((~ia).sum())*6.28,.5+1.1*_r4.random((~ia).sum()),sink=.4)
NAT=[n for n in A if A[n]['r']>0 or n in('fern','bigleaf','bush','berry','heliconia','orchids','giantroot','flowers_a','flowers_b','flowers_c','mushrooms','log','stump','rock_a','rock_b','rock_c','crag_a','crag_b','deadtree','ore_gold','ore_azure','ore_ember')]
for n in NAT: # built after planting, so clear what already grew there
    if I[n]: a=np.vstack(I[n]);kp='kapok'==n;q=np.hypot(a[:,0]-TEMPLE[0],a[:,2]-TEMPLE[1]);k=(q>(32 if kp else 30+6*(A[n]['r']>0)))&(np.hypot(a[:,0]-SHRINE[0],a[:,2]-SHRINE[1])>(27 if A[n]['r']>0 else 13))&~((abs(a[:,0]-SHRINE[0]-.62*(a[:,2]-SHRINE[1]))<9)&(a[:,2]>SHRINE[1])&(a[:,2]<SHRINE[1]+75));cs,sn=np.cos(.35),np.sin(.35);lx=(a[:,0]-TEMPLE[0])*cs-(a[:,2]-TEMPLE[1])*sn;lz=(a[:,0]-TEMPLE[0])*sn+(a[:,2]-TEMPLE[1])*cs;k&=~((abs(lx)<16+4*kp)&(lz>0)&(lz<72));I[n]=[a[k]]
for n in('flowers_a','flowers_b','flowers_c','fern','berry'): I[n]=[a[smp(D['B'][...,3],a[:,0],a[:,2])<.35] for a in I[n]]
# write
out=[];groups=[];names=list(A);st=0
for ai,n in enumerate(names):
    if not I[n]: continue
    a=np.vstack(I[n]).astype('f4');cs=A[n]['cell'];ix=np.arange(len(a)) if cs==1 else (np.floor(a[:,0]/cs)*4096+np.floor(a[:,2]/cs)).astype(int);o=np.argsort(ix,kind='stable');a=a[o];ix=ix[o];b_=np.flatnonzero(np.r_[True,np.diff(ix)!=0,True])
    for s,e in zip(b_[:-1],b_[1:]): groups.append([ai,int(st+s),int(e-s)])
    out.append(a);st+=len(a)
raw=np.vstack(out);open(GAME+'/world/instances.bin','wb').write(zlib.compress(raw.tobytes(),9))
json.dump(dict(assets=[dict(name=n,**A[n]) for n in names],groups=groups,count=len(raw),places=dict(Hearthfire=[*SPAWN],Hollowcrown=[-480,-672],Vantage=[800,330],Larkspur=[520,470],Verdance=[-1050,600],Embermesa=[960,-800],Mirrormere=[-90,-215],Frostspine=[-250,-1240])|{'Sunken Stair':[*TEMPLE],'Frozen Vigil':[*SHRINE]}),open(GAME+'/world/world.json','w'))
print('instances',len(raw),'groups',len(groups),{n:sum(map(len,I[n])) for n in names if I[n]})
