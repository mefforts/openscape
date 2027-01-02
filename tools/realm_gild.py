"""The Gilded Tide: a city of white stone, violet slate and gold, threaded by canals, where nobody has gone to bed since it was founded (the first thought was Suramar, Quel'Danas, Rialto and Suravasa).
blender -b --factory-startup --python realm_gild.py -- [gild_palace ...]"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'realmkit.py'),encoding='utf8').read())
WT,WT2,VI,VI2,GO,TE='e6dfe6','cfc6d6','5a4a8c','6f5aa6','f2d28a','2f8f9a';AR='c79bff';G=M;WH=S # broad gold is brushed: the leaf layer goes brown at dusk
def dome_(x,y,z,R,H,c=VI,rib=GO,n=24,tip=1.): # ribbed, and drawn up to a point
    n=N(n,10);rows=[(x,y,z,R),(x,y+H*.16,z,R*1.07),(x,y+H*.36,z,R*1.0),(x,y+H*.56,z,R*.80),(x,y+H*.74,z,R*.50),(x,y+H*.88,z,R*.20),(x,y+H,z,R*.06)];sculpt(rows,c,SH,n)
    if not far:
        for i in range(8): a=tau*i/8;pipe([(px+w*1.012*sin(a),py,pz+w*1.012*cos(a),R*.032+.06) for px,py,pz,w in rows],rib,G,5)
    sculpt([(x,y-R*.10,z,R*1.10),(x,y,z,R*1.12),(x,y+R*.05,z,R*1.04)],rib,G,n);sculpt([(x,y+H*.97,z,R*.07),(x,y+H+R*.10*tip,z,R*.13),(x,y+H+R*.24*tip,z,R*.05),(x,y+H+R*.8*tip,z,.03)],rib,G,N(8,5))
def col_(x,y,z,h,r,c=WT): sculpt([(x,y,z,r*1.5),(x,y+r*.8,z,r*1.45),(x,y+r,z,r),(x,y+h-r*1.6,z,r*.86),(x,y+h-r*.5,z,r*1.5),(x,y+h,z,r*1.55)],c,WH,N(10,5));far or sculpt([(x,y+h-r*1.9,z,r*.95),(x,y+h-r*1.55,z,r*1.0)],GO,G,10)
def spire_(x,y,z,r,h,k=3,c=VI): # slender, in storeys, each with a gallery
    for i in range(k):
        f=i/k;y0=y+h*f;rr=r*(1-.20*i);hh=h/k;sculpt([(x,y0,z,rr*1.02),(x,y0+hh*.86,z,rr*.88),(x,y0+hh*.93,z,rr*1.16),(x,y0+hh,z,rr*1.18)],[WT,WT2,WT][i%3],WH,N(14,7))
        if far: continue
        sculpt([(x,y0+hh*.985,z,rr*1.22),(x,y0+hh*1.0,z,rr*1.22)],GO,G,14);
        for j in range(5):
            with yaw(j*72+i*36,(x,0,z)): win(0,y0+hh*.22,rr*.93,rr*.42,hh*.46,GO,G,.5,AM,2)
    dome_(x,y+h,z,r*(1-.20*(k-1))*.98,r*2.5,c)
def water(pts,y): b.tri([[(pts[0][0],y,pts[0][1]),(p[0],y,p[1]),(q[0],y,q[1])] for p,q in zip(pts[1:-1],pts[2:])],None,None,'glass' if not far else 'paint',TE if not far else '3c7f90')
def gild_palace():
    R=92;n=N(48,18)
    for k,(r,y0,y1) in enumerate(((120,-24,8),(104,8,17),(90,17,26))):
        sculpt([(0,y0,0,r),(0,y1-1.6,0,r),(0,y1-1.2,0,r+1.4),(0,y1,0,r+1.4)],[WT2,WT,WT][k],WH,n);far or [b.colbox((0,(y0+y1)/2,0),(1,1,1))] if False else None
        if not far:
            for i in range(16): b.M,M0=at_tf((r*.5*sin(tau*i/16),(y0+y1)/2,r*.5*cos(tau*i/16)),tau*i/16),b.M;b.colbox((0,0,0),(r*.40,y1-y0,r));b.M=M0
            for i in range(60):
                a=tau*i/60
                if abs(sin(a/2))<.12 : continue
                with yaw(deg(a)): slab(0,y1,r+.4,.9,1.5,.7,GO if i%5==0 else WT,G if i%5==0 else WH);slab(0,y1+1.5,r+.4,tau*r/60*1.02,.4,.8,WT,WH)
    steps(30,-1,26,150,92,WT,WH,60) if steps.__code__.co_argcount>7 else steps(30,-1,26,150,92,WT,WH)
    drum(0,26,64,0,62,60,WT,WH,n);far or [b.colbox((0,45,0),(88,40,88))]
    for i in range(N(20,10)): # a walk round it under pillars
        a=tau*(i+.5)/N(20,10);col_(72*sin(a),26,72*cos(a),24,2.1)
    drum(0,50,54,0,76,77,WT2,WH,n);drum(0,54,55,0,78,78,GO,G,n);drum(0,55,78,0,58,55,WT,WH,n);drum(0,78,80,0,60,60,GO,G,n)
    if not far:
        for i in range(20):
            with yaw(i*18+9): win(0,30,61.5,5,13,GO,G,.5,AM,3);win(0,58,57,4.4,14,GO,G,.5,'d8b0ff',3)
    with at((0,26,61)): lancet(0,6,2,9,11,3,5,GO,G,N(8,4));pane(0,0,2.5,14,16,'ffdf9a',.6,1.)
    dome_(0,80,0,58,92,VI,GO,40,.9)
    for i in range(6):
        a=tau*(i+.5)/6;x,z=97*sin(a),97*cos(a);spire_(x,14,z,8.6,86+10*(i%2),4,VI2 if i%2 else VI);col((x,58,z),(13,100,13))
        P=[(97*sin(a),84,97*cos(a),1.6),(84*sin(a),104,84*cos(a),1.5),(66*sin(a),110,66*cos(a),1.4),(52*sin(a),104,52*cos(a),1.2)];pipe(P,WT,WH,N(8,5))
    for s,R_,t in ((1,74,0),(-1,82,.5)): # rings that go about the dome, and have never been explained
        V=[(R_*sin(tau*i/N(64,24)),128+s*22*sin(tau*i/N(64,24)+t),R_*cos(tau*i/N(64,24)),1.3) for i in range(N(64,24)+1)];pipe(V,GO,G,N(8,4));far or [gem(V[i][0],V[i][1]-3.5,V[i][2],1.7,7,AR,.7) for i in range(0,64,8)]
    b.flame is None;b.mark('beacon',(0,188,10));sculpt_e([(0,206,0,.2),(0,214,0,4),(0,221,0,4.4),(0,234,0,.1)],AR,'paint',N(10,6),.95)
    for i in range(6): a=tau*i/6;b.mark('street',(86*sin(a),32,86*cos(a)));b.mark('warm',(66*sin(a),40,66*cos(a)))
    b.mark('beacon',(0,46,88))
def gild_spire(): drum(0,-9,1.4,0,12,11.4,WT2,WH,N(20,9));drum(0,1.4,2,0,11.8,11.8,GO,G,N(20,9));spire_(0,2,0,8,64,4,VI);col((0,30,0),(12.5,80,12.5));b.mark('street',(0,7,11));b.mark('beacon',(0,74,0))
def gild_house(k=0): # tall, narrow, leaning on its neighbours, with its feet in the water
    W,D,F_=[(13,12,4),(16,13,3),(11,12,5)][k];c=['e6d2c6','dccfe0','d6dcd8'][k];h=3.9
    slab(0,-6,0,W+.8,7.,D+.8,WT2,AS if 'AS' in globals() else WH,True);slab(0,1,0,W,h*F_,D,c,PL,True)
    for f in range(F_+1): slab(0,.8+h*f,0,W+.7,.45,D+.7,WT if f<F_ else GO,WH if f<F_ else G)
    for s in pm:
        for t in pm: slab(s*(W/2-.2),1,t*(D/2-.2),1.2,h*F_,1.2,WT,WH)
    if not far:
        m=[3,4,3][k]
        for sd in range(4):
            with yaw(sd*90):
                dd=D/2 if sd%2==0 else W/2;ww=W if sd%2==0 else D
                for f in range(F_):
                    for i in range(m):
                        x=(i-(m-1)/2)*ww/m
                        if f==0 and sd==0 and i==m//2: continue
                        win(x,1.9+h*f,dd+.05,1.35,2.2,GO if f==1 else WT,G if f==1 else WH,.5,AM if (i+f*2+sd+k)%3 else '8a7ab0',2)
                        if f==1 and sd%2==0: slab(x,1.5+h*f,dd+.7,2.1,.25,1.4,WT,WH);[slab(x+t*.95,1.75+h*f,dd+1.3,.1,.9,.1,GO,G) for t in (-1,-.5,0,.5,1)];slab(x,2.65+h*f,dd+1.3,2.1,.1,.14,GO,G)
        lancet(0,3.0,D/2+.2,1.3,1.6,.5,.5,GO,G,7);pane(0,.9,D/2+.16,2.2,3.2,AM,.5,1.);banner(W*.33,1+h*2.3,D/2+.25,1.7,5.2,['6a3fa0','2f7f8a','9a3f6a'][k])
    y=1+h*F_+.4
    if k==0: shingled(W/2+.9,D/2+.9,y,6.6,VI,SL_,8,6,.5,WT,1.2)
    elif k==1: dome_(0,y,0,min(W,D)*.46,9,VI2);[sculpt([(s*(W/2-.6),y,t*(D/2-.6),.7),(s*(W/2-.6),y+2,t*(D/2-.6),.55),(s*(W/2-.6),y+4.4,t*(D/2-.6),.04)],GO,G,N(8,4)) for s in pm for t in pm]
    else: shingled(W/2+.8,D/2+.8,y,10,VI2,SL_,10,6,.3,WT,1.);spire_(W*.2,y+1,0,2.,7,1)
    b.mark('street',(0,4.6,D/2+2.2));b.mark('home',(0,2.,D/2+2.6))
SL_='slates'
def gild_canal(): # thirty metres of it, along z
    for s in pm:
        slab(s*12,-5,0,8,6.1,30.4,WT2,WH,True);slab(s*8.3,1.1,0,1.,.35,30.4,GO,G);far or [slab(s*8.4,1.1,z,.5,1.15,.5,WT,WH) for z in (-13.5,-10.6,-7.7,-4.8,-2.2,2.2,4.8,7.7,10.6,13.5)];far or [slab(s*8.4,2.2,e*8.6,.5,.25,13.2,WT,WH) for e in pm];slab(s*7.5,-3,0,1.3,2.85,3.6,WT,WH,True);slab(s*7.5,-.15,0,1.4,.1,3.7,GO,G) # a landing
        far or [(rod((s*7.6,-3,z),(s*7.6,2.6,z),.17,'6a3fa0',BO,n=6),rod((s*7.6,2.6,z),(s*7.6,2.9,z),.24,GO,G,n=6)) for z in (-8,2,10)]
    slab(0,-5,0,17,2.2,30.4,'2a4a58',WH,True)
def gild_bridge(): # over the canal, along x, with shops on it
    n=N(16,7);V=lambda t: (-19+38*t,1.+6.6*sin(pi*t)**.9)
    for i in range(n):
        p,q=V(i/n),V((i+1)/n);m=((p[0]+q[0])/2,(p[1]+q[1])/2);a=deg(atan2(q[1]-p[1],q[0]-p[0]));L_=math.hypot(q[0]-p[0],q[1]-p[1])
        with at((m[0],m[1],0),(0,0,a)): slab(0,-1.5,0,L_*1.06,1.5,11,WT2,WH,True);[slab(0,0,s*5.3,L_*1.06,1.2,.5,WT,WH) for s in pm];[slab(0,1.2,s*5.3,L_*1.06,.25,.7,GO,G) for s in pm]
    for s in pm: lancet(0,-1.2,s*5.3,8.,6.4,.8,.8,WT,WH,N(9,4))
    for x in (-6.5,0,6.5):
        for s in pm: y=V((x+19)/38)[1];slab(x,y,s*3.9,5.6,3.6,2.6,['e6d2c6','dccfe0','d6dcd8'][int(x/6.5)+1],PL,True);far or (pane(x,y+.9,s*2.5 if s<0 else s*2.5,3.6,1.9,AM,.5,0) if s<0 else None);shingled(3.4,6.2,y+3.6,2.2,VI,SL_,4,4,.2,WT,.5) if False else sculpt([(x,y+3.5,s*3.9,3.4),(x,y+3.9,s*3.9,3.4),(x,y+5.9,s*3.9,.1)],VI,SH,4,phase=pi/4)
    for s in pm: # and their backs, which the boats see
        for x in (-6.5,0,6.5):
            with yaw(0 if s>0 else 180): [win(s*x+d,V((x+19)/38)[1]+.9,5.2,1.1,2.1,GO,G,.5,AM,1) for d in (-1.3,1.3)]
    dome_(0,12.5,0,2.3,4.4,VI2);[col_(s*1.8,7.4,t*1.8,5.2,.28) for s in pm for t in pm]
    for s in pm: b.mark('street',(s*17,5,0));b.mark('stall',(s*3.4,10.4,0))
def gild_arcade(): # a walk under arches
    slab(0,-5,0,30,6,8,WT2,WH,True);slab(0,8.4,0,30.6,1.3,7.6,WT,WH,True);slab(0,9.7,0,30.8,.4,8,GO,G)
    for i in range(6):
        for s in pm: x=-13.8+i*5.52;col_(x,1,s*3.1,5.6,.42);far or (i<5 and lancet(x+2.76,6.4,s*3.1,2.35,1.9,.5,.7,WT,WH,7))
        far or (i%2==0 and sculpt_e([(-13.8+i*5.52+2.7,5.6,0,.05),(-13.8+i*5.52+2.7,6.3,0,.4),(-13.8+i*5.52+2.7,7.2,0,.1)],AR,'paint',6,.92))
    [sculpt([(x,10.1,0,.9),(x,11.,0,1.1),(x,12.6,0,.05)],GO,G,N(8,5)) for x in (-14,0,14)];b.mark('street',(-7,5.6,0));b.mark('street',(7,5.6,0))
def gild_tree(): # gold in leaf, whatever the season
    pipe([(0,-2,0,1.5),(.3,1,.2,.95),(-.5,6,.4,.75),(.6,11,-.2,.5),(.2,15,.2,.3)],'cbb9a6',BK,N(10,5));[rootp(tau*i/5,.9,2.2,4,.42,i) for i in range(5)];col((0,5,0),(1.7,14,1.7))
    for i in range(6): a=i*2.4;y=8+i*1.35;L_=5.4-.3*i;pipe([(0,y-1.5,0,.34),(L_*.6*sin(a),y+.4,L_*.6*cos(a),.24),(L_*sin(a),y+1.6,L_*cos(a),.1)],'cbb9a6',BK,6);leaves((L_*sin(a),y+2.2,L_*cos(a)),3.5,2.1,['f0c766','f7dc94','e0a850'][i%3],44,2.2,i+3,cols=['f0c766','f7dc94','e0a850'])
    leaves((.2,17.4,.2),4,2.7,'f7dc94',56,2.4,9,cols=['f0c766','f0cd7a'])
def gild_boat(): # long, black and gold, and it knows the way
    n=N(18,8);S_=[]
    for i in range(n+1):
        t=i/n*2-1;w=1.02*max(1-abs(t)**2.6,.0)+.03;k=-.34+.9*abs(t)**4.5;g=.62+1.25*abs(t)**3.6;z=t*4.7;S_.append([(-w,g,z),(-w*.92,(g+k)/2,z),(-w*.5,k+.04,z),(w*.5,k+.04,z),(w*.92,(g+k)/2,z),(w,g,z)])
    T=[]
    for A,B in zip(S_[:-1],S_[1:]):
        for i in range(5): T+=[[A[i],B[i+1],B[i]],[A[i],A[i+1],B[i+1]],[A[i],B[i],B[i+1]],[A[i],B[i+1],A[i+1]]]
    b.tri(T,None,None,W,'3a2c48')
    for e in (0,5): pipe([(*q[e],.055) for q in S_],GO,G,N(6,4))
    for e in pm: # both ends curl up into gold
        pipe([(0,1.7,e*4.62,.10)]+[(0,2.45-.62*cos(u),e*(4.62+.46*sin(u)),.095-.05*u/4.4) for u in np.linspace(.35,4.4,N(13,6))],GO,G,N(8,5))
    [slab(0,-.05,z_,w_,.1,l__,'7a5a3a',W) for z_,w_,l__ in ((0,1.24,3.8),(2.45,.9,1.1),(-2.45,.9,1.1))];col((0,-.1,0),(1.7,.3,6.2))
    for z in (-1.9,1.2): slab(0,.05,z,1.24,.32,.55,'5a3a2a',W);far or slab(0,.37,z,1.2,.13,.5,VI2,F)
    for s in pm:
        for z in (-2.5,-.7): far or rod((s*.66,.15,z),(s*.66,2.05,z),.035,GO,G,n=6)
    sculpt([(0,1.86,-1.6,1.42),(0,2.0,-1.6,1.44),(0,2.18,-1.6,1.1),(0,2.42,-1.6,.5),(0,2.7,-1.6,.05)],VI,F,4,phase=pi/4);pipe([(1.0*q,1.99,-1.6+1.0*t,.03) for q,t in ((1,1),(1,-1),(-1,-1),(-1,1),(1,1))],GO,G,5)
    sculpt_e([(0,1.95,4.45,.03),(0,2.12,4.45,.13),(0,2.3,4.45,.11),(0,2.4,4.45,.02)],AR,'paint',N(6,4),.92);b.mark('street',(0,2.2,4.4))
def gild_fount():
    for k,(r,y,hh) in enumerate(((11,.9,5),(5.4,3.6,1.2),(2.5,6.2,.8))): sculpt([(0,y-hh,0,r*(1 if k==0 else .25)),(0,y-.3,0,r),(0,y,0,r*1.05),(0,y+.35,0,r*1.05),(0,y+.35,0,r*.92),(0,y-.1,0,r*.9)],WT if k%2==0 else GO,WH if k%2==0 else G,N(30,12));water([(r*.92*sin(tau*i/20),r*.92*cos(tau*i/20)) for i in range(20)],y+.12)
    col((0,-1,0),(15,4.6,15));col_(0,.5,0,7.4,.7);sculpt([(0,7.9,0,.5),(0,9.2,0,.9),(0,10.3,0,.6),(0,11,0,.9),(0,12.3,0,.1)],GO,G,N(10,6));b.mark('cool',(0,5,5));b.mark('glow',(0,3,-6))
    for i in range(8): a=tau*i/8;far or pipe([(4.9*sin(a),4.,4.9*cos(a),.1),(6.4*sin(a),4.5,6.4*cos(a),.12),(7.6*sin(a),3.,7.6*cos(a),.12),(8.1*sin(a),1.,8.1*cos(a),.16)],'bfe6ee','glass',5)
def gild_lamp(): pipe([(0,-1,0,.2),(0,3.4,0,.12),(.5,4.5,0,.1),(1.1,4.5,0,.07),(1.3,4.1,0,.05)],WT,WH,N(7,4));sculpt_e([(1.3,3.1,0,.04),(1.3,3.5,0,.3),(1.3,3.95,0,.24),(1.3,4.1,0,.05)],AR,'paint',N(8,5),.92);sculpt([(0,-1,0,.5),(0,.5,0,.42),(0,.7,0,.2)],WT,WH,N(10,5));b.mark('street',(1.3,3.6,.4))
if __name__=='__main__':
    make('gild_palace',gild_palace,14.,8.,22.,61,.9);make('gild_spire',gild_spire,3.,5.,12.,62,.9);make('gild_canal',gild_canal,2.,5.,14.,63,.94);make('gild_bridge',gild_bridge,2.,4.,10.,64,.92);make('gild_arcade',gild_arcade,1.8,4.,10.,65,.92);make('gild_tree',gild_tree,1.6,4.,9.,66);make('gild_fount',gild_fount,1.6,4.,9.,67,.94);make('gild_lamp',gild_lamp,.8,2.,4.,68);make('gild_boat',gild_boat,.6,1.,2.,69,.9)
    for k in range(3): make('gild_house_'+'abc'[k],lambda: gild_house(k),2.,4.,10.,70+k,.9)
