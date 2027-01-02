"""The Turn: where the Thread climbs the last hundred and sixty metres to the heights of the Patchwork it goes once right round in the air, over its own back.
Lays the points of that one viaduct again, in place, so nothing that counts points has to know. After patchwork.py:  python tools/spiral.py [look]"""
import sys,zlib,json,os
import numpy as np
from ways import ask,GAME
F=GAME+'/world/ways.bin'
def read():
    raw=open(F,'rb').read();b=bytearray(zlib.decompress(raw[4:]));n,c=np.frombuffer(b,'<i4',2);return b,np.frombuffer(b,'<f4',n*4,16).reshape(-1,4),np.frombuffer(b,'<i4',c*2,16+n*16).reshape(-1,2),16+n*16+c*8
def run(P,PC): # the long spans: the longest stretch of bridge above 300 m in the Patchwork
    best=(0,)
    for p,(a,m) in enumerate(PC):
        if not(-1024<P[a,0]<5120 and 5120<P[a,2]<11264 and P[a,1]>250): continue
        for i in range(m-1):
            if P[a+i,3]<0 and (i==0 or P[a+i-1,3]>0) and i: # goes on into the pieces after it, which begin where the last one ends
                I=[a+i];q,j=p,a+i
                while True:
                    if j==PC[q,0]+PC[q,1]-1:
                        if q+1<len(PC) and np.allclose(P[PC[q+1,0],:3],P[j,:3],atol=.2): q+=1;j=PC[q,0];I.append(-j);continue
                        break
                    if P[j,3]>0: break
                    j+=1;I.append(j)
                if len(I)>best[0]: best=(len(I),I)
    return best[1]
def smooth(q,n): 
    for _ in range(n): w=q.copy();w[1:-1]=q[1:-1]*.5+.25*(q[2:]+q[:-2]);q=w
    return q
def even(q,m): L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];u=np.linspace(0,L[-1],m);return np.stack([np.interp(u,L,q[:,k]) for k in(0,1)],1),L[-1]
def touch(p,c,r,s,out): # where a straight line from p comes onto the circle, or leaves it for p, without a corner
    v=p-c;D=np.hypot(*v)
    if D<=r*1.02: return None
    for e in(-1,1):
        a=np.arctan2(v[1],v[0])+e*np.arccos(r/D);T=c+r*np.array([np.cos(a),np.sin(a)]);d=s*np.array([-np.sin(a),np.cos(a)])
        if ((T-p)@d>0)!=out: return a
def path(A,B,c,r,s): # in, round, and out again
    a0,a1=touch(A,c,r,s,False),touch(B,c,r,s,True)
    if a0 is None or a1 is None: return None
    w=((a1-a0)*s)%(2*np.pi);
    if not 3.6<w<5.9: return None # the long way round, so that it crosses itself and does not lie along itself
    t=a0+s*np.linspace(0,w,90);return smooth(even(np.concatenate([[A],c+r*np.stack([np.cos(t),np.sin(t)],1),[B]]),240)[0],60)
if __name__=='__main__':
    b,P,PC,box=read();P0=P.copy();I=run(P,PC);own=[i for i in I if i>=0];A,B=P[I[0]].copy(),P[I[-1]].copy();m=len(own);print('spans',m-1,A,B)
    x=np.arange(1700,2500,8.);z=np.arange(7080,7640,8.);X,Z=np.meshgrid(x,z);H=ask(X.ravel(),Z.ravel(),4.).reshape(X.shape)
    def land(q): u=np.clip((q[:,0]-x[0])/8,0,len(x)-1.01);v=np.clip((q[:,1]-z[0])/8,0,len(z)-1.01);i,j=u.astype(int),v.astype(int);f,g=u-i,v-j;return (H[j,i]*(1-f)+H[j,i+1]*f)*(1-g)+(H[j+1,i]*(1-f)+H[j+1,i+1]*f)*g
    way=np.concatenate([P[own[0]-16:own[0]-1],P[own[-1]+2:own[-1]+16]])[:,[0,2]]
    rng=np.random.default_rng(4);a,e=A[[0,2]],B[[0,2]];best=(1e9,)
    for k in range(16000):
        c=a+(e-a)*rng.uniform(.15,.85)+rng.normal(size=2)*90;r=rng.uniform(56,100);s=rng.choice([-1,1]);q=path(a,e,c,r,s)
        if q is None: continue
        w,L=even(q,m)
        if not 800<L<1150: continue
        d=np.diff(w,axis=0);h=np.arctan2(d[:,0],d[:,1]);t=np.abs((np.diff(h)+np.pi)%(2*np.pi)-np.pi);y=A[1]+(B[1]-A[1])*np.linspace(0,1,m);o=y-land(w);f,_=even(q,240);fy=np.interp(np.linspace(0,1,240),np.linspace(0,1,m),y);fo=fy-land(f);R=np.hypot(f[:,None,0]-f[None,:,0],f[:,None,1]-f[None,:,1]);far=np.abs(np.arange(240)[:,None]-np.arange(240)[None])>28;near=(R<14)&far
        cross=900. # it has to go over its own back
        if near.any(): i_,j_=np.unravel_index(np.where(far,R,1e9).argmin(),R.shape);u_=max(i_,j_)/239*(m-1);cross=near.sum()*.5*.9+abs(u_-round(u_))*160 # over its own back as squarely as may be, and with the middle of a joint above the road, not a pier
        cost=t.max()*60+np.maximum(3.5-fo[8:-8],0).sum()*3+np.maximum(fo-38,0).sum()*.25+(np.maximum(26-np.abs(fy[:,None]-fy[None])[near],0).sum()*.5 if near.any() else 0)+abs(L-930)*.02+cross
        cost+=np.maximum(26-np.hypot(f[:,None,0]-way[None,:,0],f[:,None,1]-way[None,:,1]).min(1)[20:-20],0).sum()*.6
        if cost<best[0]: best=(cost,w,y,np.degrees(t.max()),L,o,r)
    cost,w,y,t,L,o,r=best;k_=np.arange(m);up=max((max(5.-o[i],0)*np.exp(-((k_-i)/5.)**2) for i in range(5,m-5)),key=lambda v:v.max())*np.clip(np.minimum(k_,m-1-k_)/4,0,1);y=y+up;o=o+up;print('cost %.1f  sharpest %.1f deg  %.0f m long  grade %.3f  radius %.0f'%(cost,t,L,(B[1]-A[1])/L,r));print('over the land',o.round().astype(int))
    from PIL import Image,ImageDraw
    im=Image.fromarray(np.clip((H-250)/350*255,0,255).astype('uint8')).resize((1600,1120)).convert('RGB');g=ImageDraw.Draw(im);g.line([((q[0]-1700)*2,(q[1]-7080)*2) for q in w],fill=(255,120,40),width=14);os.makedirs('../.cache',exist_ok=True);im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../.cache/spiral.png'))
    if 'look' in sys.argv: sys.exit()
    k=-1
    for i in I:
        if i>=0: k+=1
        P[abs(i),0],P[abs(i),1],P[abs(i),2]=w[k,0],y[k],w[k,1]
    BB=np.frombuffer(b,'<f4',len(PC)*4,box).reshape(-1,4)
    for p,(s,n) in enumerate(PC):
        if (P[s:s+n]!=P0[s:s+n]).any(): BB[p]=[P[s:s+n,0].min(),P[s:s+n,2].min(),P[s:s+n,0].max(),P[s:s+n,2].max()]
    open(F,'wb').write(np.array([len(b)],'<i4').tobytes()+zlib.compress(bytes(b),9));print('laid')
