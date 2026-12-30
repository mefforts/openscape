"""What both islands are shaped with: one tile's grid of points, noise, distance to a line, and the compiled eroder."""
from common import *
import ctypes,subprocess,sys
win=os.name=='nt';so=CACHE+('/erode.dll' if win else '/erode.so'); subprocess.check_call(([sys.executable,'-m','ziglang','cc'] if win else ['gcc'])+['-O3','-ffast-math','-shared',*([] if win else ['-fPIC']),'-o',so,ROOT+'/tools/erode.c',*([] if win else ['-lm'])]); lib=ctypes.CDLL(so)
ax=(np.arange(N)+.5)*CELL-SIZE/2; X,Z=np.meshgrid(ax,ax); X=X.astype('f4');Z=Z.astype('f4')
def vnoise(x,z,seed):
    g=np.random.default_rng(seed).random((256,256),dtype='f4'); xi=np.floor(x).astype(int); zi=np.floor(z).astype(int); fx=x-xi; fz=z-zi
    fx=fx*fx*fx*(fx*(fx*6-15)+10); fz=fz*fz*fz*(fz*(fz*6-15)+10); a=lambda i,j:g[(zi+j)&255,(xi+i)&255]
    return (a(0,0)*(1-fx)+a(1,0)*fx)*(1-fz)+(a(0,1)*(1-fx)+a(1,1)*fx)*fz
def fbm(scale,oct=6,seed=0,ridge=False,x=X,z=Z):
    s=0;amp=1;t=0;f=1/scale;w=1
    for o in range(oct):
        c,si=np.cos(o*.6),np.sin(o*.6); n=vnoise((x*c-z*si)*f+17*o,(x*si+z*c)*f+31*o,seed+o)
        if ridge: n=(1-np.abs(2*n-1))**2; n=n*np.clip(w,0,1); w=n*2
        s=s+n*amp;t+=amp;amp*=.5;f*=2.03
    return s/t
def dist(p): return np.hypot(X-p[0],Z-p[1])
def polydist(pts):
    c=catmull(pts,4); from_=np.full(X.shape,1e9,'f4'); idx=np.zeros(X.shape,'i4')
    for i,(px,pz) in enumerate(c):
        x0=int((px+SIZE/2-190)/CELL);z0=int((pz+SIZE/2-190)/CELL);sl=np.s_[max(z0,0):max(z0+190,0),max(x0,0):max(x0+190,0)]
        d=np.hypot(X[sl]-px,Z[sl]-pz);m=d<from_[sl];from_[sl][m]=d[m];idx[sl][m]=i
    return from_,idx,c
fp=ctypes.POINTER(ctypes.c_float); P=lambda a:a.ctypes.data_as(fp)
def blur(a,r): # two passes of a box, close enough to a gaussian
    for ax_ in(0,1):
        for _ in range(2): p=np.pad(a,[(r+1,r) if i==ax_ else (0,0) for i in(0,1)],mode='edge');c=np.cumsum(p,ax_,dtype='f8');n=2*r+1;a=((np.take(c,range(n,c.shape[ax_]),ax_)-np.take(c,range(0,c.shape[ax_]-n),ax_))/n).astype('f4')
    return a
