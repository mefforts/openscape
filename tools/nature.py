from kit import *
def limb(b,p,d,L,r,n=6,seg=4,layer='bark',tint='ffffff',droop=0.,wig=.18,flare=0,cap=False):
    P=[np.array(p,float)];d=norm(np.array(d,float));R=[]
    for i in range(seg): d=norm(d+b.r.normal(size=3)*wig+np.array([0,-droop,0]));P.append(P[-1]+d*L/seg)
    rr=[max(r*(1-.78*i/seg),.012) for i in range(seg+1)]
    if flare: rr[0]*=flare
    b.loft([(q,a,a) for q,a in zip(P,rr)],layer,tint,n,cap=cap);return P,rr,d
def clump(b,c,R,n,cell,tint,size,center,squash=.8,wind=.5):
    c=np.array(c,float)
    for i in range(n):
        d=norm(b.r.normal(size=3)+np.array([0,.25,0]));p=c+d*R*np.array([1,squash,1])*(.45+.5*b.r.random());nn=norm(norm(p-center)*.8+d*.6+np.array([0,.35,0]));up=norm(np.cross(d,b.r.normal(size=3)));sd=np.cross(up,norm(d+b.r.normal(size=3)*.35));t=hexc(tint)*(.80+.4*b.r.random());ao=np.clip(.42+.55*np.linalg.norm(p-center)/(R*2.3)+.18*d[1],.3,1);s=size*(.8+.45*b.r.random());b.card(p-up*s/2,up,sd,s,s,cell,t,nn,ao,-wind)
def impost(b,ctr,R,H,cell,tint):
    for i in range(4):
        a=i*.785;d=np.array([np.cos(a),0,np.sin(a)]);y=(-.12,.12)[i%2]*R;b.card(ctr+[0,y-R*.85,0],(0,1,0),d,R*2.5,R*1.7,cell,hexc(tint)*(.72+.18*(i%2)),(d[0]*.4,1,d[2]*.4),.75,.1)
    b.card(ctr+[-R*.9,R*.25,0],(1,0,.05),(0,0,1),R*2.2,R*1.8,cell,hexc(tint)*1.05,(0,1,0),1.,.1)
def gnarl(b,p,d,L,r0,r1,n,seg,wig=.2,droop=0.,layer='bark',tint='ffffff',knot=.16,twist=0.,flare=1.,cap=False):
    """a limb that thickens at knots, wanders and twists instead of tapering like a pipe"""
    P=[np.array(p,float)];d=norm(np.array(d,float));D=[d]
    for i in range(seg): d=norm(d+b.r.normal(size=3)*wig+np.array([np.sin(i*1.3)*twist,-droop,np.cos(i*1.3)*twist]));P.append(P[-1]+d*L/seg);D.append(d)
    R=[(r0+(r1-r0)*(i/seg)**.8)*(1+knot*(b.r.random()-.5)*2*(0<i<seg)) for i in range(seg+1)];E=[1+knot*(b.r.random()-.5)*1.6 for _ in R];R[0]*=flare
    b.loft([(q,a*e,a/e) for q,a,e in zip(P,R,E)],layer,tint,n,cap=cap);return P,R,D
def broad(name,seed,H,R,tint,cell='broad',nb=4,trunk=.34,tt='ffffff',lean=.10,fork=.34,dens=9,flat=.55,sub=3,roots=6,tw=.10,size=.46,far_n=5,hang=None):
    b=B(seed);r=b.r;P,rr,D=gnarl(b,(0,-.4,0),(r.normal()*lean,1,r.normal()*lean),H*fork+.4,trunk*1.15,trunk*.86,10,5,wig=.13,twist=tw,tint=tt,flare=1.7)
    for i in range(roots): # surface roots gripping the soil
        a=i*2*np.pi/roots+r.random()*.6;L_=trunk*(3.4+2.8*r.random());c_,s_=np.cos(a),np.sin(a);b.loft([((c_*trunk*.4,.75*trunk+.35,s_*trunk*.4),trunk*.42,trunk*.42),((c_*(trunk*1.2),.20+trunk*.25,s_*(trunk*1.2)),trunk*.34,trunk*.30),((c_*(trunk+L_*.5)-s_*.2*L_*(r.random()-.5),.04,s_*(trunk+L_*.5)+c_*.2*L_*(r.random()-.5)),trunk*.20,trunk*.16),((c_*(trunk+L_),-.22,s_*(trunk+L_)),.03,.03)],'bark',tt,6,cap=False)
    tips=[];top=P[-1];a0=r.random()*6.28
    for i in range(nb):
        a=a0+i*2*np.pi/nb+r.normal()*.25;up=.55+.75*r.random();L_=R*(.95+.25*r.random())*(1 if i else .8);p,q,dd=gnarl(b,top-D[-1]*.15*i,(np.cos(a),up,np.sin(a)),L_,trunk*(.62-.04*i),trunk*.16,7,5,wig=.20,tint=tt,knot=.2)
        tips.append(p[-1])
        for m in range(sub):
            k=2+m%3;s_=(-1)**m;aa=a+s_*(.7+.5*r.random());p2,_,_=gnarl(b,p[k],(np.cos(aa),.35+.65*r.random(),np.sin(aa)),R*(.42+.26*r.random()),q[k]*.60,.025,5,3,wig=.22,tint=tt);tips.append(p2[-1])
            if m<2: a3=aa+s_*.9;p3,_,_=gnarl(b,p2[1],(np.cos(a3),.6*r.random(),np.sin(a3)),R*.34,q[k]*.32,.015,4,2,wig=.25,tint=tt);tips.append(p3[-1])
    pt=np.array(tips);ctr=np.array([pt[:,0].mean(),pt[:,1].min()+.15*np.ptp(pt[:,1]),pt[:,2].mean()]);hi=pt[:,1].max()
    def pad(t,n,rad,sz):
        for i in range(n):
            a=i*2.4+r.random();q=rad*((i+.4)/n)**.5;p=t+np.array([np.cos(a)*q,(r.random()-.35)*rad*flat,np.sin(a)*q]);out=norm(p-ctr);nn=norm(out*.7+np.array([0,.75,0]));f=norm((np.array([r.normal()*.5,1,r.normal()*.5])+out*.5) if i%2 else np.array([np.cos(a*1.7),.25,np.sin(a*1.7)]));up=norm(np.cross(f,r.normal(size=3)));sd=np.cross(up,f);h=(p[1]-ctr[1])/(hi-ctr[1]+1e-6);b.card(p-up*sz/2,up,sd,sz*(.85+.4*r.random()),sz*(.85+.4*r.random()),cell,hexc(tint)*(.72+.38*r.random())*(.80+.34*np.clip(h,0,1)),nn,np.clip(.34+.52*h+.25*np.linalg.norm((p-ctr)[[0,2]])/R,.28,1),-.5)
    st_=r.bit_generator.state
    for t in tips: pad(t,int(dens*2.3),R*.36,R*size*.66)
    r.bit_generator.state=st_
    with b.mid():
        for ds in b.k.get('s',[]): b.midv.setdefault('s',[]).append({k:x.copy() for k,x in ds.items()})
        for t in tips: pad(t,dens,R*.34,R*size)
    with b.far():
        b.loft([(P[0],trunk*1.2,trunk*1.2),(P[3],trunk*.95,trunk*.95),(P[-1],trunk*.8,trunk*.8)],'bark',tt,5,cap=False)
        for i in range(nb): b.loft([(top,trunk*.6,trunk*.6),(tips[i*(1+sub+min(sub,2))],trunk*.12,trunk*.12)],'bark',tt,3,cap=False)
        for t in tips: pad(t,max(3,far_n-1),R*.38,R*size*1.45)
    with b.imp():
        y0=pt[:,1].min();hh=hi-y0+R*.5
        for i in range(3): a=i*1.05;d=np.array([np.cos(a),0,np.sin(a)]);b.card(ctr*[1,0,1]+[0,y0-R*.32,0],(0,1,0),d,R*2.5,hh*1.12,cell,hexc(tint)*(.78+.12*(i%2)),(d[0]*.4,1,d[2]*.4),.75,.1)
        b.card((ctr[0]-R,(y0+hi)/2+.1*R,ctr[2]),(1,0,.05),(0,0,1),R*2.1,R*2.1,cell,hexc(tint)*1.02,(0,1,0),1.,.1);b.loft([((0,-.3,0),trunk*1.1,trunk*1.1),(top+[0,R*.3,0],trunk*.7,trunk*.7)],'bark',tt,3)
    if hang: hang(b,tips)
    b.save(name)
