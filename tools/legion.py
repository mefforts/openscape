"""The Vilemarch: what was invited in, and what it built. Black glass and beaten iron, horned at every corner, lit from inside by something that is not fire."""
from kit import *
HB='hellsteel';OB='obsidian';FR='felrock';SI='sinew';GD='gold';PT='paint';BNL='plaster'
IRON='8e8a8c';DARK='c8c0d4';BRZ='9a7444';BONE='a49c8c';RED='6a1a1c';FEL=(.30,1.,.07);GLOW='8cff34'
def catm(P,k):
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        for t in np.arange(k)/k: a,b_,c,d=Q[i-1:i+3];o.append(.5*(2*b_+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3))
    return [tuple(x) for x in o]+[tuple(P[-1])]
def tube(b,P,R,layer,tint='ffffff',n=6,k=0,**q): # a bent, tapering thing through points
    if k: R=[tuple(np.maximum(x,.02)) for x in catm([(x,x) if np.isscalar(x) else x for x in R],k)];P=catm(P,k)
    b.loft([(p,r,r) if np.isscalar(r) else (p,*r) for p,r in zip(P,R)],layer,tint,n,**q)
def horn(b,p,d,l,r,bend=(0,1,0),layer=OB,tint=DARK,n=6): # out along d, then turning towards bend
    p,d,w=np.array(p,float),norm(np.array(d,float)),np.array(bend,float);tube(b,[p-d*r*.5,p+d*l*.35,p+d*l*.62+w*l*.20,p+d*l*.72+w*l*.62],[r,r*.86,r*.52,.02],layer,tint,n,3 if n>4 else 1,smooth=n>5)
def flow(b,P,r,tint=FEL,e=1.6,n=5): b.loft([(p,r,r) for p in P],PT,tint,n,kind='e',emit=e,cap=False)
def slit(b,p,w,h,yaw=0,e=1.6): # a window with that light behind it
    with b.at(p,(0,yaw,0)): b.box((0,0,0),(w,h,.12),PT,GLOW,.03,emit=e);[b.box((q*(w/2+.12),0,.05),(.22,h+.5,.34),HB,IRON,.04) for q in(-1,1)];b.poly([(-w/2-.25,h/2,.2),(w/2+.25,h/2,.2),(0,h/2+w*.9,.2),(-w/2-.25,h/2,-.15),(w/2+.25,h/2,-.15),(0,h/2+w*.9,-.15)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],HB,IRON)
def ring8(b,r0,r1,y0,y1,layer,tint,n=8,c=(0,0),ph=0.,**k): b.loft([((c[0],y0,c[1]),r0,r0),((c[0],y1,c[1]),r1,r1)],layer,tint,n,smooth=False,phase=np.pi/n+ph,**k)
def brazier(b,p,s=1.):
    with b.at(p,(0,0,0),s):
        for a in np.arange(3)*2.0944: horn(b,(np.cos(a)*.35,.15,np.sin(a)*.35),(np.cos(a),.25,np.sin(a)),1.9,.16,(-np.cos(a)*.45,1.35,-np.sin(a)*.45),HB,IRON)
        ring8(b,.38,.95,1.0,1.55,HB,IRON);ring8(b,1.02,1.02,1.52,1.68,GD,BRZ);b.rock((0,1.6,0),(.7,.2,.7),PT,GLOW,1,.2,.9,4,emit=1.6)
    q=np.array(p,float);b.flame(tuple(q+[0,1.5*s,0]),1.15*s,2.4*s);b.mark('fel',tuple(q+[0,2.6*s,0]))
def spire(b,c,h,r,seed,lite=False,lit=True):
    """a watchtower: three drums, each smaller, each with its collar of thorns, and claws at the top round a light"""
    x,z=c;q=np.random.default_rng(seed);y=0.;n=4 if lite else 6;H=[.40,.33,.27];R=[1.,.74,.54]
    for i in range(3):
        y1=y+h*H[i]*.86;ring8(b,r*R[i]*1.12,r*R[i]*.90,y,y1,OB if i!=1 else HB,DARK if i!=1 else IRON,6,c)
        if not lite:
            ring8(b,r*R[i]*1.22,r*R[i]*1.16,y,y+h*.022,HB,IRON,6,c);ring8(b,r*R[i]*1.08,r*R[i]*1.18,y1-h*.02,y1+h*.008,GD,BRZ,6,c)
            for k in range(6):
                a=k*np.pi/3;d=(np.cos(a),.12,np.sin(a));rr=r*R[i]*1.02;horn(b,(x+d[0]*rr,y1-.3,z+d[2]*rr),d,r*(.95-.2*i),r*.17*(1-.15*i),(0,1.25,0),HB if k%2 else OB,IRON if k%2 else DARK)
                if lit and (k+i)%2==0: w=r*.17;slit(b,(x+np.cos(a+.5236)*r*R[i]*.905,y+h*H[i]*.45,z+np.sin(a+.5236)*r*R[i]*.905),w,h*.09,90-np.degrees(a+.5236))
        elif i<2: ring8(b,r*R[i]*1.35,r*R[i]*1.0,y1-h*.03,y1+h*.05,HB,IRON,5,c)
        y=y1
    for k in range(4):
        a=k*np.pi/2+.4;d=np.array([np.cos(a),0,np.sin(a)]);o=np.array([x,y,z]);rr=r*.44;tube(b,[o+d*rr,o+d*rr*1.9+[0,h*.06,0],o+d*rr*1.75+[0,h*.15,0],o+d*rr*.55+[0,h*(.25+.02*k),0]],[r*.17,r*.16,r*.11,.02],OB,DARK,4 if lite else 7,0 if lite else 3)
    b.loft([((x,y+h*.03,z),.02,.02),((x,y+h*.10,z),r*.24,r*.24),((x,y+h*.19,z),.02,.02)],PT,GLOW,4,smooth=False,emit=2.0)
    if not lite: b.mark('fel',(x,y+h*.1,z))
