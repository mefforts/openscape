from kit import *
def J(rows):
    ix={r[0]:i for i,r in enumerate(rows)};return [(n,ix[p] if p else -1,pos) for n,p,pos in rows],ix
def tube(b,ix,pts,layer,tint,n=8,sq=1.,**k):
    """pts: (pos, rx, rz, {bone:w} or 'bone')"""
    W=[{ix[a]:v for a,v in (p[3].items() if isinstance(p[3],dict) else [(p[3],1.)])} for p in pts];b.loft([(p[0],p[1],p[2]) for p in pts],layer,tint,n,wts=W,sq=sq,**k)
def stick(b,ix,bone,fn):
    """rigid part: build with fn, bind to one bone"""
    n0={k:len(v) for k,v in b.k.items()};fn()
    for k,v in b.k.items():
        for d in v[n0.get(k,0):]: d['j']=np.zeros(d['p'].shape[:2]+(4,));d['j'][...,0]=ix[bone];d['w']=np.tile([1.,0,0,0],d['p'].shape[:2]+(1,))
def blade(b,ix,p,d,nrm,L_,w,bones,tint,layer='feather',seg=3,curl=0.):
    """one real feather: tapered, slightly folded along the quill"""
    d=norm(np.array(d,float));nrm=norm(np.array(nrm,float));s=norm(np.cross(d,nrm));V=[];prof=[.35,1.,.92,.0] if seg==3 else [.4,1,0.];P=np.array(p,float);dd=d.copy()
    for i,q in enumerate(prof): c=P+dd*L_*i/seg-nrm*curl*(i/seg)**2;V.append((c+s*w*.5*q-nrm*w*.10,c+nrm*w*.02,c-s*w*.5*q-nrm*w*.10))
    T=[]
    for i in range(seg):
        a,m,c=V[i];e,f,g=V[i+1];T+=[(a,e,f),(a,f,m),(m,f,g),(m,g,c)]
    T=np.array([t for t in T if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-7]);T=np.concatenate([T,T[:,::-1]-nrm*.004]);j=np.zeros((len(T),3,4));w4=np.zeros_like(j)
    for k,(bn,x) in enumerate(bones.items()): j[...,k]=ix[bn];w4[...,k]=x
    q=(T-P)@np.stack([s,d],1);b.tri(T,None,q/np.array([.5,.5])+b.r.random(),layer,tint,J=j,W=w4)
