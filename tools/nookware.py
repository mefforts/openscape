"""Pieces made for the small places along the islands' trails (nooks.py).  blender -b --python nookware.py"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
from math import sin,cos,pi
import numpy as np
def screen(): # the drive-in's: timber at the back, and the last picture still on it
    b=B();r=np.random.default_rng(3);W,Y0,Y1=7.8,3.0,11.6;Z=.0
    def flat(P,z,tint,e): n=len(P);b.poly([(x,y,z) for x,y in P],[tuple(range(n))],'paint',tint,emit=e)
    # the picture: evening, a ring that had not fallen yet, and two people going home under it
    sky=['2a2350','3a2b62','553274','743a7c','96437a','b85072','d5625f','ea7c4e','f59c4a','fbbd58','fdd877'];k_=np.linspace(0,len(sky)-1,46);sky=[sum(((1-f)*hexc(sky[int(k)])+f*hexc(sky[min(int(k)+1,len(sky)-1)]) for f in [k-int(k)])) for k in k_];n=len(sky);H=(Y1-Y0-.5)
    for i,c in enumerate(sky): y=Y1-.25-H*.78*i/n;flat([(-W+.25,y-H*.78/n-.002),(W-.25,y-H*.78/n-.002),(W-.25,y),(-W+.25,y)],Z+.10,c,1.1)
    flat([(2.6+1.25*cos(a),Y0+2.55+1.25*sin(a)) for a in np.linspace(0,2*pi,40)[:-1]],Z+.115,'fff3c8',1.9)
    for k in range(40): # the ring, whole
        a0,a1=pi*k/40,pi*(k+1)/40;p=lambda a,q:(-1.6+q*cos(a),Y0+1.6+q*1.02*sin(a));flat([p(a0,5.0),p(a1,5.0),p(a1,5.0+.34),p(a0,5.0+.34)],Z+.125,'f8dca0' if k%5 else 'c98a5a',1.3)
    hill=lambda f,c,z,e:flat([(-W+.25,Y0+.25)]+[(W-.25,Y0+.25)]+[(x,f(x)) for x in np.linspace(W-.25,-W+.25,60)],z,c,e)
    hill(lambda x:Y0+2.3+.55*sin(x*.7+1)+.22*sin(x*1.9),'5c2f5e',Z+.14,.8);hill(lambda x:Y0+1.45+.42*sin(x*.52+3)+.1*sin(x*2.3),'341f45',Z+.155,.6);hill(lambda x:Y0+.85+.5*sin(x*.33-.4),'150f24',Z+.17,.4)
    for x,s in((-1.15,1.),(-.55,.86)): # two of them, hand in hand
        y=Y0+.85+.5*sin(x*.33-.4)-.05;K='0d0916';flat([(x-.13*s,y),(x+.13*s,y),(x+.17*s,y+.62*s),(x+.11*s,y+.84*s),(x-.11*s,y+.84*s),(x-.17*s,y+.62*s)],Z+.18,K,.2);flat([(x+.1*s*cos(a),y+1.0*s+.115*s*sin(a)) for a in np.linspace(0,2*pi,14)[:-1]],Z+.18,K,.2)
    flat([(-1.03,Y0+1.02),(-.99,Y0+.95),(-.68,Y0+.93),(-.64,Y0+.99),(-.84,Y0+.88)],Z+.18,'0d0916',.2)
    # what it is thrown upon, and what holds that up
    b.box((0,(Y0+Y1)/2,Z),(W*2,Y1-Y0,.14),'metal','c8c4bc',.02);b.colbox((0,(Y0+Y1)/2,Z),(W*2,Y1-Y0,.3))
    for x0,y0,sx,sy in((0,Y0+.06,W*2+.5,.34),(0,Y1-.06,W*2+.5,.34),(-W+.02,(Y0+Y1)/2,.34,Y1-Y0+.3),(W-.02,(Y0+Y1)/2,.34,Y1-Y0+.3)): b.box((x0,y0,Z+.06),(sx,sy,.42),'wood','7c5a3c',.05)
    for x in np.linspace(-W+.7,W-.7,6): # legs, rakers, and braces between
        b.box((x,Y1/2-.1,Z-.32),(.32,Y1+.6,.32),'wood','6a4a32',.04);L=5.2;c=np.array([x,4.1,-L/2-.1])
        with b.at(tuple(c),(np.degrees(np.arctan2(L,9.2)),0,0)): b.box((0,0,0),(.26,10.6,.26),'wood','62442e',.03)
        b.box((x,.1,-L-.1),(1.,.5,1.),'concrete','a8a298',.05);b.box((x,.05,-.3),(.9,.5,.9),'concrete','a8a298',.05);b.colbox((x,Y1/2,-.32),(.4,Y1,.4));b.box((x,2.9,-1.9),(.14,.2,3.3),'wood','74523a',.02)
    for y in(1.3,5.4,8.7): b.box((0,y,Z-.55),(W*2-1.,.22,.16),'wood','74523a',.03)
    for i in range(5):
        x0=-W+.7+i*2.88
        with b.at((x0+1.44,1.6,Z-.66),(0,0,42*(1 if i%2 else -1))): b.box((0,0,0),(3.7,.16,.08),'wood','7e5b40',.02)
    # a row of bulbs along the top, most of them still going
    for i in range(27):
        x=-W+.1+i*.592;on=i not in(4,11,12,20);b.cyl((x,Y1+.11,Z+.1),(x,Y1+.19,Z+.1),.05,.05,'metal','6a6a6a',8);b.lathe([(.035,0),(.085,.07),(.09,.13),(.06,.19),(.005,.215)],'paint','ffdf9a' if on else '8a8478',10,c=(x,Y1+.18,Z+.1),emit=2.4 if on else 0.)
    b.mark('warm',(0,6.5,4.5));b.save('nk_screen',3.,12)
if __name__=='__main__': screen()
