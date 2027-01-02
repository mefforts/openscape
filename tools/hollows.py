"""Caves for the wide world: finds a hillside near a road that is deep enough to hold one, and lays a cave into it by recipe.
`python tools/hollows.py find` looks for places (needs GODOT) and writes tools/hollows.json: [name, x, z, floor, way in (degrees), 48x48 heights every 8 m]. cavelist.py takes them in from there;
then caves.sh NAME carves them like any other. A new one is a row in WANT: which country, which recipe, what it is called."""
import os,json,math,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));FILE=HERE+'/hollows.json'
WANT={ # country, recipe, name, what is said of it, where the room lies: how far in, how wide, how high, how far below the door
 'cellar':(4,'ice',"Winter's Cellar",'it has been keeping something cold, and will not say what',(96,36,34,9)),
 'undersky':(25,'sky','The Undersky','look up, and then remember where you are',(112,48,44,13)),
 'beach':(21,'sand','The Borrowed Beach','the sea was never asked about it',(92,36,32,9)),
 'hollow':(28,'green','The Hill With Nothing In It','somebody ought to have checked',(104,44,42,10)),
 'banked':(23,'fire','The Banked Fire','do not blow on it',(108,42,40,12)),
 'vault':(11,'gold',"The Paymaster's Vault",'paid in full, and never collected',(90,34,30,9)),
}
S_=np.array([-30,-18,-8,0,6,12,20,32,48,64.]) # metres in from the door
def find(names):
    from ways import ask,GAME,HALF,tick,collections
    import zlib
    raw=zlib.decompress(open(GAME+'/world/land.bin','rb').read());own=np.frombuffer(raw[512*512*32:],'u1').reshape(512,512)
    J=json.load(open(GAME+'/world/ways.json'));b=zlib.decompress(open(GAME+'/world/ways.bin','rb').read()[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);R=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4);R=R[R[:,3]>0][:,[0,2]]
    W=lambda n_:json.load(open(f'{GAME}/world/{n_}.json'));G=W('greats')['at'];K=W('keep')
    F=np.array([[t['x'],t['q'],t['r']+330] for t in J['towns']]+[[q[2],q[3],330] for n_ in('finds','finds2','stairs') for q in W(n_)]+[[q[1],q[2],560] for q in W('seats')]+[[q[2],q[3],760] for q in G]+[[q[7],q[8],330] for q in G]+[[K['x'],K['z'],1300]]+[[q['x'],q['z'],760] for q in W('places')]+[[q[1],q[2],580] for q in W('vistas')]+[[q[1],q[2],330] for q in W('climbs')])
    z=own[((R[:,1]+HALF)/1024).astype(int).clip(0,511),((R[:,0]+HALF)/1024).astype(int).clip(0,511)];old=json.load(open(FILE,encoding='utf8')) if os.path.exists(FILE) else {};r=np.random.default_rng(97)
    cells=collections.defaultdict(list)
    for p in R: cells[(int(p[0]//512),int(p[1]//512))].append(p)
    def road(X): # how far to the nearest road, from each of these
        o=np.full(len(X),9999.)
        for i,x in enumerate(X):
            q=[p for a in(-1,0,1) for c in(-1,0,1) for p in cells.get((int(x[0]//512)+a,int(x[1]//512)+c),[])]
            if q: o[i]=np.hypot(*(np.array(q)-x).T).min()
        return o
    for n in names:
        zone,_,_,_,(far,wid,high,down)=WANT[n];P=R[z==zone];X=P[r.integers(len(P),size=26000)]+r.normal(size=(26000,2))*420;X=X[~((np.abs(X[:,0]+3072)<19000)&(np.abs(X[:,1])<20000))];X=X[np.concatenate([((np.hypot(X[i:i+2000,None,0]-F[None,:,0],X[i:i+2000,None,1]-F[None,:,1])-F[None,:,2]).min(1)>0) for i in range(0,len(X),2000)])]
        h=ask(X[:,:1]+np.array([0,40,-40,0,0]),X[:,1:]+np.array([0,0,0,40,-40]),8.);g=np.stack([h[:,1]-h[:,2],h[:,3]-h[:,4]],1)/80;s=np.hypot(*g.T);m=(s>.38)&(h[:,0]>5);X,g=X[m],g[m]/s[m,None];tick('%s: %d slopes'%(n,len(X)))
        if not len(X): print('  no hills');continue
        v=np.concatenate([S_,np.arange(far-wid-8,far+wid+9,16)]);side=np.array([-1.,-.5,0,.5,1.])*wid
        A=X[:,None,None,:]+g[:,None,None,:]*v[None,:,None,None]+np.stack([-g[:,1],g[:,0]],1)[:,None,None,:]*side[None,None,:,None];H=np.concatenate([ask(A[i:i+3000,...,0].reshape(-1,len(v)*5),A[i:i+3000,...,1].reshape(-1,len(v)*5),4.) for i in range(0,len(A),3000)]).reshape(len(X),len(v),5)
        y=H[:,3,2];c=H[:,:10,2]-y[:,None];room=(H[:,10:]-y[:,None,None]).min((1,2));cover=room-(high-down) # rock over the roof
        bad=np.where((c[:,0]<-16)|(c[:,1]>1.)|(c[:,4]<2.2)|(c[:,5]<5)|(c[:,6]<9.5)|(c[:,7]<15)|(c[:,8]<19)|((H[:,:3]-y[:,None,None]).max((1,2))>3.)|((H[:,1:3,1]-H[:,1:3,3]).__abs__().max(1)>9),1e5,0)+np.where(cover<8,1e5,0);sc=bad+np.abs(c[:,1]+3)*2+np.abs(cover-22)*.5;o=np.argsort(sc)[:400];o=o[sc[o]<1e4]
        if not len(o): print('  nothing deep enough; best cover %.0f'%cover.max());continue
        d=road(X[o]);k=np.where((d>90),sc[o]+np.abs(d-240)*.03,1e5);i=o[int(k.argmin())];x=np.round(X[i]);a=math.degrees(math.atan2(g[i,0],g[i,1]));mid=np.round((x+g[i]*far*.55)/32)*32;old[n]=dict(at=[int(mid[0]),int(mid[1])],x=float(x[0]-mid[0]),z=float(x[1]-mid[1]),y=round(float(y[i]),1),a=round(a,1),cover=round(float(cover[i])),road=round(float(d[int(k.argmin())])))
        print('  ',n,old[n],'of',int((sc<1e4).sum()),'places');json.dump(old,open(FILE,'w',encoding='utf8'),indent=1)
def trail(): # from the nearest road to the door: a heap of stones every so often, as others have gone before
    from ways import ask,GAME
    import zlib
    J=json.load(open(FILE,encoding='utf8'));b=zlib.decompress(open(GAME+'/world/ways.bin','rb').read()[4:]);n=int(np.frombuffer(b,'<i4',1)[0]);R=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4);k=np.flatnonzero((R[:,3]>0)&(np.roll(R[:,3],-1)>0))[:-1]
    for name,s in J.items():
        q=np.arange(192)*2-191.;np.save(os.path.join(HERE,'hollow_'+name+'.npy'),np.round(ask(*np.meshgrid(s['at'][0]+q,s['at'][1]+q),2.)*20).astype('<i2')) # the land over it
        d=np.array([s['at'][0]+s['x'],s['at'][1]+s['z']]);a=np.radians(s['a']);o=-np.array([np.sin(a),np.cos(a)]);q=k[np.hypot(*(R[k][:,[0,2]]-d).T)<2500]
        P=np.concatenate([R[q][:,[0,2]]*(1-t)+R[q+1][:,[0,2]]*t for t in np.arange(0,1,.1)]);e=P[np.hypot(*(P-d).T).argmin()];L=np.hypot(*(e-d));m=d+o*min(L*.45,90);T=[]
        for i in range(1,max(int(L/24),3)):
            t=i/max(int(L/24),3);p=e*(1-t)**2+2*m*t*(1-t)+d*t*t;v=2*(m-e)*(1-t)+2*(d-m)*t;v=v/np.hypot(*v);T.append([p[0]+v[1]*3.2,p[1]-v[0]*3.2,math.atan2(-v[0],-v[1])])
        T=np.array(T);h=ask(T[:,:1],T[:,1:2],2.)[:,0];s['trail']=[[round(float(x-s['at'][0]),1),round(float(y),2),round(float(z-s['at'][1]),1),round(float(w),2)] for (x,z,w),y in zip(T,h)];print(name,len(T),'heaps over %.0f m'%L,'from',np.round(h[0]),'to',np.round(h[-1]))
    json.dump(J,open(FILE,'w',encoding='utf8'),indent=1)
# ---------------------------------------------------------------- what is laid into it
def hat(n): # the land over it, as caves.ground wants it: metres from `at`
    H=np.load(os.path.join(HERE,'hollow_'+n+'.npy')).astype('f4')/20
    def f(x,z):
        u=np.clip((np.asarray(x)+191.)*.5,0,190.99);v=np.clip((np.asarray(z)+191.)*.5,0,190.99);i=u.astype('i4');j=v.astype('i4');p=u-i;q=v-j;return (H[j,i]*(1-p)+H[j,i+1]*p)*(1-q)+(H[j+1,i]*(1-p)+H[j+1,i+1]*p)*q
    return f
def lay(glows):
    if not os.path.exists(FILE): return {}
    out={}
    for n,s in json.load(open(FILE,encoding='utf8')).items():
        zone,kind,name,sub,(far,wid,high,down)=WANT[n];a=math.radians(s['a']);f=(math.sin(a),math.cos(a));r=np.random.default_rng(sum(map(ord,n)));e=1. if r.random()<.5 else -1.;h=hat(n);y=s['y']
        T=lambda u,v:(round(s['x']+f[0]*v+f[1]*u*e,1),round(s['z']+f[1]*v-f[0]*u*e,1)) # across, in
        P=lambda u,v,dy,w,t:[*[c for c in(T(u,v)[0],round(y+dy,1),T(u,v)[1])],w,t]
        m=P(0,1,0,5.5,9.);ways=[[P(0,-3,-.3,6.,10.),P(0,6,0,5.,8.5),P(6,18,-1,3.6,6.6),P(13,31,-3.2,4.4,8.),P(7,44,-5.5,3.6,7.),P(-2,far-wid+2,-down+3.2,6.,12.),P(0,far-wid*.62,-down+1.2,7.,15.)]]
        c=T(0,far);room=[c[0],y-down,c[1],wid,wid*.88,high,wid*.085] # the great room
        g=T(wid*.62,far+wid*.45);ways.append([P(wid*.72,far-wid*.3,-down+2,3.6,8.),P(wid*1.08,far,-down+5,3.,6.5),P(wid*1.02,far+wid*.42,-down+10,2.8,6.5),P(wid*.66,far+wid*.72,-down+15,3.,6.8),P(wid*.2,far+wid*.70,-down+17.5,4.2,8.)]) # up to a place from which all of it can be seen
        C=dict(name=name,sub=sub,at=s['at'],hat=h,ways=ways,rooms=[room],pools=[],shafts=[],mouths=[[m[0],m[1],m[2],s['a'],5.5,9.,1.35]],rough=1.,blocky=.6,strata=.5,beds=.3,terrace=1.1,dusk=14.,drip=dict(n=3.5,way=.6,seed=int(r.integers(99))),look=5+list(WANT).index(n),style='h_'+kind,zone=zone)
        face=lambda q,w:round(math.atan2(-(w[0]-q[0]),-(w[1]-q[1])),2);b=T(wid*.20-3.,far+wid*.70);b2=T(wid*.20-2.2,far+wid*.70+2.3);X=C['extra']=[('wy_bench',b[0],b[1],y-down+17.5,face(b,c),1.),('cav_lamp',b2[0],b2[1],y-down+17.5,0.,1.)];put=lambda n_,u,v_,k,t=0.,up=2.:X.append((n_,*T(u,far+v_),y-down+up,t,k))
        for i,t in enumerate(s.get('trail',[])): C.setdefault('outside',[]).append(['wy_cairn' if i%3 else 'cav_lamp',t[0],t[1]-.05,t[2],t[3],1.])
        top=float(h(c[0],c[1]));p=T(-wid*.10,far+2);pool=lambda w,d,l=-.9:C['pools'].append([p[0],round(y-down+l,1),p[1],w,w*.8,d])
        sky=lambda w,u=0.,v=0.:C['shafts'].append([*T(u,far+v),w,round(y-down+high*.72,1),round(top+22),.8])
        if kind=='ice': C.update(glow=glows['ice'],strata=.3);pool(wid*.42,5.);sky(4.5,wid*.2,-wid*.1);put('ice_shrine',-wid*.66,-wid*.30,.42,1.);put('cav_blue_c',wid*.5,wid*.3,1.3,2.)
        if kind=='sky': C.update(blocky=.5,drip=dict(n=5.,way=.9,seed=7));pool(wid*.55,7.);put('cav_caps_c',-wid*.72,wid*.16,2.4,.5,6.);put('cav_caps_c',-wid*.60,-wid*.44,1.7,2.5,6.);put('cav_caps_c',wid*.60,wid*.30,1.9,4.,6.)
        if kind=='sand': C.update(strata=.8,beds=.22,blocky=.3,terrace=0.,dusk=26.,drip=dict(n=1.6,way=.3,seed=5));pool(wid*.56,4.5,-.5);sky(wid*.34);put('sc_boat',wid*.50,-wid*.10,.9,1.1);put('camp',-wid*.66,wid*.26,.8,2.)
        if kind=='green': C.update(glow=glows['green'],blocky=.85,strata=.42,beds=.17,dusk=22.,drip=dict(n=2.2,way=.5,seed=8));pool(wid*.40,4.);sky(wid*.30);put('oak_d',-wid*.56,wid*.10,1.25,.6,5.);put('wy_shrine',wid*.48,wid*.28,1.,2.,4.)
        if kind=='fire': C.update(glow=glows['hot'],blocky=.3,strata=.35,beds=.9,dip=0.,flutes=.7,terrace=0.,drip=dict(n=1.6,way=.25,seed=3,fat=1.3));pool(wid*.58,7.);put('rm_anvil',wid*.66,0,1.6,.8,4.)
        if kind=='gold': C.update(blocky=.55,strata=.7,beds=.5,dusk=18.,drip=dict(n=2.,way=.4,seed=2));sky(2.6,-wid*.2,0.);put('rm_table_long',-wid*.2,0,1.3,.4);put('rm_scales',-wid*.05,wid*.12,1.2,.9);[put('rm_chest_open',wid*.34*math.cos(t),wid*.34*math.sin(t),1.3,t*1.7) for t in(0.,1.1,2.4,3.3,4.4,5.3)];[put('ore_gold',wid*.56*math.cos(t),wid*.5*math.sin(t),1.9,t,4.) for t in(.5,1.5,2.7,3.9,5.)]
        out[n]=C
    return out
if __name__=='__main__':
    if sys.argv[1]=='find': find([a for a in sys.argv[2:]] or list(WANT))
    trail()