def hero():
    """a road-worn wanderer: hood, torn cloak, dark plate over a quilted coat"""
    b=B(1);R=[('root','',(0,1.0,0)),('spine','root',(0,1.12,0)),('chest','spine',(0,1.30,0)),('neck','chest',(0,1.50,0)),('head','neck',(0,1.58,-.01))]
    for s,x in(('l',-1),('r',1)): R+=[('arm_'+s,'chest',(x*.195,1.435,0)),('fore_'+s,'arm_'+s,(x*.235,1.165,0)),('hand_'+s,'fore_'+s,(x*.25,.925,-.02)),('leg_'+s,'root',(x*.095,.97,0)),('shin_'+s,'leg_'+s,(x*.105,.52,0)),('foot_'+s,'shin_'+s,(x*.105,.09,.01))]
    for i in range(4): R.append((f'cape{i}','chest' if i==0 else f'cape{i-1}',(0,1.42-.30*i,.13+.025*i)))
    R+=[('scarf0','neck',(.13,1.49,.09)),('scarf1','scarf0',(.19,1.42,.32)),('scarf2','scarf1',(.19,1.36,.56))]
    JN,ix=J(R);T=lambda *p,**k:tube(b,ix,list(p),*k.pop('m'),**k)
    coat='3a4250';mail='4a4e56';iron='9aa2ac';iron2='7c848e';edge='e0b050';lea='5a3826';dark='262a34';cloak='1c5a68';lining='9a4a22';wine='b8342c';skin='c98f68';glow='7af0ff'
    # quilted coat, mail showing at the hem, breastplate over it
    T(((0,1.50,0),.075,.07,'neck'),((0,1.465,0),.165,.105,'chest'),((0,1.38,-.005),.20,.135,'chest'),((0,1.24,0),.172,.125,{'chest':.5,'spine':.5}),((0,1.10,0),.145,.112,{'spine':.6,'root':.4}),((0,1.0,0),.172,.13,'root'),m=('fabric',coat),n=12,sq=.85)
    T(((0,1.475,-.004),.128,.092,'chest'),((0,1.43,-.008),.176,.132,'chest'),((0,1.36,-.014),.200,.156,'chest'),((0,1.27,-.012),.190,.150,{'chest':.8,'spine':.2}),((0,1.185,-.004),.162,.130,{'chest':.5,'spine':.5}),((0,1.165,-.004),.170,.138,{'chest':.4,'spine':.6}),m=('brushed',iron),n=14,cap=False,sq=.9)
    stick(b,ix,'chest',lambda:[b.loft([((0,1.455,-.112),.010,.012),((0,1.38,-.166),.012,.016),((0,1.27,-.160),.010,.012),((0,1.20,-.134),.006,.006)],'brushed',iron,5),*[b.loft([((x*.03,1.44,-.118),.006,.008),((x*.10,1.405,-.146),.007,.010),((x*.165,1.40,-.088),.006,.008)],'gold',edge,4) for x in(-1,1)]])
    for r,(y,w,z,bn) in enumerate(((1.15,.172,.140,{'spine':.5,'root':.5}),(1.085,.180,.148,{'spine':.3,'root':.7}))): T(((0,y+.045,-.002),w-.012,z-.012,bn),((0,y,-.002),w,z,bn),((0,y-.012,-.002),w-.004,z-.004,bn),m=('brushed',iron if r else iron2),n=14,cap=False,sq=.9)
    for s,x in(('l',-1),('r',1)):
        T(((x*.06,1.04,0),.115,.13,'root'),((x*.09,.86,0),.13,.15,{'root':.55,'leg_'+s:.45}),((x*.112,.72,.01),.140,.165,{'root':.35,'leg_'+s:.65}),((x*.116,.66,.015),.144,.172,{'root':.3,'leg_'+s:.7}),m=('fabric',coat),n=9,cap=False)
        T(((x*.110,.74,.012),.128,.152,{'root':.35,'leg_'+s:.65}),((x*.116,.60,.015),.135,.160,{'root':.28,'leg_'+s:.72}),m=('brushed',mail),n=9,cap=False)
        def tass(): # overlapping hip plates
            for k,(y0,h,o) in enumerate(((1.02,.13,0),(.92,.13,.012),(.82,.12,.022))):
                V=[(x*(.055),y0,-.128-o),(x*.15,y0,-.098-o),(x*(.205+o),y0,-.01),(x*.052,y0-h,-.150-o),(x*(.165),y0-h,-.118-o),(x*(.222+o),y0-h+.012,-.012)];b.tri([[V[a] for a in t] for t in((0,1,4),(0,4,3),(1,2,5),(1,5,4),(4,1,0),(3,4,0),(5,2,1),(4,5,1))],None,None,'brushed',iron if k%2 else iron2)
        n0={k:len(v) for k,v in b.k.items()};tass()
        for k,v in b.k.items():
            for d in v[n0.get(k,0):]: f=d['p'].shape[:2];d['j']=np.tile([ix['root'],ix['leg_'+s],0,0],f+(1,)).astype(float);y=np.clip((1.0-d['p'][...,1])/.36,0,.7);d['w']=np.stack([1-y,y,y*0,y*0],-1)
        T(((x*.09,.95,0),.088,.095,'leg_'+s),((x*.10,.74,0),.078,.085,'leg_'+s),((x*.105,.54,-.005),.058,.064,{'leg_'+s:.5,'shin_'+s:.5}),((x*.105,.44,.005),.060,.068,'shin_'+s),m=('fabric',dark),n=8,cap=False)
        T(((x*.105,.47,0),.075,.082,'shin_'+s),((x*.105,.43,.002),.070,.078,'shin_'+s),((x*.105,.30,.012),.064,.072,'shin_'+s),((x*.105,.13,.01),.050,.056,{'shin_'+s:.6,'foot_'+s:.4}),((x*.105,.03,.0),.052,.07,'foot_'+s),m=('leather',lea),n=9)
        stick(b,ix,'shin_'+s,lambda:[b.loft([((x*.105,.485,-.030),.062,.058),((x*.105,.40,-.026),.066,.064),((x*.105,.26,-.012),.058,.062),((x*.105,.14,-.006),.044,.054)],'brushed',iron,8),b.rock((x*.105,.515,-.052),(.056,.058,.036),'brushed','b4bcc6',2,0,2,0),*[b.cyl((x*.105,y,.012),(x*.105,y-.018,.012),.074-.03*(.42-y),.074-.03*(.42-y),'leather','2e2018',9) for y in(.40,.24)]])
        T(((x*.105,.075,.06),.045,.05,'foot_'+s),((x*.105,.065,-.04),.052,.055,'foot_'+s),((x*.107,.05,-.13),.048,.04,'foot_'+s),((x*.107,.04,-.185),.026,.025,'foot_'+s),m=('leather',lea),n=8)
        stick(b,ix,'foot_'+s,lambda:b.box((x*.106,.012,-.04),(.098,.026,.26),'leather','1c1410',.008))
        T(((x*.15,1.45,0),.06,.07,'chest'),((x*.20,1.44,0),.072,.078,{'chest':.4,'arm_'+s:.6}),((x*.215,1.32,0),.060,.064,'arm_'+s),((x*.233,1.18,0),.048,.052,{'arm_'+s:.5,'fore_'+s:.5}),((x*.242,1.06,-.008),.046,.050,'fore_'+s),m=('fabric',coat),n=9)
        T(((x*.240,1.125,-.006),.050,.056,'fore_'+s),((x*.241,1.10,-.006),.058,.063,'fore_'+s),((x*.244,1.03,-.010),.054,.058,'fore_'+s),((x*.249,.95,-.018),.042,.046,'fore_'+s),((x*.250,.935,-.018),.048,.052,'fore_'+s),m=('brushed',iron),n=9)
        T(((x*.250,.95,-.018),.030,.036,'hand_'+s),((x*.252,.89,-.022),.026,.044,'hand_'+s),((x*.250,.83,-.028),.022,.040,'hand_'+s),((x*.244,.795,-.034),.012,.026,'hand_'+s),m=('leather',lea),n=7)
        T(((x*.238,.915,-.055),.013,.015,'hand_'+s),((x*.230,.87,-.078),.012,.013,'hand_'+s),m=('leather',lea),n=5)
        def pauldron():
            for k in range(3): b.loft([((x*(.160+.022*k),1.512-.050*k,0),.034,.046),((x*(.205+.016*k),1.500-.053*k,0),.080-.004*k,.102-.004*k),((x*(.250+.010*k),1.444-.055*k,0),.076-.004*k,.098-.004*k),((x*(.262+.009*k),1.408-.055*k,0),.064-.004*k,.086-.004*k)],'brushed',('b4bcc6',iron,iron2)[k],12)
            b.loft([((x*(.262+.062*np.cos(a)**2-.0),1.414,.092*np.sin(a)),.0095,.0095) for a in np.linspace(-1.45,1.45,13)],'gold',edge,6);b.loft([((x*.165,1.512,-.075),.009,.009),((x*.205,1.560,-.03),.010,.010),((x*.205,1.560,.03),.010,.010),((x*.165,1.512,.075),.009,.009)],'gold',edge,6)
            b.rock((x*.316,1.462,0),(.014,.026,.030),'paint',glow,1,0,2,0,emit=1.6)
        stick(b,ix,'arm_'+s,pauldron)
        stick(b,ix,'fore_'+s,lambda:[b.box((x*.300,1.035,-.010),(.014,.120,.022),'paint',glow,.004,emit=1.4),b.loft([((x*.244+.062*np.cos(a),1.100,-.008+.067*np.sin(a)),.006,.006) for a in np.linspace(0,2*np.pi,15)],'gold',edge,5)])
        T(((x*.236,1.20,.0),.050,.054,'arm_'+s),((x*.236,1.17,-.0),.060,.066,{'arm_'+s:.5,'fore_'+s:.5}),((x*.238,1.135,-.002),.050,.054,'fore_'+s),m=('brushed','b4bcc6'),n=8)
    # belts, satchel, lantern, sword hilt's empty hanger, wine-dark sash
    T(((0,1.062,0),.176,.142,{'spine':.3,'root':.7}),((0,1.015,0),.184,.148,'root'),m=('leather',lea),n=12,cap=False,sq=.85)
    T(((0,1.02,0),.180,.146,'root'),((0,.985,0),.188,.154,'root'),m=('fabric',wine),n=12,cap=False,sq=.85)
    for w,x0,l in((.055,-.03,.30),(.045,.035,.22)): T(((x0,1.00,-.150),w*.5,.012,'root'),((x0*1.2,.90,-.166),w*.6,.010,{'root':.8,'leg_l':.1,'leg_r':.1}),((x0*1.5,1.0-l,-.172),w*.62,.007,{'root':.5,'leg_l':.25,'leg_r':.25}),((x0*1.3,.965-l,-.170),.006,.004,{'root':.5,'leg_l':.25,'leg_r':.25}),m=('fabric',wine),n=6)
    stick(b,ix,'root',lambda:[b.box((.0,1.040,-.150),(.055,.050,.016),'gold',edge,.008),b.box((.198,.94,.05),(.07,.15,.13),'leather','5c3c26',.02),b.box((.236,.98,.05),(.012,.09,.12),'leather','3e281a',.005),b.cyl((.17,1.0,.16),(.17,1.0,.02),.03,.03,'fabric','6a5a44',7),b.cyl((-.205,.93,-.03),(-.205,.83,-.03),.034,.034,'paint','ffd48a',6,smooth=False,emit=2.2),b.cyl((-.205,.955,-.03),(-.205,.93,-.03),.018,.042,'gold',edge,6),b.cyl((-.205,.83,-.03),(-.205,.815,-.03),.042,.042,'gold',edge,6)])
    b.mark('lantern',(-.205,.88,-.03))
    T(((-.115,1.485,-.095),.022,.008,'chest'),((-.085,1.44,-.150),.022,.008,'chest'),((-.045,1.385,-.186),.022,.008,'chest'),((0,1.32,-.190),.022,.008,'chest'),((.05,1.24,-.176),.022,.008,{'chest':.5,'spine':.5}),((.10,1.16,-.158),.022,.008,'spine'),((.155,1.075,-.115),.022,.008,{'spine':.4,'root':.6}),((.185,1.03,-.05),.022,.008,'root'),m=('leather','5a3a24'),n=4)
    # head, face in the shade of the hood
    T(((0,1.46,.005),.055,.055,'chest'),((0,1.56,0),.050,.052,'neck'),m=('fabric',dark),n=8,cap=False)
    import people as PP
    q=PP.P(11,False);o=dict(hair='short',hat='hood',eye='3f8f9a',jaw=1.04,smile=.003,brow=-.001);PP.head(q,o)
    for i,(y,a,z) in enumerate(((-34,62,40),(-14,64,34),(6,66,30),(26,64,36),(44,60,30))): PP.lock(q,[PP.on3(y-6,a,.004),PP.on3(y,a-12,.022),PP.on3(y+7,z+2,.022),PP.on3(y+12,z-14,.010)],.024,.013,.44+.12*(i%2),tip=.12)
    for x in(-1,1): PP.lock(q,[PP.on3(x*48,40,.006),PP.on3(x*60,22,.014),PP.on3(x*62,0,.014),PP.on3(x*60,-26,.012)],.018,.010,.50,tip=.15)
    for d in q.k['s']:
        p=(d['p']-[0,1.668,0])*[.99,.96,.97]+[0,1.655,.004];c=d['c'].copy();z=c[...,:3]<1e-6;v=c[...,:3].max(-1,keepdims=True)*1.25
        for t,m in((skin,z[...,1]&z[...,2]&~z[...,0]),('3a241a',z[...,2]&~z[...,0]&~z[...,1])): c[...,:3]=np.where(m[...,None],v*np.asarray(hexc(t)),c[...,:3])
        j=np.zeros_like(d['j']);j[...,0]=ix['head'];w=np.zeros_like(d['w']);w[...,0]=1;b.k.setdefault('s',[]).append({**d,'p':p,'c':c,'j':j,'w':w})
    # hood: rings from the crown of the head forward to a rim that throws the brow into shadow
    H=[(.238,1.560,.010,.012),(.205,1.592,.060,.072),(.160,1.634,.098,.122),(.090,1.660,.114,.146),(.015,1.668,.118,.146),(-.050,1.676,.120,.152),(-.100,1.684,.116,.150),(-.128,1.690,.108,.144)];n=16
    def shell(grow,flip,tint):
        V=np.array([[(np.sin(t)*(w+grow),y+np.cos(t)*(h+grow)*(1.0 if np.cos(t)>0 else 1.22)+(.020 if abs(np.sin(t))<.2 and np.cos(t)>0 else -.010 if .5<abs(np.sin(t))<.9 and np.cos(t)>0 else 0)*(z<.16),z-(.030*np.cos(t) if z<0 else 0)+(.030*max(0,-np.cos(t)))*(z<.05)) for t in np.arange(n)/n*2*np.pi] for z,y,w,h in H])
        Q=[]
        for i in range(len(H)-1):
            for k in range(n): a,c,d,e=V[i][k],V[i][(k+1)%n],V[i+1][(k+1)%n],V[i+1][k];Q+=[(a,c,d),(a,d,e)]
        Q=np.array(Q);ct=np.array([0,1.672,0.]);nn=np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]);bad=(nn*(Q.mean(1)-ct)).sum(1)<0
        if flip: bad=~bad
        Q[bad]=Q[bad][:,::-1];Vn=norm((V-ct)*[1,1,.8]);b.tri(Q,norm((Q-ct)*[1,1,.7])*(-1 if flip else 1),None,'fabric',tint)
        return V
    def hood():
        V=shell(.006,False,cloak);shell(-.004,True,lining);r=V[-1];L_=[(r[k%n]+[0,0,.004],.011,.013) for k in range(n+1)];b.loft(L_,'gold',edge,6,cap=False)
    stick(b,ix,'head',hood)
    # shoulder mantle with a ragged edge, then the wound scarf
    def cloth(rows,cw,span,nn,tint,lin,fold,tear):
        V=[[None]*nn for _ in rows];m=len(rows)
        for i,(y,w,z) in enumerate(rows):
            for k in range(nn): t=(k/(nn-1)-.5)*span;f=fold*i/(m-1)*np.cos(k*np.pi*.66+.4);V[i][k]=np.array([np.sin(t)*(w+f),y+(tear[k] if i==m-1 else 0),np.cos(t)*(z+f)])
        Tt=[];jj=[];ww=[]
        for i in range(m-1):
            for k in range(nn-1):
                q=[(i,k),(i+1,k),(i+1,k+1),(i,k+1)]
                for t in((0,1,2),(0,2,3)): Tt.append([V[q[g][0]][q[g][1]] for g in t]);D=[cw[q[g][0]] for g in t];jj.append([([ix[a] for a in d]+[0]*4)[:4] for d in D]);ww.append([(list(d.values())+[0]*4)[:4] for d in D])
        Tt=np.array(Tt);jj=np.array(jj,float);ww=np.array(ww,float);sh=np.array([hexc(tint)*q for q in np.linspace(1.08,.66,m)]);b.tri(Tt,None,None,'fabric',tint,J=jj,W=ww);b.tri((Tt*[.965,1,.965])[:,::-1],None,None,'fabric',lin,J=jj[:,::-1],W=ww[:,::-1]);return V,cw,rows
    r=np.random.default_rng(5);nn=15;tear=np.where(np.arange(nn)%3==1,.10,0.)+r.random(nn)*.11-.06
    CL=cloth([(1.500,.150,.130),(1.40,.232,.186),(1.24,.262,.204),(1.06,.290,.222),(.88,.322,.246),(.70,.352,.264),(.52,.376,.268),(.36,.392,.264)],[{'chest':1.},{'chest':.4,'cape0':.6},{'cape0':.8,'cape1':.2},{'cape0':.2,'cape1':.8},{'cape1':.5,'cape2':.5},{'cape2':.8,'cape3':.2},{'cape3':1.},{'cape3':1.}],2.9,nn,cloak,lining,.030,tear)
    def laid(P0,P1,layer,tint,em=0.,g=.010): # two rows of (t along the cloth 0..1, how far down 0..1) made into a ribbon lying on it
        V,cw,rows=CL;m=len(rows);T_=[];jj=[];ww=[]
        def at(t,u):
            a=np.clip(u*(m-1),0,m-1.001);i=int(a);f=a-i;c=np.clip(t*(nn-1),0,nn-1.001);k=int(c);e=c-k;p=(V[i][k]*(1-e)+V[i][k+1]*e)*(1-f)+(V[i+1][k]*(1-e)+V[i+1][k+1]*e)*f;W={}
            for q,z in((cw[i],1-f),(cw[i+1],f)):
                for n_,x_ in q.items(): W[n_]=W.get(n_,0)+x_*z
            W=sorted(W.items(),key=lambda x:-x[1])[:4];return p+norm(p*[1,0,1])*g,[ix[a] for a,_ in W]+[0]*(4-len(W)),[x for _,x in W]+[0]*(4-len(W))
        for i in range(len(P0)-1):
            q=[at(*P0[i]),at(*P0[i+1]),at(*P1[i+1]),at(*P1[i])]
            for t in((0,1,2),(0,2,3)):
                v=[q[k] for k in t]
                if np.cross(v[1][0]-v[0][0],v[2][0]-v[0][0])@(v[0][0]*[1,0,1])<0: v=v[::-1]
                T_.append([x[0] for x in v]);jj.append([x[1] for x in v]);ww.append([x[2] for x in v])
        b.tri(np.array(T_),None,None,layer,tint,emit=em,J=np.array(jj,float),W=np.array(ww,float))
    ts=np.linspace(0,1,43);laid([(t,.905) for t in ts],[(t,.945) for t in ts],'gold',edge);laid([(t,.87) for t in ts],[(t,.882) for t in ts],'gold',edge)
    ring=lambda a,r_:(.5+r_*np.sin(a)*.115,.520-r_*np.cos(a)*.118);aa=np.linspace(-1.75,3.55,33);laid([ring(a,1.) for a in aa],[ring(a,.76) for a in aa],'paint','ffc45c',.28,.012) # the broken ring, worn on the back
    for a0 in(-1.35,0.,1.35,2.7): laid([ring(a0-.10,1.28),ring(a0+.10,1.28)],[ring(a0-.05,1.08),ring(a0+.05,1.08)],'paint','ffc45c',.28,.012)
    nn=19;tear=np.where(np.arange(nn)%2==1,.045,-.02)+r.random(nn)*.03
    cloth([(1.545,.086,.090),(1.515,.150,.128),(1.475,.222,.168),(1.40,.282,.196),(1.30,.305,.214)],[{'neck':.6,'chest':.4},{'chest':1.},{'chest':1.},{'chest':1.},{'chest':.7,'cape0':.3}],4.3,nn,'2a7484',lining,.014,tear)
    T(((0,1.485,-.010),.132,.124,'chest'),((0,1.525,-.008),.122,.122,{'chest':.6,'neck':.4}),((0,1.560,-.012),.098,.104,'neck'),((0,1.575,-.008),.080,.086,'neck'),m=('fabric',wine),n=13,cap=False)
    T(((.01,1.500,-.004),.126,.124,'chest'),((-.01,1.540,-.018),.118,.122,{'chest':.4,'neck':.6}),((0,1.556,-.02),.092,.10,'neck'),m=('fabric','8e261f'),n=11,cap=False)
    T(((.10,1.535,.10),.05,.02,'neck'),((.15,1.50,.20),.055,.014,'scarf0'),((.19,1.42,.36),.06,.012,{'scarf0':.5,'scarf1':.5}),((.19,1.36,.56),.065,.010,{'scarf1':.4,'scarf2':.6}),((.19,1.31,.78),.050,.008,'scarf2'),((.21,1.30,.86),.012,.004,'scarf2'),m=('fabric',wine),n=6)
    for d in b.k['s']:
        W_=lambda *n:sum(((d['j']==ix[i])*d['w']).sum(-1) for i in n);p=d['p'].copy();y=p[...,1]
        for s,x in(('l',-1),('r',1)):
            f=W_('fore_'+s,'hand_'+s)*(np.hypot(p[...,0]-x*.245,p[...,2]+.015)<.13);k=1+np.interp(y,[.80,.93,.96,1.05,1.16],[.34,.32,.22,.18,.04])*f;p[...,0]=x*.245+(p[...,0]-x*.245)*k;p[...,2]=-.015+(p[...,2]+.015)*k
            l=W_('shin_'+s,'foot_'+s);k=1+np.interp(y,[0,.12,.30,.44,.56],[.26,.28,.28,.20,.08])*l;p[...,0]=x*.107+(p[...,0]-x*.105)*k;p[...,2]*=k
        d['p']=p
    b.save('hero',.5,24,JN,ground=False)
