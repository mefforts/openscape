"""Who is at the small places along the islands' trails: a few of them, sitting, talking or standing about. Added to the end of world/crowd.bin (spare number 24 marks them, so this can be run again).
    python tools/nookfolk.py        after crowd.py and nooks.py"""
from common import *
import json,zlib,struct,math
from crowd import Crowd,STAND,TALK,SIT,PHONE,GUARD
from nooks import smp
from math import pi
OLD=[7,9,10,11,13,14,10,14];NEW=[0,1,2,3,4,5,6,8]
# place: (who, share of the seats taken, knots of people standing about)
WHO={'Farrow End':(OLD,.5,4),'The Lists':(OLD,.35,4),'The Ring of Wagons':(OLD,.8,2),'The Apologetic Woodcutter':([9],1.,0),'The Last Beacon':([7],1.,0),'The Third Tide':(OLD,0,1),'The Honey Tithe':([10,14,7],1.,1),
 'Up, Mostly':(OLD,.5,2),'The Night Office':([7,11,13],.6,1),'Weir End':(OLD,.7,2),'The Glut':([10,14,9,11],.5,3),'The Long Game':([7],1.,1),'Low Season':(NEW,.5,1),'Nine Above':(OLD,.7,2),'Cleared to Leave':(NEW,.8,2),'Last Showing':(NEW,.7,3),
 'The Ordinary Garden':([10],1.,0),'The Furthest Camp':([GUARD],0,2),'The Tooth Market':([13],0,2),'Cinderwick':([9,9,11,10],0,3),'Above the Plan':([13],0,0)}
SEATS={'tk_bench':((-.60,.30),.0),'wy_bench':((-.55,.55),-.05),'rm_armchair':((0.,),-.02),'bench':((-.46,.46),-.06)}
def main():
    b=zlib.decompress(open(GAME+'/world/crowd.bin','rb').read());pw,ph,n=struct.unpack('<III',b[:12]);e=12+pw*ph*16;P=np.frombuffer(b[e:],'<f4').reshape(-1,25);P=P[P[:,24]!=1];new=[]
    H=[np.frombuffer(zlib.decompress(open(f'{GAME}/world/{k}.bin','rb').read()),'<f4').reshape(N,N) for k in('height','height2')]
    for i,o in enumerate(q for q in json.load(open(GAME+'/world/nooks.json',encoding='utf8')) if q['name'] in WHO):
        figs,full,knots=WHO[o['name']];q=Crowd(9100+zlib.crc32(o['name'].encode())%9999,figs);r=q.r;c,s=math.cos(o['yaw']),math.sin(o['yaw']);w=o['x']<-2048
        W=lambda a,b_:(o['x']+a*c+b_*s,o['z']-a*s+b_*c);Y=lambda x,z:float(smp(H[w],x-(X2 if w else 0),z))+.02
        for m,a,b_,t,k,l in o['put']:
            if m not in SEATS: continue
            for u in SEATS[m][0]:
                if r.random()>full*(1 if len(SEATS[m][0])==1 else .75): continue
                f=SEATS[m][1];x,z=W(a+u*k*math.cos(t)+f*math.sin(t),b_-u*k*math.sin(t)+f*math.cos(t));q.one(x,Y(x,z)+(.21 if m=='tk_bench' else 0),z,o['yaw']+t+pi,SIT)
        own=np.array([[a,b_] for _,a,b_,*_r in o['put']]);had=[];T=np.array(o['track'])
        for _ in range(400):
            if len(had)>=knots: break
            a=r.random()*2*pi;d=o['r']*.72*math.sqrt(r.random());u=np.array([d*math.sin(a),d*math.cos(a)])
            if np.hypot(*(own-u).T).min()<3.1 or any(np.hypot(*(u-v))<6 for v in had) or abs(u[0])<1.6 and u[1]>0: continue
            had.append(u);m=[1,2,2,3,2][r.integers(5)];a0=r.random()*6.28;R=0. if m==1 else .5 if m==2 else .62
            for k in range(m): g=a0+k*2*pi/m;x,z=W(*(u+[math.sin(g)*R,math.cos(g)*R]));q.one(x,Y(x,z),z,o['yaw']+g+r.normal()*.12,STAND if m==1 else TALK)
        for p in q.P: p[24]=1;new.append(p)
        print('%-26s %d'%(o['name'],len(q.P)))
    A=np.vstack([P,np.array(new,'<f4')]).astype('<f4');open(GAME+'/world/crowd.bin','wb').write(zlib.compress(struct.pack('<III',pw,ph,len(A))+b[12:e]+A.tobytes(),9));print(len(new),'people at the small places;',len(A),'in all')
if __name__=='__main__': main()
