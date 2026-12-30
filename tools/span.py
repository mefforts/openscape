"""The Forsworn Span: a promise at one end. White stone and gold from the castle rock; past the middle something else has had the building of it.
One generator makes every length. m(s) says how far gone the bridge is there, 0 hallowed to 1 fallen, and F(s) where it runs, so all of them meet."""
from kit import *
from common import span,spanframe,SPAN_M
HS='holystone';HB='hellsteel';OB='obsidian';FR='felrock';SI='sinew';GD='gold'
GOLD='ffd890';BONE='9c9484';LITE=(1.,.70,.26);FEL=(.30,1.,.07)
class Line: # straight, along local x
    def pt(s,q,u,v): return np.array([q,v,u],float)
    def fr(s,q): return np.array([0,0,1.]),np.array([0,1.,0]),np.array([1.,0,0])
class Bend: # the true curve, from s0 on, in the world's own axes
    def __init__(s,s0): s.s0=s0;s.o=span(s0)[:3]
    def fr(s,q): f=spanframe(s.s0+q);return f[:,0],f[:,1],f[:,2]
    def pt(s,q,u,v): r,w,_=s.fr(q);return span(s.s0+q)[:3]-s.o+r*u+w*v
def hexa(b,F,s0,s1,u0,u1,v0,v1,layer,tint='ffffff',**k):
    V=[F.pt(s,u,v) for s in(s0,s1) for v in(v0,v1) for u in(u0,u1)];b.poly(V,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],layer,tint,**k)
def tube(b,F,P,R,layer,tint='ffffff',n=6,**k): b.loft([(F.pt(*p),r,r) if np.isscalar(r) else (F.pt(*p),*r) for p,r in zip(P,R)],layer,tint,n,**k)
def mixc(m): t=np.clip((m-.35)/.3,0,1);return np.array(LITE)*(1-t)+np.array(FEL)*t
def shard(b,p,s,layer,tint,seed): b.rock(p,(s*.5,s*1.1,s*.42),layer,tint,1,.3,.95,5)
def chain(b,F,p0,p1,sag,r=.16,n=None):
    p0,p1=np.array(p0,float),np.array(p1,float);n=n or max(4,int(np.linalg.norm(p1-p0)/1.1));last=None
    for i in range(n+1):
        t=i/n;q=p0+(p1-p0)*t;q[2]-=sag*4*t*(1-t);c=F.pt(*q)
        if last is not None:
            d=c-last;L_=np.linalg.norm(d);x,y,z=frame(d);w=(x if i%2 else y)*r*1.25;b.loft([(last-d*.08+w*.0,r*.3,r*.3),(last+d*.18+w,r*.42,r*.42),(last+d*.82+w,r*.42,r*.42),(c+d*.08,r*.3,r*.3),(last+d*.82-w,r*.42,r*.42),(last+d*.18-w,r*.42,r*.42),(last-d*.08,r*.3,r*.3)],HB,'8a8684',4,smooth=False,cap=False)
        last=c
