"""The country round each of the thirty-two great ruins: what belonged to it when it was whole, and who came for it. Two and a half kilometres across. Run after greats.py, vistas.py, climbs.py:  python tools/precincts.py   (needs GODOT)
Output: game/world/precincts.json, rows {i: which of the greats, x, z, track: [rows for ways.gd, ...], swell: [[x, high, z, radius], ...], level: [[x, height, z, radius], ...] ground made flat under a building,
parts: [{x, z, put: [[model, x, z, turned, size, sunk, leaning, room], ...]}, ...] what stands, by squares of 512 m, grow: [[model, x, z, turned, size, sunk], ...]}. Pieces: tools/outworks.py (ow_*). Read by scripts/surrounds.gd."""
from surrounds import *
RAD=dict(king=11,fallen=22,helm=17,hall=46,keep=17,wall=30,wall_b=30,gatehouse=27,links=44,pylon=15,columns=48,crypt=24,arches=50,trebuchet=13,palisade=22,shield=14,roots=40,ribs=36,brazier=5)
FLAT={'hall','columns','crypt','gatehouse','keep','ribs'}
class Ground(Place):
    def __init__(s,i,kind,zone,seed,room):
        FOOT[kind]=room;Place.__init__(s,i,kind,zone,seed);s.B=[];s.paths=[];s.room=room
    def big(s,m,x,z,turn=0.,size=1.,sunk=.5,lean=0.,wood_=0): # one of the large pieces, and the ground round it
        r=RAD[m]*size
        if any(math.hypot(x-q[0],z-q[1])<(r+q[2])*.86 for q in s.B if not (m in('wall','wall_b','keep') and q[3] in('wall','wall_b','keep'))): return False
        s.B.append((x,z,r,m));s.put('ow_'+m,x,z,turn,size,sunk,lean,r);return True
    def dress(s,x,z,r,trees=5,rocks_=3,bank_=0.): # round something large: rocks that came down with it, trees that came up after
        for _ in range(rocks_):
            a=s.u(0,6.28);d=r*s.u(.8,1.35);k=s.u(.8,2.1);s.G.append([f'st_{s.st}_{s.r.choice("bf")}',x+d*sin(a),z+d*cos(a),s.u(0,6.28),k,.4*k])
            for _ in range(2): b=s.u(0,6.28);s.G.append([f'st_{s.st}_c',x+d*sin(a)+3.5*k*sin(b),z+d*cos(a)+3.5*k*cos(b),s.u(0,6.28),s.u(.8,1.7),.05])
        c=s.u(0,6.28)
        for _ in range(trees): a=c+s.r.gauss(0,.7);d=r*s.u(1.05,1.7);s.G.append([s.main if s.r.random()<.6 else s.r.choice(s.trees),x+d*sin(a),z+d*cos(a),s.u(0,6.28),s.u(.95,1.6),.25])
        for _ in range(trees*2): a=s.u(0,6.28);d=r*s.u(.7,1.3);s.G.append([s.r.choice(s.low),x+d*sin(a),z+d*cos(a),s.u(0,6.28),s.u(.9,1.9),.06])
        if bank_: a=s.u(0,6.28);[s.heap(x+r*1.25*sin(a+k*.5),z+r*1.25*cos(a+k*.5),bank_*s.u(.6,1.2),r*s.u(.5,.8)) for k in range(3)]
    def small(s,x,z,r,n=5): # lesser ruins about it
        for _ in range(n):
            a=s.u(0,6.28);d=r*s.u(1.05,1.6);m=s.r.choice(('ruin_wall','ruin_wall','rn_tower','rn_arcade','graves_a','graves_b','mourner','mourner_c','wayshrine_b','ruin_ring'));s.put(m,x+d*sin(a),z+d*cos(a),s.u(0,6.28),s.u(.9,1.15),.4 if m[0]=='r' else .1,0.,8.)
    def avenue(s,z0,z1,turn=0.,step=92,w=23,gate=True,kings=True): # the way in, and those who line it
        b=s.u(-.00022,.00022);P=lambda z: (b*(z-z0)**2*cos(turn)+z*sin(turn),z*cos(turn)-b*(z-z0)**2*sin(turn))
        s.paths.append([P(z) for z in np.linspace(z0,z1,int((z1-z0)/14)+2)][::-1]);z=z0+30;k=0
        while z<z1-60:
            x,zz=P(z);q=s.r.random()
            for sd in(-1,1):
                h=s.r.random();px,pz=x+sd*w*cos(turn),zz-sd*w*sin(turn)
                if kings and h<.64: s.big('king',px,pz,turn-sd*pi/2,s.u(.9,1.08),.5,s.u(-.03,.03))
                elif kings and h<.80: s.big('fallen',px+sd*9*cos(turn),pz-sd*9*sin(turn),s.u(0,6.28),1.,.3)
                if k%2==0: s.big('brazier',x+sd*13*cos(turn)+step*.5*sin(turn),zz-sd*13*sin(turn)+step*.5*cos(turn),s.u(0,6),.8,.2)
            z+=step*s.u(.92,1.1);k+=1
        if gate: x,zz=P(z1-20);s.big('gatehouse',x,zz,turn,1.,.5);s.big('wall',x+54*cos(turn),zz-54*sin(turn),turn+.06);s.big('wall_b',x-54*cos(turn),zz+54*sin(turn),turn-.06)
    def curtain(s,d,a0,a1,keepat=3): # a run of the outer wall, along an arc
        n=max(int((a1-a0)*d/58),1)
        for k in range(n):
            a=a0+(a1-a0)*(k+.5)/n;x,z=s.pol(a,d);s.r.random()<.86 and s.big('wall' if s.r.random()<.62 else 'wall_b',x,z,a,1.,.8)
            if k%keepat==0: x,z=s.pol(a-.5*(a1-a0)/n,d);s.big('keep',x,z,a+pi+s.u(-.5,.5),s.u(.85,1.05),.8);s.dress(x,z,18,3,2)
    def field(s,m,a,d,size=1.,trees=6,n=4,turn=None,bank_=0.,tries=8): # one large thing out in the land, with its own small world
        for _ in range(tries):
            x,z=s.pol(a+s.u(-.16,.16),d*s.u(.9,1.12))
            if s.big(m,x,z,s.u(0,6.28) if turn is None else turn,size,.6): r=RAD[m]*size;s.dress(x,z,r,trees,4,bank_);n and s.small(x,z,r,n);return x,z
    def siege(s,a0,a1,d,n): # lines of the besiegers
        for k in range(n):
            a=a0+(a1-a0)*(k+.5)/n;x,z=s.pol(a,d*s.u(.95,1.06));s.big('palisade',x,z,a+pi,1.1,.4)
            if k%2==0: x,z=s.pol(a+.02,d*1.14);s.big('trebuchet',x,z,a+pi+s.u(-.2,.2),1.1,.1)
            x,z=s.pol(a+s.u(-.03,.03),d*s.u(1.2,1.34));s.put('camp',x,z,a+pi,1.,.05,0,5.);s.put(s.r.choice(('tk_rack','tk_stack','tk_casks','tk_loaded','battlefield','sc_laststand')),x+9,z+6,s.u(0,6),1.,.1,0,3.)
            x,z=s.pol(a,d*.93);s.heap(x,z,-2.2,15);x,z=s.pol(a,d*.89);s.heap(x,z,1.9,13)
    def hills(s,n=17,hi=34.): # the lie of the land: hills that hide one part from another, in chains, and something on the top of most
        way=np.concatenate([np.array(p) for p in s.paths]) if s.paths else np.zeros((1,2));T=[];last=None
        for _ in range(900):
            if len(T)>=n: break
            if last and s.r.random()<.55: a=s.u(0,6.28);r=last[2]*s.u(.7,1.05);x=last[0]+sin(a)*last[2]*.95;z=last[1]+cos(a)*last[2]*.95
            else: r=s.u(95,235);x,z=s.pol(s.u(0,6.28),s.u(s.room+190,1330))
            if math.hypot(x,z)<s.room+r*.95+40 or math.hypot(x,z)>1420 or np.hypot(way[:,0]-x,way[:,1]-z).min()<r*.62+24: continue
            if any(math.hypot(x-q[0],z-q[1])<r*(.78 if q[2]>20 else .5)+q[2]*.8 for q in s.B): continue
            last=(x,z,r);T.append(last);h=hi*(r/235)**.8*s.u(.62,1.15);s.heap(x,z,h,r)
        for x,z,r in T:
            q=s.r.random()
            if r>110 and q<.62: s.big(s.r.choice(('king','king','shield','pylon','helm','brazier')),x,z,math.atan2(-x,-z),s.u(.9,1.25),.6);s.dress(x,z,16,4,5)
            elif q<.8: s.put(s.r.choice(('rn_tower','ruin_ring','rn_gate')),x,z,s.u(0,6.28),1.1,.5,0,8.);s.dress(x,z,12,5,4)
            for _ in range(int(r/24)): a=s.u(0,6.28);d=r*s.u(.3,.8);s.G.append([s.main if s.r.random()<.7 else s.r.choice(s.trees),x+d*sin(a),z+d*cos(a),s.u(0,6.28),s.u(.9,1.5),.25])
