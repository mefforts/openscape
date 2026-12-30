"""The Everkiln: the plane of fire, where it leans on the world. Columns of cooled stone, bronze that has never been cold, and the ones who tend it."""
from legion import *
BA='basalt';CK='clinker';FIRE=(1.,.36,.05);HOT='ff8a24';BZ='8a7a68';BST='c4bab4'
def bowl(b,p,s=1.):
    with b.at(p,(0,0,0),s):
        ring8(b,.9,.6,0,.5,BA,BST,6);ring8(b,.4,.32,.5,1.5,BA,BST,6);b.lathe([(.35,1.4),(1.0,1.7),(1.35,2.15),(1.42,2.4),(1.2,2.4)],GD,BZ,12);ring8(b,1.18,1.18,2.2,2.34,PT,HOT,12,emit=1.8)
        for a in np.arange(4)*1.571: horn(b,(np.cos(a)*1.3,2.1,np.sin(a)*1.3),(np.cos(a),.5,np.sin(a)),.9,.13,(0,.8,0),GD,BZ,5)
    q=np.array(p,float);b.flame(tuple(q+[0,2.2*s,0]),1.9*s,3.3*s);b.mark('lava',tuple(q+[0,3.4*s,0]))
def bowl_(): b=B(1);bowl(b,(0,-.1,0),1.2);b.colbox((0,1.4,0),(2,2.8,2));b.save('kn_bowl',2,14)
@family('kn_column_{:d}',4)
def columns(i): # stands of hexagons, broken off at every height
    b=B(20+i);S=[1.5,2.0,1.3,2.6][i];R=[2,3,3,2][i];Hh=[8,18,4.5,30][i];r=b.r
    with b.collide():
        for q in range(-R,R+1):
            for s in range(-R,R+1):
                if abs(q+s)>R: continue
                x,z=S*1.74*(q+s/2),S*1.5*s;d=max(abs(q),abs(s),abs(q+s))/R;h=Hh*(1.05-.75*d+.35*(r.random()-.5));b.loft([((x,-3,z),S*.985,S*.985),((x,h,z),S*.985,S*.985)],BA,['c4bab4','aca29c','d4cac2'][int(r.integers(3))],6,smooth=False,phase=np.pi/6)
                if r.random()<.22: b.loft([((x,h,z),S*.97,S*.97),((x,h+.08,z),S*.7,S*.7)],PT,'e8541a',6,smooth=False,phase=np.pi/6,emit=.7)
    if Hh>6:
        with b.far(): b.loft([((0,-3,0),S*R*1.6,S*R*1.5),((0,Hh*.45,0),S*R*1.5,S*R*1.4),((0,Hh*.95,0),S*R*.55,S*R*.5)],BA,BST,6,smooth=False)
    b.save(f'kn_column_{i}',4,12)
@family('kn_shard_{:d}',3)
def shards(i):
    b=B(30+i);S=[1.,2.4,.6][i];r=b.r
    with b.collide():
        for k in range(6): a=k*2.4;d=S*.9*np.sqrt(k);h=S*(6-3.5*k/6)*(.8+.4*r.random());p=np.array([np.cos(a)*d,-S*.5,np.sin(a)*d]);t=np.array([.35*np.cos(a)*(k>0)+.12,1,.35*np.sin(a)*(k>0)]);w=S*(.8-.08*k);b.loft([(p,w,w*.7),(p+t*h*.6,w*.8,w*.55),(p+t*h,.03,.03)],OB,'d8ccd0',5,smooth=False,phase=k);flow(b,[p+t*h*.1+[w*.9,0,0],p+t*h*.55+[w*.7,0,0]],w*.07,FIRE,n=4) if k<3 else None
    b.save(f'kn_shard_{i}',3,12)