def deck(b,F,L_,m,r):
    n=round(L_/4)
    for i in range(n):
        s0,s1=i*4.,(i+1)*4.;mm=m((s0+s1)/2);bad=mm+(r.random()-.5)*.34*(0<mm<1)
        hexa(b,F,s0,s1,-6.5,6.5,-1.3,-.34,HS if bad<.42 else FR,'e8e0d4' if bad<.42 else '9a968c')
        if bad<.45:
            t=hexc('d2c8b8')*(1-mm*.45);g=(r.random(3)-.5)*.30*min(mm*2.2,1);e=.03+mm*.10
            for j,(a,c) in enumerate(((-7,-3.55),(-3.05,3.05),(3.55,7))):
                if mm>.22 and j!=1 and r.random()<(mm-.15): continue
                hexa(b,F,s0+e,s1-e,a+(j==0)*g[0],c+(j==2)*g[1],-.36,-.05*min(mm*3,1)*r.random(),HS,t)
            for q in(-1,1): hexa(b,F,s0,s1,q*3.3-.25,q*3.3+.25,-.36,.015,GD,GOLD)
            for q in(-1,1): hexa(b,F,s0,s1,q*7.05-.14,q*7.05+.14,-.75,.10,GD,GOLD)
            if i%3==1:
                c=F.pt((s0+s1)/2,0,.0);x,u_,f=F.fr((s0+s1)/2);V=[c+(x*np.cos(a)+f*np.sin(a))*(1.75 if k%2 else 2.5)+u_*.02 for k,a in enumerate(np.arange(16)*np.pi/8)];b.poly(V+[c+u_*.035],[(k,(k+1)%16,16) for k in range(16)],GD,GOLD,orient=False);b.poly(V[::-1]+[c+u_*.035],[(k,(k+1)%16,16) for k in range(16)],GD,GOLD,orient=False)
        else: # slabs of the other country, each at its own cut; the walking line stays level
            cut=[-7-r.random()*2.2,-3.2+r.random()*1.6,2.+r.random()*1.8,7+r.random()*2.2];sk=(r.random(4)-.5)*1.3
            for j in range(3):
                a,c=cut[j]+.06,cut[j+1]-.06;v=-.03-.07*r.random();q0=np.array([F.pt(s0+.06+sk[j]*(j>0),a,v),F.pt(s1-.06+sk[j]*(j>0),a,v),F.pt(s1-.06+sk[j+1]*(j<2),c,v),F.pt(s0+.06+sk[j+1]*(j<2),c,v)]);d=F.fr(s0)[1]*(.42+.35*r.random()*(j!=1));lay=[FR,OB,FR,HB][int(r.integers(4))] if j!=1 else [FR,FR,HB][i%3]
                b.poly(np.vstack([q0-d,q0]),[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],lay,{FR:'a8a294',OB:'ffffff',HB:'a8a4a4'}[lay])
            if r.random()<.5:
                q=r.choice([-1,1]);c=F.pt(s0+r.random()*4,q*(7.6+r.random()*1.4),-.9-r.random());shard(b,c,1.3+r.random()*1.6,OB if r.random()<.6 else FR,'d0c8d8',i)
def under(b,F,L_,m,r):
    n=round(L_/8)
    for i in range(n):
        s0,s1=i*8.,(i+1)*8.;mm=m((s0+s1)/2)
        if mm<.5:
            for q in(-1,1): hexa(b,F,s0,s1,q*5-.55,q*5+.55,-2.7,-1.2,HS,'e0d8cc');hexa(b,F,s0,s1,q*5-.65,q*5+.65,-2.95,-2.62,GD,GOLD)
            hexa(b,F,s0+3.6,s0+4.4,-6.6,6.6,-2.1,-1.2,HS,'e8e0d4')
            for q in(-1,1): # curved brackets carry the walk out past the beams
                tube(b,F,[(s0+4,q*5.3,-3.2),(s0+4,q*6.3,-2.5),(s0+4,q*6.95,-1.1)],[.30,.26,.34],HS,'ece4d8',5)
        if mm>.42: # a spine, and nobody asked whose
            for k in range(2):
                s=s0+2+k*4.;w=.8+.35*r.random();z=1.+.18*np.sin(s*.4);tube(b,F,[(s-1.75,0,-3.),(s-1.2,0,-3.),(s,0,-3.05),(s+1.2,0,-3.),(s+1.75,0,-3.)],[(1.3*z,1.2*z),(2.1*z,1.8*z),(1.65*z,1.5*z),(2.1*z,1.8*z),(1.3*z,1.2*z)],'plaster',BONE if mm>.6 else 'b4aa98',9)
                tube(b,F,[(s,0,-4.),(s+.5,0,-5.6),(s+1.3,0,-7.2-w)],[(.75,.45),(.5,.28),.04],'plaster','8e8676',6)
                for q in(-1,1): tube(b,F,[(s,q*1.5,-2.8),(s+.2,q*3.6,-2.3),(s+.3,q*(5.9+w),-1.5)],[(.6,.42),(.42,.32),(.5,.22)],'plaster','948c7c',6)
    if m(L_/2)>.3 or m(L_)>.3:
        for k in range(3):
            P=[];R=[]
            for s in np.linspace(0,L_,max(8,int(L_/5))):
                mm=m(s);a=np.pi*1.5+.9*np.sin(s*.05+k*2.1);P.append((s,np.cos(a)*(3.2+k*.5),-2.6+np.sin(a)*(1.7+.3*k)));R.append(max(.05,min(1,(mm-.25)*2.4))*(.55+.2*np.sin(s*.31+k)))
            tube(b,F,P,R,SI,'c8a8a8',7)
