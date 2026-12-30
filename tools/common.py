"""World constants shared by every bake step. Metres; x=east, z=south, water at y=0."""
import numpy as np, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME=os.path.join(ROOT,'game'); CACHE=os.path.join(ROOT,'.cache'); os.makedirs(CACHE,exist_ok=True)
SIZE=4096.0; N=2048; CELL=SIZE/N; CHUNK=128
SPAWN=(-190.,150.); LAKE=(-90.,-390.); CASTLE=(-480.,-800.); CASTLE_Y=104.
CITY=(1180.,330.); CITY_R=640.; CITY_Y=6.; STREET=100.; ROADW=16.
SUBURB=(520.,560.); SUBURB_Y=17.; JUNGLE=(-1130.,560.); LAGOON=(-1180.,640.); MESA=(1050.,-960.)
RING_A=(-700.,-1080.); RING_B=(1080.,-330.)
RIVER=[(-90,-390),(10,-210),(110,-60),(150,110),(90,300),(-30,480),(-60,700),(40,920),(110,1180),(120,1500),(120,1900)]
BRIDGE=(150.,95.)
ROADS={'castle':[(-190,150),(-250,40),(-330,-110),(-400,-250),(-440,-390),(-420,-500),(-480,-590),(-480,-664)],
 'east':[(-190,150),(-90,130),(20,95),(150,95),(280,100),(370,190),(400,330),(430,440),(508,496),(592,526),(674,530)],
 'jungle':[(-190,150),(-330,230),(-470,330),(-620,390),(-780,450),(-930,560),(-1060,600)],
 'lane':[(430,440),(414,530),(444,628),(520,678),(592,640),(612,582),(592,526)],
 'mesa':[(280,100),(420,-60),(560,-260),(720,-480),(860,-680),(980,-840)]}
# hand-placed landmarks: name -> x, z, yaw, radius of levelled ground
SITES=dict(gate=(-217,101,-2.64,0),colossus=(-420,-148,.70,26),chapel=(-42,232,-2.07,24),towerA=(-548,-416,.6,10),towerB=(74,-566,2.2,10),towerC=(182,818,0.,10),arcade=(-84,-232,.12,18),sword=(-506,262,.9,12),elder=(330,-190,0.,24),gate2=(-640,397,-1.27,0),
 field1=(-352,-206,0.,0),field2=(-300,-70,0.,0),bridgeward=(262,86,0.,0))
# ---- the second island. Its own tile, local metres; add X2 to x for the place in the world
GAP=2048. # metres of open sea between the two tiles (GAP in game/scripts/world.gd)
X2=-4096.-GAP; THRONE=(300.,150.); THRONE_Y=48.; KILN=(-900.,-560.)
SITES2=dict(landing=(1530,-800,0.,46,70.),throne=(300,150,0.,0,None),warforge=(1010,-1010,.5,46,None),gatefield=(760,960,2.5,58,None),prison=(1270,240,-1.2,42,None),bones=(900,560,.4,0,None),pit=(620,-1330,0.,40,None),firegate=(-545,335,np.pi/2,30,None),kilnhall=(-860,700,0.,96,None),circle=(-1290,190,.7,50,None),shrine=(-420,-1180,.2,38,None),grove=(-560,1090,0.,0,None),anvil=(-1240,1010,.9,36,None))
ROADS2=dict(pilgrim=[(1530,-800),(1430,-808),(1290,-770),(1140,-660),(1010,-520),(880,-360),(760,-240),(640,-130),(520,-30),(430,45),(372,92)],
 west=[(226,166),(120,190),(0,222),(-140,262),(-290,300),(-430,322),(-545,335),(-660,380),(-740,480),(-800,590),(-860,700)],
 forge=[(1140,-660),(1090,-780),(1050,-900),(1010,-1010)],south=[(1010,-520),(1130,-300),(1200,-60),(1270,240),(1130,470),(960,760),(760,960)],coastw=[(-660,380),(-860,300),(-1080,230),(-1290,190)],anvil=[(-860,700),(-1000,820),(-1130,930),(-1240,1010)])