def oak_a(): broad('oak_a',1,9.5,4.1,'98945a',trunk=.36)
def oak_b(): broad('oak_b',2,13.5,5.4,'7f8450',nb=5,trunk=.52,fork=.30)
def maple(): broad('maple',3,8.8,3.7,'a8743e',trunk=.32,fork=.36)
def oak_c(): broad('oak_c',101,11.4,4.6,'8b8a50',nb=3,trunk=.42,lean=.24,fork=.26,tw=.14) # leans out of the wind
def oak_d(): broad('oak_d',102,8.2,5.8,'868a54',nb=6,trunk=.50,fork=.24,flat=.42,far_n=5) # low and wide, a field oak
def oak_e(): broad('oak_e',106,14.6,4.4,'7a8450',nb=4,trunk=.46,fork=.42,flat=.70) # drawn up tall by its neighbours
def maple_b(): broad('maple_b',103,10.6,3.3,'b0623a',trunk=.30,fork=.40,flat=.70)
def maple_c(): broad('maple_c',107,7.0,3.9,'b48444',nb=5,trunk=.34,fork=.28,flat=.45)
def birch_b(): broad('birch_b',104,13.2,2.4,'c6b066',nb=5,trunk=.18,tt=(1.7,1.7,1.65),lean=.07,fork=.48,tw=.03,sub=3,dens=7,roots=4,flat=.75)
def birch_c(): broad('birch_c',108,8.4,2.8,'b2a45c',nb=3,trunk=.15,tt=(1.7,1.7,1.65),lean=.30,fork=.38,tw=.06,sub=3,dens=8,roots=4)
def fig_a(): broad('fig_a',301,12.5,6.0,'57753e',nb=5,trunk=.52,fork=.32,flat=.50,dens=10,roots=9,far_n=5) # the storey under the giants
def fig_b(): broad('fig_b',302,9.0,5.0,'6a8444',nb=4,trunk=.38,fork=.30,flat=.60,dens=10,roots=7,lean=.22)
def birch(): broad('birch',4,11.,2.7,'c0a860',nb=4,trunk=.17,tt=(1.7,1.7,1.65),lean=.12,fork=.44,tw=.04,sub=3,dens=7,roots=4)
def blossom(): broad('blossom',5,6.6,3.3,'d8b8b0','bloom',trunk=.28,lean=.25,fork=.30,tw=.16,dens=11)
def lanterns(b,tips):
    """every traveller who came through left a light in this tree"""
    r=np.random.default_rng(12);k=0
    for t in tips:
        for i in range(3):
            p=t+np.array([r.normal()*1.6,-.6+r.normal()*.5,r.normal()*1.6]);L_=1.+5.5*r.random()**1.5
            if p[1]-L_<3.4: L_=max(p[1]-3.4-r.random()*3,.4)
            q=p-[0,L_,0];z=.13+.09*r.random();c=['ffb850','ffd080','ff9a48','ffe0a8'][k%4];b.cyl(p,q,.012,.012,'leather','2c2620',3,cap=False);b.box(q-[0,z,0],(z*1.5,z*2,z*1.5),'paint',c,z*.3,emit=3.2);b.box(q+[0,.02,0],(z*2.1,z*.3,z*2.1),'brushed','4a4038',.01)
            with b.far(): b.box(q-[0,z,0],(z*2.4,z*2.8,z*2.4),'paint',c,emit=3.2)
            k+=1
    for i in range(7): a=i*.9;b.mark('lantern',(np.cos(a)*(4+i),7.+i%3*2.2,np.sin(a)*(4+i)))
def elder(): broad('elder',6,27,12.5,'e0b04c',nb=7,trunk=1.55,tt='e8dcc8',fork=.32,dens=13,sub=4,roots=11,tw=.16,size=.34,flat=.42,far_n=8,hang=lanterns)
def gnarltree(): # bare, storm-bent; for graves, moors and high passes
    b=B(77);r=b.r;P,R,D=gnarl(b,(0,-.4,0),(.22,1,.05),4.2,.46,.30,9,6,wig=.22,twist=.20,tint='b8aca0',knot=.26,flare=1.9)
    for i in range(7): a=i*.9;c_,s_=np.cos(a),np.sin(a);b.loft([((c_*.2,.6,s_*.2),.2,.2),((c_*.7,.12,s_*.7),.15,.13),((c_*1.9,-.2,s_*1.9),.03,.03)],'bark','b8aca0',5,cap=False)
    for i in range(6):
        a=i*2.4+.4;p,q,_=gnarl(b,P[3+i%4],(np.cos(a)+.5,.55+.3*r.random(),np.sin(a)),3.4+1.2*r.random(),.20,.05,6,6,wig=.34,tint='b8aca0',knot=.3)
        for m in range(4):
            aa=a+(-1)**m*1.1;p2,_,_=gnarl(b,p[2+m],(np.cos(aa)+.3,.6*r.random()+.1,np.sin(aa)),1.5+.8*r.random(),.075,.015,4,4,wig=.4,tint='b8aca0');gnarl(b,p2[2],(np.cos(aa-1),.7,np.sin(aa-1)),.8,.03,.008,3,2,wig=.4,tint='b8aca0')
    with b.far():
        b.loft([(P[0],.6,.6),(P[3],.42,.42),(P[-1],.28,.28)],'bark','b8aca0',4,cap=False)
        for i in range(6): a=i*2.4+.4;b.loft([(P[3+i%4],.16,.16),(P[3+i%4]+np.array([np.cos(a)+.4,.7,np.sin(a)])*3.2,.02,.02)],'bark','b8aca0',3,cap=False)
    b.save('gnarltree')
def conifer(name,seed,H,R,tint,tiers=13,bare=.16):
    """boughs leave the trunk at every height and droop under their own weight; no stacked skirts"""
    b=B(seed);r=b.r;P,_,_=gnarl(b,(0,-.3,0),(r.normal()*.03,1,r.normal()*.03),H,H*.026,.02,7,6,wig=.03,flare=1.7,knot=.08,tint='c0b4a8');ax=lambda y:np.array([np.interp(y,[p[1] for p in P],[p[k] for p in P]) for k in(0,1,2)])
    prof=lambda f:R*((1-f)**.9*(.86+.14*np.sin(f*21+seed))+.06)*(.55+.45*min(1,f/.12))
    for lod in(0,1):
        with (b.far() if lod else contextlib.nullcontext()):
            if lod: b.cyl((0,-.3,0),(P[-1][0],H*.92,P[-1][2]),H*.025,.03,'bark','c0b4a8',n=4,cap=False)
            n=int(tiers*(8.6 if not lod else 2.7));ga=2.39996
            for i in range(n):
                f=(i+.5)/n;f=f**1.12;y=H*(bare+(.97-bare)*f);a=i*ga+r.normal()*.35;ln=prof(f)*(.70+.55*r.random())*(1.35 if lod else 1.12);d=np.array([np.cos(a),0,np.sin(a)]);sd=np.array([-np.sin(a),0,np.cos(a)]);dr=-.50+.95*f+r.normal()*.10;c=hexc(tint)*(.62+.62*r.random())*(.80+.34*f);roll=r.normal()*.35;sd=norm(sd*np.cos(roll)+np.array([0,1,0])*np.sin(roll))
                b.card(ax(y)-d*.05,norm(d+np.array([0,dr,0])),sd,max(ln*(.86 if not lod else 1.25),.5),max(ln,.6),'pine',c,norm(d*.9+np.array([0,.75,0])),.38+.55*f,.35,.40,2 if not lod else 1)
            for q in((1,0,0),(0,0,1)): b.card(ax(H*.88),(0,1,0),q,.75,H*.14,'pine',tint,(.2,1,.2),1.,.3)
    with b.imp():
        for a in(0,1.05,2.1): b.card((0,H*.10,0),(0,1,0),(np.cos(a),0,np.sin(a)),R*2.3,H*.93,'pine',hexc(tint)*.8,(np.cos(a)*.5,.9,np.sin(a)*.5),.8,.1)
    b.save(name)