def rails(b,F,L_,m,r):
    n=round(L_/4)
    for q in(-1,1):
        for i in range(n):
            s=i*4.+2;mm=m(s)
            if mm<.52 and r.random()>max(0,mm-.12)*1.9:
                t=hexc('dcd2c2')*(1-mm*.4);lean=mm*(r.random()-.5)*.5
                for e in(-1.95,0.): hexa(b,F,s+e-.18,s+e+.18,q*6.55-.20+lean*0,q*6.55+.20,-.1,.98,HS,t)
                hexa(b,F,s-2,s+2,q*6.55-.27,q*6.55+.27,.96,1.16,HS,t);hexa(b,F,s-2,s+2,q*6.55-.29,q*6.55+.29,1.03,1.09,GD,GOLD);hexa(b,F,s-2,s+2,q*6.55-.24,q*6.55+.24,-.05,.14,HS,t)
                for e in(-1.0,1.0): tube(b,F,[(s+e-.55,q*6.55,.16),(s+e-.40,q*6.55,.62),(s+e,q*6.55,.92),(s+e+.40,q*6.55,.62),(s+e+.55,q*6.55,.16)],[.07,.07,.07,.07,.07],GD,GOLD,4,smooth=False)
                b.colseg.append((s-2,s+2,q))
            if mm>.40 and r.random()<(mm-.3)*2:
                h=3.2+2.2*r.random();e=(r.random()-.5)*1.2;w=.9+r.random()*.5;tube(b,F,[(s+e,q*6.6,-1.4),(s+e,q*8.1,-.3),(s+e+.1,q*(8.1+w),h*.42),(s+e+.3,q*(7.9+w*.6),h*.78),(s+e+.6,q*(7.0+w*.2),h)],[(.72,.62),(.66,.56),(.44,.38),(.24,.20),.02],HB if r.random()<.55 else OB,'a09a9a' if r.random()<.5 else 'c8c0d0',6,smooth=False)
                if i<n-1 and i%2==0 and mm>.55: chain(b,F,(s+e,q*8.7,h*.36),(min(s+4,L_-.1),q*8.7,1.6),.5,.17)