def quad(R,h,front,rear,x=.17):
    for s,q in(('l',-1),('r',1)): R+=[('f1'+s,'chest',(q*x,h,front)),('f2'+s,'f1'+s,(q*x,h*.55,front+.02)),('f3'+s,'f2'+s,(q*x,h*.22,front)),('h1'+s,'hips',(q*x,h*1.02,rear)),('h2'+s,'h1'+s,(q*x,h*.58,rear+.02)),('h3'+s,'h2'+s,(q*x,h*.26,rear+.10))]
def horse():
    b=B(2);R=[('hips','',(0,1.32,.55)),('chest','hips',(0,1.34,-.05)),('neck1','chest',(0,1.48,-.62)),('neck2','neck1',(0,1.80,-.88)),('head','neck2',(0,2.10,-1.05)),('jaw','head',(0,2.02,-1.12)),('tail0','hips',(0,1.44,.98)),('tail1','tail0',(0,1.18,1.14)),('tail2','tail1',(0,.86,1.20))];quad(R,1.16,-.52,.66)
    JN,ix=J(R);T=lambda *p,**k:tube(b,ix,list(p),*k.pop('m'),**k);c='8a5432';dk='2e2220'
    T(((0,1.36,1.02),.10,.12,'hips'),((0,1.30,.90),.23,.27,'hips'),((0,1.28,.66),.30,.35,'hips'),((0,1.25,.30),.285,.33,{'hips':.6,'chest':.4}),((0,1.23,-.05),.30,.345,'chest'),((0,1.24,-.38),.285,.37,'chest'),((0,1.27,-.62),.22,.32,'chest'),((0,1.30,-.76),.12,.19,'chest'),m=('fur',c),n=14,sq=.95)
    T(((0,1.30,-.52),.19,.27,'chest'),((0,1.52,-.70),.145,.235,{'chest':.4,'neck1':.6}),((0,1.76,-.86),.115,.19,{'neck1':.6,'neck2':.4}),((0,2.00,-.98),.095,.155,'neck2'),((0,2.14,-1.03),.085,.12,{'neck2':.4,'head':.6}),m=('fur',c),n=12)
    T(((0,2.17,-.98),.07,.07,'head'),((0,2.15,-1.10),.098,.125,'head'),((0,2.06,-1.24),.085,.112,'head'),((0,1.95,-1.40),.062,.078,'head'),((0,1.87,-1.52),.058,.068,'head'),((0,1.83,-1.585),.038,.045,'head'),m=('fur',c),n=11,sq=.9)
    def face():
        b.poly([(-.03,2.18,-1.20),(.03,2.18,-1.20),(.018,1.93,-1.50),(-.018,1.93,-1.50),(0,2.0,-1.3)],[(0,1,2,3)],'fur','f4ece0',orient=False)
        for x in(-1,1): b.rock((x*.088,2.12,-1.17),(.018,.024,.028),'glassdark','201814',1,0,2,0);b.loft([((x*.05,2.21,-1.0),.032,.024),((x*.062,2.30,-1.0),.030,.016),((x*.05,2.37,-1.02),.003,.003)],'fur',c,6);b.rock((x*.036,1.875,-1.56),(.012,.016,.018),'leather','1c1210',1,0,2,0);b.cyl((x*.09,2.14,-1.08),(x*.064,1.95,-1.44),.012,.012,'leather','4a2a18',4)
        T(((-.10,2.16,-1.12),.012,.02,'head'),((0,2.235,-1.10),.012,.02,'head'),((.10,2.16,-1.12),.012,.02,'head'),m=('leather','4a2a18'),n=4);b.lathe([(.075,0),(.077,.02)],'leather','4a2a18',8,(0,1.92,-1.43))
    stick(b,ix,'head',face)
    for s,q in(('l',-1),('r',1)):
        x=q*.17
        T(((q*.14,1.34,-.50),.11,.19,'chest'),((x,1.12,-.53),.105,.155,{'chest':.35,'f1'+s:.65}),((x,.86,-.51),.075,.10,'f1'+s),((x,.64,-.50),.056,.064,{'f1'+s:.5,'f2'+s:.5}),((x,.42,-.50),.040,.046,'f2'+s),((x,.26,-.51),.046,.052,{'f2'+s:.5,'f3'+s:.5}),((x,.13,-.54),.044,.05,'f3'+s),m=('fur',c),n=9,tints=[c,c,c,'7a4a2e','5a3826',dk,dk])
        T(((q*.13,1.36,.68),.13,.24,'hips'),((x,1.10,.66),.125,.20,{'hips':.35,'h1'+s:.65}),((x,.84,.66),.085,.125,'h1'+s),((x,.66,.74),.058,.076,{'h1'+s:.4,'h2'+s:.6}),((x,.46,.77),.042,.050,'h2'+s),((x,.30,.76),.048,.056,{'h2'+s:.5,'h3'+s:.5}),((x,.13,.72),.046,.052,'h3'+s),m=('fur',c),n=9,tints=[c,c,c,'7a4a2e','5a3826',dk,dk])
        for bn,z in(('f3',-.55),('h3',.71)):
            stick(b,ix,bn+s,lambda:b.loft([((x,.0,z-.025),.072,.085),((x,.13,z+.01),.052,.058)],'leather','2a221c',9))
            for i in range(7): a=i*.9;blade(b,ix,(x+np.cos(a)*.045,.19,z+.02+np.sin(a)*.05),(np.cos(a)*.35,-1,np.sin(a)*.4),(np.cos(a),.3,np.sin(a)),.17,.05,{bn+s:1.},'e8dccc','fur')
    for i in range(30): f=i/29;p=np.array([0,1.52+.72*f,-.52-.44*f+.0])+[0,.02,.06];bn={'neck1':1-f,'neck2':f};sd=(-1)**i;blade(b,ix,p+[0,.03,0],(sd*.75,-1.0,.45),(sd,.4,.3),.36+.1*b.r.random(),.09,bn,hexc(dk)*(.8+.6*b.r.random()),'fur',curl=-.03)
    for i in range(6): blade(b,ix,(.0,2.24,-1.02),((i-2.5)*.06,-.5,-.8),(0,.8,-.5),.24,.06,{'head':1.},dk,'fur')
    T(((0,1.46,.96),.045,.045,'hips'),((0,1.38,1.08),.05,.05,'tail0'),((0,1.18,1.15),.075,.07,{'tail0':.4,'tail1':.6}),((0,.90,1.19),.085,.075,{'tail1':.4,'tail2':.6}),((0,.62,1.20),.05,.045,'tail2'),((0,.45,1.21),.005,.005,'tail2'),m=('fur',dk),n=8)
    def tack():
        b.loft([((0,1.56,.42),.21,.05),((0,1.60,.36),.23,.07),((0,1.575,.16),.21,.06),((0,1.585,-.06),.19,.065),((0,1.655,-.16),.10,.06),((0,1.70,-.19),.03,.03)],'leather','7a4a2a',10)
        for y,w,z in((1.0,.012,0),):
            for x in(-1,1): b.cyl((x*.29,1.42,-.02),(x*.36,.98,-.04),.02,.02,'leather','4a2a18',4);b.loft([((x*.36,.97,-.10),.012,.012),((x*.39,.89,-.10),.012,.012),((x*.36,.87,-.04),.03,.012),((x*.36,.89,.02),.012,.012),((x*.36,.97,.02),.012,.012)],'brushed','d0c8b8',5);b.loft([((x*.30,1.28,.52),.06,.14),((x*.36,1.22,.52),.075,.15),((x*.40,1.16,.52),.04,.12)],'leather','6a4226',8)
        b.cyl((-.33,1.62,.50),(.33,1.62,.50),.085,.085,'fabric','c8502e',9)
        for x in(-.2,.2): b.lathe([(.09,0),(.09,.03)],'leather','4a2a18',8,(x,1.60,.5))
    stick(b,ix,'chest',tack)
    T(((0,1.24,.40),.296,.345,'chest'),((0,1.235,-.12),.312,.36,'chest'),m=('fabric','365a78'),n=14,cap=False,sq=.95);T(((0,1.24,.42),.300,.350,'chest'),((0,1.24,.38),.302,.350,'chest'),m=('gold','ffffff'),n=14,cap=False,sq=.95)
    b.mark('seat',(0,1.66,.12));b.save('horse',.8,20,JN)
