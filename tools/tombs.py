"""Under each of the great ruins: a tomb one can walk into, and halls below it, laid out from the kit (tools/tombkit.py) a different way each time. Run after precincts.py:  python tools/tombs.py   (needs GODOT)
Output: game/world/tombs.json, rows as those of caves.json (read by scripts/caves.gd), with no rock of their own; and `level` and `track` for the ground before the door (read by scripts/surrounds.gd)."""
from surrounds import *
HERE=os.path.dirname(os.path.abspath(__file__))
KITD={n[:-5]:json.load(open(os.path.join(HERE,'.tombkit',n))) for n in os.listdir(os.path.join(HERE,'.tombkit'))} if os.path.isdir(os.path.join(HERE,'.tombkit')) else {}
NAME={'gate':('The Porters','they shut it, and then they stayed'),'oath':('The Witnesses','somebody had to hear it sworn'),'trunk':('The Root Cellar','it was a tree, and these were its cellars'),'stair':('The Landing Below','the stair was always longer than it looked'),'choir':('The Under-Choir','they went on singing down here for a while'),'warden':("The Armourers",'somebody had to dress him'),'obelisk':('The Anchorage','this is what the chains are fast to'),'breach':("The Sappers' Rest",'they got in after all')}
OFF=['','  the Elder','  the Lesser','  the Last']
# how deep a piece may hang at the least, so that none of it comes out of the ground: its roof less ten metres
def turn(x,z,q): # by quarters, as Basis(UP, q*90 degrees)
    c,s=[(1,0),(0,1),(-1,0),(0,-1)][q%4];return x*c+z*s,-x*s+z*c
def room(n,x,y,z,q,m=-.6):
    r=KITD[n]['room'];a=[turn(u,v,q) for u in r[:2] for v in r[4:]];return (x+min(p[0] for p in a)-m,x+max(p[0] for p in a)+m,y+r[2],y+r[3],z+min(p[1] for p in a)-m,z+max(p[1] for p in a)+m)
