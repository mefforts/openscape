"""Vantage City + Larkspur suburb. Original signage glyphs; every grocery item is an object."""
from kit import *
CC='concrete';NE=['ff3a8c','30d8ff','ffb030','8a5aff','40ffa0','ff5a30'];WDX=[3.4,2.2,5.,1.6,3.0]
def glyph(b,p,yaw,s,c,seed,em=2.6):
    """a letter from the city's own script: strokes on a 3x4 grid"""
    r=np.random.default_rng(seed);P=[(x*.5-.5,y*.5-.75) for y in range(4) for x in range(3)]
    E=[(0,1),(1,2),(3,4),(4,5),(6,7),(7,8),(9,10),(10,11),(0,3),(3,6),(6,9),(2,5),(5,8),(8,11),(1,4),(4,7),(7,10)]
    with b.at(p,(0,yaw,0)):
        for i in r.choice(len(E),6,replace=False): a,c_=P[E[i][0]],P[E[i][1]];x0,x1=sorted((a[0],c_[0]));y0,y1=sorted((a[1],c_[1]));b.box(((x0+x1)/2*s,(y0+y1)/2*s,0),((x1-x0+.13)*s,(y1-y0+.13)*s,.10),'paint',c,emit=em)
def sign(b,p,yaw,n,s,c,seed,vert=False,back='1c2030',two=False):
    with b.at(p,(0,yaw,0)):
        w,h=(s*1.5,s*2.0*n+.3) if vert else (s*1.35*n+.4,s*2.1);t=.30 if two else .12;zc=-.14 if two else -.08;b.box((0,0,-.14),(w,h,.16),'brushed',back,.03)
        for sg in(-1,1): b.box((0,sg*h/2,zc),(w,.07,t),'paint',c,emit=2.2);b.box((sg*w/2,0,zc),(.07,h,t),'paint',c,emit=2.2)
        for f in(0,1) if two else (0,):
            with b.at((0,0,-.28*f),(0,180*f,0)): [glyph(b,(0,h/2-.15-s*2.0*(i+.5),.0) if vert else (-w/2+.2+s*1.35*(i+.5),0,0),0,s,c,seed*31+i) for i in range(n)]
def board(b,p,yaw,n,s,fg,bg,seed,vert=False,two=False,em=.22,fr='6a5a40'):
    """a painted board: no tubes, lettered by hand"""
    with b.at(p,(0,yaw,0)):
        w,h=(s*1.6,s*2.05*n+.3) if vert else (s*1.42*n+.5,s*2.2);b.box((0,0,-.10),(w,h,.12),'planks',hexc(bg)*1.1,.02);b.box((0,0,-.10),(w+.14,h+.14,.07),'paint',fr,.02)
        for f in(0,1) if two else (0,):
            with b.at((0,0,-.20*f),(0,180*f,0)): [glyph(b,(0,h/2-.15-s*2.05*(i+.5),-.02) if vert else (-w/2+.25+s*1.42*(i+.5),0,-.02),0,s,fg,seed*31+i,em) for i in range(n)]
def roundel(b,p,yaw,R,c,seed,lit=1.5,bg='f0e8d8'):
    """a disc on a bracket, a letter on either face"""
    with b.at(p,(0,yaw,0)):
        P=[(np.cos(a)*R,np.sin(a)*R) for a in np.arange(14)*np.pi/7]
        for z,f in((.07,1),(-.07,-1)): b.poly([(x*f,y,z) for x,y in P],[tuple(range(14))],'paint',bg,emit=lit*.35,orient=False)
        b.loft([((x,y,0),.05,.10) for x,y in P+P[:2]],'brushed',c,4,smooth=False)
        for f in(0,1):
            with b.at((0,0,0),(0,180*f,0)): glyph(b,(0,0,.09),0,R*.85,c,seed,.3)
def fbox(b,c,z,style,seed,tint): b.box(c,z,style,tint,kind='f',emit=seed)
def fsnap(w,st): return max(2,round(w/WDX[st]/2)*2)*WDX[st]
def roofkit(b,y,w,d,seed):
    r=np.random.default_rng(seed)
    for i in range(int(3+w*d/90)):
        x,z=(r.random(2)-.5)*np.array([w-4,d-4]);k=r.integers(5);a=int(r.integers(4))*90
        with b.at((x,y,z),(0,a,0)):
            if k==0: b.box((0,.8,0),(2.4,1.6,1.8),'brushed','c8ccd0',.06);b.lathe([(.62,0),(.62,.16),(.5,.17)],'brushed','50545c',10,(0,1.6,0));[b.box((0,.35+.22*j,.92),(2,.08,.06),'brushed','70747c') for j in range(5)]
            elif k==1: b.lathe([(1.3,1.2),(1.3,3.8),(.1,4.6)],WD_ if 0 else 'planks','a88860',10);[b.cyl((sx*.9,0,sz*.9),(sx*.9,1.3,sz*.9),.07,.07,'brushed','50545c',5) for sx in(-1,1) for sz in(-1,1)]
            elif k==2: b.cyl((0,0,0),(0,7,0),.06,.03,'brushed','888c94',4);b.rock((0,7.1,0),(.13,.13,.13),'paint','ff3030',1,0,2,0,emit=3.);[b.cyl((-1+.1*j,2+j,0),(1-.1*j,2+j,0),.025,.025,'brushed','888c94',3) for j in range(4)]
            elif k==3: b.cyl((-2,.35,0),(2,.35,0),.22,.22,'brushed','b87848',7);b.cyl((2,.35,0),(2,-.1,0),.22,.22,'brushed','b87848',7);b.cyl((-2,.35,0),(-2,1.7,0),.22,.22,'brushed','b87848',7);b.lathe([(.35,0),(.4,.14),(.02,.4)],'brushed','808488',8,(-2,1.7,0))
            else: b.box((0,1.4,0),(3,2.8,2.6),CC,'ffffff',.06);b.box((0,1.1,1.32),(1,2.1,.06),'paint','9a3a30',.02);b.box((0,2.4,1.4),(.3,.16,.2),'paint','ffd890',emit=2.5)
