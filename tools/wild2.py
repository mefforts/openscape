"""Second migration. Run with background Blender. Y is height, -Z is forward."""
import os, sys, json, struct, types, importlib.util
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from math import sin,cos,pi
from kit import hexc,norm,GAME,SC
# This isolated art drop omits the mounts. Only the old Wild class needs Sculpt.
_stub='steeds' not in sys.modules and importlib.util.find_spec('steeds') is None
if _stub:
    m=types.ModuleType('steeds')
    m.Sculpt=object
    m.mix=m.V=None
    m.pi,m.sin,m.cos=pi,sin,cos
    sys.modules['steeds']=m
from beasts import Q,A_,IX,JN,done,graze
if _stub: del sys.modules['steeds']

B,N,U,H,T='body','neck','neck2','head','tail'
ink='151424'
bone='beaa83'
milk='b8a991'
sea='354544'
jade='657872'
foam='99a599'
gold='866d50'
arr=np.asarray
def blend(j,k,v): return (j,k,v)
def unit(v):return v/(v@v)**.5
def cross(a,b):
    x,y,z=a; i,j,k=b
    return np.array([y*k-z*j,z*i-x*k,x*j-y*i])
def dye(c):
    return A_(c) if isinstance(c,(float,int,np.floating)) else hexc(c)