def halo(b,F,s,m,r,lite=False):
    """what stands over the road every 48 m: the king's ring, broken at the top; ribs, further on"""
    mm=m(s);n=14 if lite else 30;R=12.6;cy=3.6
    if mm<.62:
        br=np.clip((mm-.12)*2.2,0,1);A=np.linspace(np.radians(108),np.radians(432),n+1);off=0.
        for i in range(n):
            if br>0 and r.random()<br*.42: continue
            w=(r.random(3)-.5)*br*2.0;a0,a1=A[i],A[i+1];pr=[(-.55,-.42),(.55,-.42),(.55,.42),(-.55,.42)]
            for (rr,h,lay,t) in ((.55,.62,HS,'d8cebe'),(.18,.78,GD,GOLD)):
                V=[F.pt(s+ss*h+w[0],np.cos(a)*(R+dr)+w[1],cy+np.sin(a)*(R+dr)+w[2]) for a in(a0,a1) for dr,ss in((-rr,-1),(-rr,1),(rr,1),(rr,-1))];b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],lay,t)
            if br<.5 and not lite:
                V=[F.pt(s+q*.22,np.cos(a)*(R-.60),cy+np.sin(a)*(R-.60)) for a in(a0,a1) for q in(-1,1)];b.poly(V,[(0,1,3,2)],'paint',LITE,'e',.9,uv=[(0,i*.5),(.3,i*.5),(0,i*.5+.5),(.3,i*.5+.5)])
        if br<.8 and not lite:
            for k,a in enumerate(np.radians([150,125,55,30,0,180])): # rays
                l=[2.0,3.2,3.2,2.0,1.4,1.4][k];tube(b,F,[(s,np.cos(a)*(R+.4),cy+np.sin(a)*(R+.4)),(s,np.cos(a)*(R+l*.5),cy+np.sin(a)*(R+l*.5)),(s,np.cos(a)*(R+l),cy+np.sin(a)*(R+l))],[(.34,.22),(.24,.16),.02],GD,GOLD,4,smooth=False)
            c=F.pt(s,0,cy+R+.4);b.loft([(c-F.fr(s)[1]*1.5,.02,.02),(c,.62,.62),(c+F.fr(s)[1]*1.9,.02,.02)],'paint','ffe6a8' if mm<.35 else 'd8ff90',4,smooth=False,emit=2.2);b.mark('holy' if mm<.35 else 'fel',tuple(c-F.fr(s)[1]*4))
        if not lite:
            for q in(-1,1): # feet: the ring is gripped by the beams
                hexa(b,F,s-1.1,s+1.1,q*9.4-3.0,q*9.4+1.9,-1.9,-.9,HS,'e8e0d4');hexa(b,F,s-.9,s+.9,q*11.6-.9,q*11.6+.9,-2.4,.6,HS,'f0e8dc');hexa(b,F,s-1.,s+1.,q*11.6-1.,q*11.6+1.,-.2,.1,GD,GOLD)
    if mm>.38:
        g=np.clip((mm-.3)*2.,0,1);h=15.5+3*r.random()
        for q in(-1,1):
            w=r.random()*.8;P=[(s,q*1.2,-3.2),(s-.3,q*6.5,-4.),(s-.4,q*(11.2+w),-1.),(s-.2,q*(13.2+w),4.6),(s+.3,q*(12.2+w),h*.62*g+1),(s+1.2,q*8.6,h*.88*g+1.4),(s+2.4,q*3.9,h*g+1.2)];R_=[(1.2,1.0),(1.25,1.0),(1.2,.95),(1.02,.84),(.80,.66),(.48,.40),.04]
            C=catm(P,3 if lite else 5);rr=catm([(x,x) if np.isscalar(x) else x for x in R_],3 if lite else 5);tube(b,F,C,[tuple(np.maximum(x,.03)) for x in rr],'plaster' if mm<.75 or r.random()<.5 else OB,BONE if mm<.9 else 'b0a080',5 if lite else 8)
            if lite: continue
            for k in range(3,len(C)-4,4): # thorns down the back
                p=np.array(C[k]);o=np.array([0,q*(1 if p[2]<9 else .5),.4 if p[2]<9 else 1.]);tube(b,F,[p+o*.4,p+o*1.3+[.2,0,.3],p+o*2.3+[.6,0,1.0]],[.42*(1-k/len(C)*.5),.24,.02],HB,'a09a9a',5,smooth=False)
            I=[np.array(c)-[0,q*.9,.1] for c in C[len(C)//3:-3]];tube(b,F,I,[.16]*len(I),'paint',FEL,5,kind='e',emit=1.5,cap=False)
            for k in(2,4): c=C[int(len(C)*k/7)];hexs=[(c[0]-.9,c[1],c[2]),(c[0]+.9,c[1],c[2]+.2)];tube(b,F,hexs,[(1.25,1.15)]*2,HB,'8c8686',7,smooth=False)
        if not lite and mm>.6:
            chain(b,F,(s+.6,-10.8,h*.72),(s+.6,10.8,h*.72),4.4,.26);c=F.pt(s+.6,0,h*.72-5.4);b.rock(c,(.75,1.15,.75),OB,'e0d8f0',1,.2,.9,6);b.rock(c,(.95,.40,.95),'paint','9cff3a',1,.1,.9,4,emit=1.6);b.mark('fel',tuple(c-np.array([0,2.2,0])))
def catm(P,k): # through the points, k steps between
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.arange(k)/k: a,b_,c,d=Q[i-1:i+3];o.append(.5*(2*b_+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3))
    return [tuple(x) for x in o]+[tuple(P[-1])]
def light(b,F,L_,m):
    n=round(L_/4)
    for q in(-1,1):
        for i in range(n):
            s0,s1=i*4.,(i+1)*4.;mm=m(s0+2)
            if mm>.62 and (i+q)%3==0: continue
            b.poly([F.pt(s,u,.045) for s in(s0,s1) for u in(q*5.55,q*6.15)],[(0,1,3,2)],'paint',mixc(mm),'e',1.0,uv=[(0,s0*.12),(.4,s0*.12),(0,s1*.12),(.4,s1*.12)])
    S=[s for s in np.linspace(0,L_,int(L_/1.6)+1)]
    for k,(c,a0) in enumerate(((LITE,0.),(FEL,np.pi))): # where the two meet they climb round each other, and neither lets go
        P=[];R=[]
        for s in S:
            mm=m(s);g=np.clip(1-abs(mm-.5)/.42,0,1);g=g*g*(3-2*g)
            if g>.004 or P: a=a0+s*2*np.pi/58.+m.ph*2*np.pi/58.;rr=6.3+5.2*g;P.append((s,np.cos(a)*rr,3.2*g+np.sin(a)*rr*g+.2));R.append(.03+.42*g*(.8+.2*np.sin(s*.7)))
            if P and g<=.004: break
        if len(P)>3: tube(b,F,P,R,'paint',c,7,kind='e',emit=1.7,cap=False);tube(b,F,P,[x*.38 for x in R],'paint',np.clip(np.array(c)*.4+.6,0,1),5,kind='e',emit=2.2,cap=False)
def broken(b,F,L_,m,r): # what came off, and has not fallen
    for i in range(int(L_/2.6)):
        s=r.random()*L_;mm=m(s);g=np.clip(1-abs(mm-.5)/.4,0,1)
        if r.random()>g: continue
        a=r.random()*6.28;R=9.5+r.random()*9;p=F.pt(s,np.cos(a)*R,2+np.sin(a)*R*.8);z=.35+1.5*r.random()**2;pale=r.random()>mm;b.rock(p,(z,z*(.7+.8*r.random()),z*.8),HS if pale else [OB,FR][i%2],'f4ece0' if pale else 'c0b8c8',1,.3,.95,5)
class M:
    def __init__(s,f,ph=0.): s.f=f;s.ph=ph
    def __call__(s,q): return float(np.clip(s.f(q),0,1))
def length(name,F,m,seed,L_=SPAN_M):
    b=B(seed);b.colseg=[];r=np.random.default_rng(seed);deck(b,F,L_,m,r);under(b,F,L_,m,r);rails(b,F,L_,m,r)
    for s in(24.,72.): halo(b,F,s,m,r)
    if m(0)<.4 or m(L_)<.4: # the bow under the road, springing from the piers
        for q in(-1,1):
            n=16;v=lambda s:-3.1-13.5*(abs(s/L_*2-1))**2.1
            for i in range(n):
                s0,s1=i*L_/n,(i+1)*L_/n;mm=m((s0+s1)/2)
                if mm>.5 or r.random()<(mm-.1)*1.2: continue
                V=[F.pt(s,q*5+u,v(s)+w) for s in(s0,s1) for w in(-.85,.25) for u in(-.6,.6)];b.poly(V,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],HS,'e8e0d4');hexa(b,Off(F,v),s0,s1,q*5-.68,q*5+.68,-.98,-.72,GD,GOLD)
                if i%2==0 and v(s0)<-4.: V0=v(s0);hexa(b,F,s0-.28,s0+.28,q*5-.3,q*5+.3,V0,-2.7,HS,'f0e8dc')
    light(b,F,L_,m)
    if 0<m(L_/2)<1: broken(b,F,L_,m,r)
    # collision: a plain road, and rails where rails still stand
    k=b.cur;b.cur={};b.solid=True
    for i in range(round(L_/8)): hexa(b,F,i*8.,i*8.+8.,-7.,7.,-1.2,0.,HS)
    for s0,s1,q in b.colseg: hexa(b,F,s0,s1,q*6.55-.25,q*6.55+.25,0.,1.2,HS)
    b.solid=False;b.cur=k
    with b.far():
        n=round(L_/12)
        for i in range(n):
            s0,s1=i*L_/n,(i+1)*L_/n;mm=m((s0+s1)/2);pale=mm<.46;hexa(b,F,s0,s1,-7.2,7.2,-1.3,0.,HS if pale else FR,'f4ece0' if pale else '8c887e')
            for q in(-1,1):
                hexa(b,F,s0,s1,q*6.55-.25,q*6.55+.25,0,1.1 if pale else .5,HS if pale else OB)
                b.poly([F.pt(s,u,.06) for s in(s0,s1) for u in(q*5.4,q*6.2)],[(0,1,3,2)],'paint',mixc(mm),'e',1.,uv=[(0,s0*.12),(.4,s0*.12),(0,s1*.12),(.4,s1*.12)])
            if pale:
                for q in(-1,1): v=lambda s:-3.1-13.5*(abs(s/L_*2-1))**2.1;V=[F.pt(s,q*5+u,v(s)+w) for s in(s0,s1) for w in(-.95,.3) for u in(-.6,.6)];b.poly(V,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],HS,'e8e0d4');hexa(b,F,s0,s1,q*5-.6,q*5+.6,-2.8,-1.2,HS,'e0d8cc')
            else: tube(b,F,[(s0,0,-3),(s1,0,-3)],[(2.1,1.9)]*2,'plaster',BONE,6)
        for s in(24.,72.): halo(b,F,s,m,np.random.default_rng(seed),True)
        light(b,F,L_,m)
    b.save(name,4,14,split=7.)
