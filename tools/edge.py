"""Where the city ends: the containment wall, its gates and sluice. And what Larkspur keeps on its green, in the wall's shadow."""
from kit import *
from city import glyph,sign,NE
CC='concrete';MT='brushed';T=['8a8c90','82848a','929498','7a7c84']
def ribs(b,x0,x1,step,h,zf,w=1.1,d=1.3): # raked fins on the outer face, wider at the foot
    for x in np.arange(x0,x1+.1,step): b.poly([(x+s*w/2,y,z) for s in(-1,1) for y,z in((-6,zf-.3),(-6,zf+d*2.1),(h*.72,zf+d*.55),(h*.80,zf-.9))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,1,2,3),(4,5,6,7)],CC,T[int(x)%4])
def core(b,x,w,H=24.):
    """battered slab, walkway, parapet. +z is outside"""
    with b.collide():
        b.poly([(x+s*w/2,y,z) for s in(-1,1) for y,z in((-6,-3.4),(-6,4.6),(H*.62,3.1),(H,2.3),(H,-2.6),(5,-3.4))],[(0,1,7,6),(1,2,8,7),(2,3,9,8),(3,4,10,9),(4,5,11,10),(5,0,6,11),(0,1,2,3,4,5),(6,7,8,9,10,11)],CC,T[0])
        b.box((x,H+.55,2.0),(w,1.5,.55),CC,T[2],.06);b.box((x,H+.15,-2.5),(w,.7,.35),CC,T[2],.05)
def bay():
    for nm,k in(('cw_a',0),('cw_b',1),('cw_c',2)):
        b=B(300+k);r=b.r;w=20.;core(b,0,w)
        with b.collide(): ribs(b,-7.5,7.5,5.,24,3.6)
        for y in(6.6,13.4): b.box((0,y,4.0-y*.085),(w,.22,.5),CC,'5c5e66') # pour lines
        b.box((0,18.9,2.75),(w,.9,.5),MT,'2c3038',.04);b.box((0,18.9,3.02),(w,.20,.06),'paint','ff5a34',emit=2.6)
        for x in(-5,0,5): b.box((x,23.2,2.55),(2.2,.8,.5),MT,'3a3e48',.05)
        if k==1: # intake: three fans behind louvres
            for x in(-5,0,5):
                b.box((x,10.2,3.7),(3.7,5.2,.7),MT,'3c4048',.06);[b.box((x,8.2+i*.62,4.08),(3.2,.10,.34),MT,'6a6e78') for i in range(7)]
                for q in(-.9,.9): b.cyl((x+q,7.6,4.0),(x+q,-5,5.0),.26,.30,MT,'8a6248',7)
        if k==2: # the city's own script, a storey high
            for i in range(3): glyph(b,(-5+i*5,12.6,4.05),0,2.0,'d8d4cc',900+i,0.);b.box((-5+i*5,9.6,3.9),(3.2,.3,.2),'paint','c84a30')
            b.box((0,16.4,3.5),(14,.5,.4),MT,'3a3e48',.05);[b.box((x,16.1,4.1),(.5,.16,.8),'paint','ffe0b0',emit=3.) for x in(-5,0,5)]
        # city side: service gantry, conduits, light, a screen or a mural of signs
        b.box((0,8.4,-4.5),(w,.18,2.2),MT,'4a505c',.02);[b.box((x,7.6,-4.2),(.14,1.6,1.6),MT,'4a505c') for x in(-9,-3,3,9)];[b.cyl((-10,y,-5.5),(10,y,-5.5),.035,.035,MT,'9098a8',4) for y in(9.0,9.5)];[b.cyl((x,8.4,-5.5),(x,9.5,-5.5),.04,.04,MT,'9098a8',4) for x in(-10,-5,0,5,10)]
        for y,rr,c in((5.4,.32,'8a6248'),(6.2,.20,'6a7078'),(6.7,.14,'6a7078')): b.cyl((-10,y,-3.8),(10,y,-3.8),rr,rr,MT,c,7)
        b.box((0,7.9,-3.6),(w,.10,.12),'paint',['30d8ff','ff3a8c','ffb030'][k],emit=2.6)
        if k==0: [sign(b,(x,13.6-abs(x)*.12,-3.5),180,3,1.0,NE[(i*2+1)%6],410+i,vert=True) for i,x in enumerate((-6,1.5,6.5))]
        if k==1: b.box((0,14.4,-3.2),(14,7.4,.5),MT,'20242e',.08);b.box((0,14.4,-3.5),(13.2,6.6,.08),'glassdark','2a3a5a',emit=.12);[glyph(b,(4.4-i*4.4,14.4,-3.62),180,1.9,['30d8ff','ff3a8c','ffb030'][i],420+i,1.8) for i in range(3)]
        if k==2:
            for i in range(9): x=-9+i*2.25;h_=2.+3.4*r.random();b.box((x,h_/2,-4.6),(2.1,h_,2.2),['metal' if 0 else MT,'planks',CC][i%3],['7a5a48','8a8478','5a6a78'][r.integers(3)],.04);b.box((x+.3*r.normal(),h_*.55,-5.74),(.8,.7,.05),'paint',['ffd090','80e0ff'][i%2],emit=1.4*(r.random()>.35)+.05);b.box((x,h_+.05,-4.9),(2.5,.08,3.0),MT,['8a5038','6a7078'][r.integers(2)])
        b.save(nm,3.,12,split=7.)
