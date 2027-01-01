"""The Patchwork: an island of thirty-two squares, one kilometre each, cut from the thirty-two countries of the wide world and sewn together, three kilometres of bridge south of the first island.
It is made of nothing new. zones.py calls lay() for its ground; then, after everything else that writes the wide world's tables:  python tools/patchwork.py
which takes its own rows out of them and puts them in again:
  ways.bin, ways.json   the Thread, one road that winds inwards through every square to the top of the middle one; the bridge; seven small towns, one for each way of building
  finds2.json, climbs.json   a wonder, a landform or a climb for every square
  patchwork.json        the doors: one in every square, and its other side in the country it was cut from
and then the pictures one sees through the doors:  python tools/gatepics.py"""
import os,sys,json,math;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
I0,J0=255,261 # the first square, on the kilometre grid of land.bin
X0,Z0=(I0-256)*1024.,(J0-256)*1024.
G=[[None,'Bellwether Coast','Kingsfold','Goldenmere Downs','Silverbirk',None],
   ['Skerrow Fjords','Thornwick','The Crownlands','Amberwood','Greywater','Last Light'],
   ['Frostmarch','Violet Steppe','Highwinter',"Titan's Steps",'Blossom Vale','Ironmoor'],
   ['Saltglass Flats','Windmother Plateau','Stormcrown','Emberfall','The Hollow Hills','Wraithwood'],
   ['Bonewhite','Ochre Reach','Copperfall Canyons','Cinder Barrens','Glimmerdeep','Duskmire'],
   [None,'Suncradle','Halcyon Shore','Jadewater','Mossgrave Fen',None]]
# how high each lies, how much it rises and falls, how ridged, how rough; a country's own figures are for something a hundred kilometres wide
H={'Bellwether Coast':(16,60,.12,.45),'Kingsfold':(20,44,.03,.30),'Goldenmere Downs':(18,56,.05,.35),'Silverbirk':(22,70,.15,.45),'Skerrow Fjords':(46,190,.75,.70),'Thornwick':(44,80,.18,.50),'The Crownlands':(46,60,.10,.40),'Amberwood':(44,90,.15,.50),'Greywater':(9,40,.10,.45),'Last Light':(54,210,.55,.60),
 'Frostmarch':(18,50,.10,.40),'Violet Steppe':(70,60,.05,.35),'Highwinter':(640,420,.90,.80),"Titan's Steps":(330,260,.35,.45),'Blossom Vale':(40,110,.20,.45),'Ironmoor':(26,70,.10,.55),'Saltglass Flats':(7,6,0,.10),'Windmother Plateau':(130,50,.05,.40),'Stormcrown':(600,520,.92,.85),'Emberfall':(330,340,.70,.75),'The Hollow Hills':(50,120,.02,.35),'Wraithwood':(24,70,.12,.50),
 'Bonewhite':(16,30,0,.10),'Ochre Reach':(60,130,.25,.55),'Copperfall Canyons':(110,210,.45,.60),'Cinder Barrens':(70,90,.10,.55),'Glimmerdeep':(46,140,.40,.50),'Duskmire':(12,40,.05,.35),'Suncradle':(22,46,.03,.35),'Halcyon Shore':(9,26,.02,.30),'Jadewater':(34,150,.35,.55),'Mossgrave Fen':(6,16,0,.30)}
