"""The Sunken Sun: a city of kings up to its knees in the sand. A stair pyramid with the sun kept in its crown, lions as long as a street, and market awnings where the processions went
(the first thought was Uldum, Zuldazar, Varlamore and Al Kharid).
blender -b --factory-startup --python realm_sun.py -- [sun_pyramid ...]"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'realmkit.py'),encoding='utf8').read())
SS,S2,S3,GO,TQ,RD,LA='d9b887','c9a06c','e6cba0','dfae4e','2f9a92','b5532f','2f5fa8';SUN='ffd27a'
def frieze(x,y,z,w,h,seed=0): # a painted band: blocks of turquoise, red and gold, and no two the same
    n=max(int(w/(h*.9)),3);q=random.Random(seed)
    for i in range(n): far or slab(x-w/2+(i+.5)*w/n,y,z,w/n*.78,h*q.choice((1.,.72,.5)),.35,q.choice((TQ,RD,GO,LA,S3)),G if i%5==0 else L)
def torch(x,y,z,k=1.): sculpt([(x,y,z,.5*k),(x,y+2.2*k,z,.4*k),(x,y+2.8*k,z,1.*k),(x,y+3.2*k,z,1.1*k)],GO,G,N(9,5));b.flame((x,y+3.3*k,z),1.5*k,2.6*k)
def sunface(x,y,z,R,rays=16,lit=.95): # the sun, with everything it does
    sculpt_d(x,y,z,R,1.6,GO);far or [beam((x+R*1.08*sin(a),y+R*1.08*cos(a),z),(x+R*(1.62 if i%2 else 1.34)*sin(a),y+R*(1.62 if i%2 else 1.34)*cos(a),z),R*.13,R*.10,GO,G) for i,a in enumerate(np.arange(rays)*tau/rays)];loop(x,y,z+1.,R*.78,R*.78,R*.1,.5,S3,L,N(28,12));disc(x,y,z+1.1,R*.66,SUN,lit)
def sculpt_d(x,y,z,R,d,c):
    n=N(28,12);P=[(x+R*sin(tau*i/n),y+R*cos(tau*i/n)) for i in range(n)];T=[[(x,y,z+d/2),(*P[(i+1)%n],z+d/2),(*P[i],z+d/2)] for i in range(n)]+[[(x,y,z-d/2),(*P[i],z-d/2),(*P[(i+1)%n],z-d/2)] for i in range(n)];T+=[t for i in range(n) for t in ([(*P[i],z+d/2),(*P[(i+1)%n],z+d/2),(*P[(i+1)%n],z-d/2)],[(*P[i],z+d/2),(*P[(i+1)%n],z-d/2),(*P[i],z-d/2)])];b.tri(T,None,None,G,c)
def disc(x,y,z,R,c,e): n=N(24,10);b.tri([[(x,y,z),(x+R*sin(tau*(i+1)/n),y+R*cos(tau*(i+1)/n),z),(x+R*sin(tau*i/n),y+R*cos(tau*i/n),z)] for i in range(n)],None,None,'paint',c,emit=e)
def sun_pyramid():
    T_=9;H=14.;W0=132.
    for k in range(T_):
        y=k*H;w=W0-k*12.4;c=[SS,S2][k%2];slab(0,y-(26 if k==0 else 0),0,2*w,H+(26 if k==0 else 0),2*w,c,S,False,.955);col((0,y+H/2-(13 if k==0 else 0),0),(1.91*w-3.2,H+(26 if k==0 else 0),1.91*w-3.2));slab(0,y+H-2.2,0,2*w*.962,2.3,2*w*.962,S3,L)
        if far: continue
        for a in range(4):
            with yaw(a*90):
                frieze(0,y+H*.48,w*.972,w*1.75,4.2,k*7+a)
                for s in pm:
                    slab(s*(w*.955-3),y+H,w*.955-3,5.4,6.5,5.4,S3,S,False,.8);sculpt([(s*(w*.955-3),y+H+6.5,w*.955-3,1.5),(s*(w*.955-3),y+H+7.6,w*.955-3,2.1),(s*(w*.955-3),y+H+10.5,w*.955-3,.05)],GO,G,8)
                if k%2==0: [slab(t*w*.55+u*9,y,w*.985,4,H-2.4,4.6,S2,S) for t in pm for u in (-1,0,1)]
    w1=W0-(T_-1)*12.4
    for k in range(T_): # the stair, and lions beside it
        y=k*H;z1=(W0-k*12.4)*.955
        with at((0,0,0)): steps(22,y,y+H,z1+10.34,z1-1.5,S3,L)
    for s in pm:
        for k in range(0,T_,2): far or torch(s*14.5,(k+1)*H,(W0-k*12.4)*.955-5,1.9)
    y=T_*H
    for i in range(4): a=pi/4+i*pi/2;x,z=17*sin(a)*1.25,17*cos(a)*1.25;slab(x,y,z,8,30,8,SS,S,True,.86);slab(x,y+30,z,8.4,2.4,8.4,GO,G)
    slab(0,y+32,0,54,6,54,S3,S,True,1.06);slab(0,y+38,0,59,2,59,GO,G);far or [[frieze(0,y+33.6,27.3,50,3.2,90+a)] for a in range(1)]
    for k in range(3): slab(0,y+40+k*7,0,44-k*12,7,44-k*12,[SS,S2,SS][k],S,True,.92);slab(0,y+46+k*7,0,42.5-k*12,1,42.5-k*12,GO,G)
    sculpt([(0,y+61,0,5),(0,y+64,0,7),(0,y+66,0,7)],GO,G,N(12,6))
    for i in range(6): a=tau*i/6;pipe([(6*sin(a),y+64,6*cos(a),1.3),(15*sin(a),y+74,15*cos(a),1.1),(15.5*sin(a),y+88,15.5*cos(a),.8),(9*sin(a),y+99,9*cos(a),.1)],GO,G,N(8,5))
    sculpt_e([(0,y+67,0,2),(0,y+72,0,8.4),(0,y+79,0,10.4),(0,y+86,0,8.4),(0,y+91,0,2)],SUN,'paint',N(18,8),.98)
    with at((0,0,0)): sunface(0,y+20,-.1+14,0.01) if False else None
    b.mark('beacon',(0,y+79,13));b.mark('beacon',(0,y+79,-13));b.mark('beacon',(0,y+12,16));b.mark('fire',(0,8,W0+4))
def lion(c=SS): # lying down, forty metres at the shoulder's length, and quite patient
    sculpt([(0,-4,-18,11,22),(0,3,-18,12,23),(0,10,-17,11.4,21),(0,16,-16,8.6,17),(0,19,-15,3,11)],c,BR,N(24,11),.95);sculpt([(0,0,3,10,9),(0,10,4,11,10),(0,20,5,9.6,9),(0,27,6,7,7)],c,BR,N(20,10))
    for s in pm:
        pipe([(s*8,6,2,5),(s*8.6,2.4,16,4.1),(s*8.6,1.8,32,3.7),(s*8.6,1.6,38,3.2)],c,BR,N(12,6));far or [sculpt([(s*8.6+t*2,0,39.4,1.4,2),(s*8.6+t*2,1.8,40,1.5,2.1),(s*8.6+t*2,3.2,39.4,1.1,1.6)],c,BR,8) for t in (-1,0,1)];sculpt([(s*10,-2,-27,6.4,11),(s*11,5,-27,6.8,11),(s*9.6,12,-26,5,8)],c,BR,N(16,8));pipe([(s*9.6,1.4,-18,3.4),(s*12.4,1.2,-8,3.0),(s*12.4,1.2,-3,2.4)],c,BR,N(10,5))
    pipe([(3,3,-40,2),(12,2.4,-43,1.7),(19,2.6,-36,1.5),(20,2.6,-26,1.5),(19,3,-21,2.4)],c,BR,N(10,5));col((0,8,-14),(22,24,46));col((0,14,5),(18,30,16));[col((s*8.6,2,26),(7,8,28)) for s in pm]
    # the head, in a king's cloth
    sculpt([(0,25,9,7.6,8),(0,31,10,9.2,9.4),(0,38,10,9.4,9.8),(0,44,9,7.6,8.2),(0,47,8,3.4,4)],c,BR,N(20,10),.95)
    sculpt([(0,24,3,13.5,6),(0,32,3,14.5,7.5),(0,41,5,13,9.5),(0,47.6,6.6,9.6,9.4),(0,50,7,3,4)],TQ,L,N(22,10),.9)
    if not far:
        for i in range(9): y=25+i*2.6;[beam((s*(13.4-abs(i-3)*.3),y,6),(s*9.,y+.3,13.5),.9,.9,GO,G) for s in pm]
        sculpt([(0,29.4,18.6,2.,1.4),(0,32,19,2.7,1.6),(0,33.4,18.6,2.,1.2)],c,BR,12);beam((0,33.6,19.4),(0,39.6,18.6),1.9,1.9,c,BR);[beam((s*1.2,40.,18.9),(s*6.,39.2,17.4),1.3,1.3,c,BR) for s in pm];[sculpt_e([(s*3.6,35.9,18.3,.3),(s*3.6,37.1,18.5,1.25),(s*3.6,38.2,18.2,.3)],SUN,'paint',8,.9) for s in pm];slab(0,30.6,20.2,3.6,.35,.5,'6d4c30',K);pipe([(0,28.6,18.6,1.5),(0,23,20,1.3),(0,19.6,19.6,.9)],TQ,L,9)
        sculpt([(0,46.4,17,1.2),(0,49,18.4,1.5),(0,52,18,1.),(0,53.4,16.6,.1)],GO,G,9)
def sun_lion():
    slab(0,-9,-2,34,9.4,100,S2,S,True);far or (frieze(0,-3.2,48.1,30,2.4,3),[[(slab(s*17.1,-3.2,z,.35,2.2,5,[TQ,RD,GO,LA][int(z)%4],L)) for z in range(-48,46,8)] for s in pm]);lion();b.mark('street',(0,20,26));[torch(s*14,.4,44,1.3) for s in pm];b.mark('fire',(0,6,46))
def sun_obelisk():
    slab(0,-9,0,17,12,17,S2,S,True);slab(0,3,0,14,2,14,S3,L);far or [frieze(0,-.4,8.6,15,2.4,1)];slab(0,5,0,8.4,54,8.4,SS,S,True,.70);sculpt([(0,59,0,4.4),(0,60,0,4.6),(0,69,0,.05)],GO,G,4,phase=pi/4)
    if not far:
        for a in range(4):
            with yaw(a*90): [slab((i%3-1)*1.7,10+i*2.1,4.16-.026*i*1.,[1.,.6,1.3][i%3],1.1,.22,[GO,TQ,RD][(i*5+a)%3],G if (i*5+a)%3==0 else L) for i in range(20)]
    b.mark('beacon',(0,66,0))
def sun_gate(): # two slopes of wall and a sun between
    for s in pm:
        slab(s*27,-9,0,30,49,17,SS,S,True,.84);slab(s*27,40,0,26.6,2.4,15.4,GO,G);slab(s*27,42.4,0,28,3,17,S3,L)
        if not far:
            with at((s*27,10,7.9),(-3.,0,0)): figure_(11);frieze(0,-8,.4,26,3.4,int(s)+5)
            [(rod((s*27+t*10,-3,10.5),(s*27+t*10,52,8.5),.7,'7a5236',BO,n=7),banner(s*27+t*10,50,9.3,4.,17,[TQ,RD][int(t>0)])) for t in pm]
        b.flame((s*13.6,8.,11),2.,3.6);torch(s*13.6,1.2,11,1.9)
    slab(0,25,0,26,9,12,SS,S,True);slab(0,34,0,27,2,13,GO,G);sunface(0,41.5,0,7);b.mark('beacon',(0,40,10));b.mark('fire',(0,10,6));far or frieze(0,27.6,6.2,24,3.6,9)
def figure_(k): # somebody in profile, cut shallow, walking towards the door
    with at((0,0,0),(0,0,0),k/10):
        for q in ((0,0,2.,1.,9),(1.9,0,1.5,1.,8.6)): slab(q[0],q[1],.2,q[2],q[4],.5,S3,L)
        slab(.8,8.4,.25,5,1.3,.6,GO,G);slab(.8,9.7,.25,4.4,7,.6,TQ,L);slab(.8,16.6,.25,6.4,1.5,.6,GO,G);sculpt([(1.,18,.2,1.6,.5),(1.3,20,.2,2.1,.6),(1.,22.4,.2,1.8,.5)],S3,L,10);slab(.2,21.6,.3,4,4.4,.6,LA,L);beam((3,16.4,.4),(7,12.8,.4),1.1,.5,S3,L);beam((7,2,.4),(7,24,.4),.5,.5,GO,G);sculpt_d(7,25.4,.4,1.6,.6,GO)
def sun_king(): # a king on his feet, sixty metres of him, and the sand at his shins
    from effigy import effigy
    with at((0,-2,0),(0,0,0),1.75): effigy(b,'crown',11,1 if not far else 0,'lightrock',SS,GO,TQ)
    col((0,24,0),(14,52,12));slab(0,-9,0,30,9,30,S2,S,True)
def sun_row(): # eight columns of a hall that had a hundred
    q=random.Random(4)
    for i in range(4):
        for s in pm:
            x=-18+i*12;h=[17,17,11,17,6,17,17,14][i*2+(s>0)];sculpt([(x,-6,s*7,2.6),(x,.8,s*7,2.6),(x,1.2,s*7,2.),(x,h*.5,s*7,2.15),(x,h,s*7,1.8)],[S2,S3,SS,SS,SS],S,N(14,7));col((x,h/2-2,s*7),(3.6,h+6,3.6))
            if h>=17: sculpt([(x,h,s*7,1.8),(x,h+2.4,s*7,3.3),(x,h+3,s*7,3.4)],TQ,L,N(14,7));slab(x,h+3,s*7,4.6,1.4,4.6,S3,L);far or [sculpt([(x,y,s*7,2.12),(x,y+.9,s*7,2.12)],[RD,GO,LA][j],L if j!=1 else G,14) for j,y in enumerate((4,8.4,12.6))]
            else: b.rock((x+2,h+.2,s*7),(3,1.4,3),S,SS,1)
    slab(0,21.4,7,40,2.6,5,SS,S,True);slab(-12,21.4,-7,14,2.6,5,SS,S,True);slab(0,24,7,41,1,5.6,GO,G);b.rock((8,-.2,-2),(8,3.4,3),S,SS,1);b.mark('street',(0,6,0))
def sun_house(k=0): # mud and lime, with a roof to sleep on
    W,D,F_=[(13,11,2),(10,10,3),(18,11,1)][k];c=['e2c8a0','d6a878','ead8b8'][k]
    for f in range(F_):
        w,d=W*(1-.16*f),D*(1-.14*f);slab(0,(-5 if f==0 else 4.4*f),0,w,4.4+(5 if f==0 else 0),d,c,PL,True,.95);slab(0,4.4*f+4.3,0,w*.99,.9,d*.99,vary(c,.9,.95),PL)
        if not far:
            [rod((x,4.4*f+3.7,-d/2-1),(x,4.4*f+3.7,d/2+1),.17,'6b4a30',BO,n=5) for x in np.linspace(-w*.4,w*.4,5)];[win(s*w*.28,4.4*f+1.7,d/2*.97,1.2,1.5,'6b4a30',BO,.5,AM,2) for s in pm if f or s>0];[slab(x*w*.47,4.4*f+5.2,z*d*.47,1.,1.2,1.,c,PL) for x in pm for z in pm]
    win(-W*.2,-.3,D/2*.98,2.,3.3,TQ if k%2 else RD,BO,.5,AM,1);b.mark('home',(-W*.2,2.,D/2+1.8))
    if not far:
        n=7;x0,x1=-W*.5,W*.34 # an awning, striped
        for i in range(n): u,v=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;cc=[S3,[RD,TQ,LA][k]][i%2];T=[[(u,4.1,D/2),(u,2.9,D/2+4.4),(v,2.9,D/2+4.4)],[(u,4.1,D/2),(v,2.9,D/2+4.4),(v,4.1,D/2)]];b.tri(T+[t[::-1] for t in T],None,None,F,cc)
        [rod((x,-2,D/2+4.3),(x,3.,D/2+4.3),.13,'6b4a30',BO,n=5) for x in (x0+.2,x1-.2)];[sculpt([(x0+1+i*1.3,-.3,D/2+2.4,.3),(x0+1+i*1.3,.4,D/2+2.4,.55),(x0+1+i*1.3,1.1,D/2+2.4,.26)],[RD,S2,TQ][i],PL,8) for i in range(3)];b.rock((W*.5,-.3,D*.4),(4,1.6,5),SA_,S3,1)
SA_='sand'
if __name__=='__main__':
    make('sun_pyramid',sun_pyramid,16.,9.,30.,81,.9);make('sun_lion',sun_lion,5.,5.,13.,82,.84);make('sun_obelisk',sun_obelisk,3.,5.,14.,83,.86);make('sun_gate',sun_gate,4.,5.,14.,84,.86);make('sun_king',sun_king,5.,5.,14.,85,.84);make('sun_row',sun_row,3.,4.,10.,86,.84)
    for k in range(3): make('sun_house_'+'abc'[k],lambda: sun_house(k),2.,4.,9.,87+k,.84)
