"""The small places off the road on the first two islands, and the trails that lead from one to the next. Everything in them was already here; what is new is somewhere to walk to.
    python tools/nooks.py [--draw]      after terrain.py, vile.py and layout.py; then farlight.py (both islands) and an import
It picks the gentlest ground near each spot asked for, levels a yard there, finds the easiest way on foot from the roads to every one of them (a trail may start from another trail), treads all of that into the ground cover, and takes whatever grew in the way out of instances.bin.
.cache/nooks_base.npz keeps the ground as it was before, so it can be run again with other spots; delete that file after terrain.py --reshape.
Output: height*.bin, cover*_*.bin, instances.bin, world.json, and world/nooks.json: [{name, sub, x, z, yaw, r, track, put: [[model, x, z, turned, size, lifted], ...]}], read by scripts/corners.gd. Rows without a name are waymarks."""
from common import *
import json,zlib,sys,math,heapq,os
from corners import ring,line,pi
def zr(n): return zlib.decompress(open(f'{GAME}/world/{n}.bin','rb').read())
def zw(n,a): open(f'{GAME}/world/{n}.bin','wb').write(zlib.compress(a.tobytes(),9))
def chess(): # mid-game, and both sides in trouble
    q=[];s=3.0
    for i in range(8):
        for j in range(8):
            if (i+j)%2==0: q.append(['oldpave_a',(i-3.5)*s,(j-3.5)*s,0,'sq',.0])
    at=lambda i,j: ((i-3.5)*s,(j-3.5)*s)
    for i,j,m,k in((0,0,'watch_a',.34),(7,0,'watch_a',.34),(4,0,'tk_statue',.5),(3,2,'mourner_e',.55),(2,0,'mourner_b',.62),(5,3,'mourner_b',.62),(0,1,'wy_cairn',.9),(1,2,'wy_cairn',.9),(2,3,'wy_cairn',.9),(5,1,'wy_cairn',.9),(6,1,'wy_cairn',.9),(7,2,'wy_cairn',.9)): x,z=at(i,j);q.append([m,x,z,0,k,.1])
    for i,j,m,k in((0,7,'watch_b',.34),(5,7,'watch_b',.34),(6,7,'mourner_c',.6),(3,5,'mourner',.6),(4,4,'mourner_d',.5),(0,6,'wy_mile',1.1),(1,5,'wy_mile',1.1),(3,6,'wy_mile',1.1),(4,5,'wy_mile',1.1),(6,6,'wy_mile',1.1),(7,5,'wy_mile',1.1)): x,z=at(i,j);q.append([m,x,z,pi,k,.1])
    return q+[['wy_cairn',-15,2,.4,.8,0],['wy_cairn',-15.6,4.5,1.,.8,0],['mourner_b',15.5,-2,-1.2,.62,0],['wy_mile',15,1.5,.3,1.,0],['wy_mile',16,3,.8,1.,0],['rm_armchair',0,-14.4,0,1.2,0],['rm_armchair',0,14.4,pi,1.2,0],['rm_lantern_floor',1.6,-14.6,0,1.1,0],['rm_lantern_floor',1.6,14.6,0,1.1,0],['wy_bench',-9,16,2.6,1,0]]
