"""Settlements of the wide world: seven ways of building, five pieces of each. hm_<way>_00 small house, 01 tall house or shop, 02 the big one, 03 what stands in the middle of the square, 04 stall or yard.
Fronts face +z. zones.py says which zone builds which way; wilds.gd lays out the streets."""
from ruins import *
S=np.sin;C_=np.cos;PI=np.pi
WAYS=['down','north','sand','lamp','kiln','glow','steppe']
def cr(a,b,t): return tuple(np.array(a)*(1-t)+np.array(b)*t)
def gable(b,w,d,y,rise,ov,zov,layer,tint,sag=.35,th=.30,pw=1.3,n=5,nz=6,tip=0.,ridge=None,c=(0,0),ry=0.):
    """a roof with a dip in its back and a lift at its eaves; the ridge runs along z. y = top of the walls"""
    X=w/2+ov;k=(1-(w/2)/X)**pw
    with b.at((c[0],0,c[1]),(0,ry,0)):
        f=lambda s,u:(s*X,y+rise*((1-abs(s))**pw-k)/(1-k)+.05-sag*(1-(2*u-1)**2)*(1-abs(s)*.6)+tip*abs(2*u-1)**3*(1-abs(s)*.7),(u-.5)*(d+2*zov))
        for sg in(-1,1):
            G=[[f(sg*i/n,j/nz) for j in range(nz+1)] for i in range(n+1)];T=[];U=[];q=.42
            for i in range(n):
                for j in range(nz):
                    a,e,g,h=G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j];L=[(j*(d+2*zov)/nz*q,i*rise/n*1.3*q),((j+1)*(d+2*zov)/nz*q,i*rise/n*1.3*q),((j+1)*(d+2*zov)/nz*q,(i+1)*rise/n*1.3*q),(j*(d+2*zov)/nz*q,(i+1)*rise/n*1.3*q)]
                    t=[(a,e,g),(a,g,h)];u=[(L[0],L[1],L[2]),(L[0],L[2],L[3])]
                    for tt,uu in zip(t,u):
                        nn=np.cross(np.subtract(tt[1],tt[0]),np.subtract(tt[2],tt[0]));fl=nn[1]<0;T.append(tt[::-1] if fl else tt);U.append(uu[::-1] if fl else uu)
            b.tri(T,None,U,layer,tint);D=[[(p[0],p[1]-th,p[2]) for p in t[::-1]] for t in T];b.tri(D,None,None,'planks','a88464')
            for j in(0,nz): # the cut ends
                for i in range(n): a,e=G[i][j],G[i+1][j];b.poly([a,e,(e[0],e[1]-th,e[2]),(a[0],a[1]-th,a[2]),*[(p[0],p[1],p[2]-(.02 if j else -.02)) for p in(a,e,(e[0],e[1]-th,e[2]),(a[0],a[1]-th,a[2]))]],[(0,1,2,3),(4,5,6,7)],layer,tint)
            for j in range(nz): a,e=G[n][j],G[n][j+1];b.poly([a,e,(e[0],e[1]-th,e[2]),(a[0],a[1]-th,a[2]),*[(p[0]-sg*.02,p[1],p[2]) for p in(a,e,(e[0],e[1]-th,e[2]),(a[0],a[1]-th,a[2]))]],[(0,1,2,3),(4,5,6,7)],layer,tint)
        if ridge: b.loft([(tuple(np.array(f(0,j/nz))+[0,.05,0]),.20,.16) for j in range(nz+1)],ridge[0],ridge[1],6)
        return f
def ends(b,w,d,y,rise,ov,layer,tint,pw=1.3,ry=0.,c=(0,0)): # the walls under the gables
    X=w/2+ov;k=(1-(w/2)/X)**pw;P=[(-w/2,y-.1)]+[(s*X,y+rise*((1-abs(s))**pw-k)/(1-k)-.22) for s in np.linspace(-(w/2)/X,(w/2)/X,9)]+[(w/2,y-.1)]
    with b.at((c[0],0,c[1]),(0,ry,0)):
        for z in(-d/2+.12,d/2-.12):
            with b.at((0,0,z)): 
                for i in range(1,len(P)-2): b.extr([(P[i][0],y-.1),(P[i+1][0],y-.1),P[i+1],P[i]],.24,layer,tint)
def window(b,x,y,z,w,h,ry=0.,frame='a07450',glow='ffcf86',e=1.0,arch=False,bars=True,shut=None,box=None):
    with b.at((x,y,z),(0,ry,0)):
        if arch: b.loft([((0,-h/2,.04),w/2+.10,.07),((0,h*.15,.04),w/2+.10,.07),((0,h*.40,.04),w*.38+.08,.07),((0,h/2+.10,.04),.12,.07)],'planks',frame,4,smooth=False,phase=PI/4)
        b.box((0,0,.05),(w+.24,h+.24,.16),'planks',frame,.03);b.box((0,0,.12),(w,h,.06),'paint',glow,.0,emit=e)
        if bars: b.box((0,0,.16),(.07,h,.05),'planks',frame);b.box((0,h*.08,.16),(w,.07,.05),'planks',frame)
        b.box((0,-h/2-.14,.14),(w+.4,.10,.30),'planks',frame,.02)
        if shut:
            for s in(-1,1): b.box((s*(w*.5+.12+w*.25),0,.10),(w*.48,h+.12,.07),'planks',shut,.02)
        if box:
            b.box((0,-h/2-.30,.32),(w+.2,.22,.26),'planks',frame,.03);r=b.r
            for i in range(7): b.rock((-w/2+i*w/6,-h/2-.12+.05*r.random(),.34),(.13,.12,.13),'forest',['5c8a3c','d85a6a','f0b8c8','e8c050','5c8a3c'][(i+box)%5],1,.2,.6,3)
def door(b,x,y,z,w=1.1,h=2.1,ry=0.,tint='b87848',frame='8a6448',arch=True,lamp=True):
    with b.at((x,y,z),(0,ry,0)):
        b.box((0,h/2,.04),(w+.40,h+.22,.22),'planks',frame,.04);b.box((0,h/2,.14),(w,h,.10),'planks',tint,.02)
        for k in(.28,.78): b.box((0,h*k,.20),(w*.92,.09,.04),'hellsteel','4a4640')
        b.lathe([(.01,-.05),(.06,0),(.01,.05)],'gold','e0b050',6,(w*.33,h*.48,.24));b.box((0,.0,.55),(w+.7,.22,1.0),'cobble','b8b0a0',.05)
        if lamp: lantern(b,(w/2+.42,h*.86,.32),.16)
def lantern(b,p,k=.18,tint='ffcf80',name='warm',e=2.0):
    x,y,z=p;b.lathe([(.55*k,-1.2*k),(.9*k,-.9*k),(.9*k,.9*k),(.55*k,1.2*k)],'paint',tint,6,p,smooth=False,emit=e);b.lathe([(1.2*k,1.1*k),(.7*k,1.7*k),(.1*k,2.2*k)],'hellsteel','4a4238',6,p,smooth=False);b.lathe([(1.0*k,-1.4*k),(1.05*k,-1.1*k)],'hellsteel','4a4238',6,p,smooth=False);b.mark(name,(x,y,z+.3))
def chimney(b,x,z,y0,y1,w=.9,layer='cobble',tint='b0a698'):
    b.loft([((x,y0,z),w*.62,w*.62),((x,(y0+y1)/2,z),w*.52,w*.52),((x,y1,z),w*.46,w*.46)],layer,tint,4,smooth=False,phase=PI/4);b.box((x,y1+.08,z),(w*.95,.20,w*.95),layer,tint,.05)
    for s in(-1,1): b.lathe([(.15,0),(.17,.35),(.13,.38)],'rooftile','c0704c',8,(x+s*w*.2,y1+.16,z))
def base(b,w,d,h=.7,layer='cobble',tint='b4aa9a',out=.18): b.box((0,h/2-1.6,0),(w+out*2,h+3.2,d+out*2),layer,tint,.10)
def beams(b,w,d,y0,y1,tint='6a4a32',n=3,z=1,braces=True,t=.22):
    for s in(-1,1):
        Z=s*(d/2+.03)
        for i in range(n+1): b.box((-w/2+w*i/n,(y0+y1)/2,Z),(t,y1-y0,.16),'planks',tint,.02)
        for y in(y0+t/2,y1-t/2): b.box((0,y,Z),(w+.2,t,.17),'planks',tint,.02)
        if braces:
            for q in(0,n-1): a=(-w/2+w*q/n,y0+.2);e=(-w/2+w*(q+1)/n,y1-.2);(a,e)=((a,e) if q else ((e[0],a[1]),(a[0],e[1])));b.loft([((a[0],a[1],Z),.11,.07),((e[0],e[1],Z),.11,.07)],'planks',tint,4,smooth=False,phase=PI/4)
        X=s*(w/2+.03)
        for i in range(1,4): b.box((X,(y0+y1)/2,-d/2+d*i/4),(.16,y1-y0,t),'planks',tint,.02)
        for y in(y0+t/2,y1-t/2): b.box((X,y,0),(.17,t,d+.2),'planks',tint,.02)