def cage(b,p,s=1.,drop=4.):
    p=np.array(p,float);n=7
    for k in range(n): a=k*2*np.pi/n;d=np.array([np.cos(a),0,np.sin(a)]);tube(b,[p+d*s*.95,p+d*s*1.05+[0,s*1.1,0],p+d*s*.75+[0,s*1.9,0],p+[0,s*2.4,0]],[.07*s]*4,HB,IRON,4,smooth=False)
    ring8(b,s*1.12,s*1.12,p[1]-.12*s,p[1]+.10*s,HB,IRON,8,(p[0],p[2]));tube(b,[p+[0,s*2.3,0],p+[0,s*2.3+drop,0]],[.06*s]*2,HB,'6a6668',4,smooth=False);b.rock(p+[0,.35*s,0],(.45*s,.3*s,.4*s),BNL,BONE,1,.3,.6,4)
def swirl(b,R,z=0.,tint=FEL,e=1.4,n=36,m=7): # a disc of the running-light material, wound tight in the middle
    for j in range(m):
        r0,r1=R*(j/m)**1.0,R*((j+1)/m)**1.0
        for i in range(n):
            a0,a1=i*2*np.pi/n,(i+1)*2*np.pi/n;f=lambda r,a:(np.cos(a)*r,np.sin(a)*r,z+.6*(1-r/R)**2);w=lambda r,a:(a*10/(2*np.pi)+4.*np.log(r/R+.12),r/R*1.7);k=1.4-.75*j/m;P=[f(r0,a0),f(r1,a0),f(r1,a1),f(r0,a1)];U=[w(r0,a0),w(r1,a0),w(r1,a1),w(r0,a1)];b.poly(P,[(0,1,2),(0,2,3)] if j else [(0,1,2)],PT,tint,'e',e*k,orient=False,uv=U)
def shaft(b,p,d,L_,w,lo,hi,e=.2,n=6): # one fel crystal: uneven sides, a waist, a shoulder and a tip cut aslant, dark at the root and lit toward the tip
    r=b.r;p=np.array(p,float);d=norm(np.array(d,float));x=norm(np.cross(d,[.3,.1,1.]));y=np.cross(d,x);a=np.arange(n)/n*2*np.pi+r.uniform(-.2,.2,n);g=r.uniform(.78,1.18,n)
    R=lambda t,k,sl=0.:np.array([p+d*(L_*t+sl*np.cos(q)*w)+(x*np.cos(q)+y*np.sin(q))*w*k*h for q,h in zip(a,g)])
    V=[R(-.10,.74),R(.14,.92),R(.40,1.04),R(.70,.84,.6)];tip=p+d*L_+x*w*r.uniform(-.3,.3);T=[]
    for i in range(3):
        for j in range(n): k=(j+1)%n;q=(V[i][j],V[i][k],V[i+1][k],V[i+1][j]);T+=[(q[0],q[2],q[1]),(q[0],q[3],q[2])]
    for j in range(n): T.append((V[3][j],tip,V[3][(j+1)%n]))
    T=np.array(T);N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);f=((T.mean(1)-(p+d*((T.mean(1)-p)@d)[:,None]))*N).sum(1)<0;T[f]=T[f][:,::-1]
    h=np.clip(((T-p)@d)/L_,0,1)[...,None]**1.3;c=hexc(lo)*(1-h)+hexc(hi)*h;c=np.minimum(c*r.uniform(.82,1.16,(len(T),1,1)),1.);b.tri(T,None,None,'glassdark',c,emit=e)
    # the light runs in the edges, not over the faces
    for j in range(0,n,2): q=(j+int(r.integers(2)))%n;flow(b,[V[m][q]*1. for m in range(4)]+[tip],w*.035,FEL,1.1,4)