HORN=(1620.,7740.)
SNOW={'Highwinter':330,'Frostmarch':25,'Stormcrown':470,'Skerrow Fjords':260,'Last Light':330}
SQ=[(c,r) for r in range(6) for c in range(6) if G[r][c]]
mid=lambda c,r:(X0+c*1024+512,Z0+r*1024+512)
def lay(Z,W,own,base,amp,rid,rough,step,dune,sd): # called by zones.py, with its maps, before they are written
    nm={z['name']:i for i,z in enumerate(Z)};snow=np.zeros(base.shape)
    for dj in range(-3,9):
        for di in range(-3,9):
            j,i=J0+dj,I0+di;c,r=min(SQ,key=lambda q:(q[0]-di)**2+(q[1]-dj)**2+.01*abs(q[0]-2.5));d=math.hypot(c-di,r-dj);z=nm[G[r][c]];W[:,j,i]=0.;W[z,j,i]=1.;own[j,i]=z;b,a,ri,ro=H[G[r][c]]
            snow[j,i]=SNOW.get(G[r][c],800);step[j,i],dune[j,i]=Z[z]['land'][4:6]
            if d<.5: base[j,i],amp[j,i],rid[j,i],rough[j,i],sd[j,i]=b,a,ri,ro,2.
            else: base[j,i]=[-7,-17,-30,-38][min(int(d-.5),3)];amp[j,i]=12.;rid[j,i]=.1;rough[j,i]=.4
    return snow
# ---------------------------------------------------------------- what stands on it
# the Thread: round the outside sunwise from the bridge, then round the second ring, then over the two fires and up
THREAD=[(1,0),(2,0),(3,0),(4,0),(5,1),(5,2),(5,3),(5,4),(4,5),(3,5),(2,5),(1,5),(0,4),(0,3),(0,2),(0,1),(1,1),(2,1),(3,1),(4,1),(4,2),(4,3),(4,4),(3,4),(2,4),(1,4),(1,3),(1,2),(2,3),(3,3),(3,2),(2,2)]
TOWNS={'Bellwether Coast':('Selvedge',78.),'Ironmoor':('Thimble',58.),'Jadewater':('Silk End',66.),'Bonewhite':('Hem',62.),'Thornwick':('Pincushion',58.),'Cinder Barrens':('Hot Iron',62.),'Windmother Plateau':('Loose Button',60.)}
WONDER={'Bellwether Coast':'bell','Kingsfold':'chess','Goldenmere Downs':'teapot','Silverbirk':'cello','Skerrow Fjords':'whale','Thornwick':'snail','The Crownlands':'carousel','Amberwood':'nest','Greywater':'typewriter','Last Light':'mirror','Frostmarch':'airship','Violet Steppe':'balloonwood','Highwinter':'spindle',"Titan's Steps":'giant','Blossom Vale':'library','Ironmoor':'mask',
 'Saltglass Flats':'orrery','Windmother Plateau':'marionette','Stormcrown':'door','Emberfall':'dragon','The Hollow Hills':'hands','Wraithwood':'door','Bonewhite':'whale','Ochre Reach':'clock','Copperfall Canyons':'giant','Cinder Barrens':'dragon','Glimmerdeep':'hands','Duskmire':'mirror','Suncradle':'orrery','Halcyon Shore':'airship','Jadewater':'library','Mossgrave Fen':'snail'}
CLIMB={'Kingsfold':'needles_moss','Silverbirk':'cleft_white','Skerrow Fjords':'organ_dark','Thornwick':'stump_brown','Amberwood':'cleft_grey','Last Light':'needles_pale','Frostmarch':'needles_white','Blossom Vale':'needles_moss','Saltglass Flats':'needles_white','Emberfall':'organ_burnt','Wraithwood':'stump_bleach','Ochre Reach':'needles_sand','Copperfall Canyons':'needles_red',
 'Glimmerdeep':'organ_teal','Duskmire':'organ_teal','Suncradle':'cleft_sand','Halcyon Shore':'needles_pale','Jadewater':'needles_moss','Mossgrave Fen':'stump_brown',"Titan's Steps":'cleft_grey'}
