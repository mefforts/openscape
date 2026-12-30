"""The wide world: 512 km by 512 km, with as much dry land as Oklahoma (181,037 square kilometres), and the two islands in the inland sea at its middle.
A zone is one entry below and nothing else. To add one, write its line and run this file. It decides:
  at       middle, kilometres east and south of the islands
  land     how high it lies (m), how much it rises and falls (m), how ridged (0 rolling .. 1 knife edges), how rough up close (0..1), stepped (0..1), duned (0..1)
  look     colours of what grows, of bare soil, of rock, of leaves; how much of the ground is grown over, how thick the woods are (0..1), snow lies above (m)
  trees    which models stand there and how large; `low` = smaller things between them
  air      fog colour, how thick, how saturated; kinds of weather
  mark     what stands in the middle: (model, scale, east m, south m, turn degrees, sunk m)
Output: game/world/land.bin (maps for the graphics card and the game) and land.json (names, trees, marks), and docs of the size it came to."""
import sys,os,json,zlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__));GAME=HERE+'/../game';N=512;KM=512.;PX=KM/N # one kilometre to a cell
TARGET=181037. # square kilometres
def Z(name,sub,at,land,look,trees,low,air,mark=(),also=()): return dict(name=name,sub=sub,at=at,land=land,look=look,trees=trees,low=low,air=air,mark=mark,also=also)
OAK=['oak_a','oak_b','oak_c','oak_d','oak_e'];PINE=['pine_a','pine_b','pine_c','pine_d','pine_e','pine_f','pine_g'];BIRCH=['birch','birch_b','birch_c'];MAPLE=['maple','maple_b','maple_c'];PALM=['palm_a','palm_b'];KAPOK=['kapok','kapok_b','kapok_c'];DEAD=['deadtree','gnarltree'];ROCK=['rock_a','rock_c','rock_e','rock_g'];CRAG=['crag_a','crag_b','crag_c']
ZONES=[
 # around the inland sea
 Z('Goldenmere Downs','long grass, and nobody in a hurry',(52,26),(46,150,.05,.35,0,0),('a8983e','7a5c38','7c776c','a89038',.95,.16,9999),OAK,['bush','flowers_a','flowers_b'],('d8c89c',.00020,1.04,['Clear','Clear','Clouds','Soft rain']),[('rn_chapel',1.6,0,0,20,0),('oak_e',2.6,60,-30,0,0)]),
 Z('Thornwick','the trees have been listening for some time',(-48,-52),(120,260,.18,.5,0,0),('46542c','3a3024','5c5e58','38502c',.95,.86,9999),PINE,['fern','mushrooms','stump','log'],('6c7a70',.00034,.88,['Mist','Clouds','Soft rain','Clear']),[('kn_circle',1.8,0,0,0,0),('mourner_e',4.2,0,-70,180,1)]),
 Z('Bellwether Coast','bells under the water, on some evenings',(38,-58),(34,190,.12,.45,0,0),('6f8a48','b8a070','8c8a84','64803c',.88,.30,9999),BIRCH,['bush_b','flowers_c'],('b8ccd4',.00022,1.02,['Clear','Clouds','Soft rain']),[('watch_c',2.4,0,0,0,0)]),
 Z('Saltglass Flats','a floor of sky',(-66,40),(12,16,0,.12,0,0),('c8bca0','e4dccc','b8a898','a89c70',.06,.0,9999),DEAD,['rock_b','bones'],('e8dcd0',.00016,.86,['Clear','Clear','Sandstorm']),[('greatsword',6.,0,0,15,3)]),
 # the high north
 Z('Highwinter','the roof of the world, and it leaks',(-20,-178),(1150,2300,.92,.85,0,0),('8a94a0','6c7078','5c626c','3c5044',.35,.18,640),PINE,['crag_a','ice_a'],('a8bccc',.00016,.80,['Clear','Snow','Blizzard','Mist']),[('ice_shrine',3.,0,0,0,0),('kn_gate',2.,0,120,0,0)]),
 Z('Frostmarch','walk on the blue, not on the white',(92,-196),(70,120,.10,.40,0,0),('8c9270','a8acac','80868c','4c6050',.55,.10,120),PINE[:3],['rock_a','ice_b'],('c0d0dc',.00020,.80,['Snow','Clear','Mist']),[('colossus',2.4,0,0,40,2)]),
 Z('Stormcrown','every road here is a ladder',(-128,-168),(760,1800,.95,.90,0,0),('5c6a4c','584c44','54585e','30482c',.55,.30,1100),PINE,CRAG,('8894a4',.00020,.88,['Thunderstorm','Clouds','Clear','Heavy rain']),[('cw_tower',3.,0,0,0,0)]),
 Z('Skerrow Fjords','the sea has fingers',(-206,-132),(380,1300,.80,.75,0,0),('5f7448','5e564c','62666a','385030',.72,.42,980),PINE,CRAG,('a4b8c4',.00022,.92,['Clouds','Heavy rain','Clear','Mist']),[('seagate',2.,0,0,0,0)]),
 Z('Silverbirk','paper bark and long light',(154,-150),(150,300,.15,.45,0,0),('9a9a50','6e5c40','8a8a86','c8b04c',.95,.66,9999),BIRCH,['fern','bush_c'],('d0d4cc',.00022,.98,['Clear','Mist','Clouds']),[('ruin_ring',2.2,0,0,0,0)]),
 # the west
 Z('Violet Steppe','the wind combs it all one way',(-134,-78),(260,220,.05,.35,0,0),('7a6498','6a5864','7c7484','8a6ca0',.97,.05,9999),BIRCH,['flowers_c','sage'],('b8aed0',.00020,1.06,['Clear','Clouds','Clear']),[('kn_stele',3.6,0,0,0,0),('kn_stele',2.6,40,24,60,0),('kn_stele',2.6,-40,30,-50,0)]),
 Z('Ochre Reach','steps for something with longer legs',(-138,14),(310,420,.25,.55,.95,0),('a88848','b46a3c','b0603a','8a8a40',.30,.05,9999),['ocotillo','yucca'],['cactus','sage','sage_b'],('e0a878',.00018,1.06,['Clear','Clear','Sandstorm']),[('arch_red',3.,0,0,0,0),('hoodoo_a',2.6,120,60,0,0)]),
 Z('Copperfall Canyons','the river left, and took its time about it',(-214,-28),(420,620,.45,.65,.85,0),('98804c','a8583c','9a4a34','7c8444',.28,.08,9999),['ocotillo','yucca'],['crag_red','cactus'],('d89c78',.00020,1.06,['Clear','Clear','Clouds']),[('temple',2.,0,0,0,0)]),
 Z('Bonewhite','the dunes remember being mountains',(-206,72),(60,110,.0,.10,0,1.),('d0bc8c','e8d4a8','c0a880','a89c60',.04,.0,9999),PALM,['bones','vl_bones_0'],('ecd8b4',.00018,.98,['Clear','Clear','Sandstorm']),[('vl_bones_1',5.,0,0,30,1),('sleeper',2.,0,260,0,6)]),
 Z('Suncradle','a tree for every lion',(-128,86),(90,140,.03,.35,0,0),('c09c44','a4683c','94805c','98983c',.92,.10,9999),['oak_c','oak_d'],['sage_b','bush'],('ecc88c',.00018,1.06,['Clear','Clear','Clouds']),[('fig_a',3.4,0,0,0,0)]),
 # the east
 Z('Amberwood','it has been October here for years',(118,-88),(180,340,.15,.50,0,0),('9c7434','5c402c','746c62','d87a28',.95,.76,9999),MAPLE,['mushrooms','fern','log'],('e0b88c',.00026,1.08,['Clear','Mist','Clouds','Soft rain']),[('shed',1.4,40,10,0,0),('maple_b',3.,0,0,0,0)]),
 Z('Blossom Vale','everybody comes back from here quieter',(116,-14),(130,420,.20,.45,.25,0),('86a050','8a6a50','8c8480','f09ab8',.95,.55,9999),['blossom'],['flowers_a','stepping'],('ecd0d8',.00022,1.06,['Clear','Clear','Soft rain','Mist']),[('lot_shrine',1.6,0,0,0,0)]),
 Z('The Crownlands','three kings, one hill',(180,-44),(110,240,.10,.40,0,0),('6e8c3c','80603c','84807a','587830',.95,.32,9999),OAK,['bush','flowers_b'],('cccca8',.00020,1.02,['Clear','Clouds','Soft rain']),[('castle_tower',1.,0,0,0,0),('rn_gate',1.8,0,110,0,0)]),
 Z('Titan\'s Steps','somebody was going somewhere',(212,8),(520,900,.35,.45,1.,0),('748a4c','6c5a48','6c7076','507038',.82,.30,1500),PINE,CRAG,('b4c0c8',.00018,.96,['Clear','Clouds','Mist']),[('colossus',4.,0,0,0,3)]),
 Z('Ironmoor','heather, iron, rain',(128,50),(210,200,.10,.55,0,0),('6a5a4c','4c3c34','5c5a5c','4c5038',.85,.06,9999),DEAD,['rock_d','bush_b'],('949ca4',.00030,.84,['Clouds','Heavy rain','Mist','Soft rain']),[('battlefield',2.,0,0,0,0),('greatsword',3.,30,-30,40,1)]),
 # the south
 Z('Mossgrave Fen','the path is a suggestion',(24,78),(7,26,.0,.30,0,0),('5a6838','3c3626','5c5c50','4c5c30',.96,.42,9999),['gnarltree','maple_c','deadtree'],['reeds','lily','mushrooms'],('8c9a80',.00044,.92,['Mist','Soft rain','Clouds','Heavy rain']),[('mourner_b',3.4,0,0,0,1),('graves_a',1.6,40,20,0,0)]),
 Z('Jadewater','green on green on green',(-54,118),(120,620,.35,.60,.75,0),('4c8034','6a4c30','60685c','3c7c30',.98,.92,9999),KAPOK+['palm_a'],['bigleaf','heliconia','fern'],('98c0a0',.00036,1.06,['Clear','Heavy rain','Mist','Thunderstorm']),[('temple',2.6,0,0,0,0),('sleeper',2.4,0,220,180,4)]),
 Z('Halcyon Shore','the good towel weather',(-134,164),(18,90,.02,.30,0,.25),('88a050','ecdcb4','b0a48c','6c9c3c',.55,.30,9999),PALM,['bigleaf','orchids'],('c4e4ec',.00016,1.08,['Clear','Clear','Clear','Soft rain']),[('seagate',1.6,0,0,0,0)]),
 Z('Duskmire','lanterns, but no hands',(46,142),(22,60,.05,.35,0,0),('504868','342c38','54505c','7a5c9c',.92,.55,9999),['gnarltree','blossom'],['mushrooms','reeds'],('8878a4',.00040,1.0,['Mist','Clouds','Clear']),[('mourner_d',4.,0,0,0,1),('lamp',2.,16,8,0,0)]),
 Z('Emberfall','still falling',(134,130),(520,1500,.75,.80,0,0),('4c4440','3c3432','443c3c','6a4a34',.12,.04,9999),['kn_tree_0','kn_tree_1','kn_tree_2'],['kn_shard_0','kn_shard_1'],('7c6058',.00030,.94,['Clouds','Clear','Mist']),[('kn_column_1',3.,0,0,0,0),('kn_gate',2.4,0,140,0,0)]),
 Z('Cinder Barrens','warm underfoot, at least',(204,96),(150,160,.10,.55,.20,0),('6c5444','54443c','544440','6c5838',.22,.03,9999),['deadtree','kn_tree_1'],['kn_shard_2','rock_red'],('b08870',.00024,.94,['Clear','Clouds','Sandstorm']),[('kn_circle',2.6,0,0,0,0)]),
 Z('Glimmerdeep','the ground hums if you lie on it',(84,196),(210,520,.40,.55,.35,0),('3c7874','2e4448','405c68','48a89c',.80,.24,9999),['vl_crystal_0','pine_d'],['vl_crystal_1','vl_crystal_2'],('78b4bc',.00026,1.08,['Clear','Mist','Clouds']),[('vl_crystal_2',7.,0,0,0,1)]),
 Z('Wraithwood','it is only the wind, says the wind',(188,176),(130,240,.12,.50,0,0),('787c74','4c4844','646664','9ca49c',.80,.62,9999),DEAD,['stump','bones','log'],('b4bcbc',.00040,.62,['Mist','Mist','Clouds']),[('graves_b',2.,0,0,0,0),('mourner_e',4.6,0,-60,0,1)]),
 Z('Windmother Plateau','she leans on everything',(-40,184),(860,240,.05,.40,.6,0),('94a050','78644c','847c70','70883c',.95,.05,9999),OAK[:2],['flowers_a','rock_f'],('c8d4dc',.00015,1.0,['Clear','Clear','Clouds']),[('watch_a',3.,0,0,0,0),('watch_b',2.4,160,30,0,0)]),
 Z('The Hollow Hills','knock first',(-212,148),(160,520,.02,.35,0,0),('5c8c3c','70543c','7c7c74','4c7434',.98,.22,9999),OAK,['mushrooms','flowers_c'],('b4c8a4',.00022,1.06,['Clear','Soft rain','Clouds']),[('kingtomb',2.4,0,0,0,0)]),
 Z('Greywater','more lake than land, and more sky than lake',(66,-138),(10,120,.10,.45,0,0),('6c7c50','605848','747a7c','4c6440',.95,.46,9999),PINE,['reeds','fern'],('b0bcc0',.00026,.92,['Mist','Clear','Clouds','Soft rain']),[('wayshrine_b',2.6,0,0,0,0)]),
 Z('Kingsfold','hedges older than the castle',(8,-96),(80,130,.03,.30,0,0),('7e9440','7c6040','88847c','60802e',.96,.22,9999),OAK,['hedge','bush','flowers_a'],('d0d4b4',.00020,1.02,['Clear','Clouds','Soft rain']),[('rn_tower',2.,0,0,0,0)]),
 Z('Last Light','you can see tomorrow from here',(190,-112),(300,980,.60,.65,0,0),('8a7c48','70584c','74686c','a87c38',.70,.24,1300),PINE,CRAG,('f0b490',.00018,1.08,['Clear','Clear','Clouds']),[('watch_d',4.,0,0,0,0)]),
]
def lin(h): c=np.array([int(h[i:i+2],16) for i in(0,2,4)])/255.;return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
# ---- noise on the kilometre grid
def grad(u,v,seed):
    r=np.random.default_rng(seed);a=r.random((256,256))*2*np.pi;i=np.floor(u).astype(int);j=np.floor(v).astype(int);f=u-i;g=v-j;w=lambda t:t*t*t*(t*(t*6-15)+10)
    d=lambda p,q:np.cos(a[(j+q)&255,(i+p)&255])*(f-p)+np.sin(a[(j+q)&255,(i+p)&255])*(g-q);x=w(f);y=w(g);return((d(0,0)*(1-x)+d(1,0)*x)*(1-y)+(d(0,1)*(1-x)+d(1,1)*x)*y)*1.5
