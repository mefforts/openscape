"""Common Unlit. Run in Blender background. -- review motion studio for proofs, draft for construction checks, optional kind filters.
Coordinates in hundredths of design height, Y up. All meshes authored in rest space.
"""
import sys,os,ast,json,struct,random
from math import sin,cos,pi,sqrt,radians
from pathlib import Path
import bpy
import numpy as np
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
root=here.parent
out=root/'game'/'models'
pic=root/'pictures'
import kit
from kit import B,rot,norm,hexc
kit.CRISP=False
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# Share only the champion photo studio, projection, AO and binary reader.
helpers='gather sheet scan bake studio place clear shot ortho'.split()
src=here/'champs1.py'
tree=ast.parse(src.read_text(encoding='utf-8-sig'))
tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in helpers]
O=(0,0,0)
# Keep the stored split normals through GLB readback and Cycles.
class Normals(ast.NodeTransformer):
    def visit_FunctionDef(self,node):
        if node.name=='scan':
            for n in ast.walk(node):
                if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='res[lev]':
                    n.value=ast.parse("p,c,v,g['NORMAL'][idx]",mode='eval').body
        if node.name=='place':
            node.body[0]=ast.parse('p,c,v,ns=data').body[0]
            node.body[4:4]=ast.parse("""
mesh.polygons.foreach_set('use_smooth',np.ones(len(p),bool))
mesh.normals_split_custom_set_from_vertices((ns.reshape(-1,3)[:,[0,2,1]]*[1,-1,1]).tolist())
""").body
        return node
exec(compile(Normals().visit(tree),str(src),'exec'))
def tile(arr,width,dist=0,sil=False):
    t,c,v,ns=arr
    C=np.array([0,1.8,dist+(t[...,2].max() if dist!=40 else 0)]) if dist else np.array([0,11.,80.])
    f=norm(np.array([0,(t[...,1].max()+t[...,1].min())*.5,0])-C)
    R=np.array([[1.,0.,0.],[0.,-f[2],f[1]],-f])
    p=(t-C)@R.T
    p[...,:2]/=-p[...,2:];p[...,2]=-1/p[...,2]
    L=p[...,:2].min((0,1));U=p[...,:2].max((0,1))
    w=width*2
    p[...,:2]=(p[...,:2]-(L+U)*.5)*w/(max(U-L)*1.085)+w*.5-.5
    a,d,g=p.transpose(1,0,2);dx=d-a;dy=g-a
    det=dx[:,0]*dy[:,1]-dx[:,1]*dy[:,0]
    lo=np.ceil(p[...,:2].min(1)).astype(int);hi=np.floor(p[...,:2].max(1)).astype(int)
    size=hi-lo+1
    cnt=np.where(det>1.e-9,size[:,0]*size[:,1],0)
    ids=np.repeat(np.arange(len(t)),cnt)
    off=np.arange(len(ids))-np.repeat(np.cumsum(cnt)-cnt,cnt)
    x=off%size[ids,0]+lo[ids,0];y=off//size[ids,0]+lo[ids,1]
    u=x-a[ids,0];v0=y-a[ids,1]
    m=(u*dy[ids,1]-v0*dy[ids,0])/det[ids]
    n=(v0*dx[ids,0]-u*dx[ids,1])/det[ids]
    mask=(m>=0)&(n>=0)&(m+n<=1.00001)
    face=ids[mask];pix=y[mask]*w+x[mask]
    z=a[face,2]+m[mask]*dx[face,2]+n[mask]*dy[face,2]
    Z=np.zeros(w*w);np.maximum.at(Z,pix,z);hit=z>=Z[pix]
    face=face[hit];pix=pix[hit]
    wt=np.stack((1-m[mask][hit]-n[mask][hit],m[mask][hit],n[mask][hit]),1)
    def interp(d):return np.einsum('ij,ijk->ik',wt,d[face])
    N=norm(interp(ns))
    view=norm(C-t.mean(1)[face])
    L=norm(np.array([-.55,.76,.62]))
    sun=np.maximum(N@L,0)[:,None]
    rim0=np.maximum(N@norm(np.array([.78,.56,-.46])),0)[:,None]
    spec=np.maximum((N*norm(view+L)).sum(1),0)[:,None]**27
    T=interp(c);ao=T[:,3:];T=T[:,:3]
    shine=np.where(v[face,0,:1]==21,.54,.085)
    pictures=[]
    for ni in [False,True]:
        col=T*(.26+.74*ao)*([.115,.132,.24]+sun*[.54,.26,.14]+rim0*[.25,.49,.87] if ni else [.33,.41,.54]+sun*[1.27,1.09,.94]+rim0*[.47,.71,1.09])
        col+=spec*shine*(.26 if ni else 1.)+T*v[face,0,1:]*(3.6 if ni else 2.67)
        img=np.empty((w*w,3),'f');img[:]=[.64,.71,.81] if sil else [.024,.035,.065] if ni else [.197,.255,.345]
        img[pix]=[.007,.009,.02] if sil else col
        img=img.reshape(width,2,width,2,3).mean((1,3));img[[0,-1]]=img[:,[0,-1]]=.014
        pictures.append(img)
    return pictures

B.bake_ao=bake
heights=dict(husk=2.2,mason=3.6,reed=2.6,hound=1.4,glare=1.6,imp=1.4*.64,gnasher=2*1.35,brute=4*1.12,gazer=1.6,cinder=2.4*1.1,magma=4.4*1.22)
names=list(heights)
beasts=['hound','gnasher']
air=['glare','gazer']
heavy=['mason','magma','brute']
S=(-1,1)
V=np.asarray
tau=2*pi
R=random.uniform
pick=random.choice
fixed={"husk":{"body":[0,0.988936,0],"head":[0,1.741388,0.128992],"leg_r":[-0.15479,0.988936,0],"arm_r":[-0.365477,1.633895,0],"leg_l":[0.15479,0.988936,0],"arm_l":[0.365477,1.633895,0]},"mason":{"body":[0,1.333741,0],"head":[0,2.889772,0.592774],"leg_r":[-0.407532,1.333741,0],"arm_r":[-1.259644,2.667482,0],"leg_l":[0.407532,1.333741,0],"arm_l":[1.259644,2.667482,0]},"reed":{"body":[0,1.206907,0],"head":[0,1.97046,0.098523],"leg_r":[-0.133006,1.206907,0],"arm_r":[-0.302958,1.871937,0],"leg_l":[0.133006,1.206907,0],"arm_l":[0.302958,1.871937,0],"arrow":[-0.394092,1.157645,0.098523]},"hound":{"body":[0,1.035177,0],"head":[0,0.992045,0.90578],"leg_fr":[-0.230039,0.977667,0.503211],"leg_br":[-0.186907,0.977667,-0.618231],"leg_fl":[0.230039,0.977667,0.503211],"leg_bl":[0.186907,0.977667,-0.618231],"tail":[0,0.992045,-0.819515]},"glare":{"eye":[0,1.321391,0],"ring":[0,1.321391,0],"veil":[0,1.068603,-0.137884]},"imp":{"body":[0,0.29924,0],"head":[0,0.572831,0.145345],"leg_r":[-0.076947,0.29924,0],"arm_r":[-0.213743,0.547181,0],"leg_l":[0.076947,0.29924,0],"arm_l":[0.213743,0.547181,0]},"gnasher":{"body":[0,1.634417,0],"head":[0,1.734997,1.584127],"leg_fr":[-0.567268,1.709852,0.880071],"leg_br":[-0.460906,1.709852,-1.08123],"leg_fl":[0.567268,1.709852,0.880071],"leg_bl":[0.460906,1.709852,-1.08123],"tail":[0,1.734997,-1.433258]},"brute":{"body":[0,1.771271,0],"head":[0,3.631105,0.708508],"leg_r":[-0.487099,1.771271,0],"arm_r":[-1.328453,3.365415,0],"leg_l":[0.487099,1.771271,0],"arm_l":[1.328453,3.365415,0]},"gazer":{"eye":[0,1.373065,0],"ring":[0,1.373065,0],"veil":[0,1.110392,-0.143276]},"cinder":{"body":[0,1.246892,0],"head":[0,2.130108,0.129885],"leg_r":[-0.171448,1.246892,0],"arm_r":[-0.363677,1.974246,0],"leg_l":[0.171448,1.246892,0],"arm_l":[0.363677,1.974246,0]},"magma":{"body":[0,1.795024,0],"head":[0,3.88922,0.797789],"leg_r":[-0.54848,1.795024,0],"arm_r":[-1.695301,3.590049,0],"leg_l":[0.54848,1.795024,0],"arm_l":[1.695301,3.590049,0]}}
joints={};raw={};record={}
ink='17161c'; coal='29272b'; smoke='43414a'; soot='353038'; iron='47505a'; steel='79838a'; blade='bac4c0'
brass='a27a50'; gilt='d5b477'; bronze='775338'; rust='914f38'; oxide='65392d'; copper='bc7651'; green='41615c'
hide='815446'; dark='4d322c'; umber='644336'; rope='ac875c'; ivory='d5c69e'; bone='b4a482'; stone='918579'
brick='853d32'; wine='562733'; moss='65633e'; reedgold='b49759'; flame='df5224'; lava='bb321a'
M='brushed';L='leather';F='fabric';W='paleroot';P='paint';K='lightrock'
def mat(c):
    if isinstance(c,tuple):return c
    return c,(M if c in (iron,steel,blade,brass,gilt,bronze,copper,green,rust,oxide) else L if c in (dark,hide,umber) else P)
def tint(c,a):
    c,l=mat(c)
    return (np.minimum(hexc(c)*a,.745),l)
def part(tag,p):
    global b
    b=B()
    b.options=[]
    parts[tag]=(b,V(p,dtype=float))
def count(k):return sum(len(d['p']) for d in k.get('s',[]))
def mesh(grid,c,e=0,smooth=0,loop=False,cap=True,wear=0):
    # ring tangent cross length points inward. Wind both cap fans consistently.
    v=V(grid);m,n,_=v.shape
    i=np.arange((m-1+loop)*n)
    j=i-i%n+(i+1)%n
    x=(i+n)%(m*n);y=(j+n)%(m*n)
    faces=np.vstack([np.stack([i,x,y],1),np.stack([i,y,j],1)])
    if cap and not loop:
        a=np.arange(1,n-1);q=np.stack([a*0,a,a+1],1)
        faces=np.vstack([faces,q,q[:,::-1]+(m-1)*n])
    p=v.reshape(-1,3)[faces]
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    valid=np.linalg.norm(normal,axis=1)>1e-7
    if not valid.any():return
    p=p[valid];faces=faces[valid];normal=norm(normal[valid])
    N=None
    if smooth:
        # Angle weighted normals. Keep cap fans out of the rolled edge.
        a=np.zeros((m*n,3))
        sides=valid[:2*(m-1+loop)*n].sum()
        for i in range(3):
            e1=norm(p[:,i-1]-p[:,i]);e2=norm(p[:,(i+1)%3]-p[:,i])
            weight=np.arccos(np.clip((e1*e2).sum(1),-1,1))
            np.add.at(a,faces[:sides,i],(normal*weight[:,None])[:sides])
        N=norm(normal[:,None]*(1-smooth)+norm(a)[faces]*smooth)
        N[sides:]=normal[sides:,None]
    col,layer=mat(c)
    colors=hexc(col)
    if wear:
        s=np.ones((m,n))
        s[[0,-1]]=1.32;s[1:-1]=.92
        colors=s.ravel()[faces,None]*colors
    b.tri(p,N,None,layer,colors,emit=e)
def submit(grid,c,e=0,smooth=0,loop=False,cap=True,wear=0,f=0):
    grid=V(grid)
    mesh(grid,c,e,smooth,loop,cap,wear)
    if f:
        b.options.append((f,b.M.copy(),grid,c,e,loop,cap))
def tube(path,c,n=7,f=0,*,axis='',sq=1,rough=0,s=.986,e=0,cap=True,w=0,phase=0):
    # x y z radius [depth]. Parallel transported elliptical cross sections.
    C=V([q[:3] for q in path],float)
    D=norm(np.gradient(C,axis=0))
    a=np.arange(n)*tau/n+phase
    ca=np.sign(np.cos(a))*abs(np.cos(a))**sq;sa=np.sign(np.sin(a))*abs(np.sin(a))**sq
    px=np.eye(3)[0 if abs(D[0,0])<.9 else 2]
    g=[]
    for i,q in enumerate(path):
        d=D[i]
        if axis=='y':d=V([0,1 if C[-1,1]>C[0,1] else -1,0])
        if axis=='z':d=V([0,0,1 if C[-1,2]>C[0,2] else -1])
        if axis:px=V([1.,0,0])
        px=norm(px-d*(d@px))
        z=np.cross(px,d)
        radius=q[3];depth=q[4] if len(q)>4 else radius
        a=C[i]+np.outer(ca*radius,px)+np.outer(sa*depth,z)
        if rough:a+=b.r.uniform(-1,1,a.shape)*rough*min(radius,depth)
        g.append(a)
    submit(g,c,e,s,False,cap,w,f)
def Y(path,c,n=10,f=0,**kw):
    tube([(x,y,z,a,d) for y,a,d,*p in path for x,z in [((p+[0,0])[:2])]],c,n,f,axis='y',**kw)
def Z(path,c,n=10,f=0,**kw):
    tube([(x,y,z,a,d) for z,a,d,y,*p in path for x in [p[0] if p else 0]],c,n,f,axis='z',**kw)
def seed(p,r,c,n=7,f=0,**kw):
    with b.at(p,k=r):
        path=[(-1,.22,.22),(-.55,.85,.85),(.1,1,1),(.66,.77,.77),(.98,.23,.23)] if n>=7 else [(-1,.31,.31),(-.35,.98,.98),(.51,.9,.9),(.97,.32,.32)]
        Y(path,c,n,f,**kw)
