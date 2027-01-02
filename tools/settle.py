"""Two things the tour showed: cliff pieces (crag_*, bluff_*) whose feet hung over ground that is lower than they were made for, and a waterfall with no river behind it. Run after fill.py and before `caves.py join`, which counts rows.
Each crag is let down until the rubble at its foot lies on the ground; where that is too far, a second one is put under it. The falls in the Verdance get a spring among rocks, a pool, and a brook that runs to the lip.
Notes what it did in world.json (`settled`), and does nothing the second time. main.gd draws the water (`BROOK`), at the level given here."""
import json,zlib,struct,sys
from common import *
LEVEL=56.3;POOL=(-1183.,467.,17.,13.);RUN=[(-1183,472,7.),(-1178,486,5.2),(-1182,500,5.6),(-1180,512,7.4),(-1180,519,8.)]
ROCKS=[('crag_c',-1194.,452.5,.5,1.25,-1.2),('crag_b',-1183.,448.5,2.9,1.5,-1.0),('crag_a',-1171.,452.,-.6,1.2,-1.4),('crag_d',-1203.,461.,1.3,1.0,-2.2),('crag_d',-1163.,463.,-1.7,.95,-2.4),('giantroot',-1190.,455.,.4,.5,-.6)]
def verts(n):
    b=open(f'{GAME}/models/{n}.glb','rb').read();l=struct.unpack_from('<I',b,12)[0];J=json.loads(b[20:20+l]);B=b[28+l:];r=[]
    for p in next(J['meshes'][o['mesh']] for o in J['nodes'] if o.get('name')=='mesh')['primitives']: c=J['accessors'][p['attributes']['POSITION']];v=J['bufferViews'][c['bufferView']];r.append(np.frombuffer(B,'<f4',c['count']*3,v.get('byteOffset',0)+c.get('byteOffset',0)).reshape(-1,3))
    return np.concatenate(r)
