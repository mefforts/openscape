"""The land round each wonder of the wide world, so that it has come to rest there and was not put down. Run after finds.py, stairs.py and patchwork.py:  python tools/surrounds.py     (needs GODOT, for the heights under the paths)
Output: game/world/surrounds.json, one row for each of Finds.all that has one: {i: its number among them, track: [[x, height, z, half width], ...] the path up to it from the road,
swell: [[x, how high (below nought = a hollow), z, radius], ...] heaps and hollows in the ground, put: [[model, x, z, turned, size, sunk, leaning], ...], grow: [[model, x, z, turned, size, sunk], ...] trees and rocks}.
Each kind tells its own small story (def below its name). Here +z is the way the wonder faces, x is to its left hand as one looks at it. Read by scripts/surrounds.gd, ways.gd, wilds.gd, towns.gd."""
from ways import *
import math,random
pi=math.pi;sin,cos=math.sin,math.cos
STONE={};TREE={};LOW={}
FOOT=dict(airship=22,giant=13,clock=16,dragon=20,bell=17,door=12,chess=19,orrery=17,whale=13,library=14,hands=16,spindle=16,teapot=16,carousel=14,nest=14,mask=13,marionette=19,cello=19,snail=20,typewriter=19,balloonwood=18,mirror=11,deep=8)
class Place:
    def __init__(s,i,kind,zone,seed):
        s.r=random.Random(seed);s.k=kind;s.f=FOOT[kind];s.z=zone;s.S=[];s.P=[];s.G=[];s.seed=seed
        st=zone.get('stone','slate');s.st=st;T=[t for t in zone['trees']];s.main=next((t for t in T if t.startswith('fl_')),None) or (T[0] if T else 'deadtree');s.trees=T or ['deadtree']
        s.low=[q for q in zone['low'] if not q.endswith('_b') and not q.startswith(('st_','rock','vl_','wd_','kn_','ice','reeds','lily','crag','stepping','hedge'))] or ['bush' if st not in('mesa','slag','bonestone') else 'sage']
    def u(s,a,b): return s.r.uniform(a,b)
    def pol(s,a,d): return d*sin(a),d*cos(a) # a: nought is in front
    def free(s,x,z,d=2.): return all(math.hypot(x-q[1],z-q[2])>d+q[7] for q in s.P) # of what stands there already
    # the ground
    def heap(s,x,z,h,r): s.S.append([x,z,h,r])
    def bank(s,a0,a1,d,h,r,n=6): # earth thrown up in an arc, no two heaps alike, lower towards its ends
        for k in range(n):
            t=(k+.5)/n;e=.45+.55*sin(pi*t);a=a0+(a1-a0)*t+s.u(-.10,.10);x,z=s.pol(a,d*s.u(.92,1.12));s.heap(x,z,h*e*s.u(.75,1.2),r*s.u(.85,1.2))
    def furrow(s,a,d0,d1,h,r0,r1): # where something slid: a trench that runs out, with the earth pushed up on both sides
        n=max(int((d1-d0)/(r0*.62)),3);b=s.u(-.25,.25)
        for k in range(n):
            t=k/(n-1);d=d0+(d1-d0)*t;aa=a+b*t;r=r0+(r1-r0)*t;x,z=s.pol(aa,d);s.heap(x,z,-h*(1-t*.8),r)
            for sd in(-1,1): s.heap(x+sd*cos(aa)*r*1.25,z-sd*sin(aa)*r*1.25,h*.72*(1-t*.75)*s.u(.6,1.2),r*.72)
    # what stands
    def put(s,m,x,z,turn=0.,size=1.,sunk=.06,lean=0.,room=1.2):
        if m=='hedge' and s.st in('mesa','slag','bonestone','rust','ice','last'): m,size='drywall',size*.52 # nobody waters one there
        s.P.append([m,x,z,turn,size,sunk,lean,room])
    def ring(s,ms,n,d,a0=0.,a1=2*pi,look=pi,size=1.,sunk=.06,jit=.06,room=1.2,lean=0.,skip=0.):
        ms=ms if isinstance(ms,(list,tuple)) else [ms]
        for k in range(n):
            a=a0+(a1-a0)*(k+.5)/n+s.u(-jit,jit)
            if s.r.random()<skip: continue
            x,z=s.pol(a,d*s.u(1-jit*.6,1+jit*.6));s.put(ms[k%len(ms)],x,z,a+look+s.u(-jit,jit)*2,size*s.u(.94,1.06),sunk,s.u(-lean,lean),room)
    def wall(s,n,x0,z0,x1,z1,ms=('drywall','drywall_b'),gap=()):
        t=math.atan2(-(z1-z0),x1-x0)
        for k in range(n):
            if k not in gap: s.put(ms[k%len(ms)],x0+(x1-x0)*(k+.5)/n,z0+(z1-z0)*(k+.5)/n,t+s.u(-.05,.05),1.,.1,0.,2.4)
    # what the land put there itself
    def rocks(s,n,a0,a1,d0,d1,size=1.,sunk=.35): # boulders in families, each with its small ones about it
        for _ in range(n):
            a=s.u(a0,a1);d=s.u(d0,d1);x,z=s.pol(a,d)
            if not s.free(x,z,2.4): continue
            k=size*(.62+.95*s.r.random()**2.2);s.G.append([f'st_{s.st}_{s.r.choice("bf")}',x,z,s.u(0,6.28),k,sunk*k])
            for _ in range(s.r.randint(1,4)): b=s.u(0,6.28);e=k*s.u(1.9,4.2);s.G.append([f'st_{s.st}_c',x+e*sin(b),z+e*cos(b),s.u(0,6.28),s.u(.6,1.5),.05])
    def crags(s,n,a0,a1,d0,d1,size=.8):
        for k in range(n):
            a=a0+(a1-a0)*(k+.5)/n+s.u(-.16,.16);x,z=s.pol(a,s.u(d0,d1));s.G.append([f'st_{s.st}_{s.r.choice("ade")}',x,z,s.u(0,6.28),size*s.u(.7,1.25),1.1])
    def wood(s,n,a0,a1,d0,d1,size=1.25,groups=3): # old trees, in company
        C=[(a0+(a1-a0)*(k+.5)/groups+s.u(-.25,.25),s.u(d0,d1)) for k in range(groups)]
        for _ in range(n*3):
            if n<=0: break
            a,d=s.r.choice(C);x,z=s.pol(a,d);x+=s.r.gauss(0,8);z+=s.r.gauss(0,8);e=math.hypot(x,z)
            if e<s.f+6 or abs(math.atan2(x,z))<.62 and e<75 or not s.free(x,z,3.) or any(math.hypot(x-q[1],z-q[2])<5.5 for q in s.G if q[0] in s.trees): continue
            s.G.append([s.main if s.r.random()<.62 else s.r.choice(s.trees),x,z,s.u(0,6.28),size*s.u(.75,1.3),.25]);n-=1
    def under(s,n,d0=1.,d1=1.7): # what grows at the foot of it, thick against the stone and thinning out
        for _ in range(n):
            a=s.u(.5,2*pi-.5);d=s.f*(d0+(d1-d0)*s.r.random()**1.8);x,z=s.pol(a,d)
            if s.free(x,z,1.): s.G.append([s.r.choice(s.low),x,z,s.u(0,6.28),s.u(.8,1.7),.06])
    def paving(s,z0,z1,w=2.,skip=.25): # old flagstones up to it, some of them gone
        n=int((z1-z0)/4.2)
        for k in range(n):
            if s.r.random()>skip: s.put(f'oldpave_{s.r.choice("abc")}',s.u(-.5,.5)*w,z0+(k+.5)*4.2,s.r.randrange(4)*pi/2+s.u(-.1,.1),1.,.03,0.,.4)