def griffin():
    b=B(3);R=[('hips','',(0,1.42,.62)),('chest','hips',(0,1.46,-.10)),('neck1','chest',(0,1.66,-.62)),('neck2','neck1',(0,1.95,-.84)),('head','neck2',(0,2.22,-.98)),('jaw','head',(0,2.14,-1.12)),('tail0','hips',(0,1.44,1.12)),('tail1','tail0',(0,1.34,1.52)),('tail2','tail1',(0,1.24,1.92))];quad(R,1.26,-.55,.74,.23)
    WX=[.26,1.15,2.15,3.05]
    for s,q in(('l',-1),('r',1)): R+=[('w0'+s,'chest',(q*WX[0],1.72,-.28)),('w1'+s,'w0'+s,(q*WX[1],1.80,-.16)),('w2'+s,'w1'+s,(q*WX[2],1.82,-.42)),('w3'+s,'w2'+s,(q*WX[3],1.80,-.22))]
    JN,ix=J(R);T=lambda *p,**k:tube(b,ix,list(p),*k.pop('m'),**k);lion='c08a4c';fe='8a5a34';wh='f2e8d4';dk='4a2e20'
    T(((0,1.42,1.16),.10,.11,'hips'),((0,1.37,1.02),.23,.25,'hips'),((0,1.37,.72),.29,.33,'hips'),((0,1.38,.32),.27,.32,{'hips':.6,'chest':.4}),((0,1.38,-.05),.33,.39,'chest'),((0,1.40,-.38),.35,.43,'chest'),((0,1.46,-.66),.26,.36,'chest'),((0,1.50,-.82),.12,.2,'chest'),m=('fur',lion),n=14,tints=[lion]*4+[lion,fe,fe,fe])
    T(((0,1.50,-.55),.24,.31,'chest'),((0,1.72,-.72),.20,.26,{'chest':.3,'neck1':.7}),((0,1.94,-.85),.155,.20,{'neck1':.5,'neck2':.5}),((0,2.14,-.94),.13,.155,'neck2'),((0,2.26,-1.0),.10,.12,'head'),m=('feather',wh),n=12)
    for lv in range(6): # layered ruff
        f=lv/5;n=15-lv;c=np.array([0,1.52+.60*f,-.58-.36*f]);rx,rz=.27-.13*f,.34-.18*f
        for i in range(n): a=(i+.5*(lv%2))/n*2*np.pi;o=np.array([np.cos(a)*rx,.0,np.sin(a)*rz]);blade(b,ix,c+o,(np.cos(a)*.35,-1,np.sin(a)*.3+.12),(np.cos(a),.35,np.sin(a)),.30,.13,{'chest':max(0,.6-f*1.5),'neck1':1-abs(f-.4),'neck2':f},hexc(wh)*(.82+.25*b.r.random())*(np.array([1,.9,.75]) if lv<2 else 1),curl=-.02)
    def face():
        b.loft([((0,2.24,-.90),.09,.10),((0,2.28,-1.02),.125,.125),((0,2.27,-1.14),.115,.115),((0,2.23,-1.24),.075,.085)],'feather',wh,11)
        b.loft([((0,2.225,-1.20),.062,.072),((0,2.215,-1.32),.052,.066),((0,2.185,-1.42),.036,.052),((0,2.12,-1.485),.018,.03),((0,2.05,-1.49),.003,.004)],'gold','ffc860',9)
        for x in(-1,1):
            b.rock((x*.098,2.285,-1.15),(.022,.027,.028),'paint','ffb428',1,0,2,0,emit=.25);b.rock((x*.110,2.285,-1.158),(.012,.017,.017),'glassdark','000000',1,0,2,0);b.box((x*.088,2.318,-1.15),(.055,.022,.12),'feather','c8b494',.008);b.rock((x*.036,2.235,-1.33),(.012,.008,.02),'leather','4a3010',1,0,2,0)
            for k in range(3): b.loft([((x*(.07+.02*k),2.33,-1.0+.03*k),.024,.02),((x*(.11+.03*k),2.47+.03*k,-.92+.05*k),.026,.014),((x*(.12+.04*k),2.58+.02*k,-.82+.06*k),.003,.003)],'feather',fe,5)
    stick(b,ix,'head',face);stick(b,ix,'jaw',lambda:b.loft([((0,2.165,-1.18),.05,.03),((0,2.145,-1.31),.036,.024),((0,2.125,-1.41),.004,.006)],'gold','e8a840',7))
    for s,q in(('l',-1),('r',1)):
        x=q*.23
        T(((q*.18,1.46,-.52),.15,.24,'chest'),((x,1.22,-.56),.13,.18,{'chest':.3,'f1'+s:.7}),((x,.92,-.54),.095,.12,'f1'+s),((x,.72,-.54),.068,.078,{'f1'+s:.5,'f2'+s:.5}),((x,.68,-.54),.052,.055,'f2'+s),((x,.34,-.55),.042,.046,'f2'+s),((x,.16,-.56),.050,.055,'f3'+s),((x,.06,-.57),.045,.05,'f3'+s),m=('feather',fe),n=9,tints=[fe,fe,fe,fe,'d8a848','d8a848','d8a848','d8a848'])
        for i in range(16): a=i*2.4;blade(b,ix,(x+np.cos(a)*.09,1.12-.02*i,-.55+np.sin(a)*.12),(np.cos(a)*.2,-1,np.sin(a)*.2+.1),(np.cos(a),.2,np.sin(a)),.24,.10,{'f1'+s:1.},hexc(fe)*(.7+.6*b.r.random()))
        for k,(dx,dz) in enumerate(((-.075,-.13),(0,-.17),(.075,-.13),(0,.12))): T(((x+dx*.3,.07,-.57+dz*.3),.034,.034,'f3'+s),((x+dx*.9,.065,-.57+dz*.95),.030,.030,'f3'+s),((x+dx*1.2,.045,-.57+dz*1.35),.024,.026,'f3'+s),((x+dx*1.35,.0,-.57+dz*1.7),.003,.003,'f3'+s),m=('gold','d8a848'),n=6,tints=['d8a848','d8a848','2a2220','2a2220'])
        T(((q*.16,1.44,.78),.16,.27,'hips'),((x,1.16,.72),.145,.235,{'hips':.35,'h1'+s:.65}),((x,.86,.72),.098,.145,'h1'+s),((x,.66,.84),.064,.082,{'h1'+s:.4,'h2'+s:.6}),((x,.40,.88),.052,.058,'h2'+s),((x,.20,.84),.062,.066,{'h2'+s:.5,'h3'+s:.5}),((x,.09,.80),.066,.08,'h3'+s),m=('fur',lion),n=9)
        T(((x,.08,.86),.06,.06,'h3'+s),((x,.075,.72),.082,.066,'h3'+s),((x,.05,.62),.062,.045,'h3'+s),((x,.04,.58),.02,.02,'h3'+s),m=('fur',lion),n=8)
        W=[np.array([q*WX[i],[1.72,1.80,1.82,1.80][i],[-.28,-.16,-.42,-.22][i]]) for i in range(4)];tip=np.array([q*3.75,1.78,.05]);bn=['w0'+s,'w1'+s,'w2'+s,'w3'+s]
        T((W[0]-[q*.12,.05,0],.12,.16,'chest'),(W[0]+[q*.2,0,0],.12,.15,bn[0]),(W[1],.085,.10,{bn[0]:.5,bn[1]:.5}),((W[1]+W[2])/2,.07,.085,bn[1]),(W[2],.06,.07,{bn[1]:.5,bn[2]:.5}),(W[3],.04,.05,{bn[2]:.5,bn[3]:.5}),(tip,.012,.015,bn[3]),m=('feather',fe),n=8)
        P=W+[tip]
        def along(t): i=min(int(t*4),3);f=t*4-i;p=P[i]*(1-f)+P[i+1]*f;w={bn[i]:1-max(f-.6,0)/.8} if i<3 else {bn[3]:1.};(f>.6 and i<3) and w.update({bn[i+1]:max(f-.6,0)/.8});(f<.4 and i>0) and w.update({bn[i-1]:max(.4-f,0)/.8});return p,w
        for row,(n,L0,L1,wd,dy,t0) in enumerate(((27,1.05,1.75,.25,-.02,.02),(30,.62,.80,.19,.035,.03),(30,.34,.42,.15,.065,.04))):
            for i in range(n):
                t=t0+(1-t0)*i/(n-1);p,w=along(t);ang=np.radians(2+max(t-.55,0)*135);d=np.array([q*np.sin(ang),-.03,np.cos(ang)]);ln=L0+(L1-L0)*np.sin(min(t*1.15,1)*np.pi/2);cc=[hexc(dk),hexc(fe),hexc('c89460')][row]*(.8+.4*b.r.random());cc=cc*(1 if i%2 else 1.18);blade(b,ix,p+[0,dy,.02-.03*row],d,(0,1,0),ln,wd,w,cc,curl=.06+.10*t)
                if row==0:blade(b,ix,p+[0,-.045,.0],d,(0,-1,0),ln*.62,wd,w,hexc(wh)*.8)
    T(((0,1.44,1.08),.065,.065,'hips'),((0,1.36,1.5),.05,.05,{'tail0':.5,'tail1':.5}),((0,1.26,1.9),.042,.042,{'tail1':.5,'tail2':.5}),((0,1.22,2.15),.03,.03,'tail2'),m=('fur',lion),n=8)
    for i in range(12): a=i*.55;blade(b,ix,(0,1.23,2.05+.01*i),(np.cos(a)*.6,np.sin(a)*.4,1),(-np.sin(a),np.cos(a),.1),.50,.15,{'tail2':1.},hexc(fe if i%2 else dk))
    def tack(): b.loft([((0,1.74,.42),.20,.05),((0,1.79,.34),.22,.07),((0,1.77,.14),.20,.06),((0,1.80,-.02),.15,.06),((0,1.87,-.10),.05,.04)],'leather','6a3a24',10);[b.box((x*.2,1.74,.2),(.05,.03,.5),'gold','ffffff',.01) for x in(-1,1)]
    stick(b,ix,'chest',tack);T(((0,1.38,.32),.285,.335,'chest'),((0,1.38,.10),.315,.375,'chest'),m=('fabric','7a2c3a'),n=14,cap=False)
    b.mark('seat',(0,1.82,.14));b.save('griffin',.9,20,JN)
