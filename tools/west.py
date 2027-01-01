"""Places everything beyond the castle's west wall: the Forsworn Span, the Vilemarch and the Everkiln. layout.py calls place() with its own tables; dice and heights here are separate, so nothing on the first island moves."""
from common import *
import json,zlib
V=dict(np.load(CACHE+'/vile.npz'));_r=np.random.default_rng(4096)
def smp(a,x,z): # x in the island's own metres
    u=np.clip((np.asarray(x,float)+SIZE/2)/CELL-.5,0,N-1.001);v=np.clip((np.asarray(z,float)+SIZE/2)/CELL-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);fx=u-i;fz=v-j;return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fz)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fz
HW=lambda x,z:smp(V['h'],x,z)
def quatm(m): # rotation matrix (columns) to x y z w
    t=np.trace(m)
    if t>0: s=np.sqrt(t+1)*2;return np.array([(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4])
    i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3;s=np.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2;q=np.zeros(4);q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s;return q
def norm2(v): return v/(np.hypot(*v)+1e-9)
def place(asset,I):
    def raw(n,p,q,s=1.): I[n].append(np.array([[*p,*q,s]],float))
    def yaw(a): return (0.,np.sin(a/2),0.,np.cos(a/2))
    # ---- the bridge
    PARTS=['span_h_0','span_h_1','span_hc_0','span_hc_1','span_m_0','span_m_1','span_m_2','span_m_3','span_fc_0','span_fc_1','span_f_0','span_f_1','span_f_2']
    for n in PARTS: asset(n,1,4200,300,col='mesh')
    asset('span_coil',1,9000,650,col='mesh')
    asset('span_pier',1,3600,420,col='mesh');asset('span_claw',1,4200,420,col='mesh');asset('span_gate',1,2600,col='mesh')
    for n in PARTS+['span_pier','span_claw','span_gate','span_coil']: I[n]=[]
    for n in I: # the crags that hold up the castle rock give way where the bridge springs from it
        if n.startswith('bluff'): I[n]=[a[~((a[:,0]>-645)&(a[:,0]<-596)&(np.abs(a[:,2]+800)<17))] for a in (np.atleast_2d(q) for q in I[n])]
    raw('span_gate',(-600.,104.05,-800.),yaw(0.))
    def rigid(n,s0,s1,mirror=False): # a straight length laid on the chord between two points of the line
        a,b=span(s0),span(s1);f=(b-a)[:3];L=np.linalg.norm(f);f/=L;w=np.radians((a[3]+b[3])/2);r=np.cross(f,[0,1.,0]);r/=np.linalg.norm(r);u=np.cross(r,f);r,u=r*np.cos(w)+u*np.sin(w),u*np.cos(w)-r*np.sin(w);raw(n,a[:3],quatm(np.stack([f,u,r],1)),L/SPAN_M)
    for k in range(21): rigid(f'span_h_{k%2}',16+k*96.,16+(k+1)*96.);rigid(f'span_f_{(k*2+k//3)%3}',S_OUT+k*96.,S_OUT+(k+1)*96.)
    for k in range(14): raw(f'span_hc_{k%2}',span(S_DOWN+k*96.)[:3],yaw(-2*np.pi*k/7));raw(f'span_fc_{k%2}',span(S_UP+k*96.)[:3],yaw(2*np.pi*k/7))
    for k,a in enumerate((0,88,168,248)): raw(f'span_m_{k}',span(S_LOW+a)[:3],(0,0,0,1.))
    raw('span_coil',(COIL[0],0.,COIL[1]),yaw(0.))
    for k in range(1,21): p=span(16+k*96.);f=spanframe(16+k*96.)[:,2];raw('span_pier',p[:3],yaw(np.arctan2(-f[2],f[0])))
    for s in np.arange(S_OUT+192,SPAN_L-100,192.): p=span(s);f=spanframe(s)[:,2];raw('span_claw',p[:3],yaw(np.arctan2(-f[2],f[0])))
    json.dump([[round(float(v),2) for v in span(s)[:3]] for s in np.arange(0,SPAN_L+1,8.)],open(GAME+'/world/span.json','w')) # for the ride the checks take
    # ---- the Vilemarch and the Everkiln. From here on x is the island's own
    def add(n,cell,view,far=0,col='mesh',**k):
        for q in([n] if isinstance(n,str) else n): asset(q,cell,view,far,col=col,**k);I[q]=[]
    fam=lambda n,c: [f'{n}_{i}' for i in range(c)]
    def at(n,x,z,yaw_=0.,s=1.,y=None,sink=0.): raw(n,(x+X2,(float(HW(x,z)) if y is None else y)-sink*s,z),yaw(yaw_),s)
    low=lambda x,z,r: float(min(HW(x+np.cos(t)*r,z+np.sin(t)*r) for t in np.arange(8)*.785))
    add('vl_gate',1,3600,300);add('vl_throne',1,9000,520);add('vl_forge',1,2600,260);add(fam('vl_tower',3),1,3600,240);add(fam('vl_wall',2),1,2200,240);add(fam('vl_portal',2),1,1800);add('vl_engine',1,900);add('vl_pylon',1,1400);add(['vl_brazier','vl_banner'],128,420);add(fam('vl_bones',4),1,1500);add(fam('vl_float',3),1,3600)
    add(fam('vl_spikes',4),192,900);add(fam('vl_crystal',3),192,650,shadow=0);add(fam('vl_thorn',3),192,600);add(fam('vl_tree',2),192,900)
    add('kn_gate',1,3000);add('kn_hall',1,3600,360);add('kn_smith',1,4200,420);add('kn_anvil',1,2600,300);add('kn_circle',1,2000);add('kn_shrine',1,2600,300);add('kn_bowl',128,480);add('kn_vent',192,700);add(['kn_column_1','kn_column_3'],256,1900,260);add(['kn_column_0','kn_column_2'],192,900);add(fam('kn_shard',3),192,800);add(fam('kn_tree',3),192,1000)
    S=SITES2;face_=lambda dx,dz: float(np.arctan2(dx,dz))
    at('vl_gate',1530,-800,0.,1.,y=low(1530,-800,12)-.6)
    at('vl_throne',*THRONE,face_(72,-58),1.,y=THRONE_Y);add('vl_beam',1,9000,col='',shadow=0);at('vl_beam',*THRONE,0.,1.,y=THRONE_Y)
    for x,z,k,s in((1496,-846,0,.8),(1500,-752,0,.8),(690,-262,2,1.),(748,-150,0,1.05),(1140,-905,1,1.),(905,-1090,0,.95),(1310,300,2,1.15),(1225,285,2,.8),(1262,180,2,.95),(-470,250,1,.9),(-460,405,0,.8),(480,300,1,.9),(120,20,0,1.),(150,300,2,.85),(452,-20,1,.9),(690,1050,0,.9),(860,900,1,.9),(1190,-560,0,1.),(960,-300,1,.9)): at(f'vl_tower_{k}',x,z,_r.random()*6.28,s,y=low(x,z,8)-1.)
    for x0,z0,x1,z1 in((735,-165,812,-88),(655,-215,600,-300),(1090,-1090,1180,-1010),(905,-1050,880,-960),(1496,-770,1430,-735),(1490,-832,1424,-862)): # curtains of black glass
        L=np.hypot(x1-x0,z1-z0);n=max(1,round(L/23));w=face_(-(z1-z0),x1-x0) # local x along the wall
        for i in range(n): t=(i+.5)/n;x,z=x0+(x1-x0)*t,z0+(z1-z0)*t;at(f'vl_wall_{int(_r.random()<.35)}',x,z,float(np.arctan2(-(z1-z0),x1-x0)),1.,y=(low(x,z,9)+float(HW(x,z)))/2-.4)
    def along(name,d0,d1,step,off,fn): # beside a road, side after side
        p=catmull(ROADS2[name],2.);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];k=0
        for s in np.arange(d0,min(d1,d[-1]-6),step):
            i=min(int(np.searchsorted(d,s)),len(p)-2);t=norm2(p[i+1]-p[i])
            for q in((-1,1) if off[1] else ((-1)**k,)): x,z=p[i]+np.array([-t[1],t[0]])*q*off[0];fn(k,q,float(x),float(z),face_(-t[1]*-q,t[0]*-q),face_(*t))
            k+=1
    along('pilgrim',60,2000,52,(8.5,1),lambda k,q,x,z,y,f: at('vl_brazier',x,z,y,1.) if k%2==0 else at('vl_banner',x,z,f,1.))
    along('forge',40,600,60,(8,0),lambda k,q,x,z,y,f: at('vl_brazier',x,z,y,1.));along('south',60,2400,80,(8,0),lambda k,q,x,z,y,f: at('vl_banner' if k%3 else 'vl_brazier',x,z,f,1.))
    along('west',95,330,46,(8.5,1),lambda k,q,x,z,y,f: at('vl_brazier',x,z,y,1.));along('west',400,1000,48,(8.5,1),lambda k,q,x,z,y,f: at('kn_bowl',x,z,y,1.));along('coastw',40,900,64,(8.,0),lambda k,q,x,z,y,f: at('kn_bowl',x,z,y,.9));along('anvil',90,900,64,(8.,0),lambda k,q,x,z,y,f: at('kn_bowl',x,z,y,.9))
    x,z=S['warforge'][:2];at('vl_forge',x-8,z-14,.6);[at('vl_engine',x+a,z+b,c,1.) for a,b,c in((40,26,2.6),(20,44,2.2),(58,2,3.0))];[at('vl_pylon',x+a,z+b,0,.9) for a,b in((-46,18),(-30,-52),(38,-40))]
    x,z=S['gatefield'][:2];at('vl_portal_1',x+4,z+22,np.pi,1.25)
    for k in range(5): t=-.5+k*.78 if k<5 else 0;at('vl_portal_0',x+np.cos(t+2.6)*44,z+np.sin(t+2.6)*44,face_(-np.cos(t+2.6),-np.sin(t+2.6)),1.)
    for t in np.arange(4)*1.5708+.5: at('vl_pylon',x+np.cos(t)*24,z+np.sin(t)*24,t,.85)
    x,z=S['bones'][:2];at('vl_bones_1',x+30,z-18,2.4,1.5);at('vl_bones_0',x-14,z+6,2.1,1.6);at('vl_bones_3',x+12,z+26,.9,1.5)
    for a,b,c,s in((60,20,1.,1.4),(-50,-36,4.,1.8),(-62,30,2.4,1.2),(20,62,5.,1.5),(76,-44,.2,1.1),(-20,-66,3.,1.3)): at('vl_bones_2',x+a,z+b,c,s,sink=1.)
    x,z=S['pit'][:2]
    for t in np.arange(6)*1.0472: at('vl_pylon',x+np.cos(t)*33,z+np.sin(t)*33,t,1.)
    at('vl_crystal_1',x,z,0,4.2,sink=.4)
    for k in range(9): # ground that let go, turning slowly round the light
        t=k*.70+.2;d=170+46*(k%3);at(f'vl_float_{k%3}',THRONE[0]+np.cos(t)*d,THRONE[1]+np.sin(t)*d,t*2,1.+.35*(k%2),y=120.+58*((k*2)%5)+20*(k%2))
    for x,z,y,k,s in((1180,-560,190,1,1.3),(1010,-330,230,0,1.2),(820,380,210,1,1.5),(1330,60,170,2,1.6),(560,820,190,0,1.4),(150,-760,240,1,1.4),(420,-1060,200,2,1.8),(1080,760,180,0,1.),(1590,-1080,120,2,1.4),(1640,-600,150,0,.8)): at(f'vl_float_{k}',x,z,x,s,y=float(y))
    # the burning country
    at('kn_gate',*S['firegate'][:2],0.,1.,y=float(HW(*S['firegate'][:2]))-.4);at('kn_hall',*S['kilnhall'][:2],1.07,1.15,y=float(HW(*S['kilnhall'][:2]))-.2);at('kn_anvil',*S['anvil'][:2],2.2);at('kn_circle',*S['circle'][:2],.3);at('kn_shrine',*S['shrine'][:2],.2)
    lv=np.clip(V['B'][...,3],0,1);c=lv[::8,::8];k_=np.ones((9,9));best=None
    for j in range(5,c.shape[0]-5):
        for i in range(5,c.shape[1]-5):
            x,z=(i*8+.5)*2-2048,(j*8+.5)*2-2048
            if np.hypot(x+KILN[0]*-1,z-KILN[1])<900 or not(-1500<x<-420) or not 120<np.hypot(x-S['kilnhall'][0],z-S['kilnhall'][1])<420: continue
            v=c[j-2:j+3,i-2:i+3].mean()-np.hypot(x-S['kilnhall'][0],z-S['kilnhall'][1])*.0006
            if best is None or v>best[0]: best=(v,x,z)
    x,z=best[1:];sx,sz=x,z;print('the smith sits at',round(x),round(z),round(best[0],2));at('kn_smith',x,z,face_(S["kilnhall"][0]-x,S["kilnhall"][1]-z),1.25,y=1.)
    # stones that tell it: beside a road, a little before the place each one is about
    add(['vl_stele','kn_stele'],1,500,120);T_=[]
    for key,rd_,s_,sd in(('gate','pilgrim',52,1),('watch','pilgrim',420,-1),('throne','pilgrim',1190,1),('forge','forge',210,-1),('cells','south',620,1),('beast','south',1010,1),('doors','south',1330,-1),('border','west',560,1),('hall','west',930,-1),('smith','west',1050,1),('circle','coastw',330,1),('anvil','anvil',330,-1)):
        p=catmull(ROADS2[rd_],2.);d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];i=int(np.clip(np.searchsorted(d,min(s_,d[-1]-30)),1,len(p)-2));t=p[i+1]-p[i-1];t=t/np.hypot(*t);n=np.array([-t[1],t[0]])*sd;q=p[i]+n*5.2;k='kn_stele' if rd_ in('coastw','anvil') or (rd_=='west' and s_>600) else 'vl_stele'
        at(k,*q,face_(*(-n-.55*t)),1.12,y=low(*q,.8)-.05);T_.append([key,round(float(q[0])+X2,1),round(float(q[1]),1)])
    json.dump(T_,open(GAME+'/world/tales.json','w'))
    add('ore_fel',96,280,g='ore');add('ore_heart',96,280,g='ore')
    # what grows, stands and lies about
    rd=(V['road']>.02).astype('f4')
    for q in(1,2,4): rd=np.maximum.reduce([rd]+[np.roll(rd,(a*q,b*q),(0,1)) for a in(-1,0,1) for b in(-1,0,1)])
    KE=[(x,z,R*1.25 if R else 0) for x,z,_,R,_ in S.values()]+[(*THRONE,150),(sx,sz,70)]
    def scat(names,step,prob,s0,s1,sink=.1,free=True,p=None):
        g=np.arange(-1950,1950,step);X,Z=np.meshgrid(g,g);X=(X+(_r.random(X.shape)-.5)*step*.95).ravel();Z=(Z+(_r.random(Z.shape)-.5)*step*.95).ravel();h=HW(X,Z);sl=smp(V['slope'],X,Z);K=smp(V['kiln'],X,Z);A_=[smp(V['A'][...,i],X,Z) for i in range(4)];B_=[smp(V['B'][...,i],X,Z) for i in(0,3)]
        ok=(h>1.5)&(smp(rd,X,Z)<.1)&(_r.random(len(X))<prob(X,Z,h,sl,K,A_,B_))
        for a,b,r in KE: ok&=np.hypot(X-a,Z-b)>r
        n=0
        for x,z in zip(X[ok],Z[ok]): m=names[int(_r.choice(len(names),p=p))];s=s0+(s1-s0)*_r.random()**1.6;at(m,x,z,_r.random()*6.28,s,y=float(min(HW(x+1.2*s,z),HW(x-1.2*s,z),HW(x,z+1.2*s),HW(x,z-1.2*s))),sink=sink);n+=1
        print(names[0],n,end='; ')
    vn=lambda X,Z,sc: .5+.5*np.sin(X/sc+2.1*np.sin(Z/sc*.7))*np.cos(Z/sc*.9+1.7*np.sin(X/sc*.6));dry=lambda B_: (B_[0]<.05)&(B_[1]<.05)
    nearl=lambda X,Z,i,d: np.maximum.reduce([smp(V['B'][...,i],X+a*d,Z+b*d) for a,b in((1,0),(-1,0),(0,1),(0,-1))])
    scat(fam('vl_spikes',4),38,lambda X,Z,h,sl,K,A_,B_: (K<.4)*dry(B_)*(.10+.55*(vn(X,Z,90)>.72))*(sl<.8),.7,1.9,.2,p=[.36,.24,.12,.28])
    scat(fam('vl_crystal',3),26,lambda X,Z,h,sl,K,A_,B_: (K<.5)*dry(B_)*(.30*(nearl(X,Z,0,14)>.4)+.03*(vn(X,Z,60)>.8))*(sl<.7),.6,1.5,.1,p=[.4,.15,.45])
    scat(fam('vl_thorn',3),24,lambda X,Z,h,sl,K,A_,B_: (K<.5)*dry(B_)*(A_[2]>.5)*.34*(sl<.7),.7,1.6,.1)
    scat(fam('vl_tree',2),44,lambda X,Z,h,sl,K,A_,B_: (K<.4)*dry(B_)*(A_[0]>.4)*.34*(sl<.4),.7,1.2,.1)
    scat(['vl_bones_2','vl_bones_3'],150,lambda X,Z,h,sl,K,A_,B_: (K<.4)*dry(B_)*.16*(sl<.4),.5,1.1,.2)
    scat(['kn_column_0','kn_column_1','kn_column_2','kn_column_3'],46,lambda X,Z,h,sl,K,A_,B_: (K>.6)*(.10+.34*(vn(X,Z,110)>.62))*(sl<1.)*(np.hypot(X-KILN[0],Z-KILN[1])>620),.7,1.35,.3,p=[.34,.26,.28,.12])
    scat(fam('kn_shard',3),40,lambda X,Z,h,sl,K,A_,B_: (K>.5)*dry(B_)*(.09+.2*(vn(X+300,Z,80)>.75))*(sl<.9),.6,1.5,.2,p=[.4,.2,.4])
    scat(['kn_vent'],70,lambda X,Z,h,sl,K,A_,B_: (K>.6)*dry(B_)*(.12+.25*(nearl(X,Z,1,24)>.4))*(sl<.35),.6,1.3,.1)
    scat(['ore_fel'],58,lambda X,Z,h,sl,K,A_,B_: (K<.4)*dry(B_)*(sl<.8)*(.05+.22*(nearl(X,Z,0,30)>.3)),.9,1.5,.1);scat(['ore_heart','ore_ember'],58,lambda X,Z,h,sl,K,A_,B_: (K>.6)*dry(B_)*(sl<.8)*(.06+.18*(nearl(X,Z,1,30)>.3)),.9,1.5,.1)
    g_=S['grove'];scat(fam('kn_tree',3),17,lambda X,Z,h,sl,K,A_,B_: dry(B_)*(sl<.6)*(.55*(np.hypot(X-g_[0],Z-g_[1])<230)+.05*(K>.5)*(vn(X,Z+200,100)>.6)),.8,1.35,.1)
    print()

