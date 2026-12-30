"""Rooms you can walk into. One city lot (36 m square, streets on its +x and +z sides) with four small places round a yard:
a noodle bar, a bookshop on two floors, a game arcade and a glasshouse cafe. No doors are shut and nothing behind the glass is painted on."""
from street import *
G=.14;FL=.20 # the lot's paving, the floors
IR='24262a';NEON=['40e0ff','ff50a0','ffc040','8cff70','b070ff','ff7040']
def hall(b,x0,x1,z0,z1,y0,y1,out,ti,inn,tn,ops,th=.30):
    """four walls with openings, lined inside with something else. ops: side s n e w -> [(centre along the wall, width, sill, height, 'r'|'a')], measured from its -x or -z end"""
    for k,(p,q,n) in dict(s=((x0,z1),(x1,z1),(0,-1)),n=((x0,z0),(x1,z0),(0,1)),e=((x1,z0),(x1,z1),(-1,0)),w=((x0,z0),(x0,z1),(1,0))).items():
        o=ops.get(k,());n=np.array(n);p,q=np.array(p,float)+n*th/2,np.array(q,float)+n*th/2
        with b.collide(): wall(b,p,q,y0,y1,th,out,ti,ops=o)
        wall(b,p+n*(th/2+.02),q+n*(th/2+.02),y0+.06,y1-.02,.04,inn,tn,ops=o)
def pane(b,x,y,z,w,h,yaw,fr='2c3034',nx=2,ny=1,mat='brushed',trans=.0):
    """a glazed frame standing on (x,y,z), and a pane that stops you"""
    with b.at((x,y,z),(0,yaw,0)):
        b.box((0,h/2,0),(w-.06,h-.06,.02),'glassdark','c0e0f0',kind='g');b.colbox((0,h/2,0),(w,h,.10))
        for s in(-1,1): b.box((s*(w/2-.04),h/2,0),(.08,h,.12),mat,fr);b.box((0,h/2+s*(h/2-.04),0),(w,.08,.12),mat,fr)
        [b.box((-w/2+w*i/nx,h/2,0),(.05,h,.08),mat,fr) for i in range(1,nx)];[b.box((0,h*i/ny,0),(w,.05,.08),mat,fr) for i in range(1,ny)]
        if trans: b.box((0,h-trans,0),(w,.05,.08),mat,fr)
def frame(b,x,z,w,h,yaw,mat,c): # round an open door
    with b.at((x,G,z),(0,yaw,0)): [b.box((s*(w/2+.05),h/2,0),(.12,h,.40),mat,c,.01) for s in(-1,1)];b.box((0,h+.06,0),(w+.24,.14,.42),mat,c,.01)
def leaf(b,x,z,h,yaw,mat,c,w=1.0): # the door itself, folded back
    with b.at((x,FL,z),(0,yaw,0)): b.box((w/2,h/2,0),(w,h,.05),mat,c,.01);b.box((w/2,h*.62,.0),(w*.66,h*.52,.06),'glassdark','8090a0');b.rock((w-.10,1.05,.06),(.035,.035,.05),'gold','ffffff',1,0,2,0)
def lampshade(b,p,L,c,R=.24,kind=0,em=2.2):
    x,y,z=p;b.cyl((x,y+.10,z),(x,y+L,z),.010,.010,'leather','20242a',3)
    if kind==0: b.lathe([(.03,.22),(.05,.20),(R,.02),(R*1.03,0),(R*.95,0),(.03,.18)],'brushed',c,12,p);b.rock((x,y+.05,z),(.07,.07,.07),'paint','ffe0b0',1,0,2,0,emit=em)
    elif kind==1: b.lathe([(.05,.36),(R*.8,.32),(R,.16),(R*.8,.02),(.05,-.01)],'paint',c,10,p,emit=em*.42);[b.lathe([(R*(.80+.20*np.sin(q*np.pi))*1.02,.02+.30*q),(R*(.80+.20*np.sin(q*np.pi))*1.02,.035+.30*q)],'paint','3a2018',10,p,cap=False) for q in(.05,.35,.65,.95)]
    else: b.rock((x,y+.06,z),(R*.55,R*.55,R*.55),'paint','ffe8c0',2,0,3,0,smooth=True,emit=em*.6)
def stool(b,x,z,c,h=.72,mat='leather'):
    b.lathe([(.18,0),(.17,.03),(.03,.05),(.03,h-.06)],'brushed','8a8e94',9,(x,FL,z));b.lathe([(.17,h-.06),(.19,h-.03),(.18,h+.02),(.05,h+.04)],mat,c,10,(x,FL,z));b.colbox((x,FL+h/2,z),(.28,h,.28))
def chair(b,x,z,yaw,c,fr=IR,mat='planks'):
    with b.at((x,FL,z),(0,yaw,0)):
        [b.cyl((s*.19,0,q*.19),(s*.17,.45,q*.17),.016,.016,'brushed',fr,4) for s in(-1,1) for q in(-1,1)];b.box((0,.46,0),(.42,.035,.42),mat,c,.01);[b.cyl((s*.18,.46,-.19),(s*.17,.90,-.24),.016,.016,'brushed',fr,4) for s in(-1,1)];b.box((0,.80,-.235),(.40,.22,.03),mat,c,.01);b.colbox((0,.45,0),(.40,.9,.42))
def rtable(b,x,z,R,c,top='marble',h=.74):
    b.lathe([(R*.55,0),(R*.5,.03),(.04,.07),(.035,h-.03)],'brushed',IR,10,(x,FL,z));b.lathe([(R,h-.03),(R,h)],top,c,16,(x,FL,z));b.colbox((x,FL+h/2,z),(R*1.3,h,R*1.3))
def cup(b,x,y,z,c='f4f0e8'): b.lathe([(.055,0),(.075,.008),(.03,.012)],'plaster',c,8,(x,y,z));b.lathe([(.026,.012),(.040,.03),(.042,.075),(.036,.075),(.034,.06),(.001,.058)],'plaster',c,8,(x,y,z))
def bowl(b,x,y,z,c,soup=None):
    b.lathe([(.045,0),(.05,.02),(.10,.07),(.115,.10),(.105,.10),(.09,.075),(.001,.07)],'plaster',c,10,(x,y,z))
    if soup: b.lathe([(.098,.084),(.001,.085)],'paint',soup,10,(x,y,z));[b.loft([((x-.05+.03*i,y+.088,z-.06),.006,.006),((x-.04+.03*i,y+.098,z),.006,.006),((x-.05+.03*i,y+.088,z+.06),.006,.006)],'paint','f0dca0',3) for i in range(4)];b.rock((x+.045,y+.095,z+.02),(.026,.012,.026),'paint','f8f0e0',1,0,2,0);b.box((x-.05,y+.10,z+.03),(.04,.05,.003),'paint','1c3024')
def pot(b,x,y,z,s,c,cells,tn,n=8,lay='rooftile',seed=0):
    b.lathe([(.14*s,0),(.19*s,.26*s),(.21*s,.28*s),(.20*s,.32*s),(.17*s,.32*s),(.15*s,.26*s),(.001,.25*s)],lay,c,10,(x,y,z));r=np.random.default_rng(seed)
    for i in range(n): a=i*2.4+r.random();t=.35+.5*r.random();b.card((x+.05*s*np.cos(a),y+.26*s,z+.05*s*np.sin(a)),(np.cos(a)*t,1,np.sin(a)*t),(-np.sin(a),0,np.cos(a)),(.45+.25*r.random())*s,(.75+.5*r.random())*s,cells[i%len(cells)],tn[i%len(tn)],(0,1,.2),1.,.05)