def pine_a(): conifer('pine_a',11,15,3.6,'5c6850')
def pine_b(): conifer('pine_b',12,21,4.4,'4e5c50',17)
def pine_c(): conifer('pine_c',13,9,2.7,'68704e',10)
def pine_d(): conifer('pine_d',14,18,3.1,'54624c',17)
def pine_e(): conifer('pine_e',15,12.5,4.1,'646e50',11)
def pine_f(): conifer('pine_f',16,24,4.7,'4c5a4a',15,.36) # an old one, bare to the shoulder
def pine_g(): conifer('pine_g',17,6.4,2.3,'6e7654',8,.08)
def giant(name,seed,H,R,tint,nb=8,fins=7):
    """a rainforest giant: finned trunk, long bare stem, and a crown in flat umbrellas that closes when seen from above"""
    b=B(seed);r=b.r;T=.042*H;P,rr,_=limb(b,(0,-.5,0),(0,1,0),H*.74,T,11,7,'junglebark',wig=.05,flare=1.5);top=P[-1]
    for i in range(fins): # buttress roots: real fins you can walk between
        a=i*6.283/fins+r.random()*.3;c,s=np.cos(a),np.sin(a);L_=T*(2.3+1.6*r.random());h=T*(3.0+2.0*r.random());w=.17;sx=np.array([-s*w,0,c*w]);p=lambda q,y:np.array([c*q,y,s*q]);V=[p(.6,-.6)-sx,p(.6,-.6)+sx,p(L_,-.6)-sx*.5,p(L_,-.6)+sx*.5,p(.55,h)-sx*.6,p(.55,h)+sx*.6,p(L_*.5,h*.26)-sx*.7,p(L_*.5,h*.26)+sx*.7]
        with b.collide(): b.poly(V,[(0,2,6,4),(1,5,7,3),(2,3,7,6),(6,7,5,4)],'junglebark','c8d0b0')
    tips=[top+[0,H*.09,0]];arms=[];limb(b,top,(0,1,0),H*.09,T*.30,6,2,'junglebark')
    for i in range(nb):
        a=i*2.4+r.normal()*.2;ln=R*(.72+.34*r.random());p,q,_=limb(b,P[4+i%3],(np.cos(a),.50+.12*(i%3),np.sin(a)),ln,T*.36,7,5,'junglebark',wig=.13);tips.append(p[-1]);arms.append((P[4+i%3],p[-1]))
        for sg in(-1,1): aa=a+sg*(.7+.3*r.random());p2,_,_=limb(b,p[2],(np.cos(aa),.55,np.sin(aa)),ln*.55,T*.17,5,3,'junglebark',wig=.16);tips.append(p2[-1])
        for k in range(3): q=p[2+k];b.card(q,(0,-1,0),(np.cos(a+k),0,np.sin(a+k)),1.5,3.5+3*r.random(),'vine','74854c',(np.cos(a),.4,np.sin(a)),.7,.8,seg=2)
    pt=np.array(tips);lo,hi=pt[:,1].min(),pt[:,1].max();ctr=np.array([pt[:,0].mean(),lo-R*.15,pt[:,2].mean()])
    def umb(t,n,rad,sz):
        for i in range(n):
            a=i*2.4+r.random()*.8;q=rad*((i+.3)/n)**.5;p=t+np.array([np.cos(a)*q,rad*(.30-.42*(q/rad)**2+.22*(r.random()-.5)),np.sin(a)*q]);out=norm(p-ctr);f=norm(out*.55+np.array([r.normal()*.35,1.05,r.normal()*.35])) if i%3 else norm(np.array([np.cos(a),.35,np.sin(a)]));up=norm(np.cross(f,r.normal(size=3)));sd=np.cross(up,f);h=np.clip((p[1]-lo)/(hi-lo+.1),0,1);s=sz*(.8+.45*r.random())
            b.card(p-up*s/2,up,sd,s,s,'broad',hexc(tint)*(.70+.42*r.random())*(.80+.30*h),norm(out*.6+np.array([0,.8,0])),np.clip(.40+.34*h+.26*np.hypot(*(p-ctr)[[0,2]])/R,.3,1),-.45)
    for t in tips: umb(t,15,R*.34,R*.27)
    for i in range(6): a=i*1.05;b.cyl((np.cos(a)*1.4,-.2,np.sin(a)*1.4),(np.cos(a)*1.0+P[3][0],P[3][1],np.sin(a)*1.0+P[3][2]),.05,.05,'junglebark','8aa060',4,cap=False)
    with b.mid():
        b.loft([(q,a,a) for q,a in zip(P,rr)],'junglebark','ffffff',7,cap=False);[b.loft([(p,T*.34,T*.34),(q,T*.08,T*.08)],'junglebark','ffffff',4,cap=False) for p,q in arms]
        for t in tips: umb(t,7,R*.34,R*.40)
    with b.far():
        b.loft([(P[0],T*1.4,T*1.4),(P[2],T*.8,T*.8),(P[-1],T*.35,T*.35)],'junglebark','c8c8b8',5,cap=False);[b.loft([(p,T*.3,T*.3),(q,T*.06,T*.06)],'junglebark','c8c8b8',3,cap=False) for p,q in arms[::2]]
        for t in tips: umb(t,3,R*.30,R*.62)
    with b.imp(): # a dome of leaning cards: closed from above, ragged from the side
        c0=np.array([ctr[0],(lo+hi)/2,ctr[2]]);b.card(c0+[-R*.62,R*.34,0],(1,0,.04),(0,0,1),R*1.3,R*1.3,'broad',hexc(tint)*1.04,(0,1,0),1.,.1)
        for i in range(6):
            a=i*1.047+.3;d=np.array([np.cos(a),0,np.sin(a)]);up=norm(-d*.86+np.array([0,.52,0]));b.card(c0+d*R*1.02+[0,-R*.24,0],up,(-d[2],0,d[0]),R*1.12,R*1.05,'broad',hexc(tint)*(.80+.10*(i%3)),norm(d*.55+np.array([0,.8,0])),.88,.1)
        for i in range(2): a=i*1.57+.4;d=np.array([np.cos(a),0,np.sin(a)]);b.card(c0+[0,-R*.62,0],(0,1,0),d,R*2.0,R*1.15,'broad',hexc(tint)*.66,(d[0]*.4,1,d[2]*.4),.7,.1)
        b.loft([((0,-.5,0),T*1.2,T*1.2),((ctr[0],c0[1],ctr[2]),T*.5,T*.5)],'junglebark','8c8c7c',3)
    b.save(name)
def kapok(): giant('kapok',21,27,9.6,'5f7e46')
def kapok_b(): giant('kapok_b',22,31,8.6,'6c8a4a',7,8)
def kapok_c(): giant('kapok_c',23,22,10.4,'55743f',9,6)
def palm(name,seed,H,lean):
    b=B(seed);n=9;P=[np.array([lean*(i/n)**2,H*i/n-.3,.3*np.sin(i)*.3]) for i in range(n+1)]
    b.loft([(p,.24-.012*i+(.12 if i==0 else 0),.24-.012*i+(.12 if i==0 else 0)) for i,p in enumerate(P)],'junglebark','d8c8a4',8)
    for i in range(1,n): b.cyl(P[i]-[0,.05,0],P[i]+[0,.05,0],.262-.012*i,.24-.012*i,'junglebark','a08c6c',8,smooth=False)
    top=P[-1]
    for i in range(6): a=i*1.05;b.rock(top+[np.cos(a)*.27,-.22,np.sin(a)*.27],(.14,.17,.14),'fur','7a5a34',1,0,2,0)
    for lod in(0,1):
        with (b.far() if lod else contextlib.nullcontext()):
            if lod: b.loft([(P[0],.26,.26),(P[-1],.14,.14)],'junglebark','d8c8a4',4,cap=False)
            for i in range(15 if not lod else 8):
                a=i*2.4;e=.9-.075*(i if not lod else i*1.8);d=np.array([np.cos(a),e,np.sin(a)]);b.card(top,d,(-np.sin(a),0,np.cos(a)),1.7,3.9,'palm',hexc('5c7a3a')*(.8+.4*b.r.random()),(np.cos(a)*.5,1,np.sin(a)*.5),.9,.8,1.25,5 if not lod else 2)
    b.save(name)
def palm_a(): palm('palm_a',31,8.5,2.2)
def palm_b(): palm('palm_b',32,11.5,-1.2)
def fern():
    b=B(41)
    for i in range(12): a=i*2.4;b.card((0,0,0),(np.cos(a),1.25-.06*i,np.sin(a)),(-np.sin(a),0,np.cos(a)),.62,1.35,'fern',hexc('8a9258')*(.75+.5*b.r.random()),(np.cos(a)*.4,1,np.sin(a)*.4),.85,.35,.85,3)
    b.save('fern',0)
def bigleaf():
    b=B(42)
    for i in range(9):
        a=i*2.4;h=.8+1.5*b.r.random();t=np.array([np.cos(a)*.45,h,np.sin(a)*.45]);b.cyl((0,0,0),t,.035,.02,'junglebark','90b860',4,cap=False);b.card(t,(np.cos(a),.45,np.sin(a)),(-np.sin(a),0,np.cos(a)),1.05,1.6,'bigleaf',hexc('48693c')*(.75+.55*b.r.random()),(np.cos(a)*.5,1,np.sin(a)*.5),.9,.4,.8,3)
    b.save('bigleaf',0)
def bush():
    b=B(43)
    for i in range(6): a=i*1.05;limb(b,(0,0,0),(np.cos(a),1,np.sin(a)),1.1,.05,4,2)
    for i in range(5): a=i*1.3;clump(b,(np.cos(a)*.5,.75+.15*(i%2),np.sin(a)*.5),.5,8,'broad','8c8a56',.95,np.array([0,.4,0]))
    b.save('bush',0)
def thicket(name,seed,W,H,tint,n=9):
    """many stems from one root, taller on one side, skirts down to the grass"""
    b=B(seed);r=b.r;q=r.random()*6.28
    for i in range(n):
        a=q+i*2.4;f=((i+.5)/n)**.6;h=H*(1-.62*f)*(.75+.5*r.random())*(1+.25*np.cos(a-q));p=np.array([np.cos(a)*W*f,max(h,.22),np.sin(a)*W*f*.8]);limb(b,(p[0]*.2,-.1,p[2]*.2),norm(p+[0,.1,0]),np.linalg.norm(p),.035,3,2);clump(b,p*[1,.88,1],.26+.20*r.random(),4+(i%2),'broad',hexc(tint)*(.85+.3*r.random()),.62+.34*r.random(),np.array([0,.1,0]),.7,.8)
    b.save(name,0)
def bush_b(): thicket('bush_b',143,1.25,1.05,'94905a')
def bush_c(): thicket('bush_c',144,.95,2.0,'82865a',11)
def berry():
    b=B(44)
    for i in range(4): a=i*1.6;clump(b,(np.cos(a)*.4,.6,np.sin(a)*.4),.45,9,'broad','70784a',.85,np.array([0,.3,0]))
    for i in range(24): d=norm(b.r.normal(size=3)+[0,.5,0]);b.rock(d*np.array([.85,.6,.85])+[0,.6,0],(.045,.045,.045),'paint','d02a48',1,0,2,0)
    b.save('berry',0)
def flowers(name,seed,cols):
    b=B(seed)
    for i in range(7): a=b.r.random()*6.28;r=.75*b.r.random()**.5;b.card((np.cos(a)*r,0,np.sin(a)*r),(b.r.normal()*.2,1,b.r.normal()*.2),(np.cos(a*3),0,np.sin(a*3)),.62,.60+.25*b.r.random(),'flower',cols[i%len(cols)],(0,1,0),1.,.4)
    b.save(name,0)
def flowers_a(): flowers('flowers_a',45,['d8c078','e8e2d0','d0b468'])
def flowers_b(): flowers('flowers_b',46,['a898c0','b8a0b8','98a4c4'])
def flowers_c(): flowers('flowers_c',47,['c87868','b85a62','d8a878'])
def reeds():
    b=B(48)
    for i in range(16):
        a=b.r.random()*6.28;r=.6*b.r.random()**.5;p=np.array([np.cos(a)*r,-.4,np.sin(a)*r]);h=1.4+.9*b.r.random();q=p+[b.r.normal()*.15,h,b.r.normal()*.15];b.cyl(p,q,.014,.008,'junglebark','a8b868',3,cap=False)
        if i%3==0: b.cyl(q-[0,.05,0],q+[0,.22,0],.04,.035,'fur','6a4426',6)
    b.save('reeds',0)