def gate(s):
    s.avenue(150,1150);s.avenue(150,820,pi,110,26,False);s.siege(pi-.75,pi+.75,520,8)
    for k in range(7): s.field('pylon',pi+(k-3)*.36,360+k%3*190,s.u(.6,1.3),2,0,None,3.)
    s.curtain(680,.35,1.25);s.curtain(680,-1.3,-.35);s.field('hall',1.35,560);s.field('columns',-1.4,520);s.field('crypt',2.05,620);s.field('crypt',-2.,760);s.field('roots',2.5,900,1.1,3,0);s.field('arches',.8,930)
def oath(s):
    s.avenue(210,1150,0,120)
    for k in range(9): s.field('links',[.75,-.8,1.5,-1.5,2.2,-2.3,2.9,1.1,-1.15][k],[330,380,470,540,430,640,380,780,860][k],s.u(.8,1.15),3,1,None,4.)
    for a in(.55,-.55): s.field('shield',a,620,1.1,3,2)
    s.field('columns',1.9,720);s.field('hall',-1.9,760);s.field('crypt',2.7,690);s.field('helm',-2.8,720,1.1);s.curtain(900,-1.5,-.5);s.curtain(900,.5,1.1);s.siege(1.25,2.1,960,5)
def trunk(s):
    s.avenue(280,1150,0,125,30)
    for k in range(13): s.field('roots',k*.483+.3,[430,620,880][k%3],s.u(.9,1.7),5,0,None,4.)
    for a,d in((.9,700),(-1.,760),(2.4,760)): s.field('ribs',a,d)
    s.field('crypt',-2.2,620);s.field('crypt',1.6,1000);s.field('hall',-1.6,980);s.field('columns',2.95,1000);s.curtain(1050,-.9,-.3);s.curtain(1050,.35,.9)