def back(s,h,d,r,n=6): s.bank(pi*.52,pi*1.48,d,h,r,n)
# ---- a story for each
def teapot(s):
    back(s,4.5,35,19);s.wood(8,1.2,5.1,30,54);s.paving(15,38)
    for sd in(-1,1):
        for k in range(5): a=sd*(.42+k*.21);x,z=s.pol(a,27);s.put('hedge',x,z,a,1.6,.1,0,2.)
        s.put('yardlamp',sd*3.4,27,0);s.put('tk_plot',sd*12,18.5,sd*.5,1.,.04,0,2.);s.put('fa_lavender',sd*22,12,sd*1.1,.8,.05,0,3.)
    s.put('sc_table',-9,24,.5,1.,.1,0,2.5);s.put('wy_bench',9.5,24,-.4);s.put('washline',-21,0,1.4);s.put('fa_hives',20,-2,-1.3);s.put('tk_well',-17,9,.4);s.put('swing',23,-10,-1.8);s.rocks(5,1.2,5.,22,44);s.under(18)
def carousel(s):
    s.bank(pi*.6,pi*1.4,42,3.5,18,5);s.wood(7,1.3,5.,34,58)
    for k in range(20):
        a=.33+k*(2*pi-.66)/19
        if k%7!=4: x,z=s.pol(a,25);s.put('fa_fence',x,z,a,1.,.06,s.u(-.04,.04),1.5)
    s.ring('yardlamp',8,22,.3,2*pi-.3);s.put('wy_wagon',-21,-25,2.4,1.,.1,0,3.5);s.put('wy_wagon',22,-24,-2.2,1.,.1,0,3.5);s.put('tk_awning',-9,33,2.7,1.,.1,0,2.);s.put('tk_awning',10,33,-2.7,1.,.1,0,2.);s.put('fa_hay',-18,10,.4);s.put('fa_hay',-19,6,1.2);s.put('fa_trough',18,9,1.3);s.put('fa_bales',17,-12,.5);s.put('wy_balloon',36,-22,0,1.,.1,0,6.);s.put('tk_casks',-12,31,.5);s.put('wy_sign',4.6,46,0);s.under(8);s.rocks(4,1.3,5,32,52)
