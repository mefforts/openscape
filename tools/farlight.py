"""farlight.py : light for the far distance, baked from the land and everything standing on it. Run after layout.py (about 20 s).

Real shadow maps only reach a few hundred metres. Beyond that the shaders read world/farlight.bin, 1024 x 1024 at 4 m, five RGBA8 layers:
  0,1  sine of the horizon's elevation towards 8 compass directions, seen from the ground, with trees, crags and towers in the way
  2,3  the same seen from the treetops
  4    canopy cover, canopy height / 48 m, open sky from the ground (1 = all of it), spare
The sun and the moon only ever cross the southern half of the sky (env.gd), so the 8 directions fan out from AZ0 to AZ1 there."""
import json,zlib,time
import numpy as np
from common import GAME,SIZE,ROOT
M=1024;C=SIZE/M;AZ0,AZ1=30.,175.;K=8
SOLID=('tw_','cw_','bluff','crag','hoodoo','rock_red','block','colossus','rn_tower','rn_chapel','house_','watertower','vl_tower','vl_forge','kn_column','kn_smith','span_pier') # models that fill their own outline well enough to cast its shadow
TREE=('oak_','maple','birch','blossom','pine_','kapok','fig_','palm_','elder','gnarltree','streettree')
TILE,OX=('2',-4096.-2048.) if '--west' in __import__('sys').argv else ('',0.) # the second island is a tile of its own
def grid(name,dt,ch): a=np.frombuffer(zlib.decompress(open(f'{GAME}/world/{name}{TILE}.bin','rb').read()),dt);return a.reshape(2048,2048,ch) if ch>1 else a.reshape(2048,2048)
def shift(a,dx,dz,fill): # a seen dx,dz cells further along
    o=np.full_like(a,fill);H,W=a.shape;x0,x1=max(0,-dx),min(W,W-dx);z0,z1=max(0,-dz),min(H,H-dz)
    if x1>x0 and z1>z0: o[z0:z1,x0:x1]=a[z0+dz:z1+dz,x0+dx:x1+dx]
    return o
def blur(a,r):
    for ax in(0,1):
        for _ in range(2):
            p=np.pad(a,[(r+1,r) if i==ax else (0,0) for i in(0,1)],mode='edge');c=np.cumsum(p,ax,dtype='f8');n=2*r+1
            a=((np.take(c,range(n,c.shape[ax]),ax)-np.take(c,range(0,c.shape[ax]-n),ax))/n).astype('f4')
    return a
def glb_box(n): # not every model is in the catalogue; its file knows how big it is
    f=open(f'{GAME}/models/{n}.glb','rb').read();L=int.from_bytes(f[12:16],'little');J=json.loads(f[20:20+L]);P=[J['accessors'][q['attributes']['POSITION']] for m in J['meshes'] for q in m['primitives']];return dict(lo=np.min([a['min'] for a in P],0),hi=np.max([a['max'] for a in P],0))
