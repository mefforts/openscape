"""What makes a town a city: the one great building of each people, and the wall, towers and gates round them. cy_<way>_mark, _wall, _tower, _gate; looking along +z, feet at nought.
A white citadel (down), a mead hall (north), a stepped temple of the sun (sand), a pagoda of nine roofs (lamp), a foundry keep (kiln), a lodge tree under a great cap (glow), a lodge on a mesa (steppe).
blender -b --factory-startup --python citymark.py -- [way[_part] ...]      Where they stand: tools/cities.py"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'great3.py'),encoding='utf8').read().split('\ndef build():')[0].replace("H=os.path.dirname(os.path.abspath(__file__))","H=HERE"))
ONLY=[a for a in args if not a.startswith('--')];WH='holystone';SH='slates';BR='lightrock';PL='plaster';BK='palebark';MO='lightmoss';BO='boards'
AM='ffb455'
def N(a,c): return c if far else a # near, far
# ---- shared pieces
def pane(x,y,z,w,h,c=AM,e=.8,arch=.45): # a lit window, pointed if arch>0
    P=[(-w/2,0),(w/2,0),(w/2,h-w*arch),(w*.33,h-w*arch*.42),(0,h),(-w*.33,h-w*arch*.42),(-w/2,h-w*arch)] if arch else [(-w/2,0),(w/2,0),(w/2,h),(-w/2,h)]
    V=[(x+a,y+q,z) for a,q in P];b.tri([[V[0],V[i],V[i+1]] for i in range(1,len(V)-1)],None,None,'paint',c,emit=e)
def win(x,y,z,w,h,fr=pale,l=L,arch=.45,c=AM,bars=2,e=.8): # deep in the wall, with jambs, sill and hood
    pane(x,y,z+.06,w,h,c,e,arch)
    if far: return
    t=max(w*.16,.16);H_=h-w*arch
    for s in pm: slab(x+s*(w/2+t/2),y-.1,z+.16,t,H_+.1,.62,fr,l)
    slab(x,y-.42,z+.22,w+3*t,.42,.9,fr,l)
    if arch: lancet(x,y+H_,z+.16,w/2+t/2,w*arch+t*.5,t,.62,fr,l,4)
    else: slab(x,y+H_,z+.2,w+3*t,.4,.8,fr,l)
    for i in range(1,bars): beam((x-w/2+w*i/bars,y,z+.12),(x-w/2+w*i/bars,y+H_+w*arch*.5,z+.12),w*.05+.05,.12,dark,M)
    for q in (.33,.66): beam((x-w/2,y+H_*q,z+.12),(x+w/2,y+H_*q,z+.12),.12,w*.04+.05,dark,M)
def ngon(r,n,a0=0): return [(r*sin(a0+tau*i/n),r*cos(a0+tau*i/n)) for i in range(n)]
def drum(x,y0,y1,z,r0,r1,c,l=S,n=12,C=True,ph=0): # a round or many-sided body, flat-faced
    sculpt([(x,y0,z,r0),(x,y1,z,r1)],c,l,n,phase=ph)
    if C: col((x,(y0+y1)/2,z),(1.72*max(r0,r1),y1-y0,1.72*max(r0,r1)))
def cone(x,y,z,r,h,c,l=SH,n=16,fin=True,flare=.16): # a tall roof that flares at the eaves
    n=N(n,8);rows=[(x,y-h*.035,z,r*(1+flare)),(x,y+h*.03,z,r*(1+flare)),(x,y+h*.16,z,r*.86),(x,y+h*.42,z,r*.55),(x,y+h*.74,z,r*.23),(x,y+h,z,.07)]
    sculpt(rows if not far else rows[1:4:2]+rows[-1:],c,l,n,hues=None)
    if not far:
        for q,f in ((.16,.86),(.42,.55)): sculpt([(x,y+h*q-.12,z,r*f*1.03),(x,y+h*q+.16,z,r*f*1.0)],hexc(c)*1.18,l,n)
    if fin: rod((x,y+h*.97,z),(x,y+h*1.14,z),max(r*.03,.07),gold,G,.03,5);N(0,1) or sculpt([(x,y+h*1.02,z,.05),(x,y+h*1.045,z,r*.09+.08),(x,y+h*1.07,z,.05)],gold,G,6)
def crenel(x0,x1,y,z,d,c,l=S,w=1.15,h=1.5,g=.9): # along x
    n=max(int((x1-x0)/(w+g)),1)
    if far: slab((x0+x1)/2,y,z,x1-x0,h*.55,d,c,l);return
    for i in range(n): x=x0+(i+.5)*(x1-x0)/n;slab(x,y,z,(x1-x0)/n*.58,h*rng.uniform(.94,1.04),d,vary(c,.92,1.06),l);slab(x,y+h,z,(x1-x0)/n*.68,.22,d*1.2,c,l)
def merlons(x,y,z,r,n,c,l=S,h=1.5):
    if far: sculpt([(x,y,z,r),(x,y+h*.6,z,r)],c,l,8);return
    for i in range(n):
        a=360*i/n
        with yaw(a,(x,y,z)): slab(0,0,r-.35,tau*r/n*.56,h,.75,vary(c,.92,1.06),l);slab(0,h,r-.33,tau*r/n*.66,.2,.95,c,l)
def rtower(x,z,r,y0,y1,rh,c,rc,n=14,wins=(),l=S,trim=pale,roof=SH): # a round tower: a foot, string courses, a corbelled head, a roof
    n=N(n,8);sculpt([(x,y0,z,r*1.28),(x,y0+(y1-y0)*.10,z,r*1.08),(x,y1-r*.9,z,r*.96),(x,y1-r*.35,z,r*1.2),(x,y1,z,r*1.2)],c,l,n);col((x,(y0+y1)/2,z),(r*1.78,y1-y0,r*1.78))
    if not far:
        for q in (.10,.40,.68): yy=y0+(y1-y0)*q;k=1.10-.13*q;sculpt([(x,yy,z,r*k),(x,yy+.38,z,r*k)],trim,l,n)
        for i in range(n): # corbels
            with yaw(360*i/n,(x,y1-r*.9,z)): beam((0,-.5,r*.93),(0,r*.55,r*1.16),.34,.4,trim,l)
    merlons(x,y1,z,r*1.2,N(n,8),c,l,min(1.5,r*.34))
    if rh: cone(x,y1+min(.6,r*.2),z,r*1.02,rh,rc,roof,n)
    for a,y,w,h in wins:
        with yaw(a,(x,0,z)): win(0,y,r*(1.0 if y<y0+(y1-y0)*.5 else .97)+.02,w,h,trim,l)
def banner(x,y,z,w,h,c,e='',trim=gold): # hangs from its top edge
    if not far: beam((x-w*.62,y,z+.1),(x+w*.62,y,z+.1),.22,.22,dark,M)
    P=[(-w/2,0),(w/2,0),(w/2,-h),(0,-h*.88),(-w/2,-h)];V=[(x+a,y+q,z+.12+.25*sin(q*.6+a)) for a,q in P]
    for f in (1,-1): T=[[V[0],V[3],V[1]],[V[1],V[3],V[2]],[V[0],V[4],V[3]]];b.tri(T if f>0 else [[a,d,e_] for a,e_,d in T],None,None,F,c)
    if not far: box((x,y-h*.34,z+.42),(w*.34,w*.34,.08),trim,G);box((x,y-.35,z+.33),(w*.98,.4,.08),trim,G)
def steps(w,y0,y1,z0,z1,c=ash,l=L,cheek=True): # up from z0 (front, low) to z1
    n=N(max(int((y1-y0)/.34),3),4);near_='%02x%02x%02x'%tuple(int(int(c[k:k+2],16)*.86+int(pale[k:k+2],16)*.14) for k in(0,2,4)) # every other one a breath lighter
    for i in range(n): f=(i+1)/n;z=z0+(z1-z0)*i/n;slab(0,y0-3,(z+z1)/2,w,(y1-y0)*f+3,abs(z-z1)+.02,c if i%2 else near_,l)
    m=6
    for i in range(m):
        if not far: b.colbox((0,y0+(y1-y0)*i/m-1.3,z0+(z1-z0)*(i+.5)/m),(w,2,abs(z1-z0)/m+.1))
    if not far: # a slope along the edges of the steps is what the feet are on
        v=A((0,y1-y0-.1,z1-z0),float);l_=float(np.linalg.norm(v));dy=1./(abs(v[2])/l_);t_=abs(v[1]/v[2]);u=v/l_*t_/2 # leaned back, its upper edge falls short by the tangent
        with at((0,(y0+y1)/2+.06-dy+u[1],(z0+z1)/2+u[2]),(-deg(atan2(v[1],abs(v[2]))),0 if v[2]>0 else 180,0)): b.colbox((0,0,0),(w,2,l_+t_))
        e_=1 if z0>z1 else -1;b.colbox((0,y1-.56,z1-e_*.55),(w,1.1,1.5)) # and a landing, so that no crack is left at the top
    if cheek:
        for s in pm: beam((s*(w/2+.9),y0-1.2,z0+.8),(s*(w/2+.9),y1-.1,z1),1.8,3.2,stone,S,True);slab(s*(w/2+.9),y0-3,z0+1.2,2.6,5.4,2.6,pale,S)
def skirt(n,r0,r1,y0,y1,lift,c,l=SH,ph=0.,th=.5,rib='3a3436',m=4,k=3): # a roof in n fields from r0 above to r1 at the eaves, its corners turned up. Radii to the corners
    m=N(m,2);k=N(k,1);ap=cos(pi/n)
    for i in range(n):
        a0=ph+tau*i/n;A0=np.array([sin(a0),cos(a0)]);A1=np.array([sin(a0+tau/n),cos(a0+tau/n)])
        def p(u,t,dy=0.): # u across nought to one, t down nought to one
            r=r0+(r1-r0)*t;q=A0*(1-u)+A1*u;e=abs(2*u-1);return (q[0]*r,y0+(y1-y0)*(1-(1-t)**1.75)+lift*e**3*t**2.2+dy,q[1]*r)
        T=[];D=[]
        for a in range(m):
            for j in range(k):
                q=[p(a/m,j/k),p((a+1)/m,j/k),p((a+1)/m,(j+1)/k),p(a/m,(j+1)/k)];T+=[[q[0],q[3],q[2]],[q[0],q[2],q[1]]];s=rng.uniform(.9,1.06);D+=[[hexc(c)*s]*3]*2
                g=[p(a/m,j/k,-th),p((a+1)/m,j/k,-th),p((a+1)/m,(j+1)/k,-th*.8),p(a/m,(j+1)/k,-th*.8)];T+=[[g[0],g[2],g[3]],[g[0],g[1],g[2]]];D+=[[hexc(rib)]*3]*2
            a_,b_=p(a/m,1),p((a+1)/m,1);c_,d_=p(a/m,1,-th*.8),p((a+1)/m,1,-th*.8);T+=[[a_,c_,d_],[a_,d_,b_]];D+=[[hexc(rib)*1.3]*3]*2
        b.tri(T,None,None,l,A(D))
        if not far:
            for j in range(k): beam(A(p(0,j/k,.12)),A(p(0,(j+1)/k,.12)),.42,.4,rib,l) # the ridge down to the corner
            e=A(p(0,1,.1));o=A([e[0],0,e[2]]);o/=np.hypot(o[0],o[2]);beam(e,e+o*.55+A([0,.5,0]),.2,.2,bronze,M)
            for u in np.arange(1,m*2)/(m*2): 
                for j in range(k):
                    with b.detail(): beam(A(p(u,j/k,.07)),A(p(u,(j+1)/k,.07)),.16,.17,hexc(c)*.84,l)
def shingled(hw,hz,y,h,c,l='lightshingle',rows=9,ncol=9,belly=.22,end='4a3628',over=1.2): # a gabled roof, its ridge along z, hollow like a ship turned over
    rows=N(rows,3);ncol=N(ncol,2);f=lambda t: (hw*t,y+h*max(0.,1-t)**(1+belly*1.6)-max(0.,t-1)*h*.3)
    for s in pm:
        for i in range(rows):
            x0,y0=f(i/rows);x1,y1=f((i+1)/rows+.04);ln=math.hypot(x1-x0,y0-y1);an=-deg(atan2(y0-y1,x1-x0))
            for j in range(ncol):
                w=2*hz/ncol;z=-hz+w*(j+.5)+(0 if far else rng.uniform(-.1,.1))
                with at((s*(x0+x1)/2,(y0+y1)/2+.12,z),(0,0,an*s)): box((0,rng.uniform(0,.08) if not far else 0,0),(ln+.1,.5,w*(1.0 if far else rng.uniform(.96,1.02))),vary(c,.82,1.1) if not far else c,l)
        if not far:
            b.colbox((0,0,0),(.01,.01,.01)) if False else None
            for i in range(3):
                x0,y0=f(i/3);x1,y1=f((i+1)/3)
                with at((s*(x0+x1)/2,(y0+y1)/2-.2,0),(0,0,-deg(atan2(y0-y1,x1-x0))*s)): b.colbox((0,0,0),(math.hypot(x1-x0,y0-y1),.8,2*hz))
        for z in (-hz-.1,hz+.1): # bargeboards
            for i in range(N(4,2)): a=f(i/N(4,2));q=f((i+1)/N(4,2)+.03);beam((s*a[0],a[1]+.15,z),(s*q[0],q[1]+.15,z),.42,1.0,end,BO)
    slab(0,y+h-.25,0,.9,.85,2*hz+.8,end,BO)
def prow(z,y,s,c='5a3f2c',k=1.): # a beast's neck rising from the end of a ridge
    P=[(0,y-.6*k,z-1.5*s*k),(0,y+.4*k,z+1.2*s*k),(0,y+2.4*k,z+3.3*s*k),(0,y+5.2*k,z+3.9*s*k),(0,y+7.2*k,z+3.3*s*k)]
    pipe([(*p,r*k) for p,r in zip(P,(.95,.9,.72,.58,.5))],c,BO,N(8,5))
    with at((0,y+7.5*k,z+3.6*s*k),(0,0 if s>0 else 180,0),k): sculpt([(0,-.5,.2,.5,.7),(0,.1,.9,.62,1.5),(0,.7,.8,.5,1.4),(0,1.05,.2,.3,.7)],c,BO,N(8,5));beam((0,-.25,.8),(0,-.5,2.3),.5,.3,c,BO);N(0,1) or [beam((t*.3,.9,.1),(t*.75,2.1,-1.1),.2,.2,pale,BR) for t in pm]
def brazier(x,y,z,k=1.): sculpt([(x,y,z,.5*k),(x,y+1.6*k,z,.32*k),(x,y+2.2*k,z,1.1*k),(x,y+2.6*k,z,1.25*k)],iron,M,N(9,6));b.mark('f%dx%de'%(190*k,300*k),(x,y+2.4*k,z));b.mark('fire',(x,y+3.4*k,z));col((x,y+1.2*k,z),(1.2*k,2.4*k,1.2*k))
# ---- down: white stone and blue slate
DW,DT,DB='e6dfd0','f6efde','35649a'
def down_mark():
    sculpt([(0,-9,0,39),(0,1,0,37),(0,6,0,35.5)],stone,S,N(16,8),phase=pi/8);sculpt([(0,5.6,0,36.4),(0,6.3,0,36.4)],DT,L,N(16,8),phase=pi/8);col((0,-1.5,0),(66,15,52));col((0,-1.5,0),(52,15,66));steps(15,0,6.3,49,35.4)
    for a in range(0,360,45): # a parapet round the terrace
        if a==0: continue
        with yaw(a): crenel(-13.,13.,6.3,33.,1.,DW,WH,1.5,1.3)
    for x,z in ((-23,-23),(23,-23),(-23,23),(23,23)): rtower(x,z,5.3,5,44,17,DW,DB,16,[(atan2(x,z)*180/pi+d,y,1.3,4.2) for d in (-50,0,50) for y in (15,26,35)],trim=DT,l=WH)
    slab(0,5,0,27,37,27,DW,WH,True) # the keep
    for a in range(0,360,90):
        with yaw(a):
            for x in (-13.2,-5.2,5.2,13.2): # buttresses in three set-offs
                for h,d in ((15,3.2),(26,2.2),(35,1.3)): slab(x,5,13.5+d/2-.1,2.1,h,d,DT,L);far or box((x,5+h+.15,13.5+d/2),(2.4,.4,d+.4),pale,L)
            for x in (-9.2,0,9.2):
                if a==0 and x==0: continue
                win(x,16,13.5,4.2 if x else 5.,18,DT,bars=3)
            crenel(-13.5,13.5,42,13.3,1.3,DW,WH,1.6,1.8);slab(0,41.2,13.5,28.6,.9,1.6,DT,L)
            for s in pm: # flying arches to the corner towers
                pass
            banner(-5.2,33,15.1,2.4,13,'3c5590');banner(5.2,33,15.1,2.4,13,'3c5590')
    for x,z in ((-13,-13),(13,-13),(-13,13),(13,13)): # arches from tower to keep, and turrets
        s,t=x/13,z/13;last=None
        for i in range(N(9,4)+1): f=i/N(9,4);q=(x+s*6.2*f,31-7.5*f**2.2,z+t*6.2*f);last is None or beam(last,q,1.6,1.9,DT,L);last=q
        rtower(x,z,2.5,33,55,12,DW,DB,10,[(atan2(x,z)*180/pi,46,.9,3.4)],trim=DT,l=WH)
    drum(0,41,64,0,10.4,9.6,DW,WH,N(16,8),ph=pi/16);far or [sculpt([(0,y,0,10.7),(0,y+.6,0,10.7)],DT,L,16,phase=pi/16) for y in (43,52)]
    for a in range(0,360,45):
        with yaw(a+0): win(0,53.5,9.75,2.1,7.5,DT);slab(0,42,10.1,.01,.01,.01) if False else None
    for a in range(0,360,45):
        with yaw(a+22.5): slab(0,41,10.1,1.1,24,1.,DT,L);cone(0,66,10.3,.75,5,DB,SH,6,False)
    sculpt([(0,63.5,0,10),(0,65,0,11.6),(0,66,0,11.6)],DT,L,N(16,8),phase=pi/16);merlons(0,66,0,11.6,18,DW,WH,1.5);cone(0,66.6,0,9.8,34,DB,SH,16)
    for a in range(0,360,90): # dormers in the great roof
        with yaw(a): slab(0,69,6.3,2.4,4.2,3.2,DW,WH);win(0,69.6,7.95,1.2,3.1,DT,bars=1);cone(0,73.1,6.5,1.5,4.4,DB,SH,6,False)
    # the door
    slab(0,5,16.2,11,19,6,DW,WH,True);pane(0,6.3,19.28,6,11,'2a2320',0);lancet(0,13.5,19.4,4.1,7.5,1.4,1.3,DT,L,6);[slab(s*4.1,6.3,19.4,1.3,7.3,1.3,DT,L) for s in pm]
    poly([(-6.4,24),(6.4,24),(0,31)],16.2,6.6,DB,SH);win(0,18.8,19.3,2.6,4.4,DT)
    for s in pm: brazier(s*8.6,6.3,30,1.15);rtower(s*7.,17.6,1.7,5,24,7,DW,DB,8,trim=DT,l=WH);b.mark('street',(s*3.4,11,21.5))
    if not far:
        for i in range(-2,3): rod((i*1.15,6.3,19.5),(i*1.15,13.5,19.5),.12,iron,M,n=5)
def down_wall():
    sculpt_=None;slab(0,-9,0,14.4,10.2,4.6,stone,S);slab(0,1.1,0,14.4,10.6,3.5,DW,WH);col((0,1,0),(14.4,21,3.8));slab(0,11.5,0,14.4,.5,4.5,DT,L);crenel(-7.2,7.2,12,1.9,.9,DW,WH);crenel(-7.2,7.2,12,-1.9,.6,DW,WH,h=.9)
    for s in (-1,0,1):
        slab(s*4.8,-5,2.2,1.5,13,1.5,DT,L);far or (slab(s*4.8,8,1.95,1.3,2.2,1.,DT,L),)
        if not far and s<1: win(s*4.8+2.4,4.6,1.76,.5,2.6,DT,c='2a2826',e=0,bars=1)
    if not far:
        for i in range(12): beam((-6.6+i*1.2,10.6,1.6),(-6.6+i*1.2,11.5,2.25),.3,.4,DT,L)
    banner(2.4,10.6,1.9,1.5,5.2,'3c5590') if not far else None
def down_tower(): rtower(0,0,4.5,-8,20,10,DW,DB,14,[(a,y,.8,2.8) for a in (-60,0,60,180) for y in (7,14)],trim=DT,l=WH);b.mark('street',(0,10,6))
def down_gate():
    for s in pm: rtower(s*8.2,0,4.3,-8,22,11,DW,DB,14,[(a,y,.8,3.) for a in (-20*s,180) for y in (8,15)],trim=DT,l=WH);banner(s*8.2,17.5,4.5,2.,8,'3c5590')
    for z in (-3.1,3.1): lancet(0,5.6,z,4.3,4.4,1.1,1.3,DT,L,7)
    poly([(-4.3,5.6),(-5,5.6),(-5,18),(5,18),(5,5.6),(4.3,5.6),(3.66,8.1),(2.58,9.3),(1.3,9.85),(0,10.05),(-1.3,9.85),(-2.58,9.3),(-3.66,8.1)][::-1],0,6.2,DW,WH);[slab(s*4.55,-6,0,.9,11.8,6.2,DW,WH) for s in pm]
    col((0,14,0),(9,8,6));crenel(-5,5,18,2.9,1.,DW,WH);crenel(-5,5,18,-2.9,1.,DW,WH);slab(0,17.4,0,10,.6,7.2,DT,L);win(-2.1,12,3.1,1.1,3.4,DT);win(2.1,12,3.1,1.1,3.4,DT)
    for s in pm: b.mark('street',(s*3.3,5.,3.9));b.mark('warm',(s*3.3,5.,-3.9))
    if not far: [beam((i*1.3,9.9-abs(i)*.5,0),(i*1.3,7.2,0),.16,.16,iron,M) for i in range(-3,4)]
# ---- north: logs, shields and roofs like upturned ships
NW,NR,ND='7a5b41','5b4d44','4a3628'
def shieldr(x,y,z,r,c):
    with at((x,y,z),(90,0,0)): sculpt([(0,-.1,0,r),(0,.18,0,r*.94),(0,.3,0,r*.5)],c,BO,N(14,7));far or (loop(0,0,.0,.01,.01,.01,.01) if False else sculpt([(0,.25,0,r*.28),(0,.6,0,r*.16)],iron,M,8))
def logs(x0,x1,z,y0,y1,r=.62,c=NW,point=False): # upright logs along x
    n=max(int((x1-x0)/(r*1.86)),1);n=N(n,max(n//4,1));w=(x1-x0)/n
    for i in range(n):
        x=x0+w*(i+.5);h=y1+(0 if far else rng.uniform(-.2,.3))
        if far: slab(x,y0,z,w,y1-y0,1.2,c,BO)
        else: sculpt([(x,y0,z,r),(x,h-(1.1 if point else 0),z,r*.96)]+([(x,h,z,.08)] if point else []),c,BO,6,phase=rng.uniform(0,1))
def gablewall(hw,y,h,z,s,c=NW,belly=.22): # the end wall under a hollow roof
    f=lambda t: (hw*t,y+h*max(0.,1-t)**(1+belly*1.6)-max(0.,t-1)*h*.3);P=[(-hw,y-.5)]+[(hw,y-.5)]+[f(t) for t in (.75,.5,.25,0)]+[(-f(t)[0],f(t)[1]) for t in (.25,.5,.75)];poly(P,z,.9,c,BO)
    if not far:
        for t in (.72,.42,.16): q=f(t);beam((-q[0],q[1],z+s*.6),(q[0],q[1],z+s*.6),.55,.6,ND,BO)
        for u in pm: a=f(.72);beam((u*a[0],a[1],z+s*.7),(0,y+h*.93,z+s*.7),.5,.55,ND,BO);beam((u*a[0]*.45,y,z+s*.65),(u*a[0]*.9,y+h*.3,z+s*.65),.5,.5,ND,BO)
def north_mark():
    slab(0,-9,0,42,13,72,'8b8880',S,True,.95)
    if not far:
        for i in range(64):
            a=rng.uniform(0,1);side=i%4;x,z=(21.4*(2*a-1),36.4*(1 if side==0 else -1)) if side<2 else ((1 if side==2 else -1)*21.2,36*(2*a-1))
            if side==0 and abs(x)<8: continue
            with at((x,rng.uniform(-1,3),z),(rng.uniform(-20,20),rng.uniform(0,90),rng.uniform(-20,20))): box((0,0,0),(rng.uniform(2,4),rng.uniform(1.6,2.8),rng.uniform(1.6,3)),vary('85827b',.7,1.1),BR)
    steps(12,0,4,46,35.5,'8b8880',BR)
    for s in pm: # long walls
        with yaw(90*s,(0,0,0)): logs(-30,30,15,3,14.5,.8);slab(0,13.6,15.3,61,1.1,1.5,ND,BO);col((0,9,15),(60,12,1.6))
        for i in range(7):
            z=-27+i*9;beam((s*21.6,2,z),(s*15.4,13,z),1.2,1.3,ND,BO);slab(s*21.6,-3,z,2.6,6.,2.6,'85827b',BR)
            if i<6:
                with yaw(90*s): win(-s*(z+4.5),7.2,15.9,2.3,4.2,ND,BO,0);N(0,1) or [shieldr(-s*(z+4.5)+u*2.6,9.,15.9,1.05,rng.choice(('7c3328','3f5668','a58a52','55623f'))) for u in pm]
    shingled(20.5,33,12.5,23,NR,ncol=11);shingled(12.5,21,31,20,NR,rows=7,ncol=8);shingled(6.6,9.5,48,15,NR,rows=6,ncol=5)
    for z,s in ((31.8,1),(-31.8,-1)): gablewall(18,13,21,z,s)
    for z,s in ((19.8,1),(-19.8,-1)): gablewall(11,31.5,18,z,s)
    for z,s in ((8.6,1),(-8.6,-1)): gablewall(5.6,48.5,13.5,z,s)
    slab(0,27,0,20,6,39,NW,BO);slab(0,44,0,10.5,6,17,NW,BO)
    for z,y,k in ((33,35.5,1.25),(21,51,1.),(9.5,63,.8)):
        for s in pm: prow(s*z,y,s,k=k)
    with at((0,62.5,0)): sculpt([(0,0,0,1.8),(0,5,0,1.5)],ND,BO,N(8,5));cone(0,5,0,2.6,9,NR,SH,8)
    # the front: a deep porch with carved posts, a door, and light in the gable
    logs(-15,15,31.4,3,14,.8)
    for s in pm:
        for z in (33,39.5): x=s*6.6;sculpt([(x,-2,z,1.5),(x,5,z,1.15),(x,15,z,1.),(x,16,z,1.5)],NW,BO,N(10,6),flute=.12);far or [loop(0,0,0,.01,.01,.01,.01) if False else sculpt([(x,y,z,1.32),(x,y+.5,z,1.32)],gold,G,10) for y in (6,11,14.6)];col((x,7,z),(2,18,2))
        brazier(s*9.8,4,40,1.2);banner(s*11.3,13.3,32.3,2.6,7.5,'6e2821');b.mark('fire',(s*4.5,8.5,34))
    with at((0,0,35)): shingled(9.4,6.5,15.5,10,NR,rows=5,ncol=4)
    gablewall(8.,16,8.6,40.6,1);prow(41.4,25.6,1,k=.8);shieldr(0,18.6,41.5,1.7,'7c3328')
    pane(0,4,32.4,6.4,9.5,'231a15',0,.3);lancet(0,11,32.6,3.9,3.8,1.,1.2,gold,G,5);[slab(s*3.9,4,32.6,1.,7.,1.1,ND,BO) for s in pm];[win(x,17.5,32.4,2.2,5,ND,BO,.5) for x in (-5.5,0,5.5)];win(0,35,20.5,3.2,5.5,ND,BO,.5);win(0,51.5,9.2,2,4.,ND,BO,.5)
def north_wall():
    slab(0,-9,0,14.4,11.2,4.4,'85827b',BR,t=.93);logs(-7.2,7.2,.5,1,11.4,.66,NW,True);col((0,1,.2),(14.4,20,3.));slab(0,7.,-1.4,14.4,.45,3.,ND,BO,True)
    for y in (4,8.8): beam((-7.2,y,1.25),(7.2,y,1.25),.5,.6,ND,BO)
    if not far:
        for i in range(3): shieldr(-4.8+i*4.8,6.5,1.5,1.05,('7c3328','3f5668','a58a52')[i])
        for i in range(8):
            with at((-6.3+i*1.8,rng.uniform(-.3,.9),2.1),(rng.uniform(-20,20),rng.uniform(0,90),0)): box((0,0,0),(1.8,1.3,1.2),vary('85827b',.7,1.1),BR)
        for s in pm: beam((s*4.8,0,-3.2),(s*4.8,7,-.8),.45,.5,ND,BO)
def north_tower():
    slab(0,-9,0,8.6,12,8.6,'85827b',BR,True,.92)
    for a in range(0,360,90):
        with yaw(a): logs(-3.4,3.4,3.3,2.5,15,.62);beam((-4.3,15,4.3),(4.3,15,4.3),.7,.8,ND,BO);beam((-4.2,2.5,4.),(-4.2,21,4.),.75,.75,ND,BO);slab(0,15.4,4.2,8.6,1.5,.35,NW,BO);win(0,8,3.95,1.3,2.6,ND,BO,0);far or shieldr(0,12.9,4.1,.95,'7c3328')
    slab(0,14.9,0,9,.5,9,ND,BO);col((0,9,0),(7.6,13,7.6));slab(0,15,0,5,6.,5,NW,BO)
    shingled(6.3,6.2,20,8,NR,rows=5,ncol=4);[gablewall(5.,20.3,7.,s*5.4,s) for s in pm];[prow(s*6,28,s,k=.5) for s in pm];b.mark('fire',(0,18,4.6));brazier(0,-.5,7.2,.8) if False else None
def north_gate():
    for s in pm:
        slab(s*8.2,-9,0,7.6,11.5,8,'85827b',BR,True,.94)
        for z in (-3.4,3.4):
            with at((s*8.2,0,z)): logs(-3.3,3.3,0,2,16,.66)
        for x in (4.9,11.5):
            with yaw(90,(s*x,0,0)): logs(-3.4,3.4,0,2,16,.66)
        col((s*8.2,8,0),(7,14,7.4));far or [shieldr(s*8.2+u*1.5,y,4.3,1.05,c) for u,y,c in((-1,9,'7c3328'),(1,9,'3f5668'),(0,12,'a58a52'))];banner(s*8.2,15,4.4,1.01,.02,'6e2821') if False else None;brazier(s*5.9,0,6.4,.9)
    slab(0,10.2,0,11,5.6,7.4,NW,BO,True);logs(-5,5,3.6,10.4,16,.62);beam((-5.6,10.2,4.2),(5.6,10.2,4.2),.9,1.,ND,BO);beam((-5.6,10.2,-4.2),(5.6,10.2,-4.2),.9,1.,ND,BO)
    with yaw(90): shingled(6.6,13.4,15.8,9,NR,rows=6,ncol=7);[gablewall(5.4,16.2,7.6,t*12.2,t) for t in pm];[prow(t*13.2,25,t,k=.75) for t in pm]
    with at((0,0,2.5)): shingled(4.6,4.6,15.6,7.5,NR,rows=4,ncol=3)
    gablewall(3.9,16,6.4,6.6,1);win(0,16.6,7.15,1.8,3.2,ND,BO,.5);shieldr(0,12.8,4.5,1.7,'7c3328');prow(7.4,23,1,k=.55)
    for s in pm: b.mark('fire',(s*3.4,7,4.6))
# ---- sand: tiers of warm stone, tile and gold
SA,SB,ST_,SR='ecc78e','dcae74','3f8f8b','a5573a'
def sdome(x,y,z,r,c=ST_,ribs=12,fin=True):
    n=N(18,8);sculpt([(x,y,z,r),(x,y+r*.28,z,r*1.04),(x,y+r*.66,z,r*.9),(x,y+r*.98,z,r*.60),(x,y+r*1.18,z,r*.28),(x,y+r*1.32,z,.06)],c,PL,n)
    if not far:
        for i in range(ribs):
            with yaw(360*i/ribs,(x,y,z)): pipe([(0,r*.02,r*1.0,.13*r**.5),(0,r*.3,r*1.04,.13*r**.5),(0,r*.68,r*.89,.12*r**.5),(0,r*.99,r*.59,.1*r**.5),(0,r*1.2,r*.24,.08*r**.5)],gold,G,4)
        sculpt([(x,y-.15*r**.5,z,r*1.07),(x,y+.16*r**.5,z,r*1.07)],gold,G,n)
    if fin: rod((x,y+r*1.28,z),(x,y+r*1.75,z),.06*r**.5+.05,gold,G,.03,5);sculpt([(x,y+r*1.38,z,.05),(x,y+r*1.46,z,r*.09),(x,y+r*1.54,z,.05)],gold,G,7)
def arcade(x0,x1,y,z,n,h,c=SA,tile=ST_,lit_=True): # blind arches along x, one in so many alight
    w=(x1-x0)/n
    for i in range(n):
        x=x0+w*(i+.5);on=lit_ and (i*7+int(y))%3!=0
        pane(x,y,z+.05,w*.56,h,AM if on else '3a2a22',.8 if on else 0,.5)
        if far: continue
        slab(x-w*.36,y,z+.2,w*.16,h-w*.2,.6,c,L);slab(x+w*.36,y,z+.2,w*.16,h-w*.2,.6,c,L)
        with b.detail(): lancet(x,y+h-w*.28,z+.2,w*.33,w*.3,w*.1,.6,tile,PL,3)
def obel(x,y,z,h,w):
    slab(x,y-1,z,w*1.9,1+w*.7,w*1.9,SB,S,True);sculpt([(x,y+w*.7,z,w*.72),(x,y+h*.9,z,w*.46)],SA,L,4,phase=pi/4);sculpt([(x,y+h*.9,z,w*.5),(x,y+h,z,.05)],gold,G,4,phase=pi/4);col((x,y+h*.4,z),(w,h*.9,w));far or [sculpt([(x,y+h*q,z,w*(.745-.27*q)),(x,y+h*q+.5,z,w*(.745-.27*q))],ST_ if q<.6 else gold,PL if q<.6 else G,4,phase=pi/4) for q in (.28,.5,.72)]
def sand_mark():
    H=[0,9,18,26.5,34.5,42];Wd=[34,28.5,22.5,17,12]
    for i,w in enumerate(Wd):
        y0,y1=H[i],H[i+1];slab(0,y0-(8 if i==0 else .5),0,2*w,y1-y0+(8 if i==0 else .5),2*w,SA if i%2==0 else SB,WH,True,.965)
        slab(0,y1-1.1,0,2*w+1.2,1.1,2*w+1.2,pale,L);far or slab(0,y1-1.9,0,2*w+.5,.75,2*w+.5,ST_ if i%2==0 else SR,PL)
        for a in range(0,360,90):
            with yaw(a):
                n=max(int((w-6)/3.4),1)
                for s in pm: arcade(*((6.3,w-1.6) if s>0 else (-w+1.6,-6.3)),y0+1.2,w*.985,n,y1-y0-3.4)
                if a and i<4: arcade(-5.8,5.8,y0+1.2,w*.985,3,y1-y0-3.4)
                if not far:
                    for s in pm: # gardens on the ledges
                        for k in range(int((w-7)/3.)): x=s*(8+k*3.+rng.uniform(-.5,.5));b.rock((x,y1+.9,w-1.4),(rng.uniform(2.2,3.4),rng.uniform(1.6,3.),rng.uniform(1.8,2.6)),MO,vary('6c8a42',.75,1.15),1);rng.random()<.5 and b.rock((x+.6,y1-1.2,w+.5),(1.4,rng.uniform(2.,4.),.9),MO,vary('5f7f3c',.75,1.1),1)
                elif i<4:
                    for s in pm: slab(s*(w*.62),y1,w-1.5,w*.6,1.5,2,'68843f',MO)
    # the stair of a hundred steps, with its walls
    n=N(84,14)
    for i in range(n): f=(i+1)/n;z0=52-(52-12)*i/n;slab(0,42*f-1.1-(3 if far else 1.2),z0-2.2,10.4,1.1+(3 if far else 1.2),4.6,pale if i%2 else SA,L)
    for k in range(20): far or b.colbox((0,42*(k+.5)/20-1.4,52-40*(k+.5)/20),(10.4,3.2,2.6))
    for s in pm:
        beam((s*6.2,-1.6,53.2),(s*6.2,41.6,12),1.9,4.2,SB,WH);far or [slab(s*6.2,42*q-1.,52-40*q+1.2,2.6,3.6,2.6,SA,L) or slab(s*6.2,42*q+2.6,52-40*q+1.2,1.6,.9,1.6,gold,G) for q in (.0,.215,.43,.64,.83)]
        brazier(s*6.2,1.8,54,1.3);obel(s*17,0,45,26,3.4);obel(s*25.6,9,25.6,17,2.3);obel(s*25.6,9,-25.6,17,2.3)
        for z in (9.,-9.): sdome(s*19.6,18.,z*2.18,3.,SR)
    # the house of the sun
    drum(0,41.5,50,0,10.4,10.1,SA,WH,N(16,8),ph=pi/16);sculpt([(0,49.6,0,11),(0,51,0,11)],gold,G,N(16,8),phase=pi/16)
    for a in range(0,360,30):
        with yaw(a+15): sculpt([(0,42,11.1,.62),(0,49.6,11.1,.52)],pale,L,N(8,5));pane(0,43,10.12,.01,.01) if False else None
        with yaw(a): pane(0,42.6,10.32,2.6,5.6,AM if a%60==0 else '3a2a22',.9 if a%60==0 else 0,.5)
    sdome(0,51,0,9.6,ST_,16);b.mark('beacon',(0,47,13))
    with at((0,62.5,-11.5)): # the sun itself, standing behind
        loop(0,0,0,13,13,1.5,1.2,gold,G,N(40,16));loop(0,0,0,10.6,10.6,.5,.7,gold,G,N(36,12))
        for i in range(N(24,12)): a=tau*i/N(24,12);l_=17.4 if i%2==0 else 15.6;poly([(13.6*cos(a-.06),13.6*sin(a-.06)),(13.6*cos(a+.06),13.6*sin(a+.06)),(l_*cos(a),l_*sin(a))],0,.6,gold,G)
        for s in pm: slab(s*9.4,-20,0,1.8,11.5,1.8,SA,WH)
def sand_wall():
    slab(0,-9,0,14.4,19.2,4.6,SA,PL,t=.9);col((0,1,0),(14.4,20,4.));slab(0,7.4,0,14.4,.9,4.5,ST_,PL);slab(0,10.1,0,14.4,.6,4.7,pale,L)
    n=N(8,4)
    for i in range(n): x=-7.2+14.4*(i+.5)/n;slab(x,10.7,1.75,1.15,1.1,.8,SA,PL);far or (sculpt([(x,11.8,1.75,.58,.4),(x,12.15,1.75,.5,.36),(x,12.4,1.75,.2,.15)],SA,PL,8))
    for s in pm: sculpt([(s*7.0,-9,1.4,1.9),(s*7.0,8,1.3,1.1),(s*7.,11.5,1.3,.9),(s*7.,13.6,1.3,.1)],SB,PL,N(9,5))
    if not far:
        for i in range(5): x=-5+i*2.5;box((x,5.2,2.2),(.34,.34,1.5),'5c4029',BO)
        arcade(-5.2,5.2,1.2,2.16,3,3.2,lit_=False)
def sand_tower():
    slab(0,-9,0,9.4,26,9.4,SA,PL,True,.84);slab(0,16.4,0,9,.9,9,pale,L);slab(0,14.6,0,8.6,1.,8.6,ST_,PL)
    for a in range(0,360,90):
        with yaw(a): arcade(-2.9,2.9,9.,4.12,2,4.4);crenel(-4.3,4.3,17.3,4.,.7,SA,PL,1.,1.1);slab(0,17.3,0,.1,.1,.1) if False else None;sculpt([(4.15,17,4.15,.9),(4.15,20,4.15,.75),(4.15,21.8,4.15,.06)],SB,PL,N(8,5))
    drum(0,17,20.5,0,3.5,3.4,SA,PL,N(12,8));sdome(0,20.5,0,3.4,ST_,10);b.mark('warm',(0,12,6.5))
def sand_gate():
    for s in pm:
        slab(s*8.6,-9,0,8.4,30,8.6,SA,PL,True,.86);slab(s*8.6,20.4,0,8.2,.9,8.4,pale,L);slab(s*8.6,18.2,0,7.9,1.2,8.1,ST_,PL);drum(s*8.6,21,24,0,3.1,3.,SA,PL,N(12,8));sdome(s*8.6,24,0,3.1,SR,10)
        with at((s*8.6,0,0)): arcade(-2.3,2.3,12.4,3.9,2,4.);arcade(-2.3,2.3,6.6,4.2,2,3.6,lit_=False)
        brazier(s*6.2,0,6.6,1.)
    P=[(-4.4,-6),(-4.9,-6),(-4.9,17.2),(4.9,17.2),(4.9,-6),(4.4,-6),(4.4,6),(4.7,7.6),(4.0,9.5),(2.5,11),(0,12.2),(-2.5,11),(-4.0,9.5),(-4.7,7.6),(-4.4,6)];poly(P[::-1],0,7.4,SB,PL);col((0,15,0),(9,5,7));slab(0,17.2,0,10,1.,8.2,gold,G)
    for z in (3.9,-3.9): lancet(0,6,z,4.6,6.4,.8,.5,ST_,PL,7);lancet(0,6.2,z,5.4,7.6,.45,.4,gold,G,7)
    crenel(-4.9,4.9,18.2,3.4,.8,SA,PL);crenel(-4.9,4.9,18.2,-3.4,.8,SA,PL);[b.mark('street',(s*3.2,6.,4.6)) for s in pm]
# ---- lamp: many roofs, each a little smaller than the one it carries
LR,LP,LW,LT='3f5560','8f3b2c','d8cbb0','59636b'
def rail(n,r,y,c=LP,ph=0.):
    if far: return
    with b.detail(): rail_(n,r,y,c,ph)
def rail_(n,r,y,c,ph):
    V=ngon(r,n,ph)
    for i in range(n):
        p,q=V[i],V[(i+1)%n]
        for h in (.55,1.1): beam((p[0],y+h,p[1]),(q[0],y+h,q[1]),.16,.16,c,BO)
        for f in (0,.25,.5,.75): x=p[0]+(q[0]-p[0])*f;z=p[1]+(q[1]-p[1])*f;slab(x,y,z,.2,1.25 if f else 1.6,.2,c,BO)
def lanternp(x,y,z,k=1.,on=True): # a paper lantern on its cord
    sculpt([(x,y-.9*k,z,.2*k),(x,y-.6*k,z,.55*k),(x,y,z,.62*k),(x,y+.55*k,z,.2*k)],'ff8a4a','paint',N(8,5)) if False else b.cyl((x,y-.75*k,z),(x,y+.55*k,z),.5*k,.44*k,'paint','ff8c48',N(8,5),False,emit=.7)
    far or (rod((x,y+.5*k,z),(x,y+2.2*k,z),.05,dark,M,n=4),slab(x,y+.5*k,z,.9*k,.16*k,.9*k,dark,M),slab(x,y-.9*k,z,.7*k,.16*k,.7*k,dark,M))
def pavilion(x,z,y,r,h,k=1,tiers=2):
    with at((x,y,z),(0,45,0)):
        for i in range(4):
            with yaw(90*i): sculpt([(r*.7,0,r*.7,.42),(r*.7,h,r*.7,.36)],LP,BO,N(8,5));col((r*.7,h/2,r*.7),(.7,h,.7));lanternp(0,h-1.5,r*.72,.8)
        slab(0,h-.5,0,r*1.55,.6,r*1.55,LP,BO)
        skirt(4,r*.55 if tiers>1 else .2,r*1.55,h+r*.62,h,r*.34,LR,ph=pi/4)
        if tiers>1: slab(0,h+r*.4,0,r*.74,r*.55,r*.74,LW,PL);skirt(4,.15,r*.95,h+r*1.75,h+r*.9,r*.22,LR,ph=pi/4)
        rod((0,h+r*(1.7 if tiers>1 else .6),0),(0,h+r*(2.2 if tiers>1 else 1.),0),.16,gold,G,.05,5)
def lamp_mark():
    slab(0,-9,0,62,11.4,62,'8d8a84',S,True,.97);slab(0,2.3,0,63,.7,63,pale,L);slab(0,2.4,0,46,5.2,46,LT,S,True,.97);slab(0,7.3,0,47,.7,47,pale,L);steps(13,0,3,44,31.2);
    with at((0,0,0)): steps(11,3,8,33,23.2)
    for y,w in ((3.,30.6),(8.,22.8)):
        for a in range(0,360,90):
            with yaw(a):
                for s in pm:
                    x0,x1=(7.8,w) if s>0 else (-w,-7.8)
                    if a: x0,x1=(0,w) if s>0 else (-w,0)
                    if far: slab((x0+x1)/2,y,w,x1-x0,1.1,.4,pale,L);continue
                    m=int((x1-x0)/2.6)
                    for i in range(m+1): x=x0+(x1-x0)*i/m;slab(x,y,w,.42,1.6,.42,pale,L);i<m and slab(x+(x1-x0)/m/2,y+.3,w,(x1-x0)/m-.5,.85,.2,ash,L)
    n=8;ph=pi/8;y=8.
    for i in range(9):
        r=12.2-i*.78;h=6.9-i*.26
        sculpt([(0,y-.4,0,r),(0,y+h,0,r*.985)],LW if i%2==0 else 'cdb998',PL,8,phase=ph);col((0,y+h/2,0),(r*1.7,h,r*1.7));sculpt([(0,y-.2,0,r+1.5),(0,y+.25,0,r+1.5)],LP,BO,8,phase=ph) if i else None
        for k in range(8): # posts at the corners, a lit screen in every face
            a=rad(45*k)+ph;sculpt([(r*1.01*sin(a),y-.3,r*1.01*cos(a),.5),(r*1.0*sin(a),y+h,r*1.0*cos(a),.44)],LP,BO,N(7,4))
            with yaw(45*k):
                ap=r*cos(pi/8);w=r*.44
                if i==0 and k==0: continue
                pane(0,y+.9,ap+.1,w,h*.56,'ffbe6a',.75,0)
                if not far:
                    for s in pm: slab(s*(w/2+.18),y+.5,ap+.15,.34,h*.7,.5,LP,BO)
                    for q in (.5,h*.62+.5): slab(0,y+q,ap+.18,w+.8,.34,.6,LP,BO)
                    for j in range(1,4): slab(-w/2+w*j/4,y+.9,ap+.2,.12,h*.56,.12,'4a2a20',BO)
                    for q in (.3,.62): slab(0,y+.9+h*.56*q,ap+.2,w,.12,.12,'4a2a20',BO)
                    for s in (-1,0,1): beam((s*r*.24,y+h-1.5,ap+.1),(s*r*.24,y+h-.1,ap+1.9),.34,.42,LP,BO)
        i and rail(8,r+1.35,y+.25,ph=ph)
        skirt(8,r*.9,r+5.0-i*.14,y+h+1.5,y+h-.9,1.9,LR,ph=ph)
        if i%2==0:
            for k in range(4): a=rad(90*k)+ph;R=r+4.3;lanternp(R*sin(a),y+h-1.5,R*cos(a),.95)
        y+=h+.9
    skirt(8,.3,8.4,y+6.8,y+.3,1.7,LR,ph=ph);sculpt([(0,y-.4,0,5.4),(0,y+1.2,0,5.2)],LW,PL,8,phase=ph)
    rod((0,y+6.,0),(0,y+21,0),.45,gold,G,.08,7)
    for j in range(7): q=y+8+j*1.55;rr=2.1-j*.22;sculpt([(0,q,0,rr),(0,q+.4,0,rr*1.02),(0,q+.55,0,rr*.6)],gold,G,N(14,7))
    sculpt([(0,y+18.9,0,.1),(0,y+19.6,0,.75),(0,y+20.4,0,.1)],gold,G,8);b.mark('beacon',(0,y+9,0));b.mark('beacon',(0,24,20))
    pane(0,8,12.2*cos(pi/8)+.3,4.4,5.2,'2a1a16',0,0);[slab(s*2.6,8,11.7,.8,5.8,.9,LP,BO) for s in pm];slab(0,13.4,11.8,7.4,.9,1.2,gold,G)
    for s in pm:
        for t in pm: pavilion(s*25.6,t*25.6,3.,3.3,5.4)
        slab(s*8.9,8,20.4,2.,1.2,2.,pale,L);sculpt([(s*8.9,9.2,20.4,.5),(s*8.9,11.4,20.4,.45)],pale,L,8);slab(s*8.9,11.4,20.4,1.5,.3,1.5,pale,L);b.box((s*8.9,12.2,20.4),(.95,1.,.95),'paint','ffb25c',emit=.8);skirt4=None;cone(s*8.9,12.8,20.4,1.2,1.4,LT,SH,6,False);b.mark('lantern',(s*8.9,12.2,21.6))
        sculpt([(s*6.5,-2,49,.95),(s*6.1,11.5,49,.75)],LP,BO,N(10,6));col((s*6.3,5,49),(1.6,14,1.6));lanternp(s*3.6,7.9,49,1.3);b.mark('street',(s*3.6,7.4,50.5)) # the great gate on the way up
    beam((-10.4,11.6,49),(10.4,11.6,49),1.3,1.25,LP,BO);beam((-7.8,9.5,49),(7.8,9.5,49),.8,1.,LP,BO);slab(0,9.9,49,1.6,1.7,1.,gold,G)
    with at((0,12.3,49)): [beam((s*.0,.55,0),(s*11.6,1.5 if True else 0,0),2.,.7,LR,SH) for s in pm]
def lamp_wall():
    slab(0,-9,0,14.4,10.4,3.6,'8d8a84',S,t=.95);slab(0,1.3,0,14.4,7.6,2.4,LW,PL);col((0,1,0),(14.4,18,2.8));slab(0,1.2,0,14.4,.5,2.8,LP,BO);slab(0,8.3,0,14.4,.5,2.7,LP,BO)
    for s in pm:
        with at((0,9.35,s*1.15),(s*31,0,0)):
            box((0,0,0),(14.4,.4,2.9),LR,SH)
            if not far: [box((-6.9+i*.86,.26,0),(.3,.22,2.95),hexc(LR)*.84,SH) for i in range(17)]
    slab(0,9.95,0,14.4,.62,.7,hexc(LR)*.8,SH)
    for s in (-1,0,1): slab(s*4.8,1.2,1.25,.7,7.3,.5,LP,BO);slab(s*4.8,1.2,-1.25,.7,7.3,.5,LP,BO)
    if not far:
        for s in pm: # round windows with bars
            with at((s*2.4,5.2,1.28)): loop(0,0,0,1.25,1.25,.3,.5,'4a2a20',BO,16);[beam((x,-1.1,0),(x,1.1,0),.13,.13,'4a2a20',BO) for x in (-.6,0,.6)];[beam((-1.1,x,0),(1.1,x,0),.13,.13,'4a2a20',BO) for x in (-.6,0,.6)]
def lamp_tower():
    slab(0,-9,0,10.4,13.,10.4,'8d8a84',S,True,.93);slab(0,3.7,0,10.8,.6,10.8,pale,L);y=4.2
    with yaw(0):
        for i,(r,h) in enumerate(((5.2,5.4),(4.2,4.4),(3.3,3.6))):
            sculpt([(0,y-.2,0,r),(0,y+h,0,r*.98)],LW,PL,4,phase=pi/4);col((0,y+h/2,0),(r*1.4,h,r*1.4))
            for a in range(0,360,90):
                with yaw(a): ap=r*.707;win(0,y+.9,ap,r*.66,h*.55,LP,BO,0,'ffbe6a',3,.75);sculpt([(ap,y-.2,ap,.36),(ap,y+h,ap,.32)],LP,BO,N(7,4))
            skirt(4,r*.86,r+3.,y+h+1.3,y+h-.6,1.3,LR,ph=pi/4);y+=h+.7
        skirt(4,.2,5.,y+4.4,y+.1,1.1,LR,ph=pi/4);rod((0,y+4.,0),(0,y+6.6,0),.16,gold,G,.04,5)
    for s in pm: lanternp(s*4.6,8.1,5.4,1.);
    b.mark('lantern',(0,8,7))
def lamp_gate():
    for s in pm:
        slab(s*8.2,-9,0,7.4,20.4,7.6,'8d8a84',S,True,.93);slab(s*8.2,11.2,0,7.6,.6,7.8,pale,L);win(s*8.2,5.4,3.62,1.5,3.2,LP,BO,0,'ffbe6a',3,.75);lanternp(s*3.6,7.2,4.6,1.15);b.mark('street',(s*3.6,6.8,5.8))
        with at((s*8.2,11.6,0)): sculpt([(0,0,0,4.1),(0,4.,0,4.)],LW,PL,4,phase=pi/4);win(0,.9,2.95,2.,2.2,LP,BO,0,'ffbe6a',3,.75);skirt(4,.3,6.4,7.2,3.4,1.3,LR,ph=pi/4);rod((0,7.,0),(0,9.,0),.14,gold,G,.04,5)
    slab(0,9.2,0,10,2.6,6.6,LP,BO,True);slab(0,11.6,0,13,.5,8.2,LP,BO);slab(0,12,0,9.4,4.6,5,LW,PL);[win(x,12.8,2.52,1.9,2.6,LP,BO,0,'ffbe6a',3,.75) for x in (-2.9,0,2.9)]
    with at((0,0,0),(0,0,0),1.): 
        with at((0,16.4,0)): b.M=b.M@np.diag([1.45,1,1,1]);skirt(4,3.6,7.4,1.6,0,1.5,LR,ph=pi/4);skirt(4,.4,5.4,5.6,2.,1.2,LR,ph=pi/4);slab(0,1,0,5,1.4,4.4,LW,PL)
    slab(0,21.5,0,5.6,.7,.9,hexc(LR)*.8,SH);[beam((s*2.6,21.9,0),(s*3.9,23.6,0),.4,.5,gold,G) for s in pm];slab(0,9.5,3.5,4.6,1.8,.4,dark,BO);slab(0,9.8,3.72,3.8,1.2,.1,gold,G)
# ---- kiln: iron plates, chimneys and fire
KW,KP,KR,KD='59504b','4c4a4e','8a3b26','2e2b2d'
def plates(x0,x1,y0,y1,z,c=KP,tilt=0.): # riveted plates along x
    if far: return
    nx=max(int((x1-x0)/3.2),1);ny=max(int((y1-y0)/3.4),1);w=(x1-x0)/nx;h=(y1-y0)/ny
    for i in range(nx):
        for j in range(ny):
            if rng.random()<.16: continue
            x=x0+w*(i+.5);y=y0+h*j
            with at((x,y+h/2,z-tilt*(y+h/2-y0)),(-deg(math.atan(tilt)),0,rng.uniform(-1,1))): box((0,0,0),(w*.95,h*.95,.34),vary(c if rng.random()<.8 else rust,.75,1.12),M)
def horn(x,y,z,dx,dz,l,r,c='c9b79a',lay=BR): # a great tusk, out and up
    pipe([(x,y,z,r),(x+dx*l*.34,y+l*.10,z+dz*l*.34,r*.86),(x+dx*l*.56,y+l*.40,z+dz*l*.56,r*.6),(x+dx*l*.56,y+l*.78,z+dz*l*.56,r*.32),(x+dx*l*.42,y+l,z+dz*l*.42,.05)],c,lay,N(8,5));far or sculpt([(x-dx*.2,y-r*1.2,z-dz*.2,r*1.3),(x+dx*.1,y+r*1.1,z+dz*.1,r*1.25)],iron,M,8)
def chimney_(x,z,y0,y1,r,k=1.):
    n=N(12,7);sculpt([(x,y0,z,r*1.3),(x,y0+(y1-y0)*.3,z,r*1.02),(x,y1-r,z,r*.8),(x,y1-r*.3,z,r*1.02),(x,y1,z,r*.98)],KW,'bricks',n);col((x,(y0+y1)/2,z),(r*1.6,y1-y0,r*1.6))
    far or [sculpt([(x,y0+(y1-y0)*q,z,r*(1.12-.3*q)+.1),(x,y0+(y1-y0)*q+.8,z,r*(1.12-.3*q)+.1)],iron if i%2 else rust,M,n) for i,q in enumerate((.3,.5,.68,.84))]
    sculpt([(x,y1-.3,z,r*.75),(x,y1+.05,z,r*.7)],'ff7a2a','paint',n) if False else b.cyl((x,y1-.2,z),(x,y1+.08,z),r*.78,r*.78,'paint','ff6a1e',n,False,emit=1.);b.mark('f%dx%de'%(r*150*k,r*300*k),(x,y1-.3,z));b.mark('lava',(x,y1+r,z))
def gear(x,y,z,r,t,c=rust,teeth=14): # flat on a wall, facing +z
    with at((x,y,z)):
        loop(0,0,0,r,r,r*.24,t,c,M,N(teeth*2,12));[beam((0,0,0),(r*.95*cos(a),r*.95*sin(a),0),r*.16,t*.7,c,M) for a in (0,1.05,2.1,3.14,4.19,5.24)]
        with at((0,0,0),(90,0,0)): sculpt([(0,-t*.8,0,r*.28),(0,t*.8,0,r*.24)],iron,M,N(10,6))
        for i in range(teeth):
            a=tau*i/teeth
            with at((r*1.18*cos(a),r*1.18*sin(a),0),(0,0,deg(a))): far or box((0,0,0),(r*.24,r*.2,t),c,M)
def kiln_mark():
    sculpt([(0,-9,0,45),(0,3,0,43),(0,4,0,42)],KD,BR,N(12,8),phase=pi/8);col((0,-2.5,0),(66,13,66));steps(14,0,4,50,40,KW,S)
    slab(0,3,0,50,26,46,KW,S,True,.84)
    for a in range(0,360,90):
        with yaw(a):
            d=23 if a%180==0 else 25;w=22 if a%180==0 else 20;plates(-w,w,5,27,d,tilt=.16 if a%180==0 else .17)
            slab(0,28.4,d*.84,2*w*.9,2.2,2.6,iron,M);far or [beam((x,30,d*.84),(x,33.4,d*.84+1.6),.7,.7,rust,M) for x in np.linspace(-w*.8,w*.8,7)]
            if a: [pane(x,9,d*.975,2.6,8,'ff8a35',.9,.4) or (far or [beam((x+u*.65,9,d*.975+.2),(x+u*.65,16,d*.96),.2,.2,dark,M) for u in (-1,0,1)]) for x in (-10,0,10)]
            if a%180: gear(0,21,d*.90+.6,5.4,1.1)
    for x,z in ((-22,-20),(22,-20),(-22,20),(22,20)): chimney_(x,z,2,66 if z<0 else 54,4.3)
    # the mouth of the great furnace
    slab(0,3,21.5,23,23,8,KW,'bricks',True,.93);b.tri([[(-5.6,4.2,25.66),(5.6,4.2,25.66),(5.6,13,25.5)],[(-5.6,4.2,25.66),(5.6,13,25.5),(-5.6,13,25.5)],[(-5.6,13,25.5),(5.6,13,25.5),(0,19,25.3)]],None,None,'paint','ff7420',emit=1.)
    lancet(0,12.6,25.9,6.4,7.6,1.7,1.9,iron,M,7);[slab(s*6.4,4,25.9,1.7,8.8,1.9,iron,M) for s in pm];[beam((x,4,26.1),(x,18.2-abs(x)*1.0,25.8),.42,.42,dark,M) for x in (-4,-2,0,2,4)];beam((-6,8.6,26.2),(6,8.6,26.2),.5,.5,dark,M);b.mark('lava',(0,9,30));b.mark('f500x520e',(0,4.6,24.6))
    for s in pm: horn(s*9,20,25,s*.75,.65,17,1.5);brazier(s*13,4,33,1.4);banner(s*15.5,24,21.8,4,14,KR,trim=bronze)
    # the tower
    slab(0,28,0,25,26,25,KW,S,True,.86)
    for a in range(0,360,90):
        with yaw(a): plates(-10.5,10.5,30,53,12.5,tilt=.07);win(-4.6,38,11.9,2.,7,iron,M,.3,'ff9a45',3);win(4.6,38,11.9,2.,7,iron,M,.3,'ff9a45',3);banner(0,50,11.6,3.4,15,KR,trim=bronze);slab(0,53.5,10.9,25,2.6,2.4,iron,M);far or [beam((x,55.6,11),(x,59.6,12.6),.8,.8,rust,M) for x in (-8,-4,4,8)]
    for s in pm:
        for t in pm: horn(s*11,52,t*11,s*.7,t*.7,19,1.55);far or [loop(0,0,0,.01,.01,.01,.01)] if False else None
    sculpt([(0,54,0,10.4),(0,60,0,8.4),(0,62,0,9.6),(0,63,0,9.6)],iron,M,N(12,8));b.cyl((0,62.6,0),(0,63.3,0),8.6,8.6,'paint','ff6a1e',N(12,8),False,emit=1.);b.mark('f900x1500e',(0,62.,0));b.mark('beacon',(0,70,0))
    if not far: # chains to the chimneys
        for x,z in ((-22,-20),(22,-20),(-22,20),(22,20)):
            p0=A([x*.42,50,z*.42]);p1=A([x*.86,48 if z>0 else 56,z*.86]);last=None
            for i in range(15): f=i/14;q=p0*(1-f)+p1*f-A([0,6*4*f*(1-f),0]);last is None or beam(last,q,.75 if i%2 else .32,.32 if i%2 else .75,iron,M);last=q
def kiln_wall():
    slab(0,-9,0,14.4,20,5.,KW,S,t=.84);col((0,1,0),(14.4,20,4.6));plates(-7.1,7.1,.4,10,2.45,tilt=.04);slab(0,10.6,0,14.4,1.,4.7,iron,M)
    for i in range(N(6,3)): x=-7.2+14.4*(i+.5)/N(6,3);beam((x,11.2,1.9),(x,14.2,2.9),.62 if not far else .9,.62,rust,M);far or beam((x,10.4,2.1),(x,11.8,2.5),.9,.9,iron,M)
    for s in pm: slab(s*6.9,-8,2.,1.3,20.4,1.6,iron,M)
    if not far: pane(0,3.4,2.72,1.5,3.,'ff8a35',.8,0);[beam((u*.38,3.3,2.85),(u*.38,6.5,2.72),.14,.14,dark,M) for u in (-1,0,1)]
def kiln_tower():
    slab(0,-9,0,10,26,10,KW,S,True,.84);[(yaw_(a)) for a in range(0,360,90)];slab(0,16.4,0,9.6,1.6,9.6,iron,M)
    for s in pm:
        for t in pm: horn(s*3.9,16.5,t*3.9,s*.7,t*.7,8.5,.8)
    sculpt([(0,17.8,0,2.4),(0,19.6,0,1.5),(0,21.4,0,3.),(0,22,0,3.1)],iron,M,N(11,7));b.cyl((0,21.6,0),(0,22.1,0),2.7,2.7,'paint','ff6a1e',N(11,7),False,emit=1.);b.mark('f300x420e',(0,21.6,0));b.mark('fire',(0,24,0))
def yaw_(a):
    with yaw(a): plates(-4.2,4.2,1.5,15,4.85,tilt=.07);win(0,7.5,4.5,1.1,4,iron,M,.3,'ff9a45',2);far or banner(0,15.6,4.7,2.,6.5,KR,trim=bronze) if a%180==0 else None
def kiln_gate():
    for s in pm:
        slab(s*8.8,-9,0,8.6,32,9,KW,S,True,.85);slab(s*8.8,22.6,0,8.6,1.6,9,iron,M)
        with at((s*8.8,0,0)): plates(-3.8,3.8,1,21,4.4,tilt=.06);win(0,9,3.95,1.3,5,iron,M,.3,'ff9a45',2);banner(0,20,4.0,2.6,8,KR,trim=bronze)
        horn(s*5.6,19,4.2,-s*.62,.5,11,1.2);horn(s*11.6,22.5,0,s*.9,0,11,1.);chimney_(s*9.6,-1.5,22,31,1.5)
        brazier(s*6.,0,7.4,1.1)
    slab(0,11.2,0,10,8.6,7,KW,S,True);plates(-4.8,4.8,11.6,19.4,3.6);slab(0,10.6,0,10.4,1.4,7.8,iron,M);slab(0,19.6,0,10.4,1.3,7.8,iron,M);[beam((x,10.8,3.2),(x,8.,3.2),.5,.5,iron,M) for x in (-3.6,-1.8,0,1.8,3.6)];gear(0,15.4,4.1,2.9,.7,teeth=12)
    far or [beam((x,20.8,3.),(x,23.6,4.2),.62,.62,rust,M) for x in (-4,-2,0,2,4)]
# ---- glow: wood that is still growing, caps that shine from under
GC,GS_,GG,GB='5d5590','cfc3a4','7fe6dc','8b7a5c'
def cap(x,y,z,r,h,c=GC,tilt=0.,e=.42,spots=True): # one great cap: domed above, its gills alight below
    with at((x,y,z),(tilt,0,tilt*.6)):
        n=N(36,24);f=lambda i: 1+.035*sin(5*tau*i/n)+.025*sin(3*tau*i/n+1)
        rows=[(.985,-.10),(1.,.02),(.95,.24),(.80,.54),(.56,.80),(.28,.95),(.05,1.)];V=[[(r*a*f(i)*sin(tau*i/n),h*q,r*a*f(i)*cos(tau*i/n)) for i in range(n)] for a,q in rows];T=[];D=[];cc=hexc(c)
        for j in range(len(V)-1):
            for i in range(n): k=(i+1)%n;a,d,e_,g=V[j][i],V[j][k],V[j+1][k],V[j+1][i];T+=[[a,d,e_],[a,e_,g]];u=cc*(.78+.1*j)*(1 if far else rng.uniform(.93,1.05));w=cc*(.78+.1*(j+1));D+=[[u,u,w],[u,w,w]]
        b.tri(T,None,None,MO if False else BR,A(D))
        m=N(52,24);T=[];D=[];g0,g1,g2=hexc('1f6f8c')*.5,hexc(GG),hexc('2f9aa8')*.62
        for i in range(m): # gills, folded like paper
            a0,a1,a2=tau*i/m,tau*(i+.5)/m,tau*(i+1)/m;p=lambda a,q,yy: (r*q*sin(a),yy,r*q*cos(a));lo=-h*.16;T+=[[p(a0,.975,-h*.09),p(a0,.2,-h*.12),p(a1,.2,lo*1.8)],[p(a0,.975,-h*.09),p(a1,.2,lo*1.8),p(a1,.9,lo)],[p(a1,.9,lo),p(a1,.2,lo*1.8),p(a2,.2,-h*.12)],[p(a1,.9,lo),p(a2,.2,-h*.12),p(a2,.975,-h*.09)]];D+=[[g1,g0,g0],[g1,g0,g2],[g2,g0,g0],[g2,g0,g1]]
        b.tri(T,None,None,'paint',A(D),emit=e)
        if spots and not far:
            for i in range(int(14+r*.6)):
                a=rng.uniform(0,tau);q=rng.uniform(.12,.88);yy=h*np.interp(q,[.05,.28,.56,.80,.95],[1.,.95,.80,.54,.24]);s=rng.uniform(.03,.085)*r;b.rock((r*q*sin(a),yy,r*q*cos(a)),(s*1.7,s*.34,s*1.7),BR,vary('e9e2f4',.95,1.05),1)
        if not far: # what hangs from the rim
            for i in range(int(6+r*.5)):
                a=rng.uniform(0,tau);q=rng.uniform(.5,.95);l_=rng.uniform(.15,.5)*min(r,18);X,Z=r*q*sin(a),r*q*cos(a);rod((X,-h*.1,Z),(X,-h*.1-l_,Z),.06,'5b6b52',BO,.03,3);b.cyl((X,-h*.1-l_-.7,Z),(X,-h*.1-l_,Z),.34,.12,'paint','a8fff2',6,False,emit=.9)
def stem(P,c=GS_): pipe(P,c,BK,N(14,8))
def rootp(a,r0,y0,r1,k,seed=0.): # from the stem down and out
    d=lambda q,t: (q*sin(a+t),q*cos(a+t));p=[(r0,y0,0),(r0+(r1-r0)*.3,y0*.52,.10*sin(seed)),(r0+(r1-r0)*.62,y0*.34+.6,.2*sin(seed+1)),(r0+(r1-r0)*.86,y0*.06+.3,.16*sin(seed+2)),(r1,-4,.2*sin(seed+3))];pipe([(d(q,t)[0],y,d(q,t)[1],k*w) for (q,y,t),w in zip(p,(1.15,1.,.82,.7,.45))],GB,BK,N(9,5))
def pod(a,R,y,r,h,c='7a5a86'): # a round house on the side of the stem
    with yaw(a):
        with at((0,y,R)):
            sculpt([(0,-2.4,-1,r*.3),(0,-.5,0,r*1.16),(0,0,0,r*1.2)],GB,BO,N(12,7));sculpt([(0,0,0,r),(0,h,0,r*1.04)],'b6a27c',PL,N(12,7));cap(0,h-.1,0,r*1.75,r*.95,c,0,.5,False);win(0,.8,r*1.0,r*.5,h*.58,GB,BO,.5,'ffc070',2);col((0,h/2,0),(r*1.8,h+2,r*1.8))
            for s in pm:
                with yaw(s*55): win(0,1.2,r*1.,r*.36,h*.42,GB,BO,.5,'ffc070',1)
            b.mark('glow',(0,1,r*1.9));far or [slab(r*1.18*sin(t),0,r*1.18*cos(t),.14,1.1,.14,GB,BO) for t in np.linspace(-1.9,1.9,9)]
def glow_mark():
    stem([(0,-9,0,15),(0,2,0,12.6),(1.2,12,.4,9.2),(-.4,26,1.1,7.5),(-1.4,42,.2,6.8),(.2,56,-.6,7.2),(0,66,0,9.6)]);col((0,30,0),(14,76,14));col((0,4,0),(20,14,20))
    for i in range(11): a=tau*i/11+.28;rootp(a,8.6,13+3*sin(i*2.1),25+5*sin(i*1.7),2.3+.6*sin(i*3.1),i*1.3)
    if not far:
        for i in range(9): a=tau*i/9;pipe([((9.4-k*.55)*sin(a+k*.13),4+k*9.5,(9.4-k*.55)*cos(a+k*.13),.75-k*.06) for k in range(7)],GB,BK,6)
    cap(0,64,0,35,18,GC,2.);cap(-13,42,9,17,9,'7b4f7d',-7.);cap(14,33,-7,14.5,8,'4f6f8c',6.);cap(9,49,13,11,6,'86608a',-5.)
    for p,q in (((-3,33,2),(-13,43,9)),((3,25,-1),(14,34,-7)),((2,42,3),(9,50,13))): pipe([(*p,3.),((p[0]*.5+q[0]*.5),p[1]*.62+q[1]*.38-1,(p[2]+q[2])/2,2.2),(*q,2.6)],GS_,BK,N(10,6))
    for i,(a,y) in enumerate(((150,10),(35,17),(255,20),(110,27),(330,31),(205,36),(75,42),(300,47),(175,52))): pod(a,10.6 if y<16 else 9.6,y,3.1-.1*(i%3),3.9,('7a5a86','5a7a96','8a6a5a')[i%3])
    n=N(150,36) # the way round and up
    for i in range(n):
        f=i/n;a=.9+f*tau*2.9;y=1+f*51;R=np.interp(y,[0,8,14,26,42,56],[15.5,13.,11.3,9.6,8.9,9.2])
        with at((R*sin(a),y,R*cos(a)),(0,deg(a),0)): box((0,0,0),(tau*R*2.9/n*1.16,.35,3.2),vary('8a6c4c',.8,1.1),BO);not far and i%3==0 and (slab(0,0,1.55,.16,1.3,.16,GB,BO),);not far and i%15==0 and (b.cyl((0,1.3,1.55),(0,2.,1.55),.26,.26,'paint','a8fff2',6,False,emit=.9),)
        far or i%3 or b.colbox((R*sin(a),y-.3,R*cos(a)),(3.4,.9,3.4))
    pane(0,1.2,12.2,5,8.4,'ffc070',.55,.5);lancet(0,7,12.6,3.4,4.4,1.5,1.9,GB,BK,6);[pipe([(s*3.5,-2,12.9,1.4),(s*3.4,7.2,12.6,.95)],GB,BK,N(8,5)) for s in pm];slab(0,-3,15,8,4.3,7,GB,BO,True)
    b.mark('beacon',(0,58,20));b.mark('glow',(0,8,17));b.mark('glow',(-13,37,14));b.mark('glow',(14,29,-3))
def glow_wall(): # a hedge of roots that was asked to grow this way
    slab(0,-9,0,14.4,10.6,3.6,'6f6a5c',BR,t=.9);col((0,0,0),(14.4,18,3.));n=N(7,3)
    for i in range(n):
        q=i*1.7;pipe([(-8+16*k/5,2+1.15*i*(7/n)*.95+1.3*sin(q+k*1.5),.9*sin(q*1.7+k*1.9),.95-.05*i) for k in range(6)],vary(GB,.85,1.1) if not far else GB,BK,N(7,4))
    for s in pm: pipe([(s*6.6,-7,.3,1.7),(s*6.9,2,.2,1.15),(s*7.3,8,0,.85),(s*6.6,10.6,.3,.4)],GB,BK,N(8,5))
    if far: slab(0,1,0,14.4,7.6,1.4,'5a5038',MO);return
    for i in range(13): b.rock((rng.uniform(-6.8,6.8),rng.uniform(1.4,9.2),rng.uniform(-.9,.9)),(rng.uniform(1.6,3.2),rng.uniform(1.,2.),rng.uniform(1.6,2.6)),MO,vary('62744a',.7,1.15),1)
    for x in (-3.6,3.8): cap(x,8.6,1.2,1.5,.8,'7a5a86',8,.6,False);pipe([(x,5.5,.5,.4),(x,8.7,1.2,.3)],GS_,BK,6)
def glow_tower():
    stem([(0,-9,0,4.6),(0,1,0,3.4),(.3,9,0,2.4),(0,17,.2,2.6)]);col((0,4,0),(4.8,26,4.8));[rootp(tau*i/6,2.4,6,8,.9,i) for i in range(6)];cap(0,17,0,8,4.6,GC,3.);pod(0,1.4,9.6,2.5,3.2);cap(-3.2,7.4,-2.2,3.2,1.8,'86608a',-8,.5,False);b.mark('glow',(0,13,4))
def glow_gate():
    for s in pm:
        pipe([(s*10,-8,1,3.2),(s*8.6,2,.4,2.5),(s*7.4,10,0,1.9),(s*4.6,15.6,0,1.5),(-s*.6,18.4,.4*s,1.1),(-s*4.5,17,1.2*s,.5)],GB,BK,N(11,6));pipe([(s*6.6,-7,-2.4,1.9),(s*6.,4,-1.8,1.4),(s*5.6,10,-1.,1.1),(s*2.6,14.6,-.6,.85),(-s*2,16.4,0,.5)],GB,BK,N(9,5));col((s*8,4,0),(4.4,18,5));[rootp((90 if s>0 else 270)*pi/180+d,4,5,11,.9,d) for d in ()]
        with at((s*9.6,0,0)): cap(0,15,0,6.4,3.8,GC,s*4.);pipe([(s*-.6,8,0,1.6),(0,15.4,0,1.2)],GS_,BK,N(9,5))
        with at((s*9.,0,0)): pod(0,2.2,6.4,2.1,2.9)
        lanternp(s*3.,10.2,.6,1.1) if False else (b.cyl((s*3.,10.,.5),(s*3.,11.3,.5),.5,.3,'paint','a8fff2',N(8,5),False,emit=.9),rod((s*3.,11.2,.5),(s*3.,14.4,.3),.06,dark,M,n=4));b.mark('glow',(s*3.,10,1.6))
    if not far: [b.rock((rng.uniform(-8,8),16.5+rng.uniform(-1,1.4)-abs(0),rng.uniform(-1,1)),(2.4,1.3,2.),MO,vary('62744a',.7,1.15),1) for _ in range(9)]
# ---- steppe: red rock, hide, horn and wind
TR,TH,TW,TD='b57a55','cdb48c','7c5a3d','7b3a2c'
def tent(x,y,z,r,h,rh,c=TH,n=12,cap_=.24,doors=(0,)):
    with at((x,y,z)):
        n=N(n,8);sculpt([(0,-.6,0,r),(0,h,0,r*1.02)],'a98d68',F if False else PL,n);col((0,h/2,0),(r*1.75,h,r*1.75))
        sculpt([(0,h-.5,0,r*1.28),(0,h+.1,0,r*1.26),(0,h+rh*.34,0,r*.78),(0,h+rh*.72,0,r*.40),(0,h+rh,0,r*cap_)],c,F,n*2 if not far else n,flute=.035)
        if not far:
            for i in range(n): # poles out through the smoke hole, and lashings down
                a=tau*i/n;beam((r*.93*sin(a),h+rh*.18,r*.93*cos(a)),(-r*.16*sin(a),h+rh*1.16,-r*.16*cos(a)),.16+r*.012,.16+r*.012,TW,BO);rod((r*1.24*sin(a),h,r*1.24*cos(a)),(r*1.75*sin(a),0,r*1.75*cos(a)),.05,'6d5a42',BO,n=3)
            for q,f in ((.1,1.265),(rh*.34,.80)): sculpt([(0,h+q-.1,0,r*f),(0,h+q+.45,0,r*f*.97)],TD,F,n*2)
        for a in doors:
            with yaw(a): pane(0,0,r+.06,r*.42,h*.84,'ffb060',.7,.3);[beam((s*r*.26,-.2,r+.2),(s*r*.16,h*1.05,r+.35),.3,.34,TW,BO) for s in pm]
def totem(x,y,z,h,k=1.,seed=0): # beasts one on another
    n=4;q=h/n
    with at((x,y,z)):
        col((0,h/2,0),(1.7*k,h,1.7*k));sculpt([(0,-5,0,.8*k),(0,h,0,.7*k)],TW,BO,N(9,5))
        for i in range(n):
            y0=i*q;cc=(TD,'3f6a70','b98a3e','6c4a34')[(i+seed)%4];slab(0,y0+q*.12,0,1.75*k,q*.72,1.6*k,TW,BO);far or (slab(0,y0+q*.30,.95*k,1.0*k,q*.22,.7*k,cc,BO),[slab(s*.5*k,y0+q*.58,.84*k,.36*k,q*.13,.12,pale,BO) for s in pm],[slab(s*.5*k,y0+q*.6,.92*k,.15*k,q*.08,.1,dark,BO) for s in pm],slab(0,y0+q*.74,.1,1.9*k,q*.1,1.8*k,cc,BO))
        for s in pm: beam((0,h*.86,0),(s*3.1*k,h*1.0,0),.5*k,.7*k,TD,BO);far or [beam((s*(1.+j*.7)*k,h*(.89+.035*j),0),(s*(1.3+j*.8)*k,h*(.80+.03*j),0),.34*k,.12,pale,BO) for j in range(3)]
def mesa(x,z,r,y1,sd,hues=('8a5a42','a5694a','b87d57','96604a','c49068','a87052','b98660')):
    R=np.random.default_rng(sd);n=N(40,14);m=N(26,8);a=np.arange(n)*tau/n;ph=R.uniform(0,tau,8)
    prof=lambda t: np.interp(t,[0,.16,.28,.46,.62,.78,.9,.97,1],[1.5,1.32,1.10,1.0,.93,.98,1.1,1.15,1.08])
    lob=.10*np.sin(3*a+ph[0])+.075*np.sin(5*a+ph[1])+.05*np.sin(8*a+ph[2])+.035*np.sin(13*a+ph[3]);V=[];C=[];y=-9.
    bed=[];yy=-9.
    while yy<y1: h=R.uniform(.9,3.4)*(1 if not far else 2.6);bed.append((yy,min(yy+h,y1),R.uniform(-.055,.055),R.integers(len(hues))));yy+=h
    for y0,y2,o,k in bed: # every bed a step of its own: a face, and a ledge above it
        for yv,lip in ((y0+.02,-.012),(y2-.28*min(1,(y2-y0)/2),.022)):
            t=max(0,yv)/y1;q=r*(prof(t)*(1.12 if yv<0 else 1)+o+lip+lob*(1.15-.35*t)+(0 if far else .018*np.sin(21*a+ph[4]+yv*.7)+R.uniform(-.014,.014,n)));V.append(np.stack([x+q*np.sin(a),np.full(n,yv)+(0 if far else .25*np.sin(4*a+ph[5]+yv*.2)),z+q*np.cos(a)],1));C.append(hexc(hues[k])*(R.uniform(.86,1.1)))
    T=[];D=[]
    for j in range(len(V)-1):
        for i in range(n): k=(i+1)%n;p,q,u,v=V[j][i],V[j][k],V[j+1][k],V[j+1][i];T+=[[p,q,u],[p,u,v]];s_=C[j]*(1+.10*np.sin(a[i]*7+j));e=C[j+1]*(1+.10*np.sin(a[i]*7+j));D+=[[s_,s_,e],[s_,e,e]]
    c=V[-1].mean(0);T+=[[V[-1][i],V[-1][(i+1)%n],c] for i in range(n)];D+=[[hexc('7f8a4a')]*3]*n;b.tri(T,None,None,BR,A(D))
def steppe_mark():
    def rockp(x,z,r,y1,sd): mesa(x,z,r,y1,sd);col((x,y1/2,z),(r*1.6,y1,r*1.6))
    rockp(0,0,17,34,3);rockp(27,-13,8.4,25,5);rockp(-25,-10,7.4,19,8)
    if not far: chips(0,0,30,30,50,4.2,TR,solid=True);[b.rock((rng.uniform(-14,14),34,rng.uniform(-14,14)),(3,1,3),MO,'7f8a4a',1) for _ in range(16)]
    sculpt([(0,33.6,0,18.5),(0,34.6,0,18.5)],TW,BO,N(20,10));col((0,34,0),(31,1.4,31))
    if not far:
        for i in range(30): a=tau*i/30;slab(18*sin(a),34.6,18*cos(a),.26,1.5,.26,TW,BO);b2=tau*(i+1)/30;beam((18*sin(a),35.8,18*cos(a)),(18*sin(b2),35.8,18*cos(b2)),.18,.18,TW,BO)
        for i in range(10): a=tau*i/10;beam((18*sin(a),33.6,18*cos(a)),(14.6*sin(a),27,14.6*cos(a)),.6,.7,TW,BO)
    tent(0,34.6,0,10,7.5,19,TH,14,doors=(0,120,240));tent(0,55.,0,4.1,2.4,8.5,'a8674a',10,doors=())
    for s in pm:
        pipe([(s*9.4,40,9.4,1.),(s*14.5,45,10.5,.95),(s*16.,54,8.5,.75),(s*12.,62,5.5,.5),(s*6.5,65.5,3.,.1)],'dccfb2',BR,N(9,5));totem(s*6.2,34.6,13.4,10.5,.95,0 if s>0 else 2);totem(s*11,0,27,19,1.6,1 if s>0 else 3);banner(s*15.2,33,10.5,3.2,15,TD,trim=bone);brazier(s*6.5,0,31,1.2)
    b.mark('beacon',(0,44,13));b.mark('fire',(0,38,12))
    tent(27,25.4,-13,5.2,4.2,8.6,'b99a72',10);sculpt([(27,24.8,-13,9.6),(27,25.5,-13,9.6)],TW,BO,N(14,8));tent(-25,19.4,-10,4.6,3.8,7.5,'a8674a',10);sculpt([(-25,18.8,-10,8.6),(-25,19.5,-10,8.6)],TW,BO,N(14,8))
    for p,q in (((16.5,34.4,-7.5),(20.5,25.8,-9.6)),((-16.5,34.4,-6),(-19.4,19.9,-8))): # hanging bridges
        last=None
        for i in range(13): f=i/12;v=A(p)*(1-f)+A(q)*f-A([0,1.6*4*f*(1-f),0]);last is None or beam(last,v,2.4,.26,TW,BO,True);last=v
    # the stair that goes round the rock
    n=N(96,24)
    for i in range(n):
        f=i/n;a=.5+f*tau*1.02;y=.4+f*33.6;R=np.interp(y/34,[0,.12,.3,.5,.7,.86,.95,1],[1.36,1.14,1.02,.94,.97,1.1,1.17,1.14])*17+1.5
        with at((R*sin(a),y,R*cos(a)),(0,deg(a),0)): box((0,0,0),(tau*R/n*1.15,.36,3.6),vary(TW,.85,1.15),BO);not far and i%4==0 and beam((0,0,1.6),(0,1.5,1.7),.2,.2,TW,BO);not far and i%8==0 and beam((0,-.2,.9),(0,-4.5,-2.2),.45,.45,TW,BO)
        far or i%2 or b.colbox((R*sin(a),y-.4,R*cos(a)),(3.9,1.1,3.9))
    for a,y,R in ((200,44,17),(160,40,17)): # mills that are always turning
        with yaw(a):
            sculpt([(0,30,R,1.5),(0,y,R,.9)],TW,BO,N(8,5));b.mark('hub',(0,y,R+1.2))
def steppe_wall():
    slab(0,-9,0,14.4,13.,3.8,TR,BR,t=.84);col((0,.5,0),(14.4,19,3.2))
    for i in range(N(7,3)): x=-7.2+14.4*(i+.5)/N(7,3);pipe([(x,2,1.,.62),(x+.1,6.5,1.5,.5),(x,9.6,2.5,.28),(x,11.4,3.7,.05)],'d6c8aa',BR,N(7,4))
    for y in (4.9,8.): beam((-7.2,y,.6),(7.2,y,.6),.4,.5,TW,BO)
    n=N(5,2)
    for i in range(n): x=-7.2+14.4*(i+.5)/n;slab(x,3.6,.2,14.4/n*.96,5.4,.24,vary('b99a72',.85,1.05) if not far else 'b99a72',F);far or beam((x-14.4/n/2,1.5,.3),(x-14.4/n/2,10.2,.3),.34,.34,TW,BO)
    if not far:
        for _ in range(10):
            with at((rng.uniform(-7,7),rng.uniform(-.5,3.),1.9),(rng.uniform(-25,25),rng.uniform(0,90),rng.uniform(-25,25))): box((0,0,0),(2.,1.3,1.1),vary(TR,.7,1.1),BR)
def steppe_tower():
    mesa(0,0,4.3,11.2,5);col((0,1,0),(7.6,20,7.6));sculpt([(0,11,0,5.8),(0,11.6,0,5.8)],TW,BO,N(14,8));tent(0,11.6,0,3.3,3.4,6.4,TH,10,doors=(0,));b.mark('hub',(0,20.6,1.6));b.mark('fire',(0,13.5,4.6))
    for s in pm: banner(s*3.7,11,4.3,1.3,6,TD,trim=bone)
def steppe_gate():
    for s in pm:
        mesa(s*9,0,3.5,11.6,6+s);col((s*9,1,0),(6.4,21,6.4))
        pipe([(s*7.6,8,.5,1.35),(s*10.6,13,.4,1.25),(s*10.2,19,.2,.95),(s*6.2,23.6,0,.62),(s*1.2,25,0,.12)],'dccfb2',BR,N(10,6));totem(s*5.3,0,3.6,11.5,1.,0 if s>0 else 2);brazier(s*6.4,0,6.6,.95);banner(s*9,10.8,4.1,2.2,7.5,TD,trim=bone)
    beam((-8.4,12.2,0),(8.4,12.2,0),1.1,1.2,TW,BO,True);beam((-7.4,10.2,0),(7.4,10.2,0),.6,.7,TW,BO);[slab(x,10.2,0,.34,2.2,.34,TW,BO) for x in (-5,-2.5,0,2.5,5)];banner(0,11.6,.55,3.4,3.6,TD,trim=bone)
    sculpt([(0,13,.8,.9,.8),(0,14.3,1.1,1.25,1.1),(0,15.6,.8,.9,.8),(0,16,.6,.4,.4)],'e2d8c2',BR,N(10,6));[pipe([(s*.9,14.9,.6,.42),(s*2.9,15.3,.5,.34),(s*4.1,16.8,.6,.2),(s*4.,18.3,.9,.04)],'cdbf9f',BR,N(7,4)) for s in pm];far or [slab(s*.5,14.1,2.,.42,.5,.3,dark,BR) for s in pm]
    for s in pm: b.mark('fire',(s*3.4,8.,1.5))
PARTS={'mark':66,'wall':12,'tower':20,'gate':24};site='breach';walk=[];cameras={}
for w_,way in enumerate(('down','north','sand','lamp','kiln','glow','steppe')):
    for part,hh in PARTS.items():
        nm=f'{way}_{part}'
        if ONLY and way not in ONLY and nm not in ONLY and part not in ONLY: continue
        fn=globals()[nm];b=B(300+w_);far=True;rng=random.Random(w_*9+5)
        with b.far(): fn()
        far=False;b.anchor.clear();rng=random.Random(w_*9+5);fn();b.crisp()
        if way in('down','sand','north'): bleach(b.k) if way=='down' else None;bleach(b.farv) if way=='down' else None
        for g in (b.k,b.detv,b.farv): # damp at the foot, streaks below the ledges, and no two stones quite alike
            for d in g.get('s',[]):
                if d['u2'][0,0,1]>0: continue
                x,y,z=d['p'].transpose(2,0,1);f=(.80+.20*np.clip((y+1)/7,0,1))*(1+.05*np.sin(x*.37+z*.29+y*.11)+.04*np.sin(x*1.3-z*1.1));d['c'][...,:3]*=f[...,None]
        V=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3);print('CITY',nm,count(b.k),'+',count(b.detv) if b.detv else 0,count(b.farv),len(b.col),V.min(0).round(1),V.max(0).round(1),sorted(b.anchor)[:6],flush=True);b.refine({'s':b.farv['s']},14 if part=='mark' else 9);b.save(f'cy_{way}_{part}',hh*.11,12 if part!='mark' else 10,split=6.5 if part=='mark' else 4.5);print('  after',count(b.k),count(b.detv) if b.detv else 0,count(b.farv),flush=True)