@family('kn_tree_{:d}',3)
def embertree(i): # charred, and still in leaf; the leaves are coals
    b=B(40+i);r=b.r;H=[10,14,7][i];T=catm([(0,-1,0),(.4,H*.25,.2),(-.5,H*.5,.3),(.2,H*.72,-.2)],4)
    with b.collide(): b.loft([(p,q,q) for p,q in zip(T,np.linspace(.085,.04,len(T))*H)],'junglebark','4a4040',8)
    for k in range(11):
        a=k*2.4;o=np.array(T[min(5+k//2,len(T)-1)]);d=np.array([np.cos(a),0,np.sin(a)]);l=H*(.25+.22*r.random());e=o+d*l+[0,l*(.5+.3*r.random()),0];tube(b,[o,o+d*l*.5+[0,l*.4,0],e],[H*.03,H*.018,.04],'junglebark','4a4040',5,2)
        for j in range(5): q=e+(r.random(3)-.5)*[l*1.0,l*.6,l*1.0];b.rock(q,(H*.075*(.6+r.random()),H*.05,H*.075),PT if j%2 else CK,['e2571c','ff9a34','c8381a'][int(r.integers(3))] if j%2 else '6a4a3c',1,.35,.8,3,**(dict(emit=.8+.7*r.random()) if j%2 else {}))
    b.mark('lava',(0,H*.8,0));b.save(f'kn_tree_{i}',4,12)
def vent():
    b=B(2);r=b.r
    with b.collide():
        for k in range(12): a=k*.5236;b.rock((np.cos(a)*3.0,.1,np.sin(a)*3.0),(1.3,1.0+r.random()*1.6,1.2),CK,'b0a098',1,.35,.6,5)
        b.lathe([(4.6,-1),(3.4,.9),(2.4,1.7)],CK,'a89890',10)
    b.prism([(np.cos(a)*2.3,np.sin(a)*2.3) for a in np.arange(9)*.698],1.2,1.35,PT,'ffa040',emit=1.8);b.flame((0,1.2,0),3.2,9.);b.mark('lava',(0,4,0));b.save('kn_vent',3,12)
def fgate(): # where green gives way: columns that lean together over the road, and the river that runs down them
    b=B(3);r=b.r
    for q in(-1,1):
        with b.collide():
            for k in range(14):
                a=k*2.4;d=1.75*np.sqrt(k)*1.35;x,z=np.cos(a)*d,q*17+np.sin(a)*d;h=30-d*2.6+4*r.random();t=-q*(5.5-d*.2);b.loft([((x,-4,z),1.75,1.75),((x,h*.6,z+t*.3),1.72,1.72),((x*.9,h,z+t),1.65,1.65)],BA,['c4bab4','aca29c','d4cac2'][k%3],6,smooth=False)
        flow(b,catm([(3.6,27,q*12.6),(5.4,18,q*13.8),(6.2,8,q*14.6),(8,1.4,q*14.5),(13,.3,q*13.6)],5),.62,FIRE,1.7,7);flow(b,catm([(-3.6,25,q*12.6),(-5.4,16,q*13.8),(-6.6,6,q*14.6),(-9,.5,q*14)],5),.5,FIRE,1.7,7);bowl(b,(0,.0,q*8.6),1.5)
        b.loft([((0,21,q*13),7.4,6.2),((0,22.6,q*12.8),7.2,6.)],GD,BZ,8,smooth=False)
    for k in range(9): a=np.pi*(k+.5)/9;b.rock((0,27+np.sin(a)*7.5,np.cos(a)*13),(3.0,2.5,2.7),BA if k%2 else CK,'b8aca4',1,.25,.95,7)
    b.lathe([(.05,-3.2),(2.4,-1.2),(3.0,.6),(2.,2.6),(.05,3.8)],GD,BZ,10,c=(0,31,0));b.rock((0,31.3,0),(2.2,2.9,3.4),PT,'ffa23c',2,.1,.95,4,emit=1.9);[horn(b,(0,31,q*2.6),(0,.3,q),10,.9,(0,1.0,0),GD,BZ,8) for q in(-1,1)];b.mark('lava',(5,26,0));b.mark('lava',(-5,26,0))
    b.save('kn_gate',5,14,split=5.)
def hall():
    """the Kiln itself: an open drum of bronze ribs over a furnace that is only a mouth"""
    b=B(4);n=20;Y=3.
    for q in range(4): # broad stairs up to the floor, on four sides
        with b.at((0,0,0),(0,q*90,0)): stairs(b,(0,-.6,69),0,16,3.7,19,12,BA,'c8bcb4')
    with b.collide():
        for r0,y in((60,1.),(55,2.),(50,3.)): b.prism([(np.cos(a)*r0,np.sin(a)*r0) for a in np.arange(20)*np.pi/10],-4 if y<2 else y-1.,y,BA if y<3 else 'flagstone','b8aca4' if y<3 else '8c7a70')
        for k in range(20):
            a=k*np.pi/10+np.pi/20
            if k%5==4 and 0: continue
            x,z=np.cos(a)*44,np.sin(a)*44;ring8(b,2.5,2.1,Y,Y+2.2,BA,BST,6,(x,z));ring8(b,1.7,1.45,Y+2.2,Y+19,BA,'d4cac2',6,(x,z));ring8(b,1.5,2.6,Y+19,Y+21,GD,BZ,6,(x,z))
        ring8(b,13,11.5,Y,Y+3.2,BA,BST,12)
    for k in range(20):
        a0,a1=k*np.pi/10+np.pi/20,(k+1)*np.pi/10+np.pi/20;V=[(np.cos(a)*r,y,np.sin(a)*r) for a in(a0,a1) for r,y in((42,Y+21),(46.4,Y+21),(46.8,Y+25),(42,Y+25))];b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],BA,'c4bab4');V=[(np.cos(a)*r,y,np.sin(a)*r) for a in(a0,a1) for r,y in((46.5,Y+22.4),(47.3,Y+22.4),(47.3,Y+23.6),(46.5,Y+23.6))];b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],PT,HOT,emit=1.1) if k%2 else b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],GD,BZ)
        a=k*np.pi/10+np.pi/20;d=np.array([np.cos(a),0,np.sin(a)]);C=catm([d*44+[0,Y+25,0],d*42+[0,Y+36,0],d*32+[0,Y+47,0],d*19+[0,Y+53,0],d*11+[0,Y+54.5,0]],3);tube(b,C,[(1.1,1.5)]*len(C),GD,BZ,4,smooth=False);horn(b,d*44.6+[0,Y+25,0],d+[0,.9,0],9 if k%2 else 5,.8,(0,1.,0),GD,BZ,6)
        if k%2==0: e=np.array([np.cos(a),0,np.sin(a)]);bowl(b,e*36+[0,Y,0],1.5) if k%4==0 else None
    for r,y in((42.6,36),(32.6,47),(11.5,54.6)):
        for k in range(20): a0,a1=k*np.pi/10+np.pi/20,(k+1)*np.pi/10+np.pi/20;p,q=[np.array([np.cos(a)*r,Y+y,np.sin(a)*r]) for a in(a0,a1)];tube(b,[p,q],[.55,.55],GD,BZ,4,smooth=False)
    for k in range(8): # jaws of the furnace
        a=k*np.pi/4;d=np.array([np.cos(a),0,np.sin(a)]);tube(b,[d*11.6+[0,Y+2,0],d*14.5+[0,Y+8,0],d*13+[0,Y+15,0],d*7.5+[0,Y+20.5,0]],[1.5,1.4,.95,.05],GD,BZ,8,4)
    b.prism([(np.cos(a)*10.8,np.sin(a)*10.8) for a in np.arange(16)*np.pi/8],Y+2.4,Y+2.8,PT,'ffa040',emit=1.7);b.flame((0,Y+2.5,0),12,24);b.flame((3.5,Y+2.5,3),7,14);b.flame((-3.5,Y+2.5,-3),8,17);[b.mark('lava',(np.cos(a)*15,Y+8,np.sin(a)*15)) for a in np.arange(3)*2.09]
    for k in range(6): a=k*np.pi/3+.3;flow(b,[(np.cos(a)*r,Y+.14,np.sin(a)*r) for r in np.linspace(13,43,6)],.34,FIRE,1.4,5)
    with b.far():
        ring8(b,60,55,-4,Y-1,BA,BST,10);ring8(b,13,11.5,Y,Y+3,BA,BST,8);b.rock((0,Y+10,0),(6,9,6),PT,'ff9a30',1,.2,.8,3,emit=1.6)
        for k in range(20):
            a=k*np.pi/10+np.pi/20;d=np.array([np.cos(a),0,np.sin(a)]);tube(b,[d*44+[0,Y,0],d*44+[0,Y+22,0]],[1.8,1.8],BA,BST,4,smooth=False)
            if k%2==0: tube(b,[d*44+[0,Y+25,0],d*42+[0,Y+36,0],d*32+[0,Y+47,0],d*11+[0,Y+54.5,0]],[1.5]*4,GD,BZ,3,smooth=False)
            a1=a+np.pi/10;e=np.array([np.cos(a1),0,np.sin(a1)]);tube(b,[d*44.5+[0,Y+23,0],e*44.5+[0,Y+23,0]],[(2.2,2.2)]*2,BA,BST,4,smooth=False)
    b.save('kn_hall',6,14,split=6.)