def stamp(g):
    """canopy cover, canopy top, and solid tops, all in metres above the ground"""
    J=json.load(open(GAME+'/world/world.json'));I=np.frombuffer(zlib.decompress(open(GAME+'/world/instances.bin','rb').read()),'<f4').reshape(-1,8);CAT=json.load(open(ROOT+'/tools/catalogue.json'))['assets']
    cov=np.zeros((M,M),'f4');top=np.zeros((M,M),'f4');sol=np.zeros((M,M),'f4');n=0
    for ai,st,ct,*_ in J['groups']:
        nm=J['assets'][ai]['name'];tree=nm.startswith(TREE)
        if not(tree or nm.startswith(SOLID)): continue
        if nm not in CAT: CAT[nm]=glb_box(nm)
        lo,hi=np.array(CAT[nm]['lo']),np.array(CAT[nm]['hi'])
        for x,y,z,qx,qy,qz,qw,s in I[st:st+ct]:
            H=hi[1]*s;x=x-OX
            if abs(x)>2300: continue
            if H<3.: continue
            n+=1;ex=np.maximum(-lo[[0,2]],hi[[0,2]])*s;R=float(ex.max())*(1. if tree else 1.42)+C;i0,i1=int((x-R)/C+M/2),int((x+R)/C+M/2)+1;j0,j1=int((z-R)/C+M/2),int((z+R)/C+M/2)+1
            i0,j0=max(i0,0),max(j0,0);i1,j1=min(i1,M),min(j1,M)
            if i1<=i0 or j1<=j0: continue
            X,Z=np.meshgrid((np.arange(i0,i1)+.5-M/2)*C-x,(np.arange(j0,j1)+.5-M/2)*C-z);sl=(slice(j0,j1),slice(i0,i1))
            if tree:
                r=np.hypot(X,Z)/max(float(ex.mean()),1.);a=np.clip((1.25-r)/.5,0,1);cov[sl]=1-(1-cov[sl])*(1-a*(.55 if nm.startswith(('birch','palm','pine')) else .85));top[sl]=np.maximum(top[sl],H*(1-.30*np.minimum(r,1)**2)*np.clip((1.15-r)/.3,0,1))
            else:
                yaw=2*np.arctan2(qy,qw);c_,s_=np.cos(yaw),np.sin(yaw);u=(X*c_-Z*s_)/s;v=(X*s_+Z*c_)/s;m=(u>lo[0]*.94-C/s*.3)&(u<hi[0]*.94+C/s*.3)&(v>lo[2]*.94-C/s*.3)&(v<hi[2]*.94+C/s*.3);sol[sl]=np.where(m,np.maximum(sol[sl],y+H*.9-g[sl]),sol[sl])
    print(n,'things stamped');return cov,top,np.maximum(sol,0)
def horizon(obst,eye):
    """sine of the elevation of whatever blocks the sky first, in each direction"""
    out=[]
    for k in range(K):
        a=np.radians(AZ0+(AZ1-AZ0)*k/(K-1));dx,dz=np.cos(a),np.sin(a);t=np.full((M,M),-1.,'f4');d=1.;seen=set()
        while d*C<2600:
            o=(round(dx*d),round(dz*d))
            if o not in seen and o!=(0,0): seen.add(o);L=np.hypot(*o)*C;t=np.maximum(t,(shift(obst,*o,-60.)-eye)/L)
            d=d+1 if d<14 else d*1.075
        out.append(np.maximum(t,0)/np.sqrt(1+np.maximum(t,0)**2))
    return np.stack(out,-1)
def main():
    t0=time.time();h=grid('height','<f4',1).astype('f4');g=h.reshape(M,2,M,2).mean((1,3));cov,top,sol=stamp(g);land=np.maximum(g,0)
    full=land+np.maximum(sol,top*np.clip(cov*1.3,0,1));ground=horizon(full,land+.5);crown=horizon(np.maximum(land+sol,full-3.),land+np.maximum(top*.80,4.))
    near=blur(cov,3);dip=np.clip((blur(land,10)-land)/26.,0,1)*.45+np.clip((blur(land,40)-land)/90.,0,1)*.40;sky=np.clip((1-.62*near)*(1-dip),.12,1) # open sky: less under trees, less in hollows
    q=lambda a:(np.clip(a,0,1)*255+.5).astype('u1');L=[q(ground[...,:4]),q(ground[...,4:]),q(crown[...,:4]),q(crown[...,4:]),q(np.dstack([cov,top/48.,sky,np.zeros_like(cov)]))]
    open(f'{GAME}/world/farlight{TILE}.bin','wb').write(zlib.compress(b''.join(a.tobytes() for a in L),9));print(f'farlight.bin, cover {cov.mean():.3f}, {time.time()-t0:.0f} s')
    return L
if __name__=='__main__':
    import sys
    L=main()
    if '--look' in sys.argv:
        from PIL import Image
        Image.fromarray(np.hstack([L[0][...,1],L[1][...,3],L[4][...,2]])).save(ROOT+'/.cache/farlight.png')