PAL=['d8404a','3a5ac8','e8c040','e8e8f0','2a8a6a','8a4aa8','d87838','40404c']
def stock(b,k,w,seed,r,c,ch,cols):
    if k==0: # apothecary: walls of coloured bottles
        for X in cols:
            b.box((X,1.45,-2.32),(1.0,2.6,.06),'planks','4a3020');[b.box((X+s*.49,1.45,-2.1),(.05,2.6,.46),'planks','5a3a26') for s in(-1,1)]
            for lv in range(5):
                b.box((X,.42+.50*lv,-2.1),(.98,.04,.44),'planks','6a4630')
                for q in range(5): f=.7+.6*r.random();b.lathe([(.05*f,0),(.085*f,.03),(.075*f,.20*f),(.028,.27*f),(.03,.33*f)],'paint',ch(NE+['e8f0d8','2c5a3a']),5,(X-.37+q*.185,.44+.50*lv,-2.08),emit=.30)
    elif k==1: # tailor: dressed forms on plinths, bolts of cloth behind
        for n_,X in enumerate(cols):
            [b.cyl((X-.45,.45+.24*q,-2.2),(X+.45,.45+.24*q,-2.2),.10,.10,'fabric',ch(PAL),7) for q in range(9)]
            if n_%2==0:
                t=ch(PAL);b.lathe([(.32,0),(.30,.10),(.04,.12),(.04,.85)],'brushed','a0a8b4',9,(X,.2,-1.15));tw=r.normal()*.05;b.loft([((X,.62,-1.15),.30,.24),((X,1.02,-1.15),.17,.13),((X,1.22,-1.15),.13,.10),((X+tw,1.50,-1.15),.20,.13),((X+tw,1.62,-1.15),.17,.09),((X+tw,1.68,-1.15),.055,.05),((X+tw,1.78,-1.15),.05,.05)],'fabric',t,9);b.rock((X+tw,1.90,-1.15),(.085,.12,.10),'plaster','f0ece8',1,0,2,0,smooth=True)
                [b.loft([((X+tw+s*.17,1.58,-1.15),.055,.055),((X+tw+s*.26,1.26,-1.12),.045,.045),((X+tw+s*(.16 if n_%4 else .28),1.0,-1.02),.03,.03)],'fabric',t,6) for s in(-1,1)]
    elif k==2: # bakery
        for X in cols:
            b.box((X,.62,-1.35),(1.0,.84,.60),'planks','8a5a36',.02);b.box((X,1.07,-1.35),(1.02,.05,.66),'plaster','f0e4d0',.01)
            [b.box((X,1.35+.42*q,-2.15),(1.0,.04,.42),'planks','a87850') for q in range(4)]
            for q in range(4):
                kind=r.integers(3)
                for o in range(4 if kind else 2): p=(X-.36+(.24 if kind else .44)*o,1.37+.42*q,-2.12);b.rock((p[0]+(0 if kind else .08),p[1]+.07,p[2]),((.10,.08,.12) if kind else (.20,.09,.10)),'leather',ch(['c88a48','a8683a','e0b070','8a5230']),1,.08,2,2,smooth=True)
            [b.rock((X-.33+.22*o,1.13,-1.32),(.085,.06,.085),'leather',ch(['d89a58','f0c890','c87050','f4d8e0']),1,.05,2,2,smooth=True) for o in range(4)]
    elif k==3: # screens
        for X in cols:
            for q,(hh,ww) in enumerate(((.52,.86),(.62,.94),(.44,.70))):
                y=[.72,1.45,2.20][q];b.box((X,y,-2.2),(ww,hh,.10),'glassdark','ffffff',.02);cc=ch(NE);b.box((X,y,-2.14),(ww-.08,hh-.08,.01),'paint',cc,emit=.55);b.box((X+.1*ww*r.normal(),y-.10,-2.13),(ww*.5,hh*.26,.01),'paint','fff4d8',emit=.9);b.rock((X-.2*ww,y+.08,-2.13),(.08,.08,.012),'paint','fffaf0',1,0,2,0,emit=1.2)
            b.box((X,.55,-1.2),(.8,.7,.45),'paint','e8eaf0',.03);b.box((X,.94,-1.2),(.36,.05,.24),'glassdark','ffffff',.01);b.box((X+.05,1.06,-1.24),(.24,.17,.02),'paint',ch(NE),emit=.8)
    elif k==4: # arcade
        for X in cols:
            cc,c2=ch(PAL),ch(NE)
            with b.at((X,.2,-1.75),(0,r.normal()*5,0)):
                b.poly([(s*.36,y_,z_) for s in(-1,1) for y_,z_ in((0,-.38),(0,.34),(.92,.40),(1.02,.16),(1.62,.02),(1.72,.28),(1.98,.28),(1.98,-.38))],[(0,1,2,3,4,5,6,7),(8,9,10,11,12,13,14,15)]+[(q,(q+1)%8,(q+1)%8+8,q+8) for q in range(8)],'paint',cc)
                b.poly([(-.30,1.08,.155),(.30,1.08,.155),(.30,1.56,.045),(-.30,1.56,.045)],[(0,1,2,3)],'paint',c2,emit=1.1,orient=False);b.box((0,1.85,.285),(.64,.20,.02),'paint',ch(NE),emit=1.6);glyph(b,(-.1,1.85,.30),0,.10,'ffffff',seed+int(X*9),2.);glyph(b,(.1,1.85,.30),0,.10,'ffffff',seed+int(X*7),2.)
                b.cyl((-.16,.96,.30),(-.16,1.08,.30),.014,.014,'brushed','303030',4);b.rock((-.16,1.10,.30),(.035,.035,.035),'paint','ff3040',1,0,2,0);[b.box((.02+.09*q,.98,.29),(.05,.03,.05),'paint',NE[q],emit=.8) for q in range(3)];b.box((0,.42,.375),(.26,.34,.02),'brushed','202028',.01)
    elif k==5: # noodle bar: counter, stools, paper lanterns, steam pans
        b.box((-.3,.68,-1.1),(w-1.4,.96,.12),'planks','6a3a24',.01);b.box((-.3,1.18,-1.0),(w-1.2,.07,.52),'planks','a8683c',.02);b.box((0,1.0,-2.1),(w-.4,.9,.5),'brushed','a8b0b8',.02)
        for X in cols:
            b.lathe([(.18,0),(.16,.03),(.03,.04),(.03,.58),(.17,.62),(.17,.68)],'leather','a83028',9,(X,.2,-.52));b.lathe([(.03,0),(.05,.02),(.12,.10),(.13,.12)],'paint','f4f0e8',9,(X,1.22,-.98));b.lathe([(.11,0),(.0,.01)],'paint','d89a48',9,(X,1.325,-.98),emit=.2);[b.cyl((X+.03+.02*q,1.30,-.98),(X+.18+.02*q,1.42,-.90),.006,.006,'planks','d8b888',3) for q in range(2)]
            b.lathe([(.20,0),(.22,.24),(.19,.26)],'brushed','c0c4c8',9,(X,1.45,-2.1));b.lathe([(.04,0),(.15,.05),(.19,.16),(.15,.28),(.04,.33)],'paint','ff6a3c',9,(X,2.38,-.85),emit=1.5);b.cyl((X,2.7,-.85),(X,3.1,-.85),.01,.01,'fabric','202020',3)
    elif k==6: # books
        for X in cols:
            b.box((X,1.5,-2.33),(1.0,2.7,.05),'planks','3a2618');[b.box((X+s*.49,1.5,-2.15),(.05,2.7,.36),'planks','4a3020') for s in(-1,1)]
            for lv in range(6):
                b.box((X,.42+.42*lv,-2.15),(.96,.035,.34),'planks','5a3a26');u=-.44
                while u<.40: q=.05+.06*r.random();hh=.24+.10*r.random();b.box((X+u+q/2,.44+.42*lv+hh/2,-2.12),(q*.92,hh,.22),'leather',ch(PAL+['6a4a30','a89060']));u+=q+(.10 if r.random()<.12 else 0)
            b.box((X,.62,-1.1),(.9,.06,.6),'planks','6a4630',.01);b.box((X,.4,-1.1),(.7,.4,.45),'planks','4a3020');[b.box((X-.3+.3*q,.68+.03*o,-1.1),(.20,.05,.28),'leather',ch(PAL)) for q in range(3) for o in range(1+int(r.integers(4)))]
    elif k==9: # laundrette: a wall of round doors, one drum always turning
        for n_,X in enumerate(cols):
            for q in range(2):
                y=.66+.98*q;b.box((X,y,-2.02),(.92,.92,.66),'paint',['eef0f2','dfe6ea'][q],.03);P=[(X+np.cos(a)*.27,y-.04+np.sin(a)*.27) for a in np.arange(10)*np.pi/5];b.loft([((x_,y_,-1.68),.045,.05) for x_,y_ in P+P[:2]],'brushed','c0c8d0',4,smooth=False);b.poly([(x_,y_,-1.675) for x_,y_ in P],[tuple(range(10))],'glassdark','a8c8e0',orient=False);[b.rock((X+.10*np.cos(a),y-.10+.08*np.sin(a),-1.70),(.11,.09,.03),'fabric',ch(PAL),1,.1,2,1) for a in(.3,2.2,4.)];b.box((X-.2,y+.36,-1.68),(.36,.10,.02),'glassdark','303a48');b.rock((X+.28,y+.36,-1.68),(.045,.045,.03),'paint',c if (n_+q)%3 else 'ff5040',1,0,2,0,emit=1.2)
        b.box((-.2*w,.50,-.75),(w*.42,.07,.42),'planks','c8a070',.02);[b.box((-.2*w+q*w*.17,.33,-.75),(.07,.30,.36),'brushed','a0a8b0') for q in(-1,1)];b.lathe([(.20,0),(.28,.34),(.26,.34)],'planks','d8b888',9,(-.32*w,.54,-.75))
    elif k==10: # barber: chairs facing mirrors under hard light
        b.box((0,.94,-2.12),(w-.5,.07,.40),'marble','ffffff',.01)
        for n_,X in enumerate(cols[::2]):
            b.box((X,1.75,-2.32),(.86,1.25,.05),'planks','6a4028',.01);b.box((X,1.75,-2.29),(.74,1.12,.02),'glassdark','d8e8f4');[b.rock((X+s_*.46,1.45+.3*q,-2.27),(.05,.05,.05),'paint','fff0d0',1,0,2,0,emit=2.) for s_ in(-1,1) for q in range(3)];[b.lathe([(.035,0),(.04,.10),(.014,.13),(.016,.18)],'paint',ch(NE),5,(X-.2+.13*q,.98,-2.12)) for q in range(4)]
            b.lathe([(.28,0),(.26,.04),(.06,.07),(.06,.32)],'brushed','c8ccd4',10,(X,.2,-1.25));b.box((X,.66,-1.25),(.56,.14,.54),'leather',['8a2c2c','2c4a5c'][seed%2],.05);b.box((X,1.02,-1.00),(.52,.62,.12),'leather',['8a2c2c','2c4a5c'][seed%2],.05);[b.box((X+q*.31,.82,-1.25),(.08,.07,.46),'brushed','c8ccd4',.02) for q in(-1,1)];b.box((X,.40,-1.64),(.40,.05,.22),'brushed','c8ccd4',.01)
    elif k==11: # cafe: long counter, copper machine, cakes under glass, two small tables
        b.box((-.1*w,.66,-1.75),(w*.72,.92,.55),'planks','4a3424',.02);b.box((-.1*w,1.15,-1.75),(w*.74,.06,.64),'marble','ffffff',.01);b.box((-.28*w,1.42,-1.80),(.80,.50,.42),'brushed','c88050',.06);[b.cyl((-.28*w+q*.2,1.24,-1.56),(-.28*w+q*.2,1.30,-1.50),.03,.03,'brushed','303030',5) for q in(-1,1)];b.lathe([(.16,1.66),(.20,1.78),(.05,1.92),(.03,1.98)],'gold','d89868',8,(-.28*w,0,-1.8))
        [b.lathe([(.15,0),(.15,.02),(.03,.04),(.03,.12),(.16,.14)],'paint','f4f0e8',9,(.02*w+q*.42,1.18,-1.72)) or b.lathe([(.12,.15),(.12,.22),(.02,.24)],'leather',ch(['8a4a30','e8c890','c86a6a','f0dcc0']),9,(.02*w+q*.42,1.18,-1.72)) for q in range(3)];b.box((0,2.25,-2.32),(w*.7,.85,.04),'planks','20282a',.01);[b.box((-w*.24+.62*(q%4),2.5-.26*(q//4),-2.29),(.42-.1*(q%3),.035,.01),'paint','f0ece0',emit=.5) for q in range(12)]
        for q in(-1,1): X=q*w*.26;b.lathe([(.18,0),(.03,.03),(.03,.68),(.27,.70),(.27,.73)],'brushed','40444c',9,(X,.2,-.75));b.lathe([(.05,0),(.04,.07)],'paint','f4f0e8',7,(X+.08,.93,-.75));[b.lathe([(.15,.0),(.13,.02),(.12,.42),(.16,.45)],'planks',ch(['a87850','5a3a28']),8,(X+e*.42,.2,-.75)) for e in(-1,1)]
    elif k==12: # instrument maker: necks in a row along the wall, a drum, a bell
        b.box((0,1.75,-2.34),(w-.3,2.3,.04),'planks','7a5a3c')
        for n_,X in enumerate(cols):
            tn=ch(['c87a3a','8a3a20','e0b060','5a2c1c','d8c8a0']);yy=1.45+.22*(n_%2);b.loft([((X,yy-.34,-2.22),.05,.06),((X,yy-.24,-2.22),.17,.06),((X,yy-.10,-2.22),.20,.06),((X,yy+.02,-2.22),.12,.06),((X,yy+.14,-2.22),.15,.06),((X,yy+.24,-2.22),.05,.05)],'leather',tn,10);b.box((X,yy+.56,-2.20),(.05,.72,.04),'planks','4a2c1c');b.box((X,yy+.96,-2.20),(.09,.18,.04),'planks','4a2c1c',.01);b.rock((X,yy-.05,-2.155),(.05,.05,.01),'paint','14100c',1,0,2,0)
            if n_%3==0: b.lathe([(.26,0),(.30,.05),(.30,.36),(.26,.40)],'paint',ch(PAL),12,(X,.2,-1.1));b.lathe([(.27,.41),(.0,.42)],'plaster','f4ecdc',12,(X,.2,-1.1))
            elif n_%3==1: b.lathe([(.22,.55),(.20,.70),(.12,.92),(.03,.98)],'gold','ffffff',10,(X,.2,-1.1));b.cyl((X,1.18,-1.1),(X,1.45,-1.1),.012,.012,'brushed','303030',4);b.box((X,1.46,-1.1),(.6,.05,.05),'planks','5a3a26');[b.box((X+q*.28,.83,-1.1),(.05,1.26,.05),'planks','5a3a26') for q in(-1,1)]
            else: b.box((X,.62,-1.2),(.9,.84,.5),'planks','6a4630',.02);b.loft([((X-.3,1.06,-1.2),.05,.04),((X,1.08,-1.2),.03,.03),((X+.34,1.10,-1.2),.10,.10)],'gold','ffffff',8)
    elif k==13: # greengrocer: raked boxes, scales, strings of garlic
        for n_,X in enumerate(cols):
            for q in range(3):
                z_,y=-1.95+.52*q,1.02-.27*q;g=ch(['c83a2c','e8a030','78a040','f0d060','6a3a6a','d86a30','9ab050','e8e0c8'])
                with b.at((X,y,z_),(22,0,0)):
                    b.box((0,0,0),(.94,.05,.50),'planks','a88058');[b.box((0,.06,e*.25),(.94,.14,.03),'planks','b89068') for e in(-1,1)];[b.box((e*.47,.06,0),(.03,.14,.50),'planks','b89068') for e in(-1,1)];[b.rock((-.36+.18*(j%5),.085+.03*((j+j//5)%2),-.15+.15*(j//5)),(.085,.08,.085),'leather' if n_%2 else 'paint',hexc(g)*(.82+.3*r.random()),1,.06,2,2,smooth=True) for j in range(15)]
            b.box((X,.42,-1.55),(.9,.42,1.0),'planks','5a4230')
            if n_%2: [b.rock((X+.03*(j%2),2.75-.11*j,-1.2),(.06,.05,.06),'plaster','f0e8dc',1,.05,2,2) for j in range(6)]
    elif k==14: # repairs: engines on benches, tyres, a tool board
        b.box((0,1.85,-2.34),(w-.4,1.5,.04),'planks','8a7050');[b.box((-w/2+.5+.22*j,1.75+.3*((j*3)%4)*.5,-2.30),(.04,.32,.03),'brushed',ch(['c8ccd4','c84a30','e8b030']),.005) for j in range(int((w-1)/.22))];b.box((-.1*w,.98,-1.95),(w*.7,.09,.65),'planks','6a4a34',.01);[b.box((-.1*w+q*w*.32,.58,-1.95),(.10,.76,.55),'brushed','50545c') for q in(-1,0,1)]
        for n_,X in enumerate(cols):
            if n_%3==0: b.box((X,1.2,-1.95),(.46,.34,.36),'brushed','70747c',.04);[b.cyl((X-.15+.15*q,1.36,-1.95),(X-.15+.15*q,1.52,-1.95),.055,.05,'brushed',ch(['b87848','9a9ea6']),7) for q in range(3)]
            elif n_%3==1: [b.lathe([(.18,0),(.31,.02),(.33,.08),(.31,.15),(.18,.17)],'leather','26262a',12,(X,.2+.175*q,-1.0)) for q in range(4)]
            else: b.lathe([(.27,0),(.28,.04),(.27,.42),(.28,.46),(.27,.82)],'paint',ch(['c84a30','3a6a8a','4a7a4a']),12,(X,.2,-1.1))
    elif k==15: # curios: clocks, a globe, things with no names
        for n_,X in enumerate(cols):
            R=.17+.07*(n_%3);y=2.2-.35*(n_%2);b.lathe([(R,0),(R+.03,.03),(R,.06)],'gold' if n_%2 else 'planks','c8a868' if n_%2 else '6a4028',12,(0,0,0)) if 0 else None
            with b.at((X,y,-2.28),(90,0,0)): b.lathe([(R+.04,0),(R+.04,.06),(R,.08)],'gold' if n_%2 else 'planks','c8a868' if n_%2 else '6a4028',12);b.lathe([(R,.075),(0,.076)],'plaster','f8f0dc',12,emit=.35)
            a=r.random()*6.28;[b.box((X+np.sin(a+q*2.1)*R*.35,y+np.cos(a+q*2.1)*R*.35,-2.18),(.02+abs(np.sin(a+q*2.1))*R*.6,.02+abs(np.cos(a+q*2.1))*R*.6,.01),'paint','1c1814') for q in(0,1)]
            b.box((X,.55,-1.45),(.92,.70,.62),'planks',ch(['4a3020','6a4a34']),.02);f=n_%4
            if f==0: b.lathe([(.12,0),(.03,.03),(.03,.12)],'gold','ffffff',8,(X,.9,-1.45));b.rock((X,1.20,-1.45),(.18,.18,.18),'paint','6a9ab0',2,.03,3,0,smooth=True)
            elif f==1: b.lathe([(.08,0),(.15,.12),(.10,.32),(.05,.36),(.07,.42)],'paint',ch(['3a5a8a','a84a38','e0d8c0']),10,(X,.9,-1.45))
            elif f==2: [b.box((X-.2+.2*q,1.0+.05*q,-1.45),(.16,.2+.1*q,.2),'gold' if q%2 else 'planks','ffffff',.02) for q in range(3)]
            else: b.rock((X,1.08,-1.45),(.14,.18,.16),'ore',ch(['9ac8d8','d8a060','b088d8']),1,.3,3,5,emit=.12);b.box((X,.92,-1.45),(.3,.04,.3),'planks','2c1c14')
    else: # florist
        for n_,X in enumerate(cols):
            for q in range(3):
                z_,y=-2.05+.48*q,.95-.36*q;b.box((X,y-.05,z_),(1.02,.06,.46),'planks','8a7a60')
                for o in range(3): X_=X-.33+.33*o;b.lathe([(.085,0),(.115,.22),(.105,.22)],'brushed' if (o+q)%2 else 'rooftile','b0b8b8' if (o+q)%2 else 'd89878',7,(X_,y-.02,z_));cc=ch(['f0a0b0','fff0d8','e8b048','b088d8','e05060','f4f4f8']);[b.card((X_,y+.18,z_),(.25*np.cos(a),1,.25*np.sin(a)),(-np.sin(a),0,np.cos(a)),.40,.46,'flower',cc,(0,.6,1),1.,.05) for a in(r.random()*3,1.6+r.random())]
            if n_%2: b.lathe([(.02,0),(.13,.05),(.15,.16)],'rooftile','c87850',8,(X,2.35,-1.0));b.cyl((X,2.5,-1.0),(X,3.1,-1.0),.01,.01,'fabric','303020',3);[b.card((X,2.52,-1.0),(np.cos(a)*.9,-1,np.sin(a)*.9),(-np.sin(a),0,np.cos(a)),.35,.75,'vine','6a8a4a',(np.cos(a),.4,np.sin(a)),.9,.2) for a in(0,1.6,3.1,4.7)]
TRADE=[0,11,5,13,1,8,3,14,6,10,4,2,15,9,7,12] # so that no two trades share a wall more often than chance
TIMBER=[('24382e','d8c890'),('4a1c20','e0c8a0'),('1c2c44','d8d4c8'),('6a4a1c','f0e4c8'),('1c1c20','c8a050'),('c8bfa8','3a3028'),('38505a','e8dcc0'),('5a3a48','e8d8c8')]
TILES=[('2c5a50','e8e0cc'),('7a2c28','f0e0c0'),('e8e4d8','2c3a4c'),('2c4468','f0ead8'),('b08830','2a241c'),('4a5058','f0ead8')]
def pave(b,k,w,r,c,ch,seed,warm):
    """what the shopkeeper has carried out on to the pavement"""
    if k==11 or (k in(5,2) and r.random()<.5): # tables
        for q in(-1,1):
            X=q*w*.27-.1;cc=ch(['2c4a3a','5a2424','30343c','c8b890']);b.lathe([(.22,0),(.03,.04),(.03,.70),(.32,.72),(.32,.75)],'brushed',cc,9,(X,0,1.15));[b.lathe([(.16,.44),(.17,.47)],'planks','a87850',8,(X+e*.52,0,1.15+.1*e)) or [b.cyl((X+e*.52+.12*np.cos(a),.44,1.15+.1*e+.12*np.sin(a)),(X+e*.52+.16*np.cos(a),0,1.15+.1*e+.16*np.sin(a)),.015,.015,'brushed',cc,3) for a in(.8,2.4,3.9,5.5)] for e in(-1,1)]
    elif k in(13,7): # crates and tubs
        for q in range(int(w/1.1)):
            X=-w/2+.75+q*1.05;h=.34+.16*(q%2)
            if abs(X-w*.28)<.75: continue
            b.box((X,h/2,.95),(.9,h,.5),'planks',ch(['a88058','8a6a48','b89870']),.02)
            if k==13: g=ch(['c83a2c','e8a030','78a040','f0d060','6a3a6a']);[b.rock((X-.34+.17*(j%5),h+.05,.80+.16*(j//5)),(.085,.08,.085),'paint',hexc(g)*(.85+.3*r.random()),1,.06,2,2,smooth=True) for j in range(10)]
            else: cc=ch(['f0a0b0','fff0d8','e8b048','b088d8','e05060']);[b.card((X-.3+.2*j,h,.95),(.2*np.cos(j*2.),1,.2*np.sin(j*2.)),(np.cos(j*1.3),0,np.sin(j*1.3)),.5,.55,'flower' if j%3 else 'fern',cc if j%3 else '6a8a4a',(0,1,.4),1.,.05) for j in range(4)]
    elif k==14: [b.lathe([(.18,0),(.31,.02),(.33,.08),(.31,.15),(.18,.17)],'leather','26262a',12,(-w/2+.8,.175*q,.85)) for q in range(3)]
    elif k==10: # the pole
        X=w/2-.35;[b.lathe([(.085,2.05+.12*q),(.085,2.05+.12*(q+1))],'paint',['f4f0e8','b83028','f4f0e8','2c4a7a'][q%4],8,(X,0,.62),cap=False,emit=.3) for q in range(7)];[b.lathe([(.11,y),(.06,y+.10)],'gold','ffffff',8,(X,0,.62)) for y in(2.89,1.95)]
    if k in(11,2,5,6) or r.random()<.25: # a board on the pavement
        with b.at((w*.02,0,1.25),(0,r.normal()*14,0)):
            for q in(-1,1):
                with b.at((0,.42,q*.13),(q*-14,0,0)): b.box((0,0,0),(.52,.86,.03),'planks','4a3426',.01);b.box((0,.02,q*.018),(.42,.70,.012),'paint','1c2422');[b.box((-.05+.05*(e%2),.24-.13*e,q*.027),(.26-.05*(e%3),.03,.004),'paint',['f0ece0','e8c070'][e%2]) for e in range(4)]
    if r.random()<.35: # pot by the door
        X=w*.28+.85
        if X<w/2-.1: b.lathe([(.16,0),(.22,.36),(.20,.38)],'rooftile' if r.random()<.5 else CC,'c89878',9,(X,0,.5));[b.card((X,.34,.5),(np.cos(a)*.4,1,np.sin(a)*.4),(-np.sin(a),0,np.cos(a)),.55,.85,'bigleaf' if r.random()<.4 else 'fern','6a8a50',(0,1,.3),.9,.15) for a in np.arange(5)*1.26]
def cwin(b,x,z,w,yaw,mat,tint,seed):
    """the return window of a shop on a corner: same room, seen from the other street"""
    with b.at((x,0,z),(0,yaw,0)):
        b.box((0,.27,-.02),(w,.54,.34),mat,tint,.03);b.box((0,.57,.06),(w+.02,.08,.44),'marble','a8a49c',.01);b.box((0,3.72,-.04),(w,1.08,.44),mat,tint,.03);b.box((0,3.20,.10),(w,.09,.34),'brushed','3a3c42',.01)
        b.box((0,1.88,.02),(w-.1,2.62,.03),'glassdark','a0c0d0',kind='g');[b.box((q*(w/2-.10),1.88,.0),(.22,2.62,.36),mat,tint,.02) for q in(-1,1)];[b.box((X,1.88,.05),(.05,2.6,.08),'brushed','3a3c42') for X in((0,) if seed%2 else (-w*.14,w*.14))];b.box((0,2.58,.05),(w-.3,.05,.08),'brushed','3a3c42')
        [glyph(b,(-.62+.62*i,3.72,.20),0,.32,'f0e4c8',seed*13+i,.25) for i in range(3)]
def shopfront(b,x,z,w,yaw,seed,ends=(None,None)): # ends: a number where the room is open to a corner window, and how much further its floor runs that way
    """one ground-floor shop bay. Sixteen trades, each with its own fittings and stock; six ways of building the front: neon and steel, painted timber, glazed tile, lightbox, open counter, brick arch"""
    r=np.random.default_rng(seed);n=seed//7;k=TRADE[(n+seed//97*5)%16];sty=(n*2+seed//97+n//3)%6;c=NE[(n*5+seed%5)%6];ch=lambda a:a[r.integers(len(a))]
    if sty==4 and k not in(2,5,7,11,13,14,8): sty=1
    TC,TL=TIMBER[(n*3+seed//97)%8];GC,GL=TILES[(n+seed//97)%6];dk='brushed';fc='303848'
    with b.at((x,0,z),(0,yaw,0)):
        # ---- the front itself
        if sty in(0,4):
            b.box((0,3.65,-.1),(w,.9,.7),CC,ch(['707684','5c5048','44505c','6a5a62']),.04);b.box((0,4.16,.10),(w,.14,1.0),CC,'8a8e98',.04);b.box((0,3.18,.20),(w,.07,.22),dk,'30343e',.01)
            for s in(-1,1): b.box((s*(w/2-.15),1.6,0),(.3,3.2,.6),dk,'50586a',.03);b.box((s*(w/2-.15),.22,.02),(.36,.44,.66),CC,'5a5e68',.03)
            if sty==0: sign(b,(0,3.65,.42),0,max(2,int(w/1.5)),.40,c,seed)
            else: board(b,(0,3.66,.42),0,max(2,int(w/1.4)),.38,TL,TC,seed)
        elif sty==1: # pilasters, a cornice with dentils, a sloped fascia lettered in gold
            b.box((0,3.62,-.05),(w,.92,.5),'planks',hexc(TC)*1.5,.02);b.box((0,3.60,.23),(w-.7,.66,.06),'paint',TC,.02);b.box((0,4.12,.18),(w,.16,.86),'planks',hexc(TC)*1.7,.04);b.box((0,3.20,.16),(w,.08,.42),'planks',hexc(TC)*1.7,.02);[b.box((X,3.99,.34),(.12,.10,.22),'planks',hexc(TC)*1.5) for X in np.arange(-w/2+.3,w/2-.1,.34)]
            for s in(-1,1): b.box((s*(w/2-.17),1.68,.06),(.34,3.0,.42),'planks',hexc(TC)*1.5,.02);b.box((s*(w/2-.17),1.9,.285),(.18,1.9,.03),'paint',TC,.01);b.box((s*(w/2-.17),.25,.08),(.42,.50,.50),'marble','6a6864',.02);b.box((s*(w/2-.17),3.55,.24),(.36,.86,.40),'planks',hexc(TC)*1.7,.03)
            m=max(3,int((w-1.4)/.62));[glyph(b,((i-(m-1)/2)*.62,3.60,.27),0,.34,TL,seed*31+i,.18) for i in range(m)]
            for X in np.linspace(-w*.3,w*.3,3): b.loft([((X,3.95,.25),.018,.018),((X,4.35,.55),.018,.018),((X,4.30,.95),.018,.018)],dk,'2a2a2c',4);b.lathe([(.04,.16),(.15,0),(.13,0)],dk,'2a3a34',8,(X,4.14,.98));b.rock((X,4.15,.98),(.06,.04,.06),'paint','ffe0b0',1,0,2,0,emit=2.4)
            dk='planks';fc=hexc(TC)*1.7
        elif sty==2: # glazed tile from pavement to sill, a band of another colour, a disc on a bracket
            b.box((0,3.68,-.05),(w,1.0,.6),'tile',GC,.02);b.box((0,3.26,.27),(w,.14,.05),'tile',GL,0);b.box((0,4.08,.27),(w,.14,.05),'tile',GL,0);b.box((0,4.22,.08),(w,.12,.86),'marble','c8c4bc',.03)
            for s in(-1,1): b.box((s*(w/2-.28),1.6,.02),(.56,3.2,.5),'tile',GC,.06);b.box((s*(w/2-.28),2.6,.275),(.56,.14,.02),'tile',GL)
            m=max(3,int((w-2)/.66));[glyph(b,((i-(m-1)/2)*.66,3.67,.30),0,.36,'ffe8c0' if GC!='e8e4d8' else '2c3a4c',seed*31+i,1.7 if GC!='e8e4d8' else .1) for i in range(m)]
            b.cyl((-w/2+.35,3.0,.25),(-w/2+.35,3.0,1.25),.025,.025,'gold','a08858',5);roundel(b,(-w/2+.35,2.72,.85),90,.36,hexc(GC)*.9 if GC!='e8e4d8' else '2c3a4c',seed+3);dk='gold';fc='a08858'
        elif sty==3: # the whole fascia is one lit sheet
            b.box((0,3.70,-.05),(w,1.0,.55),'corrugated','a0a4a8');lb=ch(['f4f0e4','d8ecf0','f8e4b8','f4d8dc','dcecd4']);dg=ch(['b8282c','1c3a6a','1c5a40','2a2a30','c05a1c']);b.box((0,3.70,.30),(w-.1,.86,.24),'paint',lb,.02,emit=.72);b.box((0,3.70,.31),(w,.94,.18),dk,'d0d4d8',.01);b.box((0,3.38,.425),(w-.16,.13,.01),'paint',dg,emit=.3);m=max(3,int((w-1.6)/.72));[glyph(b,(-w*.5+1.35+i*.72,3.78,.42),0,.33,dg,seed*31+i,.25) for i in range(m-1)];b.lathe([(0,0),(.27,.001)],'paint',dg,12,(0,0,0)) if 0 else None;[b.rock((-w*.5+.62,3.78,.42),(.27,.27,.02),'paint',dg,2,0,4,0,emit=.3)];b.box((0,4.22,.10),(w,.10,.9),'corrugated','8a8e94')
            for s in(-1,1): b.box((s*(w/2-.10),1.6,0),(.2,3.2,.5),dk,'c0c4c8',.02)
            for s in ((-1,1) if r.random()<.6 else (r.choice([-1,1]),)): # tall cloth flags on poles
                X=s*(w/2-.22);cc=ch(PAL[:7]);b.cyl((X,0,.95),(X,3.0,.95),.018,.018,dk,'e0e4e8',4);b.lathe([(.17,0),(.13,.12)],CC,'a0a4a8',8,(X,0,.95));V=[(X-s*(.03+.52*u),2.95-1.95*v,.95+.05*np.sin(v*5+u*2+seed)) for v in np.linspace(0,1,5) for u in(0,1)];F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)];b.poly(V,F,'fabric',cc,orient=False);b.poly(V,[f[::-1] for f in F],'fabric',cc,orient=False);[glyph(b,(X-s*.29,2.6-.45*q,.99+.02),0,.17,'fff4e0',seed+q*3,.1) for q in range(4)]
            fc='c8ccd0'
        else: # brick with one wide low arch, a fanlight, and a board swinging from an iron arm
            BR=['ffffff','d8c4b0','b8a090','e8d0b8'][(n+seed//97)%4];b.box((0,3.92,-.05),(w,.56,.5),'brick',BR);b.box((0,4.24,.06),(w,.12,.8),'castle','d8d0c0',.03);q0=[(np.sin(i/8*np.pi-np.pi/2)*(w/2-.55),2.72+.78*np.cos(i/8*np.pi-np.pi/2)) for i in range(9)]
            for p,q in zip(q0,q0[1:]): b.extr([(p[0],3.66),(q[0],3.66),(q[0],q[1]),(p[0],p[1])],.5,'brick',BR);m_=((p[0]+q[0])/2,(p[1]+q[1])/2);b.loft([((p[0],p[1]+.06,.22),.10,.06),((q[0],q[1]+.06,.22),.10,.06)],'castle','e0d8c8',4,smooth=False,phase=.785)
            for s in(-1,1): b.box((s*(w/2-.275),1.36,-.05),(.55,2.72,.5),'brick',BR);b.box((s*(w/2-.275),.25,0),(.62,.5,.6),'castle','c8c0b0',.04);b.box((s*(w/2-.275),2.70,0),(.66,.16,.6),'castle','d8d0c0',.03)
            b.cyl((-w/2+.28,3.75,.2),(-w/2+.28,3.75,1.5),.028,.028,'brushed','26262a',5);b.loft([((-w/2+.28,3.30,.22),.018,.018),((-w/2+.28,3.48,.6),.018,.018),((-w/2+.28,3.75,.9),.018,.018)],'brushed','26262a',4);[b.cyl((-w/2+.28,3.75,q),(-w/2+.28,3.5,q),.01,.01,'brushed','26262a',3) for q in(.75,1.35)];board(b,(-w/2+.18,3.08,1.05),90,1,.36,TL,TC,seed,True,True);m=max(2,int((w-2.6)/.8));[glyph(b,((i-(m-1)/2)*.6,3.93,.21),0,.30,'f0e4c8',seed*31+i,.2) for i in range(m)];dk='planks';fc=hexc(TC)*1.7
        wd=w-(.6 if sty in(0,3,4) else .7 if sty==1 else 1.12) # clear width between the piers
        if k==8: # closed: ribbed shutter or boarded up, tagged, somebody's rubbish
            if sty in(1,5): # boarded with whatever was to hand
                b.box((0,1.6,-.12),(wd,3.1,.06),'glassdark','8090a0');[b.box((r.normal()*.05,.35+.36*i,-.04),(wd-.05,.30,.05),'planks',hexc(ch(['a08460','8a7458','b09a78','6a5a48']))*(.8+.4*r.random()),.01) for i in range(8)];b.box((wd*.18,1.7,.0),(.62,.84,.015),'plaster','e8e0c8');[b.box((wd*.18,1.95-.12*q,.012),(.44-.1*(q%2),.03,.004),'paint','2a2a2a') for q in range(4)]
            else: sc=ch(['6a7078','7a4a3c','4a6a70','8a8468']);b.box((0,1.6,-.05),(wd,3.1,.1),'corrugated' if sty==3 else 'brushed',sc);[b.box((0,.14+.17*i,.015),(wd-.05,.05,.05),'brushed',hexc(sc)*1.3) for i in range(18)];b.box((0,.08,.06),(wd,.14,.1),'brushed','3c4048',.01)
            for i in range(3): glyph(b,(-w*.24+i*w*.21,1.55+r.normal()*.12,.05),0,.62+.2*r.random(),ch(NE),seed+i,.22)
            for i in range(4): p=(-w/2+.8+.5*i+r.random()*.2,.0,.45+.15*r.random());b.rock((p[0],.22,p[2]),(.26,.24,.22),'leather',ch(['20222a','2a3438','3a2c2c']),1,.2,2,2,smooth=True)
            b.box((w/2-1.2,.24,.5),(.6,.46,.45),'planks','a08058',.01);b.box((w/2-1.15,.60,.48),(.44,.26,.38),'planks','b89468',.01);return
        # ---- the room behind
        warm=['ffd8a0','cfe6ff','ffc8d8','fff0d0','c8ffe8','ffe4c0','f0d8b0'][(n*3)%7] if k not in(9,3) else 'e0f0ff';b.box((0,1.6,-2.4),(w,3.2,.1),'tile' if k in(9,10) else 'plaster',hexc(warm)*.72,emit=.15);e0,e1=[0 if e is None else e for e in ends];b.box(((e1-e0)/2,3.16,-1.2),(w+e0+e1,.1,2.4),'plaster',warm,emit=.5);b.box(((e1-e0)/2,.1,-1.2),(w+e0+e1,.2,2.4),ch(['pavers','planks','tile','marble']),'b0a8a0')
        [b.box((s*(w/2-.02),1.6,-1.2),(.06,3.2,2.4),'plaster',hexc(warm)*.7,emit=.07) for s,e in zip((-1,1),ends) if e is None]
        cols=[-w/2+.62+i*1.02 for i in range(int((w-.3)/1.02))]
        with b.detail(): stock(b,k,w,seed,r,c,ch,cols);pave(b,k,w,r,c,ch,seed,warm)
        dx=w*.28 if sty!=1 or n%2 else -w*.28
        if sty==4: # no glass at all: a counter, a shutter rolled half away, split curtains
            b.cyl((-wd/2,3.02,-.05),(wd/2,3.02,-.05),.17,.17,'corrugated','a8acb0',10);b.box((-.13*w,.58,-.02),(wd*.66,.94,.42),'planks',hexc(TC)*2.2,.02);b.box((-.13*w,1.08,.02),(wd*.70,.06,.56),'planks','c09468',.02);[b.box((-.13*w+q*wd*.16,.60,.20),(wd*.13,.66,.02),'planks',hexc(TC)*1.5,.01) for q in(-1.5,-.5,.5,1.5)]
            m=max(4,int(wd/.62));cc=ch(['2c3e62','7a2a2a','c8bfa8','2c5248'])
            for i in range(m):
                X0=-wd/2+wd*i/m+.02;X1=X0+wd/m-.04;V=[(X,2.88-.62*v,.20+.05*np.sin(v*3+i*1.7)) for v in(0,.5,1) for X in(X0,X1)];F=[(0,1,3,2),(2,3,5,4)];b.poly(V,F,'fabric',cc,orient=False);b.poly(V,[f[::-1] for f in F],'fabric',cc,orient=False)
                if i%2==0 and i<m-1: glyph(b,((X0+X1)/2+.3,2.56,.29),0,.17,'f0e8d8' if cc!='c8bfa8' else '3a2a24',seed+i,.12)
        else:
            hd,sl=(2.80,.52) if sty in(1,5) else (3.05,.34) if sty!=2 else (3.0,.98);b.box((0,sl/2+.02,-.05),(wd,sl,.26),'tile' if sty==2 else 'planks' if sty in(1,5) or k in(2,5,6) else CC,hexc(TC)*1.5 if sty in(1,5) else GC if sty==2 else ch(['5a4030','303844','6a2c2c','2c4a44']),.02)
            b.box((0,(3.12+.2)/2,.02),(wd,2.92,.03),'glassdark','a0c0d0',kind='g')
            if sty in(1,5): # small panes over big ones, a turned post between
                b.box((0,2.42,.05),(wd,.07,.09),dk,fc,.01);[b.box((X,2.76,.05),(.035,.66,.06),dk,fc) for X in np.arange(-wd/2+.36,wd/2-.1,.36)];[b.cyl((X,sl,.06),(X,2.42,.06),.035,.035,dk,fc,6) for X in(-dx*.12-(.02*w),-dx*.95) if abs(X-dx)>.7];b.box((0,sl+.05,.10),(wd,.07,.28),dk,fc,.02)
                [b.box((-dx*.55+q*wd*.17,sl*.52+.02,.09),(wd*.14,sl*.62,.02),dk,hexc(TC)*2.1,.01) for q in(-1.5,-.5,.5,1.5) if abs(-dx*.55+q*wd*.17-dx)>.75]
            elif sty==2: [b.box((X,1.99,.05),(.045,2.1,.07),dk,fc) for X in(-w*.30,w*.04)];b.box((0,2.98,.05),(wd,.07,.08),dk,fc);b.box((0,sl+.03,.06),(wd,.07,.16),'marble','ffffff',.01)
            elif sty==3: [b.box((X,1.62,.05),(.05,2.9,.07),dk,fc) for X in(-w*.36,-w*.12,w*.08)];cs=ch(NE);[b.box((-w*.24,y,.045),(w*.22,hh,.004),'paint',cs,emit=.3) for y,hh in((2.75,.26),(.62,.40))];[b.box((-w*.02+.0,2.2-.5*q,.045),(.38,.44,.004),'paint',ch(['f4f0e4','f8e0a0','e8b0a8']),emit=.35) for q in range(2)]
            else: [b.box((X,1.62,.05),(.05,2.9,.07),dk,fc) for X in(-w*.22,w*.08)];b.box((-w*.12,2.62,.05),(w*.76,.05,.07),dk,fc)
            # door
            [b.box((dx+q*.54,1.35,.06),(.09,2.5,.09),dk,fc,.015) for q in(-1,1)];lo=(1.15,.06) if sty in(0,3) else (.95,.10);[b.box((dx,y,.06),(1.0,hh,.08),dk,fc,.015) for y,hh in((2.56,.10),(.20,.18),lo)]
            if sty in(1,2,5): b.box((dx,.58,.05),(1.0,.66,.05),'planks',hexc(TC if sty!=2 else GC)*1.5,.01);b.box((dx,.58,.085),(.66,.42,.02),'planks',hexc(TC if sty!=2 else GC)*2.,.01)
            b.box((dx-.38,1.25,.13),(.035,.75 if sty in(0,3) else .3,.05),'gold','ffffff',.01);b.box((dx+.12,1.85,.075),(.42,.17,.02),'paint','14141c');glyph(b,(dx+.12,1.85,.09),0,.10,c,seed+7,1.6 if sty in(0,3) else .3);b.box((dx,.115,.55),(1.3,.03,.9),'fabric','3a2c30',.01)
        if k not in(5,7,9): # lamps over the goods: tin shades, glass globes, bare tubes
            lk=(n+seed//97)%3
            if lk==2: b.box((0,2.98,-1.0),(w*.7,.05,.09),'paint',warm,emit=2.);[b.cyl((X,3.10,-1.0),(X,3.0,-1.0),.01,.01,'brushed','303848',3) for X in(-w*.3,w*.3)]
            else:
                for X in np.linspace(-w/2+1,w/2-1,max(2,int(w/2))):
                    b.cyl((X,3.10,-1.0),(X,2.72,-1.0),.012,.012,'brushed','303848',4)
                    if lk: b.rock((X,2.60,-1.0),(.13,.13,.13),'paint',warm,2,0,3,0,emit=1.7)
                    else: b.lathe([(.05,.16),(.16,0),(.14,0),(.03,.14)],'paint',c if sty in(0,3) else TC,8,(X,2.56,-1.0));b.rock((X,2.58,-1.0),(.06,.06,.06),'paint',warm,1,0,2,0,emit=2.2)
        aw=sty not in(3,4) and (k in(2,5,6,7,13,11) and r.random()<.75 or r.random()<.2)
        if aw: # awning, faded: scalloped stripes, or one plain cloth, or a rounded hood
            cc,c2=ch([('8a2c34','d8ccb8'),('24505e','ccd0c4'),('a87830','e0d4b8'),('2c5a46','d0d0b8'),('4a3458','c8b8c8')]);kd=n%3
            if kd<2:
                m=int(w/.8);y0,y1=3.08,2.62
                for i in range(m):
                    X0=-w/2+w*i/m;X1=X0+w/m;t=cc if i%2 or kd==1 else c2;Q=[(X0,y0,.28),(X1,y0,.28),(X1,y1,1.55),(X0,y1,1.55)];b.tri([[Q[0],Q[3],Q[2]],[Q[0],Q[2],Q[1]],[Q[0],Q[2],Q[3]],[Q[0],Q[1],Q[2]]],None,None,'fabric',t);mm=((X0+X1)/2,y1-(.30 if kd==0 else .17),1.56);b.tri([[(X0,y1,1.55),(X0,y1-.17,1.56),mm],[(X0,y1,1.55),mm,(X1,y1,1.55)],[(X1,y1,1.55),mm,(X1,y1-.17,1.56)],[(X0,y1,1.55),mm,(X0,y1-.17,1.56)],[(X0,y1,1.55),(X1,y1,1.55),mm],[(X1,y1,1.55),(X1,y1-.17,1.56),mm]],None,None,'fabric',t if kd==0 else c2)
                [b.cyl((s*(w/2-.1),2.3,.3),(s*(w/2-.1),y1,1.5),.018,.018,'brushed','40444c',4) for s in(-1,1)]
            else: # a hood over each window
                for X,ww in((-w*.2,w*.42),(dx,1.4)) if dx>0 else ((w*.2,w*.42),(dx,1.4)):
                    A=[(3.12-1.0*(1-np.cos(a)) if 0 else 3.12-.72*np.sin(a)**1.6,.28+.95*np.sin(a) if a<1.57 else 1.23) for a in np.linspace(0,1.57,5)];V=[(X+s*ww/2,y,q) for y,q in A for s in(-1,1)];F=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(4)];b.poly(V,F,'fabric',cc,orient=False);b.poly(V,[f[::-1] for f in F],'fabric',cc,orient=False)
                    for s in(-1,1): V=[(X+s*ww/2,3.12,.28)]+[(X+s*ww/2,y,q) for y,q in A[1:]]+[(X+s*ww/2,A[-1][0],.28)];f=tuple(range(len(V)));b.poly(V,[f,f[::-1]],'fabric',c2,orient=False)
        elif sty in(0,3) and r.random()<.6: # blade sign over the pavement
            b.cyl((-w/2+.5,3.95,.2),(-w/2+.5,3.95,1.35),.03,.03,'brushed','30343e',5);[sign(b,(-w/2+.5+q*.16,3.42,.86),90*q,1,.42,ch(['a83060','2890b0','b07820','5a3ab0']),seed+q+3) for q in(-1,1)]
def podium(b,w,d,seed,h=4.8):
    """solid core + shops on all four sides"""
    PM,PT=[(CC,'b0b4c0'),('brick','e0d0c0'),('marble','b8b4ac'),(CC,'8c8478'),('tile','8a9890'),('castle','c8c0b4')][seed%6];b.box((0,h/2,0),(w-6.4,h,d-6.4),CC,'7a8090');b.box((0,h-.25,0),(w,.9,d),PM,hexc(PT)*.85,.08)
    if seed%3==1: b.box((0,h+.26,0),(w+.5,.16,d+.5),PM,PT,.05);[b.box((sx*(w/2-.1) if e else t,h+.55,t if e else sx*(d/2-.1)),(.14,.5,.14),'brushed','40444c') for e,L_ in((0,w),(1,d)) for sx in(-1,1) for t in np.arange(-L_/2+.6,L_/2-.2,1.7)];[b.box((0,h+.8,sx*(d/2-.1)),(w,.06,.08),'brushed','40444c') or b.box((sx*(w/2-.1),h+.8,0),(.08,.06,d),'brushed','40444c') for sx in(-1,1)]
    for yaw,L_,o in((0,w,d),(180,w,d),(90,d,w),(-90,d,w)):
        m=.8 if yaw in(0,180) else 2.95;n=max(1,int((L_-2*m)/6.2));bw=(L_-2*m)/n
        if m>1: [cwin(b,*(rot(0,yaw)@np.array([q*(L_/2-1.88),0,o/2-.4]))[[0,2]],2.16,yaw,PM,hexc(PT)*.9,seed+int(yaw)+q+200) for q in(-1,1)]
        for i in range(n): u=-L_/2+m+bw*(i+.5);p=rot(0,yaw)@np.array([u,0,o/2-.4]);shopfront(b,p[0],p[2],bw,yaw,seed*97+i*7+int(yaw)+500,(.42 if m<1 and i==0 else None,.42 if m<1 and i==n-1 else None))
    for sx in(-1,1):
        for sz in(-1,1): b.box((sx*(w/2-.4),h/2,sz*(d/2-.4)),(.9,h,.9),PM,PT,.08)
    b.colbox((0,h/2,0),(w,h,d))
def tower(name,seed,w,d,H,st,tint,shape):
    b=B(seed);r=b.r;w,d=fsnap(w,st),fsnap(d,st);podium(b,w+3,d+3,seed);y=4.8;fh=[3.6,3.4,3.8,3.6,3.2][st];top=0
    def seg(cx,cz,ww,dd,h,s=st,t=tint):
        nonlocal y,top
        h=max(1,round(h/fh))*fh;base=np.ceil(y/fh)*fh;b.box((cx,(y+base)/2,cz),(ww,base-y,dd),CC,'8a90a0');fbox(b,(cx,base+h/2,cz),(ww,h,dd),s,seed%40,t);b.colbox((cx,base+h/2,cz),(ww,h,dd));return base+h
    if shape=='setback':
        ww,dd=w,d
        for i,k in enumerate((.42,.27,.19,.12)):
            t=seg(0,0,ww,dd,H*k);b.box((0,t+.45,0),(ww+.7,.9,dd+.7),CC,'c0c4d0',.08);i==0 and roofkit(b,t+.9,ww,dd,seed)
            for sx in(-1,1): [b.box((sx*(ww/2+.18),(y+t)/2,z),(.36,t-y,.5),CC,'d0d4dc') for z in np.linspace(-dd/2+.3,dd/2-.3,max(2,int(dd/9)))];[b.box((x,(y+t)/2,sx*(dd/2+.18)),(.5,t-y,.36),CC,'d0d4dc') for x in np.linspace(-ww/2+.3,ww/2-.3,max(2,int(ww/9)))]
            y=t+.9;ww,dd=fsnap(ww*.74,st),fsnap(dd*.74,st)
        b.lathe([(2.2,0),(1.2,H*.05),(.35,H*.10),(.05,H*.20)],'brushed','d0d4dc',8,(0,y,0),smooth=False);[b.box((0,y+H*.02*i,0),(2.6-.35*i,.25,2.6-.35*i),'paint','ffb030',emit=2.4) for i in range(1,6)];top=y+H*.2
    elif shape=='slab':
        t=seg(0,0,w,d,H);b.box((0,t+.6,0),(w+.5,1.2,d+.5),CC,'b0b4c0',.1);roofkit(b,t+.7,w,d,seed);c=NE[seed%6]
        for sx in(-1,1): b.box((sx*(w/2+.35),t/2+3,0),(.7,t-4,1.6),'brushed','8890a0');b.box((sx*(w/2+.74),t/2+3,0),(.12,t-6,.4),'paint',c,emit=2.6)
        sign(b,(w*.22,t*.62,d/2+.35),0,6,2.4,c,seed,True)
        for i in range(0,int((t-9)/3.6)): # balconies and ACs
            for x in(-w*.32,-w*.1): r.random()<.6 and [b.box((x,8.1+i*3.6,d/2+.7),(3,.18,1.5),CC,'a0a4b0'),b.box((x,8.65+i*3.6,d/2+1.4),(3,.9,.06),'brushed','707888')];r.random()<.4 and b.box((x+2.2,9+i*3.6,d/2+.35),(.9,.7,.6),'brushed','c8ccd0',.05)
        top=t
    elif shape=='twin':
        h1=seg(-w*.27,0,fsnap(w*.42,st),d,H);h2=seg(w*.27,0,fsnap(w*.42,st),d*.8//WDX[st]*WDX[st],H*.8);[roofkit(b,h,w*.4,d*.8,seed+i) if 0 else None for i,h in enumerate((h1,h2))]
        for k in(.35,.62): yb=H*k;b.box((0,yb,0),(w*.4,4.2,5),'glassdark','90b0d0',.2);b.box((0,yb-2.2,0),(w*.4,.3,5.4),'paint',NE[seed%6],emit=2.4);b.colbox((0,yb,0),(w*.4,4.2,5))
        for x,h in((-w*.27,h1),(w*.27,h2)): b.box((x,h+1.5,0),(w*.38,3,d*.6),'brushed','8890a0',.4);b.box((x,h+3.2,0),(w*.30,.3,d*.5),'paint',NE[(seed+1)%6],.05,emit=2.2);b.cyl((x,h+3,0),(x,h+22,0),.4,.05,'brushed','c0c4cc',5)
        top=h1
    elif shape=='wedge':
        n=6;ww=w
        for i in range(n): t=seg((i-2.5)*0+w*.04*i,0,fsnap(w*(1-.13*i),st),d,H/n);y=t
        b.poly([(w*.2-3,t,-d/2),(w*.2+6,t,-d/2),(w*.2+6,t+16,-d/2),(w*.2-3,t,d/2),(w*.2+6,t,d/2),(w*.2+6,t+16,d/2)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'glassdark','a0c0e0');bw=d*.9;c1,c2=NE[seed%6],NE[(seed+4)%6];top=t+16
        with b.at((w*.2+6.1,t+8,0),(0,90,0)): # the rooftop screen: a travel poster for somewhere with weather
            b.box((0,0,0),(bw,16,.3),'glassdark','141c30',.05);[b.box((q*bw/2,0,.1),(.35,16.6,.6),'brushed','40485a',.05) for q in(-1,1)];[b.box((0,q*8.1,.1),(bw+.6,.35,.6),'brushed','40485a',.05) for q in(-1,1)];[b.box((0,q*7.6,.22),(bw-.6,.12,.1),'paint',c1,emit=2.2) for q in(-1,1)]
            b.poly([(np.cos(a)*3.5-bw*.12,2.4+np.sin(a)*3.5,.22) for a in np.arange(18)*np.pi/9],[tuple(range(18))],'paint','ffb870',emit=1.7,orient=False);[b.box((-bw*.12,q,.25),(8.,.16+.09*k,.05),'glassdark','141c30') for k,q in enumerate((2.6,1.8,.9,-.1))]
            b.loft([((np.cos(a)*5.9-bw*.12,2.4+np.sin(a)*5.9,.26),.13,.05) for a in np.linspace(-.5,3.9,22)],'paint','ffe6b0',4,emit=1.8)
            b.poly([(-bw/2+.4,-3.6,.30),(-bw*.30,.2,.30),(-bw*.16,-1.6,.30),(bw*.06,1.2,.30),(bw*.22,-1.4,.30),(bw*.36,.0,.30),(bw/2-.4,-2.4,.30),(bw/2-.4,-3.6,.30)],[(0,1,2),(0,2,7),(2,3,4),(2,4,7),(4,5,6),(4,6,7)],'paint','2a4a78',emit=.75,orient=False);b.box((0,-3.7,.30),(bw-.8,.14,.06),'paint',c2,emit=1.8)
            [glyph(b,(-bw/2+2.2+q*(bw-4.4)/5,-5.6,.28),0,1.7,'fff0d8',seed*17+q,1.7) for q in range(6)]
    elif shape=='round':
        R=w/2;n=16;fw=2*np.pi*R/n
        for i in range(n):
            a=(i+.5)/n*360
            with b.at((0,0,0),(0,a,0)):
                h=round(H/fh)*fh;z=R*np.cos(np.pi/n);u0=i*4*WDX[st];hw=R*np.sin(np.pi/n);P=[(-hw,4.8,z),(hw,4.8,z),(hw,h,z),(-hw,h,z)];U=[(u0,4.8),(u0+4*WDX[st]*max(1,round(2*hw/(4*WDX[st]))),4.8)];U=[U[0],U[1],(U[1][0],h),(u0,h)];b.poly(P,[(0,1,2,3)],st,tint,kind='f',emit=seed%40,orient=False,uv=U);b.box((hw,h/2,z*1.005),(.45,h,.5),CC,'e0e4ec')
                for k in range(1,6): b.box((0,h*k/6,z+.4),(2*hw+.3,.5,1.0),CC,'d0d4dc',.05);b.box((0,h*k/6-.3,z+.8),(2*hw,.1,.1),'paint',NE[seed%6],emit=2.4)
        b.colbox((0,H/2,0),(w*.88,H,w*.88));b.lathe([(R+2.5,0),(R+3.5,2),(R+1,5),(R*.5,8),(.4,11),(.1,38)],'brushed','c0c8d4',16,(0,h,0),smooth=False);b.lathe([(R+3.6,1.8),(R+3.6,2.3)],'paint',NE[(seed+2)%6],16,(0,h,0),cap=False,emit=3.);top=h
    # big vertical signs at street height
    for i in range(3): yaw=[0,90,180,-90][r.integers(4)];p=rot(0,yaw)@np.array([(r.random()-.5)*w*.6,9+r.random()*9,(d if yaw%180==0 else w)/2+1.2]);sign(b,p,yaw+90,int(r.integers(3,6)),1.15,NE[r.integers(6)],seed*7+i,True,two=True)
    with b.far(): 
        for ds in b.k.get('f',[]): b.farv.setdefault('f',[]).append({k:x.copy() for k,x in ds.items()})
        b.box((0,2.4,0),(w+2.6,4.8,d+2.6),'glassdark','2c3040');b.box((0,4.55,0),(w+3,.5,d+3),CC,'8a90a0') # the shops, a street away: a dark arcade, lit bays and the odd sign
        for yaw,L_,o in((0,w,d),(180,w,d),(90,d,w),(-90,d,w)):
            n=max(2,int(L_/6.6));bw=L_/n
            with b.at((0,0,0),(0,yaw,0)):
                for i in range(n):
                    x=-L_/2+bw*(i+.5);b.poly([(x-bw*.40,.5,o/2+1.42),(x+bw*.40,.5,o/2+1.42),(x+bw*.40,2.9,o/2+1.42),(x-bw*.40,2.9,o/2+1.42)],[(0,1,2,3)],'paint',['b07c4a','8a6a50','6a7a88','a05c48'][(seed+i*3)%4],emit=.5,orient=False)
                    if (seed+i)%3!=1:b.poly([(x-bw*.32,3.2,o/2+1.6),(x+bw*.32,3.2,o/2+1.6),(x+bw*.32,3.85,o/2+1.6),(x-bw*.32,3.85,o/2+1.6)],[(0,1,2,3)],'paint',NE[(seed+i)%6],emit=1.7,orient=False)
        for ds in b.k['s']:
            e=np.linalg.norm(ds['p'][:,1]-ds['p'][:,0],axis=1)*np.linalg.norm(ds['p'][:,2]-ds['p'][:,0],axis=1);m=(e>14)|((ds['u2'][:,0,1]>1.5)&(e>2.));m&=ds['p'][...,1].mean(1)>5
            if m.any(): b.farv.setdefault('s',[]).append({k:x[m].copy() for k,x in ds.items()})
    b.save(name,5,12,split=9.)
T=[('tw_a',1,30,30,150,0,'b8bcc8','setback'),('tw_b',2,24,18,96,4,'c8b8a8','slab'),('tw_c',3,40,20,128,2,'8a9cb8','twin'),('tw_d',4,30,24,84,3,'98a8c0','wedge'),('tw_e',5,28,28,190,2,'a0b0c8','round'),('tw_f',6,34,34,240,1,'a8a8b8','setback'),('tw_g',7,20,20,62,4,'c89a80','slab'),('tw_h',8,30,18,46,0,'b0a898','slab'),('tw_i',9,26,26,120,3,'7888a8','round'),('tw_j',10,36,24,72,1,'c0a898','setback')]
# understudies: layout.py casts these in place of a first tower, so each must fit inside its footprint once fsnap has had its say (k:d, l m:g, n o:h, p q:j, r:b)
T+=[('tw_k',11,30,21,88,0,'b4a894','setback'),('tw_l',12,18,18,58,1,'98a4a8','setback'),('tw_m',13,18,18,66,4,'a8b4c0','round'),('tw_n',14,26,18,48,3,'8c98a8','slab'),('tw_o',15,26,18,44,4,'b88c78','wedge'),('tw_p',16,36,20.5,76,3,'9c94a0','slab'),('tw_q',17,36,20,70,0,'c4bcae','twin'),('tw_r',18,24,18,102,1,'8fa0a4','wedge')]
def tw_a(): tower(*T[0])
def tw_b(): tower(*T[1])
def tw_c(): tower(*T[2])
def tw_d(): tower(*T[3])
def tw_e(): tower(*T[4])
def tw_f(): tower(*T[5])
def tw_g(): tower(*T[6])
def tw_h(): tower(*T[7])
def tw_i(): tower(*T[8])
def tw_j(): tower(*T[9])
def tw_k(): tower(*T[10])
def tw_l(): tower(*T[11])
def tw_m(): tower(*T[12])
def tw_n(): tower(*T[13])
def tw_o(): tower(*T[14])
def tw_p(): tower(*T[15])
def tw_q(): tower(*T[16])
def tw_r(): tower(*T[17])
def kerbed(b,mid=True,T='c8ccd8'):
    """84 m of pavement: a flat middle, a kerb all round with a recessed line of light (Astra's profile), and eight lowered crossings where the zebras meet it"""
    D=1.15;H=42.;a,c=36.85,40.85;ST,TP='d3cfc3','e3ded0'
    with b.collide():
        mid and b.box((0,.0,0),(84-2*D,.36,84-2*D),'pavers',T)
        for s in range(4):
            with b.at((0,0,0),(0,90*s,0)):
                b.box((0,0,H-D/2-.16),(2*a,.36,D-.32),'pavers',T)
                b.box(((c+H)/2,0,(c+H)/2),(H-c-.02,.36,H-c-.02),'concrete',TP,.03)
                for q in(-1,1): # the lowered piece: a ramp with flared sides, and a field of studs to be felt underfoot
                    x0,x1=(a,c) if q>0 else(-c,-a);f=.42;V=[(x0,.18,H-D),(x1,.18,H-D),(x1-f,.02,H),(x0+f,.02,H),(x0,.18,H),(x1,.18,H),(x0,-.18,H-D),(x1,-.18,H-D),(x0,-.18,H),(x1,-.18,H)]
                    b.poly(V,[(0,3,2,1),(0,4,3),(1,2,5),(4,8,9,5,2,3)],'concrete',ST,orient=False)
                    sl=np.degrees(np.arctan(.16/D))
                    with b.at(((x0+x1)/2,.10,H-D/2),(sl,0,0)): b.box((0,.012,.18),(3.0,.012,.52),'paint','e09a30')
    for s in range(4):
        with b.at((0,0,0),(0,90*s,0)):
            with b.at((0,0,H)):
                    L=2*a
                    with b.collide(): b.box((0,-.055,-.17),(L,.27,.30),'concrete',ST);b.box((0,.148,-.165),(L,.066,.33),'concrete',TP,.012)
                    b.box((0,.099,-.18),(L,.034,.30),'brushed','202939');b.box((0,.099,-.022),(L-.3,.014,.008),'paint','87efff',emit=1.35)
                    for i in range(int(L//2)): b.box((-L/2+1+2*i,.075,.0005),(.014,.24,.006),'concrete','8a867c')
def block():
    kerbed(b:=B(1));b.save('block',0,split=14.)
def quay():
    """canal-side promenade: two banks, quay walls, rails, planters"""
    b=B(2)
    for s in(-1,1):
        with b.collide(): b.box((s*30,-3,0),(24,6.36,84),'pavers','c0c4d0',.1);b.box((s*18.2,-2.8,0),(1.4,7,84),CC,'a8acb8',.1);b.colbox((s*18.2,1.0,0),(.2,1.6,84))
        for i in range(29): b.cyl((s*18.2,.7,-42+i*3),(s*18.2,1.7,-42+i*3),.04,.04,'brushed','50586a',5)
        for y in(1.2,1.7): b.cyl((s*18.2,y,-42),(s*18.2,y,42),.04,.04,'brushed','70788a',5)
        b.box((s*17.42,-1,0),(.14,.18,84),'paint','30d8ff',emit=2.2)
        for z in(-30,-10,10,30):
            b.box((s*25,.55,z),(2.4,.9,6),CC,'d0d4dc',.1);[b.card((s*25+np.cos(a)*.5,.9,z+t),(np.cos(a),1.3,np.sin(a)),(-np.sin(a),0,np.cos(a)),.8,1.3,'fern' if k%2 else 'bigleaf','5a9a4a',(0,1,0),.9,.3,.6,2) for k,(a,t) in enumerate(zip(np.arange(12)*2.4,np.linspace(-2.6,2.6,12)))];b.box((s*22.2,.65,z+8),(.7,.12,2.6),'planks','b88a5c',.03);[b.box((s*22.2,.4,z+8+q),(.6,.45,.12),'brushed','50586a') for q in(-1,1)]
    b.save('quay',2,split=9.)
def canalbridge():
    b=B(3)
    with b.collide():
        b.box((0,-.45,0),(38,1.2,16.4),'asphalt','ffffff');[b.box((0,.35,s*8.8),(38,.8,2.4),CC,'c8ccd8',.08) or b.box((0,1.2,s*9.9),(38,1.1,.3),CC,'a8acb8',.05) for s in(-1,1)]
    [b.box((0,.6,s*10.1),(36,.12,.1),'paint','ff3a8c',emit=2.4) for s in(-1,1)];[b.box((x,-3,z),(1.6,5,1.6),CC,'a0a4b0',.1) for x in(-9,9) for z in(-6,6)];[b.box((-16+i*4,.17,0),(2,.03,.22),'paint','ffd860') for i in range(9)];b.save('canalbridge',3,split=7.)
def lamp():
    b=B(4);b.lathe([(.22,0),(.16,.5),(.09,.7),(.07,6.2)],'brushed','40485a',8);b.loft([((0,6.1,0),.07,.07),((0,6.8,.3),.06,.06),((0,7,1.4),.05,.05)],'brushed','40485a',6);b.box((0,6.98,1.7),(.32,.12,1.2),'brushed','40485a',.03);b.box((0,6.90,1.7),(.24,.05,1.0),'paint','ffe0b0',emit=4.);b.box((0,3.2,.09),(.06,2.2,.05),'paint','30d8ff',emit=2.);b.colbox((0,2,0),(.3,4,.3));b.mark('street',(0,6.6,1.7));b.save('lamp',0)
def signal():
    b=B(5);b.lathe([(.2,0),(.09,.5),(.08,5.6)],'brushed','40485a',8);b.cyl((0,5.4,0),(5.6,5.7,0),.07,.05,'brushed','40485a',6)
    for x in(2.6,5.2): b.box((x,5.1,0),(.36,1.1,.3),'brushed','202430',.04);[b.rock((x,5.45-.33*i,.16),(.12,.12,.05),'paint',c,1,0,2,0,emit=e) for i,(c,e) in enumerate((('ff3030',.1),('ffb030',.1),('40ff90',3.)))]
    b.save('signal',0)
# body lines, nose at -z: belt (z,height), windscreen foot and top, rear glass top and foot, roof height, half width, wheel radius
BODY=dict(
    sedan=([(-2.28,.60),(-2.16,.74),(-1.6,.86),(-.95,.95),(1.5,1.00),(2.16,.96),(2.28,.66)],-1.02,-.22,.80,1.62,1.43,.91,.335),
    hatch=([(-2.02,.62),(-1.90,.78),(-1.4,.90),(-.90,.98),(1.4,1.06),(1.92,1.04),(2.02,.66)],-1.02,-.24,1.30,1.86,1.50,.88,.325),
    wagon=([(-2.28,.60),(-2.16,.76),(-1.6,.88),(-.95,.96),(1.6,1.03),(2.20,1.00),(2.30,.64)],-1.04,-.24,1.72,2.18,1.48,.90,.335),
    suv=([(-2.26,.74),(-2.16,.96),(-1.6,1.06),(-1.0,1.12),(1.6,1.18),(2.18,1.16),(2.28,.78)],-1.06,-.42,1.66,2.10,1.76,.95,.39),
    van=([(-2.26,.70),(-2.16,.92),(-1.75,1.04),(-1.5,1.10),(1.7,1.12),(2.24,1.10),(2.30,.70)],-1.68,-.92,2.10,2.26,2.02,.95,.35),
    pickup=([(-2.30,.74),(-2.20,.96),(-1.6,1.05),(-1.05,1.10),(.62,1.12),(2.22,1.12),(2.30,.72)],-1.10,-.44,.44,.66,1.74,.95,.39),
    sport=([(-2.24,.48),(-2.10,.62),(-1.5,.76),(-.75,.86),(1.2,.93),(2.04,.94),(2.20,.66)],-.86,.02,.52,1.70,1.24,.94,.345))
def car(name,seed,c,kind):
    if kind=='fly': return flyer(name,seed,c)
    b=B(seed);belt,za,zb,zc,zd,top,W,wr=BODY[kind];wz=(belt[0][0]+.88,belt[-1][0]-.90);bz,by=np.array(belt).T;L0,L1=bz[0],bz[-1];sill=.24 if wr<.36 else .32;R=wr+.055;dark=np.array(hexc('17181b'))
    def body(n):
        Z=[L0,L0+.05,L0+.13,za,zb,zc,zd,L1-.13,L1-.05,L1]+list(np.linspace(L0+.3,L1-.3,n))
        for w in wz: Z+=list(w+R*np.sin(np.linspace(-np.pi/2,np.pi/2,9 if n>9 else 5)))
        Z=np.unique(np.round(Z,3));Z=Z[np.r_[True,np.diff(Z)>.018]];sec=[]
        for z in Z:
            e=min(z-L0,L1-z);tuck=1-.16*max(0,1-e/.62)**2.2;w=W*tuck;yb=np.interp(z,bz,by);lo=sill+.10*max(0,1-e/.30)
            for q in wz:
                if abs(z-q)<R: lo=max(lo,wr+np.sqrt(max(0,R*R-(z-q)**2)))
            h=np.interp(z,[za,zb,(zb+zc)/2,zc,zd],[0,top-.035,top,top-.045,0]);cab=za<z<zd;yr=max(h,yb+.012) if cab else yb+.012
            if cab and h<=yb: yr=yb+.012+(top-yb)*(np.clip((z-za)/(zb-za),0,1) if z<zb else np.clip((zd-z)/(zd-zc),0,1))
            k=np.clip((yr-yb)/(top-yb+1e-6),0,1);rw=w*(.90-.17*k);mid=lo+(yb-lo)*.55
            sec.append([(w*.965,lo),(w*.995,lo+(mid-lo)*.45),(w,mid),(w*.985,yb-.055),(w*.935,yb),(rw,yr-.030*k-.004),(rw*.86,yr+.018*k+.004),(0,yr+.034*k+.022)])
        S=np.array(sec);m,k=S.shape[:2];P=[np.stack([sg*S[...,0],S[...,1],np.repeat(Z[:,None],k,1)],-1) for sg in(1,-1)];T=[];G=[]
        for V,sg in zip(P,(1,-1)):
            for a in range(m-1):
                zm=(Z[a]+Z[a+1])/2;cab=za<zm<zd
                for u in range(k-1):
                    q=[V[a,u],V[a+1,u],V[a+1,u+1],V[a,u+1]];q=q[::-1] if sg>0 else q
                    gl=cab and (u==4 or (u>=5 and (zm<zb or zm>zc))) and not(kind=='van' and u==4 and zm>.15)
                    for t in((0,1,2),(0,2,3)): T.append([q[g] for g in t]);G.append(gl)
        for a,sg in((0,-1),(m-1,1)): # nose and tail
            o=np.array([0,S[a,2,1],Z[a]+sg*.015])
            for V in P:
                for u in range(k-1): T.append([o,V[a,u],V[a,u+1]]);G.append(False)
        T=np.array(T);G=np.array(G);fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);ar=np.linalg.norm(fn,axis=1);T,G,fn=T[ar>1e-7],G[ar>1e-7],fn[ar>1e-7];cc=T.mean(1);ax=np.stack([cc[:,0]*0,cc[:,1]*0+.72,np.clip(cc[:,2],L0+.6,L1-.6)],1);fl=(fn*(cc-ax)).sum(1)<0;T[fl]=T[fl][:,::-1];fn[fl]*=-1;un=norm(fn)
        key=np.round(T.reshape(-1,3)*500).astype(int);_,ix=np.unique(key,axis=0,return_inverse=True);ix=ix.reshape(-1,3);by_={}
        for t in range(len(T)):
            for g in range(3): by_.setdefault(ix[t,g],[]).append(t)
        N=np.array([[norm(sum(fn[o] for o in by_[ix[t,g]] if un[o]@un[t]>.80)) for g in range(3)] for t in range(len(T))])
        low=T[...,1].max(1)<sill+.17;pt=np.where(low[:,None,None],dark,np.array(hexc(c)));uv=np.stack([.578+T[...,2]*.024,.484+(T[...,1]-.8)*.05],-1);b.tri(T[~G],N[~G],uv[~G],'paint',np.broadcast_to(pt,T.shape)[~G]);b.tri(T[G],N[G],None,'glassdark','8c98a8') # the one patch of the paint layer without a scratch; full white glass would be ice
    def wheel(s_,z,n):
        x=W-.02;b.loft([((s_*(x-.23),wr,z),wr*.93,wr*.93),((s_*(x-.19),wr,z),wr,wr),((s_*(x-.04),wr,z),wr,wr),((s_*x,wr,z),wr*.93,wr*.93),((s_*(x-.01),wr,z),wr*.70,wr*.70)],'leather','1c1c1f',n,cap=False);b.cyl((s_*(x-.06),wr,z),(s_*(x-.045),wr,z),wr*.71,wr*.71,'brushed','3a3c42',n)
        if n>9:
            for a in range(5): t=a*2*np.pi/5+seed;d=np.array([0,np.cos(t),np.sin(t)]);p=np.array([s_*(x-.030),wr,z]);b.cyl(p+d*.03,p+d*wr*.68,.062,.046,'brushed','c8ccd4',4)
            b.cyl((s_*(x-.05),wr,z),(s_*(x-.005),wr,z),.062,.05,'brushed','d8dce4',8)
    hl=np.interp(L0+.14,bz,by)-.10;tl=np.interp(L1-.14,bz,by)-.12
    def lights():
        for s_ in(-1,1):
            b.box((s_*W*.60,hl,L0+.035),(W*.38,.085,.13),'paint','fff0d0',.02,emit=1.1);b.box((s_*W*.63,tl,L1-.035),(W*.34,.10,.12),'paint','ff2a20',.02,emit=1.1)
    body(17);lights()
    for s_ in(-1,1):
        for z in wz: wheel(s_,z,14)
        yb=np.interp(za+.18,bz,by);b.rock((s_*(W+.07),yb+.10,za+.34),(.10,.075,.065),'paint',c,1,0,1,0) # mirror
        pr=lambda z,k,o=0.: (s_*(W*(.925-.17*k)+o),np.interp(z,bz,by)+(top-np.interp(z,bz,by)-.03)*k,z)
        b.cyl(pr(za+.03,.02),(s_*W*.735,top-.035,zb),.028,.026,'paint',hexc(c)*.9,4);zb_=(zb+zc)/2;b.cyl(pr(zb_,.0),pr(zb_,1.,.004),.036,.032,'paint',dark,4);b.cyl((s_*W*.735,top-.05,zc),pr(zd-.05,.03),.040,.050,'paint',hexc(c)*.9,4)
        for z in(zb-.14,zb_,min(zc+.12,wz[1]-R-.02)): b.box((s_*(W*.992),(sill+np.interp(z,bz,by))/2+.05,z),(.012,np.interp(z,bz,by)-sill-.26,.012),'paint',dark)
        for z in(zb_-.13,zb_+.62): z<zc+.1 and b.box((s_*(W*.995),np.interp(z,bz,by)-.10,z),(.022,.026,.15),'brushed','d0d4dc')
    g=(hl+sill)/2+.02;b.box((0,g+.05,L0-.004),(W*1.02,.15,.05),'brushed','202226',.015);[b.box((0,g+.01+.04*q,L0-.03),(W*.98,.012,.02),'brushed','a8acb4') for q in range(3)];b.box((0,sill+.10,L0+.03),(W*1.50,.13,.16),'paint',dark,.04);b.box((0,sill+.12,L1-.03),(W*1.55,.14,.16),'paint',dark,.04);b.box((0,(tl+sill)/2+.09,L1+.012),(.46,.13,.03),'plaster','e8e8e4')
    if kind=='pickup': b.box((0,1.128,(zd+L1)/2),(W*1.56,.03,L1-zd-.30),'paint',dark,.01) # bed cover
    if name=='car_d': b.box((0,top+.10,(zb+zc)/2),(.62,.15,.22),'paint','ffe8b0',.03,emit=1.6);[b.box((s_*(W*1.001),.70,.30),(.010,.07,2.3),'paint','202020') for s_ in(-1,1)] # taxi lamp and stripe
    with b.far():
        body(6);lights()
        for s_ in(-1,1):
            for z in wz: wheel(s_,z,8)
    b.colbox((0,.75,0),(1.9,1.4,4.4));b.save(name,1.,12)
def flyer(name,seed,c):
    b=B(seed)
    b.loft([((0,.6,-2.9),.12,.10),((0,.62,-2.3),.62,.26),((0,.7,-1.),.98,.42),((0,.72,.8),1.02,.45),((0,.72,2.2),.8,.34),((0,.7,2.7),.5,.2)],'paint',c,10,sq=.8);b.loft([((0,1.05,-1.5),.2,.05),((0,1.18,-.7),.6,.32),((0,1.2,.5),.62,.34),((0,1.1,1.5),.3,.1)],'glassdark','ffffff',10)
    for s in(-1,1):
        b.poly([(s*.8,.6,.6),(s*2.0,.75,1.7),(s*2.0,.75,2.4),(s*.8,.6,2.2),(s*.8,.75,.6),(s*2,.82,1.7),(s*2,.82,2.4),(s*.8,.75,2.2)],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'paint',c);b.cyl((s*.55,.6,2.5),(s*.55,.6,2.95),.22,.17,'paint','40d8ff',8,emit=3.5);b.box((s*.5,.5,-2.55),(.4,.1,.12),'paint','fff4e0',emit=3.);b.box((s*2.02,.8,2.05),(.06,.1,.8),'paint','ff3a50',emit=3.)
    b.box((0,.28,0),(1.1,.08,3.4),'paint','40d8ff',emit=2.4)
    b.save(name,0,12)
def car_a(): car('car_a',1,'9c2a26','sedan')
def car_b(): car('car_b',2,'2c4c7c','hatch')
def car_c(): car('car_c',3,'dcd8cc','van')
def car_d(): car('car_d',4,'d8a030','sedan')
def car_e(): car('car_e',11,'2a2e34','suv')
def car_f(): car('car_f',12,'5c6a5a','pickup')
def car_g(): car('car_g',13,'c8ccd0','wagon')
def car_h(): car('car_h',14,'c05a20','sport')
def car_i(): car('car_i',15,'b8bab8','suv')
def car_j(): car('car_j',16,'3c6460','hatch')
def fly_a(): car('fly_a',5,'d0d4e0','fly')
def fly_b(): car('fly_b',6,'c03050','fly')
def street():
    # vending machine, stall, bench, bin, hydrant, phone kiosk
    b=B(1);b.box((0,1,0),(1.1,2,.8),'paint','d8304a',.05);b.box((-.12,1.2,.40),(.74,1.2,.04),'paint','fff4e0',emit=.8);[b.lathe([(.035,0),(.04,.02),(.04,.15),(.03,.17)],'paint',NE[(i+j)%6],6,(-.42+.12*i,.72+.29*j,.45),emit=.5) for i in range(6) for j in range(4)];b.box((-.12,1.2,.52),(.78,1.24,.02),'glassdark','c0e0f0',kind='g');b.box((.40,1.25,.41),(.18,.5,.03),'brushed','303440');b.box((-.1,.35,.41),(.6,.2,.04),'glassdark','404040');glyph(b,(-.1,1.88,.42),0,.12,'ffffff',9,1.5);b.colbox((0,1,0),(1.1,2,.8));b.save('vending',.8,12)
    b=B(2);b.box((0,.55,0),(3.6,1.1,1.6),'planks','a87850',.04);b.box((0,1.13,0),(3.8,.08,1.9),'planks','d8a870',.02);[b.box((x,1.5,z),(.1,3,.1),'brushed','40485a') for x in(-1.75,1.75) for z in(-.75,.75)];b.poly([(-2.1,2.7,-1.2),(2.1,2.7,-1.2),(2.1,2.7,1.5),(-2.1,2.7,1.5),(-2,3.3,0),(2,3.3,0)],[(0,1,5,4),(3,2,5,4),(0,3,4),(1,2,5),(0,1,2,3)],'rooftile','ffffff')
    for i in range(5): b.box((-1.6+i*.8,2.45,1.42),(.72,.55,.02),'fabric','c8303c' if i%2 else '2c3c6a');glyph(b,(-1.6+i*.8,2.47,1.45),0,.2,'fff4e0',40+i,.8)
    for x in(-1.4,1.4): b.lathe([(.05,0),(.2,.08),(.24,.25),(.2,.42),(.05,.5)],'paint','ff6a3a',9,(x,1.95,1.25),emit=2.2)
    for i in range(3): b.lathe([(.12,0),(.25,.05),(.27,.32),(.24,.33)],'brushed','a0a8b4',10,(-1.1+i*.7,1.17,-.3));b.lathe([(.23,.30),(.01,.31)],'paint',['d88a3a','8a3a20','e8c878'][i],10,(-1.1+i*.7,1.17,-.3),cap=False)
    for i in range(5): b.lathe([(.06,0),(.13,.09),(.12,.095)],'paint',['2c4a7a','f0e8d8'][i%2],9,(-1.4+i*.62,1.17,.55));b.lathe([(.11,.075),(.005,.08)],'paint','e8a850',8,(-1.4+i*.62,1.17,.55),cap=False);b.lathe([(.18,0),(.05,.03),(.05,.6),(.2,.64),(.2,.7)],'brushed','c03040',9,(-1.4+i*.7,0,1.55))
    b.colbox((0,.6,0),(3.6,1.2,1.8));b.mark('stall',(0,2.2,.4));b.save('stall',1.5,14)
    b=B(3);W=hexc('c89a62')*1.6 # slats bent to sit in, on cast ends with a scroll at the arm
    for y,z,t in((.455,.235,-14),(.450,.120,0),(.445,.005,2),(.455,-.110,6),(.52,-.225,52),(.65,-.275,74),(.78,-.312,76),(.905,-.345,78)):
        with b.at((0,y,z),(t,0,0)): b.box((0,0,0),(1.86,.036,.098),'planks',W*(.9+.2*b.r.random()),.010)
    for x in(-.84,0,.84):
        P=[(x,.0,.30),(x,.10,.27),(x,.30,.235),(x,.415,.24),(x,.425,.05),(x,.435,-.12),(x,.50,-.235),(x,.72,-.31),(x,.95,-.375)];b.loft([(p,.026,.034) for p in P],'brushed','2a3a34',6);b.loft([(p,.026,.034) for p in((x,.0,-.34),(x,.09,-.31),(x,.27,-.22),(x,.43,-.13))],'brushed','2a3a34',6);b.cyl((x,.16,-.27),(x,.16,.26),.014,.014,'brushed','2a3a34',5)
        for z in(-.34,.30): b.box((x,.012,z),(.09,.024,.11),'brushed','2a3a34',.006)
        if x: b.loft([((x,.42,.22),.022,.022),((x,.60,.25),.022,.022),((x,.665,.20),.024,.024),((x,.67,.0),.024,.030),((x,.67,-.20),.022,.026),((x,.70,-.30),.018,.018)],'brushed','2a3a34',6);b.loft([((x,.66+.045*np.sin(a),.245+.045*np.cos(a)),.014,.014) for a in np.linspace(1.6,-3.2,9)],'brushed','2a3a34',5)
    b.cyl((-.84,.16,0),(.84,.16,0),.014,.014,'brushed','2a3a34',5);b.colbox((0,.45,0),(1.9,.9,.5));b.save('bench',.6,12)
    b=B(4);C='2c4a40';b.lathe([(.30,0),(.31,.03),(.27,.06)],'brushed',C,16);b.lathe([(.245,.05),(.245,.80)],'brushed','1c2422',14,cap=False) # a slatted litter bin under a domed lid
    for i in range(18): a=i*np.pi/9;c,q=np.cos(a),np.sin(a);b.loft([((c*.275,.06,q*.275),.014,.030),((c*.305,.45,q*.305),.014,.030),((c*.325,.84,q*.325),.014,.030)],'brushed',C,4,smooth=False,phase=.785-0*a)
    for y,q in((.10,.292),(.78,.334)): b.loft([((np.cos(a)*q,y,np.sin(a)*q),.012,.020) for a in np.linspace(0,2*np.pi,19)],'gold' if y>.5 else 'brushed','b08a50' if y>.5 else C,5)
    b.lathe([(.335,.835),(.35,.86),(.335,.885),(.25,.885),(.245,.80)],'brushed',C,18,cap=False);b.lathe([(.25,.79),(.13,.76),(.01,.78)],'leather','2a2c30',12)
    for i in range(3): a=i*2.094+.5;b.cyl((np.cos(a)*.31,.87,np.sin(a)*.31),(np.cos(a)*.31,1.10,np.sin(a)*.31),.016,.016,'brushed',C,6)
    b.lathe([(.36,1.09),(.37,1.11),(.32,1.18),(.20,1.245),(.06,1.27),(.045,1.30),(.05,1.33),(.01,1.355)],'brushed',C,18);b.lathe([(.35,1.092),(.01,1.12)],'brushed','1c2422',12,cap=False)
    for c,x,z,t in(('d84030',.08,.05,20),('f0e8d8',-.09,.02,70),('3a78a8',0,-.10,140)):
        with b.at((x,.80,z),(35,t,20)): b.lathe([(.034,0),(.036,.01),(.036,.12),(.03,.13)],'paint',c,8)
    b.save('bin',.6)
    b=B(5);C='c83c26';b.lathe([(.19,0),(.20,.015),(.20,.05),(.135,.065),(.125,.10),(.120,.42),(.128,.45),(.165,.46),(.165,.50),(.128,.51),(.130,.55),(.115,.62),(.075,.68),(.035,.705),(.035,.75),(.012,.755)],'paint',C,18)
    for i in range(8): a=i*np.pi/4;[b.lathe([(.016,y),(.016,y+.022),(.006,y+.026)],'brushed','a0a4a4',6,(np.cos(a)*q,0,np.sin(a)*q)) for y,q in((.05,.168),(.50,.147))]
    def port(yaw,y,R,L_): # a capped outlet
        with b.at((0,y,0),(0,yaw,0)):
            with b.at((0,0,0),(90,0,0)): b.lathe([(R*.86,.09),(R*.86,L_),(R*1.16,L_+.004),(R*1.16,L_+.05),(R*.9,L_+.062),(R*.34,L_+.066),(R*.34,L_+.10),(R*.1,L_+.104)],'paint','e8e0cc',14)
    port(0,.34,.082,.13);port(90,.38,.056,.12);port(-90,.38,.056,.12)
    for q in(-1,1): b.loft([((q*(.20-.075*u),.375-.10*np.sin(u*np.pi),.03+.075*u),.006,.006) for u in np.linspace(0,1,8)],'brushed','8a9090',4)
    b.save('hydrant',.4)
    b=B(6);b.box((0,.5,0),(2.2,1,2.2),CC,'d8dce4',.12);b.box((0,1.0,0),(1.9,.06,1.9),'dirt','806048');P=[(0,1,0),(.1,2.5,.05),(-.05,4.2,0)];b.loft([(p,.14-.03*i,.14-.03*i) for i,p in enumerate(P)],'bark','ffffff',7);from_=__import__('nature').clump;[from_(b,(np.cos(i*1.26)*1.2,5+.4*(i%2),np.sin(i*1.26)*1.2),1.2,9,'bloom' if 0 else 'broad','7ab050',1.8,np.array([0,4.6,0])) for i in range(5)];b.box((0,.2,1.12),(1.8,.06,.04),'paint','40ffa0',emit=2.);b.colbox((0,.5,0),(2.2,1,2.2));b.save('streettree',2)
    for k in range(4): # animated-looking hologram boards on posts
        b=B(7+k);c=NE[k];b.box((0,-.2,0),(5.2,.4,.5),'brushed','303848',.05);[b.box((s*2.5,2.6,0),(.12,5.4,.3),'brushed','40485a') for s in(-1,1)];b.box((0,5.4,0),(5.2,.2,.4),'brushed','303848');b.box((0,2.6,0),(4.8,5.,.03),'paint',c,kind='h',emit=.35)
        if k==0: [b.loft([((np.cos(a)*r,2.7+np.sin(a)*r,.1),.09,.09) for a in np.linspace(.3,5.4,16)],'paint',c,5,kind='h',emit=1.6) for r in(1.5,1.1)]
        elif k==1: [b.rock((np.cos(a)*1.0,2.7+np.sin(a)*1.0,.1),(.5,.8,.1),'paint',NE[1+i%2],1,0,2,0,kind='h',emit=1.3) for i,a in enumerate(np.linspace(0,5.2,6))]
        elif k==2: b.lathe([(.3,1),(1.1,1.3),(1.2,2.4),(.2,2.5)],'paint',c,12,kind='h',emit=1.4);[b.loft([((x,3,.1),.05,.05),((x+.2,3.5,.1),.09,.09),((x-.1,4.1,.1),.02,.02)],'paint','ffffff',5,kind='h',emit=1.2) for x in(-.4,.1,.6)]
        else: b.loft([((-1.6,2.6,.1),.02,.1),((-.6,2.9,.1),.8,.3),((.6,2.7,.1),.5,.2),((1.2,2.7,.1),.06,.1),((1.8,2.7,.1),.6,.05)],'paint',c,8,kind='h',emit=1.4)
        for i in range(4): glyph(b,(-1.5+i,.75,.1),0,.5,'ffffff',70+k*4+i,1.6)
        b.save(f'holo_{k}',0)
def mono():
    b=B(1)
    with b.collide(): b.box((0,0,0),(50,1.6,2.0),CC,'c0c4d0',.15);b.loft([((0,-14,0),1.3,1.3),((0,-4,0),.95,.95),((0,-1.6,0),2.3,1.5),((0,-.8,0),2.5,1.6)],CC,'b0b4c0',8,smooth=False)
    [b.box((0,-.3,s*1.05),(50,.16,.08),'paint','30d8ff',emit=2.4) for s in(-1,1)];b.box((0,.9,0),(50,.25,.7),'brushed','8890a0');b.save('mono_track',4,split=9.)
    b=B(2)
    for i in range(4):
        x=(i-1.5)*13;z=0;b.loft([((x-6.2,2.6,0),1.45,1.5),((x-5.8,2.6,0),1.6,1.65),((x+5.8,2.6,0),1.6,1.65),((x+6.2,2.6,0),1.45,1.5)],'paint','e4e8f0',12,sq=.6);[b.box((x-4.6+j*2.3,3.0,s*1.55),(1.9,1.1,.14),'paint','ffe8c0',.04,emit=1.6) for j in range(5) for s in(-1,1)];[b.box((x,1.75,s*1.5),(11.8,.18,.1),'paint','ff3a8c',emit=2.4) for s in(-1,1)]
        i<3 and b.box((x+6.5,2.5,0),(1.2,2.5,2.2),'leather','404048')
    for s in(-1,1): b.loft([((s*25.6,2.6,0),1.5,1.5),((s*27.4,2.4,0),1.15,1.2),((s*28.8,2.0,0),.4,.5)],'glassdark','ffffff',12,sq=.7)
    b.save('mono_train',0)
def koi():
    b=B(3);R=[((0,0,-22),.6,.8),((0,.2,-19),3.4,3.8),((0,.4,-12),5.2,6.4),((0,.4,-3),5.6,7.2),((0,.2,8),4.2,5.6),((0,0,18),2.2,3.2),((0,0,25),.8,1.8)];R=[((z,y,x) if 0 else c,a,d) for c,a,d in R for x,y,z in[c]];b.loft(R,'paint','ff7a4a',12,kind='h',emit=1.,tints=['ff9a5a','ff6a4a','ffe0c0','ff5a4a','ffe8d0','ff6a4a','ff9a5a'])
    F=lambda V,c='ffb080':b.poly(V,[tuple(range(len(V)))],'paint',c,orient=False,kind='h',emit=.8)
    F([(0,0,24),(0,9,38),(0,5,34),(0,1,33)]);F([(0,0,24),(0,-9,37),(0,-5,34),(0,1,33)]);F([(0,6.8,-8),(0,12,2),(0,10,8),(0,5.6,9)]);[F([(s*4.8,-1,-10),(s*14,-5,-2),(s*12,-5,3),(s*4.4,-1.5,-4)]) for s in(-1,1)];[F([(s*3,-3,8),(s*8,-7,14),(s*2,-3,13)]) for s in(-1,1)];[b.loft([((s*1.5,-1,-22),.2,.2),((s*3,-3,-25),.12,.12),((s*3.6,-5,-26),.02,.02)],'paint','ffe0c0',4,kind='h') for s in(-1,1)];[b.rock((s*2.9,1.6,-18.5),(.7,.8,.8),'paint','ffffff',1,0,2,0,kind='h',emit=2.) for s in(-1,1)];b.save('koi',0)
def fruit(b,k,p,r):
    """one piece of produce, sitting at p. 0 apple 1 orange 2 lime 3 bananas 4 aubergine 5 cabbage 6 potato 7 tomato"""
    x,y,z=p;v=lambda c,q=.14:hexc(c)*(1-q+2*q*r.random())
    ball=lambda R,h,c: b.lathe([(R*f,h*g) for f,g in [(.02,.0),(.62,.12),(.95,.36),(1.,.55),(.86,.80),(.50,.96),(.02,1.)]],'paint',c,8)
    with b.at(p,(0,r.normal()*14 if k==3 else r.random()*360,0)):
        if k==0: b.lathe([(.012,.010),(.046,0),(.072,.030),(.077,.070),(.064,.112),(.030,.126),(.006,.108)],'paint',v(['b8281e','c8482a','a8b040'][int(r.integers(3))]),8,(0,0,0));b.cyl((0,.105,0),(.012,.155,.004),.006,.004,'bark','5a4028',3)
        elif k==1: ball(.076,.144,v('e88424'));b.rock((0,.142,0),(.012,.006,.012),'paint','5a7030',1,0,2,0)
        elif k==2: b.loft([((-.078,.052,0),.006,.006),((-.060,.054,0),.034,.034),((0,.056,0),.056,.056),((.060,.054,0),.034,.034),((.080,.052,0),.005,.005)],'paint',v('7ca832'),8)
        elif k==3:
            for q in range(5):
                a=(q-2)*.30;c,s_=np.cos(a),np.sin(a);b.loft([((.02*s_,.17,-.01),.010,.010),((.05*s_,.155,.03*c+.01),.018,.018),((.13*s_,.100,.10*c),.023,.024),((.19*s_,.050,.17*c),.021,.022),((.22*s_,.030,.23*c),.008,.008)],'paint',v('ecc02c',.08),6)
            b.cyl((0,.16,-.03),(0,.185,0),.018,.014,'paint','6a5a28',5)
        elif k==4: b.loft([((-.13,.050,0),.012,.012),((-.10,.052,0),.042,.042),((0,.052,.01),.050,.050),((.09,.045,.02),.034,.034),((.13,.042,.03),.020,.020)],'paint',v('3a1a44'),8);b.loft([((.115,.042,.026),.030,.030),((.15,.042,.032),.014,.014),((.19,.055,.04),.010,.010)],'paint','5a7a3a',6)
        elif k==5:
            ball(.108,.20,v('8cb060'))
            for a in np.arange(5)*1.257: c,s_=np.cos(a),np.sin(a);b.loft([((c*.05,.004,s_*.05),.05,.010),((c*.125,.06,s_*.125),.085,.010),((c*.135,.135,s_*.135),.070,.008),((c*.115,.180,s_*.115),.018,.006)],'paint',v('5c8a3c'),6)
        elif k==6: e=r.random()*.02;b.loft([((-.085,.046,0),.012,.010),((-.060,.050,e),.044,.040),((0,.048,0),.056,.046),((.055,.050,-e),.042,.038),((.080,.044,0),.012,.010)],'paint',v('b08a5a'),7)
        else:
            ball(.074,.118,v('c42a1c'))
            for a in np.arange(5)*1.257: b.loft([((0,.120,0),.010,.004),((np.cos(a)*.045,.112,np.sin(a)*.045),.002,.002)],'paint','4a7a2c',3)
def grocery():
    """Night Orchard Market: walk in, everything on the shelves is an object"""
    b=B(9);W,D,H=34,24,5.2;r=b.r
    with b.collide():
        wall(b,(-W/2,-D/2),(W/2,-D/2),0,H,.5,CC,'c8ccd8');wall(b,(-W/2,D/2),(-W/2,-D/2),0,H,.5,CC,'c8ccd8');wall(b,(W/2,D/2),(W/2,-D/2),0,H,.5,CC,'c8ccd8');b.box((0,H+.3,0),(W+1,.7,D+1),CC,'d8dce4',.1)
        [b.box((x,H/2,D/2),(.6,H,.7),CC,'a0a8b8',.06) for x in(-W/2,-10.5,-3.4,3.4,10.5,W/2)];b.box((0,.35,D/2),(0.01,.01,.01),CC);[b.box((s*(3.4+6.8),.3,D/2),(13.4,.6,.3),CC,'a0a8b8') for s in(-1,1)];b.box((0,4.4,D/2),(W,1.6,.5),CC,'70788a',.05)
        [b.colbox((s*10.2,2,D/2),(13.4,4,.1)) for s in(-1,1)]
    [b.box((s*(3.4+3.5+7.1*k),2.1,D/2),(6.7,3.1,.04),'glassdark','c0e0f0',kind='g') for s in(-1,1) for k in(0,1)]
    sign(b,(0,6.6,D/2+.4),0,9,1.0,'40ffa0',5);[b.rock((s*8.4,6.7,D/2+.5),(.75,.72,.3),'paint',c,2,0,2,0,emit=2.) for s,c in((-1,'ff5a30'),(1,'ffb030'))];roofkit(b,H+.6,W,D,3);[b.box((-W/2+1.7+i*3.4,3.3,D/2+1.3),(3.3,.1,2.2),'fabric','3a8a5a' if i%2 else 'f4f0e4') for i in range(10)]
    with b.collide(),b.indoor():
        b.box((0,.06,0),(W-.4,.24,D-.4),'marble','d8d2c4');b.box((0,H-.1,0),(W-.4,.1,D-.4),'paint','f0ece2');o=b.solid;b.solid=False
        for i in range(17): # a floor laid in squares, every other one darker
            for j in range(12):
                if (i+j)%2: x0,z0=-16.7+i*1.97,-11.7+j*1.95;b.poly([(x0,.183,z0),(x0,.183,z0+1.95),(x0+1.97,.183,z0+1.95),(x0+1.97,.183,z0)],[(0,1,2,3)],'marble','8ea89c',orient=False)
        for z,x0,x1 in((-D/2+.27,-W/2,W/2),): b.box((0,2.4,z),(W-.5,4.6,.04),'tile','e8ece4')
        for s_ in(-1,1): b.box((s_*(W/2-.27),.75,0),(.05,1.5,D-.5),'tile','4e8a78');b.box((s_*(W/2-.28),1.54,0),(.09,.09,D-.5),'planks',hexc('b08a5a')*1.75);b.box((s_*(W/2-.27),3.3,0),(.04,3.4,D-.5),'paint','e4d8bc')
        b.box((0,3.95,-D/2+.34),(W-.5,1.1,.10),'planks',hexc('2c5a4c')*1.,.02);[glyph(b,(-13.6+1.7*i,3.95,-D/2+.42),0,.42,'f4ecd8',700+i,.5) for i in range(17) if i%6!=5]
        for x in range(-15,16,3): b.box((x,H-.17,0),(.05,.05,D-.5),'brushed','c8ccc8')
        for z in(-9,-4.5,0,4.5,9): b.box((0,H-.17,z),(W-.5,.05,.05),'brushed','c8ccc8')
        b.loft([((-16.2,H-.75,z),.34,.34) for z in(-11.6,11.4)],'brushed','a8b4b0',12);[b.loft([((-16.2,H-.75,z),.38,.38),((-16.2,H-.75,z+.12),.38,.38)],'brushed','8a9894',12) for z in range(-10,11,4)]
        # the baker's corner, along the right-hand wall
        b.box((15.7,.62,-3.),(1.5,.95,9.4),'planks',hexc('a87a4c')*1.75,.03);b.box((15.7,1.12,-3.),(1.64,.06,9.6),'marble','ece6da',.01);[b.box((16.35,1.75+.62*q,-3.),(.62,.05,9.2),'planks',hexc('b88a5a')*1.75,.01) for q in range(3)];[b.box((16.35,2.2,-7.6+2.3*q),(.62,2.0,.06),'planks',hexc('8a6440')*1.75) for q in range(5)]
        for q in range(3):
            for j in range(21):
                z=-7.35+j*.43;c=hexc(['c88844','b87438','d8a45c'][(j//5+q)%3])*(.88+.24*r.random());k=(j//5+q)%4
                if (j%5)==4: continue
                with b.at((16.28,1.78+.62*q,z),(0,r.normal()*7,0)):
                    if k==0: b.loft([((-.24,.05,0),.02,.02),((-.17,.075,0),.075,.07),((0,.085,0),.095,.085),((.17,.075,0),.075,.07),((.24,.05,0),.02,.02)],'paint',c,8);[b.box((e*.10,.166,0),(.02,.012,.10),'paint','f0dcb0') for e in(-1,0,1)]
                    elif k==1: b.lathe([(.10,0),(.155,.03),(.165,.07),(.13,.125),(.07,.155),(.01,.165)],'paint',c,12);b.box((0,.166,0),(.02,.012,.18),'paint','f0dcb0');b.box((0,.166,0),(.18,.012,.02),'paint','f0dcb0')
                    elif k==2: [b.loft([((-.30,.035+.06*(e%2),(e-1)*.075),.012,.012),((0,.045+.06*(e%2),(e-1)*.075),.038,.036),((.28,.035+.06*(e%2),(e-1)*.075),.012,.012)],'paint',c,6) for e in range(3)]
                    else: b.box((0,.10,0),(.34,.17,.17),'paint',c,.05);b.box((0,.185,0),(.30,.02,.13),'paint',hexc('8a5228'),.01)
        for j in range(9): # what is under glass on the counter
            z=-7.0+j*1.0;b.lathe([(.14,0),(.03,.02),(.03,.09),(.17,.11),(.17,.12)],'paint','ffffff',12,(15.35,1.15,z))
            if j%3==0: b.lathe([(.14,0),(.145,.09),(.10,.11),(.0,.11)],'paint',['5a3020','f0d0d8','e8d8b0'][j//3],12,(15.35,1.27,z));[b.rock((15.35+.09*np.cos(a),1.39,z+.09*np.sin(a)),(.018,.018,.018),'paint','c82a30',1,0,2,0) for a in np.arange(6)*1.047]
            else: [b.lathe([(.032,0),(.045,.04),(.05,.045),(.03,.085),(.0,.095)],'paint',['c88844','5a3020','f0c8d0'][(j+e)%3],7,(15.35+.085*np.cos(e*1.57),1.27,z+.085*np.sin(e*1.57))) for e in range(4)]
        [b.lathe([(.02,.62),(.05,.60),(.24,.10),(.25,0),(.23,0)],'brushed','2c5a4c',12,(15.5,2.9,z)) or b.rock((15.5,2.93,z),(.09,.09,.09),'paint','ffe0b0',1,0,2,0,emit=2.2) or b.cyl((15.5,3.5,z),(15.5,H-.1,z),.012,.012,'leather','20242a',3) for z in(-6.5,-3,.5)]
        # flowers by the door
        for j in range(9):
            x,y,z=14.2+.62*(j%3),.18+.22*(j//3),10.9-.52*(j//3);b.lathe([(.13,0),(.17,.30),(.18,.32),(.15,.31)],'brushed','8a9a9c',10,(x,y,z));c=['e86a80','f4ecd8','e8b040','a878c8','d84a3a'][j%5];[b.card((x+.06*np.cos(a),y+.30,z+.06*np.sin(a)),(np.cos(a)*.35,1,np.sin(a)*.35),(-np.sin(a),0,np.cos(a)),.34,.48,'flower',c,(0,1,.3),1.,.06) for a in np.arange(6)*1.047];[b.card((x,y+.28,z),(np.cos(a)*.5,1,np.sin(a)*.5),(-np.sin(a),0,np.cos(a)),.3,.36,'fern','6a9a50',(0,1,.3),.8,.06) for a in np.arange(3)*2.1+.5];y>.3 and b.box((x,y/2+.09,z),(.6,y-.18,.5),'planks',hexc('9a7248')*1.75,.01)
        # baskets by the door
        for j in range(6): b.loft([((2.5,.20+j*.075,10.6),.21,.15),((2.5,.42+j*.075,10.6),.25,.19)],'paint','2c7a62',4,smooth=False,cap=False)
        b.solid=o
        for x in range(-12,13,6): [b.box((x,H-.22,z),(.5,.12,5),'paint','fff8ec',emit=1.9) for z in(-6,3)];b.mark('shop',(x,H-1.0,-1.5)) if x%12==0 else None
        def item(k,p):
            c=['d8402c','2c6ab0','e8b030','3a8a4a','e86aa0','6a3a8a','f0f0e8','30a8a8'][r.integers(8)];x,y,z=p
            if k==0: b.lathe([(.040,0),(.042,.01),(.042,.12),(.036,.13)],'paint',c,6,p);b.lathe([(.0435,.03),(.0435,.10)],'paint','ffffff' if c!='f0f0e8' else 'd84030',6,p,cap=False)
            elif k==1: h=.22+.12*r.random();b.box((x,y+h/2,z),(.17,h,.07),'paint',c);b.box((x,y+h*.6,z+.036),(.11,h*.35,.004),'paint','fff4dc')
            elif k==2: b.lathe([(.045,0),(.05,.03),(.05,.18),(.02,.25),(.02,.29)],'paint',c,7,p);b.lathe([(.024,.28),(.024,.31)],'paint','ffffff',6,p)
            elif k==3: b.lathe([(.05,0),(.055,.02),(.05,.11),(.052,.12)],'paint',['a02c2c','c87820','6a3a20','8a3058','b8a030'][r.integers(5)],7,p);b.lathe([(.0565,.035),(.0545,.085)],'paint','f4ecd8',7,p,cap=False);b.lathe([(.056,.115),(.056,.145)],'gold','ffffff',7,p)
            elif k==4: b.loft([((x,y,z),.080,.004),((x,y+.025,z),.076,.022),((x,y+.10,z),.082,.040),((x,y+.175,z),.076,.022),((x,y+.20,z),.080,.004)],'paint',c,8);b.box((x,y+.105,z+.040),(.075,.06,.004),'paint','fff4dc') # a bag of crisps
            elif k==5: b.box((x,y+.11,z),(.10,.22,.10),'paint','f4f4f0');b.poly([(x-.05,y+.22,z-.05),(x+.05,y+.22,z-.05),(x+.05,y+.22,z+.05),(x-.05,y+.22,z+.05),(x-.05,y+.28,z),(x+.05,y+.28,z)],[(0,1,5,4),(3,2,5,4),(0,3,4),(1,2,5)],'paint',c);b.box((x,y+.1,z+.051),(.1,.08,.002),'paint',c)
        for a,x in enumerate((-9.5,-4.8,0,4.8,9.5)): # aisles
            b.colbox((x,1.0,-1.5),(1.1,2.0,10));o=b.solid;b.solid=False;b.box((x,1.0,-1.5),(.06,1.9,10),'brushed','d8dce4');b.box((x,.2,-1.5),(1.05,.18,10),'brushed','a8b0bc')
            for lv in range(4):
                y=.30+.45*lv
                for s in(-1,1):
                    b.box((x+s*.28,y,-1.5),(.48,.03,10),'brushed','e4e8ec');b.box((x+s*.525,y,-1.5),(.012,.06,10),'paint','ffe060');z=-6.35;k=None
                    while z<3.35:
                        k=int(r.integers(6)) if k is None or r.random()<.18 else k;p=(x+s*.36,y+.016,z)
                        with b.at((p[0],p[1],p[2]),(0,90*s,0)): item(k,(0,0,0));r.random()<.5 and item(k,(0,0,-.16))
                        z+=[.095,.185,.115,.125,.22,.125][k]
            b.cyl((x-.7,3.6,3.6),(x-.7,H-.1,3.6),.012,.012,'leather','20242a',3);b.cyl((x+.7,3.6,3.6),(x+.7,H-.1,3.6),.012,.012,'leather','20242a',3);board(b,(x,3.4,3.7),0,3,.34,'f4ecd8','2c5a4c',60+a,two=True,em=.4,fr='b08a5a');b.solid=o
        # chilled wall
        b.box((0,1.2,-D/2+.7),(W-5,2.4,1.0),'brushed','e8ecf0',.04)
        for i in range(int((W-6)/1.5)):
            x=-W/2+3.8+i*1.5;b.box((x,1.3,-D/2+1.22),(1.4,2.0,.03),'paint','d8f0ff',emit=.7)
            for lv in range(4): [item([2,5,0,3][(i+lv)%4],(x-.55+.14*j,.36+.5*lv,-D/2+1.31)) for j in range(9)];b.box((x,.34+.5*lv,-D/2+1.32),(1.4,.02,.18),'brushed','ffffff')
            b.box((x,1.3,-D/2+1.46),(1.42,2.1,.02),'glassdark','d0ecff',kind='g');b.box((x+.7,1.3,-D/2+1.45),(.04,2.1,.05),'brushed','8890a0')
        # produce: two crates to a stand, the pile tidy at the back and picked over at the front
        for i in range(8):
            x=-14.2+(i%2)*2.7;z=-6.5+(i//2)*3.1;t=-1 if i%2 else 1;b.colbox((x,.5,z),(1.5,1.,2.5));o=b.solid;b.solid=False
            [b.box((x+q*.62,.42,z+e*1.05),(.07,.84,.07),'brushed','2c4a40') for q in(-1,1) for e in(-1,1)];b.box((x,.34,z),(1.3,.05,2.2),'brushed','2c4a40');[b.box((x-.1+.3*e,.50,z-.6+.9*e),(.62,.30,.80),'planks',hexc('b0885a')*1.75,.02) for e in(0,1)]
            with b.at((x,.86,z),(0,0,t*13)):
                b.box((0,.02,0),(1.42,.05,2.46),'planks',hexc('8a6844')*1.75,.01)
                for q in(-1,1): # crate
                    b.box((0,.055,q*.62),(1.36,.03,1.16),'planks',hexc('d8b888')*1.75);[b.box((e*.68,.12,q*.62),(.03,.16,1.18),'planks',hexc('c8a070')*1.75,.005) for e in(-1,1)];[b.box((0,.12,q*.62+e*.585),(1.38,.16,.03),'planks',hexc('c8a070')*1.75,.005) for e in(-1,1)]
                    k=[0,1,7,2,5,3,6,4,1,0,6,7,3,5,4,2][i*2+(q>0)];dx,dz=[(.158,.158),(.158,.158),(.15,.15),(.17,.125),(.27,.27),(.46,.27),(.18,.14),(.36,.125)][k];nx,nz=int(1.28/dx),int(1.10/dz)
                    for ly in range(2):
                        for a in range(nx-ly):
                            for c in range(nz-ly):
                                X=(a-(nx-ly-1)/2)*dx;Z=(c-(nz-ly-1)/2)*dz
                                if ly and (X*t>.22 or r.random()<.12): continue # taken
                                fruit(b,k,(X+r.normal()*.008,.07+ly*(.155 if k==5 else .10 if k!=3 else .12),q*.62+Z+r.normal()*.008),r)
                    b.box((t*.74,.25,q*.62),(.015,.17,.24),'paint','f8f2e0');b.box((t*.75,.28,q*.62),(.012,.03,.16),'paint','2c5a4c');b.box((t*.75,.22,q*.62),(.012,.05,.09),'paint','c83a28')
            b.solid=o
        # checkouts
        for x in(6.,10.5):
            b.box((x,.55,7.4),(1.1,.78,3.2),'paint','ece8dc',.04);b.box((x,.22,7.4),(1.0,.14,3.1),'brushed','30383a');b.box((x,.60,7.4),(1.13,.16,3.22),'paint','2c7a62',.01);b.box((x,.97,7.4),(1.2,.06,3.3),'brushed','c8d0d0',.01);b.box((x-.08,1.005,6.7),(.62,.02,1.8),'leather','26282c');b.box((x+.42,1.06,6.7),(.05,.10,1.9),'brushed','a8b0b0',.01);[b.box((x-.08,1.05,q),(.60,.05,.05),'paint','e8b030',.01) for q in(6.35,7.1)];b.box((x-.85,.95,8.2),(.5,.06,.6),'brushed','a8b0b0',.01);b.box((x-.85,.5,8.2),(.4,.9,.5),'paint','ece8dc',.02);b.box((x+.05,1.06,8.0),(.42,.02,.34),'glassdark','202a30');b.box((x+.1,1.3,8.6),(.5,.36,.08),'glassdark','ffffff',.02);b.box((x+.1,1.3,8.55),(.42,.28,.02),'paint','60d0ff',emit=1.);[item(int(r.integers(6)),(x-.2+.4*r.random(),1.06,6.2+j*.3)) for j in range(6)];b.lathe([(.05,0),(.05,2.6)],'brushed','a0a8b4',6,(x-.6,0,8.7));b.rock((x-.6,2.75,8.7),(.2,.2,.2),'paint','40ffa0',1,0,2,0,emit=2.2)
        for i in range(5):
            with b.at((-9+i*.42,0,9.4)): [b.cyl((s*.26,.45,.4),(s*.26,1.0,-.3),.016,.016,'brushed','d8dce0',4) for s in(-1,1)];b.box((0,.72,.0),(.5,.36,.02),'brushed','c0c8d0');[b.box((s*.25,.72,0),(.02,.36,.75),'brushed','c0c8d0') for s in(-1,1)];b.box((0,.54,0),(.5,.02,.75),'brushed','c0c8d0');[b.rock((s*.22,.2,q),(.06,.06,.03),'leather','202020',1,0,2,0) for s in(-1,1) for q in(-.3,.3)]
    b.save('grocery',2.5,8)
def tops(b,seed,wc,rc,wh,TR,ac,W,D,F,H,dress,gab):
    """everything above the ground floor for houses 7 to 12, each with an outline of its own: foursquare, dutch barn, low modern, turreted, steep cottage, tall front gable"""
    Y=F+H;hw=D/2
    def pane(x,y,w,h,round_=0): # a window on the plane z=0
        b.box((x,y,.04),(w+.24,h+.24,.10),'plaster',TR,.01);b.box((x,y,.08),(w,h,.06),'glassdark','a8c0c8');b.box((x,y,.115),(.05,h,.02),'plaster',TR);b.box((x,y,.115),(w,.05,.02),'plaster',TR);b.box((x,y-h/2-.12,.10),(w+.34,.08,.20),'plaster',TR,.01)
    def slab(p,q,x0,x1,th=.2): # a roof plane between two (z,y) points, running x0..x1
        (z0,y0),(z1,y1)=p,q;n=np.array([-(y1-y0),z1-z0]);n=n/np.hypot(*n)*th;n=n if n[1]>0 else -n
        b.poly([(x,y+e*n[1],z+e*n[0]) for x in(x0,x1) for z,y,e in((z0,y0,0),(z1,y1,0),(z1,y1,1),(z0,y0,1))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],rc,'ffffff')
    def ends(P,x,shingle=False): # boarded gable ends under a profile of (z,y) running eave, ..., ridge
        zz=[q[0] for q in P];yy=[q[1] for q in P];G=yy[-1]-yy[0];n=int(round(G/.242))
        for sg in(-1,1):
            with b.at((sg*x,0,0),(0,90*sg,0)):
                b.poly([(e*q,yy[k_],-.15) for k_,q in enumerate(zz) for e in((-1,1) if q>1e-3 else (1,))],[tuple([2*k_ for k_ in range(len(zz)-1)]+[2*(len(zz)-1)]+[2*k_+1 for k_ in range(len(zz)-2,-1,-1)])],'plaster',wc,orient=False)
                for i in range(n):
                    y0,y1=yy[0]+G*i/n,yy[0]+G*(i+1)/n;a0,a1=np.interp([y0,y1],yy,zz);b.poly([(-a0,y0,.042),(a0,y0,.042),(a1,y1,.014),(-a1,y1,.014)],[(0,1,2,3)],'thatch' if shingle else 'plaster',(hexc('8c7458')*(.84+.24*((i*7)%4)/3)) if shingle else wh*(.90+.10*((i*7)%4)/3),orient=False)
                for (z0,y0),(z1,y1) in zip(P[:-1],P[1:]): [b.loft([((s*z0,y0-.02,.36),.09,.15),((s*z1,y1-.02,.36),.09,.15)],'plaster',TR,4,smooth=False,phase=.785) for s in(-1,1)]
                pane(0,yy[0]+G*.42,.95,1.15)
    def floor2(): # a whole second storey on the same plan
        dy=H+.16
        with b.collide(): b.box((0,Y+.16+H/2,0),(W+.24,H,D+.24),'plaster',wc)
        b.box((0,Y+.10,0),(W+.62,.20,D+.62),'plaster',TR,.03);fo=[(2.4,1.3,.75,1.45),(5.6,1.3,.75,1.45),(8.6,1.3,.75,1.45)];si=[(2.4,1.1,.75,1.4),(6.1,1.1,.75,1.4)]
        for o,yaw,L_,ops in(((-W/2,dy,D/2+.15),0,W,fo),((W/2,dy,-D/2-.15),180,W,fo),((W/2+.15,dy,D/2),90,D,si),((-W/2-.15,dy,-D/2),-90,D,si)):
            with b.at(o,(0,yaw,0)): dress(L_,ops,yaw+1);[pane(u,F+q+h/2,w,h) for u,w,q,h in ops]
        return Y+.16+H
    def stack(x,z,y0,h,m=ST_): b.box((x,y0+h/2,z),(1,h,.9),m,'ffffff',.06);b.box((x,y0+h+.08,z),(1.25,.2,1.15),CC,'ffffff',.04);[b.lathe([(.16,0),(.13,.42),(.16,.45)],'rooftile','d8c0b0',8,(x+q*.24,y0+h+.15,z)) for q in(-1,1)]
    def hip(y,o,rise,rl,th=.18): # hipped roof with a deep eave
        a,c=W/2+o,hw+o;b.box((0,y+.06,0),(2*a,.14,2*c),'plaster',TR,.02);b.poly([(-a,y+.12,-c),(a,y+.12,-c),(a,y+.12,c),(-a,y+.12,c),(-rl,y+rise,0),(rl,y+rise,0)],[(0,1,2,3),(3,2,5,4),(1,0,4,5),(0,3,4),(2,1,5)],rc,'ffffff');b.box((0,y+rise+.02,0),(2*rl+.3,.18,.34),rc,'d8d0c8',.05)
        for sx in(-1,1):
            for sz in(-1,1): b.loft([((sx*a,y+.18,sz*c),.10,.10),((sx*rl,y+rise+.05,0),.10,.10)],rc,'d8d0c8',5)
        for k in range(int(2*a/.62)): [b.box((-a+.4+k*.62,y-.06,sz*(c-.22)),(.09,.14,.42),'plaster',TR) for sz in(-1,1)] # brackets under the eave
    if seed==7:
        y=floor2()
        with b.collide(): hip(y,.75,2.7,1.5)
        stack(3.2,-1.4,y+.6,2.6);b.box((0,y+1.22,2.2),(2.3,1.25,2.6),'plaster',wh*.95)
        with b.at((0,y+1.25,3.52)): pane(0,0,1.5,.75)
        b.poly([(-1.5,y+1.84,3.95),(1.5,y+1.84,3.95),(1.5,y+1.84,.6),(-1.5,y+1.84,.6),(0,y+2.62,2.7),(0,y+2.62,.6)],[(0,1,2,3),(0,1,4),(1,2,5,4),(3,0,4,5),(2,3,5)],rc,'f0ece8')
    elif seed==8:
        P=[(hw+.12,Y),(hw*.66,Y+2.55),(0,Y+3.95)]
        with b.collide():
            for s in(-1,1): slab((s*(hw+.75),Y-.22),(s*hw*.68,Y+2.55),-W/2-.6,W/2+.6);slab((s*(hw*.68+.10),Y+2.50),(0,Y+3.97),-W/2-.6,W/2+.6)
        ends(P,W/2+.15);b.box((0,Y+4.12,0),(W+1.3,.18,.4),rc,'d8d0c8',.05);stack(-4.2,.2,Y+2.6,2.4)
        for s in(-1,1): # a long shed dormer front and back
            b.box((0,Y+1.36,s*(hw-.92)),(7.4,2.1,1.9),'plaster',wh*.97)
            with b.at((0,Y+1.42,s*(hw+.03)),(0,0 if s>0 else 180,0)): [pane(x,0,1.15,1.15) for x in(-2.6,0,2.6)]
            slab((s*(hw+.40),Y+2.40),(s*1.6,Y+3.15),-4.1,4.1,.14)
        with b.at((W/2+.30,Y+3.2,0),(0,90,0)): b.box((0,.25,.35),(.16,.16,1.5),'planks','7a6048');b.cyl((0,.18,.95),(0,-.55,.95),.02,.02,'brushed','60605c',4) # a hoist beam nobody took down
    elif seed==9:
        with b.collide():
            for s in(-1,1): b.poly([(x,y,z) for x,y0,y1 in((-W/2-1.1,Y+1.55,Y+1.83),(W/2+1.3,Y+.35,Y+.63)) for y in(y0,y1) for z in(-hw-.9,hw+1.3)],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],'plaster','ece8de') if s>0 else None
            b.box((-4.2,Y-.2,-hw-.3),(2.3,5.2,1.0),'castle','ffffff',.08) # the chimney is the back wall's whole idea
        hy=lambda x:Y+1.50-(x+W/2+1.1)*1.2/(W+2.4)
        for s in(-1,1): # a clerestory strip under the tilted roof
            b.poly([(-W/2,Y,s*(hw-.02)),(W/2,Y,s*(hw-.02)),(W/2,hy(W/2),s*(hw-.02)),(-W/2,hy(-W/2),s*(hw-.02)),(-W/2,Y,s*(hw-.3)),(W/2,Y,s*(hw-.3)),(W/2,hy(W/2),s*(hw-.3)),(-W/2,hy(-W/2),s*(hw-.3))],[(0,1,2,3),(4,5,6,7)],'glassdark','ffe0b0',emit=.35);[b.box((x,(Y+hy(x))/2,s*hw),(.12,hy(x)-Y,.16),'planks','8a6848') for x in np.linspace(-W/2+.06,W/2-.06,9)];b.box((0,Y+.04,s*hw),(W+.3,.16,.30),'planks','8a6848',.02)
        for sg in(-1,1): b.poly([(sg*W/2,Y,-hw),(sg*W/2,Y,hw),(sg*W/2,hy(sg*W/2),hw),(sg*W/2,hy(sg*W/2),-hw)],[(0,1,2,3)],'planks','a88058',orient=False);b.poly([(sg*(W/2+.0),Y,-hw),(sg*(W/2+.0),Y,hw),(sg*(W/2+.0),hy(sg*W/2),hw),(sg*(W/2+.0),hy(sg*W/2),-hw)],[(3,2,1,0)],'planks','a88058',orient=False)
        [b.box((x,hy(x)-.08,.2),(.14,.20,D+2.0),'planks','7a5a40') for x in np.linspace(-W/2-.6,W/2+.8,8)] # rafters that run out past the glass
    elif seed==10:
        y=floor2();P=[(hw+.12,y),(0,y+3.6)]
        with b.collide():
            for s in(-1,1): slab((s*(hw+.62),y-.30),(0,y+3.62),-W/2-.55,W/2+.55)
        ends(P,W/2+.15,True);b.box((0,y+3.78,0),(W+1.2,.18,.36),rc,'d8d0c8',.05);stack(1.2,-1.6,y+1.4,3.2)
        gab(-2.9,3.6,y+.05,2.9,.2,hw+.55,wh)
        with b.at((-2.9,y+1.05,hw+.89)): pane(0,0,.9,1.2)
        cx,cz=W/2-.35,hw-.10;oc=lambda r0,y0,r1,y1,m,c:b.loft([((cx,y0,cz),r0,r0),((cx,y1,cz),r1,r1)],m,c,8,smooth=False,phase=np.pi/8) # the corner turret, hung off the upper floor
        oc(.35,Y-1.0,1.62,Y+.15,'plaster',hexc(ac));oc(1.70,Y+.10,1.70,Y+.34,'plaster',TR);oc(1.52,Y+.3,1.52,y+1.5,'plaster',wh);oc(1.72,y+1.40,1.80,y+1.66,'plaster',TR);b.lathe([(1.98,0),(1.45,.75),(.95,1.9),(.50,3.2),(.04,4.5)],rc,'ffffff',8,(cx,y+1.62,cz),smooth=False);b.lathe([(.03,0),(.10,.2),(.03,.4),(.015,1.1)],GD_,'d8b060',6,(cx,y+6.0,cz))
        for k in range(8):
            a=k*np.pi/4
            if np.sin(a)<-.8 or np.cos(a)<-.8 : continue
            with b.at((cx+np.cos(a)*1.40,0,cz+np.sin(a)*1.40),(0,90-np.degrees(a),0)): pane(0,Y+1.75,.62,1.35);b.box((0,y+.95,.03),(.9,.5,.06),'plaster',hexc(ac),.02)
    elif seed==11:
        P=[(hw+.12,Y),(hw*.62,Y+2.3),(0,Y+5.0)]
        with b.collide():
            for s in(-1,1): slab((s*(hw+1.05),Y-.62),(s*hw*.63,Y+2.32),-W/2-.6,W/2+.6,.26);slab((s*(hw*.63+.06),Y+2.24),(0,Y+5.02),-W/2-.6,W/2+.6,.26)
        ends(P,W/2+.15);b.box((0,Y+5.22,0),(W+1.3,.22,.5),rc,'d8c8b0',.08);stack(W/2+.55,-.8,-.0,Y+6.2)
        for sg in(-1,1): # timber framing over the boards
            with b.at((sg*(W/2+.15),0,0),(0,90*sg,0)):
                for y,w in((Y+.10,2*hw+.2),(Y+1.0,2*hw*.84),(Y+2.3,2*hw*.62)): b.box((0,y,.07),(w,.20,.10),'planks','5a4030',.01)
                [b.box((x,Y+1.65,.07),(.18,1.3,.10),'planks','5a4030',.01) for x in(-2.0,-.9,.9,2.0)];b.box((0,Y+3.3,.07),(.18,2.0,.10),'planks','5a4030',.01)
        for x in(-2.6,2.6): gab(x,2.3,Y+.55,1.9,.8,hw+.30,'f0e8d8');b.box((x,Y+.45,(hw+.3)/2+.6),(2.3,1.1,hw-1.0),'plaster','f0e8d8')
        for x in(-2.6,2.6):
            with b.at((x,Y+.95,hw+.63)): pane(0,0,.85,.95);[b.loft([((e*1.0,-.7,.03),.07,.07),((e*.62,.9,.03),.07,.07)],'planks','5a4030',4) for e in(-1,1)]
    else:
        P=[(hw+.12,Y),(0,Y+2.3)]
        with b.collide():
            for s in(-1,1): slab((s*(hw+.65),Y-.26),(0,Y+2.32),-W/2-.6,W/2+.6)
            b.box((-1.9,Y+1.4,.1),(5.4,3.0,D+.5),'plaster',wc);b.box((3.9,Y+1.6,-1.0),(1.0,4.2,.9),ST_,'ffffff',.06);b.box((3.9,Y+3.75,-1.0),(1.25,.2,1.15),CC,'ffffff',.04)
        ends(P,W/2+.15);gab(-1.9,5.4,Y+2.9,3.1,-hw-.10,hw+.36,wh);b.box((-1.9,Y+2.86,hw+.40),(5.5,.18,.12),'plaster',TR,.02)
        n=12;[b.box((-1.9-2.6+k*5.2/n,Y+1.42,hw+.37),(.05,2.9,.05),'plaster',TR) for k in range(n+1)] # board and batten
        with b.at((-1.9,0,hw+.36)): [pane(x,Y+1.65,1.0,1.5) for x in(-1.35,1.35)]
        with b.at((-1.9,0,hw+.70)): b.cyl((0,Y+4.05,-.02),(0,Y+4.05,.06),.55,.55,'plaster',TR,14);b.cyl((0,Y+4.05,.04),(0,Y+4.05,.09),.43,.43,'glassdark','a8c0c8',14)
        [b.box((x,Y+1.7,s*(hw+.36)),(.2,3.0,.1),'plaster',TR,.01) for x in(-4.6,.8) for s in(-1,1)]
GD_='gold'
def house(name,seed,wc,rc,flip):
    b=B(seed);W,D,H=11,8.5,2.9;SD='planks'
    with b.collide():
        b.box((0,.15,0),(W+.6,.5,D+.6),CC,'d0ccc4',.05);wd=[(2.4,1.7,.9,1.5,'r'),(5.6,1.1,0,2.2,'r'),(8.6,1.8,.9,1.5,'r')];F=.4;fr=('plaster','f4efe2',.12);wall(b,(-W/2,D/2),(W/2,D/2),F,F+H,.3,'plaster',wc,ops=wd,frame_=fr);wall(b,(-W/2,-D/2),(W/2,-D/2),F,F+H,.3,'plaster',wc,ops=[(3,1.6,.9,1.4,'r'),(8,2.2,.6,1.7,'r')],frame_=fr)
        for s in(-1,1): wall(b,(s*W/2,D/2),(s*W/2,-D/2),F,F+H,.3,'plaster',wc,ops=[(2.6,1.3,.9,1.4,'r'),(6,1.3,.9,1.4,'r')],frame_=fr)
        for s in(-1,1) if seed<7 else (): b.poly([(s*W/2-.15,F+H,-D/2-.1),(s*W/2-.15,F+H,D/2+.1),(s*W/2-.15,F+H+3.1,0),(s*W/2+.15,F+H,-D/2-.1),(s*W/2+.15,F+H,D/2+.1),(s*W/2+.15,F+H+3.1,0)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'plaster',wc);b.lathe([(.5,0),(.52,.12),(.36,.13)],'planks','fffaf0',12,(0,0,0),cap=False) if 0 else None
        a=np.degrees(np.arctan2(3.1,D/2))
        for s in(-1,1) if seed<7 else ():
            with b.at((0,F+H+1.42,s*(D/4+.35)),(s*a,0,0)): b.box((0,0,0),(W+1.3,.2,5.9),rc,'ffffff',.03)
        if seed<7: b.box((0,F+H+3.12,0),(W+1.4,.22,.5),rc,'d8d0c8',.05);b.box((3.4,F+H+2.6,-1.4),(1,3,1),ST_,'ffffff',.06);b.box((3.4,F+H+4.15,-1.4),(1.25,.2,1.25),CC,'ffffff',.04)
        # porch
        b.box((.1,.2,D/2+1.4),(W*.62,.4,2.6),SD,'c8a078',.03);stairs(b,(.1,0,D/2+3.6),0,1.8,.4,.9,2,CC);b.box((.1,-.32,D/2+3.15),(1.78,.66,.88),CC,'d0ccc4',.02);b.box((.1,-.35,D/2+1.4),(W*.61,.8,2.5),CC,'b8b4aa',.03);b.box((0,-.45,0),(W+.5,.8,D+.5),CC,'c0bcb4',.03);[b.box((x,1.6,D/2+2.5),(.16,2.5,.16),'plaster','f4efe2',.03) for x in(-3.1,-1.1,1.3,3.3)]
        with b.at((.1,3.25,D/2+1.55),(14,0,0)): b.box((0,0,0),(W*.66,.14,3.1),rc,'ffffff',.02)
        [b.box((x,.95,D/2+2.5),(1.9,.07,.08),'plaster','f4efe2') for x in(-2.1,2.3)];[b.box((x+i*.24-.85,.68,D/2+2.5),(.05,.5,.05),'plaster','f4efe2') for x in(-2.1,2.3) for i in range(8)]
        with b.at((.65,F,D/2-.0),(0,-68,0)): b.box((-.0,1.07,.5),(.07,2.1,1.0),'paint',['3a6a5a','a83c34','3a5a8a'][seed%3],.02) if 0 else None
        with b.indoor():
            b.box((0,F+.03,0),(W-.3,.08,D-.3),SD,'d8b080');b.box((0,F+H-.05,0),(W-.3,.1,D-.3),'plaster','fff8ec');wall(b,(-W/2,-.4),(W/2,-.4),F,F+H,.16,'plaster','e8e0d0',ops=[(4.4,1.2,0,2.2,'r')]);b.mark('home',(-1,F+2.3,2));b.mark('home',(1.5,F+2.3,-2.4))
            # living room, kitchen, bedroom
            b.box((-3.7,F+.35,.65),(2.5,.45,.95),'fabric','5a7a8a',.12);b.box((-3.7,F+.8,.2),(2.5,.65,.28),'fabric','5a7a8a',.12);[b.box((-3.7+s*1.2,F+.6,.65),(.26,.45,.95),'fabric','5a7a8a',.1) for s in(-1,1)];b.box((-3.7,F+.3,2.2),(1.3,.08,.7),SD,'a87850',.02);[b.box((-3.7+s*.5,F+.15,2.2),(.08,.3,.5),SD,'8a5c3c') for s in(-1,1)];b.box((-3.7,F+.08,2.0),(3.4,.02,2.6),'fabric','c86a4a')
            b.box((-3.7,F+.45,3.75),(1.8,.5,.45),SD,'8a5c3c',.03);b.box((-3.7,F+1.15,3.8),(1.3,.8,.08),'glassdark','ffffff',.02);b.box((3.2,F+.75,1.6),(1.7,.07,1.1),SD,'d8b080',.02);[b.box((3.2+x,F+.37,1.6+z),(.07,.75,.07),SD,'a87850') for x in(-.7,.7) for z in(-.4,.4)];b.lathe([(.08,0),(.2,.1),(.22,.12)],'paint','4a8a9a',9,(3.2,F+.79,1.6));[b.rock((3.2+np.cos(k)*.09,F+.92,1.6+np.sin(k)*.09),(.05,.05,.05),'paint','e85a30',1,0,2,0) for k in(0,2,4)]
            b.box((3.4,F+.45,-3.7),(3.6,.9,.65),SD,'e8e0d0',.02);b.box((3.4,F+.92,-3.7),(3.7,.06,.7),'plaster','ffffff');b.box((5.0,F+1,-2.6),(.7,2,.7),'paint','e8ecf0',.05);b.box((3.4,F+1.9,-3.85),(3.2,.6,.35),SD,'e8e0d0',.02);b.box((-3.6,F+.35,-2.6),(1.8,.4,2.2),SD,'a87850',.04);b.box((-3.6,F+.6,-2.6),(1.7,.24,2.1),'fabric','f0ece4',.08);b.box((-3.6,F+.68,-2.2),(1.76,.18,1.4),'fabric','7a9a6a',.08);[b.box((-3.6+s*.42,F+.8,-3.4),(.6,.16,.35),'fabric','ffffff',.07) for s in(-1,1)]
            for i in range(14): b.box((-.8+i*.11,F+1.55,-.55),(.09,.2+.08*r01(b),.16),'leather',['a83c34','3a5a8a','c8a050','4a7a5a'][i%4])
            b.box((0,F+1.42,-.6),(1.8,.04,.24),SD,'a87850')
    [b.box((x,F+1.65,D/2+.0),(w,1.5,.03),'glassdark','ffe8c0',kind='g',emit=.10) for x,w in((2.4-W/2,1.6),(8.6-W/2,1.7))];b.box((-2.8,1.5,D/2+.22),(.16,.26,.12),'paint','ffd890',.02,emit=2.4);b.mark('home',(-1.8,2.3,D/2+1.3))
    [b.lathe([(.12,0),(.18,.2),(.16,.22)],'rooftile','ffffff',8,(x,.42,D/2+2.3)) or [b.card((x,.6,D/2+2.3),(np.cos(k),1.4,np.sin(k)),(-np.sin(k),0,np.cos(k)),.3,.5,'flower',['ff6a8a','ffd040'][k%2],(0,1,0),1.,.2) for k in range(5)] for x in(-2.9,3.1)]
    # the outside is where a street gets its character: lapped boards, corner boards, a gable worth looking at, and the things people lean against a side wall
    TR='f4efe2';ac=['7c4a3c','3c5464','5c6a4c'][seed%3];wh=hexc(wc)
    def lap(L_,ops,hgt=H):
        n=int(round(hgt/.242));q=hgt/n
        for i in range(n):
            y=F+i*q;mg=.13 if seed==2 else .52;cuts=sorted((u-w/2-(mg if sl>0 else .14),u+w/2+(mg if sl>0 else .14)) for u,w,sl,h in ops if y+q>F+sl-.12 and y<F+sl+h+.12);x=.13
            for c0,c1 in cuts+[(L_-.13,L_)]:
                if c0-x>.05: b.poly([(x,y,.040),(c0,y,.040),(c0,y+q,.012),(x,y+q,.012)],[(0,1,2,3)],'plaster',wh*(.93+.07*((i*5)%3)/2),orient=False);b.poly([(x,y,0),(c0,y,0),(c0,y,.040),(x,y,.040)],[(0,1,2,3)],'plaster',wh*.7,orient=False)
                x=max(x,c1)
            for u,w,sl,h in ops: # the part of a board left above or below an opening
                m_=mg if sl>0 else .14;lo,hi=F+sl,F+sl+h
                for a_,c_ in((y,min(y+q,lo)),(max(y,hi),y+q)):
                    if c_-a_>.015 and y+q>lo-.12 and y<hi+.12: b.poly([(u-w/2-m_,a_,.034),(u+w/2+m_,a_,.034),(u+w/2+m_,c_,.030),(u-w/2-m_,c_,.030)],[(0,1,2,3)],'plaster',wh*.95,orient=False)
    def dress(L_,ops,yaw):
        lap(L_,ops);[b.box((x,F+H/2,.03),(.17,H,.10),'plaster',TR,.01) for x in(.03,L_-.03)];b.box((L_/2,F+H-.02,.04),(L_+.1,.20,.13),'plaster',TR,.01);b.box((L_/2,F+.02,.05),(L_+.1,.14,.14),'plaster',TR,.01)
        for u,w,q,h in ops:
            if q>0:
                if seed!=2: # shutters, and one that hangs crooked
                    for sg in(-1,1):
                        with b.at((u+sg*(w/2+.30),F+q+h/2,.075),(0,0,5 if (sg>0 and abs(u-6)<.3 and yaw==90) else 0)): b.box((0,0,0),(.36,h+.06,.05),'plaster',ac,.008);[b.box((0,-h/2+.16+k*(h-.2)/7,.032),(.27,.05,.02),'plaster',hexc(ac)*.72) for k in range(8)]
                b.box((u,F+q+h+.10,.09),(w+.30,.10,.16),'plaster',TR,.01)
                if (yaw+int(u*3)+seed)%2==0: # a window box
                    b.box((u,F+q-.20,.17),(w*.92,.20,.24),'planks','a08060',.02);[b.card((u+(k-3)*w*.12,F+q-.08,.18),(.3*np.sin(k*2.),1.3,.4),(1,0,0),.26,.34,'flower' if k%3 else 'broad',['f07a90','f4c860','e8e4f0'][(k+seed)%3] if k%3 else '78904c',(0,.5,1),1.,.2) for k in range(7)]
    fo_=[(2.4,1.7,.9,1.5),(5.6,1.1,0,2.2),(8.6,1.8,.9,1.5)];ba=[(3,1.6,.9,1.4),(8,2.2,.6,1.7)];si=[(2.6,1.3,.9,1.4),(6,1.3,.9,1.4)]
    for o,yaw,L_,ops in(((-W/2,0,D/2+.15),0,W,fo_),((W/2,0,-D/2-.15),180,W,[(W-u,w,q,h) for u,w,q,h in ba]),((W/2+.15,0,D/2),90,D,si),((-W/2-.15,0,-D/2),-90,D,[(D-u,w,q,h) for u,w,q,h in si])):
        with b.at(o,(0,yaw,0)):
            dress(L_,ops,yaw)
    for sg in(-1,1) if seed<7 else (): # gables
        with b.at((sg*(W/2+.15),F+H,0),(0,90*sg,0)):
            G=3.1;hw=D/2+.1;n=13;q=G/n
            for i in range(n):
                y=i*q;x0=hw*(1-(i)/n);x1=hw*(1-(i+1)/n);t=wh*(.90+.10*((i*7)%4)/3) if seed!=2 else hexc('8c7458')*(.84+.24*((i*7)%4)/3)
                b.poly([(-x0,y,.042),(x0,y,.042),(x1,y+q,.014),(-x1,y+q,.014)],[(0,1,2,3)],'plaster' if seed!=2 else 'thatch',t,orient=False)
            for s2 in(-1,1): b.loft([((s2*(hw+.62),-.42,.34),.10,.15),((0,G+.06,.34),.10,.15)],'plaster',TR,4,smooth=False,phase=.785) # barge boards
            if seed==1: b.cyl((0,1.35,.02),(0,1.35,.10),.52,.52,'plaster',TR,14);b.cyl((0,1.35,.08),(0,1.35,.12),.40,.40,'glassdark','a8c0c8',14);b.box((0,1.35,.13),(.05,.8,.02),'plaster',TR);b.box((0,1.35,.13),(.8,.05,.02),'plaster',TR)
            elif seed==2: b.box((0,1.05,.05),(1.35,1.45,.12),'plaster',TR,.01);b.box((0,1.05,.10),(1.08,1.18,.06),'glassdark','a8c0c8');b.box((0,1.05,.14),(.05,1.2,.02),'plaster',TR);b.box((0,1.05,.14),(1.1,.05,.02),'plaster',TR);b.box((0,1.88,.12),(1.6,.12,.24),'plaster',TR,.01)
            else: b.box((0,1.2,.05),(.95,1.1,.10),'plaster',TR,.01);[b.box((0,.78+k*.14,.12),(.74,.03,.10),'plaster',hexc(ac)*(.8+.05*k)) for k in range(7)]
    def gab(x,w,y0,rise,z0,z1,wall_): # a small roof of its own across the big one
        q=lambda w,y,h,z:[(x-w/2,y,z),(x+w/2,y,z),(x,y+h,z)];F5=[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]
        b.poly(q(w+.5,y0,rise+.12,z0)+q(w+.5,y0,rise+.12,z1+.30),F5,rc,'f0ece8');b.poly(q(w,y0-.04,rise-.06,z1-.3)+q(w,y0-.04,rise-.06,z1+.34),F5,'plaster',wall_)
        for s2 in(-1,1): b.loft([((x+s2*(w/2+.28),y0-.06,z1+.36),.05,.09),((x,y0+rise+.10,z1+.36),.05,.09)],'plaster',TR,4,smooth=False,phase=.785)
    def dormer(x,z1,w=1.5):
        y=F+H;b.box((x,y+1.35,(z1+.5)/2),(w,1.9,abs(z1-.5)),'plaster',wh*.95);gab(x,w,y+2.28,.72,z1*.1,z1,wh) if z1>0 else None
        s2=1 if z1>0 else -1;b.box((x,y+1.62,z1+s2*.03),(w*.70,1.12,.10),'plaster',TR,.01);b.box((x,y+1.62,z1+s2*.07),(w*.58,.96,.06),'glassdark','a8c0c8');b.box((x,y+1.62,z1+s2*.11),(.05,.96,.02),'plaster',TR);b.box((x,y+1.62,z1+s2*.11),(w*.58,.05,.02),'plaster',TR);b.box((x,y+1.02,z1+s2*.10),(w*.8,.08,.22),'plaster',TR,.01)
    if seed==4: # a cross gable over the front rooms, with a round window
        gab(-2.75,4.3,F+H+.22,2.35,.3,D/2+.62,wh);b.cyl((-2.75,F+H+1.12,D/2+.92),(-2.75,F+H+1.12,D/2+1.02),.50,.50,'plaster',TR,14);b.cyl((-2.75,F+H+1.12,D/2+1.0),(-2.75,F+H+1.12,D/2+1.05),.38,.38,'glassdark','a8c0c8',14);dormer(2.5,3.35)
    elif seed==5: [dormer(x,3.35) for x in(-2.9,0.,2.9)]
    elif seed==6: dormer(0.,3.45,3.4);b.box((-3.6,F+H+2.7,1.3),(.9,3.0,.8),'castle','ffffff',.06);b.box((-3.6,F+H+4.25,1.3),(1.12,.2,1.0),CC,'ffffff',.04)
    if seed>6: tops(b,seed,wc,rc,wh,TR,ac,W,D,F,H,dress,gab)
    for sg in(-1,1) if seed<7 else (): # gutters and downspouts
        z=sg*(D/2+.78);b.box((0,F+H-.10,z),(W+1.3,.13,.13),'plaster',TR,.02);b.loft([((W/2+.30,F+H-.12,z),.05,.05),((W/2+.26,F+H-.40,sg*(D/2+.24)),.05,.05),((W/2+.26,.35,sg*(D/2+.24)),.05,.05),((W/2+.42,.16,sg*(D/2+.42)),.05,.05)],'plaster',TR,6,smooth=False)
    # lived-in side walls: meter, tap and hose, a leaning ladder, bins, a trellis that has got away from someone
    with b.at((W/2+.15,0,0),(0,90,0)):
        b.box((-.1,1.55,.12),(.34,.46,.18),'brushed','8a9088',.03);b.cyl((-.1,1.6,.2),(-.1,1.6,.27),.12,.12,'glassdark','d0dce0',10);b.cyl((-.1,.3,.10),(-.1,1.35,.10),.03,.03,'brushed','80867e',5)
        b.lathe([(.0,0),(.26,0),(.26,.10),(.0,.10)],'paint','4c7048',12) if 0 else [b.loft([((3.3+np.cos(a)*(.24+.02*k),.95+np.sin(a)*(.24+.02*k),.10+.035*k),.022,.022) for a in np.linspace(0,6.1,12)],'paint','5a7c50',5) for k in range(3)]
        for k,c in enumerate(('4c5c4c','5c4c40')): b.box((-3.35+k*.78,.52,.46),(.60,.92,.62),'paint',c,.05,taper=.92);b.box((-3.35+k*.78,1.02,.48),(.66,.08,.70),'paint',hexc(c)*.8,.03)
    with b.at((-W/2-.15,0,0),(0,-90,0)):
        for k in range(7): b.box((-1.0+k*.33+.05,1.45,.10),(.035,2.7,.03),'planks','c8b498')
        for k in range(8): b.box((.04,.30+k*.35,.125),(2.2,.035,.03),'planks','c8b498')
        for k in range(64):
            u=b.r.random();x=-1.05+2.2*b.r.random();y=.15+2.75*u**.8;b.card((x+.2*np.sin(y*3),y,.17+.08*b.r.random()),(b.r.normal()*.5,1 if k%2 else -.6,.5),(1,.3*b.r.normal(),0),.42,.40,'vine' if k%4 else 'flower',hexc('7c9450' if k%4 else ['f0c8d8','f4e8d0','d8b0e0'][seed%3])*(.7+.4*b.r.random()),(0,.4,1),.9,.3)
    for x,z,k in((-4.4,D/2+.75,.62),(4.6,D/2+.75,.70),(W/2+.75,2.9,.6),(W/2+.75,-3.4,.7),(-W/2-.75,-3.2,.66),(-W/2-.75,3.3,.58),(-1.2,-D/2-.75,.6),(1.1,-D/2-.7,.55)): # something planted at every corner
        __import__('nature').clump(b,(x,.42*k/.6,z),k,8,'broad',['6c8848','7a8c50','5c7c48'][int(abs(x*3+z))%3],.9,np.array([x,.0,z]),.85)
    b.save(name,2.,14,split=4.)
ST_='castle'
def r01(b): return b.r.random()
def house_a(): house('house_a',1,'e8d8b8','rooftile',0)
def house_b(): house('house_b',2,'a8c0c8','slate',0)
def house_c(): house('house_c',3,'d8a890','slate',0)
def house_d(): house('house_d',4,'b8c4a4','slate',0)
def house_e(): house('house_e',5,'ece4d4','rooftile',0)
def house_f(): house('house_f',6,'98a8a8','slate',0)
def house_g(): house('house_g',7,'e4e0d4','slate',0)
def house_h(): house('house_h',8,'a8503c','slate',0)
def house_i(): house('house_i',9,'d8c8a8','slate',0)
def house_j(): house('house_j',10,'8c9cb4','slate',0)
def house_k(): house('house_k',11,'f0e8d8','rooftile',0)
def house_l(): house('house_l',12,'e8cc88','slate',0)
def yard():
    b=B(1)
    with b.collide(): [b.box((-1.9+i*.2,.5,0),(.13,1.0,.03),'planks','fffaf0') for i in range(20)];[b.box((0,y,-.04),(4,.08,.05),'planks','f0e8dc') for y in(.3,.75)]
    [b.poly([(-1.965+i*.2,1,-.015),(-1.835+i*.2,1,-.015),(-1.9+i*.2,1.1,-.015),(-1.965+i*.2,1,.015),(-1.835+i*.2,1,.015),(-1.9+i*.2,1.1,.015)],[(0,1,2),(3,4,5),(1,2,5,4),(2,0,3,5)],'planks','fffaf0') for i in range(20)];b.save('fence',0)
    b=B(2);b.box((0,.56,0),(.09,1.12,.09),'planks','fffaf0',.008);b.box((0,1.06,.10),(.05,.05,.34),'planks','fffaf0',.006);b.loft([((0,.80,.03),.022,.022),((0,.98,.20),.022,.022)],'planks','fffaf0',4,smooth=False)
    A=[(np.cos(a)*.105,1.20+np.sin(a)*.105) for a in np.linspace(0,np.pi,9)];P=[(.105,1.09),*A,(-.105,1.09)]
    for z0,z1,c,g in((-.20,.29,'3a5a8a',1.),(.285,.305,'2c4668',1.06)): b.k.setdefault('s',[]);b.poly([(x*g,1.15+(y-1.15)*g,z) for z in(z0,z1) for x,y in P],[tuple(range(11))[::-1],tuple(range(11,22)),*[(i,(i+1)%11,11+(i+1)%11,11+i) for i in range(11)]],'paint',c)
    b.box((0,1.235,.315),(.03,.05,.02),'brushed','c8ccd0',.004);b.lathe([(.016,0),(.016,.012)],'brushed','c8ccd0',8,(.112,1.17,.10));b.box((.118,1.25,.10),(.010,.17,.024),'paint','d83a26');b.box((.118,1.315,.135),(.010,.055,.075),'paint','d83a26')
    [b.card((q*.16,.0,.02+.05*np.cos(i)),(q*.25,1,.2*np.cos(i*2)),(np.cos(i),0,np.sin(i)),.34,.40,'flower' if i%2 else 'fern',['f0a0b0','6a9a50','f4ecd8','6a9a50'][i%4],(0,1,.3),1.,.1) for i in range(6) for q in(-1,1)];b.save('mailbox',.5)
    b=B(3);[b.cyl((s*1.8,0,z),(s*1.6,2.4,0),.06,.06,'paint','c84a34',6) for s in(-1,1) for z in(-.8,.8)];b.cyl((-1.7,2.4,0),(1.7,2.4,0),.06,.06,'paint','c84a34',6);[(b.cyl((x+s*.22,2.4,0),(x+s*.22,.5,.1),.012,.012,'brushed','a0a0a0',3),b.box((x,.5,.1),(.5,.05,.24),'planks','d8a040',.01)) for x in(-.7,.7) for s in(-1,1)];b.save('swing',.6)
    b=B(4);[__import__('nature').clump(b,(-1.6+i*.8,.65,0),.48,8,'broad','5a8a3c',.9,np.array([-1.6+i*.8,.2,0]),.85) for i in range(5)];b.colbox((0,.6,0),(4,1.2,.8));b.k['s']=[] if 's' in b.k else [];b.k.pop('s',None);b.save('hedge',0)
    b=B(5);b.lathe([(.12,0),(.06,.3),(.05,2.7)],'brushed','2c4038',7);b.lathe([(.05,2.7),(.18,2.8),(.2,3.15),(.03,3.4)],'paint','ffd890',7,emit=2.2);b.lathe([(.26,3.12),(.05,3.4)],'brushed','2c4038',7);b.mark('street',(0,3.1,0));b.save('yardlamp',0)
def pavement():
    """kerb, verge and flagged sidewalk, 4 m a piece; a concrete drive; painted centre line"""
    b=B(71)
    with b.collide():
        b.box((0,.06,-.0),(4.04,.30,.22),'concrete','c4c0b8',.03);[b.box((-1.36+i*1.36,.09,-2.15),(1.32,.26,1.35),'concrete',['b8b4aa','c0bcb2','b0aca4'][i],.02) for i in range(3)]
    b.save('sidewalk',.6,10)
    # Larkspur's own, laid to the lie of the land in one piece: nothing steps, nothing gaps
    from common import larkruns,CACHE,SUBURB,SIZE,CELL,N;D=np.load(CACHE+'/terrain.npz')
    def smp(a,x,z): u=np.clip((x+SIZE/2)/CELL-.5,0,N-1.001);v=np.clip((z+SIZE/2)/CELL-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);p=u-i;q=v-j;return (a[j,i]*(1-p)+a[j,i+1]*p)*(1-q)+(a[j+1,i]*(1-p)+a[j+1,i+1]*p)*q
    h,cd=D['h'],D['cdist'];H=lambda x,z:smp(h,x,z);K=lambda x,z:smp(cd,x,z);b=B(74);r=b.r;O=np.array([SUBURB[0],0,SUBURB[1]])
    def ribbon(off,w,top,step,cols,gap,bev):
        for run in larkruns(H,K,off,step):
            run=run-O;t=np.gradient(run,axis=0);t[:,1]=0;t/=np.linalg.norm(t,axis=1)[:,None];n=np.stack([-t[:,2],0*t[:,0],t[:,0]],1)
            for i,(p,q) in enumerate(zip(run,run[1:])):
                f=gap/np.linalg.norm(q-p);a,c=p+(q-p)*f,q-(q-p)*f;m,k=n[i],n[i+1];up=np.array([0,top+r.normal()*.004,0]);dn=np.array([0,-.35,0]);V=[a-m*w/2+up,a+m*w/2+up,c+k*w/2+up,c-k*w/2+up];mid=sum(V)/4;T=[mid+(v-mid)*np.array([1-bev,1,1-bev]) for v in V];S=[v-np.array([0,.018,0]) for v in V];G=[v+dn for v in V];F=[(0,1,2,3)]
                for e in range(4): g=(e+1)%4;F+=[(e,4+e,4+g,g),(4+e,8+e,8+g,4+g)]
                C=np.mean(T+S+G,0);W=[*T,*S,*G];FF=[]
                for g in F: A=[W[z] for z in g];nn=np.cross(A[1]-A[0],A[2]-A[0]);FF.append(g if np.dot(nn,np.mean(A,0)-C)>0 else g[::-1])
                b.poly([tuple(v) for v in W],FF,'concrete',hexc(cols[int(r.integers(len(cols)))])*(.94+.12*r.random()),orient=False)
    with b.collide(): ribbon(4.15,.24,.16,2.0,['c4c0b8','bab6ac'],.006,.06);ribbon(6.30,1.42,.13,1.4,['b8b4aa','c0bcb2','b0aca4','bcb6a8'],.010,.02)
    b.save('larkwalk',.5,10,split=60.)
    b=B(72)
    with b.collide(): [b.box((s*.86,.05,-4.4+i*2.2),(1.66,.26,2.14),'concrete',['a8a49c','b4b0a8','bcb8ae'][(i+(s>0))%3],.02) for i in range(5) for s in(-1,1)]
    b.box((.5,.185,1.2),(.9,.01,1.3),'asphalt','404040');b.save('driveway',.6,10)
    b=B(73);b.box((0,.03,0),(.14,.03,2.6),'paint','d8c070');b.save('lanedash',0)
def clutter():
    """street furniture for the lower city: shelter, hover-scooters, terminal, roadworks, steam vent, rubbish, overhead cables"""
    MT='brushed'
    b=B(61);[b.box((x,1.3,-.6),(.10,2.6,.10),MT,'38404e') for x in(-2.1,0,2.1)];b.box((0,2.62,-.05),(4.7,.12,1.7),MT,'38404e',.03);b.box((0,2.54,.74),(4.6,.05,.05),'paint','30d8ff',emit=2.4);b.box((0,1.4,-.62),(4.2,1.9,.04),'glassdark','a0c0d0',kind='g');b.box((-2.1,1.4,.05),(.05,1.9,1.2),'glassdark','a0c0d0',kind='g')
    b.box((-.5,.48,-.25),(2.6,.08,.45),'planks','c89860',.02);[b.box((x,.24,-.25),(.08,.45,.35),MT,'38404e') for x in(-1.6,.6)];b.box((2.12,1.35,.05),(.16,2.0,1.25),MT,'303846',.03)
    for s in(-1,1): b.box((2.12+s*.09,1.4,.05),(.01,1.7,1.0),'paint','ff4a9a' if s>0 else '4ad8ff',emit=1.0);[b.box((2.12+s*.10,1.0+.3*i,.05-.1*(i%2)),(.01,.12,.6-.1*i),'paint','ffffff',emit=1.6) for i in range(4)]
    b.colbox((0,1.3,-.6),(4.3,2.6,.15));b.colbox((2.12,1.3,.05),(.2,2.6,1.3));b.save('shelter',1.2,12)
    b=B(62)
    for i,c in enumerate(('ff5a3a','4ad8c8','e8c040')):
        with b.at(((i-1)*.95,0,0),(0,8*(i-1),-7)):
            b.loft([((0,.52,-.95),.06,.10),((0,.55,-.6),.16,.14),((0,.52,.1),.20,.12),((0,.62,.7),.17,.16),((0,.66,1.0),.05,.06)],'paint',c,8,sq=.8);b.box((0,.74,.35),(.26,.12,.85),'leather','2a2a30',.05);b.cyl((0,.6,-.75),(0,1.12,-.55),.035,.03,MT,'8088a0',6);b.cyl((-.32,1.12,-.55),(.32,1.12,-.55),.025,.025,'leather','2a2a30',6);b.box((0,1.0,-.68),(.2,.14,.06),'paint','fff0d0',.02,emit=1.8)
            for z in(-.7,.65): b.lathe([(.10,.22),(.24,.20),(.27,.28),(.20,.36),(.08,.38)],MT,'50586a',10,(0,0,z));b.lathe([(.20,.19),(.02,.185)],'paint','40d8ff',10,(0,0,z),emit=2.2)
            b.box((0,.66,1.04),(.18,.05,.04),'paint','ff3040',emit=2.);b.cyl((.05,.4,.2),(.28,.0,.3),.02,.02,MT,'8088a0',4)
    b.colbox((0,.5,0),(2.8,1,2));b.save('scooters',.8,12)
    b=B(63);b.box((0,1.0,0),(.7,2.0,.5),MT,'384052',.06);b.box((0,1.45,.26),(.52,.7,.03),'paint','2a8aff',emit=1.1);[b.box((-.05+.04*(i%2),1.65-.11*i,.28),(.34-.06*(i%3),.04,.01),'paint','e8ffff',emit=1.8) for i in range(5)];b.box((0,.95,.32),(.5,.05,.2),MT,'6a7488',.02);b.box((0,2.08,0),(.8,.14,.6),'paint','ff4a9a',.03,emit=1.6);b.lathe([(.02,2.1),(.02,2.8)],MT,'8088a0',5);b.rock((0,2.85,0),(.05,.05,.05),'paint','ff3030',1,0,2,0,emit=2.5);b.colbox((0,1,0),(.7,2,.5));b.save('terminal',.8,12)
    b=B(64)
    for x in(-1.5,1.5):
        for q in(-.9,.9): b.box((x+q,.55,0),(.08,1.1,.08),MT,'c8ccd4');b.box((x+q,.05,0),(.12,.1,.6),'leather','2a2a30',.02)
        for k in range(6): b.box((x-.85+k*.34,.8,0),(.34,.28,.05),'paint','ff8a20' if k%2 else 'f4f0e8')
        b.rock((x+.9,1.2,0),(.10,.13,.10),'paint','ffa030',1,0,3,0,emit=2.6)
    for i,(x,z) in enumerate(((-2.8,1.2),(-1.2,1.6),(.7,1.4),(2.7,1.1))): b.box((x,.03,z),(.42,.06,.42),'leather','2a2a30',.01);b.lathe([(.17,.05),(.12,.35)],'paint','ff6a20',9,(x,0,z));b.lathe([(.122,.35),(.09,.48)],'paint','f4f0e8',9,(x,0,z));b.lathe([(.09,.48),(.03,.72),(.01,.74)],'paint','ff6a20',9,(x,0,z))
    b.box((0,.04,.9),(1.8,.06,1.0),'asphalt','606060',.02);b.box((.2,.35,.9),(.7,.6,.5),'paint','e8b030',.06);b.box((.2,.75,.9),(.4,.2,.3),MT,'50586a',.03);b.colbox((0,.6,0),(5,1.2,.4));b.save('roadworks',.8,12)
    b=B(65);b.box((0,.03,0),(1.6,.08,1.6),MT,'4a5262',.02);[b.box((-.62+i*.18,.075,0),(.06,.03,1.3),'glassdark','101218') for i in range(8)];b.lathe([(.36,0),(.36,.75),(.44,.8),(.30,1.0),(.26,1.0)],MT,'c86a3a',12,(.0,.05,0));b.lathe([(.372,.35),(.372,.47)],'paint','f4f0e8',12,(0,0,0));b.colbox((0,.5,0),(.8,1,.8));b.save('vent',.6)
    b=B(66);r=b.r
    for i in range(9): # tied sacks: slumped at the foot, creased up to the knot
        a=i*2.4;q=.30*i**.55;s_=.25+.13*r.random();X,Z=np.cos(a)*q,np.sin(a)*q*.7;f0=r.random()*6;R=[];lx,lz=r.normal()*.05,r.normal()*.05
        for y,g in((0,.70),(.10,.98),(.45,1.06),(.85,.92),(1.20,.62),(1.42,.28),(1.52,.13),(1.60,.10),(1.72,.20),(1.86,.24)): R.append(((X+lx*y+s_*.05*np.sin(f0+y*5),y*s_,Z+lz*y+s_*.05*np.cos(f0*2+y*4)),s_*g*(1+.06*np.sin(f0+y*7)),s_*g*(1+.06*np.cos(f0+y*6))))
        b.loft(R,'leather',['3a3e48','4a4f5c','30343c'][i%3],11,phase=f0);b.lathe([(s_*.13,0),(s_*.16,.012),(s_*.13,.024)],'paint','e8c040',8,(X+lx*1.55,s_*1.52,Z+lz*1.55))
    for i in range(3):
        with b.at((-.9+i*.75,.0,.55),(0,25*i,0)): b.box((0,.22,0),(.5,.42,.42),'plaster',['c89a68','b88858','d8b080'][i],.01);b.box((0,.44,0),(.10,.01,.43),'plaster','e8d0a0')
    b.save('rubbish',.6)
    b=B(67)
    for k,(y,z,c) in enumerate(((8.6,-.6,None),(8.1,.0,0),(9.0,.5,None),(7.6,.9,1))):
        P=[(-15+30*i/14,y-1.5*(1-((i-7)/7)**2),z) for i in range(15)]
        for p,q in zip(P,P[1:]): b.cyl(p,q,.022,.022,'leather','202228',3)
        if c is not None:
            for i in range(1,14): p=P[i];b.lathe([(.04,.0),(.17,-.08),(.20,-.24),(.17,-.40),(.05,-.46)][::-1],'paint',(['ff5a3a','ffb040'][i%2] if c==0 else ['40d8ff','ff4a9a'][i%2]),7,(p[0],p[1]-.05,p[2]),emit=1.5)
    b.save('cables',0,ground=False)
if __name__=='__main__': run([tw_a,tw_b,tw_c,tw_d,tw_e,tw_f,tw_g,tw_h,tw_i,tw_j,tw_k,tw_l,tw_m,tw_n,tw_o,tw_p,tw_q,tw_r,block,quay,canalbridge,lamp,signal,clutter,pavement,car_a,car_b,car_c,car_d,car_e,car_f,car_g,car_h,car_i,car_j,fly_a,fly_b,street,mono,koi,grocery,house_a,house_b,house_c,house_d,house_e,house_f,house_g,house_h,house_i,house_j,house_k,house_l,yard])
