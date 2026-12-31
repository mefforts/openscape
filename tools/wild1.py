"""Eight skinned herds. Y up, muzzle towards -Z. Run in background Blender."""
import sys, os, json, struct, types, importlib.util
from math import pi, sin, cos
import numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
# In the art handoff the old Wild class has no base module. Its methods
# aren't used here. Keep the actual Q, AO, packing and graze code intact.
if 'steeds' not in sys.modules and importlib.util.find_spec('steeds') is None:
    legacy=types.ModuleType('steeds')
    legacy.Sculpt=object
    legacy.mix=legacy.V=None
    legacy.pi,legacy.sin,legacy.cos=pi,sin,cos
    sys.modules['steeds']=legacy
    try:
        from beasts import Q,A_,IX,JN,done,graze
    finally:
        del sys.modules['steeds']
else:
    from beasts import Q,A_,IX,JN,done,graze
from kit import GAME, hexc, norm, SC
B,N,U,H,T='body','neck','neck2','head','tail'
sides=(-1,1)
ink='272524'
bone='c4b08b'
milk='c3b59a'
ochre='917553'
coal='3a342f'
blue='28282a'
ice='d6dcda'
moss='3c4331'
a=A_(.708)
lit=A_(.91)
low=A_(.392)
def blend(j,k,t):
    return {j:1-t,k:t}
def rows(p,indices):
    return [p[i] for i in indices]
def V(*v):
    return np.array(v,float)

