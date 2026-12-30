"""Bakes the camera tour. Each chapter is a hand-placed path; the solver keeps it off every triangle in the world.
A sample is pushed away from the nearest surface until it has clearance, then the line is smoothed, and round again.
The result is checked independently: no sample closer than MIN metres, and no surface between one sample and the next."""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import json,struct,zlib,math
ORDER='wake king keep hall mere chapel larkspur city mesa jungle frost sea span vile kiln elder'.split()
if os.name=='nt' and '--one' not in sys.argv: # no fork here: six quiet Blenders solve a chapter each (run this with Blender's own python.exe)
    import subprocess,tempfile
    from build import blender
    d=tempfile.mkdtemp();out=GAME+'/world/tour.json';old={c['id']:c for c in json.load(open(out))};ids=[i for i in ORDER if len(sys.argv)<2 or i in sys.argv[1:]];run_=[];todo=list(ids);bad=0;import time
    while todo or run_:
        while todo and len(run_)<int(os.environ.get('JOBS','6')): i=todo.pop(0);run_.append((i,subprocess.Popen([blender(),'-b','--factory-startup','--python-exit-code','3','-P',os.path.abspath(__file__),'--','--one',i,d],stdout=subprocess.DEVNULL,stderr=open(f'{d}/{i}.err','w'))))
        for q in list(run_):
            if q[1].poll() is None: continue
            run_.remove(q)
            if q[1].returncode: bad+=1;print('FAILED',q[0],open(f'{d}/{q[0]}.err').read()[-600:]);continue
            a,rep=json.load(open(f'{d}/{q[0]}.json'));old[q[0]]=a;print(rep,flush=True);bad+=not rep['ok']
        time.sleep(.2)
    json.dump([old[i] for i in ORDER if i in old],open(out,'w'),separators=(',',':'));sys.exit(bool(bad))
import bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from concurrent.futures import ProcessPoolExecutor
D=dict(np.load(CACHE+'/terrain.npz'));W=json.load(open(GAME+'/world/world.json'));IN=np.frombuffer(zlib.decompress(open(GAME+'/world/instances.bin','rb').read()),'f4').reshape(-1,8)
SKIP={'fern','flowers_a','flowers_b','flowers_c','mushrooms','reeds','lily','orchids','kelp','coral_a','coral_b','coral_c','rubbish','heliconia','battlefield','vl_beam','kn_vent'};MIN=.55
H2=np.load(CACHE+'/vile.npz')['h']
def H(x,z):
    west=x<-2048
    if west: x=x-X2
    if west and x>2047: return -35.
    u=np.clip((x+2048)/2-.5,0,N-1.001);v=np.clip((z+2048)/2-.5,0,N-1.001);i,j=int(u),int(v);fx,fz=u-i,v-j;a=H2 if west else D['h'];return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fz)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fz
def glb(n):
    r=open(f'{GAME}/models/{n}.glb','rb').read();l=struct.unpack('<I',r[12:16])[0];j=json.loads(r[20:20+l]);b=r[28+l:];V=[];F=[];o=0
    def acc(i): a=j['accessors'][i];w=j['bufferViews'][a['bufferView']];return np.frombuffer(b,{5126:'f4',5125:'u4'}[a['componentType']],a['count']*(3 if a['type']=='VEC3' else 1),w['byteOffset'])
    for p in j['meshes'][j['nodes'][0]['mesh']]['primitives']: v=acc(p['attributes']['POSITION']).reshape(-1,3);V.append(v);F.append(acc(p['indices']).reshape(-1,3)+o);o+=len(v)
    V=np.concatenate(V);F=np.concatenate(F);return BVHTree.FromPolygons(V.tolist(),F.tolist()),float(np.linalg.norm(V,axis=1).max())
T={}
def tree(n):
    if n not in T: T[n]=glb(n)
    return T[n]
