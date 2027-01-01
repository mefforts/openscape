"""The Everkiln: the plane of fire, where it leans on the world. Columns of cooled stone, bronze that has never been cold, and the ones who tend it."""
from legion import *
BA='basalt';CK='clinker';FIRE=(1.,.36,.05);HOT='ff8a24';BZ='8a7a68';BST='c4bab4'
def bowl(b,p,s=1.):
    with b.at(p,(0,0,0),s):
        ring8(b,.9,.6,0,.5,BA,BST,6);ring8(b,.4,.32,.5,1.5,BA,BST,6);b.lathe([(.35,1.4),(1.0,1.7),(1.35,2.15),(1.42,2.4),(1.2,2.4)],GD,BZ,12);ring8(b,1.18,1.18,2.2,2.34,PT,HOT,12,emit=1.8)
        for a in np.arange(4)*1.571: horn(b,(np.cos(a)*1.3,2.1,np.sin(a)*1.3),(np.cos(a),.5,np.sin(a)),.9,.13,(0,.8,0),GD,BZ,5)
    q=np.array(p,float);b.flame(tuple(q+[0,2.2*s,0]),1.9*s,3.3*s);b.mark('lava',tuple(q+[0,3.4*s,0]))
# kn_shard_0 to 2: outcrops.py
@family('kn_tree_{:d}',3)
def embertree(i): # charred, and still in leaf; the leaves are coals
    b=B(40+i);r=b.r;H=[10,14,7][i];T=catm([(0,-1,0),(.4,H*.25,.2),(-.5,H*.5,.3),(.2,H*.72,-.2)],4)
    with b.collide(): b.loft([(p,q,q) for p,q in zip(T,np.linspace(.085,.04,len(T))*H)],'junglebark','4a4040',8)
    for k in range(11):
        a=k*2.4;o=np.array(T[min(5+k//2,len(T)-1)]);d=np.array([np.cos(a),0,np.sin(a)]);l=H*(.25+.22*r.random());e=o+d*l+[0,l*(.5+.3*r.random()),0];tube(b,[o,o+d*l*.5+[0,l*.4,0],e],[H*.03,H*.018,.04],'junglebark','4a4040',5,2)
        for j in range(20):
            q=e+(r.random(3)-.5)*[l*1.25,l*.55,l*1.25];n_=norm(q-e+[0,l*.45,0]+r.normal(size=3)*l*.12);s_=norm(np.cross(n_,[np.cos(j*2.4),.2,np.sin(j*2.4)]));u=norm(np.cross(s_,n_));w=H*(.10+.07*r.random());c_=hexc(['3c1010','6e1c10','a83a18','d0702c'][int(r.integers(4))])
            b.card(q-u*w*.5,u,s_,w,w,'broad',np.clip(c_/.40,0,1),n_,.85,-.3)
        for j in range(4): q=e+(r.random(3)-.5)*[l*.9,l*.4,l*.9];b.rock(q,(H*.012,H*.010,H*.012),PT,'ff8a30',1,.3,.8,3,emit=1.2)
    b.mark('lava',(0,H*.8,0));b.save(f'kn_tree_{i}',4,12)
def vent():
    b=B(2);r=b.r
    with b.collide():
        for k in range(12): a=k*.5236;b.rock((np.cos(a)*3.0,.1,np.sin(a)*3.0),(1.3,1.0+r.random()*1.6,1.2),CK,'b0a098',1,.35,.6,5)
        b.lathe([(4.6,-1),(3.4,.9),(2.4,1.7)],CK,'a89890',10)
    b.prism([(np.cos(a)*2.3,np.sin(a)*2.3) for a in np.arange(9)*.698],1.2,1.35,PT,'ffa040',emit=1.8);b.flame((0,1.2,0),3.2,9.);b.mark('lava',(0,4,0));b.save('kn_vent',3,12)
def drape(b,P,w,k=6,lift=.25): # a vein laid on whatever has been built so far, as seen from the front: two edges and a raised middle
    T=np.concatenate([d['p'] for d in b.k['s']]);a,e1,e2=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0];dt=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0];ok=np.abs(dt)>1e-6;a,e1,e2,dt=a[ok],e1[ok],e2[ok],dt[ok]
    def hit(x,y):
        dx,dy=x-a[:,0],y-a[:,1];u=(dx*e2[:,1]-dy*e2[:,0])/dt;v=(e1[:,0]*dy-e1[:,1]*dx)/dt;m=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6);return (a[m,2]+u[m]*e1[m,2]+v[m]*e2[m,2]).max() if m.any() else None
    Q=np.array(catm([(x,y,0) for x,y in P],k))[:,:2];d=norm(np.gradient(Q,axis=0));n=np.stack([-d[:,1],d[:,0]],1);rows=[]
    for i,(q,m) in enumerate(zip(Q,n)):
        ww=w*(1-.75*(i/(len(Q)-1))**2);r=[]
        for s in(-1,0,1):
            x,y=q+m*ww*s;h=hit(x,y);r.append(None if h is None else (x,y,h+(lift if s==0 else .06)))
        if any(c is None for c in r): break
        rows.append(r)
    ln=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(Q,axis=0).T))])/8.
    for i,(r0,r1) in enumerate(zip(rows[:-1],rows[1:])):
        for s in(0,1): f=[r0[s],r0[s+1],r1[s+1],r1[s]];uv=[(s*.5,ln[i]),(s*.5+.5,ln[i]),(s*.5+.5,ln[i+1]),(s*.5,ln[i+1])];c=np.cross(np.subtract(f[1],f[0]),np.subtract(f[2],f[0]));up=c[2]>0;b.poly(f if up else f[::-1],[(0,1,2,3)],PT,FIRE,kind='e',emit=1.6,orient=False,uv=uv if up else uv[::-1])
def kn_stele():
    """a leaning stone with something cut into it that somebody wanted remembered"""
    b=B(92);r=b.r
    with b.collide(): b.loft([((0,-.5,0),.62,.20),((.02,.9,.03),.58,.17),((-.03,1.9,.09),.50,.15),((.10,2.45,.13),.30,.11),((.22,2.72,.15),.05,.04)],BA,BST,7,smooth=False,sq=.8);[b.rock((np.cos(a)*.7,.05,np.sin(a)*.45),(.30+.1*r.random(),.22,.26),BA,BST,2,.2,.6,5) for a in np.arange(5)*1.257]
    for i in range(7): # lines of a hand that pressed hard
        y=2.02-i*.205;w=.40-.02*abs(i-3)-(.10 if i==0 else 0);x=-w
        while x<w-.03:
            q=.035+.075*r.random();z=.235-.028*(y-.9)*0+.02;b.box((x+q/2,y,z),(q,.018 if r.random()<.6 else .075,.03),PT,HOT,0,emit=1.9);r.random()<.4 and b.box((x+q/2,y-.045,z),(.016,.075,.03),PT,HOT,0,emit=1.9);x+=q+.03+(.07 if r.random()<.22 else 0)
    b.mark('tale',(0,1.3,.3));b.save('kn_stele',.8,16)
def ore_heart(): __import__('nature').ore('ore_heart',75,'ffb030',1.5)
if __name__=='__main__': run([vent,ore_heart])
