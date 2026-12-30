"""noise.png: r fractal noise, g cell distance, ba wave normals. Everything tiles."""
from textures import *
a=fb(4,1,7);a=(a-a.min())/np.ptp(a);d,e,i=vor(14,4,U+(fb(6,9)-.5)*.06,V+(fb(6,19)-.5)*.06)
r=np.random.default_rng(3);h=0
for k in range(46):
    m,n=r.integers(-13,14,2);k2=np.hypot(m,n)
    if k2<1:continue
    p=2*np.pi*(m*U+n*V+r.random());h=h+(1-np.abs(np.sin(p)))**1.4/k2**1.15
gx=np.roll(h,-1,1)-np.roll(h,1,1);gy=np.roll(h,-1,0)-np.roll(h,1,0);s=max(gx.std(),gy.std())*5
Image.fromarray((np.clip(np.stack([a,np.clip(d,0,1),.5+gx/s,.5+gy/s],-1),0,1)*255).astype('u1')).save(GAME+'/textures/noise.png')