def drape(b,P,w,k=6,lift=.25): # a vein laid on whatever has been built so far, as seen from the front: two edges and a raised middle
    T=np.concatenate([d['p'] for d in b.k['s']]);a,e1,e2=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0];dt=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];ok=np.abs(dt)>1e-6;a,e1,e2,dt=a[ok],e1[ok],e2[ok],dt[ok]
    def hit(x,y):
        dx,dy=x-a[:,0],y-a[:,1];u=(dx*e2[:,1]-dy*e2[:,0])/dt;v=(e1[:,0]*dy-e1[:,1]*dx)/dt;m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);return (a[m,2]+u[m]*e1[m,2]+v[m]*e2[m,2]).max() if m.any() else None
    Q=np.array(catm([(x,y,0) for x,y in P],k))[:,:2];d=norm(np.gradient(Q,axis=0));n=np.stack([-d[:,1],d[:,0]],1);rows=[]
    for i,(q,m) in enumerate(zip(Q,n)):
        ww=w*(1-.75*(i/(len(Q)-1))**2);r=[]
        for s in(-1,0,1):
            x,y=q+m*ww*s;h=hit(x,y);r.append(None if h is None else (x,y,h+(lift if s==0 else .06)))
        if any(c is None for c in r): break
        rows.append(r)
    ln=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(Q,axis=0).T))])/8.
    for i,(r0,r1) in enumerate(zip(rows[:-1],rows[1:])):
        for s in(0,1): f=[r0[s],r0[s+1],r1[s+1],r1[s]];uv=[(s*.5,ln[i]),(s*.5+.5,ln[i]),(s*.5+.5,ln[i+1]),(s*.5,ln[i+1])];c=np.cross(np.subtract(f[1],f[0]),np.subtract(f[2],f[0]));up=c[2]>0;b.poly(f if up else f[::-1],[(0,1,2,3)],PT,FIRE,kind='e',emit=1.6,orient=False,uv=uv if up else uv[::-1])
