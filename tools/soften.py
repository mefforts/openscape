"""Files the razor edges off gentle ground on the two islands. The land is a grid of two-metre cells; where one point of it stands a metre or more out of an otherwise easy slope it shows as a little pyramid with knife edges.
Cliffs, crags, pinnacles (anything over four metres), roads, yards, the castle and the city are left as they are, and whatever stands on ground that moves is moved with it. Run after nooks.py and nookfolk.py, before fill.py; running it twice does next to nothing the second time."""
import sys,json,zlib
from common import *
def main():
    rd=lambda n: zlib.decompress(open(f'{GAME}/world/{n}.bin','rb').read())
    wr=lambda n,a: open(f'{GAME}/world/{n}.bin','wb').write(zlib.compress(a.tobytes(),9))
    I=np.frombuffer(rd('instances'),'<f4').reshape(-1,8).copy();NK=json.load(open(GAME+'/world/nooks.json',encoding='utf8'));g=(np.arange(N)+.5)*CELL-SIZE/2
    def blur(a,k=1):
        for _ in range(k): a=(a+np.roll(a,1,0)+np.roll(a,-1,0))/3;a=(a+np.roll(a,1,1)+np.roll(a,-1,1))/3
        return a
    def grow(a,k):
        for _ in range(k): a=np.maximum.reduce([a,np.roll(a,1,0),np.roll(a,-1,0),np.roll(a,1,1),np.roll(a,-1,1)])
        return a
    for f,src,cx in (('height','terrain.npz',0.),('height2','vile.npz',X2)):
        V=dict(np.load(CACHE+'/'+src));h0=np.frombuffer(rd(f),'<f4').reshape(N,N);h=h0.astype('f8').copy()
        keep=grow((V['road']>.02).astype('f4'),4)
        for k in('city','cast'):
            if k in V: keep=np.maximum(keep,grow((V[k]>.05).astype('f4'),3))
        if 'river' in V and V['river'].shape==keep.shape and V['river'].dtype.kind=='f' and V['river'].max()<=1.01: keep=np.maximum(keep,grow((V['river']>.2).astype('f4'),2))
        if 'pools' in V and V['pools'].shape==keep.shape: keep=np.maximum(keep,grow((V['pools']>.05).astype('f4'),2))
        lava=V['B'];keep=np.maximum(keep,grow((lava[...,:4 if f=='height2' else 0].max(-1)>.1).astype('f4'),1)) if f=='height2' else keep
        for q in NK:
            if abs(q['x']-cx)>2100: continue
            for x,z in q['track']: i,j=int((x-cx+SIZE/2)/CELL),int((z+SIZE/2)/CELL);keep[max(j-3,0):j+4,max(i-3,0):i+4]=1
            if q['name']: keep[np.hypot(g[None,:]-(q['x']-cx),g[:,None]-q['z'])<q['r']+6]=1
        before=None
        for it in range(3):
            P=np.pad(h,3,mode='edge');m=np.median(np.stack([P[3+a:3+a+N,3+b:3+b+N] for a in range(-3,4) for b in range(-3,4)]),0);m=blur(m,2);gz,gx=np.gradient(m,CELL);s=np.hypot(gx,gz);d=h-m
            t=lambda a,b,x: (lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1))
            big=grow((np.abs(d)>4.5).astype('f4'),4);w=t(.45,1.3,np.abs(d))*(1-t(.55,.85,s))*(1-keep)*(1-big)*(h>1.5);n=int((w>.5).sum())
            if before is None: before=n
            w=np.minimum(blur(grow(w,1),1)*1.2,1)*(1-keep)*(h>1.0);h=h*(1-w*.85)+m*w*.85;h=h0+np.clip(h-h0,-3.,3.)
        dh=(h-h0).astype('f4');at=(np.abs(I[:,0]-cx)<SIZE/2-4)&(np.abs(I[:,2])<SIZE/2-4);u=(I[at,0]-cx+SIZE/2)/CELL-.5;v=(I[at,2]+SIZE/2)/CELL-.5;i,j=u.astype(int),v.astype(int);a,b=u-i,v-j
        q=(dh[j,i]*(1-a)+dh[j,i+1]*a)*(1-b)+(dh[j+1,i]*(1-a)+dh[j+1,i+1]*a)*b;s0=(h0[j,i]*(1-a)+h0[j,i+1]*a)*(1-b)+(h0[j+1,i]*(1-a)+h0[j+1,i+1]*a)*b
        y=I[at,1];on=np.abs(y-s0)<4.;y=np.where(on,y+q,y);I[at,1]=y;wr(f,h.astype('<f4'))
        print(f,before,'sharp points filed down, left',n,'; moved with them',int((on&(np.abs(q)>.05)).sum()),'things, most',round(float(np.abs(dh).max()),1),'m')
    wr('instances',I.astype('<f4'))
if __name__=='__main__': main()