# rows are x, y, z, two radii, optional joint blend. Ring frames are transported
# along horns and locks, or fixed for explicit anatomical sections.
class Carve:
    def __init__(a,s,name):
        a.name=name
        a.s=s;a.lo=s.lo
    def fine(a,j,rows,cols,k): # k rows for every one, along a smooth curve; what hangs between two joints is shared between them
        q=arr([[*p[:4],p[4] if len(p)>4 else p[3]] for p in rows]);m=len(q);e=np.concatenate([2*q[:1]-q[1:2],q,2*q[-1:]-q[-2:-1]]);out=[];oc=[]
        def joints(p): b=p[5] if len(p)>5 else j;return ({b[0]:1-b[2],b[1]:b[2]} if b[0]!=b[1] else {b[0]:1.}) if type(b)==tuple else {b:1.}
        for i in range(m-1):
            A,B_,C,D=e[i:i+4]
            for h in range(k):
                t=h/k;v=.5*(2*B_+(C-A)*t+(2*A-5*B_+4*C-D)*t*t+(3*B_-A-3*C+D)*t**3);v[3:]=np.clip(v[3:],np.minimum(B_,C)[3:]*.96,np.maximum(B_,C)[3:]*1.08)
                w={}
                for g,s_ in((joints(rows[i]),1-t),(joints(rows[i+1]),t)):
                    for x,y in g.items(): w[x]=w.get(x,0)+y*s_
                l=sorted(w.items(),key=lambda x:-x[1])[:2];l=l if len(l)>1 else [l[0],(l[0][0],0.)];out.append((*v,(l[0][0],l[1][0],l[1][1]/max(l[0][1]+l[1][1],1e-9))))
                if cols is not None: oc.append(dye(cols[i])*(1-t)+dye(cols[i+1])*t)
        out.append((*q[-1],rows[-1][5] if len(rows[-1])>5 else j));cols is not None and oc.append(dye(cols[-1]));return out,(oc if cols is not None else None)
    def tube(a,j,c,rows,n=7,axis=None,mat='fur',cols=None,paint=None,flat=.28,sq=1,e=0,first=None,warp=None):
        m=len(rows)
        D=np.array([p[:3] for p in rows],float)
        L=np.diff(D,axis=0)
        if isinstance(axis,str):
            v=arr(dict(y=[0,1,0],z=[0,0,1],x=[1,0,0])[axis],float)
            axis=v*np.sign((D[-1]-D[0])@v)
        dirs=norm(np.gradient(D,axis=0)) if axis is None else np.tile(unit(arr(axis,float)),(m,1))
        ph=np.arange(n)*2*pi/n
        shape=lambda p:np.sign(p)*np.abs(p)**sq
        cs=shape(np.cos(ph))[:,None];sn=shape(np.sin(ph))[:,None]
        X=arr(first,float) if first is not None else np.array([1.,0,0]) if abs(dirs[0,0])<.88 else np.array([0.,1,0])
        pts=[];ws=[];js=[]
        for p,d,o in zip(rows,dirs,D):
            X=unit(X-(X@d)*d);Y=cross(d,X)
            pts.append(o+X*p[3]*cs+Y*(p[4] if len(p)>4 else p[3])*sn)
            b=p[5] if len(p)>5 else j
            l,r,w=b if type(b)==tuple else (b,b,0)
            js.append((IX[l],IX[r],0,0));ws.append((1-w,w,0,0))
        P=np.array(pts)
        if warp:warp(P)
        big=max(max(p[3:5]) for p in rows);tint=None
        if a.name=='hillwalker' and not a.lo and not getattr(a.s,'midway',False) and big>.28: # one stands on this one, and sees its back from a metre away: the finished surface is drawn again, finer, along smooth curves both ways
            k,u=(4,3) if big>1.2 else (3,2) if big>.5 else (2,2);was=paint;m0,n0=P.shape[:2];tint=(k,u,m0,n0,was,None if cols is None else arr([dye(v) for v in cols]));cols=paint=None
            def spline(Q,k,ring): # k steps to each, along the first axis
                E=np.concatenate([Q[-1:],Q,Q[:2]]) if ring else np.concatenate([2*Q[:1]-Q[1:2],Q,2*Q[-1:]-Q[-2:-1]]);A,B_,C,D_=E[:-3],E[1:-2],E[2:-1],E[3:];o=[]
                for h in range(k): x=h/k;o.append(.5*(2*B_+(C-A)*x+(2*A-5*B_+4*C-D_)*x*x+(3*B_-A-3*C+D_)*x**3))
                R_=np.stack(o,1).reshape(-1,*Q.shape[1:]);return R_ if ring else np.concatenate([R_,Q[-1:]])
            P=spline(P,k,False);P=spline(P.transpose(1,0,2),u,True).transpose(1,0,2);rows,cols=a.fine(j,rows,cols,k);m,n=P.shape[:2]
            D=np.array([p[:3] for p in rows],float);L=np.diff(D,axis=0);js=[];ws=[];flat=.10 if big>1.2 else .2
            for p in rows: b=p[5] if len(p)>5 else j;l,r,w=b if type(b)==tuple else (b,b,0);js.append((IX[l],IX[r],0,0));ws.append((1-w,w,0,0))
            if mat in('mossrock','bark') and big>.5: # knolls and hollows, roots and furrows
                o=P.mean(1,keepdims=True);d=P-o;r=np.linalg.norm(d,axis=2,keepdims=True);z=P*(1.1 if mat=='mossrock' else 2.);h=(np.sin(z[...,0]*1.3+z[...,1]*.7)*np.sin(z[...,2]*1.1+z[...,0]*.5+1.)+.5*np.sin(z[...,0]*2.9+z[...,2]*2.3)*np.sin(z[...,1]*2.7+z[...,2]*1.9))[...,None];P=P+d/np.maximum(r,1e-6)*h*np.minimum(r*.055,.16)
        normal=norm(np.cross(np.roll(P,-1,1)-np.roll(P,1,1),np.gradient(P,axis=0)))
        # Keep a continuous seam in space but split it in UV.
        i,k=np.indices((m-1,n)).reshape(2,-1);I_,K_=i,k
        A=i*n+k;C=i*n+(k+1)%n
        faces=np.stack((A,C,C+n,A,C+n,A+n),1).reshape(-1,3)
        z=np.arange(n)
        caps=np.concatenate([np.stack([z*0+m*n,(z+1)%n,z],1),np.stack([z*0+m*n+1,z+(m-1)*n,(z+1)%n+(m-1)*n],1)])
        F=np.concatenate([faces,caps])
        R=np.minimum(F//n,m-1);R[-2*n:-n]=0
        V=np.concatenate([P.reshape(-1,3),D[[0,-1]]])[F]
        NN=normal.reshape(-1,3)[np.minimum(F,m*n-1)]
        fn=norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]))[:,None]
        NN=norm((1-flat)*NN+flat*fn);NN[-2*n:]=fn[-2*n:]
        length=np.r_[0,np.cumsum(np.linalg.norm(L,axis=1))]
        sc=SC[mat]
        uv=np.stack([F%n*(max(.25,2*pi*np.mean([p[3] for p in rows])/sc)/n),length[R]/sc],2)
        uv[:-2*n,1,0]=uv[:-2*n,0,0]+(uv[0,1,0]-uv[0,0,0])
        uv[:-2*n,2,0]=uv[:-2*n,0,0]+(np.arange(len(faces))%2==0)*uv[0,1,0]
        uv[-2*n:]=np.stack([V[-2*n:]@X,V[-2*n:]@Y],2)/sc
        colors=arr([dye(v) for v in cols])[R] if cols is not None else np.broadcast_to(dye(c),V.shape).copy()
        if paint:
            for row in range(m-1):
                for col in range(n):
                    v=paint(row,col,(col+.5)*2*pi/n)
                    if v is not None: colors[(row*n+col)*2:(row*n+col+1)*2]=dye(v)
        if tint: # colours run into each other, but never real ones into the marks (red alone) that stand for the animal's own coat
            k,u,m0,n0,was,rc=tint;slot=lambda q:(q[...,1]<1e-6)&(q[...,2]<1e-6);nf=2*(m-1)*n;fr=np.repeat(I_,2);fc=np.repeat(K_,2)
            base=dye(c) if rc is None else None;T=np.zeros((m0-1,n0,2,3)) # each square of the old carving: its colour at either end
            for y in range(m0-1):
                T[y]=base if rc is None else np.stack([rc[y],rc[y+1]] if slot(rc[y])==slot(rc[y+1]) else [rc[y]]*2)
                for x in range(n0):
                    v=was(y,x,(x+.5)*2*pi/n0) if was else None
                    if v is not None: T[y,x]=dye(v)
            y0=fr//k;x0=fc//u;kind=slot(T[y0,x0,0])[:,None];vr=F[:nf]//n;dx=(F[:nf]%n-fc[:,None]);dx=np.where(dx<0,dx+n,dx)+fc[:,None]
            gy=vr/k;gx=dx/u-.5;tot=np.zeros((nf,3,3));wt=np.zeros((nf,3,1))
            for cy in(-1,0):
                for cx in(0,1):
                    yy=np.floor(gy+.5).astype(int)+cy;xx=np.floor(gx).astype(int)+cx;wy=1-np.abs(gy-(yy+.5));wx=1-np.abs(gx-xx);yc=np.clip(yy,0,m0-2);xc=xx%n0
                    e0=np.clip(gy-yc,0,1)[...,None];q=T[yc,xc,0]*(1-e0)+T[yc,xc,1]*e0;w=(np.clip(wy,0,1)*np.clip(wx,0,1)*(slot(T[yc,xc,0])==kind))[...,None];tot+=q*w;wt+=w
            own=T[y0,x0,0][:,None];colors[:nf]=np.where(wt>1e-4,tot/np.maximum(wt,1e-4),own)
            colors[nf:nf+n]=T[0,0,0];colors[nf+n:]=T[-1,0,1]
        a.s.tri(V,NN,uv,mat,colors,emit=e,J=arr(js)[R],W=arr(ws)[R])
    def bud(a,j,c,o,s,n=7,m=4,mat='fur',e=0,sq=1):
        x,y,z=o;w,h,d=s
        a.tube(j,c,[(x,y+h*sin(f),z,w*cos(f),d*cos(f)) for f in np.linspace(-1.36,1.36,m)],n,'y',mat,sq=sq,e=e)
    def lock(a,j,c,p,v,w,tip=None,arc=None,thin=.54,n=5,first=None,mat='fur',flat=.4):
        p=arr(p);v=arr(v)
        if arc is None:arc=(0,w*.42,0)
        rows=[(*(p+t*v+b*arr(arc)),max(.00034,r*w),max(.00031,thin*r*w)) for t,b,r in [(0,0,.53),(.32,.83,1),(.67,.79,.67),(1,0,.035)]]
        if a.lo: rows=[rows[i] for i in (0,1,3)];n=3
        a.tube(j,c,rows,n,mat=mat,cols=None if tip is None else [c]*(len(rows)-2)+[tip]*2,first=first,flat=flat)
    def horn(a,rows,c,end,rings=0,n=9,mat='leather',j=H,far=None):
        if a.lo:
            a.tube(j,c,[rows[k] for k in (far or [0,len(rows)//2,-1])],4 if n>7 else 3,mat=mat,flat=.7,paint=lambda i,k,t:end if i==len(far or [0,1,2])-2 else c)
            return
        a.tube(j,c,rows,n,mat=mat,flat=.61,cols=[c]*(len(rows)-2)+[end,end])
        for i in range(rings):
            f=(i+.38)*min(.58,(len(rows)-1.5)/rings)
            u=int(f);p=np.array(rows[u]);d=arr(rows[u+1])-p
            v=p+(f-u)*d;h=.14*v[3]/np.linalg.norm(d[:3])
            a.tube(j,c,[(*(v+t*h*d)[:3],*(r*(v+t*h*d)[3:])) for t,r in [(-1,.99),(-.34,1.115),(.39,1.1),(1,.98)]],n,axis=d[:3],mat=mat,cols=[c,c,hexc(c)*1.42,c],flat=.56)
    def trunk(a,sections,far,belly,mat='fur',pattern=None):
        # longitudinal stations: z, keel, spine, half-width
        a.sections=sections;a.belly=belly;a.mat=mat
        rows=[(0,(h+l)/2,z,w,(h-l)/2) for z,l,h,w in sections]
        a.s.piv[B]=(0,rows[3][1],0)
        def paint(i,k,t):
            if pattern and not a.lo:
                v=pattern(i,k,t)
                if v is not None:return v
            return belly if sin(t)<-.78 else .94 if sin(t)<-.35 else .64 if sin(t)<.32 else .409 if sin(t)<.8 else .218
        # Press in the paralumbar fossa and model individual ribs and ventral sag.
        m=len(rows)
        def cage(P):
            x,y,z=P.transpose(2,0,1)
            m=len(P);f=np.linspace(0,1,m)[:,None];a0=np.arange(P.shape[1])*2*pi/P.shape[1]
            v=np.sin(a0)
            y-=np.ptp(y)*.093*np.exp(-((f-.405)/.236)**2)*np.maximum(-v,0)**2
            x*=1-.126*np.exp(-((f-.68)/.107)**2-((v-.27)/.58)**2)
            x*=1+.079*np.exp(-((f-.391)/.197)**2-((v+.17)/.671)**2)
            z+=np.ptp(z)*.033*np.exp(-((f-.54)/.24)**2)*v
        a.tube(B,.8,[rows[i] for i in far] if a.lo else rows,8 if a.lo else 20,'z',mat,paint=paint,sq=.94,flat=.105,warp=None if a.lo else cage)
        if a.lo or a.name in ('hillwalker','prismback'):return
        for q in (-1,1):
            with a.s.at(k=(q,1,1)):
                for f in [.417,.483,.546,.604]:
                    z=sections[0][0]+f*(sections[-1][0]-sections[0][0])
                    l,h,w=[np.interp(z,[o[0] for o in sections],[o[k] for o in sections]) for k in [1,2,3]]
                    line=[]
                    for t,r in [(.783,.05),(.529,.124),(.126,.154),(-.247,.131),(-.576,.101),(-.893,.032)]:
                        line.append((w*cos(t)*(.922+.027*sin(f*6)),(l+h)/2+.5*(h-l)*sin(t),z+w*(.29*sin(t)-.183*cos(t)),w*r,w*r*1.78))
                    a.tube(B,.571,line,6,'y',mat,flat=.091)
                # Short raised, pale scars over the back ribs
                z,l,h,w=sections[m//2]
                for k in range(2 if q>0 else 3):
                    a.lock(B,hexc(belly)*.61,(w*.739,(l+h)*.5+w*(.49-.15*k),z-w*(.74-.14*k)),(w*.294,-w*(.966-.114*k),w*.604),.033*w,arc=(.162*w,0,0),n=4)
    def neck(a,rows,axis,pattern=None):
        js=[B,blend(B,N,.18),blend(B,N,.63),N,blend(N,U,.23),blend(N,U,.68),U,blend(U,H,.22),blend(U,H,.74)]
        a.neckrows=[(0,*p,j) for p,j in zip(rows,js)]
        for j,i in zip([N,U,H],[1,5,8]):a.s.piv[j]=a.neckrows[i][:3]
        def paint(i,k,t):
            if pattern and not a.lo:
                v=pattern(i,k,t)
                if v is not None:return v
            return a.belly if sin(t)>.78 else .778 if sin(t)>.22 else .539 if sin(t)>-.55 else .288
        a.tube(N,.7,[a.neckrows[i] for i in [0,2,4,6,8]] if a.lo else a.neckrows,6 if a.lo else 16,(0,*axis),a.mat,paint=paint,flat=.18)

        if a.lo:return
        a.neckmesh=a.s.k["s"][-1]
        # The weight of the skin collects at the base of the neck. Bind each
        # edge of the dewlap to the same two influences as that section.
        if a.name in ('sunstrider','ironhorn','mirebuck','tideling'):
            g=.871 if a.name in ('ironhorn','mirebuck') else .824
            for side in [-1,1]:
                flap=[]
                for i,(x,y,z,w,d,j) in enumerate(a.neckrows):
                    dy,dz=axis
                    sag=g*(.76+.403*sin(pi*i/7)+.079*sin(i*3)) if i not in (0,8) else .63
                    flap.append((w*.159*side,y+dz*d*sag,z-dy*d*sag,w*.187,d*(.33+.089*sin(i*1.81)),j))
                a.tube(N,hexc(a.belly)*.686,flap,7,(0,*axis),a.mat,flat=.16)
    def tail(a,rows,c=.6,end=.24):
        a.s.piv[T]=rows[0][:3]
        pts=[(*p[:4],p[4] if len(p)>4 else p[3],B if not i else blend(B,T,.78) if i==1 else T) for i,p in enumerate(rows)]
        if a.lo:pts=[pts[i] for i in [0,len(pts)//2,-1]]
        a.tube(T,c,pts,4 if a.lo else 9,mat=a.mat,cols=[c]*(len(pts)-2)+[end,end])
    def legs(a,front,rear,sock,hoof,kind='cleft',bulk=1,far=4):
        # Each species supplies independent fore & hind limb landmarks.
        for side,q in zip('lr',[-1,1]):
            for hind,(x,z,top,knee,r,kz,base,deep,wide) in enumerate([front,rear]):
                j='fh'[hind]+side;u=j+'u';l=j+'l'
                a.s.piv[u]=(q*x,top,z);a.s.piv[l]=(q*x,knee,kz)
                d=top-knee
                high=np.interp(z,[p[0] for p in a.sections],[p[2] for p in a.sections])
                h=high-top
                rows=[]
                for y,zz,xx,w,b,joint in [
                    (top+.88*h,z+(.1 if hind else .74)*r,.56,.42,.77,B),
                    (top+.72*h,z+(.35 if hind else .58)*r,.84,1.01,1.38,B),
                    (top+.41*h,z+(.34 if hind else -.06)*r,.98,1.23,1.69,blend(B,u,.13)),
                    (top+.12*h,z,1,1.27,1.78,blend(B,u,.36)),
                    (top-.18*d,z+(-.47 if hind else .31)*r,1,1.13,1.55,blend(B,u,.73)),
                    (top-.37*d,z+(-.75 if hind else .58)*r,1,.95,1.29,blend(B,u,.95)),
                    (top-.54*d,z+(-.47 if hind else .32)*r,1,.78,1.02,u),
                    (top-.78*d,kz+(-.68 if hind else .13)*r,1,.52,.67,u),
                    (knee+.11*d,kz-.13*r,1,.54,.59,blend(u,l,.14)),
                    (knee,kz+.07*r,1,.62,.75,blend(u,l,.49)),
                    (knee*.898,kz+.055*r,1,.55,.61,blend(u,l,.85)),
                    (knee*.78,kz*.77+base*.23,1,.405,.49,l),
                    (knee*.54,kz*.33+base*.67+.14*r,1,.365,.429,l),
                    (min(knee*.46,r*1.95),base+.22*r,1,.49,.56,l),
                    (min(knee*.39,r*1.62),base+.23*r,1,.62,.68,l),
                    (min(knee*.315,r*1.27),base+.09*r,1,.45,.465,l),
                    (.72*r,base-.09*r,1,.47,.53,l)]:
                    t=min(1,len(rows)/9)
                    if len(rows) in [8,9,10] and bulk>1.3:
                        w*=.94;b*=.92
                    rows.append((q*x*xx,y,zz,w*r*(wide*(1-t)+bulk*t),b*r*(deep*(1-t)+bulk*t),joint))
                if a.lo:
                    if a.name=='hillwalker':
                        for i,g in [(9,1.31),(12,2.21),(15,1.991)]:
                            xx,yy,zz,w,b,jj=rows[i]
                            rows[i]=(xx,yy,zz,w*g,b*g,jj)
                    p=[rows[k] for k in [1,3,5,9,12,15]]+[(q*x,0,base-.29*r,.87*r*bulk,1.03*r*bulk,l)]
                    a.tube(u,.72,p,far,'y',a.mat,cols=[.52,.75,.77,sock,sock,sock,hoof],sq=.76)
                    continue
                # A twisting lateral ridge runs from scapula to elbow, or hip to stifle.
                def muscle(i,k,t):
                    outer=cos(t)*q
                    if i<7:
                        return .51 if sin(t)<-.71 else (.93 if sin(t)>.28 else .734) if outer>.29 else .689
                    if i==7:return sock if sin(t)>.41 else .43
                    if i==8:return hexc(sock)*1.33 if cos(t*4)<.1 else .349
                    return hexc(sock)*(.695+.214*sin(i*1.67+k*.55)+.132*cos(t*3))
                def flex(P):
                    X,Y,Z=P.transpose(2,0,1)
                    g=np.linspace(0,1,len(rows))[:,None]
                    outer=np.maximum(0,np.cos(np.arange(10)*2*pi/10)*q)
                    f=np.sin(np.arange(10)*2*pi/10)
                    X+=q*r*outer*(.266*np.exp(-((g-.211)/.133)**2-((f+.51-2*g)/.44)**2)-.091*np.exp(-((g-.381)/.146)**2-((f-.49)/.317)**2))
                    if a.name=='hillwalker':
                        factor=1+np.interp(g,[0,.38,.57,.742,.831,1],[0,.13,.246,.975,.524,.511])
                        X[:]=q*x+(X-q*x)*factor
                        Z[:]=Z.mean(1)[:,None]+(Z-Z.mean(1)[:,None])*factor
                a.tube(u,.72,rows,10,'y',a.mat,sq=.91,flat=.115,paint=muscle,warp=flex)
                if a.name=='hillwalker':
                    for k in [3,6,10,12]:
                        xx,y,zz,w,b,jj=rows[k]
                        dx=r*(1.43 if k<6 else 1.046)
                        f0=.88+.27*sin(1.7*k+q+hind)
                        zz+=r*.41*sin(k+hind*2+q)
                        a.tube(jj,'555249',[(xx+dx*q*(.838+.151*cos(2*k)),y+r*t*f0,zz+r*(.51*cos(k)+t*.383),r*f*f0,r*f*1.521*f0) for t,f in [(-.76,.18),(-.29,.605),(.387,.522),(.61,.267)]],6,'y','mossrock',sq=.61,flat=.788,cols=['413f39','5e594e','696556','898164'])
                    # Fold fine fissures into the load-bearing sole itself. Each
                    # groove shares its vertices with both banks of hide.
                    def split(P):
                        for i,ring in enumerate(P):
                            for k in range(len(ring)):
                                off=k%4
                                phi=2*pi*(k//4)/6+(.0,.421,.524,.62)[off]+.081*sin(i*3+k//4+q)
                                scale=.874 if off==2 and i not in (0,5) else 1
                                ring[k]=foot[i][:3]+arr([cos(phi)*foot[i][3],0,-sin(phi)*foot[i][4]])*scale
                    R=r*bulk
                    foot=[(q*x,r*y,base+R*dz,R*w,R*d) for y,dz,w,d in [(0,.014,.938,.914),(.23,.046,1.03,.963),(.641,.109,1,.941),(1.05,.131,.917,.896),(1.331,.137,.868,.857),(1.919,.068,.789,.827)]]
                    a.tube(l,sock,foot,24,'y','skin',warp=split,flat=.26,paint=lambda i,k,t:'332f27' if k%4 in (1,2) and i!=4 else hexc(sock)*(.866+.074*i))
                if a.name in ('ironhorn','mirebuck','sunstrider','tideling','prismback','duskmare'):
                    # Compression fold above the elbow, taut over the hock
                    for k in ([6] if a.name in ('duskmare','mirebuck') else [5,6]):
                        xx,y,zz,w,b,jj=rows[k]
                        a.tube(jj,.435,[(xx+q*w*t,y+r*v,zz+b*z0,w*g,b*g) for t,v,z0,g in [(.44,.26,-.36,.042),(.917,.11,-.129,.121),(.967,0,.237,.157),(.719,-.016,.59,.126),(.461,.129,.739,.064)]],4,'z',a.mat,flat=.127)
                if bulk<1.5:
                    for band in (-1,1):
                        line=[]
                        for k in range(1,8):
                            x1,y,z1,w,b,j1=rows[k]
                            f=band*.412+(k-4)*(.085 if hind else -.12)
                            g=(.078,.285,.416,.405,.34,.193,.039)[k-1]
                            line.append((x1+q*w*.812*cos(f),y,z1+b*sin(f),w*g*.764,b*g*1.204,j1))
                        a.tube(u,.693 if band<0 else .845,line,6,'y',a.mat,flat=.23)
                # Hind tendon descending from the point of the hock
                if hind and a.name!='hillwalker':
                    a.tube(l,sock,[(xx+q*w*.309,y,zz+b*.814,w*.31,b*.315,jj) for xx,y,zz,w,b,jj in rows[8:14]],6,'y',a.mat)
                if a.name in ('galecalf','mirebuck','duskmare','sunstrider'):
                    for idx in range(2 if a.name in ('duskmare','galecalf') else 3):
                        f=.5+idx*.451
                        a.lock(l,sock,(q*(x+r*.381*cos(f)),knee*.959,kz+r*.396*sin(f)),(q*r*.247,-r*(1.819+.571*cos(idx*4+q)),r*(.312+.199*idx)),r*.264,first=(0,0,1),n=4)
                # Splayed digits, bearing rim, coronet and a rear spur.
                R=r*bulk
                count={'horse':1,'pad':3,'claw':3}.get(kind,2)
                for b in np.arange(count)-(count-1)*.5:
                    w=1.7/count
                    foot=[(q*x+R*b*w*dx,r*yy,base+R*(dz*(.774 if count==3 else 1)+.20*abs(b)),ww*R*w,dd*R*(.81 if count==3 else 1)) for dx,yy,dz,ww,dd in [
                        (1,0,-.34,.47,.87),(1.04,.13,-.39,.503,.951),(1.015,.26,-.36,.52,.92),(.79,.73,-.205,.465,.755),(.54,1.02,-.07,.38,.54)]]
                    if a.name=='hillwalker':
                        foot=[(xx,yy,zz-.342*R,ww*1.13,dd) for xx,yy,zz,ww,dd in foot]
                        hoof='746958'
                    a.tube(l,hoof,foot,7 if count>1 else 11,'y','leather',sq=.69,cols=[ink,hoof,hexc(hoof)*1.45,hoof,sock])
                    if kind=='claw':
                        a.lock(l,'807970',foot[3][:3],(b*.1*R,-.68*r,-1.18*R),.259*R,bone,n=6,mat='leather')
                a.tube(l,sock,[(q*x,r*y,base+R*dz,R*w,R*d) for y,dz,w,d in [(.63,-.1,.652,.674),(.86,-.06,.683,.727),(1.13,0,.54,.59)]],10,'y',a.mat)
                a.lock(l,sock,(q*x,1.78*r,base+.408*R),(q*.14*R,-.71*r,.381*R),.26*R,hoof)
                # long ridge over the extensor tendon
                a.tube(l,sock,[(x1,y,z1-b*.88,w*.38,b*.22) for x1,y,z1,w,b,_ in rows[11:15]],6,'y',a.mat)

    def skull(a,width,length,profile,jaw,orbit,nostril,ear,hide,chin,skin,crest,box=.8):
        # In the local skull frame, depth is a fraction of length. All other
        # measurements in half breadths. Separate mandible and cranial vault.
        s=a.s
        L=length/width
        def path(rows):
            return [(0,(b+t)*.5,-f*L,r,(t-b)*.5) for f,r,b,t in rows]
        def surface(f,t):
            w,b,h=[np.interp(f,*[np.array(profile)[:,i] for i in (0,k)]) for k in (1,2,3)]
            return np.array([w*max(0,cos(t))**box,(b+h+(h-b)*np.sign(t)*abs(sin(t))**box)*.5,-f*L])
        ef,et,r,tilt=orbit
        eye=surface(ef,et)
        with s.at(s.piv[H],k=width):
            if a.lo:
                a.tube(H,hide,[path(profile)[i] for i in [0,2,4,6,-3,-1]],6,'z',a.mat,sq=box)
                a.tube(H,chin,[(x,y+.12,z,w,b+.21) for x,y,z,w,b in [path(jaw)[i] for i in [1,3,-2]]],4,'z',a.mat)
            else:
                # Soft temporal fossa, flat side to the bridge. Keep underside dull.
                def vault(P):
                    x,y,z=P.transpose(2,0,1)
                    x*=1-.115*np.exp(-((z-eye[2])/.32)**2-((y-eye[1])/.29)**2)
                    if nostril:
                        f,t,w,h,ang,yaw=nostril
                        px,py,pz=surface(f,t)
                        x*=1-.213*np.exp(-((y-py)/(h*1.41))**2-((z-pz)/w)**2)
                    x*=1-.08*np.exp(-((z+L*.585)/.37)**2-((y-eye[1]+.51)/.38)**2)
                def zones(i,k,t):
                    if i>=len(profile)-3:return hexc(skin)*(.896+.109*cos(t*2)-.169*sin(t))
                    if sin(t)>.77:return chin
                    if sin(t)<-.72:return hexc(crest)*.61 if a.name in ("hillwalker","tideling","sunstrider","galecalf") else hide
                f,w,b,h=profile[-1]
                mid=(b+h)*.5
                pad=path(profile)+[(0,mid-.043,-f*L-w*.131,w*.753,(h-b)*.387),(0,mid-.069,-f*L-w*.215,w*.096,(h-b)*.052)]
                a.tube(H,hide,pad,20,'z','skin' if a.name in ('tideling','galecalf') else a.mat,sq=box,paint=zones,flat=.115,warp=vault)
                a.s.k['s'][-1]['c'][-20:,:,:3]=hexc(skin)*.908
                a.tube(H,chin,path(jaw),12,'z',a.mat,sq=.74,flat=.12,cols=[hide,hide,hide,chin,chin,chin,skin,skin])
            for q in (-1,1):
                with s.at(k=(q,1,1)):
                    if ear:
                        dx,dy,dz,w,curl=ear
                        root=surface(.015,.47)*[.79,1,1]
                        seq=[(0,.44),(.24,.81),(.44,1),(.69,.87),(.87,.53),(1,.067)]
                        if a.lo:seq=seq[::2]+[seq[-1]]
                        a.tube(H,hide,[(*(root+[f*dx,dy*f+curl*sin(pi*f),dz*f]),g*w,g*w*.39) for f,g in seq],3 if a.lo else 9,first=[-dy,dx,0],cols=[hide]*(len(seq)-2)+[crest,skin],paint=lambda i,k,t:'624d42' if not a.lo and i in (1,2,3) and sin(t)<-.55 else None)
                    if a.lo:continue
                    # Masseter flares below the zygomatic arch, fades into the angle of the jaw.
                    def ridge(seq,c,n=7,flat=.16):
                        a.tube(H,c,[(*(surface(f,t)+[x,y,0]),w,d) for f,t,x,y,w,d in seq],n,'z',a.mat,flat=flat)
                    ridge([(-.09,-.23,-.22,0,.11,.24),(.023,-.32,-.165,-.06,.255,.481),(.16,-.4,-.126,-.067,.265,.458),(.28,-.47,-.09,0,.18,.319),(.423,-.39,-.064,.028,.117,.19),(.51,-.32,-.11,0,.046,.07)],hide,10)
                    if a.name not in ("prismback","galecalf","ironhorn"):ridge([(-.04,-.04,-.097,0,.13,.113),(.13,-.06,-.174,0,.278,.317),(.27,-.096,-.174,0,.265,.306),(.43,-.22,-.167,0,.218,.201),(.58,-.37,-.147,0,.073,.096)],hide,7,.233)
                    # Supraorbital shelf and lower orbital bone. Dark wet globe between them.
                    ex,ey,ez=eye
                    for side in (-1,1):
                        seq=[]
                        for t,g in [(-1.03,.34),(-.58,.937),(-.21,1),(.03,.942),(.19,.829),(.39,.246)]:
                            f=ef+t/L
                            h=ey+side*(.081+.089*g)-t*tilt+side*.059*cos(6*t)+(.125 if side==1 else -.043)*max(0,-t-.21)
                            x=surface(f,et+side*.16)[0]
                            seq.append((x-.24+.103*g,h,-f*L,.074+g*(.196 if side>0 else .126),(.203 if side>0 else .168)*g))
                        if side<0 and a.name in ('tideling','prismback','mirebuck','galecalf'):continue
                        if side<0:
                            seq=[(x-.09,h-.064,z,b*1.367,d*1.391) for x,h,z,b,d in seq[1:]]
                        a.tube(H,hide,seq,7,'z',a.mat,flat=.142)
                    a.bud(H,'211c18',eye-[.065,0,0],(.105,r*1.08,r*1.5),8,4,'leather')
                    a.bud(H,'100f0e',eye+[.006,.003,-.014],(.045,r*.76,r*1.12),8,4,'paint')
                    a.bud(H,'ab9771',eye+[.043,.019,-.026],(.011,.009,.011),5,3,'paint')
                    # A shallow, heavy fold over the top of the globe
                    a.tube(H,hide,[(*(eye+r*arr([x,y,z])),r*h,r*g) for x,y,z,h,g in [(-1.42,1.34,2.06,.57,.58),(-.43,.95,1.074,.82,.56),(-.275,.79,-.14,.931,.524),(-.69,.643,-1.06,.722,.52),(-1.823,.34,-1.91,.567,.271)]],6,'z',a.mat,flat=.16)
                    if nostril:
                        f,t,w,h,angle,yaw=nostril
                        p=surface(f,t)
                        out=unit(np.array([1.,.22*t,-yaw]))
                        tang=unit(cross(out,[0,1,0]))
                        X=tang*cos(angle)+cross(out,tang)*sin(angle)
                        # Rolled alar wing turns IN towards the nasal cavity.
                        rows=[(*(p+out*x+X*off*w),w*k,h*g) for x,k,g,off in [(-.148,1,1,0),(-.012,1.42,1.76,0),(.063,1.116,1.32,0),(.068,.891,.94,-.06),(.031,.759,.717,-.09),(.012,.547,.511,-.1)]]
                        def ala(P):
                            for i,ring in enumerate(P):
                                u=(ring-p)@X/w
                                ring+=((.021*u-.014*u*u)[:,None]*out+.29*h*(u*u)[:,None]*cross(out,X))
                        a.tube(H,skin,rows,12,out,'leather',first=X,warp=ala,flat=.18,cols=[hide,skin,hexc(skin)*1.33,'362c25','120f0e','15110f'])
                        # Fold of hide running back from the wing.
                        ridge([(f-.31,t-.31,-.098,0,.05,.067),(f-.213,t-.28,-.038,0,.074,.121),(f-.091,t-.191,-.021,0,.093,.11),(f,t-.09,-.062,0,.07,.058)],skin)
                    for k in range(3 if a.name in ("hillwalker","galecalf","ironhorn","mirebuck") else 0):
                        f=ef-.13+k*.041
                        ridge([(f-.073,.21,-.09,0,.028,.022),(f,.47,-.013,0,.046,.046),(f+.046,.74,-.035,0,.041,.054),(f+.084,1.12,-.081,0,.038,.031)],crest,5)

    def ruff(a,colors,length,w,front=True,indices=(2,3,4,5,6),count=3):
        if a.lo:return
        rnd=a.s.r.uniform
        for i in indices:
            x,y,z,r,d,j=a.neckrows[i]
            for k in range(count):
                f=(k+rnd(.12,.85))*1.44/count
                sign=-1 if front else 1
                p=(r*sin(f)*.86,y,z+sign*d*cos(f)*.75)
                a.lock(j,colors[0],p,(w*(.35+sin(f)),-length*rnd(.57,1.28),w*rnd(.43,1.81)),w*rnd(.73,1.41),colors[1],arc=(w*.21,0,sign*w*.54),first=[cos(f),0,-sign*sin(f)])

def tideling(s):
    a=Carve(s,"tideling");t=a.tube
    coral='824738';peach='b8835f'
    a.trunk([(-.613,1.054,1.207,.072),(-.566,.977,1.277,.125),(-.479,.893,1.334,.157),(-.374,.866,1.369,.176),(-.256,.872,1.345,.187),(-.13,.897,1.325,.181),(.024,.946,1.308,.152),(.181,1.004,1.321,.137),(.322,1.007,1.349,.161),(.428,.96,1.353,.169),(.551,1.019,1.318,.126),(.607,1.15,1.234,.061)],[0,2,4,7,9,11],foam,'skin')
    a.legs((.111,-.392,.998,.517,.052,-.414,-.408,1.37,1.14),(.112,.399,1.044,.493,.061,.484,.402,1.36,1.07),sea,'304255')
    a.neck([(1.108,-.325,.163,.213),(1.16,-.427,.158,.232),(1.219,-.526,.14,.211),(1.294,-.611,.119,.17),(1.393,-.684,.099,.144),(1.495,-.728,.084,.121),(1.597,-.738,.077,.112),(1.669,-.766,.089,.113),(1.705,-.817,.098,.089)],(.82,-.64))
    a.tail([(0,1.243,.526,.057),(0,1.207,.642,.048),(0,1.203,.758,.04),(0,1.257,.871,.031),(0,1.333,.945,.019)],.48,sea)
    # Saiga, inflated nasal arch ending in down-turned vents.
    a.skull(.119,.397,
        [(-.32,.44,-.47,.55),(-.15,.813,-.826,.962),(.041,1,-1.043,1.111),(.201,.969,-1.082,.981),(.334,.887,-1.087,.685),(.47,.716,-1.126,.334),(.61,.539,-1.218,.227),(.745,.626,-1.312,.171),(.84,.669,-1.444,.043),(.937,.613,-1.588,-.293),(1,.539,-1.737,-.823),(1.018,.346,-1.632,-1.134)],
        [(-.16,.35,-.86,-.39),(-.016,.771,-1.234,-.459),(.159,.845,-1.397,-.761),(.32,.611,-1.395,-.978),(.568,.373,-1.454,-1.196),(.736,.498,-1.618,-1.296),(.854,.501,-1.657,-1.389),(.933,.391,-1.602,-1.498)],
        (.329,.286,.092,.121),(.954,-.4,.272,.131,1.013,.749),(1.317,.23,1.53,.404,.179),.526,foam,'475551','778379')
    for q in (-1,1):
        with s.at(k=(q,1,1)):
            a.horn([(.061,1.787,-.819,.044),(.081,1.849,-.792,.042),(.119,1.901,-.731,.035),(.198,1.92,-.678,.029),(.256,1.96,-.658,.032),(.278,2.062,-.678,.022),(.322,2.125,-.742,.014),(.323,2.185,-.793,.008)],coral,peach,3,8,far=[0,2,4,5,7])
            for i,(x,y,z,dx,dy,dz) in enumerate([(.113,1.895,-.742,.022,.16,-.131),(.2,1.924,-.678,.036,.144,-.131),(.274,2.022,-.665,.078,.119,.047),(.103,1.953,-.811,-.05,.076,-.065),(.259,1.975,-.663,.071,.068,.057),(.292,2.09,-.704,-.035,.06,-.083)]):
                if s.lo and i>1:continue
                r=.024 if i<3 else .014
                a.horn([(x,y,z,r),(x-.013,y+dy*.344,z+dz*.52,r*.84),(x+dx*.76,y+.76*dy,z+dz,r*.66),(x+dx,y+dy,z+dz,r*.54)],coral,peach,n=6)
                if not s.lo:a.bud(H,'b98e6c',(x+dx,y+dy,z+dz),[r*.72]*3,6,3)
            a.lock(T,sea,(0,1.233,.799),(.169,.121,.397),.087,coral,arc=(.016,.053,0),thin=.32)
            if s.lo:continue
            a.ruff((foam,'798477'),.223,.047,count=2)
            for i in range(10):
                z=-.433+i*.099+.017*cos(i*5+q)
                w=np.interp(z,[v[0] for v in a.sections],[v[3] for v in a.sections])
                y=1.156+.056*cos(7*z)
                a.lock(B,sea,(w*.841,y,z),(.029,-.161+.053*sin(i*1.96),.163),.032,jade,arc=(.017,0,0),first=[0,1,1])
            for i in range(3):
                a.lock(H,sea,(.083,1.633-i*.023,-.912),(.092,-.064+.012*i,.203-i*.031),.033,peach)
                a.lock(T,jade,(.007,1.258,.845),(.079-i*.033,.158+i*.033,.206),.039,foam)
    for i in ([2,4,6] if s.lo else range(1,8)):
        x,y,z,r,d,j=a.neckrows[i]
        L=.26+.138*sin(i*.54)+.056*sin(2.33*i)
        a.lock(j,sea,(0,y,z+d*.34),(0,.189+.049*sin(i*1.16),L),.132 if s.lo else .088,foam,thin=.24,first=[0,1,0],arc=(0,.086,.016))
        if not s.lo:
            t(j,sea,[(0,y,z,.022),(0,y+.165,z+L*.39,.023),(0,y+.215+.046*sin(i*1.16),z+L*.79,.014),(0,y+.209+.049*sin(i*1.16),z+L+.04,.003)],6,cols=[sea,jade,coral,peach])

def duskmare(s):
    a=Carve(s,"duskmare")
    night='242225';violet='4c4457';mist='777481';lilac='756e7a'
    a.trunk([(-.822,1.065,1.267,.085),(-.762,.958,1.345,.151),(-.68,.893,1.45,.205),(-.524,.855,1.531,.232),(-.412,.854,1.563,.224),(-.303,.868,1.53,.237),(-.17,.878,1.488,.253),(.026,.909,1.469,.246),(.21,.97,1.486,.21),(.347,1.017,1.517,.185),(.508,1.004,1.548,.212),(.664,.951,1.563,.232),(.796,.986,1.518,.208),(.905,1.077,1.416,.156),(.942,1.176,1.312,.076)],[0,2,4,7,9,11,13,14],'544e51')
    a.legs((.143,-.531,1.044,.538,.076,-.555,-.556,1.49,1.03),(.146,.631,1.112,.555,.091,.765,.695,1.47,1.15),night,'4a403c','horse',far=5)
    a.neck([(1.192,-.416,.195,.268),(1.281,-.539,.214,.302),(1.366,-.63,.197,.284),(1.482,-.716,.164,.249),(1.605,-.791,.143,.216),(1.746,-.853,.128,.191),(1.879,-.92,.111,.158),(1.953,-1.004,.12,.129),(1.962,-1.094,.119,.103)],(.838,-.614))
    # Equine ramus, concave diastema, long nasal bone and mobile upper lip.
    a.skull(.139,.457,
        [(-.31,.391,-.412,.448),(-.167,.796,-1.051,1.004),(.012,.939,-1.668,1.184),(.137,1,-1.983,1.029),(.25,.943,-2.068,.698),(.394,.802,-2.115,.177),(.503,.656,-2.23,-.187),(.644,.54,-2.397,-.693),(.769,.592,-2.698,-1.123),(.869,.734,-2.954,-1.497),(.969,.726,-3.191,-1.923),(1.04,.624,-3.289,-2.294),(1.068,.501,-3.191,-2.57)],
        [(-.186,.435,-1.432,-.486),(-.049,.867,-1.965,-.819),(.104,.979,-2.288,-1.261),(.241,.871,-2.409,-1.861),(.478,.488,-2.673,-2.149),(.67,.439,-3.006,-2.418),(.814,.604,-3.539,-2.731),(.968,.507,-3.509,-3.092)],
        (.269,.331,.081,.203),(.916,.179,.371,.213,.988,.551),(.347,1.507,.378,.317,.101),.618,'474044','3e393b','504a4e',.892)
    a.tail([(0,1.381,.818,.083),(0,1.351,1.013,.083),(0,1.232,1.158,.095),(0,.967,1.219,.113),(0,.623,1.43,.083),(0,.468,1.694,.034),(0,.55,1.965,.006)],night,violet)
    # Double-curved locks, with a faint violet sheen towards the tips.
    def wisp(j,p,x,y,z,w,b,c):
        xx,yy,zz=p
        R=[(xx+x*dx,yy+y*f+dy*b,zz+z*f,w*r*.53,w*r) for f,dx,dy,r in [(0,0,0,.66),(.149,.65,.57,1),(.322,.98,.51,.979),(.515,1.164,-.124,.879),(.713,1.1,-.367,.637),(.893,.88,-.159,.276),(1,.68,.286,.025)]]
        if s.lo:a.tube(j,violet,[R[k] for k in [0,2,4,6]],4,'z',cols=[night,violet,violet,mist])
        else:a.tube(j,c,R,6,'z',cols=[night,'302c31',c,violet,'51495c','605966',mist],e=0)
    for q in [-1,1]:
        with s.at(k=(q,1,1)):
            for i in ([2,4,6,8] if s.lo else range(1,9)):
                if s.lo and q<0 and i in [2,6]:continue
                _,y,z,r,d,j=a.neckrows[i]
                wisp(j,(r*.43,y,z+.04),r*1.21,.153+.17*sin(i*2+q),.396+.328*(i/8)+.142*cos(i*4),(.176 if s.lo else .096)-.004*i,.146,'37323b')
                if not s.lo:
                    wisp(j,(r*.81,y,z),r*.984,-.175+.064*cos(i*3),.395+.162*sin(i),.065,-.094,'38333d')
            if s.lo:
                wisp(T,(.02,1.362,.89),.11,-.94+.136*q,1.079,.142,.214,violet)
                continue
            for i in range(5):
                wisp(T,(.025,1.394-.035*i,.89),.096+.058*sin(i*3),-.679-.276*sin(i+1),1.016+.172*cos(i*4),.098,.217,'39353e')
            for i in range(5):
                p=(.224-.022*cos(i),1.337-.036*i,-.217+.076*i)
                a.lock(B,night,p,(.021,-.177+.018*i,.143),.036,violet,arc=(.021,0,0),first=[0,1,1])
                a.lock(T,night,(.024,1.341-.021*i,.901),(.152+.068*sin(i*3.15),-.855+.233*cos(i),1.026+.142*sin(i*4)),.064,violet,arc=(.042,-.122,-.128),n=4)
            for i in range(3):
                a.lock(H,'3f3840',(.045*i,2.076,-1.062),(.013,-.139+i*.026,-.237+i*.044),.049,'655e67')

            a.ruff((night,violet),.206,.056,indices=[2,3,4],count=2)

def sunstrider(s):
    a=Carve(s,"sunstrider")
    och='896339';rust='705337';sun='a18a60'
    def mosaic(n,centres):
        # Clip the markings to the actual skinned surface. At each station the
        # paired half-quads on either side of the diamond have opposed diagonals.
        if s.lo:return
        d=s.k['s'][0] if n==20 else a.neckmesh
        for i,k,r,c in centres:
            for u in range(i-1,i+1):
                for v in range(k-r,k+r):
                    for side in (1,-1):
                        col=(v if side>0 else n//2-v-1)%n
                        b=(u*n+col)*2
                        if (u<i)==((v<k)==(side>0)):
                            for field,x in d.items():
                                if field in ('u2','j','w','p','n','c','uv'):
                                    if not x.flags.writeable:d[field]=x=x.copy()
                                    A,C,D=x[b].copy()
                                    E=x[b+1,2].copy()
                                    x[b],x[b+1]=[A,C,E],[C,D,E]
                        outer=v in (k-r,k+r-1)
                        sl=slice(b,b+2) if not outer else b+int(u<i)
                        d['c'][sl,...,:3]=hexc(c)
    a.trunk([(-.751,1.385,1.629,.068),(-.697,1.252,1.737,.154),(-.565,1.145,1.809,.211),(-.412,1.118,1.876,.239),(-.267,1.136,1.827,.246),(-.096,1.158,1.763,.231),(.067,1.212,1.721,.22),(.259,1.262,1.692,.178),(.413,1.27,1.701,.177),(.566,1.224,1.72,.212),(.703,1.256,1.668,.185),(.825,1.391,1.581,.097)],[0,1,3,5,7,9,11],bone)
    mosaic(20,[(2,1,2,och),(4,0,2,rust),(6,1,2,och),(8,0,2,'795235'),(10,1,2,rust)])
    a.legs((.152,-.446,1.328,.693,.071,-.475,-.486,1.55,1.085),(.131,.534,1.252,.614,.076,.653,.58,1.457,1.09),'624d38','503033')
    a.neck([(1.505,-.339,.193,.261),(1.622,-.431,.214,.268),(1.788,-.538,.199,.238),(1.96,-.631,.173,.214),(2.161,-.694,.149,.194),(2.387,-.763,.123,.164),(2.609,-.819,.107,.138),(2.805,-.877,.094,.119),(2.885,-.955,.113,.126)],(.96,-.317))
    mosaic(16,[(2,0,2,och),(4,-1,2,rust),(6,0,2,och)])
    # A vaulted giraffid poll, dished maxilla and long flexible prehensile lip.
    a.skull(.154,.452,
        [(-.356,.47,-.359,.573),(-.18,.898,-.876,1.026),(.018,1,-1.203,1.267),(.162,1.014,-1.294,1.227),(.306,.958,-1.279,.891),(.419,.755,-1.237,.561),(.523,.668,-1.259,.234),(.664,.541,-1.366,.009),(.798,.667,-1.427,.006),(.891,.726,-1.49,-.072),(.982,.675,-1.476,-.357),(1.057,.463,-1.378,-.621)],
        [(-.164,.37,-.984,-.369),(-.043,.778,-1.349,-.458),(.158,.863,-1.619,-.823),(.33,.656,-1.583,-1.211),(.586,.452,-1.617,-1.264),(.782,.493,-1.784,-1.406),(.908,.568,-1.781,-1.473),(.994,.434,-1.669,-1.461)],
        (.308,.273,.093,.132),(.968,.189,.239,.119,.243,.792),(1.293,.676,.978,.421,.15),.658,bone,'695241','a6875f')
    a.tail([(0,1.526,.758,.043),(0,1.409,.882,.037),(0,1.17,.919,.022),(0,.965,.938,.028),(0,.819,1.024,.062),(0,.737,1.154,.009)],.548,rust)
    # Worn, swept fan of ossified horn with an eroded trailing edge.
    for q in [-1,1]:
        with s.at(k=(q,1,1)):
            a.horn([(.057,2.976,-1.022,.067,.089),(.081,3.078,-1.007,.067,.133),(.103,3.187,-.924,.055,.168),(.108,3.284,-.803,.044,.148),(.119,3.352,-.647,.028,.103),(.106,3.381,-.476,.009,.011)],'655044','bda37a',3,9,far=[0,2,3,5])
            if s.lo: continue
            for i in range(6):
                f=i/6
                a.horn([(.113,3.018+.187*f,-1.044+.214*f,.026),(.154,3.134+.145*f,-1.042+.277*f,.031),(.146,3.215+.105*f,-.982+.345*f,.023),(.11,3.281+.074*f,-.809+.271*f,.004)],'816647','aa8a5f',n=5)
            for i in range(4):
                a.lock(T,rust,(.014,.983,.945),(.036,-.231+.033*sin(i*4),.041+.049*i),.034,sun)
            for k in range(6):
                a.lock(H,'845e36',(.071,2.765-.009*k,-1.137+.043*k),(.026,-.137-.055*sin(k*1.77),.143-.048*sin(k*3.32)),.039,'ad9369',n=4)
            a.ruff((bone,'97815e'),.226,.051,indices=[2,3,4,5,6,7],count=2)
    for i in ([2,4,6] if s.lo else range(2,8)):
        _,h,b,w,d,j=a.neckrows[i]
        for k in range(1 if s.lo else 3):
            a.lock(j,rust,(0,h+.049*k,b+.61*d),(.029*sin(k*3+i),.153+.047*cos(i+k),.273-.014*i+.067*sin(i+2*k)),.077+.016*cos(k*6+i),sun,first=[0,1,0],thin=.45)



def grazing_limits(s,u):
    """Use the original reach solver, with clearance for the WHOLE jaw.
    The foremost vertex is sometimes a horn. Allow for breathing, head roll
    and a chewing cycle at full graze, retaining the original joint pivots.
    """
    bend,reach=graze(s,u)
    points=u[(u[:,14]==IX[H]) & (u[:,16]>.999),:3].astype(float)
    def gap(angle):
        x,y,z=points.T
        # Upper bound on the downward effect of roll over both sides
        h=s.piv[H][1]
        y=y-.060*abs(x)-.0018*np.maximum(0,y-h)
        least=1e9
        for chew in (-.03,.03):
            v,d=y,z
            for j,r in [(H,max(1.4*angle-1,0)+chew),(U,-.4*angle),(N,-angle-.012)]:
                _,a,b=s.piv[j]
                v,d=a+(v-a)*cos(r)-(d-b)*sin(r),b+(v-a)*sin(r)+(d-b)*cos(r)
            least=min(least,v.min())
        return least-.004
    g=gap(bend)
    if g<0:
        lo,hi=0,bend
        for _ in range(13):
            mid=(lo+hi)*.5
            if gap(mid)<0:hi=mid
            else:lo=mid
        return [int(lo*1000)/1000,0.]
    return [bend,round(min(float(g),reach),3)]

def pack():
    table=[];blob=bytearray()
    for k,f in enumerate(ALL):
        row=[]
        for lo in (False,True):
            s=Q(70+k,lo);f(s)
            u,i=done(s)
            assert len(i)//3 <= ((2500 if lo else 20000) if not k else (900 if lo else 13000))
            piv=[[round(float(v),3) for v in s.piv[n]] for n in JN]
            table.append([f.__name__,len(u),len(i),len(blob),piv,round(float(u[:,1].max()),2),grazing_limits(s,u)])
            blob.extend(u.tobytes());blob.extend(i.tobytes());row.append(len(i)//3)
            print(f.__name__,lo,len(i)//3,'tris',u[:,:3].min(0),u[:,:3].max(0),'height',table[-1][5],'graze',table[-1][6],flush=True)
    h=json.dumps(table).encode();h+=b' '*(-len(h)%4)
    with open(GAME+'/models/wild2.bin','wb') as out:out.write(struct.pack('<I',len(h))+h+blob)
    print('wild2.bin',len(blob)//1024,'KB')





def galecalf(s):
    a=Carve(s,"galecalf");t=a.tube
    shell='48403b';brass='514537'
    a.trunk([(-.639,.914,1.129,.084),(-.562,.733,1.243,.171),(-.421,.623,1.304,.257),(-.278,.58,1.339,.283),(-.116,.599,1.332,.298),(.027,.663,1.296,.269),(.208,.735,1.252,.221),(.356,.704,1.262,.235),(.491,.746,1.233,.208),(.613,.898,1.137,.126),(.64,.972,1.081,.068)],[0,2,4,6,8,10],'b19c79','feather')
    a.legs((.171,-.329,.785,.378,.081,-.344,-.352,1.32,1.188),(.144,.367,.814,.358,.089,.478,.381,1.293,1.158),'514536','433832','cleft',1.095)
    a.neck([(.93,-.266,.215,.269),(.986,-.367,.222,.257),(1.063,-.461,.207,.235),(1.141,-.512,.183,.218),(1.213,-.553,.161,.19),(1.281,-.59,.148,.162),(1.329,-.634,.142,.139),(1.365,-.682,.15,.129),(1.373,-.73,.153,.13)],(.73,-.716))
    # Bare foreshortened cranium and deep gular pouch behind the hooked bill.
    a.skull(.167,.205,
        [(-.58,.493,-.498,.344),(-.334,.853,-.818,.779),(-.113,1,-1.085,1.062),(.126,1.063,-1.246,1.11),(.264,1.009,-1.349,1.052),(.376,.954,-1.42,.991),(.534,.883,-1.402,.851),(.687,.787,-1.304,.683),(.819,.695,-1.034,.536),(.946,.56,-.843,.394),(1,.366,-.746,.146)],
        [(-.406,.488,-1.225,-.701),(-.112,.821,-1.592,-.699),(.027,.813,-1.764,-.82),(.211,.778,-1.796,-.906),(.433,.69,-1.673,-.93),(.658,.585,-1.49,-.918),(.773,.524,-1.323,-.724),(.942,.367,-1.131,-.676)],
        (.537,.25,.093,.163),None,None,'846654','705345','735948','99765d',.933)
    a.tail([(0,1.066,.541,.091),(0,1.116,.65,.097),(0,1.198,.762,.086),(0,1.287,.894,.056),(0,1.314,.993,.007)],sea,jade)
    t(H,gold,[(0,y,z,w,d) for y,z,w,d in [(1.362,-.871,.112,.077),(1.351,-.951,.12,.091),(1.333,-1.013,.087,.076),(1.286,-1.075,.049,.059),(1.229,-1.093,.026,.032),(1.184,-1.072,.005,.004)]],5 if s.lo else 11,(0,-.44,-.89),'leather',cols=[brass,gold,'997e5e','745941','42342b',ink])
    if s.lo:
        t(H,brass,[(0,1.29,-.85,.121,.075),(0,1.268,-.948,.092,.064),(0,1.24,-1.059,.026,.021)],4,'z','leather')
    else:
        t(H,ink,[(0,1.263,-.876,.117,.054),(0,1.251,-.964,.094,.044),(0,1.256,-1.043,.048,.03),(0,1.263,-1.077,.005,.006)],10,'z','leather',cols=[brass,brass,shell,ink])
    for q in [-1,1]:
        with s.at(k=(q,1,1)):
            a.horn([(.133,1.434,-.707,.081),(.232,1.479,-.634,.099),(.305,1.436,-.519,.085),(.342,1.337,-.477,.074),(.353,1.216,-.503,.067),(.343,1.139,-.593,.055),(.321,1.143,-.698,.039),(.301,1.207,-.763,.004)],shell,'b19b7a',7,9,far=[0,2,4,6,7])
            a.lock(H,sea,(.064,1.444,-.712),(.138,.344,.494),.095,foam,arc=(0,.114,-.05),first=[0,1,-1],mat='feather')
            if not s.lo:
                for i in range(6):
                    z=-.367+.114*i
                    a.lock(B,'4f5049',(.21,1.02+.104*sin(i*.64),z),(.136,-.468+.109*cos(i*3),.357+.119*sin(i*2.3)),.084,'646b66',first=[0,1,.36],mat='feather',n=4)
            for i in range(2 if s.lo else 6):
                a.lock(T,[sea,jade,bone][i%3],(.011,1.067,.531),(.053+i*.025,.347-i*.053,.387+.086*sin(i*2.67+q)),.101,foam if i<3 else gold,mat='feather')
            if s.lo:
                for i in range(3):
                    a.lock(B,.75,(.148,1.126,-.398+i*.263),(.213,-.292,.47),.173,sea,first=[0,1,0])
                continue
            a.bud(H,'2b211c',(.093,1.374,-.984),(.012,.016,.029),7,3)
            for i in range(6):
                z=-.77+.024*i
                t(H,'826755',[(.079,1.463,z-.037,.009),(.159,1.394,z-.032,.015),(.172,1.318,z,.013),(.139,1.235,z+.027,.006)],6,'y','skin')
            a.ruff((milk,'75634f'),.344,.101,indices=[2,4,6],count=3)
            for i in range(4):
                a.lock(H,bone,(.126,1.302-.024*i,-.747+i*.022),(.113,-.151+.041*cos(i*3),.128),.054,milk)
                a.lock(H,sea,(.073,1.479,-.709+i*.029),(.115,.203-i*.035,.302),.062,jade,mat='feather')
            # scalloped wing coverts with a dark trailing fan
            for row in range(3):
                for i in range(6):
                    z=-.472+.135*i+.042*row
                    w=np.interp(z,[p[0] for p in a.sections],[p[3] for p in a.sections])
                    y=1.217-.123*row+.084*sin(i*.88)
                    a.lock(B,[.82,.68,sea][row],(w*.72,y,z),(.126,-.197-.081*row+.017*i+.062*sin(i*4+row),.224+.026*i+.048*row+.081*sin(i*7+q+row)),.114,[bone,gold,jade][row],arc=(.081,-.024,0),first=[0,1,.4],thin=.485,mat='feather')

def mirebuck(s):
    a=Carve(s,"mirebuck");t=a.tube
    reed='605c38';bog='2c3124';mud='40312a';hay='5c5140'
    a.trunk([(-1.423,1.064,1.382,.269),(-1.298,.815,1.523,.448),(-1.106,.622,1.638,.579),(-.804,.518,1.741,.682),(-.523,.471,1.792,.72),(-.245,.492,1.806,.758),(.063,.55,1.836,.774),(.384,.65,1.799,.733),(.673,.711,1.764,.666),(.929,.634,1.708,.645),(1.183,.743,1.638,.55),(1.369,.973,1.498,.339),(1.43,1.17,1.361,.166)],[0,2,4,6,8,10,12],hay,'skin')
    a.legs((.48,-.791,.941,.474,.164,-.932,-.955,1.315,1.182),(.453,.867,1.012,.476,.178,1.074,.902,1.452,1.28),bog,mud,'cleft',1.38)
    a.neck([(1.205,-.635,.555,.57),(1.235,-.756,.571,.545),(1.258,-.875,.557,.537),(1.285,-1.01,.536,.505),(1.297,-1.143,.518,.443),(1.316,-1.276,.459,.388),(1.339,-1.394,.413,.343),(1.359,-1.493,.401,.306),(1.375,-1.568,.38,.284)],(.19,-1))
    a.tail([(0,1.314,1.278,.149),(0,1.229,1.487,.118),(0,1.066,1.597,.078),(0,.846,1.672,.083),(0,.691,1.72,.023)],.37,reed)
    # Pendulous moose lip and a pronounced break below the horn boss.
    a.skull(.372,.899,
        [(-.48,.55,-.46,.52),(-.247,.911,-.75,.93),(-.047,1,-.98,1.071),(.127,1.051,-1.116,1.119),(.272,.973,-1.19,.898),(.434,.759,-1.263,.484),(.57,.642,-1.288,.321),(.699,.776,-1.331,.302),(.839,.932,-1.425,.184),(.945,.951,-1.626,-.07),(1,.827,-1.741,-.41),(1.023,.548,-1.694,-.832)],
        [(-.212,.517,-1.136,-.392),(-.021,.824,-1.38,-.569),(.194,.856,-1.45,-.823),(.371,.661,-1.453,-1.092),(.55,.486,-1.517,-1.245),(.75,.662,-1.644,-1.34),(.843,.754,-1.69,-1.424),(.924,.63,-1.667,-1.488)],
        (.276,.233,.074,.104),(.934,.125,.36,.229,.781,.628),(1.31,-.204,.21,.38,.188),.49,'484035','39332d','514b3e',.76)
    for q in [-1,1]:
        with s.at(k=(q,1,1)):
            # knotted coppice antlers
            a.horn([(.263,1.548,-1.412,.139),(.384,1.707,-1.336,.12),(.46,1.88,-1.221,.092),(.441,2.022,-1.213,.099),(.538,2.138,-1.214,.072),(.694,2.264,-1.127,.069),(.721,2.471,-1.153,.039),(.789,2.593,-1.104,.009)],'57402e',reed,4,9,'bark',far=[0,2,3,5,7])
            a.horn([(.441,1.996,-1.209,.078),(.358,2.178,-1.338,.073),(.401,2.332,-1.463,.046),(.368,2.494,-1.465,.009)],'69482a','908566',n=6)
            a.horn([(.459,1.912,-1.232,.059),(.581,2.031,-1.001,.057),(.597,2.246,-.889,.012)],mud,reed,n=7)
            if not s.lo:
                a.ruff(('302d28','544e3b'),.731,.129,indices=[2,4,5,6,7],count=3)
                for x,y,z in [(.69,2.26,-1.129),(.409,2.207,-1.398),(.536,2.133,-1.201)]:
                    for i in range(2):
                        v=s.r.uniform(.168,.69)
                        t(H,bog,[(x,y,z,.029),(x+.068,y+.018,z+.018*i,.034),(x+.11,y-.12,z+.018*i,.034),(x+.126,y-v*.69,z+.012*i,.022),(x+.11+.047*i,y-v,z+.023*i,.009)],4,cols=[mud,reed,bog,bog,reed])
            # draped strands of peat weed, thick at the waterline
            for i in range(3 if s.lo else 15):
                z=-1.05+i*(.762 if s.lo else .151)
                w=np.interp(z,[p[0] for p in a.sections],[p[3] for p in a.sections])
                d=s.r.uniform(.368,1.097)
                h=1.392+s.r.uniform(-.11,.11)
                a.lock(B,bog,(.797*w,h,z),(.219,-d,.183),.197 if s.lo else s.r.uniform(.052,.129),reed,arc=(.154,.032,-.06),first=[0,0,1],thin=.29,n=4)
                if not s.lo:
                    a.lock(B,'383c2d',(w*.84,h-.033,z),(.193,-d*.823,.11),.05,'72663d',arc=(.151,-.054,.068),first=[0,0,1],thin=.32,n=3)
    # Broad bell below the moose's chin
    t(H,mud,[(0,y,z,b,d) for y,z,b,d in [(1.142,-1.63,.19,.22),(.931,-1.727,.155,.191),(.752,-1.694,.119,.141),(.591,-1.628,.067,.077),(.532,-1.591,.027,.022)]],4 if s.lo else 9,'y',cols=[.34,mud,bog,bog,reed])

def prismback(s):
    a=Carve(s,"prismback");t=a.tube
    slate='333332';ice='497880';lilac='847f78'
    a.trunk([(-1.032,.569,.801,.196),(-.912,.452,.907,.312),(-.714,.349,1.003,.434),(-.48,.293,1.058,.498),(-.221,.264,1.083,.538),(.061,.287,1.114,.551),(.368,.367,1.079,.505),(.597,.389,1.04,.459),(.829,.441,.939,.407),(1.005,.501,.826,.281),(1.144,.568,.776,.144)],[0,2,4,6,8,10],'776959','scales')
    a.legs((.41,-.645,.589,.269,.095,-.732,-.773,1.534,1.38),(.389,.656,.609,.286,.102,.836,.664,1.55,1.365),slate,'4b4239','claw',1.52)
    a.neck([(.683,-.506,.295,.331),(.68,-.594,.297,.316),(.679,-.668,.293,.292),(.664,-.753,.269,.27),(.647,-.858,.235,.234),(.632,-.954,.211,.212),(.625,-1.013,.193,.196),(.621,-1.076,.178,.174),(.616,-1.138,.171,.159)],(-.094,-1))
    # Wedge of overlapping shields converging to a narrow insectivore snout.
    a.skull(.213,.541,
        [(-.298,.63,-.494,.61),(-.17,.89,-.676,.837),(.021,1,-.808,.962),(.192,.923,-.854,.928),(.361,.779,-.867,.686),(.482,.61,-.867,.415),(.621,.464,-.85,.073),(.764,.343,-.828,-.221),(.89,.243,-.862,-.419),(.975,.198,-.956,-.527),(1.02,.132,-.916,-.669)],
        [(-.111,.476,-.831,-.416),(.044,.776,-.926,-.52),(.183,.759,-.984,-.671),(.36,.54,-1.01,-.794),(.54,.361,-.99,-.844),(.728,.268,-.984,-.795),(.862,.19,-.973,-.838),(.976,.124,-.976,-.917)],
        (.393,.081,.066,.22),(.946,.171,.092,.046,.25,.43),None,.56,'746857','4e4941','545257',.93)
    a.tail([(0,.704,.98,.192),(0,.67,1.18,.146),(0,.539,1.442,.118),(0,.407,1.713,.076),(0,.375,1.901,.023)],.55,slate)
    for q in (-1,1):
        with s.at(k=(q,1,1)):
            a.lock(H,slate,(.119,.674,-1.259),(.164,.135,.248),.096,lilac)
            if not s.lo:
                for i in range(3):
                    a.lock(H,'4b4a49',(.142,.61-.052*i,-1.243),(.117,-.054,.187),.058,'777365')
                    a.lock(T,'41454b',(.051,.654-.092*i,1.217+.186*i),(.137,.102,.225),.098,lilac)
                    a.lock(T,ice,(.063,.644-.092*i,1.238+.186*i),(.128,.039,.159),.017,foam)
    # Overlapping keratin shields backed into the crown and the tail.
    if not s.lo:
        for k in range(4):
            for q in (-1,1):
                with s.at(k=(q,1,1)):
                    a.lock(H,'4a4746',(.062,.734-.046*k,-1.197-.076*k),(.113-.022*k,.106,.161),.074-.008*k,'71695a',first=(1,0,0),mat='scales',flat=.76)
                    a.lock(T,'484746',(.06,.752-.082*k,1.077+.179*k),(.089,.038,.254),.143-.016*k,'686458',first=(1,0,0),mat='scales',flat=.71)
                    a.lock(H,'5b5249',(.122,.603-.033*k,-1.336+.023*k),(.103,-.028,.183),.067,'746f63',mat='scales',flat=.68)
    # staggered hexagonal crystal scutes. Each overhang has a luminous underside
    for i in range(6 if s.lo else 8):
        f=i/(5 if s.lo else 7);z=-.898+1.818*f
        h=.472+.47*sin(pi*f)+.064*sin(i*2.35);w=.421+.21*sin(pi*f)
        d=.276 if s.lo else .172
        R=[(0,.622+v*h,z+k,b*w,d*r) for v,k,b,r in [(0,0,.98,.91),(.201,.014,1.1,1),(.503,.089,.948,.941),(.864,.209,.524,.762),(1.045,.333,.149,.39)]]
        if not s.lo:
            for q in [-1,1]:
                with s.at(k=(q,1,1)):
                    a.lock(B,'222831',(w*.866,.69,z+.003),(.153,.327*h,.241),.105,'535865',first=[0,1,0],flat=.81)
                    a.lock(B,'333239',(w*.74,.669,z),(.153,-.211,.184),.091,'686359',first=[0,1,0],flat=.77)
        if s.lo:t(B,'363741',[R[k] for k in [0,1,2,4]],6,'y','paint',cols=[slate,'40535c','383d47',lilac],flat=.82,e=0)
        else:
            palette=['1d2026','252835','323744','424b56','596777','7e8993']
            t(B,slate,R,10,'y','paint',paint=lambda k,l,b:palette[min(5,k+(l+i)%3)],flat=.91,sq=.73)
            t(B,ice,[(0,y-.046,z1-.017,b*.891,r*1.087) for _,y,z1,b,r in R],8,'y','paint',sq=.77,e=.39)
            for q in [-1,1]:
                with s.at(k=(q,1,1)):
                    a.lock(B,'303642',(w*.8,.721,z),(w*.474,.261*h,.275),.118,'667182',first=[0,1,0],flat=.92)
                    t(B,ice,[(w,.718,z,.013),(w*1.166,.759,z+.117,.028),(w*1.263,.752+.24*h,z+.269,.005)],5,mat='paint',e=.73)

def ironhorn(s):
    a=Carve(s,"ironhorn");t=a.tube
    slag='453931';rust='754432';edge='a06b4a';rock='594538'
    a.trunk([(-1.57,1.186,1.642,.271),(-1.406,.936,1.908,.509),(-1.23,.716,2.19,.645),(-.995,.618,2.348,.733),(-.748,.6,2.352,.774),(-.515,.629,2.194,.779),(-.179,.702,2.069,.709),(.162,.77,2.017,.652),(.448,.851,2.001,.595),(.704,.899,2.064,.598),(.971,.834,2.128,.649),(1.224,.881,2.073,.58),(1.423,1.123,1.946,.441),(1.541,1.391,1.733,.252)],[0,2,4,6,8,10,12,13],'987a62','skin')
    a.legs((.489,-.939,1.141,.538,.177,-1.019,-1.088,1.639,1.284),(.432,.969,1.163,.569,.18,1.204,1.035,1.637,1.254),slag,'4c3939','pad',1.61)
    a.neck([(1.537,-.625,.589,.717),(1.569,-.826,.639,.741),(1.582,-1.024,.648,.719),(1.578,-1.17,.602,.644),(1.548,-1.33,.566,.593),(1.503,-1.483,.501,.523),(1.466,-1.59,.432,.47),(1.446,-1.719,.399,.403),(1.429,-1.819,.389,.368)],(-.1,-1))
    # Square-lipped grazer. High nasal saddle bears two horn roots.
    a.skull(.45,1.096,
        [(-.428,.495,-.48,.71),(-.228,.898,-1.05,.994),(.003,1,-1.294,1.182),(.127,1.028,-1.393,1.127),(.286,.987,-1.434,.929),(.418,.813,-1.529,.792),(.59,.697,-1.644,.628),(.742,.732,-1.718,.483),(.858,.873,-1.774,.358),(.959,.929,-1.795,.092),(1.035,.928,-1.873,-.426),(1.06,.818,-1.829,-.911)],
        [(-.243,.432,-1.28,-.688),(-.077,.883,-1.62,-.789),(.212,.941,-1.79,-1.05),(.368,.784,-1.834,-1.332),(.566,.589,-1.946,-1.574),(.765,.774,-2.063,-1.712),(.927,.834,-2.125,-1.768),(1.024,.724,-2.013,-1.849)],
        (.238,.167,.068,.174),(.966,.166,.295,.181,1.171,.41),(.471,1.058,.961,.316,.103),.533,'795847','634437','915a43',.585)
    a.tail([(0,1.709,1.41,.121),(0,1.511,1.607,.093),(0,1.182,1.671,.053),(0,.888,1.689,.042),(0,.681,1.776,.099),(0,.489,1.809,.026)],.4,slag)
    # The blade grows in nested, chipped layers
    a.horn([(0,1.348,-2.576,.281,.279),(0,1.504,-2.64,.254,.255),(0,1.693,-2.741,.186,.206),(0,1.839,-2.853,.129,.167),(0,1.983,-3.026,.077,.107),(0,2.083,-3.269,.011,.014)],rock,'a89070',4,11,'basalt',far=[0,1,3,5])
    a.horn([(0,1.674,-2.138,.198),(0,1.875,-2.217,.144),(0,2.128,-2.308,.066),(0,2.327,-2.449,.012)],slag,edge,3)
    for q in (-1,1):
        with s.at(k=(q,1,1)):
            if s.lo: continue
            for i in range(3):
                a.lock(T,slag,(.036,.907,1.69),(.066,-.41,.171-i*.068),.072,rock)
            # Irregular folds across the jowls and the armoured shoulder
            for k in range(4):
                z=-2.058+.085*k
                t(H,'764534',[(.274,1.501,z,.03),(.402,1.327,z-.043,.049),(.445,1.198-.026*k,z-.061,.047),(.392,.984,z+.079,.036),(.235,.824,z+.071,.027)],7,'y','skin')
            for i in range(5):
                x=.395+.044*i; z=-1.812+.123*i
                j=a.neckrows[7-i][5]
                t(j,'804d38',[(x*.54,1.854,z,.047),(x,1.623,z-.04,.091),(x,1.359,z,.103),(x*.9,1.171,z+.052,.084),(x*.39,.998,z+.099,.036)],8,'y','skin',flat=.16)
    for i in range(5 if s.lo else 7):
        f=i/(4 if s.lo else 6)
        z=-1.339+2.323*f
        h=2.11+.104*cos(7*f)+.68*np.exp(-((f-.213)*5.24)**2)
        w=.895+.076*cos(pi*1.32*f)
        d=.49 if s.lo else .288
        R=[(0,y,z+shift,w*r,d*b) for y,shift,r,b in [(1.267,0,.892,.777),(1.557,.013,1,1),(1.829,.05,.951,.986),(h-.253,.162,.736,.927),(h-.069,.301,.425,.705),(h,.386,.103,.334)]]
        if s.lo:t(B,rust,[R[k] for k in [0,1,3,5]],6,'y','basalt',cols=[slag,rock,rust,edge])
        else:
            t(B,rust,R,12,'y','basalt',cols=[slag,rock,'674332',rust,['865239','714533'][i%2],edge],sq=.617,flat=.687)
            for q in [-1,1]:
                with s.at(k=(q,1,1)):
                    t(B,slag,[(w*b,y,z+dz,r,d*k) for y,b,dz,r,k in [(1.856,.789,-.051,.125,.719),(1.663,.918,.044,.123,.893),(1.377,1.006,.151,.091,.736),(1.084+.141*f+.109*sin(7*f),1.051,.308,.016,.141)]],7,'y','basalt',cols=[rust,rock,slag,rust],flat=.746,sq=.74)
                    t(B,edge,[(w*b,y,z+dz,r) for b,y,dz,r in [( .965,1.456,-.092,.036),(.939,1.777,-.064,.063),(.634,h-.211,-.013,.041),(.284,h-.059,.216,.017)]],6,'y','leather')




def hillwalker(s):
    a=Carve(s,"hillwalker");t=a.tube
    oak='564031';moss='5f6839';pine='303a28';lichen='787947';ash='47433d';horn='645744'
    a.trunk([(-7.889,12.35,15.62,1.548),(-7.216,10.86,16.747,2.854),(-6.229,9.459,17.668,3.543),(-5.031,8.741,18.267,3.817),(-3.478,8.512,18.507,4.165),(-1.677,8.369,18.264,4.387),(.177,8.633,17.847,4.238),(2.433,9.153,17.518,3.976),(3.44,9.734,17.464,3.594),(4.69,9.172,17.92,3.684),(5.748,9.224,17.386,3.413),(6.939,10.283,16.429,2.719),(7.713,12.177,15.314,1.608)],[0,1,3,5,8,10,12],'897d66','mossrock')
    a.legs((2.51,-4.91,11.569,5.639,1.282,-5.351,-5.426,1.438,1.293),(2.39,4.754,11.826,5.827,1.373,6.077,5.167,1.481,1.256),ash,'544d44','pad',1.581,5)
    # A short heavy nape, continuous with the escarpment of the shoulders
    a.neck([(13.576,-3.952,3.174,3.816),(13.974,-5.235,3.231,3.856),(13.841,-6.726,3.44,4.081),(13.514,-7.81,3.38,3.946),(13.348,-8.974,3.211,3.717),(13.22,-10.036,2.928,3.329),(13.088,-10.898,2.614,2.881),(12.976,-11.573,2.51,2.635),(12.854,-12.341,2.49,2.373)],(-.14,-1))
    a.skull(2.69,5.11,
        [(-.47,.45,-.45,.6),(-.24,.91,-.89,.96),(-.06,1.065,-1.17,1.23),(.12,1.07,-1.29,1.31),(.284,.98,-1.31,1.14),(.398,.894,-1.35,.793),(.53,.785,-1.45,.474),(.67,.72,-1.518,.141),(.81,.771,-1.6,.026),(.931,.799,-1.68,-.153),(1,.702,-1.641,-.384),(1.026,.509,-1.536,-.615)],
        [(-.18,.52,-1.22,-.63),(.02,.849,-1.51,-.71),(.24,.907,-1.663,-1),(.42,.67,-1.68,-1.175),(.68,.592,-1.808,-1.48),(.83,.686,-1.928,-1.594),(.933,.637,-1.918,-1.664),(.988,.493,-1.834,-1.65)],
        (.335,.242,.068,.135),(.963,.021,.311,.17,.26,1.1),(1.06,-.54,.52,.411,.084),.392,'625c50','49443b','817761',.72)
    a.tail([(0,14.816,6.601,1.044),(0,14.09,8.328,.924),(0,12.43,9.707,.739),(0,10.189,10.388,.57),(0,8.345,11.049,.613),(0,6.944,11.913,.473),(0,6.28,12.254,.039)],.581,oak)
    rnd=s.r.uniform
    for q in [-1,1]:
        with s.at(k=(q,1,1)):
            a.horn([(1.57,14.879,-12.592,1.127),(2.767,15.408,-12.41,.99),(4.191,15.64,-12.073,.836),(5.318,16.167,-12.094,.65),(5.762,17.19,-12.476,.484),(5.369,18.451,-13.331,.294),(4.198,19.285,-14.356,.047)],horn,milk,5,10,far=[0,1,3,4,5,6])
            a.horn([(4.814,15.969,-11.973,.498),(5.772,16.117,-11.203,.376),(6.432,16.917,-11.194,.291),(6.602,17.92,-11.808,.041)],'695945',bone,1,far=[0,1,2,3])
            a.horn([(3.518,15.508,-12.193,.623),(3.731,16.477,-12.679,.417),(3.374,17.335,-13.491,.043)],'70614d',bone,1)
            a.horn([(1.111,8.942,-16.273,.49),(2.056,8.557,-17.709,.429),(2.842,8.791,-18.547,.329),(3.271,9.763,-18.987,.247),(3.151,11.122,-18.981,.028)],'968066',milk,2,far=[0,1,2,3,4])
            if not s.lo:
                for i in range(10):
                    a.lock(H,'504b3e',(rnd(.21,1.374),9.591,-16.621+.392*i),(rnd(.046,.751),-rnd(1.98,3.98),rnd(.339,1.75)),rnd(.396,.726),'81775c',n=4)
                for i in range(5):
                    a.lock(T,oak,(.162,9.816,10.412),(.364+.498*sin(i*3),-3.347+.768*cos(i*5),1.126+.781*cos(i*2)),.463,moss)
            for i in ([2,4,6] if s.lo else range(1,8)):
                _,y,z,r,d,j=a.neckrows[i]
                a.lock(j,ash,(r*.49,y+d*.557,z),(.828,1.67+.556*sin(2.23*i),1.984),.798,'7e7869',n=3)
                a.lock(j,pine,(r*.834,y,z),(1.047,-rnd(3.19,6.92),1.774),1.076,moss,first=[0,0,1],n=3)
    # Original pivot locations are part of the runtime skeleton.
    s.piv[U]=(0,19.715,-10.855)
    s.piv[H]=(0,24.879,-13.283)
    shelves=[(-5.79,16.626,3.706),(-4.41,17.33,3.911),(-2.6,17.7,4.142),(-.68,17.055,4.376),(1.26,16.849,4.191),(3.182,16.926,4.023),(4.96,16.811,3.483),(6.311,16.102,3.125)]
    for i,(z,y,w) in enumerate(shelves):
        t(B,pine,[(0,y+h,z+dz,w*b,d) for h,dz,b,d in [(-2.128,0,.944,1.352),(-.698,.236,1.133,1.509),(.432,.291,1.055,1.635),(1.166,.53,.786,1.511),(1.454,.62,.39,.947)]],5 if s.lo else 8,'y','mossrock',cols=['343733','4e5043',pine,moss,'737248'],flat=.759,sq=.727)
        for q in [-1,1]:
            with s.at(k=(q,1,1)):
                drop=3.14+1.864*cos(2.346*i+q)
                a.lock(B,pine,(w*.781,y+.373,z),(w*.404,-drop,.632),.976,moss,arc=(1.169,.066,0),first=[0,0,1],n=4)
                if s.lo:continue
                for k in range(3):
                    x=w*rnd(.765,.92)
                    b=z+.486*k-.569
                    a.lock(B,[moss,pine,lichen][k],(x,y,b),(rnd(1.468,1.901),-rnd(1.24,6.217),rnd(-.46,.676)),rnd(.183,.683),moss,first=[0,0,1],arc=(.631,.089,0),n=3,thin=.61)
                t(B,oak,[(x*.31,y+1.162,z-.691,.413),(x*.864,y+.673,z,.312),(x*1.359,y-.326,z+.391,.296),(x*1.426,y-2.36,z+.12,.247),(x*1.297,y-3.744,z-.409,.141),(x*1.056,y-4.319,z-.911,.023)],5,mat='bark',cols=[oak,'67523c',oak,oak,pine,moss])
    # A closed eight-triangle blade. Shade the undersides independently.
    def leaf(o,v,w,deep,c):
        X=unit(cross(v,[0,1,0]))*w
        Y=unit(cross(v,X))*deep
        C=o+v*.53
        p=arr([o,C+X,C+Y,C-X,C-Y,o+v])
        F=arr([[0,2,1],[0,3,2],[0,4,3],[0,1,4],[5,1,2],[5,2,3],[5,3,4],[5,4,1]])
        col=hexc(c)*np.array([1,.78,.52,.48,1.23,1.13,.74,.67])[:,None,None]
        s.tri(p[F],None,None,'mossrock',np.broadcast_to(col,(8,3,3)))
    for i,(x,y,z,h,w) in enumerate([(0,18.499,-3.438,10.06,3.729),(-1.571,17.718,1.131,6.291,2.387),(1.578,17.472,3.161,4.835,2.613),(2.071,17.81,-4.176,4.189,2.11),(-1.048,17.394,5.134,3.487,1.738)]):
        R=[(x+dx*w,y+dy*h,z+dz*w,r*w) for dx,dy,dz,r in [(0,-.12,0,.343),(.071,.132,-.157,.229),(-.074,.376,.009,.173),(-.171,.51,.413,.147),(.014,.733,.588,.103),(.156,.966,1.077,.061)]]
        t(B,oak,[R[k] for k in [0,2,3,5]] if s.lo else R,5 if s.lo else 8,mat='bark',flat=.66)
        count=(5 if not i else 2) if s.lo else (7 if not i else 4)
        for k in range(count):
            f=k*2.396+i*.54
            dx,dz,dy=(.141,1.118,.975) if not k else (.729*sin(f),1.066+1.047*cos(f),.68+.159*sin(k*4+i))
            c=x+w*dx;b=z+w*dz;v=y+h*dy
            r=w*(1.017 if not k else .761)
            if k:t(B,oak,[R[2+k%2],(c-.36*w*sin(f),v-.157*h,b-.55*w,.082*w),(c,v,b,.049*w)],3 if s.lo else 5,mat='bark')
            rings=[(c,v+dy*r,b+dz*r,r*ww,r*ww*1.394) for dy,dz,ww in [(-.257,-.104,.214),(.003,.167,.912 if s.lo else .664),(.286,.443,.312)]]
            t(B,moss,rings,4 if s.lo else 6,'y','mossrock',cols=[pine,'454e31',moss],flat=.8)
            if s.lo:continue
            mid=getattr(s,'midway',False);N_=(84 if not i else 62)//(3 if mid else 1);W_=1.75 if mid else 1.
            for m in range(N_): # the crown: small sprays, thick on the outside, hanging at the rim
                g=m*2.399+k;h_=1-2*(m+.5)/N_
                d=(1-h_*h_)**.5;e_=arr([d*sin(g),h_,d*cos(g)*1.28])
                o=arr([c,v+.08*r,b+.2*r])+r*e_*arr([.60,.34,.62])*rnd(.86,1.12)
                V=r*(e_*arr([.42,.30,.44])+arr([rnd(-.12,.12),rnd(-.08,.16)-.20*d,rnd(-.1,.14)]))
                leaf(o,V*(1+.3*mid),r*rnd(.105,.165)*W_,r*rnd(.045,.075)*W_,[pine,'414831','535c35','6a7041','757046'][min(4,max(0,int(V[1]/r*8)+2))])

# Suggested instance swatches, sRGB. Main hide remains in the shader coat slot.
COATS=dict(hillwalker='736d61',tideling='637970',mirebuck='423c34',prismback='605957',ironhorn='8a4c35',duskmare='413d43',sunstrider='bc8b52',galecalf='947757')
ALL=[hillwalker,tideling,mirebuck,prismback,ironhorn,duskmare,sunstrider,galecalf]
if __name__=='__main__':pack()