def smith():
    """The Banked Smith: sat down in the lake at the end of the first day's work. He is not dead, only waiting for the metal"""
    b=B(5);r=b.r
    pl=lambda p,s,l=CK,t='b8a89c',c=8: b.rock(p,s,l,t,2,.18,.95,c)
    with b.collide():
        pl((0,13,0),(15,15,10));pl((0,30,-1),(18.5,13,10.5));pl((0,22,2.5),(12,8,9.5),BA)
        for q in(-1,1):
            pl((q*20,36,-1),(8.5,8,8));pl((q*24.5,24,3),(5.4,10,5.4),BA);pl((q*22,11,11),(5.2,5.8,10.5));pl((q*11,5,15),(6.5,6,13))
        pl((q*0,45.5,3),(6.8,7.6,6.8),BA,'a89c94',10)
    for q in(-1,1):
        b.loft([((q*2.6,47.2,8.9),.95,.42),((q*2.7,47.9,8.6),.9,.36)],PT,'ffc060',6,smooth=False,emit=2.8);horn(b,(q*4.6,50,2),(q,.35,-.2),13,1.7,(0,.95,.2),OB,'d8ccd0',9)
        for k in range(3): horn(b,(q*(18+k*3.5),41.5-k*1.5,-3),(q*.4,1,-.25),8-k*1.4,1.35-.2*k,(-q*.1,.5,-.4),OB,'d8ccd0',7)
        tube(b,[(q*24.6,31.5,3),(q*24.6,29.3,3)],[(6.0,6.0)]*2,GD,BZ,10,smooth=False) if 0 else tube(b,[(q*24.6,28.2,3),(q*24.6,26.0,3)],[(5.5,5.5)]*2,GD,BZ,10,smooth=False);pl((q*21.6,8.8,20.6),(4.6,3.9,4.2),CK,'a8988c');tube(b,[(q*21.5,10,18.6),(q*21.7,10.3,16.4)],[(5.2,5.2)]*2,GD,BZ,10,smooth=False)
        for f in range(4): b.loft([((q*(18.8+f*2.),9.4,20),1.3,1.3),((q*(18.6+f*2.),8.2,24.5),1.25,1.25),((q*(18.6+f*2.),4.8,26.6),1.0,1.0)],CK,'a8988c',6,smooth=False)
    for k in range(9): a=(k-4)*.24;tube(b,[(np.sin(a)*5.6,41.5,3+np.cos(a)*6.),(np.sin(a)*7.5,37-2*np.cos(a*3),4+np.cos(a)*8.2),(np.sin(a)*6.6,29+abs(k-4)*1.1,3.4+np.cos(a)*9.2)],[(1.3,.9),(1.2,.8),.05],GD if k%2 else BA,BZ if k%2 else BST,6,3) # the beard, in bars
    b.rock((0,33,6.2),(4.6,5.2,4.6),PT,'ff8a28',2,.1,.95,4,emit=1.7);[tube(b,[(np.cos(a)*5.6,33+np.sin(a)*6,9.0),(np.cos(a+.6)*5.6,33+np.sin(a+.6)*6,9.0)],[1.0,1.0],GD,BZ,5,smooth=False) for a in np.arange(11)*.5712]
    CR=[[(q*5,39),(q*8,41.5),(q*12,40),(q*15,36),(q*17,30)] for q in(-1,1)]+[[(q*5.2,33),(q*8,30.5),(q*11,31.5),(q*14,27.5)] for q in(-1,1)]+[[(0,27),(1.8,23),(-1.2,18),(1.4,12),(-.6,6)],[(1.2,24),(5,21),(6.5,16),(9.5,12)],[(-1,19),(-5,16.5),(-7,11)]]+[[(q*24,24),(q*26,20),(q*23.6,16)] for q in(-1,1)]
    for q in CR: drape(b,q,1.05)
    with b.collide(): tube(b,[(8,2,33),(-14,4,30)],[1.4,1.4],BA,BST,8,smooth=False);b.box((-20,6,29),(13,11,10),BA,'b0a49c',.9) # the hammer across his knees' end, half sunk
    b.box((-20,6,29),(13.4,2.0,10.4),GD,BZ,.3);b.box((-26.6,6,29),(.3,6,5.4),PT,HOT,.1,emit=1.5);b.mark('lava',(0,33,16));b.mark('lava',(-20,12,36))
    with b.far():
        f=lambda p,s,l=CK: b.rock(p,s,l,'b0a49c',1,.18,.95,5)
        f((0,13,0),(15,15,10));f((0,30,-1),(18.5,13,10.5));f((0,45.5,3),(6.8,7.6,6.8),BA);[(f((q*20,36,-1),(8.5,8,8)),f((q*24.5,22,4),(5.8,14,6)),f((q*11,5,15),(6.5,6,13)),tube(b,[(q*4.6,50,2),(q*13,55,0),(q*16,63,2)],[1.7,1.1,.05],OB,'d8ccd0',5),b.box((q*2.6,47.5,9),(1.9,.9,.6),PT,'ffc060',emit=2.8)) for q in(-1,1)];b.rock((0,33,7.),(5,5.4,4.6),PT,'ff8a28',1,.1,.95,3,emit=1.7);b.box((-20,6,29),(13,11,10),BA,'b0a49c')
    b.save('kn_smith',8,12,split=6.)