def stair(s):
    s.avenue(150,1000,0,84)
    for k in range(5): s.field('fallen',pi/2+s.u(-.5,.5),640+k*95,1.2,2,1)
    for k,m in enumerate(('columns','arches','hall','arches','columns','crypt','ribs')): s.field(m,[-1.5,-2.2,2.9,2.2,.95,-.75,-2.8][k],[640,760,600,760,700,620,900][k])
    for k in range(6): s.field('king',pi/2+.14*(k-2.5),900+k%2*70,1.25,1,0,-pi/2)
    s.curtain(880,-.95,-.25);s.curtain(880,.25,.8)
def choir(s):
    s.avenue(280,1100,0,120,24)
    for k,(m,a,d) in enumerate((('ribs',1.1,430),('ribs',-1.2,470),('hall',2.1,620),('crypt',-.6,560),('crypt',.55,640),('crypt',-2.5,560),('columns',-1.8,720),('ribs',2.8,760),('hall',-1.3,960),('arches',1.5,930))): s.field(m,a,d,1.,8,7,None,4.)
    for _ in range(46): a=s.u(.2,6.1);d=s.u(300,900);x,z=s.pol(a,d);s.put(s.r.choice(('graves_a','graves_b','graves_a','mourner_b','mourner_d','wayshrine')),x,z,s.u(0,6.28),1.1,.1,0,6.)
    s.curtain(1000,-.8,-.25);s.curtain(1000,.3,.8)