def nest(s):
    s.bank(0.5,2*pi-.5,20,2.6,10,11);s.wood(13,.9,5.4,26,46,1.35,5);s.ring(['log','stump','log'],11,22,.5,2*pi-.5,pi/2,1.2,.15,.2)
    s.put('sh_skiff',-20,13,.8,1.,.2,.2,2.5);s.put('sh_skiff',26,2,2.2,1.,.3,-.25,2.5);s.put('tk_casks',17,16,.4);s.put('tk_sacks',14,19,1.);s.put('wy_ladder',0,13.5,0,1.,-5);s.put('camp',-10,30,.6,1.,.05,0,4.);s.put('wy_bench',9,31,-2.6);s.rocks(7,1.,5.3,20,40);s.under(20);s.paving(17,40,2.,.55)
def mask(s):
    for sd in(-1,1): s.heap(sd*21,-3,8.5,18);s.heap(sd*34,-10,7,20);s.heap(sd*13,-15,10,16);s.heap(sd*47,-2,4,18)
    s.heap(0,-25,11,22);s.heap(0,-44,6,24);s.crags(4,1.5,4.8,33,46,.75);s.wood(11,1.15,5.1,26,50,1.2,5);s.rocks(12,.9,5.4,15,34,1.3);s.paving(12,44,2.4,.2)
    for sd in(-1,1):
        s.put('kn_bowl',sd*6,16,0,.34);s.put('wayshrine',sd*5,26,-sd*pi/2);s.put('wayshrine_c',sd*5,38,-sd*pi/2);s.put('mourner_b',sd*8.5,21,pi)
    s.under(26)
def marionette(s):
    back(s,5,40,20);s.wood(12,1.2,5.1,32,54,1.35,4)
    for k in range(3):
        for j in(-1,0,1): s.put('tk_bench',j*6.4,27+k*4.2,pi+j*.16,1.,.05,0,1.6)
    s.put('tk_logs',-24,2,.7,1.2);s.put('tk_stack',-25,-5,1.);s.put('log',23,8,.5,1.3);s.put('log',25,3,1.4,1.1);s.put('stump',20,14,0,1.4);s.put('tk_rack',-22,11,.9);s.put('tk_loaded',26,-6,2.);s.put('swing',-29,14,.5)
    for sd in(-1,1): s.put('yardlamp',sd*12,25,0);s.put('yardlamp',sd*12,38,0)
    s.put('tk_awning',16,41,-2.6);s.rocks(5,1.2,5.,24,46);s.under(16)
def cello(s):
    s.bank(.9,2.2,30,4.5,17,4);s.bank(4.1,5.4,30,4.5,17,4);back(s,5.5,40,20,5);s.rocks(14,.7,5.6,19,34,1.2);s.crags(2,1.5,4.8,36,46,.7);s.wood(8,1.3,5.,36,56)
    s.ring('tk_bench',7,34,-.5,.5,pi,1.,.05,.03);s.put('wy_lamp',-5,24,pi/2);s.put('wy_lamp',5,24,-pi/2);s.put('wy_wagon',-20,26,1.9,1.,.1,0,3.5);s.put('camp',17,28,.5,1.,.05,0,4.);s.put('rm_harp',3,39,pi);s.under(16);s.paving(20,44,2.,.35)