def anvil():
    b=B(6)
    with b.collide(): b.box((0,2.5,0),(17,7,13),BA,BST,.6,taper=.72);b.box((0,8,0),(10,5,7),HB,'9a9290',.5);b.box((0,13.4,0),(23,6,11),HB,'aaa29e',.7);b.loft([((11,14.2,0),4.6,2.6),((17,14.8,0),3.0,1.8),((23.5,15.6,0),.08,.08)],HB,'aaa29e',10)
    for y in(11,15.6): b.box((0,y,0),(23.4,.7,11.4),GD,BZ,.12)
    b.box((-3,16.7,0),(13,.5,2.6),PT,'ffb050',.15,emit=2.0);b.mark('lava',(-3,21,0));b.mark('lava',(-3,18,8))
    with b.at((-19,0,9),(0,30,-38)): b.cyl((0,-3,0),(0,30,0),1.0,1.0,BA,'8c8078',8,smooth=False);b.box((0,31,0),(7,7.5,13),HB,'a09896',.7);[b.box((0,31,z),(7.4,7.9,1.),GD,BZ,.12) for z in(-4.4,4.4)];b.colbox((0,14,0),(2,34,2))
    for a in(.6,2.4,3.9,5.5): bowl(b,(np.cos(a)*25,0,np.sin(a)*25),1.7)
    with b.far(): b.box((0,2.5,0),(17,7,13),BA,BST);b.box((0,8,0),(10,5,7),HB,'9a9290');b.box((2,13.4,0),(28,6,11),HB,'aaa29e');b.box((-3,16.7,0),(13,.5,2.6),PT,'ffb050',emit=2.0)
    b.save('kn_anvil',5,14,split=5.)