def switches(A):
    """From what distance each thing is drawn in its plain shape: by its size, for everything that is heavy near by and brings a plain shape. What layout.py says holds if it is nearer."""
    import struct
    for n,a in A.items():
        p=GAME+f'/models/{n}.glb'
        if a['imp'] or n.startswith(('castle_','span_','ring','temple')) or not os.path.exists(p): continue
        d=open(p,'rb').read();J=json.loads(d[20:20+struct.unpack('<I',d[12:16])[0]]);T={};big=0.
        for x in J['nodes']:
            if 'mesh' not in x: continue
            P=J['meshes'][x['mesh']]['primitives'];T[x['name']]=sum(J['accessors'][q['indices']]['count']//3 for q in P)
            if x['name']=='mesh': big=max(hi-lo for q in P for lo,hi in zip(J['accessors'][q['attributes']['POSITION']]['min'],J['accessors'][q['attributes']['POSITION']]['max']))
        if 'far' not in T or T.get('mesh',0)+T.get('det',0)<3000: continue
        want=int(min(330,max(50,(2.4 if n.startswith("rampart") else 6.)*big+30)))
        if want<a['view'] and (not a['far'] or a['far']>want): a['far']=want
def write(A,I):
    switches(A)
    json.dump({n:[[round(float(x)+X2,1),round(float(z),1)] for x,z in catmull(q,2.)[::9]]+[[q[-1][0]+X2,q[-1][1]]] for n,q in ROADS2.items()},open(GAME+'/world/roads.json','w')) # for the ride the checks take
    """instances.bin and world.json, for both islands"""
    out=[];groups=[];names=list(A);st=0
    for ai,n in enumerate(names):
        if not I[n]: continue
        a=np.vstack(I[n]).astype('f4');cs=A[n]['cell'];ix=np.arange(len(a)) if cs==1 else (np.floor(a[:,0]/cs)*4096+np.floor(a[:,2]/cs)).astype(int);o=np.argsort(ix,kind='stable');a=a[o];ix=ix[o];b_=np.flatnonzero(np.r_[True,np.diff(ix)!=0,True])
        for s,e in zip(b_[:-1],b_[1:]): groups.append([ai,int(st+s),int(e-s)])
        out.append(a);st+=len(a)
    raw=np.vstack(out);open(GAME+'/world/instances.bin','wb').write(zlib.compress(raw.tobytes(),9))
    import thin;[A[n].update(far=thin.FAR[n]) for n in names if n in thin.FAR and not A[n]['far']];json.dump(dict(assets=[dict(name=n,**A[n]) for n in names],groups=groups,count=len(raw),places=dict(Hearthfire=[float(SPAWN[0]),float(SPAWN[1])],Hollowcrown=[-480,-672],Vantage=[800,330],Larkspur=[520,470],Verdance=[-1050,600],Embermesa=[960,-800],Mirrormere=[-90,-215],Frostspine=[-250,-1240],Vilemarch=[-5468,-420],Everkiln=[-6948,380],Span=[-2604,-800])),open(GAME+'/world/world.json','w'))
    print('instances',len(raw),'groups',len(groups),{n:sum(map(len,I[n])) for n in names if I[n]})
def chart(I): # the map: the eastern half as layout.py drew it, the western half with roads and works inked over the land
    from PIL import Image,ImageDraw
    M_=2048;b=Image.fromarray(np.load(CACHE+'/map_vile.npy')).resize((M_*2,M_*2),Image.BICUBIC);g_=int(GAP/4096*M_*2);w=Image.new('RGB',(M_*4+g_,M_*2));w.paste(b,(0,0));e_=Image.open(CACHE+'/map_east.png').convert('RGB').resize((M_*2,M_*2),Image.BICUBIC);w.paste(e_,(M_*2+g_,0));q_=Image.new('RGB',(2,M_*2));q_.paste(b.convert('RGB').crop((M_*2-3,0,M_*2-2,M_*2)),(0,0));q_.paste(e_.crop((2,0,3,M_*2)),(1,0));w.paste(q_.resize((g_,M_*2),Image.BILINEAR),(M_*2,0));dr=ImageDraw.Draw(w);X=lambda x:(x+6144+GAP)/4096*M_*2;Z=lambda z:(z+2048)/4096*M_*2;ink=(38,28,24)
    for q in ROADS2.values(): p=[(X(x+X2),Z(z)) for x,z in catmull(q,6.)];dr.line(p,fill=ink,width=11);dr.line(p,fill=(168,148,132),width=6)
    L=[(X(p[0]),Z(p[2])) for p in map(span,np.arange(0,SPAN_L+1,8.))];dr.line(L,fill=ink,width=22);n=len(L);[dr.line(L[i:i+2],fill=tuple(int(a*(1-t)+c*t) for a,c in zip((236,220,176),(92,130,60))),width=13) for i in range(n-1) for t in [min(max((i/n-.47)/.06,0),1)]]
    for nm,(x,z,yaw,R,y) in SITES2.items(): r=max(R*.55,16);dr.ellipse([X(x+X2-r),Z(z-r),X(x+X2+r),Z(z+r)],outline=ink,width=7)
    w.resize((M_*2+g_//2,M_),Image.LANCZOS).save(GAME+'/world/map.png')
if __name__=='__main__':
    import pickle;A,I=pickle.load(open(CACHE+'/layout.pkl','rb'))
    def asset(n,cell,view,far=0,imp=0,r=0,col='',g='',shadow=1): A[n]=dict(cell=cell,view=view,far=far,imp=imp,r=r,col=col,g=g,shadow=shadow)
    place(asset,I);write(A,I);chart(I)