FE='fa_fence'
DICE={'Nine Above':'Nine Below'} # a place renamed keeps the throw it was sited with
# island: [(name, what is said of it, about where (the island's own metres), room, pieces)]
A=[
('Farrow End','seven chimneys, and a field that thinks it is the sea',-1640,-60,50,[['tk_well',0,0,0,1.1,0],*[[f'hs_down_{"abcde"[k%5]}',29*math.sin(a),29*math.cos(a),a+pi,1,0] for k,a in enumerate((.75,1.55,2.4,3.25,4.1,4.9,5.65))],['fa_mill',-30,-34,.7,1.15,0],['fa_barn',36,-26,-.9,1,0],['fa_silo',44,-12,0,1,0],*[['fa_wheat',-44+3.6*k,8,pi/2,1,0] for k in range(3)],*[['fa_wheat',-44+3.6*k,-5,pi/2,1,0] for k in range(3)],*[['fa_cabbage',38+4*k,10,pi/2,1,0] for k in range(2)],['fa_scare',-46,2,.6,1,0],['tk_plot',17,31,.4,1,0],['tk_plot',-15,33,-.3,1,0],['washline',12,14,.5,1,0],['washline',-14,-10,2.,1,0],['tk_cart',9,-7,1.2,1,0],['tk_loaded',-9,9,2.2,1,0],['tk_coop',21,-6,-1.,1,0],['tk_trough',-4,-6,.2,1,0],['tk_bench',3.5,3.5,.8+pi,1,0],['tk_bench',-3.5,3.5,-.8+pi,1,0],*ring('yardlamp',5,15,.3),['fa_hay',28,-14,.3,1,0],['fa_hay',31,-16,1.2,1,0],['fa_bales',26,-19,.6,1,0],*line(FE,4,-10,41,-28,37,.22),*line(FE,4,10,41,28,37,-.22)]),
('The Slow Dance','they take one step every hundred years. Do not hurry them',-1220,-480,27,[*ring(['watch_a','watch_c','watch_b','watch_d'],13,21,.24,pi+.5,1.1,-.2),*ring(['watch_d','watch_b'],6,9.5,.2,pi-.6,.8,-.1),['wy_shrine',0,0,0,1.1,0],*ring('lo_ruin_pot',5,3.4,.6),['wy_bench',13,25,pi+.5,1,0]]),
('The Lists','the last joust ended in a draw, and then in a picnic',-780,-570,42,[*line('fa_wall',8,-22,0,22,0,0.),*line(FE,9,-26,-8,26,-8,0.),*line(FE,9,-26,9,26,9,0.),*[['tk_awning',x,-14,0,1.3,0] for x in(-14,-7,0,7,14)],*[['tk_bench',x,-12.6,0,1,0] for x in(-14,-7,0,7,14)],*[['rm_banner',x,-17,0,1.9,0] for x in(-17.5,-10.5,-3.5,3.5,10.5,17.5)],['camp',-33,-14,.8,1,0],['camp',33,-14,-.8,1,0],['tk_rack',-30,-4,1.57,1,0],['tk_rack',30,-4,-1.57,1,0],['tk_gate_down',0,27,0,.8,0],['fa_hay',-27,17,.3,1,0],['fa_hay',-24,19,1.3,1,0],['tk_trough',26,16,-.5,1,0],['tk_casks',20,-16,.2,1,0],['sc_table',-19,20,.6,1,0],['picnic',13,18,.4,1.2,0],['picnic',16,21,1.4,1.2,0],['lo_ruin_jar',14,20,0,1,0],['mourner_e',0,-22,0,1.1,0]]),
('The Ring of Wagons','they circled them against the dark, and the dark sat down with them',-1060,-60,25,[*[['wy_wagon',13.5*math.sin(a),13.5*math.cos(a),a+pi/2,1,0] for a in(.9,1.9,2.85,3.75,4.7,5.5)],['camp',0,0,.3,1,0],*ring('tk_bench',5,6,.2),['rm_harp',4.5,-4,-2.3,1.1,0],['tk_sacks',-8,8,.5,1,0],['tk_casks',8,8,-.8,1,0],['tk_trough',-3,17,.2,1,0],['rm_rug_round',-4,-5,0,1.4,.03],*ring('yardlamp',3,10,1.4)]),
('The Apologetic Woodcutter','he says sorry to each of them first. It takes all day',-900,290,28,[['hs_down_c',-9,-13,.3,1,0],['tk_logs',6,-4,.2,1.2,0],['tk_logs',10,-3,.1,1.2,0],['tk_logs',8,-9,1.5,1.2,0],['tk_stack',-1,-6,0,1,0],['tk_stack',2.4,-6.4,0,1,0],['sh_crane',15,-10,-.9,1,0],['rm_workbench',0,1,.2,1.2,0],['tk_rack',-5,1,.3,1,0],['wy_broken',14,7,-.9,1,0],*ring('stump',9,18,.2,0.,1.),['stump',4,7,0,1,0],['stump',-6,9,1,1.2,0],['stump',1,11,2,.9,0],['rm_armchair',-4,6,2.8,1,0],['graves_a',-17,4,1.,.8,0],['tk_cart',9,3,.7,1,0]]),
('The Fifth Face','the temple will only admit to four',-1510,610,33,[['tk_statue',0,-9,0,2.3,-.3],['ruin_wall',-14,-10,.5,1,0],['ruin_wall',14,-10,-.5,1,0],['ruin_wall',-19,5,1.4,1,0],['ruin_ring',0,-9,.4,1.15,-.6],*line('oldpave_b',5,0,20,0,0,0.),['kn_bowl',-5,1,0,.36,0],['kn_bowl',5,1,0,.36,0],['lo_ruin_jar',-3,-1,0,1,0],['lo_ruin_pot',3.4,-2,0,1,0],['lo_ruin_pot',4.3,-1,0,1,0],['wayshrine_b',-11,13,1.,1,0],['gnarltree',18,7,0,1.3,0]]),
('The Last Beacon','it was lit once, and nobody came. It has not mentioned it since',-740,1260,25,[['rn_tower',0,-9,0,1,0],['kn_bowl',0,5,0,.75,0],['tk_stack',-6,4,.5,1,0],['tk_stack',-7,7,1.2,1,0],['tk_logs',7,4,-.4,1,0],['wy_bench',-3,13,pi,1,0],['camp',11,10,-.6,1,0],['tk_rack',9,-3,-1.3,1,0],['wy_cairn',-13,3,0,1.2,0]]),
('The Third Tide','two tides brought her in. The third had better manners',-1080,1230,44,[['sh_galleon',0,-8,.95,1,-3.6],['sh_skiff',17,12,.6,1,0],['sh_skiff',20,9,1.1,1,0],['sh_sloop',-21,13,2.2,1,-.2],['camp',-6,24,.4,1,0],['lo_sand_crate',6,15,.3,1,0],['lo_sand_crate',7.6,16,.9,1,0],['lo_sand_barrel',5,17,0,1,0],['tk_casks',11,18,-.5,1,0],['tk_sacks',2,18,.5,1,0],['rm_chest_open',-2,15,2.8,1.1,0],['rm_wardrobe',-13,16,.3,1,0],['rm_harp',-16,17,.6,1,0],['rm_table_long',-10,20,.2,1,0],['washline',12,25,.1,1,0],['wy_cairn',26,20,0,1,0]]),
('The Honey Tithe','one jar in ten goes back to the bees',-350,590,36,[['hs_down_b',-18,-16,.6,1,0],*[['fa_hives',-8+5*k,-16-(k%2),0,1,0] for k in range(5)],*[['fa_lavender',13,-9+4.2*k,0,1,0] for k in range(4)],*[['fa_orchard',-20+6.5*i,-3+7*j,i*1.3+j,1,0] for i in range(3) for j in range(3)],['tk_cart',0,-8,1.3,1,0],['lo_lamp_jar',1.5,-5,0,1,0],['lo_lamp_jar',2.4,-5.6,0,1,0],['lo_lamp_jar',2.2,-4.4,0,1,0],['tk_bench',3,13,pi+.3,1,0],['rm_scales',4.4,-6,.3,1,0],*line(FE,4,-18,26,-4,28,-.14),*line(FE,4,6,28,20,26,.14)]),
('Up, Mostly','fares are by weight. Coming down is free',-170,790,34,[['wy_balloon',-13,-9,.3,1.2,0],['wy_balloon',5,-16,1.4,1.45,0],['wy_balloon',18,-4,2.1,1,0],['wy_balloon',-20,9,2.6,.8,0],['tk_awning',-2,6,pi,1.1,0],['rm_scales',1.6,6.8,pi,1.2,0],['rm_desk',-2,4.6,pi,1,0],['tk_sacks',6,5,.4,1,0],['tk_sacks',8,6.6,1.5,1,0],['tk_sacks',6.6,8,2.5,1,0],['tk_bench',-7,13,2.7,1,0],['tk_bench',-3,15,3.,1,0],['wy_sign',4,18,.1,1,0],['wy_cairn',12,10,0,.9,0]]),
('The Night Office','she keeps the stars in, and the weather out',-340,1290,34,[['wd_orrery',0,-10,0,.42,.3],['rn_tower',-20,-14,.9,.8,0],['rm_desk',-4,9,2.8,1.1,0],['rm_desk',4,9.4,-2.9,1.1,0],['rm_shelf_books',-9,7,1.9,1,0],['rm_shelf_books',-10,4.6,1.7,1,0],['rm_shelf_books',9,7,-1.9,1,0],['rm_globe',0,11,0,1.3,0],['rm_clock',10.4,4.6,-1.7,1,0],['rm_lantern_floor',-6.5,9.6,0,1.1,0],['rm_lantern_floor',6.5,10,0,1.1,0],['rm_rug_long',0,9,pi/2,2.,.03],['rm_armchair',-2.5,13.6,2.8,1,0],['hs_lamp_b',20,-12,-.9,1,0],['yardlamp',13,2,0,1,0]]),
('Weir End','the river comes to the door, so nobody has troubled with a road',0,1250,36,[['hs_lamp_a',-13,-13,.5,1,0],['hs_lamp_c',2,-18,0,1,0],['hs_lamp_e',16,-11,-.6,1,0],['duckpond',0,2,0,.8,-.05],['washline',-15,3,1.2,1,0],['washline',-17,8,1.,1,0],['sh_skiff',14,4,.8,1,0],['sh_skiff',17,7,1.2,1,0],['tk_rack',9,-5,.4,1,0],['tk_plot',-22,-5,.9,1,0],['tk_bench',-6,10,2.5,1,0],['wy_bench',6,11,-2.6,1,0],['yardlamp',-8,-6,0,1,0],['yardlamp',9,8,0,1,0],['tk_coop',-20,13,1.5,1,0],['lo_lamp_pot',4,-11,0,1,0]]),
('The Forgetting','where the river gives back its name',20,1730,32,[['sh_lighthouse_small',-8,-14,.2,1.5,0],['hs_sand_b',9,-14,-.3,1,0],['sh_sloop',-17,4,.6,1,.1],['sh_skiff',-10,9,1.1,1,0],['sh_skiff',-7,12,1.5,1,0],['tk_rack',3,-4,.1,1,0],['lo_sand_barrel',6,-5,0,1,0],['lo_sand_crate',7.6,-4,.5,1,0],['washline',16,-3,1.5,1,0],['camp',12,10,-.6,1,0],['wy_bench',-1,16,pi,1,0],['wy_sign',5,18,-.2,1,0]]),
('Last Showing','the film ended in the spring. Nobody has liked to say so',540,1110,40,[['nk_screen',0,-27,0,1,0],*[['car_%s'%'abcdefghij'[(i*3+j*5)%10],-15+6*i+(j%2)*2.4,-6+9*j,pi+.04*((i*7+j)%5-2),1,0] for j in range(4) for i in range(6) if (i*5+j*3)%7],['ck_noodle',24,2,-1.2,1,0],['ck_kiosk',25,10,-1.4,1,0],['ck_phone',23,-5,-1.,1,0],['watertower',-27,-17,.3,.8,0],['ck_sign_a',-21,27,.3,1,0],['tk_bench',21,6,1.9,1,0],*[['ck_lamp',s*21,-8+14*k,0,1.2,0] for k in range(3) for s in(-1,1)],['bin',22.5,4,0,1,0],['rm_armchair',-19,-9,pi-.4,1,0],['rm_armchair',-20.6,-8,pi-.5,1,0]]),
('The Glut','there are always too many marrows',250,1160,34,[*[['fa_cabbage' if (i+j)%2 else 'fa_pumpkin',-14+14*i,-16+6*j,0,1,0] for i in range(3) for j in range(3)],['fa_vines',-23,-10,pi/2,1,0],['fa_vines',23,-10,pi/2,1,0],['shed',-20,7,.9,1,0],['shed',20,7,-.9,1,0],['fa_scare',-7,-7,.3,1,0],['fa_scare',8,-13,-.5,1,0],['tk_awning',-6,10,pi,1,0],['tk_awning',5,11,pi-.2,1,0],['tk_cart',0,7,1.4,1,0],['tk_loaded',12,13,.6,1,0],['rm_scales',-3,11,pi,1,0],['allotment',-14,16,.3,1,0],['tk_well',0,-25,0,1,0],['tk_casks',-11,7,.3,1,0]]),
('The Long Game','it has been white’s move since before the ring came down',120,560,27,chess()),
('Low Season','the sea is in. The owners are not',1620,-400,30,[['rm_bar',0,-10,0,1.2,0],['tk_awning',0,-11,0,1.35,0],['rm_barrels',4,-11,0,1,0],*[['tk_awning',-15+10*k,3+(k%2)*2,pi,1,0] for k in range(4)],*[['rm_armchair',-15+10*k,4+(k%2)*2,0,1,0] for k in range(4)],['washline',-16,-8,.3,1,0],['washline',-20,-5,.5,1,0],['sh_skiff',16,-8,.9,1,0],['palm_a',-9,-13,0,1,0],['palm_b',10,-14,1,1,0],['palm_a',20,2,2,.9,0],['palm_b',-22,6,2,.9,0],*ring('yardlamp',4,12,.78),['lo_sand_jar',2,-7,0,1,0],['hs_sand_d',17,-20,-.5,1,0]]),
('Nine Above','nine terraces up, and every one of them swears that it is the last',640,-1680,24,[['hs_sand_b',-15,-4,1.2,1,0],['hs_sand_c',-5,-15,.3,1,0],['hs_sand_d',9,-13,-.5,1,0],['hs_sand_e',17,-1,-1.4,1,0],['tk_gate_sand',0,17,0,.7,0],['tk_well',0,0,0,1.1,0],*ring('tk_bench',4,5,.3),['tk_awning',-10,6,2.4,1,0],['tk_awning',10,7,-2.4,1,0],['rm_scales',-9,7,2.4,1,0],['lo_sand_crate',5,-7,.3,1,0],['lo_sand_barrel',3.6,-8,0,1,0],['lo_sand_jar',11,6,0,1,0],['lo_sand_pot',12,6.6,0,1,0],['tk_cart',-14,10,.5,1,0],['washline',-4,-9,.4,1,0],['rm_rug_long',9,3,.6,1.2,.03],['wy_lamp',-6,19,0,1,0],['wy_lamp',6,19,0,1,0]]),
('Cleared to Leave','she was given the word in the spring, and is thinking it over',650,1470,42,[['sh_skyship',0,-8,.5,1,-1.2],['sh_crane',20,-6,-1.3,1.2,0],['ck_courier',13,8,.4,1,0],['ck_courier',15,9.5,.9,1,0],['lo_lamp_crate',-13,9,.2,1,0],['lo_lamp_crate',-14.5,10,.8,1,0],['lo_lamp_barrel',-12,11,0,1,0],['tk_sacks',-9,13,.5,1,0],['rm_desk',4,20,pi,1,0],['rm_clock',7,20,pi,1,0],['tk_bench',-3,22,pi,1,0],['tk_bench',-7,22,pi,1,0],['ck_lamp',10,18,0,1.2,0],['ck_lamp',-12,18,0,1.2,0],['ck_sign_c',13,23,-.4,1,0],['car_e',24,13,.9,1,0]]),
]
B=[
('The Ordinary Garden','nothing here has been touched. Nobody will say why',1100,720,25,[['hs_down_e',0,-10,0,1,0],['tk_plot',-10,-2,0,1,0],['tk_plot',-10,4,0,1,0],['fa_lavender',11,0,pi/2,.8,0],['washline',8,-7,.3,1,0],['fa_orchard',-13,-11,0,1,0],['wy_bench',4,-3.6,0,1,0],['lo_ruin_pot',-3,-4,0,1,0],['rm_postbox',4,15,0,.9,0],['fa_pumpkin',4,7,0,.7,0],*line(FE,3,-16,15,-5,15,0.),*line(FE,3,6,15,17,15,0.),['fa_gate',1,15,.7,1,0],*line(FE,4,-18,-6,-18,12,pi/2),*line(FE,4,18,-6,18,12,pi/2),['yardlamp',3,1,0,1,0]]),
('The Museum of Us','a careful collection, with every label wrong',740,140,29,[*[[m,15*math.sin(a),15*math.cos(a),a+pi,s,l] for a,m,s,l in((.8,'rm_bath',1.3,.0),(1.35,'ck_phone',1.3,0),(1.9,'rm_harp',1.6,0),(2.45,'car_c',1,0),(3.14,'rm_wardrobe',1.5,0),(3.8,'mailbox',1.6,0),(4.35,'swing',1.1,0),(4.9,'rm_loom',1.3,0),(5.5,'fa_scare',1.,0))],*[['vl_stele',11.2*math.sin(a+.16),11.2*math.cos(a+.16),a+pi,.55,0] for a in(.8,1.35,1.9,2.45,3.14,3.8,4.35,4.9,5.5)],*ring('rm_armchair',5,3.4,.2,0.,1.1),['rm_rug_round',0,0,0,2.6,.03],['rm_table_round',0,0,0,1,1.],['vl_brazier',-7,20,0,.9,0],['vl_brazier',7,20,0,.9,0],['vl_banner',-12,22,0,.8,0],['vl_banner',12,22,0,.8,0]]),
('The Furthest Camp','they got this far, and pitched every tent facing home',0,-1530,32,[*[['camp',18*math.sin(a),18*math.cos(a),a+pi,1,0] for a in(1.3,2.1,2.9,3.7,4.5)],['sc_laststand',0,12,0,1,0],['sc_ram',-14,14,.9,1,0],['tk_rack',7,3,-.5,1,0],['tk_rack',-7,2,.5,1,0],['lo_lamp_crate',4,-6,.3,1,0],['lo_lamp_barrel',2.6,-7,0,1,0],['tk_sacks',-4,-6,.5,1,0],['sc_graves',15,8,-.9,1,0],['rm_banner',0,-3,0,2.2,0],['tk_cart',-9,-4,.4,1,0]]),
('The Tooth Market','bring something that you will not miss',430,1620,34,[*[['tk_awning',sx*8,-16+9*k,-sx*pi/2,1.25,0] for k in range(4) for sx in(-1,1)],*[[['rm_scales','rm_shelf_jars','rm_chest_open','rm_shelf_goods'][(k+(sx>0))%4],sx*6.6,-16+9*k,-sx*pi/2,1.,0] for k in range(4) for sx in(-1,1)],*[['vl_banner',sx*13,-20+13*k,0,.75,0] for k in range(3) for sx in(-1,1)],['sc_throne',0,-24,0,1,0],['vl_brazier',-4,-20,0,.8,0],['vl_brazier',4,-20,0,.8,0],['vl_bones_3',18,12,.6,.7,0],['tk_casks',-10,15,.4,1,0],['sc_cart',13,17,.8,1,0]]),
('Choir Practice','every hour, on the hour. There is no performance',1270,1230,38,[*[['vl_stele',(9+5*r)*math.sin(a),-8+(9+5*r)*math.cos(a),a+pi,1.+.25*r,0] for r in range(3) for a in np.linspace(-1.1,1.1,5+2*r)],['vl_portal_0',0,-18,0,.9,0],['rm_desk',0,-6,0,1.2,0],['vl_brazier',-5,-9,0,.8,0],['vl_brazier',5,-9,0,.8,0],['vl_spikes_0',-22,-12,.5,1,0],['vl_spikes_0',22,-12,1.5,1,0]]),
('She Came Down Singing','the crew walked away. One of them is walking still',650,1420,46,[['sh_skyship',0,-10,.8,1.1,-3.4],['sh_skyship_prop',19,8,.4,1,.2],['lo_north_crate',-9,11,.3,1,0],['lo_north_crate',-4,15,1.3,1,0],['lo_north_barrel',3,13,0,1,0],['tk_sacks',9,14,.5,1,0],['camp',-15,20,.7,1,0],['rm_chest_open',5,18,2.9,1,0],['vl_thorn_0',-24,-16,0,1,0],['vl_thorn_2',23,-18,1,1.2,0],['vl_spikes_3',-22,4,0,1,0],['rm_bed',-10,22,.9,1,0],['wy_cairn',18,22,0,1.2,0]]),
('Above the Plan','from here it looks as though somebody meant it',1000,0,22,[['sc_throne',0,-5,pi,1,0],['vl_brazier',-6,-5,0,.9,0],['vl_brazier',6,-5,0,.9,0],['rm_table_round',3,-9,0,1.1,0],['rm_globe',-3.4,-9,0,1.3,0],['vl_banner',-9,-3,pi,.8,0],['vl_banner',9,-3,pi,.8,0],['tk_bench',0,6,pi,1,0]]),
('The Patient Boats','built for leaving, and never once pushed out',1900,150,30,[['sh_sloop',-12,-6,.4,1,.1],['sh_sloop',2,-10,.1,1,.1],['sh_sloop',14,-4,-.4,1,.1],['sh_skiff',-6,6,.8,1,0],['sh_skiff',6,6,-.5,1,0],['sh_crane',20,-12,-.6,1,0],['tk_logs',-18,6,1.,1.2,0],['rm_workbench',-1,1,.2,1.2,0],['vl_brazier',-9,13,0,.8,0],['vl_brazier',9,13,0,.8,0],['tk_rack',12,8,-.9,1,0]]),
('Cinderwick','they bank the fires at night, and are surprised every morning',-1570,690,46,[['tk_forge',0,0,0,1.3,0],*[[f'hs_kiln_{"abcde"[k%5]}',26*math.sin(a),26*math.cos(a),a+pi,1,0] for k,a in enumerate((.9,1.75,2.6,3.5,4.4,5.3))],['tk_gate_kiln',0,33,0,1,0],['rm_anvil',5,4,.5,1.3,0],['rm_anvil',-5,4,-.5,1.3,0],['tk_rack',10,-2,-1.2,1,0],['tk_rack',-10,-2,1.2,1,0],['tk_loaded',9,9,.6,1,0],['tk_sacks',-9,9,.5,1,0],*ring('kn_bowl',4,15,.5,0.,.4),['washline',17,18,.8,1,0],['tk_casks',-16,13,.4,1,0],['rm_banner',-7,30,0,2,0],['rm_banner',7,30,0,2,0]]),
('The Warm Spring Baths','heated from underneath, by somebody who has not sent a bill',-1380,470,26,[*[['rm_bath',9*math.sin(a),9*math.cos(a),a,1.3,0] for a in(.9,1.7,2.5,3.3,4.1,4.9)],*[['rm_screen',11.6*math.sin(a),11.6*math.cos(a),a+pi,1.3,0] for a in(1.3,2.1,2.9,3.7,4.5)],['kn_vent',0,0,0,.45,0],['washline',-9,13,.3,1,0],['rm_lantern_floor',-4,8,0,1,0],['rm_lantern_floor',4,8,0,1,0],['kn_column_0',-18,-9,0,.7,0],['kn_column_2',17,-10,1,.7,0],['rm_wardrobe',13,8,-1.6,1,0]]),
('Best in Show','it was the only one that stayed in the tent',-20,1100,28,[['vl_crystal_1',0,-9,0,.9,0],*ring(FE,10,9.6,.314,pi,1.,0.,(0,)),['tk_awning',-13,6,2.4,1.2,0],['tk_awning',13,6,-2.4,1.2,0],['fa_hay',-11,-4,.3,1,0],['fa_hay',12,-5,1.3,1,0],['rm_trophy',-3,4,.3,1.5,0],['rm_desk',3,4.5,-.2,1,0],['rm_banner',-6,8,0,1.9,0],['rm_banner',6,8,0,1.9,0],['tk_bench',-5,13,pi,1,0],['tk_bench',5,13,pi,1,0],['vl_crystal_2',-16,-1,.5,1,0],['vl_crystal_2',17,0,2.,1,0]]),
('Two Chairs','one for each side. The tea is still hot',-140,1640,22,[['rm_armchair',-1.9,0,pi/2,1.1,0],['rm_armchair',1.9,0,-pi/2,1.1,0],['rm_table_round',0,0,0,.8,0],['rm_rug_round',0,0,0,1.8,.03],['rm_banner',-8,-3,.4,2.4,0],['vl_banner',8,-3,-.4,.75,0],['tk_rack',-9,3,1.3,1,0],['vl_spikes_3',10,3,0,.6,0],['rm_lantern_floor',0,-3,0,1.1,0],['wy_sign',3,12,0,1,0]]),
('Put Down Here','by everyone who thought better of it, and went home',1560,-460,24,[*ring('tk_rack',7,10,.45),*ring(['lo_lamp_barrel','lo_lamp_crate'],6,6.4,.2),['mourner_d',0,0,0,1.3,0],['sc_ram',-14,-9,.8,1,0],['rm_banner',-5,12,0,1.9,0],['rm_banner',5,12,0,1.9,0],['battlefield',14,-6,.4,1,0],['kn_bowl',0,-13,0,.4,0]]),
('The Raked Garden','the heat does the raking. It is never satisfied',-720,880,30,[['kn_column_0',-8,-7,0,.8,0],['kn_column_2',8,-10,1,.6,0],['kn_shard_0',-2,2,0,.8,0],['kn_shard_2',9,3,0,1,0],['kn_shard_2',-11,6,2,1.1,0],['kn_tree_2',13,-3,0,1.1,0],['kn_tree_0',-16,-9,0,.9,0],['kn_bowl',0,-16,0,.45,0],['wy_bench',-3,13,pi,1,0],['rm_lantern_floor',-5.5,13,0,1,0],['kn_stele',6,13,0,1.1,0]]),
]
CELL8=8.;G8=int(SIZE/CELL8)
def smp(a,x,z):
    u=np.clip((np.asarray(x,float)+SIZE/2)/CELL-.5,0,N-1.001);v=np.clip((np.asarray(z,float)+SIZE/2)/CELL-.5,0,N-1.001);i=u.astype(int);j=v.astype(int);fx=u-i;fz=v-j;return (a[j,i]*(1-fx)+a[j,i+1]*fx)*(1-fz)+(a[j+1,i]*(1-fx)+a[j+1,i+1]*fx)*fz