def snail(s): # the way it came, behind it, and what it went through
    s.furrow(pi+s.u(-.1,.1),26,120,1.7,13,10);s.wall(6,-46,-34,-11,-34);s.wall(6,11,-34,46,-34);s.wall(5,-40,-76,-10,-74);s.wall(5,10,-74,40,-72);s.ring('drywall_b',5,16,2.4,3.9,.6,.9,.3,.3,1.,.2)
    for k in range(9): s.put('stepping',s.u(-2,2),-40-k*9,s.u(0,6),1.4,.02,0,1.)
    s.wood(9,1.1,5.2,30,56);s.rocks(6,1.,5.3,22,40);s.put('wy_bench',-9,29,2.7);s.put('wy_sign',5,33,0);s.put('wy_lamp',-4,26,pi/2);s.put('fa_gate',13,-34.4,.9);s.put('fa_cabbage',-26,-48,.1);s.put('fa_cabbage',-24,-57,.1);s.put('fa_corn',27,-50,.1);s.put('fa_scare',22,-58,.4);s.under(16)
def typewriter(s):
    back(s,7,34,20,7);s.heap(0,-26,7,20);s.rocks(8,1.2,5.,20,38);s.wood(8,1.2,5.1,34,56)
    for k in range(4): s.put('wy_mile' if k%2 else 'wy_cairn',(-1)**k*5,26+k*7,0)
    s.put('rm_desk',-9,27,2.8);s.put('rm_lantern_floor',-11,26,0);s.put('sc_table',11,29,-.5,1.,.1,0,2.5);s.put('wy_bench',-14,33,2.4);s.put('tk_sacks',9,24,.3);s.put('yardlamp',6.5,31,0);s.put('wy_broken',19,24,.7);s.under(18);s.paving(20,46,2.4,.3)
def balloonwood(s): # the hole it was pulled out of
    a=s.u(1.9,2.5)*s.r.choice((-1,1));x,z=s.pol(a,30);s.heap(x,z,-4.2,13)
    for k in range(9): b=k*.7;s.heap(x+12*sin(b),z+12*cos(b),s.u(1.6,3.2),7.5)
    s.rocks(6,a-.4,a+.4,20,40);s.wood(10,1.2,5.,34,56,1.3)
    for k in range(5): s.put('log',*s.pol(a+s.u(-.5,.5),s.u(18,44)),s.u(0,6),s.u(.9,1.4),.15)
    for k in range(13): b=.4+k*(2*pi-.8)/12;k%5!=3 and s.put('fa_fence',*s.pol(b,23),b,1.,.06,0,1.5)
    s.put('wy_balloon',-28,20,0,1.1,.1,0,6.);s.put('tk_sacks',-10,27,0);s.put('tk_sacks',-8,28.6,1);s.put('tk_cart',11,29,.9);s.put('wy_bench',8,35,-2.6);s.put('wy_davit',-17,18,0);s.put('wy_davit',17,18,pi);s.under(14)
def mirror(s): # a dressing room, out of doors
    back(s,5,30,17);s.wood(9,1.1,5.2,27,48,1.3,4)
    for sd in(-1,1):
        for k in range(6): s.put('hedge',sd*7.5,15+k*5.4,pi/2,1.5,.1,0,1.8)
        for k in range(4): a=sd*(1.05+k*.34);s.put('hedge',*s.pol(a,18),a,1.5,.1,0,1.8)
        s.put('tk_statue',sd*11.5,13,0,.9,.1,0,2.);s.put('kn_bowl',sd*4.8,44,0,.3)
    s.put('rm_armchair',2.6,16,-.4+pi);s.put('rm_rug_round',0,15,0,1.5,-.03);s.put('rm_lantern_floor',-3,15,0);s.paving(18,48,1.2,.12);s.under(20);s.rocks(4,1.2,5.,22,38)
def airship(s): # she came in from behind, through the trees
    a=pi+s.u(-.12,.12);s.furrow(a,30,135,3.2,13,7);s.bank(-.75,.75,27,2.8,10,5)
    for k in range(13): b=a+s.u(-.34,.34);x,z=s.pol(b,s.u(36,125));s.put(s.r.choice(('log','stump','log')),x,z,a+s.u(-.6,.6)+pi/2,s.u(1.,1.6),.2)
    for k in range(7): s.put(s.r.choice(('tk_casks','tk_sacks','lo_sand_crate','lo_north_crate','lo_sand_barrel')),*s.pol(a+s.u(-.35,.35),s.u(26,80)),s.u(0,6),1.,.15,s.u(-.3,.3))
    s.put('camp',-13,31,.6,1.,.05,0,4.);s.put('camp',17,34,2.2,1.,.05,0,4.);s.put('sc_graves',-27,20,.9,1.,.1,0,4.);s.put('tk_rack',8,29,.3);s.put('sh_crane',25,15,-.7,1.,.1,0,4.);s.put('tk_loaded',20,26,1.);s.put('wy_cairn',-20,28,0);s.wood(14,1.2,5.1,36,66,1.25,5);s.rocks(9,.8,5.5,24,46);s.under(14)