def bush(b,p,k,c='5c8a3c',fl=None):
    b.rock(p,(k,k*.8,k),'forest',c,2,.3,.5,4)
    if fl:
        for i in range(9): a=b.r.random()*6.28;e=b.r.random()*1.2;b.rock((p[0]+k*.92*C_(a)*C_(e),p[1]+k*.74*S(e),p[2]+k*.92*S(a)*C_(e)),(.10*k+.04,)*3,'forest',fl,1,.2,.6,2)
def barrel(b,p,k=1.): b.lathe([(.30*k,0),(.38*k,.28*k),(.38*k,.52*k),(.30*k,.82*k)],'planks','8a6240',10,p);[b.lathe([(r*k+.012,y*k),(r*k+.012,(y+.06)*k)],'hellsteel','6a655c',10,p,cap=False) for r,y in((.345,.14),(.35,.60))]
def crate(b,p,k=.7,ry=0,t='a07a4c'):
    with b.at(p,(0,ry,0)):
        b.box((0,k/2,0),(k,k,k),'planks',t,.02)
        for s in(-1,1): b.box((s*k*.46,k/2,0),(.09*k,k*1.03,k*1.05),'planks','7a5836',.01)
def awning(b,x,y,z,w,dp,drop,t1,t2,ry=0,n=8,posts=True):
    with b.at((x,y,z),(0,ry,0)):
        for i in range(n):
            u0,u1=-w/2+w*i/n,-w/2+w*(i+1)/n;t=[t1,t2][i%2];Q=[[(u,-drop*(v**1.4),dp*v) for u in(u0,u1)] for v in(0,.35,.7,1.)]+[[(u,-drop-.28,dp+.02) for u in(u0,u1)]]
            for k in range(4): a,e=Q[k];f,g=Q[k+1];T=[(a,f,g),(a,g,e)];b.tri(T,None,None,'fabric',t);b.tri([x_[::-1] for x_ in T],None,None,'fabric',t)
        if posts:
            for s in(-1,1): b.cyl((s*(w/2-.1),-drop,dp-.08),(s*(w/2-.1),-y,dp-.08),.07,layer='planks',tint='7a5a3c',n=6)