def circle():
    """four standing stones that disagree: fire, water, wind, earth"""
    b=B(7);T=[(HOT,FIRE,CK),('4ab8e8',(.12,.5,1.),'ice' if 'ice' in L else OB),('dfe8f0',(.62,.82,1.),'marble'),('d8b060',(.95,.65,.18),'redrock')]
    with b.collide(): b.prism([(np.cos(a)*31,np.sin(a)*31) for a in np.arange(18)*.34907],-3,.5,BA,BST);ring8(b,7,6,.4,2.0,OB,'d8ccd0',8)
    for i in range(4):
        a=i*np.pi/2+np.pi/4;d=np.array([np.cos(a),0,np.sin(a)]);p=d*22;tc,fl,ly=T[i]
        with b.at(tuple(p),(0,-np.degrees(a)-90,0)):
            with b.collide(): b.box((0,1.4,0),(8.5,2.6,6.5),BA,BST,.3);b.loft([((0,2.4,0),3.6,2.3),((0,12,0),3.1,2.0),((0,19,.4),2.2,1.5),((.8,23,.6),.5,.4)],ly,'d0c4bc' if i!=1 else '9ac8e0',5,smooth=False,phase=.3+i)
            b.lathe([(1.5,0),(1.9,.3),(1.5,.6)],GD,BZ,14,c=(0,10.4,0)) if 0 else None
            for s in(-1,1): b.rock((0,11,s*2.0),(1.15,1.7,.4),PT,tc,1,.1,.95,3,emit=1.8)
            for y in(4.6,16.4): b.loft([((0,y,0),3.75-.085*y,2.5-.05*y),((0,y+.8,0),3.7-.085*y,2.45-.05*y)],GD,BZ,5,smooth=False,phase=.3+i)
        flow(b,catm([p*.84+[0,3,0],p*.6+[0,6.5,0],p*.32+[0,7.5,0],[0,9,0]],5),.30,fl,1.5);b.mark(['lava','cool','cool','lava'][i],tuple(p*.8+[0,8,0]))
        for k in range(3): c=a+(k-1)*.26+np.pi/4;b.rock((np.cos(c)*27,1.0,np.sin(c)*27),(1.5,2.+k%2*1.4,1.3),BA,BST,1,.25,.6,6)
        for s in range(4): q=d*(15+s*.7)+[0,14+4.5*np.sin(s*2.+i),0]+np.array([-d[2],0,d[0]])*(s-1.5)*2.6;b.rock(q,(.8,1.1,.7),ly,'d0c4bc' if i!=1 else '9ac8e0',1,.3,.95,5)
    b.rock((0,10,0),(2.5,2.9,2.5),OB,'d8ccd0',2,.15,.95,9);[flow(b,[(np.cos(a)*3.8*np.cos(t),10+np.sin(a)*3.8,np.cos(a)*3.8*np.sin(t)) for a in np.linspace(0,6.283,22)],.13,T[k][1],1.7,4) for k,t in enumerate((0,.785,1.571,2.356))]
    b.save('kn_circle',5,14,split=5.)
