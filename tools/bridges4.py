# What the bridges of bridges3.py lack: something to stand where two spans meet at an angle, and longer legs for the ones that go over a drop.
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import random
from math import pi,sin,cos
import bridges3 as R
from kit import B,hexc,np
def ring(r,n=8,s=1.): return [(r*cos((i+.5)*2*pi/n)*s,r*sin((i+.5)*2*pi/n)) for i in range(n)]
def drum(b,x,ys,t,l,n=8,cap=True):
    for (y,r),(Y,q) in zip(ys,ys[1:]): R.rings(b,[(x+u,y,v) for u,v in ring(r,n)],[(x+u,Y,v) for u,v in ring(q,n)],l,t,cap)
def turn(b): # two stout bastions and the landing between them; x is across the road, z along the middle of the bend
    r=random.Random(7);base,trim,dark='70665d','a1957d','5c544c'
    R.box(b,0,-.49,0,7.9,.9,3.,base,'ashlar')
    for i in range(5): R.box(b,-3.2+1.6*i,-.06,0,1.56,.08,3.02,hexc('837765')*r.uniform(.86,1.12),'flags')
    R.box(b,0,-1.25,0,7.4,.7,2.2,dark,'ashlar',.1)
    for s in(-1,1):
        x=s*4.34;drum(b,x,[(-7.4,.16),(-6.6,.5),(-4.6,.98),(-3.,1.22)],dark,'ashlar');drum(b,x,[(-3.,1.22),(1.12,1.18)],base,'ashlar')
        drum(b,x,[(-3.06,1.36),(-2.66,1.36)],trim,'flags');drum(b,x,[(-.62,1.33),(-.22,1.30)],trim,'flags');drum(b,x,[(1.10,1.24),(1.24,1.44),(1.46,1.40)],trim,'flags');drum(b,x,[(1.46,1.02),(1.72,.86),(1.98,.34)],base,'ashlar')
        if not b.f:
            for k in range(8): # worn blocks that stand a little proud
                a=(k+.5)*pi/4+pi/8;y=-2.2+r.random()*2.9
                with b.at((x+1.13*cos(a),y,1.13*sin(a)),(0,-np.degrees(a)+90,0)): R.box(b,0,0,0,.72,.44,.12,hexc(base)*r.uniform(.72,1.22),'ashlar',.03)
            drum(b,x,[(1.94,.20),(2.12,.30),(2.34,.30),(2.52,.10)],'ac8050','brushed',8);R.weeds(b,x,-2.66,1.18,5) if s>0 else None
            b.colbox((x,-.6,0),(2.1,5.,2.1))
    if not b.f: b.colbox((0,-.5,0),(7.9,.94,3.))
def leg(b): # goes on where a pier of bridges3 ends, 34 m down
    r=random.Random(9);base,trim='655c53','8f846f'
    def course(y,Y,s,S,t,l):
        a,d=5.5,2.9;p=[(i*x,k*d*v) for i,k in((1,1),(-1,1),(-1,-1),(1,-1)) for x,v in([(a,.29),(a-1.39,1)] if i*k>0 else [(a-1.39,1),(a,.29)])];R.rings(b,[(x*s,y,u*s) for x,u in p],[(x*S,Y,u*S) for x,u in p],l,t,True)
    course(-74,-32.4,1.34,1.,base,'ashlar')
    for i,y in enumerate((-33.4,-40.,-47.,-54.,-61.,-68.)): f=1.+.34*(-32.4-y)/41.6;course(y,y+.9,f+.07,f+.05,trim,'flags')
    if not b.f:
        for k in range(46):
            y=-34-r.random()*38;f=1.+.34*(-32.4-y)/41.6;s=r.choice([-1,1]);x=r.uniform(-3.4,3.4)*f;R.box(b,x,y,s*(2.9*f+.02),r.uniform(1.1,2.1),.8,.16,hexc(base)*r.uniform(.72,1.24),'ashlar',.05)
        b.colbox((0,-53,0),(9.6,42,6.4))
def make(name,f,lo,hi):
    b=B(19);b.id='end';b.f=False;random.seed(3);rr=random.Random(5);R.rnd,R.pick=rr.uniform,rr.choice;f(b)
    with b.far(): b.f=True;f(b)
    b.even();b.save(name,lo,hi,ground=False);print(name,R.count(b.k)+R.count(b.detv),R.count(b.farv))
if __name__=='__main__':
    make('br_turn',turn,1.6,10);make('br_leg',leg,6.,16)
