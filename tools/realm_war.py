"""The Red Muster: a camp of war that stayed so long it turned into a city. Tusks for gates, a hall under the skull of something that fell there, huts of hide and iron, a pit for settling things, and smoke
(the first thought was Orgrimmar, Durotar, the Barrens and Zangar's high ground).
blender -b --factory-startup --python realm_war.py -- [war_hall war_gate ...]"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'realmkit.py'),encoding='utf8').read())
WO,WD_,IR,HD,HD2,BN,RD,RK='7a5236','54382a','4a4648','b08a60','8f6a4a','ddd2b4','9c2f22',['a5603f','8d4e36','b87350','7c4431']
def spike(p,q,r,c=WO,l=BO,n=7): pipe([(*p,r),(*q,.06)],c,l,N(n,4))
def tusk(x,z,s,H,R,c=BN): # one of a pair, leaning in over whoever comes
    P=[(x,-8,z,R*1.25),(x+s*R*1.5,H*.16,z,R*1.15),(x+s*R*2.0,H*.42,z,R*.95),(x+s*R*1.0,H*.70,z,R*.66),(x-s*R*1.6,H*.92,z,R*.34),(x-s*R*3.4,H,z,.05)];pipe(P,c,BR,N(13,6));col((x+s*R*1.5,H*.2,z),(R*2.2,H*.6,R*2.2));far or col((x+s*R*1.5,H*.6,z),(R*2,H*.3,R*2))
    for i,f in enumerate((.10,.24,.38)): y=H*f;far or sculpt([(x+s*R*(1.2+1.0*min(f*3,1)),y-R*.35,z,R*1.28),(x+s*R*(1.2+1.0*min(f*3,1)),y+R*.35,z,R*1.24)],IR,M,N(14,7))
def skull_(x,y,z,k,c=BN,jaw=True): # of something with a great many teeth
    with at((x,y,z),(0,0,0),k):
        sculpt([(0,.1,-.5,.8,1.1),(0,.55,-.45,1.02,1.25),(0,1.05,-.6,.92,1.1),(0,1.45,-.8,.5,.6)],c,BR,N(18,9),.92);sculpt([(0,.0,1.0,.55,1.1),(0,.35,.95,.62,1.1),(0,.72,.6,.56,.9),(0,.9,.3,.36,.5)],c,BR,N(14,8),.9)
        for s in pm:
            sculpt([(s*.62,.45,.42,.26,.2),(s*.66,.75,.38,.3,.26),(s*.62,1.0,.28,.2,.16)],'1c1512',K,N(10,6));beam((s*.1,1.0,.66),(s*.98,1.14,.28),.22,.24,c,BR);sculpt([(s*.2,.5,2.02,.09,.06),(s*.2,.62,1.98,.1,.08),(s*.2,.74,1.9,.04,.04)],'1c1512',K,6)
            pipe([(s*.85,1.0,-.7,.30),(s*1.6,1.35,-.6,.26),(s*2.3,1.15,.1,.2),(s*2.5,1.2,.9,.12),(s*2.2,1.6,1.6,.02)],'a89a80',BR,N(10,5));far or pane(s*.63,.55,.5,.2,.3,'ff8a3a',.9,0)
        far or [spike((s*(.44-.05*i*(i>3)),.1,1.9-i*.3),(s*(.46-.05*i*(i>3)),-.42-.2*(i==0),1.94-i*.3),.1,BN,BR,5) for s in pm for i in range(6)]
        if jaw: sculpt([(0,-1.0,.7,.36,1.0),(0,-.78,.65,.5,1.15),(0,-.62,.5,.5,1.2)],c,BR,N(14,8),.9);far or [spike((s*.4,-.66,1.7-i*.32),(s*.42,-.2,1.72-i*.32),.08,BN,BR,5) for s in pm for i in range(5)]
def flag(x,z,y,H,w,h,c=RD,yw=0.): # a war banner on its pole
    with at((x,y,z),(0,yw,0)):
        rod((0,0,0),(0,H,0),.16+H*.008,WD_,BO,n=6);rod((-w*.62,H*.93,0),(w*.62,H*.93,0),.12,WD_,BO,n=5);banner(0,H*.93,.05,w,h,c);far or spike((0,H,0),(0,H+1.4,0),.28,IR,M,5)
def hide(R,y0,h,c,n=9,r1=.12,sag=.10): # stretched hides over poles, sagging between them
    n=N(n,6);m=N(6,3);V=[]
    for j in range(m+1):
        f=j/m;row=[]
        for i in range(n*2): a=tau*i/(n*2);k=1 if i%2==0 else 1-sag*sin(pi*min(1,f*1.1+.1));r=(R*(1-f)**.78+R*r1)*k;row.append((r*sin(a),y0+h*f-(0 if i%2==0 else h*.02),r*cos(a)))
        V.append(row)
    T=[];C=[]
    for j in range(m):
        for i in range(n*2): k=(i+1)%(n*2);T+=[[V[j][i],V[j][k],V[j+1][k]],[V[j][i],V[j+1][k],V[j+1][i]]];cc=hexc(vary(c,.86,1.1) if (i//2+j)%3 else HD2);C+=[[cc]*3]*2
    b.tri(T,None,None,F,A(C));far or [spike((V[0][i][0]*1.05,y0-1.2,V[0][i][2]*1.05),(-V[0][i][0]*.16,y0+h*1.22,-V[0][i][2]*.16),.26+R*.012,WO,BO,5) for i in range(0,n*2,2)]
def palis(x0,x1,z,h,step=1.5,y=-2.): # sharpened trunks
    n=max(int(abs(x1-x0)/step),1)
    for i in range(0,n,1 if not far else 3): x=x0+(x1-x0)*(i+.5)/n;hh=h*(.9+.2*((i*7)%5)/5);w=step*.56*(1 if not far else 2.6);pipe([(x,y,z,w),(x,y+hh,z,w*.92),(x,y+hh+w*2.6,z,.05)],vary(WO,.8,1.1),BK,N(7,4))
def war_hall(): # the hall: a mountain of hide and iron under one skull
    sculpt([(0,-20,0,64),(0,0,0,54),(0,9,0,48),(0,9.1,0,46)],[RK[0],RK[2],RK[0],RK[1]],BR,N(26,11),flute=.05 if not far else 0);col((0,-5,0),(74,28,74));far or [col((34*sin(tau*i/8),-5,34*cos(tau*i/8)),(24,28,24)) for i in range(8)]
    steps(16,-1,9,72,46,'8a5a42',BR)
    for k,(y,r,h) in enumerate(((9,38,30),(33,27,28),(56,18,26))):
        drum(0,y,y+10,0,r*.94,r*.9,[WO,'6b4630',WO][k],BO,N(20,9));col((0,y+h*.4,0),(r*1.4,h*.9,r*1.4));
        with at((0,y+9,0)): hide(r*1.18,0,h*.92,[RD,'83291f',RD][k],[14,11,9][k],.34)
        for i in range(N([14,11,9][k],6)):
            a=tau*(i+.5)/N([14,11,9][k],6);x,z=r*1.22*sin(a),r*1.22*cos(a)
            if abs(math.sin(a/2))<.2 and k==0: continue
            pipe([(x*.86,y+1,z*.86,1.5),(x*1.02,y+9,z*1.02,1.25),(x*1.24,y+18,z*1.24,.8),(x*1.20,y+26,z*1.20,.08)],BN if i%2 else IR,BR if i%2 else M,N(8,4));far or (k==0 and slab(x*.84,y,z*.84,3.2,8.5,3.2,IR,M,True))
    with at((0,82,0)): hide(13,0,17,RD,8,.1);[flag(5*sin(a),5*cos(a),10,20,4,9,RD,deg(a)) for a in (0,2.1,4.2)]
    skull_(0,27,33,9.5)
    for s in pm: tusk(s*21,50,s,40,3.4);flag(s*13,49,9,26,6.5,15);b.flame((s*9.5,13.4,48),3.,6.);sculpt([(s*9.5,9,48,1.1),(s*9.5,12,48,1.5),(s*9.5,13.6,48,2.3)],IR,M,N(10,6))
    pane(0,9,37.2,9,12,'ff9a4a',.5,.9);b.mark('fire',(0,14,44));b.mark('beacon',(0,40,50));b.mark('beacon',(0,95,14))
    for i in range(5): a=1.2+i*.95;x,z=47*sin(a),47*cos(a);far or (slab(x,8,z,5,11,5,WO,BO,True),palis(x-3,x+3,z,3,1.5,19))
def war_gate():
    for s in pm:
        tusk(s*15,0,s,44,3.8);sculpt([(s*24,-10,-2,11),(s*24,6,-2,9),(s*24,20,-2,7.4),(s*24,21,-2,8.4),(s*24,23,-2,8.4)],[RK[0],RK[1],RK[2],WO,WO],BR,N(12,6));col((s*24,6,-2),(15,34,15));[spike((s*24+7.6*sin(a),22,-2+7.6*cos(a)),(s*24+10.8*sin(a),30,-2+10.8*cos(a)),.9) for a in np.arange(N(9,5))*tau/N(9,5)]
        with at((s*24,23,-2)): [rod((4.6*sin(a),0,4.6*cos(a)),(4.6*sin(a),6,4.6*cos(a)),.4,WO,BO,n=5) for a in (.8,2.4,3.9,5.5)];hide(8.4,5.4,7,RD,7,.1)
        flag(s*24,7.4,4,18,5,11);b.flame((s*9.6,5.2,4),2.2,4.);sculpt([(s*9.6,-2,4,1.),(s*9.6,3.6,4,1.2),(s*9.6,5.4,4,1.9)],IR,M,N(9,5))
    beam((-19,31,-1),(19,31,-1),2.6,2.6,WO,BK);beam((-18,26.5,-1),(18,26.5,-1),1.6,1.6,WD_,BK);skull_(0,32.5,-.5,3.6);far or [chain_((s*6,31,0),(s*6,21,0),1.1) for s in pm];far or [rag_(x,30,.6,2.4,7+2*((i*3)%4)) for i,x in enumerate((-12,-9,9,12))];b.mark('fire',(0,12,5))
def rag_(x,y,z,w,h): banner(x,y,z,w,h,RD if int(x)%2 else HD2)
def chain_(p,q,w):
    p,q=A(p,float),A(q,float);n=max(int(np.linalg.norm(q-p)/(w*1.5)),2);[loop(*(p+(q-p)*(i+.5)/n),w*.5,w*.9,w*.25,w*.25,IR,M,7) for i in range(n)]
def war_wall():
    palis(-15,15,0,13,1.55,-7);col((0,-1,0),(30,16,2));beam((-15,2.6,.9),(15,2.6,.9),.8,.8,WD_,BO);beam((-15,5.4,.9),(15,5.4,.9),.7,.7,WD_,BO);slab(0,3.1,-2.6,30,.5,3.6,WO,BO,True)
    far or [(beam((x,-3,-4.2),(x,3.2,-1),.6,.6,WD_,BO),spike((x+2,-1,1.2),(x+3,4.2,5.6),.42)) for x in (-12,-6,0,6,12)];flag(0,-.2,3.4,11,3.2,5.4);far or [slab(x,3.2,1.25,2.2,2.6,.3,IR,M) for x in (-9,-3.4,3.4,9)]
def war_tower():
    for s in pm:
        for t in pm: pipe([(s*4.6,-7,t*4.6,.8),(s*3.2,24,t*3.2,.6)],WO,BK,N(7,4));col((s*4,6,t*4),(1.4,28,1.4))
    for y in (4,11,18): k=4.5-.045*y;[beam((-k,y,t*k),(k,y+5,t*k),.4,.4,WD_,BO) for t in pm];far or [beam((t*k,y+5,-k),(t*k,y,k),.4,.4,WD_,BO) for t in pm]
    slab(0,22,0,11,.7,11,WO,BO,True);far or [palis(-5.5,5.5,5.3*s,2.,1.3,22.4) for s in pm];far or [beam((s*5.3,24,-5.5),(s*5.3,24,5.5),.5,1.4,WO,BO) for s in pm];[rod((s*4,22,t*4),(s*4,28.5,t*4),.3,WO,BO,n=5) for s in pm for t in pm]
    with at((0,28,0)): hide(8.6,0,7.4,RD,7,.1)
    flag(0,5.6,16,6,3,6);b.mark('fire',(0,25,0));b.flame((0,23.6,0),1.4,2.4)
def war_hut(): # round, low, and warmer than it looks
    drum(0,-3,3.6,0,6.6,6.3,WO,BO,N(14,8));col((0,1,0),(10.5,8,10.5))
    with at((0,3.2,0)): hide(8.4,0,7.,HD,9,.14)
    for i in range(N(9,5)):
        a=tau*(i+.5)/N(9,5);far or pipe([(6.9*sin(a),-.6,6.9*cos(a),.5),(7.7*sin(a),3.4,7.7*cos(a),.42),(9.0*sin(a),6.,9.0*cos(a),.05)],BN if i%2 else WO,BR if i%2 else BO,6)
    win(0,-.2,6.45,2.7,3.5,WD_,BO,.5,AM,1);skull_(0,4.4,7.2,.62,jaw=False);b.mark('home',(0,2.4,8.6));[slab(s*2.6,-.4,8.2,.5,3.4,.5,WO,BO) for s in pm];far or (slab(5.2,-.2,7.,1.6,1.3,1.6,WO,BO),b.cyl((-4.8,-.3,7.6),(-4.8,1.3,7.6),.8,.75,BO,WO,9))
def war_long(): # where they eat, all of them at once
    slab(0,-4,0,15,8.5,28,WO,BO,True,.97)
    for z in np.linspace(-14,14,N(8,4)):
        for s in pm: pipe([(s*8.2,-4,z,.75),(s*7.8,4.6,z,.62),(s*3.2,12.,z,.5),(s*-1.4,15.8,z,.06)],BN if int(z)%2 else WO,BR if int(z)%2 else BO,N(7,4))
    n=N(14,5);T=[]
    for s in pm:
        for i in range(n):
            z0,z1=-15.4+30.8*i/n,-15.4+30.8*(i+1)/n
            P=[(9.4,3.6),(6.6,7.),(3.4,11.),(0,13.8)];dr=lambda z: .5*abs(sin(z*.7))
            for p,q in zip(P[:-1],P[1:]): u=[(s*p[0],p[1]-dr(z0),z0),(s*p[0],p[1]-dr(z1),z1),(s*q[0],q[1]-dr(z1),z1),(s*q[0],q[1]-dr(z0),z0)];u=u if s>0 else u[::-1];T+=[[u[0],u[2],u[1]],[u[0],u[3],u[2]]]
    b.tri(T,None,None,F,RD)
    with at((0,0,14)): win(0,0,.1,4.,6.,WD_,BO,.5,AM,1);skull_(0,9.4,.9,1.5)
    for s in pm: b.flame((s*4.6,2.6,16.4),1.,1.9);rod((s*4.6,-.4,16.4),(s*4.6,2.5,16.4),.24,IR,M,n=5);far or [win_s(s*7.45,1.6,z,s) for z in (-9,-3,3,9)]
    b.mark('home',(0,4,16.6));b.mark('fire',(0,3.4,18))
def win_s(x,y,z,s):
    with at((x,y,z),(0,90*s,0)): win(0,0,0,1.5,1.6,WD_,BO,.5,AM,1)
def war_pit(): # where things are settled
    n=N(30,12)
    for i in range(n):
        a=tau*i/n
        if abs(a-pi)>pi-.2: continue
        with at((27*sin(a),0,27*cos(a)),(0,deg(a),0)):
            for k in range(3): slab(0,-5,k*3.1,tau*(27+k*3.1)/n*1.05,6.4+k*1.7,3.2,vary(RK[k],.9,1.1),BR,True)
            far or (i%3==0 and spike((0,2,-1.8),(0,6.2,-4.6),.5,BN,BR));far or (i%5==2 and flag(0,8,3.2,12,3,6))
    for s in pm: tusk(s*6.5,27,s,20,1.8)
    b.tri([[(0,.05,0),(25.6*sin(tau*i/24),.05,25.6*cos(tau*i/24)),(25.6*sin(tau*(i+1)/24),.05,25.6*cos(tau*(i+1)/24))] for i in range(24)],None,None,BR,'b5734c')
    for i in range(4): a=tau*(i+.5)/4;x,z=18*sin(a),18*cos(a);sculpt([(x,-1,z,1.),(x,3,z,1.1),(x,3.8,z,1.7)],IR,M,N(9,5));b.flame((x,4,z),1.9,3.4);b.mark('fire',(x,5,z))
    pipe([(0,-2,0,1.1),(0,9,0,.9)],WO,BK,N(8,5));[spike((0,7,0),(3.4*sin(a),9.6,3.4*cos(a)),.34,IR,M) for a in (0,2.1,4.2)]
def war_rock(): # the red ground stands up in horns, and somebody always builds on them
    r=np.random.default_rng(5);P=[(0,-14,0,24),(1,6,0,18),(3,22,1,14.5),(2,36,2,11),(5,47,1,10.4),(5,48,1,9.6)];sculpt(P,[RK[0],RK[1],RK[2],RK[3],RK[2],RK[0]],BR,N(15,8),flute=.07 if not far else 0);col((2,16,1),(20,64,20));far or (col((0,2,0),(30,30,30)))
    for i in range(6): a=i*2.4;pipe([(15*sin(a),-8,15*cos(a),9-i*.6),(18*sin(a),8+i*2,18*cos(a),6-i*.4),(20*sin(a+.2),16+i*3,20*cos(a+.2),.4)],RK[i%4],BR,N(9,5))
    with at((5,48,1)): drum(0,-1,3.4,0,5.4,5.2,WO,BO,N(12,7));[spike((6*sin(a),0,6*cos(a)),(8*sin(a),5,8*cos(a)),.45) for a in np.arange(7)*tau/7];b.mark('fire',(0,3,8))
    with at((5,51,1)): hide(7.,0,6.4,RD,8,.12)
    far or [(slab(13*sin(a),4+k*2.4,13*cos(a),4,.5,4,WO,BO,True)) for k,a in enumerate(np.linspace(.2,6.6,17))]
def war_totem():
    pipe([(0,-3,0,1.15),(0,13,0,.95)],WO,BK,N(9,5));col((0,5,0),(2,16,2))
    for k,y in enumerate((2.6,6.2,9.8)):
        sculpt([(0,y-1.5,0,1.35),(0,y,0,1.75),(0,y+1.4,0,1.3)],[RD,HD,'3e6b62'][k],BO,N(10,6));far or [sculpt([(s*.62,y+.1,1.45,.1),(s*.62,y+.5,1.45,.34),(s*.62,y+.9,1.45,.1)],'ffb455','paint',6) for s in pm];[pipe([(s*1.4,y,0,.42),(s*(3.6-k*.5),y+1.2+k,0,.3),(s*(4.8-k*.6),y+.4+k*1.4,0,.04)],BN if k%2 else WO,BR if k%2 else BO,N(7,4)) for s in pm];far or [spike((t*.4,y-.7,1.6),(t*.42,y-1.2,1.8),.14,BN,BR,4) for t in (-1.3,-.4,.4,1.3)]
    skull_(0,13.4,0,1.15,jaw=False);b.mark('fire',(0,6,4))
def war_tent(): # tall, for somebody who wants to be seen from the other end
    n=N(13,7);H=17.;R=6.6;V=[];B_=[RD,RD,HD,HD2,HD,HD,RD]
    for j in range(8):
        f=j/7;V.append([((R*(1-f)+.55)*(1 if i%2==0 else .93)*sin(tau*i/(2*n)),H*f*.86-.4,(R*(1-f)+.55)*(1 if i%2==0 else .93)*cos(tau*i/(2*n))) for i in range(2*n)])
    T=[];C=[]
    for j in range(7):
        for i in range(2*n):
            if j<2 and i in(0,2*n-1): continue # the way in
            k=(i+1)%(2*n);T+=[[V[j][i],V[j][k],V[j+1][k]],[V[j][i],V[j+1][k],V[j+1][i]]];C+=[[hexc(vary(B_[j],.9,1.08))]*3]*2
    b.tri(T,None,None,F,A(C));col((0,3,0),(8.6,9,8.6));col((0,9.5,0),(4.6,5,4.6))
    for i in range(0,2*n,2): x,_,z=V[0][i];k=vary(WO,.8,1.1);pipe([(x*1.03,-1.,z*1.03,.24),(-x*.30,H*1.12+(i%5)*.4,-z*.30,.12)],k,BO,N(5,4))
    pane(0,1.9,4.6,2.6,3.9,AM,.8,0) if not far else None;far or [beam((s*1.9,-.4,6.9),(s*.35,6.3,4.9),.35,.35,WD_,BO) for s in pm];far or [b.tri([[(s*1.5,-.2,6.9),(s*3.5,-.2,7.9),(s*.5,5.6,5.1)],[(s*1.5,-.2,6.9),(s*.5,5.6,5.1),(s*3.5,-.2,7.9)]],None,None,F,RD) for s in pm]
    skull_(0,6.9,4.7,.5,jaw=False);b.mark('home',(0,2.4,7.6))
    if not far:
        for i in range(9): a=tau*(i+.5)/9+.35;rod((7.2*sin(a),-.3,7.2*cos(a)),(8.1*sin(a),.9,8.1*cos(a)),.13,WD_,BO,n=5);beam((5.4*sin(a),2.6,5.4*cos(a)),(7.9*sin(a),.7,7.9*cos(a)),.07,.07,HD,F)
        for s in pm: flag(s*3.4,7.4,-.2,8.4,1.5,3.2)
def war_yurt(): # broad, for a whole family and what they keep
    drum(0,-3,4.6,0,8.2,7.9,HD2,F,N(20,9));col((0,1.5,0),(13.5,9,13.5));n=N(20,9)
    for i in range(n): a=tau*i/n;far or rod((8.25*sin(a),-.5,8.25*cos(a)),(8.0*sin(a),4.7,8.0*cos(a)),.17,WO,BO,n=5)
    for y,c in ((1.,RD),(3.6,RD),(4.5,WO)): sculpt([(0,y,0,8.15),(0,y+.15,0,8.32),(0,y+.6,0,8.3),(0,y+.7,0,8.1)],c,F if c==RD else BO,n)
    sculpt([(0,4.5,0,9.1),(0,5.,0,8.8),(0,6.6,0,6.3),(0,7.9,0,3.6),(0,8.5,0,1.9),(0,8.6,0,1.9)],HD,F,n,flute=.02);sculpt([(0,8.4,0,1.8),(0,9.5,0,1.7),(0,9.6,0,2.5),(0,10.9,0,.15)],RD,F,N(12,7))
    far or [pipe([(9.*sin(a),4.5,9.*cos(a),.24),(6.3*sin(a),6.8,6.3*cos(a),.22),(1.7*sin(a),9.,1.7*cos(a),.16)],WO,BO,5) for a in np.arange(10)*tau/10];far or [spike((8.9*sin(a),4.6,8.9*cos(a)),(10.9*sin(a),6.6,10.9*cos(a)),.3,BN,BR,5) for a in (np.arange(10)+.5)*tau/10]
    win(0,-.2,8.05,3.,3.7,WD_,BO,.5,AM,1);b.mark('home',(0,2.4,10.6));b.mark('glow',(0,9.,0))
    for s in pm: pipe([(s*3.1,-1.,11.4,.32),(s*3.1,4.5,11.4,.26)],WO,BO,N(6,4));beam((s*3.1,4.4,11.5),(s*3.1,5.4,8.),.3,.3,WO,BO);tusk(s*4.4,11.2,s,5.4,.42)
    P=[[(-3.5,4.5,11.8),(3.5,4.5,11.8),(3.5,5.7,7.9)],[(-3.5,4.5,11.8),(3.5,5.7,7.9),(-3.5,5.7,7.9)]];b.tri(P+[[p[0],p[2],p[1]] for p in P],None,None,F,RD)
    far or [win_s(8.0*s,1.5,0,s) for s in pm]
def war_forge(): # it has not been out since they came
    slab(0,-3,0,13,3.6,11,RK[1],BR,True,.96);sculpt([(-1.5,.4,-1.5,4.6),(-1.5,4.6,-1.5,4.3),(-1.5,7.4,-1.5,2.9),(-1.5,15.,-1.5,1.9),(-1.5,15.2,-1.5,2.4),(-1.5,16.4,-1.5,2.3)],[RK[3],RK[0],RK[1],IR,IR,IR],BR,N(12,7));col((-1.5,6,-1.5),(7.5,12,7.5))
    for y in (2.2,4.6,9.6,12.4): r=np.interp(y,(.4,4.6,7.4,15),(4.6,4.3,2.9,1.9));sculpt([(-1.5,y-.25,-1.5,r+.16),(-1.5,y+.25,-1.5,r+.14)],IR,M,N(12,7))
    pane(-1.5,2.5,2.62,3.2,2.6,'ff6a1c',.95,.4);far or [beam((-1.5+x,1.2,2.9),(-1.5+x,3.9,2.8),.18,.18,IR,M) for x in (-1,-.3,.4,1.1)];b.mark('lava',(-1.5,2.4,5.));b.flame((-1.5,15.9,-1.5),2.6,4.4)
    for p in ((6,4.6),(6,-4.6),(0,6.6)): pipe([(p[0],-.5,p[1],.34),(p[0],6.2,p[1],.28)],WO,BO,N(7,4))
    Q=[[(1.,7.9,-5.4),(7.2,6.1,-5.4),(7.2,6.1,5.6)],[(1.,7.9,-5.4),(7.2,6.1,5.6),(1.,7.9,5.6)]];b.tri(Q+[[q[0],q[2],q[1]] for q in Q],None,None,F,RD);far or [beam((1.,7.8,z),(7.4,6.,z),.3,.3,WO,BO) for z in (-5.4,0,5.6)]
    if not far:
        slab(3.6,.5,3.,1.1,1.,1.1,WD_,BK,True);slab(3.6,1.5,3.,1.9,.45,.8,IR,M);slab(3.6,1.95,3.,2.5,.4,1.,IR,M);slab(3.9,2.36,3.,1.4,.1,.22,'ff8a30','paint')
        b.cyl((5.,.4,-.5),(5.,1.5,-.5),.95,1.,BO,WO,10);b.tri([[(5+.85*sin(tau*i/10),1.35,-.5+.85*cos(tau*i/10)),(5+.85*sin(tau*(i+1)/10),1.35,-.5+.85*cos(tau*(i+1)/10)),(5,1.35,-.5)] for i in range(10)],None,None,K,'3c5a66')
        for i in range(6): slab(5.9,1.,-4.+i*.62,.16,3.2+.5*(i%3),.34,[IR,'8a8480'][i%2],M);beam((5.9,.6,-4.+i*.62),(5.9,1.2,-4.+i*.62),.1,.1,WD_,BO)
        beam((5.95,2.4,-4.6),(5.95,2.4,0.),.2,.2,WO,BO)
    for i in range(N(9,3)): a=i*2.4;x,z=8.6+.9*sin(a),-1.+1.5*cos(a);b.rock((x,.1+.5*(i%3),z),(.8,.6,.7),K,hexc('2e2a2a'),1,rough=.3)
def war_fire(): # where a clan sits
    for i in range(N(13,7)): a=tau*i/N(13,7);b.rock((2.5*sin(a),.1,2.5*cos(a)),(.62,.5,.55),BR,hexc(RK[i%4])*.8,1,rough=.25)
    far or [pipe([(1.5*sin(a),.05,1.5*cos(a),.24),(-.3*sin(a),1.5,-.3*cos(a),.14)],'2a2220',BK,6) for a in np.arange(7)*tau/7+.3];b.flame((0,.5,0),2.6,4.2);b.mark('fire',(0,2.6,0));col((0,.5,0),(3.2,2,3.2))
    for s in pm: pipe([(s*3.4,-.5,0,.22),(s*3.4,3.7,0,.17)],WO,BO,N(6,4));far or [beam((s*3.4,3.5,0),(s*3.4+t*.5,4.2,0),.18,.18,WO,BO) for t in pm]
    if not far:
        rod((-4.2,3.8,0),(4.2,3.8,0),.1,IR,M,n=6);sculpt([(-1.5,3.8,0,.1),(-1.2,3.8,0,.5)],'8a4a2c',BO,8);b.rock((0,3.75,0),(1.6,.72,.75),BO,hexc('8a4a2c'),2,rough=.12) # somebody's supper
        for i,a in enumerate((.9,2.25,4.0,5.35)):
            x,z=6.3*sin(a),6.3*cos(a);dx,dz=cos(a)*1.9,-sin(a)*1.9;b.cyl((x-dx,.35,z-dz),(x+dx,.35,z+dz),.55,.5,BK,WO,9);b.colbox((x,.4,z),(1.6,.9,1.6));b.card if 0 else None
        for a in (1.55,4.7): x,z=6.8*sin(a),6.8*cos(a);b.cyl((x,-.1,z),(x,1.3,z),.95,.8,BO,RD,12);b.cyl((x,1.3,z),(x,1.42,z),.86,.86,F,HD,12,True);b.colbox((x,.6,z),(1.6,1.5,1.6))
def war_rack(): # hides drying, and a week's fish
    for x in (-4.2,0,4.2):
        for s in pm: beam((x,-.4,s*1.5),(x,4.5,0),.24,.24,WO,BO)
    rod((-5.,4.4,0),(5.,4.4,0),.13,WO,BO,n=6);far or rod((-4.6,2.5,.72),(4.6,2.5,.72),.09,WO,BO,n=5)
    for i,x in enumerate((-2.9,-.1+1.6,3.2)):
        w,h=1.15,2.6;c=[HD,'a8795a','6f5340'][i];P=[(x-w*.7,4.3,.1),(x+w*.7,4.3,.1),(x+w,3.4,.16),(x+w*.72,2.7,.14),(x+w*1.05,1.9,.2),(x+.2,2.2,.18),(x,1.5,.2),(x-.2,2.2,.18),(x-w*1.05,1.9,.2),(x-w*.72,2.7,.14),(x-w,3.4,.16)];T=[[P[0],P[k],P[k+1]] for k in range(1,10)];b.tri(T+[[t[0],t[2],t[1]] for t in T],None,None,F,c)
    far or [sculpt([(x,2.45,.72,.03),(x,2.2,.72,.1),(x,1.8,.72,.15),(x,1.5,.72,.04),(x,1.35,.72,.13)],'9aa4a0',BO,5) for x in np.linspace(-4,-1.6,6)]
    far or [b.cyl((x,-.2,z),(x,1.1,z),.55,.6,BO,WO,9) for x,z in ((4.9,1.6),(3.7,2.1))];col((0,2,0),(9,5,1.6))
def war_arms(): # what they came with, and would take away again
    for s in pm: beam((s*2.9,-.4,.9),(s*2.9,3.4,0),.26,.26,WO,BO);beam((s*2.9,-.4,-.9),(s*2.9,3.4,0),.26,.26,WO,BO)
    beam((-3.3,3.3,0),(3.3,3.3,0),.24,.24,WO,BO);col((0,1.6,0),(6.4,4,1.8))
    for i,x in enumerate(np.linspace(-2.4,2.4,N(7,4))):
        beam((x,-.1,1.1),(x,4.7+(i%3)*.5,-.2),.13,.13,WD_,BO)
        if far: continue
        y=4.5+(i%3)*.5
        if i%2: spike((x,y,-.2),(x,y+1.5,-.5),.22,IR,M,4)
        else: poly([(x,y-.9),(x+.95,y-.5),(x+.8,y+.5),(x,y+.1)],-.2,.12,IR,M);poly([(x,y+.1),(x-.95,y+.3),(x-.8,y-.7),(x,y-.9)],-.2,.12,IR,M)
    far or [(b.cyl((x,1.25,1.5),(x,1.25,1.72),1.05,1.05,M,c,12,True),b.cyl((x,1.25,1.72),(x,1.25,2.0),.34,.2,M,IR,8,True),[spike((x+.8*sin(a),1.25+.8*cos(a),1.7),(x+.95*sin(a),1.25+.95*cos(a),2.15),.1,BN,BR,4) for a in np.arange(6)*tau/6]) for x,c in ((-4.6,RD),(4.7,HD2))]
    far or [slab(x,-.2,z,1.5,1.3,1.5,WO,BO,True) for x,z in ((6.9,.2),(6.4,2.))];far or slab(6.7,1.1,.9,1.3,1.1,1.3,WO,BO)
if __name__=='__main__':
    make('war_hall',war_hall,9.,7.,20.,41,.76);make('war_gate',war_gate,5.,5.,13.,42);make('war_wall',war_wall,2.,4.,10.,43);make('war_tower',war_tower,2.,4.,10.,44);make('war_hut',war_hut,1.8,3.5,9.,45);make('war_long',war_long,3.,4.,10.,46);make('war_pit',war_pit,3.,5.,12.,47);make('war_rock',war_rock,6.,5.,14.,48);make('war_totem',war_totem,1.5,3.,8.,49)
    make('war_tent',war_tent,2.,3.5,9.,50);make('war_yurt',war_yurt,2.,3.5,9.,51);make('war_forge',war_forge,2.,3.5,9.,52);make('war_fire',war_fire,1.2,3.,7.,53);make('war_rack',war_rack,1.,3.,7.,54);make('war_arms',war_arms,1.,3.,7.,55)
