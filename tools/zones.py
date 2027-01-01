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
 Z('Thornwick','the trees have been listening for some time',(-48,-52),(120,260,.18,.5,0,0),('46542c','3a3024','5c5e58','38502c',.95,.86,9999),PINE,['fern','mushrooms','stump','log'],('56665a',0.00058,0.86,['Mist','Clouds','Soft rain','Clear']),[('kn_circle',1.8,0,0,0,0),('mourner_e',4.2,0,-70,180,1)]),
 Z('Bellwether Coast','bells under the water, on some evenings',(38,-58),(34,190,.12,.45,0,0),('6f8a48','b8a070','8c8a84','64803c',.88,.30,9999),BIRCH,['bush_b','flowers_c'],('b8ccd4',.00022,1.02,['Clear','Clouds','Soft rain']),[('watch_c',2.4,0,0,0,0)]),
 Z('Saltglass Flats','a floor of sky',(-66,40),(12,16,0,.12,0,0),('c4bab0','d8cec6','b0a49c','a89c80',.06,.10,9999),['fl_salt_a','fl_salt_a','deadtree'],['fl_salt_b','rock_b','fl_salt_b','bones'],('e8dcd0',.00016,.86,['Clear','Clear','Sandstorm']),[('greatsword',6.,0,0,15,3)]),
 # the high north
 Z('Highwinter','the roof of the world, and it leaks',(-20,-178),(1150,2300,.92,.85,0,0),('8a94a0','6c7078','5c626c','3c5044',.35,.18,640),PINE,['crag_a','ice_a'],('a8bccc',.00016,.80,['Clear','Snow','Blizzard','Mist']),[('ice_shrine',3.,0,0,0,0),('kn_gate',2.,0,120,0,0)]),
 Z('Frostmarch','walk on the blue, not on the white',(92,-196),(70,120,.10,.40,0,0),('4e6466','7f8c94','6c7a8a','4a666c',.55,.16,55),['fl_frost_a','fl_frost_a','fl_frost_a','pine_a','pine_c'],['fl_frost_b','rock_a','ice_b','fl_frost_b'],('c0d0dc',.00020,.80,['Snow','Clear','Mist']),[('colossus',2.4,0,0,40,2)]),
 Z('Stormcrown','every road here is a ladder',(-128,-168),(760,1800,.95,.90,0,0),('5c6a4c','584c44','54585e','30482c',.55,.30,1100),PINE,CRAG,('66727e',0.00032,0.84,['Thunderstorm','Clouds','Clear','Heavy rain']),[('cw_tower',3.,0,0,0,0)]),
 Z('Skerrow Fjords','the sea has fingers',(-206,-132),(380,1300,.80,.75,0,0),('5f7448','5e564c','62666a','385030',.72,.42,980),PINE,CRAG,('a4b8c4',.00022,.92,['Clouds','Heavy rain','Clear','Mist']),[('seagate',2.,0,0,0,0)]),
 Z('Silverbirk','paper bark and long light',(154,-150),(150,300,.15,.45,0,0),('9a9a50','6e5c40','8a8a86','c8b04c',.95,.56,9999),BIRCH,['fern','bush_c'],('d0d4cc',.00022,.98,['Clear','Mist','Clouds']),[('ruin_ring',2.2,0,0,0,0)]),
 # the west
 Z('Violet Steppe','the wind combs it all one way',(-134,-78),(260,220,.05,.35,0,0),('7a6498','6a5864','7c7484','8a6ca0',.97,.05,9999),['fl_violet_a','fl_violet_a','fl_violet_a','birch','birch_b'],['fl_violet_b','flowers_c','sage','fl_violet_b'],('b8aed0',.00020,1.06,['Clear','Clouds','Clear']),[('kn_stele',3.6,0,0,0,0),('kn_stele',2.6,40,24,60,0),('kn_stele',2.6,-40,30,-50,0)]),
 Z('Ochre Reach','steps for something with longer legs',(-138,14),(310,420,.25,.55,.95,0),('a88848','b46a3c','b0603a','8a8a40',.32,.16,9999),['fl_ochre_a','ocotillo','yucca'],['fl_ochre_b','cactus','sage','sage_b'],('e0a878',.00018,1.06,['Clear','Clear','Sandstorm']),[('arch_red',3.,0,0,0,0),('hoodoo_a',2.6,120,60,0,0)]),
 Z('Copperfall Canyons','the river left, and took its time about it',(-214,-28),(420,620,.45,.65,.85,0),('98804c','a8583c','9a4a34','7c8444',.28,.08,9999),['ocotillo','yucca'],['crag_red','cactus'],('d89c78',.00020,1.06,['Clear','Clear','Clouds']),[('temple',2.,0,0,0,0)]),
 Z('Bonewhite','the dunes remember being mountains',(-206,72),(60,110,.0,.10,0,1.),('d0bc8c','e8d4a8','c0a880','a89c60',.04,.0,9999),PALM,['bones','vl_bones_0'],('ecd8b4',.00018,.98,['Clear','Clear','Sandstorm']),[('vl_bones_1',5.,0,0,30,1),('sleeper',2.,0,260,0,6)]),
 Z('Suncradle','a tree for every lion',(-128,86),(90,140,.03,.35,0,0),('c09c44','a4683c','94805c','98983c',.92,.10,9999),['oak_c','oak_d'],['sage_b','bush'],('ecc88c',.00018,1.06,['Clear','Clear','Clouds']),[('fig_a',3.4,0,0,0,0)]),
 # the east
 Z('Amberwood','it has been October here for years',(118,-88),(180,340,.15,.50,0,0),('9c7434','5c402c','746c62','d87a28',.95,.52,9999),MAPLE,['mushrooms','fern','log'],('e0b88c',.00026,1.08,['Clear','Mist','Clouds','Soft rain']),[('shed',1.4,40,10,0,0),('maple_b',3.,0,0,0,0)]),
 Z('Blossom Vale','everybody comes back from here quieter',(116,-14),(130,420,.20,.45,.25,0),('86a050','8a6a50','8c8480','f09ab8',.95,.55,9999),['blossom'],['flowers_a','stepping'],('ecd0d8',.00022,1.06,['Clear','Clear','Soft rain','Mist']),[('lot_shrine',1.6,0,0,0,0)]),
 Z('The Crownlands','three kings, one hill',(180,-44),(110,240,.10,.40,0,0),('6e8c3c','80603c','84807a','587830',.95,.32,9999),OAK,['bush','flowers_b'],('cccca8',.00020,1.02,['Clear','Clouds','Soft rain']),[('castle_tower',1.,0,0,0,0),('rn_gate',1.8,0,110,0,0)]),
 Z('Titan\'s Steps','somebody was going somewhere',(212,8),(520,900,.35,.45,1.,0),('748a4c','6c5a48','6c7076','507038',.82,.30,1500),['fl_titan_a']+PINE[:4],['fl_titan_b','crag_a','crag_b','fl_titan_b','crag_c'],('b4c0c8',.00018,.96,['Clear','Clouds','Mist']),[('colossus',4.,0,0,0,3)]),
 Z('Ironmoor','heather, iron, rain',(128,50),(210,200,.10,.55,0,0),('6a5a4c','4c3c34','5c5a5c','4c5038',.85,.06,9999),DEAD,['rock_d','bush_b'],('76808a',0.00050,0.78,['Clouds','Heavy rain','Mist','Soft rain']),[('battlefield',2.,0,0,0,0),('greatsword',3.,30,-30,40,1)]),
 # the south
 Z('Mossgrave Fen','the path is a suggestion',(24,78),(7,26,.0,.30,0,0),('5a6838','3c3626','5c5c50','4c5c30',.96,.42,9999),['fl_fen_a','fl_fen_a','fl_fen_a','gnarltree'],['fl_fen_b','reeds','lily','mushrooms'],('66745c',0.00072,0.88,['Mist','Soft rain','Clouds','Heavy rain']),[('mourner_b',3.4,0,0,0,1),('graves_a',1.6,40,20,0,0)]),
 Z('Jadewater','green on green on green',(-54,118),(120,620,.35,.60,.75,0),('4c8034','6a4c30','60685c','3c7c30',.98,.74,9999),KAPOK+['palm_a'],['bigleaf','heliconia','fern'],('98c0a0',.00036,1.06,['Clear','Heavy rain','Mist','Thunderstorm']),[('temple',2.6,0,0,0,0),('sleeper',2.4,0,220,180,4)]),
 Z('Halcyon Shore','the good towel weather',(-134,164),(18,90,.02,.30,0,.25),('88a050','ecdcb4','b0a48c','6c9c3c',.55,.30,9999),['fl_halcyon_a','fl_halcyon_a','palm_a','palm_b'],['fl_halcyon_b','bigleaf','orchids','fl_halcyon_b'],('c4e4ec',.00016,1.08,['Clear','Clear','Clear','Soft rain']),[('seagate',1.6,0,0,0,0)]),
 Z('Duskmire','lanterns, but no hands',(46,142),(22,60,.05,.35,0,0),('504868','342c38','54505c','7a5c9c',.92,.55,9999),['fl_dusk_a','fl_dusk_a','gnarltree'],['fl_dusk_b','mushrooms','reeds'],('6c5c90',0.00056,0.98,['Mist','Clouds','Clear']),[('mourner_d',4.,0,0,0,1),('lamp',2.,16,8,0,0)]),
 Z('Emberfall','still falling',(134,130),(520,1500,.75,.80,0,0),('4c4440','3c3432','443c3c','6a4a34',.16,.30,9999),['fl_ember_a','fl_ember_a','kn_tree_0','kn_tree_1'],['fl_ember_b','kn_shard_0','fl_ember_b','kn_shard_1'],('604640',0.00050,0.94,['Clouds','Clear','Mist']),[('kn_column_1',3.,0,0,0,0),('kn_gate',2.4,0,140,0,0)]),
 Z('Cinder Barrens','warm underfoot, at least',(204,96),(150,160,.10,.55,.20,0),('6c5444','54443c','544440','6c5838',.24,.20,9999),['fl_cinder_a','fl_cinder_a','deadtree'],['fl_cinder_b','kn_shard_2'],('7c5040',0.00044,0.94,['Clear','Clouds','Sandstorm']),[('kn_circle',2.6,0,0,0,0)]),
 Z('Glimmerdeep','the ground hums if you lie on it',(84,196),(210,520,.40,.55,.35,0),('3c7874','2e4448','405c68','48a89c',.80,.24,9999),['fl_glimmer_a','fl_glimmer_a','fl_glimmer_a','pine_d'],['fl_glimmer_b','wd_shard_02','mushrooms','wd_shard_00'],('78b4bc',.00026,1.08,['Clear','Mist','Clouds']),[('vl_crystal_2',7.,0,0,0,1)]),
 Z('Wraithwood','it is only the wind, says the wind',(188,176),(130,240,.12,.50,0,0),('787c74','4c4844','646664','9ca49c',.80,.62,9999),['fl_wraith_a','fl_wraith_a','fl_wraith_a','deadtree','gnarltree'],['fl_wraith_b','stump','bones','fl_wraith_b','log'],('7c8688',0.00105,0.66,['Mist','Mist','Clouds']),[('graves_b',2.,0,0,0,0),('mourner_e',4.6,0,-60,0,1)]),
 Z('Windmother Plateau','she leans on everything',(-40,184),(860,240,.05,.40,.6,0),('94a050','78644c','847c70','70883c',.95,.05,9999),['fl_mother_a','fl_mother_a','oak_a'],['fl_mother_b','flowers_a','rock_f'],('c8d4dc',.00015,1.0,['Clear','Clear','Clouds']),[('watch_a',3.,0,0,0,0),('watch_b',2.4,160,30,0,0)]),
 Z('The Hollow Hills','knock first',(-212,148),(160,520,.02,.35,0,0),('5c8c3c','70543c','7c7c74','4c7434',.98,.22,9999),['fl_hollow_a']*3+OAK[:3],['fl_hollow_b','mushrooms','flowers_c'],('b4c8a4',.00022,1.06,['Clear','Soft rain','Clouds']),[('kingtomb',2.4,0,0,0,0)]),
 Z('Greywater','more lake than land, and more sky than lake',(66,-138),(10,120,.10,.45,0,0),('6c7c50','605848','747a7c','4c6440',.95,.46,9999),PINE,['reeds','fern'],('b0bcc0',.00026,.92,['Mist','Clear','Clouds','Soft rain']),[('wayshrine_b',2.6,0,0,0,0)]),
 Z('Kingsfold','hedges older than the castle',(8,-96),(80,130,.03,.30,0,0),('7e9440','7c6040','88847c','60802e',.96,.22,9999),OAK,['hedge','bush','flowers_a'],('d0d4b4',.00020,1.02,['Clear','Clouds','Soft rain']),[('rn_tower',2.,0,0,0,0)]),
 Z('Last Light','you can see tomorrow from here',(190,-112),(300,980,.60,.65,0,0),('8a7c48','70584c','74686c','a87c38',.70,.24,1300),PINE,CRAG,('f0b490',.00018,1.08,['Clear','Clear','Clouds']),[('watch_d',4.,0,0,0,0)]),
]
# ---- landmarks made for these zones (wide.py), in place of the one in the table. A part that turns goes on: axis, radians a second, height of its middle
def windmill(k,x,z,rate): return [['wd_mill',k,x,z,0,0],['wd_sails',k,x,z-13.6*k,0,0,'z',rate,49.5*k]]
import math
MARK={'Windmother Plateau':windmill(.9,210,80,.50)+windmill(.75,-190,150,.58),
 'Goldenmere Downs':windmill(.62,170,-90,.6)+[['rn_chapel',1.4,-160,80,20,0]],
 'Halcyon Shore':[['wd_beacon',.7,-190,-120,0,0],['wd_beam',1.,-190,-120,0,0,'y',.42,50.4],['seagate',1.6,220,0,0,0]],
 'The Crownlands':[['rn_gate',1.8,0,150,0,0]],
 'Saltglass Flats':[['greatsword',5.,190,-60,15,3]],
 'Glimmerdeep':[['wd_shard_01',2.,66,40,0,.5],['wd_shard_01',1.5,-62,48,70,.5]],'Wraithwood':[['graves_b',2.,66,30,0,0]]}