def giant(s): # the hill he sat down against
    s.heap(0,-27,12,20);s.bank(pi*.56,pi*1.44,40,10,24,8);s.bank(pi*.6,pi*1.4,66,6,26,6);s.crags(4,1.9,4.4,30,44,.9);s.rocks(16,1.,5.3,14,34,1.35);s.wood(13,1.25,5.,34,64,1.2,5)
    for sd in(-1,1):
        s.put('kn_bowl',sd*7,16,0,.36)
        for k in range(3): s.put(('mourner','mourner_c','mourner_e')[(k+(sd>0))%3],sd*(6.5+.6*k),23+k*7.5,pi-sd*.5)
        s.put('wy_shrine',sd*13,15,-sd*.6)
    for k in range(12): s.put('lo_lamp_jar' if k%3 else 'lo_ruin_jar',*s.pol(s.u(-.7,.7),s.u(13.5,17)),s.u(0,6),1.,.03,0,.4)
    s.paving(14,46,2.6,.2);s.under(28)
def clock(s): # it fell
    s.ring_(24,3.8,11,13);a=pi+s.u(-.5,.5);s.furrow(a,32,84,2.4,11,6);s.rocks(14,.5,5.8,19,36,1.25);x,z=s.pol(a+.55,56);s.put('rn_tower',x,z,s.u(0,6),1.1,.5,.05,8.)
    for k in range(6): x1,z1=x+s.r.gauss(0,11),z+s.r.gauss(0,11);math.hypot(x1-x,z1-z)>9 and s.put(s.r.choice(('ruin_wall','ruin_wall','drywall_b','graves_b')),x1,z1,s.u(0,6),s.u(.8,1.1),.5,s.u(-.25,.25),4.)
    s.ring(['ruin_wall','drywall_b'],6,27,.7,2*pi-.7,s.u(0,3),.8,.9,.25,3.,.35);s.wood(8,1.1,5.2,38,60);s.put('wy_bench',-5,27,2.9);s.put('wy_lamp',5,26,-pi/2);s.put('wy_ladder',0,17.5,0,1.,-4.5);s.under(12,1.3,2.2)
def dragon(s): # where she was brought down, and by how many
    s.ring_(30,3.2,10,15);s.crags(5,.9,5.4,33,45,.8);s.rocks(12,.7,5.6,22,40,1.3);s.put('greatsword',-27,22,.5,.9,1.2,.16,4.);s.put('battlefield',20,31,.4,1.,.1,0,4.);s.put('battlefield',-34,-8,2.,1.,.1,0,4.);s.put('sc_laststand',9,29,.2,1.,.1,0,3.);s.put('sc_ram',34,6,-1.4,1.,.1,0,7.);s.put('sc_graves',-15,37,.2,1.,.1,0,4.);s.put('sc_graves',-15,42,.2,1.,.1,0,4.);s.put('kn_bowl',-5,26,0,.3);s.put('kn_bowl',5,26,0,.3);s.wood(8,1.2,5.,42,64);s.under(12,1.1,1.9)
def bell(s): # the church it was hung in
    s.put('rn_arcade',0,-21,0,1.1,.4,0,12.);s.put('rn_arcade',-25,-2,pi/2,1.,.4,0,12.)
    for x,z,t in((23,-14,-1.4),(25,0,-1.7),(20,13,-1.2),(-19,18,.9)): s.put('ruin_wall',x,z,t,1.15,.4,s.u(-.05,.05),5.)
    s.put('graves_a',30,16,-.9);s.put('graves_b',33,4,-1.3);s.put('graves_a',-34,16,.9);s.put('graves_b',-37,3,1.3);s.put('wayshrine_b',-6,25,2.8);s.put('wayshrine',6,25,-2.8);s.put('mourner_d',11,19,-2.4)
    for k in range(13): s.put(f'oldpave_{"abc"[k%3]}',s.u(-15,15),s.u(-14,14),s.r.randrange(4)*pi/2,1.1,.03,0,.3)
    s.paving(12,46,2.4,.15);back(s,4,48,22);s.wood(11,1.,5.3,36,60,1.3,5);s.rocks(6,1.,5.3,20,44);s.under(18,1.,1.9)
