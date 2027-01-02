"""The great swimmers: sky-whales that go round the arch with pieces of it grown into their backs, and their cousins in the Shallow Sea.
A hundred units from nose to tail, nose toward -z. Nothing here has bones: shaders/leviathan.gdshader bends the whole animal from where each point lies."""
from kit import *
ZW=np.array([-50,-49.2,-47,-43,-37,-29,-18,-6,7,19,30,39,45,48.5,50.]);WW=np.array([.4,2.6,5.0,7.2,8.7,9.7,9.9,9.0,7.3,5.2,3.3,2.0,1.35,.9,.2]);HH=np.array([.2,1.3,2.7,4.4,6.1,7.6,8.3,7.8,6.5,4.9,3.5,2.4,1.5,.8,.2]);YY=np.array([-1.6,-1.5,-1.2,-.7,-.2,.3,.6,.7,.9,1.1,1.3,1.4,1.4,1.4,1.4])
_z=np.linspace(-50,50,801)
def _s(v): q=np.interp(_z,ZW,v);k=np.hanning(61);k/=k.sum();g=np.convolve(np.pad(q,30,'edge'),k,'valid');e=np.clip(np.minimum(_z+50,50-_z)/5,0,1);return q*(1-e)+g*e
_W,_H,_Y=_s(WW),_s(HH),_s(YY)
def at(z,a,out=0.): # a point on the hide: a=0 right flank, pi/2 the back
    w,h,y=np.interp(z,_z,_W),np.interp(z,_z,_H),np.interp(z,_z,_Y);c,s=np.cos(a),np.sin(a);r=1+out/np.maximum(np.hypot(w,h)*.7,.1);return np.stack(np.broadcast_arrays(c*w*r,y+s*h*r,z),-1)