def link(a,d,r,c,n=6,f=0,t=None,**kw):
    tube([(*a,r),(*d,r if t is None else t)],c,n,f,**kw)
def band(p,rx,rz,h,c,n=10,f=0,**kw):
    x,y,z=p
    bevel=min(.19*h,.08*rx,.08*rz)
    if n>=9 and h>=1.2:
        Y([(y-h/2,rx-bevel,rz-bevel,x,z),(y-h/2+bevel,rx,rz,x,z),(y+h/2-bevel,rx,rz,x,z),(y+h/2,rx-bevel,rz-bevel,x,z)],c,n,f,**kw)
    else:Y([(y-h/2,rx,rz,x,z),(y+h/2,rx,rz,x,z)],c,n,f,**kw)
def hoop(p,rx,ry,r,c,n=12,k=5,f=0,angle=O,e=0):
    with b.at(p,angle):
        g=[]
        for a in np.arange(n)*tau/n:
            # radial cross tangent = z
            g.append([((rx+r*cos(t))*cos(a),(ry+r*cos(t))*sin(a),r*sin(t)) for t in np.arange(k)*tau/k])
        submit(g,c,e,.985,True,False,0,f)
def studs(p,rx,rz,r,c,n=10):
    for a in np.arange(n)*tau/n:
        q=V(p)+[rx*cos(a),0,rz*sin(a)]
        seed(q,(r,r,r),c,4,s=.12)
def block(p,size,c,angle=O,f=0,rough=.09):
    with b.at(p,angle,V(size)*.5):
        Y([(-1,.82,.82),(-.8,1,1),(.76,1,1),(1,.84,.84)],c,8,f,sq=.36,s=.09,rough=rough,w=1)
def fang(a,d,g,r,c,n=5,f=0,t=.08,**kw):
    tube([(*a,r),(*d,r*.72),(*g,t)],c,n,f,**kw)
def strip(path,width,c,side=(1,0,0),fold=.18,f=0):
    # Folded closed taper. Tips split in length and drift across the grain.
    A=V(path,float);D=norm(np.gradient(A,axis=0))
    z=norm(np.cross(side,D))
    x=norm(np.cross(D,z))
    a=np.linspace(0,1,len(A))
    w=width*(1-.64*a**1.6)*.5;w[-1]*=R(.06,.5)
    g=np.stack([A-x*w[:,None],A+x*w[:,None],A+z*(fold*w)[:,None]],1)
    submit(g,c,0,.93,False,True,0,f)
    # Smooth along warp, split at the fold and where front meets back.
    d=b.k['s'][-1]
    if len(d['p'])==6*(len(A)-1)+2:
        q=d['p']
        face=norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))
        rows=len(A)-1
        front,back=face[:-2].reshape(2,rows,3,3)
        mid=norm(front+back)
        joint=norm(np.concatenate([mid[:1],mid[1:]+mid[:-1],mid[-1:]],0))
        for j in (1,2):
            joint[:,j]=norm(joint[:,j]+joint[:,3-j]*.39)
        l=joint[:-1].reshape(-1,3);r=joint[1:].reshape(-1,3)
        d['n'][:-2]=np.vstack([np.stack([l,r,r],1),np.stack([l,r,l],1)])
def skirt(p,rx,rz,length,colors,N=72,width=3,sweep=0,flare=1.28,back=0):
    for i in range(N):
        a=R(0,tau);x=cos(a);z=sin(a)
        u=R(.74,.96);l=length*R(.47,1.2)*(1-back*z)
        path=[V(p)+[rx*x*(u+t*(flare-u))+sweep*t*t+t*R(-1,1),-l*t,rz*z*(u+t*(flare-u))-t*t*length*.09+t*R(-.8,.8)] for t in [0,.31,.74,1]]
        strip(path,width*R(.24,1.55),tint(pick(colors),R(.72,1.13)),(-z,.08,x),R(.23,.55),1 if i%6==0 else 0)
def reductions(obj):
    global b
    b=obj
    # Re-sample dominant silhouettes. Each component keeps its own colour, orientation and closure.
    options=[]
    for f,A,g,c,e,loop,cap in obj.options:
        m,n=g.shape[:2]
        extent=np.ptp((g@A[:3,:3].T).reshape(-1,3),0)
        score=f*100+np.linalg.norm(extent)
        steps=min(m,(16 if who in air else 10) if loop else (5 if f>=4 else 4 if f>=3 else 3))
        sides=min(n,5 if who in beasts+["imp","reed","brute","magma"] and f>=4 else 8 if who in air and f>=3 and not loop else 4 if not loop and f>=2 else 3)
        ii=np.round(np.linspace(0,m if loop else m-1,steps,endpoint=not loop)).astype(int)
        jj=np.round(np.arange(sides)*n/sides).astype(int)
        h=g[ii][:,jj]
        # broaden a touch against loss of volume at low polygon count
        h=h.mean(1,keepdims=True)+(h-h.mean(1,keepdims=True))*(1.13 if n>sides else 1)
        obj.M=A
        with obj.far():mesh(h,c,e,.93,loop,cap)
        options.append((score,obj.farv['s'].pop()))
    obj.M=np.eye(4)
    assert options
    return sorted(options,key=lambda x:-x[0])
def select_far():
    entries=[];total=0
    for key,(obj,p) in parts.items():
        opts=reductions(obj)
        first=opts.pop(0)[1];obj.farv['s'].append(first);total+=len(first['p'])
        entries.extend((score,obj,d) for score,d in opts)
    for score,obj,d in sorted(entries,key=lambda x:-x[0]):
        cost=len(d['p'])
        if total+cost<=1084:
            obj.farv['s'].append(d);total+=cost
    return total

def build(name):
    global parts,who
    who=name;parts={}
    random.seed(names.index(name)*63+121)
    if name in beasts:beast()
    elif name in air:flier()
    elif name in heavy:giant()
    else:walker()
    finish()
    if 'islands' in args:connections()
    p=np.concatenate([gather(o.k,'p') for o,j in parts.values()]).reshape(-1,3)
    extent=np.ptp(p,0)
    # Bind coordinates are independent of crest height and cloth variation.
    unit=fixed[name][next(iter(parts))][1]/next(iter(parts.values()))[1][1]
    sy=heights[name]/unit/(extent[1] if name in air else p[:,1].max())
    pivot=115 if name in air else 0
    for obj,j in parts.values():
        for d in obj.k['s']:
            d['p'][...,1]=pivot+(d['p'][...,1]-pivot)*sy
            d['n']=norm(d['n']/[1,sy,1])
        for _,A,*_ in obj.options:
            A[1]*=sy
            A[1,3]+=pivot*(1-sy)
    extent[1]*=sy
    far=select_far()
    joints[name]={}
    total=B()
    cost={}
    for tag,(o,j) in parts.items():
        joints[name][tag]=fixed[name][tag]
        assert np.linalg.norm(V(joints[name][tag])-j*unit)<.000002
        cost[tag]=count(o.k)
        for lod in (o.k,o.farv):
            for d in lod['s']:
                x,y,z=d['p'].transpose(2,0,1)
                patina(d)
                value=d['c'][...,:3]
                if not d['u2'][0,0,1]:
                    grain=.99+.046*np.sin(x*1.8+y*1.1-z)*np.sin(y*1.37+z)+ .067*np.sin(x*.51+y*.38-z*.71)
                    grain*=.66+.34*np.clip((y-2)/22,0,1)
                    value*=grain[...,None]
                np.minimum(value,.745,out=value)
                d['uv']=d['uv']*unit*1.45
                if lod is o.farv:
                    total.k.setdefault('s',[]).append(dict(d,p=d['p']*unit,c=d['c'].copy()))
                d['p']=(d['p']-j)*unit
    print('BUDGET',name,sum(cost.values()),far,cost,'bounds',np.round(extent*unit,3),flush=True)
    parts['all']=(total,np.zeros(3))
    # Distant fallback for the assembled substitute, retaining a piece of every moving part.
    total.farv=horizon(unit)
    save='draft' not in args
    if save:assert 13000<=sum(cost.values())<=17000 and 900<=far<=1100
    for tag,(o,j) in parts.items():
        if save:o.save('fo_'+name+'_'+tag,heights[name]*.078,16,ground=tag.startswith('leg') or tag=='all')
        for level,k in [('mesh',o.k),('far',o.farv)]:
            raw[name,tag,level]=tuple(gather(k,q) for q in ('p','c','u2','n'))
def verify(name):
    costs=record[name]={}
    for k in [*joints[name],'all']:
        data=scan(out/('fo_'+name+'_'+k+'.glb'))
        for level,d in data.items():raw[name,k,level]=d
        costs[k]=[len(data[q][0]) for q in ('mesh','far')]
    assert joints[name]==fixed[name]
    p=np.concatenate([raw[name,k,'far'][0]+j for k,j in joints[name].items()])
    assert costs['all'][1]<=120
    assert np.allclose(p,raw[name,'all','mesh'][0],atol=2e-6)
    n=sum(costs[k][0] for k in joints[name])
    assert 13000<=n<=17000 and 900<=len(p)<=1100
    pts=assembly(name)[0].reshape(-1,3)
    assert abs(np.ptp(pts[:,1])-heights[name])<.002
    print('CHECK',name,n,costs['all'],np.round(np.ptp(pts,0),3),np.round(pts.min(0),3),np.round(pts.max(0),3),flush=True)
def pose(name,mode='rest',u=1):
    j={k:V(p) for k,p in joints[name].items()}
    data={k:(p,np.eye(3)) for k,p in j.items()}
    if mode=='rest':return data
    i=['guard','wind','blow','stagger','walk','sweep'].index(mode)
    if name in air:
        data['eye']=j['eye'],rot([0,6,-6,10,-4,0][i],[0,-8,0,13,9,0][i])
        data['ring']=j['ring'],rot(0,0,u*[0,43,87,-22,14,180][i])
        data['veil']=j['veil'],rot(u*[2,-9,8,9,-5,0][i],0,4)
        return data
    dog=name in beasts
    A=rot(*np.multiply(u,([(-2,2,0),(-12,6,0),(15,0,0),(-17,8,6),(5,0,0),(30,0,0)] if dog else [(3,0,0),(-12,-15,0),(30,0,0),(-20,8,-9),(6,9,0),(0,26,0)])[i]))
    aiming=name=='reed' and i in (1,2)
    if aiming:A=rot(2*u,-32*u)
    hip=j['body']
    for k,p in j.items():
        q=hip+A@(p-hip);a=A;s=1 if k.endswith('l') else -1
        if k.startswith('leg'):
            if dog:
                sign=1 if k[4]=='f' else -1
                a=rot(u*(sign*[3,36,-39,20,45*s,0][i]),0,s*5)
            else:q=p;a=rot(u*[0,0,0,5*s,45*s,0][i])
        elif k.startswith('arm'):
            hit=s<0 or name in ('mason','magma')
            ang=[-12,-175 if hit else -28,-98 if hit else -22,-31,-26*s,-91][i]
            if name=='reed':ang=[-4,-83 if s>0 else -59,-90,-12,-14*s,-84][i]
            a=A@rot(u*ang,(-s*14 if i==5 else 0),s*[5,6,9,19,7,10][i])
            if aiming:
                a=rot((-66 if i==1 else -71)*u,(-20 if s>0 else 26)*u)
        elif k=='head' and aiming:a=rot(-6*u,3)
        elif k=='head':a=A@rot([0,8,-17,-7,0,-24 if dog else 0][i],-6)
        elif k=='tail':a=A@rot(0,28*u)
        data[k]=(q,a)
    if 'arrow' in j:
        q,a=data['arm_r'];data['arrow']=(q+a@(j['arrow']-j['arm_r']),np.eye(3) if aiming else a)
    if dog or mode in ('walk','stagger'):
        low=min((raw[name,k,'mesh'][0]@a.T+p)[...,1].min() for k,(p,a) in data.items() if k.startswith('leg'))
        data={k:(p-[0,low,0],a) for k,(p,a) in data.items()}
    return data
def assembly(name,mode='rest',yaw=0,far=False):
    data={'all':(V(O),np.eye(3))} if far else pose(name,mode)
    arr=[]
    for k,(p,a) in data.items():
        t,c,v,ns=raw[name,k,'mesh']
        arr.append(((t@a.T+p)@rot(0,yaw).T,c,v,ns@a.T@rot(0,yaw).T))
    return tuple(np.concatenate(q) for q in zip(*arr))
