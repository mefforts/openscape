"""The Evening Bough: a tree four hundred metres high, violet to the last leaf, and the moon people who live about its roots and in its arms (the first thought was Teldrassil, Moonglade and Darkshore).
blender -b --factory-startup --python realm_elf.py -- [elf_tree elf_temple ...]"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'realmkit.py'),encoding='utf8').read())
from realmways import stair,trunk
BKC,BKD,LV=('75667d','4b4157',['8a63c9','6f59c2','a874cf','5a67bd','c08ad6']);MN,ML='cfd0dd','aeb2c8';GW_='9fe8ff';TI='4d5f93';WD='6a5568'
def strand(a0,r0,tw,R,c,n,top=300,lean=0.): # one of the trunks that have grown together
    P=[]
    for k in range(9): f=k/8;a=a0+tw*f;r=r0*(1-.55*f)+lean*f*f;P.append((r*sin(a),-26+(top+26)*f,r*cos(a),R*(1.45-.9*f+.9*max(0,.16-f)*3)))
    pipe(P,c,BK,n);return P
def elf_tree():
    S_=[strand(tau*i/5+.3,30 if i<4 else 0,2.3,[33,30,34,29,38][i],[BKC,BKD,'6b5f74','7d6c80','544a62'][i],N(18,7),[300,285,320,290,335][i]) for i in range(5)]
    if not far:
        for y0,y1 in ((-20,30),(30,62),(62,96),(96,140),(140,215)): # round, as the bark is
            r=trunk(y1)-4.2
            for i in range(14): b.M,M0=at_tf((r*.5*sin(tau*i/14),(y0+y1)/2,r*.5*cos(tau*i/14)),tau*i/14),b.M;b.colbox((0,0,0),(r,y1-y0,r*.46));b.M=M0
    for i in range(14): # roots as high as houses, and one gap for the door
        a=.42+i*(tau-.84)/13;L_=120+46*sin(i*2.3);h=52+14*sin(i*1.7);P=[(36*sin(a),h,36*cos(a),21),(62*sin(a+.06),h*.52,62*cos(a+.06),17),(92*sin(a+.02),14,92*cos(a+.02),12.5),(L_*sin(a-.10),4,L_*cos(a-.10),8.5),((L_+38)*sin(a-.05),-7,(L_+38)*cos(a-.05),4.5)];pipe(P,vary(BKC,.8,1.08) if not far else BKC,BK,N(12,6))
        if not far:
            for p,q in zip(P[:-1],P[1:]): m=(A(p[:3])+A(q[:3]))/2;r=(p[3]+q[3])*.62;col(m,(r,r,r))
    arms=[]
    for i in range(11): # boughs
        a=i*2.39996+.5;y=176+i*13.5;L_=128+36*sin(i*1.9)-i*3.2;r=17-i*.8;up=44+10*sin(i*2.7);P=[(18*sin(a-.35),y-34,18*cos(a-.35),r*1.25),(50*sin(a-.1),y-6,50*cos(a-.1),r),(L_*.64*sin(a+.08),y+up*.32,L_*.64*cos(a+.08),r*.74),(L_*sin(a+.02),y+up,L_*cos(a+.02),r*.42)];pipe(P,vary(BKC,.85,1.05) if not far else BKC,BK,N(11,5));arms.append((a,y,L_,up,P))
        if not far:
            for s in (-.42,.5): q=A(P[2][:3]);e=A([L_*.98*sin(a+s*.7),y+up*(1.25 if s>0 else .8),L_*.98*cos(a+s*.7)]);pipe([(*q,r*.5),(*((q+e)/2+A([0,6,0])),r*.38),(*e,r*.2)],BKC,BK,8)
    k=0
    for i,(a,y,L_,up,P) in enumerate(arms): # crowns
        for s,d,dy,rr in ((0,1.,10,52),(-.34,.86,2,40),(.38,.9,16,42),(.06,.58,24,38)):
            x,z=L_*d*sin(a+s),L_*d*cos(a+s);r=rr*(1.02-.022*i)*(.9+.2*sin(k*1.7));leaves((x,y+up+dy,z),r,r*.5,LV[k%5],130,r*.52,k*7+3,cols=[LV[k%5],LV[(k+1)%5],LV[k%5]]);k+=1
    for i in range(8): a=i*2.4;r=46*(i%3)/2;leaves((r*sin(a),330+22*(i%4)-r*.35,r*cos(a)),54-i*2,30,LV[(i+2)%5],150,27,900+i,cols=[LV[(i+2)%5],LV[i%5]])
    # the moon door
    with at((0,0,58)):
        lancet(0,24,0,17,25,6,9,MN,WH,N(9,4));[slab(s*17,-10,0,7.5,35,9.5,ML,WH,True) for s in pm];pane(0,0,-2,31,46,'7fb6ff',.34,.5)
        if not far:
            loop(0,46,4.9,8.5,8.5,1.5,1.2,'e6ecff','paint',30,e=.55);[slab(s*17,24+j*.0,0,9.,1.6,11,MN,WH) for s in pm for j in (0,)];[slab(s*17,2,0,9.,2.,11,MN,WH) for s in pm]
            steps(26,0,4,26,8,MN,WH)
    b.mark('cool',(0,18,76));b.mark('glow',(0,50,70))
    if far: return
    # sap that shines, in the folds of the bark
    for i in range(10):
        a=i*.63+.2;P=[((46-k*4.1)*sin(a+k*.19),16+k*26,(46-k*4.1)*cos(a+k*.19)) for k in range(8)]
        for p,q in zip(P[:-1],P[1:]): beam(p,q,1.1,1.1,GW_,'paint',e=.62)
    fit=lambda y: float(np.interp(y,[0,20,60,120,190],[78,72,62,54,48]))
    ST=stair()
    for k,(p,q) in enumerate(zip(ST[:-1],ST[1:])): # the stair
        m=(p+q)/2;d=q-p;L_=math.hypot(d[0],d[2]);t=atan2(d[0],d[2])
        with at((m[0],p[1]-.02,m[2]),(0,deg(t),0)):
            b.box((0,-.1,0),(6.6,.36,L_*1.16),BO,vary('8b7688',.84,1.1));b.colbox((0,-.35,0),(6.8,.9,L_*1.14))
            if k%4==0: [slab(x,0,0,.24,1.25,.24,WD,BO) for x in (-3.2,3.2)]
            if k%4==0 and k+4<len(ST): e=ST[k+4]-p;u=math.hypot(e[0],e[2]);[beam((x,1.2,0),(x+(e[0]*cos(t)-e[2]*sin(t))*1.,1.2+e[1],(e[0]*sin(t)+e[2]*cos(t))),.16,.2,WD,BO) for x in (-3.2,3.2)]
            if k%6==0: [beam((x,-.3,0),(x*.55,-9 if p[1]>52 else -4.5,0),.5,.5,WD,BO) for x in (-2.6,2.6)]
            if k%26==13: rod((-3.2,1.2,0),(-3.2,3.,0),.1,WD,BO,n=4);sculpt_e([(-3.2,2.9,0,.05),(-3.2,3.3,0,.36),(-3.2,3.75,0,.3),(-3.2,4.05,0,.05)],'ffe0a0','paint',6,.9);k%52==13 and b.mark('street',(-3.,3.4,0))
    for i in range(9): # lodges along the stair, and lanterns under the boughs
        y=58+i*15.5;a=.84+.62+(y-52)/136*tau*2.35;r=fit(y)+10.6
        with at((r*sin(a),y,r*cos(a)),(0,deg(a),0)): lodge_(5.2+.5*(i%3))
        if i%2==0: b.mark('glow',((r+7)*sin(a),y+4,(r+7)*cos(a)))
    for i,(a,y,L_,up,P) in enumerate(arms):
        for j in range(5):
            f=.45+.13*j;x,z=L_*f*sin(a+.05*(j-2)),L_*f*cos(a+.05*(j-2));yy=y+up*f-8-3*(j%3);h=14+5*sin(i+j*2);rod((x,yy,z),(x,yy-h,z),.22,WD,BO,n=4);sculpt_e([(x,yy-h-5,z,.1),(x,yy-h-3,z,1.9),(x,yy-h-1.2,z,1.5),(x,yy-h,z,.3)],'ffe0a0' if j%2 else GW_,'paint',7,.85)
    b.mark('beacon',(0,230,70));b.mark('beacon',(70,210,-40));b.mark('beacon',(-70,215,-30))
def lodge_(r): # a round house with a roof like a closed flower
    slab(0,-1.2,0,r*2.5,1.2,r*2.5,'8b7688',BO,True);drum(0,0,r*.95,0,r*.86,r*.9,'cbbfcf',PL,10)
    for i in range(5):
        with yaw(i*72): far or win(0,r*.25,r*.9,r*.34,r*.5,WD,BO,.5,AM,2);far or slab(r*.52,0,r*.74,.5,r*.95,.5,WD,BO)
    with at((0,r*.92,0)): skirt(8,r*.16,r*1.55,r*1.3,0,r*.42,TI,SH,0,.35,'3a3a58')
    sculpt([(0,r*2.1,0,r*.2),(0,r*2.5,0,r*.3),(0,r*3.,0,.05)],gold,G,N(8,5))
def moon(x,y,z,R,c,l=WH,e=0.,d=2.,open_=0.): # a crescent standing on its back, horns up and a little inward
    n=N(34,12);T=[];V=[]
    for i in range(n+1):
        f=i/n;a=pi+(f-.5)*2*(pi*.80-open_);w=R*.30*sin(pi*f)**.8+.02;o,i_=(x+R*sin(a),y+R*cos(a)),(x+(R-w)*sin(a),y+(R-w)*cos(a));dd=d*(.35+.65*sin(pi*f));V.append([(*o,z+dd/2),(*i_,z+dd/2),(*i_,z-dd/2),(*o,z-dd/2)])
    for u,v in zip(V[:-1],V[1:]):
        for j in range(4): T+=[[u[j-1],v[j],v[j-1]],[u[j-1],u[j],v[j]]]
    b.tri(T,None,None,l,c,emit=e)
def elf_arch(): # where a way begins
    for s in pm:
        sculpt([(s*9,-9,0,2.9),(s*9,1,0,2.3),(s*9,9,0,1.7),(s*9,15,0,2.)],MN,WH,N(10,6));col((s*9,4,0),(3.6,24,3.6));pipe([(s*9+1.6*sin(k*.9),-1+k*2.2,1.6*cos(k*.9)+.6,.62-.05*k) for k in range(8)],BKC,BK,N(7,4))
        if not far: slab(s*9,-.6,0,6.2,1.4,6.2,ML,WH);slab(s*9,14.6,0,4.8,.8,4.8,ML,WH);b.cyl((s*9,17.2,0),(s*9,18.8,0),.75,.55,'paint','ffe0a0',8,False,emit=.9)
    lancet(0,15,0,9.,9.5,2.2,2.4,MN,WH,N(9,4));moon(0,31,0,5.4,'e9efff','paint',.5,1.6)
    far or b.mark('street',(-9,18,2.5));far or b.mark('street',(9,18,2.5));b.mark('glow',(0,28,4))
def elf_well(): # a pool that has kept some of the moon
    for k,(r,y) in enumerate(((13.5,.5),(11.6,1.1),(9.8,1.7))): drum(0,-4,y,0,r,r-.3,[ML,MN,ML][k],WH,N(28,12),False)
    b.tri([[(0,1.95,0),(8.7*sin(tau*i/28),1.95,8.7*cos(tau*i/28)),(8.7*sin(tau*(i+1)/28),1.95,8.7*cos(tau*(i+1)/28))] for i in range(28)],None,None,'paint','6fb4ff',emit=.62)
    for i in range(N(24,8)):
        a=tau*i/N(24,8)
        with yaw(deg(a)): slab(0,1.6,9.3,2.6,1.,1.3,vary(MN,.9,1.05),WH,True)
    for i in range(4):
        a=tau*(i+.5)/4;P=[(r*sin(a),y,r*cos(a),w) for r,y,w in ((12.4,-2,1.5),(12.9,4,1.15),(11.6,9,.85),(8.2,12.4,.5),(5.8,12.,.2))];pipe(P,MN,WH,N(10,5));col((12.6*sin(a),4,12.6*cos(a)),(2.4,12,2.4))
        if not far: x,z=6.6*sin(a),6.6*cos(a);rod((x,12.1,z),(x,10.2,z),.05,WD,BO,n=3);sculpt_e([(x,8.5,z,.05),(x,9.3,z,.55),(x,10.2,z,.1)],GW_,'paint',6,.9)
    b.mark('glow',(0,4.4,0));b.mark('cool',(0,9,0))
def elf_temple(): # a ring of pillars and a moon for a roof
    for k,(r,y) in enumerate(((27,1.),(25,2.),(23,3.))): drum(0,-9,y,0,r,r-.2,[ML,MN,ML][k],WH,N(36,14),False);b.colbox((0,y-4,0),(r*1.44,8,r*1.44)) if not far else None
    with at((0,0,23)): steps(12,0,3,8,0,MN,WH)
    n=12
    for i in range(n):
        a=tau*(i+.5)/n;x,z=19.5*sin(a),19.5*cos(a);sculpt([(x,3,z,1.75),(x,4.2,z,1.2),(x,15,z,1.0),(x,17,z,1.9)],MN,WH,N(12,6));col((x,10,z),(2.2,16,2.2))
        if not far: slab(x,2.8,z,4.,.7,4.,ML,WH);pipe([((19.5+1.3*sin(k))*sin(a+.06*cos(k)),3+k*2,(19.5+1.3*sin(k))*cos(a+.06*cos(k)),.3) for k in range(7)],BKC,BK,5) if i%3==0 else None
    drum(0,17,20,0,22.3,22.8,MN,WH,N(36,14),False);drum(0,20,20.7,0,23.8,23.8,ML,WH,N(36,14),False)
    with at((0,20,0)): skirt(12,7.5,25.5,8.6,0,2.6,TI,SH,0,.5,'30375c',4,3)
    drum(0,27.5,33,0,7.4,7.,MN,WH,N(24,10),False)
    for i in range(6):
        with yaw(i*60+30): win(0,28.6,7.1,2.,3.6,ML,WH,.5,'a8d8ff',2)
    with at((0,32.6,0)): skirt(12,.5,9.6,8.5,0,1.5,TI,SH,0,.4,'30375c',3,3)
    moon(0,46.5,0,4.6,'e9efff','paint',.5,1.3);rod((0,40,0),(0,42.3,0),.4,gold,G)
    with at((0,3,0),(0,0,0),.55): elf_well()
    b.mark('glow',(0,12,0));b.mark('cool',(0,8,26))
def elf_lodge(): # a long hall, its roof like two leaves laid together
    slab(0,-4.8,0,14,5.8,24,'7e7690',BR,True);slab(0,1,0,12.6,7.,22,'cdc2d2',PL,True);
    for s in pm:
        for z in (-8.8,-3,3,8.8):
            slab(s*6.4,1,z,.9,7.4,.9,WD,BO)
            if z<8: win_side(s*6.35,2.6,z+2.9,s,1.8,3.2)
        with at((0,0,s*11.05),(0,0 if s>0 else 180,0)): win(0,1.2,0,3.2,5.4,WD,BO,.5,AM if s>0 else AM,3);far or [win(t*4.2,3.,0,1.3,2.8,WD,BO,.5,AM,2) for t in pm]
    shingled(9.4,13.6,7.2,9.6,TI,'slates',11,9,.55,WD,1.5)
    for s in pm: pipe([(0,16.4,s*12.6,.8),(0,17.6,s*15.4,.66),(0,20,s*17.,.44),(0,22.2,s*16.2,.2)],WD,BK,N(8,5));far or (rod((0,19.4,s*17.),(0,17.2,s*17.),.05,WD,BO,n=3),sculpt_e([(0,15.6,s*17.,.05),(0,16.3,s*17.,.5),(0,17.2,s*17.,.1)],'ffe0a0','paint',6,.9),b.mark('street',(0,15.4,s*17.)),b.mark('home',(0,4.,s*13.)))
def win_side(x,y,z,s,w,h):
    with at((x,y,z),(0,90*s,0)): win(0,0,0,w,h,WD,BO,.5,AM,2)
def elf_tower():
    drum(0,-9,24,0,5.4,3.6,MN,WH,N(16,8));
    for i in range(3): pipe([((5.6-.22*k+.5)*sin(i*2.1+k*.55),-3+k*3.4,(5.6-.22*k+.5)*cos(i*2.1+k*.55),1.2-.09*k) for k in range(10)],BKC,BK,N(9,5))
    for y in (6,14): far or [win_ring(y,5.0-.055*y,i*90+y*6) for i in range(4)]
    drum(0,23,24.6,0,6.6,6.9,ML,WH,N(16,8),True)
    for i in range(8): a=tau*i/8;slab(5.6*sin(a),24.6,5.6*cos(a),.7,6,.7,MN,WH)
    with at((0,30,0)): skirt(8,.4,9.4,9.2,0,2.6,TI,SH,0,.4,'30375c',3,4)
    sculpt_e([(0,25.4,0,.3),(0,26.6,0,1.9),(0,28,0,2.1),(0,29.6,0,.3)],'d8ecff','paint',N(14,8),.85);moon(0,42.6,0,2.9,'e9efff','paint',.5,.9);b.mark('beacon',(0,28,0))
def win_ring(y,r,a):
    with yaw(a): win(0,y,r,1.3,2.8,ML,WH,.5,AM,2)
def elf_lamp():
    pipe([(0,-1,0,.34),(.1,2.4,0,.24),(.7,4.4,0,.2),(1.9,5.1,0,.14),(2.7,4.6,0,.09)],BKC,BK,N(8,5));rod((2.7,4.6,0),(2.7,4.,0),.03,WD,BO,n=3);sculpt_e([(2.7,2.9,0,.04),(2.7,3.4,0,.36),(2.7,3.8,0,.3),(2.7,4.05,0,.06)],'ffe0a0','paint',N(8,5),.95);far or moon(2.7,4.35,0,.3,'e9efff',WH,0,.1);b.mark('street',(2.7,3.3,.4))
def elf_great(): # one of its children, sixty metres
    pipe([(0,-5,0,5.6),(.6,2,.3,3.9),(-.8,16,1,3.),(1.6,30,-.6,2.4),(.4,42,.4,1.4)],BKC,BK,N(14,6));pipe([(2,-4,1,3.6),(-2.6,8,2.2,2.3),(-2.2,20,-2,1.8),(2.6,34,1.5,1.)],BKD,BK,N(10,5));col((0,14,0),(6,40,6));[rootp(tau*i/7,3.4,9,17,1.7,i) for i in range(7)]
    for i in range(7):
        a=i*2.4;y=24+i*3.6;L_=17+4*sin(i*2);P=[(0,y-5,0,1.5),(L_*.5*sin(a),y,L_*.5*cos(a),1.1),(L_*sin(a),y+5,L_*cos(a),.5)];pipe(P,BKC,BK,N(8,4));leaves((L_*sin(a),y+7,L_*cos(a)),11.5,6.2,LV[i%5],95,6.,i+40,cols=[LV[i%5],LV[(i+1)%5]])
        if not far and i%2==0: x,z=L_*.8*sin(a),L_*.8*cos(a);rod((x,y+2,z),(x,y-3.4,z),.06,WD,BO,n=3);sculpt_e([(x,y-5.,z,.05),(x,y-4.3,z,.6),(x,y-3.4,z,.1)],GW_,'paint',6,.85)
    leaves((0,49,0),13,8.5,LV[2],120,6.6,60,cols=LV[:3]);b.mark('glow',(0,18,9))
if __name__=='__main__':
    make('elf_tree',elf_tree,34.,13.,40.,3,.74);make('elf_temple',elf_temple,4.,5.,12.,4);make('elf_arch',elf_arch,3.,4.,9.,5);make('elf_well',elf_well,2.4,3.5,8.,6);make('elf_lodge',elf_lodge,2.6,4.,10.,7);make('elf_tower',elf_tower,3.,5.,10.,8);make('elf_lamp',elf_lamp,.8,2.,4.,9);make('elf_great',elf_great,5.,6.,14.,10)
