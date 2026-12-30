"""What stands between the towers of Vantage City. Each lot fills one quarter of a block (36 m square, streets on its +x and +z sides)
so a block can be four towers, or two towers and a market, or a park with a row of old houses round it."""
from city import *
ST='castle';BR='brick';WD='planks'
BT=['ffffff','d8c4b0','b8a090','e8d4bc','c8b0a4','a89888'];SL=['98a0a8','8a98a0','a89888']
def win(b,x,y,z,w,h,i,j,seed,kind=0,tr='d8d0c0',arch=False):
    """a real opening: reveal, sash, sill and lintel, and behind the glass one of the facade shader's furnished rooms"""
    U=[((i+.235)*3,(j+.295)*3.2),((i+.765)*3,(j+.295)*3.2),((i+.765)*3,(j+.825)*3.2),((i+.235)*3,(j+.825)*3.2)]
    b.poly([(x-w/2,y,z-.20),(x+w/2,y,z-.20),(x+w/2,y+h,z-.20),(x-w/2,y+h,z-.20)],[(0,1,2,3)],4,'c8c0b4',kind='f',emit=seed%40,orient=False,uv=U)
    fr=['e8e4d8','2c3034','4a3a2c','d8dcd8'][kind%4];b.box((x,y+h*.52,z-.15),(w,.06,.07),WD,fr);b.box((x,y+h/2,z-.16),(.045,h,.05),WD,fr);[b.box((x+q*(w/2-.03),y+h/2,z-.14),(.07,h,.10),WD,fr) for q in(-1,1)];b.box((x,y+h-.03,z-.14),(w,.07,.10),WD,fr)
    b.box((x,y-.07,z+.05),(w+.24,.14,.30),ST,tr,.02)
    if arch: b.loft([((x+np.cos(a)*w*.56,y+h+.02+np.sin(a)*.24,z+.03),.10,.07) for a in np.linspace(np.pi,0,6)],ST,tr,4,smooth=False,phase=.785);b.box((x,y+h+.30,z+.05),(.20,.30,.16),ST,tr,.02)
    else: b.box((x,y+h+.12,z+.03),(w+.30,.24,.12),ST,tr,.02)
def face(b,w,y,fl,seed,tint,mat=BR,fh=3.2,trim=True,skip=(),bay=None):
    """an upstairs front, local z=0, centred on x: walls pieced round real openings, floor by floor"""
    r=np.random.default_rng(seed);n=max(1,round((w-.7)/1.9));sp=(w-.5)/n;ww=min(1.05,sp-.62);wh=1.75;tr=['d8d0c0','c8b8a4','b8b4ac','e0d8c8'][seed%4];ar=seed%3==1;X=[-w/2+.25+sp*(i+.5) for i in range(n)]
    for f in range(fl):
        ops=[(x+w/2,ww,.75,wh,'r') for i,x in enumerate(X) if not(bay is not None and i==bay)];wall(b,(-w/2,-.15),(w/2,-.15),y+f*fh,y+(f+1)*fh,.30,mat,tint,ops=ops)
        for i,x in enumerate(X):
            if bay is not None and i==bay: continue
            win(b,x,y+f*fh+.75,0,ww,wh,i+seed%7,f+2,seed,seed,tr,ar and trim)
            if r.random()<.10: b.box((x+.05,y+f*fh+.98,.12),(.62,.42,.44),'brushed','c8ccd0',.03)
            elif r.random()<.13: b.box((x,y+f*fh+.72,.22),(ww+.1,.22,.26),WD,'7a5a3c',.02);[b.card((x-.35+.18*q,y+f*fh+.80,.22),(.2*np.cos(q*2.),1,.35),(1,0,0),.34,.42,'flower' if q%2 else 'fern',['e8b0a0','6a8a50','e8d080'][q%3],(0,.6,1),1.,.05) for q in range(5)]
        if trim and (seed+f)%2==0: b.box((0,y+f*fh-.02,.03),(w,.16,.12),ST,tr,.02)
    if bay is not None: # a bay window climbs the front
        x=X[bay];bw=min(sp*.86,2.0);h=fl*fh-.6;b.prism([(x-bw/2,0),(x-bw*.30,.72),(x+bw*.30,.72),(x+bw/2,0)],y+.1,y+h,mat if seed%2 else WD,tint if seed%2 else ['5a6a6a','6a4a3c','c8c0ac'][seed%3])
        for f in range(fl):
            yy=y+f*fh+.75;win(b,x,yy,.72+.21,bw*.52,wh,3+seed%5,f+2,seed+1,seed,tr);b.box((x,yy-.32,.40),(bw*.94,.12,.86),ST,tr,.02)
            for q in(-1,1):
                with b.at((x+q*bw*.40,yy,.36),(0,q*np.degrees(np.arctan2(.72,bw*.20)),0)): b.box((0,wh/2,.02),(.42,wh,.04),'glassdark','a8b8c8');b.box((0,wh*.52,.04),(.46,.05,.05),WD,'e8e4d8')
        b.loft([((x,y+h,.32),bw*.62,.62),((x,y+h+.5,.10),bw*.30,.30),((x,y+h+.7,.02),.05,.05)],'slate','98a0a8',4,smooth=False,phase=.785)
def escape(b,x,y,fl,fh=3.2):
    """iron stair down the front, a landing a floor"""
    IR='24262a'
    for f in range(1,fl):
        yy=y+f*fh+.25;b.box((x,yy,.62),(3.1,.05,1.1),'brushed',IR);[b.box((x,yy+q,1.15),(3.1,.035,.035),'brushed',IR) for q in(.5,.95)];[b.box((x+s*1.53,yy+q,.62),(.035,.035,1.1),'brushed',IR) for s in(-1,1) for q in(.5,.95)];[b.box((x-1.5+.5*i,yy+.48,1.15),(.025,.95,.025),'brushed',IR) for i in range(7)];[b.loft([((x+s*1.3,yy-.05,1.05),.02,.02),((x+s*1.3,yy-.8,.08),.02,.02)],'brushed',IR,3) for s in(-1,1)]
        if f<fl-1:
            s=1 if f%2 else -1;p0=np.array((x-s*1.1,yy+.05,.85));p1=np.array((x+s*1.1,yy+fh,.85))
            for z in(-.22,.22): b.cyl(p0+[0,0,z],p1+[0,0,z],.03,.03,'brushed',IR,4)
            for k in range(1,11): q=p0+(p1-p0)*k/11;b.box(tuple(q),(.24,.025,.44),'brushed',IR)
    b.cyl((x-1.2,y+fh+.2,1.0),(x-1.2,y-.9,1.0),.02,.02,'brushed',IR,3);b.cyl((x-.85,y+fh+.2,1.0),(x-.85,y-.9,1.0),.02,.02,'brushed',IR,3);[b.box((x-1.02,y-.8+.4*k,1.0),(.36,.02,.02),'brushed',IR) for k in range(11)]
def roofline(b,w,d,y,seed,tint,mat):
    """cornice, parapet, and whatever has been put on the roof since"""
    k=seed%5;r=np.random.default_rng(seed+5);tr=['d8d0c0','b8b0a4','c8b8a4'][seed%3];b.box((0,y+.08,0),(w-.1,.2,d-.1),'asphalt','8a8884')
    if k==0: b.box((0,y+.35,d/2+.18),(w,.5,.7),ST,tr,.06);[b.box((q,y-.05,d/2+.25),(.22,.42,.44),ST,tr,.03) for q in np.arange(-w/2+.4,w/2-.2,.95)];b.box((0,y+.85,d/2-.12),(w,.6,.3),mat,tint)
    elif k==1: # stepped gable
        for i,q in enumerate((1.,.74,.50,.26)): b.box((0,y+.35+.62*i,d/2-.15),(w*q,.64,.32),mat,tint);b.box((0,y+.70+.62*i,d/2-.15),(w*q+.12,.10,.44),ST,tr)
        b.box((0,y+1.4,d/2+.03),(.7,.9,.06),ST,tr,.02);b.box((0,y+1.4,d/2+.07),(.42,.6,.03),'glassdark','8090a0')
    elif k==2: # mansard with dormers
        P=[(-w/2,d/2+.25),(w/2,d/2+.25),(w/2,-d/2),(-w/2,-d/2)];h=2.5;V=[(x,y+.2,z) for x,z in P]+[(x*.90,y+.2+h,(z-1.3 if z>0 else z)) for x,z in P];b.poly(V,[(0,1,5,4),(1,2,6,5),(3,0,4,7),(2,3,7,6),(4,5,6,7)],'slate',SL[seed%3]);b.box((0,y+.2,d/2+.3),(w,.3,.5),ST,tr,.05);b.box((0,y+.25+h,d/2-1.15),(w*.92,.14,.22),'brushed','5a7a6c')
        for q in np.linspace(-w*.28,w*.28,max(1,int(w/2.8))): b.box((q,y+1.3,d/2-.35),(1.15,1.7,1.2),'slate','a8a8a8');win(b,q,y+.75,d/2+.46,.8,1.15,int(q+9),9,seed,1,tr);b.box((q,y+2.22,d/2-.2),(1.4,.14,1.5),ST,tr,.03)
    elif k==3: # an iron rail and a garden behind it
        b.box((0,y+.30,d/2+.08),(w,.42,.46),ST,tr,.05);[b.box((0,y+q,d/2-.05),(w,.05,.05),'brushed','2a2c30') for q in(.9,1.4)];[b.box((q,y+.95,d/2-.05),(.03,.95,.03),'brushed','2a2c30') for q in np.arange(-w/2+.1,w/2,.32)]
        for i in range(5): q=(-w/2+1+(w-2)*r.random(),d/2-.9-2.*r.random());b.box((q[0],y+.42,q[1]),(1.3,.5,.55),WD,'8a6a48',.02);[b.card((q[0]-.45+.3*j,y+.6,q[1]),(.3*np.cos(j*2.1),1,.3*np.sin(j*2.1)),(np.cos(j),0,np.sin(j)),.8,1.0+.5*r.random(),['fern','bigleaf','bloom'][(i+j)%3],['6a8a48','5a7a40','7a8a4c'][j%3],(0,1,.2),.95,.2) for j in range(4)]
    else: b.box((0,y+.5,d/2-.12),(w,.9,.32),mat,tint);b.box((0,y+1.0,d/2-.12),(w+.1,.14,.5),ST,tr,.03);b.lathe([(.35,0),(.22,.3),(.30,.62),(.05,1.1)],ST,tr,8,(-w/2+.4,y+1.05,d/2-.12));b.lathe([(.35,0),(.22,.3),(.30,.62),(.05,1.1)],ST,tr,8,(w/2-.4,y+1.05,d/2-.12))
    for s in(-1,1): b.box((s*(w/2-.12),y+.45,-.2),(.24,.7,d-.6),mat,tint) if k!=2 else None
    b.box((0,y+.45,-d/2+.12),(w,.7,.24),mat,tint)
    if k!=2:
        q=r.integers(4);X=(r.random()-.5)*(w-3);Z=-d*.18
        if q==0: # water tank on legs
            [b.cyl((X+sx*.85,y,Z+sz*.85),(X+sx*.85,y+2.0,Z+sz*.85),.07,.07,'brushed','4a4c50',5) for sx in(-1,1) for sz in(-1,1)];b.lathe([(1.2,2.0),(1.25,4.4),(1.32,4.42),(.06,5.4)],WD,'9a7c58',11,(X,y,Z));[b.lathe([(1.27,q_),(1.27,q_+.07)],'brushed','4a4c50',11,(X,y,Z),cap=False) for q_ in(2.4,3.2,4.0)]
        elif q==1: b.box((X,y+1.3,Z),(2.2,2.5,2.6),mat,tint);b.box((X,y+2.6,Z),(2.5,.14,2.9),ST,tr);b.box((X,y+1.1,Z+1.32),(.9,2.0,.06),WD,'5a4034')
        elif q==2: b.poly([(X-1.6,y+.2,Z-1.6),(X+1.6,y+.2,Z-1.6),(X+1.6,y+.2,Z+1.6),(X-1.6,y+.2,Z+1.6),(X-1.6,y+1.5,Z),(X+1.6,y+1.5,Z)],[(0,1,5,4),(3,2,5,4),(0,3,4),(1,2,5)],'glassdark','b0c8d0',emit=.05);[b.box((X-1.6+.8*i,y+.86,Z),(.06,1.4,.06),'brushed','50585c') for i in range(5)]
        else: [b.cyl((X+s*1.8,y,Z),(X+s*1.8,y+2.1,Z),.04,.04,'brushed','6a6e74',4) for s in(-1,1)];b.cyl((X-1.8,y+2.05,Z),(X+1.8,y+2.05,Z),.012,.012,'fabric','d8d8d8',3);[b.box((X-1.4+.7*i,y+1.55,Z),(.55,.9,.02),'fabric',['e8e4d8','8aa0b8','c88a80','d8d0b0'][(i+seed)%4]) for i in range(5)]
    for q in range(1+seed%2): b.box((w*(.30-.6*q),y+1.0,-d*.36),(1.1,2.0,.62),mat,tint);[b.lathe([(.12,2.0),(.14,2.5),(.10,2.55)],'rooftile','c88868',7,(w*(.30-.6*q)-.3+.3*j,y,-d*.36)) for j in range(3)]