class Off: # the same line, dropped by v(s)
    def __init__(s,F,v): s.F=F;s.v=v
    def pt(s,q,u,w): return s.F.pt(q,u,w+s.v(q))
    def fr(s,q): return s.F.fr(q)
S0=976. # hallowed lengths up to here, then four that are neither, then the rest
@family('span_h_{:d}',2)
def hallowed(i): length(f'span_h_{i}',Line(),M(lambda s:0.),40+i)
@family('span_m_{:d}',4)
def turning(i): length(f'span_m_{i}',Bend(S0+i*SPAN_M),M(lambda s:(s+i*SPAN_M)/(4*SPAN_M),i*SPAN_M),60+i)
@family('span_f_{:d}',3)
def fallen(i): length(f'span_f_{i}',Line(),M(lambda s:1.),80+i)
def piers():
    b=B(5);H=150.
    with b.collide():
        for q in(-1,1):
            for y0,y1,w0,w1 in((-H,-96,4.6,3.6),(-96,-50,3.5,2.8),(-50,-16.5,2.7,2.2)): b.loft([((0,y0,q*(5+(w0-2.2)*.6)),w0,w0*.72),((0,y1,q*(5+(w1-2.2)*.6)),w1,w1*.72)],HS,'f0e8dc',4,smooth=False,phase=.785);b.loft([((0,y1-.9,q*(5+(w1-2.2)*.6)),w1+.55,w1*.72+.55),((0,y1+.7,q*(5+(w1-2.2)*.6)),w1+.35,w1*.72+.35)],GD,GOLD,4,smooth=False,phase=.785)
    for q in(-1,1): b.loft([((0,-17,q*5),2.3,1.6),((0,-9,q*5),2.7,1.7),((0,-2.6,q*5.4),4.6,2.1)],HS,'f4ece0',4,smooth=False,phase=.785)
    for y in(-30,-62,-100): # pointed ties between the legs
        for q in(-1,1): b.loft([((0,y-7,q*5.2),.9,.8),((0,y-1.5,q*3.6),.9,.8),((0,y+2.2,0),.9,.8)],HS,'ece4d8',4,smooth=False,phase=.785)
        b.loft([((0,y+1,0),.02,.02),((0,y+3.4,0),.8,.8),((0,y+6.6,0),.02,.02)],'paint','ffe0a0',4,smooth=False,emit=1.6)
    with b.far():
        for q in(-1,1): b.loft([((0,-H,q*6.4),4.6,3.3),((0,-50,q*5.4),2.8,2.),((0,-14,q*5),2.3,1.6),((0,-2.6,q*5.4),4.4,2.1)],HS,'f0e8dc',4,smooth=False,phase=.785)
        for y in(-30,-62,-100): b.box((0,y,0),(1.6,1.6,9),HS,'ece4d8')
    b.save('span_pier',6,14,split=9.)
