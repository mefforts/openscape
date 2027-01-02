"""The tall houses of the great towns: cy_<way>_ta (narrow, many floors), cy_<way>_tb (broad, for corners and rich streets) and cy_<way>_tc (the inn), from the same hands as every other house of that people (tools/town_<way>.py).
blender -b --factory-startup --python cityhouse.py -- WAY [ta tb tc]      Where they stand: tools/cities.py"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE)
_a=sys.argv[sys.argv.index('--')+1:];WAY=_a[0];ONLY=_a[1:] or ['ta','tb','tc']
sys.argv=sys.argv[:sys.argv.index('--')+1]
__name__='town_'+WAY;__file__=os.path.join(HERE,f'town_{WAY}.py')
exec(compile(open(__file__,encoding='utf8').read().split("\nif __name__=='__main__'")[0],__file__,'exec'))
sg_=(-1,1)
def done(b,name,ao=1.5):
    n=lambda g: sum(len(d['p']) for k in g.values() for d in k);P=np.concatenate([d['p'] for k in (b.k,b.detv) for a in k.values() for d in a]).reshape(-1,3)
    b.even();b.save(name,ao,14);print('HOUSE',name,n(b.k),'+',n(b.detv),'far',n(b.farv),len(b.col),P.min(0).round(1),P.max(0).round(1),flush=True)
if WAY=='down':
    def ta(b):
        base(b,2.86,3.5,3.3,.62,[(0,-1.3,1.55,1.2,1.35),(1,.6,1.5,.8,1.1),(3,-.5,1.5,.8,1.1)],rows=5);lantern(b,1.75,2.2,3.62)
        w=lambda y: [(0,-1.35,y,.98,1.3),(0,1.3,y,.98,1.3),(1,-1.1,y,.86,1.2),(1,1.2,y,.86,1.2),(2,0,y,1,1.2),(3,.2,y,.86,1.2)]
        storey(b,3.08,3.72,3.3,2.95,w(1.42),lime[2],2.2,False);storey(b,3.24,3.9,6.25,2.8,[(0,0,1.4,1.7,1.35)]+w(1.4)[2:],lime[1],2.2,False);storey(b,3.4,4.06,9.05,2.65,w(1.3),lime[3],2.3,False)
        gable(b,3.45,4.06,11.7,4.7,lime[0],.22);roof(b,3.95,4.62,11.2,5.2,False,.22,.34,.66);stack(b,-2.1,14.1,-1.5,4.2,1.1,2)
        for s in signs: beam(b,(s*2.6,5.1,3.7),(s*2.6,6.2,4.1),.2,.22,oak)
        awning(b,-1.2,3.5,2.5,1.1,3.05,.38);seat(b,-1.5,4.15,1.5)
    def tb(b):
        base(b,4.5,3.7,3.6,-.2,[(0,-2.9,1.6,1.7,1.5),(0,2.6,1.6,1.9,1.5),(1,0,1.6,.9,1.2),(3,0,1.6,.9,1.2)],rows=5);lantern(b,-1.35,2.3,3.85);lantern(b,1.1,2.3,3.85)
        w=[(0,-3.1,1.45,1.05,1.35),(0,-1.05,1.45,1.05,1.35),(0,1.05,1.45,1.05,1.35),(0,3.1,1.45,1.05,1.35),(1,-.9,1.45,.9,1.25),(1,1.2,1.45,.9,1.25),(2,-1.6,1.45,1,1.25),(2,1.6,1.45,1,1.25),(3,.3,1.45,.9,1.25)]
        storey(b,4.7,3.92,3.6,3.1,w,lime[4],2.5,False);storey(b,4.86,4.08,6.7,2.9,w,lime[1],2.5,False)
        crossroof(b,4.86,4.08,9.6,5.6,lime[0],False,.16,.6)
        for x in (-2.6,2.6): dormer(b,x,10.35,3.5,1.55,1.5,2.6,False)
        # a turret on the corner that leans out over the street
        with b.at((4.75,0,3.95)):
            for low in (False,True):
                with b.far() if low else nullcontext():
                    b.lathe([(.5,3.5),(1.35,4.5),(1.45,10.9),(1.62,11.0),(1.62,11.35)],'plaster',lime[2],8 if low else 12,smooth=False);b.lathe([(1.95,11.2),(1.3,12.6),(.62,14.9),(.07,17.2)],'slates',shale[0],8 if low else 12,smooth=False)
            b.colbox((0,7.8,0),(2.5,7.4,2.5));rod(b,(0,17.1,0),(0,18.3,0),.06)
            for d in (20,110,65):
                for y in (5.4,8.4):
                    with b.at((1.42*sin(d*pi/180),y,1.42*cos(d*pi/180)),(0,d,0)): window(b,0,.6,.72,1.15)
            for y in (4.55,7.55,10.75):
                for i in range(12): beam(b,(1.5*sin(i*pi/6),y,1.5*cos(i*pi/6)),(1.5*sin((i+1)*pi/6),y,1.5*cos((i+1)*pi/6)),.17,.2,oak)
        stack(b,-3.4,12.4,-1.4,4.9,1.25,3);stack(b,1.6,12.9,-1.7,4.2,1.1,2)
        awning(b,-2.9,3.7,2.5,1.3,3.1,.4);awning(b,2.6,3.7,2.6,1.3,3.1,.4);seat(b,-2.9,4.5,1.9)
    def tc(b): # the inn: a tall front beside a long low one
        base(b,4.2,3.5,3.4,.5,[(0,-2.5,1.6,1.9,1.5),(0,2.9,1.6,1.3,1.4),(1,0,1.6,.9,1.2),(3,.2,1.6,.9,1.2)],rows=5);lantern(b,-.75,2.3,3.65);lantern(b,1.75,2.3,3.65)
        storey(b,4.36,3.72,3.4,2.9,[(0,-3.1,1.42,1.,1.3),(0,-1.6,1.42,1.,1.3),(0,.7,1.42,1.,1.3),(0,2.7,1.42,1.5,1.35),(1,.4,1.42,.9,1.2),(3,-.4,1.42,.9,1.2),(2,-1.8,1.42,.9,1.2),(2,1.8,1.42,.9,1.2)],lime[3],2.3,False)
        with b.at((-1.72,0,0)):
            storey(b,2.66,3.9,6.3,2.75,[(0,-.95,1.4,1.,1.3),(0,.95,1.4,1.,1.3),(3,0,1.4,.9,1.2),(1,-2.4,1.5,.7,1.)],lime[1],2.2,False);gable(b,2.7,3.9,9.05,4.5,lime[2],-.16);roof(b,3.2,4.45,8.55,5.,False,-.16,.3,.66)
        with b.at((2.78,0,0)): crossroof(b,1.78,3.72,6.3,3.3,lime[0],False,.1,.66);dormer(b,-.1,6.75,3.1,1.5,1.45,2.4,False)
        for x in (1.,2.7,4.4): beam(b,(x,3.5,4.9),(x,6.,4.9),.18,.2,oak);beam(b,(x,2.5,3.6),(x,3.45,4.8),.2,.22,oak)
        box(b,(2.7,3.5,4.35),(3.8,.2,1.35),split);beam(b,(.9,4.5,4.9),(4.5,4.5,4.9),.15,.18,oak);beam(b,(.9,5.95,4.9),(4.5,5.95,4.9),.18,.2,oak);b.colbox((2.7,3.5,4.35),(3.8,.3,1.4))
        for x in np.linspace(1.3,4.1,8): beam(b,(x,3.6,4.9),(x,4.45,4.9),.07,.07,oak)
        stack(b,2.2,9.3,-1.9,4.2,1.25,3);stack(b,-3.2,12.,-2.,3.6,1.1,2);awning(b,-2.5,3.7,2.5,1.2,3.05,.4);seat(b,2.9,4.1,1.9)
    for n,f in (('ta',ta),('tb',tb),('tc',tc)):
        if n in ONLY: rng.seed(hash_:=971+ord(n[1]));b=B(hash_);b.macro=True;f(b);b.crisp();weather(b);done(b,'cy_down_'+n)
elif WAY=='north':
    def ta(b):
        body(b,2.95,2.9,10.2,[(.9,1.9),(-1.2,4.7),(1.1,4.7),(0,7.9)],([(.6,2.),(-.8,5.1),(.7,8.)],[(-.9,4.9),(.5,8.)]),[(0,1.92),(0,6.)],doorx=-.95)
        gable(b,2.95,10.1,5.9,5.8,.4,deck=(3.8,3.8,9.2,7.2,.3,.5));roof(b,3.8,3.8,9.2,7.2,.4,.3,.5,fin=1.05,coarse=True);stack(b,-1.6,12.4,-1.5,3.9)
        balcony(b,0,3.25,2.9,5.2,1.2);balcony(b,0,6.55,2.9,4.4,1.05);lamp(b,.4,2.3,3.6);bench(b,1.7,3.55,1.5,2)
        if b.low: b.disk((.3,11.6,3.2),.7,.2,rust,W,8)
        else: shield(b,.3,11.6,3.25,.75);shield(b,-1.3,7.1,4.05,.5,'5c5141');shield(b,1.3,7.1,4.05,.5,'64594a');antlers(b,(.3,13.,3.3),.8)
        with b.at((-2.95,0,0),(0,-90,0)): wood(b,0,.6)
    def tb(b):
        body(b,4.7,3.6,7.9,[(-3.1,1.8),(3.,1.8),(-2.6,5.2),(0,5.2),(2.6,5.2)],([(-1.2,1.9),(.9,5.3)],[(1.1,1.9),(-1.,5.3)]),[(-2,1.9),(1.8,5.2)],doorx=0)
        with b.at((0,0,0),(0,90,0)): gable(b,3.6,7.8,5.6,9.4,.2,deck=(4.5,5.6,7.,6.9,.35,.5));roof(b,4.5,5.6,7.,6.9,.2,.35,.5,fin=1.1,coarse=True)
        with b.at((0,0,2.3)):
            gable(b,1.9,9.2,3.2,3.4,0,deck=(2.5,2.4,8.7,3.9,.15,.25));roof(b,2.5,2.4,8.7,3.9,0,.15,.25,fin=.9,coarse=True,zig=False)
        stack(b,-3.1,11.,-1.2,4.4);stack(b,3.1,11.,-1.2,3.8);balcony(b,0,3.5,3.6,6.6,1.25);lamp(b,-1.3,2.35,4.3);lamp(b,1.3,2.35,4.3);bench(b,-3.,4.25,2.1,3);lean(b,3.1,3.3,3.6,2.7,1.3,.5)
        if b.low: b.disk((0,10.4,4.1),.75,.2,rust,W,8)
        else: shield(b,0,10.3,4.15,.8);[shield(b,x,4.15,4.95,.5,c) for x,c in((-2.2,'5c5141'),(-.75,rust),(.75,'64594a'),(2.2,rust))]
    def tc(b): # two gables to the street and a bridge of roof between them
        body(b,3.9,3.3,6.4,[(-2.6,1.85),(2.6,1.85),(-2.1,4.9),(0,4.9),(2.1,4.9)],([(.8,1.9),(-.8,5.)],[(-1.,1.9),(.8,5.)]),[(0,1.9),(-1.6,4.9),(1.6,4.9)],doorx=0)
        for s_ in (-1,1):
            with b.at((s_*2.02,0,0)): gable(b,1.95,6.3 if s_<0 else 6.3,4.2 if s_<0 else 5.6,6.6,s_*.12,deck=(2.45,4.15,5.6,5. if s_<0 else 6.4,s_*.12,.3));roof(b,2.45,4.15,5.6,5. if s_<0 else 6.4,s_*.12,.3,.4,fin=.9,coarse=True,zig=False)
        stack(b,0,8.2,-1.6,4.6);balcony(b,0,3.3,3.3,5.4,1.2);lamp(b,-1.3,2.35,4.);lamp(b,1.3,2.35,4.);bench(b,2.7,3.95,1.8,1);rack(b,-2.7,0,3.95,1.6,4)
        if not b.low: [shield(b,x,4.1,4.55,.46,c) for x,c in ((-1.5,rust),(0,'64594a'),(1.5,'5c5141'))];antlers(b,(2.,9.,3.6),.75)
    for n,f in (('ta',ta),('tb',tb),('tc',tc)):
        if n in ONLY:
            b=Coast(37+ord(n[1]));b.style=ord(n[1])%4;b.start(False,61);f(b)
            with b.far(): b.start(True,61);f(b)
            b.solids.clear();done(b,'cy_north_'+n)
elif WAY=='sand':
    def ta(b):
        room(b,0,0,0,5.9,6.,5.2,clay,[D(-.7),V(1.5,1.4,'grate',1.1,1.5)],[V(-.9,1.5),V(1.2,3.4,'grate')],[V(0,2.4)],[V(.6,1.6)],.5)
        room(b,0,5.1,-.1,5.4,5.5,4.4,'b67b55',[V(0,1.1,'bay',1.9,2.0)],[V(0,1.3,'shutter')],[V(0,1.3)],[V(0,1.3,'grate')],.4,rich=False)
        room(b,-.3,9.4,-.4,4.4,4.5,3.9,lime,[V(-.9,1.1),V(.9,1.1)],[V(0,1.1,'grate')],left=[V(0,1.1)],rail=.35,rich=False)
        dome(b,-.3,13.2,-.4,1.95,'a96143',1.22,9);balcony(b,0,5.15,2.9,4.4,1.5);awning(b,0,9.3,2.55,4.4,1.7,8.7,6.3,flax,False);awning(b,1.35,3.1,3.1,2.4,1.8,2.5,0,hide)
        chimney(b,2.1,9.4,-1.9,.9);jar(b,2.4,0,3.5,1.2,hide,True);jar(b,-2.3,0,3.5,.9,clay);bench(b,1.2,3.5,1.3)
    def tb(b):
        room(b,0,0,0,9.4,6.6,4.9,mud,[D(0),V(-3.,1.4,'grate',1.5,1.7),V(3.,1.4,'grate',1.5,1.7)],[V(0,1.5)],[V(-2,1.6),V(2,1.6)],[V(0,1.5)],.5)
        room(b,-1.3,4.8,-.2,6.4,5.8,4.6,'d7ad7c',[V(-1.7,1.2,'bay',1.4,1.8),V(1.5,1.2,'bay',1.4,1.8)],[V(0,1.3)],[V(0,1.3,'shutter')],[V(0,1.3)],.45,rich=False)
        room(b,-2.1,9.3,-.6,4.2,4.3,3.4,lime,[V(0,.9,'bay',1.6,1.7)],[V(0,1.)],left=[V(0,1.)],rail=.3,rich=False)
        dome(b,-2.1,12.6,-.6,1.9,'5f8a86',1.1,10);tower(b,3.2,4.9,-1.5,2.5,7.6);awning(b,3.1,7.6,1.3,3.1,3.2,7.,4.9,hide);awning(b,0,3.4,3.35,8.6,2.1,2.7,0,flax)
        stair(b,5.45,2.9,1.3,4.3,5.6,15);jar(b,-4.2,0,3.9,1.2,clay,True);jar(b,-3.6,0,4.4,.7,ash);counter(b,-2.8,0,4.3,2.4)
    def tc(b): # steps of roof, and somebody's garden on each
        room(b,0,0,0,7.6,6.4,4.4,ash,[D(1.1),V(-1.7,1.4,'grate',1.5,1.6),V(2.65,1.5,'arch',.7,1.2)],[V(0,1.5)],[V(-1.6,1.6),V(1.6,1.6)],[V(.4,1.5)],.5)
        room(b,.9,4.3,-.5,5.8,5.4,4.,lime,[V(-1.5,1.1,'bay',1.3,1.7),V(1.2,1.1,'bay',1.3,1.7)],[V(0,1.3,'shutter')],[V(0,1.3)],[V(0,1.3)],.42,rich=False)
        room(b,1.7,8.2,-1.,4.2,4.2,3.6,'c98f62',[V(0,1.,'arch',1.,1.6)],[V(0,1.1,'grate')],[V(0,1.1)],[V(.5,1.1)],.4,rich=False)
        room(b,2.3,11.7,-1.4,2.9,2.9,2.7,mud,[V(0,.8,'arch',.8,1.2)],[V(0,.8)],left=[V(0,.8)],rail=.3,rich=False);dome(b,2.3,14.4,-1.4,1.3,'5f8a86',1.3,9)
        stair(b,-2.9,2.2,1.2,4.2,5.,14) if 0 else None;awning(b,-2.6,2.4,1.6,1.9,1.7,6.8,4.4,hide);awning(b,-1.9,3.35,3.3,3.,1.9,2.6,0,flax);counter(b,-1.9,0,4.3,2.5)
        jar(b,-3.2,4.4,2.5,1.,clay);jar(b,-1.3,8.3,1.6,.9,hide);jar(b,3.3,0,3.8,1.2,hide,True);chimney(b,-1.1,8.2,-2.2,.9);balcony(b,1.9,8.25,1.,2.6,1.1)
    for n,f in (('ta',ta),('tb',tb),('tc',tc)):
        if n in ONLY: b=Salt(211+ord(n[1]));f(b);b.solids.clear();ups=sorted(b.upgrades,key=lambda q:-q[0]);raw=count(b.k)+count(b.detv);[old.update(new) for _,old,new in ups[:max(0,(21000-raw)//32)]];[b.farv.setdefault('s',[]).append({k:v.copy() for k,v in d.items()}) for _,d in sorted(b.distant,key=lambda q:-q[0]) if count(b.farv)+len(d['p'])<=1420];done(b,'cy_sand_'+n)
elif WAY=='lamp':
    def ta(b):
        foundation(b,5.3,5.2,.9,.2)
        level(b,5.3,5.2,.9,3.6,[(1,0,1.95),(0,-1.6,1.9,1.1,1.2,-1)],.2,'84614b',2,(0,))
        for i,(w,y,t,c) in enumerate([(5.1,3.9,6.5,'b5926f'),(4.7,6.9,9.3,chalk),(4.3,9.7,12.,'a68360')]):
            with b.at((0,0,0)): level(b,w,w-.1,y,t,[(0,0,y+1.35,1.9,1.35),(1,0,y+1.35),(3,0,y+1.35),(2,0,y+1.3)],paint=c,posts=2,over=0)
            for r in range(4):
                with b.at((0,y-.45,0),(0,r*90,0)),b.at((0,0,w/2-.25)): roof(b,w/2+.95,1.25,0,.72,small=True,one=True,sweep=.25)
        crown(b,3.3,3.3,12.1,3.1,.5);lamp(b,(-1.,3.25,3.3));lamp(b,(1.35,3.25,3.3));drying(b,2.1,2.9,3.2,.9);table(b,1.9,0,3.,1.4,.53)
        if not b.dist: pot(b,(2.3,.53,3.),.9,'635955',True)
    def tb(b):
        foundation(b,9.2,6.4,.95,0,2)
        level(b,9.2,6.4,.95,3.8,[(0,-2.9,1.95,2.,1.4),(0,2.9,1.95,2.,1.4,-1),(1,0,1.95),(3,0,1.95)],0,'906c53',4,(0,))
        level(b,9.4,6.5,4.1,7.1,[(0,-2.8,5.6,1.8,1.5),(0,0,5.6,2.,1.5),(0,2.8,5.6,1.8,1.5),(1,-.8,5.6),(3,.8,5.6),(2,-2,5.6),(2,2,5.6)],paint='b5926f',posts=4,over=0)
        level(b,7.4,5.2,7.9,10.6,[(0,-1.9,9.3,1.7,1.4),(0,1.9,9.3,1.7,1.4),(1,0,9.3),(3,0,9.3)],paint=chalk,posts=3,over=0)
        for z_,w,y in ((3.1,5.3,3.45),(2.5,5.5,7.25)):
            with b.at((0,y,z_)): roof(b,w,1.5,0,.8,small=True,one=True,sweep=.3)
            with b.at((0,y,-z_),(0,180,0)): roof(b,w,1.5,0,.8,small=True,one=True,sweep=.3)
        roof(b,5.,4.1,10.8,3.9,3.9,-.2,.75);deck(b,(0,4.15,3.9),9.6,1.5);crest(b,0,11.9,3.2,1.1)
        for s in S: lamp(b,(s*1.5,3.3,4.3));lamp(b,(s*3.9,3.3,4.3));table(b,s*3.3,0,3.9,2.,.53)
        chimney(b,2.6,-1.6,12.6,2.6)
    def tc(b): # the tea house: open below, a gallery all round above it
        foundation(b,7.4,6.6,.95,-.8,3)
        level(b,7.4,6.6,.95,4.,[(0,2.1,1.95,2.2,1.5),(1,-1.2,1.95),(1,1.4,1.95),(3,0,1.95),(2,0,1.9)],-.8,'7a5340',3,(0,))
        for r in range(4):
            with b.at((0,3.75,0),(0,r*90,0)),b.at((0,0,2.75)): roof(b,4.9,2.,0,1.05,small=True,one=True,sweep=.5)
        level(b,5.6,4.9,4.7,7.6,[(0,-1.5,6.1,1.7,1.5),(0,1.5,6.1,1.7,1.5),(1,0,6.1,1.9,1.5),(3,0,6.1,1.9,1.5),(2,0,6.1,1.9,1.5)],paint=chalk,posts=3,over=0)
        deck(b,(0,4.65,2.95),6.,1.);roof(b,4.1,3.7,7.8,3.3,3.1,0,.95);crest(b,0,10.9,2.9,1.05)
        for s in S: lamp(b,(s*2.9,3.35,4.2));lamp(b,(s*1.2-.8,3.3,3.9));lamp(b,(s*2.5,7.2,3.5))
        table(b,1.9,0,4.2,1.6,.53);table(b,-3.,0,4.,1.3,.53);chimney(b,1.9,-1.5,9.6,2.4)
        if not b.dist: pot(b,(3.3,0,3.9),1.1,'5b6e5c',True);pot(b,(1.5,.53,4.2),.6)
    for n,f in (('ta',ta),('tb',tb),('tc',tc)):
        if n in ONLY:
            b=B(147);b.code='02';b.compact=True
            for b.dist in [False,True]:
                b.rand=random.Random(714+ord(n[1]))
                with b.far() if b.dist else nullcontext(): f(b)
            weather(b);done(b,'cy_lamp_'+n)
elif WAY=='kiln':
    def ta(b):
        shell(b,5.2,5.,3.9,{0:[(1.35,1.75,.62,1.25)],1:[(0,1.75,.7,1.4)],3:[(.4,1.75,.65,1.2)]},[(-.6,-1)])
        loft(b,5.5,5.2,3.8,3.,{0:[(-1.1,1.45,1.,1.6),(1.1,1.45,1.,1.6)],1:[(0,1.4,.9,1.4)],2:[(0,1.4,.9,1.4)]},'665451');loft(b,5.7,5.4,6.8,2.9,{0:[(0,1.4,1.8,1.5)],3:[(0,1.4,.9,1.4)],2:[(.5,1.4,.9,1.3)]},'7a5a48')
        loft(b,5.9,5.6,9.7,2.7,{0:[(-1.1,1.3,1.,1.4),(1.1,1.3,1.,1.4)],1:[(0,1.3,.9,1.3)]},'5f4c46');gable(b,5.9,5.6,12.4,4.6,.4,rust,.55,.5,1.4)
        crown(b,.3,17.,2.9);balcony(b,0,6.9,2.65,4.6,1.15);stack(b,-1.9,-1.2,12.2,6.,1.45,2);stack(b,2.,-1.5,12.,4.2,1.1);bench(b,1.5,2.95,1.3,.55);awning(b,-.6,3.2,2.7,2.2,1.5)
    def tb(b):
        shell(b,9.2,5.6,4.3,{0:[(-2.9,1.95,1.2,1.7),(2.9,1.95,1.2,1.7)],1:[(0,1.9,.9,1.5)],3:[(0,1.9,.9,1.5)]},[(0,0)],quiet=(2,))
        loft(b,9.5,5.9,4.25,3.3,{0:[(-3.,1.6,1.1,1.8),(-1.,1.6,1.1,1.8),(1.,1.6,1.1,1.8),(3.,1.6,1.1,1.8)],1:[(0,1.6,1.,1.5)],3:[(0,1.6,1.,1.5)]},'6d5245')
        for s in S:
            with b.at((s*2.4,0,0)):
                loft(b,4.75,5.9,7.5,2.8 if s<0 else 4.2,{0:[(0,1.4,1.6,1.5)],2:[(0,1.4,1.,1.4)]},'5f4c46' if s<0 else '7a5a48');gable(b,4.75,5.9,10.3 if s<0 else 11.7,3.9,-s*.3,rust if s<0 else roof,.45,.35,1.6)
        stack(b,0,-1.5,10.,7.6,1.7,3);stack(b,-4.1,-2.,9.6,5.4,1.3,2);balcony(b,0,4.35,2.9,7.6,1.35);bench(b,-2.9,3.4,2.,.55);awning(b,2.9,3.35,3.,2.9,1.6)
    def tc(b): # a smith above his own shop, and the chimney through the middle of it
        shell(b,7.2,5.4,4.1,{0:[(-2.1,1.85,1.3,1.6),(.35,1.85,.7,1.3)],1:[(0,1.8,.8,1.4)],3:[(0,1.8,.8,1.4)]},[(2.1,0)],quiet=(2,))
        loft(b,7.5,5.7,4.05,3.2,{0:[(-2.4,1.5,1.1,1.7),(-.8,1.5,1.1,1.7),(.8,1.5,1.1,1.7),(2.4,1.5,1.1,1.7)],1:[(0,1.5,.9,1.4)],3:[(0,1.5,.9,1.4)]},'7a5a48')
        with b.at((1.45,0,0)): loft(b,4.9,5.9,7.2,3.,{0:[(-1.1,1.4,1.,1.5),(1.1,1.4,1.,1.5)],1:[(0,1.4,.9,1.4)],2:[(0,1.4,.9,1.4)]},'5f4c46');gable(b,4.9,5.9,10.2,4.3,.3,rust,.5,.4,1.5)
        with b.at((-2.35,0,0)): gable(b,3.,5.7,7.2,2.6,0,roof,.45,.3,1.6)
        stack(b,-1.25,-.9,7.5,9.,1.75,3);balcony(b,-2.3,7.2,2.3,2.8,1.1) if 0 else balcony(b,1.4,7.25,2.9,4.4,1.1);bench(b,-.1,3.3,1.5,.55);awning(b,-2.1,3.35,2.8,2.6,1.5);anvil(b,-3.,4.2)
    for n,f in (('ta',ta),('tb',tb),('tc',tc)):
        if n in ONLY:
            kit.CRISP=False;b=Foundry(171);b.hall=n=='tb';b.gate=False
            b.low=False;b.rng=np.random.default_rng(31);f(b)
            with b.far(): b.low=True;b.hall=True;b.rng=np.random.default_rng(31);f(b)
            try: mend(b)
            except Exception as e: print('no mend',e)
            done(b,'cy_kiln_'+n,2.1)
elif WAY=='glow':
    def ta(b):
        b.body(0,0,5.2,5.,0,3.4,{0:[entry,win(1.5,1,1.,1.25)],1:[win(.5)],3:[win(-.5)]})
        b.body(.15,-.1,4.9,4.8,3.35,3.,{0:[win(-1.,.7,1.1,1.4),win(1.,.7,1.1,1.4)],1:[win(.3,.7)],2:[win(0,.7)]},rich=(0,));b.body(.3,-.15,4.6,4.5,6.3,2.9,{0:[win(0,.6,1.5,1.5)],3:[win(.4,.7)]},rich=(0,));b.body(.45,-.2,4.1,4.,9.15,2.6,{0:[win(-.8,.6,.9,1.3),win(.9,.6,.9,1.3)],1:[win(0,.6)]},rich=(0,))
        b.roof(.45,11.7,-.2,4.,[(-3.,-.5),(-1.5,1.1),(.5,4.6),(1.5,1.8),(2.9,-.2)],.7,True,.8);b.roof(0,3.2,0,5.,[(-3.5,-.45),(-2.,.5),(2.1,.55),(3.6,-.5)],.5,False,.7)
        b.tree(-1.3,-.9,6.2,11.4,1.25,-.8,1);b.chimney(1.9,-1.3,12.4,2.6,.75);b.knees(0,2.4,3.5,5.2)
        for s in signs: b.root([(s*3.8,-.6,1.9,.4),(s*3.,.8,1.7,.8),(s*2.55,4.,1.8,.62),(s*2.4,7.2,1.9,.55),(s*2.1,10.6,1.6,.6),(s*.9,13.6,.3,.55),(-1.4,14.6,-.9,.7)],1,s<0);b.lamp((s*1.3,2.1,2.75))
        b.ladder(3.1,2.1,3.3);b.bench(-2.2,3.,1.4)
        with b.at((0,6.35,2.5)): b.clip((.2,0,0),(5.,.3,1.3),oak);[b.stick((x,.1,.5),(x,1.1,.5),.1,oak) for x in (-2.1,-.8,.6,1.8,2.5)];b.beam((-2.3,1.05,.5),(2.7,1.12,.5),.15,.16,oak)
    def tb(b):
        b.economy=True
        b.body(0,0,8.8,5.8,0,3.5,{0:[entry,win(-2.9,1.1,1.5,1.4),win(2.9,1.1,1.5,1.4)],1:[win(0)],3:[win(0)]},rich=(0,));b.body(-1.1,-.1,6.4,5.5,3.45,3.1,{0:[win(-1.9,.7,1.1,1.5),win(0,.7,1.1,1.5),win(1.9,.7,1.1,1.5)],3:[win(0,.7)],2:[win(0,.7)]},rich=(0,));b.body(-1.4,-.2,5.2,5.,6.5,2.8,{0:[win(-1.1,.6,1.1,1.4),win(1.1,.6,1.1,1.4)]},rich=(0,))
        b.roof(-1.4,9.25,-.2,5.,[(-3.5,-.5),(-1.8,.9),(-.5,4.2),(1.3,1.6),(3.4,-.4)],.75,True,.7);b.roof(3.3,3.4,0,5.8,[(-1.6,1.9),(.4,1.),(2.1,-.4)],.5,False,.7)
        b.tree(2.7,-1.4,2.2,9.6,1.6,-.5,-1);b.chimney(-3.1,-1.4,10.2,2.9,.9);b.knees(0,2.8,3.6,8.2)
        b.root([(-5.,-.7,2.6,.5),(-4.4,.8,2.7,.9),(-4.1,3.7,2.8,.66),(-4.3,6.6,2.4,.6),(-3.4,9.8,1.6,.66),(.9,11.4,-.6,.8)],1,True);b.root([(5.2,-.7,2.3,.5),(4.6,.9,2.9,.95),(3.4,3.9,2.9,.7),(2.6,6.4,2.1,.7),(2.5,9.,-.4,.9)],1,True)
        for x in (-1.4,1.4): b.lamp((x,2.2,3.15))
        b.bench(2.9,3.4,1.9);b.pile(-3.1,3.5,1.8,1.);duck(b,-1.1,3.3,4.2,1.6)
    def tc(b): # grown round one trunk, each floor turned a little further about it
        b.economy=True
        b.body(0,0,6.6,5.6,0,3.5,{0:[entry,win(-2.1,1.1,1.2,1.4),win(2.1,1.1,1.2,1.4)],1:[win(0)],3:[win(0)]},rich=(0,))
        with b.at((0,0,0),(0,9,0)): b.body(0,0,5.9,5.2,3.45,3.,{0:[win(-1.6,.7,1.1,1.5),win(.1,.7,1.1,1.5),win(1.8,.7,1.1,1.5)],1:[win(0,.7)],3:[win(0,.7)],2:[win(0,.7)]},rich=(0,))
        with b.at((.2,0,0),(0,-7,0)): b.body(0,0,5.,4.7,6.4,2.8,{0:[win(-1.1,.6,1.1,1.4),win(1.1,.6,1.1,1.4)],1:[win(0,.6)],2:[win(0,.6)]},rich=(0,));b.roof(0,9.1,0,4.7,[(-3.4,-.5),(-2.,.9),(-.2,3.),(1.9,1.1),(3.4,-.5)],.75,True,.7)
        b.roof(0,3.3,0,5.6,[(-4.1,-.5),(-2.4,.45),(2.4,.45),(4.1,-.5)],.5,False,.7);b.tree(-1.9,-1.1,5.4,10.2,1.5,.5,1);b.chimney(2.,-1.3,10.,2.6,.85);b.knees(0,2.7,3.6,6.4)
        b.root([(-4.1,-.7,2.3,.5),(-3.4,.9,2.6,.9),(-3.2,4.,2.7,.66),(-3.1,7.,2.3,.6),(-2.4,10.,1.,.66),(-1.9,11.4,-.8,.8)],1,True);b.root([(4.2,-.7,1.9,.5),(3.5,.9,2.5,.85),(3.1,4.2,2.7,.62),(2.9,7.4,2.,.55),(1.9,10.4,.3,.5)],1,False)
        for x in (-1.3,1.3): b.lamp((x,2.2,3.05))
        b.bench(2.2,3.3,1.6);b.pile(-2.5,3.4,1.5,1.)
    for n,f in (('ta',ta),('tb',tb),('tc',tc)):
        if n in ONLY:
            b=Fen(61+ord(n[1]));f(b);b.lod=True
            with b.far(): f(b)
            out(b,'cy_glow_'+n)
elif WAY=='steppe':
    def ta(b):
        foundation(b,2.9,8,[0]);walls(b,2.9,3.5,8,[2,6,4],t='8e7d6b',lattice=[1,7,3,5]);door(b,2.95,(1,))
        roof(b,3.7,3.5,.75,2.7,16,ash,0,(2,6,14,10),thin=True,top=False);walls(b,2.6,6.6,8,[1,7,4],False,4.05,oat,lattice=[2,6]);roof(b,3.4,6.6,.8,2.35,16,smoke,0,(2,6),thin=True,top=False);walls(b,2.25,9.7,8,[0,2,6],False,7.2,'ae9680',lattice=[1,7])
        roof(b,3.1,9.7,3.9,.5,16,oat,.42);collar(b,3.1,9.7,3.9,.5,.42,'544953');standard(b,.42,0,13.5,2.6,1.,2.5);chimney(b,-2.1,.4,9.4,2.4);window(b,3.,5.35,.9,1.4)
        for y,z in ((4.1,2.75),(7.3,2.5)):
            with b.at((0,0,z)):
                box(b,(0,y,0),(3.7,.28,1.5),heart);col(b,(0,y,0),(3.7,.28,1.5));[beam(b,(-1.75,y+h,.62),(1.75,y+h,.62),.14,.15,wood[1]) for h in (.5,1.05)];[beam(b,(s*1.6,y-1.5,-.3),(s*1.6,y,.6),.2,.2,oak) for s in both];[beam(b,(s*1.6,y,.62),(s*1.6,y+1.3,.62),.2,.2,oak) for s in both]
        jar(b,(-1.8,0,2.8),1.1,smoke)
    def tb(b):
        foundation(b,4.6,10,[0],rich=False);walls(b,4.6,3.9,10,[2,4,6,8],t='978574',lattice=[1,3,7,9]);door(b,4.68,(-1,1),1.05)
        roof(b,5.7,3.9,1.9,3.1,20,'baa98f',-.1,(2,6,10,14,18),thin=True,top=False);walls(b,3.,7.9,8,[0,2,6],False,5.6,oat,lattice=[1,7]);roof(b,4.,7.9,2.9,.9,16,oat,-.3,thin=True);collar(b,4.,7.9,2.9,.9,-.3,smoke);hornbow(b,-.2,11.,.2,1.7);standard(b,-.3,0,10.8,2.,1.1,2.4)
        for s in both:
            beam(b,(s*2.1,-1.5,6.6),(s*2.1,3.7,6.6),.4,.4,heart);col(b,(s*2.1,1.4,6.6),(.45,5.5,.45));lamp(b,(s*2.1,2.6,7.));bench(b,s*3.2,4.9,1.9)
        beam(b,(-2.6,3.6,6.6),(2.6,3.6,6.6),.42,.42,oak);canopy(b,0,4.7,4.9,2.9,4.1,.75,ink,False);hornbow(b,0,3.9,6.9,1.3);chimney(b,-2.7,-1.6,5.,3.);jar(b,(-1.5,0,5.3),1.1)
    def tc(b): # three rounds grown together
        foundation(b,3.7,9,[0]);walls(b,3.75,3.7,9,[2,4,7],t='a08a74',lattice=[1,8,3,6]);door(b,3.8,(-1,1),1.)
        roof(b,4.7,3.7,1.3,2.9,18,ash,0,(2,6,10,14),thin=True,top=False);walls(b,2.9,7.2,8,[0,2,6],False,4.9,oat,lattice=[1,7]);roof(b,3.8,7.2,3.,.55,16,smoke,.25,(2,6,10,14),thin=True,top=False);collar(b,3.8,7.2,3.,.55,.25,'544953');hornbow(b,.25,10.2,.3,1.4);standard(b,.25,0,10.2,2.4,1.,2.4)
        for s,h,k in ((-1,2.9,2.1),(1,3.6,1.9)):
            with b.at((s*3.9,0,-.7),(0,s*22,0)): foundation(b,k,7,[],rich=False);walls(b,k+.05,h,7,[0,2],False,t=oat if s<0 else 'ae9680');roof(b,k+.85,h,2.1,.4,14,oat if s>0 else ash,s*.15,thin=True,top=False);collar(b,k+.85,h,2.1,.4,s*.15,smoke)
        canopy(b,0,3.9,3.9,2.3,3.6,.65,red,False);[beam(b,(s*1.8,-1.,5.8),(s*1.8,3.1,5.8),.3,.3,heart) for s in both];[lamp(b,(s*1.8,2.4,6.1)) for s in both];[col(b,(s*1.8,1.4,5.8),(.4,5,.4)) for s in both]
        chimney(b,-1.9,-1.4,5.2,2.8);bench(b,2.6,4.1,1.6);jar(b,(-2.5,0,4.2),1.2);jar(b,(-3.1,0,3.7),.8,smoke)
    for n,f in (('ta',ta),('tb',tb),('tc',tc)):
        if n in ONLY:
            b=B(369+ord(n[1]));f(b)
            with b.far(): f(b)
            patina(b);done(b,'cy_steppe_'+n,1.45)