INST=[(W['assets'][g[0]]['name'],k) for g in W['groups'] for k in range(g[1],g[1]+g[2])];INST=[(n,k) for n,k in INST if n not in SKIP];IDX=np.array([k for _,k in INST]);NM=[n for n,_ in INST];XYZ=IN[IDX][:,:3]
RAD={}
def rad(n):
    if n not in RAD:
        r=open(f'{GAME}/models/{n}.glb','rb').read();l=struct.unpack('<I',r[12:16])[0];j=json.loads(r[20:20+l]);m=0.
        for p in j['meshes'][j['nodes'][0]['mesh']]['primitives']: a=j['accessors'][p['attributes']['POSITION']];m=max(m,np.linalg.norm(np.maximum(np.abs(a['min']),np.abs(a['max']))))
        RAD[n]=m
    return RAD[n]
def qmat(q): x,y,z,w=q;return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def near(p,reach,cand):
    """nearest surface to p among candidate instances: distance and unit direction away from it"""
    best=reach;d=None
    for n,k,R,o,s in cand:
        l=R.T@(p-o)/s;q=tree(n)[0].find_nearest(Vector(l),best/s)
        if q[0] is not None: best=q[3]*s;v=R@(l-np.array(q[0]));d=v/(np.linalg.norm(v)+1e-9)
    return best,d
def cands(p,reach):
    m=np.flatnonzero(np.linalg.norm(XYZ-p,axis=1)<RR+reach);return [(NM[i],IDX[i],qmat(IN[IDX[i],3:7].astype(float)),IN[IDX[i],:3].astype(float),float(IN[IDX[i],7])) for i in m]
def crosses(a,b,cand):
    for n,k,R,o,s in cand:
        la,lb=R.T@(a-o)/s,R.T@(b-o)/s;dv=lb-la;L_=np.linalg.norm(dv)
        if L_>1e-6 and tree(n)[0].ray_cast(Vector(la),Vector(dv/L_),L_)[0] is not None: return n