def door(s): # there was a garden
    for sd in(-1,1):
        s.put('ruin_wall',sd*18,-1,s.u(-.1,.1),1.,.35,0,5.);s.put('ruin_wall',sd*31,-3,sd*.3,.85,.9,.1,5.)
        for k in range(5): s.put('hedge',sd*9,13+k*5.2,pi/2,1.3,.1,0,1.6)
        s.put('yardlamp',sd*3.6,13,0);s.put('fa_lavender',sd*16,14,pi/2,.9,.05,0,3.);s.put('tk_statue' if sd>0 else 'duckpond',sd*19,25,-sd*pi/2,.9,.05,0,4.)
    s.put('wy_bench',-5.6,35,pi/2);s.put('swing',17,-14,.6);s.put('washline',-16,-14,.3);s.put('tk_well',23,12,0);s.paving(9,46,1.,.08);back(s,4,40,20);s.wood(10,1.2,5.1,28,52,1.3,4);s.rocks(4,1.2,5.1,20,40);s.under(20)
def chess(s): # a theatre of grass, for those who watch
    s.bank(pi*.38,pi*1.62,45,6.5,20,11);s.bank(pi*.5,pi*1.5,66,4,24,7)
    for row,d in enumerate((28,33)):
        for k in range(9):
            a=1.25+k*(2*pi-2.5)/8
            if s.r.random()<.8: s.put('tk_bench',*s.pol(a,d),a+pi,1.1,.05,0,1.5)
    for sd in(-1,1): s.put('yardlamp',sd*23,22,0);s.put('yardlamp',sd*23,-22,0);s.put('tk_statue',sd*9,28,pi,.9,.1,0,2.);s.put('hedge',sd*15,27,0,1.5);s.put('hedge',sd*20.5,27,0,1.5)
    s.put('rm_armchair',-24.5,2,pi/2,1.3);s.put('rm_armchair',24.5,-2,-pi/2,1.3);s.put('tk_casks',-26,6,0);s.put('sc_table',-27,-5,.2,1.,.1,0,2.5);s.paving(21,48,2.4,.15);s.wood(12,1.2,5.1,44,70,1.3,6);s.rocks(5,1.2,5.1,38,56)
def orrery(s): # a circle that was here first
    for k in range(15):
        a=.28+k*(2*pi-.56)/14
        if k not in(4,9): s.put(f'watch_{"abcd"[k%4]}',*s.pol(a,27),a+pi,1.35,.2,s.u(-.10,.10),2.5)
    s.put('ruin_ring',0,-44,0,1.1,.3,0,12.);s.put('ruin_wall',-38,-16,1.2,1.,.4,0,5.);s.put('ruin_wall',39,-14,-1.3,1.,.5,0,5.)
    for a in(.8,2.3,4.,5.5): s.put('kn_bowl',*s.pol(a,21.5),0,.32)
    for k in range(18): a=k*.35;s.put(f'oldpave_{"abc"[k%3]}',*s.pol(a,21),a,1.,.03,0,.3)
    s.put('rm_desk',-8,31,2.8);s.put('rm_globe',-5.6,31.6,0);s.put('wy_tower',34,18,-1.,1.,.2,0,6.);s.bank(pi*.5,pi*1.5,54,5,24,7);s.wood(8,1.3,5.,50,70);s.rocks(7,1.,5.3,30,48);s.paving(21,50,2.4,.2);s.under(10,1.3,2.)
def whale(s): # he came up through it
    s.ring_(17,2.9,12,8.5);s.ring_(27,1.5,11,10);s.rocks(18,.3,6.,14,30,1.25);s.crags(3,1.6,4.7,26,36,.6)
    s.put('sh_skiff',-20,20,.9,1.,.25,.2,2.5);s.put('sh_skiff',23,15,2.3,1.,.2,-.15,2.5);s.put('sh_barge',-34,-6,.5,.9,.9,.12,7.);s.put('sh_pier',0,33,0,1.,-.4,.05,4.);s.put('sh_pier',0,41,0,1.,-.3,0,4.);s.put('sh_pier_end',0,26,0,1.,-.4,0,3.);s.put('tk_casks',6,33,.5);s.put('tk_rack',-6,35,pi/2)
    for k in range(16): s.put(('coral_a','coral_b','coral_c','kelp')[k%4],*s.pol(s.u(.5,5.8),s.u(19,34)),s.u(0,6),s.u(.8,1.6),.15,0,1.)
    s.put('washline',-11,40,.5);s.put('wy_lamp',3.4,24,-pi/2);s.wood(5,1.4,4.9,38,58)