def tools():
    G=lambda b,L_,**k:b.loft([((0,-L_*.35,0),.017,.021),((0,-L_*.3,0),.020,.024),((0,0,0),.017,.021),((0,L_*.3,-.012),.016,.020),((0,L_*.62,0),.018,.024)],'planks',k.get('t','a87848'),7)
    def head(b,V,layer,tint,em=0): b.poly(V+[(-x,y,z) for x,y,z in V],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],layer,tint,emit=em)
    b=B(1);G(b,.8);head(b,[(.025,.36,-.02),(.004,.30,-.21),(.004,.50,-.23),(.025,.47,-.02)],'brushed','c8ccd4');b.box((0,.415,.02),(.06,.13,.075),'brushed','707682',.012);b.cyl((0,.2,0),(0,.3,0),.026,.026,'leather','6a4228',7);b.save('axe_iron',.3,ground=False)
    b=B(2);G(b,.9,t='e8e0f0');[head(b,[(.02,.38,s*.03),(.002,.27,s*.27),(.002,.58,s*.25),(.02,.50,s*.03)],'paint','6ae8ff',1.3) for s in(-1,1)];b.box((0,.44,0),(.065,.17,.09),'gold','ffffff',.015);b.save('axe_star',.3,ground=False)
    b=B(3);G(b,.8);b.loft([((0,.40,-.36),.003,.003),((0,.46,-.20),.020,.026),((0,.485,0),.028,.036),((0,.46,.20),.020,.026),((0,.40,.36),.003,.003)],'brushed','c4c8d0',6);b.box((0,.48,0),(.07,.09,.09),'brushed','666c78',.012);b.save('pick_iron',.3,ground=False)
    b=B(4);G(b,.62,t='3a4050');b.cyl((0,.30,.10),(0,.30,-.20),.06,.075,'paint','ff9a3a',8,smooth=False);b.cyl((0,.30,-.20),(0,.30,-.24),.08,.06,'brushed','888888',8);b.loft([((0,.30,-.24),.055,.055),((0,.30,-.40),.03,.03),((0,.30,-.52),.003,.003)],'brushed','e8e8f0',5,smooth=False);b.box((0,.375,-.03),(.035,.03,.18),'paint','60f0ff',.008,emit=2.);b.save('pick_sonic',.3,ground=False)
    b=B(5);b.loft([((0,-.2,0),.02,.02),((0,.05,0),.018,.018),((0,.9,-.02),.011,.011),((0,1.9,-.10),.004,.004)],'planks','c89858',6);b.cyl((-.02,.02,-.05),(.02,.02,-.05),.045,.045,'gold','ffffff',9);b.cyl((0,-.2,0),(0,.0,0),.024,.022,'leather','5a3820',7);b.mark('tip',(0,1.9,-.10));b.save('rod_willow',.3,ground=False)
    b=B(6);b.loft([((0,-.2,0),.024,.024),((0,.3,0),.018,.018),((0,1.1,-.02),.012,.012),((0,2.2,-.14),.004,.004)],'paint','2c3444',6);[b.cyl((0,.4+.36*i,-.01-.012*i),(0,.44+.36*i,-.01-.012*i),.024-.003*i,.024-.003*i,'paint','ff5ac8',6,emit=1.8) for i in range(5)];b.cyl((-.035,.05,-.06),(.035,.05,-.06),.055,.055,'brushed','a0a8b8',10);b.mark('tip',(0,2.2,-.14));b.save('rod_neon',.3,ground=False)