def P(x,z,h,ab=0): return np.array([x,h if ab else max(H(x,z),0)+h,z],float)
def loc(site,dx,dz): x,z,y,_=SITES[site];c,s=np.cos(y),np.sin(y);return x+dx*c+dz*s,z-dx*s+dz*c
_cr=catmull(ROADS['castle'],1.);R_=lambda back,h:P(*_cr[-back],h);col=SITES['colossus'];K=lambda x,y,z:P(-480+x,-800+z,104+y,1);f=lambda s,x,z,h:P(*loc(s,x,z),h);el=lambda a,r,h:P(330+np.cos(a)*r,-190+np.sin(a)*r,H(330,-190)+h,1)
def SP(s,u,h): q=span(s);r=spanframe(s)[:,0];return np.array([q[0]+r[0]*u,q[1]+h,q[2]+r[2]*u])
def CO(a,r,y): a=np.radians(a);return np.array([COIL[0]+np.cos(a)*r,y,COIL[1]+np.sin(a)*r]) # bearing, distance and height at the coil
def _along(name): p=catmull(ROADS2[name],2.);return p,np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
_RD={n:_along(n) for n in('pilgrim','west')}
def _rd(n,d,h): p,s=_RD[n];i=min(int(np.searchsorted(s,d)),len(p)-1);return P(X2+p[i][0],p[i][1],h)
VR=lambda d,h:_rd('pilgrim',d,h);KR=lambda d,h:_rd('west',d,h);HK=H(X2-860,700);D1=(.481,-.877);D3=(-.877,-.481);KH=lambda d,r,h:P(X2-860+d[0]*r,700+d[1]*r,max(HK,H(X2-860+d[0]*r,700+d[1]*r))+h,1);VT=lambda a,r,y:P(X2+THRONE[0]+np.sin(a+1.35)*r,THRONE[1]+np.cos(a+1.35)*r,y,1)
ei=np.array(json.loads(json.dumps([1,1])))
CH=[ # id, title, subtitle, hour, weather, seconds, clearance, waypoints, looks [(from, to, target)]
 dict(id='wake',title='Hearthwood',sub='where the fire is still warm',h=16.7,w='Clear',t=15,c=1.6,p=[P(-168,186,2.),P(-184,160,2.6),P(-203,126,3.),f('gate',0,0,3.6),P(-238,60,6.),P(-268,6,9.),P(-306,-56,11)],look=[(.62,1.1,P(-420,-148,26))]),
 dict(id='king',title='The Kneeling King',sub='forty kings knelt here. one remains.',h=16.7,w='Clear',t=18,c=2.0,p=[f('colossus',-1.5,66,2.4),f('colossus',-1,44,2.6),f('colossus',1,29,4.),f('colossus',17,16,12.),f('colossus',27,-6,22.),f('colossus',16,-32,30.),P(-432,-232,28),P(-440,-300,20),P(-452,-372,24)],look=[(.0,.62,P(col[0],col[1],25))]),
 dict(id='keep',title='Hollowcrown Keep',sub='the gate has not closed in a hundred years',h=17.1,w='Clear',t=21,c=1.4,p=[R_(196,3.4),R_(150,3.2),R_(105,3.2),R_(62,3.2),K(0,3.4,122),K(0,3.3,104),K(0,3.6,86),K(13,6,62),K(26,13,44),K(48,30,30),K(66,52,-6),K(48,78,-60),K(-20,92,-78),K(-78,88,-40)],look=[(.56,.93,K(0,44,-20)),(.93,1.2,P(-380,-300,30))]),
 dict(id='hall',title='The Long Hall',sub='supper is still on the table',h=18.2,w='Clear',t=10,c=.9,p=[K(0,15.3,-3),K(0,15.6,-14),K(.8,16.4,-27),K(-1.2,18.2,-38)],look=[]),
 dict(id='mere',title='Mirrormere',sub='something large sleeps in it',h=7.3,w='Clear',t=22,c=1.7,p=[P(-190,-318,2.4,1),P(-160,-322,2.1,1),P(-126,-330,1.8,1),P(-92,-326,1.9,1),P(-68,-334,3.,1),P(-50,-352,5.5,1),P(-40,-378,10.,1),P(-40,-408,16.,1)],look=[(-.1,1.3,P(-97,-395,16))]),
 dict(id='chapel',title='Chapel of the Last Lantern',sub='one candle for every name they could remember',h=18.6,w='Clear',t=15,c=.95,p=[f('chapel',4,38,3.),f('chapel',1.,24,2.4),f('chapel',0,12.5,2.3),f('chapel',0,4,2.5),f('chapel',0,-3,3.6),f('chapel',.6,-3,9.),f('chapel',2,3,18.),f('chapel',6,12,24.)],look=[(.15,.60,f('chapel',0,-13,3.4)),(.80,1.2,P(1000,330,60))]),
 dict(id='larkspur',title='Larkspur',sub='recycling is on thursdays',h=8.3,w='Clear',t=14,c=1.2,p=[P(424,470,2.4),P(416,530,2.4),P(430,592,2.8),P(446,628,3.2),P(474,656,4.6),P(505,660,9.),P(528,634,13.),P(522,592,17.)],look=[(.74,1.2,P(600,520,9))]),
 dict(id='city',title='Vantage City',sub='population: pending',h=21.4,w='Soft rain',t=24,c=1.8,p=[P(1080,700,5.2),P(1080,600,4.6),P(1080,500,5.6),P(1084,438,6.),P(1120,430,8.),P(1164,428,11.),P(1180,404,18.),P(1180,330,38.),P(1180,254,62.),P(1163,231,74.),P(1108,230,96.),P(1081,248,112.),P(1080,330,140.),P(1080,410,166.)],look=[(.50,.86,P(1130,280,95)),(.86,1.2,P(1230,900,20))]),
 dict(id='mesa',title='Embermesa',sub='where the last king would not lie down',h=16.5,w='Clear',t=21,c=3.,g=2.2,p=[P(790,-440,2.6),P(850,-424,2.8),P(915,-412,3.2),P(960,-424,4.),P(985,-463,4.6),P(1000,-505,5.4),P(1022,-548,26.),P(1030,-590,20.),P(1020,-640,22.),P(985,-700,26.),P(956,-765,20.),P(958,-812,16.),P(990,-845,8.),P(1022,-867,6.)],look=[(0.,.16,P(860,-540,30)),(.60,1.3,P(1064,-893,20))]),
 dict(id='jungle',title='The Verdance',sub='everything here is older than its name',h=9.4,w='Clear',t=18,c=1.3,p=[P(-1192,712,2.2,1),P(-1182,640,2.,1),P(-1180,592,6.,1),P(-1180,566,24,1),P(-1178,544,48,1),P(-1172,508,76,1),P(-1140,474,82,1),P(-1114,450,16),P(-1121,432,9),P(-1126,418,7.)],look=[(.30,1.3,P(-1140,380,26))]),
 dict(id='frost',title='The Frozen Vigil',sub='they are still standing watch',h=7.0,w='Clouds',t=20,c=1.3,p=[P(-692,-1144,13.),P(-698,-1154,8.),P(-704,-1164,4.),P(-711,-1175,2.6),P(-716,-1184,2.6),P(-712,-1191,2.8),P(-705,-1200,3.4),P(-704,-1213,5.),P(-710,-1226,8.),P(-722,-1236,12.)],look=[(-.1,.52,P(-728,-1202,5)),(.70,1.3,P(-728,-1202,4))]),
 dict(id='sea',title='The Shallow Sea',sub='hold your breath',h=13.2,w='Clear',t=33,c=1.0,p=[P(921,1168,-1.6,1),P(927,1188,-3.0,1),P(937,1186,-4.2,1),P(947,1176,-5.,1),P(953,1190,-5.2,1),P(952,1210,-5.4,1),P(949,1228,-5.6,1),P(947,1246,-4.6,1),P(947,1262,-2.2,1),P(948,1277,1.6,1),P(949,1290,4.5,1),P(950,1299,6.5,1)],look=[(-.1,.26,P(908,1206,-4)),(.38,.64,P(947,1290,0.)),(.72,1.3,P(990,1415,9))]),
 dict(id='span',title='The Forsworn Span',sub='it was a promise at one end',h=10.4,w='Clear',t=38,c=1.35,p=[SP(1560,0,4.4),SP(1660,0,4.4),SP(1760,0,4.6),SP(1860,0,5),SP(1952,0,6.5),SP(1973,5,9),SP(1996,17,14),SP(2032,30,12),CO(125,68,144),CO(170,64,124),CO(225,62,102),CO(280,60,82),CO(335,56,62),CO(390,50,44),CO(445,44,30),CO(490,42,20),CO(530,60,15),CO(539,90,12.5),CO(541,120,12),CO(542,165,16),CO(543,225,27),CO(543,300,46)],look=[(.30,.80,P(COIL[0],COIL[1],58,1)),(.80,1.3,P(COIL[0],COIL[1],84,1))]),
 dict(id='vile',title='The Vilemarch',sub='something was invited here',h=13.4,w='Clear',t=25,c=2.2,g=2.4,p=[VR(560,4.5),VR(640,4.5),VR(720,4.6),VR(800,5.),VR(880,5.),VR(960,5.5),VR(1040,6.),VR(1120,6.),VT(.90,150,60),VT(.93,112,60),VT(1.25,92,72),VT(1.9,86,96),VT(2.8,92,124),VT(3.6,110,150)],look=[(.30,.80,P(X2+300,150,112,1)),(.90,1.3,P(X2-860,560,30,1))]),
 dict(id='kiln',title='The Everkiln',sub='the fire that lit all the others',h=13.6,w='Clear',t=25,c=2.0,g=2.4,p=[KR(690,5.),KR(740,4.8),KR(790,4.6),KR(850,4.8),KR(920,5.),KR(1000,5.),KR(1080,5.),KR(1150,5.6),KH(D1,84,7.),KH(D1,52,8.6),KH(D1,36,9),KH((-.28,-.96),33,9.4),KH(D3,36,9.6),KH(D3,52,10),KH(D3,78,20),P(X2-926,604,HK+42,1),P(X2-962,556,HK+66,1),P(X2-990,480,HK+92,1),P(X2-1010,400,HK+112,1)],look=[(.44,.74,P(X2-860,700,HK+13,1)),(.78,.93,P(X2-1007,641,HK+44,1)),(.93,1.3,P(X2-900,-560,190,1))]),
 dict(id='elder',title='Openscape',sub='go anywhere',h=17.66,dr=.024,w='Clear',t=20,c=2.0,p=[el(2.5,22,4),el(3.3,30,7),el(4.3,36,11),el(5.4,42,16),el(6.4,46,17),el(6.93,60,21)],look=[(-.1,1.2,P(330,-190,15))]),
]
def spline(W_,n):
    p=np.vstack([2*W_[0]-W_[1],W_,2*W_[-1]-W_[-2]]);L_=np.r_[0,np.cumsum(np.maximum(np.linalg.norm(np.diff(p,axis=0),axis=1),1e-3)**.5)];o=[]
    for t in np.linspace(L_[1],L_[-2]-1e-6,n):
        i=int(np.searchsorted(L_,t,side='right'))-1;i=min(max(i,1),len(p)-3);P0,P1,P2,P3=p[i-1:i+3];t0,t1,t2,t3=L_[i-1:i+3];A1=(t1-t)/(t1-t0)*P0+(t-t0)/(t1-t0)*P1;A2=(t2-t)/(t2-t1)*P1+(t-t1)/(t2-t1)*P2;A3=(t3-t)/(t3-t2)*P2+(t-t2)/(t3-t2)*P3;B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3;o.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    return np.array(o)