def library(s): # the shelves are outside now
    s.ring('rm_shelf_books',15,24,1.,2*pi-1.,pi,1.25,.06,.05,1.4,.05,.12);s.ring('rm_shelf_books',8,31,2.,2*pi-2.,pi,1.25,.06,.06,1.4,.08,.2)
    for x,z,t in((-7,19,2.5),(7.5,20,-2.6),(-12,28,1.9),(12,29,-2.)): s.put('rm_armchair',x,z,t);s.put('rm_lantern_floor',x+1.6,z-.4,0);s.put('rm_rug_round',x,z,0,.9,-.03,0,.3)
    s.put('rn_arcade',0,-36,0,1.,.4,0,12.);s.put('ruin_wall',-34,-14,1.1,1.,.4,0,5.);s.put('ruin_wall',34,-12,-1.1,1.,.4,0,5.);s.put('rm_globe',3.4,27,0,1.2);s.put('rm_desk',-3.4,31,2.9);s.put('wy_ladder',0,13.4,0,1.,-5);s.paving(15,46,2.2,.15);back(s,5,50,22);s.wood(10,1.1,5.2,38,60,1.3,5);s.rocks(4,1.,5.3,34,48);s.under(14)
def hands(s): # people come here to ask
    for d,n in((25,16),(33,20)):
        for k in range(n):
            a=.35+k*(2*pi-.7)/(n-1)
            if s.r.random()<.72: s.put('hedge',*s.pol(a,d),a,1.5,.1,0,1.8)
    for sd in(-1,1):
        for k in range(3): s.put(('mourner_b','mourner_d','mourner')[k],sd*5.5,23+k*7,pi)
        s.put('kn_bowl',sd*6,17.5,0,.32);s.put('tk_bench',sd*19,10,-sd*pi/2);s.put('fa_lavender',sd*21,-4,pi/2,.9,.05,0,3.);s.put('fa_vines',sd*17,-17,sd*.7,.9,.05,0,3.)
    s.put('tk_well',-13,20,0);s.put('wayshrine_b',0,-22,pi);back(s,5.5,44,22,7);s.wood(12,1.1,5.2,38,58,1.3,5);s.paving(16,48,2.6,.1);s.rocks(4,1.2,5.,30,46);s.under(14,1.1,1.5)
def spindle(s): # what it has pulled out of the ground
    s.ring_(25,5,12,12);s.rocks(15,.5,5.8,18,34,1.3);s.crags(3,1.7,4.6,34,44,.8)
    for a,t in((1.1,.2),(5.2,-.2),(2.4,.3),(3.9,-.3)): s.put('ruin_wall',*s.pol(a,33),a,1.1,.6,t*.6,5.)
    s.put('sh_crane',-23,20,2.,1.,.1,0,4.);s.put('tk_forge',20,24,-2.5,1.,.1,0,4.);s.put('tk_rack',14,28,-2.8);s.put('tk_logs',-15,28,.4);s.put('tk_casks',11,25,0);s.put('wy_lamp',-4.5,25,pi/2);s.put('wy_lamp',4.5,25,-pi/2);s.paving(17,46,2.4,.25);s.wood(8,1.1,5.2,40,62);s.under(10,1.3,2.)
def deep(s):
    for sd in(-1,1): s.heap(sd*15,-7,4.5,13);s.put('ruin_wall',sd*13,5,-sd*.5,.9,.5,sd*.05,4.);s.put('wy_lamp',sd*3.6,15,-sd*pi/2)
    s.rocks(11,.6,5.7,9,24,1.2);s.wood(8,1.,5.3,20,42,1.3,4);s.put('graves_b',-17,17,.6);s.put('mourner_c',6,11,-2.6);s.put('mourner_e',-6,11,2.6);s.put('tk_sacks',9,16,.4);s.paving(9,34,2.,.2);s.under(16,1.2,2.4)
