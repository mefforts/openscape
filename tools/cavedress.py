"""What stands, hangs and burns in each cave (tools/cavekit.py and pieces of the islands), put where there is floor or roof for it. Runs in the `join` step of caves.py, so a cave need not be carved again.
A style: lamps = metres between the lamps along the ways (0 none); floor = [piece, how many to 100 m of way, smallest and largest, metres it wants from the middle of the way, deepest in daylight it will stand, and how much daylight it needs];
room = the same to 1000 m2 of room; roof = [piece, to 100 m of way, smallest, largest]; extra = [piece, x, z, about what height, yaw, size]; falls = [x, top, z, yaw, half width, spread, drop, throw]."""
from common import np
import caves as K
from cavelist import V
S={
 'way':dict(lamps=38,floor=[('cav_blue_b',4,.5,1.1,2.,.5,0),('cav_caps_b',6,.6,1.3,1.9,.4,0),('rock_a',2,.3,.6,2.2,1,0)],room=[('cav_caps_a',2.4,.7,1.3,0,.5,0),('cav_caps_c',.5,.8,1.1,0,.5,0),('cav_caps_b',3.,.8,1.6,0,.5,0),('cav_blue_a',1.,.7,1.3,0,.5,0)],roof=[('cav_roots_b',3,.6,1.)],cold=[('cav_blue_a',4,.5,1.2),('cav_blue_b',5,.6,1.4),('cav_blue_c',1.6,.7,1.1)],coldz=-1180,
  extra=[('cav_roots_c',102,-1012,None,.4,.8),('wy_bench',36.2,-1028.2,95,-1.45,1.),('cav_lamp',33.4,-1027.4,95,2.,1.),('cav_blue_c',112,-1292,86,1.,1.),('cav_blue_c',72,-1300,86,2.4,1.2)]),
 'slot':dict(lamps=0,floor=[('cav_gold_b',4,.5,1.,1.5,.25,0),('deadtree',1.,.4,.6,1.5,1,.3),('sage',5,.6,1.1,1.5,1,.35),('rock_red',3,.25,.5,1.7,1,0)],room=[('cav_gold_a',9,.7,1.3,0,.9,0),('cav_gold_b',14,.7,1.3,0,.9,0)],roof=[],extra=[('wayshrine_b',1172,-802,80,1.57,.8),('cav_lamp',1160,-797,80,0,1.)]),
 'well':dict(lamps=30,floor=[('fern',16,.7,1.5,1.7,1,.12),('bigleaf',5,.6,1.1,2.2,1,.25),('cav_caps_b',9,.6,1.3,1.8,.35,0),('mushrooms',6,.8,1.5,1.5,.6,0)],room=[('fern',34,1.,2.4,0,1,.1),('bigleaf',16,.8,1.7,0,1,.15),('banana',6,.6,1.,0,1,.2),('heliconia',9,.8,1.4,0,1,.2),('orchids',8,.9,1.5,0,1,.15),('bush',4,.6,1.,0,1,.2),('cav_caps_a',1.3,.6,1.1,0,.6,0),('rock_f',.8,.5,1.,0,1,0),('log',.6,.7,1.,0,1,.1)],roof=[('cav_roots_a',5,.5,1.),('cav_roots_b',6,.6,1.1)],
  rim=[('cav_roots_c',9,.9,1.5),('cav_roots_a',10,.9,1.6)],lilies=12,falls=[[-1144,77,856,1.25,3.4,2.2,71.5,3.5],[-1139,76,848,.75,1.1,.9,70.5,2.5],[-1143,75,868,1.9,.8,.7,69.5,2.]],extra=[('camp',-1098,880,43,2.4,.8),('cav_lamp',-1102,877,43,0,1.)]),
 'kiln':dict(lamps=42,floor=[('ore_ember',3,.5,.9,2.4,.5,0),('kn_shard_0',3,.3,.6,2.6,.8,0),('kn_shard_1',2,.3,.5,2.6,.8,0)],room=[('kn_shard_2',2.,.5,1.,0,1,0),('kn_shard_0',2.5,.6,1.1,0,1,0),('ore_ember',2.,.7,1.2,0,1,0)],roof=[],fire=('hot','lava',3),extra=[('rm_anvil',-7010,-392,139,.6,1.3),('rm_workbench',-7014,-388,139,2.2,1.1),('cav_lamp',-7016,-393,139,0,1.)]),
 'gullet':dict(lamps=0,floor=[('cav_sacs_a',4,.7,1.3,2.2,.6,0),('cav_sacs_b',6,.7,1.3,2.2,.7,0),('vl_bones_1',2,.4,.7,2.4,1,0),('bones',4,.8,1.4,1.9,1,0)],fire=('glim','glim',3),room=[('cav_sacs_a',5,.9,1.6,0,1,0),('vl_bones_2',2,.6,.9,0,1,0)],roof=[('cav_roots_b',0,1,1)],extra=[('cav_lamp',-6064,-520,51,0,1.),('camp',-6070,-504,51,1.2,.8)]),
}
S.update({ # the wide world's (hollows.py): what stands in the middle of each is said there
 'h_ice':dict(lamps=32,floor=[('ice_b',7,.4,1.,2.,.9,0),('cav_blue_b',5,.5,1.1,2.,.6,0)],room=[('cav_blue_a',2.4,.8,1.6,0,1,0),('cav_blue_c',.9,.7,1.3,0,1,0),('ice_a',1.6,.5,1.2,0,1,0),('ice_b',3.,.6,1.3,0,1,0)],roof=[]),
 'h_sky':dict(lamps=44,floor=[('cav_caps_b',13,.6,1.5,1.9,.5,0),('fl_glimmer_b',4,.6,1.,2.2,1,0),('mushrooms',5,.8,1.5,1.5,.8,0)],room=[('cav_caps_a',4.2,.8,1.9,0,1,0),('cav_caps_c',1.3,.8,1.7,0,1,0),('cav_caps_b',6.,.8,1.8,0,1,0),('ore_azure',1.2,.7,1.4,0,1,0),('fl_glimmer_b',2.,.7,1.3,0,1,0)],roof=[('cav_roots_b',4,.6,1.1)]),
 'h_sand':dict(lamps=30,floor=[('rock_b',3,.4,.8,2.2,1,0),('coral_b',3,.4,.8,2.2,1,0)],room=[('palm_a',3.2,.7,1.05,0,1,.12),('palm_b',2.4,.6,.9,0,1,.12),('bigleaf',6,.7,1.3,0,1,.12),('fern',9,.9,1.8,0,1,.1),('coral_a',2.5,.6,1.1,0,1,0),('coral_c',2.,.6,1.1,0,1,0),('fl_halcyon_b',1.2,.7,1.1,0,1,0)],roof=[],rim=[('cav_roots_c',8,.7,1.2),('cav_roots_a',9,.8,1.4)]),
 'h_green':dict(lamps=30,floor=[('fern',16,.8,1.6,1.7,1,.10),('mushrooms',8,.8,1.5,1.5,.7,0),('cav_caps_b',5,.6,1.1,1.9,.4,0)],room=[('fern',30,1.,2.2,0,1,.1),('bush',7,.6,1.1,0,1,.15),('bigleaf',5,.8,1.5,0,1,.15),('fl_hollow_b',1.,.7,1.1,0,1,0),('rock_f',1.5,.5,1.,0,1,0),('log',.8,.7,1.,0,1,.1),('mushrooms',7,.9,1.7,0,1,0)],roof=[('cav_roots_a',5,.5,1.),('cav_roots_b',6,.6,1.1)],rim=[('cav_roots_c',9,.9,1.5),('cav_roots_a',10,.9,1.6)],lilies=9),
 'h_fire':dict(lamps=42,floor=[('ore_ember',4,.5,1.,2.4,.6,0),('kn_shard_0',3,.3,.6,2.6,.9,0),('kn_shard_2',3,.3,.6,2.4,.9,0)],room=[('kn_shard_2',2.5,.6,1.2,0,1,0),('kn_shard_0',3.,.7,1.3,0,1,0),('kn_shard_1',.5,.5,.9,0,1,0),('ore_ember',2.5,.7,1.4,0,1,0)],roof=[],fire=('hot','lava',3)),
 'h_gold':dict(lamps=26,floor=[('cav_gold_b',7,.5,1.1,1.7,.7,0),('ore_gold',2.5,.5,.9,2.2,.7,0),('rock_red',3,.3,.6,2.,1,0)],room=[('cav_gold_a',5,.8,1.7,0,1,0),('cav_gold_b',8,.7,1.5,0,1,0),('ore_gold',3.,.7,1.4,0,1,0),('rock_red_b',2.,.5,1.,0,1,0)],roof=[])})
