"""The Cold Crown: a citadel of black iron on the ice, the stepped tombs that lead to it, and a fortress of the dead that hangs in the air above (the first thought was Icecrown, Zul'Drak and the Plaguelands).
blender -b --factory-startup --python realm_ice.py -- [ice_crown ice_necro ...]"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'realmkit.py'),encoding='utf8').read())
IR,ID,IL='5d6676','3a4150','8c96a8';CO,CC='7fe4ff','a6f0ff';BN='d9d3c0';SN='eef4fb'
def thorn(p,q,r,c=ID,l=M,n=6,bow=0.): # a spike, a little bent
    p,q=A(p,float),A(q,float);m=(p+q)/2+A([0,bow,0]);pipe([(*p,r),(*(p*.62+q*.38+A([0,bow*.6,0])),r*.72),(*(p*.28+q*.72+A([0,bow*.7,0])),r*.4),(*q,.05)],c,l,N(n,4))
def slit(x,y,z,w,h,e=.85): pane(x,y,z+.1,w,h,CO,e,1.);far or [thorn((x+s*(w*.5+.35),y-.6,z+.1),(x+s*w*.1,y+h*1.25,z+1.0),w*.16+.18,IR) for s in pm]
def skull(x,y,z,k,c=BN,eye=CO,jaw=True): # over every gate. k: half its width
    with at((x,y,z),(0,0,0),k):
        sculpt([(0,-.35,-.1,.62,.55),(0,.05,.05,.86,.8),(0,.55,.0,1.,1.02),(0,1.1,-.1,.96,1.),(0,1.5,-.15,.66,.72),(0,1.7,-.15,.2,.25)],c,BR,N(18,9),.92)
        for s in pm:
            sculpt([(s*.42,.18,.72,.33,.2),(s*.44,.5,.86,.36,.2),(s*.44,.74,.8,.28,.2)],'14161b',K,N(10,6));far or pane(s*.43,.24,1.07,.34,.42,eye,.95,0);beam((s*.1,.66,1.02),(s*.86,.86,.8),.2,.2,c,BR);sculpt([(s*.72,-.1,.45,.22,.2),(s*.84,.16,.5,.24,.24),(s*.9,.42,.3,.12,.16)],c,BR,N(9,5))
            pipe([(s*.86,1.0,-.1,.2),(s*1.35,1.5,-.1,.16),(s*1.55,2.2,.1,.1),(s*1.3,2.8,.35,.02)],'8d8577',BR,N(9,5))
        sculpt([(0,-.02,.95,.05,.05),(0,.14,.98,.13,.08),(0,.36,.98,.03,.05)],'14161b',K,N(8,4))
        for i in range(7):
            u=(i-3)*.15;far or slab(u,-.52,.62-abs(u)*.35,.12,.24,.14,BN,BR)
        if jaw: sculpt([(0,-1.0,.15,.34,.42),(0,-.8,.1,.55,.58),(0,-.62,.0,.62,.5)],c,BR,N(14,8),.9);far or [slab((i-2.5)*.16,-.68,.52-abs(i-2.5)*.05,.11,.2,.12,BN,BR) for i in range(6)]
def rag(x,y,z,w,h,c): # old cloth, in strips
    for i in range(3): banner(x+(i-1)*w*.32,y,z+.05*i,w*.3,h*[.8,1.,.66][i],c)
def battlement(pts,y,h,w,c,l=S): # a wall between points with spikes along it
    for p,q in zip(pts[:-1],pts[1:]):
        L_=math.hypot(q[0]-p[0],q[1]-p[1]);a=deg(atan2(q[0]-p[0],q[1]-p[1]))-90
        with at(((p[0]+q[0])/2,0,(p[1]+q[1])/2),(0,a,0)):
            slab(0,y,0,L_+w*.4,h,w,c,l,True);slab(0,y+h*.36,0,L_+w*.5,h*.05,w*1.14,ID,M);slab(0,y+h*.97,0,L_+w*.5,h*.06,w*1.24,ID,M)
            n=N(max(int(L_/7),2),2)
            for i in range(n):
                x=(i+.5-n/2)*L_/n
                for s in pm: far or thorn((x,y+h*1.0,s*w*.5),(x,y+h*1.0+9,s*w*.86),.95,ID,M,6,0)
                for s in pm: far or slab(x+L_/n/2,y,s*w*.5,2.4,h*.95,2.4,ID,K);far or slit(x,y+h*.5,w*.5,1.5,5.) if True else 0
def nail(x,z,r,y0,y1,top,c=IR,n=8,fins=4,lit=4): # a tower like a nail driven up through the ice
    n=N(n,6);rows=[(x,y0,z,r*1.35),(x,y0+(y1-y0)*.12,z,r*1.02),(x,y1-(y1-y0)*.18,z,r*.80),(x,y1-(y1-y0)*.07,z,r*1.16),(x,y1,z,r*1.2)];sculpt(rows,c,S,n,phase=pi/8);col((x,(y0+y1)/2,z),(r*1.7,y1-y0,r*1.7))
    sculpt([(x,y1,z,r*.92),(x,y1+top*.16,z,r*.74),(x,y1+top*.5,z,r*.34),(x,y1+top,z,.08)],ID,M,n,phase=pi/8)
    for i in range(n if not far else 4):
        a=tau*(i+.5)/(n if not far else 4)+pi/8
        thorn((x+r*1.06*sin(a),y1-1,z+r*1.06*cos(a)),(x+r*1.9*sin(a),y1+top*.34,z+r*1.9*cos(a)),r*.15,ID)
    if far: return
    for i in range(fins):
        a=tau*i/fins+pi/4;P=[(x+r*q*sin(a),y,z+r*q*cos(a)) for q,y in ((1.75,y0),(1.3,y0+(y1-y0)*.2),(1.,y0+(y1-y0)*.55))]
        for p,q in zip(P[:-1],P[1:]): beam(p,q,r*.24,r*.5,ID,K)
        thorn(P[1],A(P[1])+A([sin(a)*r*.9,r*1.7,cos(a)*r*.9]),r*.13,IL,M)
    for i in range(lit):
        for k in range(3):
            with yaw(360*i/lit,(x,0,z)): slit(0,y0+(y1-y0)*(.24+.2*k),r*(.99-.07*k),r*.15,r*.72)
    for q in (.33,.54,.74): yy=y0+(y1-y0)*q;k=1.08-.22*q;sculpt([(x,yy,z,r*k),(x,yy+r*.1,z,r*k*1.06),(x,yy+r*.2,z,r*k)],ID,M,n,phase=pi/8)
def ice_crown():
    hexa=lambda R,k=6,a0=pi/6: [(R*sin(a0+tau*i/k),R*cos(a0+tau*i/k)) for i in range(k+1)]
    sculpt([(0,-42,0,176),(0,0,0,150),(0,16,0,140),(0,17,0,138)],'8fa3b8',BR,N(30,12),flute=.05 if not far else 0);col((0,-10,0),(200,52,200))
    if not far: [(b.colbox((118*sin(a),-10,118*cos(a)),(62,52,62))) for a in (tau*i/10 for i in range(10))]
    P=hexa(112);battlement([p for p in P[:3]]+[],16,40,13,IR);battlement(P[3:6],16,40,13,IR);battlement([P[5],P[6]],16,40,13,IR) if False else None
    battlement([P[2],P[3]],16,40,13,IR)
    for i,(x,z) in enumerate(P[:-1]): nail(x,z,13.5,6,86,44)
    # the front: two walls and the gate between, under a skull as big as a house
    f0,f1=P[5],P[0]
    for s in pm: slab(s*41,10,f0[1],34,52,16,IR,S,True);nail(s*24,f0[1]+3,10.5,2,92,52);far or [thorn((s*(34+i*7),60,f0[1]+7),(s*(36+i*7),82,f0[1]+16),1.5) for i in range(4)];far or rag(s*41,54,f0[1]+8.2,15,34,'274a66')
    zg=f0[1]
    slab(0,50,zg,42,26,15,ID,S,True);skull(0,63,zg+9,12.5);pane(0,12,zg+1,24,37,CO,.34,.9);lancet(0,36,zg+5,13,16,4,7,IR,M,N(8,4));far or [beam((x,14,zg+4),(x,44-abs(x)*.9,zg+4),.9,.9,ID,M) for x in range(-10,11,4)];far or [thorn((x,44-abs(x)*.9,zg+4),(x,30,zg+4),.8,ID) for x in range(-8,9,4)]
    with at((0,0,0)): steps(24,-1,16,200,150.6,'77859a',L);slab(0,14.9,141,27,1.15,19.4,'77859a',L,True);far or [b.flame((s*15.,19.6,152),1.8,3.2) or sculpt([(s*15.,13,152,1.5),(s*15.,18.4,152,1.3),(s*15.,19.9,152,2.)],IR,M,8) for s in pm]
    # the keep: three storeys drawn together, and the crown
    for k,(y0,y1,r0,r1) in enumerate(((16,104,64,54),(104,178,47,39),(178,238,33,27))):
        sculpt([(0,y0,0,r0*1.06),(0,y0+6,0,r0),(0,y1-10,0,r1),(0,y1-4,0,r1*1.13),(0,y1,0,r1*1.15)],[IR,'555e6e',IR][k],S,N(12,8),phase=pi/12);col((0,(y0+y1)/2,0),(r0*1.75,y1-y0,r0*1.75))
        m=N(12,6)
        for i in range(m):
            a=tau*i/m;e=1.0
            thorn((r1*1.08*sin(a),y1-5,r1*1.08*cos(a)),(r1*1.62*sin(a),y1+[34,30,24][k],r1*1.62*cos(a)),[3.,2.5,2.][k],ID,M,7,-3)
            if far: continue
            with yaw(deg(a)): beam((0,y0,r0*1.12),(0,y1-8,r1*1.02),[5,4,3][k],[8,6,5][k],ID,K)
            with yaw(deg(a)+15): [slit(0,y0+10+j*[26,24,20][k],r0+(r1-r0)*(j*.33+.12)+.2-[1.9,1.5,1.][k],[4.2,3.4,2.6][k],[16,14,11][k]) for j in range(3)]
        far or sculpt([(0,(y0+y1)/2-1.4,0,(r0+r1)/2*1.03),(0,(y0+y1)/2+1.4,0,(r0+r1)/2*1.03)],ID,M,12,phase=pi/12)
    nail(0,0,16,232,286,96,IR,8,4,4)
    for i in range(5): a=tau*i/5+.3;nail(43*sin(a),43*cos(a),9.5,60,168+22*(i%3),40,IR,8,0,3)
    for i in range(N(9,5)): a=tau*i/N(9,5);pipe([(30*sin(a),262,30*cos(a),3.4),(50*sin(a+.1),284,50*cos(a+.1),2.9),(56*sin(a+.16),318,56*cos(a+.16),2.),(46*sin(a+.2),352,46*cos(a+.2),.1)],IL,M,N(8,5))
    loop_h(0,272,0,34,4.5,IL,M,N(40,14));sculpt_e([(0,352,0,.3),(0,360,0,6.5),(0,368,0,7.),(0,384,0,.2)],CC,'paint',N(8,6),.95)
    for p in ((0,300,40),(0,120,70),(0,45,zg+26),(60,60,60),(-60,60,60)): b.mark('cool',p)
    b.mark('beacon',(0,364,12));[b.flame((s*24,136.5 if False else 93,zg+3),9,15) for s in ()]
    if far: return
    for i in range(6): # chains from the corner towers to the keep
        x,z=P[i];p=A([x*.93,84,z*.93]);q=A([x*.42,112,z*.42]);chain(p,q,2.6,11)
def loop_h(x,y,z,R,w,c,l,n): # a ring lying flat
    V=[[(x+(R+s*w/2)*sin(tau*i/n),y+t*w/2,z+(R+s*w/2)*cos(tau*i/n)) for s,t in ((1,1),(-1,1),(-1,-1),(1,-1))] for i in range(n)];T=[]
    for i,v in enumerate(V):
        u=V[i-1]
        for j in range(4): T+=[[u[j-1],v[j],v[j-1]],[u[j-1],u[j],v[j]]]
    b.tri(T,None,None,l,c)
def chain(p,q,w,sag=6): # hanging links
    p,q=A(p),A(q);D_=np.linalg.norm(q-p);n=max(int(D_/(w*2.1)),3);X=[p+(q-p)*t-A([0,4*sag*t*(1-t),0]) for t in np.linspace(0,1,n+1)]
    for i,(u,v) in enumerate(zip(X[:-1],X[1:])):
        d=v-u;m=(u+v)/2
        with at(m,(-deg(atan2(d[1],math.hypot(d[0],d[2]))),deg(atan2(d[0],d[2])),0)):
            with at((0,0,0),(90,0,90 if i%2 else 0)): loop(0,0,0,w*.5,w*.5,w*.28,w*.28,'4b4a50',M,8,np.linalg.norm(d)*.26)
def ice_zig(): # a tomb in steps, and what is kept on top of it
    H_=(0,9,18,27,35);R_=(33,27,21,15.5,10.5)
    for k in range(5):
        y,r=H_[k],R_[k];slab(0,y-(9 if k==0 else 0),0,2*r,9.2+(9 if k==0 else -1.2*(k==4)),2*r,['6b7686','616c7d'][k%2],S,True,.93)
        if not far:
            slab(0,y+7.2,0,2*r*.985,1.3,2*r*.985,ID,K);slab(0,y+8.3,0,2*r*.96,.5,2*r*.96,SN,'snow')
            for a in range(4):
                with yaw(90*a):
                    for s in pm: thorn((s*r*.9,y+8,r*.9),(s*r*1.12,y+17,r*1.12),1.3,ID)
                    if a or k: [slit(s*r*q,y+1.6,r*.965,1.5,4.6) for s in pm for q in (.36,.66)] if k<4 else None
    with b.detail() if not far else at((0,0,0)): steps(9,0,43,47,9.5,'7c889a',L)
    for s in pm:
        for k in range(3): x,z=s*6.6,41-k*13.5;y=(47-z)/37.5*43;slab(x,y-2,z,2.6,5.5,2.6,IR,S,True);skull(x,y+4.8,z,1.05,jaw=False);k==0 and b.flame((x,y+6.9,z),1.4,2.4)
    for i in range(4): a=tau*(i+.5)/4;pipe([(9.5*sin(a),42,9.5*cos(a),1.5),(11.5*sin(a),50,11.5*cos(a),1.2),(8.*sin(a),58,8.*cos(a),.8),(3.6*sin(a),62,3.6*cos(a),.1)],ID,M,N(8,5))
    gem(0,45,0,3.4,13,CC,.9,N(7,5));b.mark('cool',(0,51,7));b.mark('cool',(0,8,44))
def ice_gate():
    for s in pm:
        slab(s*17,-9,0,13,39,13,IR,S,True,.86);slab(s*17,8,0,13.6,1.4,13.6,ID,K);slab(s*17,29.6,0,13.2,2.,13.2,ID,K);far or [slit(s*17,12,5.9,2.,8)];pipe([(s*19,30,0,3.2),(s*26,40,0,2.5),(s*27,52,1,1.6),(s*21,63,2,.1)],ID,M,N(9,5));[thorn((s*17+t*5.4,31,5.4),(s*17+t*8.5,42,8.5),.9) for t in pm]
        far or rag(s*17,27,6.3,7.,17,'274a66');b.flame((s*9.6,4.2,8.5),1.8,3.4);slab(s*9.6,-3,8.5,2.6,7.2,2.6,ID,S,True)
    lancet(0,20,0,11.5,13,5,5,ID,M,N(8,4));skull(0,33,3.4,4.6);far or [chain((s*13,27,0),(s*2.5,30,2),1.5,3) for s in pm]
    b.mark('cool',(0,15,7))
def ice_wall():
    slab(0,-9,0,30,25,7,IR,S,True,.9);slab(0,15.4,0,30.4,1.5,7.6,ID,K);slab(0,16.6,0,30,.5,6.8,SN,'snow')
    for x in (-10,0,10):
        for s in pm: far or slab(x+5,-4,s*3.1,2.2,18,2.2,ID,K);thorn((x,16.5,s*2.8),(x,25,s*5.4),1.0,ID)
        far or slit(x,4.5,3.2,1.3,5)
def ice_spire():
    nail(0,0,4.6,-9,30,22,IR,8,4,4);b.mark('cool',(0,22,8))
def ice_necro(): # it hangs in the air, and nobody looks up
    sculpt([(0,0,0,70),(0,7,0,76),(0,12,0,76),(0,30,0,54),(0,32,0,54)],IR,S,N(8,6),phase=pi/8);sculpt([(0,-62,0,2),(0,-40,0,20),(0,-20,0,44),(0,0,0,70)],ID,BR,N(8,6),phase=pi/8);col((0,16,0),(104,32,104));col((0,-16,0),(70,32,70));col((0,-40,0),(28,20,28))
    for k,(y,r,h) in enumerate(((32,44,16),(48,33,16),(64,22,18))): sculpt([(0,y,0,r),(0,y+h*.9,0,r*.9),(0,y+h,0,r*.95)],['555e6e',IR,'555e6e'][k],S,N(8,6),phase=pi/8);col((0,y+h/2,0),(r*1.7,h,r*1.7))
    nail(0,0,10,80,112,44,IR,8,0,4)
    for i in range(8):
        a=tau*i/8+pi/8;x,z=72*sin(a),72*cos(a);nail(x,z,6.4,2,38,26,IR,N(8,5),0,2);thorn((x*.94,2,z*.94),(x*.78,-44,z*.78),5.5,ID);thorn((x*.5,-22,z*.5),(x*.42,-66,z*.42),5.,ID)
        if far: continue
        m=a+pi/8
        with yaw(deg(m)):
            [slit(t*11,13.5,66-2.1-1.4,3.,11) for t in (-1,0,1)];[slit(t*7,34,40.2-1.8,2.4,9) for t in pm];slit(0,51,30-1.6,2.6,9);chain((-26,4,66),(26,4,66),3.,9)
    for s in (0,90,180,270):
        with yaw(s): skull(0,22,63,8.)
    gem(0,-96,0,9,30,CC,.9,N(7,5))
    for i in range(4): a=tau*i/4;far or chain((18*sin(a),-38,18*cos(a)),(2*sin(a),-70,2*cos(a)),2.2,2)
    for p in ((0,-60,14),(0,-20,60),(0,60,40),(50,20,-50),(-50,20,-50)): b.mark('cool',p)
def ice_bones(): # a dragon that came down on the ice
    for i in range(N(22,9)):
        t=i/(N(22,9)-1);x=34*sin(t*2.6-1.3);z=-46+92*t;y=3.4+5*sin(pi*t);r=1.9*(.45+sin(pi*min(1,t*1.08))*.75);sculpt([(x,y-r*.6,z,r*.72),(x,y,z,r),(x,y+r*.6,z,r*.66)],BN,BR,N(8,5));far or thorn((x,y+r*.4,z),(x,y+r*2.4,z-1.4),r*.3,BN,BR,5)
        if .22<t<.78 and i%(1 if not far else 2)==0:
            for s in pm: w=13*sin(pi*(t-.1)/.8);pipe([(x+s*1.2,y,z,.95),(x+s*w*.8,y+4.2,z+.6,.8),(x+s*w*1.1,y-1.5,z+1,.6),(x+s*w*.85,-3,z+1.4,.3)],BN,BR,N(7,4));far or col((x+s*w,2,z),(2,8,2))
    with at((34*sin(1.3),5,50),(0,28,0),1.): 
        sculpt([(0,-1,0,3.4,5),(0,2,1,4.6,6.5),(0,5,0,4.2,5.5),(0,7,-1,2.2,3)],BN,BR,N(14,7),.9);sculpt([(0,-.6,9,2.4,6),(0,1.6,8.4,2.8,6.6),(0,3.2,7,2.,5)],BN,BR,N(12,6),.9);[sculpt([(s*2.5,2.4,4.2,1.2,1.3),(s*2.7,4.,4.2,1.1,1.2)],'14161b',K,7) for s in pm];[pipe([(s*2.6,5.4,-2,1.2),(s*5.4,8.6,-7,.9),(s*6.4,9.4,-13,.1)],'8d8577',BR,N(8,5)) for s in pm];far or [thorn((s*(1.1+.2*i),-.2,13.6-i*1.7),(s*(1.1+.2*i),-2.4,13.8-i*1.7),.34,BN,BR,4) for s in pm for i in range(5)];col((0,3,4),(8,8,16))
    for s in pm: # the wings, folded as it fell
        pipe([(s*3+12,8,8,1.6),(s*26+12,15,2,1.3),(s*44+10,3,16,.8)],BN,BR,N(8,5));[pipe([(s*26+12,15,2,.9),(s*(26+14*cos(j*.7))+12,7,-10-j*9,.6),(s*(30+16*cos(j*.7))+12,-3,-20-j*12,.2)],BN,BR,N(7,4)) for j in range(3)]
if __name__=='__main__':
    make('ice_crown',ice_crown,30.,13.,40.,13,.72);make('ice_necro',ice_necro,14.,9.,26.,14,1.,ground=False);make('ice_zig',ice_zig,5.,9.,13.,15);make('ice_gate',ice_gate,4.,5.,12.,16);make('ice_wall',ice_wall,2.6,4.5,10.,17);make('ice_spire',ice_spire,4.,5.,12.,18);make('ice_bones',ice_bones,4.,5.,14.,19)