def walkup(b,cx,cz,yaw,w,d,fl,seed,mat=BR,tint='ffffff',right=False,left=False,shop=True,esc=False,bay=None):
    """one old building: a shop or a stoop below, rooms above, a yard side"""
    fh=3.2;g=4.32 if shop else 1.0;H=g+fl*fh
    with b.at((cx,0,cz),(0,yaw,0)):
        b.box((0,(g+H)/2,-.16),(w-.62*right-.0,H-g,d-.92),mat,tint) if 0 else b.box(((-.17 if right else 0)+(.17 if left else 0),(g+H)/2,-.02),(w-(.34 if right else 0)-(.34 if left else 0),H-g,d-.64),mat,tint)
        b.colbox((0,H/2,0),(w,H,d))
        with b.at((0,0,d/2)): face(b,w,g,fl,seed,tint,mat,bay=bay);esc and escape(b,0,g,fl)
        with b.at((0,0,-d/2),(0,180,0)): face(b,w,g,fl,seed+3,tint,mat,trim=False)
        for s,on in((1,right),(-1,left)):
            if on:
                with b.at((s*w/2,0,0),(0,s*90,0)): face(b,d,g,fl,seed+7,tint,mat)
        if shop:
            c=2.85 if right else 0;b.box((-c/2,g/2,-1.3),(w-.1-c,g,d-2.7),mat,tint);right and b.box((w/2-1.5,g/2,-d/2+.12),(2.9,g,.24),mat,tint);n=max(1,round(w/6.4));[shopfront(b,-w/2+w/n*(i+.5),d/2-.42,w/n,0,seed*61+i*7+300,(None,-.40 if right and i==n-1 else None)) for i in range(n)]
            if right: e=d-3.25;m=max(1,round(e/6.));cwin(b,w/2-.42,d/2-1.70,2.5,90,mat,tint,seed);[shopfront(b,w/2-.42,d/2-2.95-e/m*(i+.5),e/m,90,seed*61+i*7+423) for i in range(m)]
        else: # raised ground floor up a stoop
            b.box((0,g/2,0),(w+.1,g,d+.1),ST,'c8bcac',.04);dx=-w*.25;[b.box((dx,g*(1-(i+.5)/5)/1-.0-g*.5*(1-(i+.0)/5),d/2+.25+.32*i),(1.5,g*(1-i/5),.34),ST,'d8ccbc',.01) for i in range(5)]
            [b.loft([((dx+s*.85,g+.9,d/2+.1),.03,.03),((dx+s*.85,.95,d/2+1.75),.03,.03)],'brushed','26282c',4) or b.cyl((dx+s*.85,0,d/2+1.75),(dx+s*.85,1.0,d/2+1.75),.04,.05,'brushed','26282c',6) for s in(-1,1)];b.box((dx,g+1.25,d/2+.03),(1.1,2.5,.10),WD,['4a2424','24384a','2c4030'][seed%3],.02);b.box((dx,g+2.62,d/2+.12),(1.6,.18,.4),ST,'e0d8c8',.03)
        with b.at((0,H,0)): pass
        roofline(b,w,d,H,seed,tint,mat)
        with b.far(): # the same house from a street away: windows by shader, one cornice
            b.box((0,(g+H)/2,0),(w,H-g,d),4,tint if mat==BR else 'c8c0b0',kind='f',emit=seed%40);b.box((0,g/2,0),(w-.4,g,d-.4),'glassdark','3a3430');b.box((0,g-.3,0),(w+.1,.7,d+.1),ST,'8a8074');b.box((0,H+.35,0),(w+.3,.8,d+.3),ST,'a89c8c');b.box((0,1.7,d/2-.18),(w*.8,2.3,.05),'paint','a07850',emit=.5)
def ground(b,mat='cobble',tint='c8c4bc',S=36.4):
    with b.collide(): b.box((0,.02,0),(S,.24,S),mat,tint);[b.box((s*S/2,.03,0),(.36,.27,S+.36),ST,'b8b4ac') or b.box((0,.03,s*S/2),(S,.27,.36),ST,'b8b4ac') for s in(-1,1)]
    with b.far(): b.box((0,.02,0),(S,.24,S),mat,tint)
def bins(b,x,z,yaw,seed):
    with b.at((x,.12,z),(0,yaw,0)): b.box((0,.62,0),(1.7,1.1,.95),'brushed',['3a5a4a','4a4e58','6a4a34'][seed%3],.05);b.box((0,1.20,.02),(1.76,.08,1.0),'leather','26282c',.02);[b.lathe([(.08,0),(.08,.06)],'leather','1c1c20',7,(q*.7,.0,.3)) for q in(-1,1)];b.colbox((0,.6,0),(1.7,1.2,.95))
def bike(b,x,z,yaw,c):
    with b.at((x,.12,z),(0,yaw,-9)):
        for q in(-.52,.52): b.loft([((q+np.cos(a)*.33,.34+np.sin(a)*.33,0),.022,.022) for a in np.linspace(0,6.283,13)],'leather','1c1c20',4)
        P=dict(bb=(-.08,.32),st=(-.22,.80),hd=(.36,.82),r=(-.52,.34),f=(.52,.34));[b.cyl((*P[p],0),(*P[q],0),.02,.02,'paint',c,4) for p,q in(('bb','st'),('bb','hd'),('st','hd'),('r','bb'),('r','st'),('hd','f'))];b.box((-.22,.87,0),(.26,.05,.13),'leather','2a2420',.02);b.cyl((.34,.92,-.24),(.34,.92,.24),.016,.016,'brushed','b0b4b8',4)