@family('vl_crystal_{:d}',3)
def crystals(i):
    b=B(60+i);r=b.r;S=[1.,1.9,.6][i]
    for k in range([7,11,6][i]):
        a=k*2.4;d=S*.52*np.sqrt(k);h=S*(4.4-2.9*k/10)*(.72+.5*r.random());l=.5*min(k,1)*(.6+.06*k);shaft(b,(np.cos(a)*d,-.2*S,np.sin(a)*d),(np.cos(a)*l,1,np.sin(a)*l),h,S*(.60-.035*k),['123c16','16491a','0e3420'][k%3],['7df03c','a4ff54','58d832'][k%3],.34,6+k%2)
    for k in range([14,22,10][i]): a=k*2.4+1;d=S*r.uniform(.9,2.5);shaft(b,(np.cos(a)*d,-.05*S,np.sin(a)*d),(np.cos(a)*r.uniform(.1,.9),1,np.sin(a)*r.uniform(.1,.9)),S*r.uniform(.3,1.0),S*r.uniform(.06,.17),'16491a',['7df03c','58d832'][k%2],.3,5)
    for k in range(9): a=k*.7+r.random()*.4;q=S*r.uniform(1.0,1.9);b.rock((np.cos(a)*q,-.16*S,np.sin(a)*q),(S*r.uniform(.35,.85),S*r.uniform(.2,.5),S*r.uniform(.35,.8)),FR,['a8a494','8a877c','948e86'][k%3],2,.34,.5)
    for k in range(5): a=k*1.26+.5;P=[(np.cos(a+.25*np.sin(q*2+k))*S*q,.04,np.sin(a+.25*np.sin(q*2+k))*S*q) for q in(.6,1.2,1.9,2.6+r.random())];flow(b,P,S*.035,FEL,1.,4)
    b.mark('fel',(0,S*2.4,0));b.save(f'vl_crystal_{i}',2,12)
def rib_(b,P,w,sd):
    """one rib: a blade rather than a pipe, ridged along its outer edge, chipped, with a crack or two"""
    T=np.array(catm([np.array(p,float) for p in P],5));n=len(T);g=np.random.default_rng(int(sd*7+99));cen=np.array([T[:,0].mean(),T[:,1].min()+1,0.]);rings=[];m=9
    for i,p in enumerate(T):
        t=norm(T[min(i+1,n-1)]-T[max(i-1,0)]);u=i/(n-1);o=(p-cen)*[0,1,1];o=norm(o-t*(o@t));s=norm(np.cross(t,o));k=w*(1.28-.55*u)*(1+.09*np.sin(i*1.3+sd)+.05*g.normal());k*=1-.55*max(0,(u-.93)/.07);a=np.arange(m)*2*np.pi/m
        rings.append([p+s*np.cos(q)*k*1.25+o*(np.sin(q)*k*(.62 if np.sin(q)<0 else .50)+(.16*k if abs(np.cos(q))<.3 and np.sin(q)>0 else 0))+g.normal(size=3)*k*.035 for q in a])
    V=np.array(rings);A=np.roll(V,-1,1);L,R_=V[:-1],V[1:];Tt=np.concatenate([np.stack([L,A[:-1],A[1:]],2).reshape(-1,3,3),np.stack([L,A[1:],R_],2).reshape(-1,3,3)])
    d1=np.gradient(V,axis=0);d2=np.roll(V,-1,1)-np.roll(V,1,1);N=norm(np.cross(d1,d2));N*=np.where((N*(V-V.mean(1,keepdims=True))).sum(-1).mean()>0,1,-1);Nn=np.roll(N,-1,1)
    Nt=np.concatenate([np.stack([N[:-1],Nn[:-1],Nn[1:]],2).reshape(-1,3,3),np.stack([N[:-1],Nn[1:],N[1:]],2).reshape(-1,3,3)]);w_=(np.cross(Tt[:,1]-Tt[:,0],Tt[:,2]-Tt[:,0])*Nt.mean(1)).sum(1)<0;Tt[w_]=Tt[w_][:,::-1];Nt[w_]=Nt[w_][:,::-1]
    b.tri(Tt,Nt,None,'lightrock',hexc('b4a88e')*(.9+.2*g.random()))
    for q in(0,n-1): b.poly([tuple(v) for v in V[q]],[tuple(range(m))],'lightrock','8c8068')