def turn(q,p): x,y,z,w=q;return p@np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]).T
def main():
    W=json.load(open(GAME+'/world/world.json',encoding='utf8'))
    if 'settled' in W: print('settled already');return
    rd=lambda n:np.frombuffer(zlib.decompress(open(f'{GAME}/world/{n}.bin','rb').read()),'<f4');I=rd('instances').reshape(-1,8).copy();H=[rd('height').reshape(N,N).copy(),rd('height2').reshape(N,N)];g=(np.arange(N)+.5)*CELL-SIZE/2
    def hat(x,z):
        k=x<X2+2048;h=np.where(k,1,0);u=np.clip((x+2048-np.where(k,X2,0))*.5-.5,0,N-1.01);v=np.clip((z+2048)*.5-.5,0,N-1.01);i=u.astype(int);j=v.astype(int);f=u-i;q=v-j;s=lambda J,K:np.where(k,H[1][J,K],H[0][J,K]);return (s(j,i)*(1-f)+s(j,i+1)*f)*(1-q)+(s(j+1,i)*(1-f)+s(j+1,i+1)*f)*q
    # the brook
    a=slice(1190,1300);b=slice(400,470);X,Z=np.meshgrid(g[b],g[a]);h=H[0][a,b];P=np.array(RUN,float);d=np.full(X.shape,99.)
    for p,q in zip(P[:-1],P[1:]): v=q[:2]-p[:2];t=np.clip(((X-p[0])*v[0]+(Z-p[1])*v[1])/(v@v),0,1);d=np.minimum(d,np.hypot(X-p[0]-v[0]*t,Z-p[1]-v[1]*t)/(p[2]+(q[2]-p[2])*t))
    e=np.hypot((X-POOL[0])/POOL[2],(Z-POOL[1])/POOL[3]);up=h>50;ss=lambda a_,b_,x:(lambda t:t*t*(3-2*t))(np.clip((x-a_)/(b_-a_),0,1))
    near=np.minimum(d,e);bed=np.where(d<e,LEVEL-1.25+.85*ss(504,513,Z),LEVEL-2.7);k=ss(1.12,.62,near)*up;h[:]=h*(1-k)+np.where(k>0,bed,h)*k;rim=(near>1.02)&(near<1.7)&up&(Z>455)&(Z<512);h[rim]=np.maximum(h[rim],LEVEL+.35);print('water for',int((k>.3).sum())*4,'m2')
    nm=[x['name'] for x in W['assets']];aid=np.zeros(len(I),int)
    for n,o,c in W['groups']: aid[o:o+c]=n
    q=np.hypot((I[:,0]-POOL[0])/POOL[2],(I[:,2]-POOL[1])/POOL[3]);c=np.full(len(I),99.)
    for p,r in zip(P[:-1],P[1:]): v=r[:2]-p[:2];t=np.clip(((I[:,0]-p[0])*v[0]+(I[:,2]-p[1])*v[1])/(v@v),0,1);c=np.minimum(c,np.hypot(I[:,0]-p[0]-v[0]*t,I[:,2]-p[1]-v[1]*t)/(p[2]+(r[2]-p[2])*t))
    wet=(np.minimum(q,c)<1.05)&(I[:,1]>50)&(I[:,1]<62);R=np.random.default_rng(6)
    for i in np.flatnonzero(wet): # what grew there stands on the bank now
        for _ in range(60):
            t=R.uniform(0,6.283);r=R.uniform(1.15,1.6);x,z=(POOL[0]+np.cos(t)*POOL[2]*r,POOL[1]+np.sin(t)*POOL[3]*r)
            if z<500 and np.hypot(x+1180,(z-500)*.5)>9: I[i,0],I[i,2]=x,z;I[i,1]=hat(np.array([x]),np.array([z]))[0]-.1;break
    print(int(wet.sum()),'plants moved to the bank')
    # the crags
    more=[];low=0
    for n in sorted({x for x in nm if x in('crag_a','crag_b','crag_c','crag_d','crag_red','crag_red_b','bluff_a','bluff_b','bluff_c','bluff_red','bluff_red_b')}):
        V=verts(n);F=V[(V[:,1]>-1.6)&(V[:,1]<.4)];top=V[:,1].max()
        for i in np.flatnonzero(aid==nm.index(n)):
            p=turn(I[i,3:7],F*I[i,7])+I[i,:3];hang=p[:,1]-hat(p[:,0],p[:,2]);s=float(np.percentile(hang,97))
            if s<.3: continue
            drop=min(s,.42*top*I[i,7]);I[i,1]-=drop;low+=1;left=s-drop;y=0
            while left>.8 and y<2: # more of the same cliff under it
                r=I[i].copy();y+=1;r[1]-=y*.68*top*I[i,7];a_=.9*y*(1 if i%2 else -1);s_,c_=np.sin(a_/2),np.cos(a_/2);x_,y_,z_,w_=I[i,3:7];r[3:7]=[w_*0+x_*c_-z_*s_,y_*c_+w_*s_,z_*c_+x_*s_,w_*c_-y_*s_];r[7]*=1.12;more.append((nm.index(n),r));left-=.68*top*I[i,7]
    print(low,'crags let down,',len(more),'put under others')
    for n,x,z,t,s,y in ROCKS:
        if n in nm: more.append((nm.index(n),np.array([x,hat(np.array([x]),np.array([z]))[0]+y+2.2*(n!='giantroot'),z,0,np.sin(t/2),0,np.cos(t/2),s],'f4')))
    at=W['fill'][0] if 'fill' in W else len(W['groups']);c0=W['fill'][1] if 'fill' in W else len(I);more.sort(key=lambda m:m[0]);G=[];o=c0
    for n in sorted({m[0] for m in more}): k=sum(m[0]==n for m in more);G.append([n,o,k]);o+=k
    for q in W['groups'][at:]: q[1]+=len(more)
    W['groups'][at:at]=G;W['count']+=len(more)
    if 'fill' in W: W['fill']=[at+len(G),c0+len(more)]
    I=np.concatenate([I[:c0],np.array([m[1] for m in more],'f4'),I[c0:]]);W['settled']=[low,len(more)]
    for n,A in(('instances',I.astype('<f4')),('height',H[0].astype('<f4'))): open(f'{GAME}/world/{n}.bin','wb').write(zlib.compress(A.tobytes(),9))
    json.dump(W,open(GAME+'/world/world.json','w'))
if __name__=='__main__': main()