def corner():
    b=B(310);H=36.
    with b.collide():
        b.loft([((0,-6,0),13.6,13.6),((0,16,0),12.4,12.4),((0,H,0),11.2,11.2)],CC,'8a8c92',4,smooth=False,phase=np.pi/4,sq=1.) if 0 else b.box((0,15,0),(20,42,20),CC,'84868c',.5,taper=.90)
        for sx in(-1,1):
            for sz in(-1,1): b.box((sx*8.6,16.5,sz*8.6),(5.2,45,5.2),CC,'92949a',.4,taper=.84)
        b.box((0,H+.8,0),(21.5,1.8,21.5),CC,'9a9ca2',.25)
    for a in range(4):
        with b.at(r=(0,a*90,0)):
            b.box((0,26.5,9.35),(7.4,3.0,.5),MT,'2a2e38',.1);b.box((0,26.5,9.62),(6.6,2.2,.06),'paint','ffcf90',emit=1.0);[b.box((x,26.5,9.70),(.18,2.4,.1),MT,'2a2e38') for x in(-2,0,2)]
            b.box((0,H-1.4,10.0),(16,.25,.2),'paint','ff5a34',emit=2.8);[b.box((x,14,9.8),(.7,22,.7),CC,'7a7c84',.08) for x in(-4.4,4.4)];b.box((0,20.4,9.8),(8,.4,1.6),CC,'9a9ca2',.08)
    b.lathe([(4.6,0),(4.2,3.2),(3.0,4.0),(.6,4.6),(.35,9.5),(.12,16)],MT,'5a606c',10,(0,H+1.7,0));b.lathe([(4.7,1.0),(4.7,1.5)],'paint','ffcf90',10,(0,H+1.7,0),emit=1.6);b.rock((0,H+18,0),(.45,.45,.45),'paint','ff3020',1,0,2,0,emit=5.)
    b.box((5.5,H+3.2,-5.5),(3.6,3.,3.6),MT,'6a707c',.1);b.lathe([(1.7,0),(1.6,.5),(.2,.9)],MT,'c8ccd4',12,(-5.5,H+2.4,5.5));b.save('cw_tower',4.,12,split=9.)