def skull(b):
    """carved, not assembled: one surface pulled over brow, cheek and muzzle with the sockets sunk into it, found by feeling inward along rays from the middle of the head"""
    r=b.r;V=lambda *p: np.array(p,float)
    def cap(p,a,c,w): a,c=V(*a),V(*c);h=np.clip(((p-a)@(c-a))/((c-a)@(c-a)),0,1)[...,None];return np.linalg.norm(p-a-(c-a)*h,axis=-1)-w
    def ell(p,c,s): q=(p-V(*c))/V(*s);l=np.linalg.norm(q,axis=-1);return (l-1)*min(s)
    def su(a,c,k): h=np.clip(.5+.5*(c-a)/k,0,1);return c*(1-h)+a*h-k*h*(1-h)
    def f(p):
        p=p.copy();p[...,2]=np.abs(p[...,2]);d=ell(p,(-2.4,5.5,0),(4.4,3.3,3.5));d=su(d,ell(p,(4.6,4.2,0),(5.4,1.75,1.9)),1.3)
        d=su(d,cap(p,(1.3,7.5,.5),(2.3,6.5,3.3),.72),.8);d=su(d,cap(p,(1.6,6.9,0),(8.9,4.9,0),.55),.9);d=su(d,cap(p,(3.3,3.7,2.7),(-3.,4.3,4.0),.62),.7);d=su(d,cap(p,(1.6,2.9,2.1),(9.3,3.0,.9),.55),.6);d=su(d,ell(p,(9.5,3.7,0),(1.3,1.25,1.35)),.8);d=su(d,cap(p,(-6.2,7.,0),(-1.,9.0,0),.35),1.1)
        d=-su(-d,ell(p,(3.1,5.45,3.0),(1.55,1.0,1.75)),.35)
        d=-su(-d,ell(p,(9.7,5.0,.62),(1.25,.62,.36)),.2);d=-su(-d,ell(p,(-.6,5.4,4.3),(1.9,1.5,1.0)),.6);d=-su(-d,ell(p,(5.6,4.9,2.3),(1.7,.6,.7)),.5)
        return d+.07*np.sin(p[...,0]*2.3+np.sin(p[...,1]*3.))*np.sin(p[...,1]*2.7+p[...,2]*1.9)+.03*np.sin(p[...,0]*7.1+p[...,2]*5.)*np.sin(p[...,1]*6.3)
    m,n=104,72;th=np.linspace(0,2*np.pi,m+1);ph=np.linspace(.02,np.pi-.02,n+1);TH,PH=np.meshgrid(th,ph,indexing='ij');D=np.stack([np.cos(PH),np.sin(PH)*np.sin(TH),np.sin(PH)*np.cos(TH)],-1);o=V(1.4,4.6,0);
    R=np.full(TH.shape,11.5)
    for _ in range(70): R=np.maximum(R-np.clip(f(o+D*R[...,None])*.55,-.2,.6),.4)
    P=o+D*R[...,None];G=np.stack([f(P+e)-f(P-e) for e in np.eye(3)*.05],-1);G/=np.linalg.norm(G,axis=-1,keepdims=True)+1e-9;ao=np.clip(.5+(f(P+G*1.1)/1.1)*.5,0,1)*np.clip(.62+f(P+G*.35)/.35*.42,0,1)
    C=(hexc('b3a68a')*(.30+.78*ao[...,None]))*(1+.10*np.sin(P[...,:1]*1.3+P[...,1:2]*.9));C[...,1]*=1+.10*(1-ao)
    T=[];M=[];K=[]
    for a in range(m):
        for c in range(n):
            for q in(((a,c),(a+1,c),(a+1,c+1)),((a,c),(a+1,c+1),(a,c+1))): T.append([P[x] for x in q]);M.append([G[x] for x in q]);K.append([C[x] for x in q])
    T,M,K=map(np.array,(T,M,K));g=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ok=np.linalg.norm(g,axis=1)>1e-6;T,M,K,g=T[ok],M[ok],K[ok],g[ok];s=(g*M.sum(1)).sum(1)<0
    for z in(T,M,K): z[s]=z[s][:,::-1]
    b.tri(T,M,None,'lightrock',K);b.colbox((-2.4,5.2,0),(8.,6.2,7.));b.colbox((5.8,4.2,0),(8.6,3.,3.4))
    for q in(-1,1):
        tube(b,[(-3.4,3.7,q*3.7),(-3.0,1.3,q*3.6),(-.6,.1,q*3.2),(3.6,-.1,q*2.3),(7.4,.3,q*1.25),(9.0,.7,q*.35)],[(.9,.55),(1.35,.6),(1.15,.62),(.85,.6),(.72,.62),(.62,.5)],'lightrock','9c917a',10,4)
        b.rock((2.5,5.5,q*2.1),(.42,.34,.3),PT,GLOW,2,.1,.9,3,emit=2.2)
        # ridged horns: one pair sweeping up, one pair down beside the jaw
        for A,w,N_ in(([(-2.6,7.4,q*2.8),(-4.2,9.0,q*4.9),(-4.0,12.2,q*6.9),(-1.0,15.6,q*7.3),(2.4,17.2,q*6.2)],1.18,26),([(-4.6,5.2,q*3.2),(-6.4,4.2,q*5.1),(-5.4,2.2,q*6.6),(-2.4,1.5,q*6.9)],.74,16)):
            H=np.array(catm(A,8));S_=np.linspace(0,1,len(H));W_=[w*(1-.94*x**1.25)*(1+.09*np.sin(x*N_*6.28)) for x in S_];b.loft([(h,v,v*.86) for h,v in zip(H,W_)],OB,DARK,11)
        for x,l,w in((2.3,1.1,.28),(3.4,1.5,.33),(4.5,1.2,.30),(5.6,1.9,.36),(6.7,1.3,.28),(7.7,1.1,.25),(8.7,2.7,.42)):
            z=2.25-(x-1.6)*.155;l*=r.uniform(.85,1.1)
            if (round(x*10)+q)%47==0: l*=.35 # one broken
            tube(b,[(x,2.9,q*z),(x+.10,2.5-l*.45,q*(z+.14)),(x-.16,2.5-l,q*z)],[w,w*.74,.02],'lightrock','d8ceb4',8,3)
        for x,l,w in((2.9,.8,.24),(4.0,1.0,.27),(5.1,.8,.24),(6.2,1.2,.28),(8.2,1.9,.34)): z=2.45-(x-2.9)*.27;tube(b,[(x,.3,q*z),(x+.1,.6+l*.5,q*(z+.1)),(x-.1,.6+l,q*z)],[w,w*.72,.02],'lightrock','cfc4a8',8,3)
    for k in range(7): a=k*.9+.3;b.rock((1.5+np.cos(a)*7.5,-.35,np.sin(a)*5.2),(r.uniform(.5,1.2),r.uniform(.3,.6),r.uniform(.5,1.1)),FR,'a8a494',2,.34,.5)
    b.mark('fel',(4,6,0))
