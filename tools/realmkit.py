"""What the builders of the realms (realm_*.py) share: the hand of great3.py and citymark.py, and a few things of their own. Used by  exec(open('realmkit.py').read())  ; the realms: tools/realms.py"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
exec(open(os.path.join(HERE,'citymark.py'),encoding='utf8').read().split('\nPARTS={')[0].split('"""',2)[2])
site='breach';walk=[];cameras={}
def damp(g,lo=.78,top=8.): # darker at the foot, streaks, and no two stones quite alike
    for d in g.get('s',[]):
        if d['u2'][0,0,1]>0: continue
        x,y,z=d['p'].transpose(2,0,1);f=(lo+(1-lo)*np.clip((y+1)/top,0,1))*(1+.05*np.sin(x*.37+z*.29+y*.11)+.04*np.sin(x*1.3-z*1.1));d['c'][...,:3]*=f[...,None]
def make(nm,fn,ao=3.,split=6.,fars=14.,seed=7,wash=.78,rays=10,ground=True):
    global b,far,rng
    if ONLY and nm not in ONLY and nm.split('_')[0] not in ONLY: return
    b=B(seed);far=True;rng=random.Random(seed)
    with b.far(): fn()
    far=False;b.anchor.clear();rng=random.Random(seed);fn();b.crisp()
    for g in (b.k,b.detv,b.farv): damp(g,wash)
    V=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3);b.refine({'s':b.farv['s']},fars);b.save('rl_'+nm,ao,rays,split=split,ground=ground)
    print('REALM',nm,count(b.k),'+',count(b.detv) if b.detv else 0,'far',count(b.farv),'col',len(b.col),V.min(0).round(1),V.max(0).round(1),sorted(b.anchor)[:8],flush=True)
def glowbox(p,s,c,e=.9): b.box(p,s,'paint',c,emit=e)
def gem(x,y,z,r,h,c,e=.8,n=6,l='paint'): sculpt_e([(x,y,z,.05),(x,y+h*.3,z,r),(x,y+h*.45,z,r),(x,y+h,z,.05)],c,l,n,e)
def sculpt_e(rows,c,l='paint',n=8,e=.8,phase=0.): # a solid of rings that shines
    e=.70 if .74<e<.85 else e # between those the shader makes windows of it
    Q=[[[x+w*sin(phase+tau*i/n),y,z+w*cos(phase+tau*i/n)] for i in range(n)] for x,y,z,w in rows];T=[];D=[]
    for i in range(n):
        k=(i+1)%n;s=.72+.38*((i*5)%n)/n
        for a,h in zip(Q[:-1],Q[1:]): T+=[[a[i],a[k],h[k]],[a[i],h[k],h[i]]];D+=[[hexc(c)*s]*3]*2
    b.tri(T,None,None,l,np.clip(A(D),0,1),emit=e)
def leaves(p,rx,ry,c,n,size,seed,cell='broad',hang=.5,cols=None): # a crown: a dark lump, and sprays of leaves all over it
    q=np.random.default_rng(seed);p=A(p,float)
    if far:
        b.rock(p,(rx*1.25,ry*1.1,rx*1.25),MO,hexc(c)*.50,1,rough=.35)
        for i in range(9): # many small heaps of it, no two alike, and the light on top of each
            a=i*2.39996+seed;t=.85-1.25*i/9;r=sqrt(max(0,1-t*t))*.74;k=.50+.26*q.random();cc=hexc((cols or [c])[i%len(cols or [c])])
            b.rock(p+A([rx*r*cos(a),ry*t*.72,rx*r*sin(a)]),(rx*k*1.15,ry*k*1.35,rx*k*1.15),MO,cc*(.58+.52*max(0,(t+.4)/1.25)),1,rough=.5)
        return
    b.rock(p,(rx*.98,ry*.92,rx*.98),MO,hexc(c)*.42,2,rough=.4);n=int(n*2.3)
    for j in range(n):
        t=1-1.7*(j+.5)/n;a=j*2.39996+seed;r=sqrt(max(0,1-min(1,t*t)));d=A([r*cos(a),t,r*sin(a)]);o=p+d*[rx,ry,rx]*(.70+.34*q.random())*(1+.16*np.sin(a*5+t*9));s=size*(.75+.5*q.random());side=np.cross(d,[0,1,0])+q.normal(size=3)*.25;side/=np.linalg.norm(side)+1e-6
        up=np.cross(side,d);up=up*(1 if t>-.2 else -1)*.55+d*.62-A([0,hang*(t<.3),0]);k=(.42+.66*max(0,(t+.7)/1.7))*(.82+.34*q.random());cc=hexc(cols[j%len(cols)] if cols else c)
        b.card(o-d*s*.34,up,side,s,s*1.05,cell,np.clip(cc*k,0,1),d+A([0,.45,0]),.55+.45*max(0,t),.35,.35,two=False)
def helix(r0,r1,y0,y1,turns,w,c,l,a0=0.,n=90,rail=None,thick=.4,fit=None): # a way round and up that can be walked
    n_=N(n,max(int(n/5),12))
    for i in range(n_):
        f=(i+.5)/n_;a=a0+f*tau*turns;y=y0+(y1-y0)*f;r=fit(y) if fit else r0+(r1-r0)*f;ln=tau*r*turns/n_*1.12
        with at((r*sin(a),y,r*cos(a)),(0,deg(a)+90,0)): box((0,0,0),(w,thick,ln) if False else (w,thick,ln),vary(c,.86,1.1),l);rail and not far and i%2==0 and slab(-w/2+.15 if False else w/2-.15,thick/2,0,.18,1.15,.18,rail,BO)
        if not far: b.M,M0=at_tf((r*sin(a),y,r*cos(a)),a),b.M;b.colbox((0,-.5,0),(w,1.+thick,ln*1.05));b.M=M0
def at_tf(p,a): # the matrix for a thing at p turned by a
    c,s=cos(a+pi/2),sin(a+pi/2);m=np.eye(4);m[:3,:3]=[[c,0,s],[0,1,0],[-s,0,c]];m[:3,3]=p;return b.M@m
sculpt_=sculpt
def sculpt(rows,c=stone,*a,**k): # a list of colours goes by the rings
    return sculpt_(rows,c[0],*a,**{**k,'hues':c}) if isinstance(c,list) else sculpt_(rows,c,*a,**k)
