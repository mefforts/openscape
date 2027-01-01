"""The Forsworn Span. Run in background Blender. Optional -- pier coil claw gate."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, norm, hexc, frame, L
import numpy as np
from math import pi, sin, cos, radians, degrees, atan2
from span import strands, catm, COIL_R

H, A, G, M, P = 'holystone','ashlar','gold','brushed','paint'
O, R, I = 'obsidian','felrock','hellsteel'
chalk, shell, bone, marl, soot = 'f5ebd3','e2d5bb','c9baa3','9b9183','564a41'
leaf, gilt, brass, patina = 'ffd692','d6a45f','9e7144','675338'
jet, shale, basalt, steel = '282534','474251','58515a','756965'
sun, venom = 'ffcb72','88c65a'
both = (-1,1)
V = np.array

def weather(data,name):
    # Variation at the scale of a drum or a slab, underneath the tiled paint.
    # Reuse world coordinates across coincident edges so the wash wraps corners.
    for d in data.get('s',[]):
        if d['u2'][0,0,1]>0:continue
        layer=int(d['u2'][0,0,0])
        x,y,z=d['p'].transpose(2,0,1)
        wave=np.sin(3.7*x+1.77*z+.51*y)*np.sin(.8*x-2.17*z-.25*y)
        mottling=.5+.5*np.cos(1.74*y+.5*x+1.12*z+wave)
        pits=np.maximum(wave,0)**3
        worn=(d['u2'][...,0]%1>.2)
        if layer in (L[G],L[M],L[I]):
            g=.61+.39*mottling-.29*pits
            tint=V([1,.94,.81])
        else:
            g=.79+.21*mottling-.16*pits
            tint=V([1,1,1])
        if name!='gate':
            water={'coil':0,'claw':-93,'pier':-126}[name]
            wet=np.clip((water+6+wave*2-y)/9,0,1)
            g*=1-.29*wet
            if name=='pier':
                g*=1-.32*np.clip((-102-y)/8,0,1)
        else:
            g*=1-.3*np.clip((2.6+wave-y)/2,0,1)
        c=d['c'][...,:3]
        c[:]=np.clip(c*tint*g[...,None]+worn[...,None]*.09,0,1)

def out(b,name):
    b.crisp()
    for data in (b.k,b.farv):
        weather(data,name)
        points=np.concatenate([d['p'] for ds in data.values() for d in ds]).reshape(-1,3)
        print(name, len(points)//3, points.min(0).round(2),points.max(0).round(2),flush=True)
    b.even();b.save('span_'+name, 4 if name=='gate' else 8, 12 if name=='coil' else 18,ground=False)

def grid(b,v,mat,col,soft=False,closed=True,ends=False,emit=0,colors=None):
    """A strip of cross sections. First index along spine, second runs clockwise
    as seen from the far end. Optional per-vertex patina."""
    v=V(v,float)
    m,n=v.shape[:2]
    i,j=np.indices((m-1,n if closed else n-1))
    a=i*n+j
    c=i*n+(j+1)%n
    ix=np.stack([a,a+n,c,c,a+n,c+n],-1).reshape(-1,3)
    N=None
    if soft:
        dv=np.gradient(v,axis=0)
        du=np.roll(v,-1,axis=1)-np.roll(v,1,axis=1) if closed else np.gradient(v,axis=1)
        N=norm(np.cross(dv,du)).reshape(-1,3)[ix]
    if colors is not None: col_=V(colors).reshape(-1,3)[ix]
    else: col_=col
    b.tri(v.reshape(-1,3)[ix],N,None,mat,col_,emit=emit)
    if ends:
        ix=np.array([(0,j,j+1) for j in range(1,n-1)])
        b.tri(np.concatenate([v[0][ix],v[-1][ix[:,::-1]]]),None,None,mat,col,emit=emit)

def loop(n,phase=0):
    a=np.arange(n)*2*pi/n+phase
    return np.stack([np.cos(a),np.sin(a)],-1)

def lat(b,rows,mat=H,col=shell,n=8,shape=None,soft=False,ends=True,emit=0):
    """Horizontal cut sections. y, radius x, optional radius z, x, z, tint."""
    uv=loop(n) if shape is None else V(shape)
    vs=[];cs=[]
    for y,x,*args in rows:
        z,u,w,t=(args+[x,0,0,col][len(args):])[:4]
        vs.append(np.column_stack([u+uv[:,0]*x,np.full(len(uv),y),w+uv[:,1]*z]))
        cs.append(np.tile(hexc(t),(len(uv),1)))
    grid(b,vs,mat,col,soft,ends=ends,emit=emit,colors=cs)

def pipe(b,path,width,mat=H,col=chalk,n=6,soft=False,emit=0,ends=True):
    p=V(path,float)
    D=norm(np.gradient(p,axis=0))
    x=frame(D[0])[0]
    uv=loop(n,pi/n)
    v=[]
    for c,d,r in zip(p,D,np.broadcast_to(width,len(p))):
        x=norm(x-d*(x@d))
        v.append(c+uv@V([x,np.cross(x,d)])*r)
    grid(b,v,mat,col,soft,ends=ends,emit=emit)

def arch(b,x,y,z,rx,ry,r,depth,mat=G,col=gilt,a0=0,a1=360,n=32,emit=0):
    v=[]
    for a in np.linspace(radians(a0),radians(a1),n+1):
        v.append([(x+(rx+s*r)*cos(a),y+(ry+s*r)*sin(a),z+t*depth/2)
                  for s,t in ((1,1),(-1,1),(-1,-1),(1,-1))])
    # tangent at 0 is +y, section runs from +x,+z to -x,+z
    grid(b,v,mat,col,ends=a1-a0<360,emit=emit)

def cut(f=.35):
    t=1-f
    return V([(1,t),(t,1),(-t,1),(-1,t),(-1,-t),(-t,-1),(t,-1),(1,-t)])
square=cut(.22)
def block(b,y,h,w,d,col,mat=H,be=.1,top=1,shape=square):
    e=min(be,h*.35,w*.25,d*.25)
    lat(b,[(y,w-e,d-e),(y+e,w,d),(y+h-e,w*top,d*top),(y+h,w*top-e,d*top-e)],mat,col,shape=shape)

def gem(b,p,r,h,t=sun,e=1.3,n=6):
    with b.at(p):
        lat(b,[(-h*.48,r*.24),(-h*.12,r),(h*.17,.88*r),(h*.52,.04*r)],P,t,n,emit=e)
def pad(b,xy,z,th,col,mat=H):
    # convex relief with raked edge and a high arris
    a=V(xy,float)
    if np.sum(a[:,0]*np.roll(a[:,1],-1)-a[:,1]*np.roll(a[:,0],-1))<0:a=a[::-1]
    c=a.mean(0)
    ring=np.c_[a,np.full(len(a),z)]
    face=np.c_[a*.81+c*.19,np.full(len(a),z+th*.76)]
    v=np.vstack([ring,face,[*c,z+th]])
    n=len(a)
    ix=[]
    for j in range(n):
        k=(j+1)%n
        ix.extend([(j,k,j+n),(k,k+n,j+n),(j+n,k+n,2*n)])
    ix.extend((0,j+1,j) for j in range(1,n-1))
    b.tri(v[ix],None,None,mat,col)

def quill(b,path,width,z,d,col,mat=H,vein=False):
    """Lenticular carved flight feather with peaked central rib."""
    a=V(path)
    normal=norm(np.gradient(a,axis=0))[:,[1,0]]*[1,-1]
    v=[]
    for p,w,s in zip(a,width,normal):
        v.append([(*p,z+d),(*(p+s*w),z),(*p,z-d),(*(p-s*w),z)])
    # along +y, +z -> +x runs backwards
    grid(b,V(v)[:,::-1],mat,col,ends=True)
    if vein:pipe(b,[(*p,z+d*.94) for p in a],[d*.19]*(len(a)-1)+[.015],G,gilt,4)

def votary(b,lite):
    # Side view. Long train, knee, shin, leaning mantle, cowl, arms, lantern
    z=2.18
    if lite:
        pad(b,[(-1.6,-1.55),(-.44,1.45),(.32,1.08),(.61,-1.55)],z,.24,bone)
        return
    pad(b,[(-1.87,-1.66),(-1.46,-.55),(-.75,.71),(-.27,1.04),(.14,.41),(.02,-.73),(-.57,-1.63)],z,.22,bone)
    pad(b,[(-1.64,-1.64),(-1.22,-1.24),(-.65,-1.32),(.49,-1.55),(.39,-1.68)],z+.08,.21,chalk)
    pad(b,[(-.92,-.96),(.56,-.44),(.79,-.59),(.32,-.99),(-.5,-1.36)],z+.17,.24,shell)
    pad(b,[(.32,-.72),(.79,-.59),(.5,-1.55),(.19,-1.56)],z+.21,.24,bone)
    pad(b,[(-1.05,-1.14),(-.77,.55),(-.41,.9),(.02,.4),(-.22,-.62),(-.54,-1.02)],z+.16,.27,chalk)
    pad(b,[(-.73,.62),(-.76,1.16),(-.49,1.54),(-.05,1.46),(.22,1.03),(.04,.53),(-.32,.47)],z+.12,.4,bone)
    pad(b,[(-.19,.62),(-.18,1.07),(.2,1.12),(.29,.86),(.06,.58)],z+.34,.14,soot)
    pad(b,[(-.67,1.24),(-.48,1.53),(-.04,1.49),(.29,1.09),(-.18,1.16)],z+.34,.19,chalk)
    pipe(b,[(-1.57,-1.44,z+.22),(-.93,-.7,z+.34),(-.72,.06,z+.39)],[.02,.065,.028],G,brass,4)
    pipe(b,[(-.41,.76,z+.45),(-.23,1.16,z+.51),(.23,1.13,z+.47)],[.05,.066,.017],G,gilt,5)
    pipe(b,[(-.43,.42,z+.36),(.04,-.09,z+.38),(.91,.28,z+.36)],[.27,.19,.105],H,shell,5)
    pipe(b,[(.92,.22,z+.39),(1.36,.23,z+.39)],.105,G,leaf,5)
    with b.at((1.25,.36,z+.35)):
        lat(b,[(-.17,.22),(0,.35),(.12,.23),(.63,.2),(.71,.32),(.95,.04)],G,gilt,6)
        lat(b,[(.1,.235),(.61,.23)],P,sun,6,emit=.54)
        arch(b,0,.4,-.32,.52,.69,.047,.12,G,leaf,-46,218,12)

def pier(b,f):
    # transverse nave. The paired lobes enclose a round light well.
    for y in (-26,-57,-100):
        with b.at((0,y,0),(0,90,0)):
            for q in both:
                with b.at(k=(q,1,1)):
                    path=[(4.7,-11,0),(3.5,-5,0),(2.35,-1.3,0),(0,1.4,0)]
                    pipe(b,path,[1.6,1.06,.91,.98],H,shell,6)
                    pipe(b,[(4,6,0),(2.5,4.5,0),(0,1.55,0)],[1.12,.62,.86],H,bone,5)
                    if not f:
                        for s in both:
                            pipe(b,[(x-.19,h,s*.86) for x,h,z in path],[.26,.15,.145,.16],G,gilt,5)
                        for x,h in ((3.5,-5),(2.35,-1.3)):
                            with b.at((x,h,0),(0,0,24)):
                                block(b,-.24,.55,1.06,1.2,bone)
            arch(b,0,4.52,0,1.62,2.22,.35,1.28,G,brass,0,360,10 if f else 24)
            gem(b,(0,4.56,0),.62,4.25,sun,1.24,4)
    for q in both:
        with b.at((0,0,q*5), (0,180 if q<0 else 0,0)):
            if not f:
                for lo,hi,w,d in [(-195,-98,5.64,5.8),(-98,-67,4.7,4.7),(-67,-16,3.7,3.7),(-16,-2.55,4.2,3.45)]:
                    b.colbox((0,(lo+hi)/2,0),(w,hi-lo,d))
            bow=V([(1,.38),(.48,.81),(0,1),(-.48,.81),(-1,.38),(-1,-.55),(-.66,-.9),(.66,-.9),(1,-.55)])
            lat(b,[(-195,3.26,3.78,0,0,'52544d'),(-148,3.17,3.18,0,0,'535947'),(-119,3,3.17,0,0,'84816a'),(-101,2.86,3.18,0,0,marl),(-96,2.73,3.21)],A,bone,shape=bow)
            if not f:
                for j,y in enumerate(range(-153,-97,5)):
                    w=3.23-.005*(y+153)
                    t=b.r.choice(['727361','666858','87836e'] if y<-120 else [marl,'aba38c',bone])
                    lat(b,[(y,w-.16,3.21),(y+.26,w,3.32),(y+4.81,w,3.33),(y+5,w-.15,3.17)],A,t,shape=bow)
                for y in (-143,-113):
                    with b.at((0,y,3.0)):
                        b.box((0,0,-.18),(1.1,1.45,1.25),M,patina,.12)
                        arch(b,0,-.75,.59,.69,.79,.134,.23,I,'433833',0,360,24)
                        pipe(b,[(0,.04,-.1),(0,.04,.79)],.243,M,brass,8)
                        for s in both:
                            for v in both:
                                pipe(b,[(s*.36,v*.51,.36),(s*.36,v*.51,.55)],.084,I,steel,6)
                    for j in range(5):
                        x=(j-2)*.61
                        z=3.31-abs(x)*.4
                        y0=y+1.18+b.r.uniform(-.26,.31)
                        pipe(b,[(x,y0,z-.21),(x+.23,y0-.42,z-.043),(x+.48,y0-.67-b.r.uniform(0,.7),z-.19)],[.16,.19,.012],'mossrock','737257',4)
                    for j in range(13):
                        x=b.r.uniform(-2.7,2.7)
                        z=3.31-(.46 if abs(x)<1.5 else .92)*abs(x)+(.7 if abs(x)>=1.5 else 0)
                        h=b.r.uniform(.36,2.2)
                        pipe(b,[(x,y-b.r.uniform(.52,1.3),z-.24),(x,y-1.35,z+.06),(x+.16,y-1.4-h,z+.053)],[.19,.23,.012],'mossrock',b.r.choice(['50583a','787441','464832']),4)
            for j,(y,h,w,d,c) in enumerate([(-98,2,3.21,3.4,marl),(-96,2.9,3.27,3.48,bone),(-93.1,1.4,2.98,3.1,shell),(-91.7,1,2.62,2.7,brass),(-70,1.6,2.42,2.42,bone),(-68.4,.64,2.72,2.72,gilt),(-67.76,4.05,2.21,2.21,'756859'),(-63.71,.66,2.72,2.72,gilt),(-63.05,1.28,2.51,2.51,shell),(-19,1.25,2.18,2.25,bone),(-17.75,1.6,2.31,2.17,gilt)]):
                if f:lat(b,[(y,w,d),(y+h,w,d)],G if c in (brass,gilt) else H,c,shape=square,ends=True)
                else:block(b,y,h,w,d,c,G if c in (brass,gilt) else H,.14,shape=cut(.14) if j==6 else square)
            for a in range(0,360,90):
                with b.at((0,-65.72,0),(0,a,0)):votary(b,f)
            for lo,hi,r,t in ((-91,-69.4,2.45,2.03),(-62,-18.6,2.03,1.66),(-16.7,-7,1.72,1.96)):
                rows=[(lo,r),(lo+.33*(hi-lo),r*1.02),(hi,t)]
                lat(b,[(y,w*.84) for y,w in rows],A,bone,shape=square)
                for a in range(0,360,90):
                    with b.at(r=(0,a,0)):
                        lat(b,[(y,w*.32,w*.34,0,w*.74) for y,w in rows],H,chalk,6 if f else 10,soft=True,ends=False)
                        if not f:
                            for y,w in ((lo,r),(hi-.86,t)):
                                with b.at((0,y,w*.74)):
                                    lat(b,[(0,.407*w),(.58,.407*w),(.93,.322*w)],H,shell,7,ends=False)
            # springing shoes for longitudinal road arches
            lat(b,[(-10,1.55,1.66),(-6.3,2.58,1.82),(-4,3.24,1.85),(-2.55,3.25,1.62,0,.36)],H,shell,shape=square)
            for s in both:
                with b.at(k=(s,1,1)):
                    for j in range(2 if f else 5):
                        u=j/(1 if f else 4)
                        quill(b,[(.32,-15+5*u),(1.45,-10.8+4*u),(2.4+.34*u,-7+2*u),(3.26,-3.2-2.4*u)],[.22,.78,.52,.04],1.38+u*.34,.37,chalk if j else gilt,H if j else G,not f and j==0)
            if not f:
                block(b,-3.62,1.11,3.27,1.77,bone,H,.14)
                pad(b,[(-.87,-5.1),(0,-7.8),(.87,-5.1),(.68,-3.32),(-.68,-3.32)],1.8,.6,gilt,G)
                if q>0:
                    pipe(b,[(2.04,-3,1.78),(1.19,-5.37,1.94),(1.48,-5.8,1.97),(.57,-8.43,1.94)],[.03,.105,.083,.01],I,jet,4)
                    for x,y in ((1.46,-4.95),(1.24,-6.27)):
                        with b.at((x,y,1.98),(0,0,-24)):
                            b.box((0,0,0),(1.67,.28,.29),M,patina,.09)
                            for s in both:pipe(b,[(s*.66,0,-.46),(s*.66,0,.24)],.138,M,brass,6)

def hide(b,path,radii,f,horn=False):
    # Furrows are part of the skin. Shade down the walls into the fissure.
    p=V(path)
    n=(7 if f else 24 if horn else 20)
    v=[]; colors=[]
    for i,(c,w) in enumerate(zip(p,radii)):
        a=2*pi*np.arange(n)/n+.22*sin(i*.71)+.13*sin(i*1.56)
        r=(1+.074*np.cos(a*5+i*.21)+.052*np.sin(a*8+i*.43))
        if not f:
            r[[0,n//2]]*=.76
            r[[1,n-1,n//2+1,n//2-1]]*=1.11
        v.append(c+np.stack([np.cos(a)*r*w,np.zeros(n),np.sin(a)*r*w*.88],-1))
        colors.append([hexc(shale if cos(t*5+i*.21)>.1 else jet)*(.77+.38*sin(i*.72)**2) for t in a])
    v=V(v)
    grid(b,v,O,shale,False,ends=True,colors=colors)
    for k in (0,n//2):
        # two interrupted, branching light veins set down in the clefts
        for i,j in ([(1,4),(5,8)] if f else [(2,len(p)//2+1),(len(p)//2+2,len(p)-2)]):
            w=V(radii[i:j])*(.055 if f else .084)
            pts=v[i:j,k]
            if f:
                pipe(b,pts,w,P,venom,3,emit=1.25,ends=False)
            else:
                # Straight edges on these splinters follow each triangle in the incision
                for l in range(len(w)-1):
                    x=i+l
                    a=np.array([v[x,k],v[x+1,k]])
                    pipe(b,a,w[l:l+2]*[1 if l else .09,1 if l<len(w)-2 else .1],P,venom,4,emit=1.46,ends=False)
                    if l%4==2:
                        pipe(b,[v[x,k],v[x,k+1],v[x-1,k+2]],[w[l],w[l]*.65,.002],P,venom,4,emit=1.1,ends=False)
    if f:return
    for j in range(4,n,10):
        # cords merging towards each joint
        pipe(b,v[2:-1,j],np.array(radii[2:-1])*.128,R,basalt,5)
    if horn:
        for i in range(4,len(p)-3,3):
            w=radii[i]
            a=v[i]
            lip=np.stack([a*.8+p[i]*.2-(0,w*.38,0), a*1.16-p[i]*.16,a*1.12-p[i]*.12+(0,w*.16,0),a*.78+p[i]*.22+(0,w*.41,0)])
            lip[:,:,1]+=w*.33*np.sin(np.arange(n)*pi/6+i)
            grid(b,lip,R,basalt)
            for j in (3,20):
                c=v[i,j]
                pipe(b,[c-.2*(c-p[i]),c+.59*(c-p[i])+[0,w*.61,0],c+[w*.81,w*1.84,0]],[w*.44,w*.36,.06],O,shale,7)
def barnacles(b,c,w,n):
    for i in range(n):
        x,y,z=c+b.r.normal(size=3)*w*[.52,.65,.095]
        r=b.r.uniform(.14,.39)*w
        with b.at((x,y,z),(b.r.uniform(61,106),b.r.uniform(-20,20),0),r):
            lat(b,[(-.89,1),(.34,.9),(.8,.54)],'crag',b.r.choice(['ad9276','948576','6b605b']),6,ends=False)
            lat(b,[(.8,.54),(.92,.36)],'crag',bone,6)
            lat(b,[(.91,.35),(.94,.31)],O,jet,6)
def ridgecol(b,p,r):
    for a,c,i,j in zip(p,p[1:],r,r[1:]):
        d=V(c)-a
        h=np.linalg.norm(d)
        yaw=degrees(atan2(d[0],d[2]))
        with b.at((V(a)+c)*.5,(degrees(atan2(np.hypot(d[0],d[2]),d[1])),yaw,0)):
            b.colbox((0,0,0),((i+j)*.88,h+.1,(i+j)*.8))

def claw(b,f):
    for q in both:
        with b.at(k=(1,1,q)):
            # Stone carpus splits into two tendons under the road
            for j,x in enumerate((-7,6)):
                h=1.2 if (q<0)==bool(j) else 0
                p=[(x*2.84,-195.8,54),(x*2.46,-133,46),(x*1.92,-94,39-h),(x*1.54,-68,30+h),
                   (x*1.75,-56,24),(x*1.26,-38,15),(x*.96,-26,14),(x,-18,15+h),
                   (x*1.06,-11,12),(x,-4,11.2),(x,1.15,10.5)]
                r=[5.42,6.31,6.7,5.1,6.9,5.5,4.2,5.2,3.16,2.9,1.81]
                if f:hide(b,p,r,True)
                else:
                    ridgecol(b,p,r)
                    hide(b,catm(p,2),V(catm([(a,) for a in r],2)).ravel(),False)
                for k in (2,4,7,9):
                    a=V(p[k]);w=r[k]
                    with b.at(a):
                        lat(b,[(-w*1.17,w*.60),(-w*.24,w*1.25),(w*.31,w*1.15,1.09*w,.1*w,.13*w),(w*.91,w*.57)],R,shale,6 if f else 9,ends=not f)
                        if f and k in (4,7):
                            pipe(b,[(0,-.52*w,.48*w),(0,w*.3,w*1.55),(-w*.08,w*2.14,w*1.66)],[.65*w,.48*w,.018],O,shale,5)
                        if not f and k!=2:
                            for s in both:
                                pipe(b,[(s*w*.53,-w*.75,w*.36),(s*w*.65,0,w*.98),(s*w*.38,w*.73,w*.87),(s*w*.16,w*1.28,w*.44)],[w*.23,w*.34,w*.31,.03],O,basalt,6)
                            if k==7:barnacles(b,V([0,0,w*1.18]),2.12,6)
                            if k==9:barnacles(b,V([.38,-.2,w*1.16]),1.17,8)
                            if k in (4,7):
                                pipe(b,[(0,-.52*w,.55*w),(0,w*.3,w*1.49),(-.12*w,w*1.29,w*1.83),(-w*.08,w*2.14,w*1.66)],[.66*w,.39*w,.22*w,.018],O,shale,7)
                # Bent nail. Exposed lighter quick between chipped plates
                with b.at((x,0,0)):
                    nail=[(0,-1.96,11.79),(0,1.71,11.33),(.31,4.24,10.69),(.14,5.92-h,9.05),(-.1,6.56-h,7.59)]
                    pipe(b,nail,[1.64,1.98,1.49,.82,.05],O,jet,7 if f else 10)
                    if not f:
                        pipe(b,[(.4,.1,9.83),(.47,1.7,9.49),(-.19,2.4,9.55),(.2,3.22,9.28),(.06,4.8,8.99)],[.08,.12,.075,.07,.012],P,venom,5,emit=1.05)
                        pipe(b,[(.47,1.7,9.49),(1.13,2.75,9.77),(1.67,2.99,10.4)],[.098,.061,.01],P,venom,4,emit=1.06)
                        ridgecol(b,nail,[1.6,1.82,1.32,.69,.18])
                        for s in both:
                            end=4 if (s<0 and h) else 5
                            pipe(b,[(a+s*d,y+.09*(i>1),z+.48) for i,((a,y,z),d) in enumerate(zip(nail,[.75,.96,.71,.4,.14]))][:end],[.68,1,.86,.44,.023][:end],I,steel if s<0 else basalt,6)
                        pipe(b,[(0,.59,13.03),(.32,2.38,12.98),(.54,4.47,11.97),(.41,5.8-h,9.74)],[.19,.16,.091,.013],P,venom,5,emit=1.28)
                        for s in both:
                            pipe(b,[(s*.45,-1.3,9.16),(s*1.26,.59,9.46),(s*1.07,1.92,9.62),(s*.5,3.2,9.67)],[.17,.26,.17,.02],R,basalt,6)
                            pipe(b,[(s*.47,-1.16,9.12),(s*.28,-.36,9),(s*1.15,.61,9.49)],[.014,.076,.041],O,jet,5)
                # hooked thumbs actually seat against the underside
                a=[(x,-22,14),(x,-12,10),(x,-6.4,7),(x,-3.53,5.2),(x,-2.25,2.8)]
                pipe(b,a,[3.5,3.39,2.87,2.45,1.36],R,shale,6 if f else 10)
                if not f:
                    ridgecol(b,a,[3.5,3.39,2.87,2.45,1.36])
                    for s in both:
                        pipe(b,[(i+s*w,y,z) for (i,y,z),w in zip(a,[2.81,3.1,2.61,2.19,1.21])],[.52,.62,.48,.41,.04],O,jet,6)
            pipe(b,[(-9,-50,20),(-4,-39,15),(0,-35,13),(4,-39,15),(9,-50,20)],[4.3,5.19,5.33,4.62,4.76],O,shale,7 if f else 12)

def chain(b,start,end,drop,bow=(0,0,0)):
    start,end=V(start),V(end)
    d=end-start
    count=max(6,round(np.linalg.norm(d)/1.86))
    def link(t):return start+t*d+4*t*(1-t)*(V(bow)-[0,drop,0])
    for i in range(count):
        p,q=link(i/count),link((i+1)/count)
        x,y,z=frame(q-p)
        u=(x if i%2 else y)
        c=(q+p)/2
        path=[c+z*np.linalg.norm(q-p)*.665*cos(t)+u*.51*sin(t) for t in np.linspace(0,2*pi,9)]
        pipe(b,path,.205,I,steel if i%3 else basalt,4,ends=False)

def shrine(b,f):
    if f:
        lat(b,[(-48,10),(4,8),(139,4.54),(144,8)],H,bone,6,ends=False)
        for a in range(4):
            with b.at(r=(0,90*a+45,0)):pipe(b,[(0,143,6),(0,168,5),(0,174,2)],1.28,H,chalk,4,ends=False)
        gem(b,(0,157,0),3.06,28,sun,1.36,4)
        lat(b,[(169,7),(176,5.4),(194,.12)],G,gilt,6,ends=False)
        return
    for lo,hi,r,t in [(-48,3,9,7.3),(3,48,7.3,6),(48,98,6,4.9),(98,141,4.9,4.38)]:
        b.colbox((0,(lo+hi)*.5,0),((r+t)*.82,hi-lo,(r+t)*.82))
        lat(b,[(lo,r),(hi,t)],A,marl,shape=cut(.51))
        # battered courses with rolls and deep seams
        for i in range(5):
            y=lo+i*(hi-lo)/5
            w=r+(t-r)*i/5
            col=b.r.choice([bone,shell,'d3c6ad','c7bea9']) if y>0 else '807e68'
            block(b,y,(hi-lo)/5,w+.28,w+.28,col,A,.18,1+(t-r)/(5*w),cut(.49))
        for k in range(8):
            with b.at(r=(0,45*k,0)):
                lat(b,[(lo,r*.215,r*.19,0,r),(lo+(hi-lo)*.38,r*.21,r*.18,0,.49*(r+t)+.23),(hi,t*.193,t*.17,0,t)],H,chalk,10,soft=True,ends=False)
                if k%2==0:
                    with b.at((0,hi-1,t)):
                        lat(b,[(-1,1.36),(.65,1.71),(1.32,1.73)],G,gilt,8)
        block(b,hi-2.6,2,t*1.31,t*1.31,bone,H,.16,1.12,cut(.59))
        block(b,hi-.61,1.4,t*1.48,t*1.48,brass,G,.2,1,cut(.59))
        block(b,hi+.78,.74,t*1.38,t*1.38,shell,H,.13,1,cut(.59))
    # Open belfry and paired cusped tracery
    for y,h,w,t,c,l in [(138,4,6,1.49,shell,H),(142,1.3,9.24,1,brass,G),(143.3,1.9,8.82,.84,chalk,H),(145.2,2,4.92,.69,gilt,G),(147.2,2,3.67,1.13,patina,M),(168,1.45,7.51,1.12,chalk,H),(169.45,1.63,8.58,.94,gilt,G)]:
        block(b,y,h,w,w,c,l,.14,t,cut(.6))
    gem(b,(0,158,0),2.76,22,sun,1.55,12)
    for k in range(6):
        with b.at(r=(0,k*60,0)):
            with b.at((0,144,6.94)):
                lat(b,[(0,1.71),(4,1.03),(17,.74),(21,1.63),(25,1.65)],H,chalk,12)
                for y in (2,16.5,22):block(b,y,.81,1.26,1.26,gilt,G)
                lat(b,[(25,1.84),(28,1.2),(35,.06)],H,chalk,8)
                quill(b,[(-.6,-8),(1.2,-2),(1.6,4),(.7,7)],[.06,1.56,1,.05],.51,.8,gilt,G)
            with b.at(r=(0,30,0)):
                with b.at((0,0,6)):
                    for s in both:
                        with b.at(k=(s,1,1)):
                            pipe(b,[(3.4,158,0),(2.74,162,0),(1.87,164,0),(0,165.61,0)],[.62,.56,.5,.45],H,shell,8)
                            pipe(b,[(3.29,154,.07),(2.56,158.3,0),(1.43,160,0),(0,161.8,0)],[.31,.27,.22,.25],G,gilt,7)
                    arch(b,0,163.54,0,1.11,1.6,.31,.82,H,chalk,n=16)
                    arch(b,0,166.79,0,1.46,1.46,.27,.69,G,gilt,n=16)
    lat(b,[(170.7,8),(174,6.62),(180,3.5),(190,1.4),(195,.09)],M,brass,12)
    for k in range(12):
        with b.at(r=(0,30*k,0)):
            pipe(b,[(0,171,7.96),(0,174,6.75),(0,180,3.55),(0,191,1.1)],[.56,.38,.28,.09],G,leaf,6)
    for i in range(5):
        y=172+i*2.8
        r=np.interp(y,[170.7,174,180,190],[8,6.62,3.5,1.4])
        lat(b,[(y,r+.1),(y+.21,r+.29),(y+.57,r-.17)],G,gilt,12)
    gem(b,(0,193,0),.95,6,sun,1.4)

def shackle(b,y,p,r):
    x,z=[np.interp(y,p[:,1],p[:,i]) for i in (0,2)]
    w=np.interp(y,p[:,1],r)*1.24
    with b.at((x,y,z)):
        lat(b,[(-2.35,w-.56),(-1.88,w),(.93,w),(1.6,w-.41)],I,steel,16)
        for k in range(8):
            with b.at(r=(0,k*45,0)):
                with b.at((0,-.36,w)):
                    b.box((0,0,0),(w*.57,2.39,.41),M,patina,.05)
                    pipe(b,[(0,0,.13),(0,0,.51)],.37,I,steel,6)
    return x,z,w

def tower(b,angle,holy,f):
    phi=pi/2-radians(angle)
    with b.at(r=(0,-degrees(phi),0)):
        if holy:
            with b.at((127,0,0)):shrine(b,f)
        else:
            points=[(142,-48,0),(134,-8,3),(128,48,-3),(129,100,3),(130,140,0),(121,172,-2),(103,190,0)]
            radius=[11,10,8.5,7.9,6.9,4.5,.06]
            p=V(catm(points,1 if f else 5))
            r=V(catm([(i,) for i in radius],1 if f else 5)).ravel()
            if f:
                grid(b,[c+np.c_[loop(6)[:,0]*w,np.zeros(6),loop(6)[:,1]*w] for c,w in zip(p,r)],O,shale)
                for k in (2,3,4,5):
                    w=r[k]
                    pipe(b,[p[k],p[k]+[1.24*w,.68*w,w],p[k]+[1.57*w,2.3*w,.8*w]],[w*.7,w*.42,.03],O,shale,4,ends=False)
                pipe(b,p[1:-1]+np.c_[r[1:-1],np.zeros((len(p)-2,2))],.65,P,venom,3,emit=1.2,ends=False)
            else:
                ridgecol(b,p,r)
                hide(b,p,r,False,True)
                a,z,d=shackle(b,124,p,r)
                x,u,w=shackle(b,164,p,r)
                for s in both:
                    chain(b,(a+.72*d,124,z+s*d*.59),(x+.85*w,164,u+s*w*.36),3,(6,0,7*s))
                for y,_ in strands(phi)[::2]:
                    x,u,w=shackle(b,y-9,p,r)
                    chain(b,(x-.72*w,y-9,u+.66*w),(109,y-5,4.4),5)
        for y,white in strands(phi):
            lay,c=(G,gilt) if white else (I,steel)
            if not f:
                # In this radial frame +z follows increasing polar angle, downhill
                # on both helices. Match the original two different shoes.
                bed=(12.5,.9,12.6) if holy else (11.5,.9,9.)
                with b.at((COIL_R,y-(3.3 if holy else 3.4),0),(degrees(atan2(64,672)),0,0)):
                    b.box((0,0,0),bed,lay,c,.15)
                    b.colbox((0,0,0),bed)
                    for z in (-4.68,4.68):b.box((0,-1.5,z),(13.2,2,1.98),H if holy else R,bone if holy else shale,.23)
            for s in ([0] if f else both):
                a=[(127,y-19,2*s),(121,y-10,3.2*s),(114,y-6,4.4*s),(102,y-3.77,5*s)]
                if f:
                    pipe(b,a,[3.5,3.3,2.71,3],H if holy else R,bone if holy else shale,4,ends=False)
                else:
                    pipe(b,a,[2.44,2.1,1.85,1.46],H if holy else O,chalk if holy else shale,8)
                    pipe(b,[(x,h-1.55,z) for x,h,z in a],[.67,.59,.46,.27],lay,c,7)
                    pipe(b,[(124,y-4,s*3),(116,y-4.5,s*4),(110,y-4.82,s*4.69)],[1.53,1.48,1.7],H if holy else O,bone if holy else shale,8)
                    if holy:
                        for i in range(2):
                            with b.at((121-i*2.9,y-9+i*1.7,(3.2+i*.5)*s),(0,0,-32)):
                                block(b,-.42,.84,2.05,2.19,shell,H,.13)
                    else:
                        pipe(b,[(119,y-11,s*4),(114,y-6,s*7),(108,y-3.1,s*8.8),(103,y-1.98,s*7)],[1.3,1.11,.81,.04],I,basalt,7)

def sector(b,a0,a1,r,R,y,h,l,c,bev=0):
    def corners(u,v,s,t,z):
        return [(d*cos(a),z,d*sin(a)) for d,a in [(s,u),(t,u),(t,v),(s,v)]]
    v=[corners(a0,a1,r,R,y)]
    if bev:
        v.append(corners(a0,a1,r,R,y+h-bev))
        v.append(corners(a0+bev/R,a1-bev/R,r+bev,R-bev,y+h))
    else:v.append(corners(a0,a1,r,R,y+h))
    grid(b,v,l,c,ends=True)
def stone(b,f):
    lat(b,[(-48,40),(-22,18),(-4,14),(3,21),(6.4,25.4),(7.77,25.89)],A,marl,12 if f else 48)
    for s in both:
        holy=s>0
        mat,c,trim,metal,glow=(H,bone,gilt,G,sun) if holy else (R,shale,steel,I,venom)
        n=12 if f else 24
        with b.at(k=(1,1,s)):
            for i in range(n):
                a,u=pi*i/n,pi*(i+1)/n
                if f:
                    sector(b,a,u,.02,26,6.2,1.72,mat,c)
                    sector(b,a,u,23.7,26.09,6.12,1.9,metal,trim)
                    if i in (3,4,7,8):
                        with b.at(r=(0,90-degrees((u+a)*.5),0)):
                            if holy:b.box((0,8.57,25),(5.1,1.65,1.94),H,bone)
                            else:pipe(b,[(0,7,25),(0,10,26.4),(.61,14,25)],[1.97,1.42,.04],O,shale,4)
                    continue
                sector(b,a,u,.01,26,6.2,1.61,mat,c)
                for j,(lo,hi) in enumerate([(1,8),(8.03,12.4),(12.42,18.09),(18.1,22.61),(22.63,26)]):
                    tint=b.r.choice([shell,bone,'bbae98','d8ccb4'] if holy else [shale,jet,basalt,'40393b'])
                    sector(b,a+.0008,u-.0008,lo,hi,7.78,.14,mat,tint,.026)
                sector(b,a,u,24.95,26.15,7.34,.62,metal,trim,.09)
                for r,w in ((8,.31),(12.5,.13),(18.16,.56),(22.75,.29),(23.56,.08)):
                    sector(b,a,u,r-w*.5,r+w*.5,7.89,.064,metal,trim if i%5 else brass if holy else jet,.013)
                # Stone voussoirs and corbels beneath the outer coping
                sector(b,a+.002,u-.002,23.2,26.24,5.13,2.26,mat,c,.19)
                with b.at(r=(0,-degrees((u+a)*.5),0)):
                    with b.at((23.9,0,0)):
                        block(b,2.19,3.18,.84,.87,c,mat,.15,1.57)
                # Flared rays of the pavement sun and the inverted iron teeth
                with b.at(r=(0,90-degrees((u+a)*.5),0)):
                    b.prism([(-.73,18.12),(.73,18.12),(-.44 if not holy else 0,13+i%3)],7.877,7.934,metal,trim)
                    if i%2:
                        b.prism([(-.47,18.17),(.47,18.17),(.13,21.32),(-.28,21.31)],7.9,7.954,metal,trim)
                    if 5.8<abs(26*cos(a+.06))<18:
                        with b.at((0,0,25)):
                            if holy:
                                block(b,7.9,1.09,1.45,1.08,c,mat,.14)
                                block(b,8.99,.34,1.57,1.16,trim,G)
                            else:
                                pipe(b,[(0,7,0),(0,9,1.4),(.32,11,.81),(.61,12+b.r.random()*3,-.27)],[1.65,1.21,.85,.03],O,shale,8)
            if not f:
                for i in range(8):
                    t=pi*(i+.5)/8
                    with b.at(r=(0,90-degrees(t),0)):
                        with b.at((0,7.934,10.26),(-90,0,0)):
                            arch(b,0,0,0,1.8,1.8,.16,.048,metal,trim,0,360 if holy else 279,24)
                            for q in both:
                                with b.at(k=(q,1,1)):
                                    quill(b,[(.08,-1.76),(.68,-.54),(.77,.38),(.14,1.68)],[.02,.28,.31,.02],0,.053,trim,metal)
            # two stepped landings out of the water
            with b.at((0,2.75,35.65),(26.6,0,0)):
                b.box((0,-3,0),(9.2,6.,23.2),mat,c)
                if not f:b.colbox((0,-2.84,0),(9.32,6.01,23.21))
            if not f:
                for i in range(21):
                    z=26.08+i*.98
                    b.box((0,7.59-i*.49,z),(9.6,.66,1.08),mat,c,.06)
                    for x in both:
                        b.box((x*4.8,7.84-i*.49,z),(.92,1.54,1.18),mat,bone if holy else basalt,.05)
                for x in both:
                    with b.at((5.1*x,7.24,26.05)):
                        block(b,0,1.15,1,1,c,mat)
                        block(b,1.15,2.23,.75,.75,c,mat,.1,.75)
                        block(b,3.38,.59,.86,.86,trim,metal)
                        gem(b,(0,4.9,0),.43,2.1,glow)
                        b.colbox((0,2,0),(1.4,4,1.4))
                for x in both:
                    with b.at((7.9*x,7.91,18.22)):
                        block(b,-.32,1.44,1.11,1.11,c,mat,.14,.74)
                        lat(b,[(1,1.02),(1.69,1.41),(1.93,1.49),(2,1.35)],metal,trim,24)
                        lat(b,[(1.97,1.21),(2.05,1.18)],I,jet,24)
                        b.colbox((0,1,0),(2,2,2))
    if not f:
        # closed fan collision in sixteen slabs
        keep=b.cur
        b.cur={}
        with b.collide():
            for i in range(16):sector(b,i*pi/8,(i+1)*pi/8,.004,26,6.12,1.82,H,bone)
        b.cur=keep
        lat(b,[(7.81,1.25),(7.93,1.19)],I,steel,32)
        for s in both:
            path=[(x,7.946,.63*sin(x*.53)+.42*cos(x*1.33)+s*(.16+10.4*np.exp(-((x-8*s)/10)**2))) for x in range(-25,26)]
            pipe(b,path,.163,I,jet,6)
            pipe(b,[(x,y+.13,z) for x,y,z in path],.083,P,sun if s>0 else venom,6,emit=1.35)
            for i in (2,8,14,24,30,40,46):
                x,y,z=path[i]
                pipe(b,[path[i],(x+1,y,z+s*1.68),(x+.52,y,z+s*2.2),(x+1.91,y,z+s*5.7)],[.14,.11,.12,.012],P,venom if s<0 else sun,5,emit=1.24)
def coil(b,f):
    for a in (55,100,150,235,280,330):tower(b,a,a<200,f)
    stone(b,f)
    for s in both:
        glow=sun if s>0 else venom
        v=[];w=[]
        for t in np.linspace(0,1,32 if f else 138):
            a=t*pi*5.2
            r=6+17*(1-t)**1.5+6*max(t-.64,0)
            v.append((s*r*sin(a),8.01+205*t,s*r*cos(a)))
            w.append(.14+.86*(1-t)**.55)
        pipe(b,v,w,P,glow,3 if f else 8,True,1.39)
        if not f:
            for y in (97,111):
                for a in (24,90,156):
                    t=radians(a)
                    pipe(b,[(1.9*cos(t),y-1,s*2.1),(6.51*cos(t),y+1.8,s*6.51*sin(t)),(9.4*cos(t),y+.5,s*9.4*sin(t))],[.21,.49,.69],G if s>0 else I,gilt if s>0 else steel,7)
        gem(b,(0,105,s*1.95),4.41,40,glow,1.75,5 if f else 10)
        if not f:
            with b.at(k=(1,1,s)):
                for i in range(24):
                    a=i*pi/24
                    for y,r in ((97,10),(111,9.14)):
                        sector(b,a,a+pi/24,r-1,r,y,1.41,G if s>0 else I,gilt if s>0 else steel,.11)
                for i in range(5):
                    with b.at(r=(0,i*36+18,0)):
                        pipe(b,[(0,93,7.5),(0,98,10),(0,111,8.61),(0,117,5.22)],[.04,.86,.61,.05],G if s>0 else I,leaf if s>0 else shale,7)
    if not f:
        for name,p in [('holy',(0,12.5,17)),('fel',(0,12.5,-17)),('holy',(3,24,8)),('fel',(-3,24,-8))]:b.mark(name,p)

def ward(b,f):
    # Looks along local +z. Robes, shield of pinions and sword held in both hands.
    if f:
        lat(b,[(2,2.12,1.96),(8,1.36),(13,2.04),(14,1.21),(16,.82)],H,shell,7)
        pipe(b,[(0,2.18,2.44),(0,11,2.44)],[.31,.45],M,steel,5)
        with b.at((0,0,.79)):
            lat(b,[(12.65,.92),(14.52,1.38),(15.63,.95)],M,soot,8)
            lat(b,[(14.54,1.53),(15.42,1.48),(16.46,.33)],G,gilt,8)
            for s in both:
                with b.at(k=(s,1,1)):
                    pad(b,[(0,13.02),(.26,14.12),(1.29,14.35),(.65,12.71)],.89,.54,bone)
                    pipe(b,[(0,14.23,1.41),(.99,14.46,1.31)],.104,P,sun,4,emit=1.31)
                    quill(b,[(.62,15.17),(1,15.73),(1.42,16.81)],[.37,.44,.023],.68,.49,gilt,G)
        pipe(b,[(-1.41,8.62,2.45),(1.41,8.62,2.45)],.32,G,gilt,5)
        gem(b,(0,11.25,2.3),.47,1.62,sun,1.31,4)
        for s in both:
            pipe(b,[(1.63*s,12,.79),(2*s,9.49,1.16),(.19*s,10,2.32)],[1.11,.8,.5],H,chalk,5)
    else:
        b.colbox((0,9.1,0),(3.52,13.82,3.81))
        lat(b,[(2.09,2.04,2.12),(3.15,1.83,1.94),(7.02,1.62,1.53),(8.98,1.36,1.31),(10.91,1.84,1.39),(12.41,2.06,1.6),(13.11,1.13,1.24),(14.23,.92,.98)],A,bone,shape=cut(.47))
        for i in range(13):
            a=i*360/13
            with b.at(r=(0,a,0)):
                w=b.r.uniform(.33,.56)
                pipe(b,[(0,2.11,1.93),(.12,3.1,1.85),(.21,6.31,1.62),(0,8.92,1.24)],[w,w*.89,w*.64,w*.36],H,b.r.choice([bone,shell,chalk]),6)
        for y,w,d,c in ((2.12,2.4,.44,brass),(2.56,2.29,.31,shell),(8.42,1.66,.51,brass),(8.93,1.73,.32,gilt)):
            block(b,y,d,w,w,c,G if c!=shell else H,.12,shape=cut(.53))
        for s in both:
            with b.at(k=(s,1,1)):
                pad(b,[(.13,8.88),(.42,11.76),(1.92,12.8),(1.69,10.19),(.79,9.07)],1.1,.66,shell)
                for j in range(3):
                    quill(b,[(.09,10.2+.63*j),(1.06,10.75+.66*j),(2.09,12.65+.32*j)],[.06,.46,.035],1.56,.27,gilt if j==2 else chalk,G if j==2 else H)
                # Shoulder armour, upper arm and gauntlet
                pipe(b,[(1.38,12,.13),(1.84,10.8,.66),(1.97,9.25,1.42)],[1.04,.92,.68],H,bone,9)
                with b.at((1.86,11.03,.49),(0,0,-15)):
                    lat(b,[(-.14,1.06),(0,1.25),(.41,1.26),(1.48,1.07),(2,.54)],H,chalk,10)
                    lat(b,[(-.21,1.09),(-.06,1.32),(.14,1.31),(.29,1.13)],G,gilt,10)
                    pad(b,[(-.71,.47),(0,.11),(.76,.53),(0,1.74)],1.06,.34,brass,G)
                pipe(b,[(2,9.36,1.35),(1.44,9.3,2.04),(.49,9.62+.24*s,2.54)],[.76,.69,.44],H,shell,10)
                pipe(b,[(1.06,9.41+.18*s,2.22),(.77,9.52+.19*s,2.43)],[.71,.61],G,brass,10)
                for i in range(4):
                    y=9.62+s*.38+i*.183
                    pipe(b,[(.63,y,2.42),(.37,y+.06,2.99),(-.12,y,3.01)],[.19,.14,.11],H,chalk,7)
        # Recessed helm with a closed visor, sculpted brow and split cheek pieces
        with b.at((0,0,.72)):
            lat(b,[(12.67,.79),(13.55,1.34),(14.87,1.27),(15.61,.89),(15.97,.21)],M,soot,16)
            arch(b,0,14.57,-.78,2.15,2.15,.29,.54,G,gilt,0,360,40)
            for s in both:
                with b.at(k=(s,1,1)):
                    pad(b,[(0,15.23),(.78,15.04),(1.27,14.11),(1.02,13.29),(.43,12.67),(.05,12.89)],.76,.76,bone)
                    pad(b,[(.01,14.45),(1.14,14.79),(.9,14.01),(.06,13.79)],1.34,.19,soot,M)
                    pipe(b,[(.09,14.14,1.58),(.53,14.29,1.56),(.92,14.37,1.49)],[.041,.061,.018],P,sun,6,emit=1.39)
                    pad(b,[(0,14.41),(1.13,14.51),(1.39,15.21),(1.26,16.76),(.43,15.63),(-.04,15.83)],1.12,.56,gilt,G)
                    quill(b,[(.78,12.34),(1.27,13.51),(1.44,15.2),(1.97,16.11)],[.08,.49,.37,.015],.92,.46,chalk)
            pad(b,[(0,12.82),(-.23,14.47),(0,16.56),(.23,14.47)],1.45,.43,leaf,G)
        # Broad sword in the stone
        with b.at((0,0,2.69)):
            pipe(b,[(0,8.33,0),(0,11.82,0)],.241,M,patina,12)
            gem(b,(0,11.56,0),.43,1.37,sun,1.3)
            for s in both:
                with b.at(k=(s,1,1)):
                    quill(b,[(0,8.54),(.71,8.51),(1.35,8.74),(1.62,9.14)],[.36,.29,.19,.02],0,.26,gilt,G)
            lat(b,[(2.15,.08,.07),(3.16,.42,.19),(7.44,.57,.26),(8.52,.41,.21)],M,steel,4)
            pipe(b,[(0,2.7,.13),(0,4,.21),(0,7.9,.27),(0,8.49,.27)],[.02,.061,.103,.208],G,leaf,6)
            arch(b,0,8.54,.29,.46,.46,.12,.23,G,gilt)
            gem(b,(0,8.51,.29),.255,.91,sun)
            for s in both:
                for x in (.63,1.04):
                    pipe(b,[(s*x,8.57,.1),(s*x,8.57,.32)],.098,M,patina,8)

def gate(b,f):
    # Gate model is laid out in frontal elevation. Local +z looks into the city.
    with b.at(r=(0,90,0)):
        if not f:
            b.mark('beacon',(0,22.6,0))
            b.mark('holy',(0,8,0))
            b.colbox((0,-1.2,0),(21,2.4,13))
        b.box((0,-1.28,0),(21,2.37,12.86),A,bone,.05)
        if not f:
            for i in range(6):
                for j in range(7):
                    b.box(((i-2.5)*3.48,-.151,(j-3)*1.85),(3.47,.302,1.84),'flagstone',b.r.choice([bone,shell,'bcb09c']),.056)
            for x in both:
                b.box((x*3.3,-.031,0),(.425,.094,13),G,brass,.035)
        with b.at((0,.29,-13.5),(2.338,0,0)):
            b.box((0,-1.4,0),(14.4,2.42,14.08),A,marl)
            if not f:b.colbox((0,-1.21,0),(14.4,2.42,14.09))
        for i in range(5):
            y=.58-i*.145
            with b.at((0,y,-19.18+i*2.84)):
                if f:b.box((0,-.25,0),(14.4,.5,2.84),H,bone)
                else:
                    for j in range(7):
                        with b.at(((j-3)*2.04,0,0)):
                            b.box((0,-.26,0),(2.037,.52-.048*(abs(j-3)<2),2.833),'flagstone',b.r.choice([bone,shell,'b3a690']),.086)
                            if j in (1,5):b.box((-.72 if j==5 else .72,-.042,0),(.43,.104,2.83),G,brass)
        for s in both:
            with b.at(k=(s,1,1)):
                with b.at((6.75,0,-13.34)):
                    b.box((0,.84,0),(.73,1.32,14.2),A,bone,.05)
                    b.box((0,1.57,0),(.91,.19,14.28),G,gilt,.05)
                    if not f:
                        b.colbox((0,.84,0),(.76,1.68,14.2))
                        for i in range(6):
                            with b.at((0,0,-6.66+i*2.66)):
                                block(b,.24,1.56,.53,.52,shell)
                                block(b,1.8,.27,.59,.57,gilt,G)
                with b.at((8.42,0,0)):
                    if f:b.box((0,1,0),(4.48,2.2,6.75),A,bone)
                    else:
                        b.colbox((0,1,.5),(4.4,2,7.15))
                        for y,h,w,d,c in [(-.34,.79,2.21,4.35,marl),(.45,1.21,2.11,3.95,shell),(1.66,.24,2.19,3.99,brass),(1.9,.36,2.19,3.98,bone)]:
                            block(b,y,h,w,d,c,H if c!=brass else G,.082)
                    ward(b,f)
                    # stone back and the great folded wing
                    with b.at((0,0,-1.82)):
                        lat(b,[(2,1.86),(14,1.51),(16.5,1.78),(20,1.24),(26,.47),(29,.03)],H,shell,6 if f else 10)
                        if not f:
                            b.colbox((0,9,-.08),(3.02,13.4,2.61))
                            for y,w,h,c in [(14.5,1.74,1,bone),(15.5,2.04,.74,brass),(16.22,1.89,.49,gilt),(18.53,1.56,.44,gilt),(22.33,1.14,.38,brass)]:
                                block(b,y,h,w,w,c,H if c==bone else G)
                            for k in range(6):
                                with b.at(r=(0,k*60,0)):
                                    quill(b,[(0,16.31),(0,18.21),(0,21.31)],[.16,.71,.09],1.16,.46,chalk,H,True)
                            for j in range(6):
                                with b.at((0,0,-.34)):
                                    u=j/5
                                    quill(b,[(.81,10.2),(3.73+2.37*u,13.83),(4.56+4.11*u,18.56-4.89*u)],[.43,.98,.027],-.35,.9,shell,H,True)
                            with b.at((0,0,-1.63)):
                                arch(b,0,9.53,.02,1.12,4.54,.24,.46,G,gilt)
                                quill(b,[(0,4.88),(0,9.52),(0,14.09)],[.04,.76,.04],.13,.39,gilt,G)
                    pipe(b,[(.49,9.3,-.47),(3.46,12,-.62),(5.04,17,-.64),(5.49,21,-.51),(4.31,24.46,-.8)],[1.39,2.23,1.96,1.31,.08],H,bone,6 if f else 10)
                    for j in range(4 if f else 9):
                        u=j/(3 if f else 8)
                        path=[(1.12+1.95*u,12.86-3.13*u),(3.62+4.38*u,16-4*u),(4.97+4.52*u,19.59-4.51*u),(4.23+5.86*u,24.86-5.61*u)]
                        quill(b,path,[.33,1.28,1.05,.05],-.14-u*.84,.98,chalk if j%3 else shell,H,not f)
                    if f:
                        for j in range(3):
                            quill(b,[(1.33,11),(4.21+j,9.6),(4.1+j,3.34+j*2.35)],[1.03,1.6,.04],-.4,.85,bone)
                    if not f:
                        for j in range(6):
                            u=j/5
                            quill(b,[(.95,9.64+.96*u),(3.16+2*u,11.46-.6*u),(4.91+3.66*u,17.72-5.46*u)],[.31,1.06,.04],.48-.5*u,.75,bone if j%2 else chalk,H,True)
                        for j in range(6):
                            u=j/5
                            quill(b,[(1.18,11.4+u),(3.23+2.17*u,10.21+u),(4.14+2.31*u,7.23+u),(3.89+2.98*u,5.77+2.17*u),(2.45+3.15*u,2.42+4.77*u)],[.48,.99,.94,.67,.016],-.33-u*.19,.57,shell,H,True)
                        # Aged edge splits and studs on the sword plinth
                        for x in (-1.47,.87):
                            pipe(b,[(x,.47,3.974),(x-.25,.93,3.968),(x+.04,1.06,3.978),(x+.11,1.66,3.953)],[.014,.041,.046,.006],A,soot,4)
                        for j in range(3):
                            pipe(b,[(-1.84+j*1.61,.85,3.93),(-1.84+j*1.61,.85,4.084)],.106,G,brass,8)
                for z in ([0] if f else (-1.16,1.16)):
                    pipe(b,[(7.3,13,z-.48),(6.35,17.48,z-.23),(5.34,19.78,z),(3.37,21.62,z)],[1.16,1,.76,.69],H,chalk,5 if f else 10)
                    if not f:
                        pipe(b,[(6.37,14,z),(5.74,17.53,z),(4.54,19.86,z),(3.37,20.8,z)],[.35,.29,.24,.39],G,gilt,7)
        # The king's broken ring, cradling the beacon
        arch(b,0,22.5,0,5.21,5.21,.72,1.99,G,brass,110,430,24 if f else 48)
        if f:
            arch(b,0,22.5,1,5.22,5.22,.35,.32,H,chalk,110,430,24)
            for s in both:
                with b.at(k=(s,1,1)):
                    quill(b,[(4.31,24.16),(5.81,24.88),(7.26,26.35)],[.46,.51,.015],0,.47,leaf,G)
        if not f:
            for a in range(113,428,8):
                with b.at((0,22.5,0),(0,0,a-90)):
                    block(b,4.67,1.12,.34,1.026,brass if a%3 else gilt,G,.081)
            for s in both:
                with b.at(k=(s,1,1)):
                    arch(b,0,22.6,0,2.4,2.4,.119,.35,G,gilt,-54,63,16)
                    quill(b,[(4.31,24.16),(5.81,24.88),(7.26,26.35)],[.46,.51,.015],0,.47,leaf,G)
                    quill(b,[(4.36,23.33),(6.08,23.41),(7.21,24.02)],[.39,.41,.015],0,.41,gilt,G)
                    for z in both:
                        with b.at((0,0,z*.96)):
                            pad(b,[(4.09,20.72),(4.94,19.42),(5.92,20.19),(5.39,21.84)],0,.69,gilt,G)
        gem(b,(0,22.6,0),1.18,7.11,'ffe6a3',1.91,6 if f else 12)
        for s in both:
            with b.at(k=(s,1,1)):
                quill(b,[(0,19.46),(1.44,20.39),(2.96,20.91),(4.92,20.29)],[.14,.48,.48,.39],0,.67,gilt,G)
        if not f:
            for s in both:
                with b.at(k=(1,1,s)):
                    arch(b,0,22.5,.88,5.22,5.22,.46,.44,H,bone,110,430,48)
                    arch(b,0,22.5,1.1,5.19,5.19,.15,.17,G,leaf,110,430,48)
                    arch(b,0,22.5,.63,4.54,4.54,.06,.24,P,sun,110,430,48,1.36)
                    for a in range(110,431,16):
                        with b.at((0,22.5,0),(0,0,a-90)):
                            block(b,4.51,1.34,.26,.99,brass,G,.09)
                            pipe(b,[(0,5.21,.85),(0,5.21,1.23)],.181,G,leaf,8)
            for s in both:
                with b.at(k=(s,1,1)):
                    quill(b,[(1.76,27.24),(2.49,28.11),(2.91,28.96)],[.76,.47,.04],0,.85,leaf,G)
                    for i in range(4):
                        quill(b,[(.13,19.4),(.88,19.68+i*.13),(1.9+i*.62,21.16+i*.41)],[.05,.35,.05],.51,.42,leaf,G)

if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for i,fn in enumerate([pier,coil,claw,gate]):
        if names and fn.__name__ not in names: continue
        b=B(i+412)
        fn(b,False)
        with b.far():fn(b,True)
        out(b,fn.__name__)
