"""What stands in the caves: crystals, mushrooms that give light, roots, lamps that show the way.  blender -b --python cavekit.py [-- names]"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from math import sin,cos,pi
import numpy as np
def shaft(b,p,d,L_,w,c0,c1,e,n=6,foot=.15): # one crystal: uneven sides, a shoulder, a tip cut aslant; dark at the foot, alight above
    r=b.r;p=np.array(p,float);d=norm(np.array(d,float));x=norm(np.cross(d,[.3,.1,1.]));y=np.cross(d,x);a=np.arange(n)/n*2*pi+r.uniform(-.2,.2,n);g=r.uniform(.80,1.16,n);R=lambda t,k,sl=0.:np.array([p+d*(L_*t+sl*cos(q)*w)+(x*cos(q)+y*sin(q))*w*k*h for q,h in zip(a,g)])
    V=[R(-foot,.80),R(.10,.96),R(.50,1.),R(.76,.92,.6)];tip=p+d*L_+x*w*r.uniform(-.35,.35);A=hexc(c0);Z=hexc(c1)
    def put_(T,t0,t1,em):
        T=np.array(T);f=((T.mean(1)-(p+d*((T.mean(1)-p)@d)[:,None]))*np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])).sum(1)<0;T[f]=T[f][:,::-1];h=np.clip(((T-p)@d)/L_,0,1)[...,None]**1.5;k=r.uniform(.72,1.12,(len(T),1,1));b.tri(T,None,None,'glassdark',np.minimum((A*(1-h)+Z*h)*k,1),emit=em)
    for i in range(3):
        T=[]
        for j in range(n): k=(j+1)%n;q=(V[i][j],V[i][k],V[i+1][k],V[i+1][j]);T+=[(q[0],q[2],q[1]),(q[0],q[3],q[2])]
        put_(T,0,1,e*[.35,.7,1.][i])
    put_([(V[3][j],tip,V[3][(j+1)%n]) for j in range(n)],0,1,e*1.25)
def crystals(name,seed,big,many,c0,c1,e,lamp,stone='8d9299'):
    b=B(seed);r=b.r
    b.rock((0,-.15*big,0),(big*.62,big*.20,big*.55),'crag',stone,2,.3,.5,7)
    with b.collide(): pass
    b.colbox((0,big*.35,0),(big*.42,big*.8,big*.42))
    shaft(b,(0,-.1,0),(r.uniform(-.14,.14),1,r.uniform(-.14,.14)),big,big*.135,c0,c1,e,7)
    for i in range(many):
        a=i/many*2*pi+r.uniform(-.3,.3);l=r.uniform(.22,.72)*big;t=r.uniform(.30,.85);d=(cos(a)*t,1,sin(a)*t);q=r.uniform(.10,.24)*big;shaft(b,(cos(a)*q,-.05,sin(a)*q),d,l,l*r.uniform(.10,.16),c0,c1,e*r.uniform(.6,1.1),int(r.integers(5,8)))
    with b.detail():
        for i in range(many*2): a=r.uniform(0,2*pi);q=r.uniform(.2,.62)*big;l=r.uniform(.05,.16)*big;shaft(b,(cos(a)*q,0,sin(a)*q),(cos(a)*.6,1,sin(a)*.6),l,l*.17,c0,c1,e*.7,5)
    b.mark(lamp,(0,big*.9,big*.5));b.save(name,2.,12)
def cap(b,p,h,w,lean,stem,top,under,e,spots=True): # a mushroom as high as h and as wide as w
    r=b.r;a=r.uniform(0,2*pi);p=np.array(p,float);L_=np.array([cos(a)*lean,0,sin(a)*lean])*h;q=lambda t:p+np.array([0,h*t,0])+L_*t*t
    e*=.42
    b.loft([(tuple(q(-.06)),w*.14,w*.14),(tuple(q(.06)),w*.11,w*.11),(tuple(q(.4)),w*.070,w*.070),(tuple(q(.75)),w*.062,w*.062),(tuple(q(.93)),w*.085,w*.085)],'leather',stem,10,emit=e*.10)
    with b.at(tuple(q(.92)),(np.degrees(L_[2]/h)*.9,0,-np.degrees(L_[0]/h)*.9)):
        n=40;wob=1+.035*np.sin(np.arange(n)/n*6.283*3+a)+.02*np.sin(np.arange(n)/n*6.283*7+2*a);prof=[(.06,.00),(.30,.035),(.46,-.02),(.50,-.05)];out=[(.50,-.05),(.515,-.015),(.49,.06),(.40,.17),(.25,.255),(.09,.29),(.004,.295)];A=np.arange(n)/n*2*pi
        def ring(k,y): return np.array([[cos(t)*k*w*g,y*w,sin(t)*k*w*g] for t,g in zip(A,wob)])
        def skin(P,layer,c,em,down=False):
            C=[hexc(x) for x in c];M=[np.array(v)-np.array(u) for u,v in zip(P[:-1],P[1:])];M=[M[0]]+[norm(p_)+norm(q_) for p_,q_ in zip(M[:-1],M[1:])]+[M[-1]];nq=[norm(np.array([m[1],-m[0]])*(1 if (m[0]<0)==(not down) or m[0]==0 else -1)) for m in M];nq=[v*(1 if (v[1]<=.05)==down else -1) for v in nq];NR=[np.array([[cos(t)*v[0],v[1],sin(t)*v[0]] for t in A]) for v in nq]
            for i,(u,v) in enumerate(zip(P[:-1],P[1:])):
                U,V=ring(*u),ring(*v);T=[];K=[];Q=[];Nu,Nv=NR[i],NR[i+1]
                for j in range(n):
                    k=(j+1)%n;T+=[(U[j],V[k],U[k]),(U[j],V[j],V[k])];Q+=[(Nu[j],Nv[k],Nu[k]),(Nu[j],Nv[j],Nv[k])];K+=[(C[i],C[i+1],C[i]),(C[i],C[i+1],C[i+1])]
                T=np.array(T);K=np.array(K);Q=np.array(Q);f=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]>0)==down;T[f]=T[f][:,::-1];K[f]=K[f][:,::-1];Q[f]=Q[f][:,::-1];b.tri(T,Q,None,layer,K,emit=em)
        skin(prof,'leather',under,e,True);skin(out,'leather',top,e*.16)
        with b.detail(): # the gills, and warts on top
            for j in range(n*2): t=j/n*pi;c_,s_=cos(t),sin(t);P=[(c_*.08*w,.01*w,s_*.08*w),(c_*.485*w,-.03*w,s_*.485*w),(c_*.47*w,-.047*w,s_*.47*w),(c_*.30*w,.005*w,s_*.30*w)];b.poly(P,[(0,1,2,3)],'leather',under[1],emit=e*1.3);b.poly(P[::-1],[(0,1,2,3)],'leather',under[1],emit=e*1.3)
        if spots:
            for i in range(14): t=r.uniform(0,2*pi);k=r.uniform(.08,.43);y=.295-.28*(k/.5)**2.4;b.rock((cos(t)*k*w,y*w,sin(t)*k*w),(w*.034,w*.018,w*.034),'leather',under[0],1,.2,0,0,True,emit=e*.9)
def caps(name,seed,list_,stem,top,under,e,lamp):
    b=B(seed);H=0
    for x,z,h,w,l in list_: cap(b,(x,0,z),h,w,l,stem,top,under,e*b.r.uniform(.7,1.1));H=max(H,h);b.colbox((x,h*.45,z),(w*.2,h*.9,w*.2)) if h>1.2 else 0
    with b.detail():
        for i in range(16): a=b.r.uniform(0,2*pi);q=b.r.uniform(.4,1.5)*H*.6;h=b.r.uniform(.06,.16)*max(H,1);cap(b,(cos(a)*q,0,sin(a)*q),h,h*.8,.2,stem,top,under,e,False)
    b.mark(lamp,(0,H*.75,0));b.save(name,2.,12)
def roots(name,seed,W,L0,L1,n,c='6a5140',glow=None): # they have come through the roof. hangs down from y=0
    b=B(seed);r=b.r
    for i in range(n):
        x=(i/(n-1)-.5)*W+r.normal()*.25;z=r.normal()*.30;l=r.uniform(L0,L1)*(1-.35*abs(x/W*2)**2);w=r.uniform(.05,.15);p=np.array([x,.6,z]);P=[];m=int(6+l*.8);dx,dz=r.normal()*.05,r.normal()*.05;ph=r.uniform(0,6)
        for k in range(m+1): t=k/m;P.append((tuple(p+[dx*l*t+.16*sin(ph+t*7)*t*min(l*.2,1.2),-(l+.6)*t,dz*l*t+.16*cos(ph*2+t*6)*t*min(l*.2,1.2)]),w*(1-.86*t)+.006,w*(1-.86*t)+.006))
        b.loft(P,'bark',c,6)
        with b.detail():
            for k in range(int(l*1.6)): t=r.uniform(.2,.95);o=np.array(P[int(t*m)][0]);d=np.array([r.normal()*.4,-r.uniform(.4,1.2),r.normal()*.4]);b.loft([(tuple(o),.018,.018),(tuple(o+d*.5+[.05,0,.03]),.011,.011),(tuple(o+d),.003,.003)],'bark','8a6c50',4)
        if glow and i%2==0:
            o=np.array(P[-1][0]);b.rock(tuple(o-[0,.07,0]),(.06,.10,.06),'paint',glow,1,.05,0,0,True,emit=2.2)
    b.save(name,2.,8,ground=False)
def lamp(): # somebody has been here before, and wanted to be able to find the way back
    b=B(5);b.rock((0,.02,0),(.42,.22,.40),'crag','9a948c',2,.3,.5,7);b.rock((.34,.0,.22),(.22,.14,.20),'crag','8a847c',2,.3,.5,7);b.rock((-.30,.0,.25),(.20,.12,.22),'crag','a29c94',2,.3,.5,7)
    b.loft([((0,0,0),.055,.055),((.03,.9,0),.048,.048),((-.02,1.75,.02),.042,.042),((.0,2.25,0),.036,.036)],'bark','7c6048',8);b.loft([((0,2.12,0),.022,.022),((.20,2.26,0),.020,.020),((.42,2.20,0),.016,.016),((.44,2.10,0),.012,.012)],'metal','4a4642',6);b.colbox((0,1.1,0),(.3,2.2,.3))
    with b.at((.44,1.78,0)):
        b.cyl((0,.30,0),(0,.335,0),.012,.012,'metal','3c3936',6);b.lathe([(.005,.31),(.07,.285),(.115,.235),(.12,.215)],'metal','54504a',10);b.lathe([(.11,-.03),(.12,-.01),(.115,.02)],'metal','54504a',10)
        for i in range(4): a=i*pi/2+pi/4;b.cyl((cos(a)*.10,0,sin(a)*.10),(cos(a)*.10,.22,sin(a)*.10),.009,.009,'metal','3c3936',5)
        b.lathe([(.005,.0),(.055,.02),(.066,.08),(.045,.15),(.012,.20),(.002,.21)],'paint','ffc878',10,emit=4.2)
    b.mark('warm',(.44,1.9,0));b.save('cav_lamp',2.,12)
def sacs(name,seed,n): # what the Gullet left behind it: skins with a light in them
    b=B(seed);r=b.r;L_=[]
    for i in range(n*6):
        s=r.uniform(.28,.85);a=r.uniform(0,2*pi);q=r.uniform(0,1.5)*(1.1-s*.5);x,z=cos(a)*q,sin(a)*q
        if any(np.hypot(x-u,z-v)<(s+w)*.62 for u,v,w in L_) or len(L_)>=n: continue
        L_.append((x,z,s));m=30;A=np.arange(m)/m*2*pi;lx,lz=r.normal()*.12,r.normal()*.12;ph=r.uniform(0,6)
        P=[(-.10,.66),(.04,.80),(.20,.90),(.40,.92),(.60,.84),(.78,.68),(.93,.47),(1.03,.27),(1.10,.16),(1.15,.17),(1.13,.06),(1.08,.004)]
        c=np.array([hexc(k) for k in('2a1214','3c1a1a','5a2c22','6a4a22','6a7224','74a02c','8cc83a','a6dc4e','9a7a3a','7a3a30','3a1818','2a1010')]);E_=[0,.0,.02,.05,.10,.17,.26,.34,.10,0,0]
        pl=lambda t,y:1+(.085*np.abs(np.sin(t*4+ph))-.04)*min(1,max(0,1.25-abs(y-.45)))+.03*np.sin(t*9+y*7) # pleats, drawn in to a mouth at the top
        R=np.array([[[x+(cos(t)*k*.55*pl(t,y)+lx*y*y)*s,y*s*1.05,z+(sin(t)*k*.55*pl(t,y)+lz*y*y)*s] for t in A] for y,k in P])
        dt=np.roll(R,-1,1)-np.roll(R,1,1);dy=np.gradient(R,axis=0);N=np.cross(dy,dt);N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9);o=np.array([x,.45*s,z])
        if ((R[3]-o)*N[3]).sum()<0: N=-N
        C=np.array([[c[j]*(.45+.55*abs(sin(t*4+ph))**.7) for t in A] for j in range(len(P))])
        for j in range(len(P)-1):
            T=[];K=[];Q=[]
            for k in range(m):
                l=(k+1)%m
                for tri in(((j,k),(j+1,l),(j,l)),((j,k),(j+1,k),(j+1,l))):
                    if (np.cross(R[tri[1]]-R[tri[0]],R[tri[2]]-R[tri[0]])*N[tri[0]]).sum()<0: tri=tri[::-1]
                    T.append([R[q] for q in tri]);K.append([C[q] for q in tri]);Q.append([N[q] for q in tri])
            b.tri(np.array(T),np.array(Q),None,'skin',np.array(K),emit=E_[j])
        with b.detail(): # what holds it to the floor
            for k in range(7): a=r.uniform(0,2*pi);w=r.uniform(.7,1.25);b.loft([((x+cos(a)*.44*s,.20*s,z+sin(a)*.44*s),.05*s,.05*s),((x+cos(a+.1)*.60*s,.04,z+sin(a+.1)*.60*s),.04*s,.04*s),((x+cos(a+.35)*w*s,.0,z+sin(a+.35)*w*s),.012*s,.012*s)],'sinew','6a2c2a',5)
    b.colbox((0,.4,0),(1.2,.8,1.2));b.save(name,2.,12)
B_=('0c2c58','3aa8f0');G_=('5a2a08','f0a030')
ALL={'cav_blue_a':lambda:crystals('cav_blue_a',3,3.4,9,*B_,.34,'glow'),'cav_blue_b':lambda:crystals('cav_blue_b',8,1.7,7,*B_,.40,'glow'),'cav_blue_c':lambda:crystals('cav_blue_c',21,6.5,12,*B_,.28,'glow'),
 'cav_gold_a':lambda:crystals('cav_gold_a',5,2.4,8,*G_,.34,'warm','a8745a'),'cav_gold_b':lambda:crystals('cav_gold_b',14,1.2,7,*G_,.40,'warm','a8745a'),
 'cav_caps_a':lambda:caps('cav_caps_a',4,[(0,0,2.9,2.3,.12),(1.15,.55,1.7,1.35,.25),(-.9,.8,1.15,1.,.2),(-.55,-.95,2.0,1.5,.3),(.85,-.9,.8,.8,.2)],'b8c8c0',['5a3c7a','6a4a92','6a4a92','54408a','443878','3a3068','3a3068'],['bff8e8','6fe8d8','48c8c8','3a8ab0'],1.5,'glow'),
 'cav_caps_b':lambda:caps('cav_caps_b',9,[(0,0,.85,.85,.2),(.55,.3,.55,.6,.25),(-.4,.45,.42,.5,.2),(-.3,-.5,.65,.62,.3)],'b8c8c0',['5a3c7a','6a4a92','6a4a92','54408a','443878','3a3068','3a3068'],['bff8e8','6fe8d8','48c8c8','3a8ab0'],1.5,'glow'),
 'cav_caps_c':lambda:caps('cav_caps_c',11,[(0,0,5.6,4.6,.10),(2.2,1.0,3.4,2.7,.22),(-1.9,1.2,2.3,2.,.2)],'b8c8c0',['5a3c7a','6a4a92','6a4a92','54408a','443878','3a3068','3a3068'],['bff8e8','6fe8d8','48c8c8','3a8ab0'],1.1,'glow'),
 'cav_roots_a':lambda:roots('cav_roots_a',2,7.,3.,9.,15),'cav_roots_b':lambda:roots('cav_roots_b',6,3.5,1.5,5.,9,glow='8ff0d8'),'cav_roots_c':lambda:roots('cav_roots_c',12,11.,8.,19.,20),
 'cav_lamp':lamp,'cav_sacs_a':lambda:sacs('cav_sacs_a',3,9),'cav_sacs_b':lambda:sacs('cav_sacs_b',7,5)}
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for n in(A or ALL): ALL[n]()
