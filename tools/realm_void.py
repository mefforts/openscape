"""The Unmoored Acres: a country that came apart and did not fall. Fields and farms adrift at every height, bridges of light between them, glass domes with a summer kept inside, towers that drink the lightning,
and a ship of crystal at anchor over it all (the first thought was Netherstorm, Argus and the isle of Quel'Danas).
blender -b --factory-startup --python realm_void.py -- [void_ship void_shard_a ...]"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'realmkit.py'),encoding='utf8').read())
from realmways import rim as rim_
RK=['7a6078','96788c','5f5070','b0937f','6f6288'];GR='8f6fb0';EN='d98cff';EC='8fe8ff';MT,MG='6f6490','d8b66a';CR=['b46cff','7f8cff','e08cff']
def shard(R,D_,seed,top=.0,n=34,lobes=.16): # a piece of the land, as it came away: flat above, and drawn out to points below
    R_=np.random.default_rng(seed);n=N(n,14);a=np.arange(n)*tau/n;ph=R_.uniform(0,tau,9)
    rim=1+lobes*np.sin(2*a+ph[0])+lobes*.7*np.sin(3*a+ph[1])+lobes*.45*np.sin(5*a+ph[2])+.04*np.sin(11*a+ph[3]);Y=[0,-.9,-.9-D_*.07,-D_*.16,-D_*.26,-D_*.38,-D_*.48,-D_*.56];Q=[1,1.02,.97,.84,.62,.38,.17,.02]
    Y=Y if not far else [0,-D_*.10,-D_*.28,-D_*.5];Q=Q if not far else [1,1,.62,.02];V=[];off=R_.normal(0,.10,2)*R
    for j,(y,q) in enumerate(zip(Y,Q)):
        w=0 if j<2 else 1;f=1+w*(.10*np.sin(7*a+ph[4]+j)+.07*np.sin(13*a+ph[5]+j*2)+(0 if far else R_.uniform(-.05,.05,n)));r=R*rim*q*f;dy=w*D_*.05*np.sin(4*a+ph[6]+j);o=off*(1-q)
        V.append(np.stack([o[0]+r*np.sin(a),y+dy,o[1]+r*np.cos(a)],1))
    T=[];C=[]
    for j in range(len(V)-1):
        for i in range(n): k=(i+1)%n;T+=[[V[j][i],V[j+1][k],V[j][k]],[V[j][i],V[j+1][i],V[j+1][k]]];c=hexc(RK[(j+i//5)%5] if j else '5a4a3e')*R_.uniform(.84,1.1);C+=[[c]*3]*2
    b.tri(T,None,None,BR,A(C));T=[];C=[] # the top, gently rolling
    m=N(7,2);rr=np.linspace(0,1,m+1);H=lambda x,z: top*(np.sin(x/R*3+ph[7])*np.cos(z/R*2.6+ph[8]));P=[[(rim[i]*R*q*sin(a[i]),float(H(rim[i]*R*q*sin(a[i]),rim[i]*R*q*cos(a[i]))*(1-q**4)),rim[i]*R*q*cos(a[i])) for i in range(n)] for q in rr]
    for j in range(m):
        for i in range(n):
            k=(i+1)%n;c=hexc(GR)*R_.uniform(.84,1.08)*(.8 if j==m-1 else 1);T+=[[P[j][i],P[j+1][i],P[j+1][k]]]+([[P[j][i],P[j+1][k],P[j][k]]] if j else []);C+=[[c]*3]*(2 if j else 1)
    b.tri(T,None,None,MO,A(C))
    for i in range(5): # not one point below but several, each on its own
        t=i*2.39996+seed;q=.30+.12*(i%3);x,z=R*q*sin(t),R*q*cos(t);w=R*(.34-.03*i);d=D_*(.62+.42*((i*7+seed)%5)/5);c=RK[(i+seed)%5]
        sculpt([(x,-D_*.10,z,w*1.1),(x+w*.1,-D_*.10-d*.22,z,w),(x-w*.12,-D_*.10-d*.5,z+w*.1,w*.62),(x+w*.05,-D_*.10-d*.78,z,w*.27),(x,-D_*.10-d,z,.1)],[c,RK[(i+seed+1)%5],c,RK[(i+seed+3)%5],c],BR,N(9,6),phase=i)
    if not far:
        for i in range(26): # what carries you reaches as far as what you see
            t=i*tau/26;k=R*min(rim_(seed,lobes,t+o) for o in(-.11,0,.11));b.M,M0=b.M@rot_(t),b.M;b.colbox((0,-2.5,k*.5),(max(k*.26,2.),5,k));b.M=M0
        for i in range(int(R/3.2)): # what hangs on below, and what trails after
            t=R_.uniform(0,tau);q=R_.uniform(.35,.95);x,z=R*q*sin(t),R*q*cos(t);y=-D_*(1.02-q)*.9;k=R_.uniform(.5,1.6)*R*.045
            if R_.random()<.45: gem(x,y-k*3.4,z,k*.6,k*5,CR[i%3],.62,5)
            else: b.rock((x*1.06,y-R_.uniform(.1,.5)*D_,z*1.06),(k*2,k*2.6,k*2),BR,RK[i%5],1)
    return H
def rot_(t): c,s=cos(t),sin(t);m=np.eye(4);m[:3,:3]=[[c,0,s],[0,1,0],[-s,0,c]];return m
def rocks_top(H,R,n,seed): 
    q=np.random.default_rng(seed)
    for i in range(n): a=q.uniform(0,tau);r=R*q.uniform(.3,.8);x,z=r*sin(a),r*cos(a);k=q.uniform(.7,2.4);b.rock((x,float(H(x,z))+k*.3,z),(k*2,k*1.7,k*1.8),BR,RK[i%5],1)
def tree_(x,y,z,h,c,seed):
    pipe([(x,y-1,z,h*.06),(x+h*.04,y+h*.4,z,h*.042),(x-h*.05,y+h*.75,z+h*.04,h*.022)],'6b5266',BK,N(8,4))
    for i in range(3): leaves((x+h*.22*sin(i*2.1+seed),y+h*(.72+.14*i),z+h*.22*cos(i*2.1+seed)),h*.30,h*.16,c,34,h*.2,seed*5+i,cols=[c,'c08ad6'])
def void_shard_a(): # a wood, and a pond that runs over the edge
    H=shard(46,58,3,.22);far or rocks_top(H,46,12,3)
    for i in range(N(9,5)): a=i*2.4+.4;r=14+i*2.9;x,z=r*sin(a),r*cos(a);tree_(x,float(H(x,z)) if not far else 0,z,13+4*sin(i*3),CR[i%3] if i%2 else '9a6fc9',i+1)
    b.mark('glow',(0,8,0))
def void_shard_b(): # somebody's farm, still standing in its field
    H=shard(36,46,8,.16);far or rocks_top(H,36,8,5)
    with at((-14,0,-9),(0,24,0)):
        slab(0,-2,0,11,3.,8.5,'8a8096',BR,True);slab(0,1,0,10.4,5.2,8,'cbbfcf',PL,True);shingled(7.4,5.2,6,5.4,'5f4f8f','slates',7,6,.3,'5a4650',1.);win(0,1.2,4.05,2.4,3.9,'6a5568',BO,0,AM,2);far or [win(s*3.4,2.4,4.05,1.3,1.8,'6a5568',BO,0,AM,2) for s in pm];slab(3.4,7,-1.6,1.6,7.5,1.6,'8a8096',BR)
    for i in range(N(13,5)):
        t=i/12*pi*1.1;x,z=23*sin(t+.6),23*cos(t+.6);slab(x,-.5,z,.35,1.9,.35,'6a5568',BO);far or beam((x,1.1,z),(23*sin(t+.6+.29),1.0,23*cos(t+.6+.29)),.14,.2,'6a5568',BO)
    tree_(14,0,-12,15,'b070d8',4);tree_(-20,0,10,12,'8f74d8',6);b.mark('street',(-10,5,-3))
def void_shard_c(): # only rock, broken, with crystal through it
    shard(22,40,15,.10,24,.24)
    for i in range(N(9,5)): a=i*2.4;r=3+i*1.5;gem(r*sin(a),-2,r*cos(a),1.+.5*(i%3),7+5*(i%4),CR[i%3],.78,N(6,4))
    b.mark('glow',(0,6,0))
def void_shard_d(): # stepping places
    shard(7.5,11,21,.04,18,.14);far or gem(3.6,-.4,-3.,.5,3.2,CR[0],.8,5)
def void_dome(): # a summer under glass
    R=30;sculpt([(0,-9,0,R*1.16),(0,1,0,R*1.13),(0,2.6,0,R*1.06),(0,2.7,0,R*1.0)],MT,S,N(36,14));sculpt([(0,2.6,0,R*1.05),(0,3.8,0,R*1.05)],MG,M,N(36,14));col((0,-3,0),(R*1.7,11,R*1.7))
    b.tri([[(0,2.9,0),(R*sin(tau*i/24),2.9,R*cos(tau*i/24)),(R*sin(tau*(i+1)/24),2.9,R*cos(tau*(i+1)/24))] for i in range(24)],None,None,MO,'6f9a4a')
    n=10;m=5;pt_=lambda i,j: (R*cos(j/m*pi/2)*sin(tau*(i+.5*(j%2))/n),3.2+R*.94*sin(j/m*pi/2),R*cos(j/m*pi/2)*cos(tau*(i+.5*(j%2))/n))
    for j in range(m): # a cage of gold, and light for panes
        for i in range(n):
            p,q,u=pt_(i,j),pt_(i+1,j),pt_(i+(1 if j%2 else 0),j+1)
            far and j%2 or beam(p,q,.7,.7,MG,M);beam(p,u,.7,.7,MG,M);far or beam(q,u,.7,.7,MG,M);far or sculpt([(p[0],p[1]-.7,p[2],.5),(p[0],p[1],p[2],1.),(p[0],p[1]+.7,p[2],.5)],MG,M,7)
            if (i*3+j)%7==0: b.tri([[p,q,u],[p,u,q]],None,None,'paint','bfe8ff',emit=.30)
    for i in range(7): # tall things inside
        a=i*2.4;r=4+i*2.8;h=17-i*1.0;x,z=r*sin(a),r*cos(a);pipe([(x,2,z,.9),(x+1,2+h*.5,z,.6),(x,2+h*.8,z+1,.3)],'7a5a3c',BK,N(7,4));leaves((x,3+h*.85,z),5.6,3.4,'6fae3e',60,3.2,i+5,cols=['6fae3e','98c24a','4f9a4a'])
    for i in range(4):
        a=tau*i/4+.4;x,z=R*1.16*sin(a),R*1.16*cos(a);slab(x,-9,z,5,19,5,MT,S,True);gem(x,10.4,z,1.5,7,EC,.9,N(6,4));b.mark('glow',(x,14,z))
    b.mark('warm',(0,12,0));b.mark('warm',(12,8,10))
def void_pylon(): # it drinks the lightning
    sculpt([(0,-9,0,12),(0,2,0,10),(0,4,0,7.4),(0,34,0,4.6),(0,40,0,6.8),(0,42,0,6.8)],[MT,MT,'5d5480','5d5480',MT,MT],S,N(10,6));col((0,16,0),(12,52,12))
    for i in range(4):
        a=tau*i/4+pi/4;P=[(r*sin(a),y,r*cos(a),w) for r,y,w in ((15,-3,2.1),(12,12,1.8),(13,34,1.5),(17,52,1.2),(12,68,.8),(4.5,76,.15))];pipe(P,MG,M,N(9,5));col((14*sin(a),14,14*cos(a)),(4,36,4));far or [beam((r*sin(a),y,r*cos(a)),(6*sin(a),y-2,6*cos(a)),1.,1.,MT,M) for r,y in ((12,12),(13,34))]
    for k in range(N(4,2)): loop_f(0,[11,20,29,37][k] if not far else [14,32][k],0,8.4-k*.6,1.1,EN,'paint',N(30,10),.7)
    sculpt_e([(0,41,0,.4),(0,50,0,3.2),(0,58,0,3.6),(0,70,0,.3)],EN,'paint',N(8,5),.95);b.mark('glow',(0,56,7));b.mark('fel' if False else 'glow',(0,12,14))
def loop_f(x,y,z,R,w,c,l,n,e=0.):
    V=[[(x+(R+s*w/2)*sin(tau*i/n),y+t*w/2,z+(R+s*w/2)*cos(tau*i/n)) for s,t in ((1,1),(-1,1),(-1,-1),(1,-1))] for i in range(n)];T=[]
    for i,v in enumerate(V):
        u=V[i-1]
        for j in range(4): T+=[[u[j-1],v[j],v[j-1]],[u[j-1],u[j],v[j]]]
    b.tri(T,None,None,l,c,emit=e)
def void_bridge(): # light, laid from one field to the next: thirty metres
    for z in (-15,15):
        slab(0,-2.2,z,9,2.4,3.4,MT,S,True)
        for s in pm: slab(s*4.2,-1,z,1.7,5.4,1.7,MG,M,True);gem(s*4.2,4.6,z,.7,3.2,EC,.9,6)
    for i in range(N(12,5)): q=(i+.5)/N(12,5);b.box((0,.02+.9*sin(pi*q),-15+30*q),(6.2,.22,30/N(12,5)*.9),'paint','b9a4ff',emit=.42);far or b.colbox((0,-.08+.9*sin(pi*q),-15+30*q),(6.4,.5,2.7))
    far or [beam((s*3.3,.4+.9*sin(pi*i/10),-15+3*i),(s*3.3,.4+.9*sin(pi*(i+1)/10),-12+3*i),.26,.26,EC,'paint',e=.7) for s in pm for i in range(10)];b.mark('glow',(0,3,0))
def void_ship(): # a fortress cut from one crystal, and the three that go with it
    def prism_(x,y,z,r,up,dn,c,n=6,e=.0):
        sculpt([(x,y-dn,z,.2),(x,y-dn*.35,z,r*.72),(x,y,z,r),(x,y+up*.42,z,r*.86),(x,y+up*.72,z,r*.5),(x,y+up,z,.1)],[vary_(c,.5),vary_(c,.7),c,vary_(c,1.15),vary_(c,1.3),vary_(c,1.4)],'glassdark' if False else WH,n,phase=.3);col((x,y+up*.1,z),(r*1.4,up*.7+dn*.5,r*1.4))
    prism_(0,0,0,44,150,92,'9a78d0',8)
    for i in range(6):
        a=tau*i/6+.2;r=47;prism_(r*sin(a),10+8*(i%2),r*cos(a),14,64+16*(i%3),44,['8f86d8','b184dc','7f78c8'][i%3],6)
    for k,(y,r) in enumerate(((-22,46),(4,58),(34,46),(66,31))): # decks of gold round it
        sculpt([(0,y-3,0,r*.9),(0,y,0,r*1.08),(0,y+1.6,0,r*1.1),(0,y+1.7,0,r*.8)],MG,M,N(40,12));k==1 and col((0,y-1,0),(r*1.55,4,r*1.55))
        if not far:
            for i in range(20):
                with yaw(i*18): slab(0,y+1.6,r*1.05,.7,3.4,.7,MG,M);i%2==0 and pane(0,y-2.5,r*1.02,2.,2.6,'ffe6a0',.85,0)
            loop_f(0,y+5,0,r*1.05,.5,MG,M,40);loop_f(0,y+.8,0,r*1.13,.7,EN,'paint',40,.7)
    for i in range(3): # wings
        a=tau*i/3+pi/6;v=A([sin(a),0,cos(a)])
        for s in pm:
            w=A([cos(a),0,-sin(a)])*s;P=[v*52+A([0,16,0]),v*98+w*8+A([0,34,0]),v*132+w*26+A([0,76,0]),v*122+w*36+A([0,122,0])];pipe([(*p,q) for p,q in zip(P,(7,5.6,3.8,.3))],MG,M,N(8,5));far or [beam(p*.5+q*.5,(p*.5+q*.5)+A([0,-14,0]),1.,.6,EN,'paint',e=.7) for p,q in zip(P[:-1],P[1:])]
    if not far:
        for i in range(8):
            a=tau*i/8+.39
            for j in range(5): y=-8+j*19;r=44*(1.01-.0026*max(0,y)*1.35-.02);x=r*.93;[pane_(a,x,y,2.6,9)]
    sculpt_e([(0,148,0,.2),(0,158,0,4.6),(0,166,0,4.6),(0,186,0,.1)],EC,'paint',N(8,5),.95);sculpt_e([(0,-120,0,.2),(0,-104,0,5),(0,-96,0,5),(0,-90,0,.5)],EN,'paint',N(8,5),.95)
    b.mark('beacon',(0,170,8));[b.mark('glow',(62*sin(t),10,62*cos(t))) for t in np.arange(5)*tau/5]
def vary_(c,k): return '%02x%02x%02x'%tuple(int(min(255,int(c[i:i+2],16)*k)) for i in (0,2,4))
def pane_(a,r,y,w,h):
    with yaw(deg(a)): pane(0,y,r,w,h,'ffe6a0',.8,1.)
if __name__=='__main__':
    make('void_ship',void_ship,18.,14.,34.,23,1.,ground=False);make('void_dome',void_dome,5.,7.,16.,24);make('void_pylon',void_pylon,5.,6.,14.,25);make('void_bridge',void_bridge,2.,5.,12.,26,1.,ground=False)
    for i,(k,f) in enumerate((('a',void_shard_a),('b',void_shard_b),('c',void_shard_c),('d',void_shard_d))): make('void_shard_'+k,f,[6.,5.,4.,2.][i],[7.,6.,5.,3.][i],[16.,14.,10.,6.][i],27+i,1.,ground=False)
