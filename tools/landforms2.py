"""Sixteen watersheds. Run in Blender background mode. Optional arguments after --
country names to limit builds, --draft to skip baking, --shots=hero,side,...
--photos to photograph existing exports, --verify to survey exported meshes.
"""
from pathlib import Path
import random,sys,math,json,struct,runpy
from math import sin,cos,pi,tau
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H))
from kit import B,np,hexc,norm,rot,BVHTree
import bpy,mathutils
from PIL import Image, ImageDraw
OUT=H.parent/'pictures'
MODELS=H.parent/'game/models'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='--draft' in args
X,Y,Z=np.eye(3)
A=np.array
def V(x,y,z):return A((x,y,z),float)
def polar(a,r=1,y=0):return V(cos(a)*r,y,sin(a)*r)
def C(c):return palette[c] if isinstance(c,int) else hexc(c)
def mix(c,d,t):return C(c)*(1-t)+C(d)*t
def count(k):return sum(len(d['p']) for ds in k.values() for d in ds)
# bed, body, exposed face, sun edge, cap, accent, mineral dark
regions=[
("king's fields","mossrock","464137 81775b d6cba7 fff7dc 81a542 b4ce5f 334527"),
("giant steps","mossrock","243337 506566 8b9886 d5ce9d 639934 b4d951 193e31"),
("rain moors","redrock","341c2b 75322e b94e2b e9914c 683146 c15152 331623"),
("peat bog","junglebark","17141c 37292a 645040 99815c 50642c a9af40 1b2620"),
("jungle cliffs","cliff","123237 325750 79977a c3c294 368839 a8dd48 095345"),
("southern beach","holystone","74787b b5ae95 e7dbc3 fff9ed 6f9e44 40d7cf 35869c"),
("lantern marsh","cliff","30233f 544564 897699 cbb0bb 914e81 f496c2 492b50"),
("ember fields","basalt","211923 373040 615360 9e8074 822e1e ff6928 46161c"),
("ash barrens","clinker","18151e 2b2631 473a43 856361 69242a c64120 471523"),
("teal ground","obsidian","141829 28283c 47425a 83818c 087478 62ffe1 123647"),
("leafless wood","holystone","514c58 968e8a dfd7c6 fff8da 948c6b f0b167 484352"),
("wind plateau","cliff","423648 795c59 b88665 ffd08a a3894e ffd065 4b3740"),
("door hills","mossrock","232a39 525458 87836a c5bc83 719336 83e2ec 324c26"),
("mist lakes","cliff","202631 4d5664 849499 c4d2ce 556d5d afd1c6 13212c"),
("ancient hedges","dirt","39342a 68523a 938269 d4bd87 839f45 c7b75e 1b4230"),
("sunrise","cliff","492d44 9b5357 d8816f ffcba0 e8aa68 ffebae 71384a")]
def faces(P,c,mat=None,e=0,kind='s',soft=0):
    p=A(P,float)
    n=None
    if soft:
        fn=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        _,ix=np.unique(p.round(4).reshape(-1,3),axis=0,return_inverse=True)
        ix=ix.reshape(-1,3)
        N=np.zeros((ix.max()+1,3));np.add.at(N,ix,fn[:,None,:])
        n=norm(fn[:,None,:]*(1-soft)+norm(N[ix])*soft)
    b.tri(p,n,None,mat or layer,C(c),kind,e)
    return p
def reserve(cost,priority,func):
    options.append((priority,cost,func))
def skin(R,colors,top,base,mat,e=0,soft=.08,kind='s'):
    R=A(R);n=len(R[0]);P=[];T=[]
    for i,(l,h) in enumerate(zip(R,R[1:])):
        c=colors[i]
        u,v=map(C,c) if isinstance(c,tuple) else (C(c)*.83,C(c)*1.03)
        for j in range(n):
            k=1+.092*sin(j*47.51+i*.9)
            P.extend([[l[j-1],h[j-1],l[j]],[l[j],h[j-1],h[j]]])
            T.extend([[k*u,k*v,k*u],[k*u,k*v,k*v]])
    for L,col in ((R[0],base),(R[-1,::-1],top)):
        if col is None:continue
        for j in range(1,n-1):
            P.append([L[0],L[j],L[j+1]]);T.append([C(col)]*3)
    return faces(P,T,mat,e,kind,soft)
def ellipse(n,sq,phase):
    a=np.arange(n)*tau/n+phase
    d=np.stack((np.cos(a),a*0,np.sin(a)),1)
    return np.sign(d)*np.abs(d)**sq
def transform(p):return A(p)@b.M[:3,:3].T+b.M[:3,3]
def cols(p):b.col.append(transform(p))
def mass(rows,body=1,cap=2,n=8,sq=.72,yaw=0,slope=0,rough=.085,mat=None,
         bands=None,base=None,wear=.08,soft=.1,solid=True,lod=True,phase=.23,prio=0,kind='s',e=0,scar=True):
    """Stations (elevation, half width, half depth, east, south).
    Keep the same fracture lines at both distances. Only roll the lip up close."""
    seed=sum(sum(q) for q in rows)*.87
    D=ellipse(n,sq,phase);R=[]
    for i,(y,w,d,x,z) in enumerate(rows):
        a=np.arange(n)*tau/n
        k=1+rough*(np.sin(3*a+seed)+.43*np.cos(5*a+seed+i*1.2))
        L=D*V(w,0,d)*k[:,None]
        if y>-24:
            L[:,1]=L[:,0]*slope+rough*min(w,d,12)*np.cos(a*3.3+seed+i)
        R.append(L@rot(0,yaw,0).T+V(x,y,z))
    R=A(R)
    if bands is None:bands=[body]*(len(R)-1)
    if base is None and rows[0][0]>-20:base=0
    def shell():
        return skin(R,bands,cap,base,mat,e,soft,kind)
    if lod:
        if prio:
            M=b.M.copy()
            def item():
                save=b.M;b.M=M;shell();b.M=save
            reserve(2*n*(len(R)-1)+(n-2)*(1+(base is not None)),prio,item)
        else:
            with b.far():p=shell()
            if solid:cols(p)
    RR=list(R);cc=list(bands)
    if wear:
        for j,k,idx in [(-1,-2,-1),(0,1,1)]:
            if not j and base is None:continue
            L=R[j];c=L.mean(0);a=min(wear,.24*np.linalg.norm(R[k]-L,axis=1).mean()/max(rows[j][1:3]))
            RR[j]=c+(L-c)*(1-a)
            t=np.minimum(.28,a*min(rows[j][1:3])/np.maximum(.01,np.linalg.norm(R[k]-L,axis=1)))
            RR.insert(idx,L+(R[k]-L)*t[:,None])
            if j:cc.append(mix(body,cap,.53))
            else:cc.insert(0,C(body)*.75)
    p=skin(RR,cc,cap,base,mat,e,soft,kind)
    if solid and (not lod or prio):cols(p)
    if scar and not e and kind=='s':
        outcrops.append((transform(R),body,cap,mat or layer))
    return R
def crag(x,z,w,d,h,dx=0,dz=0,y=-26,t=.68,c=1,cap=2,**kw):
    return mass([(y,w,d,x,z),(h,w*t,d*t,x+dx,z+dz)],c,cap,**kw)