GROWN=('oak','maple','birch','blossom','pine','palm','kapok','fern','flowers','bigleaf','sage','heliconia','bush','banana','fig','orchids','mushrooms','berry','yucca','prickly','giantroot','ocotillo','log','stump','cactus','reeds','deadtree','gnarltree','rock_','vl_thorn','vl_spikes','vl_tree','vl_crystal','kn_tree','kn_shard','kn_vent','kn_column','ore_','hoodoo','ice_a','ice_b','lily','bones')
EDGE=('crag','bluff')
def grown(n): return n.startswith(GROWN) and n not in('ore_heart',)
def reach_(n): # how far a model goes from its own middle, along the ground
    import struct
    with open(f'{GAME}/models/{n}.glb','rb') as f: h=f.read(20);J=json.loads(f.read(struct.unpack('<I',h[12:16])[0]))
    q=[J['accessors'][p['attributes']['POSITION']] for x in J['nodes'] if 'mesh' in x and x['name'].split('.')[0]=='mesh' for p in J['meshes'][x['mesh']]['primitives']]
    return max([max(abs(v) for v in(a['min'][0],a['max'][0],a['min'][2],a['max'][2])) for a in q]+[.5])
def walk(src,cost,hh,stop): # the easiest way on foot from any of src (cells) to stop
    D=np.full(hh.shape,1e18);P=np.full(hh.shape,-1,int);Q=[]
    for c in src: D[c]=0;Q.append((0.,c))
    heapq.heapify(Q);n=hh.shape[0];got=None
    while Q:
        d,c=heapq.heappop(Q)
        if d>D[c]: continue
        if c in stop: got=c;break
        j,i=c;h0=hh[c]
        for dj,di in((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1),(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)):
            a,b=j+dj,i+di
            if not(0<=a<n and 0<=b<n) or cost[a,b]>50: continue
            L=math.hypot(dj,di)*CELL8;s=abs(hh[a,b]-h0)/L
            if s>.52: continue
            e=d+L*(1+(s/.21)**2)*(cost[a,b]+cost[c])*.5
            if e<D[a,b]: D[a,b]=e;P[a,b]=j*n+i;heapq.heappush(Q,(e,(a,b)))
    if got is None: return None
    w=[got]
    while P[w[-1]]>=0: k=int(P[w[-1]]);w.append((k//n,k%n))
    return w[::-1],D[got]
# what is drawn in close behind a yard: (tall, low), by the kind of country it lies in
ROUND=dict(meadow=(['oak_a','oak_c','oak_d','birch','birch_b','maple','maple_b','oak_e'],['bush','bush_b','bush_c','flowers_a','flowers_b','flowers_c','flowers_a','sage','rock_b','rock_f']),
 jungle=(['kapok_b','palm_a','palm_b','kapok_c','fig_a','fig_b'],['bigleaf','heliconia','fern','fern','banana','orchids','bigleaf']),
 snow=(['pine_a','pine_b','pine_d','pine_e','pine_g'],['rock_b','rock_f','pine_c','bush_c','rock_g']),
 mesa=(['yucca','cactus','ocotillo'],['prickly','sage','rock_red','rock_red_b']),
 march=(['vl_thorn_0','vl_tree_0','vl_tree_1','vl_spikes_0','vl_thorn_2'],['vl_spikes_3','vl_thorn_2','vl_spikes_3','vl_crystal_2']),
 kiln=(['kn_tree_1','kn_tree_0','kn_column_0','kn_tree_2','kn_column_2'],['kn_shard_0','kn_shard_2','kn_tree_2','kn_shard_2']))
def bake():
    b0=CACHE+'/nooks_base.npz'
    if not os.path.exists(b0):
        t=np.load(CACHE+'/terrain.npz');v=np.load(CACHE+'/vile.npz');np.savez(b0,h1=np.frombuffer(zr('height'),'<f4').reshape(N,N),h2=np.frombuffer(zr('height2'),'<f4').reshape(N,N),a1=np.frombuffer(zr('cover_a'),'u1').reshape(N,N,4),b1=np.frombuffer(zr('cover_b'),'u1').reshape(N,N,4),a2=np.frombuffer(zr('cover2_a'),'u1').reshape(N,N,4),b2=np.frombuffer(zr('cover2_b'),'u1').reshape(N,N,4))
    K=dict(np.load(b0));W=json.load(open(GAME+'/world/world.json'));I=np.frombuffer(zr('instances'),'<f4').reshape(-1,8).copy();nm=np.empty(len(I),object)
    for a,o,n in W['groups']: nm[o:o+n]=W['assets'][a]['name']
    un=sorted(set(nm));gr=np.isin(nm,[n for n in un if grown(n)]);ed=np.isin(nm,[n for n in un if n.startswith(EDGE)])
    new={};later=[];out=[];drop=np.zeros(len(I),bool);g=np.arange(N)*CELL-SIZE/2+CELL/2;report=[]
    for isle,(cx,L,RD,keep) in enumerate(((0.,A,ROADS,[CITY[:2]+(CITY_R+40,),SUBURB[:2]+(300.,),CASTLE[:2]+(215.,)]),(X2,B,ROADS2,[THRONE[:2]+(330.,)]))):
        h=K['h%d'%(isle+1)].astype(float);old=np.frombuffer(zr('height' if not isle else 'height2'),'<f4').reshape(N,N).astype(float);r=np.random.default_rng(77+isle)
        mine=np.abs(I[:,0]-cx)<2100;big=np.array([reach_(n) for n in un])[np.searchsorted(un,nm)]*I[:,7];Mr=big[mine&~gr&~ed];M=I[mine&~gr&~ed][:,[0,2]]-[cx,0];Ed=I[mine&ed];Ed=np.c_[Ed[:,0]-cx,Ed[:,2],big[mine&ed]*.92];Ed=Ed[Ed[:,2]>12]
        road=np.vstack([catmull(q,4.) for q in RD.values()]);bad=np.zeros((N,N),bool)
        if isle: gl=np.frombuffer(zr('glow2'),'u1').reshape(N//2,N//2,4);bad=np.repeat(np.repeat(gl[...,:3].max(-1)>130,2,0),2,1) # fel and lava
        wet=h<1.3
        # the yards
        S=[]
        import zlib as Z_
        for name,sub,x0,z0,rad,put in L:
          r=np.random.default_rng(Z_.crc32(DICE.get(name,name).encode()))
          for reach in(300,560,900,1300):
            X=np.stack([x0+(r.random(4000)-.5)*reach,z0+(r.random(4000)-.5)*reach],1);X[0]=(x0,z0);X=np.clip(X,-1950,1950);d=np.array([(np.hypot(M[:,0]-a,M[:,1]-b)-Mr).min() for a,b in X])
            de=(np.hypot(X[:,None,0]-Ed[None,:,0],X[:,None,1]-Ed[None,:,1])-Ed[None,:,2]).min(1) if len(Ed) else d;dr=np.array([np.hypot(road[:,0]-a,road[:,1]-b).min() for a,b in X]);an=np.arange(16)*pi/8;rr=np.array([.35,.7,1.,1.3])*rad
            ox=np.concatenate([[0],(np.cos(an)[:,None]*rr).ravel()]);oz=np.concatenate([[0],(np.sin(an)[:,None]*rr).ravel()]);H=smp(h,X[:,:1]+ox,X[:,1:]+oz);Bd=smp(bad.astype(float),X[:,:1]+ox,X[:,1:]+oz).max(1)
            s=(H.max(1)-H.min(1))/rad+np.abs(H-np.median(H,1,keepdims=True)).mean(1)/rad*2+np.where(H.min(1)<1.7,9,0)+np.where(Bd>0,9,0)+np.where(d<rad+5,9,0)+np.where(de<rad+3,9,0)+np.where(dr<rad+8,9,0)+np.hypot(X[:,0]-x0,X[:,1]-z0)/3000
            for q in S: s+=np.where(np.hypot(X[:,0]-q['x'],X[:,1]-q['z'])<rad+q['r']+60,9,0)
            k=int(s.argmin())
            if s[k]<(.34 if reach<560 else .6): break
          x,z=X[k];assert s[k]<9,(name,'no ground',d[k],de[k],dr[k],H[k].min(),Bd[k]);S.append(dict(name=name,sub=sub,x=float(x),z=float(z),r=rad,put=put,y=float(np.median(H[k][:33])),relief=float(H[k].max()-H[k].min())))
        for q in S: # level, and ease back into the land round it
            X=g-q['x'];Z=g-q['z'];i=np.flatnonzero(abs(X)<q['r']*2.6);j=np.flatnonzero(abs(Z)<q['r']*2.6);d=np.hypot(X[i][None,:],Z[j][:,None]);w=1-np.clip((d-q['r']*.9)/(q['r']*1.3),0,1);w=w*w*(3-2*w);sub=h[np.ix_(j,i)];h[np.ix_(j,i)]=np.where(sub>.5,sub*(1-w)+q['y']*w,sub)
        # the trails
        hh=h[2::4,2::4];J,Ii=np.mgrid[0:G8,0:G8];cost=np.ones((G8,G8));cost[(hh<1.6)|bad.reshape(G8,4,G8,4).any((1,3))]=99
        cell=lambda x,z:(int(np.clip((z+SIZE/2)/CELL8,0,G8-1)),int(np.clip((x+SIZE/2)/CELL8,0,G8-1)))
        gx=(Ii+.5)*CELL8-SIZE/2;gz=(J+.5)*CELL8-SIZE/2
        for a,b,q in zip(M[:,0],M[:,1],Mr):
            if q>9: cost[np.hypot(gx-a,gz-b)<q+3]=99;continue
            c=cell(a,b);cost[max(0,c[0]-1):c[0]+2,max(0,c[1]-1):c[1]+2]=np.maximum(cost[max(0,c[0]-1):c[0]+2,max(0,c[1]-1):c[1]+2],6.)
        for a,b,q in Ed: d=np.hypot(gx-a,gz-b);cost[d<q+2.5]*=7;cost[d<q*.88]=99
        gy_,gx_=np.gradient(h,CELL);loc=np.hypot(gy_,gx_).reshape(G8,4,G8,4);cost*=1+(loc.mean((1,3))/.3)**2+(loc.max((1,3))/.9)**2 # ledges that the coarse grid steps over
        for a,b,q in keep: cost[np.hypot(gx-a,gz-b)<q]=99
        no=cost>=99;r=np.random.default_rng(5+isle)
        cost*=1+.5*r.random(cost.shape) # so that no trail runs straight for the sake of it
        rc={cell(a,b) for a,b in road if not any(math.hypot(a-k[0],b-k[1])<k[2] for k in keep)}
        rc={c for c in rc if not no[c]} # not from inside a building the road runs up to
        for c in rc: cost[c]=1.
        cost=np.where(no,99,np.minimum(cost,45.))
        net=set(rc);todo=list(range(len(S)));tracks=[]
        for q in S: c=(np.hypot(gx-q['x'],gz-q['z'])<q['r']*.8);cost[c]=9.
        while todo:
            goal={cell(S[k]['x'],S[k]['z']):k for k in todo};a=walk(net,cost,hh,goal)
            if a is None: print('NO WAY TO',[S[k]['name'] for k in todo]);break
            w,d=a;k=goal[w[-1]];todo.remove(k);q=S[k];p=np.array([[(i+.5)*CELL8-SIZE/2,(j+.5)*CELL8-SIZE/2] for j,i in w]);net.update(c for c in w if math.hypot(gx[c]-q['x'],gz[c]-q['z'])>q['r']*.86)
            o=[t for t in S if t is not q and math.hypot(p[0,0]-t['x'],p[0,1]-t['z'])<t['r']];
            for _ in range(9): p[1:-1]=p[1:-1]*.5+(p[:-2]+p[2:])*.25
            p=catmull(p[::2] if len(p)>6 and len(p)%2 else np.vstack([p[:-1:2],p[-1]]) if len(p)>6 else p,2.);dd=np.hypot(p[:,0]-q['x'],p[:,1]-q['z']);e=np.flatnonzero(dd<q['r']*.8);e=int(e[0]) if len(e) else len(p)-1;q['yaw']=math.atan2(p[e,0]-q['x'],p[e,1]-q['z']);tracks.append((q,p,bool(o)));q['track']=p[:e+1]
        # a bed for each, cut and filled, never steeper than one can walk
        done=np.full((N,N),99.,'f4') # how near the nearest bed already cut is: a later one starts at its level, and leaves it alone
        for q,p,_ in tracks:
            y=smp(h,p[:,0],p[:,1]);L=np.maximum(np.hypot(*np.diff(p,axis=0).T),.2)
            for _ in range(6): y[1:-1]=y[1:-1]*.5+(y[:-2]+y[2:])*.25
            for _ in range(1500):
                s=np.diff(y);over=np.sign(s)*np.clip(abs(s)-.38*L,0,None)*.5
                if abs(over).max()<.01: break
                d_=np.zeros(len(y));d_[:-1]+=over;d_[1:]-=over;d_[0]=d_[-1]=0;y+=d_
            wid=np.full((N,N),99.,'f4');bed=np.zeros((N,N))
            for a,b,c in zip(p[:,0],p[:,1],y):
                i=int((a+SIZE/2)/CELL);j=int((b+SIZE/2)/CELL);sl=np.s_[max(0,j-4):j+5,max(0,i-4):i+5];gg=np.hypot(g[sl[1]][None,:]-a,g[sl[0]][:,None]-b);m=gg<wid[sl];wid[sl]=np.where(m,gg,wid[sl]);bed[sl]=np.where(m,c,bed[sl])
            w=1-np.clip((wid-2.4)/5.,0,1);w=w*w*(3-2*w)*np.clip((done-1.5)/4,0,1);h=np.where(h>.5,h*(1-w)+bed*w,h);done=np.minimum(done,wid)
            y=smp(h,p[:,0],p[:,1]);s=np.abs(y[2:]-y[:-2])/(L[1:]+L[:-1]);q['steep']=float(s.max());k=int(s.argmax())
            if s.max()>.62: print('   steep:',q['name'],'%.2f at %.0f, %.0f'%(s.max(),p[k,0],p[k,1]))
        # into the ground cover
        ca=K['a%d'%(isle+1)].astype(float);cb=K['b%d'%(isle+1)].astype(float);best=np.full((N,N),9.,'f4')
        for q,p,o in tracks:
            for a,b in p:
                i=int((a+SIZE/2)/CELL);j=int((b+SIZE/2)/CELL);sl=np.s_[max(0,j-4):j+5,max(0,i-4):i+5];gg=np.hypot(g[sl[1]][None,:]-a,g[sl[0]][:,None]-b);best[sl]=np.minimum(best[sl],gg)
        from ground import fbm
        ny=fbm(26,3,611+isle);nz=(ny-ny.min())/(ny.max()-ny.min());path=np.clip(1-(best-.7-nz*.9)/1.7,0,1)*.92;yard=np.zeros((N,N))
        for q in S:
            X=g-q['x'];Z=g-q['z'];i=np.flatnonzero(abs(X)<q['r']*1.3);j=np.flatnonzero(abs(Z)<q['r']*1.3);d=np.hypot(X[i][None,:],Z[j][:,None]);n_=nz[np.ix_(j,i)];yard[np.ix_(j,i)]=np.maximum(yard[np.ix_(j,i)],np.clip((q['r']*(.62+.55*n_)-d)/5,0,1)*(.45+.42*n_))
        land=h>1.;cb[...,1]=np.maximum(cb[...,1],np.maximum(path,yard)*255*land);hb='height' if not isle else 'height2';cn='cover' if not isle else 'cover2';later.append((zw,hb,h.astype('<f4')));later.append((zw,cn+'_b',np.clip(cb+.5,0,255).astype('u1')))
        f=CACHE+('/terrain.npz' if not isle else '/vile.npz');T=dict(np.load(f));T['h']=h.astype(T['h'].dtype);T['B'][...,1]=cb[...,1]/255;gy,gxx=np.gradient(h,CELL);T['slope']=np.where(np.abs(h-old)>.02,np.hypot(gy,gxx),T['slope']).astype(T['slope'].dtype);later.append((lambda a,b:np.savez(a,**b),f,T))
        # what stands on moved ground moves with it, and what grew in the way goes
        k=np.flatnonzero(mine);P=I[k][:,[0,2]].astype(float)-[cx,0];dy=smp(h,P[:,0],P[:,1])-smp(old,P[:,0],P[:,1]);I[k,1]+=dy
        allp=np.vstack([p for _,p,_ in tracks]);k=np.flatnonzero(mine&gr);P=I[k][:,[0,2]].astype(float)-[cx,0];near=np.full(len(k),1e9)
        for c in range(0,len(allp),500): near=np.minimum(near,np.hypot(P[:,None,0]-allp[None,c:c+500,0],P[:,None,1]-allp[None,c:c+500,1]).min(1))
        big2=np.array([1.3 if n.startswith(('fern','flowers','sage','orchids','mushrooms','berry','lily','bush','bigleaf','heliconia')) else 3.6 if n.startswith(('vl_thorn','vl_spikes','vl_tree','kn_','kapok','giantroot','hoodoo')) else 2.3 for n in nm[k]]);m=near<np.where([n.startswith(('rock_','log','giantroot','ore_','ice_','hoodoo')) for n in nm[k]],np.minimum(big[k],9)+1.,big2)
        for q in S: m|=np.hypot(P[:,0]-q['x'],P[:,1]-q['z'])<q['r']*np.where(big2<1.5,.74,1.)+np.where(big2>3,6,np.where(big2>1.5,3.5,0))
        drop[k[m]]=True
        for c in np.flatnonzero(mine&ed): # a crag small enough to walk round is small enough to take away
            if np.hypot(allp[:,0]-(I[c,0]-cx),allp[:,1]-I[c,2]).min()<(big[c]*.9+1. if big[c]<13 else big[c]*.6): drop[c]=True
        # and something to stand against
        for q,p,_ in tracks:
            c=(int((q['z']+SIZE/2)/CELL),int((q['x']+SIZE/2)/CELL));a_=ca[c]/255;k=('kiln' if q['x']<-380 else 'march') if isle else 'snow' if cb[c][3]>70 or q['z']<-1500 else 'jungle' if a_[2]>.35 else 'mesa' if a_[3]>.4 else 'meadow'
            r=np.random.default_rng(Z_.crc32(DICE.get(q['name'],q['name']).encode())+1);T_,L_=ROUND[k];own=np.array([[q['x']+a*math.cos(q['yaw'])+b*math.sin(q['yaw']),q['z']-a*math.sin(q['yaw'])+b*math.cos(q['yaw'])] for _,a,b,*_r in q['put']]);got=[]
            def put(n,x,z,s,room,path):
                if np.hypot(allp[:,0]-x,allp[:,1]-z).min()<path or np.hypot(own[:,0]-x,own[:,1]-z).min()<room*1.5+1.5 or any(math.hypot(x-e[0],z-e[1])<(room+e[2])*.62 for e in got) or any(math.hypot(x-o['x'],z-o['z'])<o['r']*.9 for o in S if o is not q): return
                y=float(smp(h,x,z));e=2.;g_=math.hypot(float(smp(h,x+e,z)-smp(h,x-e,z)),float(smp(h,x,z+e)-smp(h,x,z-e)))/(2*e)
                if g_>.5 or y<1.5: return
                w=r.random()*2*pi;got.append((x,z,room));new.setdefault(n,[]).append([x+cx,y-.12*s-g_*.5,z,0,math.sin(w/2),0,math.cos(w/2),s])
            for i in range(70): # tall things: thick behind, thin at the sides, none across the way in
                a=q['yaw']+pi+(r.random()*2-1)**3*2.5+(r.random()-.5)*.5;d=q['r']*(1.03+.42*r.random()**1.5)+2.5;put(T_[int(r.integers(len(T_)))],q['x']+d*math.sin(a),q['z']+d*math.cos(a),.8+.45*r.random(),4.6,5.5)
            for i in range(60): # low things: in drifts, round the edge, and off the way in
                a=q['yaw']+(.55 if not isle else .8)+r.random()*(2*pi-(1.1 if not isle else 1.6));d=q['r']*(.86+.34*r.random());n=L_[int(r.integers(len(L_)))]
                for _ in range(1 if n.startswith(('rock','vl','kn')) else 3): put(n,q['x']+d*math.sin(a)+r.normal()*1.3,q['z']+d*math.cos(a)+r.normal()*1.3,(.4 if n.startswith('rock') else .8)+.35*r.random(),1.1,2.1)
        for q,p,o in tracks:
            print('%-26s %6.0f %6.0f  %4.0f m up, %4.1f m of relief taken out, trail %5.0f m%s'%(q['name'],q['x'],q['z'],q['y'],q['relief'],2*len(p),', from another' if o else ''))
            t=q['track'];out.append(dict(name=q['name'],sub=q['sub'],x=round(q['x']+cx,1),z=round(q['z'],1),yaw=round(q['yaw'],3),r=q['r'],track=[[round(float(a)+cx,1),round(float(b),1)] for a,b in t[::4]]+[[round(float(t[-1][0])+cx,1),round(float(t[-1][1]),1)]],put=[[m_,round(float(a),2),round(float(b),2),round(float(c),3),.62 if s_=='sq' else round(float(s_),3),round(float(l),2)] for m_,a,b,c,s_,l in q['put']]))
            # waymarks: a post where it leaves, a cairn or a lamp now and then
            marks=[[('wy_sign' if not isle else 'vl_stele'),8,2.6,1.]]+[[(('wy_cairn','yardlamp','wy_cairn','wy_bench') if not isle else ('wy_cairn','wy_lamp','lo_lamp_crate','wy_cairn'))[(n_//70)%4],n_,(1 if (n_//70)%2 else -1)*2.7,1.] for n_ in range(70,len(t)-25,70)]
            for m_,n_,off,s_ in marks:
                if n_+1>=len(t): continue
                v=t[n_+1]-t[n_-1];v=v/(np.hypot(*v)+1e-9);a,b=t[n_]+np.array([-v[1],v[0]])*off;out.append(dict(name='',sub='',x=round(float(a)+cx,1),z=round(float(b),1),yaw=round(math.atan2(-(a-t[n_][0]),-(b-t[n_][1])),3),r=2,track=[],put=[[m_,0,0,0,s_,0]]))
        report.append((isle,S,tracks,h))
    for q in {p[0] for o in out for p in o['put']}: assert os.path.exists(f'{GAME}/models/{q}.glb'),'no model '+q
    # instances, with the gaps closed
    groups=[];rows=[];st=0;names=[a['name'] for a in W['assets']];assert not set(new)-set(names),set(new)-set(names)
    todo=[]
    for a,o,n in W['groups']:
        if names[a] not in new: todo.append((a,I[o:o+n][~drop[o:o+n]]))
    for n,v in new.items(): # cut into cells again, as west.write does
        k=names.index(n);a=np.vstack([I[nm==n][~drop[nm==n]],np.array(v,'<f4')]);cs=W['assets'][k]['cell'];ix=(np.floor(a[:,0]/cs)*4096+np.floor(a[:,2]/cs)).astype(int);o=np.argsort(ix,kind='stable');a=a[o];ix=ix[o];b_=np.flatnonzero(np.r_[True,np.diff(ix)!=0,True]);todo+=[(k,a[s:e]) for s,e in zip(b_[:-1],b_[1:])]
    for a,q in sorted(todo,key=lambda q:q[0]):
        if len(q): groups.append([a,st,len(q)]);rows.append(q);st+=len(q)
    for f,a,b in later: f(a,b)
    W['groups']=groups;W['count']=st;zw('instances',np.vstack(rows).astype('<f4'));json.dump(W,open(GAME+'/world/world.json','w'));json.dump(out,open(GAME+'/world/nooks.json','w',encoding='utf8'),separators=(',',':'),ensure_ascii=False)
    print(sum(bool(o['name']) for o in out),'places,',sum(not o['name'] for o in out),'waymarks, %.1f km of trail,'%(sum(2*len(p) for _,_,t,_ in report for _,p,_ in t)/1000),int(drop.sum()),'growing things cleared,',sum(map(len,new.values())),'planted')
    if '--draw' in sys.argv:
        from PIL import Image,ImageDraw
        im=Image.new('RGB',(2048,1024))
        for isle,S,tr,h in report:
            s=np.clip(.55+.35*(np.roll(h,2,0)-np.roll(h,-2,0))/8,0,1)*255;s=np.where(h>1,s,20).astype('u1');b=Image.fromarray(s).resize((1024,1024)).convert('RGB');d=ImageDraw.Draw(b);X=lambda p:[((a+2048)/4,(c+2048)/4) for a,c in p]
            for q in (ROADS,ROADS2)[isle].values(): d.line(X(catmull(q,8.)),fill=(250,220,120),width=3)
            for q,p,_ in tr: d.line(X(p),fill=(255,110,60),width=2);(x,y),=X([(q['x'],q['z'])]);R=q['r']/4;d.ellipse([x-R,y-R,x+R,y+R],outline=(90,230,255),width=2);d.text((x+R,y),q['name'],fill=(255,255,255))
            im.paste(b,(1024-1024*isle,0))
        im.save(ROOT+'/../results/nooks.jpg')
if __name__=='__main__': bake()