@family('vl_bones_{:d}',4)
def bones(i):
    b=B(70+i)
    if i==0: # a chest that a house would fit in, lying on its back with the wind in it
        for k in range(15): # the spine, more under the sand than over it
            x=-16+k*2.25;y=.2+.9*np.sin((x+16)/32*np.pi);s_=1.15+.35*np.sin((x+16)/32*np.pi);
            with b.collide(): b.loft([((x-1.0,y,0),s_*.36,s_*.36),((x-.99,y,0),s_*.66,s_*.66),((x-.93,y,0),s_*.92,s_*.92),((x-.70,y,0),s_*1.12,s_*1.12),((x,y,0),s_*.80,s_*.80),((x+.70,y,0),s_*1.10,s_*1.10),((x+.93,y,0),s_*.90,s_*.90),((x+.99,y,0),s_*.66,s_*.66),((x+1.0,y,0),s_*.36,s_*.36)],'lightrock','a89c84',16)
            if k%3: horn(b,(x,y+s_*.6,0),(.35,1,.1*np.sin(k*3.)),1.6,.34,(.4,0,0),'lightrock','a89c84',7)
        for k in range(9):
            x=-13.4+k*3.1;h=np.sin((k+1.7)/11.2*np.pi)
            with b.collide():
                for q in(-1,1):
                    P=[(x,.7,q*.7),(x+.2,.9,q*3.2),(x+.6,3.0*h,q*(5.8*h+.6)),(x+1.2,6.8*h,q*(7.4*h+.4)),(x+2.0,10.6*h,q*(7.0*h)),(x+3.0,13.4*h,q*(5.0*h)),(x+4.0,14.8*h,q*2.6*h)]
                    n_=4 if (k,q) in((2,1),(6,-1)) else 5 if (k,q)==(4,1) else 7 # some of them snapped long ago
                    rib_(b,P[:n_],.40+.07*np.sin(k*2.+q),k*3+q)
        for p,d,l in(((-3,.3,10.6),(1,.06,.35),5.),((7,.25,-10.2),(1,.04,-.5),4.2)): b.loft([(np.array(p)+norm(np.array(d,float))*l*u,r_*.42,r_*.34) for u,r_ in((0,.55),(.08,1.),(.5,.82),(.92,.95),(1.,.5))],'lightrock','a89c84',10) # and lie where they fell
    elif i==1: skull(b) # the head it belonged to
    elif i==2: # one great tusk
        with b.collide(): tube(b,[(0,-3,0),(1.4,6,0),(5,14,.6),(12,20,1.2),(20,21,1.0)],[2.4,2.1,1.6,.9,.04],BNL,BONE,10,5)
        for k in range(4): b.loft([((.4+k*1.1,2.5+k*3.0,0),2.3-k*.2,2.3-k*.2),((.65+k*1.15,3.2+k*3.0,0),2.25-k*.2,2.25-k*.2)],HB,IRON,10,smooth=False)
    else: # what is left of a back
        r=b.r;BN='lightrock';cols=('a89c84','b3a68a','988c74')
        for k in range(11):
            s_=1.18-.055*k;gap=1.5*(k in(8,9,10))+1.2*(k==10);p=(k*2.25-11+gap,.55+1.3*np.sin(k*.33),2.*np.sin(k*.45));tw=[0,0]
            if k in(7,10): tw=[r.uniform(30,70),r.uniform(-30,30),0] # two have rolled over
            with b.at(p,(tw[0],-np.degrees(np.cos(k*.45)*.36)+tw[1],0),s_):
                c=cols[k%3]
                with b.collide(): b.loft([((x,0,0),a,a*.94) for x,a in((-.96,.30),(-.95,.62),(-.91,.90),(-.80,1.08),(-.52,.97),(0,.76),(.52,.97),(.80,1.08),(.91,.90),(.95,.62),(.96,.30))],BN,c,16)
                # the arch over the cord, the blade that rises from it, wings swept back and down, and the little hooks that locked each to the next
                for q in(-1,1):
                    tube(b,[(-.1,.55,q*.72),(-.12,1.25,q*.66),(-.15,1.72,q*.05)],[(.34,.5),(.26,.44),(.3,.4)],BN,c,8,3)
                    l=2.3*r.uniform(.5 if k%4==2 else .9,1.05);tube(b,[(0,.95,q*.6),(-.12,1.15,q*(.6+l*.35)),(-.34,.98,q*(.6+l*.75)),(-.62,.62,q*(.6+l))],[(.30,.52),(.20,.40),(.20,.42),(.10,.20)],BN,c,8,4)
                    tube(b,[(.15,1.3,q*.45),(.75,1.52,q*.52),(1.12,1.42,q*.5)],[.24,.2,.06],BN,c,7,3)
                h=(2.7-.12*k)*(.45 if k in(3,8) else 1);tube(b,[(-.1,1.5,0),(-.28,1.6+h*.45,0),(-.75,1.6+h*.85,0),(-1.05,1.6+h,0)],[(.52,.16),(.44,.12),(.34,.11),(.16,.05)],BN,c,8,4)
        for k in range(5): a=k*2.1;b.loft([(np.array([-7+k*4.,.12,3.4*(-1)**k])+np.array([np.cos(a),.05,np.sin(a)])*u_,w_*.5,w_*.4) for u_,w_ in((0,.45),(.12,.8),(.9,.5),(1.9,.55),(2.05,.2))],BN,cols[k%3],9) # smaller pieces, lying where they fell
    b.save(f'vl_bones_{i}',4,14,split=5.)
