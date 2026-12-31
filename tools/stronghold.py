"""Where the Hollow Keep stands: on a rise in Thornwick with a road below it, seen from as much of that road as can be, its causeway pointing at it. And the track that leads up to it.
Run after greats.py:  python tools/stronghold.py [country]
Output: game/world/keep.json {x, z, y, yaw, level: height the ground is brought to, track: [[x, height, z, half width], ...] from the causeway's end to the road}. Read by game/scripts/keep.gd and ways.gd; the models are ck_* (tools/keep.py)."""
from ways import *
R0=165.;END=150. # the ground is made level this far round; where the causeway ends
def bake():
    name=sys.argv[1] if len(sys.argv)>1 else 'Thornwick'
    r=np.random.default_rng(5);Z=[z['name'] for z in json.load(open(GAME+'/world/land.json'))['zones']];raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.kron(np.frombuffer(raw[512*512*32:],'u1').reshape(512,512),np.ones((4,4),'u1'))
    J=json.load(open(GAME+'/world/ways.json'));f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4);R=P[P[:,3]>0][:,:3].astype(float)
    T=np.array([[t['x'],t['q'],t['r']] for t in J['towns']]);G_=json.load(open(GAME+'/world/greats.json'))['at'];F=np.array([q[2:4] for n_ in('finds','finds2','stairs') for q in json.load(open(f'{GAME}/world/{n_}.json'))]+[q[1:3] for q in json.load(open(GAME+'/world/seats.json'))]+[q[2:4] for q in G_]+[q[7:9] for q in G_],float)
    G=128.;z=Z.index(name);jj,ii=np.nonzero(own==z);x0,x1,y0,y1=[v*256-HALF for v in(ii.min(),ii.max()+1,jj.min(),jj.max()+1)]
    xs=np.arange(x0,x1,G);ys=np.arange(y0,y1,G);X,Y=np.meshgrid(xs,ys);h=ask(X,Y,16.);tick('%s: %d km across, heights'%(name,(x1-x0)/1000))
    Rn=R[(R[:,0]>x0-9e3)&(R[:,0]<x1+9e3)&(R[:,2]>y0-9e3)&(R[:,2]<y1+9e3)];o2=own[((Y+HALF)/256).astype(int),((X+HALF)/256).astype(int)]
    mean=h.copy();k=8;pad=np.pad(h,k,mode='edge');c=np.cumsum(np.cumsum(np.pad(pad,((1,0),(1,0))),0),1);s=2*k+1;mean=(c[s:,s:]-c[:-s,s:]-c[s:,:-s]+c[:-s,:-s])/s/s;hi,lo=mxmn(h,1);rise=h-mean
    p=np.stack([X[(o2==z)&(lo>14)&(hi-lo<46)],Y[(o2==z)&(lo>14)&(hi-lo<46)]],1);v=rise[(o2==z)&(lo>14)&(hi-lo<46)]
    d=np.concatenate([np.stack([np.abs(Rn[None,::9,0]-q[:,None,0]),np.abs(Rn[None,::9,2]-q[:,None,1])],2).max(2).min(1) for q in np.array_split(p,max(1,len(p)//500))]);ok=(d>420)&(d<1500)&((np.hypot(p[:,None,0]-T[None,:,0],p[:,None,1]-T[None,:,1])-T[None,:,2]).min(1)>900)&(np.hypot(p[:,None,0]-F[None,:,0],p[:,None,1]-F[None,:,1]).min(1)>700)
    p,v=p[ok],v[ok];g=np.argsort(-v)[:260];p,v=p[g],v[g];tick('%d places on a rise near a road, up to %.0f m above the land round them'%(len(ok.nonzero()[0]),v[0]))
    an=np.arange(16)*np.pi/8;ox=np.concatenate([[0],np.sin(an)*60,np.sin(an)*120,np.sin(an)*R0]);oz=np.concatenate([[0],np.cos(an)*60,np.cos(an)*120,np.cos(an)*R0]);D=ask(p[:,:1]+ox,p[:,1:]+oz,4.);rel=np.percentile(D,92,1)-np.percentile(D,8,1)
    RS=Rn[::5];t=np.linspace(.03,.95,40);best=[]
    at=lambda x,z_:h[np.clip(((z_-y0)/G).round().astype(int),0,len(ys)-1),np.clip(((x-x0)/G).round().astype(int),0,len(xs)-1)]
    for i,q in enumerate(p):
        dd=np.hypot(RS[:,0]-q[0],RS[:,2]-q[1]);s=np.flatnonzero((dd>500)&(dd<8000))
        if len(s)<20: continue
        s=s if len(s)<400 else r.choice(s,400,False);e=RS[s];gy=D[i].mean();see=((e[:,1,None]+3+(gy+90-e[:,1,None]-3)*t)>at(e[:,0,None]+(q[0]-e[:,0,None])*t,e[:,2,None]+(q[1]-e[:,2,None])*t)+9).all(1).mean();best.append((see*60+min(v[i],70)*.45-max(rel[i]-8,0)*1.1,i,see))
    best.sort(reverse=True);print('\n'.join('  %.0f points: %.0f m above the land about, relief %.0f m, seen from %.0f%% of the road within 8 km'%(b_[0],v[b_[1]],rel[b_[1]],b_[2]*100) for b_ in best[:5]))
    i=best[0][1];q=p[i];near=Rn[np.argsort(np.hypot(Rn[:,0]-q[0],Rn[:,2]-q[1]))[:900]];d=np.hypot(near[:,0]-q[0],near[:,2]-q[1])
    # which way it faces: towards the stretch of road from which the climb is easiest and the keep is seen on the way
    bs=None
    for a in range(0,900,30):
        e=near[a];yaw=np.arctan2(e[0]-q[0],e[2]-q[1]);u=np.array([np.sin(yaw),np.cos(yaw)]);L=np.hypot(e[0]-q[0],e[2]-q[1])-END
        if L<150: continue
        m=np.linspace(0,1,24);bend=np.array([u[1],-u[0]])
        for w in(-.22,-.1,0,.1,.22):
            c_=q+u*(END+L*m[:,None])+bend*(np.sin(m*np.pi)*L*w)[:,None];hh=ask(c_[:,0],c_[:,1],4.) if False else at(c_[:,0],c_[:,1]);cost=np.abs(np.diff(hh)).sum()/L*100+L*.012+(60 if hh.min()<4 else 0)
            if bs is None or cost<bs[0]: bs=(cost,yaw,L,w,e)
    _,yaw,L,w,e=bs;u=np.array([np.sin(yaw),np.cos(yaw)]);bend=np.array([u[1],-u[0]]);n=max(12,int(L/28));m=np.linspace(0,1,n+1);c_=q+u*(END+L*m[:,None])+bend*(np.sin(m*np.pi)*L*w)[:,None];hh=ask(c_[:,0],c_[:,1],4.)
    y=float(np.percentile(D[i],80))+.5;hh[0]=y;hh[-1]=e[1];k=np.array([.25,.5,.25])
    for _ in range(14): hh[1:-1]=np.convolve(hh,k,'valid')
    st=np.abs(np.diff(hh)).max()/(L/n)
    out=dict(x=round(float(q[0]),1),z=round(float(q[1]),1),y=round(y,2),yaw=round(float(yaw),4),level=round(y-8,2),track=[[round(float(a),1),round(float(b_-.05),2),round(float(c),1),3.4] for a,b_,c in zip(c_[:,0],hh,c_[:,1])]);out['track'][-1][3]=0
    json.dump(out,open(GAME+'/world/keep.json','w'),separators=(',',':'));tick('keep at %.1f, %.1f km, %.0f m up, facing %.0f degrees; %.0f m of track, at most %.0f%% steep'%(q[0]/1000,q[1]/1000,y,np.degrees(yaw),L,st*100))
if __name__=='__main__': bake()