def resample(p,n,w=None):
    d=np.linalg.norm(np.diff(p,axis=0),axis=1);d=d if w is None else d*w;L_=np.r_[0,np.cumsum(d)];t=np.linspace(0,L_[-1],n);return np.stack([np.interp(t,L_,p[:,k]) for k in range(3)],1)
def gsm(a,s):
    k=np.exp(-.5*(np.arange(-3*s,3*s+1)/s)**2);k/=k.sum();q=np.pad(a,((3*s,3*s),(0,0)),'reflect',reflect_type='odd');return np.stack([np.convolve(q[:,i],k,'valid') for i in range(a.shape[1])],1)
RR=None
def solve(c):
    global RR
    if RR is None: u={n:rad(n) for n in set(NM)};RR=np.array([u[n] for n in NM])*IN[IDX][:,7]
    L0=np.linalg.norm(np.diff(np.array(c['p']),axis=0),axis=1).sum();m=int(np.clip(L0/1.6,70,420));p=resample(spline(np.array(c['p']),900),m);home=p.copy();r=c['c'];gmin=c.get('g',1.4);sea=c['id']=='sea'
    for it in range(46):
        if it%9==0: C=[cands(q,r*2+6) for q in p]
        push=np.zeros_like(p);bad=0
        for i in range(m):
            d,n=near(p[i],r,C[i])
            if n is not None and d<r: push[i]+=n*(r-d)*.8;bad+=1
            g=H(p[i,0],p[i,2])+(gmin if not sea else .9)
            if p[i,1]<g: push[i,1]+=g-p[i,1];bad+=1
            if not sea and p[i,1]<1.15 and H(p[i,0],p[i,2])<0: push[i,1]+=1.15-p[i,1]
            if sea and p[i,2]<1256 and p[i,1]>-1.6: push[i,1]+=-1.6-p[i,1]
        p=p+push*(1 if it<40 else .9)
        if it<42: p=gsm(p,2)*.6+p*.4;p+=(home-p)*(.02 if it<30 else 0)
        if not bad and it>12: break
    # time: slower where it is tight
    C=[cands(q,14) for q in p];cl=np.array([min(near(p[i],9.,C[i])[0],(p[i,1]-H(p[i,0],p[i,2]))*1.5) for i in range(m)]);w=1/np.clip(cl/7,.42,1.25);w=gsm(w[:,None],5)[:,0];n=int(c['t']*20)+1;q=resample(p,n,(w[1:]+w[:-1])/2);q=gsm(q,3)
    # look: a second ahead along the path, blended to a named target where one is given
    ah=np.vstack([q,q[-1]+(q[-1]-q[-2])*np.arange(1,41)[:,None]]);fw=np.array([ah[min(i+26,len(ah)-1)]-q[i] for i in range(n)]);fw[:,1]*=.75;fw/=np.linalg.norm(fw,axis=1,keepdims=True);u=np.arange(n)/(n-1)
    for a,b_,tg in c['look']:
        k=smooth(a-.10,a+.10,u)*(1-smooth(b_-.10,b_+.10,u));v=tg-q;v/=np.linalg.norm(v,axis=1,keepdims=True);fw=fw*(1-k[:,None])+v*k[:,None]
    fw=gsm(fw/np.linalg.norm(fw,axis=1,keepdims=True),9);yaw=np.unwrap(np.arctan2(-fw[:,0],-fw[:,2]));pit=np.arctan2(fw[:,1],np.hypot(fw[:,0],fw[:,2]));mv=np.unwrap(np.arctan2(-np.gradient(q[:,0]),-np.gradient(q[:,2])));rate=gsm((np.gradient(mv)*20)[:,None],12)[:,0];sp=np.linalg.norm(np.gradient(q,axis=0),axis=1)*20;roll=np.clip(rate*sp*.0085,-.16,.16)
    C=[cands(x,6) for x in q];cd=[near(q[i],6.,C[i]) for i in range(n)];mc=min(x[0] for x in cd);wi=int(np.argmin([x[0] for x in cd]));hit=[(round(i/20,1),h_) for i in range(n-1) if (h_:=crosses(q[i],q[i+1],C[i]))];gr=min(q[i,1]-H(q[i,0],q[i,2]) for i in range(n))
    wn=min(((near(q[wi],6.,[x])[0],x[0]) for x in C[wi]),default=(0,''))[1]
    return dict(id=c['id'],title=c['title'],sub=c['sub'],hour=c['h'],weather=c['w'],drift=c.get('dr',.01),secs=c['t'],path=[[round(float(x),3) for x in (*q[i],yaw[i],pit[i],roll[i])] for i in range(n)]),dict(id=c['id'],clear=round(mc,2),at=round(wi/20,1),to=wn,ground=round(gr,2),hits=hit[:4],len=round(float(np.linalg.norm(np.diff(q,axis=0),axis=1).sum())),drift=round(float(np.linalg.norm(p-home,axis=1).max()),1),ok=mc>=MIN and gr>.8 and not hit)
if '--one' in sys.argv:
    k=sys.argv.index('--one');json.dump(solve(next(c for c in CH if c['id']==sys.argv[k+1])),open(f'{sys.argv[k+2]}/{sys.argv[k+1]}.json','w'),default=lambda o:o.item())
elif __name__=='__main__':
    want=sys.argv[1:];todo=[c for c in CH if not want or c['id'] in want];out=GAME+'/world/tour.json';old={c['id']:c for c in json.load(open(out))} if os.path.exists(out) else {}
    with ProcessPoolExecutor(4) as ex:
        for a,rep in ex.map(solve,todo): old[a['id']]=a;print(rep)
    json.dump([old[c['id']] for c in CH if c['id'] in old],open(out,'w'),separators=(',',':'))