def angle(n):return -56 if n in beasts else -18 if n in air else -32
def proofs(group):
    for i in range(0,len(group),4):
        rows=[]
        for n in group[i:i+4]:
            row=[tile(assembly(n,yaw=a),300)[0] for a in (angle(n),0,90,159)]
            row.append(tile(assembly(n,yaw=angle(n),far=True),300)[1])
            rows.append(row)
        sheet('turn'+str(i//4+1),rows[::-1])
    if len(group)==11:
        strips=[]
        for n in group:
            strips.append([tile(assembly(n,yaw=angle(n),far=far),172,40,True)[0] for far in (False,True)])
        sheet('silhouettes',list(zip(*strips))[::-1])
    if 'review' in args:
        for n in group:
            rows=[]
            for m,a in zip(['guard','wind','blow','stagger','walk'],[angle(n),47,-58,-7,119]):
                if n in air:a*=.43
                d=assembly(n,m,a)
                view=[tile(d,216,l) for l in (3,8,25)]
                rows.append([q[j] for j in (0,1) for q in view])
            sheet(n+'_combat',rows[::-1])
            print('proof',n,flush=True)
def portraits(group):
    # Equal-size, side-lit Cycles studies, composed from the exported parts.
    studio()
    mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.54
    sc.render.threads=8
    sc.view_settings.exposure=.57
    for i in range(0,len(group),4):
        row=group[i:i+4]
        for j,n in enumerate(row):
            yaw=-62 if n in beasts else -21 if n in air else -29
            p,c,v,ns=assembly(n,'guard',yaw)
            lo=p.min((0,1));hi=p.max((0,1))
            p=(p-[(lo[0]+hi[0])/2,lo[1],(lo[2]+hi[2])/2])*3.35/max(hi[1]-lo[1],(hi[0]-lo[0])*.94)
            place((p,c,v,ns),(4.12*(j+.5-len(row)/2),.31 if n in air else 0,0))
        ortho(0,0,1.74,4.12*len(row),.087)
        shot('gallery'+str(i//4+1),700*len(row),676,6)
        clear()

def company(group):
    studio()
    mat.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.54
    sc.view_settings.exposure=.5
    sc.render.threads=8
    for far,night in [(False,False),(True,True)]:
        post=B();post.box((0,.9,0),(.13,1.8,.13),M,brass)
        post.box((0,1.76,0),(.32,.08,.16),M,gilt,emit=.34)
        arr=[tuple(gather(post.k,k) for k in ('p','c','u2','n'))]+[assembly(n,yaw=angle(n),far=far) for n in group]
        gap=.48;H=max(a[0][...,1].max() for a in arr)
        width=sum(np.ptp(a[0][...,0])+gap for a in arr)+gap
        x=gap-width*.5
        for a in arr:
            place(a,(x-a[0][...,0].min(),0,0));x+=np.ptp(a[0][...,0])+gap
        ortho(0,0,H*.48,width,.055)
        px=4900 if not far else 3450
        if night:sc.view_settings.exposure=1.43
        shot('company_far' if far else 'company',px,int(px*H*1.2/width),4,night)
        clear()
def main():
    group=[n for n in names if n in args] or names
    if (root/'joints.json').exists():joints.update(json.loads((root/'joints.json').read_text()))
    for n in group:
        if 'reuse' not in args:build(n)
        if 'draft' not in args:verify(n)
        if 'motion' in args:motion(n)
    if 'draft' not in args:
        (root/'joints.json').write_text(json.dumps(joints,indent=2)+'\n')
        if group==names:(root/'triangles.json').write_text(json.dumps(record,indent=2)+'\n')
    if 'pass' in args:
        i=int(args[args.index('pass')+1])
        modes=['guard','rest','stagger','guard']
        for row in range(0,len(group),4):
            views=[]
            for n in group[row:row+4]:
                yaw=[angle(n),18 if n not in beasts else 56,-139,angle(n)][i]
                if n in air:yaw*=.69
                views.append(tile(assembly(n,modes[i],yaw),418,[8,3,8,3][i])[int(i==2)])
            sheet('trial'+str(i)+'_'+str(row//4),[views])
    elif 'check' not in args:proofs(group)
    if 'studio' in args:company(group)
    if 'portraits' in args:portraits(group)


def spline(path,steps=2):
    p=V(path,float)
    v=np.gradient(p,axis=0)
    out=[]
    for i in range(len(p)-1):
        for t in np.arange(steps)/steps:
            out.append(p[i]+(p[i+1]-p[i])*t*t*(3-2*t)+t*(1-t)*((1-t)*v[i]-t*v[i+1]))
    return np.vstack([out,p[-1]])
def bulge(x,w):
    return np.exp(-(x/w)**2)
def sculpt(path,c,n=16,f=5,shape=None,steps=2,axis='y',sq=1):
    # Anatomical section loft. Return a sampler for scars, fused rocks and sinews.
    p=spline([list(q)+[0.]*(5-len(q)) for q in path],steps)
    def sample(a,h,d=0):
        x,z,u,v=[np.interp(h,p[:,0],q) for q in p.T[1:]]
        ca,sa=np.cos(a),np.sin(a)
        X=x*np.sign(ca)*abs(ca)**sq;Z=z*np.sign(sa)*abs(sa)**sq
        if shape:X,h,Z=shape(X,h,Z,ca,sa)
        X=X+u+ca*d;Z=Z+v+sa*d
        return np.stack(np.broadcast_arrays(X,h,Z) if axis=='y' else np.broadcast_arrays(X,Z,h),-1)
    a=np.arange(n)*tau/n
    g=sample(a if axis=='y' else -a,p[:,0,None])
    submit(g,c,0,1,f=f)
    return sample
def shard(at,a,y,w,h,r,c,slant=0,f=0,box=False):
    # A bed cleaved from the underlying surface, keyed below it. Rolled weathered lip.
    corners=[(-1,-.79),(-.61,-1),(.92,-.92),(1,.45),(.65,1),(-.96,.89)]
    if box:corners=[(-1,-1),(1,-1),(1,1),(-1,1)]
    p=V(corners)+b.r.uniform(-.14,.14,(len(corners),2))
    g=[]
    for scale,depth in [(.89,-.58),(1,.66),(.73,1)]:
        x,z=p.T*scale
        g.append(at(a+x*w,y+(z+slant*x)*h,r*(depth+.15*x-.14*z)))
    submit(g,c,0,.48,wear=1,f=f)
def seam(at,a,y,w,h,r,c,offset=0,n=6,steps=7,bow=0,e=0):
    path=[]
    for t in np.linspace(-1,1,steps):
        xyz=at(a+w*t,y+h*t+bow*t*t,offset)
        path.append((*xyz,r*(.12+.88*(1-t*t)**.64)))
    tube(path,c,n,e=e)
def hand(p,s,c,grip=False,size=1,long=False):
    with b.at(p,(0,0,0),(s*size,size,size)):
        sculpt([(-1.85,1.3,2.32),(-.43,1.75,2.98),(1,1.87,3.06),(2.42,1.72,2.24),(3.14,1.41,1.58)],c,10,3,sq=.83)
        for i in range(4):
            z=(i-1.5)*1.39;l=[4.1,5.2,5.6,5][i]*(1.86 if long else 1)
            if grip:
                path=[(1.38,1,z,.84),(1.78,-1.45,z,.88),(1.29,-2.24,z,.77),(.26,-2.59,z,.81),(-1.31,-2.08,z,.69),(-1.68,-.51,z,.56)]
            else:
                path=[(1,.2,z,.91),(1.3,-l*.22,z*1.1,.73),(1.35,-l*.47,z*1.25,.84),(.78,-l*.67,z*1.4,.63),(.37,-l*.83,z*1.46,.72),(-.78,-l,z*1.47,.46)]
            tube(path,c,7)
            a=path[-1]
            nail='99846a' if who in ['imp','brute','mason'] else tint(c,1.52)
            if not grip:fang(a[:3],(a[0]-.65,a[1]-.31,a[2]),(a[0]-1.8,a[1]+.15,a[2]),.48,nail)
            else:seed((-2.09,-.91,z),(.16,.63,.42),nail,4)
            tube([(1.18,2.45,z*.68,.24),(1.66,1.68,z,.36),(1.68,-.12,z,.39)],tint(c,1.23),5)
        tube([(-1.32,1.85,1.05,1.15),(-1.75,.85,2.65,.99),(-1.89,-1,2.94,.91),(-1.18,-2.13 if grip else -3.7,2.9,.63)],c,8)
        seed((-1.77,-1.78 if grip else -3.15,3.53),(.55,.72,.31),nail,6)
def pole(gaoler=False):
    tube([(0,0,-24,1.02),(0,0,-8,1.2),(0,0,12,1.12),(-1,-2,36,1.31),(-1,-2,53,1.42)],(umber,W),9,4)
    for z in [-23,-9,-7,-5,5,7,9,25,27,35,40,42,50]:
        y=-max(0,min(2,(z-12)/12))
        link((y/2,y,z),(y/2,y,z+1.33),1.54,brass if z in (-9,9,42) else dark,7)
    with b.at((-1,-2,0)):
        if gaoler:
            tube([(0,0,43,2),(0,0,53,2.7),(0,3,59,2.44),(0,9,60,2.34),(0,13,56,2.08),(0,13,49,1.52),(0,10,44,.12)],steel,8,4,s=.18,sq=.5)
            fang((0,-1,53),(0,-5,50),(0,-8,41),2,iron,6,2)
        else:
            Z([(38,1.7,2,0),(44,1.6,2,0),(51,1.4,2.7,0),(68,.12,.19,-1)],steel,6,3,s=.08)
            tube([(0,0,43,1.3,3.8),(0,5,46,1.4,5),(0,10,48,1,8),(0,14,47,.21,12.6)],iron,8,3,s=.1,sq=.66)
            tube([(0,13.4,35,.3),(0,14.7,43,.61),(0,14.5,52,.49),(0,14,59,.13)],blade,5)
            fang((0,0,48),(0,-6,47),(0,-10,40),2.2,bronze,6,2)
            for y in (4,7,10):link((-1.4,y,47),(1.4,y,47),.62,gilt)
def sword():
    link((0,0,-11),(0,0,9),1.05,dark,8,2)
    seed((0,0,-11),(1.76,1.85,2.6),bronze)
    hoop((0,0,6),4.2,5,.65,brass,14,5)
    for a in S:link((0,0,6),(a*4.2,0,6),.72,bronze,6)
    tube([(0,-9,11,.21),(0,-6,8,.83),(0,0,6,1.2),(0,6,4,.9),(0,10,0,.22)],bronze)
    Z([(6,.8,2.3,0),(13,.84,2,0),(39,.71,1.82,1),(55,.46,1.49,3),(67,.06,.09,8)],iron,4,4,s=0)
    tube([(0,-2,8,.43),(0,-1.06,33,.4),(0,-.84,39,.42),(0,1.53,55,.36),(0,4.82,61,.3),(0,8,67,.08)],flame,5,2,e=1.27)
def bow():
    for s in S:
        with b.at(k=(1,s,1)):
            tube([(0,0,0,1.28),(1,6,1,1.53),(7,14,2,1.68),(10,24,2,1.4),(8,34,1,.93),(3,41,0,.7),(4,45,1,.16)],(umber,W),8,4,sq=.54)
            tube([(1,5,1,.56),(5.7,14,2,.85),(8.6,24,2,.73),(7.1,34,1,.48),(3,41,0,.25)],ivory,6)
            link((3,41,0),(3,0,0),.108,rope,4)
            for a,d,y in [(0,1,4),(7.6,2,16),(10,2,25),(4,0,40)]:
                band((a,y,d),1.82 if y<30 else 1.2,1.72 if y<30 else 1.2,1.3,brass,7)
            fang((9,21,2),(13,24,2),(15,33,2),1.4,bone)
def boot(s,x,shin,c):
    with b.at((x,0,0),(0,s*9,0)):
        Y([(0,4,8,0,3.3),(1.6,4.3,8.32,0,3.3),(3.33,4,7.72,0,3.1),(6,3.3,4.33),(9,3,3)],c,10,3,sq=.64)
        Y([(0,4.1,8.2,0,3.35),(1,4.34,8.5,0,3.37)],coal,10,sq=.57)
        for j in range(3):
            with b.at((0,4.79-.57*j,4+2.36*j),(14,0,0)):
                seed(O,(4.22-.3*j,.82,1.8),shin,7,sq=.65)
def cane(at,lo,hi,count,r,twist=.36):
    # Narrow reeds follow the varying circumference inside their lashings.
    for i in range(count):
        a=(i+R(-.36,.36))*tau/count
        top=hi+R(-1,3.8)
        foot=lo+R(-2.1,2)
        p=[]
        for t in np.linspace(0,1,4 if who=='reed' else 6):
            q=at(a+twist*t+.07*sin(i+t*6),foot+t*(top-foot),r*R(.12,.88))
            p.append((*q,r*R(.63,1.19)*(.43 if t==1 else 1)))
        if who=='husk':
            for j in range(1,len(p)-1):
                q=V(p[j])
                q[:3]+=b.r.uniform(-.71,.71,3)
                p[j]=q
        tube(p,(pick(['503729','7b5e48','9f835c','503d30','654730'] if who=='husk' else ['948146','c9ad67','92855d',reedgold,rope,'cbbc82','84754d']),W),3)
def char(at,lo,hi,k,n):
    for i in range(n):
        for j in range(k):
            a=(i+.17*sin(j+i/2))*tau/n
            if R(0,1)<.21:continue
            h=(hi-lo)/k
            y=lo+(j+.5+R(-.14,.14))*h
            shard(at,a,y,R(.8,1.02)*pi/n,h*R(.37,.56),R(.54,1.55),tint((smoke,W),R(.44,1.18)),R(-.34,.29),box=True)
def hammered(x,y,z,ca,sa):
    hurt=bulge(x+6,3)*bulge(y-69,3)
    return x+ca*.31*np.sin(2*y+x),y-.44*ca,z+sa*(1.53*bulge(x,3)-1.91*hurt+.17*np.cos(3*x+y))
def walker():
    reed=who=='reed';imp=who=='imp';husk=who=='husk';cin=who=='cinder'
    hip,neck,shoulder,x,u,z,hy,ax={'husk':(46,81,76,7.2,17,6,39,20),'cinder':(48,82,76,6.6,14,5,40,17),'imp':(35,67,64,9,25,17,22,34),'reed':(49,80,76,5.4,12.3,4,47,16)}[who]
    skin=(reedgold,W) if reed else ('856556',L) if imp else (coal,W) if cin else (dark,W)
    plate=bone if reed else iron if husk else dark if imp else soot
    cloth=[wine,brick,'682d2e'] if husk else [moss,reedgold,rope,bone] if reed else [dark,hide,umber] if imp else [coal,soot,smoke,'4d2825']
    part('body',(0,hip,0))
    k=1.46 if imp else .72 if reed else 1
    with b.at(k=(k,1,k)):
        chest=sculpt([(hip-5,6,5),(hip-1,10.6,7),(hip+6,9.5,6.6),(hip+11,8.4,6.7,0,-1),(shoulder-10,12.2,8.7,0,-.8),(shoulder-4,14.8,9.6),(shoulder+1,14,8.6),(shoulder+5,7,6,0,2)],skin,16,5)
        Y([(hip-3,8,5),(hip+1,11,7.8),(hip+6,10,7.5)],(cloth[0],F),12,2)
        for y in [hip+3,hip+6]:band((0,y,0),11.25,8.13,2.24,dark,12)
        block((1,hip+5,8.1),(4.6,3.65,1.1),brass,(0,0,-6))
        skirt((0,hip+4,0),10.9,7.55,(16 if imp else 22) if not reed else 23,[(a,F if not reed else W) for a in cloth],76,3.2,-4 if cin else 0,1.32,.59)
    tube([(0,shoulder-7,0,6*k),(0,shoulder,1,6.45*k),(0,neck+3,z,5.35*k)],skin,10,4)
    for a in S:
        link((0,shoulder-2,0),(a*(u+.5),shoulder,0),6.3*k,skin,9,3,t=5*k)
    if husk:
        cuirass=sculpt([(55,8,7),(57,10.7,8.3),(65,13,10.3),(71,15.1,11),(76,15,9.7),(79,10.7,8)],iron,18,4,sq=.89,shape=hammered,steps=3)
        for y,r in [(56,10.9),(59,11.54),(62,12.34)]:
            band((0,y,0),r,8.86+(y-56)*.27,1.45,steel,12)
            band((0,y-.65,0),r+.2,9.1+(y-56)*.27,.48,brass,12)
        tube([(0,55,8,.4),(0,65,10.7,1.6),(0,71,11.4,.79),(0,76,10,.5)],brass,6)
        for s in S:
            for i in range(3):
                fang((0,66+i*2,11),(s*5,68+i*2,10),(s*(11-i),70+i*2,7.6),.71,brass)
        tube([(-9,76,8,.5),(-6,74,10,.66),(-7,71,9.7,.46),(-4,66,10.3,.28),(-5,63,9,.14)],ink,5)
        Y([(75,11,9,0,1),(78,13,10,0,1),(82,10,8,0,2)],(wine,F),12,3)
        band((0,81,2),10.8,8.9,1.34,brass,12)
        for a in S:
            seam(cuirass,pi/2-a*.61,74,.46,-a*2.2,.51,brass,.16,6,9,bow=-.5)
            seam(cuirass,pi/2-a*.62,72,.41,-a*1.8,.41,bronze,.18,5,8,bow=-.47)
        for i in range(19):
            a=R(0,tau)
            tube([(6*cos(a),77,1+5*sin(a),.91),(8*cos(a),81,4+5*sin(a),.77),(9*cos(a),84,5+6*sin(a),.58),(8*cos(a+.4),87,3+5*sin(a+.4),.23)],(pick([umber,rope,'805c36']),W),5)
        for i in range(30):
            x0=R(-10,9)
            strip([(x0,79,-4),(x0-1,73,-10),(x0-2,62,-13),(x0-9, R(20,57),-18)],R(1,4),(pick(cloth),F))
    if reed:
        with b.at(k=(k,1,k)):cane(chest,49,80,69,.78)
        for s in S:
            for i in range(5):
                tube([(0,75-i*2.4,-5,.93),(s*(10-i*.52),72-i*2,0,1.2),(s*(7-i*.68),70-i*2,5,.88),(0,68-i*2,6.85,.52)],ivory,6)
        Y([(69,6,5,0,1),(74,9,6),(79,9.6,6),(82,5.7,5,0,3)],(moss,F),9,3)
        for a in S:
            for i in range(18):
                x0=a*R(2,8)
                strip([(x0,78,-3),(x0,70,-7),(x0*1.13,62,-8),(x0*1.27,R(39,60),-11)],R(1,3),pick([moss,reedgold,bone]))
        for i in range(23):
            s=pick(S);h=R(83,94)
            strip([(0,74,-2),(s*6,79,-5),(s*R(8,15),h,-R(8,13))],R(.7,2.51),pick(cloth))
    if imp:
        sack()
        for a in S:
            with b.at(k=(k,1,k)):
                for i in range(4):
                    seam(chest,pi/2+a*.63,51+i*2.34,.57,a*1.31,.84,('795442',L),-.32,bow=.81)
            for i in range(9):
                x0=R(5,15)*a
                strip([(x0,67,5),(x0,62,11),(x0-3,R(54,61),14)],R(1,4),(dark,F))
    if cin:
        for a in S:
            for i in range(4):
                x0=a*(4+i*1.14)
                strip([(x0,57,5),(x0*1.33,49,7.5),(x0*1.55,34,6),(x0*2.1,R(9,25),-2)],R(3,6),('483337',F),f=1)
        char(chest,55,80,7,15)
        tube([(*chest(pi/2+.14*sin(i*1.32)+.068*cos(i*3.2),54+i*2.36,.94),.31+.12*sin(i*1.13)) for i in range(12)],flame,5,3,e=1.27)
        for i in range(30):
            x0=R(-9,7);y=R(67,78)
            strip([(x0,y,-4),(x0-4,y+1,-10),(x0-8,y-4,-16),(x0-R(12,26),y-R(3,22),-R(20,31))],R(1.4,5),(pick(cloth),F))
    part('head',(0,neck,z))
    with b.at((0,neck,z),(7,-4 if imp else -6,-3 if imp else -4)):head_light()
    for s in S:
        side='l' if s==1 else 'r'
        part('leg_'+side,(s*x,hip,0))
        with b.at(k=(s,1,1)):
            knee=hip*.53;fx=x*1.43;r=3.5 if reed else 6 if imp else 5
            shin=sculpt([(3,2.6,3,fx,0),(9,2.8,3.4,fx,-.7),(knee-6,r*.91,r,fx,-1.34),(knee,r*.83,r*.9,x+2,1.9),(knee+4,r,r,x+1,1),(hip-6,r*1.29,r*1.23,x,0),(hip+1,r*1.27,r*1.21,x,0),(hip+4,r*.66,r*.72,x,0)],skin,14,5)
            if husk:
                if s>0:
                    sculpt([(6,3.1,3.6,fx,0),(15,4.6,5.4,fx,-.87),(knee-2,4.9,5.4,fx,.8),(knee+1,4.3,4.3,fx,1.7)],plate,14,2,sq=.84)
                    link((fx,6,3.55),(x+2,knee,7.1),.61,brass,5)
                    seed((x+2,knee,3),(r,r*1.09,r*.73),plate,12,1,sq=.8)
                else:cane(shin,7,knee+3,18,.61)
                for i in range(3):
                    with b.at((x,hip-4-3.63*i,1.6),(10,11,-7)):
                        Y([(-3,6,5.6),(-2.62,6.51,5.8),(1.76,6.28,5.2),(3,5.6,4.7)],iron,14,w=1)
            if cin:char(shin,7,hip-3,7,8)
            if reed:
                cane(shin,6,hip-1,35,.46)
                link((fx,8,2),(fx,knee,5),1.14,ivory,7)
            if imp:
                for a in (.5,1.6,2.1):seam(shin,a,14,.24,9,1.12,skin,-.53)
                for i in range(3):seam(shin,1.55,knee-2+i*1.4,.81,.78,.56,tint(skin,.91),-.3,bow=-.72)
            for y in ((7,10,knee-3,knee+5,hip-6) if reed else (8,knee+5) if husk else ()):
                j=fx if y<knee else x+1
                band((j,y,0 if y<12 else 1),3.98 if y<12 else r*1.24,4.36 if y<12 else r*1.34,1.4,brass if husk else dark,10)
            if imp or reed:
                seed((fx,3,1),(4.3,3,6),skin,10,3)
                for i in [-1.5,-.5,.5,1.5]:
                    z1=10-abs(i)*1.5
                    tube([(fx+i,3,2,1.4),(fx+i*2,2.33,5,1.33),(fx+i*2.31,2.1,z1-1,1.46),(fx+i*2.5,1.48,z1,1.23)],bone if reed else hide,7)
                    fang((fx+i*2.5,1.94,z1),(fx+i*2.68,1.32,z1+1.42),(fx+i*2.7,.41,z1+3),.91,bone if reed else '9e886d')
            else:boot(1,fx,plate,dark)
        part('arm_'+side,(s*u,shoulder,0))
        with b.at(k=(s,1,1)):
            r=3.4 if reed else 6.3 if imp else 4.52;el=(hy+shoulder)*.5
            arm=sculpt([(hy,2.49,2.43,ax,4),(hy+7,r*.91,r,ax,2),(el-5,r*1.12,r,ax,-2.5),(el,r*.76,r*.91,ax,-3),(el+6,r,r,ax-1,-1),(shoulder,r*1.35,r*1.43,u,0),(shoulder+4,r*.31,r*.31,u,0)],skin,12,5,steps=3)
            if reed:cane(arm,hy+1,shoulder,32,.51)
            if husk:cane(arm,el-7,el+8,18,.64,-1.33)
            if cin:char(arm,hy+2,shoulder-2,7,8)
            if imp:
                for a in (-.73,.82,1.83):
                    seam(arm,a,el+8,-.51,11,1.86,skin,-.86,8,10)
                    seam(arm,a,el-9,.38,10,.96,skin,-.51,6,9)
                for i in range(4):seam(arm,1.54,el+i*1.27-2,.84,.82,.6,tint(skin,.97),-.37,bow=1.2)
            if husk or cin:
                for i in range((3 if s>0 else 2) if husk else (2 if s>0 else 0)):
                    y=shoulder-6+3*i
                    with b.at((u+1,y,0),(0,0,12)):
                        Y([(-3,7.13,8),(-1.9,7.34,8.52),(2,6.6,7.7),(5,4.6,5),(6.3,2.4,3)],plate,15,3 if i==1 else 0,sq=.81,w=1,rough=.03 if husk else .17)
                        band((0,-2.65,0),7.46,8.62,.74,brass if husk else coal,10)
                if husk:sculpt([(hy+2,3.26,3.38,ax,4),(el-8,5.56,5.65,ax,-1),(el-4,4.8,5.14,ax,-2.5)],plate,13,2)
            else:
                if reed:seed((u,shoulder,0),(r*1.31,r*1.4,r*1.4),skin,9,3)
                if reed:
                    tube([(ax,hy,6,1.16),(ax,el,0,1.67),(u,shoulder,4,1.51),(u+4,shoulder+6,1,.3)],ivory,7)
            for y,rd,d in [(hy+3,3.64,3.5),(hy+5,4.1,3),(el,r*1.1,-2.6),(el+4,r*1.05,-2)]:
                if (reed and y!=el+4) or (husk and y==hy+3):band((ax,y,d),rd*1.11,rd*1.21,1.63,brass if husk else dark,11)
            if cin:
                for i in range(9 if s>0 else 3):
                    x0=u+R(-4,4)
                    fang((x0,shoulder-3,0),(x0+2,shoulder+3,-3),(x0+R(3,8),shoulder+R(7,20)*(1 if s>0 else .37),-13),2.7,coal,6,1)
        p=(s*ax,hy,4)
        hand(p,s,plate if husk else skin,not imp and (s<0 or reed),1.46 if imp else 1,imp)
        with b.at(p):
            if s<0 and husk:
                with b.at(r=(-9,0,0)):pole()
            if s<0 and cin:sword()
            if s>0 and reed:
                with b.at(r=(44,8,0)):bow()
    if reed:
        part('arrow',(-ax,hy,4))
        with b.at((-ax,hy,4)):
            link((0,0,-23),(0,0,19),.39,(rope,W),7,5)
            Z([(17,.78,.82,0),(18,2,.71,0),(23,.09,.09,0)],steel,5,3)
            for i in range(3):
                with b.at(r=(0,0,i*120)):Z([(-23,.21,.89,1),(-19,.22,1.15,1),(-13,.1,.18,.32)],(bone,F),4)


def sack():
    with b.at((0,61,-13),(-12,-8,-14)):
        Y([(-22,8,7),(-18,14,9),(-6,18,11),(5,17,11),(12,13,8),(14,14,9)],('635140',F),14,4,rough=.09)
        for i in range(20):
            x=R(-12,12)
            tube([(x*.5,-20,-5,.5),(x,-6,-10,.83),(x,10,-8,.36)],(umber,F),5)
        band((0,13,0),14,9.8,2,dark,14)
        for x,y,z in [(-12,11,0),(6,14,-4),(0,13,3),(13,4,1)]:
            with b.at((x,y,z),(R(-13,15),0,-x*2)):
                band(O,4.8,4.8,10,bronze,8,1)
                band((0,4,0),4.26,4.26,8,'df913a',8,3,e=.46)
                for i in range(5):
                    a=i*tau/5;band((4.3*cos(a),4,4.3*sin(a)),.59,.6,9,iron,5)
                Y([(7,5.6,5.6),(9,5,5),(11,1.8,1.8)],green,8,1)
                hoop((0,12,0),2,2.4,.49,brass,8,4)
    for s in S:
        tube([(s*13,42,-7,1.9),(s*14,54,9,2.37),(s*12,62,12,2.2),(s*13,70,1,2.52),(s*11,68,-18,2.15)],dark,7)
def head_light():
    if who=='husk':
        Y([(-3,5,6),(1,6.5,7),(6,6.75,8),(11,6,7),(13,3,4)],ink,12,4)
        Y([(5,8,9.4,0,-1),(7,8.2,10),(11,6.6,8.4,0,-1),(13,3.6,6,0,-1),(14,1,3,0,-1)],iron,18,4,sq=.82,w=1)
        Y([(-3,4,4,0,2),(-1,6.24,6.6,0,2),(3.44,7.42,8.5,0,2)],steel,16,3,sq=.73,w=1)
        band((0,5.91,0),8.45,10.3,.89,brass,20)
        fang((0,8,9),(0,4,10.8),(0,-1,9),1.25,brass)
        for a in S:
            seed((a*7.7,6,-.77),(1.4,2,2),brass)
            for i in range(3):link((a*(2+1.3*i),.1,8.35-i*.56),(a*(2.3+1.44*i),2.57,10.38-i*.5),.34,ink,4)
        tube([(0,9,7,1.3),(0,14,2,1.61),(0,15,-4,1.3),(0,10,-10,.5)],brass,7)
        for i in range(66):
            x=R(-2,2);y=R(12,15);l=R(9,24)
            strip([(x*.5,y,0),(x,y+R(1,6),-6),(x-1,y+3-l*.16,-l*.76),(x-4,y+4-l*.57,-l)],R(.4,2.36),(pick([brick,wine,oxide]),F),f=2 if i%10==0 else 0)
    if who=='cinder':
        Y([(-3,3.6,4),(0,5,6,0,2),(5,6.44,7.5),(10,5.83,7),(13,4,5,0,-1)],ink,10,4,sq=.78)
        for a in S:
            for i in range(5):
                x=1.8+i*.93
                tube([(a*x,-1+i,7-i*.7,1.44),(a*(x+.2),6,8-i,1.89),(a*x,11,2,2.27),(a*(x+.54),14,-5,2),(a*(x+2),R(13,20),-R(8,19),.19)],tint((smoke,W),R(.55,1.04)),6,2 if i in (0,4) else 0,s=.92)
        tube([(0,-2,6,.32),(.5,1,8.41,.68),(0,6,9,.8),(-.6,11,4,.8),(0,14,-4,.23)],flame,6,3,e=.88)
    if who=='reed':
        tube([(0,-4,-1,3.1),(0,3,3,3.74),(0,10,0,4),(0,13,2,3.5)],(rope,W),9,4)
        Z([(-7,2.3,2.7,13),(-1,5,5,13),(6,4.2,4.3,12),(11,2.55,2.3,11),(26,.14,.21,7)],ivory,10,4,sq=.79)
        Z([(3,3,2,9),(9,2.5,1.1,8.43),(23,.12,.18,6.5)],bone,7,2)
        for a in S:
            seed((a*4.24,13,4),(1,2.37,2.79),ink,8)
            fang((a*4.48,13,8),(a*5,16,1),(a*7,17,-6),1.24,bone)
        for i in range(64):
            x=R(-4,4)
            strip([(x*.7,13,0),(x,16,-4),(x*1.32,17,-11),(x*1.67,R(15,23),-R(14,26))],R(.55,2.5),pick([bone,moss,reedgold,ivory]),f=2 if i%11==0 else 0)
    if who=='imp':
        face=sculpt([(-7,7,6,0,4),(-1,9,10,0,2),(2,10,10,0,2),(6,11,10),(10,13,11),(17,10,9)],('745447',L),16,4)
        seam(face,pi/2,-2,.67,.18,.77,dark,.04,7,9,-.83)
        seam(face,pi/2,-3.4,.57,-.22,.72,hide,-.05,7,9,-.63)
        for a in S:
            seed((a*5,4,10),(3.42,1.71,1.92),ink,9)
            seed((a*4.7,4+.31*a,11.68),(1.13,.82,.56),'ab8756',8)
            for i in range(3):seam(face,pi/2+a*.62,1-i*1.46,.43,-1*a,.68,hide,.05,bow=1.16)
            tube([(a*1,4.72,11,1.87),(a*5,6.24,11,2.43),(a*8,8.52,7,1.94),(a*11,8.11,4,.57)],hide,10)
            tube([(a*2,7,11,2.32),(a*7,6,10,2),(a*11,5,1,1.6),(a*17,5,2,3.4),(a*24,8,2,.2)],hide,7,2)
            fang((a*11,6,2),(a*16,4,3),(a*23,7,2),2.48,dark)
        tube([(0,10,6,4.5),(0,4,12,3.34),(0,-1,15,2.7),(0,-4,14,.7)],hide,9,2)
        with b.at((0,10,0),(-8,0,4)):
            Y([(-1,20,18),(1,20.6,18.5),(4,16,15),(13,8.3,8),(16,7,7)],green,24,5,s=1,w=1)
            band(O,21,19,1.66,brass,24)
            band((0,15,0),7.4,7.4,5,iron,10)
            band((0,18,0),8,8,1.45,brass,10)
            hoop((0,22,0),4.4,5,.97,bronze,11,5,2)
            studs((0,0,0),21,19,.92,copper,12)
            for i in range(12):
                a=i*tau/12
                link((20*cos(a),1,18*sin(a)),(7*cos(a),14,7*sin(a)),.68,bronze,5)


def chain(p,rx,rz,N=11,dy=0):
    for i in range(N):
        a=i*tau/N
        hoop(V(p)+[rx*sin(a),dy*i/N,rz*cos(a)],(rx+rz)*1.96/N,1.83,.73,pick([iron,steel,bronze]),7,3,angle=(68*(i%2),a*180/pi,0))
def wheel():
    # Open eye, iron tyre, broken radial dressing furrows. Axle on local Z.
    hoop(O,12,12,4.85,(coal,K),18,7,5)
    for i in range(14):
        a=i*360/14
        with b.at(r=(0,0,a)):
            block((0,12,0),(6.37,9.62,10.74),tint((smoke,K),R(.65,1.31)),(R(-4,4),0,0),rough=.07)
            for k in S:
                link((-1,8,4.88*k),(1.8,15.6,5.24*k),.39,ink,4)
            if i%3==0:link((2.4,9,5.33),(1,13,5.5),.32,lava,5,e=.51)
    for z in (-3,3):hoop((0,0,z),16.67,16.67,.77,iron,18,4)
    hoop((0,0,4.2),7.64,7.64,.74,lava,16,4,1,e=.4)
def mass(x,y,z,ca,sa):
    front=np.maximum(sa,0);back=np.maximum(-sa,0)
    t=y-(4 if who=='brute' else 0)
    # Paunch rides over belt, breast sags outside sternum, scapula slides into lat.
    low=bulge(t-50,6.6)
    chest=bulge(abs(x)-12,9.8)*bulge(t-65-.14*abs(x),6.6)
    fold=bulge(t-58-.009*x*x,1.35)
    z=z+front*(6.2*low+4.9*chest-1.45*fold-1.1*bulge(x,3)*bulge(t-68,9))
    z=z-back*(3.3*bulge(abs(x)-13,9)*bulge(t-68-.23*abs(x),11)-1.32*bulge(x,4))
    return x+ca*(2.3*low+1.6*bulge(t-57+sa*2,2.5)),y-front*(3*low+1.6*chest),z
def muscle(x,y,z,ca,sa):
    t=y-(4 if who=='brute' else 0)
    long=bulge(t-60+7*ca,8)
    ext=bulge(t-44-5*ca,7)
    return x+ca*(1.82*ext+1.43*long),y,z+sa*(1.87*long+1.28*ext-.82*bulge(t-51,1.8)*np.maximum(sa,0))
def flows(at,y0,y1,r,c):
    for i in range(19 if r>13 else 8):
        a=R(-pi,pi);y=R(y0,y1)
        for j in range(2 if i%3==0 else 1):
            seam(at,a,y+j*r*.16,R(.58,1.23),r*.27,r*R(.14,.23),tint(c,R(.6,1.21)),.41,5,6,r*.21)
        if i%4==0:seam(at,a,y-1,.74,r*.23,.63,lava,1.43,4,7,r*.2,.42)
        shard(at,a-.61,y+.2,R(.13,.46),r*R(.17,.45),r*R(.17,.36),tint(c,R(.72,1.48)),.35,1 if i%4==0 else 0)
def giant():
    gaol=who=='brute';hot=who=='magma';quarry=who=='mason'
    base=('795e54',L) if gaol else ('504044',K) if hot else ('846454',L)
    crust=(smoke,K) if hot else (stone,K)
    crack=('652521',K) if hot else dark
    hip=40 if gaol else 36;ch=76 if gaol else 72
    sx=30 if gaol else 34;hx=sx+6;hy=31 if gaol else 26
    part('body',(0,hip,0))
    dy=ch-72
    trunk=sculpt([(y+dy,x,z,0,v) for y,x,z,v in [(28,11,10,0),(34,18,13,0),(41,19,14,0),(46,20,16,.6),(50,21,17,1),(55,21,16,0),(60,23,17,0),(65,28,18,0),(70,31,19,0),(74,32,18,0),(78,28,16,1),(82,21,14,2),(86,12,10,4)]],base,18,shape=mass)
    tube(spline([(0,ch-1,0,15),(0,ch+6,9,13),(0,ch+10,17,9.5)]),base,13,4)
    for s in S:
        tube(spline([(s*5,ch+2,0,13),(s*19,ch+2,0,11.5),(s*sx,ch-1,0,8.6)]),base,11,4)
        if not hot:
            for i in range(2):
                seam(trunk,pi/2+s*.59,dy+57.3-i*2.45,.53,s*2,.81-i*.17,tint(base,1.06),-.39,bow=.88)
            seam(trunk,pi/2+s*.62,dy+75,.42,-s*2,1.64,base,-.58,bow=.94)
            seam(trunk,-pi/2+s*.64,dy+69,.29,s*8,2.3,base,-1.28)
    if not hot:
        skirt((0,hip+6,0),19,14,26,[(dark,F),(umber,F),(hide,F),(wine,F)] if gaol else [(moss,F),(rope,F),(umber,F)],61,5,-2,1.31,.32)
        band((0,hip+5,0),20.1,15.6,7,dark,14,2)
        for y in [hip+2,hip+8]:band((0,y,0),20.6,15.9,1.02,bronze,14)
        block((-1,hip+5,16),(8,6,2),brass,(0,0,-4))
        studs((0,hip+5,0),20,15.68,.83,brass,12)
    if quarry:
        # Saw kerfs across one shoulder and a squared, water-darkened carrying beam.
        for i in range(6):
            y=47+i*6.85
            for j in range(5 if i>1 else 3):
                a=1.29-j*.56-.07*i
                shard(trunk,a+R(-.06,.06),y+R(-1,1),R(.19,.36),R(2.4,5.8),R(2.6,4.6),tint(crust,R(.73,1.23)),.53,2 if i%3==1 and j%2==0 else 0)
                if j==0:
                    for k in range(1):
                        shard(trunk,a+.31+R(-.06,.23),y+R(-2,2),R(.04,.13),R(1,3.1),R(.9,2.51),tint(crust,R(.56,1)),.31)
        with b.at((0,85,-6),(0,0,4)):
            block(O,(88,11,15),('705038',W),f=5,rough=.04)
            block((2,5,0),(81,2.3,13),('977351',W),rough=.03)
            for s in S:
                for i in [0,1,2]:
                    block((s*(32+3*i),0,0),(1.52,13.6,16.8),iron if i!=1 else bronze,rough=.02)
                tube([(s*21,0,1,2.6),(s*24,-10,24,2.8),(s*19,-24,27,2.4),(s*12,-34,27,2.33),(s*8,-40,19,2.15)],dark,7,1)
                for y in [-3,0,3]:
                    link((s*27,y,7.46),(s*42,y+.55,7.24),.31,umber,4)
        for i in range(16):
            x=R(5,25)
            strip([(x,82,-11),(x-2,78,-19),(x-3,R(55,73),-22)],R(.6,3.2),pick([moss,'474731',rope]))
    if gaol:
        for s in S:
            for y in [61,66,71,76]:
                seed(trunk(pi/2-s*.78,y,3.18),(1,1,1),brass,5)
            tube([(*trunk(pi/2-s*.78,y,1.3),2.43,1.9) for y in range(44,83,5)]+[(s*18,88,6,2.75,2.5),(s*18,87,-9,2.75,2.5)]+[(*trunk(-pi/2+s*.78,y,1.23),2.41,1.9) for y in range(82,43,-6)],dark,8,2,sq=.65)
            for i in range(3):
                a=-pi/2+s*R(.26,.68);y=R(57,78)
                seam(trunk,a,y,.41,5*s,.61,('ac8066',L),.03,bow=R(-2,1))
                seam(trunk,a,y-.63,.4,5*s,.3,('60392c',L),.09)
        with b.at((16,40,15),(0,21,0)):
            hoop(O,7,8,1.12,brass,16,6,2)
            for i in [-1,0,1]:
                with b.at((5*i,-6,0),(0,i*22,i*19)):
                    hoop(O,2.4,2.95,.84,steel,9,5)
                    link((0,-2,0),(0,-15+i*3,0),1.01,steel,7,1)
                    for y in [-11,-14]:block((1.4,y+3*i,0),(4,1.89,1.75),steel,rough=.02)
        band((0,81,7),16.4,15,5.5,iron,12,3)
        studs((0,81,7),16.35,15,1.13,brass,10)
    if hot:
        flows(trunk,37,81,18,crust)
        for s in S:
            for i in range(6):
                a=R(4,24);z=R(-16,-6);y=R(71,84)+(6 if s==1 else -4)
                with b.at((s*a,y,z),(-26,-7,-s*18)):
                    Y([(-9,6,6),(1,8,7),(R(9,15),5,5),(R(15,20),3,2)],tint(crust,R(.54,1.43)),7,3 if i%3==0 else 0,rough=.19,s=.42,w=1)
        tube([(*trunk(pi/2+.09*sin(i*1.52)+.036*cos(i*3.7),40+i*3,3.66),.53+.18*sin(i*2.72)) for i in range(13)],lava,6,3,e=.32)
    part('head',(0,ch+6,16))
    with b.at((0,ch+8,18),(11,6,3)):
        face=sculpt([(-6,6,6,0,3),(-2,8,8,0,3),(6,10,9),(12,9,9),(15,6,6),(16,1.91,1.86)],crust if hot else base,16,5,sq=.83)
        if gaol:
            Y([(-6,6,4,0,9),(-4,7,5,0,9),(4,9,6,0,9),(6,9,5,0,9)],iron,16,3,sq=.72,w=1)
            band((0,7,5),10.23,9,3,ink,12)
            Y([(8,11,10,0,4),(13,10,9,0,4),(16,7,7,0,2)],steel,16,3,sq=.74)
            for i in range(-2,3):link((i*2.19,-3.41,13.5-.28*abs(i)),(i*2.19,4,15-.28*abs(i)),.73,ink,6)
            for s in S:
                for y in (-2,4,10):link((s*7,y,7),(s*7,y,12.3),.88,brass,7)
            link((0,3,15),(0,12,14),1.17,bronze,6)
        else:
            for s in S:
                cheek=crust if hot or s==1 else base
                tube([(s*.4,7.71,9,1.96),(s*3.5,8.12+s*.49,9,2.72),(s*7,8.71,7,2.46),(s*9,10,3,.37)],cheek,9,2)
                seed((s*4.15,5.86+s*.31,8.71),(3.13,1.42,1.73),ink)
                seed((s*3.62,5.56+s*.31,10.22),(.69,.44,.41),'907658')
                tube([(s*8,6,4,1.77),(s*6,3.64,7.22,2.6),(s*4,-.1,9,1.74),(s*5,-3,8,.51)],cheek,9)
                if s==1:
                    for i in range(4):shard(face,R(0,1.2),R(1,13),.29,2.5,2.4,crust)
            sculpt([(1,2,2,0,10),(2,3.32,2.8,0,10.7),(4,1.94,2.7,-.3,10),(9,1.41,1.66,0,8)],crust if hot else base,10,1)
            seed((0,-3,8),(6.5,3.51,3.93),crust if hot else umber,10,2)
            tube([(-5,-1,10,.4),(0,-.21,11.74,.63),(5,-1.31,10,.31)],ink,6)
            if hot:
                tube([(-7,6,9,.29),(-4,6,10.19,.48),(-1,5,11,.65),(1,7,11,.46),(5,6.5,10,.41),(8,6,8,.25)],lava,6,3,e=.49)
                for i in range(5):
                    block((i*3-6,14,-2),(5,R(7,15),9),tint(crust,R(.77,1.2)),(-22,0,i*-9))
            else:
                skirt((0,-1,6),7,5,10,[umber,dark,rope,'594437'],61,2.22,1,1,-.27)
    for s in S:
        side='l' if s>0 else 'r'
        part('leg_'+side,(11*s,hip,0))
        rock=hot or (quarry and s>0)
        c=crust if rock else base
        with b.at(k=(s,1,1)):
            leg=sculpt([(4,6,7,16,-2),(9,6.8,7.5,16,-3),(14,8,8.47,16,-2),(18,7.72,8.4,15,1),(21,8.4,9.2,15,1.53),(hip-9,9.87,10.54,13,1),(hip-1,10.5,11,11,0),(hip+6,7,7,11,0)],c,14)
            sculpt([(0,8,11,16,2),(2,9.7,12,16,2),(5,9,11,16,2),(8,7.8,9,16,0),(11,6.6,7,16,-2)],c,12,4,sq=.82)
            for i in range(5):
                x=9+3.51*i;z=14-i*.68;w=2.54-i*.23
                seed((x,3,z),(w,2.97-i*.24,5.74-i*.45),tint(c,R(.84,1.12)),7)
                seed((x,4.41-i*.2,z+4-i*.33),(w*.69,.72,1.83),tint(c,1.53),6)
            if hot:flows(leg,8,32,8,c)
            elif rock:
                for i in range(19):
                    shard(leg,R(-1.5,2.26),R(8,33),R(.18,.67),R(1,6),R(1,4),tint(c,R(.73,1.28)),.49)
            else:
                seam(leg,.97,16,-.24,9,1.55,base,-.81)
                seam(leg,2.11,15,.16,8,1.31,base,-.65)
                band((16,10,-2),7.85,8.42,2.8,iron if gaol else dark,13)
                if gaol:
                    seed((15,20,9),(7,7,3),iron,12,2,sq=.79)
                    band((15,20,1),8.93,9.6,3.2,dark,12)
        part('arm_'+side,(sx*s,ch,0))
        with b.at(k=(s,1,1)):
            arm=sculpt([(hy,6,7,hx,4),(hy+6,7.44,8.37,hx,2),(ch-30,8.74,9.72,hx,-2),(ch-25,8.43,9,hx,-4),(ch-21,7.95,8.54,hx,-5),(ch-16,9.7,10,hx-1,-4),(ch-10,10.4,11,hx-3,-2),(ch-4,12,13,sx+1,0),(ch+2,11.6,12,sx,1),(ch+7,8,9,sx-1,1),(ch+9,4,4,sx-2,1)],c,12,shape=muscle)
            if hot:
                flows(arm,hy+4,ch+4,11,c)
                for i in range(5):
                    seam(arm,.94+i*.13+.29*sin(i*1.6),hy+12+i*6,1.29+.26*cos(i),4.8+2*sin(i),2.1+.45*cos(i*2),tint(c,.83+i*.08),.49,6,8,3.8)
            elif rock:
                for i in range(23):
                    shard(arm,R(-1.86,2.46),R(hy+5,ch+5),R(.14,.67),R(1.55,8),R(1.25,5.61),tint(c,R(.66,1.28)),.46,1 if i%7==0 else 0)
            else:
                for a in [-1.76,.52,1.86]:
                    seam(arm,a,hy+11,.33,10,1.1,tint(base,1.09),-.64)
                for i in range(3):
                    seam(arm,1.33,ch-23+2*i,.74,-1,.86,base,-.49,bow=.92)
                seam(arm,-.73,ch-11,.49,11,2.51,base,-1.3)
                if gaol:
                    band((hx,hy+6,2),8.13,9.22,4.5,iron,14)
                    for i in range(3 if s>0 else 1):
                        with b.at((sx+2,ch-4+i*4,0),(0,-8,19)):
                            Y([(-3,14,15),(-2,14.5,15.6),(2,13.2,14.3),(6,9,10),(8,3,5)],steel if i==1 else iron,16,2 if i==0 else 0,w=1)
        if hot and s<0:
            with b.at((s*hx,hy-3,3),(0,-24,0)):wheel()
        else:
            hand((s*hx,hy,5),s,c,True,3.36)
            if quarry:
                chain((s*hx,hy-3,5),8.5,11,9,3)
                chain((s*hx,hy+4,5),8.3,10.6,9,-2)
            if gaol and s<0:
                with b.at((s*hx,hy,5),(-18,0,0),1.38):pole(True)


def hideform(x,z,y,ca,sa):
    along=z+4*sa-6*sa*sa
    flank=bulge(z-13,22)*ca**2
    rib=flank*(1.62*np.cos(along*1.04)+.54*np.cos(along*2.08))
    if who=='gnasher':
        rib=flank*(2.21*np.cos(along*.62)+.67*np.cos(along*1.24))
        y=y-5*flank*(1-sa)
    return x+ca*rib,z,y+sa*rib
def beast():
    maw=who=='gnasher'
    hide0=('473332',L) if maw else ('433e3c',L)
    rind=('37323a',K) if maw else ('525864',K)
    edge='665652' if maw else '83898b'
    spine=65 if maw else 72
    part('body',(0,spine,0))
    with b.at(k=(1.26 if maw else 1,1,1)):
        coat=sculpt([(-65,7,9,0,68),(-57,13,15,0,69),(-48,15,17,0,71),(-39,13,14,0,74),(-26,9.1,10.4,0,78),(-17,9.73,11.6,0,77),(-10,11.5,15,0,73),(-4,13.5,19,0,69),(3,16.5,23,0,66),(10,18,26,0,65),(17,19,27,0,65),(24,19,27,0,66),(31,19,27,0,67),(39,18,26,0,67),(47,16,21,0,70),(55,14,17,0,71),(63,12,14,0,70),(69,10,12,0,69)],hide0,18,shape=hideform,steps=3,axis='z')
        for a in S:
            for i in range(3 if maw else 6):
                z=29-i*(11 if maw else 6.17)
                path=[]
                for t in np.linspace(1.24,-1.21,10):
                    v=sin(t)
                    q=coat(t if a==1 else pi-t,z-4*v+6*v*v,-.68)
                    path.append((*q,(.2+1.7*cos(t))*(1 if maw else .84)))
                tube(path,tint(rind if i%3 else (edge,K),R(.77,1.18)),6,1 if i==1 else 0)
            if maw:
                for i in range(4):
                    path=[]
                    for t in np.linspace(-1,1,9):
                        z=10+24*t
                        ang=-.43-i*.15-.4*(1-t*t)
                        q=coat(ang if a==1 else pi-ang,z,.08)
                        path.append((*q,.33+2*(1-t*t)))
                    tube(path,tint(hide0,R(.86,1.18)),5)
        for i in range(9 if maw else 12):
            z=47-(11.5 if maw else 8.8)*i;y=coat(pi/2,z)[1]-2
            with b.at((0,y,z),(-27,0,R(-9,9))):
                if maw:
                    block(O,(24-i*.5,12,13),tint(rind,R(.82,1.42)),(12,0,0),2 if i%3==0 else 0)
                    fang((0,-1,0),(0,7,-3),(0,R(14,28),-12),5,edge,6,1)
                else:
                    fang((0,-5,0),(0,1,-2),(0,5,-7),4.42,rind,6)
        for i in range(144 if not maw else 61):
            z=R(-55,56);x=R(-1,1);l=R(12,32);y=coat(pi/2,z)[1]-abs(x)*6
            x*=12 if z<4 else 17
            strip([(x*.64,y-9,z),(x,y+2,z-6),(x*1.25,y+R(1,6),z-l*.65),(x*1.35,y+R(-6,13),z-l)],R(.32,2.34),pick([rind,edge,coal,smoke]),(1,.3,.05),.55,int(i%16==0))
        if not maw:
            with b.at((0,70,57),(0,0,13)):
                hoop(O,16,19,3.69,dark,17,7,3)
                for z in [-3,3]:hoop((0,0,z),16.5,19.5,1.44,bronze,16,5)
                for i in range(12):
                    a=i*tau/12
                    seed((18*cos(a),21*sin(a),0),(1.72,1.81,1.55),brass,5)
                hoop((0,-25,2),4.57,6.73,1.5,steel,11,5,1)
                tube([(-12,-14,1,2.77),(-16,-21,4,2.55),(-13,-35,6,1.74),(-16,-39,4,.61)],dark,6,1)
        else:
            for a in S:
                for i in range(6):
                    z=41-10*i
                    fang((a*12,76,z),(a*21,81,z-4),(a*28,86,z-17),6.42,tint(rind,R(.7,1.2)),7,1)
    part('head',(0,69,63))
    if maw:jaw()
    else:snout()
    for a in S:
        for fore in (True,False):
            x=(16 if fore else 13)*(1.41 if maw else 1)
            z=35 if fore else -43
            part('leg_'+('f' if fore else 'b')+('l' if a>0 else 'r'),(a*x,68,z))
            with b.at((a*x,0,z),(0,a*6,0),(a*(1.19 if maw else 1),1,1)):
                if fore:
                    path=[(4,5,6,3,4),(12,4,4,3,1),(19,3.93,4.52,3,0),(33,5.38,6.11,2,-2),(43,6,7,2,-6),(52,7,10,1,-4),(63,9,12,0,1),(75,10,14,0,1),(84,6,8,-2,0)]
                else:
                    path=[(5,4.31,5,6,-12),(13,3.54,4,6,-15),(25,4.6,6,5,-20),(32,5.36,7,4,-13),(44,7.1,9,3,4),(51,8.16,12,2,4),(63,10,17,0,0),(73,10,14,-1,0),(80,6,10,-3,0)]
                limb=sculpt(path,hide0,12,steps=2)
                y0=3 if fore else 6;z0=4 if fore else -12
                for j in [-1,1]:
                    seam(limb,j*.61,54,j*.49,24,3.08,hide0,-1.91,6,7)
                    seam(limb,j*.79,23,-j*.31,14,1.24,tint(hide0,1.24),-.58,5,6)
                if maw:
                    for i in range(3):
                        z1=5-i*6
                        fang((5,77,z1),(10,67,z1-3),(9,49,z1-8),5.23,tint(rind,R(.87,1.29)),6,1)
                else:
                    seam(limb,.05,68,.45,15,2.89,rind,-.76,8,9)
                if fore:
                    tube([(5,15,2,2),(5,33,2,3),(7,45,-6,4),(7,49,-14,.18)],rind,7)
                else:
                    tube([(6,14,-14,2.74),(6,26,-21,4.33),(7,31,-26,.22)],rind,7)
                sculpt([(0,6.35,9,y0,z0+4),(4,7.27,10,y0,z0+4),(9,5.59,6.2,y0,z0),(13,3.6,4,y0,z0-2)],hide0,12,3)
                for i in [-1.5,-.5,.5,1.5]:
                    px=y0+i*3.53
                    seed((px,3.66,z0+10-abs(i)),(2.12,3.55-abs(i)*.36,5.84),hide0,7,sq=.89)
                    fang((px,4,z0+12),(px,3.21,z0+15),(px+.54,.19,z0+18-abs(i)),1.28,rope if maw else coal)
    part('tail',(0,69,-57))
    tube(spline([(0,70,-51,8),(0,69,-66,7),(3,59,-77,5),(6,41,-84,3.8),(13,36,-94,3.21),(21,33,-107,2.5),(30,41,-120,.31)]),hide0,10,4)
    for i in range(8):
        t=i/8;z=-63-45*t
        x=np.interp(-z,[63,77,84,94,107],[0,3,6,13,21]);y=np.interp(-z,[63,77,84,94,107],[69,59,41,36,33])
        fang((x,y,z),(x+2,y+4,z-4),(x+5,y+R(1,7),z-14),(6-3*t)*(1 if maw else .62),rind,6,1)
    for i in range(9 if maw else 24):
        t=R(0,1);x=22*t*t;y=70-37*t;z=-63-45*t
        x=np.interp(-z,[63,77,84,94,107],[0,3,6,13,21]);y=np.interp(-z,[63,77,84,94,107],[69,59,41,36,33])
        strip([(x,y,z),(x+R(-5,5),y-3,z-4),(x+R(0,10),y-R(3,14),z-16)],R(1,4),pick([rind,edge,coal]))
def snout():
    sculpt([(52,9,11,0,70),(65,14,16,0,69),(76,15,15,0,69),(86,12,13,0,67),(93,8,7,0,64),(107,6.6,5.6,0,61),(114,5,4,0,60)],('514942',L),16,axis='z')
    sculpt([(76,9,8,0,56),(87,9,5.7,0,54),(102,6,3.48,0,51),(111,4,2.54,0,51)],rind0:=(coal,K),12,3,axis='z')
    Z([(86,8.35,2.6,57),(104,6.5,2.6,54),(110,5,2,54)],ink,12)
    seed((0,61,113),(6.96,4.8,4),ink,11,2,sq=.72)
    for a in S:
        seed((a*4,62,116),(1.39,1.13,.8),coal,6)
        with b.at((a*10.77,70,86),(8,a*44,a*-12)):
            seed(O,(5.8,3.24,2.1),ink,8)
            seed((0,.22,1.83),(1.51,.87,.91),'9c7753',7)
            fang((-a*4,1,1),(a*2,2.52,2),(a*9,5,-1),2.1,coal,7)
        tube([(a*8,74,72,6,7),(a*12,81,67,6.3,5),(a*16,88,59,4.9,3),(a*19,94 if a>0 else 87,52,.24)],rind0,7,3)
        for i in range(6):
            fang((a*11,71-i*2.4,81),(a*14,70-i*2.4,74),(a*R(16,20),64-i*3,62-R(0,13)),2.44,pick([iron,smoke,coal]),6)
        for i in range(8):
            x=R(9,13)
            strip([(a*x,72,82),(a*(x+2),70,78),(a*(x+3),68,73),(a*R(14,18),R(62,69),62)],R(1,2.83),pick([coal,smoke,'554b44']),(0,1,0))
        tube([(a*7,56,82,2.13),(a*7.36,56.2,92,1.53),(a*6.1,55.3,102,.94),(a*4,55,111,.86),(0,54.2,114,.72)],('59433d',L),8)
        for i in ([2,5] if a>0 else [1,4,5]):
            z=89+3.43*i;x=a*(7.6-.43*i);y=58-.55*i
            link((x,y,z),(x*.93,y-R(3,5),z-.68),1.14,'958265',6,t=.1)
def jaw():
    # The visible mouth is a dark interval between overlapping lips.
    sculpt([(49,16,17,0,66),(62,24,22,0,67),(74,28,24,0,66),(87,29,21,0,68),(99,26,17,0,70),(112,23,15,0,69),(122,17,12,0,67),(125,10,8,0,66),(126,3,2,0,66)],('51403c',L),18,5,axis='z',sq=.74)
    sculpt([(59,19,14,0,52),(73,26,15,0,48),(94,26,11,0,41),(113,22,9,0,40),(122,17,8,0,41),(125,11,6,0,42),(126,3.6,2.6,0,42)],('413336',L),16,4,axis='z',sq=.71)
    Z([(69,23,21,58),(83,26,15,56),(107,21,6,51),(117,15,4,51)],ink,14,2)
    seed((0,51,116),(3.82,2.51,3),'739953',10,3,e=.68)
    for a in S:
        for i in range(4):
            z=69+10*i
            y=83-max(i-2,0)*1.82
            with b.at((a*(18-i*.4),y,z),(11,12*a,-25*a)):
                Y([(-8,8,9),(-2,10,10),(3,8,9),(6,4,4)],tint((smoke,K),R(.57,1.1)),8,1 if i%2==0 else 0,rough=.14,s=.76)
            fang((a*17,y-3,z),(a*23,y+5,z-9),(a*26,y+R(9,21),z-17),4.46,coal,6,1)
        for i in range(4):
            fang((a*18,57+i*6,81),(a*28,58+i*6,73),(a*R(32,42),53+i*5,53),6.5,smoke,7,1)
        for i in range(3):
            tube([(a*25,52,84+i*5,1),(a*28,60,85+i*5,2.61),(a*28,67,82+i*5,2.47),(a*22,74,77+i*5,.47)],('513937',L),6)
        seed((a*28,71,89),(2,2.4,4.25),ink,8)
        seed((a*29.73,70.61,90),(.51,.69,1.08),'846b51',7)
        tube([(a*23,72,102,1.2),(a*28,74,93,3.56),(a*29,77,85,4.3),(a*22,80,76,2)],('544341',L),9)
        tube(spline([(a*19,51,68,2),(a*25,49,82,3.71),(a*24,46,95,3.11),(a*22,44,107,3.68),(a*20,45,117,3.1),(a*12,46,122,2.31),(0,45,124,1.81)]),('60423b',L),9,2)
        tube(spline([(a*18,61,70,1),(a*25,56,81,5.24),(a*25.4,55,92,5.7),(a*23,54,101,3.65),(a*21,55,110,4.38),(a*18,56,119,3.1),(a*11,54+a*.8,123,3.1),(0,56,125,2.16)]),('54403c',L),10,2)
        for i in ([1,4,6] if a>0 else [2,5]):
            z=85+i*5;x=27-i*.72
            fang((a*x,56,z),(a*x,52,z-1),(a*(x-1),R(46,50),z-3),2.13,'9e8765',6)
        fang((a*19,39,114),(a*25,46,118),(a*22,60 if a>0 else 53,115),3.52,'ae9269',7,2)
        for i in range(2):
            x=a*(9+i*3.4)
            tube([(x,55,124-i*2,1.86),(x,63,124-i*2,2.36),(x,73,118-i*2,.44)],('493532',L),7)
        with b.at((a*13,61,122),(21,26*a,-19*a)):
            seed(O,(6,4,3.3),('372b2b',L),9)
            seed((0,-.34,2.65),(3.54,1.75,1.33),ink,7)
        tube([(a*3,58,126,2.76),(a*5,72,120,5.35),(a*11,79,109,7.5),(a*12,84,94,6.42),(a*10,87,81,1)],('43383b',K),9)
    Z([(80,9,7,85),(95,12,8,84),(109,11,8,81),(119,8,6,75),(128,6,5,68),(129,3,2,65)],('403b3e',K),11,2,s=.9,rough=.14)
    for x in [-10,-6,8]:
        fang((x,55,126),(x,51,126),(x+1,R(48,51),124),1.94,'a28b64',5)
def sail(x,length,phase,width):
    # Warped webbing. A corded edge with broken weft at the trailing end.
    g=[]
    for t in np.linspace(0,1,12):
        row=[]
        for u,d in [(-1,0),(-.55,1),(0,1),(.5,1),(1,0),(.5,-1),(0,-1),(-.55,-1)]:
            q=x+u*width*(1-.41*t*t)
            y=-21+.014*q*q-length*t*(1+.08*sin(phase+u*4)*t**3)
            z=-16+.008*q*q-21*t*t+4*sin(phase+6*t+u*.85)*t+1.83*u*u-d*.28
            row.append((q*(1+.36*t)+6*sin(4*t),y,z))
        g.append(row)
    submit(g,(pick(['867966','746857','ae9e81','655e52']),F),0,.985,f=2)
    tube([(*r[0],.43) for r in g],(rope,F),4)
def flier():
    lens=who=='glare'
    h=115
    part('eye',(0,h,0))
    with b.at((0,h,0)):
        if lens:
            Z([(-26,6,6,0),(-24,12,12,0),(-18,16,16,0),(-14,22,22,0),(0,24,24,0),(9,23,23,0),(12,19,19,0)],bronze,32,5,w=1)
            for z,r,c in [(-23,11,brass),(-17,18,green),(-13,22,brass),(-7,23,iron),(5,24,green),(9,23,brass),(12,21,bronze)]:
                hoop((0,0,z),r,r,1.53,c,28,6,1 if z==12 else 0)
            for i in range(12):
                with b.at(r=(0,0,i*30)):
                    tube([(0,10,-24,1),(0,22,-14,1.5),(0,24,4,1.55),(0,22,11,1)],pick([green,brass,bronze]),5)
                    seed((0,21,13),(1.12,1.24,1.24),gilt,5)
            Z([(10,19,19,0),(14,19,19,0),(19,13,13,0),(22,6,6,0)],'476467',36,4)
            for i in range(4):
                r=18-i*3.21
                hoop((0,0,15+i*2.15),r,r,1.64,['678884','8d9c8c','bba36b','d3a75f'][i],32,7,0,e=[0,0,.08,.22][i])
            Z([(20,6.66,6.66,0),(23,6.44,6.44,0),(25,4.3,4.3,0),(26,2,2,0)],'db9f52',26,3,e=.97)
        else:
            sculpt([(-24,7,7,0),(-16,24,19,0),(-2,31,24,0),(9,29,22,0),(19,23,18,0),(23,14,11,0)],('856e53',L),22,5,axis='z')
            Z([(17,16,16,0),(22,14.3,14.3,0),(25,11,11,0)],'49362a',18,4)
            Z([(23,12.5,12.5,0),(25,11.6,11.6,0),(27,5,5,0)],'996835',20,3,e=.21)
            for i in range(31):
                with b.at(r=(0,0,i*360/31)):
                    fang((0,12,25),(0,9,26),(.41,R(3,8),27),.55,pick([bronze,'d8964c','723827']),4)
            Z([(25,3.4,11,0),(27,2.85,10,0),(28,1,6,0)],ink,10,3)
            for a in S:
                with b.at(k=(1,a,1)):
                    tube([(-34,0,3,3),(-19,13,15,4.62),(1,12,19,5.5),(19,11,15,4),(34,0,3,2.8)],dark,9,3)
                    for i in range(-5,6):
                        x=i*5.7
                        k=1-abs(i)*.14
                        tube(spline([(x*.89,18*k+2,-9,4.6),(x,24*k,1,6.2),(x,21*k,14*k,5.3),(x*1.02,12*k,24*k,3.3),(x+1,9*k+R(-1,2),25*k,.21)]),tint((pick([bone,rope,'81664d']),W),R(.68,1.2)),7,2 if i%3==0 else 0,s=.966)
            for i in range(21):
                with b.at(r=(0,0,i*360/21)):
                    tube([(0,4,-23,1.38),(0,12,-19,1.65),(2,18,-13,1.23),(4,22,-8,.23)],pick([oxide,dark,hide]),5)
            for a in S:
                for i in range(-3,4):
                    x=i*5
                    fang((x,a*17,12),(x+1,a*12,20),(x+3,a*R(6,9),24),2.1,umber,5)
    part('ring',(0,h,0))
    with b.at((0,h,0)):
        if lens:
            hoop(O,36,36,3.9,green,48,9,5)
            for z in [-3,3]:hoop((0,0,z),36,36,1.26,brass,48,5)
            hoop(O,29,29,2.02,bronze,38,7,4,angle=(0,19,0))
            for i in range(4):
                with b.at(r=(0,0,90*i)):
                    Y([(20 if i%2 else 27,4,4),(33,5.4,6),(39,5.62,5),(43,3.45,3.45)],iron,9,3)
                    band((0,41,0),5,5,2,brass,9)
                    seed((0,36,6),(3.2,3.2,2),brass,7)
                    if i%2==0:fang((0,41,0),(0,46,0),(0,53,0),3.5,bronze,7,1)
            for i in range(20):
                if i%5==0:continue
                with b.at(r=(0,0,i*18)):
                    block((0,36,0),(2,9,9),pick([bronze,green,brass]),rough=.042)
        else:
            hoop(O,31,31,5.31,('4c302a',L),24,7,5)
            for i in range(17):
                with b.at(r=(0,0,i*360/17)):
                    l=R(39,52)
                    tube(spline([(-5,27,3,6),(0,34,0,7),(5,38,-6,5),(11,l,-15,3),(13,l+2,-28,.24)]),tint((pick([umber,hide,bone]),W),R(.59,1)),8,2 if i%2==0 else 1,s=.97,sq=.82)
                    fang((-5,28,4),(-1,31,9),(6,34,12),3.64,bone,6)
    part('veil',(0,h-22,-12))
    with b.at((0,h,0)):
        if lens:
            tube([(-21,-14,-9,2),(-13,-23,-14,2.6),(0,-25,-16,2.8),(16,-22,-13,2.3),(21,-14,-9,2)],bronze,8,4)
            for i in range(7):
                sail(-16+i*5.4,41+9*sin(1.73*i+1),i*.86,4.21)
            for i in range(112):
                x=R(-20,20);z=R(-16,-8);y=-22+abs(x)*.37
                l=R(32,56)*(1-.18*cos(x*.33))*(1-.006*x)
                u=R(-6,6)
                strip([(x*.91,y-2,-15+.006*x*x),(x*1.12,y-l*.28,z-5),(x*1.25+4,y-l*.57,z-7+u),(x*1.34,y-l*.82,z-12+u),(x*1.42-6+u,y-l,z-R(16,32))],R(2.1,8.6),tint((pick(['938573',bone,'76695c','b8a78c','514e49','6b7872']),F),R(.74,1.2)),(1,.16,R(-.73,.73)),.53,2 if i%5==0 else 0)
        else:
            seed((0,-12,-14),(19,15,11),('634036',L),11,4)
            for i in range(24):
                x=R(-17,17);l=R(36,68);k=R(-6,7)
                tube(spline([(x*.6,-12,-11,2.4),(x,-21,-16,1.93),(x*1.3+5,-31,-18+k,1.42),(x*1.48+k,-18-l*.62,-21+k,1),(x*1.78,-18-l*.81,-26,.83),(x*1.7-8,-18-l,-36,.09)]),pick([oxide,dark,umber,'793d2b']),5,2 if i%4==0 else 0)
            for i in range(68):
                x=R(-18,18);l=R(28,63)
                strip([(x*.66,-11,-13),(x,-23,-16),(x*1.4+4,-37,-22),(x*1.8+R(-9,6),-16-l,-R(19,41))],R(.45,2.31),pick([hide,dark,rope]),fold=.6)


def motion(name):
    from mathutils.bvhtree import BVHTree
    def tree(p):
        return BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(p.size//3).reshape(-1,3).tolist(),all_triangles=True)
    missing=set();below={};unwanted=set()
    for m in ('rest','guard','wind','blow','stagger','walk','sweep'):
        for u in (np.linspace(.15,1,7) if m in ('wind','walk','blow') else [1]):
            data=pose(name,m,u)
            pts={k:raw[name,k,'mesh'][0]@a.T+p for k,(p,a) in data.items()}
            trees={k:tree(p) for k,p in pts.items()}
            for k,p in pts.items():
                low=float(p[...,1].min())
                if low<-.008:below[k]=min(below.get(k,(0,'')),(round(low,3),m))
                if k in ['arrow','body','eye']:continue
                parent='body' if name not in air else 'eye'
                if not trees[k].overlap(trees[parent]):missing.add((k,m))
                if k.startswith('arm') and trees[k].overlap(trees['head']):unwanted.add((k,m))
    print('motion',name,'gaps',sorted(missing),'floor',below,'head contacts',sorted(unwanted),flush=True)


def patina(d):
    # Dried splash and bruises, pitch packed into undersides. Height varies along each piece.
    x,y,z=d['p'].transpose(2,0,1)
    v=d['c'][...,:3]
    uv=d['u2'][0,0]
    if uv[1]:return
    layer=int(uv[0])
    cloud=np.sin(x*.27+y*.17-z*.23)*np.cos(z*.39+x*.16)+.52*np.sin(x*.73+z*.32+y*.33)
    light=d['n'][...,1]
    if layer==kit.L[M]:
        if who in ['glare','imp']:rind='306559'
        else:rind='8f4629'
        oxide=np.clip((cloud-.42-light*.39)*.48,0,.57)
        v+=oxide[...,None]*(hexc(rind)-v)
        v*=np.clip(.98+.24*light+.13*cloud,.6,1.45)[...,None]
    if layer==kit.L[K]:
        v*=np.clip(.9+light*.17+cloud*.2,.53,1.42)[...,None]
        v+=np.maximum(0,cloud*.7+light-.66)[...,None]*hexc('554a40')
    if who=='reed' and layer in [kit.L[W],kit.L[F]]:
        v*=V([.66,.69,.62])
        v*=np.clip(.81+cloud*.26,.38,1.16)[...,None]
    if layer in (kit.L[L],kit.L[F],kit.L[W]):
        rustle=np.sin(x*.67+z*.51)*np.sin(y*.44-z*.19+x*.39)
        v*=np.clip(.88+.19*cloud+.16*rustle+.13*light,.48,1.33)[...,None]
        v+=np.clip(.16-.12*light-.14*cloud,0,.36)[...,None]*(hexc('412e2a')-v)
        v+=np.maximum(0,cloud*.52+light*.71-.31)[...,None]*hexc('524230')
    if layer==kit.L[M]:
        v*=V([.83,.79,.76])
    if who in ('magma','cinder') and layer!=kit.L[M]:
        v*=V([.88,.89,.91])
    if who in ('brute','mason','imp') and layer==kit.L[L]:
        # Old pressure bruises below the collar and the cuffs.
        centre={'mason':31,'brute':38,'imp':26}[who]
        bruise=bulge(y-centre+1.45*cloud,3.2)*np.clip((abs(x)-22)*.16,0,1)
        bruise+=bulge(y-78+cloud,4)*.5*np.clip((22-abs(x))*.23,0,1)
        v+=.44*bruise[...,None]*(hexc('502d2b')-v)
    if who not in air:
        stain=np.clip((14-y+cloud*4)*.045,0,.59)
        v+=stain[...,None]*(hexc('46342c')-v)
def finish():
    global b
    def use(tag):
        global b
        b=parts[tag][0]
    if who=='husk':
        use('body')
        # roots bursting through the missing left gorget
        for i in range(6):
            x=R(5,11)
            tube([(x,75,5,.77),(x+1,77,9,.67),(x+4,83,-1,.5),(x+7,89+R(-3,5),-6,.08)],pick([(rope,W),(dark,W),(umber,W)]),5)
        use('arm_l')
        fang((16,68,5),(18,73,9),(25,79,7),1.42,rust,6)
    if who=='mason':
        use('body')
        # Mason's wedges still set in the split face
        for i in range(3):
            link((10+i*2.6,72,11),(11+i*2.6,74,20.4-i),1.03,iron,6)
        tube([(7,76,20,.65),(13,71,21,.6),(12,66,21,.46),(19,60,19,.34)],dark,4)
        for i in range(3):
            strip([(-22,75-i*2,10),(-16,74-i*2,19.5),(-8,71-i*2,20)],.76,rope)
    if who=='reed':
        use('body')
        for i in range(10):
            x=R(-5,6)
            tube([(x,70,3,.37),(x,78,5,.52),(x+1,81,6,.42),(x+1,86,4,.08)],pick([moss,rope,(reedgold,W)]),4)
        for i in range(4):
            tube([(-7,63+i*3,-2,.62),(-2,61+i*3,-7,.68),(7,61+i*3,-4,.51)],dark,5)
        use('head')
        for a in S:
            with b.at((0,80,4),(7,-6,-4)):
                tube([(a*3.6,13,5,.42),(a*2.4,11,11,.47),(a*.37,7.55,23,.14)],dark,4)
    if who=='hound':
        use('head')
        for a in S:
            for i in range(6):
                strip([(a*13,66-i,76),(a*17,63-i,70),(a*R(15,21),R(46,59),R(55,70))],R(1,3),pick([smoke,coal,iron]),(0,1,0))
        use('body')
        hoop((8,40,59),3.44,5,1.26,bronze,9,5,angle=(0,63,0))
    if who=='glare':
        use('ring')
        with b.at((0,115,0)):
            # Toothed quadrant and a partly sheared counterweight
            for i in range(11):
                with b.at(r=(0,0,-38-i*6.4)):
                    block((0,40,0),(2.5,R(3,7),5),pick([bronze,green,iron]),rough=.09)
            block((-40,-7,0),(10,9,10),bronze,(0,0,12),1)
            for j in range(3):block((-42,-6-j*2,0),(8,.82,11),green,(0,0,12))
        use('veil')
        for i in range(3):
            x=11*i-12
            tube([(x,97,-13,.67),(x+4,81,-15,.64),(x+4,63,-21,.56),(x-2,55,-29,.37),(x-7,44,-38,.13)],(rope,F),6)
        for i in range(11):
            x=-17+i*3
            strip([(x,99,-9),(x,82,-13),(x+2,70,-15),(x+R(-6,5),R(24,60),-29)],R(.6,2.1),(dark,F))
    if who=='imp':
        use('body')
        with b.at((0,61,-13),(-12,-8,-14)):
            for i in range(11):
                link((-7+i*.38,-13+i*1.86,-8.7),(-1+i*.31,-11+i*1.86,-11.6),.47,rope,5)
            for a in S:
                tube([(a*7,13,7,1),(a*16,9,-3,1.15),(a*12,-6,-8,1.26),(a*5,-21,-7,1)],dark,7)
        use('head')
        with b.at((0,67,17),(7,-4,-3)):
            for i in range(5):
                fang((-7+i*3,1,9),(-6+i*3,-3,10),(-5+i*3,-R(6,11),9),1.32,dark,5)
            hoop((-17,3,2),2.8,4.5,.72,brass,11,5)
            hoop((-16,-4,2),2.1,3.3,.61,brass,9,5,angle=(0,44,0))
        for a in S:
            use('arm_l' if a>0 else 'arm_r')
            for i in range(2):
                x=a*(31+2*i)
                tube([(x,45,0,.58),(x+3*a,38,4,.83),(x+a,26,7,.42)],hide,5)
    if who=='brute':
        use('body')
        use('head')
        with b.at((0,84,18),(11,6,3)):
            for i in range(-2,3):
                tube([(i*3.3,10,12,.65),(i*3,14,10,.83),(i*2.4,16,3,.7),(i*2,15,-6,.43)],bronze,5)
            for a in S:
                hoop((a*9,4,4),3.85,5.3,.92,iron,10,5,angle=(0,85,0))
        use('arm_l')
        chain((36,36,3),10,11,10,2)
    if who=='cinder':
        use('body')
        for i in range(25):
            x=R(-9,7);y=R(68,77)
            strip([(x,y,-3),(x-5,y,-11),(x-14,y-5,-17),(x-R(18,33),y-R(13,35),-R(20,40))],R(1.25,4.7),(pick(['483030',soot,'352c31']),F),f=1 if i%4==0 else 0)
        for i in range(5):
            x=R(1,5)
            tube([(x,62+2*i,5.8,.42),(x+3,65+2*i,9.43,.53),(x+6,65+2*i,6,.14)],ink,5)
        use('head')
        with b.at((0,82,5),(7,-6,-4)):
            for a in S:
                for i in range(4):
                    y=3.3*i+1
                    tube([(a*1.4,y,7.4,.64),(a*3,y+.54,7.42,.7),(a*5,y-.1,5,.54),(a*6,y+1,2,.23)],(coal,W),6)
        for i in range(6):
            x=R(-5,3)
            fang((x,89,3),(x-2,95,-3),(x-5,R(92,100),-R(12,17)),2,soot)
    if who=='gazer':
        use('eye')
        with b.at((0,115,0)):
            for a in S:
                for i in range(9):
                    x=R(14,24);y=R(-7,7)
                    tube([(a*(x+4),y*1.12,9,.61),(a*x,y,17.3,.67),(a*(x-3),y*.94,20.24,.38),(a*12,y*.72,22,.09)],('683d2f',L),5)
            for i in range(16):
                with b.at(r=(0,0,i*22.5)):
                    tube([(0,1,-23,2.21),(2,9,-25,2.11),(0,15,-21,1.82),(-3,21,-13,1.44),(-5,26,-4,.66)],pick([dark,umber,oxide]),6)
            seed((0,0,-24),(6,6,4),dark,9)
            hoop((0,0,24.3),12,12,.75,'52342b',28,6)
            hoop((0,0,25.2),11.43,11.43,.43,'9f7242',32,5)
        use('veil')
        for i in range(11):
            x=R(-14,11)
            tube([(0,107,-23,1.4),(x,99,-23,1.66),(x*1.45,85,-22,1.44),(x*2,77,-25,.79),(x*2-6,61,-25,.18)],pick([dark,umber,hide]),5)




def horizon(unit):
    # Standalone horizon node. Keep the full reach of legs, weapons and tails.
    global b
    b=B()
    with b.at(k=unit):
        if who in air:
            with b.at((0,115,0)):
                hoop(O,36,36,6,green if who=='glare' else umber,10,3)
                Z([(-16,16,16,0),(1,30,28,0),(21,17,16,0)],bronze if who=='glare' else hide,6)
                Z([(17,11,11,0),(25,6,7,0)],'d49956',5,e=.62)
                Y([(-79,7,3,-5,-31),(-23,23,7,0,-13)],bone if who=='glare' else dark,4)
        elif who in beasts:
            big=who=='gnasher'
            Z([(-63,13,15,68),(-29,16,16,73),(29,25,27,67),(65,14,17,70)],soot,4)
            Z([(54,18 if not big else 29,19,67),(86,12 if not big else 29,16 if not big else 32,63),(120,6 if not big else 21,6 if not big else 24,57)],coal,4)
            for a in S:
                x=a*(21 if big else 16)
                for z in (35,-43):
                    Y([(0,6,9,x,z+(7 if z>0 else -11)),(71,12,16,x,z)],smoke,4)
            tube([(0,71,-46,8),(5,44,-80,5),(27,36,-120,1)],coal,3)
        else:
            big=who in heavy
            c=dict(husk=iron,reed=reedgold,mason=stone,brute=umber,imp=hide).get(who,soot)
            x,h,z=parts['arm_l'][1]
            u,y,_=parts['leg_l'][1]
            Y([(y-5,u*1.88,u*1.28),(h-7,1.04*x,.71*x),(h+8,.74*x,.54*x)],c,5)
            z0=parts['head'][1][2];r=10 if big else 16 if who=='imp' else 7
            Y([(h,r,r,0,z0),(87,r*1.2,r*1.4,0,z0),(99,r*.67,r,0,z0-1)],iron if who in ('brute','imp') else c,4)
            for a in S:
                Y([(0,u*.94,u*1.23,a*u*1.35,3),(y+4,u,u*1.28,a*u,0)],c,4)
                r=12 if big else 7 if who=='imp' else 5
                Y([(15 if big or who=='imp' else 35,r,r,a*(x+r*.61),4),(h+6,r*1.31,r*1.38,a*x,0)],c,4)
            if who in ('brute','husk','cinder'):
                link((-x-5,33,-14),(-x-5,53 if big else 47,79),2.35,steel,3)
            if who=='reed':
                tube([(18,14,-27,1),(26,33,-11,2),(16,47,4,1),(27,62,21,2),(19,80,35,1)],umber,3)
            if who=='mason':link((-44,82,-5),(44,88,-5),7,umber,4)
            if who=='magma':link((-42,23,-6),(-42,23,10),17,iron,6)
    assert count(b.k)<=120,count(b.k)
    return b.k


def connections():
    from mathutils.bvhtree import BVHTree
    for tag,(obj,j) in parts.items():
        ds=obj.k['s']
        P=gather(obj.k,'p')
        labels=np.repeat(np.arange(len(ds)),[len(d['p']) for d in ds])
        t=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(P.size//3).reshape(-1,3).tolist(),all_triangles=True)
        hits=np.array(t.overlap(t))
        groups=list(range(len(ds)))
        def parent(i):
            while groups[i]!=i:i=groups[i]
            return i
        for i,j in np.unique(labels[hits],axis=0):
            a,d=parent(i),parent(j)
            groups[max(a,d)]=min(a,d)
        for i in set(parent(j) for j in range(len(ds))):
            if i==0:continue
            loc=P[np.isin(labels,[j for j in range(len(ds)) if parent(j)==i])].reshape(-1,3)
            if np.ptp(loc,0).max()>.2:
                print(who,tag,i,len(loc)//3,loc.mean(0).round(1),np.ptp(loc,0).round(1))
if __name__=='__main__':main()
