"""Where the thirty-two great ruins stand, one to a country: on the ground from which the most road can see them, facing a place by the road from which they are to be looked at first.
Then ties them into four rounds of eight, one of each kind, each the shortest way round. Run after ways.py, finds.py, stairs.py:  python tools/greats.py
Output: game/world/greats.json {at: rows of [kind, which round, x, z, turned, height, room, looked at from: x, z, height, turned], next: number of the one that each points to}. Read by game/scripts/finds.gd and greats.gd; the models are gw_* (tools/great3.py)."""
from ways import *
KIND='gate oath trunk stair choir warden obelisk breach'.split()
IN=dict(gate=['Saltglass Flats','Violet Steppe','Blossom Vale','Last Light'],oath=['Goldenmere Downs','Skerrow Fjords',"Titan's Steps",'Greywater'],trunk=['Silverbirk','Jadewater','Emberfall','Wraithwood'],stair=['Highwinter','Copperfall Canyons','The Crownlands','Windmother Plateau'],
 choir=['Thornwick','Bonewhite','Mossgrave Fen','Glimmerdeep'],warden=['Frostmarch','Ochre Reach','Ironmoor','Cinder Barrens'],obelisk=['Stormcrown','Suncradle','Duskmire','The Hollow Hills'],breach=['Bellwether Coast','Amberwood','Halcyon Shore','Kingsfold'])