def gate():
    """forty metres of wall with a street through it: pylons, lintel, blast doors hauled up into their slot"""
    b=B(320);H=30.;ow=9.;oh=12.5
    with b.collide():
        for s in(-1,1):
            b.poly([(s*x,y,z) for x in(ow,20.2) for y,z in((-6,-6),(-6,7.6),(H*.7,5.4),(H,4.2),(H,-4.4))],[(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(0,1,2,3,4),(5,6,7,8,9)],CC,T[1]);b.box((s*14.6,14,6.0),(3.2,40,3.4),CC,T[2],.25,taper=.82);b.box((s*(ow+.35),oh/2-1,0),(.8,oh+4,9.5),MT,'3c404a',.08)
            b.box((s*11.4,1.1,8.6),(1.6,2.2,3.0),CC,'9a9ca2',.12) # bollard block
        b.box((0,(H+oh)/2,-.2),(ow*2+1,H-oh,9.4),CC,T[3],.2);b.box((0,H+.6,2.8),(40,1.6,.7),CC,T[2],.08);b.box((0,.02,0),(ow*2,.36,13),'asphalt','8a8a90')
    for z in(-1.6,1.6): # doors: the lowest teeth hang below the lintel
        for i in range(9): b.box((-8+i*2,oh-.9-.35*(i%2),z),(1.94,3.0,.5),MT,'5a4a3c' if i%2 else 'c8902c',.05)
    for f,c,sd in((1,'ff5a34',930),(-1,'30d8ff',940)):
        with b.at(r=(0,0 if f>0 else 180,0)):
            z=5.1 if f>0 else 5.0;b.box((0,oh+5.4,z-.3),(17.4,5.4,.6),MT,'20242e',.1);[glyph(b,(-6+i*4,oh+5.4,z+.1),0,1.75,c,sd+i,2.4) for i in range(4)];b.box((0,oh+2.2,z+.1),(17.6,.18,.2),'paint',c,emit=2.8);b.box((0,oh+8.6,z+.1),(17.6,.18,.2),'paint',c,emit=2.8)
            for s in(-1,1):
                b.box((s*9.35,oh/2,z+.4 if f>0 else 4.95),(.24,oh-1,.2),'paint',c,emit=2.6);b.lathe([(.5,0),(.75,.5),(.7,.6)],MT,'404650',9,(s*14.6,H+4.6 if f>0 else H+1,3 if f>0 else 0));b.rock((s*14.6,H+5.6 if f>0 else H+2,3 if f>0 else 0),(.55,.55,.55),'paint','ff3020',1,0,2,0,emit=4.)
    [b.box((s*6,oh-1.1,q),(2.6,.12,.5),'paint','ffe8c8',emit=3.4) for s in(-1,1) for q in(-3.6,3.6)];b.mark('street',(0,oh-2,-3.6));b.mark('street',(0,oh-2,3.6));b.save('cw_gate',3.,14,split=9.)
def sluice():
    """the canal's way out: five toothed gates on a bridge of machinery"""
    b=B(330);H=27.;ow=19.
    with b.collide():
        for s in(-1,1): b.box((s*25,8,0),(12,42,11),CC,T[1],.3,taper=.92);b.box((s*25,H+3.4,0),(9,6,8),CC,T[2],.25)
        b.box((0,H-4.6,0),(40,8.4,7.6),CC,T[0],.2);b.box((0,H+.4,3.4),(40,1.6,.6),CC,T[2],.08)
    for i in range(5):
        x=-15.2+i*7.6;y=9.6+[0,1.8,.6,2.6,0][i]
        for s in(-1,1): b.box((x+s*3.7,8,0),(.7,28,2.0),MT,'3c404a',.06)
        b.box((x,y+3,0),(6.7,9.,.7),MT,'7a5a44',.05);[b.box((x,y-.6+q*2.2,.45),(6.7,.35,.4),MT,'5a4436') for q in range(4)];[b.box((x-2.8+q*1.4,y-1.9,0),(.7,1.1,.6),MT,'5a4436',.03) for q in range(5)];b.cyl((x,y+7.5,0),(x,H,0),.12,.12,MT,'9098a4',5)
        b.lathe([(1.2,-.4),(1.2,.4)],MT,'8a8e98',12,(x,H+1.6,0));
    for f in(-1,1): b.box((0,H-7.4,f*3.95),(38,.24,.16),'paint','30d8ff',emit=2.6);[b.box((s*25,20,f*5.5),(5,1.6,.2),'paint','ffcf90',emit=1.2) for s in(-1,1)]
    b.save('cw_sluice',3.,12,split=10.)
# ---- the green
WH='planks'
def duckpond():
    """a spring-fed pond on the green: stone lip half swallowed by turf, reeds, a landing stage and a rowing boat nobody uses"""
    b=B(812);r=b.r;n=28;R=lambda a:8.2+1.1*np.sin(a*2+.6)+.6*np.sin(a*3+2.)
    A=np.arange(n)*2*np.pi/n;P=lambda k,q,y:(np.cos(A[k%n])*R(A[k%n])*q,y,np.sin(A[k%n])*R(A[k%n])*q)
    b.mark('pond',(0,.14,0))
    V=[];F=[] # the bank
    for q,y in((.97,.10),(1.04,.34),(1.12,.36),(1.26,-.10)): V+=[P(k,q,y) for k in range(n)]
    for j in range(3): F+=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n)]
    b.poly(V,F,'mossrock','8f9478')
    with b.collide():
        for k in range(46):
            a=k*2*np.pi/46+r.normal()*.04
            if abs(a-1.2)<.16: continue
            q=R(a)*(1.03+r.random()*.05);b.rock((np.cos(a)*q,.26+.08*r.random(),np.sin(a)*q),(.55+.3*r.random(),.26+.18*r.random(),.42+.2*r.random()),'mossrock' if k%3 else 'cliff',hexc('a8a894')*(.8+.35*r.random()),1,.25,k,1)
        with b.at((np.cos(1.2)*8.4,0,np.sin(1.2)*8.4),(0,90-np.degrees(1.2),0)): # landing stage, running out over the water
            for i in range(11): b.box((r.normal()*.03,.52+r.normal()*.01,1.6-i*.42),(1.5,.07,.36),'planks',hexc('8a7a66')*(.8+.35*r.random()),.02)
            for s_ in(-1,1): b.box((s_*.62,.44,-.45),(.12,.10,4.6),'planks','6a5846');[b.cyl((s_*.7,-.1,z),(s_*.7,.98,z),.085,.075,'bark','8a7a68',7) for z in(1.2,-.9,-2.6)]
    with b.at((np.cos(1.2)*3.6+1.9,.10,np.sin(1.2)*3.6-.3),(0,24,3)): # rowing boat
        S=[(-1.7,.10,.42),(-1.3,.42,.30),(-.5,.62,.24),(.5,.64,.24),(1.2,.48,.28),(1.85,.06,.46)];V=[];F=[]
        for z,w,y in S: V+=[(-w,y+.18,z),(-w*.72,y-.12,z),(0,y-.24,z),(w*.72,y-.12,z),(w,y+.18,z)]
        for i in range(5): F+=[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for j in range(4)];F+=[((i+1)*5+j,(i+1)*5+j+1,i*5+j+1,i*5+j) for j in range(4)]
        b.poly(V,F,'planks','5c7a78');[b.box((0,.36,z),(1.05,.05,.24),'planks','a08a6a',.01) for z in(-.8,.2,1.0)];b.cyl((-.9,.44,-.6),(.5,.50,1.5),.03,.03,'planks','b09a78',5)
    for k in range(120): # reeds in drifts, never evenly
        a=[2.4,3.3,5.3][k%3]+r.normal()*.22;q=R(a)*(.82+.16*r.random());p=np.array([np.cos(a)*q,.0,np.sin(a)*q]);h=1.1+1.0*r.random();o=p+[r.normal()*.22,h,r.normal()*.22]
        if k%4: t=r.random()*3.14;w_=.022;m=(p+o)/2+[0,h*.12,0];s_=np.array([np.cos(t),0,np.sin(t)])*w_;b.poly([p-s_,p+s_,m-s_*1.2,m+s_*1.2,o+(o-p)*.0+[r.normal()*.12,-.1,r.normal()*.12]],[(0,1,3,2),(2,3,4),(2,3,1,0),(4,3,2)],'junglebark',hexc('8a9450')*(.65+.5*r.random()))
        else: b.cyl(p,o,.013,.008,'junglebark','9a9a5c',3,cap=False);b.cyl(o-[0,.06,0],o+[0,.18,0],.036,.032,'fur','5a4030',6)
    for k in range(26):
        a=[3.0,4.2,.2][k%3]+r.normal()*.3;q=R(a)*(.35+.42*r.random());s_=.20+.16*r.random();c=(np.cos(a)*q,.15+.004*(k%5),np.sin(a)*q);n_=9;o=r.random()*6.28
        b.poly([c]+[(c[0]+np.cos(o+i*5.9/n_)*s_,c[1],c[2]+np.sin(o+i*5.9/n_)*s_) for i in range(n_+1)],[(0,2+i,1+i) for i in range(n_)],'junglebark',hexc('5a7a48')*(.8+.4*r.random()));k%5==0 and b.rock((c[0],c[1]+.06,c[2]),(.11,.08,.11),'paint','e8d8dc',1,.2,k,0)
    b.save('duckpond',2.,12)