def shrine():
    b=B(8)
    with b.collide():
        for k in range(4): b.prism([(np.cos(a)*(25-k*4.4),np.sin(a)*(25-k*4.4)) for a in np.arange(6)*np.pi/3+(k%2)*.12],-3 if k==0 else k*1.3-.1,(k+1)*1.3,OB if k%2 else BA,'d8ccd0' if k%2 else BST)
        for k in range(6): a=k*np.pi/3+.3;d=np.array([np.cos(a),0,np.sin(a)]);tube(b,[d*15+[0,1,0],d*17+[0,14,0],d*12.5+[0,27,0],d*4+[0,35,0]],[(2.2,1.3),(2.0,1.2),(1.3,.8),.05],OB,'e0d4d8',5,4,smooth=False)
    for k in range(6): a=k*np.pi/3+.3;d=np.array([np.cos(a),0,np.sin(a)]);flow(b,catm([d*13.6+[0,5,0],d*15.2+[0,14,0],d*11.2+[0,26,0],d*3.6+[0,34,0]],5),.2,FIRE,1.6)
    b.rock((0,15.5,0),(3.2,5.2,3.2),PT,'ff9430',2,.12,.95,6,emit=1.6);b.loft([((0,8.4,0),.02,.02),((0,15.5,0),4.4,4.4),((0,22.6,0),.02,.02)],PT,FIRE,8,smooth=False,kind='e',emit=1.0,cap=False);b.mark('lava',(0,15,0));b.mark('lava',(0,8,6));b.flame((0,5.2,0),3.4,6.5)
    with b.far(): ring8(b,25,20,-3,4.6,BA,BST,6);[tube(b,[(np.cos(a)*15,1,np.sin(a)*15),(np.cos(a)*17,14,np.sin(a)*17),(np.cos(a)*12.5,27,np.sin(a)*12.5),(np.cos(a)*4,35,np.sin(a)*4)],[2.,1.9,1.2,.05],OB,'e0d4d8',4,smooth=False) for a in np.arange(6)*np.pi/3+.3];b.rock((0,15.5,0),(3.4,5.6,3.4),PT,'ff9430',1,.12,.95,4,emit=1.6)
    b.save('kn_shrine',5,14,split=5.)
def kn_stele():
    """a leaning stone with something cut into it that somebody wanted remembered"""
    b=B(92);r=b.r
    with b.collide(): b.loft([((0,-.5,0),.62,.20),((.02,.9,.03),.58,.17),((-.03,1.9,.09),.50,.15),((.10,2.45,.13),.30,.11),((.22,2.72,.15),.05,.04)],BA,BST,7,smooth=False,sq=.8);[b.rock((np.cos(a)*.7,.05,np.sin(a)*.45),(.30+.1*r.random(),.22,.26),BA,BST,2,.2,.6,5) for a in np.arange(5)*1.257]
    for i in range(7): # lines of a hand that pressed hard
        y=2.02-i*.205;w=.40-.02*abs(i-3)-(.10 if i==0 else 0);x=-w
        while x<w-.03:
            q=.035+.075*r.random();z=.235-.028*(y-.9)*0+.02;b.box((x+q/2,y,z),(q,.018 if r.random()<.6 else .075,.03),PT,HOT,0,emit=1.9);r.random()<.4 and b.box((x+q/2,y-.045,z),(.016,.075,.03),PT,HOT,0,emit=1.9);x+=q+.03+(.07 if r.random()<.22 else 0)
    b.mark('tale',(0,1.3,.3));b.save('kn_stele',.8,16)
def ore_heart(): __import__('nature').ore('ore_heart',75,'ffb030',1.5)
if __name__=='__main__': run([bowl_,vent,fgate,hall,smith,anvil,circle,shrine,kn_stele,ore_heart])