def claw():
    """something under the sea is holding the far end up"""
    b=B(6);F=Line();r=np.random.default_rng(3)
    for q in(-1,1):
        for k,(dx,sc) in enumerate(((-7,.92),(6,1.))):
            C=catm([(dx*2.4,q*46*sc,-128),(dx*2.0,q*40*sc,-86),(dx*1.5,q*27*sc,-48),(dx*1.1,q*14.5,-20),(dx,q*11.2,-5),(dx,q*10.2,2.2),(dx*.8,q*7.6,6.8*sc)],5);R=[(5.4,4.6),(4.6,3.9),(3.6,3.0),(2.5,2.1),(1.7,1.4),(1.0,.85),(.05,.05)];rr=catm(R,5)
            with b.collide(): tube(b,F,C,[tuple(np.maximum(x,.04)) for x in rr],OB,'d8d0dc',10)
            for i in range(3,len(C)-6,3):
                p=np.array(C[i]);z=rr[i][0];o=np.array([.2*np.sign(dx),q*.8,.55]);tube(b,F,[p+o*z*.6,p+o*z*1.7+[0,0,z*.4],p+o*z*2.3+[0,0,z*1.4]],[z*.42,z*.24,.03],HB,'a09a9a',5,smooth=False)
                if i%6==3: tube(b,F,[p-np.array([z*.9,0,0]),p+np.array([z*.9,0,0])],[(z*1.16,z*1.10)]*2,HB,'8c8686',9,smooth=False)
            I=[np.array(c)-[0,q*(w[0]+.12),0] for c,w in list(zip(C,rr))[2:-3]];tube(b,F,I,[.34]*len(I),'paint',FEL,5,kind='e',emit=1.5,cap=False)
    with b.far():
        for q in(-1,1):
            for dx in(-7,6): tube(b,F,[(dx*2.4,q*46,-128),(dx*1.8,q*34,-66),(dx*1.1,q*14.5,-20),(dx,q*10.2,2.2),(dx*.8,q*7.6,6.8)],[5.2,4.2,2.4,.95,.04],OB,'d8d0dc',5)
    b.save('span_claw',5,14,split=10.)