# the sky of a country: low, high, how much of it is that colour, what the sun looks like through it, and what drifts in the air (colour, how much)
SKY={'Duskmire':('c890b8','3a2a6a',.75,'ffd2c4','ffb060',.25),'Emberfall':('b85428','2c181c',.86,'ffb488','ff7024',.75),'Cinder Barrens':('d89468','6a4c4c',.65,'ffd0a4','ff8a40',.30),'Wraithwood':('c4ccc8','78868a',.80,'e6eef0','e8f0ff',.18),'Glimmerdeep':('8cdccc','1c5a78',.62,'e2fff4','60ffe0',.35),
'Frostmarch':('d6eaf8','5a90c8',.62,'eef5ff','ffffff',.12),'Highwinter':('cfe0f4','4878b8',.55,'f2f6ff','',0),'Violet Steppe':('f0c4e0','6a5ab0',.55,'fff0f6','e0a0ff',.14),'Ochre Reach':('ffc88c','4a78a8',.45,'fff0dc','',0),'Saltglass Flats':('fff0de','74b6d8',.62,'fffaf0','',0),'Suncradle':('ffdc98','5a90b0',.50,'fff2d4','',0),
'Blossom Vale':('ffccda','86a6d8',.52,'fff2f0','ffb0cc',.40),'Mossgrave Fen':('b4c68c','4a6456',.72,'f2ffda','a0ff70',.28),'Jadewater':('aeeed6','2c88a8',.50,'f8fff0','',0),'Ironmoor':('b8a090','56565e',.62,'fff0e4','',0),'Bonewhite':('fff4da','86b0c8',.52,'fffaea','',0),'Amberwood':('ffc070','6888a8',.46,'ffeccc','ffa030',.16),
'Halcyon Shore':('c6f2f2','2080c8',.62,'fffcf0','',0),'The Hollow Hills':('f0f0b0','74aec0',.50,'fffee4','ffffa0',.20),'Stormcrown':('98a4b8','303850',.66,'e8eeff','',0),'Skerrow Fjords':('a8b8c4','465868',.52,'eef4fa','',0),'Copperfall Canyons':('ffb684','3c7890',.50,'fff0e0','',0),'Thornwick':('98b0a0','3e5860',.52,'f4fff0','',0),
"Titan's Steps":('d8e8d0','4c88b0',.42,'fffff6','',0),'Windmother Plateau':('d8f0fc','3c88d0',.62,'ffffff','ffffff',.12),'Last Light':('ffae9e','504880',.62,'ffe0d4','',0),'Silverbirk':('e8ecf4','7098c0',.42,'fdfdff','',0),'Greywater':('b8c0c8','647280',.62,'eef2f8','',0)}
# the landmarks Astra made (tools/marks.py, tools/marks2.py, tools/marks3.py), and what moves on them: where it hangs, about which axis, and either radians a second or how long a swing takes and how far it goes
LM={'Thornwick':[('thornwick',),('thornwick_chimes',0,48,0,'y',3)],'Highwinter':[('highwinter',),('highwinter_wheel',-3,66,4.5,'z',7)],'Frostmarch':[('frostmarch',),('frostmarch_lantern',-30,29,0,'sz',6,9)],
 'Stormcrown':[('stormcrown',),('stormcrown_heart',0,86,0,'y',9),('stormcrown_orbit',0,86,0,'y',-15)],'Skerrow Fjords':[('skerrow',),('skerrow_boat',28,44,5,'sx',7,12)],'Violet Steppe':[('violet',),('violet_wheel',0,39,25,'z',11),('violet_kite',0,70,34,'sz',5,7)],
 'Ochre Reach':[('ochre',),('ochre_sun',29,85,14,'sz',24,17)],'Copperfall Canyons':[('copperfall',),('copperfall_basin',0,84,17,'sz',12,4)],'Bonewhite':[('bonewhite',),('bonewhite_censer',0,41,0,'sx',10,15)],'Suncradle':[('suncradle',),('suncradle_sun',0,58,0,'y',5)],
 'Amberwood':[('amberwood',),('amberwood_lantern',0,72,21,'sz',12,4),('amberwood_leaves',0,44,21,'y',6)],'Blossom Vale':[('blossom',),('blossom_rose',0,26,0,'y',3),('blossom_peach',0,58,0,'y',-5)],'Ironmoor':[('ironmoor',),('ironmoor_fly',0,36,22,'z',14),('ironmoor_crane',-3,78,-2,'sy',32,12)],
 'Mossgrave Fen':[('mossgrave',),('mossgrave_wheel',-14,28,17,'z',-8),('mossgrave_bell',5.5,34.66,1,'sx',5,13)],'Jadewater':[('jadewater',),('jadewater_lotus',1,88,4,'y',4)],'Emberfall':[('emberfall',),('emberfall_anvils',0,63,0,'y',-9)],
 'Cinder Barrens':[('cinder',),('cinder_ecliptic',0,55,0,'y',5),('cinder_meridian',0,55,0,'y',-3)],'The Hollow Hills':[('hollow',),('hollow_vane',0,57,-3,'sy',24,68),('hollow_mill',21,9,21,'z',10)],
 'Greywater':[('greywater',),('greywater_lamp',43,86,0,'sz',9,7),('greywater_fish',-24,40,0,'y',7)],'Kingsfold':[('kingsfold',),('kingsfold_clip',23,29,24,'sz',11,15)],
 "Titan's Steps":[('titan',),('titan_lantern',15,101,-9,'sz',12.8,6.4),('titan_silks',-28,46,-10,'sx',8.2,7.7)],'Saltglass Flats':[('saltglass',),('saltglass_bell',-6.2,57,0,'sx',9.2,5.3),('saltglass_clapper',-6.2,57,0,'sx',4.6,16.6)],
 'The Crownlands':[('crown',),('crown_diadem',0,76,0,'y',2.75)],'Duskmire':[('dusk',),('dusk_moon',20,15,-32,'sx',11.9,1.2),('dusk_boat',-14,73,-6,'sz',16.5,2.8)],'Glimmerdeep':[('glimmer',),('glimmer_heart',0,41,1,'y',-13.2),('glimmer_gear',0,41,16,'z',5)],
 'Wraithwood':[('wraith',),('wraith_hearse',0,54,-6,'sz',14.3,1.8),('wraith_lantern',0,38,60,'sz',8.6,7.5)],'Last Light':[('last',),('last_lenses',0,93,0,'y',6.6),('last_mirrors',0,100,0,'y',-5.5)],
 'Bellwether Coast':[('bells',),('bells_tenor',0,37,0,'sx',7.4,11.5),('bells_alto',16,31,0,'sx',5.5,15.5),('bells_fins',0,64,0,'y',12.6)],
 'Goldenmere Downs':[('golden',),('golden_vane',-39,89,18,'y',3.6)],'Silverbirk':[('silver',),('silver_meridian',5,44,4,'y',2.7),('silver_ecliptic',5,44,4,'x',-4.6),('silver_horizon',5,44,4,'z',6.1)],
 'Halcyon Shore':[('halcyon',),('halcyon_shell',0,55,0,'sz',19,7.3)],'Windmother Plateau':[('mother',),('mother_wheel',-35,81,21,'z',-17.8)]}