def ringfall():
    """a rib of the great ring, driven into the village green like a thrown spear: ivory plate, gilt collars, a seam that is still warm"""
    b=B(813);r=b.r;RA=17.;arc=lambda t,o=0.,z=0.:np.array([-7+(RA+o)*np.sin(t)*.0+ (RA+o)*(1-np.cos(t))*1.0,(RA+o)*np.sin(t)*.92-2.0,z])
    T=np.linspace(.0,.98,15);prof=[(-1.0,-1.7),(-1.0,1.7),(-.1,2.2),(1.0,1.5),(1.0,-1.5),(-.1,-2.2)] # (outward, across)
    def sweep(ts,pf,layer,tint,jag=0.,emit=0.):
        V=[];F=[];m=len(pf)
        for i,t in enumerate(ts):
            for j,(o,z) in enumerate(pf): V.append(arc(t+(jag*(r.random()-.3) if i==len(ts)-1 else 0),o*(1-.12*t),z*(1-.12*t)))
        for i in range(len(ts)-1): # one convex piece at a time, so every face knows which way is out
            S=V[i*m:(i+2)*m];F=[(j,(j+1)%m,m+(j+1)%m,m+j) for j in range(m)]
            if i==len(ts)-2: F.append(tuple(m+j for j in range(m)))
            b.poly(S,F,layer,tint,emit=emit)
    with b.collide():
        sweep(T,prof,'ring','d8ceb8',.16)
        for c in(.20,.46,.74): sweep([c-.028,c+.028],[(o*1.16,z*1.12) for o,z in prof],'gold','b8965c')
        for k in range(15): # shattered plate where it struck
            a=r.random()*6.28;q=2.6+3.6*r.random();b.rock((-7+np.cos(a)*q,.1,np.sin(a)*q),(.5+.8*r.random()**2*1.6,.3+.5*r.random(),.45+.6*r.random()),'ring' if k%3 else 'mossrock',hexc('c8bfa8')*(.75+.3*r.random()),1,.35,k,2)
    for z in(-.95,.95): sweep(np.linspace(.06,.93,12),[(-1.06,z-.07),(-1.06,z+.07),(-.98,z+.07),(-.98,z-.07)],'paint','ff9a3a',emit=1.5)
    for c in(.33,.60): sweep([c-.06,c+.06],[(1.02,-.7),(1.02,.7),(1.10,.6),(1.10,-.6)],'glassdark','3a5a60')
    V=[(-7+0*k,0,0) for k in range(1)] # churned lip of earth, long since grassed over
    n=18;W=[];F=[]
    for q,y in((1.9,.55),(3.0,.62),(5.4,-.12)): W+=[(-7+np.cos(k*2*np.pi/n)*q*(1+.12*np.sin(k*1.7)),y*(1+.25*np.sin(k*2.3)) if y>0 else y,np.sin(k*2*np.pi/n)*q*1.15*(1+.12*np.cos(k*2.1))) for k in range(n)]
    for j in range(2): F+=[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for k in range(n)]
    b.poly(W,F,'grass','a8b078')
    for k in range(34): a=r.random()*6.28;q=2.4+3.2*r.random();t=r.random()*6.28;b.card((-7+np.cos(a)*q,.35*max(0,1-(q-2.4)/3)+.0,np.sin(a)*q*1.1),(np.cos(t)*.2,1,np.sin(t)*.2),(-np.sin(t),0,np.cos(t)),.5,.45+.4*r.random(),'flower' if k%3 else 'fern',hexc(['7a8a4a','e8dcc0','d8a8b0'][k%3]),(0,1,0),1.,.3)
    for k in range(16): t=.08+.5*r.random();s_=1 if k%2 else -1;p=arc(t,-.2,s_*2.2);b.card(p,(r.normal()*.2,-1,s_*.12),(1,0,0),.8,1.0+1.5*r.random(),'vine',hexc('5a6a3c')*(.8+.4*r.random()),(0,.4,s_),.9,.3,.0,3)
    b.save('ringfall',2.4,12)