def warden(s):
    s.avenue(210,1150,0,112,24);s.field('helm',.9,360,1.5,2,0);s.field('shield',-.8,470,1.15,3,2);s.field('links',1.9,540,.8)
    s.siege(pi-1.2,pi+1.2,560,11)
    for m,a,d in(('keep',1.4,520),('hall',-1.5,620),('columns',2.3,860),('crypt',-2.3,900),('arches',1.2,880),('helm',-2.9,820)): s.field(m,a,d)
    s.curtain(700,-1.25,-.35);s.curtain(700,.35,1.2)
def obelisk(s):
    s.avenue(310,1150,0,115,26)
    for k in range(14): s.field('pylon',k*.449+.22,[430,640,900][k%3],s.u(.7,1.55),1,0,None,5.)
    for a,d in((1.,560),(-1.3,600),(2.6,640)): s.field('links',a,d,.9,2,0)
    for m,a,d in(('keep',-.7,620),('keep',2.,700),('crypt',1.5,830),('hall',-2.2,840),('ribs',-2.9,800),('columns',.7,900)): s.field(m,a,d)
    s.curtain(820,-1.3,-.3);s.curtain(820,.3,.95)
def breach(s): # the wall went on, a long way to both sides
    for sd in(-1,1):
        for k in range(12):
            x=sd*(388+k*58);z=-.00016*(x-sd*388)**2*1.4
            if s.r.random()<.9: s.big('wall' if s.r.random()<.72 else 'wall_b',x,z,-sd*k*.035,1.35 if k<3 else 1.15,.6)
            if k%4==2: s.big('keep',x+sd*30,z,s.u(-.4,.4),1.15,.8);s.dress(x,z,20,3,3)
    s.siege(-.8,.8,430,11);s.siege(-.55,.55,690,7);s.avenue(760,1180,0,90,20,True,False)
    for m,a,d in(('hall',pi-.3,480),('columns',pi+.5,560),('crypt',pi-.9,620),('hall',pi+1.,780),('arches',pi+.1,860),('keep',pi-.5,760),('fallen',pi+.15,330)): s.field(m,a,d)
    for k in range(5): s.field('shield' if k%2 else 'links',(k-2)*.34,560+k%2*120,.7,1,1)
def mark(s): # a landmark of a country: lower key. It stands in a clearing somebody keeps
    f=s.f;s.bank(pi*.5,pi*1.5,f*1.9,7,f*.75,9);s.bank(pi*.6,pi*1.4,f*2.7,9,f,7);s.crags(5,1.2,5.1,f*1.35,f*1.9,1.);s.rocks(22,.7,5.6,f*1.05,f*2.1,1.5);s.wood(26,1.05,5.25,f*1.3,f*2.6,1.35,8);s.under(40,1.02,1.5)
    s.paths.append([(0.+12*sin(t*2.2),f*1.02+t*f*1.6) for t in np.linspace(0,1,12)][::-1])
    for k in range(6):
        for sd in(-1,1):
            z=f*1.15+k*f*.24;x=12*sin((z-f*1.02)/(f*1.6)*2.2)+sd*6.5
            s.put(('wy_lamp','wayshrine','wy_lamp','wy_cairn','wy_lamp','tk_statue')[k],x,z,-sd*pi/2,1.,.08,0,2.)
    for k in range(7): a=s.u(-.9,.9);d=f*s.u(1.2,1.7);x,z=s.pol(a+.55*(1 if a>0 else -1),d);s.put(s.r.choice(('wy_bench','tk_awning','ruin_wall','drywall','wy_wagon','camp','tk_stack')),x,z,a+pi,1.,.1,0,4.)