def goods(b,x,y,z,w,n,cols,seed=1):
    r=np.random.default_rng(seed)
    for i in range(n):
        X=x-w/2+w*(i+.5)/n;b.box((X,y+.10,z),(w/n*.86,.20,.62),'planks','a88858',.02)
        for k in range(9): b.rock((X+(k%3-1)*w/n*.24,y+.24+.05*r.random(),z+(k//3-1)*.17),(.09,.085,.09),'paint',cols[i%len(cols)],1,.1,1.,1,smooth=True)
def finish(b,name,ao=3.,g=.55): b.farv=coarse(b,g);b.save(name,ao,14)
def sign(b,x,y,z,tint,kind=0):
    b.box((x,y+.62,z+.55),(.09,.09,1.3),'hellsteel','4a4640');b.box((x,y,z+.75),(.10,.95,.95),'planks','8a6240',.06);b.box((x,y,z+.75),(.14,.72,.72),'paint',tint,.05);b.lathe([(.01,-.18),(.2,-.05),(.2,.1),(.01,.2)],'gold','ffe0a0',8,(x,y,z+.75))
# ---------------------------------------------------------------- 1. the downs: cream plaster, black timber, thatch like a loaf
def down(i):
    b=B(1000+i);P='f0e2c4';T='9a6a48';TH='f8dca0'
    if i==0:
        with b.collide(): base(b,7.4,6.2);b.box((0,1.95,0),(7.2,2.7,6.0),'plaster',P,.12);ends(b,7.2,6.,3.2,3.6,.9,'plaster',P);gable(b,7.2,6.,3.2,3.6,.9,.8,'thatch',TH,.45,.5,1.15,ridge=('thatch','d8b070'))
        beams(b,7.2,6.,.7,3.2,T,4);door(b,-.9,.7,3.02,tint='70b8a0');window(b,1.7,2.1,3.02,1.1,1.1,shut='80c4ac',box=1);window(b,-2.7,2.1,3.02,.8,1.0,box=3);window(b,0,4.6,3.02,.9,.9)
        for s in(-1,1): window(b,s*3.62,2.1,.6*s,1.1,1.1,90*s,shut='80c4ac')
        chimney(b,2.5,-1.6,3,7.6);bush(b,(3.0,.35,3.7),.62,'5c8a3c','f0a0b8');bush(b,(-3.4,.3,3.6),.5,'6a943c','f4e0a0');barrel(b,(3.9,-.1,1.9))
    elif i==1:
        with b.collide():
            base(b,7.,7.4);b.box((0,2.1,0),(6.8,3.,7.2),'cobble','c4b8a4',.10);b.box((0,5.0,0),(7.8,2.9,8.2),'plaster',P,.12);ends(b,7.8,8.2,6.4,4.2,.9,'plaster',P);gable(b,7.8,8.2,6.4,4.2,.9,.9,'thatch',TH,.5,.5,1.15,ridge=('thatch','d8b070'))
        beams(b,7.8,8.2,3.6,6.4,T,5)
        for s in(-1,1):
            for z in(-3,-1,1,3): b.box((s*3.7,3.4,z),(.5,.3,.3),'planks',T,.03)
        door(b,1.6,.7,3.62,1.3,2.3,tint='e06050');window(b,-1.5,2.3,3.62,2.2,1.3,box=2);[window(b,x,5.1,4.12,1.0,1.2,shut='e06050') for x in(-2.4,0,2.4)];window(b,0,7.9,4.12,1.1,1.1)
        [window(b,s*3.92,5.1,z,1.0,1.2,90*s) for s in(-1,1) for z in(-2,1.6)];sign(b,3.2,3.7,3.7,'c8503c');awning(b,-1.5,3.5,3.65,3.,1.5,.6,'c8503c','f0e4cc',posts=False);goods(b,-1.5,.95,4.7,2.6,3,['d8483c','e8b048','7aa83c']);b.box((-1.5,.75,4.7),(2.7,.12,.8),'planks','8a6240');[b.box((-1.5+s*1.2,.3,4.7),(.12,.9,.7),'planks','7a5836') for s in(-1,1)];chimney(b,-2.6,-2.2,6,11.4,1.0);barrel(b,(3.0,-.1,4.6));barrel(b,(3.8,-.1,4.2),.9)
    elif i==2: # the inn: an L with a turret
        with b.collide():
            base(b,14.2,8.4);b.box((0,2.1,0),(14.,3.,8.2),'cobble','c4b8a4',.12)
            b.box((0,5.,0),(14.8,2.9,9.),'plaster',P,.12)
            with b.at((0,0,0),(0,90,0)): ends(b,9.,14.8,6.4,5.,1.,'plaster',P);gable(b,9.,14.8,6.4,5.,1.,.9,'thatch',TH,.6,.55,1.15,nz=9,ridge=('thatch','d8b070'))
            with b.at((3.6,0,4.2)): b.box((0,2.1,.6),(6.,3.,4.),'cobble','c4b8a4',.1);b.box((0,5.,.8),(6.6,2.9,4.6),'plaster',P,.1);ends(b,6.6,4.6,6.4,3.8,.8,'plaster',P,c=(0,.8));gable(b,6.6,6.4,6.4,3.8,.8,.7,'thatch',TH,.3,.5,1.15,c=(0,.2),ridge=('thatch','d8b070'))
            b.lathe([(2.4,-1.5),(2.3,9.2),(2.6,9.4)],'cobble','c4b8a4',10,(-6.2,0,4.0),smooth=False);b.lathe([(3.2,9.1),(2.2,11.4),(1.0,14.6),(.05,17.4)],'thatch',TH,12,(-6.2,0,4.0))
        beams(b,14.8,9.,3.6,6.4,T,8)
        with b.at((3.6,0,5.)): beams(b,6.6,4.6,3.6,6.4,T,4)
        door(b,-1.2,.7,4.12,1.6,2.5,tint='6c98c8');door(b,-2.8,.7,4.12,1.4,2.5,tint='6c98c8',lamp=False);window(b,3.6,2.2,6.9,2.4,1.4,box=4);[window(b,x,5.1,7.42,1.0,1.2,shut='6c98c8') for x in(2.2,5.)];[window(b,x,5.1,4.52,1.,1.2,shut='6c98c8') for x in(-3.4,-1.2)];window(b,3.6,8.,7.4,1.,1.)
        [window(b,-6.2+2.38*S(a),y,4.+2.38*C_(a),.7,1.2,np.degrees(a),bars=True) for a,y in((.2,2.6),(-.9,5.2),(.3,7.7),(-1.6,7.6))];[window(b,s*7.42,5.1,z,1.,1.2,90*s) for s in(-1,1) for z in(-2,1)];chimney(b,1.,-3.,6,14.,1.3);chimney(b,-4.6,-2.,7,13.4,1.);sign(b,.4,3.8,4.3,'3c6a9a');lantern(b,(-4.1,3.1,4.6),.22)
        for x in(-1.,1.): barrel(b,(8.0,-.1,x+1.5))
        b.box((-2.,.45,7.2),(3.4,.12,.9),'planks','9a7048',.03);[b.box((-2.+s*1.4,.1,7.2),(.14,.9,.7),'planks','7a5836') for s in(-1,1)];[b.box((-2.,.25,7.2+s*.9),(3.4,.1,.36),'planks','9a7048',.03) for s in(-1,1)]
    elif i==3: # the well, under a tree's worth of flowers
        with b.collide(): b.lathe([(4.2,-1),(4.2,.18),(3.9,.24)],'pavers','c8bea8',16,smooth=False);b.lathe([(1.5,.2),(1.5,1.1),(1.7,1.12),(1.7,1.3),(1.15,1.3),(1.15,.5)],'cobble','b8ae9c',12,smooth=False,cap=False)
        b.lathe([(1.15,.75),(.01,.76)],'paint','2a5a6a',12);[b.box((s*1.5,2.1,0),(.22,2.4,.22),'planks',T,.03) for s in(-1,1)];b.cyl((-1.5,2.5,0),(1.5,2.5,0),.12,layer='planks',tint='8a6240');b.cyl((0,2.5,0),(0,1.6,0),.02,layer='thatch',n=4);b.lathe([(.16,0),(.22,.34),(.18,.32)],'planks','8a6240',8,(0,1.3,0))
        with b.at((0,0,0),(0,90,0)): gable(b,2.2,3.4,3.3,1.5,.5,.4,'thatch',TH,.12,.25,1.1,n=3,nz=4)
        [bush(b,(3.2*C_(a),.4,3.2*S(a)),.5,'5c8a3c',['f0a0b8','f4e0a0','c8a0f0'][q%3]) for q,a in enumerate(np.arange(8)*PI/4+.4)];lantern(b,(1.5,3.0,.35),.2)
    else: stall(b,'c8503c','f4e8d0','7a5a3c',['d8483c','e8b048','7aa83c','c86a9a'])
    finish(b,f'hm_down_{i:02d}')
def cr3(h): return '%02x%02x%02x'%tuple(min(255,int(int(h[i:i+2],16)*.45+150)) for i in(0,2,4)) # planks come out dark: lighter wood where people stand close
def stall(b,t1,t2,wood,cols,thick=.10):
    for x in(-1.9,1.9):
        for z in(-1.1,1.1): b.cyl((x,-1,z),(x,2.5 if z>0 else 3.0,z),thick,layer='planks',tint=cr3(wood),n=6)
    awning(b,0,3.05,-1.2,4.4,2.9,.75,t1,t2,n=10,posts=False)
    with b.collide(): b.box((0,.45,.7),(3.9,1.1,.9),'planks',cr3(wood),.04)
    goods(b,0,1.0,.7,3.7,5,cols,3);crate(b,(2.9,-.05,.4),.7,20);crate(b,(3.0,.63,.4),.5,50);crate(b,(-2.7,-.05,-.4),.62,-15);b.lathe([(.34,0),(.42,.35),(.3,.62),(.16,.7)],'fabric','c8b48c',8,(-2.6,-.05,.7));lantern(b,(0,2.35,1.4),.17,name='stall');b.box((0,1.2,-1.1),(3.9,2.2,.08),'planks',wood,.02)
# ---------------------------------------------------------------- 2. the north: long halls, dragon heads, grass on the roof
def north(i):
    b=B(1100+i);W='c89464';D='8a6444';G='9ab860'
    def beasts(w,d,y,rise,zov,k=1.):
        for s in(-1,1): z=s*(d/2+zov);P=[(0,y+rise-.2,z-s*.6),(0,y+rise+.9*k,z+s*.4),(0,y+rise+1.9*k,z+s*.5),(0,y+rise+2.3*k,z+s*1.1),(0,y+rise+2.1*k,z+s*1.7)];b.loft([(p,r*k,r*k*.7) for p,r in zip(P,(.34,.34,.30,.32,.10))],'planks',D,7);b.loft([((0,y+rise+2.45*k,z+s*.85),.10*k,.10*k),((0,y+rise+3.1*k,z+s*.35),.02,.02)],'marble','e8dcc4',5)
    def logs(w,d,y0,y1):
        n=int((y1-y0)/.42)
        for q in range(n):
            y=y0+.21+q*.42;t=['d8a470','c89464','e4b27c'][q%3]
            for s in(-1,1): b.loft([((-w/2-.35,y,s*d/2),.23,.23),((w/2+.35,y,s*d/2),.23,.23)],'planks',t,6);b.loft([((s*w/2,y+.1,-d/2-.35),.23,.23),((s*w/2,y+.1,d/2+.35),.23,.23)],'planks',t,6)
    if i in(0,1,2):
        w,d,h,rise=[(6.2,8.,2.6,4.4),(6.6,7.4,5.2,5.0),(10.,19.,3.8,8.)][i]
        with b.collide(): base(b,w,d,.8,'mossrock','a8a498',.35);b.box((0,.8+h/2,0),(w-.1,h,d-.1),'planks',W);ends(b,w,d,.8+h,rise,1.3,'planks','d0a070',1.05);gable(b,w,d,.8+h,rise,1.3,1.2,'grass' if i!=1 else 'shingle',G if i!=1 else '6a5a4c',.5,.4,1.05,nz=6 if i<2 else 11,tip=.5,ridge=('planks',D))
        logs(w,d,.8,.8+h);beasts(w,d,.8+h,rise,1.2,[.8,.9,1.5][i]);F=d/2+.24
        for s in(-1,1): # barge boards
            for sg in(-1,1): X=w/2+1.3;b.loft([((sg*X*u,.8+h+rise*((1-u)**1.05-(1-w/2/X)**1.05)/(1-(1-w/2/X)**1.05)+.18+.5*(1-u*.7),s*(d/2+1.25)),.10,.26) for u in(0,.25,.5,.75,1.)],'planks','f05c4c' if i else '5ca4bc',4,smooth=False,phase=PI/4)
        door(b,0,.8,F,1.4 if i<2 else 2.2,2.2 if i<2 else 3.,tint='f06050' if i else '5ca4bc',frame=D);[window(b,x,2.3,F,.8,.9,frame=D) for x in((-1.9,1.9) if i<2 else (-3.2,3.2))];window(b,0,.8+h+rise*.32,F-.1,.9 if i<2 else 1.6,1. if i<2 else 1.8,frame=D)
        [window(b,s*(w/2+.2),2.3,z,.8,.9,90*s,frame=D) for s in(-1,1) for z in(np.linspace(-d*.3,d*.3,2 if i<2 else 5))]
        if i==1: [window(b,x,4.9,F,.9,1.,frame=D,shut='a83c34') for x in(-1.7,1.7)];sign(b,2.2,3.6,F,'3c6a7a')
        chimney(b,0,-d*.22,.8+h+rise*.6,.8+h+rise+1.4,1.1,'mossrock','a8a498')
        for q in range(9): b.cyl((w/2+.9,.2+.26*(q//4)+.0,-d/2+1.+.27*(q%4)+.13*(q//4%2)),(w/2+2.0,.2+.26*(q//4),-d/2+1.+.27*(q%4)+.13*(q//4%2)),.13,layer='planks',tint=['a88058','946e4a'][q%2],n=7)
        if i==2:
            for s in(-1,1):
                for q in range(4): b.lathe([(.75,-.10),(.72,.06),(.2,.2),(.05,.22)],'planks',['a83c34','e8d8b0','3c6a7a','e0b050'][q],14,(0,0,0)) if False else None
                b.cyl((s*4.2,-1,F+1.7),(s*4.2,3.0,F+1.7),.16,layer='planks',tint=D,n=7);b.lathe([(.25,0),(.6,.35),(.66,.6),(.5,.62)],'hellsteel','6a655c',9,(s*4.2,3.0,F+1.7));b.flame((s*4.2,3.4,F+1.7),.8,1.5);b.mark('fire',(s*4.2,3.9,F+1.9))
    elif i==3: # a carved post, and the fire that is never let out
        with b.collide(): b.lathe([(4.4,-1),(4.4,.2),(4.2,.26)],'mossrock','a8a498',12,smooth=False);b.loft([((0,0,-1.6),.75,.7),((0,3,-1.6),.68,.62),((0,6,-1.6),.60,.55),((0,8.4,-1.6),.5,.46)],'planks',W,8)
        for q in range(3):
            y=1.8+q*2.2
            for s in(-1,1): b.rock((s*.30,y+.5,-1.0),(.17,.13,.12),'paint','ffd070',1,emit=1.1);b.loft([((s*.5,y+.8,-1.4),.18,.18),((s*1.5,y+1.3,-1.4),.10,.10),((s*1.8,y+2.,-1.4),.02,.02)],'marble','e8dcc4',5)
            b.box((0,y-.1,-1.0),(.9,.22,.3),'planks','a83c34',.05)
        for s in(-1,1): b.loft([((s*.3,8.2,-1.6),.3,.2),((s*1.6,9.2,-1.6),.24,.12),((s*3.1,8.9,-1.6),.05,.04)],'planks','3c6a7a',6)
        for q in range(11): a=2*PI*q/11;b.rock((1.3*C_(a),.4,1.5+1.3*S(a)),(.33,.3,.33),'mossrock','a8a498',1)
        for q in range(5): a=q*1.26;b.cyl((.8*C_(a),.3,1.5+.8*S(a)),(0,1.1,1.5),.12,layer='planks',tint='3a2a20',n=6)
        b.flame((0,.4,1.5),1.5,2.4);b.mark('fire',(0,1.6,1.5))
    else:
        for x in(-2,2): b.cyl((x,-1,0),(x,3.,0),.14,layer='planks',tint=D,n=6);b.cyl((x*.5,-1,1.6),(x*.5,2.2,1.6),.1,layer='planks',tint=D,n=6)
        b.cyl((-2.3,2.9,0),(2.3,2.9,0),.11,layer='planks',tint=W,n=6)
        for q in range(9): x=-1.9+q*.47;b.loft([((x,2.85,0),.05,.03),((x,2.5,.03),.13,.05),((x,2.0,.05),.10,.04),((x,1.8,.05),.14,.02)],'brushed',['b8c4cc','c8b8a8'][q%2],6)
        with b.collide(): b.box((0,.5,-1.6),(3.4,1.2,.9),'planks',W,.05)
        barrel(b,(2.6,-.1,-1.4));barrel(b,(2.9,-.1,-.5),.85);crate(b,(-2.6,-.1,-1.5),.8,12);lantern(b,(-1.6,1.35,-1.5),.16,name='stall')
    finish(b,f'hm_north_{i:02d}')
# ---------------------------------------------------------------- 3. the sand: thick mud walls, blue domes, shade wherever it can be got
def sand(i):
    b=B(1200+i);P='e8c898';Q='dcb684';BL='4cb0c8'
    def bx(x,z,w,d,h,t=P): b.loft([((x,-2.5,z),w*.72,d*.72),((x,h*.5,z),w*.695,d*.695),((x,h,z),w*.67,d*.67)],'plaster',t,4,smooth=False,phase=PI/4);b.box((x,h+.18,z),(w*.99,.55,d*.99),'plaster',t,.14);b.box((x,h+.30,z),(w*.80,.44,d*.80),'sand','e0c090')
    def dome(x,y,z,R,t=BL): b.lathe([(R*1.02,y),(R*1.02,y+R*.18),(R,y+R*.2),(R*1.04,y+R*.5),(R*.84,y+R*.92),(R*.45,y+R*1.22),(R*.10,y+R*1.42),(.05,y+R*1.6)],'tile',t,16,(x,0,z));b.lathe([(.05,0),(.18,.2),(.05,.42),(.12,.56),(.02,1.0)],'gold','f0c868',8,(x,y+R*1.55,z))
    def poles(x,z,w,y,n,f=1):
        for k in range(n): X=x-w/2+w*(k+.5)/n;b.cyl((X,y,z-.2*f),(X,y,z+.65*f),.09,layer='planks',tint='7a5638',n=6)
    if i==0:
        with b.collide(): bx(0,0,7.,6.4,3.6);bx(2.,-1.2,3.2,3.4,5.8,Q)
        dome(-1.4,3.9,-.4,1.5);poles(0,3.2,5.4,3.0,6);door(b,-1.2,.2,3.12,1.2,2.2,tint=BL,frame='c89460');window(b,1.6,1.9,3.1,.8,1.,frame='c89460',arch=True);window(b,2.,4.9,.52,.7,.9,frame='c89460',arch=True);awning(b,-1.2,3.,3.15,2.8,1.7,.5,'d8703c','f4e4c4',posts=True);b.lathe([(.25,0),(.42,.4),(.36,.8),(.18,.95),(.24,1.05)],'rooftile','c87a50',10,(1.2,-.05,3.9));b.lathe([(.2,0),(.32,.3),(.14,.7),(.2,.78)],'rooftile','b86a44',10,(2.0,-.05,3.7))
        [window(b,s*3.3,2.,.8,.7,.9,90*s,frame='c89460',arch=True) for s in(-1,1)]
    elif i==1: # with a tower that drinks the wind
        with b.collide(): bx(0,0,7.4,7.,6.2);bx(-2.,-2.,2.8,2.8,11.,Q)
        for s in range(4):
            with b.at((-2,0,-2),(0,s*90,0)): [b.box((x,9.6,1.0),(.34,2.2,.1),'paint','2a1c14') for x in(-.55,0,.55)]
        poles(0,3.5,6.,5.6,7);poles(0,3.5,6.,2.9,7);door(b,1.6,.2,3.42,1.3,2.3,tint='e87850',frame='c89460');[window(b,x,4.5,3.3,.8,1.2,frame='c89460',arch=True) for x in(-2.,0,2.)];window(b,-1.6,1.9,3.42,1.6,1.1,frame='c89460');awning(b,-1.4,3.,3.45,3.6,2.1,.7,'d8a03c','a84c34');goods(b,-1.4,.9,4.6,3.,4,['e0a040','c85a3c','8a5a9a','e8d8a0']);b.box((-1.4,.4,4.6),(3.1,1.,.8),'planks','9a7048',.03);awning(b,1.6,7.4,1.8,3.4,2.,.3,'d8703c','f4e4c4',posts=False);[b.cyl((1.6+s*1.6,6.3,3.6),(1.6+s*1.6,7.2,3.6),.06,layer='planks',tint='7a5638',n=5) for s in(-1,1)];stairs(b,(4.6,0,3.),0,1.1,3.2,4.4,9,'plaster',Q);sign(b,3.,3.1,3.5,BL)
    elif i==2: # the bathhouse: three domes and an arcade
        with b.collide():
            bx(0,-1.,15.,10.,5.);bx(-5.6,-1.6,3.4,3.4,11.5,Q);b.box((0,-.6,6.),(15.4,1.6,4.4),'pavers','d8c4a0',.08)
            for k in range(6): b.lathe([(.5,0),(.38,.2),(.34,3.),(.55,3.4)],'marble','f0e4cc',10,(-6.5+k*2.6,.2,7.4))
            b.box((0,4.4,6.),(14.8,.9,4.),'plaster',P,.12)
        for k in range(5): b.loft([((-6.2+k*2.6,3.6,7.4),.10,.22),((-5.85+k*2.6,4.0,7.4),.12,.22),((-5.2+k*2.6,4.2,7.4),.10,.22),((-4.55+k*2.6,4.0,7.4),.12,.22),((-4.2+k*2.6,3.6,7.4),.10,.22)],'plaster',P,4)
        dome(1.4,5.4,-1.,3.);dome(5.6,5.2,.6,1.5,'d8a03c');dome(5.6,5.2,-3.6,1.5,'d8a03c');dome(-5.6,11.8,-1.6,1.7);door(b,0,.25,3.95,2.,3.,tint=BL,frame='c8a050');[window(b,x,2.3,3.95,1.,1.6,frame='c8a050',arch=True) for x in(-4.4,-2.2,2.6,4.8)];[window(b,-5.6+1.6*S(a),9.6,-1.6+1.6*C_(a),.6,1.4,np.degrees(a),frame='c89460',arch=True) for a in(0,PI/2,PI,-PI/2)];[lantern(b,(-3.9+k*2.6*1.5,3.2,6.),.22) for k in range(3)];[window(b,s*7.4,2.4,z,.8,1.2,90*s,frame='c89460',arch=True) for s in(-1,1) for z in(-3.4,-.6)]
    elif i==3: # shade and water
        with b.collide(): b.lathe([(4.6,-1),(4.6,.3),(4.3,.36)],'pavers','d8c4a0',8,smooth=False);b.lathe([(3.,.3),(3.,1.0),(2.7,1.0),(2.7,.45),(.01,.45)],'tile',BL,8,smooth=False)
        b.lathe([(2.7,.80),(.01,.81)],'paint','3aa0b0',8,emit=.15);b.lathe([(.5,.4),(.3,1.2),(.25,2.2),(1.1,2.5),(1.15,2.62),(.2,2.5),(.12,3.2),(.3,3.5),(.05,3.9)],'marble','f0e4cc',12)
        for q in range(4): a=PI/4+q*PI/2;b.cyl((4.4*C_(a),0,4.4*S(a)),(4.4*C_(a),5.2,4.4*S(a)),.13,layer='planks',tint='8a6240',n=6)
        c=[(4.4*C_(PI/4+q*PI/2),5.2,4.4*S(PI/4+q*PI/2)) for q in range(4)]
        for q in range(4):
            a,e=c[q],c[(q+1)%4]
            for k in range(6): p0,p1=cr(a,e,k/6),cr(a,e,(k+1)/6);sg=lambda p,u:(p[0]*(1-u),p[1]+.9*u-.7*u*(1-u),p[2]*(1-u));t=['d8703c','f4e4c4'][k%2];[b.tri([f_,f_[::-1]],None,None,'fabric',t) for u in(0,.5) for f_ in([sg(p0,u),sg(p1,u),sg(p1,u+.5)],[sg(p0,u),sg(p1,u+.5),sg(p0,u+.5)])]
        lantern(b,(0,4.9,0),.3)
    else: stall(b,BL,'f4e4c4','8a6240',['e0a040','c85a3c','8a5a9a','e8d8a0'])
    finish(b,f'hm_sand_{i:02d}')
# ---------------------------------------------------------------- 4. the lantern country: stilts, red posts, roofs that turn up at the corners
def lamp(i):
    b=B(1300+i);W='8a5c44';R='f06450';P='f0e4d0';T='6c8ca8'
    def hip(w,d,y,rise,ov,t=T,c=(0,0),top=.18): # four sides, lifted corners
        X,Z=w/2+ov,d/2+ov;n=6;m=5
        with b.at((c[0],0,c[1])):
            for s in range(4):
                A=[(-X,Z),(X,Z),(X,-Z),(-X,-Z)];a,e=A[s],A[(s+1)%4];tw=lambda p:(p[0]*top+(0 if w<=d else np.sign(p[0])*(w-d)*.5*(1-top)),p[1]*top+(0 if d<=w else np.sign(p[1])*(d-w)*.5*(1-top)));a2,e2=tw(a),tw(e);G=[]
                for j in range(m+1):
                    v=j/m;row=[]
                    for q in range(n+1): u=q/n;ex=(1-v)**2*abs(2*u-1)**3;p=np.array(cr(a,e,u))*(1-v)+np.array(cr(a2,e2,u))*v;row.append((p[0]*(1+.05*ex),y-.35+rise*v**1.45+.75*ex,p[1]*(1+.05*ex)))
                    G.append(row)
                Tt=[];U=[];Ln=np.hypot(a[0]-e[0],a[1]-e[1])
                for j in range(m):
                    for q in range(n):
                        g=[G[j][q],G[j][q+1],G[j+1][q+1],G[j+1][q]];uv=[(q/n*Ln*.4,j*.42),((q+1)/n*Ln*.4,j*.42),((q+1)/n*Ln*.4,j*.42+.42),(q/n*Ln*.4,j*.42+.42)]
                        for k in((0,1,2),(0,2,3)):
                            tt=[g[x] for x in k];nn=np.cross(np.subtract(tt[1],tt[0]),np.subtract(tt[2],tt[0]));uu=[uv[x] for x in k]
                            if nn[1]<0: tt,uu=tt[::-1],uu[::-1]
                            Tt.append(tt);U.append(uu)
                b.tri(Tt,None,U,'slate',t);b.tri([[(p[0],p[1]-.16,p[2]) for p in x[::-1]] for x in Tt],None,None,'planks',R);b.loft([(tuple(np.array(G[j][0])+[0,.08,0]),.13,.13) for j in range(m+1)],'slate','4c6478',5);b.loft([(G[0][q],.10,.12) for q in range(n+1)],'planks',R,5)
            b.box((0,y-.35+rise+.1,0),(max(w-d,0)*.9+X*top*2+.3,.32,max(d-w,0)*.9+Z*top*2+.3),'slate','4c6478',.08)
    def frame(w,d,y0,y1,nx,nz):
        for s in(-1,1):
            for q in range(nx+1): b.box((-w/2+w*q/nx,(y0+y1)/2,s*d/2),(.20,y1-y0,.20),'planks',R,.03)
            for q in range(1,nz): b.box((s*w/2,(y0+y1)/2,-d/2+d*q/nz),(.20,y1-y0,.20),'planks',R,.03)
            b.box((0,y1-.12,s*d/2),(w+.5,.22,.24),'planks',W,.03);b.box((s*w/2,y1-.12,0),(.24,.22,d+.5),'planks',W,.03)
    def paper(x,y,z,w,h,ry=0.):
        with b.at((x,y,z),(0,ry,0)): b.box((0,0,.03),(w,h,.08),'paint','ffe0b0',emit=.75);[b.box((-w/2+w*q/4,0,.08),(.05,h,.05),'planks',W) for q in range(5)];[b.box((0,-h/2+h*q/3,.08),(w,.05,.05),'planks',W) for q in range(4)]
    def deck(w,d,y,rail=True):
        with b.collide(): b.box((0,y-.12,0),(w,.24,d),'planks','c89870',.03);[b.cyl((x,-2.5,z),(x,y-.1,z),.17,layer='planks',tint=W,n=7) for x in np.linspace(-w/2+.3,w/2-.3,4) for z in np.linspace(-d/2+.3,d/2-.3,3)]
        if rail:
            for s in(-1,1): b.box((s*w/2,y+.75,0),(.10,.10,d),'planks',R,.02);b.box((0,y+.75,-d/2),(w,.10,.10),'planks',R,.02) if s<0 else [b.box((k*(w/4+.6),y+.75,d/2),(w/2-1.2,.10,.10),'planks',R,.02) for k in(-1,1)]
            for x in np.linspace(-w/2,w/2,7):
                for z in(-d/2,d/2):
                    if not(z>0 and abs(x)<1.3): b.box((x,y+.38,z),(.12,.80,.12),'planks',R,.02)
    def paper_lamp(p,k=.3,t='ffa050'): b.lathe([(.5*k,-1.1*k),(1.*k,-.6*k),(1.1*k,0),(1.*k,.6*k),(.5*k,1.1*k)],'paint',t,9,p,emit=1.0);b.lathe([(.55*k,1.05*k),(.55*k,1.3*k)],'planks',W,8,p);b.cyl((p[0],p[1]-1.1*k,p[2]),(p[0],p[1]-2.*k,p[2]),.03,.07,'fabric','c84838',4);b.mark('warm',(p[0],p[1],p[2]+.3))
    if i in(0,1):
        w,d=[(6.,5.4),(6.4,6.)][i];deck(w+2.8,d+2.8,1.3)
        with b.collide(): b.box((0,2.75,0),(w,2.9,d),'plaster',P);i and b.box((0,6.1,0),(w-1.2,2.6,d-1.2),'plaster',P)
        frame(w,d,1.3,4.2,4,3);hip(w,d,4.2,2.5 if i==0 else 1.7,1.5,top=.18 if i==0 else .72)
        if i: frame(w-1.2,d-1.2,4.9,7.4,4,3);hip(w-1.2,d-1.2,7.4,2.6,1.4);[paper(x,6.4,(d-1.2)/2+.02,1.,1.3) for x in(-1.6,0,1.6)]
        door(b,0,1.3,d/2,1.3,2.2,tint='a8804c',frame=W,lamp=False);[paper(s*w*.32,2.9,d/2+.02,1.3,1.5) for s in(-1,1)];[paper(s*w/2+s*.02,2.9,z,1.3,1.5,90*s) for s in(-1,1) for z in(-1.2,1.2)];stairs(b,(0,0,d/2+3.0),0,1.8,1.3,1.8,5,'planks','c89870');[paper_lamp((s*(w/2+1.1),3.6,d/2+1.1),.32,['ffa050','ff8a6a'][i]) for s in(-1,1)]
        if i: b.box((2.6,2.6,d/2+1.3),(.12,2.0,.9),'fabric','c84838',.02)
    elif i==2: # the tea house: three roofs
        deck(15,12,1.5)
        with b.collide(): b.box((0,3.2,-.4),(11,3.4,8),'plaster',P);b.box((0,7.4,-.4),(8,3.,5.6),'plaster',P);b.box((0,11.2,-.4),(4.6,2.6,3.4),'plaster',P)
        with b.at((0,0,-.4)):
            frame(11,8,1.5,4.9,6,4);hip(11,8,4.9,2.1,1.9,top=.72);frame(8,5.6,5.9,8.9,5,3);hip(8,5.6,8.9,1.9,1.7,top=.70);frame(4.6,3.4,10.,12.5,3,2);hip(4.6,3.4,12.5,2.8,1.6);[paper(x,3.2,4.02,1.4,1.8) for x in(-4.5,-2.7,2.7,4.5)];[paper(x,7.5,2.82,1.2,1.5) for x in(-3.2,-1.6,0,1.6,3.2)];[paper(x,11.3,1.72,1.,1.4) for x in(-1.4,0,1.4)];[paper(s*5.52,3.2,z,1.4,1.8,90*s) for s in(-1,1) for z in(-2.6,0,2.6)];door(b,0,1.5,4.,2.,2.6,tint='a8804c',frame=W,lamp=False)
        stairs(b,(0,0,8.6),0,3.,1.5,2.6,6,'planks','c89870');[paper_lamp((x,4.3,5.3),.42,['ffa050','ff8a6a','ffd080'][q%3]) for q,x in enumerate((-6.6,-3.3,3.3,6.6))];[paper_lamp((s*4.6,8.4,3.6),.34) for s in(-1,1)]
        b.lathe([(.1,0),(.28,.3),(.1,.6),(.2,.9),(.03,1.7)],'gold','f0c868',8,(0,15.1,-.4))
    elif i==3: # a pond, a bridge over it, and a gate to nowhere
        with b.collide(): b.lathe([(5.2,-1),(5.2,.35),(4.7,.42),(4.6,.05)],'mossrock','a0a090',14,smooth=False,cap=False)
        b.lathe([(4.7,.12),(.01,.13)],'paint','2c5a5c',14,emit=.05)
        for q in range(9):
            a=q*.7+.3;R_=1.6+2.2*b.r.random();b.lathe([(.42,.17),(.02,.19)],'forest','5c8a4c',9,(R_*C_(a)*1.0+0,0,R_*S(a)));q%3==0 and b.lathe([(.05,.2),(.2,.32),(.26,.46)],'paint','f8a8c0',7,(R_*C_(a),0,R_*S(a)))
        with b.collide(): b.loft([((x,.35+1.25*C_(x/5.6*PI/2),0),.14,.95) for x in np.linspace(-5.6,5.6,9)],'planks','c89870',4,smooth=False,phase=PI/4)
        for s in(-1,1): b.loft([((x,1.25+1.25*C_(x/5.6*PI/2),s*.72),.08,.08) for x in np.linspace(-5.6,5.6,9)],'planks',R,5);[b.box((x,.85+1.25*C_(x/5.6*PI/2),s*.72),(.13,.9,.13),'planks',R,.02) for x in(-5.2,-2.6,0,2.6,5.2)]
        [paper_lamp((s*5.2,1.75,s*1.0),.3) for s in(-1,1)]
    else: stall(b,'b84434','f0d8b0',W,['f0a0b8','f4e0c0','8ab86a','e88a4c']);paper_lamp((-1.7,2.4,1.5),.28);paper_lamp((1.7,2.4,1.5),.28,'ff8a6a')
    finish(b,f'hm_lamp_{i:02d}')
# ---------------------------------------------------------------- 5. the kilns: black stone, brass, and somebody always at work
def kiln(i):
    b=B(1400+i);K='a09894';BR='d09a50';RD='e07050'
    def hut(w,d,h,x=0,z=0,t=K): b.loft([((x,-2.5,z),w*.78,d*.78),((x,h*.6,z),w*.72,d*.72),((x,h,z),w*.66,d*.66)],'basalt',t,8,smooth=False,phase=PI/8)
    def cap(x,y,z,R,h): b.lathe([(R*1.16,y),(R*1.12,y+.3),(R*.86,y+h*.45),(R*.42,y+h*.8),(R*.34,y+h)],'brushed','c87848',12,(x,0,z),smooth=False);b.lathe([(R*1.2,y-.1),(R*1.2,y+.18)],'brushed',BR,12,(x,0,z),smooth=False);[b.loft([((x+R*1.14*C_(a),y+.2,z+R*1.14*S(a)),.09,.09),((x+R*.88*C_(a),y+h*.47,z+R*.88*S(a)),.09,.09),((x+R*.40*C_(a),y+h*.84,z+R*.40*S(a)),.07,.07)],'brushed',BR,5) for a in np.arange(6)*PI/3]
    def stack(x,z,y0,y1,r=.5): b.lathe([(r*1.25,y0),(r,y0+1),(r*.9,y1),(r*1.2,y1+.1),(r*1.2,y1+.5),(r*.8,y1+.5)],'brick','8a4c3c',10,(x,0,z),smooth=False);b.lathe([(r*.8,y1+.42),(.01,y1+.44)],'paint','ff8a3c',10,(x,0,z),emit=1.6);[b.lathe([(r+.06,y),(r+.06,y+.16)],'brushed',BR,10,(x,0,z),cap=False) for y in(y0+(y1-y0)*.35,y0+(y1-y0)*.7)]
    if i==0:
        with b.collide(): hut(7.,6.6,3.2)
        cap(0,3.2,0,3.1,2.6);stack(2.3,-1.6,2.,7.);door(b,-.6,.1,2.95,1.2,2.1,tint=RD,frame=BR);window(b,1.6,1.8,2.7,.8,.8,22,frame=BR,glow='ffb060');window(b,-2.5,1.8,2.4,.8,.8,-45,frame=BR,glow='ffb060');[b.cyl((-3.0,y,1.2),(-3.0,y,-1.2),.10,layer='brushed',tint=BR,n=7) for y in(1.2,1.6)];crate(b,(3.2,-.05,2.2),.7,30,'6a5a50')
    elif i==1:
        with b.collide(): hut(6.6,6.6,3.6);hut(5.4,5.4,7.2,t='b0a8a4')
        b.lathe([(3.1,3.5),(3.1,3.9)],'brushed',BR,8,smooth=False);cap(0,7.2,0,2.4,3.);stack(-2.,-1.8,3.4,11.,.55);door(b,0,.1,2.95,1.3,2.3,tint='4a5a6a',frame=BR);[window(b,2.36*S(a),5.6,2.36*C_(a),1.0,1.2,np.degrees(a),frame=BR,glow='ffb060',arch=True) for a in(0,PI/4,-PI/4,PI/2,-PI/2)];[window(b,s*2.1,2.,2.3,.8,.9,45*s,frame=BR,glow='ffb060') for s in(-1,1)];sign(b,1.6,3.4,2.9,BR)
        b.lathe([(1.1,-.12),(1.1,.12)],'brushed',BR,16,(0,0,0)) if False else None
        with b.at((3.2,3.9,1.2),(0,60,0)): [b.box((0,0,0),(.2,2.6,.26),'brushed',BR,.03) if q==0 else None for q in range(1)];[b.box((1.2*S(a),1.2*C_(a),0),(.42,.42,.24),'brushed','b8743c',.04) for a in np.arange(10)*PI/5];ringz(b,1.05,.3,.2,BR)
    elif i==2: # the great forge
        with b.collide(): hut(13.,10.,5.);hut(8.,7.,9.,-1.5,-1.,'b0a8a4');b.box((0,-.6,6.6),(13.,1.6,5.),'cobble','8a8480',.1);[b.box((x,2.2,8.6),(.7,4.6,.7),'basalt',K,.08) for x in(-5.6,-1.9,1.9,5.6)]
        b.box((0,4.8,7.),(13.4,.5,5.2),'brushed','b87048',.1);b.box((0,5.1,7.),(13.8,.2,5.6),'brushed',BR,.05);cap(-1.5,9.,-1.,3.6,4.);stack(4.4,-2.2,4.,15.,.9);stack(2.9,-3.4,4.,12.5,.7);door(b,0,.2,4.6,2.4,3.,tint=RD,frame=BR);[window(b,s*3.6,2.6,4.2,1.4,1.2,12*s,frame=BR,glow='ff9a4c',e=1.5) for s in(-1,1)];[window(b,-1.5+2.9*S(a)*1.05,7.4,-1.+2.55*C_(a),1.2,1.4,np.degrees(a),frame=BR,glow='ffb060',arch=True) for a in(0,PI/4,-PI/4)]
        b.box((-3.8,.8,7.2),(1.8,1.2,1.3),'basalt','4c4644',.08);b.box((-3.8,1.45,7.2),(1.4,.12,1.),'paint','ff7a2c',emit=2.4);b.flame((-3.8,1.4,7.2),1.1,1.3);b.mark('fire',(-3.8,2.2,7.6));b.box((3.6,.75,7.2),(.5,1.1,.5),'planks','5a4030',.04);b.loft([((2.9,1.42,7.2),.08,.12),((3.4,1.40,7.2),.18,.2),((4.1,1.40,7.2),.2,.22),((4.6,1.45,7.2),.1,.16)],'hellsteel','8a8680',6);[lantern(b,(x,3.9,8.),.2) for x in(-3.75,3.75)]
    elif i==3: # the crucible in the square
        with b.collide(): b.lathe([(4.4,-1),(4.4,.25),(4.1,.3)],'cobble','8a8480',10,smooth=False);b.lathe([(2.4,.2),(2.2,1.4),(1.6,1.6)],'basalt',K,8,smooth=False)
        for q in range(3): a=q*2.094+.5;b.loft([((3.2*C_(a),.2,3.2*S(a)),.26,.26),((2.4*C_(a),3.4,2.4*S(a)),.22,.22),((.4*C_(a),6.2,.4*S(a)),.18,.18)],'brushed',BR,7)
        b.cyl((0,6.2,0),(0,4.6,0),.05,layer='hellsteel',tint='5a5650',n=5);b.lathe([(.5,2.9),(1.25,3.3),(1.45,4.0),(1.35,4.5),(1.15,4.5)],'brushed','a86438',12);b.lathe([(1.2,4.35),(.01,4.4)],'paint','ffb040',12,emit=2.6);b.lathe([(1.2,1.62),(.01,1.7)],'paint','ff7a2c',8,emit=2.);b.flame((0,1.6,0),1.6,1.5);b.mark('fire',(0,3.4,1.6))
    else: stall(b,'9a4030','d8b080','5a4438',['e8a050','8a8a90','c86a3c','d8c890']);b.lathe([(.4,0),(.55,.4),(.5,.7)],'brushed','b87048',10,(3.4,-.05,1.4))
    finish(b,f'hm_kiln_{i:02d}')
def ringz(b,R,w,h,t,n=24):
    for q in range(n):
        a0,a1=2*PI*q/n,2*PI*(q+1)/n;V=[(r*S(a),r*C_(a),z) for a in(a0,a1) for r in(R-w/2,R+w/2) for z in(-h/2,h/2)];b.poly(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],'brushed',t)
# ---------------------------------------------------------------- 6. the glow: houses that were grown, and lit from inside
def glow(i):
    b=B(1500+i);ST_='d8d0dc';E='58e0d0'
    def stem(x,z,R,h,t='d8cce0',lean=0.): b.loft([((x,-2.,z),R*1.25,R*1.25),((x,.4,z),R*1.05,R*1.05),((x+lean*.4,h*.5,z),R*.9,R*.9),((x+lean,h,z),R*1.0,R*1.0)],'plaster',t,14)
    def capm(x,y,z,R,h,t,spots=True):
        P=[(R*.30,-R*.10),(R*.85,-R*.16),(R*1.02,-R*.04),(R*1.0,h*.22),(R*.86,h*.58),(R*.55,h*.88),(R*.18,h),(.03,h*1.02)];b.lathe(P[1:],'felrock' if False else 'fabric',t,18,(x,y,z));b.lathe(P[:2],'fabric','e8b8e0',18,(x,y,z),cap=False,emit=.35)
        if spots:
            for q in range(13): a=q*2.4;v=.25+.6*(q/13);r_=np.interp(v*h,[h*.22,h*.58,h*.88,h],[R*1.,R*.86,R*.55,R*.18]);b.rock((x+r_*C_(a),y+v*h,z+r_*S(a)),(.16*R*.7,.09*R*.7,.16*R*.7),'paint','c8fff0',1,.1,1.,2,emit=.9)
    def crystal(x,z,k,t='58e8d8',n=4): [b.loft([((x,-.2,z),k*.12,k*.12),((x+C_(a)*k*.35*u,k*(1-.35*u)*.75,z+S(a)*k*.35*u),k*.13,k*.13),((x+C_(a)*k*.45*u,k*(1-.35*u),z+S(a)*k*.45*u),.02,.02)],'paint',[t,'9890ff'][q%2],6,smooth=False,emit=.6) for q in range(n) for a,u in[(q*1.7,float(q>0))]]
    if i==0:
        with b.collide(): stem(0,0,2.7,3.6)
        capm(0,3.5,0,4.6,3.,'8a4c9c');door(b,-.4,.05,2.62,1.1,2.1,tint='3c7a7a',frame='8a6c88',lamp=False);[window(b,2.55*S(a),2.0,2.55*C_(a),.8,.9,np.degrees(a),frame='8a6c88',glow='a8fff0',arch=True) for a in(.75,-.95,2.,-2.1)];window(b,0,5.0,4.15,.8,.7,0,frame='8a6c88',glow='a8fff0');crystal(2.9,2.3,1.6);lantern(b,(-1.4,2.3,3.0),.17,'a8fff0','cool');capm(-3.4,.9,2.4,.9,.6,'b85a8a',False);b.cyl((-3.4,-.5,2.4),(-3.4,1.,2.4),.22,layer='plaster',tint='e0d8e0')
    elif i==1:
        with b.collide(): stem(0,0,2.5,6.6,lean=.5);stem(2.6,-1.4,1.3,4.2)
        capm(.5,6.5,0,4.2,3.2,'3c6a9c');capm(2.6,4.1,-1.4,2.4,1.6,'8a4c9c');door(b,0,.05,2.5,1.2,2.2,tint='6a4c7a',frame='8a6c88',lamp=False);[window(b,.3+2.35*S(a),y,2.35*C_(a),.8,1.,np.degrees(a),frame='8a6c88',glow='a8fff0',arch=True) for a,y in((.8,2.2),(-.8,2.2),(0,4.8),(1.3,4.6),(-1.2,4.8))];ringf(b,.3,3.6,2.62,.5,'5a4458');[b.cyl((.3+3.0*C_(a),3.6,3.0*S(a)),(.3+3.0*C_(a),4.3,3.0*S(a)),.05,layer='planks',tint='5a4458',n=5) for a in np.arange(12)*PI/6];crystal(-2.8,2.,2.);sign(b,1.6,3.0,2.5,E);lantern(b,(1.3,2.3,2.7),.17,'a8fff0','cool')
    elif i==2: # the hall: a ring of caps round a great one
        with b.collide(): stem(0,0,5.4,6.4);[stem(6.2*C_(a),6.2*S(a),1.9,3.8) for a in(.2,2.94,-.9,-2.24)]
        capm(0,6.2,0,9.,5.6,'8a4c9c');[capm(6.2*C_(a),3.7,6.2*S(a),3.2,2.1,t) for a,t in((.2,'3c6a9c'),(2.94,'b85a8a'),(-.9,'b85a8a'),(-2.24,'3c6a9c'))];door(b,0,.05,5.2,2.2,3.,tint='3c7a7a',frame='8a6c88',lamp=False);[window(b,5.15*S(a),2.6,5.15*C_(a),1.1,1.5,np.degrees(a),frame='8a6c88',glow='a8fff0',arch=True) for a in(.5,-.5,2.6,-2.6,PI)];[window(b,5.05*S(a),5.1,5.05*C_(a),.9,.9,np.degrees(a),frame='8a6c88',glow='a8fff0') for a in np.arange(9)*.7];crystal(-2.6,6.4,2.6);crystal(2.7,6.3,2.2,'7ad0ff');[lantern(b,(s*1.8,2.9,5.7),.22,'a8fff0','cool') for s in(-1,1)]
    elif i==3:
        with b.collide(): b.lathe([(4.4,-1),(4.4,.2),(4.1,.28)],'cliff','7c8890',9,smooth=False);b.lathe([(1.7,.2),(1.4,.9),(1.1,1.0)],'cliff','8c98a0',7,smooth=False)
        for q in range(5): a=q*1.2566;l=[5.6,3.6,3.2,3.9,3.][q];u=float(q>0);b.loft([((C_(a)*.5*u,.8,S(a)*.5*u),.45,.45),((C_(a)*1.2*u,.8+l*.72,S(a)*1.2*u),.55,.55),((C_(a)*1.7*u,.8+l,S(a)*1.7*u),.03,.03)],'paint',['58e8d8','9890ff','7ad0ff'][q%3],6,smooth=False,emit=.75)
        [capm(3.4*C_(a),.5,3.4*S(a),.55,.4,'b85a8a',False) or b.cyl((3.4*C_(a),0,3.4*S(a)),(3.4*C_(a),.6,3.4*S(a)),.13,layer='plaster',tint='e0d8e0') for a in np.arange(7)*.9];b.mark('cool',(0,3.4,1.6))
    else: stall(b,'5a4c8a','b8f0e8','5a4458',['a8fff0','c8a0f0','f0a0c8','7ad0ff'])
    finish(b,f'hm_glow_{i:02d}')
def ringf(b,x,y,R,w,t,n=20): b.lathe([(R,y-.14),(R+w,y-.10),(R+w,y),(R,y)],'planks',t,n,(x,0,0),smooth=False,cap=False)
# ---------------------------------------------------------------- 7. the steppe: felt, painted wood, banners. Everything can be gone by morning
def steppe(i):
    b=B(1600+i);F='f0e8d8';RD='e85c48';BL='5890cc';Y='e8b048';W='c08858'
    def ger(R,h,x=0,z=0,cols=(RD,BL),top=1.):
        with b.collide(): b.lathe([(R*1.0,-1.),(R*1.02,.2),(R,h)],'fabric',F,18,(x,0,z),smooth=False)
        b.lathe([(R*1.10,h-.12),(R*1.06,h+.10),(R*.62,h+R*.30*top),(R*.26,h+R*.50*top),(R*.22,h+R*.52*top)],'fabric',F,18,(x,0,z));b.lathe([(R*.24,h+R*.50*top),(R*.24,h+R*.60*top),(R*.16,h+R*.62*top)],'planks',RD,12,(x,0,z),smooth=False)
        for y,t in((h*.22,cols[0]),(h*.86,cols[1])): b.lathe([(R*1.035,y),(R*1.035,y+.26)],'fabric',t,18,(x,0,z),smooth=False,cap=False)
        for q in range(18): a=2*PI*q/18;b.loft([((x+R*1.09*C_(a),h+.02,z+R*1.09*S(a)),.05,.05),((x+R*.64*C_(a),h+R*.31*top,z+R*.64*S(a)),.05,.05),((x+R*.27*C_(a),h+R*.52*top,z+R*.27*S(a)),.05,.05)],'fabric',[cols[0],Y][q%2],4);b.rock((x+R*1.1*C_(a),h-.24,z+R*1.1*S(a)),(.07,.14,.07),'fabric',[Y,cols[1]][q%2],1)
    def banner(x,z,h,t,k=1.):
        b.cyl((x,-1,z),(x,h,z),.09*k,.05*k,'planks',W,7);b.lathe([(.02,-.1),(.16*k,.1),(.02,.45)],'gold','f0c868',7,(x,h,z))
        for q in range(5): u0,u1=q/5,(q+1)/5;g=lambda u,v:(x+.06+u*1.5*k,h-.3-v*2.6*k-(.25*u),z+.18*S(u*5+v*2)*k);T=[[g(u0,v0),g(u1,v0),g(u1,v0+.5)] for v0 in(0,.5)]+[[g(u0,v0),g(u1,v0+.5),g(u0,v0+.5)] for v0 in(0,.5)];b.tri(T+[t_[::-1] for t_ in T],None,None,'fabric',t if q not in(2,) else Y)
    if i==0: ger(3.6,2.3);door(b,0,.0,3.55,1.1,1.9,tint=BL,frame=RD,lamp=False);lantern(b,(1.1,1.9,3.8),.16);b.lathe([(.3,0),(.42,.3),(.36,.62)],'thatch','c8a060',9,(-1.7,-.05,3.9));crate(b,(2.2,-.05,3.4),.55,30);[b.cyl((3.9+.25*q,0,-1+.1*q),(3.3,1.9,-1+.1*q),.05,layer='planks',tint=W,n=5) for q in range(4)]
    elif i==1: ger(3.4,2.4,0,0,(BL,RD));ger(2.4,2.1,4.6,-.8,(RD,Y));door(b,0,.0,3.35,1.1,1.9,tint=RD,frame=Y,lamp=False);door(b,4.6,0,1.6,1.,1.8,tint=BL,frame=RD,lamp=False);awning(b,0,2.5,3.5,3.6,2.2,.35,RD,Y);b.box((1.1,.35,5.),(1.6,.9,.8),'planks',W,.04);goods(b,1.1,.8,5.,1.5,2,['e8b048','c85a3c']);lantern(b,(-1.3,2.,5.3),.18);banner(-3.6,2.8,7.5,BL)
    elif i==2: # the great tent
        ger(7.4,3.6,0,0,(RD,BL),1.05);door(b,0,.0,7.3,2.,2.7,tint=RD,frame=Y);awning(b,0,3.8,7.4,5.6,3.4,.5,RD,Y,n=10);[banner(s*5.6,6.8,11.,[RD,BL][s>0],1.3) for s in(-1,1)];[b.cyl((9.6*C_(a),0,9.6*S(a)),(7.8*C_(a),3.7,7.8*S(a)),.045,layer='thatch',tint='c8a060',n=4) for a in np.arange(12)*PI/6+.26];[lantern(b,(s*1.7,2.6,9.8),.22) for s in(-1,1)];b.lathe([(7.9,-1),(7.9,.12)],'planks',W,18,smooth=False)
        [b.loft([((s*.4,8.8,0),.12,.12),((s*1.7,9.8,0),.10,.10),((s*2.2,11.2,0),.02,.02)],'marble','f0e4cc',6) for s in(-1,1)]
    elif i==3: # a cairn with every traveller's ribbon on it
        with b.collide(): r=b.r;[b.rock((1.9*(1-q/60)*C_(q*2.4)*r.random()**.4,.3+q*.05,1.9*(1-q/60)*S(q*2.4)*r.random()**.4),(.55,.36,.5),'mossrock',['b0a898','988f84','c0b8a8'][q%3],1) for q in range(58)]
        b.cyl((0,2,0),(0,8.6,0),.14,.08,'planks',W,8);b.lathe([(.02,0),(.3,.3),(.02,.9)],'gold','f0c868',9,(0,8.5,0));cl=[RD,Y,BL,'5a9a5a','f0e8d8']
        for q in range(8):
            a=2*PI*q/8;e=(7.*C_(a),.6,7.*S(a));b.cyl((e[0],-.6,e[2]),(e[0],1.1,e[2]),.07,layer='planks',tint=W,n=5)
            P=[(e[0]*u,8.2-7.2*u-1.6*u*(1-u)*1.6,e[2]*u) for u in np.linspace(0,1,13)];b.loft([(p,.015,.015) for p in P],'thatch','e0d0a0',3)
            for k in range(12): p,n_=P[k],P[k+1];m=cr(p,n_,.5);d=(m[0]+.10*C_(k*2.),m[1]-.55,m[2]+.10*S(k*2.));T=[(p,cr(p,n_,.85),d)];b.tri(T+[t_[::-1] for t_ in T],None,None,'fabric',cl[(k+q)%5])
    else: stall(b,'3c6a9a','e8b048',W,['e8b048','c85a3c','f0e0c0','8a5a3c']);banner(-2.9,-1.2,5.6,RD,.8)
    finish(b,f'hm_steppe_{i:02d}')
@family('hm_down',5)
def hm_down(i): down(i)
@family('hm_north',5)
def hm_north(i): north(i)
@family('hm_sand',5)
def hm_sand(i): sand(i)
@family('hm_lamp',5)
def hm_lamp(i): lamp(i)
@family('hm_kiln',5)
def hm_kiln(i): kiln(i)
@family('hm_glow',5)
def hm_glow(i): glow(i)
@family('hm_steppe',5)
def hm_steppe(i): steppe(i)
if __name__=='__main__': run([])
