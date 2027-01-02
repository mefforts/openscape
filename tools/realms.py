"""The realms: whole countries of somebody else's, two and a half kilometres across, each with one thing at its heart that is seen for a day's ride. Run after cities.py:  python tools/realms.py [names] [--new]     (needs GODOT)
One function below for each, in metres, +z towards the road it is come upon from. A site once found is kept in world/realms.json; --new looks again (do hollows.py and everything after it again then).
Output: game/world/realms.json, rows {id zone name sub x z y yaw r; track swell level clear: rows for ways.gd; parts: [{x z put}] what stands on the ground (towns.gd, pool 3); grow: trees and rocks (wilds.gd);
far: [[model, x, y, z, turned, pitched, size, motion], ...] the great things and all that hangs in the air (realms.gd)}. Models rl_*: tools/realm_*.py."""
from precincts import *
from realmways import stair,edge
import importlib.util
sp=importlib.util.spec_from_file_location('bnd',os.path.dirname(os.path.abspath(__file__))+'/bounds.py');bnd=importlib.util.module_from_spec(sp);sp.loader.exec_module(bnd)
BO={}
def size(m):
    if m not in BO: r=bnd.bounds(f'{GAME}/models/{m}.glb');BO[m]=r.get('mesh') or r.get('det') or next(iter(r.values()))
    return BO[m]
class Realm(Ground):
    def __init__(s,k,zone,room): Ground.__init__(s,k,'realm',zone,k*977+31,room);s.sky=[];s.walk=[];s.flat=[];s.pits=[];s.live=[];s.disc=[];s.hero=[]
    def rad(s,m,k=1.): q=size(m);return max(-q[0],q[3],-q[2],q[5])*k
    def big(s,m,x,z,turn=0.,size=1.,sunk=.6,lean=0.,wood_=0,tight=.86,flat=False): # as in Ground, for pieces by their whole name
        if '_' not in m: m='ow_'+m
        r=s.rad(m,size)
        if any(math.hypot(x-q[0],z-q[1])<(r+q[2])*tight for q in s.B) or math.hypot(x,z)<s.room*.8: return False
        s.B.append((x,z,r,m));s.put(m,x,z,turn,size,sunk,lean,r+.001*(1 if flat else 0));return True
    def hang(s,m,x,y,z,yaw=0.,pitch=0.,size=1.,move=0): s.sky.append([m,x,y,z,yaw,pitch,size,move]) # y above the heart's own ground
    def folk(s,P,n,top=None): s.live.append(([(float(p[0]),float(p[1]),p[2] if len(p)>2 else None) for p in P],n)) # a round that people walk, and how many of them; the third number of a point: how high above the heart, where it is not the ground
    def round_(s,x,z,d,n,y=None,a0=0.,a1=2*pi): s.folk([(x+d*sin(a0+(a1-a0)*k/40),z+d*cos(a0+(a1-a0)*k/40),y) for k in range(40)],n)
    def there(s,P,n,off=1.3): # up one side of a way and back down the other
        A=[];B=[]
        for i,p in enumerate(P):
            q,w=P[max(i-1,0)],P[min(i+1,len(P)-1)];dx,dz=w[0]-q[0],w[1]-q[1];l=math.hypot(dx,dz) or 1;h=p[2] if len(p)>2 else None;A.append((p[0]-dz/l*off,p[1]+dx/l*off,h));B.append((p[0]+dz/l*off,p[1]-dx/l*off,h))
        s.folk(A+B[::-1],n)
    def way(s,P,w=2.3): s.paths.append([(float(a),float(c)) for a,c in P])
    def line(s,a,d0,d1,n=20,bend=.1): return [s.pol(a+bend*sin(3.1*t),d0+(d1-d0)*t) for t in np.linspace(0,1,n)]
    def along(s,P,m,step,off,turn=0.,both=True,sz=1.,sunk=.1,start=0.,room=1.5): # things down both sides of a way
        d=-start;sg=1
        for p,q in zip(P[:-1],P[1:]):
            d+=math.dist(p,q)
            if d>=step:
                d=0;a=math.atan2(q[0]-p[0],q[1]-p[1]);sg=-sg
                for sd in ((1,-1) if both else (sg,)): x,z=q[0]+sd*off*cos(a),q[1]-sd*off*sin(a);s.put(m,x,z,a+(pi/2 if sd>0 else -pi/2)+turn,sz,sunk,0.,room)
