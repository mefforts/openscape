"""The animals of the wide world. Every kind shares one set of thirteen joints, posed on the graphics card (shaders/beasts.gdshader); only where the joints sit differs.
Output: game/models/beasts.bin, one near and one far mesh each, in the same form as people.bin. A tint with green and blue at nought is each animal's own coat. They face -z."""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import json,struct,contextlib
JN=['body','neck','head','tail','flu','fll','fru','frl','hlu','hll','hru','hrl','neck2'];IX={n:i for i,n in enumerate(JN)}
A_=lambda v=.8:np.array([v,0.,0.]) # the coat
TAU=2*np.pi;lp=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
class Q(B):
    def __init__(s,seed,lo): super().__init__(seed);s.lo=lo;s.piv={}
    def T(s,pts,layer,tint,n=10,sq=1.,**k): # pts: (pos, rx, ry, joint or {joint: weight})
        if s.lo and len(pts)>4: pts=[pts[0],*pts[1:-1][::2],pts[-1]]
        W=[{IX[a]:v for a,v in (p[3].items() if isinstance(p[3],dict) else [(p[3],1.)])} for p in pts];s.loft([(p[0],p[1],p[2]) for p in pts],layer,tint,max(4,int(n*.5+.5)) if s.lo else n,wts=W,sq=sq,**k)
    @contextlib.contextmanager
    def on(s,bone):
        n0={k:len(v) for k,v in s.k.items()};yield
        for k,v in s.k.items():
            for d in v[n0.get(k,0):]: d['j']=np.zeros(d['p'].shape[:2]+(4,));d['j'][...,0]=IX[bone];d['w']=np.tile([1.,0,0,0],d['p'].shape[:2]+(1,))
    def tuft(s,p,d,L_,w,bone,tint,layer='fur',n=4): p=np.array(p,float);d=norm(np.array(d,float));s.T([(p,w,w*.6,bone),(p+d*L_*.5+[0,-.04*L_,0],w*.8,w*.5,bone),(p+d*L_,w*.08,w*.08,bone)],layer,tint,n)
    def eye(s,p,r,tint='1a1210',lid=None): # both sides
        for x in(-1,1):
            q=(p[0]*x,p[1],p[2])
            with s.on('head'):
                s.rock(q,(r*.62,r,r),'glassdark',tint,1,0,2,0)
                if not s.lo: s.rock((q[0]+x*r*.42,q[1]+r*.34,q[2]-r*.4),(r*.2,r*.24,r*.24),'paint','ffffff',1,0,2,0)
    def legs(s,x,zf,zh,top,knee,foot,r,hoof='2c2420',hl='leather',bend=.10,coat=None,sock=None,n=9,fat=1.):
        coat=A_(.74) if coat is None else coat;sock=A_(.5) if sock is None else sock
        for sd,q in(('l',-1),('r',1)):
            for f,z,b_ in(('f',zf,-1),('h',zh,1)):
                u,l=f+sd+'u'if 0 else f+('l' if q<0 else 'r')+'u',f+('l' if q<0 else 'r')+'l';kz=z+(bend*b_ if b_>0 else -bend*.25);s.piv[u]=(q*x,top,z);s.piv[l]=(q*x,knee,kz);rr=r*(1.18 if b_>0 else 1.)
                s.T([((q*x*.72,top+r*1.1,z),rr*1.15,rr*1.9*fat,'body'),((q*x,top-r*.2,z),rr*1.15,rr*1.7*fat,{'body':.35,u:.65}),((q*x,(top+knee)/2,z*.6+kz*.4),rr*.85,rr*1.05*fat,u),((q*x,knee,kz),rr*.62,rr*.70*fat,{u:.5,l:.5}),((q*x,(knee+foot)/2,kz*.75+z*.25),rr*.47,rr*.52*fat,l),((q*x,foot*1.3,z),rr*.55,rr*.6*fat,l),((q*x,foot*.9,z-.02),rr*.58,rr*.64*fat,l)],'fur',coat,n,tints=[coat,coat,coat,sock,sock,sock,sock])
                with s.on(l): s.loft([((q*x,0,z-foot*.35),rr*.80,rr*.95*fat),((q*x,foot*.6,z-foot*.12),rr*.72,rr*.84*fat),((q*x,foot*1.1,z),rr*.52,rr*.6*fat)],hl,hoof,5 if s.lo else 9)
    def ears(s,p,d,L_,w,tint,inner='d8a898'):
        for x in(-1,1):
            a=np.array((p[0]*x,p[1],p[2]),float);v=norm(np.array((d[0]*x,d[1],d[2]),float));s.T([(a,w*.6,w*.4,'head'),(a+v*L_*.45,w,w*.42,'head'),(a+v*L_,.004,.004,'head')],'fur',tint,6)
            if not s.lo: s.T([(a+v*L_*.12+[0,0,-w*.34],w*.35,w*.12,'head'),(a+v*L_*.5+[0,0,-w*.38],w*.6,w*.12,'head'),(a+v*L_*.86+[0,0,-w*.2],.004,.004,'head')],'fur',inner,5)
    def neck(s,pts,layer,tint,n=11,split=.5,**k): # pts from the chest up to the skull: (pos, rx, ry)
        m=len(pts);W=[]
        for i in range(m):
            t=i/(m-1);W.append({'body':1.} if t<.05 else {'body':1-t/.3,'neck':t/.3} if t<.3 else {'neck':1-(t-.3)/.4,'neck2':(t-.3)/.4} if t<.7 else {'neck2':1-(t-.7)/.3*.6,'head':(t-.7)/.3*.6})
        s.T([(*p,w) for p,w in zip(pts,W)],layer,tint,n,**k);s.piv.update(neck=pts[max(1,m//6)][0],neck2=pts[m//2][0],head=pts[-1][0])


from steeds import Sculpt,mix,V,pi,sin,cos
BODY='body';HEAD='head';N='neck';U='neck2';T='tail'
dark='271f33';ivory='ffedc9';clay='9f4831';mint='84fdd9';snow='e7faff';sea='13717b';pine='234f4b'
coat=A_();shade=A_(.43);high=A_(1.)
sides=(-1,1)
def done(s): # as tools/people.py packs a figure
    for d in s.k['s']: d.setdefault('j',np.zeros(d['p'].shape[:2]+(4,)));d.setdefault('w',np.tile([1.,0,0,0],d['p'].shape[:2]+(1,)))
    al={'s':s.k['s']};top=max(d['p'][...,1].max() for d in al['s']);s.bake_ao(al,8 if s.lo else 22,.18*top,True);g={q:np.concatenate([d[q].reshape(-1,d[q].shape[-1]) for d in al['s']]).astype('f4') for q in('p','n','uv','u2','c','j','w')}
    c=g['c'][:,:3];z=c<1e-6;slot=(z[:,1]&z[:,2]&~z[:,0]).astype(float);col=np.where(slot[:,None]>0,c.max(1)[:,None],c);j,w=g['j'],g['w'];o=np.argsort(-w,1)[:,:2];r=np.arange(len(w));ja,jb=j[r,o[:,0]],j[r,o[:,1]];wa,wb=w[r,o[:,0]],w[r,o[:,1]];wa=wa/(wa+wb)
    al=np.round(np.hstack([g['p'],norm(g['n']),g['uv'],g['u2'],np.clip(col,0,1),g['c'][:,3:4],np.stack([ja,np.where(wa>.999,ja,jb),wa,slot],1)]),4).astype('f4');u,inv=np.unique(al,axis=0,return_inverse=True);return u,inv.reshape(-1).astype('i4')
def graze(s,u): # how far the neck must bend for the mouth to reach the grass
    P={n:np.array(s.piv[n][1:],float) for n in('neck','neck2','head')};h=u[(u[:,14]==IX['head'])&(u[:,16]>.99)];nose=h[np.argmin(h[:,2]),1:3].astype(float)
    R=lambda a:np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    best=(9e9,0)
    for a in np.linspace(0,1.25,126):
        q=nose
        for n,e in(('head',max(1.4*a-1.0,0.)),('neck2',-.4*a),('neck',-a)): q=R(e)@(q-P[n])+P[n]
        best=min(best,(q[0],a))
        if q[0]<.05*s.piv['head'][1]: break
    return [round(float(best[1]),3),round(max(0.,float(best[0]-.04*s.piv['head'][1])),3)] # how far, and how much the neck must stretch besides
ORDER='puff moorback fleet frostelk dunehump cinderhog lanternback hillwalker tideling mirebuck prismback petalhart ironhorn duskmare sunstrider galecalf'.split() # as in scripts/beasts.gd; the animals themselves are in wild1.py and wild2.py
if __name__=='__main__':
    import wild1,wild2;F={f.__name__:f for f in wild1.ALL+wild2.ALL};ALL=[F[n] for n in ORDER];GR={f.__name__:wild2.grazing_limits for f in wild2.ALL}
    import meshbin;H=[];M=[]
    for k,f in enumerate(ALL):
        row=[]
        for lo in(False,True):
            s=Q(70+k,lo);f(s);u,i=done(s);piv=[[round(float(v),3) for v in s.piv.get(n,(0,s.piv['flu'][1],0))] for n in JN];H.append([f.__name__,piv,round(float(u[:,1].max()),2),GR.get(f.__name__,graze)(s,u)]);M.append((u,i));row.append(len(i)//3)
        print(f'{f.__name__:12s} near {row[0]:6d} far {row[1]:5d} tris, {H[-1][2]} m, bends {H[-1][3]}')
    k=ORDER.index('hillwalker');s=Q(70+k,False);s.midway=True;ALL[k](s);u,i=done(s);H.append(['hillwalker_mid',*H[2*k][1:]]);M.append((u,i));print('hillwalker, middle distance:',len(i)//3) # the last entry stands alone: the near one is too fine to be drawn beyond a hundred metres
    meshbin.write(GAME+'/models/beasts.bin',H,M)