FELRIVERS=dict(east=[(560,270),(760,330),(960,330),(1130,400),(1330,430),(1560,520),(1800,600)],south=[(330,430),(380,640),(470,860),(440,1100),(540,1330),(560,1600),(600,1850)],north=[(760,-1180),(840,-1330),(800,-1500),(860,-1750)])
LAVARIVERS=dict(east=[(-850,-520),(-740,-470),(-600,-430),(-470,-330),(-420,-190),(-450,-40),(-520,120)],south=[(-920,-500),(-960,-380),(-1010,-220),(-960,-60),(-1010,80),(-1000,250)],west=[(-960,-580),(-1100,-600),(-1240,-540),(-1400,-560),(-1560,-500)],north=[(-880,-620),(-840,-760),(-900,-900),(-840,-1060),(-900,-1230)])
# The bridge: castle rock, a long climb, two turns down round a point over the deepest water, through that point, two turns up on the other side of the same coil, and away.
# s counts metres of road, near enough. The coil is the same turned half round, so one strand lies midway between the turns of the other.
SPAN_M=96.;COIL=(-604.-(3968.+16.)/2+8.,-800.);COIL_R=106.5;COIL_TURN=672.;COIL_P=64.;S_DOWN,S_LOW,S_MID,S_UP,S_OUT,SPAN_L=2032.,3376.,3544.,3712.,5056.,7072.
def _her(s,S,v,m0,m1): # a smooth line through the points, level at every crest, with the slopes given at its ends
    S,v=np.array(S,float),np.array(v,float);d=np.diff(v)/np.diff(S);m=np.r_[m0,[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d[:-1],d[1:])],m1];i=np.clip(np.searchsorted(S,s,'right')-1,0,len(S)-2);h=S[i+1]-S[i];t=(s-S[i])/h
    return (2*t**3-3*t*t+1)*v[i]+(t**3-2*t*t+t)*h*m[i]+(3*t*t-2*t**3)*v[i+1]+(t**3-t*t)*h*m[i+1]
def _coil(s): # S_DOWN to S_MID: down the first strand and in to the middle -> x, z from the middle, and y
    if s<S_LOW: a=np.pi/2+2*np.pi*(s-S_DOWN)/COIL_TURN;return COIL_R*np.cos(a),COIL_R*np.sin(a),144.-COIL_P*(s-S_DOWN)/COIL_TURN
    t=(s-S_LOW)/(S_MID-S_LOW);a=np.pi/2+np.pi*t;r=COIL_R/2;return r*np.cos(a),r+r*np.sin(a),16.-16.*t+8.*t*t
def _span(s):
    k=COIL_P/COIL_TURN;e=lambda t:t*t*(3-2*t)
    if s<16.: return -604.-s,104+.6*s/16.,-800.,0.
    if s<S_DOWN: t=(s-16.)/(S_DOWN-16.);return -620.+(COIL[0]+620.)*t,float(_her(s,[16,500,1100,1640,S_DOWN],[104.6,118,140,152,144],.02,-k)),-800.+COIL_R*e(t),0.
    if s<S_MID: x,z,y=_coil(s);return COIL[0]+x,y,COIL[1]+z,0.
    if s<S_OUT: x,z,y=_coil(2*S_MID-s);return COIL[0]-x,y,COIL[1]-z,0.
    t=min((s-S_OUT)/(SPAN_L-S_OUT),1.);w=np.sin(np.pi*t)**.7*e(min(t*6,1.))*e(min((1-t)*6,1.));q=2*np.pi*(s-S_OUT)/504.
    return COIL[0]+(-4588.-COIL[0])*t-(s-SPAN_L)*(s>SPAN_L),float(_her(min(s,SPAN_L),[S_OUT,5440,6000,6500,6850,SPAN_L],[144,153,132,104,80,70.1],k,0.)),-800.-COIL_R*e(1-t)+13.*w*np.sin(q),3.5*w*np.cos(q)
def span(s): # a point of the bridge: x, y, z, bank in degrees
    a=np.asarray(s,float);return np.array(_span(float(a))) if a.ndim==0 else np.array([_span(float(q)) for q in a.ravel()]).reshape(*a.shape,4)
def spanframe(s): # right, up, forward at s, as columns
    a,b=span(s-1.),span(s+1.);f=(b-a)[:3];f/=np.linalg.norm(f);r=np.cross(f,[0,1.,0]);r/=np.linalg.norm(r);u=np.cross(r,f);w=np.radians(span(s)[3]);return np.stack([r*np.cos(w)+u*np.sin(w),u*np.cos(w)-r*np.sin(w),f],1)
def city_cells(): # the street grid: (i,j) of every built block
    return [(i,j) for i in range(-7,7) for j in range(-7,7) if np.hypot(i*100+50,j*100+50)<=585 and CITY[1]+j*100+50<=1000 and (i,j)!=(-6,1)]