def lily():
    b=B(49)
    for i in range(7):
        a=i*2.4;r=.28*i**.7;R=.26+.14*b.r.random();c=np.array([np.cos(a)*r*1.4,.02+.004*i,np.sin(a)*r*1.4]);t=np.linspace(.25,6.0,10)+a;V=[c]+[c+[np.cos(x)*R,.012,np.sin(x)*R] for x in t];b.poly(V,[(0,k,k+1) for k in range(1,10)],'jungle','a8d880',orient=False);b.poly(V,[(0,k+1,k) for k in range(1,10)],'jungle','a8d880',orient=False)
        if i in(2,5):
            for k in range(8): x=k*.785;b.poly([c,c+[np.cos(x-.25)*.12,.07,np.sin(x-.25)*.12],c+[np.cos(x)*.2,.16,np.sin(x)*.2],c+[np.cos(x+.25)*.12,.07,np.sin(x+.25)*.12]],[(0,1,2,3),(3,2,1,0)],'paint','f6a8d0',orient=False,emit=.12)
    b.save('lily',0)
def kelp():
    b=B(90)
    for i in range(7):
        a=i*2.4;q=.35*i**.6;p=np.array([np.cos(a)*q,-.2,np.sin(a)*q]);H=4.2+4.*b.r.random();n=int(H/.55);c=hexc('8a9a34')*(.8+.5*b.r.random());ph=b.r.random()*6
        for k in range(n):
            f=k/n;e=p+[.16*np.sin(k*.6+ph),.55,.16*np.cos(k*.5+ph)];b.card(p,e-p,(np.cos(ph),0,np.sin(ph)),.07,.6,'bigleaf',c*.8,None,.6+.4*f,-(.15+1.5*f),0,1)
            s_=1 if k%2 else -1;an=ph+k*.9;b.card(e,(np.cos(an)*s_,.55,np.sin(an)*s_),(-np.sin(an),.2,np.cos(an)),.26,.95-.35*f,'bigleaf',c*(.9+.3*b.r.random()),(np.cos(an),.6,np.sin(an)),.6+.4*f,-(.3+1.7*f),.5,2);p=e
    b.save('kelp',0)
def _branch(b,p,d,L_,r,n,c):
    q=p+d*L_;b.loft([(p,r,r),(q,r*.75,r*.75)]+([(q+d*r*.9,r*.25,r*.25)] if n==0 else []),'plaster',c*(1+.14*(3-n)),5,cap=False)
    if n>0:
        for i in range(2+(b.r.random()<.55)): _branch(b,q-d*r,norm(d*.9+b.r.normal(size=3)*.62+[0,.32,0]),L_*(.66+.22*b.r.random()),r*.74,n-1,c)
def coral_a():
    b=B(91)
    for i in range(5): a=i*2.4;_branch(b,np.array([np.cos(a)*.28*i**.5,-.15,np.sin(a)*.28*i**.5]),norm([np.cos(a)*.6,1,np.sin(a)*.6]),.5,.10,3,hexc('ff7a5c')*(.85+.3*b.r.random()))
    b.save('coral_a',1.2)
def coral_b():
    b=B(92)
    for i,(x,z,s) in enumerate(((0,0,.95),(1.15,.3,.6),(-.6,.95,.5),(-.95,-.5,.68),(.55,-.95,.42))): b.rock((x,s*.35,z),(s,s*.78,s),'ore',hexc(['e8c04a','d85a9a','e8c04a','8a6ae0','5ad0b0'][i])*1.05,3,rough=.10,cuts=0,smooth=True)
    for i in range(16):
        a=b.r.random()*6.28;q=.9+.7*b.r.random();h=.35+.75*b.r.random();r=.07+.07*b.r.random();p=np.array([np.cos(a)*q,-.1,np.sin(a)*q]);t=p+[.12*b.r.normal(),h,.12*b.r.normal()];b.loft([(p,r*.7,r*.7),((p+t)/2,r,r),(t,r*1.25,r*1.25),(t-[0,.10,0],r*.8,r*.8)],'plaster',hexc('b070e8' if i%2 else 'f0a040')*(.8+.4*b.r.random()),7,cap=False)
    b.save('coral_b',1.4)
def coral_c():
    b=B(93)
    for i in range(6):
        a=i*2.4;q=.32*i**.6;p=np.array([np.cos(a)*q,-.1,np.sin(a)*q]);c=hexc(['e0408a','f0803a','8a50d8'][i%3])*(.9+.3*b.r.random());R=.7+.6*b.r.random();sd=np.array([-np.sin(a+.4),0,np.cos(a+.4)])
        for k in range(9): t=(k-4)*.30;d=norm(sd*np.sin(t)+[0,np.cos(t),0]);b.card(p,d,norm(np.cross(d,[np.cos(a+.4),0,np.sin(a+.4)])),R*.34,R*(1.15-.04*abs(k-4)),'fern',c,(np.cos(a),.7,np.sin(a)),.8,-.12,.1,2)
    b.save('coral_c',0)
def rockset(name,seed,parts,layer,tint):
    b=B(seed)
    with b.collide():
        for i in range(parts):
            a=i*2.1+b.r.random();r=0 if i==0 else .75+.3*b.r.random();k=1. if i==0 else .3+.4*b.r.random()
            with b.at((np.cos(a)*r*1.1,k*.35-.1,np.sin(a)*r*1.1),(b.r.random()*30-15,b.r.random()*360,b.r.random()*24-12)): b.rock((0,0,0),(k*(.9+.3*b.r.random()),k*(.7+.4*b.r.random()),k*(.8+.2*b.r.random())),layer,hexc(tint)*(.85+.3*b.r.random()),2,cuts=9)
    b.save(name,1.5)
def rock_a(): rockset('rock_a',51,4,'mossrock','f4f4ec')
def rock_b(): rockset('rock_b',52,2,'mossrock','e8e8e4')
def rock_c(): rockset('rock_c',53,6,'cliff','f0ecec')
def rock_d(): rockset('rock_d',151,3,'mossrock','ecece2')
def rock_e(): rockset('rock_e',152,5,'mossrock','f2f0ea')
def rock_f(): rockset('rock_f',153,3,'cliff','ece8e8')
def rock_g(): rockset('rock_g',156,5,'cliff','f4f0ee')
def rock_red_b(): rockset('rock_red_b',154,2,'redrock','c4c6c8')
def rock_red_c(): rockset('rock_red_c',155,6,'redrock','bcc0c4')
def crag_c(): cragset('crag_c',161,6,'cliff','ece8e8',2.8,.06,.44,1.05)
def crag_d(): cragset('crag_d',162,9,'mossrock','e4e8dc',2.2,.08,.52,.86)
def rock_red(): rockset('rock_red',54,4,'redrock','c0c6cc')
def crag_a(): cragset('crag_a',61,8,'cliff','f2f0f0',2.4,.07,.46,.92)
def crag_b(): cragset('crag_b',62,7,'mossrock','e8ece0',2.0,.08,.50,.90)
def noise3(seed):
    """smooth value noise in space, -1..1"""
    G=np.random.default_rng(seed).random((24,24,24))*2-1
    def f(p):
        q=np.floor(p).astype(int);t=p-q;t=t*t*(3-2*t);o=0
        for i in(0,1):
            for j in(0,1):
                for k in(0,1): o=o+G[(q[...,0]+i)%24,(q[...,1]+j)%24,(q[...,2]+k)%24]*(t[...,0] if i else 1-t[...,0])*(t[...,1] if j else 1-t[...,1])*(t[...,2] if k else 1-t[...,2])
        return o
    return f