def bough(s): # the violet tree, and hamlets about its roots
    s.hang('rl_elf_tree',0,0,0);s.walk=[tuple(p) for p in stair()[::3]];P=[(40*sin((z-90)/210.),z) for z in np.linspace(88,1180,80)];s.way(P[::-1]);s.there(P[:50],12);s.along(P,'rl_elf_lamp',34,6.5,pi)
    for z in (236,560,880): x=40*sin((z-90)/210.);s.big('rl_elf_arch',x,z,.19*cos((z-90)/210.),1.15,.4)
    k=0
    for a,d in ((.62,400),(-.66,430),(1.5,470),(-1.45,520),(2.55,450),(-2.5,480),(.95,790),(-1.05,800)): # a well, and the houses that look at it
        x,z=s.pol(a,d);s.big('rl_elf_well',x,z,a,1.,.2);n=7 if d<600 else 5
        for i in range(n): b_=a+pi+(i+1)*2*pi/(n+1)+s.u(-.1,.1);e=s.u(33,41);s.big('rl_elf_lodge' if i%3!=1 else 'rl_elf_tower',x+e*sin(b_),z+e*cos(b_),b_+pi,s.u(.92,1.1),.5)
        for i in range(6): b_=a+.5+i*pi/3;s.put('rl_elf_lamp',x+19*sin(b_),z+19*cos(b_),b_+pi/2,1.,.1,0,1.2)
        s.round_(x,z,16.5,7 if d<600 else 4);s.round_(x,z,27,6)
        Q=[(x+(0-x)*t+22*sin(6*t),z+((60 if abs(a)<1 else 0)-z)*t) for t in np.linspace(.06,1-205/d,22)];s.way(Q);s.there(Q,7);s.along(Q,'rl_elf_lamp',44,4.5,pi,False);s.dress(x,z,52,5,3)
        for i in range(3): b_=s.u(0,6.28);s.big('rl_elf_great',x+66*sin(b_),z+66*cos(b_),b_,s.u(.7,1.),.8)
    for a,d in ((.25,500),(-1.95,690),(2.1,760)): x,z=s.pol(a,d);s.big('rl_elf_temple',x,z,a,1.25,.3,flat=True);s.way([(x*(1-t),z*(1-t)) for t in np.linspace(.07,1-215/d,20)])
    for _ in range(260): a=s.u(0,6.28);d=230+1050*s.r.random()**.8;x,z=s.pol(a,d);s.big('rl_elf_great',x,z,s.u(0,6.28),s.u(.55,1.25),1.,tight=.62)
    for _ in range(46): x,z=s.pol(s.u(0,6.28),s.u(250,1200));s.big('rl_elf_lamp',x,z,s.u(0,6.28),s.u(1.,1.5),.1)
    s.hills(12,26.)
def crown(s): # the road of the dead up to the citadel
    s.hang('rl_ice_crown',0,0,0);s.hang('rl_ice_necro',390,330,210,.4,0,1.,1);s.hang('rl_ice_necro',-820,300,-260,1.2,0,.62,1);s.hang('rl_ice_necro',-460,410,760,2.1,0,.42,1)
    P=[(0,z) for z in np.linspace(200,1190,72)];s.way(P[::-1])
    s.walk=[(0,0,700),(0,0,640),(0,0,500),(0,0,350),(0,0,215),(0,0,203),(0,16,147),(0,16,112)]
    s.there([p for p in P if p[1]<900],20,2.6);[s.round_(0,z+s_*30,16,4) for z in (350,640) for s_ in (-1,1)] # they still relieve one another at the gates
    for z in (350,640,980):
        s.big('rl_ice_gate',0,z,0,1.25 if z<400 else 1.1,.5)
        for sd in (-1,1):
            for k in range(7 if z<700 else 4): s.big('rl_ice_wall',sd*(50+k*29),z-k*k*1.1,-sd*k*.05,1.,.5,tight=.5)
    for z,x in ((470,112),(800,118),(1090,105),(560,300),(330,330),(900,330)):
        for sd in (-1,1): s.big('rl_ice_zig',sd*x,z,-sd*pi/2 if x<150 else s.u(0,6.28),s.u(.95,1.25),1.2,flat=True);s.dress(sd*x,z,44,0,4)
    for z in range(250,1180,62):
        for sd in (-1,1): s.big('rl_ice_spire',sd*(22+3*(z%3)),z+s.u(-4,4),s.u(0,1),s.u(.42,.72),.4,s.u(-.04,.04))
    for k in range(70): a=s.u(.5,5.8);d=s.u(260,1150);x,z=s.pol(a,d);s.big('rl_ice_spire',x,z,s.u(0,6.28),s.u(.6,1.7),1.,s.u(-.16,.16))
    for a,d,k in ((-1.15,520,1.1),(1.9,640,1.3),(2.9,520,.9),(.95,1010,1.)): x,z=s.pol(a,d);s.big('rl_ice_bones',x,z,s.u(0,6.28),k,.3)
    for k in range(15): a=pi+(k-7)*.30;x,z=s.pol(a,360);s.big('rl_ice_wall',x,z,a,1.25,.6,tight=.5)
    for _ in range(70): x,z=s.pol(s.u(.3,6.),s.u(280,1100));s.put(s.r.choice(('graves_a','graves_b','mourner_b','mourner_d','battlefield','ruin_wall')),x,z,s.u(0,6.28),1.1,.15,0,6.)
    for a,d in ((1.3,800),(-1.7,760),(2.4,860),(-2.6,900)): s.field('crypt',a,d,1.1,0,3);s.field('hall',a+.3,d+120,1.,0,2)
    s.hills(15,40.)