@family('vl_thorn_{:d}',3)
def thorns(i): # roots of nothing that ever had leaves
    b=B(80+i);r=b.r;S=[1.,1.7,.6][i]
    for k in range([4,6,5][i]):
        a=k*2*np.pi/6+r.random();d=np.array([np.cos(a),0,np.sin(a)]);h=S*(5+4*r.random());l=S*(4+5*r.random());o=d*S*.8;s_=np.cross(d,[0,1,0])*S*(r.random()-.5)*4;C=catm([o-[0,S,0],o+d*l*.2+[0,h*.75,0]+s_*.4,o+d*l*.62+[0,h,0]+s_,o+d*l+[0,h*.35,0]+s_*.5,o+d*l*1.1-[0,S*.6,0]],5);R=np.linspace(.62,.16,len(C))*S;b.loft([(p,q,q) for p,q in zip(C,R)],SI,['8a5a60','6a4a58','94646a'][k%3],7)
        for j in range(3,len(C)-2,3): u=norm(np.array(C[j])-(o+d*l*.5));horn(b,C[j],u+[0,.2,0],S*1.1,R[j]*.55,(0,.4,0),OB,DARK,4)
    b.save(f'vl_thorn_{i}',3,12)
@family('vl_float_{:d}',3)
def floats(i): # ground that let go
    b=B(90+i);r=b.r;S=[9.,16.,5.][i]
    b.rock((0,-S*.5,0),(S,S*.9,S*.85),FR,'a09c90',3,.25,.22,16);b.rock((S*.2,-S*1.1,0),(S*.45,S*.9,S*.4),FR,'8c887c',2,.3,.4,9);b.prism([(np.cos(a)*S*.8*(1+.12*np.sin(k*2.3)),np.sin(a)*S*.7*(1+.12*np.cos(k*1.7))) for k,a in enumerate(np.arange(11)*.5712)],-S*.36,-S*.24,'ash','b0aca4')
    for k in range(4): a=k*1.7+i;horn(b,(np.cos(a)*S*.5,-S*.25,np.sin(a)*S*.45),(np.cos(a)*.2,1,np.sin(a)*.2),S*.35,S*.06,(0,.4,0))
    for k in range(5): a=k*1.26;flow(b,catm([(np.cos(a)*S*.9,-S*.5,np.sin(a)*S*.76),(np.cos(a+.3)*S*.72,-S*.9,np.sin(a+.3)*S*.6),(np.cos(a+.2)*S*.35,-S*1.4,np.sin(a+.2)*S*.3)],4),S*.018)
    b.mark('fel',(0,-S*1.2,0));b.save(f'vl_float_{i}',4,10,split=6.)