def sheet(b,F,layer,tint,uv=9.,out=None,flip=False,emit=0.):
    F=np.asarray(F,float);m,n=F.shape[:2];N=norm(np.cross(np.gradient(F,axis=0),np.gradient(F,axis=1))+1e-9);
    if out is not None: N*=np.where((N*(F-out)).sum(-1,keepdims=True)>=0,1,-1)
    if flip: N=-N
    L_=np.cumsum(np.r_[0,np.linalg.norm(np.diff(F[:,n//2],axis=0),axis=1)]);C=np.cumsum(np.r_[0,np.linalg.norm(np.diff(F[m//2],axis=0),axis=1)]);U=np.stack(np.meshgrid(C/uv,L_/uv),-1);t=np.broadcast_to(tint,(m,n,3)) if np.ndim(tint)<3 else tint
    i,k=np.meshgrid(np.arange(m-1),np.arange(n-1),indexing='ij');i,k=i.ravel(),k.ravel();q=lambda A:np.concatenate([np.stack([A[i,k],A[i+1,k],A[i+1,k+1]],1),np.stack([A[i,k],A[i+1,k+1],A[i,k+1]],1)]);p,nn,u,tt=q(F),q(N),q(U),q(t);g=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);ok=np.linalg.norm(g,axis=1)>1e-7;f=(g*nn.sum(1)).sum(1)<0
    for A in(p,nn,u,tt): A[f]=A[f][:,::-1]
    b.tri(p[ok],nn[ok],u[ok],layer,tt[ok],emit=emit)
def fin(b,root,tip,chord,sweep,thick,top,under,ns=22,nc=9,curve=0.,ragged=0.,veins=None,seed=1):
    """a wing of hide between root and tip; chord runs along z and shrinks outward"""
    r=np.random.default_rng(seed);root,tip=np.array(root,float),np.array(tip,float);G=[]
    def pt(u,v,side): # u outward, v from the front edge back
        c=chord*((1-u)**.75*.86+.14*(1-u**6))*(1+ragged*np.sin(u*37)*.06*v);p=root+(tip-root)*u+np.array([0,curve*np.sin(np.pi*u*.9),sweep*u*u]);z=(v-.32)*c;t=thick*(1-u)**.8*np.sin(np.pi*np.clip(v,0,1)**.55)*(.55 if side<0 else 1.)+.02;return p+np.array([0,side*t,z])
    for side,c in((1,top),(-1,under)):
        F=np.array([[pt(u,v,side) for v in np.linspace(0,1,nc)] for u in np.linspace(0,1,ns)]);k=np.linspace(0,1,nc)[None,:,None];m=.82+.36*r.random((ns,nc,1));T=(hexc(c)*(1-k*.35)+hexc('7fa4a8')*.35*k*(side>0))*m
        N=np.cross(np.gradient(F,axis=0),np.gradient(F,axis=1));sheet(b,F,'leather',T,7.,flip=bool((N[...,1].mean()>0)!=(side>0)))
    if veins:
        for v in(.16,.36,.58): b.loft([(tuple(pt(u,v+.10*u,1)+np.array([0,.03,0])),.10*(1-u)+.03,.06) for u in np.linspace(.04,.93,16)],'paint',veins,5,emit=1.5)
def whale(b,sky,lo=False):
    r=np.random.default_rng(5);nz,na=(30,24) if lo else (92,97);Z=np.concatenate([[-50],-50+100*np.linspace(0.004,1,nz-1)**1.04]);A=np.linspace(0,2*np.pi,na);s=np.sin(A)
    F=np.array([at(z,A) for z in Z]);pl=np.clip((-.12-s)/.2,0,1)*np.interp(Z,[-49,-45,-10,2],[0,1,1,0])[:,None] # the throat is pleated
    if not lo: F+=((F-np.stack([0*F[...,0],np.interp(Z,_z,_Y)[:,None]*np.ones(na),F[...,2]],-1))*(.024*np.cos(A*48)*pl)[...,None])
    F[...,1]+=(np.clip(s,0,1)**24*np.interp(Z,[-44,-20,10,40],[0,.5,.9,.3])[:,None]);n1=sum(np.sin(Z[:,None]*f+3*np.cos(A*g)+h)*w for f,g,h,w in((.21,2,1,.5),(.53,3,2,.3),(1.1,5,0,.2)));B,M,W_=hexc('1c3a4a' if sky else '3a4650'),hexc('3f7484' if sky else '5a6872'),hexc('dfe0d2' if sky else 'c8ccc8');g=np.clip(s*.5+.5+.07*n1,0,1)[...,None]
    T=np.where(g>.5,M+(B-M)*np.clip((g-.5)*3,0,1),W_+(M-W_)*np.clip((g-.26)*5,0,1));T=T*(1-.32*np.clip(np.cos(A*48)*-1,0,1)*pl)[...,None]*(.92+.16*r.random((len(Z),na,1)));spots=np.clip(np.sin(Z*1.9)[:,None]*np.sin(A*11+Z[:,None]*.7)-.72,0,1)*4*(s>-.1);T=T+(hexc('9ec4c4')-T)*np.clip(spots,0,.6)[...,None];sheet(b,F,'leather',T,8.,out=np.stack([0*F[...,0],np.interp(Z,_z,_Y)[:,None]*np.ones(na),F[...,2]],-1))
    glow='8cf0ff' if sky else None
    for q in(-1,1):
        a=lambda t:t if q>0 else np.pi-t
        fin(b,at(-24,a(-.45)),(q*47,1.5 if sky else -9,-6),17,17,1.25,'1c3a4a' if sky else '3a4650','c8d4cc',8 if lo else 24,5 if lo else 10,4.,1.,None if lo else glow,3+q);fin(b,at(17,a(-.35)),(q*17,-2.2,27),7.5,5,.5,'1c3a4a' if sky else '3a4650','c8d4cc',6 if lo else 12,4 if lo else 7,1.,0,None,7+q)
        fin(b,(q*.35,1.4,46.2),(q*19,2.2,51),9.5,7,.85,'1c3a4a' if sky else '3a4650','c8d4cc',7 if lo else 16,5 if lo else 8,-.6,1.,None if lo else glow,9+q)
        if lo: continue
        b.loft([(tuple(at(z,a(y),.05)),.10,.14) for z,y in zip(np.linspace(-49.2,-31,18),np.interp(np.linspace(0,1,18),[0,.6,1],[-.05,-.12,-.42]))],'paint','14222a',6) # the long mouth
        e=at(-31.5,a(-.10),.0);n_=np.array([q*1.,.05,-.12])
        b.rock(tuple(e-n_*.45),(.95,1.35,1.5),'paint','ff00ff',3,0,3,1,smooth=True) # the ball of the eye: the shader paints it, moves it and shuts it
        for k_,th,c in((.93,.40,'1f3a46' if sky else '38444c'),(1.14,.34,'2a4652' if sky else '46525c'),(1.42,.20,'24404c' if sky else '3c4852'),(1.72,.13,'1f3946' if sky else '343e48')): b.loft([(tuple(at(-31.5+1.62*k_*np.cos(t),a(-.10+.205*k_*np.sin(t)+.02*(k_-1)),.04)),th*(.75+.25*np.sin(t)),th*.8) for t in np.linspace(0,2*np.pi,26)],'leather',c,6) # its lids, and the folds round them
        for i in range(5 if sky else 0): # a line of lights down each side
            for k in range(9): z=-26+7.6*i+.75*k;b.rock(tuple(at(z,a(.10+.05*np.sin(z*.5)+.085*(i%2)),.02)),(.10,.22+.10*(k%3==0),.24),'paint',glow,1,0,2,0,emit=1.9)
    if lo: return
    b.rock(tuple(at(-37,np.pi/2,.0)),(1.0,.35,1.5),'leather','16303c' if sky else '2c363e',2,.1,4,2,smooth=True) # blowhole
    for i in range(70 if not sky else 44): z=-49+30*r.random()**1.5;a_=r.random()*np.pi*2 if i%2 else r.normal()*.5+np.pi/2;R=.16+.3*r.random();b.lathe([(R,0),(R*.9,R*.5),(R*.45,R*.9),(R*.3,R*.6)],'concrete','d8d4c4',6,tuple(at(z,a_,-.05))) if np.sin(a_)>.2 else b.rock(tuple(at(z,a_,.0)),(R,R*.6,R),'concrete','d8d4c4',1,.1,2,1)
    if not sky: return
    for i,(z,a0,a1,k) in enumerate(((-27,.30,1.95,1.22),(-17,1.0,2.95,1.28),(-7,.15,1.7,1.30),(3,1.2,2.9,1.34),(13,.4,2.3,1.40),(22.5,1.0,2.7,1.5))): # hoops of the broken ring, grown in where it fell on them
        w,h,y=(np.interp(z,_z,v) for v in(_W,_H,_Y));P=[(np.cos(t)*w*k,y+np.sin(t)*h*k+.4,z+1.4*np.sin(t*2+i)) for t in np.linspace(a0,a1,20)];th=1.5-.12*i
        b.loft([(p,th*(.45+.55*np.sin(np.pi*min(j+1,20-j)/20)**.4),th*.55) for j,p in enumerate(P)],'ring','f0e4d0',7,smooth=False,phase=.4);[b.loft([(tuple(np.array(P[j])+norm(np.array(P[j])-np.array([0,y,P[j][2]]))*th*.50+np.array([0,0,o])),.20,.10) for j in range(2,18)],'paint','ffb860' if i%2 else '70e8ff',4,emit=2.) for o in(-.35,.35)]
        for e,t in((0,a0),(1,a1)): b.rock(tuple(at(z,t,.2)),(2.0,1.3,2.0),'mossrock','8a948a',2,.25,3,20+i*2+e);b.rock(tuple(at(z+1.8,t+.1,.1)),(1.2,.9,1.3),'mossrock','7a8878',2,.25,3,40+i*2+e)
    for i in range(26): z=-25+52*r.random();t=np.pi/2+r.normal()*.42;q=.7+1.2*r.random();b.rock(tuple(at(z,t,.05)),(q,q*.55,q),'mossrock',hexc('7c8c70')*(.8+.4*r.random()),2,.25,3,60+i)
    for i in range(16): z=-22+46*r.random();t=np.pi/2+r.normal()*.35;p=at(z,t,.2);h=2.2+3.4*r.random();d=norm(np.array([np.cos(t)*1.2+r.normal()*.2,1.,.45+r.normal()*.2]));b.loft([(tuple(p),.36,.36),(tuple(p+d*h*.7),.44,.44),(tuple(p+d*h),.03,.03)],'paint',['70e8ff','a8f4ff','ffcf80'][i%3],5,smooth=False,emit=.55)
    for q in(-1,1): # long feelers that stream behind the jaw
        for i in range(3):
            g=at(-40+i*4,-.95+.16*i);g=np.array([q*g[0],g[1],g[2]]);P=[tuple(g*np.array([.95,.95,1]))]+[tuple(g+np.array([q*(3.6*u+1.1*(np.sin(u*7+i)-np.sin(i))*min(u*4,1)),-3.4*u+.8*(np.sin(u*5+i*2)-np.sin(i*2))*min(u*4,1),(26+7*i)*u])) for u in np.linspace(0,1,26)[1:]] # each grows out of the hide of the jaw
            for j,p in enumerate(P): # never into the hide again once it has left it
                if 0<j: w,h,y=(float(np.interp(p[2],_z,v)) for v in(_W,_H,_Y));rr=np.hypot(p[0]/w,(p[1]-y)/h);m=1+(.55+1.9*min(j/12,1.))/w;k=max(1.,m/rr);P[j]=(p[0]*k,y+(p[1]-y)*k,p[2])
            P.insert(0,tuple(g*np.array([.72,.72,1])+np.array([0,0,-1.2])))
            b.loft([(p,.52*(1-j/26)**1.6+.06,.52*(1-j/26)**1.6+.06) for j,p in enumerate(P)],'leather','3f7484',9);b.rock(tuple(g+np.array([0,0,.3])),(.95,.95,1.3),'leather','2a5261',2,.08,3,90+i,smooth=True);b.rock(P[-1],(.42,.42,.7),'paint','8cf0ff',1,0,2,0,smooth=True,emit=2.4)
def skywhale():
    b=B(5);b.solid=False;whale(b,True)
    with b.far(): whale(b,True,True)
    b.save('skywhale',6.,14,ground=False)
def seawhale():
    b=B(6);b.solid=False;whale(b,False);b.save('seawhale',5.,10,ground=False)
if __name__=='__main__': run([skywhale,seawhale])
