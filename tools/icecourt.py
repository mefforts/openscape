"""The frozen shrine above the snowline: blender -b --factory-startup --python icecourt.py
A round court of pale stone, eight fluted columns, some of them down, and winter standing in the middle of it holding what it came for."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import B,hexc,norm,np
from math import sin,cos,pi
IC=('a8dcf4','c4ecff','8cc8ec');PALE=('dfe7f2','d2dcea','e8eef6','c9d4e4');ST='marble';ice=lambda c,k=.8:np.r_[hexc(c)[:2]*k,1.]
def pol(a,r,y): return np.array([cos(a)*r,y,sin(a)*r])
def grid(b,P,layer,tint,N=None,emit=0.,out=None):
    """a sheet of points, smooth shaded; out: a point it faces away from"""
    P=np.asarray(P,float)
    if N is None:
        N=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1));N=N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9)
        if out is not None and ((P-out)*N).sum()<0: N=-N
    m,n=P.shape[:2];q=np.array([[(i,j),(i+1,j),(i+1,j+1),(i,j),(i+1,j+1),(i,j+1)] for i in range(m-1) for j in range(n-1)]).reshape(-1,2)
    T=P[q[:,0],q[:,1]].reshape(-1,3,3);M=N[q[:,0],q[:,1]].reshape(-1,3,3);c=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=np.linalg.norm(c,axis=1)>1e-7;T,M,c=T[k],M[k],c[k];f=(c*M.sum(1)).sum(1)<0;T[f]=T[f][:,::-1];M[f]=M[f][:,::-1];b.tri(T,M,None,layer,tint,emit=emit)
def mould(b,prof,a0,a1,n,layer,tint,ends=True):
    """a moulding bent round the middle: prof is a closed outline of (radius, height)"""
    A=np.linspace(a0,a1,n+1);m=len(prof);ctr=np.mean(prof,axis=0)
    for j in range(m):
        p,q=np.array(prof[j],float),np.array(prof[(j+1)%m],float);d=q-p;nr=np.array([d[1],-d[0]]);nr=nr/np.linalg.norm(nr)
        if nr@((p+q)/2-ctr)<0: nr=-nr
        P=np.array([[pol(a,p[0],p[1]),pol(a,q[0],q[1])] for a in A]);N=np.array([[pol(a,nr[0],nr[1])]*2 for a in A]);grid(b,P,layer,tint,N)
    if ends:
        for a,s in((a0,-1),(a1,1)):
            V=[pol(a,*p) for p in prof];c=pol(a,*ctr);t=np.array([-sin(a),0,cos(a)])*s;T=np.array([[c,V[i],V[(i+1)%m]] for i in range(m)]);f=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])@t)<0;T[f]=T[f][:,::-1];b.tri(T,None,None,layer,tint)
def crystal(b,p,d,L_,w,c,e=.10,n=6):
    """a shaft of ice: uneven sides, a shoulder, and a tip cut aslant"""
    r=b.r;p=np.array(p,float);d=norm(np.array(d,float));x=norm(np.cross(d,[.3,.1,1.]));y=np.cross(d,x);a=np.arange(n)/n*2*pi+r.uniform(-.16,.16,n);g=r.uniform(.84,1.14,n);R=lambda t,k,sl=0.:np.array([p+d*(L_*t+sl*cos(q)*w)+(x*cos(q)+y*sin(q))*w*k*h for q,h in zip(a,g)])
    V=[R(-.12,.82),R(.10,.97),R(.52,1.),R(.74,.90,.55)];tip=p+d*L_+x*w*r.uniform(-.25,.25);T=[];C=[];k0=hexc(c)
    for i in range(3):
        for j in range(n): k=(j+1)%n;q=(V[i][j],V[i][k],V[i+1][k],V[i+1][j]);T+=[(q[0],q[2],q[1]),(q[0],q[3],q[2])]
    for j in range(n): T.append((V[3][j],tip,V[3][(j+1)%n]))
    T=np.array(T);f=((T.mean(1)-(p+d*((T.mean(1)-p)@d)[:,None]))*np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])).sum(1)<0;T[f]=T[f][:,::-1];h=np.clip(((T-p)@d)/L_,0,1)[...,None];tint=np.r_[k0[:2]*.66,1.]*(1-h)+np.r_[np.minimum(k0[:2]*1.02,1),1.]*h;b.tri(T,None,None,'glassdark',tint,emit=e)
def icicle(b,p,L_,w,c=IC[1]):
    r=b.r;n=5;q=[(0,1.),(.12,.72),(.4,.5),(.72,.26),(1,.02)];b.loft([((p[0]+r.normal()*.012*i,p[1]-L_*t,p[2]+r.normal()*.012*i),w*k,w*k) for i,(t,k) in enumerate(q)],'glassdark',ice(c),n,emit=.10)
def column(b,c,H,broken,k):
    r=b.r
    with b.at(c):
        b.colbox((0,(H+.4)/2,0),(1.5,H+.4,1.5))
        b.box((0,.14,0),(1.96,.32,1.96),ST,PALE[1],.05);b.box((0,.40,0),(1.72,.22,1.72),ST,PALE[0],.05)
        b.lathe([(.80,.50),(.88,.56),(.90,.64),(.86,.72),(.76,.75),(.73,.80),(.76,.86),(.79,.91),(.77,.97),(.66,1.0)],ST,PALE[2],32)
        # the shaft: twenty flutes, a slow swelling, drums that have shifted by a finger's breadth
        n=100;top=H if not broken else H-.2;ys=[1.0]
        while ys[-1]<top-.2: ys.append(min(top,ys[-1]+r.uniform(1.25,1.9)))
        if top-ys[-2]<.5: ys.pop(-2)
        for i in range(len(ys)-1):
            o=np.array([r.normal()*.012,0,r.normal()*.012]);tw=r.normal()*.03;tint=hexc(PALE[r.integers(4)])*r.uniform(.94,1.04);rows=[]
            for t in np.linspace(0,1,5):
                y=ys[i]+(ys[i+1]-ys[i])*t;u=(y-1)/8.;R=.63*(1-.15*u**1.5+.03*sin(u*pi));lip=.985 if t in(0,1) else 1.;ragged=1 if broken and i==len(ys)-2 and t==1 else 0;ring=[]
                for j in range(n+1): a=j/n*2*pi;fl=abs(cos(a*10))**.55;q=R*lip*(1-.075*fl);ring.append(o+[cos(a+tw)*q,y-(ragged*(.35*abs(sin(a*1.5+k))+.22*abs(sin(a*4.3+k*2)))),sin(a+tw)*q])
                rows.append(ring)
            grid(b,rows,ST,tint,out=np.array([0,(ys[i]+ys[i+1])/2,0]))
            if i: b.lathe([(.585*(1-.1*(ys[i]-1)/8),ys[i]-.03),(.585*(1-.1*(ys[i]-1)/8),ys[i]+.03)],ST,'8c98ac',24)
        if broken: b.rock((0,top-.34,0),(.52,.36,.52),ST,PALE[3],2,cuts=9)
        else: # capital: two rows of stone leaves under a hollowed block
            b.lathe([(.52,H-.06),(.60,H-.02),(.61,H+.03),(.55,H+.07),(.54,H+.5),(.66,H+.72)],ST,PALE[1],32)
            for row,(m,y0,h,out) in enumerate(((8,H+.04,.42,.20),(8,H+.16,.60,.30))):
                for j in range(m):
                    a=(j+.5*row)/m*2*pi;P=[]
                    for t in np.linspace(0,1,7):
                        rr=.565+out*t**2.2;y=y0+h*(t-.34*max(0,t-.72)*2.2);w_=.20*sin(pi*(.16+.80*t))**.7;P.append([pol(a+q*w_/rr,rr-.05*q*q+.02*(1-abs(q)*2)*(abs(q)<.5),y) for q in(-1,-.5,0,.5,1)])
                    grid(b,P,ST,PALE[2] if row else PALE[0],out=np.array([0,y0,0]))
            b.box((0,H+.80,0),(1.52,.18,1.52),ST,PALE[0],.05);b.box((0,H+.93,0),(1.70,.10,1.70),ST,PALE[2],.03)
        # winter on the side the wind comes from
        for j in range(7): a=2.5+r.normal()*.5;y=r.uniform(1.,min(top,7)-.3);L_=r.uniform(.6,1.7);b.loft([(pol(a,.60,y+L_*.5),.03,.03),(pol(a,.62,y+L_*.2),.16,.07),(pol(a,.63,y-L_*.1),.20,.09),(pol(a,.62,y-L_*.4),.10,.06),(pol(a,.61,y-L_*.6),.01,.01)],'glassdark',ice(IC[j%3]),7,emit=.06)
        for j in range(5): t=j*1.3+k;crystal(b,(cos(t)*.85,.1,sin(t)*.85),(cos(t)*.45,1,sin(t)*.45),r.uniform(.7,2.3),r.uniform(.14,.27),IC[j%3])
        b.rock((cos(2.6)*.8,-.16,sin(2.6)*.8),(1.55,.62,1.3),'snow','eef4fc',2,cuts=2)
def shrine():
    b=B(520);r=b.r
    with b.collide(): b.lathe([(11.3,-14),(10.5,-.8),(10.5,-.07)],'castle','c4cede',32,smooth=False);b.lathe([(9.3,-.1),(9.3,.33),(.01,.34)],'castle','c4cede',32,smooth=False);b.lathe([(6.1,.3),(6.1,.78),(.01,.79)],'castle','c4cede',32,smooth=False)
    # three rounds of paving, every slab its own stone with its own worn edge
    for R0,R1,y,n in((9.25,10.72,0.,30),(7.75,9.52,.42,26),(6.05,7.72,.42,20),(4.55,6.32,.86,18),(3.0,4.52,.86,14)):
        for j in range(n):
            a0=(j+.0)/n*2*pi+R0;a1=(j+1)/n*2*pi+R0;g=.016/R1;dy=r.normal()*.008;h=.13;k=.028;t=hexc(PALE[r.integers(4)])*r.uniform(.86,1.02)
            mould(b,[(R0+.012,y-h),(R1-.012,y-h),(R1-.012,y-k+dy),(R1-.012-k,y+dy),(R0+.012+k,y+dy),(R0+.012,y-k+dy)],a0+g,a1-g,max(2,int(60/n)),'flagstone',t)
    for R,y,w in((9.56,.16,.10),(6.36,.60,.10),(10.6,-.30,.14)): mould(b,[(R-w,y-.10),(R+.02,y-.10),(R+.05,y),(R+.02,y+.10),(R-w,y+.10)],0,2*pi,96,ST,PALE[1],False)
    # a ring of black ice let into the floor, with the old letters still lit in it
    mould(b,[(2.55,.80),(3.0,.80),(3.0,.885),(2.96,.90),(2.59,.90),(2.55,.885)],0,2*pi,96,'glassdark',(.10,.16,.24),False)
    for j in range(28):
        a=j/28*2*pi
        with b.at(pol(a,2.775,.902),(0,90-np.degrees(a),0)):
            for q in range(3): u,v=r.uniform(-.07,.07),r.uniform(-.12,.12);b.box((u,0,v),((.03,.012,r.uniform(.10,.22)) if r.random()<.5 else (r.uniform(.08,.2),.012,.03)),'paint','78e4ff',0,emit=1.5)
    HT=[8.5,8.5,4.,8.5,8.5,2.6,8.5,6.];A=[i*pi/4+.39 for i in range(8)]
    for i in range(8):
        with b.at(pol(A[i],8.3,.42),(0,-np.degrees(A[i]),0)): column(b,(0,0,0),HT[i],HT[i]<8,i)
    # what is left of the ring beam: fascia, a row of teeth, a cornice; snow lying along the top and icicles under it
    for p,q in((0,1),(3,4)):
        a0,a1=A[p]-.085,A[q]+.085;y=9.90;R=8.3
        mould(b,[(R-.50,y),(R+.50,y),(R+.50,y+.30),(R+.56,y+.32),(R+.56,y+.60),(R+.64,y+.66),(R+.64,y+.80),(R+.92,y+.94),(R+.96,y+1.08),(R+.90,y+1.12),(R-.90,y+1.12),(R-.96,y+1.08),(R-.92,y+.94),(R-.64,y+.80),(R-.56,y+.60),(R-.56,y+.32),(R-.50,y+.30)],a0,a1,26,ST,PALE[0])
        for j in range(30): a=a0+.012+(a1-a0-.024)*j/29;[mould(b,[(R+s*.56,y+.67),(R+s*.78,y+.67),(R+s*.78,y+.84),(R+s*.56,y+.84)],a-.0065,a+.0065,1,ST,PALE[2]) for s in(-1,1)]
        m=[]
        for t in np.linspace(0,1,27):
            a=a0+(a1-a0)*t;h=(.16+.20*abs(sin(t*9+p))+.08*sin(t*23))*min(1,t*9+.1,(1-t)*9+.1);m.append([pol(a,R+x*.94,y+1.10+h*max(0,1-abs(x)**2.6)-(.10 if abs(x)==1 else 0)) for x in(-1,-.8,-.5,-.2,.2,.5,.8,1)])
        grid(b,m,'snow','f2f7ff',out=pol((a0+a1)/2,R,y))
        for t in np.linspace(a0+.03,a1-.03,34): s=r.choice([-1,1]);L_=abs(r.normal())*.75+.22;icicle(b,pol(t,R+s*r.uniform(.1,.9),y+(.94 if r.random()<.5 else .02)),L_,.045+.05*L_)
        b.colbox(pol((a0+a1)/2,8.1,y+.55),(5.6,1.1,5.6))
    # drums of the fallen ones, half under
    for a,rr,t in((A[2]+.25,12.4,40),(A[2]+.42,14.0,75),(A[5]-.3,12.9,-35),(A[7]+.2,12.6,110)):
        with b.at(pol(a,rr,-.05),(0,t,86)):
            P=[[[cos(j/80*2*pi)*.60*(.93-.07*abs(cos(j/80*20*pi))**.55+.06),y,sin(j/80*2*pi)*.60*(.93-.07*abs(cos(j/80*20*pi))**.55+.06)] for j in range(81)] for y in np.linspace(-.7,.7,4)];grid(b,P,ST,PALE[1],out=np.zeros(3));[b.lathe([(.01,s*.70),(.56,s*.70),(.59,s*.66)],ST,PALE[3],40,smooth=False) for s in(-1,1)];b.colbox((0,0,0),(1.1,1.4,1.1))
        b.rock(pol(a,rr+.3,-.55),(1.9,.75,1.6),'snow','eef4fc',2,cuts=2)
    # the heart: one great shaft, its court, and the broken ring it closed on
    crystal(b,(0,.5,0),(.05,1,.03),7.6,1.10,IC[1],.16,7)
    for i in range(1,26): a=i*2.4;q=.52*i**.62;tl=.10+.05*q;crystal(b,(cos(a)*q,.62,sin(a)*q),(cos(a)*tl*1.7,1,sin(a)*tl*1.7),max(.8,6.2-1.55*q+r.normal()*.5),max(.16,.82-.19*q),IC[i%3],.14,6)
    with b.collide(): b.lathe([(1.7,.7),(1.3,3.6),(.5,6.4)],'glassdark',ice(IC[2],.5),7)
    with b.at((0,5.4,0),(18,30,24)):
        q=np.linspace(-.5,3.6,61);prof=[(-.34,-.44),(.30,-.44),(.42,-.34),(.42,-.16),(.34,-.10),(.34,.10),(.42,.16),(.42,.34),(.30,.44),(-.34,.44),(-.42,.34),(-.42,-.34)]
        for j in range(12):
            p,s=np.array(prof[j]),np.array(prof[(j+1)%12]);d=s-p;nr=norm(np.array([d[1],-d[0]]));nr=nr if nr@(p+s)>0 else -nr;f=lambda a,v:np.array([cos(a)*(3.1+v[0]),sin(a)*(3.1+v[0]),v[1]]);grid(b,[[f(a,p),f(a,s)] for a in q],'ring','f0e4d0',np.array([[[cos(a)*nr[0],sin(a)*nr[0],nr[1]]]*2 for a in q]))
        for e_ in(-.5,3.6): b.rock((cos(e_)*3.1,sin(e_)*3.1,0),(.46,.40,.46),'ring','cfc2ae',2,cuts=9)
        for a in np.linspace(.0,3.1,11):
            for s in(-1,1):
                with b.at((cos(a)*3.1,sin(a)*3.1,s*.445),(0,0,np.degrees(a))): [b.box((u,v,0),z,'paint','70e8ff',0,emit=2.) for u,v,z in [((-.13,0,(.035,.34,.02)),(.13,0,(.035,.34,.02)),(0,.155,(.28,.035,.02)),(0,-.155,(.28,.035,.02)),(0,0,(.24,.035,.02)),(0,.06,(.035,.22,.02)),(.0,-.05,(.07,.07,.02)))[q] for q in r.choice(7,3,replace=False)]]
    for j in range(20): a=j*2.4+.5;q=r.uniform(2.9,5.6);crystal(b,(cos(a)*q,.82,sin(a)*q),(r.normal()*.3,1,r.normal()*.3),r.uniform(.25,.8),r.uniform(.05,.12),IC[j%3],.12,5)
    for i in range(4): # bowls where the fire froze
        p=pol(i*pi/2,5.1,.86)
        with b.at(p):
            b.lathe([(.42,0),(.44,.06),(.36,.12),(.22,.18),(.17,.34),(.20,.52),(.15,.60),(.24,.70),(.50,.86),(.60,1.02),(.62,1.12),(.56,1.13),(.48,1.02),(.01,.94)],'brushed','5c6a7e',28);b.lathe([(.625,1.03),(.655,1.06),(.655,1.10),(.625,1.13)],'gold','e0e8f4',28);b.colbox((0,.55,0),(.9,1.1,.9))
            for j in range(6): a=j*1.05;h=.55+.25*r.random();b.loft([((cos(a)*.20,.96,sin(a)*.20),.15,.12),((cos(a+.3)*.25,.96+h*.35,sin(a+.3)*.25),.16,.12),((cos(a+.8)*.15,.96+h*.75,sin(a+.8)*.15),.08,.06),((cos(a+1.3)*.10,.96+h*1.15,sin(a+1.3)*.10),.006,.006)],'paint','60c8ff',8,emit=1.5)
            b.loft([((0,.95,0),.24,.24),((.02,1.4,0),.20,.20),((-.03,1.85,.03),.08,.08),((.02,2.2,0),.006,.006)],'paint','a4ecff',9,emit=2.3)
    for i in range(4): b.box((0,-.10-.36*i,10.95+.62*i),(4.8-.1*i,.36,.74),'flagstone',PALE[i%4],.035);b.colbox((0,-.10-.36*i,10.95+.62*i),(4.8,.36,.74))
    for s in(-1,1): # the way in: two low walls, and a lantern on each that the cold keeps
        for j in range(3): b.box((s*2.78,-.02-.42*j,10.95+.86*j),(.52,.95,.84),'castle',PALE[j%4],.05);b.colbox((s*2.78,-.02-.42*j,10.95+.86*j),(.52,.95,.84));b.box((s*2.78,.49-.42*j,10.95+.86*j),(.66,.11,.88),ST,PALE[2],.03)
        with b.at((s*2.78,.55,10.9)): b.lathe([(.24,0),(.25,.06),(.15,.12),(.11,.5),(.15,.56),(.22,.60)],'brushed','56647a',20);crystal(b,(0,.62,0),(0,1,0),.62,.15,'9ce4ff',1.5,6);[b.loft([(pol(k*pi/2+.78,.21,.60),.018,.018),(pol(k*pi/2+.78,.25,.95),.018,.018),(pol(k*pi/2+.78,.04,1.38),.018,.018)],'brushed','56647a',6) for k in range(4)]
    # and the snow, which always wins: one drift right round, heaped where the wind drops it, trodden down at the way in
    P=[];wob=lambda a,k:sin(a*3+k)*.5+sin(a*7.3+k*2)*.3+sin(a*13+k*3)*.2
    for a in np.linspace(0,2*pi,145):
        q=abs((a-pi/2+pi)%(2*pi)-pi);door=min(1,max(0,(q-.27)/.16));w=wob(a,.7) if a<2*pi-1e-6 else wob(0,.7);e=min(a,2*pi-a);w=w*min(1,e*3+.0) ;H=(.30+.34*max(0,w)+.12*w)*door-.9*(1-door);row=[]
        for u in np.linspace(0,1,10): R=9.9+(.35*w)*(1-u)+4.4*u;row.append(pol(a,R,H*(1-u)**1.5*min(1,.25+u*6)-.16-1.55*u**1.25+.05*sin(a*19+u*9)*u*(1-u)*min(1,e*3)))
        P.append(row)
    P[-1]=P[0];grid(b,P,'snow','eaf1fb',out=np.array([0,-30.,0]))
    for j in range(9): a=j*2.4+1;h=r.uniform(.25,.42);k=j%2;b.rock(pol(a,(7.,9.0)[k],.43-.62*h),(r.uniform(1.,1.7),h,r.uniform(.7,1.2)),'snow','f0f6ff',2,cuts=1)
    b.mark('cool',(0,5,0));b.mark('cool',(4,3,4));b.save('ice_shrine',3.,14)
if __name__=='__main__': shrine()