def city_dist(X,Z): # distance outside the built grid (0 inside); the wall stands 15 m out
    d=np.full(np.broadcast(X,Z).shape,1e9,'f4');C=city_cells()
    for j in {c[1] for c in C}:
        I=[c[0] for c in C if c[1]==j];x0=CITY[0]+min(I)*100;x1=CITY[0]+(max(I)+1)*100;z0=CITY[1]+j*100;d=np.minimum(d,np.hypot(np.maximum(np.maximum(x0-X,X-x1),0),np.maximum(np.maximum(z0-Z,Z-z0-100),0)))
    return d
def city_wall(): # -> bays and corners following the grid: [(kind,x,z,yaw)]; +z faces out
    C=set(city_cells());E=[];O=15.
    for i,j in C:
        for dx,dz in((1,0),(-1,0),(0,1),(0,-1)):
            if (i+dx,j+dz) not in C: E.append((dx,dz,i,j))
    out=[];seen=set()
    for dx,dz,i,j in E:
        if (dx,dz,i,j) in seen: continue
        ax=(0,1) if dx else (1,0);a=(i,j)
        while (dx,dz,a[0]-ax[0],a[1]-ax[1]) in E: a=(a[0]-ax[0],a[1]-ax[1])
        n=0;b=a
        while (dx,dz,*b) in E: seen.add((dx,dz,*b));n+=1;b=(b[0]+ax[0],b[1]+ax[1])
        w=lambda c:np.array([CITY[0]+c[0]*100+(100 if dx>0 else 0),CITY[1]+c[1]*100+(100 if dz>0 else 0)],float)+np.array([dx,dz])*O
        p0=w(a);t=np.array(ax,float);L=n*100.
        e0=O if (a[0]-ax[0]+dx,a[1]-ax[1]+dz) not in C else -O; e1=O if (b[0]+dx,b[1]+dz) not in C else -O
        yaw=np.arctan2(dx,dz);
        for c in(p0-t*e0,p0+t*(L+e1)): out.append(('cw_tower',*c,yaw))
        gates=[k*100. for k in range(1,n) if (dx,dz,round((p0+t*k*100)[0]),round((p0+t*k*100)[1])) in GATES]
        sl=[k for k in np.arange(0,L,1.) if dz>0 and abs((p0+t*k)[0]-CITY[0]-50)<.5]
        N_=int(np.ceil((L+e0+e1-30)/20)) or 1;st=(L+e0+e1)/2-e0-(N_-1)*10
        for k in range(N_):
            u=st+k*20;q=p0+t*u
            if any(abs(u-g)<19 for g in gates) or any(abs(u-g)<29 for g in sl): continue
            out.append(('cw_bay',*q,yaw))
        out+= [('cw_gate',*(p0+t*g),yaw) for g in gates]+[('cw_sluice',*(p0+t*g),yaw) for g in sl]
    return out
GATES={(-1,0,565,330),(-1,0,665,530),(0,1,1080,895),(0,-1,1180,-285),(1,0,1795,330)}
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def catmull(pts,step=2.0):
    p=np.array(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(p)-2):
        n=max(2,int(np.linalg.norm(p[i+1]-p[i])/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]
        a,b,c,d=p[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(out+[p[-2][None]])
TOMB=(1062.,-892.);TOMB_YAW=-1.007;TOMB_Y=104. # the rock-cut tomb; its front looks back down the red road
def larkruns(H,cdist,off,step=1.4): # the suburb's kerbs and pavements: lines of points beside both roads, broken where the roads meet. [(n,3)]
    lp,ep=catmull(ROADS['lane'],1.),catmull(ROADS['east'],1.);out=[]
    for p,o in((lp,ep),(ep,lp)):
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];u=np.arange(1.,L[-1]-1,step);c=np.stack([np.interp(u,L,p[:,k]) for k in(0,1)],1);t=np.roll(c,-2,0)-np.roll(c,2,0);t[:2]=t[2];t[-2:]=t[-3];t/=np.hypot(*t.T)[:,None];n=np.stack([-t[:,1],t[:,0]],1)
        for s in(-1,1):
            e=c+n*s*off;k=c+n*s*4.15;ok=(np.hypot(c[:,0]-SUBURB[0],c[:,1]-SUBURB[1])<176)&(cdist(c[:,0],c[:,1])>24)&(np.hypot(k[:,None,0]-o[None,:,0],k[:,None,1]-o[None,:,1]).min(1)>7.6);i=0
            y=np.convolve(np.pad(H(e[:,0],e[:,1]),2,'edge'),np.ones(5)/5,'valid')
            while i<len(e):
                j=i
                while j<len(e) and ok[j]: j+=1
                if j-i>3: out.append(np.stack([e[i:j,0],y[i:j],e[i:j,1]],1))
                i=j+1
    return out