def green():
    b=B(340);n=8;P=[(np.cos(a)*3.6,np.sin(a)*3.6) for a in np.arange(n)*np.pi/4+np.pi/8]
    with b.collide(): b.loft([((0,-.6,0),4.5,4.5),((0,.75,0),4.4,4.4)],'castle','c8c0b0',8,smooth=False,phase=np.pi/8);b.loft([((0,.75,0),4.55,4.55),((0,.9,0),4.55,4.55)],WH,'b8926a',8,smooth=False,phase=np.pi/8);[b.box((0,.15+.25*i-.12,5.3-.4*i),(1.9,.26,.45),'castle','c8c0b0',.03) for i in range(3)];[b.cyl((x,.9,z),(x,3.9,z),.10,.08,WH,'f0ece0',8) for x,z in P]
    b.loft([((0,3.85,0),4.7,4.7),((0,4.05,0),4.8,4.8),((0,5.2,0),2.6,2.6),((0,6.3,0),.5,.5),((0,6.5,0),.3,.3)],'rooftile','a86a50',8,smooth=False,phase=np.pi/8);b.loft([((0,6.5,0),.5,.5),((0,7.2,0),.42,.42),((0,7.9,0),.05,.05)],'slate','8a9088',8,smooth=False);b.cyl((0,7.8,0),(0,9.,0),.03,.02,MT,'c8a050',5)
    for i in range(n):
        p,q=P[i],P[(i+1)%n]
        if i==1: continue
        for y in(1.25,1.85): b.cyl((p[0],y,p[1]),(q[0],y,q[1]),.045,.045,WH,'f0ece0',5)
        for k in range(1,9): u=k/9;x,z=p[0]+(q[0]-p[0])*u,p[1]+(q[1]-p[1])*u;b.box((x,1.55,z),(.05,.6,.05),WH,'f0ece0')
        for k,e in((.16,p),(.84,q)): b.box((p[0]+(q[0]-p[0])*k,3.55,p[1]+(q[1]-p[1])*k),(.5,.28,.5),WH,'f0ece0',.05)
        b.rock(((p[0]+q[0])/2,3.6,(p[1]+q[1])/2),(.11,.14,.11),'paint',['ffd890','ffb0a0','a8e0ff'][i%3],1,0,2,0,emit=2.4)
    b.mark('street',(0,3.4,0));b.save('bandstand',2.,12)
    b=B(341) # water tower: the thing you see over every roof
    with b.collide():
        [b.cyl((sx*3.6,-1,sz*3.6),(sx*2.5,17,sz*2.5),.24,.2,MT,'5a6a68',8) for sx in(-1,1) for sz in(-1,1)];b.lathe([(.5,-1),(.42,17)],MT,'5a6a68',8);b.lathe([(.3,15.6),(3.4,17),(4.3,18.4),(4.3,23.6),(4.5,23.8),(2.4,25.6),(.35,26.4),(.3,27.2),(.02,27.6)],WH,'c8b8a0',18)
    for y,t_ in((5,.83),(11,.55)):
        w=3.6-1.1*(y+1)/18
        for a in range(4):
            with b.at(r=(0,a*90,0)): b.cyl((-w,y,w),(w,y,w),.09,.09,MT,'5a6a68',5);y2=y+6;w2=3.6-1.1*(y2+1)/18;b.cyl((-w,y,w),(w2,y2,w2),.035,.035,MT,'5a6a68',4);b.cyl((w,y,w),(-w2,y2,w2),.035,.035,MT,'5a6a68',4)
    b.lathe([(4.36,19.2),(4.36,19.5)],MT,'6a5a4c',18);b.lathe([(4.36,22.6),(4.36,22.9)],MT,'6a5a4c',18);b.lathe([(4.9,17.9),(4.9,18.05),(4.2,18.1)],MT,'5a6a68',18);[b.cyl((np.cos(a)*4.85,18,np.sin(a)*4.85),(np.cos(a)*4.85,19.1,np.sin(a)*4.85),.03,.03,MT,'5a6a68',4) for a in np.arange(18)*np.pi/9];b.lathe([(4.86,19.08),(4.9,19.12),(4.86,19.16)],MT,'5a6a68',18)
    for i in range(5):
        a=np.radians(-34+17*i);glyph(b,(np.sin(a)*4.42,21.1,np.cos(a)*4.42),np.degrees(a),.72,'8a3a30',960+i,0.);glyph(b,(-np.sin(a)*4.42,21.1,-np.cos(a)*4.42),180+np.degrees(a),.72,'8a3a30',960+i,0.)
    b.rock((0,27.9,0),(.22,.22,.22),'paint','ff3020',1,0,2,0,emit=4.);b.save('watertower',2.5,12)
    b=B(342) # climbing frame, slide, roundabout, see-saw
    with b.collide(): b.box((0,1.5,0),(1.8,.14,1.8),WH,'b8926a',.02);[b.box((sx*.85,1.6,sz*.85),(.14,3.2,.14),WH,'8a6a4c',.02) for sx in(-1,1) for sz in(-1,1)]
    with b.at((0,3.3,0)): b.poly([(-1.1,0,-1.1),(1.1,0,-1.1),(1.1,0,1.1),(-1.1,0,1.1),(0,1.1,0)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],WH,'a84a38')
    b.poly([(x,y,z) for x in(-.35,.35) for y,z in((1.55,.9),(.35,3.4),(.22,4.0),(.16,4.0),(.28,3.35),(1.45,.9))],[(0,1,7,6),(1,2,8,7),(2,3,9,8),(3,4,10,9),(4,5,11,10)],MT,'d0d4d8');[b.cyl((s*.38,1.75,.9),(s*.38,.5,3.5),.05,.05,'paint','c84a34',5) for s in(-1,1)];[b.box((-1.15,.3+.32*i,0),(.10,.07,1.2),WH,'8a6a4c') for i in range(5)]
    b.lathe([(1.4,.28),(1.4,.36),(.1,.40)],'paint','4a7a8a',14,(5,0,-.5));[b.cyl((5+np.cos(a)*1.2,.35,-.5+np.sin(a)*1.2),(5+np.cos(a)*.25,1.1,-.5+np.sin(a)*.25),.035,.035,MT,'d8c060',4) for a in np.arange(6)*np.pi/3]
    b.cyl((-4.5,.0,1),(-4.5,.6,1),.12,.10,MT,'5a6a68',6)
    with b.at((-4.5,.62,1),(0,20,9)): b.box((0,0,0),(3.6,.08,.3),WH,'c8a050',.02);[b.cyl((s*1.5,.05,-.12),(s*1.5,.4,.12),.025,.025,'paint','c84a34',4) for s in(-1,1)]
    b.save('playset',1.5,12)
    b=B(343) # allotment: three beds, bean canes, a scarecrow
    for i in range(3):
        x=-3+3*i
        with b.collide(): b.box((x,.18,0),(2.2,.44,6),WH,'8a6a4c',.02)
        b.box((x,.41,0),(2.0,.04,5.8),'dirt','6a5040')
        for k in range(10): z=-2.6+k*.58;b.card((x+.5*(k%2*2-1)*.8,.62,z),(0,1,0),(1,0,.3*(k%3-1)),.75,.6,'broad' if i!=1 else 'fern',['5a7a34','486a34','7a8a3c'][i],(0,1,0),.9,.2,0,2)
        if i==2:
            for k in range(5): z=-2.2+k*1.1;b.cyl((x-.6,.4,z),(x,2.4,z),.025,.025,WH,'a88a5c',4);b.cyl((x+.6,.4,z),(x,2.4,z),.025,.025,WH,'a88a5c',4);b.card((x,1.4,z),(0,1,0),(1,0,.4),1.2,1.8,'broad','4a6a2c',(0,.4,1),.9,.2,0,2)
    b.box((-1.5,1.2,3.6),(.09,2.4,.09),WH,'8a6a4c');b.box((-1.5,1.7,3.6),(1.7,.08,.08),WH,'8a6a4c');b.box((-1.5,1.35,3.6),(.7,.9,.3),'fabric','6a5a7a',.1);[b.box((-1.5+s*.62,1.68,3.6),(.6,.24,.24),'fabric','6a5a7a',.06) for s in(-1,1)];b.rock((-1.5,2.15,3.6),(.2,.24,.2),'fabric','d0b880',2,0,3,0);b.lathe([(.42,0),(.4,.03),(.2,.06),(.16,.26),(.02,.3)],'leather','6a5030',9,(-1.5,2.32,3.6));b.save('allotment',1.5,12)
    b=B(344)
    with b.collide(): b.box((0,1.05,0),(2.4,2.1,3.),WH,'7a8a7a',.02)
    for s in(-1,1):
        with b.at((s*.62,2.42,0),(0,0,-s*32)): b.box((0,0,0),(1.6,.09,3.3),'rooftile','6a5c50',.01)
    b.poly([(-1.2,2.1,1.5),(1.2,2.1,1.5),(0,2.84,1.5),(-1.2,2.1,-1.5),(1.2,2.1,-1.5),(0,2.84,-1.5)],[(0,1,2),(3,4,5)],WH,'7a8a7a');b.box((0,1.0,1.52),(1.0,1.9,.06),WH,'e8e0d0',.02);b.box((.34,1.,1.57),(.06,.14,.05),MT,'404040');b.box((-1.5,.35,.6),(.5,.7,.6),'paint','3a5a4a',.05);b.save('shed',1.5,10)
    b=B(345);[b.cyl((x,0,0),(x,2.1,0),.05,.05,MT,'8a9098',6) or b.box((x,2.1,0),(.06,.06,1.3),MT,'8a9098') for x in(-2.4,2.4)];[b.cyl((-2.4,2.12,z),(2.4,2.12,z),.008,.008,'fabric','e8e8e8',3) for z in(-.5,.5)]
    for i,(x,z,w,h,c) in enumerate(((-1.5,-.5,1.3,1.2,'d8d4c8'),(.2,-.5,.6,.8,'8a4a40'),(1.2,-.5,.6,.8,'4a6a7a'),(-1.2,.5,.5,1.0,'5a6a4a'),(.6,.5,1.7,1.3,'c8b890'))): b.box((x,2.1-h/2,z),(w,h,.025),'fabric',c)
    b.save('washline',0,ground=False)
    b=B(346)
    with b.collide(): b.box((0,.76,0),(1.9,.07,.85),WH,'a88a64',.02);[b.box((0,.45,s*.75),(1.9,.06,.28),WH,'a88a64',.02) for s in(-1,1)]
    [b.cyl((sx*.7,0,s*.75),(sx*.7,.74,-s*.2),.045,.045,WH,'8a6a4c',4) for sx in(-1,1) for s in(-1,1)];b.save('picnic',1.,10)
    b=B(347);r=b.r # gravel-set stepping path, 3 m a piece
    for i in range(7): a=r.random()*3;b.box((-.75+(i%2)*.8+.1*r.normal(),.03,-1.35+i*.45),(.72+.2*r.random(),.10,.42),'castle',['b8b0a0','a8a094','c4bcac'][i%3],.04)
    b.save('stepping',0)
