"""The Sleepwalker: the brother of the one who sleeps in the lake. A hundred and fifty metres of carved stone who got up without waking and walks round the island through the sea. Feet at y=0, facing -z.
game/scripts/wader.gd moves him; the garden on his shoulders is written to game/world/wader.json, so that you can stand on it."""
from kit import *
import json
from creatures import J,tube,stick
from nature import weathered
from castle import visage
from common import smooth,ROOT
MR='mossrock';MT='e6e2d0';BLUE='7fd8ff';GO='94845a'
GX,GZ,GR0,GR1=0.,5.,27.,15.5 # the garden: middle and half-widths
def garden(x,z): # how high the ground on his shoulders is
    u=np.clip(np.hypot((x-GX)/GR0,(z-GZ)/GR1),0,1);return 121.+2.2*np.exp(-((x-15)**2+(z-8)**2)/60)+1.3*np.exp(-((x+15)**2+(z-9)**2)/45)+.35*np.sin(x*.42+1)*np.cos(z*.5)-3.2*smooth(.80,1.,u)
def wader():
    b=B(401);r=b.r;K=6.4
    R=[('root','',(0,72,0)),('chest','root',(0,92,1)),('neck','chest',(0,117,-7)),('head','neck',(0,122,-10))]
    for s,x in(('l',-1),('r',1)): R+=[('arm_'+s,'chest',(x*31,114,0)),('fore_'+s,'arm_'+s,(x*37,82,3)),('hand_'+s,'fore_'+s,(x*39,51,-3)),('leg_'+s,'root',(x*12,70,0)),('shin_'+s,'leg_'+s,(x*13,39,-2)),('foot_'+s,'shin_'+s,(x*13,8,1))]
    JN,ix=J(R);St=lambda bn,f: stick(b,ix,bn,f);sd=[0]
    def mass(p0,p1,r0,r1,n=17,m=18,mid=None,**k): # a limb of layered rock between two points, thickest where mid says
        sd[0]+=1;p0,p1=np.array(p0,float),np.array(p1,float);r0,r1=np.array(r0,float),np.array(r1,float)
        def rad(t):
            q=r0*(1-t)+r1*t
            if mid is not None: q=q+(np.array(mid)-(r0+r1)/2)*np.sin(np.pi*t)
            return tuple(q*(1-max(0,(t-.90)/.10)**2.4*.55)*(1-max(0,(.10-t)/.10)**2.4*.55))
        q=dict(layer=MR,tint=hexc(MT)*(.88+.2*r.random()),bed=3.1,cut=.05,lump=.12,joints=6,soft=.35,solid=False);q.update(k);weathered(b,lambda t:tuple(p0+(p1-p0)*t),rad,n,m,900+sd[0],**q)
    ro=lambda p,s,t=MT,n=3,c=9: b.rock(p,s,MR,hexc(t)*(.85+.25*r.random()),n,.16,.6,c)
    band=lambda p,rx,rz,h=2.2,t=GO: b.loft([((p[0],p[1]-h/2,p[2]),rx,rz),((p[0],p[1]+h/2,p[2]),rx,rz)],'gold',t,14,smooth=False)
    def root():
        mass((0,58,0),(0,90,1),(17,12),(16,12.5),24,18)
        for i in range(15): # a skirt of hanging slabs, some of them lost
            a=i/15*2*np.pi+.1
            if i in(3,9): continue
            c,s=np.cos(a),np.sin(a);fr=abs(s);L_=17+5*r.random()-7*max(0,-s);p=np.array([c*20.5,79.,s*16.])
            with b.at(p,(0,-np.degrees(a)+90,0)):
                with b.at((0,0,0),(-7,0,0)): b.box((0,-L_/2,0),(7.0,L_,2.2),MR,hexc(MT)*(.8+.3*r.random()),.35,taper=1.);b.box((0,-L_+2.2,1.15),(5.0,.8,.35),'gold',GO,.1);b.box((0,-L_/2,1.15),(.7,L_*.6,.3),'gold',GO,.1)
        b.loft([((0,76.5,0),21.5,17),((0,81.5,0),20.5,16)],MR,'c8c4ae',20,smooth=False);band((0,79,0),21.6,17.1,1.2)
    St('root',root)
    def chest():
        mass((0,80,1),(0,121,1),(15,12),(28,16.5),30,26,mid=(25,16),joints=8)
        for x in(-1,1): ro((x*23,113,1),(13,9.5,13));ro((x*11,106,-13),(10,8.5,5.5));ro((x*8.5,94,-11.5),(7,5.5,4));ro((x*17,103,10),(12,13,8))
        for x in(-1,1): # the lines he was made along, still lit
            for q in([(0,99,-18.6),(6,102,-19.0),(12,109,-18.2),(20,113,-15.6)],[(0,96,-18.),(5,90,-16.2),(7,84,-15.2)]): b.loft([((x*p[0],p[1],p[2]),.55,.55) for p in q],'paint',BLUE,5,smooth=False,emit=1.5)
        b.cyl((0,98,-15),(0,98,-18.4),4.6,4.2,MR,'c8c4ae',14);b.cyl((0,98,-18.4),(0,98,-18.9),2.7,2.5,'paint',BLUE,12,emit=2.);b.cyl((0,98,-17.6),(0,98,-18.7),3.7,3.6,'gold',GO,14)
        n=40;U=np.linspace(-1,1,n+1);V=np.linspace(-1,1,25);X=np.array([[(GX+u*GR0*np.sqrt(1-v*v/2),GZ+v*GR1*np.sqrt(1-u*u/2)) for u in U] for v in V]);H=garden(X[...,0],X[...,1]);Q=np.stack([X[...,0],H,X[...,1]],-1);e=1e-1
        N=np.stack([-(garden(X[...,0]+e,X[...,1])-H)/e,np.ones_like(H),-(garden(X[...,0],X[...,1]+e)-H)/e],-1);N/=np.linalg.norm(N,axis=-1,keepdims=True);j,i=np.mgrid[0:24,0:n];q=np.stack([j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1],-1).reshape(-1,4);F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);b.tri(Q.reshape(-1,3)[F],N.reshape(-1,3)[F],None,'grass',hexc('a8ac6c')[None,None]*np.ones((len(F),3,1)))
        for i in range(34): # its broken edge
            a=i/34*2*np.pi;c,s=np.cos(a),np.sin(a)
            if s<-.72 and abs(c)<.62: continue
            ro((GX+c*GR0*.985,118.4+1.5*r.random(),GZ+s*GR1*.985),(3.4+1.5*r.random(),2.6+1.6*r.random(),3.+r.random()),n=2)
        for i in range(70):
            a=r.random()*6.28;c,s=np.cos(a),np.sin(a);b.card((GX+c*GR0*1.05,119+2*r.random(),GZ+s*GR1*1.05),(c*.15,-1,s*.15),(-s,0,c),3+2*r.random(),6+9*r.random(),'vine',hexc('70783c')*(.7+.5*r.random()),(c,.4,s),.9,.5,0,3)
        # a round temple somebody built up here, once he had stood still long enough
        tx,tz=-15.,8.;ty=garden(tx,tz)-.3
        b.lathe([(6.4,0),(6.4,.7),(5.8,.7),(5.8,1.3)],'castle','d8d0bc',18,(tx,ty,tz),smooth=False);b.lathe([(5.8,1.3),(0,1.31)],'flagstone','c8c0ac',18,(tx,ty,tz),smooth=False)
        for i in range(8):
            a=i*np.pi/4;h=[7.,7.,7.,7.,3.1,7.,1.4,7.][i];p=np.array([tx+np.cos(a)*4.9,ty+1.3,tz+np.sin(a)*4.9]);b.cyl(p,p+[0,h,0],.55,.47,'castle','d8d0bc',10);b.box(p+[0,.2,0],(1.5,.4,1.5),'castle','ccc4b0',.05)
            if h==7.: b.box(p+[0,h+.2,0],(1.5,.45,1.5),'castle','ccc4b0',.05)
        A=np.linspace(-np.pi/4*1.15,np.pi/4*3.15,16);b.loft([((tx+np.cos(a)*4.9,ty+9.3,tz+np.sin(a)*4.9),.85,.75) for a in A],'castle','d0c8b4',4,smooth=False)
        b.lathe([(.9,1.3),(.7,2.),(.5,2.4),(.9,3.0)],'castle','c8c0ac',10,(tx,ty,tz),smooth=False);b.rock((tx,ty+3.7,tz),(.6,.8,.6),'paint',BLUE,1,.1,.9,4,emit=2.4)
        for (x,z,h,k) in((16,9,9.,1.),(21,4,6.5,.75),(10,14,7.5,.85),(3,12,5.,.6),(-24,3,6.,.7)): # what has seeded itself
            y=garden(x,z)-.4;lean=np.array([.10*x/16*h,0,.08*h]);top=np.array([x,y+h*.72,z])+lean;b.loft([((x,y,z),.62*k,.62*k),(np.array([x,y+h*.4,z])+lean*.5,.42*k,.42*k),(top,.2*k,.2*k)],'bark','8a7860',7);R_=h*.48
            for i in range(int(70*k)):
                d=r.normal(size=3);d/=np.linalg.norm(d);d[1]=abs(d[1])*.8-.15;p=top+d*R_*np.array([1.15,.75,1.15])*(.55+.5*r.random());up=np.cross(d,r.normal(size=3));b.card(p-up/np.linalg.norm(up)*1.1*k,up,np.cross(up,d+r.normal(size=3)*.4),2.6*k,2.6*k,'broad',hexc('98945a')*(.7+.45*r.random()),d*.8+[0,.5,0],.75+.25*r.random(),.5)
        for i in range(60):
            a=r.random()*6.28;q=r.random()**.5*.85;x,z=GX+np.cos(a)*q*GR0,GZ+np.sin(a)*q*GR1
            if np.hypot(x-tx,z-tz)<7: continue
            b.card((x,garden(x,z)-.1,z),(0,1,0),(np.cos(a*3),0,np.sin(a*3)),1.6,1.0+.6*r.random(),'broad',hexc('8c9450')*(.7+.4*r.random()),(0,1,0),.9,.6)
    St('chest',chest)
    St('neck',lambda: mass((0,110,-4),(0,128,-10),(10.5,9.5),(9,8.5),16,8))
    def head():
        with b.at((0,117,-16.),(0,180,0)):
            with b.at((0,0,0),(8,0,0)):
                visage(b,K,3,MR,MT,2,.8,None,1.36)
                k=K/11.;b.loft([((0,1*k,-4.5*k),10.4*k,9.4*k),((0,8*k,-3.2*k),14.8*k,12.6*k),((0,20*k,-2.8*k),16.4*k,14.6*k),((0,31*k,-2.8*k),16.1*k,14.2*k),((0,37.4*k,-2.8*k),15.*k,13.4*k),((0,40.8*k,-2.6*k),12.4*k,10.8*k),((0,43.*k,-2.6*k),7.6*k,6.6*k),((0,43.8*k,-2.6*k),1*k,1*k)],MR,'c6c4ae',22,smooth=False)
                for q in(-1,1): b.loft([((q*(1.9+3.1*t),12.35+.22*np.cos(t*3.1),9.3-1.5*t*t),.13,.10) for t in np.linspace(0,1,5)],'paint',BLUE,4,smooth=False,emit=2.2) # light under the lids
                for i in range(11):
                    a=(12+i*15.6)*np.pi/180;L_=[9.,7.5,12.6,3.,10.5,17.,10.4,9.8,2.6,8.8,6.4][i]*.62;q=np.array([np.cos(a)*12.6,35.6,np.sin(a)*13.-1.])*k;d=np.array([np.cos(a)*.30,1.,np.sin(a)*.22]);d/=np.linalg.norm(d);b.loft([(q-d*1.4,.85,.6),(q+d*L_*.35,.75,.5),(q+d*L_*.8,.45,.3),(q+d*L_,.07,.07)],MR,'b0b098',6,smooth=False)
                Rh=20.;CY=14.5
                for a0,a1 in((-40,88),(104,146),(160,226)): # the halo, broken otherwise than his brother's
                    A=np.radians(np.linspace(a0,a1,max(3,(a1-a0)//7)));b.loft([((np.cos(a)*Rh,CY+np.sin(a)*Rh,-7.4),1.05,1.25) for a in A],MR,'c0bca6',6,smooth=False);b.loft([((np.cos(a)*(Rh-1.6),CY+np.sin(a)*(Rh-1.6),-6.9),.3,.34) for a in A],'gold',GO,5,smooth=False)
                for q in range(-2,14):
                    a=np.radians(q*16-6);g=Rh+3.4+(q%2)*2.2
                    if q not in(6,9,10): b.loft([((np.cos(a)*(Rh+.8),CY+np.sin(a)*(Rh+.8),-7.4),.72,.85),((np.cos(a)*g,CY+np.sin(a)*g,-7.4),.07,.08)],MR,'aca892',4,smooth=False)
                for q in(-1,0,1): b.loft([((q*6.6,CY+(1-abs(q))*6.6+q*q*1.2,-5.4),.8,.8),((q*Rh*.98,CY+(1-abs(q))*Rh*.98+q*q*2.4,-7.4),.7,.7)],MR,'94947e',6,smooth=False)
                for i in range(22): x=(-.9+1.8*i/21)*8.6;z=8.6*np.sqrt(max(0,1-abs(x/8.9)**2.6))+.6;b.card((x,18.6+.3*r.random(),z),(0,1 if i%3 else -1,.35),(1,0,-x/9),1.+.6*r.random(),.9+.9*r.random(),'broad' if i%3 else 'vine',hexc('88985c')*(.7+.4*r.random()),None,.8,.6)
    St('head',head)
    for s,x in(('l',-1),('r',1)):
        def arm():
            mass((x*31,118,0),(x*37,80,3),(9.5,9.5),(7.,7.),mid=(9.5,9.));ro((x*34,117,0),(12.5,11,12.5),n=3)
            for k in range(3): # stone shoulder plates, one above the other
                with b.at((x*(36+3.*k),119-7.*k,0),(0,0,x*-(28+13*k))): b.box((0,0,0),(15-2*k,3.,25-3*k),MR,hexc('c8c4ae')*(.9+.15*r.random()),.6,taper=.86);b.box((x*(6.6-k),.4,0),(1.,3.1,21-3*k),'gold',GO,.15)
            band((x*35.6,91,2),9.6,9.4,2.4)
        def fore():
            ro((x*37,82,3.5),(8.5,8,8.5));mass((x*37,82,3),(x*39,49,-3),(7,7),(7.4,7.4),mid=(10.,10.));[band((x*(38+.5*q),66-9*q,.2-1.7*q),10.6-.9*q,10.6-.9*q,2.) for q in(0,1)]
            for i in range(12): a=r.random()*6.28;b.card((x*37.6+np.cos(a)*10,70-14*r.random(),1+np.sin(a)*10),(0,-1,0),(-np.sin(a),0,np.cos(a)),2.5,5+8*r.random(),'vine',hexc('5c6838')*(.7+.5*r.random()),(np.cos(a),.3,np.sin(a)),.9,.5,0,3)
        def hand():
            ro((x*39,46,-3.5),(6.8,6.4,8.));b.box((x*40.6,44,-3.5),(3.4,9,13),MR,'c4c0aa',.8)
            for k in range(4): z=-9.2+3.7*k;b.loft([((x*41.2,41,z),1.9,1.85),((x*40.8,36.5,z-.4),1.85,1.75),((x*38.8,32.5,z-.6),1.65,1.6),((x*36.4,30.2,z-.4),1.2,1.2)],MR,hexc(MT)*(.85+.2*r.random()),7,smooth=False)
            b.loft([((x*37,45,-9.5),2.1,2.1),((x*34.6,40.5,-12),1.9,1.9),((x*34.,36.5,-12.),1.3,1.3)],MR,MT,7,smooth=False)
        def leg(): mass((x*11.5,75,0),(x*13,37,-2),(10.5,10.5),(8.,8.),mid=(10.8,11.));band((x*12.7,46,-1.4),10.6,10.6,1.8)
        def shin():
            ro((x*13,39.5,-3.5),(8.6,8.4,8.6));mass((x*13,40,-1.5),(x*13,5,1),(8,8),(9,9),mid=(10.6,11.))
            for i in range(20): a=r.random()*6.28;b.card((x*13+np.cos(a)*10.4,36-16*r.random(),-.5+np.sin(a)*10.6),(0,-1,0),(-np.sin(a),0,np.cos(a)),2.6,6+8*r.random(),'vine',hexc('4a5a34')*(.6+.5*r.random()),(np.cos(a),.3,np.sin(a)),.8,.7,0,3) # weed
        def foot():
            b.box((x*13,4,-4),(18,8,25),MR,hexc(MT)*.9,1.3,taper=.86);ro((x*13,7,1),(9.4,7,9.6))
            for k in range(4): b.box((x*13+(k-1.5)*4.4,2.6,-18),(4.1,5.2,6.5),MR,hexc(MT)*(.8+.2*r.random()),.9,taper=.85)
        St('arm_'+s,arm);St('fore_'+s,fore);St('hand_'+s,hand);St('leg_'+s,leg);St('shin_'+s,shin);St('foot_'+s,foot)
    lay=None
    for d in b.k['s']: # rain has greened what faces up; the sea has blackened him to the knee, and left a pale line of shells
        if d['u2'].reshape(-1,2)[0,1]>0 or d['c'].shape[-1]<3: continue
        p=d['p'].reshape(-1,3);n=norm(d['n']).reshape(-1,3);c=np.array(np.broadcast_to(d['c'],d['p'].shape[:2]+(d['c'].shape[-1],)),float);q=c.reshape(-1,c.shape[-1]);g=smooth(.45,.85,n[:,1])*.62*smooth(40,60,p[:,1]);w=smooth(41,35,p[:,1]+2.*np.sin(p[:,0]*.7)*np.cos(p[:,2]*.6));sh=np.exp(-((p[:,1]-41.5-1.5*np.sin(p[:,0]*.7)*np.cos(p[:,2]*.6))/1.3)**2)*.35
        q[:,:3]=q[:,:3]*(1-g[:,None])+g[:,None]*q[:,:3].mean(1)[:,None]*np.array([.92,1.16,.55]);q[:,:3]=q[:,:3]*(1-w[:,None]*.62)+sh[:,None]*.35;d['c']=c
    b.farv={};b.midv={};b.save('wader',14.,16,JN,ground=False)
    g=1.;xs=np.arange(-29,29.5,g);zs=np.arange(-11,21.5,g);X,Z=np.meshgrid(xs,zs);u=np.hypot((X-GX)/GR0,(Z-GZ)/GR1);T=np.hypot(X+15,Z-8);Y=garden(X,Z);Y=np.where(T<5.8,garden(-15.,8.)+1.0,np.where(T<6.6,garden(-15.,8.)+.4,Y));Y=np.where(u>.97,-1,Y)
    json.dump({'x':-29,'z':-11,'w':len(xs),'y':[round(float(v),2) for v in Y.reshape(-1)]},open(os.path.join(ROOT,'game/world/wader.json'),'w'))

if __name__=='__main__': run([wader])