def stand(q):
    if len(q)==1: return ['lm_'+q[0],1.,0,0,0,0]
    n,x,y,z,ax,sp=q[:6]; return ['lm_'+n,1.,x,z,0,0,ax,round(math.radians(sp) if len(q)<7 else 2*math.pi/sp,4),y]+[round(math.radians(a),4) for a in q[6:]]
for _k,_v in LM.items(): MARK[_k]=[stand(q) for q in _v]+MARK.get(_k,[])
# the rock of a country (tools/stones.py)
STONE={'Goldenmere Downs':'honey','Thornwick':'mire','Bellwether Coast':'chalk','Saltglass Flats':'bonestone','Highwinter':'ice','Frostmarch':'ice','Stormcrown':'basalt','Skerrow Fjords':'slate','Silverbirk':'chalk','Violet Steppe':'kite','Ochre Reach':'mesa','Copperfall Canyons':'mesa','Bonewhite':'bonestone','Suncradle':'honey','Amberwood':'fey','Blossom Vale':'fey',
'The Crownlands':'honey',"Titan's Steps":'titan','Ironmoor':'rust','Mossgrave Fen':'mire','Jadewater':'jade','Halcyon Shore':'chalk','Duskmire':'mire','Emberfall':'slag','Cinder Barrens':'slag','Glimmerdeep':'glimmer','Wraithwood':'slate','Windmother Plateau':'kite','The Hollow Hills':'fey','Greywater':'slate','Kingsfold':'chalk','Last Light':'last'}
# the eighteen countries that once borrowed each other's trees (tools/flora2.py): their own comes first and often, some of the old ones stay between
TREES={'Goldenmere Downs':('golden',2),'Thornwick':('thorn',5),'Bellwether Coast':('bell',2),'Highwinter':('high',3),'Stormcrown':('storm',4),'Skerrow Fjords':('fjord',4),'Silverbirk':('silver',2),'Copperfall Canyons':('copper',2),'Bonewhite':('bone',2),'Suncradle':('lion',1),'Amberwood':('amber',2),'Blossom Vale':('blossom',1),'The Crownlands':('crown',1),'Ironmoor':('iron',3),'Jadewater':('jade',1),'Greywater':('grey',4),'Kingsfold':('fold',2),'Last Light':('last',5)}
for z in ZONES:
    if z['name'] in TREES: k,n=TREES[z['name']];z['trees']=['fl_%s_a'%k]*n+list(z['trees']);z['low']=['fl_%s_b'%k]*(1+len(z['low'])//2)+list(z['low'])
for z in ZONES: z['low']=[{'crag_a':'st_%s_d','crag_b':'st_%s_e','crag_c':'st_%s_a'}[q]%('slate' if z['name']=='Highwinter' else STONE[z['name']]) if q in('crag_a','crag_b','crag_c') else q for q in z['low']] # outcrops of the country's own rock, not of the first island's sandstone
OWN=['fl_%s_%s'%(k,q) for k,_ in TREES.values() for q in 'ab']+['st_%s_%s'%(s,k) for s in sorted(set(STONE.values())) for k in 'abc']+['lm_'+q[0] for v in LM.values() for q in v]+['wd_mill','wd_sails','wd_beacon','wd_beam','wd_bell','wd_orrery','wd_ring_00','wd_ring_01','wd_ring_02','wd_crown','wd_hulk','wd_hand','wd_lanterns','wd_geode','wd_pale','wd_shard_00','wd_shard_01','wd_shard_02']+['fl_%s_%s'%(q,k) for q in 'violet ochre salt frost dusk wraith ember cinder glimmer halcyon titan hollow fen mother'.split() for k in 'ab'] # models that only the wide world uses
# ---- things to come across: one place in every 4 km square, of a kind that suits the zone. [model, size, metres east, metres south, turned, sunk]
import math
def ring(m,n,r,s=1.,sink=0.): return [[m[i%len(m)] if isinstance(m,list) else m,s*(.85+.3*((i*7)%5)/5),round(r*math.sin(i*2*math.pi/n),1),round(r*math.cos(i*2*math.pi/n),1),round(i*360/n),sink] for i in range(n)]
SITES={
 'camp':[['camp',1.,0,0,0,0],['drywall',1.,-9,4,70,0],['drywall_b',1.,8,7,-30,0],['log',1.,5,-6,20,0]],
 'tower':[['rn_tower',1.,0,0,0,0],['ruin_wall',1.,18,6,40,.4],['camp',1.,-15,14,150,0]],
 'ring':[['ruin_ring',1.2,0,0,0,0],['wayshrine_b',1.4,0,0,0,0]],
 'stones':ring('kn_stele',7,11.,2.1,.4),
 'graves':[['graves_a',1.1,-7,0,0,0],['graves_b',1.1,7,1,10,0],['mourner_b',1.5,0,-10,0,0],['wayshrine_c',1.2,0,9,180,0]],
 'chapel':[['rn_chapel',1.,0,0,0,.3],['graves_a',1.,19,4,90,0]],
 'arcade':[['rn_arcade',1.2,0,0,0,.6],['rn_arcade',1.2,40,3,4,1.6],['ruin_wall',1.,-28,3,10,.8]],
 'gate':[['rn_gate',1.3,0,0,0,.6],['oldpave_a',1.6,0,14,0,.05],['oldpave_a',1.6,1,22,30,.05],['wayshrine',1.2,-11,14,0,0]],
 'piers':[['aq_pier',1.,0,0,0,0],['aq_stub',1.,-46,4,0,2],['aq_pier',.9,44,-3,180,3]],
 'battle':[['battlefield',1.3,0,0,0,0],['battlefield',1.1,14,8,120,0],['greatsword',1.,-10,-12,30,1.5]],
 'fall':[['ringfall',1.5,0,0,0,1.5],['waking',1.2,14,12,0,0]],
 'bones':[['vl_bones_0',1.3,0,0,0,.6],['vl_bones_3',1.4,26,14,60,.4],['bones',1.5,-8,12,0,0]],
 'ribs':[['vl_bones_2',1.4,0,0,0,1.5],['vl_bones_3',1.2,-18,9,20,.4]],
 'crystals':[['wd_shard_01',1.9,0,0,0,.6],['wd_shard_00',1.7,11,5,40,.3],['wd_shard_02',2.4,-9,7,80,.2],['wd_shard_01',1.1,3,-14,200,.3]],
 'watchers':[['watch_a',1.8,0,0,0,.4],['watch_c',1.8,14,3,10,.6],['watch_d',1.8,-14,2,-8,.6]],
 'keeper':[['mourner_e',2.6,0,0,0,.2],['waking',1.2,0,7,0,0]],
 'mourners':ring(['mourner','mourner_b','mourner_c','mourner_e'],6,9.,1.3)+[['wayshrine',1.5,0,0,0,0]],
 'columns':[['kn_column_1',.8,0,0,0,1],['kn_column_3',.55,24,10,40,1],['kn_bowl',1.6,6,20,0,.1]],
 'elder':[['elder',1.1,0,0,0,.5],['waking',1.2,0,14,0,0]],
 'giant':[['colossus',1.3,0,0,0,2]],
 'wreck':[['wreck',1.2,0,0,0,1.5],['barrel',1.,14,8,0,0]],
 'ice':[['ice_a',2.4,0,0,0,.6],['ice_b',2.4,9,6,50,.4],['ice_a',1.6,-9,5,130,.4],['wayshrine_c',1.4,0,12,180,0]]}
FIND={'Goldenmere Downs':'camp chapel stones ring gate','Thornwick':'elder mourners keeper graves','Bellwether Coast':'watchers camp tower wreck','Saltglass Flats':'bones battle wreck fall','Highwinter':'ice watchers mourners','Frostmarch':'ice camp ribs watchers','Stormcrown':'tower watchers keeper','Skerrow Fjords':'watchers camp gate wreck','Silverbirk':'ring camp elder chapel','Violet Steppe':'stones camp mourners giant','Ochre Reach':'camp fall arcade bones','Copperfall Canyons':'arcade gate camp','Bonewhite':'ribs bones battle fall','Suncradle':'camp stones gate','Amberwood':'elder camp graves ring','Blossom Vale':'keeper ring gate elder','The Crownlands':'tower chapel gate arcade','Titan\'s Steps':'giant watchers piers','Ironmoor':'battle stones tower graves','Mossgrave Fen':'graves mourners camp piers','Jadewater':'arcade ring giant','Halcyon Shore':'wreck camp piers','Duskmire':'mourners elder keeper','Emberfall':'columns battle','Cinder Barrens':'columns battle bones camp','Glimmerdeep':'crystals crystals ring','Wraithwood':'graves chapel mourners tower','Windmother Plateau':'watchers stones camp fall','The Hollow Hills':'stones elder keeper graves','Greywater':'piers camp keeper','Kingsfold':'chapel tower gate arcade camp','Last Light':'watchers gate camp'}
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
    heart=[] # where each zone's landmark stands: dry ground well inside it, as near as may be to the place named above
    for i,z in enumerate(ZONES): s=np.where((own==i)&(sd>5),np.hypot(X-z['at'][0],Y-z['at'][1])-1.2*np.minimum(sd,14)-.9*np.minimum(reach(own!=i)*PX,12),1e9);k=int(s.argmin());heart.append([float(X.flat[k]*1000),float(Y.flat[k]*1000)])
    from patchwork import lay;snowy=lay(ZONES,W,own,base,amp,rid,rough,step,dune,sd) # the third island: one square of every country
    q=lambda rgb,a:np.concatenate([np.sqrt(np.clip(rgb,0,1)),a[None]],0).transpose(1,2,0)
    snow=np.tensordot(np.array([min(z['look'][6],3000)/3000. for z in ZONES]),W,1);snow=np.where(snowy>0,snowy/3000.,snow)
    C=[q(col(0),sc(4)),q(col(1),sc(5)),q(col(2),snow),q(col(3),np.clip(np.where(own==0,0,own)/255.,0,1))]
    A=np.stack([base,amp,rid,rough],-1).astype('<f2');A2=np.stack([step,dune,sm(18,0,sd)*0+np.clip(sd/40,-1,1),sm(150,40,base)*sm(1.,5.,sd)],-1).astype('<f2') # how near the coast; whether rivers run
    C8=[(np.clip(x,0,1)*255+.5).astype('u1') for x in C];O=own.astype('u1')
    raw=A.tobytes()+A2.tobytes()+b''.join(x.tobytes() for x in C8)+O.tobytes();open(GAME+'/world/land.tmp','wb').write(zlib.compress(raw,9));os.replace(GAME+'/world/land.tmp',GAME+'/world/land.bin')
    out=[dict(name=z['name'],sub=z['sub'],at=heart[i],trees=z['trees'],low=z['low'],leaf=z['look'][3],fog=z['air'][0],dens=z['air'][1],sat=z['air'][2],sky=z['air'][3],mark=[list(m) for m in MARK.get(z['name'],z['mark'])],hue=list(SKY.get(z['name'],())),finds=FIND[z['name']].split(),stone=STONE[z['name']],dune=z['land'][5]) for i,z in enumerate(ZONES)]
    area=land.sum()*PX*PX;json.dump(dict(size=KM*1000,n=N,land=round(float(area)),own=OWN,sites=SITES,zones=out),open(GAME+'/world/land.json','w'),indent=0)
    # a chart: shaded by height, for the map in the game
    b=np.where(sd>0,base+amp*.35*np.clip(fbm(X,Y,9,131,4),-1,1),-9);gy,gx=np.gradient(b/1000*6);sh=np.clip(.78+(-gx-gy)*.55,.35,1.35);cov=np.sqrt(np.clip(col(0),0,1))*sc(4)[None]+np.sqrt(np.clip(col(1),0,1))*(1-sc(4))[None];wood=sc(5)[None]*.55;cov=cov*(1-wood)+np.sqrt(np.clip(col(3),0,1))*.8*wood
    im=np.clip(cov*sh,0,1).transpose(1,2,0);im=np.where((b>snow*3000)[...,None],np.clip(np.array([.90,.93,.97])*sh[...,None],0,1),im);wa=np.array([.17,.33,.40])*(1-.45*sm(0,30,-sd))[...,None]+np.array([.10,.10,.08])*sm(3,0,-sd)[...,None];im=np.where((sd>0)[...,None],im,wa);edge=(own!=np.roll(own,1,0))|(own!=np.roll(own,1,1));im=np.where((edge&(sd>0))[...,None],im*.72,im)
    im=np.concatenate([im,(sd>0)[...,None]*1.],2);Image.fromarray((im*255).astype('u1'),'RGBA').resize((1024,1024),Image.LANCZOS).save(GAME+'/world/land_map_.png');os.replace(GAME+'/world/land_map_.png',GAME+'/world/land_map.png');n=[(own[land]==i).sum()*PX*PX for i in range(len(ZONES))]
    print('%d zones, %d km2 of dry land in a map of %d km2; smallest zone %s %d km2, largest %s %d km2; %d KB'%(len(ZONES),area,KM*KM,ZONES[int(np.argmin(n))]['name'],min(n),ZONES[int(np.argmax(n))]['name'],max(n),os.path.getsize(GAME+'/world/land.bin')//1024))
    have={a['name'] for a in json.load(open(GAME+'/world/world.json'))['assets']};lost={m for z in ZONES for m in [*z['trees'],*z['low'],*[q[0] for q in z['mark']]]}|{q[0] for s in SITES.values() for q in s};lost-=have|set(OWN);print('not in the asset table:',sorted(lost) or 'nothing')
if __name__=='__main__': bake()
