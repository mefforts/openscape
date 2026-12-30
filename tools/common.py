"""World constants shared by every bake step. Metres; x=east, z=south, water at y=0."""
import numpy as np, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME=os.path.join(ROOT,'game'); CACHE=os.path.join(ROOT,'.cache'); os.makedirs(CACHE,exist_ok=True)
SIZE=4096.0; N=2048; CELL=SIZE/N; CHUNK=128
SPAWN=(-190.,150.); LAKE=(-90.,-390.); CASTLE=(-480.,-800.); CASTLE_Y=104.
CITY=(1180.,330.); CITY_R=640.; CITY_Y=6.; STREET=100.; ROADW=16.
SUBURB=(520.,560.); SUBURB_Y=17.; JUNGLE=(-1130.,560.); LAGOON=(-1180.,640.); MESA=(1050.,-960.)
RING_A=(-700.,-1080.); RING_B=(1080.,-330.)
RIVER=[(-90,-390),(10,-210),(110,-60),(150,110),(90,300),(-30,480),(-60,700),(40,920),(110,1180),(120,1500),(120,1900)]
BRIDGE=(150.,95.)
ROADS={'castle':[(-190,150),(-250,40),(-330,-110),(-400,-250),(-440,-390),(-420,-500),(-480,-590),(-480,-664)],
 'east':[(-190,150),(-90,130),(20,95),(150,95),(280,100),(370,190),(400,330),(430,440),(520,470),(620,450),(720,380),(800,330)],
 'jungle':[(-190,150),(-330,230),(-470,330),(-620,390),(-780,450),(-930,560),(-1060,600)],
 'lane':[(430,440),(425,530),(470,620),(560,655),(635,600),(645,510),(620,450)],
 'mesa':[(280,100),(420,-60),(560,-260),(720,-480),(860,-680),(980,-840)]}
# hand-placed landmarks: name -> x, z, yaw, radius of levelled ground
SITES=dict(gate=(-217,101,-2.64,0),colossus=(-420,-148,.70,26),chapel=(-42,232,-2.07,24),towerA=(-548,-416,.6,10),towerB=(74,-566,2.2,10),towerC=(182,818,0.,10),arcade=(-84,-232,.12,18),sword=(-506,262,.9,12),elder=(330,-190,0.,24),gate2=(-640,397,-1.27,0),
 field1=(-352,-206,0.,0),field2=(-300,-70,0.,0),bridgeward=(262,86,0.,0))
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def catmull(pts,step=2.0):
    p=np.array(pts,float); p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(p)-2):
        n=max(2,int(np.linalg.norm(p[i+1]-p[i])/step)); t=np.linspace(0,1,n,endpoint=False)[:,None]
        a,b,c,d=p[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(out+[p[-2][None]])
