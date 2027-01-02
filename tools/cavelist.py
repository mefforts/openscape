"""Which caves there are. Metres in the true world. A way is a run of [x, floor, z, half width, height]; a room is x, floor, z, half sizes, height, how much its floor climbs to the walls;
a mouth is x, floor, z, which way one goes in (degrees, 0 = towards +z), half width, height, size of the heap of rock; a shaft is x, z, half width, from, to, how much wider below."""
import math
from common import np,X2
from caves import ss,vn
V=X2 # the second island's own x + V
def ice(s,P,N,day): return ss(-1120.,-1215.,P[:,2]+6*vn(P[:,0]*.08,P[:,1]*.08,P[:,2]*.08))
def hot(s,P,N,day): return ss(3.2,.2,P[:,1]-s.core(P[:,0],P[:,1],P[:,2])[1])*ss(.55,.1,vn(P[:,0]*.05,1.,P[:,2]*.05)*.5+.5)
def green(s,P,N,day): return ss(.15,.6,day)*ss(-.1,.5,N[:,1])
ALL={
 # from the green side of the mountains to the lake behind them, by way of the water in the middle
 'way':dict(name='The Way Under',sub='they say the stars went in one winter to get warm',isle=0,rough=1.,blocky=.62,strata=.55,beds=.40,terrace=1.1,dusk=12.,glow=ice,
  ways=[[[-86,82,-826,6.,10.],[-84,82.5,-852,3.6,6.2],[-74,84,-884,3.2,6.6],[-46,85,-914,4.4,9.],[-22,80,-940,3.0,6.0],[2,74,-962,3.4,8.],[18,73,-980,5.0,12.],[40,69,-996,5.5,14.],[58,62.,-1014,6.,14.]],
        [[108,61.6,-1058,5.,14.],[122,62.8,-1062,6.,14.],[131,66.5,-1080,6.,13.],[134,70.5,-1104,5.,12.],[128,74,-1128,4.2,9.],[116,75,-1160,3.4,7.5],[88,78,-1186,4.4,11.],[74,82,-1220,5.5,14.],[86,86,-1254,5.0,10.]],
        [[104,86,-1316,5.,11.],[116,82,-1352,3.6,8.],[100,76,-1386,4.6,13.],[76,72,-1414,3.4,7.],[68,68,-1446,4.2,8.5],[72,64,-1474,6.,10.],[74,61,-1502,8.5,14.]],
        [[56,62,-1062,4.,10.],[38,69,-1076,3.6,9.],[6,74,-1092,2.8,6.5],[-10,82,-1070,2.8,6.],[6,90,-1046,3.0,7.],[34,95,-1030,4.0,8.]]], # up behind the falls to a place from which all of it can be seen
  rooms=[[84,61,-1036,70,58,50,10.],[92,85,-1286,30,27,30,5.]],
  pools=[[92,60.2,-1030,50,38,9.],[88,84.,-1284,11,9,2.4]],shafts=[[102,-1012,5.2,98,150,1.1]],
  mouths=[[-86,82,-826,180,6.,10.,1.45],[74,61,-1503,0,8.5,14.,1.9]],drip=dict(n=5.5,way=.8,seed=4),look=0),
 # a crack right through the red country, with the sky in it here and there
 'slot':dict(name='The Long Throat',sub='the rock remembers being water',isle=0,slot=True,swirl=.75,rough=1.,blocky=0,strata=0,dusk=26.,
  ways=[[[1079,73,-757,4.8,11.],[1094,74.4,-748,3.8,14.],[1107,75.4,-738,2.8,24.],[1120,75,-742,2.3,31.],[1134,74,-760,2.8,40.],[1152,73.5,-756,2.4,34.],[1164,72.5,-736,3.4,42.],[1180,71.5,-722,2.4,30.],[1196,70.5,-732,2.8,40.],[1212,69,-726,2.8,26.],[1228,67,-712,3.4,15.],[1246,65,-704,4.2,10.]],
        [[1134,74,-760,2.2,26.],[1132,76,-782,2.0,18.],[1146,79,-798,2.4,16.],[1164,80,-800,4.5,12.]]],
  rooms=[[1172,79.5,-802,9,8,13,1.]],shafts=[[1134,-762,1.5,96,122,.9],[1165,-737,1.8,94,122,.9],[1196,-732,1.3,92,122,.9],[1173,-803,1.2,88,175,1.4]],
  mouths=[[1092,74.3,-749.5,56,4.4,12.,1.],[1248,65,-703,-106,4.2,9.,.95]],look=1),
 # the ground fell in, a long time ago, and the forest went down after it
 'well':dict(name='The Green Well',sub='the forest fell in, and carried on',isle=0,rough=1.25,blocky=.85,strata=.42,beds=.17,terrace=1.2,dusk=20.,glow=green,
  ways=[[[-1242,3.9,852,7.,11.],[-1232,3.7,852,6.5,11.],[-1214,3.5,850,4.8,9.],[-1192,4.4,856,4.,9.],[-1170,6.5,866,6.,13.]],
        [[-1092,9,852,5.,11.],[-1068,13,846,3.6,7.],[-1046,20,856,3.2,7.],[-1026,28,866,3.6,7.],[-1004,33.2,868,4.6,7.]],
        [[-1128,10,900,4.,9.],[-1120,16,922,2.6,6.],[-1098,24,930,2.6,6.],[-1080,33,914,2.6,6.],[-1086,40,890,3.,7.],[-1098,43,880,4.,7.]]],
  rooms=[[-1130,6.,862,46,40,40,9.]],pools=[[-1128,5.2,860,24,18,5.]],shafts=[[-1130,862,17.,30,122,.75]],
  mouths=[[-1236,3.8,852,90,7.,11.,1.45],[-1003,33.2,868,-92,4.6,7.,1.]],drip=dict(n=2.6,way=.4,seed=9),look=2),
 # the way the fire came down, once
 'kiln':dict(name='The Cold Chimney',sub='the fire came down this way, and may again',isle=1,rough=.9,blocky=.25,strata=.35,beds=.9,dip=0.,flutes=.7,dusk=12.,glow=hot,
  ways=[[[V-916,85.2,-22,6.5,10.],[V-914,87.6,-46,5.,8.],[V-902,92,-80,4.4,7.4],[V-878,98,-124,5.2,8.6],[V-884,105,-176,4.4,7.6],[V-908,113,-224,5.0,8.4],[V-918,121,-272,4.4,7.8],[V-906,130,-322,5.2,9.5],[V-900,136,-356,7.,13.]],
        [[V-944,141,-414,5.,10.],[V-976,150,-404,3.8,7.5],[V-1004,162,-384,3.6,7.],[V-1030,175,-362,3.8,7.],[V-1052,182.5,-342,4.4,7.5],[V-1066,185.2,-322,5.,8.]]],
  rooms=[[V-900,136,-412,50,54,58,9.]],pools=[[V-894,135.2,-418,30,33,7.]],mouths=[[V-916,85.4,-26,180,6.5,10.,1.3],[V-1067,185.2,-320.5,-216,5.,8.,1.]],drip=dict(n=1.6,way=.25,seed=3,fat=1.3),look=3),
 # something went through the ridge. It did not go round
 'gullet':dict(name='The Gullet',sub='something went through here, and left the inside of itself behind',isle=1,rough=.8,blocky=.2,strata=.25,ribs=6.5,swirl=0,dusk=12.,
  ways=[[[V+84,58,-604,5.5,9.],[V+92,57,-576,4.8,8.6],[V+98,55,-545,5.,9.],[V+84,51,-508,6.,11.],[V+92,47,-472,5.,9.5],[V+120,43,-444,5.4,10.],[V+138,39,-412,5.,9.],[V+142,35,-380,5.2,9.],[V+140,32.6,-340,6.,9.5]]],
  rooms=[[V+84,50,-500,19,24,20,2.]],mouths=[[V+84,58,-606,0,5.5,9.,1.1],[V+140,32.6,-339,180,6.,9.5,1.1]],drip=dict(n=3.,way=.5,seed=6),look=4)}
import hollows
ALL.update(hollows.lay(dict(ice=lambda s,P,N,day: np.clip(.66+.75*vn(P[:,0]*.05,P[:,1]*.06,P[:,2]*.05),0,1),green=green,hot=hot))) # the ones out in the wide world, in metres from `at`
def all_(A): return [(k,c) for k,c in ALL.items() if not A or k in A]