def gate_h():
    b=B(8);r=np.random.default_rng(1)
    with b.collide():
        b.box((0,-1.2,0),(13,2.4,21),HS,'ece4d8',.1)
        V=[(x,y,z) for x,t in((-6.4,0.),(-20.6,.58)) for y in(t-2.6,t) for z in(-7.2,7.2)];b.poly(V,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],HS,'ece4d8',orient=True) # the sill that reaches out to the first length
        for q in(-1,1): b.box((-13.4,.85,q*6.75),(14.2,1.3,.7),HS,'f0e8dc',.08);b.box((-13.4,1.6,q*6.75),(14.4,.22,.9),GD,GOLD,.04)
        for q in(-1,1):
            b.box((0,1.,q*8.4),(5.2,2.,4.4),HS,'f4ece0',.12);b.box((0,9,q*8.4),(3.6,14.5,3.2),HS,'d8cebe',.10,taper=.86);b.box((0,2.1,q*8.4),(4.6,.4,3.9),GD,GOLD,.06);b.box((0,16.4,q*8.4),(4.2,.9,3.7),GD,GOLD,.1);b.loft([((0,16.8,q*8.4),2.4,2.1),((0,21,q*8.4),1.1,1.0),((0,29,q*8.4),.05,.05)],HS,'f8f0e4',4,smooth=False,phase=.785)
    for q in(-1,1):
        for sx in(-1,1): b.box((sx*1.78,9,q*8.4),(.12,10.5,.9),GD,GOLD,.04);b.box((sx*1.9,9.2,q*8.4),(.05,8.8,.34),'paint',LITE,kind='e',emit=1.2)
        for k in range(6): # a wing of blades on each pier
            a=np.radians(20+k*13);l=9.5-k*.8;p=np.array([0,13.5-k*1.15,q*10.]);d=np.array([0,np.sin(a),q*np.cos(a)]);b.loft([(p,.42,.30),(p+d*l*.55,.62,.16),(p+d*l,.03,.03)],HS if k%2==0 else GD,'ffffff' if k%2==0 else GOLD,4,smooth=False)
        b.loft([((0,14.5,q*6.9),.8,.7),((0,18.4,q*5.6),.8,.7),((0,21.6,q*2.6),.75,.65),((0,22.4,q*1.4),.6,.5)],HS,'ffffff',4,smooth=False,phase=.785)
    for i in range(40):
        a0,a1=np.radians(110+i*8),np.radians(110+(i+1)*8);V=[(x,22.5+np.sin(a)*(5.2+d),np.cos(a)*(5.2+d)) for a in(a0,a1) for d,x in((-.3,-.35),(-.3,.35),(.3,.35),(.3,-.35))]
        if a1<np.radians(431): b.poly(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],GD,GOLD)
    b.loft([((0,19.6,0),.03,.03),((0,22.6,0),1.05,1.05),((0,26.4,0),.03,.03)],'paint','fff0c8',4,smooth=False,emit=2.4);b.mark('beacon',(0,22.6,0));b.mark('holy',(0,8,0))
    b.save('span_gate',4,16,split=5.)
if __name__=='__main__': run([piers,claw,gate_h])