def lanecorner():
    """street corner: a round stone bed of flowers with the lane names on a finger post"""
    b=B(77);r=b.r
    with b.collide(): b.lathe([(1.28,-.4),(1.28,.26),(1.22,.30),(1.02,.30),(1.02,.18)],'flagstone','c8c0b0',14,smooth=False)
    b.lathe([(1.03,.20),(.5,.27),(.02,.29)],'dirt','8a7258',12);b.lathe([(.10,.2),(.10,.34),(.075,.40),(.055,.44),(.050,2.70),(.075,2.72),(.075,2.76),(.045,2.79)],'planks',hexc('e8e4d8')*1.3,12);b.lathe([(.02,0),(.03,.02),(.075,.05),(.095,.10),(.088,.155),(.05,.195),(.02,.215),(.012,.26),(.002,.29)],'gold','c8b080',14,(0,2.78,0))
    E=[((-.5,0),(.5,0)),((-.5,.5),(.5,.5)),((-.5,1),(.5,1)),((-.5,0),(-.5,.5)),((-.5,.5),(-.5,1)),((.5,0),(.5,.5)),((.5,.5),(.5,1)),((0,0),(0,.5)),((0,.5),(0,1))]
    for y,a,L_ in((2.52,18,.98),(2.27,-64,.86)): # an arm: painted board, cream edge, the lane's name cut from thin letters
        with b.at((0,y,0),(0,a,0)):
            for g,t,c in((.022,.014,hexc('f0ead8')),(0,.022,hexc('3c6a56')*1.5)):
                Q=[(-.17-g,-.085-g),(L_-.02,-.085-g),(L_+.02,-.098-g),(L_+.15+g*1.4,0),(L_+.02,.098+g),(L_-.02,.085+g),(-.17-g,.085+g),(-.14-g,0)];n=len(Q)
                b.poly([(x,yy,z) for z in(-t,t) for x,yy in Q],[tuple(range(n))[::-1],tuple(range(n,2*n)),*[(q,(q+1)%n,(q+1)%n+n,q+n) for q in range(n)]],'paint',c)
            for x in(-.075,.075): b.box((x,0,0),(.022,.225,.075),'brushed','2a3a34',.004)
            k=int((L_-.16)/.105);N=[r.choice(9,4,replace=False) for _ in range(k)]
            for z in(-1,1):
                for q,l in enumerate(N):
                    if q==k//2+1: continue # two words
                    X=(.155+q*.105) if z>0 else (.155+(k-1-q)*.105)
                    for e in l: (x0,y0),(x1,y1)=E[e];b.box((X+z*(x0+x1)/2*.066,((y0+y1)/2-.5)*.098,z*.0235),(abs(x1-x0)*.066+.013,abs(y1-y0)*.098+.013,.006),'paint','f4eeda')
    for i in range(16): a=i*2.4;q=.95*np.sqrt((i+.5)/16);b.card((np.cos(a)*q,.22,np.sin(a)*q),(r.normal()*.2,1,r.normal()*.2),(np.cos(a*3),0,np.sin(a*3)),.55,.55+.2*r.random(),'flower',['e0a8b0','f0e4c8','c88098','d8b060'][i%4],(0,1,0),1.,.25)
    b.save('lanecorner',1)
if __name__=='__main__': run([ringfall,duckpond,lanecorner,bay,corner,gate,sluice,green])