def muster(s): # the camp that turned into a city
    s.hang('rl_war_hall',0,0,0);s.walk=[(0,0,300),(0,0,200),(0,0,110),(0,0,76),(0,9,45)];P=s.line(0,92,1180,76,.05)[::-1];s.way(P);s.there(P[-44:],22);s.flat.append((0,0,395));[s.round_(0,0,d,n) for d,n in ((112,14),(165,16),(238,16),(300,14))]
    X=lambda z: z*sin(.05*sin(3.1*(z-92)/1088.));Z=lambda z: z*cos(.05*sin(3.1*(z-92)/1088.))
    for z in (345,690): s.big('rl_war_gate',X(z),Z(z),0,1.15,.5)
    for d,a0 in ((345,.14),(690,.075)): # two rings of sharpened trunks, and a tower at every fifth
        n=int(2*(pi-a0)*d/31);
        for k in range(n):
            a=a0+(2*pi-2*a0)*(k+.5)/n
            if d>600 and (k*7)%13<4: continue # it was never quite finished
            x,z=s.pol(a,d);s.put('rl_war_tower' if k%6==3 else 'rl_war_wall',x,z,a,1.,.5,0,7. if k%6==3 else 3.);s.B.append((x,z,15,'w'))
    for a,d in ((1.25,210),(-1.9,520)): x,z=s.pol(a,d);s.big('rl_war_pit',x,z,a+pi,1.15,-.1,flat=True);s.round_(x,z,44,14);s.round_(x,z,11,4)
    for a,d in ((-1.0,190),(-1.9,215),(2.6,200),(1.1,470),(2.2,520),(-.75,500),(-2.7,540)): x,z=s.pol(a,d);s.big('rl_war_long',x,z,a+pi+s.u(-.3,.3),1.1,.4)
    for k in range(150): # clans, each round a fire of its own, and room between them to walk
        a=s.u(0,6.28);d=s.u(140,308) if k<75 else s.u(392,650);x,z=s.pol(a,d);R=s.u(20.5,23.)
        if (abs(x-X(z))<R+22 and z>0) or any(math.hypot(x-q[0],z-q[1])<q[2]*.9+R+11 for q in s.B): continue
        t0=s.u(0,6.28);n=6;gap=s.r.randrange(n);s.put('rl_war_fire',x,z,s.u(0,6.28),1.,.05,0,3.);H_=[]
        for i in range(n):
            t=t0+i*6.283/n;hx,hz=x+R*sin(t),z+R*cos(t)
            if i==gap: # the way in, and what is kept beside it
                for sd,m in ((-1,'rl_war_rack'),(1,'rl_war_arms')): u=t+sd*.36;s.put(m,x+(R-2)*sin(u),z+(R-2)*cos(u),u+pi/2*sd+s.u(-.3,.3),1.,.1,0,3.)
                continue
            m='rl_war_'+s.r.choice(('hut','hut','tent','tent','yurt'));s.put(m,hx,hz,t+pi+s.u(-.14,.14),s.u(.86,1.04) if m!='rl_war_yurt' else .92,.3,0,8.);H_.append((hx,hz,10.,m))
        u=t0+s.u(0,6.28);s.put(s.r.choice(('rl_war_rack','rl_war_arms')),x+12*sin(u),z+12*cos(u),u+s.u(-.4,.4),1.,.1,0,3.)
        s.B+=H_+[(x,z,12.,'c')];s.round_(x,z,9.2,3)
    for a,d in ((.9,330),(-1.35,335),(2.9,318),(.55,430),(-2.3,610)): x,z=s.pol(a,d);s.big('rl_war_forge',x,z,a+pi+s.u(-.4,.4),1.25,.2)
    for k in range(120): # and everybody who came later
        a=s.u(0,6.28);d=s.u(112,325) if k<60 else s.u(372,668);x,z=s.pol(a,d)
        if abs(x-X(z))>16 or z<0: s.big('rl_war_'+s.r.choice(('hut','tent','tent','yurt')),x,z,a+pi+s.u(-.7,.7),s.u(.85,1.1),.3,tight=1.02)
    for z in range(130,1150,46):
        for sd in (-1,1): s.big('rl_war_totem' if (z//46)%3 else 'rl_war_tower',X(z)+sd*(11+2*((z//46)%2)),Z(z),s.u(-.2,.2),s.u(.9,1.2),.3)
    for _ in range(30): x,z=s.pol(s.u(0,6.28),s.u(730,1230));s.big('rl_war_rock',x,z,s.u(0,6.28),s.u(.6,1.7),1.5);
    for _ in range(40): x,z=s.pol(s.u(0,6.28),s.u(130,1100));s.big('rl_war_totem',x,z,s.u(0,6.28),s.u(.8,1.3),.3)
    for _ in range(22): x,z=s.pol(s.u(0,6.28),s.u(700,1150));s.put('battlefield',x,z,s.u(0,6.28),1.,.1,0,6.)
    for _ in range(8): x,z=s.pol(s.u(0,6.28),s.u(760,1100));s.big('rl_war_hut',x,z,s.u(0,6.28),1.,.3)
    s.hills(12,30.)
def tide(s): # ring after ring of it, and water between
    s.hang('rl_gild_palace',0,0,0);R1,R2=246.,372.
    def ring(R,bridges):
        n=int(round(2*pi*R/30));
        for k in range(n): a=2*pi*k/n;x,z=s.pol(a,R);s.put('rl_gild_canal',x,z,a+pi/2,2*pi*R/n/30.*1.012,1.0,0,15.)
        for k in range(int(2*pi*R/7)): a=k*7/R;x,z=s.pol(a,R);s.pits.append((x,z,-5.4,10.5))
        for a in bridges: x,z=s.pol(a,R);s.put('rl_gild_bridge',x,z,a+pi/2,1.,.95,0,19.)
    B1=[k*pi/4 for k in range(8)];ring(R1,B1);ring(R2,B1)
    deck=lambda d: next((.12+6.6*sin(pi*(d-R_+19)/38)**.9 for R_ in (R1,R2) if abs(d-R_)<18.9),.03)
    s.walk=[(0,deck(d),d) for d in np.arange(470.,160.,-4.)]+[(0,0,154),(0,26,91),(0,26,80)]
    for k in range(8): s.there([(*s.pol(k*pi/4,d),deck(d)) for d in np.arange(160,456,2.)],11,2.0) # over every bridge
    for d,n,y in ((178,16,.03),(R1-14,10,.13),(R1+14,16,.13),((R1+R2)/2,16,.03),(R2-14,14,.13),(R2+14,16,.13),(R2+45,16,.03)): s.round_(0,0,d,n,y)
    def houses(R,face,step=17.2,gap=13.):
        n=int(2*pi*R/step)
        for k in range(n):
            a=2*pi*(k+.5)/n
            if min(abs((a-g+pi)%(2*pi)-pi) for g in B1)*R<gap: continue
            x,z=s.pol(a,R);s.put('rl_gild_house_'+s.r.choice('aabcc'),x,z,a+(0 if face>0 else pi),1.,.95,0,8.)
    houses(R1+28,-1);houses(R2-28,1);houses(R2+28,-1);houses(R2+62,1)
    for k in range(8): # where the ways cross
        a=k*pi/4;t=a+pi/8
        s.put('rl_gild_fount',*s.pol(t,190),t+pi,1.,.3,0,8.);q=a+.075;s.put('rl_gild_spire' if k%2 else 'rl_gild_fount',*s.pol(q,309),a+pi,1.,.3,0,8.)
        for d in np.arange(168,470,18.): # lamps down both sides of every way
            for sd in (-1,1):
                if min(abs(d-R1),abs(d-R2))>22: x,z=s.pol(a,d);s.put('rl_gild_lamp',x+sd*8*cos(a),z-sd*8*sin(a),a+(pi if sd>0 else 0),1.15,.05,0,1.)
        if k: s.way([s.pol(a,d) for d in np.linspace(700,472,14)])
    for k in range(40): # trees about the palace
        a=2*pi*(k+.5)/40
        for d in (172,208): abs((a+pi/8)%(pi/4)-pi/8)*d>12 and s.put('rl_gild_tree',*s.pol(a+(.04 if d>200 else 0),d),s.u(0,6.28),s.u(.85,1.1),.1,0,3.)
    n=int(2*pi*462/31.5)
    for k in range(n):
        a=2*pi*k/n
        if abs((a+pi/8)%(pi/4)-pi/8)*462>24: x,z=s.pol(a,462);s.put('rl_gild_arcade',x,z,a,1.02,.9,0,9.)
    for k in range(8):
        for sd in (-1,1): x,z=s.pol(k*pi/4+sd*.047,462);s.put('rl_gild_spire',x,z,k*pi/4,.82,.2,0,9.)
    P=[(0,z) for z in np.linspace(1180,472,50)];s.way(P);s.there(P,12);s.along(P,'rl_gild_lamp',32,6,0);s.along(P,'rl_gild_tree',32,13,0,sz=1.1,room=3.,start=16)
    for _ in range(40): x,z=s.pol(s.u(0,6.28),s.u(530,1150));s.big('rl_gild_house_b',x,z,s.u(0,6.28),1.,.5) and [s.big('rl_gild_tree',x+19*sin(q),z+19*cos(q),q,s.u(.8,1.1),.1) for q in (0,1.7,3.1,4.4)]
    for _ in range(90): x,z=s.pol(s.u(0,6.28),s.u(510,1200));s.big('rl_gild_tree',x,z,s.u(0,6.28),s.u(.8,1.3),.1)
    for a in (.8,-.9,2.4,-2.3): s.big('rl_gild_spire',*s.pol(a,760),a+pi,1.1,.4)
    s.hills(8,18.)
def sun(s): # the way of the processions, and what the sand has left of the rest
    s.hang('rl_sun_pyramid',0,0,0);s.walk=[(0,0,330),(0,0,200)]+[(0,(k+e)*14.,(132-k*12.4)*.955+(10.6 if e==0 else -1.5)) for k in range(9) for e in (0,1)]+[(0,126,24)]
    for x,z,k in ((-470,-230,.42),(430,-380,.34)): s.hang('rl_sun_pyramid',x,-2,z,.3,0,k);s.flat.append((x,z,140*k));s.B.append((x,z,150*k,'p'))
    P=[(0,z) for z in np.linspace(1190,160,74)];s.way(P);s.there(P[:38],14,3.);s.there(P[36:],14,3.)
    for z in (560,1010): s.big('rl_sun_gate',0,z,0,1.,.5)
    for z in (245,365,480): [s.big('rl_sun_lion',sd*42,z,-sd*pi/2,.72,.4) for sd in (-1,1)]
    for z in (625,800,960): [s.big('rl_sun_king',sd*31,z,-sd*pi/2+sd*.5,1.,.4) for sd in (-1,1)]
    for z in (300,425,530,700,880,1090): [s.big('rl_sun_obelisk',sd*(25 if z>500 else 20),z,0,.8 if z<560 else 1.,.5,s.u(-.03,.03)) for sd in (-1,1)]
    for a,d,t in ((.95,330,.2),(-1.0,350,-.4),(1.9,390,.9),(-2.0,420,1.3),(.5,820,0),(-.55,780,.3),(2.9,520,0)): x,z=s.pol(a,d);s.big('rl_sun_row',x,z,a+t,1.1,.5)
    for a,d in ((.85,560),(-.8,540),(1.5,640),(-1.55,620),(.38,1000),(-.4,960)): # quarters of the living
        x0,z0=s.pol(a,d)
        s.round_(x0,z0,30,8);s.round_(x0,z0,52,8);s.round_(x0,z0,80,7)
        for k in range(46):
            q=s.u(0,6.28);e=8+84*s.r.random()**.7;s.big('rl_sun_house_'+s.r.choice('aabbc'),x0+e*sin(q),z0+e*cos(q),s.r.choice((0,1,2,3))*pi/2+a+s.u(-.1,.1),s.u(.9,1.15),.2,tight=1.02)
        s.way([(x0*t,z0*t) for t in np.linspace(.9,.42,12)])
    for _ in range(36): x,z=s.pol(s.u(0,6.28),s.u(300,1180));s.big(s.r.choice(('rl_sun_obelisk','rl_sun_row','rl_sun_king','rl_sun_lion','rl_sun_row')),x,z,s.u(0,6.28),s.u(.6,1.),s.u(1.,7.),s.u(-.14,.14))
    for a,d in ((1.3,820),(-1.25,860),(2.4,800),(-2.5,760)): x,z=s.pol(a,d);s.dress(x,z,40,14,2)
    s.hills(22,46.)
RIM=dict(a=46,b=36,c=22,d=7.5)
def acres(s): # down here what is left; up there the rest of it, one field after another to the ship
    s.hang('rl_void_ship',0,345,0,.3,0,1.,1);r=random.Random(77);n=17;S=[];a=0.;prev=None
    for i in range(n): # the way up: field after field in a winding stair of them, joined by light
        k='abcbabcacbabcabab'[i];y=17+i*16.5;d=300-i*10.5
        if prev is None: a=.0
        else:
            L_=(RIM[k]+RIM[prev[3]])*.9+30.;e=2*math.asin(min(.99,L_/2/max((d+prev[4])/2,1)));a+=e
        S.append((d*sin(a),y,d*cos(a),k,d,r.uniform(0,6.28)));prev=S[-1];s.hang('rl_void_shard_'+k,*S[-1][:3],S[-1][5])
    S.insert(0,(0.,.1,410.,'g',410,0));s.flat.append((0,406,26))
    for p,q in zip(S[:-1],S[1:]):
        dx,dy,dz=q[0]-p[0],q[1]-p[1],q[2]-p[2];h=math.hypot(dx,dz);yaw=math.atan2(dx,dz);r0=(8. if p[3]=='g' else edge(p[3],yaw-p[5])-2.6)/h;r1=1-(edge(q[3],yaw+pi-q[5])-.3)/h;run=h*(r1-r0);b_=max(1,int(round(math.hypot(run,dy)/30.4)))
        for j in range(b_): t=r0+(r1-r0)*(j+.5)/b_;s.hang('rl_void_bridge',p[0]+dx*t,p[1]+dy*(j+.5)/b_-.02,p[2]+dz*t,yaw,-math.atan2(dy/b_,run/b_),math.hypot(run,dy)/b_/30.4)
        L2=lambda t,y:[p[0]+dx*t,y,p[2]+dz*t];s.walk+=[L2(0,p[1]),L2(r0,p[1]),L2((r0+r1)/2,(p[1]+q[1])/2+.9),L2(r1,q[1])] # the same way in points, for whoever would try it (--realms in scripts/selftest.gd)
    s.walk.append(S[-1][:3])
    for p in S[1:]: # the farmers, who have not been told
        if p[3] in 'abc': s.round_(p[0],p[2],{'a':9.,'b':7.5,'c':4.5}[p[3]],{'a':4,'b':3,'c':2}[p[3]],p[1]+.02)
    s.round_(0,410,13,5)
    clear=lambda x,y,z,rr: all(math.hypot(x-(p[0]*(1-t)+q[0]*t),z-(p[2]*(1-t)+q[2]*t))>rr+(40 if t in(0,1) else 12) or abs(y-(p[1]*(1-t)+q[1]*t))>rr*1.5+16 for p,q in zip(S[:-1],S[1:]) for t in(0,.25,.5,.75,1))
    for i in range(54): # what drifts about, out of reach or nearly, and never in the way
        for _ in range(60):
            a=r.uniform(0,6.28);d=r.uniform(330,1150);k=r.choice('abccdddd');sz=r.uniform(.5,1.5);y=r.uniform(36,260)
            if clear(d*sin(a),y,d*cos(a),RIM[k]*1.25*sz): break
        s.hang('rl_void_shard_'+k,d*sin(a),y,d*cos(a),r.uniform(0,6.28),0,sz,2)
    x0,y0,z0=S[3][:3] # and a harder way, for those who would rather jump
    for i in range(46):
        t=i/45;a=2.2+t*5.4;d=250-96*t;x,y,z=d*sin(a),3+t*150,d*cos(a)
        if clear(x,y,z,6): s.hang('rl_void_shard_d',x,y,z,r.uniform(0,6.28),0,.62+.2*r.random())
    for k in range(9): a=k*2*pi/9+.35;x,z=s.pol(a,400+60*(k%2));s.big('rl_void_pylon',x,z,a,1.15,.6)
    for a,d in ((.75,560),(-.85,600),(2.3,520),(-2.2,660)): x,z=s.pol(a,d);s.big('rl_void_dome',x,z,a+pi,1.15,.5,flat=True);s.way([(x*(1-t)+18*sin(5*t),z*(1-t)) for t in np.linspace(.08,.66,20)])
    P=[(30*sin(z/170.),z) for z in np.linspace(1180,420,60)];s.way(P);s.there(P[-34:],14)
    for k in range(40): x,z=s.pol(s.u(0,6.28),s.u(150,1150));s.big('rl_void_shard_c',x,z,s.u(0,6.28),s.u(.4,1.1),s.u(-2,6.),0.)
    for k in range(34): x,z=s.pol(s.u(0,6.28),s.u(200,1200));s.heap(x,z,-s.u(7,19),s.u(26,62)) # where they came out
    s.hills(8,24.)
ALL=dict(
 bough=dict(zone='Duskmire',fn=bough,ground=2,who='glow',room=190,name='The Evening Bough',sub='It was already evening when they planted it. They have kept it so.',hint='a violet tree with its head in the clouds, and lamps in it'),
 crown=dict(zone='Frostmarch',fn=crown,ground=1,who='north',reach=2300,room=190,name='The Cold Crown',sub='Nobody has sat in it since. Something keeps the lamps.',hint='a black crown on the ice, and a cold light standing up out of it'),
 acres=dict(zone='Violet Steppe',fn=acres,ground=3,who='steppe',room=130,name='The Unmoored Acres',sub='The land let go, one field at a time, and nobody had the heart to tell the farmers.',hint='fields, high up, with nothing under them'),
 muster=dict(zone='Ochre Reach',fn=muster,ground=4.033,room=105,wide=420,open=660,who='kiln',sq=256,name='The Red Muster',sub='They camped here for one night. The argument about where to go next is in its ninetieth year.',hint='smoke, and a skull the size of a barn with lamps in its eyes'),
 tide=dict(zone='Halcyon Shore',fn=tide,ground=5.0478,even=1,rings=[[246.,8.6],[372.,8.6]],room=490,who='lamp',sq=256,name='The Gilded Tide',sub='Nobody has gone to bed since it was founded. It is beginning to show.',hint='a violet dome with gold rings going round it'),
 sun=dict(zone='Bonewhite',fn=sun,ground=6,room=205,wide=420,who='sand',sq=256,name='The Sunken Sun',sub='They built it a house so that it would stay. It has, mostly.',hint='a hill with corners, and a second sun on top of it'))
G_=256.;M_=2048
def bake():
    only=[a for a in sys.argv[1:] if a[0]!='-'];W=lambda n: json.load(open(f'{GAME}/world/{n}.json',encoding='utf8'));L=W('land');raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512);ow4=np.kron(own,np.ones((4,4),'u1'));Z=[z['name'] for z in L['zones']]
    f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);R=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4).astype(float);R=R[R[:,3]>0];TT=W('ways')['towns'];CI={c['i']:c['r'] for c in W('cities')['towns']};T=np.array([[t['x'],t['q'],max(t['r'],CI.get(i,0))] for i,t in enumerate(TT)])
    V=W('vistas');V=V if isinstance(V,list) else V['at'];G=W('greats')['at'];F=np.array([[q[2],q[3],60] for k in('finds','finds2','stairs') for q in W(k)]+[[q[1],q[2],150] for q in W('climbs')]+[[q[1],q[2],44*float(q[5])+16] for q in V]+[[q['wide'] and q['mouths'][0][0],q['mouths'][0][2],70] for q in W('caves') if 'wide' in q]+[[q['x'],q['z'],q['r']+40] for q in W('places')])
    FAR_=np.array([[q[2],q[3]] for q in G]+[[q[1],q[2]] for q in W('seats')]+[[q['x'],q['z']] for q in W('places')],float);old={q['id']:q for q in W('realms')} if os.path.exists(GAME+'/world/realms.json') else {};h=None;out=[];taken=[(q['x'],q['z']) for q in old.values()]
    for k,(id_,D) in enumerate(ALL.items()):
        if only and id_ not in only:
            if id_ in old: out.append(old[id_])
            continue
        z=Z.index(D['zone']);room=D['room']
        if id_ in old and '--new' not in sys.argv: X,Z_,y,a=(old[id_][q] for q in('x','z','y','yaw'))
        else:
            if h is None: c=(np.arange(M_)-M_/2)*G_+G_/2;gx,gz=np.meshgrid(c,c);h=ask(gx,gz,32.);hi,lo=mxmn(h,4);r1,r0=mxmn(h,1)
            m=(ow4==z)&(lo>4)&(np.abs(gx)<240000)&(np.abs(gz)<240000);p=np.stack([gx[m],gz[m]],1);rel=(hi-lo)[m]*.6+(r1-r0)[m]*1.6
            dT=(np.hypot(p[:,None,0]-T[None,:,0],p[:,None,1]-T[None,:,1])-T[None,:,2]).min(1);dG=np.hypot(p[:,None,0]-FAR_[None,:,0],p[:,None,1]-FAR_[None,:,1]).min(1);q=(dT>1500)&(dG>4300)
            if taken: q&=np.array([min(math.hypot(u-v[0],w-v[1]) for v in taken)>9000 for u,w in p])
            p,rel=p[q],rel[q];dF=(np.hypot(p[:,None,0]-F[None,:,0],p[:,None,1]-F[None,:,1])-F[None,:,2]).min(1);dR=np.array([np.hypot(R[::5,0]-u,R[::5,2]-w).min() for u,w in p]);sc=rel+np.where(dF<room+60,90,0)+np.where(dR<room+90,300,0)+np.clip(dR-1000,0,9e9)*.03;print(id_,len(p),'sites')
            best=None;an=np.arange(16)*pi/8
            for i in np.argsort(sc)[:60]: # look closer
                rr=np.array([0,.4,.8,1.15]);A=ask(p[i,0]+(rr[:,None]*room*np.sin(an)).ravel(),p[i,1]+(rr[:,None]*room*np.cos(an)).ravel(),4.) if best is None or i<10**9 and len(np.argsort(sc))<1 else None
                if A is None: break
                best=(i,A)
            ii=np.argsort(sc)[:40];rr=np.array([.3,.7,1.1]);wd=D.get('wide',room);qx=np.concatenate([p[i,0]+(rr[:,None]*wd*np.sin(an)).ravel() for i in ii]);qz=np.concatenate([p[i,1]+(rr[:,None]*wd*np.cos(an)).ravel() for i in ii]);H=ask(qx,qz,4.).reshape(len(ii),-1);v=(H.max(1)-H.min(1))+sc[ii]*.5;j=int(v.argmin());X,Z_=(float(w) for w in p[ii[j]]);y=float(np.percentile(H[j],55));q=int(np.hypot(R[:,0]-X,R[:,2]-Z_).argmin());a=math.atan2(R[q,0]-X,R[q,2]-Z_);print('   found at',round(X),round(Z_),'relief %.1f'%(H[j].max()-H[j].min()),'road at %.0f m'%math.hypot(R[q,0]-X,R[q,2]-Z_))
        taken.append((X,Z_));s=Realm(k+40,L['zones'][z],room);D['fn'](s);ca,sa=cos(a),sin(a);loc=lambda x,w: (X+x*ca+w*sa,Z_-x*sa+w*ca)
        near=R[np.hypot(R[:,0]-X,R[:,2]-Z_)<1800];Tn=T[np.hypot(T[:,0]-X,T[:,1]-Z_)<2800];Fn=F[np.hypot(F[:,0]-X,F[:,1]-Z_)<1900];rd=lambda x,w: np.hypot(near[:,0]-x,near[:,2]-w).min() if len(near) else 999.
        fit=lambda x,w,r: rd(x,w)>r+6 and (not len(Tn) or (np.hypot(Tn[:,0]-x,Tn[:,1]-w)-Tn[:,2]).min()>r+20) and (not len(Fn) or (np.hypot(Fn[:,0]-x,Fn[:,1]-w)-Fn[:,2]).min()>r)
        names={os.path.basename(g)[:-4] for g in __import__('glob').glob(GAME+'/models/*.glb')};bad={p[0] for p in s.P+s.sky}-names;assert not bad,bad;P=[]
        for m,x,w,t,sz,sk,ln,rm in s.P:
            x1,z1=loc(x,w)
            if fit(x1,z1,min(rm,60) if m[:3] in('ow_','rl_') else 2.): P.append([m,x1,z1,t+a,sz,sk,ln,rm])
        Gs=[[m,*loc(x,w),t+a if s.st!='rust' or not m.startswith('st_') else 0.,sz,sk] for m,x,w,t,sz,sk in s.G];Gs=[q for q in Gs if fit(q[1],q[2],3.5 if q[0][-2:] not in('_a','_d','_e') else 8.) and math.hypot(q[1]-X,q[2]-Z_)>room*.9]
        S=[[*loc(x,w),hh,r] for x,w,hh,r in s.S];S=[q for q in S if rd(q[0],q[1])>q[3]*.7+8 and fit(q[0],q[1],q[3]*.5)];tr=[]
        for q in s.paths:
            c=np.array([loc(*v) for v in q]);o=np.array([rd(*v)>7 and fit(v[0],v[1],-8) for v in c]);i=len(c)
            while i>0 and o[i-1]: i-=1
            c=c[i:] if i<len(c)-3 else c[:0]
            if len(c)>4: tr.append(c)
        a8=np.arange(8)*pi/4;A=[np.stack([q[1]+np.r_[0,np.sin(a8)*q[7]*.8],q[2]+np.r_[0,np.cos(a8)*q[7]*.8]],1) for q in P]+tr+([np.array([[q[1],q[2]] for q in Gs])] if Gs else []);A=np.concatenate(A);H=ask(A[:,0],A[:,1],2.);o=0;put=[];level=[[round(X,1),round(y,2),round(Z_,1),room]]+[[round(loc(x,w)[0],1),round(y,2),round(loc(x,w)[1],1),r] for x,w,r in s.flat];pits=[[round(loc(x,w)[0],1),round(y+d,2),round(loc(x,w)[1],1),r] for x,w,d,r in s.pits]
        lv=max([room]+[q[2] for q in s.flat if q[0]==0 and q[1]==0]);mix=lambda hh,x,w: hh+(y-hh)*np.clip((lv+90-np.hypot(x-X,w-Z_))/90,0,1)
        for q in P:
            hh=mix(H[o:o+9],q[1]+np.r_[0,np.sin(a8)*q[7]*.8],q[2]+np.r_[0,np.cos(a8)*q[7]*.8]);o+=9;big=q[7]>9;flat=q[0] in('rl_elf_temple','rl_ice_zig','rl_void_dome','rl_elf_well','rl_elf_lodge') or q[0] in LEVEL
            if hh.min()<(1.2 if big else .8) or hh.max()-hh.min()>(26 if flat else 15 if big else 7): continue
            if flat and hh.max()-hh.min()>(3.2 if q[0] in('rl_war_hut','rl_sun_house_a','rl_sun_house_b','rl_sun_house_c') else 1.4): level.append([round(q[1],1),round(float(np.median(hh)),2),round(q[2],1),round(q[7]*1.02+1,1)])
            put.append([q[0],round(q[1],1),round(q[2],1),round(q[3]%(2*pi),2),round(q[4],2),round(q[5],2),round(q[6],2),round(q[7],1)]+([round(y,2)] if D.get('even') and math.hypot(q[1]-X,q[2]-Z_)<room-9 else []))
        tracks=[]
        for c in tr:
            hh=H[o:o+len(c)].copy();o+=len(c);hh=mix(hh,c[:,0],c[:,1]);hh=np.convolve(np.pad(hh,2,'edge'),np.ones(5)/5,'valid')
            if hh.min()<.8: j=int(np.flatnonzero(hh<.8).max())+1;c,hh=c[j:],hh[j:]
            if len(c)>4: v=[[round(float(p[0]),1),round(float(q)-.03,2),round(float(p[1]),1),2.5] for p,q in zip(c,hh)];v[-1][3]=0;tracks.append(v)
        gr=[]
        for q in Gs:
            hh=H[o];o+=1
            if hh<1.4 or any(math.hypot(q[1]-p[1],q[2]-p[2])<(p[7]*.8 if p[7]>2 else 3) for p in put if p[0][:3] in('ow_','rl_')) or any(min(math.hypot(q[1]-v[0],q[2]-v[2]) for v in w)<5 for w in tracks): continue
            gr.append([q[0],round(q[1],1),round(q[2],1),round(q[3]%(2*pi),2),round(q[4],2),round(q[5],2)])
        SQ=D.get('sq',512);sq=collections.defaultdict(list);[sq[(int(q[1]//SQ),int(q[2]//SQ))].append(q) for q in put]
        S=[q for q in S if all(math.hypot(q[0]-p[0],q[1]-p[2])>q[3]*.75+p[3] for p in level) and not any(math.hypot(q[0]-v[0],q[1]-v[2])<q[3]*.55+6 for w in tracks for v in w) and (q[2]>0 or not any(math.hypot(q[0]-p[1],q[1]-p[2])<q[3]*.7+p[7] for p in put if p[7]>9))]
        far=[[m,round(loc(x,w)[0],2),round(y+u,2),round(loc(x,w)[1],2),round((t+a)%(2*pi),4),round(pc,4),round(sz,3),mv] for m,x,u,w,t,pc,sz,mv in s.sky]
        out.append(dict(id=id_,zone=z,name=D['name'],sub=D['sub'],hint=D['hint'],ground=D['ground'],reach=D.get('reach',1500),rings=D.get('rings',[]),open=D.get('open',D['room']*.9),x=round(X,1),z=round(Z_,1),y=round(y,2),yaw=round(a,4),room=room,track=tracks,swell=[[round(q[0],1),round(q[2],2),round(q[1],1),round(q[3],1)] for q in S],level=level,pits=pits,who=D.get('who',''),live=[[[[round(loc(v[0],v[1])[0],1),round(loc(v[0],v[1])[1],1)]+([round(y+v[2],2)] if v[2] is not None else []) for v in L_],n] for L_,n in s.live],walk=[[round(loc(w[0],w[2])[0],1),round(y+w[1],1),round(loc(w[0],w[2])[1],1)] for w in s.walk],parts=[dict(x=c[0]*SQ+SQ/2,z=c[1]*SQ+SQ/2,put=v) for c,v in sq.items()],grow=gr,far=far))
        kinds=max(len({q[0] for q in v}) for v in sq.values());print('%-6s %-16s at %d %d, %4d pieces in %2d squares (most %d, %d kinds), %4d grown, %2d heaps and hollows, %2d levelled, %d ways, %d great or aloft'%(id_,D['zone'],X,Z_,len(put),len(sq),max(map(len,sq.values())),kinds,len(gr),len(S),len(level),len(tracks),len(far)))
    json.dump(out,open(GAME+'/world/realms.json','w',encoding='utf8'),separators=(',',':'))
LEVEL={'rl_war_pit','rl_war_long','rl_war_hut','rl_gild_house_b','rl_gild_spire','rl_sun_house_a','rl_sun_house_b','rl_sun_house_c','rl_sun_row','rl_sun_lion','rl_sun_king','rl_sun_gate','rl_sun_obelisk'}
FOOT['realm']=120
if __name__=='__main__': bake()
