"""Where ships go. Boats keep to rings of open water a little way off a shore, so nothing they pass can be in the way; skyships fly the roads, town to town, above the highest ground between.
-> game/world/lanes.json {sea:[[x,z,radius,kind]], air:[[ax,az,bx,bz,[height x 17]]], moor:[town numbers]}   ~25 s, needs the GPU"""
import sys,json;import ways as W;import numpy as np
from ways import N,C,HALF,ask,shift,GAME,tick
c=(np.arange(N)-N/2)*C+C/2;X,Y=np.meshgrid(c,c);h=ask(X,Y,32.);wet=(h<-6.)&(np.maximum(abs(X),abs(Y))>14000);tick('heights')
deep=np.zeros((N,N),'u1');m=wet.copy();m[0]=m[-1]=0;m[:,0]=m[:,-1]=0
for k in range(1,10): # how many cells of water lie round each cell
    n=m.copy()
    for d in((0,1),(0,-1),(1,0),(-1,0)): n&=shift(m,*d)
    if k%2: # a square step every other time keeps the measure close to round
        for d in((1,1),(1,-1),(-1,1),(-1,-1)): n&=shift(m,*d)
    m=n;deep[m]=k
T=json.load(open(GAME+'/world/ways.json'))['towns'];P=np.array([[t['x'],t['q']] for t in T]);r=np.random.default_rng(31)
j,i=np.nonzero((deep>=2)&(deep<=8));pr=r.random(len(i));near=np.zeros((N//16,N//16),bool)
for x,z in P: a,b=int((z+HALF)//2048),int((x+HALF)//2048);near[max(a-2,0):a+3,max(b-2,0):b+3]=1
pr-=near[j//16,i//16]*2.;o=np.argsort(pr);sea=[];G={}
for q in o: # those by a town first, and none within 2.6 km of another
    x,z=c[i[q]],c[j[q]];g=(int(x//2600),int(z//2600))
    if any((x-u)**2+(z-v)**2<2600**2 for a in(-1,0,1) for b in(-1,0,1) for u,v in G.get((g[0]+a,g[1]+b),())): continue
    G.setdefault(g,[]).append((x,z));R=(deep[j[q],i[q]]-.6)*C*.78;sea.append([int(x),int(z),int(R),int(R>520)])
tick('sea %d, great ones %d'%(len(sea),sum(s[3] for s in sea)))
D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1));E={tuple(sorted((a,int(b)))) for a in range(len(P)) for b in np.argsort(D[a])[1:4] if D[a,b]<60000};E=sorted(E)
k=np.linspace(-.04,1.04,241);A=np.array([P[a] for a,b in E]);B=np.array([P[b] for a,b in E]);h=np.maximum(ask(A[:,0,None]+(B-A)[:,0,None]*k,A[:,1,None]+(B-A)[:,1,None]*k,32.),0);S=[]
for p in h: # above the highest ground near, then smoothed
    q=np.array([p[max(0,v-12):v+13].max() for v in range(241)]);f=np.exp(-.5*(np.arange(-20,21)/8.)**2);q=np.convolve(np.pad(q,20,'edge'),f/f.sum(),'valid');S.append([int(v)+150 for v in q[np.linspace(9,231,17).astype(int)]])
json.dump(dict(sea=sea,air=[[*map(int,a),*map(int,b),s] for a,b,s in zip(A,B,S)],moor=[t['i'] if 'i' in t else n for n,t in enumerate(T) if t['main']]),open(GAME+'/world/lanes.json','w'),separators=(',',':'));tick('air %d'%len(E))