def rows(seed,tints,heights,mats,widths,esc,bays):
    """an L of old houses along both streets with a yard behind"""
    b=B(seed);ground(b);zf=17.0;d=11.;x=-18.2;k=0
    for i,w in enumerate(widths): # along +z, the last one turns the corner
        last=i==len(widths)-1;walkup(b,x+w/2,zf-d/2,0,w,d,heights[k],seed*11+i*3,mats[k],tints[k],right=last,left=i==0,shop=True,esc=i in esc,bay=bays.get(i));x+=w;k+=1
    X=x;lz=-(zf-d);L=18.2-(-(zf-d)) # along +x, behind the corner house
    n=len(heights)-k;w=(L-.0)/n
    for i in range(n): walkup(b,X-d/2,-(lz+w*(i+.5)),90,w-.02,d,heights[k],seed*17+i*5+1,mats[k],tints[k],right=i==n-1,shop=True,esc=(10+i) in esc,bay=bays.get(10+i));k+=1
    with b.detail():
        r=b.r;[bins(b,-13+i*3.4,3.6+.3*r.random(),180,i) for i in range(3)];[bike(b,-6+i*.7,4.4,90+r.normal()*6,['8a2c2c','2c5a6a','c8a040','3a3c40'][i%4]) for i in range(4)]
        for i in range(3): z=-13+i*5.2;b.cyl((-17.5,3.4,z),(5.6,4.4,z+1),.012,.012,'fabric','e0e0e0',3);[b.box((-15+j*2.2,3.05+.09*j,z+j*.1),(.9,1.0,.02),'fabric',['e8e4d8','8aa0b8','c88a80','d8d0b0','6a8a78'][(i*3+j)%5]) for j in range(8)]
        for i in range(7): X_,Z_=-16.5+(i%4)*1.3,-16.5+(i//4)*1.6;b.box((X_,.4,Z_),(1.1,.5,1.3),WD,'8a6a48',.02);[b.card((X_-.3+.3*j,.62,Z_+.3*np.cos(j*3.)),(.2*np.cos(j),1,.2*np.sin(j)),(np.cos(j*1.7),0,np.sin(j*1.7)),.6,.8,['fern','flower','bigleaf'][(i+j)%3],['6a8a48','e8c0a0','5a7a40'][j%3],(0,1,.2),.95,.15) for j in range(3)]
        b.box((-15,1.2,-9.5),(3,2.2,2.4),'corrugated','8a9890');b.box((-15,2.4,-9.4),(3.3,.10,2.8),'corrugated','a87860');b.colbox((-15,1.2,-9.5),(3,2.4,2.4))
    for s in(0,1): # yard walls on the inner sides
        with b.at((0,0,0),(0,90*s,0)): b.box((-18.0 if s==0 else 5.5,1.2,-6. if s==0 else -18.0),(.32,2.2,24.) if s==0 else (25,2.2,.32),BR,'b8a090');b.colbox((-18.0 if s==0 else 5.5,1.2,-6. if s==0 else -18.0),(.32,2.4,24.) if s==0 else (25,2.4,.32))
    b.mark('warm',(-4,3.4,1));b.mark('home',(2,3.2,-9));return b
def lot_row_a(): rows(401,['ffffff','d8c4b0','c8b8a0','b8a090','e8d4bc','ffffff'],[4,5,3,4,5,3],[BR,BR,'plaster',BR,BR,'tile'],[7.4,8.6,7.2,13.2],{1,11},{0:1,3:2,10:1}).save('lot_row_a',2.5,10,split=8.)
def lot_row_b(): rows(402,['c8b0a4','9aa8a0','ffffff','d8c4b0','b0a088'],[3,4,6,4,5],[BR,'plaster',BR,BR,'plaster'],[10.4,11.0,15.0],{0,10},{1:2,2:1,11:2}).save('lot_row_b',2.5,10,split=8.)
def lot_row_c(): rows(403,['a89888','e8dcc8','c8a898','8a98a4','ffffff','d0c0b0','c8b8a8'],[2,3,4,3,5,2,4],[BR,'plaster',BR,'plaster',BR,BR,'plaster'],[6.2,6.0,7.0,6.2,11.0],{2,10},{1:0,3:1}).save('lot_row_c',2.5,10,split=8.)
def lot_garage():
    """five decks for cars: thin slabs, a skin of rusted fins, planting that has got away from somebody"""
    b=B(410);ground(b,'asphalt','a0a0a0');fh=3.05;n=5;W=35.;x0=17.2
    with b.collide():
        for k in range(1,n+1):
            y=.14+k*fh-.12;b.box((0,y,3.),(W,.26,28.4),CC,'b8b4ac');[b.box((s*14.9,y,-14.2),(5.2,.26,6.0),CC,'b8b4ac') for s in(-1,1)]
            for z,wz in((17.1,.18),(-17.1,.18)): b.box((0,y+.55,z),(W,.85,wz),CC,'d0ccc4',.02)
            for s in(-1,1): b.box((s*17.4,y+.55,0),(.18,.85,34.2),CC,'d0ccc4',.02)
            b.box((0,y+.5,-11.3),(24.4,.75,.16),CC,'c8c4bc') # the well of the ramp
        for k in range(n): # ramp bay along the back
            y=.14+k*fh;b.poly([(-12.4,y-.28,-17),(12.4,y+fh-.28,-17),(12.4,y+fh-.28,-11.4),(-12.4,y-.28,-11.4),(-12.4,y,-17),(12.4,y+fh,-17),(12.4,y+fh,-11.4),(-12.4,y,-11.4)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(3,2,6,7)],CC,'a8a49c')
        [b.box((x,n*fh/2,z),(.55,n*fh,.55),CC,'c0bcb4',.04) for x in(-17,-8.5,0,8.5,17) for z in(-10.9,-1.5,7.8,16.6)]
        b.box((14.2,n*fh/2+1.6,14.),(5.4,n*fh+3.2,5.4),BR,'c8b0a0');b.box((14.2,n*fh+3.3,14.),(5.8,.24,5.8),ST,'d0c8b8')
    with b.at((14.2,0,16.72)): b.box((0,1.25,.02),(1.5,2.4,.08),'paint','c89030',.02);b.box((0,9.,.05),(1.6,11.,.06),'glassdark','c0e0f0',emit=.08);[b.box((0,3.6+1.6*i,.09),(1.7,.07,.06),'brushed','40444c') for i in range(7)]
    for i in range(46): # fins
        t=-17+i*.755
        if t<11: b.box((t,8.7+.5*np.sin(i*.5),17.55),(.09,11.+1.2*np.sin(i*.5),.55),'corrugated' if i%7==0 else 'brushed',['9a5a34','a8683c','8a4c2c','b87c4c'][i%4])
        b.box((17.85,8.7+.5*np.sin(i*.4+1),-t),(.55,11.+1.2*np.sin(i*.4+1),.09),'brushed',['9a5a34','a8683c','8a4c2c','b87c4c'][i%4]) if -t<11 else None
    for k in range(1,n+1):
        for i in range(7): x=-15+i*3.9+b.r.normal()*.5;b.r.random()<.7 and b.card((x,k*fh+1.0,17.25),(0,-1,.18),(1,0,0),1.6,1.6+1.6*b.r.random(),'vine',hexc('6a8048')*(.7+.5*b.r.random()),(0,.3,1),.9,.3,0,2)
        [b.box((-12+i*6,k*fh-.32,z),(1.5,.06,.12),'paint','e8f0ff',emit=2.) for i in range(5) for z in(-3,9)] if k<n+1 else None;b.mark('cool',(0,k*fh-.8,3)) if k in(1,3) else None
        [b.box((-15.5+i*2.6,k*fh+.155,z),(.10,.012,4.6),'paint','e0dcd0') for i in range(11) for z in(-7.4,14.2) if not(z>0 and i>9)]
    [b.box((-15.5+i*2.6,.15,z),(.10,.012,4.6),'paint','e0dcd0') for i in range(11) for z in(-7.4,14.2)]
    sign(b,(-9.,3.35,17.9),0,4,.62,'ffb030',5);sign(b,(18.6,9.,14.),0,5,1.1,'30d8ff',77,True,two=True);[b.lathe([(.05,0),(.05,5.2)],'brushed','50545c',6,(x,n*fh+.14,z)) or b.box((x,n*fh+5.3,z),(1.4,.10,.4),'paint','fff0d8',emit=3.) or b.mark('street',(x,n*fh+5,z)) for x,z in((-9,3),(9,3))]
    with b.far(): [b.box((0,.14+k*fh+.28,0),(W,1.05,34.4),CC,'c0bcb4') or b.box((0,.14+k*fh-1.5,0),(W-2,2.2,32),'glassdark','20242a') for k in range(1,n+1)];b.box((14.2,n*fh/2+1.6,14.),(5.4,n*fh+3.2,5.4),BR,'c8b0a0');b.box((-3,8.7,17.55),(28,11.,.3),'corrugated','a0603c');b.box((17.85,8.7,-3),(.3,11.,28),'corrugated','a0603c')
    b.save('lot_garage',3.,10,split=9.)
def lot_market():
    """the covered market: iron ribs, a glass vault, brick ends with a great arched door"""
    b=B(411);ground(b,'cobble','d8d0c4');L=33.;R=12.;hb=5.2
    with b.collide():
        for s in(-1,1):
            z=s*(L/2-.4) # end walls, on z
            with b.at((0,0,z),(0,0 if s>0 else 180,0)):
                wall(b,(-R-.4,0),(R+.4,0),.1,hb+.4,.7,BR,'e8d4c0',ops=[(R+.4,6.4,0,hb+.2,'r'),(R+.4-8.2,2.6,1.,3.2,'a'),(R+.4+8.2,2.6,1.,3.2,'a')]);n=16
                for i in range(n): # the lunette: a brick ring, glass within
                    a0,a1=np.pi*i/n,np.pi*(i+1)/n;q=lambda a,r_:(np.cos(a)*r_,hb+.4+np.sin(a)*r_*.72);b.extr([q(a0,R+.4),q(a1,R+.4),q(a1,R-2.),q(a0,R-2.)],.7,BR,'e8d4c0');b.extr([q(a0,R+.7),q(a1,R+.7),q(a1,R+.35),q(a0,R+.35)],.95,ST,'d8d0c0');b.poly([(0,hb+.4,0),(*q(a0,R-2.),0),(*q(a1,R-2.),0)],[(0,1,2),(2,1,0)],'glassdark','c0d8d8',emit=.10,orient=False);b.cyl((0,hb+.4,.05),(*q(a0,R-2.),.05),.05,.05,'brushed','2c3c38',4)
                b.box((0,hb+.35,.1),(2*R+1.2,.5,1.),ST,'d8d0c0',.05);[glyph(b,(-4.2+1.2*i,hb+1.5,.42),0,.8,'e8c070',900+i,.5) for i in range(8)];[b.box((q_*3.4,2.7,.2),(.6,5.2,1.),ST,'d8d0c0',.05) for q_ in(-1,1)];b.lathe([(0,0),(1.05,.001)],'plaster','f4ecd8',16,(0,0,0)) if 0 else None
                P=[(np.cos(a)*1.1,hb+5.2+np.sin(a)*1.1) for a in np.arange(16)*np.pi/8];b.poly([(x,y,.44) for x,y in P],[tuple(range(16))],'paint','f8f0dc',emit=.7,orient=False);b.loft([((x,y,.44),.10,.10) for x,y in P+P[:2]],'gold','a08050',5);b.box((.0,hb+5.55,.47),(.09,.75,.03),'paint','1c1814');b.box((.24,hb+5.2,.47),(.55,.08,.03),'paint','1c1814')
        for s in(-1,1):
            for i in range(9): z=-L/2+2+i*(L-4)/8;b.lathe([(.30,0),(.20,.4),(.14,.6),(.13,3.9),(.24,4.3),(.30,4.5)],'brushed','2c4a44',9,(s*R,.12,z))
            b.box((s*R,hb+.1,0),(.36,.6,L-1),'brushed','2c4a44',.04);[b.loft([((s*R,4.4,z_),.06,.06),((s*R,5.0,z_+q*.8),.06,.06)],'brushed','2c4a44',4) for z_ in np.linspace(-L/2+2,L/2-2,9) for q in(-1,1)]
    b.solid=False;n=12
    for i in range(n): # the vault: glass between ribs, solid lead at the springing
        a0,a1=np.pi*i/n,np.pi*(i+1)/n;q=lambda a,r_=R:(np.cos(a)*r_,hb+.4+np.sin(a)*r_*.72);m='slate' if i in(0,1,n-2,n-1) else 'glassdark';p,q_=q(a0),q(a1);V=[(p[0],p[1],-L/2+.8),(q_[0],q_[1],-L/2+.8),(q_[0],q_[1],L/2-.8),(p[0],p[1],L/2-.8)];b.poly(V,[(0,1,2,3),(3,2,1,0)],m,'98a0a0' if m=='slate' else 'c0dce0',orient=False,emit=0 if m=='slate' else .06);b.cyl((*p,-L/2+.8),(*p,L/2-.8),.06,.06,'brushed','2c4a44',4)
        for z in np.linspace(-L/2+2,L/2-2,9): b.loft([((*p,z),.12,.09),((*q_,z),.12,.09)],'brushed','2c4a44',4,smooth=False)
    for z in np.linspace(-L/2+2,L/2-2,9)[::2]: b.cyl((-R,hb+.5,z),(R,hb+.5,z),.03,.03,'brushed','2c4a44',4);[b.lathe([(.05,.5),(.06,.3),(.42,0),(.40,-.02)],'brushed','2c4a44',10,(x,hb-1.0,z)) or b.rock((x,hb-1.0,z),(.13,.13,.13),'paint','ffe4b0',1,0,3,0,emit=2.6) or b.cyl((x,hb-.5,z),(x,hb+.5,z),.015,.015,'brushed','2c4a44',3) for x in(-6,0,6)];b.mark('shop',(0,hb-1.4,z))
    b.solid=True;b.box((0,hb+.4+R*.72+.7,0),(2.6,1.3,L-6),'slate','98a0a0');b.box((0,hb+.4+R*.72+1.45,0),(3.2,.2,L-5.4),'brushed','5a8070',.05);b.solid=False
    with b.detail(): # fixed counters down the middle, and what is on them
        r=b.r
        for i in range(7):
            z=-12.6+i*4.2;b.box((0,.62,z),(2.6,1.0,3.2),['tile','planks','marble'][i%3],['7aa090','a8805a','e0dcd4'][i%3],.02);b.box((0,1.14,z),(2.9,.08,3.5),'marble' if i%3!=1 else WD,'ffffff' if i%3!=1 else 'b89068',.01);b.colbox((0,.6,z),(2.8,1.2,3.4))
            for j in range(26):
                x_,z_=(r.random()-.5)*2.4,z+(r.random()-.5)*3.0;kd=i%7
                if kd in(0,4): b.loft([((x_-.2,1.22,z_),.03,.05),((x_-.05,1.23,z_),.05,.09),((x_+.12,1.22,z_),.02,.03),((x_+.2,1.22,z_),.02,.07)],'paint',['a8b8c8','c88a80','d8d8d0'][j%3],6)
                elif kd in(1,5): b.rock((x_,1.24+.08*(j%2),z_),(.10,.09,.10),'paint',['c83a2c','e8a030','78a040','e8d060'][(j//7)%4],1,.05,2,2,smooth=True)
                elif kd==2: b.rock((x_,1.23,z_),(.20,.10,.10),'leather',['c88a48','e0b070'][j%2],1,.1,2,2,smooth=True)
                elif kd==3: b.lathe([(.05,0),(.10,.05),(.09,.22),(.05,.28),(.06,.31)],'paint',['3a5a7a','a84a38','d8c8a0','4a7a5a'][j%4],8,(x_,1.18,z_))
                else: b.card((x_,1.15,z_),(.2*np.cos(j),1,.2*np.sin(j)),(np.cos(j*2),0,np.sin(j*2)),.45,.55,'flower',['f0a0b0','fff0d8','e8b048','b088d8'][j%4],(0,1,0),1.,.03)
    with b.far():
        for s in(-1,1): b.box((0,hb/2,s*(L/2-.4)),(2*R+.8,hb,.7),BR,'e8d4c0');b.poly([(np.cos(a)*(R+.4),hb+np.sin(a)*(R+.4)*.72,s*(L/2-.4)) for a in np.linspace(0,np.pi,9)],[tuple(range(9)),tuple(range(9))[::-1]],BR,'c8b4a4',orient=False)
        for i in range(8): a0,a1=np.pi*i/8,np.pi*(i+1)/8;p,q_=[(np.cos(a)*R,hb+.4+np.sin(a)*R*.72) for a in(a0,a1)];V=[(p[0],p[1],-L/2+.8),(q_[0],q_[1],-L/2+.8),(q_[0],q_[1],L/2-.8),(p[0],p[1],L/2-.8)];b.poly(V,[(0,1,2,3),(3,2,1,0)],'slate' if i in(0,7) else 'glassdark','a0b8b8',orient=False)
    b.save('lot_market',3.,12,split=7.)
def lot_theatre():
    """an old picture palace"""
    b=B(412);ground(b,'pavers','c0b8b4');W=30.;D=31.;z1=15.6;H=13.
    with b.collide():
        b.box((0,H/2+.1,z1-D/2-2.2),(W,H,D-4.4),BR,'d0b8a4');b.box((0,H+2.1,z1-D/2-5),(W-6,4.2,D-13),BR,'c0a898');b.box((0,H+4.3,z1-D/2-5),(W-5.4,.4,D-12.4),'slate','98a0a8')
        for s in(-1,1): b.box((s*(W/2-3.6),H/2+.1,z1-2.2),(7.2,H,4.4),'plaster','d8c8a8');b.box((s*(W/2-3.6),H+.4,z1-2.2),(7.8,.8,5.),ST,'e0d4bc',.08)
        b.box((0,(5.4+17.)/2,z1-2.4),(W-14.2,17.-5.4,4.),'plaster','e0d0ac');b.box((0,2.7,z1-5.),(W-14,5.4,.4),'marble','c8b8a8')
    for i,(w,y) in enumerate(((13.,17.6),(9.4,18.9),(5.8,20.2))): b.box((0,y,z1-2.4),(w,1.4,3.6-.4*i),'plaster','e0d0ac',.05);b.box((0,y+.74,z1-2.4),(w+.5,.22,4.-.4*i),ST,'e8dcc4',.04)
    for i in range(9): x=-6.4+1.6*i;b.box((x,11.4+1.2*(1-abs(i-4)/4),z1-.25),(.5,9.+2.4*(1-abs(i-4)/4),.6),'plaster','f0e4c4',.05);i<8 and b.box((x+.8,10.6,z1-.36),(.8,7.4,.08),'paint','3a5a6a',emit=.12)
    b.loft([((np.cos(a)*2.2,18.6+np.sin(a)*2.2,z1-.2),.22,.18) for a in np.linspace(-.9,4.0,20)],'gold','d8a860',5,emit=.5);b.rock((0,18.6,z1-.2),(.7,.7,.3),'paint','ffd890',2,0,4,0,emit=1.8)
    # marquee: three faces of letters under a hundred bulbs
    y=4.9;b.box((0,y,z1+1.6),(15.6,1.7,4.),'paint','7a2428',.05);b.box((0,y,z1+3.63),(14.6,1.2,.06),'paint','fff0cc',emit=1.0);[glyph(b,(-6.2+1.03*i,y+.25*(1 if i%13 else 1),z1+3.68),0,.42,'2a1c18',i+60,.05) for i in range(13)]
    for s in(-1,1): b.box((s*7.83,y,z1+1.6),(.06,1.2,3.4),'paint','fff0cc',emit=1.0);[glyph(b,(s*7.9,y+.2,z1+1.6-s*(-1.2+1.2*i)),s*90,.40,'2a1c18',i+90,.05) for i in range(3)]
    for e in(-1,1): [b.rock((x,y+e*.74,z1+3.68),(.075,.075,.075),'paint','ffd890',1,0,2,0,emit=2.6) for x in np.linspace(-7.5,7.5,26)]
    [b.rock((-6.6+1.65*i,y-.88,z1+.2+1.1*j),(.09,.06,.09),'paint','ffe0a0',1,0,2,0,emit=2.6) for i in range(9) for j in range(3)];b.mark('shop',(0,y-1.4,z1+1.5));b.mark('warm',(0,3.,z1-3.4))
    # lobby: doors, a ticket box, a carpet
    for i in range(5): x=-5.6+2.8*i;b.box((x,1.45,z1-4.72),(1.9,2.7,.08),'glassdark','e0c090',emit=.35);[b.box((x+q*.5,1.45,z1-4.66),(.8,2.6,.05),'gold','a87c48',.01) or b.box((x+q*.5,1.55,z1-4.62),(.56,1.9,.03),'glassdark','ffd8a0',emit=.5) for q in(-1,1)]
    b.lathe([(1.1,.12),(1.1,1.2),(1.2,1.3)],'marble','8a3a34',12,(0,0,z1-1.6));b.lathe([(1.05,1.3),(1.05,2.7)],'glassdark','ffe0b0',12,(0,0,z1-1.6),emit=.4);b.lathe([(1.25,2.7),(1.3,2.9),(.3,3.4)],'gold','c89858',12,(0,0,z1-1.6));b.colbox((0,1.5,z1-1.6),(2.2,3,2.2));b.box((0,.15,z1-1.),(4.6,.03,8.),'fabric','6a1c22')
    for s in(-1,1): # poster cases
        for i in range(2): x=s*(8.6+3.4*i);b.box((x,2.1,z1+.04),(2.1,3.,.14),'gold','a87c48',.03);b.box((x,2.1,z1+.13),(1.8,2.7,.02),'paint',['c84a34','2c5a7a','d8a040','4a3a6a'][i+(s>0)*2],emit=.35);b.rock((x-.2,2.5,z1+.15),(.5,.5,.01),'paint',['f0d890','e8e0d0','8a2430','ffb870'][i+(s>0)*2],2,0,4,0,emit=.5);[b.box((x,1.3-.22*q,z1+.15),(1.2-.3*q,.1,.01),'paint','f4ecd8',emit=.4) for q in range(2)]
    # the blade
    b.box((W/2-3.6,13.,z1+1.35),(.9,13.6,2.5),'paint','7a2428',.06);[glyph(b,(W/2-3.6+s*.48,17.6-2.2*i,z1+1.35),s*90,1.15,'ffd890',i*5+31,2.) for i in range(5) for s in(-1,1)];[b.rock((W/2-3.6,6.6+.62*i,z1+2.66),(.10,.10,.10),'paint','ffc060',1,0,2,0,emit=2.4) for i in range(21)];b.lathe([(.9,19.8),(1.2,20.4),(.3,21.),(.05,22.4)],'gold','d8a860',8,(W/2-3.6,0,z1+1.35))
    # side wall on the other street: buttresses, a ghost of an old advertisement, a fire stair
    with b.at((W/2,0,0),(0,90,0)): [b.box((-11.6+i*4.6,H/2,.25),(.9,H,.6),BR,'c8b0a0') for i in range(5)];[b.box((-9.3+i*4.6,7.6,.05),(2.6,6.4,.04),'plaster',['c8b088','8a4a3a','c8b088'][i%3]) for i in range(3)];[glyph(b,(-9.3+4.6*i,8.2,.08),0,2.3,['5a3428','e8d8b0','5a3428'][i],i+7,.02) for i in range(3)];escape(b,9.6,1.4,3);b.box((9.6,1.3,.1),(1.2,2.4,.1),WD,'5a3a30')
    with b.far(): b.box((0,H/2+.1,z1-D/2),(W,H,D),BR,'d0b8a4');b.box((0,H+2.1,z1-D/2-5),(W-6,4.2,D-13),BR,'c0a898');b.box((0,11.5,z1-2.2),(13,17.5,4.4),'plaster','e0d0ac');b.box((0,y,z1+1.6),(15.6,1.7,4.),'paint','fff0cc',emit=.6);b.box((W/2-3.6,13.,z1+1.35),(.9,13.6,2.5),'paint','e07050',emit=.8)
    b.save('lot_theatre',3.,10,split=8.)
def lot_shrine():
    """a walled garden to the broken ring, older than the streets"""
    from castle import ringmark,torch
    b=B(413);ground(b,'gravel','f0ece0');S=17.6;r=b.r
    with b.collide():
        for p0,p1,ops in(((-S,S),(-3.4,S),()),((3.4,S),(S,S),()),((S,S),(S,-S),()),((S,-S),(-S,-S),()),((-S,-S),(-S,S),())):
            wall(b,p0,p1,.1,2.1,.6,'rubble','e8e0d0');p0,p1=np.array(p0,float),np.array(p1,float);L=np.hypot(*(p1-p0));m=(p0+p1)/2
            with b.at((m[0],2.3,m[1]),(0,np.degrees(np.arctan2(-(p1-p0)[1],(p1-p0)[0])),0)): b.poly([(sx*(L/2+.3),y,z) for sx in(-1,1) for y,z in((0,-.62),(0,.62),(.42,0))],[(0,1,4,3),(1,2,5,4),(2,0,3,5),(0,2,1),(3,4,5)],'shingle','c8c0b4')
        # the gate: two posts, two beams, the ring hung between
        for s in(-1,1): b.lathe([(.42,0),(.34,.5),(.30,5.6)],WD,'8a3a2c',10,(s*2.7,.1,S));b.lathe([(.55,0),(.5,.5)],ST,'b8b0a0',10,(s*2.7,.1,S))
        b.box((0,4.7,S),(7.0,.36,.34),WD,'8a3a2c',.03);b.loft([((x,5.75+.045*abs(x)**1.6*.5,S),.26,.34) for x in np.linspace(-4.4,4.4,9)],WD,'8a3a2c',4,smooth=False,phase=.785);b.loft([((x,6.08+.045*abs(x)**1.6*.5,S),.16,.52) for x in np.linspace(-4.7,4.7,9)],'shingle','a8a098',4,smooth=False,phase=.785)
        # hall on a stone plinth, roof with lifted eaves
        z=-7.5;b.box((0,.55,z),(15,.9,11),'rubble','e0d8c8',.05);b.box((0,1.04,z),(15.4,.14,11.4),'flagstone','ffffff',.03);[b.box((0,.14+.18*i,z+5.7+1.3-.36*i),(5.2,.2,.42),'flagstone','ffffff',.02) for i in range(5)]
        for x in(-6.4,-2.2,2.2,6.4):
            for zz in(-4.4,4.4): b.lathe([(.30,0),(.24,.2),(.22,3.7)],WD,'8a3a2c',9,(x,1.1,z+zz))
        b.box((0,2.9,z-1.4),(12.6,3.6,5.6),'plaster','e8dcc4');[b.box((x,2.9,z+1.42),(.2,3.6,.16),WD,'5a3424') for x in np.linspace(-6.2,6.2,7)]
    for x in(-4.1,4.1): [b.box((x+(i-1.5)*.44,2.7,z+1.45),(.05,2.6,.05),WD,'5a3424') for i in range(4)];[b.box((x,1.6+.44*i,z+1.45),(1.9,.05,.05),WD,'5a3424') for i in range(6)];b.box((x,2.7,z+1.41),(1.9,2.6,.03),'paint','ffd8a0',emit=.7)
    b.box((0,2.5,z+1.44),(2.4,2.9,.06),'glassdark','20141c');ringmark(b,(0,3.0,z+1.6),.95,.09,'e8c070',emit=.8);b.mark('warm',(0,2.6,z+3))
    W2,D2=9.4,7.4;up=lambda x,q:.9*(abs(x)/W2)**3*q;nx=8
    for s in(-1,1): # two slopes, swept and lifted at the corners
        G=[[(x*(1-.42*u**1.0*0),4.85+up(x,(1-u)**2)+3.3*u**1.45,z+s*D2*(1-u)) for x in np.linspace(-W2*(1-.12*u),W2*(1-.12*u),nx+1)] for u in np.linspace(0,1,6)]
        V=[p for g in G for p in g];F=[(i*(nx+1)+j,i*(nx+1)+j+1,(i+1)*(nx+1)+j+1,(i+1)*(nx+1)+j) for i in range(5) for j in range(nx)];F=[f if s>0 else f[::-1] for f in F];b.poly(V,F,'shingle','b0a89c',orient=False);b.poly([(x,y-.22,q) for x,y,q in V],[f[::-1] for f in F],WD,'6a4a34',orient=False)
        [b.loft([(tuple(np.array(G[i][j])+[0,.05,0]),.13,.13) for i in range(6)],'shingle','8a8278',5) for j in(0,nx)];b.loft([(tuple(np.array(p)+[0,-.08,0]),.16,.12) for p in G[0]],WD,'8a3a2c',4)
    for s in(-1,1): b.poly([(s*8.0,5.2,z-6.2),(s*8.0,5.2,z+6.2),(s*8.0,8.0,z)],[(0,1,2),(2,1,0)],'plaster','d8c8a8',orient=False)
    b.box((0,8.28,z),(16.8,.36,.5),'shingle','8a8278',.08);[b.loft([((s*8.2,8.3,z),.22,.26),((s*8.7,8.9,z),.16,.18),((s*8.6,9.5,z),.03,.04)],'gold','a88850',6) for s in(-1,1)]
    # path, pond, bridge, lanterns, one bell
    for i in range(9): b.rock((.5*np.sin(i*1.3),.14,15.6-i*1.75),(.62+.12*r.random(),.12,.55),'flagstone','ffffff',1,.15,3,3)
    P=[(-10.6+np.cos(a)*(4.3+.7*np.sin(a*3)),7.2+np.sin(a)*(5.2+.6*np.cos(a*2))) for a in np.arange(20)*np.pi/10];b.poly([(x,.165,z_) for x,z_ in P],[tuple(range(20))[::-1]],'glassdark','3a6a70',orient=False);[b.rock((x*1.0,.12,z_),(.5+.3*r.random(),.28+.2*r.random(),.45+.2*r.random()),'mossrock','d8d4c8',1,.3,3,4) for x,z_ in P]
    with b.collide(): b.loft([((x,.25+.95*np.cos((x+10.6)/6.*np.pi/2*1.0),7.2),.09,.85) for x in np.linspace(-16.2,-5.0,9)],WD,'8a3a2c',4,smooth=False,phase=.785)
    [b.loft([((x,1.05+.95*np.cos((x+10.6)/6.*np.pi/2),7.2+s*.9),.05,.05) for x in np.linspace(-15.6,-5.6,8)],WD,'8a3a2c',5) for s in(-1,1)];[b.cyl((x,.2+.95*np.cos((x+10.6)/6.*np.pi/2),7.2+s*.9),(x,1.1+.95*np.cos((x+10.6)/6.*np.pi/2),7.2+s*.9),.04,.04,WD,'8a3a2c',5) for x in(-14.6,-12.,-9.2,-6.6) for s in(-1,1)]
    [b.card((p[0]+.6*np.cos(i),.2,p[1]+.6*np.sin(i)),(.2,1,.1),(np.cos(i),0,np.sin(i)),1.,1.1+.5*r.random(),'fern' if i%3 else 'bigleaf','6a8048',(0,1,0),.9,.3,.4,2) for i,p in enumerate(P[::1])]
    for x,z_ in((-3.6,13),(3.6,13),(-3.6,4.4),(3.6,4.4),(9.5,-1.5),(-9.8,.2)):
        with b.at((x,.12,z_)): b.lathe([(.42,0),(.36,.22),(.15,.3),(.13,1.05),(.34,1.2),(.36,1.32)],ST,'b8b4a8',6,smooth=False);b.box((0,1.55,0),(.42,.42,.42),'paint','ffc870',.03,emit=1.6);[b.box((sx*.22,1.55,sz*.22),(.08,.46,.08),ST,'b8b4a8') for sx in(-1,1) for sz in(-1,1)];b.lathe([(.62,1.78),(.56,1.86),(.18,2.1),(.06,2.2),(.09,2.35),(.01,2.45)],ST,'b8b4a8',6,smooth=False);b.colbox((0,1,0),(.6,2,.6))
    b.mark('lantern',(-3.6,1.8,13));b.mark('lantern',(3.6,1.8,4.4));b.mark('lantern',(9.5,1.8,-1.5))
    with b.at((11.6,.12,8.)): [b.box((sx*1.5,1.9,sz*1.1),(.24,3.8,.24),WD,'8a3a2c',.02) for sx in(-1,1) for sz in(-1,1)];b.box((0,3.7,0),(3.6,.24,.24),WD,'8a3a2c');b.poly([(sx*2.4,3.9,sz*2.) for sx in(-1,1) for sz in(-1,1)]+[(sx*1.2,5.2,0) for sx in(-1,1)],[(0,1,3,2),(0,4,5,2),(1,3,5,4),(0,1,4),(2,5,3)],'shingle','b0a89c');b.lathe([(.62,1.5),(.58,1.7),(.50,2.6),(.36,3.0),(.10,3.15)],'gold','6a7a5c',12);b.colbox((0,2,0),(3.,4,2.2))
    with b.far(): b.box((0,2.9,z),(13,3.8,9),'plaster','c8b49c');b.poly([(sx*W2,4.85,z+sz*D2) for sx in(-1,1) for sz in(-1,1)]+[(sx*8.2,8.3,z) for sx in(-1,1)],[(0,1,3,2),(0,4,5,2),(1,3,5,4),(0,1,4),(2,5,3)],'shingle','a8a094');[b.box((s*S,1.2,0),(.7,2.2,2*S),'rubble','e0d8c8') for s in(-1,1)];[b.box((0,1.2,s*S),(2*S,2.2,.7),'rubble','e0d8c8') for s in(-1,)]
    b.save('lot_shrine',2.5,14,split=6.)
def lot_court():
    """a caged court under four floodlights, a painted wall behind"""
    b=B(414);ground(b,'asphalt','b0b0b0');r=b.r;S=16.8;IR='3a4a54'
    b.box((0,.15,0),(29,.02,17.5),'paint','3a6a78');b.box((0,.155,0),(26.6,.02,15.),'paint','b05a3a');W_='f0ece0'
    [b.box((0,.17,s*7.4),(26.4,.01,.09),'paint',W_) or b.box((s*13.2,.17,0),(.09,.01,14.9),'paint',W_) or b.box((s*10.6,.17,1.9),(5.2,.01,.08),'paint',W_) or b.box((s*10.6,.17,-1.9),(5.2,.01,.08),'paint',W_) or b.box((s*8.,.17,0),(.08,.01,3.8),'paint',W_) for s in(-1,1)];b.box((0,.17,0),(.09,.01,14.9),'paint',W_);[b.loft([((x+np.cos(a)*q,.17,np.sin(a)*q),.045,.01) for a in np.linspace(a0,a1,13)],'paint',W_,4) for x,q,a0,a1 in((0,1.8,0,6.283),(12.8,6.6,1.65,4.63),(-12.8,6.6,-1.49,1.49))]
    for s in(-1,1):
        with b.at((s*14.2,.12,0),(0,-90*s,0)): b.cyl((0,0,0),(0,3.3,0),.12,.10,'brushed',IR,8);b.loft([((0,3.2,0),.08,.08),((0,3.6,.6),.07,.07),((0,3.6,1.1),.06,.06)],'brushed',IR,6);b.box((0,3.55,1.15),(1.8,1.1,.06),'paint','f4f0e8',.01);b.box((0,3.35,1.19),(.62,.46,.02),'paint','c84a34');b.loft([((np.cos(a)*.24,3.08,1.5+np.sin(a)*.24),.018,.018) for a in np.linspace(0,6.283,13)],'paint','ff6a30',4);[b.cyl((np.cos(a)*.24,3.07,1.5+np.sin(a)*.24),(np.cos(a+.4)*.15,2.65,1.5+np.sin(a+.4)*.15),.008,.008,'fabric','f0f0f0',3) for a in np.arange(9)*.698];b.colbox((0,1.7,0),(.3,3.4,.3))
    for (x0,z0),(x1,z1),gate in(((-S,S),(S,S),1),((S,S),(S,-S),0),((-S,-S),(-S,S),0)): # the cage
        L=2*S;d=np.array((x1-x0,z1-z0))/L;yaw=np.degrees(np.arctan2(-d[1],d[0]))
        with b.at((x0,.12,z0),(0,yaw,0)):
            for i in range(13): x=L*i/12;b.cyl((x,0,0),(x,4.2,0),.05,.05,'brushed',IR,5)
            for y in(.15,1.5,2.9,4.15): (b.box((L/2,y,0),(L,.045,.045),'brushed',IR) if not gate or y>2.5 else [b.box((L*(.23 if q<0 else .77),y,0),(L*.46,.045,.045),'brushed',IR) for q in(-1,1)])
            for i in range(int(L/.42)): x=.42*i+.2;(gate and abs(x-L/2)<1.35) or b.box((x,2.1 if 1 else 0,0),(.018,4.1,.018),'brushed','6a7a84')
            [b.colbox((L*q,2,0),(L*w,4,.1)) for q,w in(((.23,.46),(.77,.46)) if gate else ((.5,1.),))]
    with b.collide(): b.box((0,3.2,-S-.3),(34.8,6.2,.6),BR,'c8b8a8');b.box((0,6.4,-S-.3),(35.2,.24,.9),ST,'c8c0b0')
    # the mural: hills, a broken ring, a griffin's wing
    b.box((0,3.2,-S+.02),(33,5.4,.02),'plaster','2c4a6a');[b.poly([(x0,.6,-S+.05+.01*i),(x1,.6,-S+.05+.01*i),((x0+x1)/2+q,.6+h,-S+.05+.01*i)],[(0,1,2)],'plaster',c,orient=False) for i,(x0,x1,q,h,c) in enumerate(((-16,-2,1,3.8,'3c6a78'),(-7,9,-1,4.4,'4a8078'),(3,16.4,2,3.4,'6a9a70'),(-16.4,-7,-2,2.2,'8ab07a'),(6,16.4,3,2.0,'c8b860')))]
    b.loft([((-7+np.cos(a)*1.9,3.9+np.sin(a)*1.9,-S+.13),.22,.02) for a in np.linspace(-.6,4.1,18)],'paint','f0c060',4);[b.loft([((5+.5*i,2.6+.30*i,-S+.14+.004*i),.16,.02),((3.4+.75*i,4.2+.26*i,-S+.14+.004*i),.24,.02),((1.4+1.1*i,5.3-.10*i*.6,-S+.14+.004*i),.03,.02)],'paint',['f4ecd8','e8b0a0','d86a4a'][i%3],4) for i in range(8)]
    for i in range(4): # planks to sit on, up the side
        with b.at((-10+i*6.6,.12,-14.6)): [b.box((0,.42+.4*q,-.55*q),(5.6,.07,.42),WD,'a88860',.01) for q in range(3)];[b.box((e*2.4,.42,-.55),(.08,.9,1.5),'brushed',IR) for e in(-1,1)];b.colbox((0,.6,-.5),(5.6,1.2,1.5))
    for sx in(-1,1):
        for sz in(-1,1): x,z=sx*16.2,sz*13.;b.lathe([(.16,0),(.10,.5),(.07,9.6)],'brushed',IR,8,(x,.12,z));b.box((x-sx*.3,9.8,z),(.7,.5,1.6),'brushed','2c3438',.04);[b.box((x-sx*.68,9.7+.0,z+q*.5),(.06,.34,.42),'paint','fff4d8',emit=3.4) for q in(-1,0,1)];b.mark('street',(x-sx*3,8.6,z-sz*2))
    b.rock((3.2,.27,2.),(.13,.13,.13),'leather','d86a30',2,.02,4,0,smooth=True)
    with b.far(): b.box((0,.15,0),(29,.04,17.5),'paint','a06048');b.box((0,3.2,-S-.3),(34.8,6.2,.6),BR,'7a8a90');[b.box((s*16.2,5,z),(.2,9.8,.2),'brushed',IR) for s in(-1,1) for z in(-13,13)]
    b.save('lot_court',2.,10,split=7.)
def lot_site():
    """a tower half risen: frame, hoist, scaffold, a crane over everything"""
    b=B(415);ground(b,'dirt','d8ccb8');r=b.r;fl=7;fh=3.6;S=12.;cx,cz=-2.,-2.;OR='d87828'
    with b.collide():
        for k in range(1,fl+1): b.box((cx,k*fh,cz),(2*S+1.4,.34,2*S+1.4) if k<fl else (2*S-6,.34,2*S+1.4),CC,'b8b4ac')
        for x in(-S,0,S):
            for z in(-S,0,S): h=fl*fh+(1.4 if x<S else -fh+.6);b.box((cx+x,h/2,cz+z),(.7,h,.7),CC,'c0bcb4',.03);[b.cyl((cx+x+q*.24,h,cz+z+e*.24),(cx+x+q*.24,h+1.5,cz+z+e*.24),.02,.02,'brushed','7a4a30',3) for q in(-1,1) for e in(-1,1)]
        b.box((cx,fl*fh/2+2,cz-3.5),(6,fl*fh+4,5),CC,'b0aca4')
    for k in range(1,fl): [b.box((cx,k*fh+.17+q,cz+s*(S+.7)),(2*S+1.4,.05,.03),'fabric','ff8a30') or b.box((cx+s*(S+.7),k*fh+.17+q,cz),(.03,.05,2*S+1.4),'fabric','ff8a30') for q in(.5,1.0) for s in(-1,1) if not(s>0 and q==0)]
    for k in range(0,3): # glass going on from the bottom
        for i in range(10):
            if k<2 or i<6: b.box((cx-S+1.2+2.4*i,k*fh+1.95,cz+S+.76),(2.3,3.3,.06),'glassdark','a8c8d8')
    # scaffold on the +x side
    X=cx+S+1.;H=fl*fh+1
    for i in range(9): z=cz-S+i*3.;[b.cyl((X+q,0,z),(X+q,H,z),.045,.045,'brushed','a8acb0',4) for q in(0,1.3)]
    for k in range(int(H/2.)): y=2.*k+2;b.box((X+.65,y,cz),(1.2,.06,2*S),WD,'b89868');[b.box((X+q,y+1.,cz),(.04,.04,2*S),'brushed','a8acb0') for q in(1.3,)];[b.cyl((X+1.3,y-2,cz-S+i*3.),(X+1.3,y,cz-S+(i+1)*3.),.025,.025,'brushed','a8acb0',3) for i in range(k%2,8,2)]
    for i in range(5): # netting, torn
        z=cz-S+2.2+i*5;y0=2+3*r.random();y1=H-2*r.random();V=[(X+1.38+.12*np.sin(v*9+u*4+i),y0+(y1-y0)*v,z-2.3+4.6*u) for v in np.linspace(0,1,7) for u in np.linspace(0,1,4)];F=[(q*4+j,(q+1)*4+j,(q+1)*4+j+1,q*4+j+1) for q in range(6) for j in range(3) if r.random()<.84];b.poly(V,F,'fabric',['4a8a6a','4a7a8a'][i%2],orient=False);b.poly(V,[f[::-1] for f in F],'fabric',['4a8a6a','4a7a8a'][i%2],orient=False)
    # crane
    m=(13.4,-13.4);HT=58.
    def lattice(p,q,w,n,c):
        p,q=np.array(p,float),np.array(q,float);x,y,d=frame(q-p);L=np.linalg.norm(q-p);K=[x*w/2+y*w/2,x*w/2-y*w/2,-x*w/2-y*w/2,-x*w/2+y*w/2];[b.cyl(p+k,q+k,.07,.07,'paint',c,4) for k in K]
        for i in range(n):
            for j in range(4): b.cyl(p+K[j]+d*L*i/n,p+K[(j+1)%4]+d*L*(i+1)/n,.035,.035,'paint',c,3)
    b.box((m[0],.8,m[1]),(4.4,1.4,4.4),CC,'b0aca4',.05);b.colbox((m[0],10,m[1]),(2,20,2));lattice((m[0],1.4,m[1]),(m[0],HT,m[1]),1.7,26,OR);j=np.array((-.86,0,.51));t=np.array((m[0],HT+1.,m[1]));lattice(t-j*1,t+j*44,1.2,22,OR);lattice(t+j*1,t-j*14,1.2,7,OR);lattice(t,t+[0,7,0],1.1,4,OR);[b.cyl(t+[0,7,0],t+j*q+[0,.6,0],.04,.04,'brushed','50545c',3) for q in(38,20,-12)]
    b.box(tuple(t-j*12.4+[0,-1.4,0]),(2.6,2.6,2.6),CC,'a8a49c',.05);b.box(tuple(t+[1.2,-1.,1.]),(1.8,2.2,1.8),'paint','f0ece0',.08);b.box(tuple(t+[1.2,-.9,1.95]),(1.4,1.2,.05),'glassdark','a8c8d8');h=t+j*27;b.cyl(h,h-[0,25,0],.03,.03,'brushed','303438',3);b.box(tuple(h-[0,25.6,0]),(.5,1.2,.4),'paint',OR,.05);[b.cyl(h-[0,26,0],h+[q*2.2,-29,0],.02,.02,'brushed','303438',3) for q in(-1,1)];[b.box(tuple(h+[0,-29.1-.32*i,.2*i]),(5.4,.28,.3),'brushed','a05a38') for i in range(3)];b.rock(tuple(t+[0,7.3,0]),(.22,.22,.22),'paint','ff3030',1,0,2,0,emit=3.4)
    # hoarding, painted in panels, cabins stacked two high, pipes
    with b.collide():
        for s in range(2):
            with b.at((0,0,0),(0,90*s,0)):
                for i in range(12):
                    if s==0 and i in(5,6): continue
                    x=-16.5+3.*i;b.box((x,1.35,17.8),(2.96,2.5,.08),WD,['3a6a7a','e8e0cc','c86a3a','e8e0cc'][i%4]);i%3==0 and [glyph(b,(x-.5+q,1.5,17.86),0,.6,'f4ecd8' if i%4!=1 else '3a6a7a',i*3+q,.06) for q in range(2)]
        for i,(x,y,c) in enumerate(((-13.6,1.35,'d8dcd8'),(-13.6,4.0,'5a8a9a'))): b.box((x,y+.1,14.6),(6.4,2.5,2.6),'corrugated',c,.03);b.box((x-1,y+.3,15.93),(1.6,.9,.04),'paint','ffe0b0',emit=.8);b.box((x+1.7,y-.1,15.93),(.9,2.,.05),'paint','6a7a80')
    [b.cyl((3.+.62*(i%4)+.31*(i//4%2),.45+.5*(i//4),15.6),(3.+.62*(i%4)+.31*(i//4%2),.45+.5*(i//4),10.8),.28,.28,CC,'c8c4bc',10) for i in range(9)];b.colbox((4,.7,13.2),(2.8,1.4,4.8));[b.box((9.5,.3+.16*i,14.),(2.6,.13,1.3),WD,'b89868') for i in range(6)]
    [b.mark('street',(cx+q,k*fh-.6,cz+4)) or b.rock((cx+q,k*fh-.4,cz+4),(.12,.12,.12),'paint','fff0d0',1,0,2,0,emit=3.) for q,k in((-6,1),(6,2),(-6,4))]
    with b.far(): [b.box((cx,k*fh,cz),(2*S+1.4,.4,2*S+1.4),CC,'b0aca4') for k in range(1,fl+1)];b.box((cx,fl*fh/2+2,cz-3.5),(6,fl*fh+4,5),CC,'a8a49c');[b.box((cx+x,fl*fh/2,cz+z),(.8,fl*fh,.8),CC,'b0aca4') for x in(-S,0,S) for z in(-S,S)];b.box((m[0],HT/2,m[1]),(1.1,HT,1.1),'paint',OR);[b.cyl(t-j*q0,t+j*q1,.55,.45,'paint',OR,4) for q0,q1 in((14,44),)];b.cyl(t,t+[0,7,0],.4,.3,'paint',OR,4);b.box((0,1.35,17.8),(35,2.5,.1),WD,'8a9088');b.box((17.8,1.35,0),(.1,2.5,35),WD,'8a9088')
    b.save('lot_site',2.5,10,split=8.)
def lot_clock():
    """the old exchange: a colonnade in marble, tall windows, a clock nobody has set in years"""
    b=B(416);ground(b,'pavers','d0ccc4');W,D,H=30.,20.,12.;z0=-5.;tr='e0d8c8'
    with b.collide():
        b.box((0,.75,z0),(W+1.6,1.3,D+1.6),ST,'c8c0b0',.05);y=1.4
        for yaw,L,o,n in((0,W,D/2,7),(180,W,D/2,7),(90,D,W/2,4),(-90,D,W/2,4)):
            with b.at((0,0,z0),(0,yaw,0)):
                X=[-L/2+L/n*(i+.5) for i in range(n)];wall(b,(-L/2,o-.35),(L/2,o-.35),y,y+H,.7,BR,'e0c8b4',ops=[(x+L/2,2.,1.4,8.,'a') for x in X if not(yaw==0 and abs(x)<5)]+([(L/2,3.,0,6.,'a')] if yaw==0 else []))
                for i in range(n+1): x=-L/2+L/n*i;b.box((x,y+H/2,o+.12),(.8,H,.36),ST,tr,.04)
                for x in X:
                    if yaw==0 and abs(x)<5: continue
                    b.box((x,y+1.4+4.,o-.5),(2.,8.,.05),'glassdark','c8b898',emit=.12);[b.box((x,y+1.4+1.3*q,o-.45),(2.,.06,.08),'brushed','2c3430') for q in range(1,6)];b.box((x,y+5.2,o-.45),(.07,7.6,.08),'brushed','2c3430');b.box((x,y+1.3,o+.12),(2.7,.24,.5),ST,tr,.04);b.loft([((x+np.cos(a)*1.25,y+8.3+np.sin(a)*1.7,o+.06),.16,.12) for a in np.linspace(0,np.pi,9)],ST,tr,4,smooth=False,phase=.785)
                b.box((0,y+H+.25,o+.05),(L+1.4,.7,1.),ST,tr,.06);b.box((0,y+.5,o+.12),(L+.4,.4,.4),ST,tr,.04)
        # hipped roof
        a,c=W/2+.6,D/2+.6;yy=y+H+.5;b.poly([(sx*a,yy,z0+sz*c) for sx in(-1,1) for sz in(-1,1)]+[(sx*(a-c*.9),yy+6.4,z0) for sx in(-1,1)],[(0,1,3,2),(0,4,5,2),(1,3,5,4),(0,1,4),(2,5,3)],'slate','a0a8a8');b.box((0,yy+6.4,z0),(2*(a-c*.9),.4,.4),'brushed','5a8070',.05)
        # portico
        zp=z0+D/2+4.;b.box((0,.75,zp-1.8),(17,1.3,5.6),ST,'c8c0b0',.05);[b.box((0,.75-.21*i-.1,zp+1.2+.42*i),(17.,1.1-.42*i*.5,.44),'marble','d8d4cc',.02) for i in range(5)]
        for i in range(6): x=-7+2.8*i;b.box((x,1.6,zp-.2),(1.3,.4,1.3),'marble','e8e4dc',.04);b.lathe([(.52,1.8),(.50,3.),(.42,9.0),(.55,9.25),(.62,9.4)],'marble','f4f0e8',14,(x,0,zp-.2));b.box((x,9.6,zp-.2),(1.4,.4,1.4),'marble','e8e4dc',.05)
        b.box((0,10.5,zp-1.9),(16.8,1.4,5.4),'marble','e0dcd4',.05);b.box((0,11.35,zp-1.9),(17.6,.35,6.2),'marble','f0ece4',.05);b.poly([(sx*8.8,11.5,zp+q) for q in(1.1,-5.) for sx in(-1,1)]+[(0,14.9,zp+1.1),(0,14.9,zp-5.)],[(0,1,4),(2,3,5),(0,4,5,2),(1,3,5,4)],'marble','e8e4dc')
    [glyph(b,(-6.2+1.4*i,10.5,zp+.84),0,.75,'6a5a3c',300+i,.04) for i in range(10)];b.loft([((np.cos(a)*1.1,12.9+np.sin(a)*1.1,zp+1.14),.14,.10) for a in np.linspace(-.6,4.1,18)],'gold','c8a060',5);b.box((0,y+3.,z0+D/2-.6),(3.,6.,.1),WD,'5a3424',.02);[b.box((q*.72,y+1.+1.6*i,z0+D/2-.53),(1.,1.2,.06),WD,'6a4430',.02) for q in(-1,1) for i in range(3)];b.mark('warm',(0,6.,zp-2))
    # tower at the back corner
    tx,tz=-9.,z0-3.;w=6.4;TH=34.
    with b.collide():
        b.box((tx,TH/2,tz),(w,TH,w),BR,'d8c0ac');[b.box((tx+sx*w/2,TH/2,tz+sz*w/2),(1.,TH,1.),ST,tr,.05) for sx in(-1,1) for sz in(-1,1)];[b.box((tx,yb,tz),(w+1.3,.6,w+1.3),ST,tr,.08) for yb in(20,27.,TH)]
        [b.box((tx+sx*(w/2-.5),TH+2.6,tz+sz*(w/2-.5)),(1.,5.,1.),ST,tr,.05) for sx in(-1,1) for sz in(-1,1)];b.box((tx,TH+5.3,tz),(w+.8,.6,w+.8),ST,tr,.06)
    for a in range(4):
        with b.at((tx,0,tz),(0,90*a,0)):
            P=[(np.cos(q)*2.2,30.5+np.sin(q)*2.2) for q in np.arange(20)*np.pi/10];b.poly([(x,q,w/2+.10) for x,q in P],[tuple(range(20))],'paint','f8ecd0',emit=.9,orient=False);b.loft([((x,q,w/2+.12),.20,.16) for x,q in P+P[:2]],ST,tr,5);[b.box((np.sin(q)*1.8,30.5+np.cos(q)*1.8,w/2+.13),(.14,.14,.03),'paint','2a2420') for q in np.arange(12)*np.pi/6]
            for q,l,t_ in((2.2,1.2,.16),(.9,1.75,.10)):
                with b.at((0,30.5,w/2+.16),(0,0,-np.degrees(q))): b.box((0,l/2-.2,0),(t_,l,.03),'paint','2a2420')
            [b.box((0,yb,w/2+.03),(1.1,3.4,.08),'glassdark','c8b898') for yb in(14.,23.6)];b.loft([((np.cos(q)*1.6,TH+3.6+np.sin(q)*1.4,w/2-.4),.24,.3) for q in np.linspace(0,np.pi,8)],ST,tr,4,smooth=False,phase=.785);b.loft([((tx*0+sx_*(w/2+.2),TH+5.6,w/2+.2),.34,.34) if 0 else ((sx_*(w/2),TH+5.6,w/2),.42,.42) for sx_ in(1,)]+[((w/2,TH+8.4,w/2),.05,.05)],ST,tr,6)
    b.lathe([(1.3,TH+1.6),(1.2,TH+2.2),(1.,TH+3.4),(.4,TH+4.2)],'gold','8a8a60',12,(tx,0,tz));b.loft([((tx,TH+5.6,tz),4.4,4.4),((tx,TH+7.2,tz),3.4,3.4),((tx,TH+9.6,tz),2.6,2.6),((tx,TH+19.,tz),.12,.12)],'slate','7ab0a0',8,smooth=False);b.lathe([(.1,0),(.4,.6),(.08,1.2),(.03,3.6)],'gold','ffffff',8,(tx,TH+18.8,tz));b.mark('beacon',(tx,TH+3,tz))
    with b.far(): b.box((0,y+H/2,z0),(W,H,D),BR,'d8c0ac');[b.box((x,y+5.4,z0+s*(D/2+.03)),(2.,8.,.06),'glassdark','8a8478') for x in np.linspace(-12.9,12.9,7) for s in(-1,1)];b.poly([(sx*a,yy,z0+sz*c) for sx in(-1,1) for sz in(-1,1)]+[(sx*(a-c*.9),yy+6.4,z0) for sx in(-1,1)],[(0,1,3,2),(0,4,5,2),(1,3,5,4),(0,1,4),(2,5,3)],'slate','a0a8a8');b.box((0,6,zp-1.9),(15,8,3.),'marble','8a867e');b.box((0,10.8,zp-1.9),(17,1.6,5.8),'marble','e0dcd4');b.poly([(-8.8,11.5,zp+1.1),(8.8,11.5,zp+1.1),(0,14.9,zp+1.1)],[(0,1,2)],'marble','e8e4dc',orient=False);b.box((tx,TH/2,tz),(w+.6,TH,w+.6),BR,'d8c8b8');b.box((tx,TH+2.8,tz),(w,5.6,w),ST,'a09888');b.loft([((tx,TH+5.6,tz),4.4,4.4),((tx,TH+9.6,tz),2.6,2.6),((tx,TH+19.,tz),.12,.12)],'slate','7ab0a0',6,smooth=False);[b.box((tx+s*(w/2+.32)*(1-e),30.5,tz+s*(w/2+.32)*e),(.05 if not e else 4,4,.05 if e else 4),'paint','f8ecd0',emit=.8) for s in(-1,1) for e in(0,1)]
    b.save('lot_clock',3.,10,split=8.)
def lot_park():
    """a corner of grass: a pond, a bandshell of ribs, paths worn where people wanted them"""
    from castle import ringmark
    b=B(417);ground(b,'grass','d0d8a8');r=b.r
    def path(P,w):
        for p,q in zip(P,P[1:]): p,q=np.array(p,float),np.array(q,float);d=norm(q-p);n=np.array((-d[1],d[0]))*w/2;b.poly([(x,.155,z) for x,z in(p-n-d*.4,p+n-d*.4,q+n+d*.4,q-n+d*.4)],[(0,1,2,3)],'gravel','e8e0d0');b.poly([(x,.155,z) for x,z in(p-n-d*.4,p+n-d*.4,q+n+d*.4,q-n+d*.4)],[(3,2,1,0)],'gravel','e8e0d0',orient=False) if 0 else None
    path([(18,17),(12,11),(7,8),(-1,7.5),(-8,9),(-13,14),(-17,18)],2.6);path([(7,8),(9,1),(8,-7),(13,-13),(18,-17)],2.4);path([(-8,9),(-11.5,2),(-11,-7),(-14,-13),(-18,-16)],2.2)
    P=[(-1.4+np.cos(a)*(7.4+1.4*np.sin(a*2+1)),-3.6+np.sin(a)*(6.+.8*np.cos(a*3))) for a in np.arange(26)*np.pi/13];b.poly([(x,.18,z) for x,z in P],[tuple(range(26))[::-1]],'glassdark','3a686c',orient=False);[b.rock((x,.12,z),(.55+.3*r.random(),.26+.2*r.random(),.5+.25*r.random()),'mossrock' if i%3 else 'rubble','e0dcd0',1,.3,3,4) for i,(x,z) in enumerate(P)]
    for i,(x,z) in enumerate(P): i%2 and [b.card((x+.7*np.cos(i+j),.18,z+.7*np.sin(i+j)),(.2*np.cos(j),1,.2*np.sin(j)),(np.cos(i*j),0,np.sin(i*j)),.8,1.3+.6*r.random(),'fern' if j else 'flower','7a8848' if j else 'e8d0c0',(0,1,0),.9,.35,.4,2) for j in range(2)]
    # bandshell
    with b.at((9.5,0,-11.5),(0,-38,0)):
        with b.collide(): b.lathe([(5.6,.1),(5.6,.95)],'brick','d8c8b8',18);b.lathe([(5.8,.95),(5.8,1.08)],WD,'a88058',18)
        for k in range(6): u=k/5;R=5.4*(1-.55*u);b.loft([((np.cos(a)*R,1.+np.sin(a)*R*1.05,-3.6*u-.2+1.6),.16,.22) for a in np.linspace(0,np.pi,13)],'marble',['e8e0d0','e0c8a0'][k%2],4,smooth=False,phase=.785);k<5 and b.poly([(np.cos(a)*R_*.99,1.+np.sin(a)*R_*1.04,z_) for R_,z_ in((R,-3.6*u+1.4),(5.4*(1-.55*(k+1)/5),-3.6*(k+1)/5+1.4)) for a in np.linspace(0,np.pi,13)],[f for j in range(12) for f in((j,j+1,j+14,j+13),(j+13,j+14,j+1,j))],'plaster',['f0e4cc','e0ccb0'][k%2],orient=False)
        b.poly([(np.cos(a)*2.4,1.+np.sin(a)*2.5,-2.2) for a in np.linspace(0,np.pi,9)],[tuple(range(9)),tuple(range(9))[::-1]],'plaster','c8a888',orient=False);b.mark('warm',(0,3.6,.6));ringmark(b,(0,6.9,1.75),.8,.10,'e8c070')
    # low wall and rail on the two streets, piers with globes at the openings
    with b.collide():
        for s in range(2):
            for t0,t1 in((-17.6,13.4),):
                m=(t0+t1)/2;L=t1-t0;z=17.7
                with b.at((0,0,0),(0,90*s,0)) if s==0 else b.at((0,0,0),(0,90,0)):
                    if s: m=-m
                    b.box((m,.45,z),(L,.66,.42),'brick','d8c8b8');b.box((m,.82,z),(L,.12,.6),ST,'d8d0c0',.02);[b.box((m-L/2+.16+.3*i,1.3,z),(.03,.86,.03),'brushed','24302c') for i in range(int(L/.3))];b.box((m,1.7,z),(L,.05,.05),'brushed','24302c')
                    for e in(-1,1): x=m+e*L/2;b.box((x,1.1,z),(.8,2.,.8),'brick','d8c8b8',.02);b.box((x,2.16,z),(1.,.16,1.),ST,'d8d0c0',.03);b.rock((x,2.55,z),(.30,.30,.30),'paint','ffe8c0',2,0,4,0,emit=1.8)
    b.mark('street',(17.7,2.8,-13.4));b.mark('street',(-17.6,2.8,17.7))
    for x,z,R in((-14.5,5.5,1.8),(2.5,13.2,1.7),(14.5,3.5,1.8),(-4,-14.5,2.4),(-15,-3,1.4)): # beds
        for i in range(int(R*13)): a=r.random()*6.28;q=R*r.random()**.5;j=i%4;b.card((x+np.cos(a)*q,.14,z+np.sin(a)*q),(.2*np.cos(a),1,.2*np.sin(a)),(np.cos(i*2.1),0,np.sin(i*2.1)),.6,.6+.35*r.random(),'flower' if j else 'fern',['7a8a4c','e8b0a8','e8d080','b8a0d8'][j],(0,1,0),.95,.3)
    # an old statue base with a bronze heron
    with b.at((-1.5,.1,-2.6)): b.rock((0,.1,0),(1.1,.7,1.),'mossrock','e0dcd0',2,.3,3,6);b.loft([((0,.7,0),.05,.05),((0,1.7,0),.05,.05)],'gold','5a8070',5);b.loft([((-.5,2.,0),.04,.04),((-.1,1.95,0),.26,.20),((.3,2.2,0),.18,.14),((.42,2.7,0),.07,.07),((.30,3.1,0),.06,.06),((.42,3.35,0),.09,.08),((.95,3.28,0),.01,.01)],'gold','5a8070',8)
    with b.far(): [b.box((-2.1,.7,17.7),(31,1.2,.4),'brick','b0a498'),b.box((17.7,.7,-2.1),(.4,1.2,31),'brick','b0a498')];b.poly([(x,.19,z) for x,z in P[::2]],[tuple(range(13))[::-1]],'glassdark','3a686c',orient=False)
    b.save('lot_park',2.,12,split=6.)
def lot_plaza():
    """a sunken-looking stage of steps, a broken ring in weathering steel, a kiosk with tables"""
    b=B(418);ground(b,'pavers','d8d4cc');r=b.r
    with b.collide():
        for i in range(6): # half-round steps rising to the back corner
            R=15.5-1.5*i;n=14;Q=[(np.cos(a)*R,np.sin(a)*R) for a in np.linspace(0,np.pi/2,n)];b.prism([(-17.6,-17.6)]+[(-17.6+x,-17.6+z) for x,z in Q],.1+.42*i,.52+.42*i,['marble','flagstone'][i%2],['d8d4cc','e8e0d0'][i%2])
        b.box((-14.6,3.,-14.6),(5.,1.0,5.),'marble','d0ccc4',.05)
        # the ring
        A=np.linspace(-1.1,4.0,30);c=np.array((2.,6.6,1.));P=[(c+np.array((np.cos(a)*5.6*.94,np.sin(a)*5.6,np.cos(a)*5.6*.34)),(.35+.55*np.sin(np.pi*min(i,29-i)/29)**.6)) for i,a in enumerate(A)];b.loft([(tuple(p),t,t*.7) for p,t in P],'corrugated','a86038',4,smooth=False,phase=.785);b.lathe([(3.2,.1),(3.,.55),(1.4,.7)],CC,'c0bcb4',20,(2.,0,1.))
        # kiosk
        with b.at((10.8,0,-10.5),(0,-20,0)): b.box((0,1.6,0),(5.2,3.,3.6),'corrugated','4a7a70',.03);b.box((0,1.9,1.82),(3.6,1.5,.05),'paint','ffe0b0',emit=.9);b.box((0,1.12,2.05),(3.9,.08,.6),WD,'b88a58',.01);b.box((0,3.25,.6),(6.4,.16,5.4),'brushed','2c3c38',.04);board(b,(0,3.75,2.6),0,5,.42,'e8d8b0','2c4a44',44);b.mark('shop',(0,2.4,2.6));[b.lathe([(.05,0),(.08,.14),(.05,.20)],'paint',['c84a34','e8e0d0','3a6a7a'][i%3],6,(-1.5+.3*i,1.17,2.05)) for i in range(11)]
    for i,(x,z) in enumerate(((6,-13.5),(14.6,-5.4),(9.8,-4.6),(3.6,-9.6),(14.8,-13.6))): # tables under parasols
        cc=['c84a34','e8dcc0','3a6a7a','d8a040','5a7a50'][i];b.lathe([(.3,0),(.04,.05),(.04,2.5)],'brushed','a8acb0',7,(x,.14,z));b.lathe([(.55,.74),(.55,.78)],WD,'b88a58',12,(x,.14,z));P=[(x+np.cos(a)*1.6,2.35,z+np.sin(a)*1.6) for a in np.arange(8)*np.pi/4];V=P+[(x,2.95,z)];F=[(j,(j+1)%8,8) for j in range(8)];b.poly(V,F,'fabric',cc,orient=False);b.poly(V,[f[::-1] for f in F],'fabric',cc,orient=False);[b.lathe([(.17,.42),(.18,.47)],'planks','a87850',8,(x+np.cos(a)*.95,.14,z+np.sin(a)*.95)) or b.cyl((x+np.cos(a)*.95,.14,z+np.sin(a)*.95),(x+np.cos(a)*.95,.56,z+np.sin(a)*.95),.03,.03,'brushed','40444c',5) for a in(i,i+2.1,i+4.2)]
    for x,z,w,d in((14.6,14.6,4,4),(-6,14.8,7,2.2),(14.8,3.,2.2,6),(-14.8,9.,2.2,6.)): # planters you can sit on
        with b.collide(): b.box((x,.42,z),(w,.64,d),'marble','c0bcb4',.05)
        b.box((x,.76,z),(w-.5,.06,d-.5),'dirt','806048');[b.card((x+(r.random()-.5)*(w-.8),.74,z+(r.random()-.5)*(d-.8)),(.3*r.normal(),1,.3*r.normal()),(np.cos(j),0,np.sin(j)),.8,.8+.6*r.random(),['fern','bloom','bigleaf','flower'][j%4],['7a8a4c','6a7a40','5a7a40','e8b0a0'][j%4],(0,1,0),.95,.3) for j in range(int(w*d*1.6))]
    [b.box((-11.+3.2*i,.15,11.),(.12,.02,9.),'paint','ffe0b0',emit=1.4) for i in range(7)]
    with b.far(): b.loft([(tuple(p),t,t*.7) for p,t in P0] if 0 else [((2.+np.cos(a)*5.26,6.6+np.sin(a)*5.6,1.+np.cos(a)*1.9),.7,.5) for a in np.linspace(-1.1,4.,12)],'corrugated','a86038',4,smooth=False);b.box((10.8,1.6,-10.5),(5.2,3.2,3.6),'corrugated','4a7a70');[b.prism([(-17.6,-17.6)]+[(-17.6+np.cos(a)*R,-17.6+np.sin(a)*R) for a in np.linspace(0,np.pi/2,6)],.1,h,'marble','d0ccc4') for R,h in((15.5,.5),(11,1.8),(8,2.6))]
    b.save('lot_plaza',2.5,12,split=6.)
def lot_pods():
    """rooms bought by the cube: capsules plugged on to two cores in whatever order they sold"""
    b=B(419);ground(b,'cobble','c0bcb8');r=b.r;C=[(-7.,-4.,41.),(6.6,3.4,31.)]
    with b.collide():
        for x,z,h in C: b.box((x,h/2,z),(5.4,h,5.4),CC,'b0aca8',.06);b.box((x,h+1.2,z),(3.4,2.4,3.4),'corrugated','a86038',.04)
        b.box((0,4.95,0),(28.2,.36,20.2),CC,'c0bcb4',.06)
    podium(b,27.4,19.4,51)
    for x,z,h in C:
        for k in range(int((h-7)/2.75)):
            y=6.4+2.75*k
            for a in range(4):
                for e in(-1,1):
                    if r.random()<.17+.012*k: continue
                    with b.at((x,y+(.9 if a%2 else 0),z),(0,90*a,0)):
                        o=2.7+2.1+(.45 if r.random()<.4 else 0);X=e*1.42;c=['e8e4da','dcd8ce','d0ccc4','c8a890','9ab0b0','e0c890'][r.integers(6) if r.random()<.45 else r.integers(3)];b.box((X,0,o-2.1),(2.62,2.5,4.2),'paint' if r.random()<.7 else 'corrugated',c,.16);b.solid=False
                        P=[(X+np.cos(q)*.82,np.sin(q)*.82) for q in np.arange(14)*np.pi/7];lit=r.random()<.45;b.poly([(p,q,o+.02) for p,q in P],[tuple(range(14))],'paint' if lit else 'glassdark',['ffd8a0','ffe8c8','c8e4ff'][r.integers(3)] if lit else '8098a8',emit=.75 if lit else 0,orient=False);b.loft([((p,q,o+.02),.09,.10) for p,q in P+P[:2]],'brushed','6a6e74',5)
                        if r.random()<.3: b.box((X+.0,-1.0,o+.25),(1.8,.10,.5),'brushed','50545c');[b.card((X-.6+.4*j,-.95,o+.3),(.2*np.cos(j),1,.4),(1,0,0),.6,.6,'fern' if j%2 else 'flower','7a8a4c' if j%2 else 'e8b0a0',(0,.5,1),.95,.2) for j in range(4)]
                        if r.random()<.35: b.box((X+e*1.36,.3,o-1.6),(.36,.7,.8),'brushed','a8acb0',.03)
                        b.solid=False
            if k%4==2: b.colbox((x,y,z),(12.6,11,6.));b.colbox((x,y,z),(6.,11,12.6))
    for k in range(3): y=14.+7*k;b.box((-.2,y,-.3),(7.,.3,1.6),'brushed','6a6e74');[b.box((-.2,y+.6,-.3+s*.8),(7.,1.,.05),'corrugated','a86038') for s in(-1,1)] if y<30 else None
    sign(b,(11.4,12.,10.8),0,5,1.3,'ff5a30',55,True,two=True);[b.cyl((x+s*1.2,h+2.4,z),(x+s*1.2,h+2.4+5*(1+.4*s),z),.05,.03,'brushed','888c94',4) for x,z,h in C for s in(-1,1)];b.rock((-5.8,50.6,-4.),(.16,.16,.16),'paint','ff3030',1,0,2,0,emit=3.);b.mark('shop',(-4,3.4,11));b.mark('shop',(5,3.4,11))
    with b.far():
        b.box((0,2.1,0),(27,4.4,19.),'glassdark','3a3834');b.box((0,4.3,0),(28.2,.5,20.2),CC,'c0bcb4')
        for x,z,h in C: b.box((x,h/2,z),(5.4,h,5.4),CC,'a09c98');[b.box((x,5.+2.75*k*1.0+1.4,z),(9.8+2.2*((k*5)%3)/2,2.4,5.6) if k%2 else (5.6,2.4,9.8+2.2*((k*7)%3)/2),'paint',['e0dcd2','c8c4bc','c8b0a0'][k%3]) for k in range(int((h-7)/2.75))]
    b.save('lot_pods',2.5,8,split=9.)
def paving():
    """the ground under a block. Setts in the alleys and a gutter down the middle, or patched asphalt"""
    for nm,mi,ti,mo,to in(('block_b','cobble','b8b4ae','pavers','b8b4b0'),('block_c','asphalt','b8b6b4','pavers','d8d0c8')):
        b=B(len(nm)+ord(nm[-1]));b.colbox((0,0.,0),(84,.36,84));Q=42-2.6
        for sx in(-1,1):
            for sz in(-1,1): b.box((sx*(2.6+Q/2),0,sz*(2.6+Q/2)),(Q,.36,Q),mo,to)
        for s in range(2):
            with b.at((0,0,0),(0,90*s,0)): [b.box((e*22.3 if s else e*22.3,0,0),(39.4,.33,5.2),mi,ti) for e in(-1,1)];[b.box((e*22.3,.168,0),(39.4,.012,.34),'glassdark','4a5058') for e in(-1,1)];[b.box((e*22.3,.17,q*2.56),(39.4,.05,.14),ST,'b0aca4') for e in(-1,1) for q in(-1,1)];[b.lathe([(.40,.165),(.38,.19)],'brushed','4a4c50',12,(x,0,1.2)) for x in(-31,-14,17,33)]
        b.box((0,0,0),(5.2,.33,5.2),mi,ti);b.lathe([(1.5,.165),(1.5,.19)],'brushed','5a5c60',16)
        if nm=='block_c': [b.box((x,.168,z),(w,.012,d),'asphalt',c) for x,z,w,d,c in((-20,.6,6,2.2,'6a6a6e'),(12,-.9,4,1.6,'8a8a8c'),(.8,25,1.8,7,'6a6a6e'),(-.7,-17,2.,4.4,'8a8a8c'))]
        [b.box((s*41.8,.02,0),(.5,.38,84.1),CC,'e0e0e4') or b.box((0,.02,s*41.8),(84.1,.38,.5),CC,'e0e0e4') for s in(-1,1)]
        for s in(-1,1): # a course of darker stone where the lots end
            b.box((s*38.6,.182,0),(.5,.01,77.7),'flagstone','8a8c92');b.box((0,.182,s*38.6),(77.7,.01,.5),'flagstone','8a8c92')
        b.save(nm,0,split=14.)
if __name__=='__main__': run([lot_row_a,lot_row_b,lot_row_c,lot_garage,lot_market,lot_theatre,lot_shrine,lot_court,lot_site,lot_clock,lot_park,lot_plaza,lot_pods,paving])