def skin(s,j,c,p,n=8,axis=None,*,sq=1,layer='fur',flat=.22,colors=None,paint=None,e=0,guide=None,phase=0,warp=None,open_end=False):
    """Closed polygonal sections. Parallel transport, or fixed planes for anatomy.
    Each row specifies x,y,z, half-axes and an optional skin assignment."""
    m=len(p)
    C=np.array([r[:3] for r in p],float)
    D=norm(np.gradient(C,axis=0))
    ang=2*pi*np.arange(n)/n+phase
    ca,sa=np.cos(ang),np.sin(ang)
    ca,sa=[np.sign(v)*np.abs(v)**sq for v in (ca,sa)]
    if axis:
        ax=np.eye(3)['xyz'.index(axis)]
        D=np.tile(ax*np.sign((C[-1]-C[0])@ax),(m,1))
    X=[]
    ref=V(1,0,0) if guide is None else np.array(guide,float)
    for d in D:
        if abs(d@ref)>.985:ref=np.eye(3)[np.argmin(abs(d))]
        ref=norm(ref-d*(d@ref))
        X.append(ref)
    Y=np.cross(D,X)
    P=C[:,None,:]+np.array(X)[:,None,:]*ca[None,:,None]*np.array([r[3] for r in p])[:,None,None]+Y[:,None,:]*sa[None,:,None]*np.array([r[4] if len(r)>4 else r[3] for r in p])[:,None,None]
    if warp:warp(P)
    Ns=norm(np.cross(np.roll(P,-1,1)-np.roll(P,1,1),np.gradient(P,axis=0)))
    b=np.arange(n*(m-1));d=b+1-n*(b%n==n-1)
    F=np.stack([b,d,d+n,b,d+n,b+n],1).reshape(-1,3)
    cap=np.array([[0,k+1,k] for k in range(1,n-1)])
    F=np.vstack([F,cap,cap[:,::-1]+n*(m-1)])
    pos=P.reshape(-1,3)[F]
    nf=norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]))
    normals=norm(Ns.reshape(-1,3)[F]*(1-flat)+nf[:,None]*flat)
    # Retain the underside of rolled edges, notably the gill shelf.
    hard=(normals*nf[:,None]).sum(2)<.071
    normals=np.where(hard[...,None],nf[:,None],normals)
    normals[-2*(n-2):]=nf[-2*(n-2):,None]
    js=np.zeros((m,4));wt=np.zeros((m,4))
    for i,r in enumerate(p):
        w=r[5] if len(r)>5 else j
        for h,(bone_,v) in enumerate(w.items() if isinstance(w,dict) else [(w,1.)]):
            js[i,h],wt[i,h]=IX[bone_],v
    span=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    uv=np.stack([(F%n)/n*2*pi*np.mean([r[3] for r in p]),span[F//n]],-1)
    wrap=(F%n).max(1)-(F%n).min(1)==n-1
    uv[...,0]+=((F%n==0)&wrap[:,None])*2*pi*np.mean([r[3] for r in p])
    for i in [0,-1]:
        sl=slice(-2*(n-2),-(n-2)) if not i else slice(-(n-2),None)
        uv[sl]=(pos[sl]-C[i])@np.array([X[i],Y[i]]).T
    tint=np.array([hexc(k) for k in colors])[F//n] if colors is not None else np.broadcast_to(hexc(c),pos.shape).copy()
    if paint:
        for i in range(m-1):
            for k in range(n):
                col=paint(i,k,sin(ang[k]+pi/n),cos(ang[k]+pi/n))
                if col is not None:tint[2*(i*n+k):2*(i*n+k+1)]=hexc(col)
    if open_end:
        stop=2-n
        pos,normals,uv,tint,F=[x[:stop] for x in (pos,normals,uv,tint,F)]
    s.tri(pos,normals,uv/SC[layer],layer,tint,emit=e,J=js[F//n],W=wt[F//n])
    return P

def blade(s,j,c,p,m,t,r,thin=.52,end=None,n=6,guide=None,e=0,layer='fur'):
    p,m,t=map(np.asarray,(p,m,t))
    if s.lo:
        skin(s,j,c,[(*p,r*.67,r*thin*.74),(*m,r,r*thin),(*t,r*.07,r*.055)],3,guide=guide,e=e,layer=layer)
        return
    skin(s,j,c,[(*p,r*.49,r*thin*.72),(*(.36*p+.64*m),r,r*thin),(*(.68*m+.32*t),r*.82,r*thin*.82),(*t,r*.047,r*.042)],n,guide=guide,colors=[c,c,c,end if end is not None else c],flat=.38,e=e,layer=layer)

def gem(s,j,c,p,r,n=7,e=0,layer='paint',sq=1):
    x,y,z=p;w,h,d=r
    u=[(-.86,.46),(0,1),(.86,.46)] if n<7 else [(-.96,.29),(-.54,.846),(.17,1),(.77,.65),(.98,.22)]
    skin(s,j,c,[(x,y+h*f,z,w*g,d*g) for f,g in u],n,'y',layer=layer,sq=sq,e=e)

def antler(s,path,cols,rings=0,n=9,e=0,far=None,j=H):
    """A matched pair, with raised bands perpendicular to the changing tangent."""
    for q in sides:
        p=[(q*x,y,z,r) for x,y,z,r in path]
        indices=(far if far is not None else list(range(len(p)))) if s.lo else list(range(len(p)))
        skin(s,j,cols[0],rows(p,indices),3 if s.lo else n,colors=rows(cols,indices),flat=.36,layer='paint',e=e)
        if e:
            # Clouded ice, emissive only at the last thin point.
            d=s.k['s'][-1]
            d['u2']=d['u2'].copy()
            d['u2'][...,1]=0
            if len(p)>3:
                cnt=3 if s.lo else n
                end=2*cnt*(len(indices)-1)
                d['u2'][end-2*cnt:end,:,1]=e*1.5
                d['u2'][-(cnt-2):,:,1]=e*1.5
        if s.lo:continue
        for i in range(rings):
            f=.44+i*.77
            k=int(f);t=f-k
            a0,b0=map(np.array,p[k:k+2])
            x,y,z,r=a0*(1-t)+b0*t
            d=norm(b0[:3]-a0[:3])
            skin(s,j,cols[k+1],[(*(V(x,y,z)+r*h*d),r*w) for h,w in [(-.19,.926),(-.09,1.102),(.076,1.115),(.218,.893)]],n,layer='paint',colors=[cols[k],cols[k+1],cols[k+1],cols[k+1]])

def barrel(s,profile,belly,far,*,sq=.96,mark=None,layer='fur',sculpt=False):
    # Individually drafted transverse profiles (station, keel, spine, breadth).
    p=[(0,(lo+hi)*.5,z,w,(hi-lo)*.5) for z,lo,hi,w in profile]
    s.chest=np.array(profile)
    if s.lo:
        p=rows(p,far)
    else:
        x,y,z,w,h=p[0]
        p.insert(0,(0,y,z-.39*w,.51*w,.61*h))
        p.insert(0,(0,y,z-.5*w,.21*w,.29*h))
    def muscle(P):
        x,y,z=P.transpose(2,0,1)
        lo,hi,w=[np.interp(z,s.chest[:,0],v) for v in s.chest[:,1:].T]
        v=2*(y-lo)/(hi-lo)-1
        u=(z-profile[0][0])/(profile[-1][0]-profile[0][0])
        bell=lambda a,b:np.exp(-(a/b)**2)
        x*=1+(.118*bell(u-.181-.073*v,.071)*bell(v-.125,.704)
              -.061*bell(u-.281-.046*v,.046)+.084*bell(u-.394,.153)*bell(v+.169,.59)
              -.122*bell(u-.637+.038*v,.082)*bell(v-.104,.476)
              +.141*bell(u-.792+.073*v,.073)*bell(v-.162,.57))
        y-=(hi-lo)*.072*bell(u-.385,.209)*bell(v+1,.386)
    skin(s,B,a,p,8 if s.lo else 24,'z',sq=sq,layer=layer,warp=muscle if layer=='fur' else None,flat=.092)
    d=s.k['s'][-1]
    x,y,z=d['p'].transpose(2,0,1)
    lo,hi,w=[np.interp(z,s.chest[:,0],v) for v in s.chest[:,1:].T]
    v=2*(y-lo)/(hi-lo)-1
    u=(z-profile[0][0])/(profile[-1][0]-profile[0][0])
    # Countershading follows the ribs and sinks behind the scapula.
    shade=.716-.517*v-.195*np.cos(14*u+2*v)*np.exp(-v*v*2)
    shade+=.051*np.sin(56*u+v*6)*np.cos(17*v)
    d['c'][...,0]=np.clip(shade,.23,1)
    for k in range(len(p)-1):
        for m in range(8 if s.lo else 24):
            i=2*(k*(8 if s.lo else 24)+m)
            h=v[i:i+2].mean()
            col=mark(max(0,k-2),m,h,0) if mark and not s.lo else None
            if col is None and h<-.687+.082*cos(2*k):col=belly
            if col is not None:d['c'][i:i+2,:,:3]=hexc(col)
    s.ribs=d
    if sculpt and not s.lo:
        length=profile[-1][0]-profile[0][0]
        for q in sides:
            for k in range(3):
                z=profile[0][0]+length*(.526+.029*k+.076*q)
                inlay(s,q,'89745e' if k!=1 else 'b3a28b',z,.493-.097*k,-.014-.076*k,.078*length,(.004+.001*k)*length)
            # Scapular spine, triceps and the high iliac crest.
            for u0,v0,v1,bias,r in [(.224,.856,-.419,-.071,.06),(.274,.423,-.614,-.085,.042),(.812,.769,-.416,.102,.047)]:
                path=[]
                for t in np.linspace(0,1,9):
                    zz=profile[0][0]+length*(u0+(t-.5)*bias-.036*sin(t*pi))
                    y0,y1=[np.interp(zz,s.chest[:,0],arr) for arr in s.chest[:,1:3].T]
                    yy=.5*(y0+y1+(y1-y0)*(v0+(v1-v0)*t))
                    radius=length*r*(.083+.917*sin(t*pi)**.66)
                    path.append((q*(surface(s,yy,zz)-radius*.347),yy,zz,radius,radius*.512))
                skin(s,B,a,path,8,guide=(0,0,1),flat=.081,colors=[low,a,a,a,a,a,a,a,lit])


def surface(s,y,z):
    # Barycentric attachment to the actual deformed hide.
    tri=s.ribs['p']
    A,B0,C=tri.transpose(1,0,2)
    a0,b0=B0-A,C-A
    dy,dz=y-A[:,1],z-A[:,2]
    det=a0[:,1]*b0[:,2]-b0[:,1]*a0[:,2]
    det[np.abs(det)<1.e-12]=1.e-12
    u=(dy*b0[:,2]-dz*b0[:,1])/det
    v=(dz*a0[:,1]-dy*a0[:,2])/det
    valid=(u>=-.0001)&(v>=-.0001)&(u+v<=1.0001)
    return np.max((A[:,0]+u*a0[:,0]+v*b0[:,0])[valid],initial=0.)

def inlay(s,q,c,z0,top,bottom,slope,width):
    """A tapered streak fitted to the changing transverse sections."""
    rings=[]
    for i in range(11):
        t=i/10
        z=z0+slope*(t-.5)+.48*width*sin(t*pi)
        bot,ridge,r=[np.interp(z,s.chest[:,0],v) for v in s.chest[:,1:].T]
        u=top+(bottom-top)*t
        y=.5*((1+u)*ridge+(1-u)*bot)
        x=surface(s,y,z)
        w=width*(.08+.92*sin(pi*t)**.71)
        rings.append((q*(x+.012*width),y,z,w,.251*w))
    skin(s,B,c,rings,5,guide=(0,0,1),flat=.12)

def lock(s,j,p,m,t,w,c,tip=None,thick=.46,n=4,guide=(0,0,1)):
    # A bent bundle with a broad root hidden under the preceding coat.
    p,m,t=map(np.asarray,(p,m,t))
    d=t-p
    curl=np.cross(norm(d),guide)*w*s.r.uniform(-.42,.42)
    profile=[(p,.66),(.24*p+.76*m,1),(m*.49+t*.51+curl,.561),(t,.071)]
    skin(s,j,c,[(*a0,w*r,w*r*thick) for a0,r in profile],n,guide=guide,flat=.266,
         colors=[c,c,tip if tip is not None else c,tip if tip is not None else c])

def shags(s,j,p,m,t,w,c,tip=None,count=3,guide=(0,0,1)):
    p,m,t=map(np.asarray,(p,m,t))
    lock(s,j,p,m,t,w,c,tip,.603,5,guide)
    for i in range(count):
        off=np.array(guide)*w*s.r.uniform(-.82,.82)
        shift=(m-p)*.18
        lock(s,j,p+off*.48,m+shift+off,t+off*1.24+(t-m)*s.r.uniform(-.41,.207)+shift*.69,w*s.r.uniform(.254,.522),c,tip,.543,3,guide)

def fringe(s,j,p,d,r,c,tip,flare):
    x,y,z=p
    shags(s,j,p,(x+flare*.829,y-d*.396,z-1.322*r),(x+flare,y-d*s.r.uniform(.891,1.16),z+.547*r),r*.74,c,tip,2,(1,0,0))

def spine(s,neck,tail,chin,tc=low,layer='fur'):
    # First ring is buried inside the brisket. Last is under the occiput.
    J=[B,blend(B,N,.29),blend(B,N,.78),blend(N,U,.17),blend(N,U,.57),blend(N,U,.91),blend(U,H,.19),blend(U,H,.64)]
    s.piv.update(neck=(0,*neck[1][:2]),neck2=(0,*neck[4][:2]),head=(0,*neck[-1][:2]),tail=tail[0][:3])
    if neck[-1][0]-neck[1][0]>.425:
        y,z,w,d=neck[1]
        s.piv[N]=(0,y-.83*d,z+.22*w)
    elif layer=='fur':
        # Short-necked grazers roll the whole brisket forward about a low
        # pivot so the muzzle clears both forefeet as the head comes down.
        y,z,w,d=neck[1]
        s.piv[N]=(0,y-.796*d,z+.113*w)
    p=[(0,*r,w) for r,w in zip(neck,J)]
    p[0]=(0,*neck[0][:2],neck[0][2]*.73,neck[0][3]*.81,B)
    skin(s,B,a,rows(p,[0,2,4,6,7]) if s.lo else p,6 if s.lo else 16,paint=lambda i,k,y,x:chin if y>.72 else low if y<-.82 else lit if y>.34 else a,layer=layer)
    if not s.lo and layer=='fur':
        # The submandibular fold shares the parent neck weights.
        dew=[]
        for i in range(1,7):
            y,z,w,d=neck[i]
            tangent=norm(V(0,*neck[i+1][:2])-V(0,*neck[i-1][:2]))
            under=np.cross(tangent,V(1,0,0))
            pt=V(0,y,z)+under*d*.87
            dew.append((*pt,w*.398,w*(.247+.19*sin(i*.544)),J[i]))
        skin(s,B,chin,dew,7,flat=.146)
    tail=[(*r,r[3],B if i==0 else blend(B,T,.75) if i==1 else T) for i,r in enumerate(tail)]
    p=rows(tail,[0,1,len(tail)//2,-1]) if s.lo else tail
    skin(s,T,a,p,4 if s.lo else 9,colors=[a]+[tc]*(len(p)-1),layer=layer)
    if not s.lo:
        # Loose skin rolls across the ventral neck, merging under the jaw.
        for i in ([2,3,4,5,6] if layer=='skin' else [2,3,5]):
            y,z,w,d=neck[i]
            direction=norm(V(0,*neck[i+1][:2])-V(0,*neck[i-1][:2]))
            under=np.cross(direction,V(1,0,0))
            fold=[]
            for u in np.linspace(-1.44,1.44,11):
                radius=w*(.046+.095*cos(u))
                depth=(.995 if layer=='skin' else .941)+.018*sin(i*4)-.13*(u/1.44)**4
                X=V(w*sin(u)*depth,y,z)+under*d*cos(u)*depth+direction*w*(.044*u*u-.03)
                fold.append((*X,radius,radius*.71))
            skin(s,J[i],chin if layer=='skin' else a,fold,4,layer=layer,flat=.11)
    return J

def limbs(s,front,hind,sock,hoof=ink,kind='deer'):
    """Shoulder, olecranon, carpus and fetlock. Hind sections follow
    the hip, forward stifle, Achilles and projecting point of the hock."""
    first=len(s.k['s'])
    for rear,params in enumerate([front,hind]):
        x,z,top,knee,r,depth,bend,base,sole=params
        for q,sd in zip(sides,'lr'):
            key='fh'[rear]+sd
            u,l=key+'u',key+'l'
            X=q*x
            kz=z+bend
            s.piv[u]=(X,top,z);s.piv[l]=(X,knee,kz)
            s.piv[B]=(0,front[2],0)
            heavy=kind in ['ox','hog','ram']
            hard=.542 if heavy else .456
            D=top-knee
            ankle=sole*1.58
            cap=min(.63*D,1.26*depth)
            section=[
             (top+cap,z+depth*(.29 if not rear else -.194),.346,.394,.449,B),
             (top+cap*.632,z+(.235 if not rear else -.031)*depth,.803,.779,.794,blend(B,u,.05)),
             (top+cap*.263,z,1.033,.95,.984,blend(B,u,.21)),
             (top,z,1.066,.982,1,blend(B,u,.412)),
             (top-D*.22,z+depth*(-.18 if rear else .12),1,.84,1,blend(B,u,.76)),
             (top-D*.43,z+depth*(-.31 if rear else .24),.81,.68 if rear else .54,1,u),
             (top-D*.61,z+depth*(-.19 if rear else .17),.69,.54 if rear else .41,1,u),
             (knee+.19*D,kz+depth*(-.24 if rear else .054),hard,.32,1,blend(u,l,.055)),
             (knee+.067*D,kz,hard*1.06,.31,1,blend(u,l,.28)),
             (knee,kz,hard*1.1,.34,1,blend(u,l,.51)),
             (knee-.095*D,kz-.09*r,hard*.94,.28,1,blend(u,l,.82)),
             (knee*.72+ankle*.28,kz*.76+base*.24,hard*.72,.205,1,l),
             (ankle+.11*D,base+.31*r,hard*.75,.214,1,l),
             (ankle,base+.27*r,hard*1.07,.304,1,l),
             (sole*1.16,base+.13*r,hard*.91,.253,1,l),
             (sole*.69,base,hard*.87,.25,1,l)]
            p=[(X*dx,y,zz,r*w,depth*d,j) for y,zz,w,d,dx,j in section]
            if s.lo:
                p=rows(p,[0,3,5,9,12,14])+[(X,0,base-.24*r,r*.756,r,l)]
                skin(s,B,a,p,5,'y',sq=.81,colors=[a,a,a,sock,sock,hoof,hoof])
                continue
            skin(s,B,a,p,10,'y',sq=.88,flat=.103,colors=[a,a,a,a,a,a,a,low,low,sock,sock,sock,sock,sock,sock,sock],paint=lambda i,k,y,x:lit if i<8 and y<-.85 else None)
            hide=s.k['s'][-1]
            # Break the limb into a bony lateral ridge and a flexor belly.
            xx,yy,zz=hide['p'].transpose(2,0,1)
            h=(top-yy)/D
            xx+=q*r*(.219*np.exp(-((h-.24)/.29)**2-((zz-z)/depth+.29)**2*4)-.065*np.exp(-((h-.69)/.14)**2))
            # Match the normals to the outside of the flexor.
            nn=hide['n']
            amt=np.exp(-((h-.24)/.29)**2-((zz-z)/depth+.29)**2*4)
            nn[...,1]-=nn[...,0]*q*r*(.438*(h-.24)*amt/(.29**2*D)-.13*(h-.69)*np.exp(-((h-.69)/.14)**2)/(.14**2*D))
            nn[...,2]+=nn[...,0]*q*r*1.752*((zz-z)/depth+.29)*amt/depth
            hide['n']=norm(nn)
            mud=np.clip((knee*1.106-yy+.053*D*np.sin(17*zz/r+8*xx/r))/(.51*knee),0,1)
            mud*=.67+.205*np.cos(xx*41/r+zz*29/r+yy*8/r)
            basecol=hide['c'][...,:3]
            stain=(yy<knee+.068*D)
            basecol[stain]=hexc(sock)*(1-mud[stain,None])+hexc('524437')*mud[stain,None]
            if kind=='camel':
                skin(s,l,'574738',[(X,y*sole,base-r*z0,r*w,d*r) for y,z0,w,d in [(0,.438,.845,1.023),(.266,.44,.981,1.119),(.516,.41,.969,1.081),(.917,.14,.662,.771),(1.21,.091,.437,.54)]],10,'y',sq=.74,layer='skin')
            for side in sides:
                pad=kind=='camel'
                width=(.43 if heavy else .377)*r
                skin(s,l,hoof,[(X+side*dx*width,sole*y,base+dz*r-(.912*r if pad else 0),width*w*r0,d*r*r0*(.726 if pad else 1)) for dx,y,dz,w,d,r0 in [
                 (1,0,-.31,.88,.94,.96),(1.01,.17,-.32,1,.99,1),(.94,.53,-.21,.94,.91,1),(.77,.9,0,.78,.66,1),(.59,1.03,.046,.72,.57,1)]],8,'y',sq=.68 if not pad else .9,layer='leather',colors=[ink,hoof,hoof,hoof,sock])
                if kind=='hog' or (rear and not pad):
                    blade(s,l,hoof,(X+side*.23*r,ankle,r*.52+base),(X+side*.31*r,ankle*.91,r*.84+base),(X+side*.37*r,ankle*.72,r*1.019+base),r*.19,.84,n=5,layer='leather')
            # Oblique muscle and the thin ridge behind the cannon.
            blade(s,u,a,(X+q*r*.47,top+.03*D,z),(X+q*r*.849,top-.32*D,z+depth*(.17 if rear else -.12)),(X+q*r*.38,knee+D*.18,kz-.21*depth),r*.496,.38,guide=(0,0,1),end=low)
            blade(s,l,sock,(X,knee-.03*D,kz+.14*depth),(X,(knee+ankle)*.5,(base+kz)*.5+.26*depth),(X,sole*1.35,base+.51*r),r*.233,.71,n=6)
            if kind in ('ox','ram','camel'):
                blade(s,l,sock,(X,ankle+.45*r,base),(X,ankle,base+.51*r),(X,.87*sole,base+1.24*r),r*.49,.74,end=low)
    # At the gathered gallop the hind legs pass outside the front pair.
    # Put the feet on separate tracks and shear the upper limb gradually.
    tracks={'ram':(.109,.261),'ox':(.211,.562),'fleet':(.073,.184),
            'elk':(.135,.333),'camel':(.14,.354),'hog':(.157,.394),'hart':(.078,.197)}
    for d in s.k['s'][first:]:
        joint=int(d['j'][...,0].max())
        joint=max(joint,int(d['j'][...,1].max()))
        upper=joint-joint%2
        X,top,_=s.piv[JN[upper]]
        knee=s.piv[JN[upper+1]][1]
        target=np.sign(X)*tracks[kind][int(upper>=8)]
        s.piv[JN[upper+1]]=(target,knee,s.piv[JN[upper+1]][2])
        x,y=d['p'][...,0],d['p'][...,1]
        t=np.clip((top-y)/(top-knee),0,1)
        squeeze=.19 if kind in ('ox','hog','ram') else .154
        delta=target-X-squeeze*(x-X)
        x+=delta*t
        n=d['n']
        n[...,0]/=1-squeeze*t
        n[...,1]+=n[...,0]*delta/(top-knee)*((t>0)&(t<1))
        d['n']=norm(n)


# Transverse sections from occiput to muzzle. Height is measured from the
# atlas joint, depth along the tilted nasal plane. The upper lip is part of
# this surface. Each mandible has its own angle, chin and rise to the hinge.
skulls={
 # Mouflon. Convex forehead and narrow, tucked lower jaw.
 'ram':([(-.36,.42,-.47,.43),(-.13,.89,-.84,.94),(.09,1.04,-.86,1),(.27,1.04,-.71,.96),(.43,.95,-.55,.79),(.59,.84,-.45,.68),(.75,.69,-.42,.62),(.9,.51,-.42,.59),(1,.31,-.4,.51),(1.04,.15,-.34,.4)],
        (.22,.29,.13,.9,.47,.32),(.68,-1.01,.96,-.67,.48),'473f3a','73675a','423931'),
 # Gaur. Massive poll, deep masseter, dropped boss and spreading wet muzzle.
 'ox':([(-.42,.47,-.52,.58),(-.14,.93,-.93,1),(.06,1.06,-1.02,1.11),(.26,1.03,-.82,1.07),(.41,.86,-.67,.92),(.55,.62,-.55,.75),(.7,.48,-.49,.71),(.84,.49,-.51,.84),(.969,.49,-.54,.93),(1.04,.32,-.46,.85)],
       (.31,.29,.19,1.05,-.34,.35),(.91,-1.11,.98,-.84,.71),'433832','73624d','383331'),
 # Saiga. Short bony bridge, pendant inflatable nasal chambers.
 'fleet':([(-.38,.32,-.32,.3),(-.16,.83,-.71,.79),(.06,1,-.95,1),(.24,.95,-.77,.99),(.39,.82,-.59,.78),(.51,.71,-.48,.61),(.68,.76,-.41,.62),(.828,.8,-.39,.73),(.986,.57,-.52,.78),(1.047,.22,-.78,.675),(1.039,-.11,-.89,.542)],
          (.277,.206,.072,1.31,1.1,.46),(.65,-1,.873,-.658,.42),'826c53','b4a486','605449'),
 # Wapiti. Deep cheek below a high orbit, long concave nasal bridge.
 'elk':([(-.48,.45,-.44,.36),(-.25,.91,-.9,.846),(.02,1.13,-1.09,1),(.214,1.05,-.966,.976),(.382,.804,-.68,.823),(.524,.585,-.49,.606),(.69,.493,-.39,.496),(.842,.531,-.375,.562),(.97,.467,-.368,.671),(1.061,.29,-.32,.574)],
       (.259,.293,.099,1.43,.42,.402),(.812,-1.159,1,-.668,.52),'46413e','867f72','302e2c'),
 # Bactrian camel. High orbit, dish, rising nose and parted upper lip.
 'camel':([(-.4,.38,-.56,.39),(-.19,.843,-.997,.876),(.025,1.03,-1.116,1),(.221,.979,-.945,.954),(.375,.782,-.64,.758),(.51,.532,-.479,.546),(.671,.465,-.38,.476),(.831,.573,-.31,.584),(.957,.653,-.292,.7),(1.05,.539,-.297,.68),(1.087,.316,-.246,.554)],
         (.226,.31,.092,.61,.881,.357),(.814,-1.165,1.027,-.674,.538),'876d50','b49c79','65503d'),
 # Warthog. Wedge, high rear orbits, blunt terminal rooting disc.
 'hog':([(-.48,.55,-.48,.52),(-.145,1.1,-.917,.9),(.074,1.19,-1,1.029),(.233,1.042,-.915,1.089),(.422,.872,-.753,1.048),(.586,.674,-.638,.872),(.747,.58,-.547,.734),(.911,.625,-.51,.718),(1.007,.747,-.546,.842),(1.07,.691,-.486,.806)],
        (.203,.455,.217,.776,.951,.428),(.916,-1.151,.945,-.746,.632),'3d3936','534941','50443d'),
 # Land tortoise. Broad cranium, flat roof and short, overhanging tomium.
 'shell':([(-.55,.361,-.378,.482),(-.237,.733,-.741,.949),(.005,.855,-.876,1.087),(.237,.841,-.841,1.13),(.466,.767,-.688,1.017),(.636,.734,-.539,.886),(.743,.667,-.383,.808),(.874,.536,-.389,.528),(.957,.454,-.292,.318)],
          (.516,.223,.279,0,0,0),(.992,-.96,.928,-.738,.644),'585841','887d55','756b4d'),
 # Roe. Dainty wedge with a pronounced lacrimal pit and small slate muzzle.
 'hart':([(-.394,.39,-.428,.428),(-.206,.809,-.859,.793),(.061,1.016,-.974,1.004),(.253,.965,-.804,.981),(.414,.737,-.614,.754),(.59,.481,-.414,.495),(.753,.359,-.403,.409),(.888,.373,-.404,.437),(.982,.314,-.368,.474),(1.024,.193,-.337,.413)],
       (.308,.19,.103,1.343,.766,.512),(.773,-1.087,.966,-.625,.372),'78634f','b9a689','363330')
}

def palate(s,P,kind,c):
    # Stitch each half of the last skull section to the nostril rim, turn
    # the surface back inside and close at depth. Both sides share a septum.
    w=P[0,0]; top=P[-6,1];bot=P[6,1];z=P[0,2]
    tri=[];tone=[]
    for q in sides:
        mid=np.linspace(P[6],P[-6],7)[1:-1]
        if kind=='camel':mid[:,2]+=[.095,.067,.041,.018,.012]
        rim=np.vstack((P[np.arange(-6,7)],mid))
        center,level,rx,ry,slant={
          'hog':(.47,.516,.189,.267,.118),'shell':(.498,.792,.154,.064,.037),
          'camel':(.552,.625,.28,.114,.11),'ox':(.631,.559,.232,.148,.078),
          'fleet':(.468,.421,.247,.258,-.121),'ram':(.548,.554,.232,.131,.082),
          'hart':(.573,.567,.217,.151,.102),'elk':(.584,.562,.236,.149,.105)}[kind]
        a0=np.r_[np.linspace(-pi/2,pi/2,13),np.linspace(pi/2,1.5*pi,7)[1:-1]]
        u=np.cos(a0);v=-np.sin(a0)
        x=w*(center+rx*u*(1+.23*v))
        y=bot+(top-bot)*(level+ry*v+slant*u)
        aperture=np.array([x,y,z-.148+.301*(x-center*w)+.013*v]).T
        if kind=='camel':aperture[:,2]=z-.076+.232*(x-center*w)
        if kind=='shell':aperture[:,2]=P[-6,2]-.065-.041*(1-v)
        axis=np.mean(aperture,0)
        for size,depth,col in [(1.248,.023,c),(1.,0,c),(.827,.046,'302a24'),(.568,.154,'161414')]:
            inner=axis+(aperture-axis)*size+[0,0,depth]
            for i in range(len(rim)):
                tri.extend([[rim[i-1],rim[i],inner[i]],[rim[i-1],inner[i],inner[i-1]]])
                tone.extend([col,col])
            rim=inner
        for i in range(1,len(rim)-1):
            tri.append([rim[0],rim[i],rim[i+1]]);tone.append('120f0f')
        if q<0:tri=[np.asarray(t)[::-1]*[-1,1,1] for t in tri]
    pos=np.asarray(tri)
    nn=norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]))
    col=np.broadcast_to(np.array([hexc(t) for t in tone])[:,None],pos.shape)
    # Average the long triangles of the muzzle, preserving the sharp turn
    # inward along the alar rim.
    idx=np.unique(pos.reshape(-1,3).round(6),axis=0,return_inverse=True)[1].ravel()
    total=np.zeros((len(pos)*3,3))
    np.add.at(total,idx,np.repeat(nn,3,axis=0))
    avg=norm(total[idx]).reshape(pos.shape)
    normal=norm(avg*.91+nn[:,None]*.09)
    with s.on(H):s.tri(pos,normal,None,'skin',col)

def face(s,W,D,F,tilt,kind):
    profile,(ef,ey,cant,ex,eyr,er),(jaw,depth,lip,chin,jw),hide,light,nose=skulls[kind]
    turtle=kind=='shell';hog=kind=='hog';camel=kind=='camel'
    layer='skin' if turtle or hog else 'fur'
    length=F/W
    def h(x,y,f):return (x,y,-length*f)
    def span(f):
        top,bot,w=[np.interp(f,np.array(profile)[:,0],v) for v in np.array(profile).T[1:]]
        return (top+bot)*.5,(top-bot)*.5,w
    def side(f,y):
        o,b,w=span(f)
        return w*max(.004,1-abs((y-o)/b)**2.52)**.396
    with s.at(s.piv[H],(-tilt,0,0),(W,D,W)):
        p=[(*h(0,(t+b)*.5,f),w,(t-b)*.5) for f,t,b,w in profile]
        if s.lo:
            skin(s,H,hide,rows(p,[0,2,4,6,-1]),6,'z',sq=.81,colors=[hide,hide,hide,hide,nose])
        else:
            def model(P):
                x,y,z=P.transpose(2,0,1)
                f=-z/length
                x*=1-.104*np.exp(-((f-ef)/.123)**2-((y-ey)/.215)**2)
                z-=np.maximum(0,(f-.78)*3.27)*(.146-.27*x*x)
                if turtle:
                    z-=np.maximum(0,f-.58)*.536*(1-y)
                    y-=np.maximum(0,f-.654)*.529*(1-y)**2*(1-.83*abs(x))
                if camel:z[-1,6]+=.095
                if hog:y+=.141*np.maximum(0,f-.702)
            def pigment(i,k,d,x):
                if turtle and (i>=len(p)-3 or (i>=5 and d>.44)):return nose
                if i>=len(p)-2:return nose
                if d>.851:return light
                if i<5 and d<-.78:return hexc(hide)*.743
                return hide
            end=skin(s,H,hide,p,24,'z',sq=.793,paint=pigment,layer=layer,warp=model,flat=.134,open_end=True)
            palate(s,end[-1],kind,nose)
            lowlip=-.368 if kind=='fleet' else profile[-2][2]
            rings=[(-.146,-.261,depth+.22,jaw*.69),(.076,-.364,depth,jaw),(.246,-.395,depth+.028,jaw*1.06),
                   (.443,-.351,depth+.165,jaw*.81),(.636,-.269,chin-.061,jw*.971),
                   (lip-.091,lowlip+.036,chin,jw*1.09),(lip,lowlip+.029,chin+.039,jw),(lip+.049,lowlip-.041,chin+.104,jw*.64)]
            skin(s,H,light,[(*h(0,.5*(t+b),f),w,.5*(t-b)) for f,t,b,w in rings],14,'z',sq=.801,
                 colors=[hide,hide,hide,light,light,light,hexc(light)*.84,hexc(light)*.62],layer=layer,flat=.109)
        for q in sides:
            if er:
                # folded concha with dark interior and pale worn margins
                ep=[(q*(.652+ex*t),.44+eyr*t+.093*sin(pi*t),.063+(.61 if kind in ('hart','elk','fleet') else .82)*t,er*w,er*d) for t,w,d in [(0,.376,.281),(.38,.79,.347),(.647,1,.398),(.836,.711,.231),(1,.159 if camel else .034,.061)]]
                skin(s,H,hide,rows(ep,[0,2,4]) if s.lo else ep,3 if s.lo else 9,guide=(0,1,0),colors=[hide,light,hide] if s.lo else [hide,hide,light,hide,hexc(hide)*.44])
                if not s.lo:
                    skin(s,H,hide,[(x,y,z-d*.912,w*.737,d*.324) for x,y,z,w,d in ep[1:]],6,guide=(0,1,0),colors=['392f27','604d41','927664',hide])
            if s.lo:continue
            def relief(pts,c=hide,n=6,ratio=.58):
                skin(s,H,c,[(*h(q*(side(f,y)+dx),y,f),r,r*ratio) for f,y,dx,r in pts],n,guide=(0,1,0),layer=layer,flat=.16)
            # Zygoma and rear jaw fan, then the supraorbital shelf.
            relief([(-.224,-.302,-.176,.113),(-.043,-.319,-.046,.395),(.128,-.365,-.037,.416),(.297,-.246,-.007,.28),(.443,-.212,-.106,.038)],hexc(hide)*1.052,9,.42)
            relief([(ef-.303,ey+.151,-.102,.073),(ef-.159,ey+.129,-.01,.179),(ef-.028,ey+.151,.027,.141),(ef+.081,ey+.102,.01,.103),(ef+.211,ey-.056,-.052,.018)],hide,8,.812)
            sx=side(ef,ey)
            with s.at(h(q*(sx+.033),ey,ef),(.62*tilt-2,q*cant*57,0),1.13 if turtle else .95):
                gem(s,H,'181311',(0,0,0),(.101,.083,.145),8,layer='glassdark')
                gem(s,H,'9a9484',(q*.081,.02,-.026),(.021,.011,.015),4)
                for k in sides:
                    lid=[(q*x,k*y,z,r,r*.78) for x,y,z,r in [(.004,.001,-.173,.028),(.058,.071,-.081,.041),(.062,.093,.029,.046),(.035,.071,.102,.041),(-.028,.01,.191,.029)]]
                    skin(s,H,hexc(hide)*(.84 if k<0 else 1.1),lid,7,guide=(0,1,0),layer='skin',flat=.117)
            relief([(ef-.083,ey-.162,-.036,.044),(ef+.017,ey-.163,.026,.058),(ef+.123,ey-.216,.021,.05),(.58,-.121,-.043,.009)],hexc(hide)*1.23)
            if turtle:
                # Hooked cutting rim sweeps back to the jaw hinge.
                skin(s,H,'786e4c',[(*h(q*x,y,f),r,r*.66) for x,y,f,r in [
                    (.891,-.246,.52,.021),(.813,-.268,.659,.083),(.689,-.264,.78,.143),
                    (.513,-.284,.877,.142),(.286,-.347,.996,.131),(.078,-.521,1.089,.091),
                    (.006,-.657,1.126,.039)]],8,guide=(0,1,0),layer='skin',flat=.32)
                for i in range(3):
                    relief([(-.251,.454-i*.193,-.069,.069),(-.081,.39-i*.194,.015,.101),(.136,.292-i*.177,.019,.089),(.338,.15-i*.161,-.05,.018)],'666143')
            elif hog:
                for f,y,r in [(.39,-.068,.255),(.17,-.414,.203)]:
                    x=side(f,y)
                    skin(s,H,hide,[(*h(q*(x+g),y+b,f+t),w*r,w*r*.93) for g,b,t,w in [(-.129,0,0,.847),(.065,0,0,1),(.218,.064,-.036,.668),(.356,.211,-.092,.12)]],8,'x',guide=(0,1,0),colors=[hide,hide,'56483d','73614e'],layer='skin')
            else:
                relief([(ef+.103,ey+.094,-.066,.037),(.518,.266,-.036,.079),(.723,.211,-.017,.071),(.894,.191,-.054,.014)],hexc(hide)*1.142,7)
                if camel:
                    skin(s,H,'836949',[(*h(q*x,y,f),w,d) for x,y,f,w,d in [
                        (.279,-.204,.946,.254,.148),(.319,-.232,1.016,.308,.191),
                        (.269,-.246,1.086,.271,.169),(.214,-.208,1.137,.195,.133),
                        (.189,-.194,1.148,.126,.083)]],9,'z',layer='skin',flat=.167)
                    relief([(.733,-.11,-.054,.097),(.911,-.105,.007,.156),(1.01,-.158,.023,.187),(1.075,-.174,-.143,.129)],'907657',8,.617)

def puff(s):
    # A low mountain ram. Swept curls become progressively longer at the bib.
    barrel(s,[(-.493,.531,.818,.14),(-.428,.391,.94,.267),(-.307,.34,1.008,.334),(-.2,.323,1,.356),(-.08,.318,.975,.359),(.065,.345,.968,.352),(.203,.396,.986,.329),(.328,.407,.97,.321),(.442,.45,.9,.24),(.505,.548,.799,.139),(.536,.612,.757,.062)],lit,[0,2,4,6,8,9])
    limbs(s,(.176,-.283,.503,.227,.092,.146,-.022,-.302,.084),(.175,.297,.548,.24,.104,.168,.076,.291,.09),coal,'39342f','ram')
    J=spine(s,[(.657,-.22,.243,.24),(.674,-.343,.293,.319),(.703,-.421,.304,.311),(.746,-.483,.266,.257),(.794,-.536,.222,.236),(.83,-.58,.188,.194),(.85,-.608,.144,.156),(.864,-.639,.116,.113)],[(0,.767,.41,.069),(0,.787,.538,.088),(0,.763,.587,.1),(0,.697,.644,.072),(0,.644,.651,.015)],lit,lit)
    face(s,.171,.174,.321,36,'ram')
    antler(s,[(.107,.986,-.637,.084),(.202,1.049,-.566,.093),(.298,1.019,-.525,.089),(.363,.913,-.529,.079),(.371,.791,-.599,.064),(.328,.761,-.706,.047),(.296,.821,-.766,.032),(.301,.891,-.767,.005)],['494035','6f5d48','897257','a58d69','a99270','8d775e','b7a37d',bone],6,9,far=[0,1,2,3,4,5,6,7])
    for q in sides:
        if s.lo:
            for k in range(6):
                z=-.37+.31*(k%3)
                blade(s,B,a,(q*.21,.84,z),(q*.374,.696-.16*(k//3),z+.1),(q*.326,.388-.09*(k//3),z+.188),.157,.74)
            blade(s,H,a,(0,.933,-.526),(q*.101,1.11,-.666),(q*.099,.987,-.854),.081)
            continue
        for k in range(35):
            t=(k+.48*s.r.random())/35
            z=-.465+.939*((t*7.83)%1)
            u=1.37*t
            y=.962-.312*u-.308*z*z
            x=.366*(1-1.46*z*z)
            reach=s.r.uniform(.18,.354)*(.83+.24*t)
            root=(q*x*(.277+.376*sin(2*u)),y+.12,z)
            mid=(q*(x*(.822+.38*sin(2.3*u))+.025),y-.055,z+.031+.036*sin(k*5))
            tip=(q*x*(1.201-.24*u+.053*sin(26*k)),max(.219,y-reach),z+.132+.066*sin(k*9))
            w=s.r.uniform(.078,.134)
            col=A_(s.r.uniform(.423,.837)+.106*t)
            shags(s,B,root,mid,tip,w,col,'665542' if tip[1]<.361 else A_(.708),1)
            if k in (18,24,32):
                gem(s,B,'544329',np.array(mid)*.46+np.array(tip)*.54+V(q*.022,0,0),(.026,.036,.031),5,layer='leather')
        for k in range(8):
            z=-.421+.114*k
            lock(s,B,(0,.84,z),(q*.134,1.066-.271*z*z,z+.081),(q*.269,.819+.078*sin(k*3),z+.211),.118,a,lit,.696,4)
        for k in range(5):
            shags(s,J[2],(q*(.008+.041*k),.774,-.436),(q*(.017+.058*k),.594,-.638+.018*k),(q*(.012+.072*k),.348+.089*sin(k*2.5),-.506+.014*k),.079,a,'79674e',2,(1,0,0))
            lock(s,H,(q*(.009+.011*k),.971-.007*k,-.557),(q*(.014+.032*k),1.099-.017*k,-.692),(q*(.019+.042*k),1.002-.023*k+.043*sin(k+q*.57),-.842+.008*k),.047,a,lit,.7,4,(1,0,0))
        shags(s,H,(q*.054,.712,-.703),(q*.068,.622,-.779),(q*.042,.442,-.751),.044,'645645','44362d',2,(1,0,0))

def moorback(s):
    # Peat ox, high yoke, low pelvis. The moor grows in shelves on its mantle.
    barrel(s,[(-1.24,1.29,1.79,.223),(-1.143,1,1.95,.399),(-.961,.813,2.09,.524),(-.747,.732,2.209,.599),(-.562,.71,2.211,.616),(-.319,.717,2.12,.604),(-.084,.767,2.022,.582),(.211,.834,1.984,.542),(.488,.975,2.016,.471),(.742,.992,2.045,.5),(.934,.916,2,.468),(1.144,1.056,1.887,.361),(1.265,1.29,1.693,.199),(1.303,1.405,1.58,.088)],'79634b',[0,2,4,6,8,10,12],sq=.88)
    limbs(s,(.342,-.798,1.258,.578,.236,.406,-.052,-.842,.227),(.301,.839,1.299,.585,.225,.399,.153,.863,.207),'39342c','39342f','ox')
    J=spine(s,[(1.535,-.501,.412,.449),(1.523,-.79,.533,.614),(1.534,-.916,.53,.613),(1.544,-1.074,.459,.552),(1.56,-1.198,.415,.489),(1.537,-1.336,.369,.42),(1.503,-1.444,.315,.336),(1.487,-1.526,.217,.24)],[(0,1.716,1.151,.089),(0,1.601,1.326,.085),(.01,1.27,1.398,.053),(.02,.978,1.413,.074),(.034,.763,1.457,.129),(.069,.473,1.514,.02)],'534334',coal)
    face(s,.381,.369,.658,35,'ox')
    antler(s,[(.194,1.734,-1.527,.159),(.371,1.776,-1.532,.171),(.571,1.708,-1.58,.137),(.721,1.711,-1.672,.11),(.831,1.803,-1.771,.093),(.874,1.954,-1.832,.066),(.853,2.103,-1.854,.039),(.784,2.229,-1.842,.007)],['372d26','604937','86745a','a18d6a','c7b68e','b09e7c','76614d','352d29'],4,8,far=[0,1,3,4,5,7])
    turf=['33372a','444832','606442','777750','505134']
    for q in sides:
        for i in range(13 if not s.lo else 3):
            z=-1.09+i*(.173 if not s.lo else .76)
            w=.539-.093*z-.081*z*z
            y=1.604-.132*z-.143*z*z+.061*sin(i*3)
            L=.653+.173*cos(i*2)-.223*z
            blade(s,B,A_(.47+.14*sin(3*i)),(q*w*.69,y+.238,z),(q*w*1.17,y-.144,z+.153),(q*(w+.051),y-L,z+.302+.134*cos(i*2.1)),.135 if not s.lo else .41,.553,low,guide=(0,0,1))
            if not s.lo:
                for h0 in range(2):
                    zz=z+.107*h0
                    lock(s,B,(q*w*.713,y+.156,zz),(q*(w+.143),y-.204,zz+.113),(q*(w+.096),y-L*s.r.uniform(.69,1.27),zz+.194+.158*sin(i)),.078,A_(s.r.uniform(.38,.74)),'372f28',.61,3)
                blade(s,B,a,(q*w*.67,y+.302,z),(q*(w+.113),y+.049,z+.166),(q*(w+.119),y-.321+.11*cos(i*2),z+.469),.118,.53,a,guide=(0,0,1))
        for i in range(4 if not s.lo else 1):
            blade(s,H,low,(q*(.026+.067*i),1.332,-1.734+.036*i),(q*(.046+.085*i),1.058,-1.768+.053*i),(q*(.021+.097*i),.626+.073*i,-1.611+.035*i),.119 if not s.lo else .22,.736,'382f2b')
            if not s.lo:
                shags(s,H,(q*(.019+.069*i),1.824,-1.453),(q*(.069*i+.053),1.903-.045*i+.028*sin(i*3),-1.754),(q*(.098*i+.035),1.662+.091*cos(i*2+q*.52),-1.897+.042*i),.093,low,a,1,(1,0,0))
    for i in range(5):
        z=-.903+.387*i
        y=[2.066,2.159,1.993,1.89,1.926][i]
        w=[.428,.552,.54,.442,.362][i]
        skin(s,B,moss,[(0,y-.211,z,w*.7,.229),(0,y+.046,z+.046,w,.33),(0,y+.177,z+.152,w*.621,.279),(0,y+.214,z+.236,w*.273,.109)],4 if s.lo else 10,'y',colors=[moss,turf[1],turf[2],turf[3]],layer='mossrock')
        if s.lo:continue
        for q in sides:
            for k in range(3):
                blade(s,B,turf[1],(q*w*.45,y+.059,z-.106+.137*k),(q*w*.878,y+.194-.067*k,z+.076+.112*k),(q*w*1.281,y-.102-.086*k,z+.271+.131*k),.138,.37,turf[(k+i)%3+2],n=4,guide=(0,0,1))
        for k in range(4):
            x=.18*sin(i*5+k*2)
            blade(s,B,moss,(x,y+.067,z+.112),(x+.042,y+.23,z+.166),(x+.103,y+.306+.078*sin(k*4+i),z+.346),.058,.41,'918759',n=4)


def flower(s,j,p,r,c,n=5):
    x,y,z=p
    for k in range(n):
        u=k*2*pi/n+.28
        blade(s,j,c,p,(x+.548*r*cos(u),y+.32*r,z+.548*r*sin(u)),(x+r*cos(u),y+r*(.625+.14*sin(u*3)),z+r*sin(u)),r*.386,.53,'ffe1c0',n=5,guide=(-sin(u),0,cos(u)))
    gem(s,j,'ffc858',(x,y+.27*r,z),(r*.32,r*.34,r*.32),5)


def fleet(s):
    # Deep sternum, wasp waist, double spiral and a black shoulder sash.
    def race(i,k,y,x):
        if -.71<y<-.31 and 2<=i<=9:return coal
        if i>=10 and y<.28:return milk
    barrel(s,[(-.598,1.001,1.17,.065),(-.553,.903,1.219,.113),(-.466,.837,1.269,.153),(-.377,.802,1.309,.166),(-.286,.798,1.299,.18),(-.19,.831,1.26,.186),(-.066,.875,1.233,.17),(.051,.931,1.231,.139),(.182,.985,1.242,.128),(.294,.965,1.268,.149),(.414,.909,1.279,.173),(.545,.964,1.237,.147),(.614,1.053,1.177,.071),(.635,1.101,1.133,.022)],milk,[0,2,4,6,8,10,12],mark=race,sculpt=True)
    limbs(s,(.106,-.392,.999,.497,.069,.116,-.036,-.407,.076),(.105,.411,1.058,.462,.089,.17,.115,.409,.084),'958571',coal,'fleet')
    J=spine(s,[(1.067,-.276,.127,.144),(1.129,-.392,.158,.187),(1.196,-.472,.141,.161),(1.305,-.537,.119,.144),(1.414,-.593,.097,.123),(1.52,-.623,.086,.116),(1.598,-.664,.087,.098),(1.656,-.714,.084,.087)],[(0,1.184,.51,.048),(0,1.17,.629,.045),(0,1.2,.708,.054),(0,1.251,.765,.051),(0,1.34,.791,.007)],milk,ink)
    face(s,.106,.12,.292,29,'fleet')
    for q in sides:
        p=[]
        for i in range(25):
            f=i/24
            r=.037*(1-.96*f**1.91)*(1+.071*(i%2))
            p.append((q*(.057+.102*f+.049*sin(3.5*pi*f)),1.727+.769*f,-.701+.164*f-.043*sin(3.5*pi*f+.57),r))
        idx=range(0,25,3) if s.lo else range(25)
        skin(s,H,ink,rows(p,idx),4 if s.lo else 9,layer='leather',colors=[('947b56' if i in [3,7,11,17] else '51483c' if i%2 else '312d29') for i in idx])
        if s.lo:
            for i in [2,4,6]:
                y=1.117+.078*i;z=-.412-.035*i
                blade(s,J[i],coal,(q*.016,y,z),(q*.036,y+.083,z+.081),(q*.022,y+.166,z+.127),.066)
            continue
        for i in range(6):
            inlay(s,q,coal,-.206+.092*i,.83-.15*(i%2),-.418+.174*(i%2),-.106,.033-.005*(i%2))
        inlay(s,q,milk,-.273,.4,-.381,-.103,.013)
        for i in range(6):
            y,z,w,d=[(1.244,-.481,.118,.154),(1.311,-.534,.111,.139),(1.38,-.572,.098,.123),(1.453,-.597,.093,.111),(1.518,-.627,.088,.098),(1.586,-.656,.074,.092)][i]
            shags(s,J[i+1],(q*.02,y-.047,z+d*.247),(q*.028,y+.018,z+d*.951),(q*.039,y+.091+.039*sin(i*4),z+d+.097+.031*cos(i*2)),.056,coal,'715c45',2,(1,0,0))
            blade(s,J[i+1],milk,(q*w*.29,y,z-d*.366),(q*w*.693,y-.044,z-d*.649),(q*w*.65,y-.132,z-d*.517),.048,.46)
        for i in range(4):
            blade(s,T,coal,(q*.004*i,1.17,.633),(q*(.019+.006*i),1.214,.732),(q*.022*i,1.34-.022*i,.792+.021*i),.038,.59,ochre,n=5)
        for i in range(3):
            blade(s,H,'72604e',(q*.066,1.64,-.726+.019*i),(q*.099,1.626,-.719+.016*i),(q*.115,1.57+.013*i,-.655+.017*i),.021,.48,milk)

def frostelk(s):
    # Long slanted scapula, level saddle, immense upswept ice rack.
    barrel(s,[(-.913,1.398,1.882,.146),(-.861,1.252,1.984,.218),(-.711,1.132,2.032,.274),(-.536,1.094,2.086,.321),(-.411,1.108,2.057,.339),(-.25,1.132,1.973,.333),(-.031,1.207,1.925,.315),(.178,1.295,1.92,.284),(.397,1.37,1.94,.261),(.58,1.33,1.987,.289),(.701,1.246,1.99,.321),(.868,1.301,1.911,.274),(.984,1.491,1.788,.145),(1.013,1.605,1.741,.053)],'b7b3a7',[0,2,3,6,8,10,12],sculpt=True)
    limbs(s,(.188,-.587,1.482,.742,.129,.224,-.038,-.593,.132),(.181,.676,1.542,.677,.147,.27,.187,.68,.144),'403e39',blue,'elk')
    J=spine(s,[(1.567,-.351,.265,.317),(1.684,-.534,.329,.414),(1.808,-.674,.305,.375),(1.952,-.771,.251,.321),(2.121,-.858,.196,.269),(2.288,-.923,.165,.216),(2.396,-.994,.151,.17),(2.467,-1.066,.134,.145)],[(0,1.794,.862,.077),(0,1.804,1.012,.096),(0,1.769,1.089,.102),(0,1.68,1.149,.074),(0,1.575,1.196,.009)],ice,ice)
    face(s,.187,.208,.564,32,'elk')
    frost='9fb8be'
    antler(s,[(.101,2.588,-1.077,.096),(.249,2.723,-1.005,.092),(.462,2.845,-.908,.082),(.737,3.013,-.828,.079),(.926,3.217,-.759,.07),(1.019,3.529,-.722,.064),(1.024,3.831,-.778,.038),(.969,4.109,-.903,.005)],['56585b','6f797c','7a898e','849ca4',frost,frost,ice,'ffffff'],3,9,.045,far=[0,1,3,4,5,7])
    for i,(x,y,z,r) in enumerate([(.245,2.71,-1.005,.062),(.489,2.865,-.897,.058),(.782,3.051,-.822,.061),(.943,3.303,-.759,.052),(1.023,3.584,-.74,.046)]):
        h=[.342,.552,.719,.676,.466][i]
        antler(s,[(x,y,z,r),(x-.035,y+h*.27,z-.132,r*.866),(x-.108,y+h*.72,z-.246,r*.56),(x-.175+.06*cos(i),y+h,z-.39,.004)],['81949c',frost,'bbcfd2',ice],0,7,.069,far=[0,2,3])
        if not s.lo:
            antler(s,[(x-.062,y+h*.433,z-.18,r*.57),(x+.014,y+h*.57,z-.293,r*.339),(x+.031,y+h*.849,z-.4,.004)],[frost,frost,ice],0,6,.058)
            antler(s,[(x,y,z,r*.754),(x+.126,y+.153,z+.127,r*.491),(x+.161,y+.311,z+.219,.003)],['8299a1',frost,ice],0,6,.047)
    for q in sides:
        for i,(y,z,w,d) in enumerate([(1.64,-.69,.301,.398),(1.806,-.74,.292,.353),(1.95,-.8,.244,.313),(2.109,-.86,.192,.257),(2.25,-.923,.161,.21),(2.363,-.974,.146,.161)]):
            for k in range(3):
                if (s.lo and (k!=1 or i%2)) or (i==0 and k==2) or (i==3 and k==1):continue
                x=q*w*[.104,.487,.792][k];zz=z-d*[.641,.564,.09][k]
                L=.54-.044*i-.053*k+.078*sin(i*4+k*2.18)
                if s.lo:
                    blade(s,J[i+1],ice,(x*.88,y,zz+.08),(1.39*x,y-.19,zz-.08),(x*1.52,y-L,zz+.11),.185,.65)
                else:
                    fringe(s,J[i+1],(x,y,zz+.062),L,.115-.008*i,['cecabf','b9b8af','91918c'][k],ice,q*(.087+.048*cos(i*3+k)))
        if s.lo:continue
        for i in range(5):
            z=-.316+.174*i
            lock(s,B,(q*.131,1.817,z),(q*(.328-.061*i/5),1.721,z+.054),(q*.303,1.512+.086*cos(i),z+.178),.063,'a9a79e','c5bfb0',.36,4)
        for i in range(3):
            blade(s,H,'756c61',(q*.126,2.463,-1.136+i*.051),(q*.213,2.419,-1.026+.054*i),(q*.207,2.366+.021*i,-.871+.054*i),.064,.6,ice)



def dunehump(s):
    # The two humps rise directly from the back. Highest point aft of
    # the rib cage on each, with wind-combed blankets of dark guard hair.
    barrel(s,[(-1.001,1.61,1.914,.145),(-.934,1.438,2.036,.216),(-.817,1.32,2.179,.284),(-.661,1.284,2.246,.343),(-.459,1.273,2.275,.379),(-.259,1.286,2.241,.377),(-.06,1.326,2.176,.353),(.126,1.394,2.16,.322),(.306,1.506,2.203,.308),(.503,1.495,2.228,.339),(.694,1.43,2.206,.361),(.867,1.484,2.122,.292),(1.027,1.667,1.962,.162)],'b29c7e',[0,2,4,6,8,10,12])
    limbs(s,(.197,-.683,1.634,.826,.137,.26,-.049,-.713,.125),(.214,.703,1.705,.808,.161,.308,.194,.739,.138),'554637','403831','camel')
    J=spine(s,[(1.773,-.469,.242,.277),(1.743,-.717,.267,.316),(1.712,-.94,.221,.264),(1.739,-1.163,.176,.204),(1.91,-1.314,.146,.171),(2.139,-1.365,.128,.154),(2.378,-1.412,.132,.173),(2.523,-1.506,.145,.155)],[(0,1.964,.894,.067),(0,1.819,1.041,.059),(0,1.54,1.104,.05),(0,1.291,1.136,.093),(0,1.078,1.205,.017)],'ad9574','48392c')
    face(s,.182,.19,.536,14,'camel')
    for i,z in enumerate([-.419,.387]):
        h=2.721-i*.079
        p=[(0,1.897,z,.246,.386),(0,2.071,z,.31,.418),(0,2.246,z+.006,.263,.377),(0,2.422,z+.041,.218,.295),(0,h-.124,z+.104,.159,.206),(0,h-.041,z+.179,.11,.135),(0,h,z+.224,.039,.067)]
        skin(s,B,a,rows(p,[0,2,4,6]) if s.lo else p,7 if s.lo else 16,'y',colors=[a,a,ochre,coal] if s.lo else [a,a,a,low,'775d43','5b4531',coal])
        for q in sides:
            for k in range(5 if not s.lo else 2):
                f=k/4 if not s.lo else .276+.422*k
                y=h-.185+.16*sin(f*pi)
                zz=z-.137+.401*f
                blade(s,B,'69503b',(0,y-.044,zz),(q*.093,y+.094+.058*sin(3*k+i),zz+.094),(q*(.182-.093*f),y-.173+.097*f+.084*sin(k*2.3+i),zz+.202),.109,.673,'47382c')
                if not s.lo:
                    lock(s,B,(q*.07,y-.047,zz),(q*(.184+.033*cos(k*3)),y-.136,zz+.086),(q*.243,y-.368-.101*cos(4*k+i),zz+.16+.043*sin(k)),.098,'826549','54412f',.57,4)
    for q in sides:
        for k,(y,z) in enumerate([(1.694,-.851),(1.629,-1.118),(1.848,-1.389),(2.054,-1.445),(2.234,-1.484),(2.406,-1.506)]):
            if s.lo and k%2:continue
            if s.lo:
                blade(s,J[k+1],'977956',(q*.044,y+.023,z+.068),(q*.088,y-.138,z-.104),(q*.061,y-.347+.069*cos(3*k),z-.073+.036*k),.114,.76,'69543c')
            else:
                fringe(s,J[k+1],(q*.053,y+.091,z+.073),.363+.081*cos(3*k),.119,'977956','5e4a37',q*(.044+.038*sin(k*4)))
            if not s.lo:
                blade(s,J[k+1],low,(0,y+.076,z+.079),(q*.032,y+.139,z+.176),(q*.081,y+.097,z+.266),.074,.614,'594430')
        if s.lo:continue
        for i in range(19):
            z=s.r.choice([-.608,.524,.062])+s.r.uniform(-.226,.236)
            lo,hi,w=[np.interp(z,s.chest[:,0],v) for v in s.chest[:,1:].T]
            y=hi-s.r.uniform(.097,.448)
            shags(s,B,(q*w*.365,y+.074,z),(q*w*1.066,y-.056,z+.035),(q*w*1.12,y-s.r.uniform(.172,.379),z+.146),s.r.uniform(.072,.126),A_(s.r.uniform(.34,.672)),'857051',1)
        for i in range(3):
            shags(s,H,(q*.036*i,2.629,-1.475),(q*(.022+.047*i),2.72-.024*i,-1.551),(q*(.017+.063*i),2.632-.071*sin(i*8+q*.45),-1.717+.034*i),.054,'6b543f',ochre,2,(1,0,0))
            blade(s,T,'4b3829',(q*.016,1.473,1.109),(q*(.028+.038*i),1.24,1.133),(q*(.019+.045*i),1.001+.034*i,1.257),.061,.52)

def cinderhog(s):
    # The giant nuchal ridge breaks into a stack of clinker blades.
    barrel(s,[(-.94,.73,1.147,.187),(-.862,.565,1.266,.269),(-.686,.46,1.36,.377),(-.488,.429,1.417,.431),(-.319,.444,1.393,.443),(-.086,.477,1.31,.414),(.139,.528,1.252,.37),(.304,.607,1.233,.347),(.486,.544,1.23,.352),(.671,.556,1.188,.319),(.827,.756,1.079,.211),(.881,.82,1.008,.126),(.901,.875,.964,.054)],'564b40',[0,2,3,5,7,9,10],sq=.9,sculpt=True)
    limbs(s,(.235,-.536,.75,.362,.156,.253,-.029,-.559,.142),(.206,.516,.794,.341,.164,.259,.11,.518,.14),'37322d','302c28','hog')
    J=spine(s,[(.903,-.387,.324,.372),(.923,-.579,.386,.409),(.95,-.699,.353,.39),(.96,-.788,.326,.357),(.947,-.871,.303,.318),(.928,-.941,.263,.272),(.918,-.994,.222,.232),(.903,-1.054,.194,.212)],[(0,.982,.762,.061),(0,1.036,.938,.046),(.038,1.15,1.019,.034),(.062,1.241,1,.067),(.073,1.352,.899,.009)],'54473c',coal)
    face(s,.257,.251,.535,21,'hog')
    for i in range(2):
        if s.lo and i:break
        antler(s,[(.117,.627,-1.37+.107*i,.067),(.201,.605,-1.436+.139*i,.073),(.312,.631,-1.491+.168*i,.061),(.378,.732-.077*i,-1.51+.177*i,.042),(.377,.84-.127*i,-1.511+.155*i,.026),(.324,.932-.176*i,-1.489+.14*i,.005)],['5c4735','83684e','aa9473',bone,'c9b692','927c5c'],2,9,far=[0,1,2,3,5])
    flame='7c1d10'
    for i in range(8 if not s.lo else 5):
        f=i/(4 if s.lo else 7);z=-.881+1.456*f
        y=1.263+.127*sin(f*1.57*pi)-.068*f
        w=.37+.057*sin(f*2*pi)-.048*f
        d=.149 if not s.lo else .237
        p=[(0,y-.431,z,w*.911,d*.737),(0,y-.269,z,w,d),(0,y-.031,z+.063,w*.91,d*.92),(0,y+.184-.084*f,z+.161,w*.525,d*.72),(0,y+.358-.141*f,z+.331,w*.206,d*.149)]
        skin(s,B,ink,rows(p,[0,2,3,4]) if s.lo else p,5 if s.lo else 10,'y',sq=.64,colors=[coal,'373635','44413f','605344'] if s.lo else [ink,'312f2e','403d3a','4e4a43','645748'],flat=.56,layer='basalt')
        for q in sides:
            if s.lo:
                if i in [0,2,4]:
                    blade(s,B,flame,(q*w*.946,y-.156,z),(q*w*.88,y+.024,z+.026),(q*w*.313,y+.245-.093*f,z+.231),.014,.691,e=.461)
                continue
            skin(s,B,flame,[(q*(x-.006),h,zz-.063,r,r*.65) for (xx,h,zz,x,_),r in zip(p,[.003,.009,.01,.006,.0016])],6,layer='paint',e=.62)
            blade(s,B,'33312f',(q*w*.825,y-.043,z),(q*w*1.19,y-.167,z+.124),(q*w*1.215,y-.348,z+.292),.112,.52,'5a5045',guide=(0,0,1),layer='basalt')
            blade(s,B,ink,(q*.059,y+.106,z+.118),(q*.104,y+.223-.097*f,z+.213),(q*.158,y+.362-.174*f,z+.397),.068,.62,'675846',n=5)
    if s.lo:return
    for q in sides:
        for i in range(4):
            blade(s,H,'383532',(q*.143,.801+.067*i,-1.107),(q*.271,.769+.071*i,-1.041),(q*(.307+.026*i),.713+.133*i,-.858+.044*i),.083,.631,'605244',guide=(0,1,0))



def lanternback(s):
    # A broad plastron rides on four turned-out flippers with digging claws.
    barrel(s,[(-1.04,.572,.907,.304),(-.919,.474,1.056,.45),(-.689,.406,1.112,.572),(-.324,.383,1.121,.674),(.072,.366,1.133,.736),(.391,.382,1.114,.688),(.685,.405,1.035,.586),(.933,.507,.921,.395),(1.034,.611,.854,.241)],'756f50',[0,2,4,6,8],sq=.69,layer='skin')
    for side,q in zip('lr',sides):
        for rear,b in enumerate([-1,1]):
            u='fh'[rear]+side+'u';l='fh'[rear]+side+'l'
            s.piv.update({B:(0,.636,0),u:(q*.48,.64,b*.529),l:(q*.718,.349,b*.687)})
            p=[(q*x,y,b*z,r,d,j) for x,y,z,r,d,j in [
                (.346,.856,.429,.152,.223,B),(.446,.713,.51,.199,.267,blend(B,u,.26)),(.523,.596,.571,.21,.25,blend(B,u,.669)),(.628,.474,.589,.196,.23,u),(.693,.395,.64,.178,.216,blend(u,l,.19)),(.722,.343,.685,.168,.2,blend(u,l,.54)),(.731,.257,.751,.164,.197,blend(u,l,.852)),(.739,.162,.778,.163,.196,l),(.761,.106,.802,.193,.225,l),(.769,.033,.827,.211,.226,l),(.762,0,.829,.184,.206,l)]]
            skin(s,B,a,rows(p,[0,2,3,5,7,10]) if s.lo else p,5 if s.lo else 12,'y',layer='skin',sq=.851,paint=lambda i,k,y,x:low if i>=7 else lit if q*x<-.66 else a)
            if s.lo:continue
            for i in range(3):
                x=.75+.122*(i-1)
                z=b*(.952-.029*abs(i-1))
                skin(s,l,'837451',[(q*x,.089,z,.067,.073),(q*(x+.021),.083,z+.082*b,.071,.073),(q*(x+.043),.044,z+.164*b,.053,.038),(q*(x+.046),.014,z+.191*b,.011,.009)],7,'z',layer='leather',colors=['3f392f','6c614a','a18d6c',bone])
                blade(s,u,'424334',(q*(.571+i*.056),.679-.071*i,b*.441),(q*(.721+.068*i),.549-.078*i,b*.588),(q*(.72+.068*i),.489-.079*i,b*.786),.099,.58,'797351',guide=(0,1,0))
    J=spine(s,[(.744,-.54,.26,.214),(.703,-.768,.259,.211),(.684,-.977,.241,.19),(.719,-1.087,.193,.162),(.798,-1.171,.167,.169),(.92,-1.248,.155,.189),(1.014,-1.344,.164,.184),(1.043,-1.439,.148,.156)],[(0,.778,.844,.18),(0,.727,1.088,.157),(0,.658,1.276,.124),(0,.57,1.449,.072),(0,.493,1.568,.009)],'797458',low,'skin')
    face(s,.238,.222,.316,3,'shell')
    rock='38382f'
    p=[(0,.702,0,.77,.997),(0,.803,.008,.942,1.133),(0,.963,.024,.96,1.178),(0,1.221,.037,.843,1.04),(0,1.449,.052,.644,.829),(0,1.639,.07,.413,.546),(0,1.721,.084,.187,.237)]
    skin(s,B,rock,rows(p,[0,1,2,3,5,6]) if s.lo else p,10 if s.lo else 22,'y',layer='mossrock',colors=['24231f',rock,'25241e','313229','424632',moss] if s.lo else ['292722',rock,'20201b','272722','343328',moss,moss])
    with s.at((0,0,.03),k=(1,1,1.231)):
        for k in range(9 if s.lo else 12):
            with s.at(r=(0,k*(40 if s.lo else 30),0)):
                stone=['524e42','645f50','565447','625c4c'][k%4]
                p=[(0,y,z,w,d) for y,z,w,d in [(.739,.776,.144,.126),(.811,.869,.234,.152),(.921,.878,.263,.169),(1.027,.859,.251,.149),(1.315,.735,.215,.128),(1.512,.529,.141,.113),(1.654,.321,.084,.083),(1.714,.132,.031,.039)]]
                skin(s,B,moss,rows(p,[0,2,4,7]) if s.lo else p,3 if s.lo else 8,'y',sq=.649,layer='mossrock',flat=.597,colors=[rock,stone,moss,moss] if s.lo else ['2d2b25','38362c',stone,stone,'646352','606044','56583c','747348'])
                if s.lo:continue
                # fault, spalled edges and patches of lichen
                blade(s,B,'81755d',(-.214,.876,.935),(0,.849,1.063),(.214,.876,.935),.047,.58,guide=(0,1,0),n=4)
                for t in range([1,2,0,1,1,2,0,2,1,1,0,2][k]):
                    y=1.075+.151*t+.104*sin(k*3.34)
                    x=.109*sin(k*7+t)
                    z=np.interp(y,[a0[1] for a0 in p],[a0[2]+a0[4] for a0 in p])-.028
                    gem(s,B,['64633d','484e2f','696846'][(k+t)%3],(x,y,z),(.197-.074*t,.129-.049*t,.071),6,layer='mossrock')
                x=.102*cos(k*4)
                skin(s,B,'2a2822',[(x+dx*(-1 if k%2 else 1),yy,np.interp(yy,[t[1] for t in p],[t[2]+t[4] for t in p])-.003-.021*abs(x+dx),r) for dx,h,r in [(.086,1.331,.006),(-.071,1.172,.013),(-.012,1.164,.009),(-.076,1.034,.008),(-.055,.957,.003)] for yy in [h+.139*sin(k*4+h*2)]],4,guide=(1,0,0))
                if k in (0,1,4,5,7,9):
                    for i in range(3):
                        r=.065-.014*i
                        skin(s,B,'a49472',[(.088*i-.126,.943+.047*sin(i*2+k),z,r*f,r*f) for z,f in [(.935,1.213),(1.036,1),(1.066,.623),(1.065,.333),(1.048,.312)]],6,'z',layer='crag',colors=[rock,'897c63','b6a682','73654d',rock],flat=.584)
    for i,(x,y,z,r) in enumerate([(.052,2.475,.077,.394),(-.352,2.119,-.33,.25),(.375,1.971,-.462,.193),(-.284,1.941,.503,.191),(.403,1.979,.471,.216)]):
        if s.lo and i>2:break
        with s.at((x,y,z),(0,0,[-6,14,-12,9,-13][i]),r):
            skin(s,B,'89724e',[(0,-2.64,0,.274),(0,-1.33,.046,.139),(0,-.574,0,.214)] if s.lo else [(0,-2.673,0,.323),(-.098,-1.849,0,.197),(0,-1.106,0,.123),(0,-.72,0,.21),(0,-.53,0,.381)],3 if s.lo else 8,'y',layer='skin')
            p=[(0,-.633,0,.27),(0,-.814,0,.795),(0,-.766,0,1),(0,-.663,0,.991),(0,-.373,0,.796),(0,-.136,0,.473),(0,-.017,0,.18)]
            def rag(P):
                for j in range(P.shape[1]):
                    a0=.097*sin(j*3+i)+.092*sin(j*5.334)-.122*(j%6==2)
                    P[:,j,1]+=a0*np.exp(-((P[:,j,1]+.72)/.271)**2)
                    P[:,j,[0,2]]*=1+a0*.736
            skin(s,B,rock,rows(p,[0,2,4,6]) if s.lo else p,5 if s.lo else 19,'y',layer='leather',colors=['c79450','916040','674331','88674c'] if s.lo else ['78512f','bd874d','ab7340','68422b','563824','724932','916746'],warp=rag)
            if s.lo:
                cap=s.k['s'][-1]
                cap['u2']=cap['u2'].copy()
                cap['u2'][:10,:,1]=.83
            else:
                for k in range(13 if not i else 8):
                    u=k*2*pi/(13 if not i else 8)
                    blade(s,B,'e3a452',(.126*sin(u),-.617,.126*cos(u)),(.599*sin(u),-.884,.599*cos(u)),(.912*sin(u),-.872+.052*sin(k*3),.912*cos(u)),.089,.68,e=1.033,layer='paint',n=3,guide=(0,1,0))

def petalhart(s):
    # Round high croup, springy hind legs and branching cherry boughs.
    barrel(s,[(-.582,.783,1.028,.089),(-.503,.705,1.124,.14),(-.366,.634,1.178,.182),(-.229,.641,1.149,.185),(-.114,.679,1.115,.184),(.033,.738,1.093,.166),(.147,.79,1.117,.156),(.297,.791,1.176,.184),(.418,.732,1.206,.207),(.54,.741,1.178,.176),(.643,.863,1.062,.091),(.657,.926,.987,.029)],milk,[0,2,4,6,8,10],mark=lambda i,k,y,x:milk if i>=9 and y<.3 else None,sculpt=True)
    bark='44362d'
    limbs(s,(.109,-.378,.858,.407,.073,.132,-.029,-.394,.078),(.121,.411,.925,.418,.095,.192,.12,.449,.091),'726252',bark,'hart')
    J=spine(s,[(.945,-.216,.149,.186),(.974,-.369,.182,.205),(1.062,-.456,.155,.198),(1.156,-.522,.132,.176),(1.242,-.557,.111,.142),(1.336,-.588,.093,.12),(1.407,-.633,.093,.106),(1.451,-.69,.091,.094)],[(0,1.084,.546,.069),(0,1.127,.658,.082),(0,1.174,.718,.067),(0,1.221,.755,.044),(0,1.262,.781,.012)],milk,milk)
    face(s,.124,.13,.306,33,'hart')
    petal='ca8481'
    p=[(.061,1.537,-.683,.045),(.122,1.658,-.629,.037),(.223,1.71,-.603,.031),(.344,1.761,-.549,.024),(.41,1.892,-.493,.016),(.517,1.956,-.47,.004)]
    antler(s,p,[bark,bark,'685142','785c45',ochre,ochre],2,8,far=[0,1,3,5])
    for i,(x,y,z,r) in enumerate(p[1:4]):
        delta=.184+.067*(i==1)
        antler(s,[(x,y,z,r*.797),(x-.033,y+delta*.636,z-.061,.016),(x-.011,y+delta,z-.12,.006)],[bark,'755a44',ochre],0,6)
        for q in sides:
            pts=[(q*(x-.011),y+delta-.018,z-.12),(q*(x+.069),y+.034,z+.027)]
            if s.lo:
                gem(s,H,petal,pts[0],(.044,.038,.044),3)
                continue
            for k,pt in enumerate(pts[:1]):
                with s.at(pt,(18+36*k,0,-q*(26+14*i))):
                    flower(s,H,(0,0,0),.042+.006*sin(i*3+q),['bf7474','d9aa99',petal][(i+k)%3])
                blade(s,H,moss,pt,(pt[0]+q*.022,pt[1]+.019,pt[2]+.014),(pt[0]+q*.041,pt[1]+.046,pt[2]+.013),.017,.433,'797648',n=5)
    for q in sides:
        for i in range(9 if not s.lo else 2):
            z=-.422+i*(.113 if not s.lo else .657)
            y=np.interp(z,s.chest[:,0],s.chest[:,2])-.016
            if s.lo:
                blade(s,B,low,(0,y-.082,z),(q*.079,y+.024,z+.078),(q*.193,y-.148,z+.167),.092,.51)
            else:
                shags(s,B,(0,y-.061,z),(q*.09,y+.009,z+.048),(q*.154,y-.136+.041*sin(4*i),z+.151),.053,[bark,low,a][i%3],'79644c',1)
        for i in range(3 if not s.lo else 1):
            blade(s,T,a,(q*.026,1.085,.594),(q*(.034+.041*i),1.21,.726),(q*(.026+.054*i),1.326-.056*i,.841),.077,.587,milk)
        if s.lo:continue
        for i in range(6):
            inlay(s,q,'bca884',-.241+.113*i,.39+.09*cos(i*3),-.095+.126*cos(i*3),.071,.013)
        for i in range(3):
            shags(s,J[i+3],(q*.031,1.151+.081*i,-.544-.028*i),(q*.06,1.072+.092*i,-.667-.019*i),(q*(.054+.017*i),.894+.136*i,-.575-.041*i),.071,milk,'9f8869',2,(1,0,0))

ALL=[puff,moorback,fleet,frostelk,dunehump,cinderhog,lanternback,petalhart]
def pack():
    header=[];blob=bytearray()
    for k,f in enumerate(ALL):
        for lo in (False,True):
            s=Q(70+k,lo)
            f(s)
            assert set(s.piv)==set(JN)
            u,i=done(s)
            assert (600<=len(i)//3<=900 if lo else 9000<=len(i)//3<=13000), (f.__name__,len(i)//3)
            piv=[[round(float(v),3) for v in s.piv[n]] for n in JN]
            height=round(float(u[:,1].max()),2)
            grazing=graze(s,u)
            assert np.isfinite(u).all() and u[:,1].min()==0,(u[:,1].min(),np.isfinite(u).all())
            header.append([f.__name__,len(u),len(i),len(blob),piv,height,grazing])
            blob.extend(u.tobytes());blob.extend(i.tobytes())
            print(f'{f.__name__:13s} {"far" if lo else "near":4s} {len(i)//3:5d} tris  {height:.2f} m  bend, reach {grazing}',flush=True)
    h=json.dumps(header).encode();h+=b' '*(-len(h)%4)
    with open(os.path.join(GAME,'models','wild1.bin'),'wb') as out:
        out.write(struct.pack('<I',len(h))+h+blob)
if __name__=='__main__':
    pack()