def fish():
    for nm,c1,c2,k in(('fish_trout','8aa06a','e8dcb0',0),('fish_koi','f07a30','fff4e8',0),('fish_glow','2a5a8a','60f0ff',.9),('fish_vile','2c3a34','9cff50',.7)):
        b=B(7);b.loft([((0,0,-.26),.012,.015),((0,0,-.18),.035,.055),((0,0,-.04),.045,.082),((0,0,.10),.032,.056),((0,0,.20),.012,.022)],'paint',c1,8,tints=[c1,c1,c2,c1,c1],emit=k)
        P=lambda V:[b.poly(V,[(0,1,2)],'paint',c1,orient=False,emit=k),b.poly(V,[(0,2,1)],'paint',c1,orient=False,emit=k)]
        P([(0,0,.18),(0,.11,.33),(0,.01,.27)]);P([(0,0,.18),(0,.01,.27),(0,-.11,.33)]);P([(0,.07,-.08),(0,.15,.04),(0,.06,.08)]);[P([(x*.04,-.02,-.10),(x*.12,-.07,.0),(x*.035,-.03,.0)]) for x in(-1,1)];[b.rock((x*.031,.018,-.19),(.008,.01,.01),'glassdark','000000',1,0,2,0) for x in(-1,1)];b.save(nm,0)
if __name__=='__main__': run([tools,fish]) # the hero is hero.py now, horse and griffin steeds.py