def main():
    import zlib,heapq,struct,collections
    from ways import ask,GAME,HALF,WAY,tick,CROP
    from climbs import NAMES
    jl=lambda n:json.load(open(f'{GAME}/world/{n}.json'));jd=lambda o,n:json.dump(o,open(f'{GAME}/world/{n}.json','w'),separators=(',',':'));rng=np.random.default_rng(32)
    Z=jl('land')['zones'];nm={z['name']:i for i,z in enumerate(Z)};J=jl('ways');raw=open(GAME+'/world/ways.bin','rb').read();b=zlib.decompress(raw[4:]);n,c=np.frombuffer(b,'<i4',2);P=np.frombuffer(b,'<f4',n*4,16).reshape(-1,4).copy();PC=np.frombuffer(b,'<i4',c*2,16+n*16).reshape(-1,2).copy();climbs=jl('climbs')
    try: was=jl('patchwork')['was']
    except FileNotFoundError: was={}
    if was.get('all')==[len(P),len(PC),len(J['towns']),len(climbs)]: P,PC,J['towns'],climbs=P[:was['own'][0]],PC[:was['own'][1]],J['towns'][:was['own'][2]],climbs[:was['own'][3]] # our own rows, from last time
    own=[len(P),len(PC),len(J['towns']),len(climbs)]
    # the ground, every 16 m
    C=16.;M=448;gx=X0-512+C/2+np.arange(M)*C;gz=Z0-512+C/2+np.arange(M)*C;GX,GZ=np.meshgrid(gx,gz);h=ask(GX,GZ,8.).astype(float);tick('ground');cl=lambda p:(int(np.clip((p[1]-gz[0])/C+.5,0,M-1)),int(np.clip((p[0]-gx[0])/C+.5,0,M-1)))
    hi=lo=h
    for d in((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)): hi=np.maximum(hi,np.roll(h,d,(0,1)));lo=np.minimum(lo,np.roll(h,d,(0,1)))
    rel=hi-lo
    def seat(x,z,r): # how level it is for r metres round
        j,i=cl((x,z));m=int(r//C)+1
        if j-m<0 or i-m<0 or j+m>=M or i+m>=M: return 1e9,0.
        w=h[j-m:j+m+1,i-m:i+m+1];return (1e9 if w.min()<3. else w.max()-w.min()),float(w.mean())
    # a place in the middle of every square for the road to pass, and the towns
    via={};T=[]
    for c_,r_ in SQ:
        mx,mz=mid(c_,r_);name=G[r_][c_];t=TOWNS.get(name);best=(1e9,)
        for dz in range(-340,341,20):
            for dx in range(-340,341,20):
                s,y=seat(mx+dx,mz+dz,t[1]+8 if t else 24.);s=s*(1.6 if t else 1.)+math.hypot(dx,dz)*(.02 if t else .035)
                if s<best[0]: best=(s,mx+dx,mz+dz,y)
        if name=='Highwinter': # the top
            rr=np.hypot(GX-HORN[0],GZ-HORN[1]);w=np.where((rr>260)&(rr<620)&(h>430),h*.10-rel*3.,-1e9);q=np.unravel_index(w.argmax(),w.shape);best=(0,gx[q[1]],gz[q[0]],h[q]) # the shoulder under the horn: the road gives out there
        assert best[0]<1e8,name;via[(c_,r_)]=best[1:]
        if t: T.append(dict(n=t[0],z=nm[name],x=float(round(best[1])),y=round(best[3],2),q=float(round(best[2])),r=t[1],way=WAY[name],main=0,sq=(c_,r_),s=best[0]))
    print('towns',[(t['n'],t['way'],t['y'],round(t['s'],1)) for t in T])
    LAND=(560.,Z0+96.) # where the bridge comes ashore
    k=int(np.argmax([h[cl((560.,z))]>4. for z in np.arange(Z0-500,Z0+700,16)]));LAND=(560.,Z0-500+k*16.)
    for t in T: # its street lies the way the Thread runs through
        k=THREAD.index(t['sq']);a=np.array(LAND if k==0 else via[THREAD[k-1]][:2]);e=np.array(via[THREAD[k+1]][:2]);d=e-a;t['a']=round(float(np.arctan2(*d))%math.pi,4);t['ends']=3
    gate=lambda t,s:np.array([t['x']+math.sin(t['a'])*s*(t['r']+44.),t['q']+math.cos(t['a'])*s*(t['r']+44.)])
    # the way, a leg at a time
    DX=[1,1,0,-1,-1,-1,0,1,2,1,-1,-2,-2,-1,1,2,3,1,-1,-3,-3,-1,1,3];DZ=[0,1,1,1,0,-1,-1,-1,1,2,2,1,-1,-2,-2,-1,1,3,3,1,-1,-3,-3,-1];near=np.zeros((M,M))
    for t in T: near[np.hypot(GX-t['x'],GZ-t['q'])<t['r']+26]=60.
    def leg(a,e,steep):
        a,e=cl(a),cl(e);D={a:0.};F={};Q=[(0.,a)];done=set()
        while Q:
            _,u=heapq.heappop(Q)
            if u==e: break
            if u in done: continue
            done.add(u)
            for dx,dz in zip(DX,DZ):
                v=(u[0]+dz,u[1]+dx)
                if not(1<v[0]<M-2 and 1<v[1]<M-2): continue
                l=C*math.hypot(dx,dz);s=abs(h[v]-h[u])/l;k=1+(s/steep)**2+(max(s-.17,0)*120)+(9. if h[v]<2.5 else 0)+(near[v] if v!=e else 0)+rel[v]*.05;g=D[u]+l*k
                if g<D.get(v,1e18)-1e-6: D[v]=g;F[v]=u;heapq.heappush(Q,(g+math.hypot(v[0]-e[0],v[1]-e[1])*C,v))
        p=[e]
        while p[-1]!=a: p.append(F[p[-1]])
        p=p[::-1]
        for q in p[3:-3]: near[max(q[0]-4,0):q[0]+5,max(q[1]-4,0):q[1]+5]=np.maximum(near[max(q[0]-4,0):q[0]+5,max(q[1]-4,0):q[1]+5],2.5) # it does not run beside itself
        return np.array([[gx[q[1]],gz[q[0]]] for q in p])
    runs=[];cur=[np.array([LAND])];at=np.array(LAND)
    bt={t['sq']:t for t in T}
    for k,sq in enumerate(THREAD):
        t=bt.get(sq);to=np.array(via[sq][:2])
        if t:
            s=1 if np.hypot(*(gate(t,1)-at))<np.hypot(*(gate(t,-1)-at)) else -1;cur.append(leg(at,gate(t,s),.07)[1:]);cur[-1][-1]=gate(t,s);runs.append((np.concatenate(cur),t,s));at=gate(t,-s);cur=[np.array([at])]
        else: cur.append(leg(at,to,.07)[1:]);at=cur[-1][-1]
    runs.append((np.concatenate(cur),None,0));strips=[];worst=[]
    for q,(p,t,s) in enumerate(runs):
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];m=int(L[-1]/12);u=np.linspace(0,L[-1],m+1);p=np.stack([np.interp(u,L,p[:,i]) for i in(0,1)],1)
        for _ in range(14): w=p.copy();w[1:-1]=p[1:-1]*.5+.25*(p[2:]+p[:-2]);p=w
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];m=max(int(round(L[-1]/30)),2);u=np.linspace(0,L[-1],m+1);p=np.stack([np.interp(u,L,p[:,i]) for i in(0,1)],1);g=(ask(p[:,0],p[:,1],2.)+ask(p[:,0]+4,p[:,1],4.)+ask(p[:,0],p[:,1]+4,4.))/3
        y=np.maximum(g,3.6);f=y.copy();fix=np.zeros(m+1,bool);fix[-1]=True;y[-1]=t['y'] if t else g[-1];fix[0]=True;y[0]=runs[q-1][1]['y'] if q else max(g[0],6.);wet=g<1.4;k_=np.ones(m+1)
        for _ in range(60): w=y.copy();w[1:-1]=np.where(fix[1:-1],y[1:-1],(y[2:]+y[:-2])*.36+y[1:-1]*.12+f[1:-1]*.16);y=w
        st=np.hypot(*np.diff(p,axis=0).T)
        for _ in range(3):
            for i in range(1,m): y[i]=min(max(y[i],y[i-1]-.17*st[i-1]),y[i-1]+.17*st[i-1])
            for i in range(m-1,0,-1): y[i]=min(max(y[i],y[i+1]-.17*st[i]),y[i+1]+.17*st[i])
        y=np.maximum(y,3.2);over=(y-g>8.5)|wet;y=np.where(wet,np.maximum(y,6.5),y)
        for i in range(m):
            if over[i] and over[i+1]: k_[i]=-1
        w=np.where(k_>0,2.6,-2.6);w[-1]=0;strips.append(np.stack([p[:,0],y,p[:,1],w],1));worst.append((round(float(np.max(np.abs(np.diff(y))/st)),2),round(float(np.abs(y-g)[k_>0].max()),1),int((k_<0).sum())))
    print('legs: steepest, deepest cut, spans',worst)
    for t in T:
        d=np.array([math.sin(t['a']),math.cos(t['a'])]);R=t['r']+44;p=np.array([[t['x'],t['q']]+d*s for s in(-R,-R*.5,0,R*.5,R)]);strips.append(np.stack([p[:,0],p[:,0]*0+t['y'],p[:,1],np.array([3.6]*4+[0.])],1))
    road=np.concatenate([s[:,[0,2]] for s in strips]);road=np.concatenate([road]+[(s[1:]*.5+s[:-1]*.5)[:,[0,2]] for s in strips]);off=lambda x,z:np.hypot(road[:,0]-x,road[:,1]-z).min()
    # the bridge: seven ways of building, one after another, in a long double bend
    A=np.array([192.,1738.]);E=np.array(LAND);m=int(np.hypot(*(E-A))/31.);u=np.linspace(0,1,m+1);d=(E-A)/np.hypot(*(E-A));p=A+(E-A)*u[:,None]+np.array([-d[1],d[0]])*(np.sin(u*2*np.pi)*np.sin(u*np.pi)*260.)[:,None];y=np.interp(u,[0,1],[11.5,strips[0][0,1]])+np.sin(u*np.pi)**1.0*17.;y[0]=11.5
    w=np.full(m+1,-2.6);w[-1]=0;bridge=np.stack([p[:,0],y,p[:,1],w],1);strips.insert(0,bridge);print('bridge',m,'spans, %.0f m'%np.hypot(*np.diff(p,axis=0).T).sum())
    # fields round the towns that farm
    for t in T:
        t['f']=[];cr=CROP[t['way']].split()
        for _ in range(500):
            if len(t['f'])>=5: break
            an=rng.random()*2*np.pi;L=rng.choice([24.,36.,48.]);w_=rng.choice([8.,10.,12.]);d=t['r']+18+w_+rng.random()*80;a=an+(np.pi/2 if rng.random()<.6 else 0);c0=np.array([t['x']+np.sin(an)*d,t['q']+np.cos(an)*d]);v=np.array([np.sin(a),np.cos(a)]);q=[c0+v*s*L/2+np.array([-v[1],v[0]])*o*w_ for s in(-1,-.5,0,.5,1) for o in(-1,0,1)];H_=[h[cl(x)] for x in q]
            if min(H_)<3.4 or max(H_)-min(H_)>4.5 or min(off(*x) for x in q)<14 or min(np.hypot(x[0]-t['x'],x[1]-t['q']) for x in q)<t['r']+7: continue
            if any(np.hypot(c0[0]-(f[0]+f[3])/2,c0[1]-(f[1]+f[4])/2)<L*.5+w_+32 for f in t['f']): continue
            a_,b_=c0-v*L/2,c0+v*L/2;t['f'].append([round(float(a_[0]),1),round(float(a_[1]),1),round(float(np.mean(H_)),2),round(float(b_[0]),1),round(float(b_[1]),1),float(w_),cr[rng.integers(len(cr))]])
    busy=[(t['x'],t['q'],t['r']+40) for t in T]
    def room(sq,r,lo_,hi_,pull): # the most level place in a square, clear of the road and of whatever is there
        mx,mz=mid(*sq);best=(1e9,)
        for dz in range(-430,431,24):
            for dx in range(-430,431,24):
                x,z=mx+dx,mz+dz;o=off(x,z)
                if o<lo_ or o>hi_ or any(math.hypot(x-q[0],z-q[1])<r+q[2] for q in busy): continue
                s,y_=seat(x,z,r);s+=o*pull
                if s<best[0]: best=(s,x,z,y_)
        if best[0]>1e8: return None
        busy.append((best[1],best[2],r));return best[1:]
    near_road=lambda x,z:road[np.hypot(road[:,0]-x,road[:,1]-z).argmin()]
    FT={}
    for k in set(CLIMB.values()): d_=open(f'{GAME}/models/vi_{k}.glb','rb').read();J_=json.loads(d_[20:20+struct.unpack('<I',d_[12:16])[0]]);FT[k]=[q['translation'] for q in J_['nodes'] if q['name']=='at_foot'][0]
    gates=[];finds=[];ups=[];used=collections.Counter();lack=[]
    for sq in THREAD:
        name=G[sq[1]][sq[0]];i=nm[name];q=room(sq,16,15,60,.12)
        if q: r=near_road(q[0],q[1]);gates.append([i,round(q[0],1),round(q[1],1),q[2],round(math.atan2(r[0]-q[0],r[1]-q[1]),3)])
        else: lack.append('door '+name)
        k=WONDER[name];q=room(sq,26,50,330,.01)
        if q: r=near_road(q[0],q[1]);finds.append([k,(used[k]+int(rng.integers(2))*2)%4,round(q[0],1),round(q[1],1),round(math.atan2(r[0]-q[0],r[1]-q[1])+float(rng.normal())*.2,3),q[2]]);used[k]+=1
        else: lack.append('wonder '+name)
        if name in CLIMB:
            k=CLIMB[name];q=room(sq,62,92,420,.01)
            if q: ups.append([32+NAMES.index(k),round(q[0],1),round(q[1],1),0.,0.,1.])
            else: lack.append('climb '+name)
    q=room((1,0),16,15,70,.05);r=HORN;gates.append([nm['Bellwether Coast'],round(q[0],1),round(q[1],1),q[2],round(math.atan2(r[0]-q[0],r[1]-q[1]),3)]) # and one by the bridge, to where everybody starts
    for L,i in((gates,3),(finds,5)): # to the centimetre
        H_=ask(np.array([[q[1 if L is gates else 2]]*9 for q in L])+np.array([0,8,-8,0,0,6,-6,6,-6.]),np.array([[q[2 if L is gates else 3]]*9 for q in L])+np.array([0,0,0,8,-8,6,6,-6,-6.]),2.)
        for q,x in zip(L,H_): q[i]=round(float(x.mean()),2)
    ry=np.concatenate([s[:,1] for s in strips]);rp=np.concatenate([s[:,[0,2]] for s in strips]) # a door stands on a level with the road it stands by
    for q in gates: k=np.hypot(rp[:,0]-q[1],rp[:,1]-q[2]).argmin();q[3]=round(float(ry[k]+np.clip(q[3]-ry[k],-.8,.8)),2)
    TH=np.linspace(-np.pi,np.pi,36,endpoint=False)
    for o in ups:
        p=FT[NAMES[o[0]-32]];H_=ask(np.array([[o[1]+p[0]*m*np.cos(t)+p[2]*m*np.sin(t) for m in(1.,.93)] for t in TH]),np.array([[o[2]-p[0]*m*np.sin(t)+p[2]*m*np.cos(t) for m in(1.,.93)] for t in TH]),1.);j,i=cl((o[1],o[2]));base=np.percentile(h[j-4:j+5,i-4:i+5],55);c=np.abs(H_.mean(1)-base)+3*np.abs(H_[:,0]-H_[:,1]);k=int(c.argmin());o[3]=round(float(H_[k].mean())+.4,2);o[4]=round(float(TH[k]),3)
    home=gates.pop();more=[[2,-228.,140.,40.5,1.24,'north','The Patchwork',65],home+['down','Where You Began',64]]
    print('doors',len(gates),'wonders',len(finds),'climbs',len(ups),'no room for',lack)
    # the other side of every door: near the landmark of the country it was cut from, looking at it
    S={int(q[0]):q for q in jl('seats')};K=np.concatenate([P[:,[0,2]]]);TW=np.array([[t['x'],t['q'],t['r']] for t in J['towns']]);far=[]
    cand=[];own_=[]
    for g in gates:
        s=S[g[0]]
        for a in np.arange(40)*np.pi/20:
            for d in(70.,95.,125.,160.): cand.append((s[1]+math.sin(a)*(s[4]+d),s[2]+math.cos(a)*(s[4]+d)));own_.append(g[0])
    X=np.array(cand);o8=np.array([[0,0],[9,0],[-9,0],[0,9],[0,-9],[6,6],[-6,-6],[6,-6],[-6,6]]);H_=ask(X[:,:1]+o8[:,0],X[:,1:]+o8[:,1],2.);own_=np.array(own_);to=np.array([S[i][1:3] for i in own_])-X;to/=np.hypot(*to.T)[:,None];AH=ask(X[:,:1]+to[:,:1]*np.array([14.,28,45,62]),X[:,1:]+to[:,1:]*np.array([14.,28,45,62]),2.);near_=[K[(np.abs(K-np.array(S[i][1:3]))<700).all(1)] for i in range(32)]
    for g in gates:
        I=np.flatnonzero(own_==g[0]);s=S[g[0]];best=(1e9,)
        for i in I:
            if H_[i].min()<2.5: continue
            r=near_[g[0]];o=np.hypot(r[:,0]-X[i,0],r[:,1]-X[i,1]).min() if len(r) else 400.
            if o<18 or (np.hypot(TW[:,0]-X[i,0],TW[:,1]-X[i,1])-TW[:,2]).min()<30: continue
            e=np.ptp(H_[i])+abs(H_[i].mean()-s[3])*.12+min(o,300)*.01+np.maximum(AH[i]-H_[i].mean()-np.array([.6,1.2,2.,3.]),0).max()*1.5
            if e<best[0]: best=(e,i)
        i=best[1];far.append([g[0],round(float(X[i,0]),1),round(float(X[i,1]),1),round(float(H_[i].mean()),2),round(math.atan2(s[1]-X[i,0],s[2]-X[i,1]),3)])
    # write it all
    base=len(P);o=base;ch=[]
    for q in strips:
        for i in range(0,len(q)-1,32): e=min(i+33,len(q));ch.append((o+i,e-i))
        o+=len(q)
    P=np.concatenate([P]+strips).astype('<f4');PC=np.concatenate([PC,np.array(ch)]).astype('<i4');B=np.array([[P[a:a+m,0].min(),P[a:a+m,2].min(),P[a:a+m,0].max(),P[a:a+m,2].max()] for a,m in PC],'<f4');grid=[[] for _ in range(4096)]
    for i,(x0,z0,x1,z1) in enumerate(B):
        for zz in range(int((z0-140+HALF)//8192),int((z1+140+HALF)//8192)+1):
            for xx in range(int((x0-140+HALF)//8192),int((x1+140+HALF)//8192)+1): grid[zz*64+xx].append(i)
    offs=np.cumsum([0]+[len(s) for s in grid]).astype('<i4');ids=np.array([i for s in grid for i in s],'<i4');b=np.array([len(P),len(PC),len(ids),0],'<i4').tobytes()+P.tobytes()+PC.tobytes()+B.tobytes()+offs.tobytes()+ids.tobytes();open(GAME+'/world/ways.bin','wb').write(np.array([len(b)],'<i4').tobytes()+zlib.compress(b,9))
    J['towns']+=[{k:v for k,v in t.items() if k not in('sq','s')} for t in T];J['span']=[own[1],sum(1 for a,m in ch if a<base+len(bridge))];jd(J,'ways');jd(climbs+ups,'climbs')
    top=via[(2,2)];jd(dict(was=dict(own=own,all=[len(P),len(PC),len(J['towns']),len(climbs)+len(ups)]),here=gates,there=far,more=more,finds=finds,top=[round(float(v),1) for v in top],shore=[round(float(v),1) for v in LAND],first=[192.,1738.],names=[[G[r][c] for c in range(6)] for r in range(6)],chart=[float(gx[0]-C/2),float(gz[0]-C/2),C*M]),'patchwork')
    print('points',len(P)-base,'of the Thread; %.1f km'%(sum(np.hypot(*np.diff(s[:,[0,2]],axis=0).T).sum() for s in strips)/1000),'top',top)
    from PIL import Image,ImageDraw
    im=Image.fromarray(np.clip(np.where(h[...,None]<0,[40,70,100],np.stack([90+h*.3,110+h*.25,80+h*.3],-1)),0,255).astype('u1')).resize((M*3,M*3));dr=ImageDraw.Draw(im);f=lambda x,z:((x-gx[0])/C*3,(z-gz[0])/C*3)
    # and the chart in the game: every square in its country's colour, as the chart of the wide world has it
    big=np.asarray(Image.open(GAME+'/world/land_map.png').convert('RGBA'),float);Z=json.load(open(GAME+'/world/land.json',encoding='utf8'))['zones'];tint={}
    for z in Z:
        u=int((z['at'][0]+HALF)/(2*HALF)*1024);v=int((z['at'][1]+HALF)/(2*HALF)*1024);b_=big[v-10:v+11,u-10:u+11].reshape(-1,4);b_=b_[b_[:,3]>200];tint[z['name']]=np.median(b_[:,:3],0) if len(b_) else np.array([120.,130.,90.])
    S_=1024;ex=(gx[0]-C/2,gz[0]-C/2,C*M);u=(np.arange(S_)+.5)/S_*M-.5;hi=np.asarray(Image.fromarray(h.astype('<f4')).resize((S_,S_),Image.BICUBIC));px,pz=np.meshgrid(ex[0]+(np.arange(S_)+.5)/S_*ex[2],ex[1]+(np.arange(S_)+.5)/S_*ex[2])
    wob=lambda a,b_:38*np.sin(a*.0061+1.3)*np.sin(b_*.0047)+24*np.sin(a*.013+b_*.009);ci=np.clip(((px+wob(pz,px)-X0)//1024).astype(int),0,5);cj=np.clip(((pz+wob(px,pz)-Z0)//1024).astype(int),0,5);col=np.zeros((S_,S_,3))
    for r in range(6):
        for c_ in range(6):
            n=G[r][c_] or G[r][min(max(c_,1),4)];col[(cj==r)&(ci==c_)]=tint.get(n,np.array([120.,130.,90.]))
    gy_,gx_=np.gradient(hi);sh=np.clip(1.+(-gx_-gy_)*.10,.55,1.5);white=np.clip((hi-330)/120,0,1)[...,None]*.8;seam=((np.diff(ci,axis=1,prepend=ci[:,:1])!=0)|(np.diff(cj,axis=0,prepend=cj[:1])!=0));col=(col*(1-white)+np.array([236.,240.,246.])*white)*sh[...,None];col[seam]*=.55
    al=np.clip(hi*40+128,0,255);Image.fromarray(np.dstack([np.clip(col,0,255),al]).astype('u1'),'RGBA').save(GAME+'/world/patch_map.png')
    for s in strips: dr.line([f(a,b_) for a,b_ in s[:,[0,2]]],fill=(255,240,180),width=3)
    for L,c,a in((gates,(80,220,255),1),(finds,(255,120,220),2),(ups,(255,200,60),1)):
        for q in L: x,z=f(q[a],q[a+1]);dr.ellipse((x-6,z-6,x+6,z+6),fill=c)
    for t in T: x,z=f(t['x'],t['q']);r=t['r']/C*3;dr.ellipse((x-r,z-r,x+r,z+r),outline=(255,80,60),width=3)
    im.save(os.path.dirname(os.path.abspath(__file__))+'/../.cache/patchwork.png')
if __name__=='__main__': main()