def weathered(b,path,rad,n,m,seed,layer='redrock',tint='c0c6cc',bed=1.1,cut=.17,lump=.26,sq=1.,solid=True,joints=0,tilt=0.,soft=.72):
    """a mass of layered stone round a curved spine: hard beds stand out, soft ones are eaten back, wind rounds what is left. path(t),rad(t) -> centre, (rx,rz)"""
    jr=np.random.default_rng(seed+3);ja=[np.sort(jr.random(max(joints,1)))*.55+np.arange(max(joints,1)) for _ in range(5)];jd=[.80+.30*jr.random(max(joints,1)) for _ in range(5)];tg=jr.random()*6.28
    def poly(a,t): # joint planes cut the section into a rough polygon that changes a little from block to block
        f=t*4;i=min(int(f),3);u=np.clip((f-i-.35)/.3,0,1);o=[]
        for k in(i,i+1): c=np.cos(a[:,None]-ja[k]*2*np.pi/joints);o.append(np.where(c>.12,jd[k]/np.maximum(c,.12),9).min(1))
        return np.minimum(o[0]*(1-u)+o[1]*u,1.28)
    ns=noise3(seed);bd=np.random.default_rng(seed+1).random(400);bt=bed*(.55+.9*np.random.default_rng(seed+2).random(400));by=np.cumsum(bt)-60*bed
    def skin(n,m):
        t=np.linspace(0,1,m+1);C=np.array([path(x) for x in t],float);R=np.array([rad(x) for x in t],float);D=norm(np.gradient(C,axis=0));a=np.arange(n)/n*2*np.pi;ca,sa=np.cos(a),np.sin(a);ca,sa=np.sign(ca)*abs(ca)**sq,np.sign(sa)*abs(sa)**sq;V=np.empty((m+1,n,3));x=np.array([1.,0,0]) if abs(D[0][0])<.9 else np.array([0,0,-1.])
        for i in range(m+1): x=norm(x-D[i]*(x@D[i]));z=np.cross(x,D[i]);q=poly(a,t[i]) if joints else 1.;V[i]=np.outer((np.cos(a) if joints else ca)*q*R[i,0],x)+np.outer((np.sin(a) if joints else sa)*q*R[i,1],z)
        P=V+C[:,None];sc=max(R.max(),.5);w=ns(P/sc*1.15+3)*.62+ns(P/sc*2.7+9)*.28+ns(P/sc*6.1)*.10;yy=P[...,1]+ns(P/sc*.5+20)*bed*.8;k=np.clip(np.searchsorted(by,yy),1,398);u=(yy-by[k-1])/(by[k]-by[k-1]);e=np.clip(np.minimum(u,1-u)*5,0,1);h=bd[k]*e+(bd[k]*.35)*(1-e);up=np.abs(D[:,None,1])
        V=V*(1+lump*w+cut*(h-.5)*2*(.35+.65*up))[...,None]+C[:,None];V[...,1]+=tilt*np.clip((t-.45)/.55,0,1)[:,None]*((V[...,0]-C[:,None,0])*np.cos(tg)+(V[...,2]-C[:,None,2])*np.sin(tg));return V,.80+.34*h-.10*(1-e)+.10*w
    def draw(n,m):
        V,T=skin(n,m);ix=np.arange((m+1)*n).reshape(m+1,n);q=np.stack([ix[:-1],np.roll(ix,-1,1)[:-1],np.roll(ix,-1,1)[1:],ix[1:]],-1).reshape(-1,4);F=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]);p=V.reshape(-1,3);c=T.reshape(-1);ce=np.repeat(V.mean(1),n,0)
        N=np.zeros_like(p);fn=np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]])
        if (fn*(p[F].mean(1)-ce[F].mean(1))).sum()<0: F=F[:,::-1];fn=-fn
        for k in range(3): np.add.at(N,F[:,k],fn)
        fl=norm(fn);nn=norm(norm(N)[F]*soft+fl[:,None]*(1-soft));b.tri(p[F],nn,None,layer,hexc(tint)[None,None]*c[F][...,None])
    o,b.solid=b.solid,False;draw(n,m)
    with b.far(): draw(max(7,n//2),max(6,m//2))
    b.solid=o
    if solid:
        W,_=skin(max(7,n//2),max(4,m//3));mm,k=W.shape[0]-1,W.shape[1];ix=np.arange((mm+1)*k).reshape(mm+1,k);q=np.stack([ix[:-1],np.roll(ix,-1,1)[:-1],np.roll(ix,-1,1)[1:],ix[1:]],-1).reshape(-1,4);b.col.append((W.reshape(-1,3)[np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])])@b.M[:3,:3].T+b.M[:3,3])
def boulder(b,*a,**k):
    """a rock with a plainer twin for the distant model: same cuts, a quarter of the faces"""
    st=b.r.bit_generator.state
    with b.far(): o,b.solid=b.solid,False;b.rock(*a,1,**k);b.solid=o
    b.r.bit_generator.state=st;b.rock(*a,2,**k)
def wear(b,amp,scale,seed,edge):
    """take the ruler out of a built shape: every face is split fine and moved by one smooth field, so edges wander, joints stay closed and corners stay sharp. The plain shape stays on as the distant model"""
    b.farv['s']=[{q:x.copy() for q,x in d.items()} for d in b.k['s']]+b.farv.get('s',[]);b.refine({'s':b.k['s']},edge);f=[noise3(seed+i) for i in range(3)]
    def go(p):
        o=np.stack([g(p/scale)*.70+g(p/scale*2.7+5)*.30 for g in f],-1)*amp;o[...,1]*=.55;return p+o*np.clip((p[...,1:2]+4)/3,0,1)
    for d in b.k['s']:
        p,n=d['p'],norm(d['n']);u=norm(np.cross(n,np.where(abs(n[...,1:2])<.9,[0.,1,0],[1.,0,0])));v=np.cross(n,u);e=.12;q=go(p);nn=np.cross(go(p+u*e)-q,go(p+v*e)-q);d['p'],d['n']=q,norm(nn)
def cragset(name,seed,n,layer='redrock',tint='c0c6cc',bed=1.25,cut=.085,sq=.50,slim=1.):
    b=B(seed);r=b.r
    for i in range(n):
        a=i*2.4;q=.62*i**.75*1.35;h=(10.4-.95*i)*(.55+.70*r.random());w=(1.75+.95*r.random())*slim;x,z=np.cos(a)*q,np.sin(a)*q;lx,lz=r.normal()*.9,r.normal()*.9
        weathered(b,lambda t:(x+lx*t,-3+(h+3)*t,z+lz*t),lambda t:(w*(1.16-.26*t)*(1-max(0,(t-.955)/.045)**2.6*.97),w*.82*(1.16-.26*t)*(1-max(0,(t-.955)/.045)**2.6*.97)),15,26,seed*31+i,layer=layer,tint=hexc(tint)*(.86+.24*r.random()),bed=bed,lump=.20,cut=cut,joints=5+int(r.integers(3)),tilt=.25+.55*r.random(),soft=.30 if layer!='redrock' else .45)
    for i in range(7): a=i*.9+r.random();boulder(b,(np.cos(a)*(3.4+2*r.random()),.1,np.sin(a)*(3.2+2*r.random())),np.array((1.1,.8,.95))*(.5+.8*r.random()),layer,hexc(tint)*(.8+.3*r.random()),cuts=8)
    b.midv=b.farv;b.farv=coarse(b,2.2,'midv');b.save(name,4,12)
def crag_red(): cragset('crag_red',63,6)
def crag_red_b(): cragset('crag_red_b',163,8)
def arch_red():
    """a river once went under this; now only wind does"""
    b=B(64);r=b.r;P=lambda t:(-np.cos(np.pi*t)*21*(1+.05*np.sin(t*28)),np.sin(np.pi*t)**.8*23-3,1.8*np.sin(t*15));R=lambda t:((2.7+4.2*abs(np.cos(np.pi*t))**2.0+1.5*np.exp(-((t-.60)/.14)**2))*1.0,(2.5+3.6*abs(np.cos(np.pi*t))**2.0+1.1*np.exp(-((t-.60)/.14)**2)))
    weathered(b,P,R,22,84,640,bed=1.5,cut=.13,lump=.30)
    for sx in(-1,1):
        for j in range(9): a=j*.7+r.random();boulder(b,(sx*21+np.cos(a)*(6+r.random()*5),.3,np.sin(a)*(6+r.random()*4)),(2.4,1.8,2.1)*np.array(.35+.8*r.random()),'redrock',hexc('c0c6cc')*(.8+.3*r.random()),cuts=9)
    b.save('arch_red',6,14,split=3.)
def hoodoo(name,seed,H):
    b=B(seed);r=b.r
    for i in range(3):
        q=[(0,0),(3.6,1.4),(-2.2,3.2)][i];h=H*(1,.68,.52)[i]*(.92+.16*r.random());w=(1.75,1.35,1.2)[i]*(H/15)**.35;lx,lz=r.normal()*.35,r.normal()*.35;ck=.12+.30*r.random();cp=(.66,.98,.84,1.12)[(i+seed)%4]*(.92+.16*r.random());hk=.80+.09*r.random()
        def rad(t,w=w,ck=ck,cp=cp,hk=hk):
            y=t;s_=1.70-.92*min(1,y/.62)**.60 if y<.62 else .78-.10*(y-.62)/.38 # skirt, waist
            s_*=1-ck*np.exp(-((y-hk+.05)/.06)**2);s_=s_ if y<hk else s_+(cp-s_)*min(1,(y-hk)/.04) # the soft neck under a hard cap
            return (w*s_*(1-max(0,(y-.90)/.10)**2.6*.985),)*2
        weathered(b,lambda t:(q[0]+lx*np.sin(t*2.6),-2+(h+2)*t,q[1]+lz*np.sin(t*2.1)),rad,16,44,seed*17+i,tint=hexc('ffffff')*(.90+.16*r.random()),bed=.80*(H/15)**.5,cut=.17,lump=.24)
    b.save(name,4,14)
def hoodoo_a(): hoodoo('hoodoo_a',65,15)
def hoodoo_b(): hoodoo('hoodoo_b',66,9)
def ore(name,seed,tint,em):
    b=B(seed);
    with b.collide():
        for i in range(4): a=i*1.7;b.rock((np.cos(a)*.55*(i>0),.35,np.sin(a)*.55*(i>0)),(.95-.18*i,.95-.2*i,.85-.15*i),'ore','ffffff',2,cuts=9)
    for i in range(13):
        d=norm(b.r.normal(size=3)+[0,1.1,0]);p=np.array([0,.45,0])+d*np.array([.72,.6,.66]);L_=.25+.55*b.r.random();w=.05+.09*b.r.random();b.loft([(p-d*.2,w*.8,w*.8),(p+d*L_*.7,w,w),(p+d*L_,.005,.005)],'gold' if em<.2 else 'paint',tint,6,smooth=False,emit=em)
    b.save(name,1.2)
def ore_gold(): ore('ore_gold',71,'ffd070',.05)
def ore_azure(): ore('ore_azure',72,'48c8ff',.9)
def ore_ember(): ore('ore_ember',73,'ff6a3a',.9)
def mushrooms():
    b=B(74);r_=b.r # an old ring of them: thick, tilted, nibbled, pale gills that hold a little light after dark
    for i in range(13):
        a=i*2.4;r=.13*i**.72;h=.09+.36*r_.random()**1.3*(1-i/17);k=(.055+h*.40)*(.8+.5*r_.random());c=np.array([np.cos(a)*r*1.5,0,np.sin(a)*r*1.5]);ln=np.array([np.cos(a+1)*.12*h,0,np.sin(a+1)*.12*h]);t=c+ln+[0,h,0]
        b.loft([(c-[0,.06,0],k*.30,k*.30),(c+ln*.3+[0,h*.35,0],k*.20,k*.20),(t,k*.15,k*.15)],'plaster','a89a80',8)
        cap=['5c4630','705438','4a3a2c','806648'][i%4];y=0.
        b.lathe([(k*.15,-.012),(k*.97,-.03*k-.004)],'plaster','b8b08c',14,t,emit=.16,cap=False)
        b.lathe([(k*.97,-.03*k-.004),(k*1.03,.05*k),(k*.93,.24*k),(k*.66,.42*k),(k*.30,.53*k),(.003,.56*k)],'leather',cap,14,t)
    b.save('mushrooms',.5)
def log():
    b=B(75)
    with b.collide(): limb(b,(-3.2,.42,0),(1,.03,.05),6.4,.52,9,6,wig=.05,cap=True)
    for i in range(4): limb(b,(-2+i*1.2,.6,0),(.3,1,(-1)**i*.8),.9,.12,5,2,cap=True)
    for i in range(9): x=-2.8+i*.62;b.lathe([(.22,0),(.26,.03),(.004,.09)],'plaster','d8a868',7,(x,.45+.2*b.r.random(),.42*(-1)**i))
    for i in range(9): b.card((-2.6+i*.6,.8,.1),(b.r.normal()*.4,1,.3),(1,0,b.r.normal()),.4,.5,'fern','6c8c3c',(0,1,0),.9,.2)
    b.save('log',1.5)
def stump():
    b=B(76);b.lathe([(.62,-.3),(.46,.1),(.38,.42),(.36,.62)],'bark','ffffff',10,cap=False)
    b.lathe([(.36,.6),(.33,.66),(.004,.67)],'planks','ffe0b0',10)
    for i in range(5): a=i*1.26;limb(b,(np.cos(a)*.3,.2,np.sin(a)*.3),(np.cos(a),-.5,np.sin(a)),.9,.15,5,3)
    b.save('stump',1.2)
def deadtree():
    b=B(77);P,rr,_=limb(b,(0,-.3,0),(.12,1,0),5.6,.3,8,6,tint='d8ccc0',wig=.2,flare=1.8,cap=True)
    for i in range(6): a=i*2.4;p,r,_=limb(b,P[2+i%4],(np.cos(a),.7,np.sin(a)),2.4,.12,5,4,tint='d8ccc0',wig=.3);limb(b,p[2],(np.cos(a+1),.8,np.sin(a+1)),1.1,.05,4,2,tint='d8ccc0')
    b.save('deadtree')
def ribbed(b,path,R,c,ribs=9,deep=.17,cap=True):
    """a pleated cactus stem along path, with radii R: smooth light along the ribs, dark in the folds"""
    P=np.array(path,float);n=ribs*4;c=hexc(c);T=norm(np.gradient(P,axis=0));X=norm(np.cross(T[0],[.3,.1,.95]));rings=[]
    for p,t,r in zip(P,T,R): X=norm(X-t*(X@t));Y=np.cross(t,X);a=np.arange(n)*2*np.pi/n;q=r*(1+deep*np.cos(a*ribs));rings.append(p+np.outer(np.cos(a)*q,X)+np.outer(np.sin(a)*q,Y))
    Q=np.array(rings);d1=np.gradient(Q,axis=0);d2=np.roll(Q,-1,1)-np.roll(Q,1,1);N=norm(np.cross(d1,d2));N*=np.where((N*(Q-P[:,None])).sum(-1).mean()>0,1,-1)
    for side,k in(((0,1),1.13),((1,2),.62),((2,3),.62),((3,4),1.13)): # each fold is four strips
        A=np.arange(ribs)*4+side[0];B_=(np.arange(ribs)*4+side[1])%n
        for m in range(len(P)-1):
            t=[];nn=[]
            for a,e in zip(A,B_):
                for q in(((m,a),(m,e),(m+1,e)),((m,a),(m+1,e),(m+1,a))):
                    v=[Q[x] for x in q];w=[N[x] for x in q]
                    if np.cross(v[1]-v[0],v[2]-v[0])@w[0]<0: v=[v[0],v[2],v[1]];w=[w[0],w[2],w[1]]
                    t.append(v);nn.append(w)
            b.tri(np.array(t),np.array(nn),None,'paint',c*k,'s')
def blooms(b,at,c,r=.07,n=7):
    for p,d in at:
        d=norm(np.array(d,float));p=np.array(p,float);X=norm(np.cross(d,[.31,.2,.93]));Y=np.cross(d,X)
        for i in range(n): a=i*2*np.pi/n;o=X*np.cos(a)+Y*np.sin(a);w=(X*np.sin(a)-Y*np.cos(a))*r*.38;b.poly([p,p+o*r*.6+d*r*.7+w,p+o*r*1.15+d*r*.95,p+o*r*.6+d*r*.7-w],[(0,1,2,3),(3,2,1,0)],'paint',c,orient=False)
        b.rock(p+d*r*.35,(r*.3,r*.3,r*.3),'paint','f0c840',1,0,2,0)
def cactus():
    b=B(78);G='55653f';u=np.linspace(0,1,12);dome=lambda R,u: R*np.where(u>.86,np.sqrt(np.clip(1-((u-.86)/.14)**2,.0004,1)),1.)*(.90+.12*np.sin(u*2.6))
    ribbed(b,[(.05*np.sin(q*3),-.2+q*3.7,0) for q in u],dome(.33,u),G,12)
    for s_,h,t,z in((1,1.15,1.35,.1),(-1,1.65,1.25,-.12)):
        pt=[(s_*.18,h,z),(s_*.42,h+.02,z),(s_*.62,h+.10,z),(s_*.74,h+.28,z),(s_*.78,h+.5,z)]+[(s_*(.78+.02*np.sin(q*4)),h+.5+t*q,z) for q in np.linspace(.12,1,8)];v=np.linspace(0,1,len(pt));ribbed(b,pt,dome(.185,v)*(.85+.15*np.minimum(v*4,1)),G,9)
    blooms(b,[((.10*np.cos(a)+.01,3.46,.10*np.sin(a)),(np.cos(a)*.6,1,np.sin(a)*.6)) for a in np.arange(5)*1.257]+[((.80,2.98,.1),(.3,1,.2))],'f4ecdc',.085)
    b.save('cactus',1.5)
def barrel():
    b=B(178);r=b.r
    for x,z,R,H_ in((0,0,.30,.62),(.52,.18,.20,.36),(-.34,.40,.16,.26)):
        u=np.linspace(0,1,10);ribbed(b,[(x+.04*q,-.08+q*(H_+.08),z) for q in u],R*np.sqrt(np.clip(np.sin(np.clip(u*.93+.10,0,1)*np.pi)**.9,.002,1)),['5f6c40','66704a','586640'][int(x*3)%3],15,.13)
        blooms(b,[((x+.04+np.cos(a)*R*.42,H_*.93,z+np.sin(a)*R*.42),(np.cos(a)*.5,1,np.sin(a)*.5)) for a in np.arange(7)*.8976+r.random()],['e85a78','f0a030','e85a78'][int(z*5)%3],.06)
    b.save('barrel',.8)
def prickly():
    b=B(179);r=b.r
    def pad(p,d,yaw,s_,lv):
        d=norm(np.array(d,float));p=np.array(p,float);f=norm(np.cross(d,(np.cos(yaw),.1,np.sin(yaw))));w=np.cross(d,f);n=12;c=hexc('5f7048')*(.85+.3*r.random());a=np.arange(n)*2*np.pi/n
        O=lambda k,h:[p+d*s_*(.52-.52*np.cos(q)*k*1.)+w*s_*.40*np.sin(q)*k*(1-.18*np.cos(q))+f*h for q in a];V=O(.72,.050*s_/.4)+O(1.,.0)+O(.72,-.050*s_/.4);V=[np.array(v) for v in V]
        b.poly(V,[tuple(range(n)),tuple(range(2*n,3*n))[::-1],*[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],*[(n+i,n+(i+1)%n,2*n+(i+1)%n,2*n+i) for i in range(n)]],'paint',c)
        for i in(4,5,6,7,8):
            if r.random()<(.75 if lv>=2 else .3): q=a[i];e=p+d*s_*(.52-.52*np.cos(q))+w*s_*.40*np.sin(q)*(1-.18*np.cos(q));o=norm(e-(p+d*s_*.52));(blooms(b,[(e,o)],'f0b83c',.05,6) if r.random()<.3 else b.rock(e+o*.03,(.026,.036,.026),'paint','b8304c',1,0,2,0))
        if lv<3:
            for i in range(2 if lv else 1+int(r.random()*2)): q=np.pi+(i-.5)*1.3+r.normal()*.2;e=p+d*s_*(.50-.50*np.cos(q))+w*s_*.38*np.sin(q);pad(e,d+w*np.sin(q)*.9+f*r.normal()*.35+np.array([0,.25,0]),yaw+r.normal()*.7,s_*(.80+.15*r.random()),lv+1)
    for i in range(5): a=i*1.257;pad((np.cos(a)*.22,-.05,np.sin(a)*.22),(np.cos(a)*.75,1,np.sin(a)*.75),a+1.2,.42,0)
    b.save('prickly',.9)
def blade(b,p,d,L_,w,c,bend=.5):
    d=norm(np.array(d,float));p=np.array(p,float);sd_=norm(np.cross(d,[0,1,.001]));V=[];up=np.array([0,1.,0])
    for k,(u,f) in enumerate(((0,.7),(.35,1.),(.7,.62),(1,.02))): q=p+d*L_*u-up*bend*L_*u*u*.4;h=norm(np.cross(sd_,d));V+=[q-sd_*w*f+h*w*f*.5,q,q+sd_*w*f+h*w*f*.5]
    F=[];[F.extend([(k*3+e,k*3+e+1,k*3+e+4,k*3+e+3),(k*3+e+3,k*3+e+4,k*3+e+1,k*3+e)]) for k in range(3) for e in(0,1)];b.poly(V,F,'paint',c,orient=False)
def yucca():
    b=B(180);r=b.r;b.solid=False
    for i in range(46): a=i*2.4;e=1.35*(i/46)**.8;blade(b,(np.cos(a)*.06,.10+.10*(1-i/46),np.sin(a)*.06),(np.cos(a)*np.sin(e),np.cos(e)+.10,np.sin(a)*np.sin(e)),.62+.22*r.random(),.022,hexc('7f9a72')*(.75+.5*r.random()) if i<36 else hexc('b89a68')*(.8+.4*r.random()),.35)
    b.loft([((0,.1,0),.030,.030),((.03,1.0,.02),.022,.022),((.02,1.9,.05),.012,.012)],'bark','a89468',5)
    for i in range(26): a=i*2.4;y=1.05+i*.034;q=.16*(1-(i/26)**2)+.03;p=np.array([.03+np.cos(a)*q,y,.03+np.sin(a)*q]);b.lathe([(.004,.05),(.030,.02),(.042,-.03),(.030,-.055)],'paint',hexc('f2ead0')*(.85+.2*r.random()),5,p)
    b.save('yucca',.5)
def ocotillo():
    b=B(181);r=b.r;b.solid=False
    for i in range(11):
        a=i*2.4;t=.16+.36*r.random();L_=2.4+1.2*r.random();d=np.array([np.cos(a)*t,1,np.sin(a)*t]);P_=[np.array([np.cos(a)*.08,-.1,np.sin(a)*.08])];
        for k in range(6): d=norm(d+np.array([np.cos(a)*.07,-.02,np.sin(a)*.07])+r.normal(size=3)*.05);P_.append(P_[-1]+d*L_/6)
        b.loft([(p,.034-.0045*k,.034-.0045*k) for k,p in enumerate(P_)],'bark','a8a080',5)
        for k in range(26): u=.12+.80*k/26;x=u*6;m=int(x);p=P_[m]*(1-x+m)+P_[min(m+1,6)]*(x-m);e=k*2.4;b.card(p,(np.cos(e),.7,np.sin(e)),(-np.sin(e),0,np.cos(e)),.10,.13,'bigleaf','7f9c58',(np.cos(e)*.5,1,np.sin(e)*.5),1.,.15)
        for k in range(8): e=k*2.4;p=P_[-1]-d*(.02+.03*k);b.poly([p,p+np.array([np.cos(e)*.035,.05,np.sin(e)*.035]),p+np.array([np.cos(e)*.05,.13,np.sin(e)*.05]),p+np.array([np.cos(e+.7)*.03,.06,np.sin(e+.7)*.03])],[(0,1,2,3),(3,2,1,0)],'paint','e0482c',orient=False)
    b.save('ocotillo',.7)
def sage(name='sage',seed=182,s_=1.,c='a3ac96',fl='b09ac8'):
    b=B(seed);r=b.r;b.solid=False
    for i in range(7): a=i*.9;limb(b,(0,-.05,0),(np.cos(a),.9,np.sin(a)),.55*s_,.028,4,2,tint='a89880')
    for i in range(34):
        a=i*2.4;q=.52*np.sqrt((i+.5)/34)*s_;y=(.20+.34*(1-(q/.55/s_)**2))*s_;o=norm(np.array([np.cos(a)*q*1.6,.55,np.sin(a)*q*1.6]));p=np.array([np.cos(a)*q,y*.55,np.sin(a)*q])
        b.card(p,o+r.normal(size=3)*.18,(-np.sin(a),0,np.cos(a)),.30*s_,.34*s_,'vine' if i%3 else 'broad',hexc(c)*(.82+.3*r.random()),o,1.,.35)
        if fl and i%3==0: b.card(p+o*.12,o+np.array([0,.8,0]),(np.cos(a*2),0,np.sin(a*2)),.24*s_,.40*s_,'flower',fl,(0,1,0),1.,.5)
    b.save(name,.6)
def sage_b(): sage('sage_b',183,1.25,'b0a878','e8c050')
def bones():
    """what is left of something that walked here: a skull with horns, a cage of ribs, a scatter"""
    b=B(184);r=b.r;b.solid=False;W='c9b995'
    b.loft([((-1.2+.17*k,.30-.012*(k-7)**2*.35,.03*np.sin(k)),.05,.055) for k in range(15)],'plaster',W,6);[b.rock((-1.2+.17*k,.36-.012*(k-7)**2*.35,.03*np.sin(k)),(.045,.09,.03),'plaster',W,1,.1,2,1) for k in range(15)]
    for k in range(8):
        x=-.95+.21*k;R_=.42-.02*(k-3)**2*.7
        for s in(-1,1):
            if (k,s) in((2,1),(6,-1)): continue
            b.loft([((x+.03*u*s,.30+R_*.55*np.sin(u*2.2)-.42*u*u,s*(.04+R_*1.05*np.sin(u*1.75))),.026*(1-.5*u),.020*(1-.5*u)) for u in np.linspace(0,1,8)],'plaster',W,5)
    with b.at((1.75,.12,.10),(0,28,12)):
        b.loft([((-.24,.10,0),.10,.13),((-.10,.16,0),.15,.16),((.08,.14,0),.12,.13),((.28,.08,0),.075,.075),((.46,.04,0),.065,.07),((.52,.03,0),.02,.03)],'plaster',W,9)
        for s in(-1,1): b.rock((.04,.17,s*.115),(.055,.045,.03),'paint','2a2018',1,0,2,0);b.rock((.44,.075,s*.03),(.04,.02,.018),'paint','2a2018',1,0,2,0);b.loft([((-.14,.22,s*.10),.05,.05),((-.18,.30,s*.26),.042,.042),((-.16,.40,s*.42),.032,.032),((-.06,.54,s*.50),.018,.018),((.03,.64,s*.49),.004,.004)],'paint','c8b48c',7)
    for x,z,a,l in((-.5,.95,.4,.5),(.6,-.9,2.,.42),(1.1,.8,1.1,.36)): c,s=np.cos(a)*l/2,np.sin(a)*l/2;b.cyl((x-c,.05,z-s),(x+c,.05,z+s),.030,.026,'plaster',W,6);[b.rock((x+q*c,.05,z+q*s),(.05,.042,.05),'plaster',W,1,.1,2,1) for q in(-1,1)]
    b.save('bones',.5)
def tumble():
    b=B(185);r=b.r;b.solid=False
    for i in range(44):
        a=norm(r.normal(size=3));u=norm(np.cross(a,r.normal(size=3)));R_=.34+.12*r.random();e0=r.random()*6;b.loft([((u*np.cos(e0+t)+np.cross(a,u)*np.sin(e0+t))*R_*(1-.10*t)+a*.10*np.sin(t*3),.0085,.0085) for t in np.linspace(0,2.6,7)],'paint',hexc('b89868')*(.75+.5*r.random()),3)
    b.save('tumble',.3)
def ring_seg():
    """One 100 m span of the Halo wreck. +Y is outward, X runs along the arc."""
    b=B(81);w=100
    with b.collide():
        b.extr([(-13,-7),(13,-7),(17,0),(12,8),(-12,8),(-17,0)],w,'ring','ffffff') if False else None
        with b.at(r=(0,90,0)): b.extr([(-13,-7),(13,-7),(17,0),(12,8),(-12,8),(-17,0)],w,'ring','f4ecdc')
        for i in range(6):
            x=-w/2+8+i*w/6
            with b.at((x,0,0),(0,90,0)): b.extr([(-15,-8.6),(15,-8.6),(19.4,0),(13.6,9.8),(-13.6,9.8),(-19.4,0)],3.4,'gold','d8b070')
        for i in range(5):
            x=-w/2+16.5+i*w/6
            for s_ in(-1,1): b.box((x,8.6,s_*6.5),(9,1.6,6),'ring','d8ccb8',.5);b.box((x,2.5,s_*16),(8,4,3),'brushed','b8a888',.4)
    for i in range(5):
        x=-w/2+16.5+i*w/6;b.box((x,-7.2,0),(10.5,.8,3.0),'paint','70e8ff',.2,emit=1.6)
        for s_ in(-1,1): b.box((x,-7.3,s_*7),(9,.9,.5),'paint','ffc070',.1,emit=1.0)
    for z,am,ph in((-11.4,.5,0.),(11.4,.5,2.),(-3.4,1.5,1.),(4.1,1.3,4.)): # what still runs in it: molten seams the length of the span
        P=[(x,-7.35-(1.35 if min(abs((x+w/2-8)-k*w/6) for k in range(6))<2.6 else 0),z+am*np.sin(x*.0628*2+ph)+.35*am*np.sin(x*.0628*7+ph)) for x in np.linspace(-w/2,w/2,41)];b.loft([(p,.30+.16*np.sin(i*.9+ph),.42) for i,p in enumerate(P)],'paint','ff9a30',4,emit=2.3)
    for i in range(16): x=-w/2+6*i+4;z=-10+20*b.r.random();b.loft([((x,-7.4,z),.05,.12),((x+2.2*b.r.normal(),-7.4,z+2+2*b.r.random()),.22,.3),((x+3*b.r.normal(),-7.4,z+5+3*b.r.random()),.04,.1)],'paint','ff8c28',4,emit=2.)
    with b.far(): # beyond 700 m: same silhouette, seams fat enough to survive as light
        with b.at(r=(0,90,0)): b.extr([(-13,-7),(13,-7),(17,0),(12,8),(-12,8),(-17,0)],w,'ring','f4ecdc')
        for i in range(6):
            with b.at((-w/2+8+i*w/6,0,0),(0,90,0)): b.extr([(-15,-8.6),(15,-8.6),(19.4,0),(13.6,9.8),(-13.6,9.8),(-19.4,0)],3.4,'gold','d8b070')
        for z,q in((-10.5,2.1),(0,2.6),(10.5,2.1)): b.box((0,-8.9,z),(w+1,.5,q),'paint','ff9428',emit=2.4)
        for s_ in(-1,1): b.box((0,0,s_*18.8),(w+1,2.0,1.4),'paint','ff9428',emit=2.)
    b.save('ring_seg',9,12,ground=False)
def ring_shard():
    b=B(82)
    with b.collide():
        for i in range(5):
            with b.at((i*9-20,b.r.normal()*4,b.r.normal()*5),(b.r.random()*70,b.r.random()*360,b.r.random()*50)): b.rock((0,0,0),(11-i*1.2,7-i*.7,9-i),'ring','f0e4d0',2,cuts=11);b.box((0,1,5.6-i*.5),(9-i,.7,2),'paint','70e8ff',.15,emit=1.3);[b.rock((b.r.normal()*4,b.r.normal()*3,-4.5+i*.3),(2.2,.35,.5),'paint','ffa840',1,.3,2,2,emit=3.4) for _ in range(2)]
    b.save('ring_shard',9,12,ground=False)
def banana():
    """banana plant: sheathed stem, torn paddle leaves, a real bunch of fruit with its purple bud"""
    b=B(120)
    for (ox,oz,k) in((0,0,1.),(.8,.35,.55),(-.5,.6,.38)):
        o=np.array([ox,0,oz]);H=2.7*k;b.loft([(o-[0,.1,0],.19*k,.19*k),(o+[.05,H*.5,0],.15*k,.15*k),(o+[.10,H,0],.09*k,.09*k)],'junglebark',hexc('a8c070'),7);t=o+[.10,H-.05,0]
        for i in range(9 if k==1 else 5): a=i*2.4+ox;b.card(t,(np.cos(a),1.5-.12*i,np.sin(a)),(-np.sin(a),0,np.cos(a)),.95*k**.6,2.7*k**.7,'bigleaf',hexc('48622f')*(.8+.45*b.r.random()),(np.cos(a)*.5,1,np.sin(a)*.5),.9,.45,1.25,4)
    P=[np.array(p) for p in((.1,2.6,0),(.45,2.75,.1),(.75,2.45,.15),(.82,1.9,.16),(.82,1.55,.16))];b.loft([(p,.035,.035) for p in P],'junglebark','8aa850',5)
    for r_ in range(5):
        for i in range(8): a=i*.785+r_*.4;y=2.36-.16*r_;q=.10+.02*(4-r_);c=np.array([.80,y,.16]);d=np.array([np.cos(a),0,np.sin(a)]);b.loft([(c+d*q*.4,.02,.02),(c+d*(q+.05)+[0,.03,0],.032,.032),(c+d*(q+.08)+[0,.12,0],.030,.030),(c+d*(q+.06)+[0,.19,0],.008,.008)],'paint',['e8c840','c8c848','a0b840'][min(r_//2,2)],5)
    b.loft([((.82,1.56,.16),.05,.05),((.82,1.42,.16),.10,.10),((.82,1.22,.16),.01,.01)],'paint','7a2a5a',7);
    with b.far():
        b.loft([((0,0,0),.18,.18),((.1,2.7,0),.09,.09)],'junglebark',hexc('a8c070'),4,cap=False);b.box((.8,2.0,.16),(.3,.75,.3),'paint','d0c044')
        for i in range(8): a=i*2.4;b.card((.1,2.65,0),(np.cos(a),1.5-.13*i,np.sin(a)),(-np.sin(a),0,np.cos(a)),1.05,2.7,'bigleaf','6aa844',(np.cos(a)*.5,1,np.sin(a)*.5),.9,.45,1.25,2)
    b.save('banana',.9)
def heliconia():
    """lobster-claw flowers: zig-zag red and gold bracts over paddle leaves"""
    b=B(121)
    for i in range(9): a=i*2.4;h=.5+1.*b.r.random();t=np.array([np.cos(a)*.30,h,np.sin(a)*.30]);b.cyl((np.cos(a)*.12,0,np.sin(a)*.12),t,.025,.018,'junglebark','88b058',4,cap=False);b.card(t,(np.cos(a)*.6,1,np.sin(a)*.6),(-np.sin(a),0,np.cos(a)),.52,1.35,'bigleaf',hexc('46703c')*(.8+.4*b.r.random()),(np.cos(a)*.5,1,np.sin(a)*.5),.9,.4,.7,3)
    for i in range(4):
        a=i*1.7+.5;p=np.array([np.cos(a)*.22,0,np.sin(a)*.22]);q=p*1.9+[0,1.45+.25*(i%2),0];b.cyl(p,q,.022,.016,'junglebark','88a848',4,cap=False);sd=np.array([-np.sin(a),0,np.cos(a)])
        for j in range(7): s=(-1)**j;c=q+[0,.10*j,0];L_=.30-.028*j;b.loft([(c,.022,.03),(c+sd*s*L_*.5+[0,.05,0],.035,.045),(c+sd*s*L_+[0,.16,0],.003,.004)],'paint',hexc('f03828' if j<5 else 'f8b030')*(.9+.15*b.r.random()),5)
    b.save('heliconia',0)
def orchids():
    """bromeliad rosettes and orchids on a rotting, mossy stump of root"""
    b=B(122);b.rock((0,.1,0),(.55,.34,.42),'junglebark','a8b880',2,.2,2,3)
    for (x,z,k,c) in((-.25,.05,1.,'f04868'),(.28,-.12,.8,'f08a30'),(.05,.3,.65,'d050d0')):
        for i in range(13): a=i*2.4;e=.5+.09*i;b.card((x,.34,z),(np.cos(a),e,np.sin(a)),(-np.sin(a),0,np.cos(a)),.16*k,.62*k,'bigleaf',(hexc(c)*1.1 if i>8 else hexc('567a48')*(.8+.4*b.r.random())),(np.cos(a)*.4,1,np.sin(a)*.4),.9,.15,.7,2)
    for i in range(3):
        a=i*2.1+1;P=[np.array([np.cos(a)*.18*t*2,.35+.75*t-.22*t*t,np.sin(a)*.18*t*2]) for t in np.linspace(0,1.3,6)];b.loft([(p,.010,.010) for p in P],'junglebark','6a9040',4)
        for p in P[2:]:
            for k in range(5): t=k*1.257;b.loft([(p,.006,.006),(p+np.array([np.cos(t)*.05,np.sin(t)*.05,.02]),.026,.010),(p+np.array([np.cos(t)*.085,np.sin(t)*.085,.03]),.003,.003)],'paint',['f8e8f8','ff9ad8','ffd060'][i],4)
    b.save('orchids',0)
def giantroot():
    """arched buttress root you can walk under, draped with moss and vines"""
    b=B(123);r=b.r
    with b.collide():
        for (h,w,z0,R) in((3.6,4.6,0,.42),(2.3,3.1,1.3,.28)): P=[np.array([w*np.cos(a),h*np.sin(a)**.8-.35,z0+.8*np.sin(a*2+z0)]) for a in np.linspace(.0,np.pi,13)];b.loft([(p,R*(1.25-.45*np.sin(a)),R*(1.25-.45*np.sin(a))) for p,a in zip(P,np.linspace(0,np.pi,13))],'junglebark','c8c0a4',8)
    for i in range(22): a=.35+2.4*r.random();p=np.array([4.6*np.cos(a),3.6*np.sin(a)**.8-.3,.8*np.sin(2*a)]);b.card(p+[0,-.2,(-1)**i*.36],(0,-1,.03),(1,0,r.normal()*.4),.7,1.1+1.3*r.random(),'vine',hexc('4a6a34')*(.8+.4*r.random()),(0,.4,(-1)**i),.9,.4,0,3)
    for i in range(16): a=.5+2.1*r.random();p=np.array([4.6*np.cos(a),3.6*np.sin(a)**.8+.02,.8*np.sin(2*a)]);t=i*2.4;b.card(p,(np.cos(t)*.6,1,np.sin(t)*.6),(-np.sin(t),0,np.cos(t)),.42,.8,'fern',hexc('4a7236')*(.8+.4*r.random()),(0,1,0),.9,.3,.7,2)
    b.save('giantroot',2.5,12)
if __name__=='__main__': run([elder,gnarltree,banana,heliconia,orchids,giantroot,oak_a,oak_b,maple,birch,blossom,pine_a,pine_b,pine_c,kapok,palm_a,palm_b,fern,bigleaf,bush,berry,flowers_a,flowers_b,flowers_c,reeds,lily,kelp,coral_a,coral_b,coral_c,rock_a,rock_b,rock_c,rock_red,crag_a,crag_b,crag_red,arch_red,hoodoo_a,hoodoo_b,ore_gold,ore_azure,ore_ember,mushrooms,log,stump,deadtree,cactus,barrel,prickly,yucca,ocotillo,sage,sage_b,bones,tumble,ring_seg,ring_shard,oak_c,oak_d,oak_e,maple_b,maple_c,birch_b,birch_c,fig_a,fig_b,pine_d,pine_e,pine_f,pine_g,kapok_b,kapok_c,bush_b,bush_c,rock_d,rock_e,rock_f,rock_g,rock_red_b,rock_red_c,crag_c,crag_d,crag_red_b])