hit=lambda a,b: a[0]<b[1] and a[1]>b[0] and a[2]<b[3] and a[3]>b[2] and a[4]<b[5] and a[5]>b[4]
def plan(r,main): # one try: pieces end to end, then what can still be hung on the free doors
    P=[('mouth',0,0,0,0)];B=[room('mouth',0,0,0,0)];at=(0,-18,36.2,0);free=[];used=[]
    def put(n,at,q_out,keep=True):
        x,y,z,q=at;k=room(n,x,y,z,q)
        if any(hit(k,b) for b in B[:-1]) or len(B)>1 and hit(room(n,x,y,z,q,-1.),[*B[-1]]) and False: return None
        if k[3]>-2.6: return None
        P.append((n,x,y,z,q));B.append(k);D=KITD[n]['doors'];return [((lambda p:(x+p[0],y+d[1],z+p[1],(q+int(d[3]//90))%4))(turn(d[0],d[2],q))) for d in D]
    way=[]
    for i,n in enumerate(main):
        o=put(n,at,0)
        if o is None: return None
        if not o:
            if i<len(main)-1: return None
            break
        j=0 if len(o)==1 else int(r.choice(3,p=[.36,.28,.36]));
        if i==len(main)-1: free+=[(len(P)-1,e) for e in o];break
        at=o[j];free+=[(len(P)-1,e) for k,e in enumerate(o) if k!=j];used.append(j)
    n_=0
    for f,e in free: # a passage and a room at the end of it; or a wall
        ok=False
        if n_<4 and r.random()<.62:
            end=str(r.choice(['ossuary','shrine']));b0=len(P)
            o=None
            kk=room('pass',*e);others=[b for i,b in enumerate(B) if i!=f]
            if kk[3]<-4 and not any(hit(kk,b) for b in others):
                x,y,z,q=e;dx,dz=turn(0,16,q);k2=room(end,x+dx,y,z+dz,q)
                if k2[3]<-4 and not any(hit(k2,b) for b in B): P.append(('pass',*e));B.append(kk);P.append((end,x+dx,y,z+dz,q));B.append(k2);ok=True;n_+=1
        if not ok: P.append(('plug',*e))
    return P,B,used
CHAIN=dict(gate='cross steps pass well nave cross gulf dome',oath='steps cross well gulf cross nave pass dome',trunk='cross steps well gulf pass dome',stair='steps steps steps cross well nave steps dome',choir='cross steps well nave cross nave pass dome',warden='steps pass steps cross nave well gulf dome',obelisk='steps cross well pass well cross dome',breach='steps cross steps gulf cross nave well dome') # what follows what; deep enough before anything high
DRESS={4:'ice',5:'ice',3:'salt',25:'glow',22:'glow',26:'root',8:'root',20:'root',19:'root',1:'root',23:'hot',24:'hot',18:'gold',11:'gold',16:'gold'}
def front(z,k): # which house stands over the stair, by the country it is in
    return {'ice':'_d','salt':'_c','root':'_b','glow':'_b','hot':'_c','gold':'_c'}.get(DRESS.get(z),('','_e','_d')[k%3]) if k%5!=4 else '_e'
def bake():
    W=lambda n: json.load(open(f'{GAME}/world/{n}.json'));G=W('greats')['at'];PR=[q for q in W('precincts') if not q['mark']];L=W('land');raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512)
    f=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(f[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);R=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4).astype(float);names={os.path.basename(p)[:-4] for p in __import__('glob').glob(GAME+'/models/*.glb')}
    F=np.array([[q[2],q[3],110] for k in('finds','finds2','stairs') for q in W(k)]+[[q[1],q[2],230] for q in W('climbs')]+[[q[7],q[8],60] for q in G]+[[t['x'],t['q'],t['r']+60] for t in W('ways')['towns']],float);V=W('vistas');V=V if isinstance(V,list) else V['at'];F=np.concatenate([F,np.array([[q[1],q[2],44*float(q[5])+60] for q in V])])
    out=[]
    for k,(g,pr) in enumerate(zip(G,PR)):
        r=np.random.default_rng(k*71+9);X,Z,a0,room_=g[2],g[3],g[4],g[6];z=int(own[int((Z+HALF)//1024),int((X+HALF)//1024)])
        # the halls: the longest of a few hundred tries that fit into themselves
        best=None
        ct=0
        for _ in range(6000):
            if ct>40: break
            p=plan(r,CHAIN[g[0]].split())
            if p and p[0][-1][0]!='mouth' and any(q[0]=='dome' for q in p[0]):
                ct+=1
                s=r.random()*3+len(p[2])*0+sum(q[0] in('ossuary','shrine') for q in p[0])*.7+len(set(p[2]))
                if best is None or s>best[0]: best=(s,p)
        P,B,_=best[1];bx=np.array([[b[0],b[1],b[4],b[5],b[3]] for b in B])
        # where: level ground in the country of the ruin, off everything that stands there
        big=np.array([[q[1],q[2],q[7]] for s in pr['parts'] for q in s['put'] if q[0][:3]=='ow_' and q[0]!='ow_paving']);sm=np.array([[q[1],q[2]] for s in pr['parts'] for q in s['put'] if q[0][:3]!='ow_']+[[q[1],q[2]] for q in pr['grow'] if q[0][-2:] in('_a','_b','_d','_e','_f')]);tr=np.array([v for t in pr['track'] for v in t])
        sw=np.array(pr['swell']);lv=np.array(pr['level']) if pr['level'] else np.zeros((0,4));n_=2600
        # before the ruin rather than behind it, within sight of the way in
        t=a0+r.normal(0,.9,n_);d=r.uniform(room_+130,1150,n_);C=np.stack([X+d*np.sin(t),Z+d*np.cos(t)],1);dist=lambda A,e: (np.hypot(C[:,None,0]-A[None,:,0],C[:,None,1]-A[None,:,1])-e).min(1) if len(A) else np.full(len(C),999.)
        near=R[np.hypot(R[:,0]-X,R[:,2]-Z)<2000];FF=F[np.hypot(F[:,0]-X,F[:,1]-Z)<2500]
        ok=(dist(big,big[:,2])>34)&(dist(sm,0)>31)&(dist(sw[:,[0,2]],sw[:,3]*.8)>24)&(dist(lv[:,[0,2]] if len(lv) else lv,lv[:,3] if len(lv) else 0)>44)&(dist(tr[:,[0,2]] if len(tr) else tr,0)>30)
        if len(near): ok&=dist(near[:,[0,2]],0)>44
        if len(FF): ok&=dist(FF[:,:2],FF[:,2])>20
        C,d=C[ok],d[ok];pick=None
        if len(C):
            a8=np.arange(12)*pi/6;q=np.concatenate([[[0,0]]]+[np.stack([np.sin(a8)*e,np.cos(a8)*e],1) for e in(12,24)]);H=ask((C[:,None,0]+q[None,:,0]).ravel(),(C[:,None,1]+q[None,:,1]).ravel(),2.).reshape(len(C),-1);flat=H.max(1)-H.min(1);o=np.argsort(flat+np.abs(d-room_-260)*.006+np.where(H.min(1)<4,99,0))[:60]
            for i in o:
                if H[i].min()<4 or flat[i]>13: continue
                y=float(np.median(H[i]));yt=math.atan2(X-C[i,0],Z-C[i,1]) # it looks away from the ruin: one goes in towards it
                for e in(0,1,2,3): # whichever quarter has land enough over the halls
                    th=yt+e*pi/2 if e else yt;c,s=cos(th),sin(th);org=C[i]-np.array([14*s,14*c]);Q=np.array([[bx[j,0]*(1-u)+bx[j,1]*u,bx[j,2]*(1-v)+bx[j,3]*v,bx[j,4]] for j in range(1,len(bx)) for u in np.linspace(0,1,4) for v in np.linspace(0,1,4)]);w=np.stack([org[0]+Q[:,0]*c+Q[:,1]*s,org[1]-Q[:,0]*s+Q[:,1]*c],1);hh=ask(w[:,0],w[:,1],4.);gap=hh-(y+Q[:,2])
                    if gap.min()>1.2: pick=(y,th,org,float(gap.min()),flat[i]);break
                if pick: break
        if not pick: print(k,g[0],L['zones'][z]['name'],'NOWHERE',len(C));continue
        y,th,org,gap,fl=pick;c,s=cos(th),sin(th);T=lambda x,v: (org[0]+x*c+v*s,org[1]-x*s+v*c);rn=lambda v,n=2: round(float(v),n)
        put=[];ways=[];chests=[]
        kind=DRESS.get(z,'bone');q0=lambda n,x,yy,zz,t,sz=1.: n in names and put.append([n,*[rn(v) for v in(T(x,zz)[0],y+yy,T(x,zz)[1])],rn(t+th,3),sz])
        for n,x,yy,zz,q in P:
            q0('uc_'+n+(front(z,k) if n=='mouth' else ''),x,yy,zz,q*pi/2);loc=lambda u,v: (x+turn(u,v,q)[0],zz+turn(u,v,q)[1])
            def add(m,u,dy,v,t,sz=1.): e=loc(u,v);q0(m,e[0],yy+dy,e[1],q*pi/2+t,sz)
            if n=='shrine': add(*[('rm_chest_open',0,1.05,9,pi,1.3),('wy_bench',0,1.05,9,pi,1.),('rm_globe',0,1.05,9,0,1.2),('rm_lectern',0,1.05,9,pi,1.2)][int(r.integers(4))])
            if n=='dome':
                for t in map(rad,(44,62,118,136,224,316)): add({'ice':'cav_blue_c','glow':'cav_caps_c','root':'cav_roots_c','hot':'cav_gold_c','gold':'ore_gold','salt':'cav_blue_b'}.get(kind,'graves_a'),24.5*sin(t),0,30+24.5*cos(t),t,1.2)
            if n=='dome': add('rm_chest_open',28*sin(rad(338)),20.8,30+28*cos(rad(338)),rad(338)+pi,1.2);add('cav_lamp',28*sin(rad(343)),20.8,30+28*cos(rad(343)),0,1.)
            if n=='gulf':
                add('rm_chest_open',25.2,5.6,36.2,-pi/2,1.1);add('cav_lamp',24.6,5.6,38.6,0,1.)
                for j in range(7): add({'ice':'cav_blue_c','glow':'cav_caps_c','root':'cav_caps_c','hot':'cav_gold_c','gold':'ore_gold','salt':'cav_blue_c'}.get(kind,'cav_caps_b'),(r.uniform(6,23) if j%3 else -r.uniform(17.5,23)),-24,r.uniform(12,31) if j%2 else r.uniform(48,66),r.uniform(0,6),r.uniform(1.2,2.6))
            if n in('nave','cross') and kind!='bone':
                add({'ice':'cav_blue_b','glow':'cav_caps_b','root':'cav_caps_b','hot':'cav_gold_b','gold':'rm_chest_open','salt':'cav_blue_b'}[kind],(13 if n=='nave' else 5.5)*r.choice([-1,1]),0,KITD[n]['room'][5]*.8,r.uniform(0,6),1.)
        # the way through: from the door to the king under the eye, and out of each side room to the nearest hall
        for n,x,yy,zz,q in P:
            pass
        main=[];i=0
        doors=lambda n,x,yy,zz,q: [(x+turn(d[0],d[2],q)[0],yy+d[1],zz+turn(d[0],d[2],q)[1]) for d in KITD[n]['doors']]
        for i,(n,x,yy,zz,q) in enumerate(P):
            if n in('plug',): continue
            nx=P[i+1] if i+1<len(P) else None;D=doors(n,x,yy,zz,q);j=next((j for j,e in enumerate(D) if nx and np.hypot(np.hypot(e[0]-nx[1],e[2]-nx[3]),e[1]-nx[2])<.1),None);Wy=KITD[n]['ways'];order=[KITD[n]['doors'][j][3] if j is not None else 0][0]
            w=Wy[0]
            if j is not None and len(D)==3: w=Wy[{0:1,1:0,2:2}[j]] if n!='dome' else Wy[0]
            if n=='dome': w=Wy[0][:6]
            main+=[[rn(v,1) for v in(T(x+turn(p[0],p[2],q)[0],zz+turn(p[0],p[2],q)[1])[0],y+yy+p[1],T(x+turn(p[0],p[2],q)[0],zz+turn(p[0],p[2],q)[1])[1])]+[3.,8.,0. if p[1]+yy<-4 else .9] for p in w]
            if n=='dome': break
        ways=[main]
        for i,(n,x,yy,zz,q) in enumerate(P):
            if n=='gulf': ways.append([[rn(v,1) for v in(T(x+turn(p[0],p[2],q)[0],zz+turn(p[0],p[2],q)[1])[0],y+yy+p[1],T(x+turn(p[0],p[2],q)[0],zz+turn(p[0],p[2],q)[1])[1])]+[3.,8.,0.] for p in KITD[n]['ways'][1]])
        co=np.array([T(u,v) for b in B for u in b[:2] for v in b[4:]]);lo=[rn(co[:,0].min()),rn(y+min(b[2] for b in B)),rn(co[:,1].min())];hi=[rn(co[:,0].max()),rn(y+12.),rn(co[:,1].max())];holes=[[*map(rn,T(0,v)),r_] for v,r_ in((5.6,4.6),(10.4,5.2),(14.6,4.6))]
        m=T(0,-2);e=T(0,-13);tk=[];yard=[[*T(0,v),5.6 if v<-.5 else 0] for v in(-9,-4,0)];yard=[[rn(a_,1),rn(y-.06),rn(b_,1),w_] for a_,b_,w_ in yard] # nothing grows between the slabs
        if len(tr): # a path from the way in, and lamps along it
            i=int(np.hypot(tr[:,0]-e[0],tr[:,2]-e[1]).argmin());d=np.array([tr[i,0]-e[0],tr[i,2]-e[1]]);l=np.hypot(*d)
            if l<420: p=np.array([np.array(e)+d*u+np.array([d[1],-d[0]])*.10*sin(pi*u) for u in np.linspace(1,0,max(int(l/12),4))]);h=ask(p[:,0],p[:,1],2.);h[-1]=y;h=np.convolve(np.pad(h,2,'edge'),np.ones(5)/5,'valid');h[-1]=y;tk=[[rn(u[0],1),rn(v),rn(u[1],1),1.4] for u,v in zip(p,h)] if h.min()>.8 else []
            if tk: tk[-1][3]=0
        nm,sub=NAME[g[0]]
        out.append(dict(id='tomb%d'%k,tomb=k,name=nm+OFF[int(g[1])].replace('  ',', '),sub=sub,zone=z,size=0,org=[rn(org[0]),rn(y),rn(org[1])],chunks=[],lo=lo,hi=hi,holes=holes,look=11,style='tomb',ways=ways,rooms=[],pools=[],shafts=[],mouths=[[rn(m[0]),rn(y),rn(m[1]),rn(deg(th)),3.2,8.2,1.]],lamps=[],put=put,level=[[rn(T(0,11)[0],1),rn(y-.05),rn(T(0,11)[1],1),25.]],track=yard+tk))
        ln=sum(math.dist(p[:3],q[:3]) for p,q in zip(main[:-1],main[1:]));print('%2d %-8s %-18s %2d pieces %3.0f m to the end, %2.0f deep, %4.1f of rock at the thinnest, slope %.1f, path %d: %s'%(k,g[0],L['zones'][z]['name'],len(P),ln,y-lo[1],gap,fl,len(tk),' '.join(q[0] for q in P if q[0]!='plug')))
    json.dump(out,open(GAME+'/world/tombs.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print(len(out),'of',len(G))
deg=math.degrees;rad=math.radians
if __name__=='__main__': bake()