Place.ring_=lambda s,d,h,n,r: [s.heap(*s.pol(k*2*pi/n+s.u(-.1,.1),d*s.u(.95,1.08)),h*(.18 if min(k*2*pi/n,2*pi-k*2*pi/n)<.60 else 1.)*s.u(.7,1.2),r*s.u(.85,1.15)) for k in range(n)] and None # a rim, low where one walks in
def bake():
    W=lambda n: json.load(open(f'{GAME}/world/{n}.json'));L=W('land');raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512)
    A=W('finds');nm=len(A);M=W('seats');st=W('stairs');F2=W('finds2');rows=[(k,q) for k,q in enumerate(A)]+[(nm+len(M)+k,q) for k,q in enumerate(st)]+[(nm+len(M)+len(st)+k,q) for k,q in enumerate(F2)]
    ng=len(W('greats')['at']);P=W('patchwork')['finds'];rows+=[(nm+len(M)+len(st)+len(F2)+ng+k,q) for k,q in enumerate(P)]
    f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);R=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4).astype(float);T=W('ways')['towns'];TT=np.array([[t['x'],t['q'],t['r']] for t in T])
    Z=[int(own[int(np.clip((q[3]+HALF)/1024,0,511)),int(np.clip((q[2]+HALF)/1024,0,511))]) for _,q in rows];out=[];Q=[]
    have={a['name'] for a in W('world')['assets']}|{os.path.basename(p)[:-4] for p in __import__('glob').glob(GAME+'/models/*.glb')}
    for (i,q),z in zip(rows,Z):
        if q[0] not in FOOT: continue
        s=Place(i,q[0],L['zones'][z],i*7919+11);globals()[q[0]](s);X,Zz,a=q[2],q[3],q[4];ca,sa=cos(a),sin(a);loc=lambda x,z: (X+x*ca+z*sa,Zz-x*sa+z*ca)
        # the path: from the nearest road, round the side of it if the road is behind, and straight in at the end
        d=np.hypot(R[:,0]-X,R[:,2]-Zz);k=int(np.argmin(np.hypot(R[:,0]-loc(0,60)[0],R[:,2]-loc(0,60)[1])*.6+d*.6));e=R[k];g=np.array([loc(0,s.f+4),loc(0,s.f+16),loc(0,s.f+34)]);v=e[[0,2]]-g[2];D=float(np.hypot(*v));track=[]
        if D<420 and e[3]>0:
            m=max(int(D/9),3);side=np.array([v[1],-v[0]])/max(D,1);w=s.u(.12,.26)*s.r.choice((-1,1));t=np.linspace(0,1,m+1)[1:,None];far=g[2]+v*t+side*(np.sin(t*pi)*(.6-t*.5)*D*w)+side*np.sin(t*pi*3)*min(D*.04,5)
            pts=np.concatenate([g,far]);pts=pts[::-1]
            Q.append((len(out),pts,e[1],q[5]))
        bad={p[0] for p in s.P+s.G}-have;assert not bad,(q[0],bad)
        on=lambda x,z,r: not len(Q) or Q[-1][0]!=len(out) or np.hypot(Q[-1][1][:,0]-x,Q[-1][1][:,1]-z).min()>r
        rd=lambda x,z,r: (np.hypot(near[:,0]-x,near[:,2]-z).min() if len(near) else 99)>r
        near=R[d<190]
        put=[];grow=[];sw=[]
        for m_,x,z,t,sz,sk,ln,rm in s.P:
            x1,z1=loc(x,z)
            if rd(x1,z1,rm+5): put.append([m_,round(x1,1),round(z1,1),round(t+a,2),round(sz,2),round(sk,2),round(ln,2)])
        for m_,x,z,t,sz,sk in s.G:
            x1,z1=loc(x,z);big=m_ in s.trees or m_[-2:] in('_a','_d','_e')
            if rd(x1,z1,12 if big else 5) and on(x1,z1,5. if big else 3.4): grow.append([m_,round(x1,1),round(z1,1),0. if s.st=='rust' and m_.startswith('st_') else round(t,2),round(sz,2),round(sk,2)])
        for x,z,h,r in s.S:
            x1,z1=loc(x,z)
            if rd(x1,z1,r*.8+6): sw.append([round(x1,1),round(h,2),round(z1,1),round(r,1)])
        out.append(dict(i=i,foot=s.f,track=[],swell=sw,put=put,grow=grow))
    al=np.concatenate([p for _,p,_,_ in Q]);H=ask(al[:,0],al[:,1],2.);o=0
    for j,p,y0,y1 in Q: # it starts at the height of the road and ends at that of the wonder; in between it lies on the land
        h=H[o:o+len(p)];o+=len(p);u=np.arange(len(p))/max(len(p)-1,1);h=np.convolve(np.pad(h,2,'edge'),np.ones(5)/5,'valid');w0=np.clip(1-u*5,0,1);w1=np.clip((u-.55)/.3,0,1);h=h*(1-w0)+y0*w0;h=h*(1-w1)+y1*w1
        if np.abs(np.diff(h)).max()/9>.55: continue # too steep to have been anybody's way
        out[j]['track']=[[round(float(c[0]),1),round(float(y)-.03,2),round(float(c[1]),1),1.35] for c,y in zip(p,h)];out[j]['track'][-1][3]=0
    json.dump(out,open(GAME+'/world/surrounds.json','w'),separators=(',',':'));print(len(out),'places;',sum(bool(o['track']) for o in out),'with a path;',sum(len(o['put']) for o in out),'pieces,',sum(len(o['grow']) for o in out),'trees and rocks,',sum(len(o['swell']) for o in out),'swells; most in one:',max(len(o['put']) for o in out),max(len({p[0] for p in o['put']}) for o in out),max(len(o['grow']) for o in out))
if __name__=='__main__': bake()