def fbm(x,y,L,seed,o=5,g=.5): return sum(grad(x/L*2**i+i*7.3,y/L*2**i+i*3.1,seed+i)*g**i for i in range(o))
def reach(m): # distance in cells to the nearest true cell, by jump flooding
    n=len(m);J,I=np.mgrid[0:n,0:n];S=np.where(m[...,None],np.stack([J,I],-1),-9999)
    for st in[256,128,64,32,16,8,4,2,1,1]:
        for dj in(-st,0,st):
            for di in(-st,0,st):
                q=np.full_like(S,-9999);a=slice(max(0,dj),n+min(0,dj));b=slice(max(0,di),n+min(0,di));q[a,b]=S[max(0,-dj):n+min(0,-dj),max(0,-di):n+min(0,-di)]
                D=lambda s:(s[...,0]-J)**2+(s[...,1]-I)**2;k=D(q)<D(S);S[k]=q[k]
    return np.sqrt((S[...,0]-J)**2+(S[...,1]-I)**2)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bake():
    c=(np.arange(N)+.5)*PX-KM/2;X,Y=np.meshgrid(c,c)
    # the outline: a worn square with bays bitten out, and the inland sea with its strait
    r=((np.abs(X)/236)**3.2+(np.abs(Y)/236)**3.2)**(1/3.2);v=1.-r+.30*fbm(X,Y,120,11,6,.52)+.05*fbm(X,Y,20,31,3)
    d0=np.hypot((X+3)/1.25,Y);sea=17+6*fbm(X,Y,26,51,4);v=np.minimum(v,(d0-sea)*.020)
    ang=X*.88+Y*.48;st=np.abs(-X*.48+Y*.88+14*fbm(X,Y,60,61,3));v=np.minimum(v,np.where(ang<0,(st-4.5-.05*np.maximum(-ang-30,0))*.03,9)) # a strait to the western ocean
    lo,hi=-.6,.6
    for _ in range(40):
        t=(lo+hi)/2;a=((v>t)&(d0>sea)).sum()*PX*PX
        if a>TARGET: lo=t
        else: hi=t
    land=(v>t)&(d0>sea);sd=np.where(land,reach(~land),-reach(land))*PX # kilometres inland (or out to sea)
    # who owns which part, with worn borders
    wx=X+16*fbm(X,Y,46,71,4);wy=Y+16*fbm(X,Y,46,81,4);D=np.stack([np.hypot(wx-z['at'][0],wy-z['at'][1]) for z in ZONES]);D-=D.min(0);W=np.exp(-D/3.4);W/=W.sum(0);own=W.argmax(0)
    P=np.array([z['land'] for z in ZONES],float);K=np.tensordot(P.T,W,1);base,amp,rid,rough,step,dune=K
    inl=sm(0,7,sd);base=np.where(sd>0,3+(base-3)*inl*(.75+.5*sm(-.4,.4,fbm(X,Y,34,91,3))),np.maximum(-64,-6+sd*9));amp=amp*sm(-1.5,6,sd)+np.where(sd<0,14*sm(-12,-1,sd),0)
    near=sm(13,18,np.hypot(np.maximum(np.abs(X+3.07)-5.1,0),np.maximum(np.abs(Y)-2.05,0))+8.);base=-38+(base+38)*near;amp*=near # open sea round the islands
    hills=np.where(sd>0,.10*amp,0)*fbm(X,Y,18,101,3);base=base+hills
    col=lambda k:np.tensordot(np.stack([lin(z['look'][k]) for z in ZONES]).T,W,1);sc=lambda k:np.tensordot(np.array([float(z['look'][k]) for z in ZONES]),W,1)
    q=lambda rgb,a:np.concatenate([np.sqrt(np.clip(rgb,0,1)),a[None]],0).transpose(1,2,0)
    snow=np.tensordot(np.array([min(z['look'][6],3000)/3000. for z in ZONES]),W,1)
    C=[q(col(0),sc(4)),q(col(1),sc(5)),q(col(2),snow),q(col(3),np.clip(np.where(own==0,0,own)/255.,0,1))]
    A=np.stack([base,amp,rid,rough],-1).astype('<f2');A2=np.stack([step,dune,sm(18,0,sd)*0+np.clip(sd/40,-1,1),sm(150,40,base)*sm(1.,5.,sd)],-1).astype('<f2') # how near the coast; whether rivers run
    C8=[(np.clip(x,0,1)*255+.5).astype('u1') for x in C];O=own.astype('u1')
    raw=A.tobytes()+A2.tobytes()+b''.join(x.tobytes() for x in C8)+O.tobytes();open(GAME+'/world/land.bin','wb').write(zlib.compress(raw,9))
    out=[dict(name=z['name'],sub=z['sub'],at=[a*1000. for a in z['at']],trees=z['trees'],low=z['low'],leaf=z['look'][3],fog=z['air'][0],dens=z['air'][1],sat=z['air'][2],sky=z['air'][3],mark=[list(m) for m in z['mark']],dune=z['land'][5]) for z in ZONES]
    area=land.sum()*PX*PX;json.dump(dict(size=KM*1000,n=N,land=round(float(area)),zones=out),open(GAME+'/world/land.json','w'),indent=0)
    # a chart: shaded by height, for the map in the game
    b=np.where(sd>0,base+amp*.35*np.clip(fbm(X,Y,9,131,4),-1,1),-9);gy,gx=np.gradient(b/1000*6);sh=np.clip(.78+(-gx-gy)*.55,.35,1.35);cov=np.sqrt(np.clip(col(0),0,1))*sc(4)[None]+np.sqrt(np.clip(col(1),0,1))*(1-sc(4))[None];wood=sc(5)[None]*.55;cov=cov*(1-wood)+np.sqrt(np.clip(col(3),0,1))*.8*wood
    im=np.clip(cov*sh,0,1).transpose(1,2,0);im=np.where((b>snow*3000)[...,None],np.clip(np.array([.90,.93,.97])*sh[...,None],0,1),im);wa=np.array([.17,.33,.40])*(1-.45*sm(0,30,-sd))[...,None]+np.array([.10,.10,.08])*sm(3,0,-sd)[...,None];im=np.where((sd>0)[...,None],im,wa);edge=(own!=np.roll(own,1,0))|(own!=np.roll(own,1,1));im=np.where((edge&(sd>0))[...,None],im*.72,im)
    Image.fromarray((im*255).astype('u1')).resize((1024,1024),Image.LANCZOS).save(GAME+'/world/land_map.png');n=[(own[land]==i).sum()*PX*PX for i in range(len(ZONES))]
    print('%d zones, %d km2 of dry land in a map of %d km2; smallest zone %s %d km2, largest %s %d km2; %d KB'%(len(ZONES),area,KM*KM,ZONES[int(np.argmin(n))]['name'],min(n),ZONES[int(np.argmax(n))]['name'],max(n),os.path.getsize(GAME+'/world/land.bin')//1024))
    have={a['name'] for a in json.load(open(GAME+'/world/world.json'))['assets']};lost={m for z in ZONES for m in [*z['trees'],*z['low'],*[q[0] for q in z['mark']]]}-have;print('not in the asset table:',sorted(lost) or 'nothing')
if __name__=='__main__': bake()