def throne():
    """The Unmade Throne. The keep is a hollow drum: the light goes up through it. Doors front (+z) and back"""
    b=B(11);n=16;Y=14.
    seg=lambda r0,r1,k,m=1.:[(np.cos(a)*r,np.sin(a)*r) for r,a in((r0,k*np.pi/8+np.pi/16),(r1,k*np.pi/8+np.pi/16),(r1,(k+m)*np.pi/8+np.pi/16),(r0,(k+m)*np.pi/8+np.pi/16))]
    with b.collide():
        b.prism([(np.cos(k*np.pi/8+np.pi/16)*41,np.sin(k*np.pi/8+np.pi/16)*41) for k in range(16)],-4,Y-4,OB,DARK);b.prism([(np.cos(k*np.pi/8+np.pi/16)*36,np.sin(k*np.pi/8+np.pi/16)*36) for k in range(16)],Y-4,Y,FR,'9c988c')
        for q in(0,180): stairs(b,(0,0,0),0,.1,.1,.1,1) if 0 else None
        for k in range(16):
            door=k in(3,11)
            for y0,y1,r0,r1,l,t in((Y,Y+18,22,29,OB,DARK),(Y+18,Y+44,21,26.5,HB,'7e7a7c'),(Y+44,Y+60,20,24,OB,DARK)):
                if door and y0==Y: continue
                b.prism(seg(r0,r1,k),y0,y1,l,t)
        for sg in(1,-1):
            with b.at((0,0,sg*72),(0,0 if sg>0 else 180,0)): stairs(b,(0,-1,0),0,20,Y+1,37,34,OB,DARK)
    for k in range(16): # trims, slits, rivers of light up the drum
        a=(k+.5)*np.pi/8+np.pi/16;d=np.array([np.cos(a),0,np.sin(a)]);yaw=90-np.degrees(a)
        for y,r in((Y+17.4,29.6),(Y+43.4,27.),(Y+59.4,24.6)): b.prism([(np.cos(q)*rr,np.sin(q)*rr) for rr,q in((r-1.2,a-.2),(r+.3,a-.2),(r+.3,a+.2),(r-1.2,a+.2))],y,y+1.6,GD if y>Y+40 else HB,BRZ if y>Y+40 else IRON)
        if k%2==0: slit(b,tuple(d*26.15+[0,Y+31,0]),1.7,13,yaw,1.9);slit(b,tuple(d*21.0+[0,Y+31,0]),1.7,13,yaw+180,1.4)
        if k%2 and k not in(3,11): slit(b,tuple(d*28.55+[0,Y+9,0]),1.3,7,yaw,1.7);slit(b,tuple(d*21.7+[0,Y+9,0]),1.3,7,yaw+180,1.4)
    for k in range(8): # fins, sweeping up from the terrace and ending in a horn
        a=k*np.pi/4+np.pi/8+(0);d=np.array([np.cos(a),0,np.sin(a)]);s_=np.array([-d[2],0,d[0]]);pr=[(50,-3),(43,12),(35,32),(29.5,58),(27.5,72),(22,72),(23,40),(27,Y),(38,-3)]
        with b.collide(): b.poly([d*r+[0,y,0]+s_*q*(1.9-.012*y) for q in(-1,1) for r,y in pr],[tuple(range(9)),tuple(range(9,18))]+[(i,(i+1)%9,(i+1)%9+9,i+9) for i in range(9)],OB,DARK,orient=False);b.poly([d*r+[0,y,0]+s_*q*(1.9-.012*y) for q in(1,-1) for r,y in pr],[tuple(range(9)),tuple(range(9,18))]+[(i,(i+1)%9,(i+1)%9+9,i+9) for i in range(9)],OB,DARK,orient=False)
        tube(b,[d*26+[0,70,0],d*33+[0,84,0],d*31+[0,104,0],d*17+[0,126+(k%2)*14,0]],[3.0,2.7,1.8,.05],OB if k%2 else HB,DARK if k%2 else IRON,9,6);horn(b,d*43+[0,13,0],d+[0,.3,0],13,1.5,(0,1.2,0),HB,IRON,8);horn(b,d*34+[0,38,0],d+[0,.4,0],11,1.2,(0,1.2,0),HB,IRON,8)
        flow(b,[d*(r+.5)+[0,y,0] for r,y in((48.6,1),(43,12.5),(35.2,32),(29.8,58),(27.8,71))],.42,e=1.5)
    for k in range(6): a=k*np.pi/3+np.pi/6 if 0 else [.55,1.0,2.15,2.6,3.7,4.15,5.25,5.75][k];spire(b,(np.cos(a)*(58+k%2*6),np.sin(a)*(58+k%2*6)),[52,38,64,44,56,40][k],[5.4,4.6,6.,4.8,5.6,4.6][k],k);b.colbox((np.cos(a)*(58+k%2*6),18,np.sin(a)*(58+k%2*6)),(8,38,8))
    for q in(-1,1): # over each door, a crest
        z=q*29.4
        with b.at((0,Y,z),(0,0 if q>0 else 180,0)):
            b.poly([(-6.2,15,.4),(6.2,15,.4),(0,25,.4),(-6.2,15,-1),(6.2,15,-1),(0,25,-1)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],HB,IRON);b.rock((0,18.6,.9),(1.5,2.,.7),PT,GLOW,1,.1,.95,4,emit=2.4);[horn(b,(s*5.2,15.5,.2),(s,.4,.3),12,1.3,(-s*.2,1.1,0),OB,DARK,8) or brazier(b,(s*9.6,0,5.2),2.) for s in(-1,1)]
    # the seat: pieces that never agreed to be a chair, hung in the light
    with b.indoor():
        with b.collide(): b.prism([(np.cos(k*np.pi/4)*8.4,np.sin(k*np.pi/4)*8.4) for k in range(8)],Y,Y+.8,OB,DARK);b.prism([(np.cos(k*np.pi/4)*6.2,np.sin(k*np.pi/4)*6.2) for k in range(8)],Y+.8,Y+1.6,HB,IRON)
        for p,s in(((0,5.0,.2),(3.0,.7,2.6)),((0,8.6,-1.5),(3.2,4.8,.6)),((-2.1,6.3,.1),(.6,.6,2.5)),((2.2,6.6,.4),(.6,.6,2.4)),((-1.2,12.8,-1.6),(1.1,2.8,.5)),((1.4,12.3,-1.7),(1.0,2.2,.5)),((0,3.4,.4),(2.2,.9,1.9)),((-2.6,3.6,.6),(.7,1.5,.7)),((2.4,3.2,-.5),(.6,1.2,.7))):
            with b.at((p[0],Y+p[1],p[2]),(6*np.sin(p[1]*3),14*np.sin(p[1]*7+p[0]),9*np.sin(p[1]*5))): b.box((0,0,0),s,OB if s[1]>1 else HB,DARK if s[1]>1 else IRON,.12);b.box((0,0,s[2]/2+.02),(s[0]*.5,.08,.04),PT,GLOW,emit=2.)
        for k in range(8): a=k*np.pi/4;brazier(b,(np.cos(a)*16.5,Y,np.sin(a)*16.5),1.4) if k%2 else None
    b.mark('fel',(0,Y+9,6));b.mark('fel',(0,Y+9,-6));b.mark('fel',(0,Y+22,0))
    with b.far():
        ring8(b,43,41,-4,Y,OB,DARK,8);ring8(b,29,24,Y,Y+60,OB,DARK,8)
        for k in range(8):
            a=k*np.pi/4+np.pi/8;d=np.array([np.cos(a),0,np.sin(a)]);tube(b,[d*46-[0,3,0],d*34+[0,32,0],d*26+[0,72,0]],[(2.,4.),(2.,4.),(2.,3.)],OB,DARK,4,smooth=False);tube(b,[d*26+[0,70,0],d*33+[0,84,0],d*31+[0,104,0],d*17+[0,126+(k%2)*14,0]],[3.0,2.7,1.8,.05],OB,DARK,5);flow(b,[d*(r+1.4)+[0,y,0] for r,y in((48.6,1),(35.2,32),(27.8,71))],.7,n=3)
            if k%2==0: b.box(tuple(np.array([np.cos(a+.39),0,np.sin(a+.39)])*27.+[0,Y+31,0]),(2,13,2),PT,GLOW,emit=1.9)
        for k in range(6): a=[.55,1.0,2.15,2.6,3.7,4.15][k];spire(b,(np.cos(a)*(58+k%2*6),np.sin(a)*(58+k%2*6)),[52,38,64,44,56,40][k],[5.4,4.6,6.,4.8,5.6,4.6][k],k,True)
    b.save('vl_throne',7,14,split=8.)