ROOM=dict(gate=140,oath=200,trunk=215,stair=360,choir=260,warden=265,obelisk=315,breach=260);TALL=dict(gate=380,oath=300,trunk=360,stair=420,choir=280,warden=340,obelisk=400,breach=160)
G=256.;M=2048
def bake_greats():
    r=np.random.default_rng(21);Z=[z['name'] for z in json.load(open(GAME+'/world/land.json'))['zones']];raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512);own=np.kron(own,np.ones((4,4),'u1'))
    J=json.load(open(GAME+'/world/ways.json'));f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4);ok=P[:,3]>0;R=P[ok][:,:3].astype(float)
    T=np.array([[t['x'],t['q'],t['r']] for t in J['towns']]);F=np.array([q[2:4] for n_ in('finds','finds2','stairs') for q in json.load(open(f'{GAME}/world/{n_}.json'))]+[q[1:3] for q in json.load(open(GAME+'/world/seats.json'))],float)
    c=(np.arange(M)-M/2)*G+G/2;X,Y=np.meshgrid(c,c);h=ask(X,Y,32.);tick('heights')
    at=lambda x,z:h[np.clip(((z+HALF)/G).astype(int),0,M-1),np.clip(((x+HALF)/G).astype(int),0,M-1)]
    hi,lo=mxmn(h,1);road=np.zeros((M,M),bool);road[((R[:,2]+HALF)/G).astype(int),((R[:,0]+HALF)/G).astype(int)]=1
    far=np.full((M,M),99);w=road.copy()
    for k in range(12): far=np.where(w&(far==99),k,far);w=w|shift(w,1,0)|shift(w,-1,0)|shift(w,0,1)|shift(w,0,-1)
    RS=R[::7];out=[]
    for kind in KIND:
        for name in IN[kind]:
            z=Z.index(name);rm=ROOM[kind];H=TALL[kind];m=(own==z)&(lo>5)&(hi-lo<60)&(far>=(2 if rm>200 else 1))&(far<9)&(np.abs(X)<246000)&(np.abs(Y)<246000)&~((np.abs(X+3072)<17000)&(np.abs(Y)<14000));q=np.argwhere(m)
            p=np.stack([X[m],Y[m]],1);k=((np.hypot(p[:,None,0]-T[None,:,0],p[:,None,1]-T[None,:,1])-T[None,:,2]).min(1)>900+rm)&(np.hypot(p[:,None,0]-F[None,:,0],p[:,None,1]-F[None,:,1]).min(1)>700+rm);p,q=p[k],q[k]
            rel=(hi-lo)[q[:,0],q[:,1]];g=np.argsort(rel+r.random(len(rel))*18)[:420];p=p[g];rel=rel[g];best=[]
            for i,x in enumerate(p):
                d=np.hypot(RS[:,0]-x[0],RS[:,2]-x[1]);s=np.flatnonzero((d>900)&(d<11000))
                if len(s)<20: continue
                if len(s)>260: s=r.choice(s,260,False);
                t=np.linspace(.04,.94,30);e=RS[s];gy=float(at(x[:1],x[1:])[0]);hx=e[:,0,None]+(x[0]-e[:,0,None])*t;hz=e[:,2,None]+(x[1]-e[:,2,None])*t;see=((e[:,1,None]+3+(gy+.5*H-e[:,1,None]-3)*t)>at(hx,hz)+7).all(1)
                n_=int(((d>900)&(d<11000)).sum());best.append((see.mean()*min(n_,900)/900.+see.mean()*.6-rel[i]*.010+np.clip(gy-at(x[0]+np.array([-2e3,2e3,0,0]),x[1]+np.array([0,0,-2e3,2e3])).mean(),-60,120)*.0022,i,see.mean(),n_))
            best.sort(reverse=True);done=None
            a=(np.arange(9)-4)*70.;gx,gz=[v.ravel() for v in np.meshgrid(a,a)];an=np.arange(16)*np.pi/8;ox=np.concatenate([[0],np.sin(an)*rm*.35,np.sin(an)*rm*.7,np.sin(an)*rm]);oz=np.concatenate([[0],np.cos(an)*rm*.35,np.cos(an)*rm*.7,np.cos(an)*rm]);B_=p[[v[1] for v in best[:14]]];DD=ask(B_[:,0,None,None]+gx[:,None]+ox,B_[:,1,None,None]+gz[:,None]+oz,2.)
            for (sc,i,see,n_),D in zip(best[:14],DD): # look closer: the most level place within reach, then somewhere beside the road to look from
                x=p[i];rl=D.max(1)-D.min(1)
                nr=np.array([np.hypot(R[:,0]-x[0]-u,R[:,2]-x[1]-v).min() for u,v in zip(gx,gz)]);rl=rl+np.where(nr<rm*.75+70,500,0)+np.where(D.min(1)<4,500,0);j=int(rl.argmin())
                if done is None or rl[j]-sc*22<done[0]: done=(rl[j]-sc*22,x[0]+gx[j],x[1]+gz[j],float(np.percentile(D[j],45)),rl[j],see,n_)
            _,x,y,gy,rl,see,n_=done
            d=np.hypot(R[:,0]-x,R[:,2]-y);s=np.flatnonzero((d>1500)&(d<4600)&(np.arange(len(R))%3==0));s=s[(np.hypot(R[s][:,None,0]-T[None,:,0],R[s][:,None,2]-T[None,:,1])-T[None,:,2]).min(1)>150];s=s if len(s)<500 else r.choice(s,500,False);e=R[s];t=np.linspace(.01,.95,60);hx=e[:,0,None]+(x-e[:,0,None])*t;hz=e[:,2,None]+(y-e[:,2,None])*t;gl=ask(hx,hz,8.)
            up=np.array([.16,.35,.6,.85]);vis=np.stack([((e[:,1,None]+4+(gy+u*H-e[:,1,None]-4)*t)>gl+3).all(1) for u in up],1).sum(1);fall=np.clip((e[:,1]-gl[:,8:24].mean(1)),-10,60);sc=vis*30+fall-np.abs(d[s]-2700)*.012;o=np.argsort(-sc)[:40]
            # beside the road, on the side towards it, on level ground
            bs=None;o=o[:12];U=np.array([x,y])-R[s[o]][:,[0,2]];U/=np.hypot(*U.T)[:,None];CC=R[s[o]][:,None,[0,2]]+U[:,None]*np.array([11,14,18,23.])[None,:,None];a=np.arange(8)*np.pi/4;DD=ask(CC[:,:,:1]+np.concatenate([[0],np.sin(a)*5]),CC[:,:,1:]+np.concatenate([[0],np.cos(a)*5]),2.)
            for i,cc,D in zip(o,CC,DD):
                k=s[i];u=np.array([x-R[k,0],y-R[k,2]]);u/=np.hypot(*u);dr=np.array([np.hypot(R[:,0]-q_[0],R[:,2]-q_[1]).min() for q_ in cc]);v=(D.max(1)-D.min(1))+np.where(dr<9.5,99,0)+np.abs(D.mean(1)-R[k,1])*.5-sc[i]*.08;j=int(v.argmin())
                if bs is None or v[j]<bs[0]: bs=(v[j],cc[j,0],cc[j,1],D[j].mean(),vis[i],d[k])
            lx,lz,ly=bs[1:4];yaw=np.arctan2(lx-x,lz-y);out.append([kind,0,*(round(float(v),1) for v in(x,y)),round(float(yaw),3),round(gy,2),rm,round(float(lx),1),round(float(lz),1),round(float(ly),2),round(float(np.arctan2(x-lx,y-lz)),3)])
            tick('%-8s %-20s relief %4.1f m, seen from %2.0f%% of %3.0f km of road within 11 km; looked at from %.1f km, %d of 4 heights clear'%(kind,name,rl,see*100,n_*7*.032,bs[5]/1000,bs[4]))
    # four rounds
    A=np.array([[o[2],o[3]] for o in out]);D=np.hypot(A[:,None,0]-A[None,:,0],A[:,None,1]-A[None,:,1]);S=[[k*4+c_ for k in range(8)] for c_ in range(4)];cost=lambda s:sum(D[s[i],s[i-1]] for i in range(8));C_=[cost(s) for s in S];bestS=None;bc=1e12;r=np.random.default_rng(3)
    for it in range(400000):
        tmp=60000*(1-it/400000)**2+1;a=int(r.integers(4))
        if r.random()<.5:
            i,j=r.integers(8,size=2);s=S[a][:];s[i],s[j]=s[j],s[i];n_=cost(s)
            if n_<C_[a] or r.random()<np.exp((C_[a]-n_)/tmp): S[a]=s;C_[a]=n_
        else:
            b_=int(r.integers(4));k=int(r.integers(8))
            if a==b_: continue
            i=next(i for i in range(8) if S[a][i]//4==k);j=next(j for j in range(8) if S[b_][j]//4==k);s=S[a][:];t=S[b_][:];s[i],t[j]=t[j],s[i];x,y=cost(s),cost(t)
            if x+y<C_[a]+C_[b_] or r.random()<np.exp((C_[a]+C_[b_]-x-y)/tmp): S[a],S[b_]=s,t;C_[a],C_[b_]=x,y
        if sum(C_)<bc: bc=sum(C_);bestS=[s[:] for s in S]
    nxt=[0]*32
    for c_,s in enumerate(bestS):
        for i in range(8): out[s[i]][1]=c_;nxt[s[i-1]]=s[i]
        print('round',c_,'%.0f km:'%(cost(s)/1000),' > '.join('%s (%s)'%(out[i][0],IN[out[i][0]][i%4]) for i in s))
    json.dump(dict(at=out,next=nxt),open(GAME+'/world/greats.json','w'),separators=(',',':'))
if __name__=='__main__': bake_greats()