_r={}
SOFT_={'fern','bigleaf','banana','heliconia','orchids','bush','sage','sage_b','mushrooms','lily'} # one walks through these
def wide(n): # how far a piece reaches from its middle
    if n in SOFT_: return 0.
    if n not in _r:
        import struct,json;b=open(f'{K.GAME}/models/{n}.glb','rb').read();l=struct.unpack_from('<I',b,12)[0];J=json.loads(b[20:20+l]);m=0.
        for o in J['nodes']:
            if 'mesh' in o and o.get('name','').split('.')[0].split('-')[0] in('mesh','col'):
                for p in J['meshes'][o['mesh']]['primitives']: a=J['accessors'][p['attributes']['POSITION']];m=max(m,float(np.hypot(max(abs(a['min'][0]),abs(a['max'][0])),max(abs(a['min'][2]),abs(a['max'][2])))))
        _r[n]=m
    return _r[n]
def dress(s,q):
    D=dict(S.get(q['style'],{}));D['extra']=D.get('extra',[])+s.C.get('extra',[]);put=list(s.C.get('outside',[]));lamps=[];R=np.random.default_rng(sum(ord(c)*(i+7) for i,c in enumerate(q['id'])));taken=[]
    if q['style'] not in S: return
    far=lambda x,z:min(s._off((x,0,z),a,b) for a,b,_ in s.seg)
    free=lambda x,z,r:all(np.hypot(x-a,z-b)>r+c for a,b,c in taken) and not any(np.hypot((x-p[0])/p[3],(z-p[2])/p[4])<1.03 for p in s.pools)
    def floor(x,z,y,up=6.,down=7.):
        f=K.spot(s,x,z,y,up,down)
        if f is None: return None
        g=[K.spot(s,x+a,z+b,f,1.4,1.6) for a,b in((.8,0),(-.8,0),(0,.8),(0,-.8))];g=[v for v in g if v is not None];return f if len(g)>=3 and max(g)-min(g)<1.1 else None
    def roof(x,z,y):
        ys=np.arange(y+1.5,y+75,.25);a=s.air(np.full(ys.shape,x),ys,np.full(ys.shape,z))[0];i=np.argmax(a>0);return float(ys[i]) if a[i]>0 and a[0]<0 and ys[i]<K.ground(s.C,np.array([x]),np.array([z]))[0]-1 else None
    def add(n,x,y,z,a,k,r=1.): put.append([n,round(float(x),2),round(float(y),2),round(float(z),2),round(float(a),2),round(float(k),2)]);taken.append((x,z,r))
    size=lambda a,b:a+(b-a)*R.uniform()**1.6
    for n,x,z,y,a,k in D.get('extra',[]):
        if y is None: y=roof(x,z,s.rooms[0][1]+8) or s.shafts[0][3]+8;add(n,x,y,z,a,k);continue
        f=K.spot(s,x,z,y,5.,8.)
        if f is None: print('   no floor for',n,x,z);continue
        add(n,x,f-.03,z,a,k,1.6)
    day=lambda x,y,z:min([1.]+[1.]) if False else _day(q,x,y,z)
    for wi,w in enumerate(s.ways):
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(w[:,:3],axis=0),axis=1))];T=L[-1];at=lambda l:np.array([np.interp(l,L,w[:,i]) for i in range(5)])
        def side(l,e): c=at(l);d=at(min(l+1,T))-at(max(l-1,0));n_=np.array([d[2],-d[0]])/(np.hypot(d[0],d[2])+1e-6);return c,c[0]+n_[0]*e,c[2]+n_[1]*e
        if D.get('lamps'):
            e=1;l=5.
            while l<T-3:
                for t in(.78,.68,.9,.58):
                    c,x,z=side(l,e*t*c_w(at(l)));f=floor(x,z,c[1]+1)
                    if f is not None and abs(f-c[1])<1.6 and free(x,z,.4): add('cav_lamp',x,f-.05,z,R.uniform(0,6.28),1.,.6);e=-e;break
                l+=D['lamps']
        cold=lambda z:'coldz' in D and z<D['coldz']
        for n,m,a,b,off,most,least in(D['floor']):
            for _ in range(R.poisson(m*T/100.)*3):
                if _%3 and _>m*T/30.: continue
                l=R.uniform(3,T-3);c=at(l);e=R.choice([-1,1])*R.uniform(.55,1.05)*c_w(c);c,x,z=side(l,e);dd=day(c[0],c[1]+1.5,c[2]);k=size(a,b)
                if abs(e)<off or dd>most or dd<least or not free(x,z,.5*k) or far(x,z)<max(off*.9,wide(n)*k+.75) or(cold(z) and n.startswith('cav_caps')): continue
                f=floor(x,z,c[1]+1)
                if f is not None and abs(f-c[1])<2.2: add(n,x,f-.06*k,z,R.uniform(0,6.28),k,.6*k)
        for n,m,a,b in D.get('cold',[]):
            for _ in range(int(m*T/100.)*2):
                l=R.uniform(6,T-6);c=at(l)
                if not cold(c[2]): continue
                c,x,z=side(l,R.choice([-1,1])*R.uniform(.7,1.1)*c_w(c));f=floor(x,z,c[1]+1);k=size(a,b)
                if f is not None and abs(f-c[1])<2.4 and far(x,z)>max(2.3,wide(n)*k+.75) and free(x,z,1.2*k): add(n,x,f-.1,z,R.uniform(0,6.28),k,1.3*k)
        for n,m,a,b in D['roof']:
            for _ in range(R.poisson(m*T/100.)):
                c,x,z=side(R.uniform(4,T-4),R.uniform(-.5,.5)*3);y=roof(x,z,c[1])
                if y is not None and y-c[1]>4. and min(np.hypot(x-q_[0],z-q_[2]) for q_ in s.C['mouths'])>24: k=min(size(a,b),(y-c[1]-2.8)/5.); put.append([n,round(x,2),round(y+.1,2),round(z,2),round(R.uniform(0,6.28),2),round(max(k,.3),2)])
    for r in s.rooms:
        area=np.pi*r[3]*r[4]/1000.
        for n,m,a,b,off,most,least in D['room']:
            for _ in range(int(m*area*2+2)):
                t=R.uniform(0,6.283);u=R.uniform(.25,.98);x=r[0]+np.cos(t)*u*r[3];z=r[2]+np.sin(t)*u*r[4];k=size(a,b)
                if n.startswith('cav_caps') and r[2]<D.get('coldz',-1e9): continue
                if not free(x,z,.9*k) or far(x,z)<max(2.2,wide(n)*k+1.): continue
                f=floor(x,z,r[1]+3,12.,8.)
                if f is None: continue
                dd=day(x,f+1.5,z)
                if least<=dd<=most: add(n,x,f-.06*k,z,R.uniform(0,6.28),k,1.1*k)
        if 'cold' in D and r[2]<D.get('coldz',-1e9):
            for n,m,a,b in D['cold']:
                for _ in range(int(m*area*4)): t=R.uniform(0,6.283);u=R.uniform(.5,.98);x=r[0]+np.cos(t)*u*r[3];z=r[2]+np.sin(t)*u*r[4];k=size(a,b);f=floor(x,z,r[1]+3,10.,8.) if free(x,z,1.2*k) and far(x,z)>max(2.6,wide(n)*k+1.) else None;f is not None and add(n,x,f-.1,z,R.uniform(0,6.28),k,1.3*k)
    for n,m,a,b in D.get('rim',[]): # round the edge of the gap in the roof
        r=s.shafts[0]
        for i in range(m):
            t=(i+R.uniform(0,.7))/m*6.283
            for u in np.arange(.9,1.8,.06): # outward until there is rock overhead
                x=r[0]+np.cos(t)*u*r[2];z=r[1]+np.sin(t)*u*r[2];y=roof(x,z,s.rooms[0][1]+6)
                if y is not None: put.append([n,round(float(x),2),round(y+.2,2),round(float(z),2),round(float(-t+1.571),2),round(size(a,b),2)]);break
    for p in s.pools[:1] if D.get('lilies') else []:
        for _ in range(D['lilies']): t=R.uniform(0,6.28);u=R.uniform(.45,.9);put.append(['lily',round(p[0]+np.cos(t)*u*p[3],2),round(p[1]+.02,2),round(p[2]+np.sin(t)*u*p[4],2),round(R.uniform(0,6.28),2),round(R.uniform(.7,1.3),2)])
    if D.get('fire'): # where it is still hot
        for w in s.ways:
            for c in w[1::D['fire'][2]]:
                if _day(q,c[0],c[1]+1.5,c[2])<.25: lamps.append([round(float(c[0]),1),round(float(c[1]+1.6),1),round(float(c[2]),1),D['fire'][0]])
        for p in s.pools: lamps+=[[p[0]+np.cos(t)*p[3]*.6,p[1]+4,p[2]+np.sin(t)*p[4]*.6,D['fire'][1]] for t in np.arange(3)/3*6.283]
    q['put']=put;q['lamps']=[[round(float(v),1) for v in l[:3]]+[l[3]] for l in lamps];q['falls']=D.get('falls',[]);import collections;print('   ',q['id'],'holds',len(put),dict(collections.Counter(p[0] for p in put)),len(lamps),'lights')
def c_w(c): return c[3]
def _day(q,x,y,z): # as Caves.day
    b=1e9;d=0.
    for r in q['rooms']:
        if np.hypot((x-r[0])/r[3],(z-r[2])/r[4])<.9 and r[1]-6<y<r[1]+r[5]: return r[-1]
    for w in q['ways']:
        for n in w:
            l=(n[0]-x)**2+(n[1]+1.5-y)**2+(n[2]-z)**2
            if l<b: b=l;d=n[5]
    return d