def beam(): # the light that goes up through the throne: a model of its own, because of its height
    b=B(14);Y=14.
    H=1650.;YS=(Y+16.4,Y+23,Y+36,60,120,260,600,1100,H);b.loft([((0,y,0),q,q) for y,q in zip(YS,(.05,1.2,2.8,3.4,3.4,3.4,3.6,4.,4.4))],PT,FEL,12,kind='e',emit=.8,cap=False);b.loft([((0,y,0),q,q) for y,q in zip(YS,(.05,.7,1.3,1.5,1.5,1.5,1.6,1.8,2.))],PT,(.75,1.,.45),8,kind='e',emit=1.3,cap=False)
    for k in range(3): rr=lambda y:min(1.,(y-Y-16)/30)*6.4+(y-Y-16)*.016;b.loft([((np.cos(y*.05+k*2.09)*rr(y),y,np.sin(y*.05+k*2.09)*rr(y)),q,q) for y in np.arange(Y+16.4,420,6.) for q in [.05+.50*min(1,(y-Y-16)/34)]],PT,FEL,6,kind='e',emit=1.2,cap=False)
    b.save('vl_beam',0)
@family('vl_tree_{:d}',2)
def trees_(i):
    b=B(100+i);r=b.r;H=[11,16][i];T=catm([(0,-1,0),(.5,H*.3,.3),(-.4,H*.55,-.2),(.6,H*.75,.4)],4)
    with b.collide(): b.loft([(p,q,q) for p,q in zip(T,np.linspace(1.1,.5,len(T))*H/12)],'junglebark','5a5256',8)
    for k in range(9):
        a=k*2.4;o=np.array(T[4+k%(len(T)-4)]);d=np.array([np.cos(a),0,np.sin(a)]);l=H*(.28+.25*r.random());tube(b,[o,o+d*l*.5+[0,l*.35,0],o+d*l*.8+[0,l*.2,0],o+d*l*1.1+[0,l*.8,0]],[H*.03,H*.022,H*.014,.02],'junglebark','4e484c',5,3)
        if k%2: b.rock(o+d*l*1.1+[0,l*.8,0],(.3,.5,.3),PT,GLOW,1,.2,.95,4,emit=1.5)
    for k in range(5): a=k*1.26;d=np.array([np.cos(a),0,np.sin(a)]);tube(b,[d*.4+[0,.9,0],d*2+[0,.5,0],d*3.6-[0,.6,0]],[.5,.32,.05],'junglebark','5a5256',5,2)
    b.save(f'vl_tree_{i}',4,12)
def vl_stele():
    """a leaning stone with something cut into it that somebody wanted remembered"""
    b=B(91);r=b.r
    with b.collide(): b.loft([((0,-.5,0),.62,.20),((.02,.9,.03),.58,.17),((-.03,1.9,.09),.50,.15),((.10,2.45,.13),.30,.11),((.22,2.72,.15),.05,.04)],OB,DARK,7,smooth=False,sq=.8);[b.rock((np.cos(a)*.7,.05,np.sin(a)*.45),(.30+.1*r.random(),.22,.26),OB,DARK,2,.2,.6,5) for a in np.arange(5)*1.257]
    for i in range(7): # lines of a hand that pressed hard
        y=2.02-i*.205;w=.40-.02*abs(i-3)-(.10 if i==0 else 0);x=-w
        while x<w-.03:
            q=.035+.075*r.random();z=.235-.028*(y-.9)*0+.02;b.box((x+q/2,y,z),(q,.018 if r.random()<.6 else .075,.03),PT,GLOW,0,emit=1.9);r.random()<.4 and b.box((x+q/2,y-.045,z),(.016,.075,.03),PT,GLOW,0,emit=1.9);x+=q+.03+(.07 if r.random()<.22 else 0)
    b.mark('tale',(0,1.3,.3));b.save('vl_stele',.8,16)
def ore_fel(): __import__('nature').ore('ore_fel',74,'8cff3c',1.1)
if __name__=='__main__': run([beam,ore_fel])