def noise1(x): return .6*sin(x*1.7+1)+.4*sin(x*3.9+2)
def bake():
    W=lambda n: json.load(open(f'{GAME}/world/{n}.json'));L=W('land');raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512)
    f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);R=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4).astype(float);T=np.array([[t['x'],t['q'],t['r']] for t in W('ways')['towns']])
    G=W('greats')['at'];M=W('seats');V=W('vistas');F=np.array([[q[2],q[3],70] for k in('finds','finds2','stairs') for q in W(k)]+[[q[1],q[2],190] for q in W('climbs')]+[[q[7],q[8],26] for q in G]+[[q[1],q[2],44*float(q[5])+16] for q in (V if isinstance(V,list) else V['at'])]+[[q['wide'] and q['mouths'][0][0],q['mouths'][0][2],70] for q in W('caves') if q.get('wide') is not None],float)
    names={os.path.basename(p)[:-4] for p in __import__('glob').glob(GAME+'/models/*.glb')};out=[];todo=[]
    rows=[('g',k,q[0],q[2],q[3],q[4],q[5],q[6]) for k,q in enumerate(G)]+[('m',k,'mark',q[1],q[2],0.,q[3],q[4]) for k,q in enumerate(M)]
    for t,k,kind,X,Z,a,y,room in rows:
        z=int(own[int((Z+HALF)//1024),int((X+HALF)//1024)]);s=Ground(k,kind,L['zones'][z],k*977+5+(5000 if t=='m' else 0),room)
        if t=='m': # a landmark looks at its road
            i=int(np.hypot(R[:,0]-X,R[:,2]-Z).argmin());a=math.atan2(R[i,0]-X,R[i,2]-Z)
        globals()[kind](s);t=='g' and s.hills();ca,sa=cos(a),sin(a);loc=lambda x,z: (X+x*ca+z*sa,Z-x*sa+z*ca)
        near=R[np.hypot(R[:,0]-X,R[:,2]-Z)<1700];TT=T[np.hypot(T[:,0]-X,T[:,1]-Z)<2600];FF=F[(np.hypot(F[:,0]-X,F[:,1]-Z)<1800)]
        rd=lambda x,z: np.hypot(near[:,0]-x,near[:,2]-z).min() if len(near) else 999.
        fit=lambda x,z,r: rd(x,z)>r+6 and (not len(TT) or (np.hypot(TT[:,0]-x,TT[:,1]-z)-TT[:,2]).min()>r+25) and (not len(FF) or (np.hypot(FF[:,0]-x,FF[:,1]-z)-FF[:,2]).min()>r)
        bad={p[0] for p in s.P}-names;assert not bad,bad
        P=[]
        for m,x,z_,t_,sz,sk,ln,rm in s.P:
            x1,z1=loc(x,z_)
            if fit(x1,z1,rm if m[:3]=='ow_' else 2.): P.append([m,x1,z1,t_+a,sz,sk,ln,rm])
        Gs=[[m,*loc(x,z_),t_+a if s.st!='rust' or not m.startswith('st_') else 0.,sz,sk] for m,x,z_,t_,sz,sk in s.G];Gs=[q for q in Gs if fit(q[1],q[2],3.5 if q[0][-2:] not in('_a','_d','_e') else 8.)]
        S=[[*loc(x,z_),h,r] for x,z_,h,r in s.S];S=[q for q in S if rd(q[0],q[1])>q[3]*.7+8]
        # a path may not run along a road, and stops short of one
        tr=[]
        for p in s.paths:
            c=np.array([loc(*v) for v in p]);o=np.array([rd(*v)>9 and fit(v[0],v[1],-8) for v in c]);e=len(c)
            while e>0 and o[e-1]: e-=1
            c=c[e:] if e<len(c)-3 else c[:0]
            if len(c)>4: tr.append(c)
        todo.append((t,k,X,Z,y,room,P,Gs,S,tr))
    # the lie of the land under all of it, in one go
    A=[];a8=np.arange(8)*pi/4
    for t,k,X,Z,y,room,P,Gs,S,tr in todo:
        for q in P: r=q[7]*.8;A.append(np.stack([q[1]+np.r_[0,np.sin(a8)*r],q[2]+np.r_[0,np.cos(a8)*r]],1))
        for c in tr: A.append(c)
        if Gs: A.append(np.array([[q[1],q[2]] for q in Gs]))
    al=np.concatenate(A);print('asking about',len(al));H=ask(al[:,0],al[:,1],2.);o=0
    for t,k,X,Z,y,room,P,Gs,S,tr in todo:
        put=[];level=[]
        for q in P:
            h=H[o:o+9];o+=9;big=q[0][:3]=='ow_';near_=math.hypot(q[1]-X,q[2]-Z)<room+30
            if near_: h=np.clip(h,y-2,y+2)
            if h.min()<(1.2 if big else .8) or not near_ and h.max()-h.min()>(26 if big and q[0][3:] in FLAT else 13 if big else 7): continue
            if big and q[0][3:] in FLAT and h.max()-h.min()>2.2: level.append([round(q[1],1),round(float(np.median(h)),2),round(q[2],1),round(q[7]*.94,1)])
            put.append([q[0],round(q[1],1),round(q[2],1),round(q[3]%(2*pi),2),round(q[4],2),round(q[5],2),round(q[6],2),round(q[7],1)])
        tracks=[]
        for c in tr:
            h=H[o:o+len(c)].copy();o+=len(c);h=np.convolve(np.pad(h,3,'edge'),np.ones(7)/7,'valid');d=np.hypot(c[:,0]-X,c[:,1]-Z);w=np.clip((room+60-d)/60,0,1);h=h*(1-w)+y*w
            w0=(np.arange(len(h))<4);i=int(np.hypot(R[:,0]-c[0,0],R[:,2]-c[0,1]).argmin())
            if h.min()<.8: j=int(np.flatnonzero(h<.8).max())+1;c,h=c[j:],h[j:]
            if len(c)>4: v=[[round(float(p[0]),1),round(float(q)-.03,2),round(float(p[1]),1),2.3 if t=='g' else 1.5] for p,q in zip(c,h)];v[-1][3]=0;tracks.append(v)
        if t=='g': # the way in is paved where it has not been carried off
            for v in tracks:
                for j in range(1,len(v)-2,2):
                    p,q=v[j],v[j+1];c=.5*(p[0]+q[0]),.5*(p[2]+q[2]);g=(q[1]-p[1])/max(math.hypot(q[0]-p[0],q[2]-p[2]),1)
                    if abs(g)<.2 and noise1(k*7.3+j*.33)>-.35: put.append(['ow_paving',round(c[0],1),round(c[1],1),round(math.atan2(q[0]-p[0],q[2]-p[2])%(2*pi),3),1.,.02,0.,2.])
        gr=[]
        for q in Gs:
            h=H[o];o+=1
            if h<1.4: continue
            if any(math.hypot(q[1]-p[1],q[2]-p[2])<(p[7]*.72 if p[7]>2 else 13) for p in put if p[0][:3]=='ow_'): continue
            if any(min(math.hypot(q[1]-v[0],q[2]-v[2]) for v in w)<5 for w in tracks): continue
            gr.append([q[0],round(q[1],1),round(q[2],1),round(q[3]%(2*pi),2),round(q[4],2),round(q[5],2)])
        sq=collections.defaultdict(list)
        for q in put: sq[(int(q[1]//512),int(q[2]//512))].append(q)
        S=[q for q in S if all(math.hypot(q[0]-p[1],q[1]-p[2])>q[3]*.72+p[7]*.9 for p in put if p[0][:3]=='ow_' and p[0][3:] in FLAT) and not any(math.hypot(q[0]-v[0],q[1]-v[2])<q[3]*.55+6 for w in tracks for v in w)]
        out.append(dict(i=k,mark=t=='m',x=X,z=Z,track=tracks,swell=[[round(q[0],1),round(q[2],2),round(q[1],1),round(q[3],1)] for q in S],level=level,parts=[dict(x=c[0]*512+256,z=c[1]*512+256,put=v) for c,v in sq.items()],grow=gr))
        if t=='g': print('%-8s %-20s %3d pieces (%2d great ones) in %2d squares, most %d; %4d grown, %3d swells, %2d levelled, path %d'%(G[k][0],L['zones'][int(own[int((Z+HALF)//1024),int((X+HALF)//1024)])]['name'],len(put),sum(q[0][:3]=='ow_' for q in put),len(sq),max(map(len,sq.values()),default=0),len(gr),len(S),len(level),sum(map(len,tracks))))
    for s_ in out:
        for p_ in s_['parts']:
            for q_ in p_['put']:
                if q_[0]=='ow_king': q_[0]=('ow_king','ow_king_b','ow_king_c')[int(abs(q_[1])*3+abs(q_[2]))%3] # a crown, a hood, a helm
    json.dump(out,open(GAME+'/world/precincts.json','w'),separators=(',',':'))
if __name__=='__main__': bake()