def picture(b,x,y,z,yaw,w,h,seed,fr='3a2c20',em=.0):
    r=np.random.default_rng(seed);C=[['24405c','e8b060','d8d0c0'],['6a2c2c','f0d8b0','2c3a3a'],['2c5a4c','f4ecd8','d86a4a'],['3a2c50','ffb0c8','80d0e0']][seed%4]
    with b.at((x,y,z),(0,yaw,0)):
        b.box((0,0,0),(w+.07,h+.07,.035),'planks',fr,.008);b.box((0,0,.02),(w,h,.01),'paint',C[0],emit=em);b.rock((w*.18*(1 if seed%2 else -1),h*.16,.026),(w*.20,w*.20,.004),'paint',C[1],2,0,2,0,emit=em)
        [b.box((0,-h*.12-h*.10*i,.026+.001*i),(w*(.92-.12*i*(seed%3)),h*.05,.004),'paint',C[(i+1)%3],emit=em) for i in range(3)];glyph(b,(0,-h*.40,.03),0,h*.09,C[2],seed+5,em)
def upper(b,x0,x1,z0,z1,y,fl,seed,tint,mat,k=None):
    """the floors above, lived in but not open: the same fronts as the old rows"""
    w,d=x1-x0,z1-z0;H=fl*3.2
    with b.at(((x0+x1)/2,0,(z0+z1)/2)):
        b.box((0,y+H/2,0),(w-.62,H,d-.62),mat,tint);b.colbox((0,y+H/2+.3,0),(w,H-.2,d))
        for yaw,L,o in((0,w,d),(180,w,d),(90,d,w),(-90,d,w)):
            with b.at((0,0,0),(0,yaw,0)):
                with b.at((0,0,o/2)): face(b,L,y,fl,seed+yaw//90,tint,mat,trim=yaw in(0,90))
        roofline(b,w,d,y+H,seed if k is None else k,tint,mat)
def massing(b,x0,x1,z0,z1,h,tint,lit): # seen from a street away
    with b.far(): c=((x0+x1)/2,(z0+z1)/2);b.box((c[0],(4.4+h)/2,c[1]),(x1-x0,max(h-4.4,.2),z1-z0),4,tint,kind='f',emit=7);b.box((c[0],2.2,c[1]),(x1-x0-.3,4.4,z1-z0-.3),'glassdark','3a3430');b.box((c[0],1.9,z1-.12),((x1-x0)*.8,2.4,.06),'paint',lit,emit=.55);b.box((x1-.12,1.9,c[1]),(.06,2.4,(z1-z0)*.8),'paint',lit,emit=.55);b.box((c[0],h+.3,c[1]),(x1-x0+.2,.6,z1-z0+.2),ST,'a89c8c')
# ---- the four
def noodle(b,r):
    x0,x1,z0,z1=-18.,-7.2,6.4,17.;H=4.2;cx=(x0+x1)/2
    hall(b,x0,x1,z0,z1,G,H,WD,hexc('5a3a28')*1.6,'plaster','e0c8a0',dict(s=[(2.1,2.6,.80,2.0,'r'),(5.4,1.9,0,2.62,'r'),(8.7,2.6,.80,2.0,'r')],e=[(3.4,1.5,0,2.5,'r'),(7.2,2.8,.95,1.7,'r')]))
    for u in(2.1,8.7): pane(b,x0+u,G+.80,z1-.15,2.6,2.0,0,'4a2c1c',4,3,WD)
    pane(b,x1-.15,G+.95,z0+7.2,2.8,1.7,90,'4a2c1c',4,3,WD);frame(b,x0+5.4,z1-.15,1.9,2.62,0,WD,'4a2c1c');frame(b,x1-.15,z0+3.4,1.5,2.5,90,WD,'4a2c1c')
    b.box((cx,3.62,z1+.10),(10.6,.80,.14),WD,hexc('3a2418')*1.6,.02);[glyph(b,(cx-3.6+1.2*i,3.62,z1+.19),0,.50,'ffd890',910+i,.9) for i in range(7)];b.box((cx,4.14,z1+.42),(11.,.10,1.25),'slate','8a8a90')
    for q in range(5): X=x0+5.4-.76+.38*q;V=[(X-.18,2.70,z1+.06),(X+.18,2.70,z1+.06),(X-.18,2.02,z1+.10),(X+.18,2.02,z1+.10)];b.poly(V,[(0,1,3,2)],'fabric','28406a',orient=False);b.poly(V,[(2,3,1,0)],'fabric','28406a',orient=False);q%2==0 and glyph(b,(X,2.36,z1+.115),0,.20,'f0e8d8',920+q,.1)
    [lampshade(b,(x0+u,2.85,z1+.75),1.2,'e04a2c',.26,1,2.6) for u in(.8,3.7,7.1,10.)]
    with b.indoor():
        with b.collide(): b.box((cx,(G+FL)/2-.03,(z0+z1)/2),(x1-x0-.5,.14,z1-z0-.5),WD,hexc('c08a58')*1.9)
        b.box((cx,H-.10,(z0+z1)/2),(x1-x0-.5,.08,z1-z0-.5),WD,hexc('a87a50')*1.8);[b.box((cx,H-.26,z0+1.2+2.0*i),(x1-x0-.6,.24,.20),WD,hexc('4a3020')*1.5,.02) for i in range(5)]
        b.box((x0+.36,.80,(z0+z1)/2),(.05,1.2,z1-z0-.7),WD,hexc('a06a40')*1.8);b.box((cx,.80,z0+.36),(x1-x0-.7,1.2,.05),'tile','5a9a94')
        # an L of counter round the kitchen, which takes the back left corner
        CW='d09858';zc=z0+4.0;xc=x0+7.0
        for c,z in(((x0+3.65,zc),(6.7,.62)),((xc,z0+2.2),(.62,3.0))): b.box((c[0],FL+.50,c[1]),(z[0]-.16,1.0,z[1]-.16),WD,hexc('9a6040')*1.8);b.box((c[0],FL+1.03,c[1]),(z[0]+.04,.07,z[1]+.06),WD,hexc(CW)*1.7,.02);b.colbox((c[0],FL+.53,c[1]),(z[0],1.06,z[1]))
        for i in range(6): X=x0+1.1+i*1.0;stool(b,X,zc+.78,'a83a28');(i in(0,2,3) and (bowl(b,X,FL+1.065,zc+.10,['e8e0d0','2c4a5c','a83a28'][i%3],['c87838','b05a2c','d8a860'][i%3]) or b.cyl((X+.16,FL+1.08,zc+.0),(X+.18,FL+1.08,zc+.22),.004,.004,WD,'5a2c1c',3) or b.cyl((X+.18,FL+1.08,zc+.0),(X+.20,FL+1.08,zc+.22),.004,.004,WD,'5a2c1c',3))) or cup(b,X-.1,FL+1.065,zc+.12,'5a7a6a')
        for i in range(3): stool(b,xc+.78,z0+1.1+i*1.0,'a83a28')
        [b.lathe([(.035,0),(.04,.02),(.036,.12),(.014,.17),(.014,.20)],'paint',c,7,(x0+1.6+q*.95+.1*e,FL+1.065,zc+.20)) for q in range(5) for e,c in enumerate(('6a2018','d8c060'))]
        # stoves, steam, a wall of bowls
        b.box((x0+2.6,FL+.45,z0+.85),(4.2,.9,.9),'brushed','b8bcc0',.02);b.colbox((x0+2.6,FL+.5,z0+.85),(4.2,1.,.9))
        for i in range(3): X=x0+1.2+1.35*i;b.lathe([(.32,0),(.34,.02),(.34,.44),(.36,.46),(.32,.46),(.31,.36),(.001,.35)],'brushed','a8acb0',14,(X,FL+.94,z0+.85));b.lathe([(.31,.38),(.001,.385)],'paint',['c8a060','e8e0c8','b06838'][i],14,(X,FL+.94,z0+.85));b.flame((X,FL+.90,z0+1.22),.16,.12)
        b.box((x0+2.6,2.75,z0+.85),(4.4,.30,1.1),'brushed','8a8e92',.02);b.box((x0+2.6,3.40,z0+.7),(1.4,1.1,.7),'brushed','8a8e92',.02);b.box((x0+2.6,2.58,z0+.85),(3.6,.03,.08),'paint','fff0d0',emit=2.)
        for lv in range(3):
            b.box((x0+2.6,1.65+.30*lv,z0+.44),(4.4,.03,.26),WD,hexc(CW)*1.6)
            for i in range(19): X=x0+.55+.225*i;bowl(b,X,1.665+.30*lv,z0+.45,['e8e0d0','2c4a5c','a83a28','5a7a6a'][(i//4+lv)%4]) if r.random()<.86 else None;r.random()<.5 and bowl(b,X,1.705+.30*lv,z0+.45,'e8e0d0')
        for i in range(9): X=x0+.75+.66*i;b.box((X,3.30,zc),(.30,.74,.03),WD,hexc('d8b078')*1.5,.005);[glyph(b,(X,3.50-.22*q,zc+.022),0,.17,'2a1a14',930+i*3+q,0) for q in range(3)]
        [lampshade(b,(x0+1.6+1.7*i,2.42,zc+.35),1.5,'e8b060',.24,1,2.4) for i in range(4)];lampshade(b,(xc+.4,2.42,z0+2.2),1.5,'e8b060',.24,1,2.4)
        # two booths by the window, one round table
        for i in range(2):
            z=z1-1.65;X=x0+1.75+0*i if i==0 else x1-2.0
            b.box((X,FL+.72,z),(.80,.06,1.7),WD,hexc(CW)*1.7,.02);b.box((X,FL+.36,z),(.10,.72,1.1),WD,hexc('4a3020')*1.5);b.colbox((X,FL+.4,z),(.7,.8,1.6))
            for s in(-1,1): b.box((X+s*.82,FL+.24,z),(.52,.46,1.7),WD,hexc('5a3828')*1.6,.02);b.box((X+s*.82,FL+.49,z),(.50,.08,1.66),'leather','8a2c24',.03);b.box((X+s*1.10,FL+.72,z),(.10,1.0,1.7),WD,hexc('5a3828')*1.6,.02);b.colbox((X+s*.82,FL+.26,z),(.52,.52,1.7))
            bowl(b,X-.15,FL+.75,z-.4,'2c4a5c','c87838');cup(b,X+.2,FL+.75,z+.3,'5a7a6a');lampshade(b,(X,2.25,z),1.7,'e04a2c',.24,1,2.4)
        picture(b,x0+.40,2.2,z0+6.6,90,.9,1.2,3);picture(b,x0+.40,2.2,z0+8.2,90,.7,.9,6);pot(b,x1-.8,FL,z0+.9,1.5,'b06a48',['fern','bigleaf'],['5a7a40','6a8a48'],9,seed=4)
        b.mark('warm',(x0+3.5,2.9,zc+.9));b.mark('warm',(x1-2.4,2.9,z1-2.2));b.mark('warm',(x0+2.4,2.9,z1-2.4))
    upper(b,x0,x1,z0,z1,H,2,433,'d8c4b0',BR,3);massing(b,x0,x1,z0,z1,10.6,'c8b0a0','c88850')
def bookshop(b,r):
    x0,x1,z0,z1=-2.2,17.,4.6,17.;H=7.7;M=3.95;cx,cz=(x0+x1)/2,(z0+z1)/2;GR='1c4a40'
    s=[(2.3,3.4,.65,2.55,'r'),(6.3,3.4,.65,2.55,'r'),(9.6,1.7,0,2.75,'r'),(12.9,3.4,.65,2.55,'r'),(16.8,3.2,.65,2.55,'r')]+[(2.0+3.05*i,1.7,4.75,2.1,'a') for i in range(6)];e=[(2.4,2.9,.65,2.55,'r'),(6.2,2.9,.65,2.55,'r'),(10.,2.9,.65,2.55,'r')]+[(2.4+3.8*i,1.7,4.75,2.1,'a') for i in range(3)]
    lo=lambda S:[(u,w,a,h,'r') for u,w,a,h,k in S if a<1];hi=lambda S:[(u,w,a+G-4.2,h,'r') for u,w,a,h,k in S if a>1] # two bands of wall: openings in one must not overlap along it
    hall(b,x0,x1,z0,z1,G,4.2,BR,'c8a890','plaster','e8dcc0',dict(s=lo(s),e=lo(e),w=[(3.,1.5,0,2.5,'r'),(8.4,2.6,.9,1.8,'r')]));hall(b,x0,x1,z0,z1,4.2,H,BR,'c8a890','plaster','e8dcc0',dict(s=hi(s),e=hi(e),n=[(5.,2.,.84,1.8,'r'),(12.,2.,.84,1.8,'r')]))
    for u,w,a,h,k in s:
        if a>0: pane(b,x0+u,G+a,z1-.15,w,h,0,GR,4 if a<1 else 3,1 if a<1 else 3,WD,.55 if a<1 else 0);b.box((x0+u,G+a-.06,z1+.06),(w+.2,.12,.30),ST,'d8d0c0',.02)
    for u,w,a,h,k in e: pane(b,x1-.15,G+a,z0+u,w,h,90,GR,4 if a<1 else 3,1 if a<1 else 3,WD,.55 if a<1 else 0);b.box((x1+.06,G+a-.06,z0+u),(.30,.12,w+.2),ST,'d8d0c0',.02)
    pane(b,x0+.15,G+.9,z0+8.4,2.6,1.8,90,GR,3,2,WD);[pane(b,x0+u,G+4.9,z0+.15,2.,1.8,0,GR,2,2,WD) for u in(5.,12.)]
    frame(b,x0+9.6,z1-.15,1.7,2.75,0,WD,GR);frame(b,x0+.15,z0+3.,1.5,2.5,90,WD,GR);leaf(b,x0+8.72,z1-.50,2.55,75,WD,hexc(GR)*1.6)
    for w_,yaw,c in((x1-x0,0,(cx,z1)),(z1-z0,90,(x1,cz))): # one long painted fascia turning the corner
        with b.at((c[0],0,c[1]),(0,yaw,0)): b.box((0,3.72,.08),(w_+.2,.78,.20),WD,hexc(GR)*1.7,.02);b.box((0,4.16,.18),(w_+.3,.12,.46),WD,hexc(GR)*2.1,.03);n=int(w_/1.25);[glyph(b,((i-(n-1)/2)*.80,3.72,.20),0,.44,'f0d890',950+i+yaw,.45) for i in range(n)]
    with b.at((x1+.1,5.6,z1+.1),(0,45,0)): b.cyl((0,0,0),(0,0,1.1),.03,.03,'brushed',IR,5);roundel(b,(0,-.55,.72),90,.44,GR,955)
    with b.indoor():
        with b.collide(): b.box((cx,(G+FL)/2-.03,cz),(x1-x0-.5,.14,z1-z0-.5),WD,hexc('c89058')*2.)
        b.box((cx,H-.08,cz),(x1-x0-.5,.08,z1-z0-.5),'plaster','f0e8d8');[b.box((x0+2.+3.05*i,H-.22,cz),(.18,.24,z1-z0-.6),WD,hexc('6a4a34')*1.5,.02) for i in range(6)]
        # the gallery runs round the back and the left; a well open to the street windows
        gy=M;W_=hexc('b88452')*1.9
        with b.collide():
            b.box((cx,gy-.09,z0+2.4),(x1-x0-.6,.18,4.1),WD,W_);b.box((x0+2.2,gy-.09,z0+7.9),(3.8,.18,6.9),WD,W_)
            # stair: up along the back of the well, to the gallery's left arm
            n=20;ry=(gy-FL)/n;sx=x0+4.1+n*.30
            for i in range(n): b.box((sx-.30*(i+.5),FL+ry*(i+.5)-.02,z0+5.35),(.32,ry+.04,1.5),WD,hexc('d09a60')*1.8);b.box((sx-.30*(i+.5),FL+ry*(i)/2,z0+5.35),(.30,max(ry*i,.02),1.3),WD,hexc('9a6c44')*1.7)
        def rail(p,q):
            p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);m=max(2,int(L/.16));b.loft([(tuple(p+[0,1.0,0]),.035,.03),(tuple(q+[0,1.0,0]),.035,.03)],WD,hexc('5a3420')*1.7,6);[b.cyl(tuple(p+(q-p)*i/m),tuple(p+(q-p)*i/m+[0,1.0,0]),.012,.012,'brushed',IR,4) for i in range(m+1)]
            if abs(p[1]-q[1])<.01: b.colbox(tuple((p+q)/2+[0,.55,0]),(abs(q[0]-p[0])+.08,1.1,abs(q[2]-p[2])+.08))
        rail((x0+4.1+6.0,gy,z0+4.45),(x1-.3,gy,z0+4.45));rail((x0+4.1,gy,z0+6.2),(x0+4.1,gy,z1-.4));rail((sx,FL,z0+6.12),(x0+4.1,gy,z0+6.12));rail((x0+4.6,gy,z0+4.45),(x0+4.1+6.,gy,z0+4.45))
        PAL_=['7a2c28','2c4a6a','2c5a44','b08840','4a3058','c8bca0','8a4a2c','3a3c44','a8543c','587888'];n_b=0
        def case(x,y,z,yaw,w,lv,two=False,h0=.10):
            """a bookcase, back to local -z, every book its own"""
            with b.at((x,y,z),(0,yaw,0)):
                Hc=h0+.36*lv+.06;d=.62 if two else .32;c=hexc('a06a42')*1.8;[b.box((s_*(w/2-.02),Hc/2,0),(.05,Hc,d),WD,c) for s_ in(-1,1)];b.box((0,Hc,0),(w+.06,.06,d+.06),WD,c,.01);b.box((0,Hc/2,0 if two else -d/2+.01),(w-.06,Hc,.02),WD,c*.8);b.box((0,h0/2,0),(w-.04,h0,d-.04),WD,c*.7);b.colbox((0,Hc/2,0),(w,Hc,d))
                for i in range(lv):
                    yb=h0+.36*i;b.box((0,yb+.01,0),(w-.06,.03,d-.02),WD,c)
                    for side in((-1,1) if two else (1,)):
                        X=-w/2+.06;cc=r.integers(10);zf=side*(d/2-.12) if two else .02
                        while X<w/2-.10:
                            if r.random()<.05: # a gap, or a few laid flat
                                if r.random()<.6 and X<w/2-.34: [b.box((X+.13,yb+.045+.036*q,zf),(.22,.034,.16),'paint',PAL_[r.integers(10)]) for q in range(r.integers(2,5))];X+=.28;continue
                                X+=.10;continue
                            t=.022+.030*r.random();hh=.20+.10*r.random();cc=r.integers(10) if r.random()<.45 else cc;b.box((X+t/2,yb+.025+hh/2,zf+side*.01*r.random()),(t*.94,hh,.17),'paint',hexc(PAL_[cc])*(.75+.5*r.random()))
                            if hh>.26 and t>.036: b.box((X+t/2,yb+.025+hh*.74,zf+side*.087),(t*.96,.018,.004),'gold','ffffff')
                            X+=t
        [case(x0+1.55+1.62*i,FL,z0+.52,0,1.55,8) for i in range(11)]           # ground floor, the whole back wall
        [case(x0+.52,FL,z0+5.4+1.5*i,90,1.42,6) for i in range(1)]
        [case(x0+8.0+3.0*i,FL,z0+2.9,90,2.3,4,True) for i in range(4)]          # standing across the floor
        [case(x0+1.55+1.62*i,gy,z0+.52,0,1.55,7) for i in range(11) if i not in(2,3,6,7)]
        [case(x0+.52,gy,z0+3.3+1.52*i,90,1.45,7) for i in range(6)]
        [case(x0+7.0+2.6*i,gy,z0+4.18,180,1.6,2) for i in range(4)]
        # tables of new things, under the windows
        for i,(X,Z) in enumerate(((x0+7.1,z1-2.4),(x0+12.4,z1-2.4),(x0+15.8,z1-4.6))):
            b.box((X,FL+.76,Z),(1.9,.06,1.05),WD,hexc('a87848')*1.7,.02);[b.cyl((X+q*.82,FL,Z+e*.4),(X+q*.82,FL+.74,Z+e*.4),.04,.035,WD,hexc('6a4228')*1.6,6) for q in(-1,1) for e in(-1,1)];b.colbox((X,FL+.4,Z),(1.9,.8,1.05))
            for a in range(6):
                for c in range(3):
                    m=int(r.integers(1,7));q=PAL_[r.integers(10)];[b.box((X-.78+.31*a+r.normal()*.006,FL+.805+.034*k,Z-.32+.32*c+r.normal()*.006),(.17,.032,.24),'paint',hexc(q)*(.95+.1*r.random())) for k in range(m)];b.box((X-.78+.31*a,FL+.79+.034*m+.001,Z-.32+.32*c),(.10,.004,.05),'paint','f0e8d0')
        # the desk by the door, armchairs, a lamp, a rug
        b.box((x0+10.6,FL+.52,z0+7.0),(2.6,1.04,.70),WD,hexc('5a3420')*1.7,.03);b.box((x0+10.6,FL+1.06,z0+7.0),(2.8,.05,.85),WD,hexc('a87848')*1.7,.02);b.colbox((x0+10.6,FL+.55,z0+7.0),(2.7,1.1,.75));b.lathe([(.10,0),(.09,.02),(.02,.04),(.02,.30)],'gold','ffffff',8,(x0+9.7,FL+1.085,z0+7.));b.loft([((x0+9.7,FL+1.42,z0+6.86),.09,.05),((x0+9.7,FL+1.42,z0+7.14),.09,.05)],'paint','2c7a5a',8,emit=.9);b.box((x0+11.4,FL+1.20,z0+7.),(.34,.24,.28),'brushed','8a7850',.03)
        b.box((x0+2.2,FL+.006,z0+9.6),(3.2,.012,3.6),'fabric','7a2c2c');b.box((x0+2.2,FL+.010,z0+9.6),(2.8,.012,3.2),'fabric','c8a878');b.box((x0+2.2,FL+.014,z0+9.6),(2.5,.012,2.9),'fabric','8a3a34')
        def arm(x,z,yaw,c,y=FL):
            with b.at((x,y,z),(0,yaw,0)): b.box((0,.24,.02),(.74,.30,.74),'leather',c,.07);b.box((0,.44,.06),(.54,.14,.62),'leather',hexc(c)*1.12,.06);b.box((0,.66,-.32),(.72,.72,.20),'leather',c,.08);[b.box((q*.36,.46,.02),(.18,.34,.74),'leather',c,.07) for q in(-1,1)];[b.cyl((q*.30,0,e*.30),(q*.30,.10,e*.30),.025,.03,WD,'4a3020',5) for q in(-1,1) for e in(-1,1)];b.colbox((0,.4,0),(.86,.8,.8))
        arm(x0+1.3,z0+8.6,60,'6a3c24');arm(x0+3.2,z0+10.9,-140,'2c4a40');b.lathe([(.18,0),(.17,.03),(.02,.05),(.02,1.55)],'gold','ffffff',9,(x0+1.0,FL,z0+10.6));b.lathe([(.26,1.45),(.16,1.80)],'fabric','f0d8a8',12,(x0+1.0,FL,z0+10.6),cap=False,emit=.9)
        rtable(b,x0+2.2,z0+9.7,.34,'c8a078',WD,.5);cup(b,x0+2.25,FL+.5,z0+9.65);arm(x0+2.4,z1-2.0,150,'8a2c2c',gy);arm(x1-1.6,z0+2.4,-120,'2c3a5a',gy)
        # a ladder on a rail, a globe, a sleeping cat
        b.cyl((x0+.8,FL+2.75,z0+.80),(x1-.8,FL+2.75,z0+.80),.02,.02,'gold','ffffff',5);[b.loft([((x0+6.2+q*.22,FL,z0+1.6),.025,.025),((x0+6.2+q*.22,FL+2.95,z0+.76),.025,.025)],WD,hexc('a87848')*1.6,5) for q in(-1,1)];[b.box((x0+6.2,FL+.3*k,z0+1.6-.84*(.3*k/2.95)),(.44,.03,.07),WD,hexc('a87848')*1.6) for k in range(1,10)]
        b.lathe([(.16,0),(.03,.06),(.03,.18)],WD,hexc('5a3420')*1.7,8,(x0+11.0,FL+1.085,z0+7.0));b.rock((x0+11.0,FL+1.42,z0+7.),(.17,.17,.17),'paint','4a8a9a',2,0,3,0,smooth=True)
        with b.at((x1-.75,FL+.0,z1-1.4)): b.box((0,.22,0),(.7,.44,1.5),WD,hexc('5a3420')*1.7,.02);b.box((0,.48,0),(.68,.10,1.46),'fabric','c88848',.03);b.loft([((-.02,.60,-.20),.05,.05),((0,.63,-.08),.13,.10),((0,.63,.10),.15,.11),((-.04,.60,.24),.07,.07)],'fur','3a3430',9);b.rock((-.10,.64,-.22),(.075,.065,.07),'fur','3a3430',2,0,3,0,smooth=True);[b.rock((-.10+q*.04,.71,-.22),(.022,.035,.014),'fur','3a3430',1,0,2,0) for q in(-1,1)];b.colbox((0,.25,0),(.7,.5,1.5))
        [lampshade(b,(x0+6.6+3.1*i,4.7,z1-3.4),2.8,'2c5a4c',.42,0,2.6) for i in range(4)];[lampshade(b,(x0+2.+3.3*i,2.85,z0+2.3),.85,'d8b060',.20,2,2.4) for i in range(6)];[lampshade(b,(x0+2.+3.3*i,6.2,z0+2.3),1.3,'d8b060',.20,2,2.4) for i in range(6)]
        pot(b,x0+4.9,FL,z1-.9,1.5,'3a5a6a',['bigleaf','fern'],['4a6a38','5a7a40'],9,seed=7);pot(b,x1-.9,gy,z0+3.7,1.3,'b06a48',['fern'],['5a7a40'],8,seed=9);picture(b,x0+8.1,5.6,z0+.38,0,.8,1.1,2);picture(b,x0+14.6,5.6,z0+.38,0,.9,.9,5)
        b.mark('warm',(x0+7.,3.4,z1-3.4));b.mark('warm',(x1-4.,3.4,z1-3.6));b.mark('warm',(x0+9.6,3.1,z0+1.9));b.mark('home',(x0+3.,6.2,z0+3.));b.mark('home',(x1-5.,6.2,z0+3.))
    with b.at((cx,0,cz)): roofline(b,x1-x0,z1-z0,H,302,'c8a890',BR);b.box((0,H-.0,0),(x1-x0-.1,.12,z1-z0-.1),'asphalt','8a8884');b.colbox((0,H+.2,0),(x1-x0,.4,z1-z0))
    massing(b,x0,x1,z0,z1,H+2.4,'c8a890','d8a860')
def arcade(b,r):
    x0,x1,z0,z1=5.6,17.,-17.8,.4;H=4.9;cx,cz=(x0+x1)/2,(z0+z1)/2;L=z1-z0
    hall(b,x0,x1,z0,z1,G,H,'corrugated','2c3048','paint','1c1c34',dict(e=[(3.2,4.4,.40,2.9,'r'),(9.1,4.0,0,3.3,'r'),(15.0,4.4,.40,2.9,'r')],w=[(9.1,1.8,0,2.6,'r')],s=[(5.7,3.,.9,1.8,'r')]))
    for u in(3.2,15.): pane(b,x1-.15,G+.4,z0+u,4.4,2.9,90,'c0c4d0',3)
    pane(b,x0+5.7,G+.9,z1-.15,3.,1.8,0,'c0c4d0',2);frame(b,x1-.15,z0+9.1,4.0,3.3,90,'brushed','d0d4e0');frame(b,x0+.15,z0+9.1,1.8,2.6,90,'brushed','d0d4e0')
    with b.at((x1,0,cz),(0,90,0)): # the front: a lit canopy, a sign you can read from the monorail
        b.box((0,3.86,.75),(L-.6,.36,1.6),'brushed','30344a',.05);[b.box((0,3.66+.0*q,1.52-.02*q),(L-.8,.05,.05),'paint',NEON[q],emit=2.4) for q in(1,)];[b.box((-L/2+.8+.62*i,3.67,.75),(.16,.03,1.2),'paint',['fff0d0','ffd070'][i%2],emit=1.8) for i in range(int((L-1.2)/.62))]
        b.box((0,5.9,.28),(L-3.,2.2,.4),'brushed','20243a',.06);[b.box((0,5.9+q*1.03,.50),(L-3.2,.07,.06),'paint',NEON[(q+1)//2],emit=2.6) for q in(-1,1)];[glyph(b,(-L/2+3.0+1.86*i,5.9,.52),0,1.30,NEON[(i*2+1)%6],970+i,2.5) for i in range(7)]
        for i in range(12): b.box((-L/2+2.+.36*i*4,4.55,.22),(.30,.30,.05),'paint',NEON[i%6],emit=1.9)
    with b.indoor():
        with b.collide(): b.box((cx,(G+FL)/2-.03,cz),(x1-x0-.5,.14,L-.5),'fabric','241c40')
        for i in range(150): x,z=x0+.6+(x1-x0-1.2)*r.random(),z0+.6+(L-1.2)*r.random();glyph(b,(x,z,-FL-.105),0,.34,NEON[r.integers(6)],r.integers(900),.22) if 0 else b.box((x,FL+.010,z),((.34,.012,.05) if i%3 else (.16,.012,.16)),'paint',NEON[i%6],emit=.35)
        b.box((cx,H-.10,cz),(x1-x0-.5,.08,L-.5),'paint','12121e')
        for i in range(6): z=z0+1.7+3.*i;[b.box((cx,H-.20,z+q*.10),(x1-x0-.9,.05,.05),'paint',NEON[(i+q)%6],emit=2.2) for q in(0,1)]
        [b.box((X,2.9,cz),(.05,.06,L-.8),'paint',NEON[4],emit=1.8) for X in(x0+.37,)]
        def cab(x,z,yaw,k,wide=False):
            """an upright cabinet, player at local +z"""
            w=1.05 if wide else .70;c=['2c2c3c','5a2c6a','1c4a6a','7a2430','246048','8a5a1c'][k%6];n=NEON[(k*5+1)%6]
            with b.at((x,FL,z),(0,yaw,0)):
                P=[(-.40,0),(.34,0),(.34,.92),(.46,1.00),(.14,1.12),(.02,1.62),(.30,1.74),(.30,1.98),(-.40,1.98)]
                for s_ in(-1,1): # sides in three convex pieces, turned to face out
                    with b.at((s_*(w/2),0,0),(0,-90,0)): [b.extr(p,.04,'paint',c) for p in([(-.40,0),(.34,0),(.34,.92),(.14,1.12),(-.40,1.12)],[(-.40,1.12),(.14,1.12),(.02,1.62),(-.40,1.62)],[(-.40,1.62),(.02,1.62),(.30,1.74),(.30,1.98),(-.40,1.98)])];b.box((0,.55,-s_*.022),(.40,.10,.004),'paint',n,emit=.5) ;b.box((-.08,.80,-s_*.022),(.26,.08,.004),'paint',NEON[(k+3)%6],emit=.4)
                b.box((0,.46,.0),(w-.04,.92,.66),'paint',hexc(c)*.8);b.box((0,.55,.335),(.34,.40,.02),'brushed','8a8e98',.01);[b.box((q*.07,.62,.35),(.03,.10,.01),'paint','ff4040',emit=1.4) for q in(-1,1)]
                with b.at((0,.985,.30),(15,0,0)): b.box((0,0,0),(w-.02,.05,.40),'paint','18181f',.01);[(b.cyl((q*w*.26,.02,.02),(q*w*.26,.12,.02),.010,.010,'brushed','d0d0d0',4),b.rock((q*w*.26,.14,.02),(.028,.028,.028),'paint',NEON[(k+q)%6],1,0,2,0)) for q in((-1,1) if wide else (-1,))];[b.lathe([(.022,0),(.02,.012)],'paint',NEON[(k+j)%6],7,(w*(.06 if not wide else -.08)+.065*(j%3),.026,-.03+.07*(j//3)),emit=1.) for j in range(6)]
                with b.at((0,1.38,.045),(-13.5,0,0)): # the screen: a small bright game, no two alike
                    b.box((0,0,-.02),(w-.04,.54,.03),'paint','0c0c14');W=w-.16;b.box((0,0,.0),(W,.44,.012),'paint',['14204a','2a1040','0c3040','301418'][k%4],emit=1.1);q=k%4
                    if q==0: [b.box((-W*.4+W*.8*r.random(),-.14+.32*r.random(),.008),(.028,.028,.004),'paint',NEON[r.integers(6)],emit=2.4) for _ in range(16)];b.box((0,-.18,.008),(.08,.022,.004),'paint','ffffff',emit=2.4)
                    elif q==1: [b.box((0,-.20+.030*j+.004*j*j,.008),(W,.005,.003),'paint','ff50a0',emit=2.2) for j in range(7)];b.rock((0,.09,.008),(.10,.10,.004),'paint','ffc040',2,0,2,0,emit=2.2)
                    elif q==2: [b.box((-W*.42+W*.105*i,-.20+.045*j,.008),(W*.09,.038,.004),'paint',NEON[(i*j+i)%6],emit=1.9) for i in range(9) for j in range(int(r.integers(1,7)))]
                    else: [b.box((s_*W*.24,-.05+.05*j,.008),(.05+.05*(j%2),.045,.004),'paint',['40e0ff','ff7040'][s_>0],emit=2.2) for s_ in(-1,1) for j in range(4)];[b.box((s_*W*.25,.18,.008),(W*.4,.024,.004),'paint','8cff70',emit=2.2) for s_ in(-1,1)]
                b.box((0,1.86,.29),(w-.02,.22,.03),'paint',n,emit=1.7);[glyph(b,(-.20+.2*i,1.86,.31),0,.13,'14141c',990+k*3+i,0) for i in range(3)];b.box((0,1.0,-.39),(w-.02,1.96,.03),'paint',hexc(c)*.7)
                b.colbox((0,1.,-.03),(w,2.,.76));b.mark('play'+'ABCD'[k%4]+'nesw'[int(yaw//90)%4],(0,1.38,.045))
        k=0
        for i in range(8): # along the back wall, with a gap at the yard door
            z=z0+1.25+.98*i+(2.6 if i>=6 else 0)+(0 if i<6 else .6);cab(x0+.85,z,90,k);k+=1
        for i in range(6): cab(x0+.85+0,z0+11.1+0.98*i,90,k) if i>1 else None;k+=1
        for i in range(8): cab(x0+2.4+1.05*i,z0+.85,0,k);k+=1
        for s_ in(-1,1): [cab(cx+.4+s_*.50,z0+4.3+1.0*i,90*s_,k+i+4*s_+4) for i in range(4)]
        [cab(cx+.4+s_*.50,z0+12.4+1.25*i,90*s_,k+i+9+s_,True) for s_ in(-1,1) for i in range(3)]
        for i in range(3): # claw machines in the window, full of soft things
            X,Z=x1-1.15,z0+2.0+1.35*i
            with b.at((X,FL,Z),(0,-90,0)):
                c=['ff70a0','60c8ff','ffd050'][i];b.box((0,.42,0),(1.1,.84,1.0),'paint',c,.04);b.box((0,2.08,0),(1.1,.28,1.0),'paint',c,.04,emit=.7);[b.box((q*.51,1.39,e*.46),(.06,1.12,.06),'brushed','e8e8f0') for q in(-1,1) for e in(-1,1)];[b.box((0,1.39,q*.48),(1.0,1.1,.015),'glassdark','d8f0ff',kind='g') for q in(-1,1)];[b.box((q*.53,1.39,0),(.015,1.1,.92),'glassdark','d8f0ff',kind='g') for q in(-1,1)]
                for j in range(46): p=(-.42+.84*r.random(),.90+.24*r.random()*r.random(),-.36+.72*r.random());t=['ff9ab8','8ad0ff','ffe080','b0f0a0','d0a0ff','ffffff','f0b080'][r.integers(7)];R=.075+.03*r.random();b.rock(p,(R,R*.95,R),'fabric',t,2,0,3,0,smooth=True);[b.rock((p[0]+q*R*.6,p[1]+R*.85,p[2]),(R*.34,R*.40,R*.2),'fabric',t,1,0,2,0) for q in(-1,1)]
                b.cyl((.1,1.94,.05),(.1,1.62,.05),.012,.012,'brushed','d0d0d8',4);[b.loft([((.1,1.62,.05),.012,.012),((.1+.10*np.cos(a),1.54,.05+.10*np.sin(a)),.012,.012),((.1+.05*np.cos(a),1.42,.05+.05*np.sin(a)),.008,.008)],'brushed','e8e8f0',4) for a in(0,2.1,4.2)];b.box((0,2.09,.51),(.9,.18,.01),'paint','ffffff',emit=1.5);[glyph(b,(-.24+.24*q,2.09,.52),0,.13,'c03060',1100+i*3+q,0) for q in range(3)];b.box((-.25,.80,.52),(.34,.05,.14),'paint','18181f');b.colbox((0,1.1,0),(1.1,2.2,1.))
        # the dance floor by the other window: a stage of lit squares
        X,Z=x1-2.2,z1-3.1
        with b.collide(): b.box((X,FL+.10,Z),(2.6,.20,2.2),'brushed','30344a',.02)
        for i in range(3):
            for j in range(3):
                for q in(-1,1): b.box((X+.38*(j-1),FL+.206,Z+q*.55-.0+.32*(i-1)*.98),(.34,.012,.28),'paint',NEON[(i+j*2+(q>0)*3)%6] if (i+j)%2 else '20243a',emit=1.2 if (i+j)%2 else .1)
        b.box((X-1.55,FL+1.2,Z),(.30,2.4,2.2),'paint','2c1c4a',.04);b.colbox((X-1.55,FL+1.2,Z),(.3,2.4,2.2));b.box((X-1.39,FL+1.75,Z),(.02,.95,1.7),'paint','30104a',emit=1.);[b.box((X-1.375,FL+1.40+.09*(j%8),Z-.7+.2*(j%8)),(.012,.10,.10),'paint',NEON[j%6],emit=2.4) for j in range(16)];[b.rock((X-1.36,FL+.7,Z+q*.75),(.05,.26,.26),'leather','18181f',2,0,2,0) for q in(-1,1)]
        # change booth and prizes
        b.box((cx+3.3,FL+.55,z0+9.1-2.6),(1.8,1.1,.7),'paint','ffb040',.04) if 0 else None;b.box((x0+3.9,FL+.55,z1-1.8),(3.6,1.1,.6),'paint','3a2c6a',.04);b.box((x0+3.9,FL+1.12,z1-1.8),(3.8,.05,.75),'brushed','c0c4d0',.01);b.colbox((x0+3.9,FL+.6,z1-1.8),(3.6,1.2,.6));b.box((x0+3.9,FL+.55,z1-2.12),(3.3,.5,.02),'paint',NEON[1],emit=1.1);[b.box((x0+2.2,1.5+.5*q,z1-.50),(3.,.03,.3),'glassdark','a0c0ff') for q in range(3)]
        for j in range(24): p=(x0+.85+.38*(j%8),1.60+.5*(j//8),z1-.50);t=['ff9ab8','8ad0ff','ffe080','b0f0a0','d0a0ff'][j%5];b.rock(p,(.11,.12,.10),'fabric',t,2,0,3,0,smooth=True);b.rock((p[0],p[1]+.15,p[2]),(.085,.08,.08),'fabric',t,2,0,3,0,smooth=True);[b.rock((p[0]+q*.06,p[1]+.225,p[2]),(.028,.04,.02),'fabric',t,1,0,2,0) for q in(-1,1)]
        b.mark('shop',(cx+3.,3.6,z0+5.));b.mark('shop',(cx,3.6,z0+13.));b.mark('neon',(x1+1.4,3.,cz)) if 0 else None
    with b.at((cx,0,cz)): b.box((0,H+.2,0),(x1-x0+.1,.4,L+.1),'concrete','70748a',.05);b.colbox((0,H+.2,0),(x1-x0,.4,L));roofkit(b,H+.4,x1-x0-2,L-2,7);[b.box((s_*((x1-x0)/2-.1),H+.7,0),(.2,.7,L),'corrugated','2c3048') for s_ in(-1,1)];[b.box((0,H+.7,s_*(L/2-.1)),(x1-x0,.7,.2),'corrugated','2c3048') for s_ in(-1,1)]
    massing(b,x0,x1,z0,z1,H+.8,'50587a','a050c0')
def glasshouse(b,r):
    """white iron and glass at the back of the yard; coffee under the palms"""
    x0,x1,z0,z1=-17.4,-4.2,-17.4,-6.;H=3.3;R=5.9;cx,cz=(x0+x1)/2,(z0+z1)/2;W='e8ece4';nx=9;nz=8;sx=(x1-x0)/nx;sz=(z1-z0)/nz;door=4
    def bay(x,z,w,yaw,open_=False):
        with b.at((x,0,z),(0,yaw,0)):
            if not open_: b.box((0,.42,0),(w,.60,.22),BR,'d8c8b8');b.box((0,.74,0),(w,.07,.30),ST,'e0d8c8',.01);b.box((0,2.0,0),(w-.05,2.5,.015),'glassdark','d0f0f0',kind='g');b.box((0,1.55,0),(w,.035,.05),'brushed',W);b.box((0,2.55,0),(w,.035,.05),'brushed',W);b.colbox((0,1.7,0),(w,3.2,.14))
            b.loft([((np.cos(a)*w*.47,2.72+np.sin(a)*.46,0),.02,.02) for a in np.linspace(0,np.pi,9)],'brushed',W,4);b.cyl((-w/2,0,0),(-w/2,H,0),.055,.045,'brushed',W,7);b.box((0,H,0),(w,.12,.16),'brushed',W)
    for i in range(nx): bay(x0+sx*(i+.5),z1,sx,0,i==door);bay(x0+sx*(i+.5),z0,sx,180)
    for i in range(nz): bay(x1,z0+sz*(i+.5),sz,90,i==5);bay(x0,z0+sz*(i+.5),sz,-90)
    # a hipped roof of glass with a lantern on top
    h0,h1=H,R;ix,iz=3.6,3.2;A=[(x0,z1),(x1,z1),(x1,z0),(x0,z0)];B_=[(x0+ix,z1-iz-1.4),(x1-ix,z1-iz-1.4),(x1-ix,z0+iz+1.4),(x0+ix,z0+iz+1.4)]
    for i in range(4):
        a,c,d_,e=np.array((*A[i],h0)),np.array((*A[(i+1)%4],h0)),np.array((*B_[(i+1)%4],h1)),np.array((*B_[i],h1));f=lambda u,v:(lambda q:(q[0],q[2],q[1]))((a+(c-a)*u)*(1-v)+(e+(d_-e)*u)*v);b.poly([f(0,0),f(1,0),f(1,1),f(0,1)],[(0,1,2,3)],'glassdark','d0f0f0',kind='g',orient=False);b.poly([f(0,0),f(1,0),f(1,1),f(0,1)],[(3,2,1,0)],'glassdark','d0f0f0',kind='g',orient=False)
        n=nx if i%2==0 else nz;[b.cyl(f(j/n,0),f(j/n,1),.03,.025,'brushed',W,4) for j in range(n+1)];[b.cyl(f(0,v),f(1,v),.02,.02,'brushed',W,4) for v in(.34,.67,1.)]
    lx,lz=(B_[1][0]-B_[0][0]),abs(B_[0][1]-B_[2][1]);b.box((cx,R+.35,cz),(lx,.6,lz),'glassdark','d0f0f0',kind='g');b.poly([(cx-lx/2-.15,R+.7,cz-lz/2-.15),(cx+lx/2+.15,R+.7,cz-lz/2-.15),(cx+lx/2+.15,R+.7,cz+lz/2+.15),(cx-lx/2-.15,R+.7,cz+lz/2+.15),(cx-lx/2+.5,R+1.4,cz),(cx+lx/2-.5,R+1.4,cz)],[(0,1,5,4),(3,2,5,4),(0,3,4),(1,2,5)],'brushed','7a9a90');[b.lathe([(.08,0),(.10,.08),(.03,.2),(.01,.6)],'gold','ffffff',7,(cx+q*(lx/2-.5),R+1.4,cz)) for q in(-1,1)];b.colbox((cx,H+1.4,cz),(x1-x0-3.4,2.4,z1-z0-3.4))
    with b.collide(): b.box((cx,(G+FL)/2-.03,cz),(x1-x0,.14,z1-z0),'tile','e8e4d8')
    with b.indoor():
        [b.box((x0+.6+.6*i,FL+.008,z0+.6+.6*j),(.42,.012,.42),'tile','3a5a54',0) for i in range(21) for j in range(18) if (i+j)%2==0]
        # planting along the glass, thick in the corners
        PL=['bigleaf','fern','bigleaf','flower'];TN=['4a7038','6a8a48','3a6040','e8b8a8','5a8050']
        for i in range(26):
            s_=i%4;u=r.random();p=[(x0+.7,z0+.6+(z1-z0-1.4)*u),(x0+1.+(x1-x0-2.)*u,z0+.75),(x1-.7,z0+.6+4.8*u),(x0+.8+3.4*u,z1-.75)][s_];pot(b,p[0],FL,p[1],1.1+1.0*r.random(),['b06a48','8a8a80','3a5a6a','c8bca0'][i%4],[PL[(i+j)%4] for j in range(3)],[TN[(i+j)%5] for j in range(5)],11,seed=40+i)
        for x,z,h in((x0+2.0,z0+2.0,3.9),(x1-1.9,z0+2.0,4.2),(x0+2.0,z1-2.4,3.4)): # palms in tubs
            b.lathe([(.42,0),(.50,.55),(.52,.60),(.46,.60),(.44,.50),(.01,.49)],WD,hexc('8a6444')*1.6,12,(x,FL,z));b.colbox((x,FL+.4,z),(.8,.9,.8));b.loft([((x+.03*np.sin(q*2.),FL+.4+h*q*.86,z),.09-.03*q,.09-.03*q) for q in np.linspace(0,1,7)],'junglebark','b09a80',7)
            for j in range(15): a=j*2.4;t=.35+.75*(j%5)/5;b.card((x,FL+.4+h*.86,z),(np.cos(a)*(.5+t),.75-.5*t,np.sin(a)*(.5+t)),(-np.sin(a),0,np.cos(a)),1.1,2.0,'bigleaf' if j%3 else 'fern',TN[j%3],(0,1,0),1.,.08,.5,3)
        for i in range(9): # baskets hung from the ribs
            x=x0+2.4+(i%5)*2.3;z=z0+3.2+(i//5)*4.6;b.cyl((x,H+1.1,z),(x,H-.25,z),.008,.008,'brushed',IR,3);b.lathe([(.05,-.62),(.20,-.50),(.25,-.36),(.22,-.36)],WD,'8a6a48',9,(x,H,z));[b.card((x+.12*np.cos(a),H-.40,z+.12*np.sin(a)),(np.cos(a)*.9,-.55 if k_%2 else .5,np.sin(a)*.9),(-np.sin(a),0,np.cos(a)),.50,.62,['fern','fern','flower'][k_%3],TN[(k_+i)%5],(0,1,.2),1.,.1) for k_,a in enumerate(np.arange(18)*.349)]
        # the counter
        X,Z=x1-3.0,z0+1.9;b.box((X-1.6,FL+.52,Z+1.0),(3.8,1.04,.66),WD,hexc('3a6a5c')*1.6,.03);[b.box((X-3.1+.62*i,FL+.52,Z+1.345),(.50,.74,.02),WD,hexc('4a7e6c')*1.7,.01) for i in range(6)];b.box((X-1.6,FL+1.07,Z+1.0),(4.0,.06,.82),'marble','f0ece4',.02);b.colbox((X-1.6,FL+.55,Z+1.0),(3.8,1.1,.7))
        b.box((X-.6,FL+1.36,Z+.95),(.95,.42,.52),'brushed','d8dce0',.05);b.box((X-.6,FL+1.66,Z+.95),(1.0,.05,.56),'gold','ffffff',.01);[b.cyl((X-.85+.5*q,FL+1.34,Z+1.24),(X-.85+.5*q,FL+1.22,Z+1.26),.03,.02,'brushed','a0a4a8',6) for q in(0,1)];[cup(b,X-1.0+.11*i,FL+1.69,Z+.85+.12*(i%2)) for i in range(8)]
        b.box((X-2.5,FL+1.30,Z+1.0),(1.3,.42,.5),'glassdark','d8f0f0',kind='g');[b.box((X-2.5+q*.64,FL+1.30,Z+1.0+e*.24),(.025,.42,.025),'gold','ffffff') for q in(-1,1) for e in(-1,1)]
        for j in range(8): b.lathe([(.055,0),(.075,.04),(.05,.09),(.001,.10)],'paint',['c88844','5a3020','f0c8d0','e8d8a0'][j%4],8,(X-3.0+.14*j,FL+1.10+.17*(j%2),Z+.95+.1*(j%2)))
        # tables, some taken
        for i,(x,z,c) in enumerate(((x0+4.4,z1-1.9,2),(x0+3.9,z0+5.0,3),(cx+.2,cz+.2,3),(x1-2.0,z1-2.0,2),(cx+2.9,cz+.9,2),(x0+5.0,z0+2.8,2))):
            rtable(b,x,z,.40,'f0ece4');cup(b,x+.12,FL+.74,z-.1);i%2 and cup(b,x-.14,FL+.74,z+.1,'d8a890');b.lathe([(.04,0),(.05,.08),(.02,.13)],'glassdark','a0c8b8',7,(x-.02,FL+.74,z+.02));b.card((x-.02,FL+.84,z+.02),(0,1,0),(1,0,0),.18,.22,'flower','f0c0b0',(0,1,.2),1.,.02);[chair(b,x+.72*np.cos(a),z+.72*np.sin(a),np.degrees(np.arctan2(-np.cos(a),-np.sin(a))),'e0e8dc',W) for a in np.arange(c)*2*np.pi/c+.5+i]
        [lampshade(b,(x0+2.8+2.6*i,3.0,cz+(-1.5 if i%2 else 1.6)),2.2,'d8b060',.26,2,2.6) for i in range(5)]
        for j in range(3): b.loft([((x0+.4,3.15,z0+2.+3.6*j),.012,.012),((cx,2.95,z0+2.6+3.4*j),.012,.012),((x1-.4,3.15,z0+2.+3.6*j),.012,.012)],'leather','2a2c2c',3);[b.rock((x0+.4+(x1-x0-.8)*(q+.5)/14,3.10-.17*np.sin((q+.5)/14*np.pi),z0+2.0+3.6*j+.6*np.sin((q+.5)/14*np.pi)*(1-j*.33)),(.045,.055,.045),'paint','ffd890',1,0,2,0,emit=2.4) for q in range(14)]
        b.mark('warm',(cx-2.,3.2,cz));b.mark('home',(x1-3.,3.1,z0+3.6))
    with b.far(): b.box((cx,1.7,cz),(x1-x0,3.2,z1-z0),'glassdark','6a8a84');b.lathe([(8.2,H),(3.2,R),(.1,R+1.2)],'glassdark','8ab0a8',4,(cx,0,cz),smooth=False,phase=.785)
def lot_rooms():
    b=B(440);r=b.r;ground(b,'cobble','c0bcb4');noodle(b,r);bookshop(b,r);arcade(b,r);glasshouse(b,r)
    # the way in from the street, under a gate of lanterns
    xa,xb=-7.2,-2.2;b.box(((xa+xb)/2,3.7,16.7),(xb-xa,.5,.5),WD,hexc('4a2c1c')*1.6,.03);b.box(((xa+xb)/2,4.15,16.7),(xb-xa+.4,.18,.9),'slate','8a8a90',.03);[glyph(b,((xa+xb)/2-1.2+.8*i,3.7,16.97),0,.36,'ffd890',1200+i,1.) for i in range(4)];b.colbox(((xa+xb)/2,3.9,16.7),(xb-xa,.9,.5))
    with b.detail():
        for j in range(4): z=14.8-3.4*j;b.cyl((xa,3.9,z),(xb,3.9,z),.01,.01,'leather','20242a',3);[lampshade(b,(xa+.9+1.05*i,3.15-.12*(i%2),z),.7,['e04a2c','e8a040','f0e0c0'][(i+j)%3],.20,1,2.6) for i in range(4)]
        for j in range(5): # strings of bulbs over the yard
            P=[np.array((-17.5,4.0,-4.6+2.2*j)),np.array((5.4,4.1,-3.6+1.9*j))];f=lambda u:tuple(P[0]+(P[1]-P[0])*u-np.array([0,1.0*np.sin(u*np.pi),0]));b.loft([(f(u),.010,.010) for u in np.linspace(0,1,11)],'leather','20242a',3);[b.rock(np.array(f((q+.5)/22))-[0,.06,0],(.045,.06,.045),'paint',['ffd890','ffe8c0'][q%2],1,0,2,0,emit=2.5) for q in range(22)]
        # benches, planters and a tree's stone ring (the tree itself is planted by layout.py)
        b.lathe([(1.7,0),(1.75,.42),(1.65,.50),(1.35,.50),(1.32,.36),(.01,.40)],ST,'c8c0b0',18,(-7.,G,.4));b.lathe([(1.30,.42),(.01,.46)],'dirt','8a7a60',14,(-7.,G,.4));b.colbox((-7.,G+.25,.4),(2.6,.5,2.6))
        for x,z,yaw in((-13.5,2.6,0),(-13.5,-2.6,180),(0.2,1.6,-20)):
            with b.at((x,G,z),(0,yaw,0)): b.box((0,.74,0),(1.9,.06,.80),WD,hexc('a07850')*1.6,.02);[b.box((q*.75,.37,0),(.08,.74,.70),WD,hexc('6a4a34')*1.5) for q in(-1,1)];[(b.box((0,.44,q*.72),(1.9,.05,.30),WD,hexc('a07850')*1.6,.01),b.box((-.7,.22,q*.72),(.06,.44,.26),WD,hexc('6a4a34')*1.5),b.box((.7,.22,q*.72),(.06,.44,.26),WD,hexc('6a4a34')*1.5),b.colbox((0,.24,q*.72),(1.9,.48,.30))) for q in(-1,1)];b.colbox((0,.4,0),(1.9,.8,.8));bowl(b,-.4,.77,.1,'2c4a5c','c87838');cup(b,.3,.77,-.1);cup(b,.6,.77,.15,'d8a890')
        for i in range(8): x,z=[(-17.3,4.9),(-15.2,5.7),(-8.2,5.7),(-2.9,3.6),(4.9,-2.5),(4.9,-6.),(-3.4,-7.2),(-3.4,-12.)][i];pot(b,x,G,z,1.5+.5*r.random(),['b06a48','3a5a6a','c8bca0'][i%3],['fern','flower','bigleaf'],['5a7a40','e8c0a8','4a7038'],10,seed=80+i)
        [bike(b,2.6+.7*i,-15.5,90+r.normal()*6,['8a2c2c','2c5a6a','c8a040'][i%3]) for i in range(3)];bins(b,1.,-17.,0,2);[b.box((-1.5+.0*q,.4+.52*q,-16.8),(.8,.5,.6),WD,'a08058',.02) for q in range(2)]
    for p,s_ in(((-18.,1.3,-.2),(.32,2.4,12.8)),((.7,1.3,-18.),(9.6,2.4,.32))): b.box(p,s_,BR,'b8a090');b.box((p[0],2.55,p[2]),(s_[0]+.12,.12,s_[2]+.12),ST,'c8c0b0',.02);b.colbox(p,s_)
    b.mark('warm',(-7.,3.6,1.));b.mark('home',(2.4,3.4,-10.));b.save('lot_rooms',5,12,split=9.)
if __name__=='__main__': run([lot_rooms])
