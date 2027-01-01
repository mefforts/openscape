"""Loose things that stand about and can be broken: a tall pot, a squat jar, a crate and a barrel for each of the seven ways of building, and what is found in ruins.
blender -b --factory-startup --python-exit-code 1 --python loose.py [-- names]. game/scripts/loose.gd shatters them along their own pieces, so every plank is a solid of its own"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
W=dict(down=dict(clay='8a5a40',band='6e4430',wood='8a6a4a',iron='5c5a58',lid='64462f'),north=dict(clay='5a6064',band='7c8286',wood='6c5a4a',iron='4c5054',lid='463e38'),sand=dict(clay='b09a78',band='8a6a48',wood='94774f',iron='8a7048',lid='3e5264'),
 lamp=dict(clay='4c3a34',band='7a5c40',wood='6a4438',iron='8a7444',lid='2c2624'),kiln=dict(clay='443e40',band='8a5636',wood='544842',iron='8a5a3c',lid='6a4430'),glow=dict(clay='4a5448',band='7c8468',wood='5c5a48',iron='6c7468',lid='3e4438'),steppe=dict(clay='8a6240',band='5c3a34',wood='7c5c42',iron='7c7060',lid='6e3c30'))
def pot(b,s,tall,ruin=False):
    c=W[s] if s in W else dict(clay='a09c90',band='78746c',lid='8c887c');la='plaster' if not ruin else 'concrete';la='marble' if s in('sand','lamp','glow') else la
    P=[(.10,0),(.17,.015),(.19,.05),(.27,.28),(.31,.50),(.28,.68),(.17,.82),(.115,.90),(.12,.99),(.165,1.03),(.165,1.06),(.125,1.05),(.085,.98),(.085,.90),(.14,.80),(.25,.66),(.27,.50),(.23,.28),(.12,.06)] if tall else [(.18,0),(.25,.02),(.27,.06),(.38,.22),(.42,.38),(.38,.52),(.27,.60),(.25,.64),(.285,.665),(.28,.69),(.23,.685),(.20,.64),(.22,.58),(.34,.50),(.38,.38),(.34,.22),(.22,.06)]
    b.lathe(P,la,c['clay'],32)
    for y,r in ((.42,.312),(.57,.310)) if tall else ((.30,.412),(.44,.418)): b.lathe([(r-.012,y),(r+.010,y+.012),(r+.010,y+.040),(r-.012,y+.052)],la,c['band'],32)
    if tall:
        for sg in(-1,1): b.loft([((sg*.12,.93,0),.022,.022),((sg*.25,.95,0),.024,.024),((sg*.31,.84,0),.024,.024),((sg*.27,.68,0),.022,.022)],la,c['clay'],7)
        for k in range(9): a=k*2*np.pi/9;b.box((np.cos(a)*.300,.52,np.sin(a)*.300),(.05,.05,.05),la,c['lid'])
    else:
        for y,h,r in((.665,.030,.262),(.695,.022,.20),(.717,.050,.045)): b.cyl((0,y,0),(0,y+h,0),r,r*.93,'planks' if not ruin else 'concrete',c['lid'],16)
def crate(b,s):
    c=W[s];w,h=.78,.62;t=.045
    for sg in(-1,1):
        for i in range(4):
            y=.06+i*(h-.06)/4+(h-.06)/8;j=b.r.uniform(-.008,.008);b.box((j,y,sg*(w/2-t/2)),(w-.10,(h-.06)/4-.012,t),'planks',hexc(c['wood'])*b.r.uniform(.8,1.15),.012);b.box((sg*(w/2-t/2),y,j),(t,(h-.06)/4-.012,w-.10),'planks',hexc(c['wood'])*b.r.uniform(.8,1.15),.012)
        for sz in(-1,1): b.box((sg*(w/2-.035),h/2,sz*(w/2-.035)),(.085,h,.085),'planks',hexc(c['wood'])*.7,.012)
        b.box((0,.30,sg*(w/2+.012)),(w*.98,.07,.03),'planks',hexc(c['lid'])*1.1,.012);b.box((sg*.22,h*.5,sg*(w/2+.030)),(.06,h*.94,.018),'brushed',c['iron'])
    for i in range(5): b.box((-w/2+.08+i*(w-.16)/4,h+.012,0),((w-.16)/4-.012,.035,w-.03),'planks',hexc(c['wood'])*b.r.uniform(.85,1.2),.012)
    b.box((0,h+.045,0),(w*.9,.035,.09),'planks',hexc(c['lid']),.012);b.box((0,.03,0),(w-.1,.05,w-.1),'planks',hexc(c['wood'])*.6,.012)
def barrel(b,s):
    c=W[s];n=16;ys=[0,.10,.2,.33,.46,.59,.72,.82,.92];rs=[.27,.302,.325,.343,.35,.343,.325,.302,.27]
    for k in range(n): # staves
        a=(k+.5)*2*np.pi/n;col=hexc(c['wood'])*b.r.uniform(.78,1.15)
        for i in range(8):
            q=[]
            for y,r in((ys[i],rs[i]),(ys[i+1],rs[i+1])):
                for rr in(r,r-.035):
                    hw=np.tan(np.pi/n)*rr-.003;q+=[(np.cos(a)*rr-np.sin(a)*sg*hw,y,np.sin(a)*rr+np.cos(a)*sg*hw) for sg in(-1,1)]
            b.poly(q,[(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5),(0,1,3,2),(4,5,7,6)],'planks',col)
    for y,r in((.10,.302),(.30,.342),(.62,.342),(.82,.302)): b.lathe([(r-.01,y-.028),(r+.012,y-.026),(r+.012,y+.026),(r-.01,y+.028)],'brushed',c['iron'],32)
    for y in(.05,.86): b.cyl((0,y,0),(0,y+.03,0),.27,.27,'planks',hexc(c['lid'])*1.05,16)
def bell(b,big):
    k=1.5 if big else .8
    with b.at(k=k): b.lathe([(.42,0),(.45,.02),(.40,.10),(.31,.26),(.27,.46),(.24,.60),(.14,.70),(.03,.72),(.03,.69),(.12,.66),(.20,.57),(.23,.45),(.27,.25),(.36,.08),(.40,.0)],'gold','c08c50',28);b.lathe([(.405,.10),(.415,.115),(.395,.14)],'gold','8c5c30',28);b.lathe([(.285,.50),(.295,.515),(.275,.54)],'gold','8c5c30',28);b.cyl((0,.70,0),(0,.84,0),.04,.04,'hellsteel','c8c0b8',8);b.cyl((0,.62,0),(0,.04,0),.016,.02,'hellsteel','c0b8b0',8);b.lathe([(0,-.08),(.05,-.06),(.07,-.01),(.05,.05),(0,.07)],'hellsteel','c0b8b0',10)
def stand(b): # a frame for the bell, to be struck by whoever passes. The bell itself hangs at 2.02 and swings about x
    for sg in(-1,1):
        b.box((sg*.72,1.1,0),(.16,2.2,.18),'planks','8c6844');b.box((sg*.72,.08,0),(.30,.16,.95),'planks','6c4c34');b.box((sg*.72,.24,0),(.24,.20,.30),'hellsteel','c0b8b0')
        for z in(-1,1): b.extr([(-.05,0),(.05,0),(.05,.62),(-.05,.55)],.07,'planks','7c5c3c') if 0 else b.poly([(sg*.72+dx,y,z*q) for dx in(-.05,.05) for y,q in((.14,.42),(.14,.34),(.86,.09),(.74,.09))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'planks','7c5c3c')
    b.box((0,2.14,0),(1.86,.20,.22),'planks','8c6844')
    for sg in(-1,1): b.poly([(-1.02,2.24,0),(1.02,2.24,0),(-1.02,2.30,0),(1.02,2.30,0),(-1.08,2.10,sg*.42),(1.08,2.10,sg*.42),(-1.08,2.16,sg*.42),(1.08,2.16,sg*.42)],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],'shingle','a08c78')
def lookout(b): # a place to stop by the road and look: a worn half round, a seat, a broken arch that frames what is to be seen (+z), a bronze plate with an arrow
    s='b0a894';d='948c7c'
    def bx(p,z,t,ry=0.,rz=0.):
        with b.at(p,(0,np.degrees(ry),np.degrees(rz))): b.box((0,0,0),z,'concrete',t)
    b.lathe([(0,-1.2),(4.6,-1.2),(4.6,.10),(4.45,.16),(0,.16)][::-1] if 0 else [(4.6,-1.2),(4.6,.08),(4.45,.16),(0,.16)],'concrete',d,26)
    for i in range(3): b.box((0,.02-.20*i,-4.5-.42*i),(3.2,.22,.9),'concrete',d)
    for i in range(13): # the parapet, broken on one side
        a=-1.02+i*2.04/12
        if i in(5,6,7,10): continue
        h=.95 if i not in(4,8,11) else .45;bx((np.sin(a)*4.05,.16+h/2,np.cos(a)*4.05),(.66,h,.46),hexc(s)*b.r.uniform(.9,1.1),ry=a)
        if h>.9: bx((np.sin(a)*4.05,1.16,np.cos(a)*4.05),(.74,.14,.62),hexc(s)*b.r.uniform(1.,1.15),ry=a)
    for sg,h in((-1,5.4),(1,4.3)): # the arch that frames it
        x=sg*2.75;z=2.6;b.box((x,.42,z),(1.15,.62,1.15),'concrete',d)
        y=.73
        while y<h-.01: bx((x+b.r.uniform(-.02,.02),y+.36,z),(.86,.70,.86),hexc(s)*b.r.uniform(.88,1.1),ry=b.r.uniform(-.02,.02));y+=.72
        b.box((x,y+.12,z),(1.1,.24,1.1),'concrete',hexc(s)*1.05);top=y+.24
        for k in range(5 if sg<0 else 2): # stones of the ring, the rest of it fell
            a=np.pi-(k+.5)*np.pi/11 if sg<0 else (k+.5)*np.pi/11;c=np.array([0,5.9 if 0 else top,z])
            bx((np.cos(a)*2.75,top+np.sin(a)*2.35,z),(.80,.72,.74),hexc(s)*b.r.uniform(.92,1.1),rz=a) if sg<0 else bx((np.cos(a)*2.75,top+np.sin(a)*2.35,z),(.80,.72,.74),hexc(s)*b.r.uniform(.92,1.1),rz=a)
    for p,ry,rz in(((1.2,.42,3.5),.6,.3),((3.9,.2,3.3),1.2,-.4),((2.2,.36,1.5),.2,.15)): bx(p,(.8,.7,.72),hexc(s)*.95,ry=ry,rz=rz)
    b.box((0,.62,-1.7),(2.5,.16,.62),'concrete',hexc(s)*1.08)
    for sg in(-1,1): b.box((sg*.9,.35,-1.7),(.30,.40,.50),'concrete',d)
    b.box((-1.5,.62,1.2),(.42,.92,.42),'concrete',s);b.cyl((-1.5,1.08,1.2),(-1.5,1.14,1.2),.40,.40,'gold','8c7c4c',20);b.poly([(-1.56,1.17,.98),(-1.44,1.17,.98),(-1.5,1.17,1.48),(-1.56,1.14,.98),(-1.44,1.14,.98),(-1.5,1.14,1.48)],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'gold','d0a858')
def main():
    J={}
    for s in W: J.update({f'lo_{s}_pot':lambda b,s=s:pot(b,s,1),f'lo_{s}_jar':lambda b,s=s:pot(b,s,0),f'lo_{s}_crate':lambda b,s=s:crate(b,s),f'lo_{s}_barrel':lambda b,s=s:barrel(b,s)})
    J.update({'lo_ruin_pot':lambda b:pot(b,'ruin',1,True),'lo_ruin_jar':lambda b:pot(b,'ruin',0,True),'lo_bell':lambda b:bell(b,0),'lo_stand':stand,'gw_lookout':lookout})
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for i,(n,f) in enumerate(J.items()):
        if not a or any(q in n for q in a): b=B(i+3);f(b);b.save(n,.6,14)
if __name__=='__main__': main()