def tube(points,rads,c=1,n=6,mat='bark',e=0,lod=False,solid=False):
    rings=[(p,r,r) for p,r in zip(points,rads)]
    with b.collide(solid):
        b.loft(rings,mat,C(c),n,False,emit=e)
    if lod:
        with b.far():
            if site=='titan' and mat=='forest':
                # Adjacent strands share one tapered curtain on the horizon.
                b.loft([(p,w*2.7,d*2.7) for p,w,d in rings],mat,C(c),3,False,cap=False)
            elif site=='fen':
                b.loft(rings,mat,C(c),3,False,cap=False,emit=e)
            else:b.loft(rings,mat,C(c),max(3,n//2),False,emit=e)
def rod(p,q,r,c=1,end=None,**kw):tube([p,q],[r,r if end is None else end],c,**kw)
def flake(p,w,h,d,c,mat=None,yaw=0,tilt=0,solid=False):
    # sherd with a broken arris
    with b.at(p,(0,yaw,tilt)):
        l=ellipse(5,.67,.26)*V(w,0,d)
        u=l*V(.65,0,.79)+V(.18*w,h,0);u[1,1]*=.78;u[3,1]*=1.22
        with b.collide(solid):
            skin([l,u],[c],C(c)*1.24,c,mat)
def pool(x,z,w,d,c,y=.28):
    mass([(-26,w,d,x,z),(y,w,d,x,z)],0,c,16,.94,rough=0,wear=0,mat='glassdark',scar=False)
    for i in range(23):
        a=i*2.4;r=.46+.44*sin(i*3)
        p=V(x+w*r*cos(a),y+.018,z+d*r*sin(a))
        faces([[p,p+.18*Z+w*.07*X,p+w*.12*X]],mix(c,3,.35),'paint')
def curtain(p,l,w=2,c=4,drift=V(0,0,0),root=False,lod=False):
    p=A(p)
    path=[p,p+drift-Y*l*.16,p+drift-Y*l*.65+X*w*.34,p+drift-Y*l]
    tube(path,[w,w*.91,w*.57,w*.04],c,5,'bark' if root else 'forest',lod=lod)
    if not root:
        for j in range(2):
            q=path[1]+(path[2]-path[1])*rng.uniform(-.1,1)
            flake(q,w*.93,w*1.2,w*.9,mix(c,5,rng.random()*.27),'forest',j*75,30)
def tree(p,h,r,style='yew',lod=True):
    with b.at(p,(0,r*57,0)):
        if style=='palm':
            q=V(h*.26,h,0)
            tube([V(0,-1,0),V(h*.06,h*.65,0),q],[h*.046,h*.031,h*.024],1,6,lod=lod)
            for j in range(11):
                u=polar(2.4*j);v=np.cross(u,Y);s=h*(.45+.15*cos(j))
                a=q+s*(u*.46+Y*(.29+.23*sin(j)));end=q+s*(u-Y*(.3+.41*sin(2*j)))
                tri=[[q,a+v*s*.19,a],[q,a,a-v*s*.19],[a+v*s*.19,end,a],[a,end,a-v*s*.19]]
                for far in ([True,False] if lod and j<6 else [False]):
                    if far:
                        with b.far():faces([[q,a+v*s*.27,end],[q,end,a-v*s*.27]],4,'jungle')
                    else:
                        faces(tri,mix(4,5,.08),'jungle');faces(A(tri)[:,::-1],6 if site=='jade' else 4,'jungle')
            return
        q=Y*h*.73+X*h*.1
        rod(-Y*h*.15,q,h*.104,0,h*.048,lod=lod)
        for j in range(4):
            a=j*2.4;w=h*(.34 if style=='yew' else .46)
            m=q+polar(a,w*.73,-.22*h+.06*h*sin(j)) if j else q
            if j:rod(Y*h*.32,m,h*.053,1,h*.018)
            t=h*(.27 if style=='yew' else .19)
            x,y,z=m
            mass([(y-t*.54,w*.77,w*.64,x,z),(y,w,w*.86,x,z),(y+t,w*.59,w*.52,x+.13*w,z)],6,mix(4,6,.47),6,.88,rough=.16,mat='forest',solid=False,lod=False,scar=False)
        if lod:
            with b.far():
                D=ellipse(6,1,.1)*V(w,0,w)
                skin([D*(1.58+sin(j*13)*.2)+Y*h*.42,D*.89+Y*h+X*h*.11],[6],mix(4,6,.47),6,'forest')
def route(start,end,rise=17,x=0,width=10,back=None):
    """Causeway worn into the bed. Broad shoulders dive under the buttresses."""
    global path
    path=[];rings=[]
    back=end-14 if back is None else back
    stations=[(start+1,.16),(start,.25),(end+6,rise),(end,rise),(end-6,rise),(back,rise-.6)]
    if back<end-22:stations[-1]=(back,.25)
    bend=3.8*sin(2.37*idx) if site not in ('iron','wraith') else 0
    path=[V(x,.25,start),V(x+bend,.25+(rise-.25)*.52,start*.48+(end+6)*.52),V(x,rise,end+6),V(x,rise,end)]
    stations.insert(2,(path[1][2],path[1][1]))
    for j,(z,h) in enumerate(stations):
        w=width*(.54+.08*sin(2*j))+max(0,5-abs(3-j)*2)
        u=x+(bend if j==2 else 0)
        w=max(5,w)
        dr=1.1 if site in ('grey','halcyon') else 1.5+.3*sin(idx+j)
        rings.append([V(u-w*dr*2.14,-26,z),V(u-w*dr*1.25,h-3-.9*sin(j),z),V(u-w,h,z),V(u+w*1.13,h,z),V(u+w*dr*1.44,h-3.6,z),V(u+w*dr*2.1,-26,z)])
    P=[];T=[]
    for j,(a,d) in enumerate(zip(rings,rings[1:])):
        for i in range(5):
            c=C(road if i==2 else 1)*(.9+.12*cos(j*2+i))
            P.extend([[a[i],a[i+1],d[i]],[a[i+1],d[i+1],d[i]]]);T.extend([[c]*3]*2)
    for l in [rings[0][::-1],rings[-1]]:
        for j in range(1,5):P.append([l[0],l[j],l[j+1]]);T.append([C(1)]*3)
    with b.collide():faces(P,T,'gravel')
    with b.far():faces(P,T,'gravel')
    for s in [-1,1]:
        for j in range(6):
            u=(j+.62)/6
            pos=path[0]*(1-u)+path[2]*u+X*bend*(1-abs(2*u-1))
            w=(3+5*u)*(1+.34*sin(j+idx+s))
            h=pos[1]*(1+.72*sin(idx*8+j*7+s))+1
            if site in ('grey','halcyon'):h*=.62
            r=V(s*(7+w*(1.14+.37*sin(idx+7*j))),0,0)
            flip=4 if site in ('jade','titan','crown','hollow','fen') else 2
            crag(pos[0]+r[0],pos[2],w,1.45*w,h,w*s*.3,-w*.59,t=.64,c=1,cap=flip,n=6,slope=-s*.35,solid=j in [2,4] and site!='fen',lod=True,prio=7-j*.31)
    return path[-1]


def crown():
    route(83,26,17,back=-51,width=14)
    for s in [-1,1]:
        mass([(-26,39,59,46*s,0),(5,38,61,46*s,0),(30,30,49,37*s,-2),(47,24,36,30*s,-3)],1,4,10,.89,bands=[0,(1,4),4],mat='grass')
    mass([(27,54,45,0,-4),(43,60,46,-4,-5),(60,39,30,-7,-5),(65,24,21,-8,-5)],1,4,14,.95,base=0,bands=[1,(4,4),4],mat='grass',rough=.053)
    for i,(x,w,h) in enumerate([(-74,11,41),(-57,13,64),(-40,12,80),(-24,11,86),(-8,10,90),(8,11,92),(24,11,89),(40,12,82),(56,11,74),(72,9,60),(85,7,35)]):
        y=30 if abs(x)<32 else -26
        crag(x,-.23*x,w,10,h,7,-1,y,.82,2,3,n=7,sq=.32,slope=.19,yaw=13,rough=.023)
    for j in range(12):
        a=j*tau/12;x,z=cos(a)*15-4,sin(a)*13-4
        crag(x,z,2.7,1.9,108+4*sin(7*j),1,0,60,.77,1,2,n=5,rough=.07,sq=.32,yaw=-a*57,mat='cliff')
    for j in range(5):
        tree(V(-37+18*j,43,(-1)**j*35),13+j*.8,j,'oak',True)
def titan():
    route(76,13,18,back=-49,width=14)
    blocks=[(-33,-5,27,37,-26,33),(30,2,23,41,-26,33),(-4,-4,57,35,31,54),
        (-29,-13,39,30,53,78),(25,4,17,29,52,71),(-44,-18,30,27,77,104),(-57,-21,23,24,103,130),
        (54,19,12,21,-26,20),(63,30,15,23,19,39),(34,-37,18,12,-26,28)]
    for j,(x,z,w,d,y,h) in enumerate(blocks):
        with b.at((x,0,z),(0,4*sin(j*3.7)+j*1.4,0)):
            mass([(y,w*.95,d*.95,0,0),(y+2 if y>0 else 3,w,d,0,0),(h-2,w,d,0,0),(h,w*.94,d*.95,0,0)],
                 1,4,8,.125,rough=.018,bands=[0,(1,mix(2,1,.45)),2],phase=pi/8,wear=.035)
            for s in [-1,1]:
                for k in range(6):
                    a=sin(j*31+k*.32+s)*.77;u=V(a*w,h-.18,s*d*.90)
                    curtain(u,rng.uniform(9,37),rng.uniform(1.1,3.1),mix(4,6,rng.random()*.46),Z*s*d*.108,lod=k==2 and s==1)
                for k in range(4):
                    u=V(s*w*.91,h-.5,d*.74*sin(.38*k+2*j))
                    curtain(u,rng.uniform(8,27),2,4,s*X*w*.11,lod=k==1 and j%2==0 and s==-1)
def iron():
    route(73,18,16,back=-43,width=13)
    for s in (-1,1):
        crag(s*32,0,25,38,46,-s*5,yaw=s*5,sq=.47,c=1,cap=4)
    for j,(x,h,w,z) in enumerate([(-45,77,15,-8),(-22,105,16,-6),(3,119,16,0),(27,112,14,-4),(46,91,11,-10)]):
        y=28 if abs(x)<15 else 9
        mass([(y,w*1.35,23,x+2,z),(h*.73,w,19,x-12,z-3),(h-7,w,20,x-8,z+4),(h,w*.79,14,x-3,z+8)],2,2,8,.4,slope=.32,bands=[(1,2),2,mix(2,3,.42)])
        crag(x-5,z+21,w*.92,12,h-21,-6,4,29 if abs(x)<15 else -26,.81,1,2,sq=.36,slope=.38)
    crag(48,27,16,13,74,-27,-2,-26,.73,2,3,sq=.35,slope=-.44)
    pool(-25,45,18,10,'b43122');pool(31,48,13,7,'8f2022')
    for z,y in [(52,9),(34,16),(15,16),(-4,16)]:
        y=.25+(73-z)*15.75/49 if z>24 else y
        with b.at((0,y-.7,z)):
            for s in (-1,1):
                rod(V(s*4.5,-2,0),V(s*3.9,7,0),.53,'492620',.41,n=5)
                rod(V(s*4,4,0),V(s*2.36,6.5,0),.34,'70402a')
            rod(V(-5,6.7,0),V(5,6.7,0),.53,'70402a')
    for x in (-2.1,2.1):rod(V(x,.22,73),V(x,16.07,24),.105,'5b3630',mat='brushed')
def fen():
    route(78,8,4.8,back=-52)
    mass([(28,39,32,1,1),(38,52,47,-3,-1),(53,43,36,-6,0),(62,25,22,-10,-2)],1,4,12,.9,rough=.13,mat='dirt',bands=[0,1,4])
    for j in range(14):
        a=tau*j/14;u=polar(a);v=polar(a+.5*pi);s=sin(j*13)
        p=[u*9+Y*53,u*31+Y*(44+6*s),u*46+Y*(31+9*s)+v*6,u*(53+7*s)+Y*6,u*69+v*4-Y*5]
        if abs(u[0])<.32:
            p[2][1]=38;p[3][0]=math.copysign(21,u[0]);p[4][0]=p[3][0]
        tube(p,[9,7,4,3.7,2],1,7,'junglebark',lod=True,solid=True)
        crag(p[3][0],p[3][2],7,9,9,t=.64,c=0,cap=4,n=6)
        for k in [-1,1]:
            tube([p[1],p[2]+v*k*6,p[3]+v*k*8,p[4]+v*k*10],[3,2.3,1.4,.4],mix(1,2,.43),6,'junglebark')
        for k in range(4):curtain(p[1]+v*(k-2),rng.uniform(11,26),.67,0,v*2,True)
    # splintered hinge and radial root fan
    for j in range(9):
        a=tau*j/9;u=V(-16,46,-4)+polar(a,13)
        t=V(-23+24*cos(a),78+25*sin(a),-16+6*cos(a))
        tube([u,t,t+V(-10,13+8*sin(j),-7)],[9,5,1],mix(1,2,.36),7,'junglebark',lod=True)
    tube([V(-14,51,-6),V(12,62,-10),V(51,53,-17),V(67,38,-19)],[15,12,8,3],1,9,'junglebark',lod=True)
def jade():
    route(66,2,18,back=-45)
    for s in [-1,1]:
        crag(21*s,0,15,27,59,-2*s,0,t=.96,cap=4)
    for j,(x,z,w,d,y,h) in enumerate([(0,-3,29,26,31,81),(-4,-1,26,24,78,119),(-9,-6,22,21,115,158),
        (28,-8,13,18,-26,86),(-31,-6,14,16,-26,109),(-17,17,10,11,22,63),(12,-21,13,11,37,133)]):
        mass([(y,w,d,x,z),(h-12,w*.87,d*.86,x-4,z),(h-4,w*1.08,d*1.06,x-3,z),(h,w*.91,d*.94,x-4,z)],
             1,4,9,.69,bands=[(1,2),1,4],rough=.07)
        for k in range(12):
            a=k*tau/12;p=V(x-4+.85*w*cos(a),h-2,z+.86*d*sin(a))
            curtain(p,rng.uniform(7,22),2.5,mix(4,6,.34),polar(a,4),lod=k==1)
            if k%3==0:tree(p-Y*2,9+3*sin(k+j),k,'oak',False)
    for j,(x,z,y,w) in enumerate([(-15,32,154,7),(25,29,81,5)]):
        for i in range(5):
            a=x+(i-2)*w*.42;u=V(a,y,z);v=V(a,y-8,z+5+.33*sin(i))

            with b.at((a,0,0)):
                mass([(-1,w*.51,2,0,z+9),(9,w*.25,.88,0,z+7),(y-6,w*.28,.98,.72*sin(i*4),z),(y,w*.3,12,0,z-12)],mix('55bbbb','ddffff',.4+.34*sin(i*11)),'b2ffff',4,.18,rough=0,wear=0,mat='glassdark',kind='g',e=.14,solid=False,phase=pi/4,lod=i%2==0)
            if i%2==0:
                g=b.farv['g'][-1]['p']
                g[:,:,0]=a+1.83*(g[:,:,0]-a)
            if i<4:curtain(V(x-7+i*3,y-10,z-9),y-12,1.2,0,Z*5,True)
        pool(x,z+11,14,8,'409b9b')
def halcyon():
    route(75,1,2.4,back=-51)
    for s in (-1,1):
        h=76-12*s
        mass([(-26,26,32,s*50,1),(10,25,31,s*50,1),(31,17,24,s*53,-2),(h,25,26,s*43,-5)],2,3,10,.74,slope=.11,bands=[0,(1,2),2])
        for j in range(4):
            crag(s*(51+7*j),20-14*j,14,18,h-13*j,-s*11,-4,t=.76,c=2,cap=3,slope=-.21)
    mass([(60,42,16,1,-6),(77,61,24,-5,-6),(93,41,19,-19,-7),(96,36,17,-19,-7)],2,4,12,.67,slope=-.18,bands=[2,3,4],base=1)
    for i in range(8):
        tree(V(-43+i*6,95-i*1.2,7*sin(i*16)-7),13+4*cos(i*11),i,'palm')
    pool(0,0,49,41,'27bfc7')


def dusk():
    route(58,3,16,back=-40)
    for s in [-1,1]:
        mass([(-26,19,24,s*25,0),(12,15,21,s*24,0),(37,12,15,s*14,0),(56,10,14,s*9+7,-2)],1,2,8,.92,bands=[0,1,(1,2)])
    mass([(35,21,18,0,0),(65,15,14,14,0),(109,12,15,30,-4),(123,10,9,37,-5)],1,2,10,.85)
    for j,(y,a,w) in enumerate([(29,184,21),(39,36,16),(62,63,18),(67,196,34),(76,281,18),(91,15,27),(100,157,18),(118,201,22),(124,29,35)]):
        with b.at((max(0,(y-39)*.426),y,-.04*y),(0,a,6+8*sin(j))):
            m=w*.56
            R=mass([(-w*.28,w*.36,w*.41,m*.46,0),(-1,w,w*.85,m,0),(2,w*1.01,w*.87,m,0),(w*.34,w*.57,w*.49,m*.82,0)],
                   4,2,10,.94,rough=.045,bands=[(0,4),mix(5,3,.41),(4,2)],wear=.035,solid=False,scar=False)
            for i in range(40):
                u=i/4;k=int(u);p=lambda r:(1-u+k)*R[r,k]+(u-k)*R[r,(k+1)%10]
                v=p(0);t=p(1)
                rod(v-Y*.15,t-Y*.23,.34,5,.14,n=4,mat='sinew',e=.35)
                if i%4==0:
                    with b.far():faces([[v-Y*.2,t-Y*.3,R[1,(k+1)%10]-Y*.3]],5,'sinew',.35)
def ember():
    route(71,10,17,back=-46)
    for s in [-1,1]:
        crag(s*25,0,18,32,64,-s*4,0,t=.91,c=0,cap=1)
    mass([(30,28,25,-2,0),(72,21,23,-4,0),(122,19,16,-12,-1),(136,14,12,-17,1)],0,1,9,.81,slope=.3,bands=[0,(0,1),0])
    for j in range(19):
        a=tau*j/19;u=polar(a);h=93-28*cos(a)+17*sin(j*74)
        p=u*27;q=p*.83+V(-9,0,0);f=q+u*(9+9*cos(j*4))-X*6
        y=-26 if abs(p[0])>14 else 28
        R=mass([(y,8,8,p[0],p[2]),(h*.62,6,6,q[0],q[2]),(h,6.9,6.9,f[0],f[2])],1,2,6,1,rough=.045,slope=.35*sin(j),bands=[(0,1),mix(1,2,.38)],solid=True,scar=True)
        if j%3!=1:
            k=np.argmax(R[1]@u);Q=[(L[k]+L[(k+1)%6])*.5 for L in R]
            v=Q[0]*.33+Q[1]*.67
            tube([v,Q[1],Q[1]*.68+Q[2]*.32,Q[2]],[.04,.62,.43,.07],5,5,'paint',.9)
            with b.far():
                axis=polar(a+pi*.5,1)
                faces([[v,Q[1]+axis,Q[2]],[v,Q[2],Q[1]-axis]],5,'paint',.9)
    for s in [-1,1]:
        for k in range(7):
            crag(s*(19+k*6),26-3*k,6,7,42+12*sin(k)-3*k,7*s,-2,t=.87,c=1,cap=2,n=6,sq=1,solid=True,lod=k%2==0)
def cinder():
    route(69,5,18,back=-53)
    # cross sections of the frozen breaker, carried across the strike
    for j in range(9):
        z=12*(j-4);d=sin(j*3.6)*3;h=67+22*sin(j*.43)+7*cos(j*4)
        x=-41+d
        mass([(-26,31,11,x, z),(28,25,11,x-1,z),(h*.77,20,10,x+7,z),(h,19,10,x+28,z),
              (h+4,11,9,x+54,z)],1,2,7,.53,slope=.24,rough=.071,bands=[0,1,1,(1,2)],solid=j%2==0)
        p=V(x+30,h-7,z)
        tube([p,V(x+58,h-2,z),V(x+70+6*sin(j),h-12,z),V(x+69,h-32+11*sin(j),z)],[13,12,10,1.1],1,7,'clinker',lod=j%2==0)
        if j%2:
            with b.far():
                rod0=[(p,12,12),(V(x+59,h-3,z),14,14),(V(x+69,h-32+11*sin(j),z),1,1)]
                b.loft(rod0,'clinker',C(1),3,False,cap=False)
        tube([V(x+17,12,z),V(x+20,h*.61,z),V(x+31,h-15,z),V(x+55,h-11,z)],[9,6,5,1],4,7,'clinker',lod=False)
    for j in range(6):
        x=-52+5*sin(j);z=-31+12*j;h=75+18*cos(j*6)+7*sin(j*41)
        R=mass([(23,7,7,x,z),(h-5,4,5,x-9,z),(h,6,5,x-10,z)],0,4,6,.88,slope=.23,bands=[(0,2),1])
        u=R[-1].mean(0)
        skin([R[-1]*.7+u*.3,R[-1]*.92+u*.08+Y*1.2],[0],None,None,'clinker')
    for k in range(4):crag(28+9*k,18*k-31,17,15,27-4*k,-6,0,c=1,cap=2)
def gem(p,end,r,lod=True):
    w=norm(end-p);u=norm(np.cross(w,X));v=np.cross(u,w)
    D=A([u*cos(j*tau/5)+v*sin(j*tau/5) for j in range(5)])*r
    R=[p+D,end*.8+p*.2+D*.82,end+D*.024]
    skin(R,[(6,4),(4,5)],5,None,'marble',.27)
    if lod:
        with b.far():skin(R,[(6,4),(4,5)],5,None,'marble',.27)
    rod(p+D[1],end*.8+p*.2+D[1]*.82,r*.06,5,.04,mat='paint',e=.44,n=4)
def glimmer():
    route(78,24,17,back=-5)
    # faceted geode, shell thickens towards the hinge
    for s in [-1,1]:
        x=46*s;h=102-14*s
        mass([(-26,32,36,x,-2),(42,28,41,x*1.07,-3),(h-18,21,30,x*.82,-8),(h,12,20,x*.51,-9)],1,2,9,.79,slope=-s*.38,bands=[0,1,1])
        for j in range(6):
            z=32-13*j
            crag(x+s*7,z,13,12,h-42+14*sin(2*j),-s*13,-7,c=1,cap=2,slope=-s*.5,n=6)
        for j in range(9):
            z=21-4*j;y=12+j*9
            p=V(s*(40-1.6*j),y,z)
            gem(p,p+V(-s*(21+7*cos(j*4)),18+11*sin(j*7),12),4+j%3,j%2==0)
    crag(-4,-34,44,18,85,0,-1,t=.79,c=1,cap=2)
    for i in range(9):
        p=V(-25+6*i,2,-20+3*cos(i))
        gem(p,p+V(11*sin(i*7),51+24*sin(i*4.2),19),5)
    for k in range(48):
        p=V((-1)**k*rng.uniform(15,32),rng.uniform(0,17),rng.uniform(24,36))
        gem(p,p+V(rng.uniform(-6,6),rng.uniform(8,19),6),rng.uniform(.9,3.1),False)
def wraith():
    route(77,6,17,back=-65,width=11)
    for s in [-1,1]:
        for j in range(7):
            z=53-j*17+s*3;h=54+52*sin(j*.52)+16*sin(j*7.4+s);x=s*(29+4*sin(j*6+s))
            m=x*.52+8*sin(j*4)+3
            mass([(-26,10,13,x,z),(h*.77,8,11,m,z-11),(h,5,9,m-s*5,z-15)],2,3,7,.33,slope=.74*s,rough=.095,bands=[(1,2),(2,3)],yaw=13)
            x+=s*19
            crag(x,z+2,8,11,h*.57,-s*12,-10,t=.71,c=2,cap=3,sq=.32,slope=-s*.63,n=6)
def mother():
    route(63,12,17,back=-42)
    for s in (-1,1):crag(s*24,0,16,23,38,-5*s,0,t=.78,c=1,cap=2)
    for j in range(15):
        y=29+j*8.1;w=25+8*cos(j*.48)+5*sin(j*8);x=-j*1.48+5*sin(j*.68);z=7*sin(j*.43)
        R=mass([(y,w*.84,w*.73,x+2,z),(y+4.8,w,w*.86,x,z)],1,2,9,.77,rough=.083,slope=.042,wear=.056,bands=[(0,2)])
        for k in range(19):
            a=k%9;p=R[-1][a]*.63+R[-1][a-1]*.37
            for m in [-1,1]:
                u=p+V(.31*m,-.45,.23*m)
                v=u+V(1,2.7+.86*sin(k),0)
                t=v+V(4+sin(k*3),.6,1)
                q=[(u-X*.43,u+X*.43,v),(v-Y*.64,t,v+Y*.43)]
                faces(q,5,'grass');faces(A(q)[:,::-1],4,'grass')
        if j<14:
            for s in [-1,1]:
                crag(x+s*w*.48,z,8,12,y+9,-2,0,y+1,.96,c=1,cap=2,n=5,sq=.55,solid=False,rough=.13,lod=j%3!=1 or s<0)


def hollow():
    route(84,10,16,back=-57,width=15)
    for j in range(11):
        a=tau*(j+.12)/11;x=cos(a)*50;z=sin(a)*42
        if abs(x)<17:continue
        h=36+.39*x
        crag(x,z,9,10,h,-x*.08,-z*.11,t=.74,c=1,cap=2,sq=.38,n=7)
        crag(x,z,14,15,h*.25,t=.77,c=1,cap=4,n=7)
        crag(x*.94,z*.94,12,13,h+1,y=h-9,t=1.16,c=1,cap=2,slope=.32,n=6)
    mass([(33,64,57,0,0),(46,79,61,0,0),(53,76,60,-3,0),(71,55,46,-7,0),(85,28,25,-14,2),(88,12,9,-20,3)],1,4,16,.94,slope=.39,bands=[0,(1,4),4,4,4],rough=.043,mat='grass',base=0)
    for j in range(8):tree(V(-46+10*j,71+3.8*j-abs(4-j)*3,(-1)**j*22),12+4*cos(j),j,'oak',j%2==0)
    for j in range(29):
        a=j*2.4;p=polar(a,24+12*sin(j))
        if abs(p[0])<12:continue
        gem(p-Y*2,p+Y*(7+4*sin(j)),1.7,False)
def grey():
    route(85,18,16.5,back=6,width=10)
    pool(0,-1,60,58,'101921',.33)
    for j in range(17):
        a=tau*(j+.14)/17;u=polar(a);x,y,z=u*(49+5*sin(j*8))
        if abs(x)<13 and z>0:continue
        h=84+31*cos(a+.83)+18*sin(j*7.2)
        w=6+2*sin(j)
        mass([(-26,w*1.7,w*1.5,x,z),(11,w*1.21,w*1.05,x,z),(h-7,w*.76,w*.87,x-6,z+5),(h,w*.41,w*.59,x-8,z+6)],2,3,7,.64,slope=.78,bands=[0,(1,2),(2,3)])
        crag(x*1.14,z*1.14,w*.76,w*.68,h*.62,-5,5,t=.71,c=2,cap=3,n=5,slope=-.55)
        for k in range(3):
            crag(x+6*sin(k*4),z+6*cos(k*4),2,2,h*.51+12*sin(j+k),-4,4,t=.6,c=1,cap=2,n=5,slope=.35,lod=False,solid=False)
def fold():
    global path
    path=[];N=72;R=[]
    # uninterrupted spiral turf road, rock cut on the outer bank
    for j in range(N+1):
        a=pi*.5+j*tau/24;r=83-j*.96;h=.24+j*1.04
        p=polar(a,r,h)
        if j<=24:path.append(p)
        R.append([polar(a,r-12,h),polar(a,r+7,h),polar(a,r+9,h-2),polar(a,r+12,h-26 if j>=24 else -26)])
        if j in [3,7,9,15,19,23,26,32,37,42,46,51,55,61,68,71]:
            tree(p+polar(a,5,-1),16+6*sin(j*7),j,lod=j not in (7,23,51,68))
    P=[];T=[]
    for j,(l,m) in enumerate(zip(R,R[1:])):
        for k in range(3):
            c=C([4,6,1][k])*(.94+.1*cos(j))
            P.extend([[l[k],l[k+1],m[k]],[m[k],l[k+1],m[k+1]]]);T.extend([[c]*3]*2)
    # Take the actual bed beyond the mark. The gate threshold remains a
    # full stride inside the surface after millimetre collision rounding.
    l,r=R[0][:2]
    a,d=l+X*3-Y*.15,r+X*3-Y*.15
    P.extend([[l,a,r],[a,d,r],[a,a-26*Y,d],[a-26*Y,d-26*Y,d]])
    T.extend([[C(4)]*3]*2+[[C(1)]*3]*2)
    with b.collide():faces(A(P)[:,::-1],T,'grass')
    with b.far():faces(A(P)[:,::-1],T,'grass')
    # Each quad is two planes. Insert the crossing of the road centre with the diagonal.
    center=[]
    for j,(p,q) in enumerate(zip(path,path[1:])):
        a,d=R[j][1],R[j+1][0]
        t,u=np.linalg.solve(A([(q-p)[[0,2]],(a-d)[[0,2]]]).T,(a-p)[[0,2]])
        center.extend([p,a+(d-a)*u])
    path=center+[path[-1]]
    mass([(-26,78,78,0,0),(3,75,75,0,0),(74,10,10,0,0),(78,8,8,0,0)],1,4,16,.99,rough=.012,bands=[0,1,4])
    for z in (77,89):
        crag(0,z,3.2,2.4,15,1,0,t=.81,c=2,cap=3,n=6,sq=.35,mat='cliff')
    crag(0,83,3.4,10,18,0,0,13,1,2,3,n=6,sq=.4,mat='cliff')
def last():
    route(78,8,19,back=-52,width=12)
    for s in [-1,1]:
        x=24*s
        mass([(-26,19,29,x,1),(38,15,24,x,-2),(114,9,17,x*.7+5,-6),(153+14*s,6,8,9+4*s,-9)],2,3,7,.41,slope=-.72*s,rough=.046,bands=[1,(1,2),(2,3)])
        for j in range(5):
            x=s*(31+5*j);z=18-9*j;h=92-j*14+11*sin(j*8+s)
            crag(x,z,9,13,h,6-s*14,-6,t=.47,c=2,cap=3,n=6,sq=.5,slope=.56*s)
            crag(x,z+12,10,7,h*.46,0,0,t=.78,c=1,cap=3,n=6,sq=.64)
            for k in range(4):
                flake(V(x,h*.46+.74*k,z+15),2-.38*k,.95,1.45-.21*k,3)
    # one planar face of the eastern spar
    P=[(11,32,23),(34,32,23),(23,116,12.5),(16,170,5.75),(11,136,10)]
    tri=[[P[0],P[i],P[i+1]] for i in range(1,4)]
    # return faces tie the polished plane all the way into the shaft
    for j,a in enumerate(P):
        q=P[j-1]
        edges=[[q,a,A(a)-Z*17],[q,A(a)-Z*17,A(q)-Z*17]]
        faces(A(edges)[:,::-1],2)
        with b.far():faces(A(edges)[:,::-1],2)
    faces(tri,5,'marble',.48)
    with b.far():faces(tri,5,'marble',.48)
sites=[crown,titan,iron,fen,jade,halcyon,dusk,ember,cinder,glimmer,wraith,mother,hollow,grey,fold,last]

def audit(P,which,verbose=False):
    tree=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist(),all_triangles=True)
    def cast(p,d,l):return tree.ray_cast(mathutils.Vector(p),mathutils.Vector(d),l)
    bad=[];maxstep=0;num=0;prev=None;lines=[]
    for a,q in zip(path,path[1:]):
        along=norm(q-a);side=norm(np.cross(along,Y))
        N=math.ceil(np.linalg.norm(q-a)*2)
        for j in range(N+1):
            u=a+(q-a)*j/N
            hit=cast(u+Y*.39,-Y,.8)
            if not hit[0] or abs(hit[0].y-u[1])>.05:bad.append(('floor',u.round(1).tolist(),hit[0] and round(hit[0].y,2)))
            if hit[0]:
                h=hit[0].y
                if prev!=None:maxstep=max(maxstep,abs(h-prev))
                prev=h
            lines.append('%5.1f %5.1f %5.1f %6.3f'%(*u,h if hit[0] else -999))
            for dy in (.47,1.26,1.93):
                p=u+Y*dy
                for d,L in [(side,1.53),(-side,1.53),(along,.54)]:
                    hit=cast(p,d,L)
                    if hit[0]:bad.append(('blocked',p.round(1).tolist(),A(hit[0]).round(1).tolist()))
            num+=1
    print('WALK',which,num,'samples, step',round(maxstep,3),'faults',len(bad),bad[:2],flush=True)
    if verbose:print('\n'.join(lines))
    return len(bad)==0 and maxstep<=.35


def relic(i):
    p=A(b.anchor['sign'])
    # Pilgrim's votives, a trailman's bivouac, abandoned mining gear and graves.
    red=['ab3121','df9948','c23320','ae6840','dd7339','d56743','d674a8','e6a03b',
         'b33c34','2ccfc4','ac3536','d85d28','ce8e44','7fa9b0','9e3926','d35727'][i]
    brass='d79d52';wood='74422b';black='352427'
    def rope(a,q,t=.037):rod(a,q,t,'d7ad76',n=5,mat='fabric')
    def light(q):
        b.mark('warm',q)
        for h,w in [(-.24,.47),(.23,.43),(.29,.31)]:
            b.box(q+Y*h,(w,.083,w),'brushed',black,.016)
        b.box(q,(.29,.41,.29),'paint','ffb947',.016,emit=.86)
        with b.detail():
            for s in [-1,1]:
                for k in [-1,1]:rod(q+V(.16*s,-.22,.16*k),q+V(.16*s,.23,.16*k),.019,brass,mat='brushed',n=4)
            b.box(q,(.39,.036,.39),'brushed',brass)
    with b.at(p,(0,-34 if i!=14 else 90,0)):
        if i in (1,4,7,11,13):
            for x in (-.74,.74):
                rod(V(x,-.18,-.27),V(x,2.39,.18),.09,wood,.065)
                rod(V(x,-.18,1.2),V(x,2.35,.04),.095,wood,.064)
            rod(V(-1,2.12,.11),V(1,2.12,.11),.081,wood)
            for s in [-1,1]:
                tri=[(V(-.71,2.15,.1),V(.71,2.15,.1),V(.71,.12,.1+1.6*s)),(V(-.71,2.15,.1),V(.71,.12,.1+1.6*s),V(-.71,.12,.1+1.6*s))]
                faces(tri,red,'fabric');faces(A(tri)[:,::-1],red,'fabric')
            b.box((0,.13,.4),(1.49,.23,.66),'fabric','96774f',.05)
            light(V(-1.14,.28,.82))
        elif i in (2,3,8,14):
            for x in (-.9,.9):
                rod(V(x,-.21,0),V(x,2.61,0),.134,wood,.093)
                for y in (1.95,2.27):
                    with b.detail():rod(V(x,y,0),V(x,y+.13,0),.138,'cc985e',mat='fabric')
            rod(V(-1.2,2.11,0),V(1.2,2.11,0),.15,wood)
            rope((0,2.11,0),(0,1.55,0));light(Y*1.28)
            for j in range(5):
                b.box((.46,.13+j*.23,.47),(.73,.21,.65),'planks',wood,.025)
            for x in (.19,.73):b.box((x,.58,.815),(.059,1.14,.06),'brushed',black)
            for k in (-1,1):rod(V(k*1.31,0,.53),V(k*1.24,1.5,.32),.072,wood)
        else:
            for j in range(4):
                flake(Y*(.245*j-.12),1.08-j*.17,.31,.88-j*.11,mix(1,2,.48),'cliff',j*72)
            b.box((0,1.58,0),(.56,1.55,.35),'holystone','beab8c',.068,taper=.73)
            b.box((0,2.36,0),(.74,.19,.59),'holystone','cab599',.052)
            b.box((0,1.66,.19),(.212,1.11,.043),'fabric',red)
            with b.detail():
                for j in range(3):
                    with b.at((0,1.54+.18*j,.219),(0,0,45)):b.box((0,0,0),(.083,.083,.028),'gold',brass)
            light(V(-.59,.45,.59))
        with b.detail():
            for j in range(9):
                q=polar(j*2.4,1.43)
                flake(q,.085,.071,.092,2,'gravel',j*17)
def weather():
    # Continuous colour wash across cracks. Mineral shadows near the soil and bleached ridgelines.
    for k in (b.k,b.farv):
        for d in k.get('s',[]):
            if d['u2'][0,0,1]>0:continue
            x,y,z=d['p'].transpose(2,0,1)
            m=np.sin(.18*x+.06*z)+np.sin(.13*z-.082*x+.022*y)
            wet=np.clip((23-y+6*m)/24,0,1)
            wash=.95+.1*m+.085*np.sin(.28*y+.07*x)-.34*wet
            d['c'][...,:3]*=wash[...,None]*(1+wet[...,None]*A([-.07,.01,.14]))


def erosion(i):
    # Use the actual bedding planes as local frames. Each chip has its own
    # dark fracture underneath and a smaller, lighter edge facing the sun.
    P=[];T=[];r=rng.uniform
    def tri(a,b,c,k):
        P.append([a,b,c]);T.append([k]*3)
    def boss(o,u,v,n,d,c,cap):
        a=o-u-v;b=o+u-v;c0=o+u+v;d0=o-u+v
        k=C(c);l=o+n*d+u*r(-.26,.26)+v*.11
        e=l-u*.87-v*.6;f=l+u*.83-v*.8;g=l+u*.61+v*.84;h=l-u*.83+v*.87
        for a1,b1,e1,f1,col in [(a,b,e,f,k*.52),(b,c0,f,g,k*.78),(c0,d0,g,h,C(cap)),(d0,a,h,e,k*.67),(e,f,h,g,k)]:
            tri(a1,b1,e1,col);tri(b1,f1,e1,col*1.06)
    def stone(o,s,c,flat=.67):
        a=r(0,tau);u=polar(a,s);v=polar(a-pi*.5,s*r(.52,1))
        boss(o-Y*s*.26,u,v,Y,s*flat,c,mix(c,2,.32))
    maximum=20100-count(b.k)-count(b.detv)
    cuts=[];foot=[]
    for R,c,cap,mat in outcrops:
        for l,h in zip(R,R[1:]):
            for j in range(len(l)):
                a,b0,d,f=l[j-1],h[j-1],l[j],h[j]
                if b0[1]<2:continue
                if a[1]<0:
                    k=-a[1]/(b0[1]-a[1]);foot.append(((1-k)*a+k*b0,(1-k)*d+k*f))
                if a[1]<-1:
                    k=(-1-a[1])/(b0[1]-a[1]);a=(1-k)*a+k*b0
                    d=(1-k)*d+k*f
                for o,u,v in [(a,d-a,b0-a),(f,b0-f,d-f)]:
                    n=np.cross(v,u);w=np.linalg.norm(n)
                    if w<13:continue
                    cuts.append((w,o,u,v,n/w,c,cap))
    # Work largest faces first, without imposing a uniform density.
    cuts.sort(key=lambda q:-q[0])
    for area,o,u,v,n,c,cap in cuts:
        if len(P)>maximum*.57:break
        if n[1]<-.85:continue
        if n[1]>.42 and i in (0,12):
            c=4;cap=4
        vertical=i in (2,3,4,7,10,13,15)
        L=np.linalg.norm(v);W=np.linalg.norm(u)
        for k in range(min(6,1+int(area/360))):
            if k and r(0,1)<.15:continue
            a=r(.05,.36);t=r(.07,.53);span=1-a-t
            center=o+u*a+v*t
            if center[1]<23 and abs(center[0])<9:continue
            if i==14 and abs(np.hypot(center[0],center[2])+.92*center[1]-83)<6:continue
            scale=min(2.4,area**.5*.051)
            if vertical and k%3!=2:
                U=u*min(.056,span*.22)*r(.48,1.72);D=v*min(t*.98,span*.82)*r(.72,1)
            else:
                U=u*min(a*.96,span*.92)*r(.72,1.06);D=v*min(.079,span*.3,scale/L)*r(.45,1.6)
            col=mix(c,1,.25)*r(.65,1.29)
            top=mix(c,cap,.65)
            boss(center-n*scale*.18,-U,D,n,scale*r(.48,1.46),col,top)
            # dark hairline and stain running away from the split
            if k%2==0:
                l=center+n*.09
                T1=l+v*min(span,.48);T2=l-v*t*.92
                tri(l-u*.015,l+u*.023,T2,C(c)*.47)
                tri(l-u*.015,T1,l+u*.023,C(c)*.52)
    rng.shuffle(foot)
    for a,d in foot:
        if len(P)>maximum*.81:break
        q=a+(d-a)*r(.12,.89);q[1]=0
        if abs(q[0])<10 or i==14:continue
        s=r(1.4,4.6)
        for j in range(5):
            u=q+polar(2.4*j,s*(.2+.49*j))
            if abs(u[0])<8:continue
            stone(u,s/(1+j*.53),mix(1,2,r(0,1)),r(.63,1.5))
    # Smaller stones in clusters alongside the worn centre, aligned to grade.
    for a,q in zip(path,path[1:]):
        dv=q-a;w=norm(np.cross(dv,Y));pitch=norm(np.cross(w,dv))
        for k in range(max(1,round(np.linalg.norm(dv)*.71))):
            if len(P)>maximum-60:break
            p=a+dv*r(.045,.95);sgn=rng.choice([-1,1]);p+=w*sgn*r(2.34,4.4)
            if np.linalg.norm(p-A(b.anchor['sign']))<1.63:continue
            s=r(.18,.51)
            for j in range(4):
                st=s/(1+.66*j)
                u=p+norm(dv)*r(-1.1,1.1)+w*r(-.52,.52)
                boss(u-pitch*.11*st,w*st,norm(dv)*st*.67,pitch,st*r(.48,.99),mix(1,2,r(0,1)),2)
    if P:faces(P,T,layer)


def accents(i):
    # Features which interrupt the bedding, following the particular rock type.
    r=rng.uniform
    if site=='last':
        for j in range(6):
            p=V(15+11*sin(j*2.6),28+5*j,16)
            for k in range(3):
                flake(p+Y*k*.7,1.8-k*.37,.79,1.49-.29*k,3,yaw=34*k)
    if site=='jade':
        for x,z,y,w in [(-15,32,154,7),(25,29,81,5)]:
            for j in range(21):
                u=V(x+r(-1,1)*w,z*.01,z+r(6,10))
                flake(u,r(.8,2.3),r(.5,3.5),r(.8,2.6),'c6fffa','marble',j*33,20*sin(j))
                if j%2==0:
                    up=u+V(-.2,y*r(.2,.88),-5)
                    rod(u,up,r(.064,.15),'bdfaff',.03,mat='glassdark',e=.17,n=4)
            # root ladder in the blue chamber behind the water
            for side in [-1,1]:
                tube([V(x+side*2,h,z-5+.6*sin(h*.31)) for h in range(-2,51,4)],[.48]*14,1,7,'junglebark')
                b.colbox((x+side*2,24,z-5),(.92,52,1.1))
            for k in range(37):
                h=1.26*k
                rod(V(x-2,h,z-5+.6*sin(h*.31)),V(x+2,h+.4*sin(k),z-5+.6*sin(h*.31)),.22,2,.16,mat='bark',n=5,solid=k%3==0)
    if site=='ember':
        for s in [-1,1]:
            for j in range(7):
                u=s*(16+j*6);z=26-3*j;h=42+12*sin(j)-3*j
                p=V(u,1,z+5)
                tube([p,p+V(s*4,.65*h,-1),p+V(s*6,.73*h,-1),p+V(s*7,.96*h,-2)],[.16,.46,.31,.04],5,5,'paint',.9)
    if site=='cinder':
        for j in range(11):
            z=7*j-36;h=68+22*sin((z+48)*.036)
            p=V(-29,h*.39,z)
            tube([p,V(-20,h*.61,z),V(-11,h*.76,z),V(10,h*.85,z),V(25,h*.76,z)],[1,2,3,1.75,.32],mix(4,5,.46),7,'clinker',.12)
            if j%2:
                crag(30+3*sin(j),z,6,9,29+16*sin(j*6.83),-11,-2,t=.13,c=1,cap=2,n=7,lod=False,solid=False)
        for j in range(6):
            x=-52+5*sin(j);z=-31+12*j;h=75+18*cos(j*6)+7*sin(j*41)
            for k in range(3):
                # broken, incandescent rim around each vent
                flake(V(x-10+4*cos(2.1*k),h-.9,z+4*sin(2.1*k)),2.6,3.6,1.32,1,'clinker',-k*120)
    if site=='fen':
        for j in range(19):
            a=tau*j/19
            for s in [-1,1]:
                q=polar(a,27,51)
                t=V(-23+24*cos(a),78+25*sin(a),-16+6*cos(a))
                tube([q,V(-9,62,-12)+polar(a,19),t,t+V(-9,9,-3),t+V(9*s-16,14+7*sin(j*s),-14)],[3.6,3,1.7,1.5,.14],mix(0,2,r(.12,.87)),6,'junglebark')
            if abs(cos(a))>.35:
                q=polar(a,30,41)
                tube([q,q-Y*12,q-Y*24+polar(a+.55,8),polar(a+.2,42,1)],[1.63,1.34,.82,.16],2,6,'junglebark')
    if site=='dusk':
        for j in range(11):
            a=j*tau/11;p=polar(a,19,0)
            if abs(p[0])<6:continue
            q=p+polar(a,4,9+3*sin(j))
            rod(p-Y,q,1.6,1,.7)
            with b.at(q,(0,j*71,13)):
                D=ellipse(9,.96,.11)
                skin([D*.92,D*4+Y*1.2],[5],None,4,'sinew',.35)
                skin([D*4+Y*1.2,D*3+Y*2.31],[4],2,None,'cliff')
    if site=='hollow':
        for j in range(54):
            a=2.4*j;q=polar(a,47+6*sin(j))
            y=34+.39*q[0]
            curtain(q+Y*(y+2),r(5,13),r(.36,.79),0,polar(a,1.3),True)
            if abs(q[0])>9:
                v=q-Y*2
                rod(v,v+Y*(7+3*cos(j)),.88,5,.04,n=5,mat='marble',e=.48)
        for j in range(22):
            u=polar(2.4*j,16+j%4*3)
            p=u+Y*(34+.39*u[0])
            rod(p+3*Y,p-Y*(4+3*sin(j*4)),1.06,5,.08,n=5,mat='marble',e=.53)
    if site=='iron':
        for j in range(46):
            q=polar(j*2.4,12+4*sin(j),0)*V(1,1,.54)+V(-25,0,45)
            flake(q-Y*.35,1.2,1.1,.61,mix(1,4,.32),yaw=j*76)
        for side in [-1,1]:
            for k in range(36):
                z=25+k*1.32;y=.25+(73-z)*15.75/49
                rod(V(1.81*side,y-.03,z),V(2.53*side,y-.03,z),.11,0,n=4)
    if site=='fold':
        for j in range(72):
            a=pi*.5+j*tau/24;q=polar(a,89-j*.96,.24+j*1.04)
            for k in range(3):
                w=polar(a+k*.087,89.7-j*.96,.24+j*1.04+k*.346)
                if j in (0,23,24):continue
                if j%8 not in (2,7):
                    flake(w-Y*.8,4.1-j*.041,2.6+sin(j*7),2.36,mix(6,4,r(.04,.46)),'forest',90-a*57)
            if j%4==0:
                x,y,z=q
                crag(x,z,2.8,3.5,y+1,-1,0,y-12,.9,2,3,n=6,lod=False,solid=False,mat='cliff')
def plants(i):
    if i not in (0,1,2,3,4,5,6,10,11,12,13,14,15):return
    rng2=random.Random(199+i);r=rng2.uniform
    P=[];T=[]
    # Broad leaves and pennants grow out of fixed sockets in the surface.
    def tuft(p,h):
        c,tip={2:('672d49','d783aa'),3:('555932','adb752'),5:('2d664a','9dc056'),6:('4f3462','dc84ba'),
            10:('736654','d1b683'),11:('c29241','ffdd77'),13:('3b4b45','b5b68c'),15:('7e4134','f9c665')}.get(i,(4,5))
        for j in range(5):
            a=r(0,tau);w=polar(a+pi*.5,h*r(.072,.17));q=p-Y*h*.15
            v=polar(a,h*r(.3,.7),h*r(.62,1.41))
            t=q+v+X*h*(.57 if i==11 else .12)
            m=q+.43*v+Y*h*.11
            for abc,tt in [([q,m-w,t],[C(c)*.52,C(c),C(tip)]),([q,t,m+w],[C(c)*.64,C(tip),C(c)])]:
                P.extend([abc,abc[::-1]]);T.extend([tt,tt[::-1]])
    p=np.concatenate([a['p'] for a in b.k['s']])
    bb=BVHTree.FromPolygons(p.reshape(-1,3).tolist(),np.arange(len(p)*3).reshape(-1,3).tolist(),all_triangles=True)
    for a,q in zip(path,path[1:]):
        side=norm(np.cross(q-a,Y))
        for j in range(math.ceil(np.linalg.norm(q-a)*.82)):
            u=a+(q-a)*r(.01,.99)+side*rng2.choice([-1,1])*r(2.56,4.38)
            if len(P)<2040:tuft(u,r(.36,1.2))
    before=count(b.k)+count(b.detv)
    for j in range(295):
        if len(P)>4900 or len(P)+before>25000:break
        o=polar(j*2.4,r(6,71),189)
        v,n,k,d=bb.ray_cast(mathutils.Vector(o),mathutils.Vector(-Y),188)
        if v and n.y>.57 and v.y>5 and abs(v.x)>5:
            if i==14 and abs(math.hypot(v.x,v.z)+.92*v.y-83)<5:continue
            tuft(A(v),r(.7,2.91))
    if P:faces(P,T,'grass')

def survey(i,geometry,marks):
    """Ground-relative perspective views using Blender's BVH. Unlike the
    modelling turntable these clip the buried skirts at y=0 and include haze."""
    studies=['front','right','back','left','foot','passage','ledge','near','far','3km','12km','night','hero']
    V3=mathutils.Vector
    near=geometry['mesh']+geometry['det']
    pts=np.concatenate([p[0] for p in near]).reshape(-1,3)
    lo,hi=pts.min(0),pts.max(0);x,_,z=(hi+lo)*.5;h=hi[1];width=max(h*1.59,max((hi-lo)[[0,2]])*1.3)
    pivot=V(x,h*.48,z);a=[22,27,18,31,17,19,-23,29,36,25,16,23,24,34,35,15][i]*pi/180
    foot=marks['foot'];ledge=marks['ledge'];sign=marks['sign']
    for far in (False,True):
        packets=geometry['far'] if far else near
        P,N,Cc,emit=[np.concatenate(q) for q in zip(*packets)]
        tree=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist(),all_triangles=True)
        ray=tree.ray_cast
        for shot in studies:
            if '--compass' in args and shot not in studies[:4]:continue
            if far!=(shot in ('far','3km','12km')):continue
            az=dict(front=0,right=pi/2,back=pi,left=-pi/2).get(shot,a)
            D={'near':900,'far':900,'3km':3000,'12km':12000}.get(shot,400)
            high=shot=='hero'
            night=shot=='night'
            p=V(x+D*sin(az),h*1.64 if high else (2 if D>900 else .21*h),z+D*cos(az))
            t=pivot
            w=512 if high else 224
            H=round(w*.75)
            lens=width/D
            if shot in studies[:4]:
                lens*=1.19
            if D>900:lens=h*(5.6 if D==12000 else 2.6)/D
            if shot=='foot':p=foot+Y*1.64;t=ledge+Y*14;lens=1.9
            if shot=='passage':
                p=path[1]+Y*1.72;t=ledge+Y*4;lens=1.98
            if i==14:
                if shot=='foot':t=foot-X*20+Y*4
                if shot=='passage':p=path[len(path)//2]+Y*1.68;t=p+X*25+Y*5
            if shot=='ledge':
                p=ledge+Y*1.65+norm(ledge-foot)*1.8 if i!=14 else ledge+Y*1.67-X*1.5
                t=sign+Y*.99;lens=1.9
            d=norm(t-p);u=norm(np.cross(d,Y));v=np.cross(u,d)
            U,J=np.meshgrid(np.arange(w)+.5-w/2,H/2-.5-np.arange(H))
            rays=norm(d+(U.ravel()[:,None]*u+J.ravel()[:,None]*v)*lens/w)
            p0=V3(p)
            hit=[ray(p0,r,18000) for r in map(V3,rays.tolist())]
            index=np.fromiter((q[2] if q[2]!=None else -1 for q in hit),int,len(hit))
            length=np.fromiter((q[3] or 20000 for q in hit),float,len(hit))
            ground=p[1]/np.maximum(-rays[:,1],1e-6)
            land=(ground<=length)&(ground<18000)
            index[land]=-1;length[land]=ground[land]
            pt=p+rays*length[:,None]
            ok=index>=0
            f=index[ok]
            sun=norm(V(.81,.28,.64) if night else V(-.89,1,.57))
            key=V(1.16,.47,.22) if night else V(1.07,.89,.69)
            sky=V(.107,.126,.26) if night else V(.58,.74,.89)
            air=V(.63,.34,.29) if night else V(1,.948,.8)
            fade=np.exp(-abs(rays[:,1])*5)[:,None]
            background=air*fade+sky*(1-fade)
            color=background.copy()
            A1,B1,D1=P[f].transpose(1,0,2);e1=B1-A1;e2=D1-A1;r1=pt[ok]-A1
            n=np.cross(e1,e2)
            dot=lambda a,b:(a*b).sum(axis=1)
            inv=1/np.maximum(dot(n,n),1e-12)
            v1=dot(n,np.cross(r1,e2))*inv;v2=dot(n,np.cross(e1,r1))*inv
            bary=np.clip(np.stack([1-v1-v2,v1,v2],1),0,1)[:,:,None]
            normal=norm((N[f]*bary).sum(1))
            c=(Cc[f]*bary).sum(1);albedo=c[:,:3]
            light=V3(sun)
            def shade(Q):
                return np.fromiter((.08 if ray(pt,light,400)[0] else 1 for pt in map(V3,Q.tolist())),float,len(Q))
            brightness=np.maximum(0,normal@sun)
            mask=brightness>0
            brightness[mask]*=shade(pt[ok][mask]+normal[mask]*.06)
            ambient=(.096 if night else .47)*V(.72,.89,1.17)
            lit=c[:,3:4]*ambient*(.91+.29*normal[:,1:2])+brightness[:,None]*key
            color[ok]=albedo*(lit+emit[f,None]*2.1)
            dirt=V(.18,.174,.138)
            color[land]=dirt*ambient
            L=land&(np.abs(pt[:,0])<350)&(np.abs(pt[:,2])<350)
            color[L]+=dirt*key*sun[1]*shade(pt[L]+Y*.015)[:,None]
            color[land&~L]+=dirt*key*sun[1]
            fog=np.exp(-length[:,None]/13500)
            color=fog*color+(1-fog)*background
            color=np.clip(color*(2.51*color+.03)/(color*(2.43*color+.59)+.14),0,1)
            im=Image.fromarray((255*color.reshape(H,w,3)**.455).astype('uint8'))
            im.save(OUT/(name+'_'+shot+'.png'))
    print('SURVEY',name,flush=True)

def panels():
    for group,labels in [('vista',['hero']),('compass',['front','right','back','left']),('walk',['foot','passage','ledge']),('range',['near','far','3km','12km','night'])]:
        wide=group=='vista'
        for j in range(1 if wide else 2):
            n=4 if wide else len(labels)
            w=512 if wide else 224
            h=3*w//4
            sheet=Image.new('RGB',(n*w,(4 if wide else 8)*h))
            for k,f in enumerate(sites if wide else sites[j*8:j*8+8]):
                for z,l in enumerate(labels):
                    im=Image.open(OUT/('vi_'+f.__name__+'_'+l+'.png')).convert('RGB')
                    ImageDraw.Draw(im).text((8,h-18),f.__name__.upper()+'    '+l,fill='white',stroke_width=1,stroke_fill='#25232f')
                    m=k*len(labels)+z
                    sheet.paste(im,(w*(m%n),h*(m//n)))
            sheet.save(OUT/(group+('' if wide else str(j+1))+'.jpg'),quality=94)

def verify():
    # Reread actual GLB buffers. The collider has millimetre rounding.
    rows=[];peak=0
    for i,fn in enumerate(sites):
        init(i,fn)
        raw=(MODELS/(name+'.glb')).read_bytes()
        n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n])
        def get(a,dtype):
            view=doc['bufferViews'][doc['accessors'][a]['bufferView']]
            return np.frombuffer(raw,dtype,view['byteLength']//4,offset=n+28+view['byteOffset'])
        parts={};marks={};geometry={}
        for o in doc['nodes']:
            label=o['name']
            if label.startswith('at_'):
                marks[label[3:]]=A(o['translation'])
                continue
            faceset=[];geometry[label]=[]
            for p in doc['meshes'][o['mesh']]['primitives']:
                vertices=get(p['attributes']['POSITION'],'<f4').reshape(-1,3)
                assert np.isfinite(vertices).all()
                ind=get(p['indices'],'<u4').reshape(-1,3)
                faceset.append(vertices[ind])
                if label!='col':
                    att=p['attributes']
                    normals=get(att['NORMAL'],'<f4').reshape(-1,3)[ind]
                    colors=get(att['COLOR_0'],'<u4').view('u1').reshape(-1,4)[ind]/255.
                    emit=get(att['TEXCOORD_1'],'<f4').reshape(-1,2)[ind[:,0],1]
                    geometry[label].append((faceset[-1],normals,colors,emit))
            parts[label]=np.concatenate(faceset)
        near=np.concatenate([parts['mesh'],parts['det']])
        far=parts['far'];col=parts['col']
        print(name,len(near),len(far),len(col),marks)
        assert len(near)<=26000 and len(far)<=1100 and len(col)<=1500
        assert all(np.allclose(marks[k],b.anchor[k]) for k in ('foot','ledge','sign'))
        assert len([k for k in marks if k.startswith('warm')])<=2
        assert audit(col,'collider',True) and audit(near,'surface')
        pts=near.reshape(-1,3);lo=pts.min(0);hi=pts.max(0)
        assert lo[1]<=-25 and 60<=hi[1]<=180
        size=(hi[0]-lo[0],hi[1],hi[2]-lo[2])
        r=math.ceil(np.linalg.norm(pts[pts[:,1]<=3][:,[0,2]],axis=1).max())
        mk=lambda k:','.join('%g'%round(float(x),2) for x in marks[k])
        rows.append('| '+' | '.join([name,regions[i][0],' × '.join(str(round(float(v))) for v in size),str(r),f'{len(near)} / {len(far)} / {len(col)}',mk('foot'),mk('ledge'),mk('sign')])+' |')
        if '--survey' in args:survey(i,geometry,marks)
    if '--survey' in args:panels()
    (OUT/'measures.txt').write_text('\n'.join(rows),encoding='utf8')
    if '--notes' in args:
        intro="""# Sixteen countries · placement sheet

All dimensions are metres at unit scale. Size is X × height above grade × Z. R is the rounded-up horizontal radius from the origin to the widest near vertex at or below 3 m, including buried toes. Triangle counts include close details in near. Coordinates are local X,Y,Z, with +Z toward the approach except on Fold. Each site has one warm lantern at the sign. All pieces are static.

| Model | Country | Size | R | Near / far / collision | Foot | Ledge | Sign |
|---|---|---:|---:|---:|---|---|---|
"""
        tail="""

Follow the worn centre uphill. On Fold head west under the sarsen gate and follow the spiral for one turn. Fen and Halcyon have low passages under the roots and stone arch. Keep Last's bright face toward local +Z. Jade uses the kit's glass primitive with the available glassdark layer. Its root ladder has simplified collision. Ember's veins are fixed at 0.9 emission and Dusk's gills at 0.35.

**Checks.** Rebuild with Blender in background mode from tools using vistas2.py. Add `-- --verify --survey` on a second run for the exported GLB ray walks and picture sheets. See [overview](pictures/vista.jpg), [walk log](pictures/walks.txt), compass, walk and range sheets in pictures. The range pairs use the same 900 m camera, then 3 km and 12 km with telephoto framing, then dusk. Previews use vertex colour, baked shade and emission. Game textures, transparency and terrain blending need an in-engine check. Fine ivy, foliage and loose scree thin out at the distance switch.
"""
        (H.parent/'NOTES.md').write_text(intro+'\n'.join(rows)+tail,encoding='utf8')
    print('PASS',len(rows),'landforms')

def init(i,fn):
    global b,rng,site,name,path,palette,layer,road,options,outcrops,idx
    idx=i
    site=fn.__name__;name='vi_'+site
    b=B(i+10);rng=random.Random(7342+i);path=[];options=[];outcrops=[]
    _,layer,pal=regions[i];palette=list(map(hexc,pal.split()))
    road=mix(1,2,.4)
    fn()
    b.mark('foot',path[0]);b.mark('ledge',path[-1])
    b.mark('sign',path[-1]+(Z*4 if i==14 else X*3.8))
def status():
    for _,cost,func in sorted(options,key=lambda q:q[0]):
        if cost+count(b.farv)<=1100:
            with b.far():func()
    b.crisp()
    print(name,count(b.k)+count(b.detv),count(b.farv),len(np.concatenate(b.col)),flush=True)
def bake(mesh):
    """Cosine weighted sky visibility. Share rays between coincident corners
    with the same incident normal, including splits across material layers."""
    ds=mesh['s']
    P=np.concatenate([d['p'] for d in ds])
    N=np.concatenate([d['n'] for d in ds]).reshape(-1,3)
    O=(P*.965+P.mean(1,keepdims=True)*.035).reshape(-1,3)+N*.042
    tree=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist(),all_triangles=True)
    _,ix,inv=np.unique(np.concatenate([O*2,N*3],1).round().astype('i2'),axis=0,return_index=True,return_inverse=True)
    n=N[ix];u=norm(np.cross(n,np.where(abs(n[:,1:2])>.9,X,Y)));v=np.cross(n,u)
    origin=list(map(mathutils.Vector,O[ix].tolist()))
    shade=np.zeros(len(ix))
    ray=tree.ray_cast
    for j in range(10):
        z=(j+.5)/10
        L=(u*cos(j*2.4)+v*sin(j*2.4))*math.sqrt(1-z)+n*math.sqrt(z)
        shade+=np.fromiter((1-.7*(ray(o,d,17)[3] or 17/.7)/17 for o,d in zip(origin,map(mathutils.Vector,L.tolist()))),float,len(ix))
    ao=np.maximum(.2,1-.103*shade)[inv.reshape(-1,3)]
    a=0
    for d in ds:
        m=len(d['p']);d['c'][...,3]*=ao[a:a+m];a+=m
def build():
    for i,fn in enumerate(sites):
        if any(not a.startswith('--') for a in args) and fn.__name__ not in args:continue
        init(i,fn)
        accents(i)
        relic(i)
        erosion(i)
        plants(i)
        status()
        weather()
        if not draft:
            assert count(b.k)+count(b.detv)<=26000 and count(b.farv)<=1100 and len(np.concatenate(b.col))<=1500
        walkable=audit(np.concatenate(b.col),'collider') & audit(np.concatenate([a['p'] for a in b.k['s']]),'surface')
        if not draft:assert walkable,site
        if '--stats' not in args:
            if not draft:
                bake(dict(s=b.k['s']+b.detv['s']))
                bake(b.farv)
            b.save(name,0)


def photos():
    old=sys.argv;sys.argv=['preview.py','--']
    m=runpy.run_path(str(H/'preview.py'));sys.argv=old
    S=bpy.context.scene;S.cycles.samples=2 if draft else 5;S.cycles.use_denoising=not draft;S.cycles.max_bounces=1
    S.render.threads_mode='FIXED';S.render.threads=6;S.render.use_persistent_data=True;S.view_settings.look='AgX - Medium High Contrast'
    S.render.resolution_percentage=100
    for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.mesh.primitive_plane_add(size=50000,location=(0,0,-.01))
    g=bpy.context.object;gm=bpy.data.materials.new('soil');gm.use_nodes=True
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.118,.114,.087,1);g.data.materials.append(gm)
    world=bpy.data.worlds.new('sky');S.world=world;world.use_nodes=True
    sun=bpy.data.lights.new('sun','SUN');sun.angle=.034
    ob=bpy.data.objects.new('sun',sun);S.collection.objects.link(ob)
    cam=bpy.data.cameras.new('camera');cam.clip_start=.08;cam.clip_end=24000
    co=bpy.data.objects.new('camera',cam);S.collection.objects.link(co);S.camera=co
    def v(p):return mathutils.Vector((p[0],-p[2],p[1]))
    for i,f in enumerate(sites):
        if any(not a.startswith('--') for a in args) and f.__name__ not in args:continue
        nm='vi_'+f.__name__;objs=[]
        bpy.ops.import_scene.gltf(filepath=str(MODELS/(nm+'.glb')))
        marks={}
        for o in bpy.context.selected_objects:
            part=o.name.split('.')[0]
            if o.type!='MESH':
                marks[part]=V(o.location.x,o.location.z,-o.location.y)
                continue
            if part=='col':o.hide_render=True;continue
            m['opt'].update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for slot in o.material_slots:slot.material=m['material']('surface')
            objs.append((o,part))
        points=A([list(o.matrix_world@mathutils.Vector(c)) for o,q in objs if q=='mesh' for c in o.bound_box])
        lo,hi=points.min(0),points.max(0);h=hi[2];x,zz,_=(lo+hi)*.5
        r=max((hi-lo)[:2]);wid=max(h*1.62,r*1.23)
        a=[18,24,19,28,18,18,-17,36,27,21,18,18,18,30,31,13][i]
        for shot in shots:
            night=shot in ('night','dusk');far=shot in ('far','12km','3km')
            for o,q in objs:o.hide_render=far!=(q=='far')
            world.node_tree.nodes['Background'].inputs[0].default_value=(.055,.077,.156,1) if night else (.4,.549,.778,1)
            sun.energy=.71 if night else 4.1;sun.color=(1,.54,.29) if night else (1,.859,.68)
            ob.rotation_euler=(math.radians(81 if night else 51),0,math.radians(54 if night else -56))
            ang=math.radians(dict(front=0,right=90,back=180,left=-90,night=-a).get(shot,a))
            D=dict(far=900,near=900,**{'12km':12000,'3km':3000}).get(shot,400)
            t=V(x,h*.46,-zz);p=V(D*sin(ang),2 if D>900 else h*(1.23 if shot=='hero' else .26),D*cos(ang))+V(x,0,-zz)
            w=wid*(4.8 if D==12000 else 2.4 if D==3000 else 1)
            cam.lens=36*D/w
            foot,ledge,sign=[marks['at_'+s] for s in ('foot','ledge','sign')]
            if shot=='foot':p=foot+Y*1.72;t=ledge+Y*12;cam.lens=19
            if shot=='passage':p=foot*.35+ledge*.65+Y*3.2;t=ledge+Y*3;cam.lens=20
            if shot=='ledge':p=ledge+Y*1.62-Z*2;t=sign+Y*.92;cam.lens=20
            if i==14:
                if shot=='foot':t=foot-X*20+Y*4
                if shot=='passage':p=V(0,14.5,-71.48);t=p+X*20+Y*4
                if shot=='ledge':p=ledge+Y*1.62+Z*2;t=sign+Y
            co.location=v(p);co.rotation_euler=(v(t)-v(p)).to_track_quat('-Z','Y').to_euler()
            S.render.resolution_x=size;S.render.resolution_y=round(size*.75)
            S.render.filepath=str(OUT/(nm+'_'+shot+'.png'))
            bpy.ops.render.render(write_still=True)
        for o in list(bpy.context.selected_objects):bpy.data.objects.remove(o,do_unlink=True)
        print(nm,'photographed',flush=True)
    sheets()
def sheets():
    tab=next((s.split('=')[1] for s in args if s.startswith('--tab=')),'atlas')
    cols=4 if len(shots)==1 else len(shots)
    thumb=min(400,1600//cols)
    if len(shots)>1:thumb=min(thumb,260)
    h=round(.75*thumb)
    page=Image.new('RGB',(thumb*cols,h*(16 if len(shots)>1 else 4)))
    for i,f in enumerate(sites):
        for j,v in enumerate(shots):
            file=OUT/('vi_'+f.__name__+'_'+v+'.png')
            if not file.exists():continue
            im=Image.open(file).convert('RGB').resize((thumb,h),Image.Resampling.LANCZOS)
            ImageDraw.Draw(im).text((6,h-16),f.__name__.upper()+'   '+v,fill='white',stroke_width=1,stroke_fill='#1f2533')
            k=i*len(shots)+j
            page.paste(im,((k%cols)*thumb,(k//cols)*h))
    page.save(OUT/(tab+'.jpg'),quality=93)
