"""The old kingdom: what is left standing between the castle, the lake and the road."""
from castle import *
from common import smooth
W=['d4cec0','c6c0b2','dcd6c8','ccc4b6'];ST='castle';MR='mossrock'
def broken(b,p0,p1,prof,th=1.,ops=(),step=.85,course=.62,layer=ST,y0=-1.2,trim=True):
    """ruined wall built of real blocks: prof(u in 0..1)->height; ops = (centre m, width, sill, height) pointed openings"""
    p0=np.array(p0,float);p1=np.array(p1,float);d=p1-p0;L_=np.hypot(*d);n=max(1,round(L_/step));w=L_/n;r=b.r
    with b.at((p0[0],0,p0[1]),(0,np.degrees(np.arctan2(-d[1],d[0])),0)):
        for i in range(n):
            x=(i+.5)*w;h=max(.3,round((prof(x/L_)+r.normal()*.22)/course)*course);cuts=[]
            for (u,ow,s_,oh) in ops:
                q=abs(x-u)/(ow/2)
                if q<1: cuts.append((s_,s_+oh*(1-.42*q**1.7)))
            y=y0
            for a,c in sorted(cuts)+[(h,h)]:
                a=min(a,h)
                if a-y>.05: b.box((x,(y+a)/2,r.normal()*.015),(w+.004,a-y,th*(1+r.normal()*.02)),layer,W[r.integers(4)])
                y=max(y,min(c,h))
            if r.random()<.55 and h>1: b.box((x+r.normal()*.1,h+.14,r.normal()*.1),(w*(.5+.4*r.random()),.3+.2*r.random(),th*(.5+.4*r.random())),layer,W[r.integers(4)],.05) # loose cap stone
        if trim:
            for (u,ow,s_,oh) in ops:
                if min(prof(np.clip((u+k*ow/2)/L_,0,1)) for k in(-1,0,1))<s_+oh+.2: continue
                for zz in(-1,1): archtrim(b,(u,s_,zz*th*.5),ow+.1,oh,.17)
def archtrim(b,p,w,h,t,layer=ST,tint='e4decf'):
    for sg in(-1,1):
        P=[(sg*w/2,0),(sg*w/2,h*.58)]+[(sg*w/2*(1-q**1.0),h*(.58+.42*(1-(1-q)**1.7))) for q in(.18,.38,.6,.82,1.)]
        b.loft([((p[0]+x,p[1]+y,p[2]),t,t) for x,y in P],layer,tint,4,smooth=False,phase=.785)
def rubble(b,c,R,n,smin=.3,smax=1.1,layer=ST):
    r=b.r
    for i in range(n):
        a=r.random()*6.283;q=R*r.random()**.6;k=smin+(smax-smin)*r.random()**2
        with b.at((c[0]+np.cos(a)*q,c[1]+k*.18,c[2]+np.sin(a)*q),(r.normal()*22,r.random()*360,r.normal()*22)): b.box((0,0,0),(k*(1+.6*r.random()),k*.7,k),layer,W[r.integers(4)],k*.08)
def column(b,p,h,R=.55,brk=False,tint='dcd6c8'):
    b.box((p[0],p[1]+.2,p[2]),(R*3,.6,R*3),ST,tint,.06);b.box((p[0],p[1]+.65,p[2]),(R*2.5,.32,R*2.5),ST,tint,.06);n=max(1,int(h/1.5))
    for i in range(n): b.lathe([(R*(1-.02*i),.8+i*(h-.8)/n),(R*(1-.02*i)-.03,.8+(i+.97)*(h-.8)/n),(R*.86,.8+(i+1)*(h-.8)/n)],ST,W[(i+int(abs(p[0])*3))%4],9,(p[0]+b.r.normal()*.02,p[1],p[2]+b.r.normal()*.02),smooth=True)
    if not brk: b.lathe([(R,h),(R*1.5,h+.45),(R*1.6,h+.6)],ST,tint,8,p);b.box((p[0],p[1]+h+.8,p[2]),(R*3.4,.42,R*3.4),ST,tint,.05)
def mourner(b,p,yaw,k=1.,lantern=True,rk='cliff',st=ST):
    """hooded stone figure, head bowed over a lantern"""
    with b.at(p,(0,yaw,0),k):
        b.box((0,.35,0),(2.2,.7,2.2),st,'c6c0b2',.08);b.box((0,.95,0),(1.7,.55,1.7),st,'d4cec0',.07);R=[(1.2,.72,.66),(1.5,.66,.60),(2.4,.52,.50),(3.3,.46,.42),(3.9,.52,.38),(4.25,.44,.34),(4.45,.24,.24)];b.loft([((0,y,.05*(y-1.2)*.2),x,z) for y,x,z in R],rk,'d8d0c0',12)
        for i in range(9): a=i*.7+.2;b.loft([((np.cos(a)*x*1.0,y,np.sin(a)*z*1.0),.075,.075) for y,x,z in R[:4]],rk,'c0b8a8',4)
        b.loft([((0,4.25,.02),.22,.22),((0,4.55,.08),.31,.34),((0,4.85,.12),.30,.36),((0,5.12,.08),.18,.24),((0,5.25,-.02),.02,.02)],rk,'d8d0c0',9);b.box((0,4.62,.40),(.30,.36,.12),'glassdark','101010',.05)
        for s in(-1,1): b.loft([((s*.48,3.95,.05),.17,.17),((s*.62,3.35,.25),.20,.20),((s*.30,2.95,.62),.15,.17),((s*.08,2.95,.78),.09,.10)],rk,'d0c8b8',7)
        if lantern: b.box((0,2.66,.80),(.26,.34,.26),'paint','ffc878',.03,emit=2.4);[b.box((0,2.66+q*.21,.80),(.36,.06,.36),'gold','a08050',.02) for q in(-1,1)];b.mark('lantern',(0,2.7,1.0))
def chapel():
    b=B(200);r=b.r;w,L_=5.6,12.5
    with b.collide():
        b.box((0,-.6,0),(w*2+1.4,1.5,L_*2+1.2),'flagstone','c0b8a8',.1)
        broken(b,(-w,L_),(w,L_),lambda u:12.8-abs(u-.42)*15-(3.6 if u>.70 else 0),1.2,[(5.6,3.0,0,5.4)],y0=.1) # west front, right shoulder fallen
        broken(b,(-w,-L_),(-w,L_),lambda u:3.2+4.1*smooth(.05,.75,u)+.5*np.sin(u*19),1.,[(4.2,1.5,1.7,3.6),(9.2,1.5,1.7,4.),(14.2,1.5,1.7,4.2),(19.4,1.5,1.7,4.2)],y0=.1)
        broken(b,(w,-L_),(w,L_),lambda u:7.4-5.4*smooth(.40,.62,u)+3.6*smooth(.80,.97,u)+.4*np.sin(u*23),1.,[(4.2,1.5,1.7,4.),(9.2,1.5,1.7,4.),(19.4,1.5,1.7,3.)],y0=.1)
        for i,z in enumerate((-10.8,-5.8,-.8,4.4,9.6)):
            for s in(-1,1):
                h=[6.2,6.6,6.8,6.8,7.0][i] if s<0 else [7.0,6.6,3.,1.6,5.4][i];b.box((s*(w+.95),h*.36,z),(1.1,h*.72+1.,.95),ST,W[i%4],.05);b.box((s*(w+.72),h*.72+.3,z),(.7,h*.45,.8),ST,W[(i+1)%4],.05)
        for i in range(7): a=np.pi*(i+.5)/7;a2=np.pi/7;p=lambda t:(w*np.cos(t),-L_-w*.8*np.sin(t));broken(b,p(np.pi*i/7),p(np.pi*(i+1)/7),lambda u,i=i:[2.4,4.6,7.4,8.2,7.2,3.4,1.8][i],.95,[(1.25,1.0,2.0,4.4)] if i in(2,3,4) else [],y0=.1,step=.6)
        for i,z in enumerate((-8.4,-3.4,1.6,6.8)):
            for s in(-1,1): brk=(i,s) in((2,1),(1,1),(3,-1));column(b,(s*2.9,.15,z),[1.9,2.6][i%2] if brk else 5.6,.42,brk)
    for z,full in((-8.4,1),(-3.4,0),(6.8,0)): # surviving ribs of the vault
        for s in(-1,1):
            if not full and s>0: continue
            b.loft([((s*(2.9-2.9*q),6.6+3.6*(1-(1-q)**2.),z),.24,.28) for q in np.linspace(0,1 if full else .72,8)],ST,'e0dacb',4,smooth=False,phase=.785)
    b.loft([((-.0+np.cos(a)*1.25,8.9+np.sin(a)*1.25,L_),.17,.42) for a in np.linspace(.35,5.4,19)],ST,'e8e2d4',4,smooth=False,phase=.785)
    b.box((0,.95,-11.2),(3.2,1.3,1.3),ST,'d4cec0',.08);b.box((0,1.65,-11.2),(3.7,.18,1.6),ST,'e4decf',.04);mourner(b,(0,.15,-14.),0,.86)
    for i in range(16): x=-1.5+3*r.random();candle(b,(x,1.74,-11.6+.8*r.random()),.10+.22*r.random())
    b.mark('warm',(0,2.4,-10.6));b.mark('fire',(0,2.2,-11.0))
    for i in range(5):
        with b.at(((-1)**i*1.75,.38,-4.5+i*2.3),(0,r.normal()*9,(0,0,14,0,-8)[i])): b.box((0,.26,0),(1.9,.09,.42),'planks','8c7660',.02);b.box((0,.6,-.22),(1.9,.5,.07),'planks','7c6a56',.02);[b.box((q*.82,.0,0),(.09,.5,.42),'planks','7c6a56') for q in(-1,1)]
    for i in range(5):
        with b.at((-1.5+r.random()*4,.7+.5*r.random(),1+r.random()*8),(10+r.random()*22,r.random()*180,0)): b.box((0,0,0),(.26,.3,5+2*r.random()),'planks','6c5a48',.03)
    with b.collide(): rubble(b,(5.4,.2,3.6),3.6,26);rubble(b,(4.6,0,14.4),3.2,18);rubble(b,(-1.5,.2,-13),4,12,.3,.7)
    b.save('rn_chapel',3.,16,split=3.2)
def tower():
    b=B(201);R=4.6;n=22
    top=lambda a:16.5+4.5*np.cos(a-1.1)-6.5*max(0,np.cos(a+1.9))**2
    with b.collide():
        b.lathe([(R+1.6,-2.),(R+1.3,.5),(R+.7,1.1)],ST,'b8b2a4',16,smooth=False,cap=False)
        for i in range(n):
            a=(i+.5)/n*2*np.pi;h=round(top(a)/.62)*.62;c,s=np.cos(a),np.sin(a);bw=2*np.pi*R/n
            with b.at((c*R,0,s*R),(0,90-np.degrees(a),0)):
                door=i in(5,);win=i in(10,16,0);y=-1.5
                for (q0,q1) in ([(.35,3.4)] if door else [(5.2,7.2),(11.,12.8)] if win else [])+[(h,h)]:
                    q0=min(q0,h);q0-y>.05 and b.box((0,(y+q0)/2,0),(bw*1.04,q0-y,1.05),ST,W[(i*7)%4]);y=max(y,min(q1,h))
                b.r.random()<.6 and b.box((b.r.normal()*.1,h+.16,0),(bw*.6,.4,.7),ST,W[i%4],.05)
        for y in(5.1,10.4):
            for i in range(n):
                a=(i+.5)/n*2*np.pi
                if top(a)>y+3 or y<6: b.box((np.cos(a)*(R+.55),y,np.sin(a)*(R+.55)),(.5 if abs(np.cos(a))>.7 else 1.2,.34,1.2 if abs(np.cos(a))>.7 else .5),ST,'dcd6c8',.05)
        for k in range(34): # the stair still winds two turns up
            a=1.9+k*.33;y=.3+k*.31
            with b.at((np.cos(a)*(R-1.35),y,np.sin(a)*(R-1.35)),(0,-np.degrees(a),0)): b.box((0,0,0),(1.9,.34,1.35),'flagstone',W[k%4],.03)
        b.lathe([(R,-.5),(R-.1,.30),(.01,.32)],'flagstone','c0b8a8',16,smooth=False)
        rubble(b,(-3.2,.0,-7.2),4.6,40,.4,1.6)
    for i in range(4): a=.4+i*.75;b.box((np.cos(a)*1.8,11.1,np.sin(a)*1.8),(.3,.34,4.),'planks','6c5a48',.03)
    b.mark('fire',(0,.9,0));b.save('rn_tower',3.,16,split=3.)
def arcade():
    b=B(202)
    with b.collide():
        b.box((0,-.6,0),(31,1.4,4.6),'flagstone','bcb4a4',.1)
        for i in range(6): x=-15+i*6;h=[7.4,7.4,7.4,7.4,3.1,1.7][i];column(b,(x,0,0),h,.66,i>3)
        for i in range(3):
            x=-12+i*6;half=i==2
            for s in((-1,1) if not half else(-1,)):
                P=[(s*2.75,8.4),(s*2.6,9.6),(s*1.9,10.9),(s*.9,11.9),(0,12.4)][:None if not half else 4]
                b.loft([((x+q,y,0),.5,.62) for q,y in P],ST,'dcd6c8',4,smooth=False,phase=.785)
            n=7
            for k in range(n):
                u=-3+6*(k+.5)/n;
                if half and u>-.6: continue
                ya=8.4+4.2*(1-abs(u)/2.9)**.6 if abs(u)<2.75 else 8.3;ht=13.7-(.9 if (i,k) in((0,0),(1,3)) else 0);b.box((x+u,(ya+ht)/2,0),(6/n,ht-ya,1.05),ST,W[(i*3+k)%4])
            if not half: b.box((x,13.9,0),(6.1,.42,1.7),ST,'dcd6c8',.06)
        with b.at((9.6,.75,3.6),(0,24,0)): [b.cyl((q*1.75,0,0),(q*1.75+1.66,0,0),.64,.60,ST,W[q%4],9) for q in range(4)]
        rubble(b,(6.6,0,-1.6),3.4,24);rubble(b,(14,0,2.),3,16)
    b.save('rn_arcade',3.,14,split=3.2)
def aqueduct():
    for nm,sd,kind in(('aq_full',203,0),('aq_stub',204,1),('aq_pier',205,2)):
        b=B(sd);H=30.;S=18.
        with b.collide():
            hp=H-3.4 if kind<2 else 17.
            for y0,y1,k in((-26,2,1.25),(2,12,1.08),(12,hp if kind==2 else H-7.5,.94)): b.box((0,(y0+y1)/2,0),(3.6*k,y1-y0,4.4*k),ST,W[k>1],.10);b.box((0,y1,0),(3.6*k+.7,.5,4.4*k+.7),ST,'dcd6c8',.08)
            if kind==2: [b.box((b.r.normal()*1.1,hp+.6+.5*b.r.random(),b.r.normal()*1.4),(1.2,1.1+b.r.random(),1.4),ST,W[i%4],.08) for i in range(5)];rubble(b,(4,-1,3),7,18,.8,2.4)
            else:
                m=9;f=1. if kind==0 else .46
                for k in range(int(m*2*f)): # voussoirs of the great arch, springing from this pier to the next
                    u=(k+.5)/(m*2);x=u*S;q=abs(x-S/2)/(S/2-1.6);ya=H-7.5+5.*np.sqrt(max(0,1-min(q,1)**2));b.box((x,(ya+H-.6)/2,0),(S/(m*2)+.01,H-.6-ya,3.6),ST,W[(k*5)%4]);q<1 and b.box((x,ya+.28,0),(S/(m*2)+.01,.6,3.95),ST,'dcd6c8',.03)
                Lx=S*f;[b.box((Lx/2-.1*(kind==0),H+.35,s*1.65),(Lx,1.9,.5),ST,W[1+(s>0)],.05) for s in(-1,1)];b.box((Lx/2,H-.35,0),(Lx,.5,3.7),ST,'bcb4a4');b.box((Lx/2,H+1.4,0),(Lx,.3,4.3),ST,'dcd6c8',.05) if kind==0 else [b.box((Lx+b.r.random(),H-1.5-i*.8,b.r.normal()),(1.3,.9,1.6),ST,W[i%4],.07) for i in range(4)]
        with b.far(): b.box((0,2,0),(3.6,H*1.86-4 if kind<2 else 40,4.4),ST,W[0]) if kind<2 else b.box((0,-4.5,0),(3.6,43,4.4),ST,W[0]);kind<2 and b.box((S*(1. if kind==0 else .46)/2,H-.4,0),(S*(1. if kind==0 else .46),3.4,3.7),ST,W[1])
        b.save(nm,4.,14,split=5.)
def gateruin():
    b=B(206)
    with b.collide():
        for s in(-1,1):
            h=[11.5,8.2][s>0];b.box((s*5.4,h/2-1,0),(3.0,h+2,3.4),ST,W[0],.08)
            for y in(3.4,7.): y<h and b.box((s*5.4,y,0),(3.5,.5,3.9),ST,'dcd6c8',.07)
            broken(b,(s*6.9,0),(s*15,-.6*s),lambda u,s=s:(6.6 if s<0 else 4.6)*(1-u)**.8+.6,1.5)
            b.box((s*4.0,1.1,2.4),(1.1,3.2,1.1),ST,W[2],.06)
        for k in range(9):
            q=k/8*1.62-.0;a=np.pi-q;x,y=np.cos(a)*4.1,7.6+np.sin(a)*3.3
            with b.at((x,y,0),(0,0,np.degrees(a)-90)): b.box((0,.45,0),(.86,1.1,2.4),ST,W[k%4],.05)
        rubble(b,(4.5,0,3.4),3.4,22,.4,1.5);rubble(b,(-10,0,2),4,12)
    [banner(b,(-5.4,8.6,1.75),0,1.5,4.2,'5a2a28','8a7a58')];b.save('rn_gate',3.,14,split=3.2)
def grave(b,p,yaw,kind,tint,lean=(0,0)):
    with b.at(p,(lean[0],yaw,lean[1])):
        if kind==0: b.box((0,.45,0),(.72,1.3,.18),ST,tint,.05);b.lathe([(.36,-.09),(.36,.09)],ST,tint,10,(0,0,0)) if 0 else b.loft([((0,1.08,-.09),.36,.30),((0,1.08,.09),.36,.30)],ST,tint,10,smooth=False)
        elif kind==1: b.box((0,.7,0),(.26,1.8,.22),ST,tint,.04);b.box((0,1.12,0),(.96,.24,.2),ST,tint,.04);b.box((0,.02,0),(.7,.36,.5),ST,tint,.05)
        elif kind==2: b.box((0,.35,0),(.85,.95,.24),ST,tint,.06);b.box((0,.06,1.0),(.95,.2,1.9),ST,tint,.05)
        else: b.box((0,.25,0),(1.1,.7,1.1),ST,tint,.06);b.box((0,1.4,0),(.62,1.9,.62),ST,tint,.05,taper=.72);b.box((0,2.5,0),(.8,.3,.8),ST,tint,.05)
def graves():
    for nm,sd in(('graves_a',207),('graves_b',208)):
        b=B(sd);r=b.r
        with b.collide():
            for i in range(4):
                for j in range(3):
                    if r.random()<.16: continue
                    grave(b,(-4.2+i*2.7+r.normal()*.22,-.05,-3.4+j*3.4+r.normal()*.25),r.normal()*7,[0,1,2,0,1][r.integers(5)] if (i,j)!=(1,1) else 3,W[r.integers(4)],(r.normal()*6,r.normal()*7))
        for i in range(7): x,z=-4.2+r.integers(4)*2.7+.5,-3.4+r.integers(3)*3.4+.7;candle(b,(x,.02,z),.12+.1*r.random())
        b.save(nm,1.6,14)
def statue(): b=B(209);b.solid=True;mourner(b,(0,-.1,0),0,1.);b.solid=False;b.save('mourner',2.,18)
def plinth(b,w=2.2): b.box((0,.35,0),(w,.7,w),ST,'c6c0b2',.08);b.box((0,.95,0),(w-.5,.55,w-.5),ST,'d4cec0',.07)
def hood(b,y,z,k=1.,tilt=0.):
    with b.at((0,y,z),(tilt,0,0),k): b.loft([((0,0,.02),.22,.22),((0,.3,.08),.31,.34),((0,.6,.12),.30,.36),((0,.87,.08),.18,.24),((0,1.,-.02),.02,.02)],'cliff','d8d0c0',9);b.box((0,.37,.40),(.30,.36,.12),'glassdark','101010',.05)
def statues():
    """the rest of the procession: one on its knees, one with a sword, one that lost its head, one that holds the lantern up"""
    ck=dict(layer='cliff',tint='d8d0c0')
    b=B(231);b.solid=True;plinth(b,2.6) # kneeling
    b.loft([((0,1.2,-.1),.86,.95),((0,1.75,-.05),.78,.90),((0,2.4,0),.52,.55),((0,3.1,.12),.46,.40),((0,3.45,.18),.42,.32),((0,3.62,.2),.22,.22)],n=12,**ck);[b.loft([((np.cos(a)*x,y,np.sin(a)*z_-.05),.07,.07) for y,x,z_ in((1.2,.86,.95),(1.8,.78,.9),(2.4,.52,.55),(3.1,.46,.42))],'cliff','c0b8a8',4) for a in np.arange(9)*.7];hood(b,3.45,.2,1.,22)
    for s in(-1,1): b.loft([((s*.46,3.3,.2),.17,.17),((s*.55,2.7,.62),.19,.19),((s*.18,2.5,1.08),.13,.14)],'cliff','d0c8b8',7)
    b.box((0,2.35,1.15),(.26,.34,.26),'paint','ffc878',.03,emit=2.4);[b.box((0,2.35+q*.21,1.15),(.36,.06,.36),'gold','a08050',.02) for q in(-1,1)];b.mark('lantern',(0,2.4,1.4));b.solid=False;b.save('mourner_b',2.,18)
    b=B(232);b.solid=True;plinth(b) # the knight
    b.loft([((0,1.2,0),.70,.52),((0,2.3,0),.56,.42),((0,3.2,0),.46,.36),((0,3.6,.02),.56,.40),((0,4.1,0),.60,.36),((0,4.35,0),.26,.24)],n=10,smooth=False,**ck);b.lathe([(.24,4.3),(.34,4.5),(.34,4.95),(.24,5.2),(.04,5.36)],'cliff','d8d0c0',8,smooth=False);b.box((0,4.76,.32),(.44,.07,.08),'glassdark','101010');b.loft([((0,5.2,.05),.05,.12),((0,5.65,-.1),.06,.30),((0,5.5,-.5),.03,.1)],'cliff','c8c0b0',6)
    for s in(-1,1): b.rock((s*.62,4.12,0),(.34,.28,.36),'cliff','d0c8b8',2,.05,2,3);b.loft([((s*.66,4.,.02),.17,.17),((s*.70,3.45,.26),.17,.17),((s*.12,3.05,.62),.12,.12)],'cliff','d0c8b8',6);b.box((s*.27,1.75,.42),(.34,1.2,.16),'cliff','c8c0b0',.05)
    b.box((0,2.1,.66),(.24,2.0,.07),'cliff','c8c0b0',.03);b.box((0,3.1,.66),(1.05,.13,.15),'cliff','c8c0b0',.03);b.cyl((0,3.1,.66),(0,3.62,.66),.07,.07,'cliff','c8c0b0',6);b.rock((0,3.7,.66),(.13,.13,.13),'cliff','c8c0b0',1,0,2,3);b.poly([(-.62,4.2,-.3),(.62,4.2,-.3),(.86,1.2,-.72),(-.86,1.2,-.72),(0,1.2,-.95),(0,4.2,-.42)],[(0,5,4,3),(5,1,2,4),(3,4,5,0),(4,2,1,5)],'cliff','b8b0a0',orient=False);b.solid=False;b.save('mourner_c',2.,18)
    b=B(233);b.solid=True;plinth(b) # broken at the waist; the rest lies where it fell
    b.loft([((0,1.2,0),.72,.66),((0,1.5,0),.66,.60),((0,2.4,.03),.52,.50),((.05,2.95,.06),.49,.45),((.10,3.05,.1),.30,.28)],n=12,**ck);[b.loft([((np.cos(a)*x,y,np.sin(a)*z_),.075,.075) for y,x,z_ in((1.2,.72,.66),(1.5,.66,.6),(2.4,.52,.5),(2.85,.49,.45))],'cliff','c0b8a8',4) for a in np.arange(9)*.7+.2]
    with b.at((1.7,.30,1.1),(74,35,18)): b.loft([((0,-.7,0),.47,.42),((0,0,0),.50,.38),((0,.5,0),.42,.34),((0,.72,0),.2,.2)],n=12,**ck);hood(b,.55,0)
    rubble(b,(.6,0,1.2),1.9,9,.14,.42);[b.card((np.cos(a)*1.15,0,np.sin(a)*1.15),(np.cos(a)*.4,1,np.sin(a)*.4),(-np.sin(a),0,np.cos(a)),.7,.7,'fern',hexc('66743e')*(.7+.1*(i%5)),(0,1,0),.9,.3,.4,2) for i,a in enumerate(np.arange(11)*.57)];b.solid=False;b.save('mourner_d',2.,18)
    b=B(234);b.solid=True;plinth(b) # the light held high
    R=[(1.2,.70,.64),(1.5,.64,.58),(2.4,.50,.48),(3.3,.45,.41),(3.9,.52,.38),(4.25,.42,.34),(4.45,.24,.24)];b.loft([((0,y,0),x,z_) for y,x,z_ in R],n=12,**ck);[b.loft([((np.cos(a)*x,y,np.sin(a)*z_),.075,.075) for y,x,z_ in R[:4]],'cliff','c0b8a8',4) for a in np.arange(9)*.7+.2];hood(b,4.25,.02,1.,-10)
    b.loft([((.46,3.95,.05),.18,.18),((.74,4.5,.28),.19,.19),((.62,5.25,.42),.13,.13)],'cliff','d0c8b8',7);b.loft([((-.46,3.95,.05),.17,.17),((-.60,3.3,.2),.19,.19),((-.36,2.9,.52),.12,.13)],'cliff','d0c8b8',7);b.box((.62,5.55,.42),(.3,.4,.3),'paint','ffc878',.03,emit=2.4);[b.box((.62,5.55+q*.25,.42),(.42,.07,.42),'gold','a08050',.02) for q in(-1,1)];b.mark('lantern',(.62,5.6,.8));b.cyl((-.36,1.2,.62),(-.36,4.2,.56),.05,.05,'cliff','c0b8a8',5);b.solid=False;b.save('mourner_e',2.,18)
def wayshrines():
    b=B(235) # a niche under a little roof, the broken ring inside it
    with b.collide(): b.box((0,.15,0),(2.1,.7,1.5),'rubble','d0c8b8',.08);b.box((0,1.5,-.30),(1.7,2.2,.6),'rubble','d8d0c0');[b.box((s*.68,1.5,.18),(.34,2.2,.5),ST,'d8d0c0',.04) for s in(-1,1)]
    b.poly([(sx*1.15,2.6,z) for sx in(-1,1) for z in(-.75,.75)]+[(0,3.5,z) for z in(-.75,.75)],[(0,4,5,1),(2,3,5,4),(0,2,4),(1,3,5),(0,1,3,2)],'shingle','a8a098');ringmark(b,(0,1.75,.06),.42,.06,'e8c070',emit=.5);[candle(b,(-.4+.2*i,.5,.45+.06*(i%2)),.12+.05*(i%3)) for i in range(5)];b.mark('lantern',(0,1.5,.8));b.box((0,.56,.42),(1.1,.10,.5),ST,'e0d8c8',.02);b.save('wayshrine_b',1.4,18)
    b=B(236) # a cairn, a leaning lantern post, ribbons
    with b.collide(): [b.rock((.1*np.sin(i*2.),.15+.34*i,.1*np.cos(i*2.3)),(.95-.13*i,.28,.85-.12*i),'mossrock' if i<3 else 'cliff','d8d0c0',1,.2,4,4) for i in range(6)]
    b.loft([((.85,-.2,.1),.10,.10),((1.05,2.0,.14),.08,.08),((1.0,3.1,.15),.07,.07)],WD_,'6a5846',6);b.loft([((1.02,2.95,.15),.05,.05),((.3,3.15,.2),.04,.04)],WD_,'6a5846',5);b.cyl((.36,3.12,.2),(.36,2.8,.2),.012,.012,'brushed','4a464c',3);b.lathe([(.12,0),(.17,.06),(.17,.34),(.05,.46)],'brushed','4a464c',6,(.36,2.34,.2),smooth=False);b.box((.36,2.54,.2),(.2,.22,.2),'paint','ffc060',.02,emit=2.6);b.mark('lantern',(.36,2.5,.6))
    for i in range(6): a=i*1.05;b.card((np.cos(a)*.28,2.0-.12*(i%2),np.sin(a)*.28),(.2*np.cos(a),-1,.2*np.sin(a)),(-np.sin(a),0,np.cos(a)),.16,.9,'vine',['c8483c','e8d8b0','3c6a8a'][i%3],(np.cos(a),.3,np.sin(a)),1.,.7,0,2)
    b.save('wayshrine_c',1.4,18)
WD_='planks'
def wayshrine():
    b=B(210)
    with b.collide(): b.box((0,.1,0),(1.9,.8,1.9),ST,'c0b8a8',.1);b.box((0,.7,0),(1.35,.6,1.35),ST,'d0c8b8',.07);b.box((0,1.75,0),(.62,1.7,.62),ST,'d8d0c0',.05,taper=.86)
    b.box((0,2.68,0),(.95,.18,.95),ST,'dcd4c4',.04);[b.box((sx*.32,3.12,sz*.32),(.13,.75,.13),ST,'d0c8b8',.02) for sx in(-1,1) for sz in(-1,1)];b.box((0,3.56,0),(1.05,.16,1.05),ST,'dcd4c4',.04);b.box((0,3.86,0),(.8,.5,.8),'slate','c0c0c0',.03,taper=.12)
    b.loft([((0,2.8,0),.12,.12),((0,2.98,0),.17,.17),((0,3.3,0),.02,.02)],'paint','ffc060',7,emit=2.6);b.mark('lantern',(0,3.1,.6));[candle(b,(.75*np.cos(i*1.1),.5,.75*np.sin(i*1.1)),.1+.05*(i%3)) for i in range(4)];b.save('wayshrine',1.4,18)
def drywall():
    for nm,sd,br in(('drywall',211,0),('drywall_b',212,1)):
        b=B(sd);r=b.r;prof=lambda x:1.05 if not br else max(.25,1.05-1.0*np.exp(-((x-.6)/1.0)**2)-.1*np.sin(x*3))
        for row in range(4):
            x=-2.55+.25*(row%2)
            while x<2.5:
                w=.42+.5*r.random();y=.02+row*.30
                if y+.2<prof(x+w/2): 
                    with b.at((x+w/2,y+.1,r.normal()*.05),(r.normal()*4,r.normal()*6,r.normal()*4)): b.box((0,0,0),(w*.97,.33,.62-.07*row+r.normal()*.05),MR if (row+int(x*3))%4==0 else ST,W[r.integers(4)],.06)
                x+=w
        if br: rubble(b,(.6,0,.9),1.0,7,.2,.45)
        b.colbox((0,.5,0),(5.,1.05,.6)) if not br else [b.colbox((s*1.7,.4,0),(1.5,.9,.6)) for s in(-1,1)]
        b.save(nm,1.2,14)
def bluff():
    """jointed bedrock: vertical joints split the mass into columns, uneven beds split those into blocks, and every block has weathered back by its own amount"""
    for nm,sd,R,hh in(('bluff_a',213,8.5,9.5),('bluff_b',214,13.,15.5),('bluff_c',215,4.6,4.6),('bluff_red',216,12.,21.),('bluff_red_b',217,9.,12.)):
        red='red' in nm;RK='redrock' if red else 'cliff';b=B(sd);r=b.r;nb=dict(bluff_a=11,bluff_b=14,bluff_c=8,bluff_red=17,bluff_red_b=13)[nm];g=r.uniform(.45,1.7,nb);J=np.r_[0,np.cumsum(g/g.sum()*2*np.pi)];T=[];BL=[]
        for k in range(nb):
            for u in(.03,.36,.68,.97): T.append(J[k]+(J[k+1]-J[k])*u);BL.append(k)
        T=np.array(T);BL=np.array(BL);m=len(T);ph=r.random(6)*6.28;base=1+.20*np.sin(2*T+ph[0])+.13*np.sin(3*T+ph[1])+.05*r.normal(size=m);mid=(J[:-1]+J[1:])/2
        beds=[];y=-4.
        while y<hh: q=(4. if y<0 else (.5+2.9*r.random()**1.6)*(.55 if hh<6 else 1.));beds.append((y,min(y+q,hh+.6)));y+=q
        crown=hh*np.clip(.62+.42*np.cos(mid-2.77)+.17*r.normal(size=nb),.22,1.05);rec=np.zeros(nb);P=lambda rad:np.stack([np.cos(T)*rad*1.18,np.sin(T)*rad*.84],1);tl=lambda q:q[:,0]*-.075+q[:,1]*.05;prev=None;wob=r.normal(size=(len(beds)+1,m))
        def quad(A,ya,C_,yc,lay,tint,up=False,only=None):
            for i in range(m):
                j=(i+1)%m;q=np.array([(A[i,0],ya[i],A[i,1]),(A[j,0],ya[j],A[j,1]),(C_[j,0],yc[j],C_[j,1]),(C_[i,0],yc[i],C_[i,1])]);nn=np.cross(q[1]-q[0],q[2]-q[0])
                if np.linalg.norm(nn)<1e-4: nn=np.cross(q[2]-q[0],q[3]-q[0])
                q=q[::-1] if (nn[1]<0 if up else nn@(q.mean(0)*[1,0,1])<0) else q;b.tri([[q[0],q[1],q[2]],[q[0],q[2],q[3]]],None,None,lay,tint[i])
        with b.collide():
            for k,(y0,y1) in enumerate(beds):
                live=crown>y0+.2;rec=rec+np.where(live,(r.random(nb)**2.2)*.13,0);rec=np.maximum(rec,0);rad=np.where(live,1-rec,np.clip(.50-.05*(y0-crown),.16,.5))[BL];rad=R*base*rad*(1-.012*np.maximum(y0,0)/hh*3)+wob[k]*.022*R**.7;rad=rad if prev is None else np.minimum(rad,pr);lo=P(rad);pr=rad*(1-.03*r.random(m));hi=P(pr);ya=y0+tl(lo)*(y0>0);yb=y1+tl(hi)+wob[k+1]*.05
                tt=[hexc(['f0e0d0','ffece0','dcbcac','ffe8d4','cca898'][int(abs(y0)*1.7)%5] if red else W[(BL[i]+k)%4])*(((.93+.09*((BL[i]*7+k*5)%9)/9)) if red else (.82+.22*((BL[i]*7+k*5)%9)/9)) for i in range(m)]
                if prev is not None: quad(prev[0],prev[1],lo,ya*0+prev[1]*.5+ya*.5,'redrock' if red else MR,[hexc('d8c0b0' if red else 'b4b4a0')]*m,True);ya=ya*.5+prev[1]*.5
                quad(lo,ya,hi,yb,RK,tt);prev=(hi,yb)
            c0=np.tile(prev[0].mean(0),(m,1));quad(prev[0],prev[1],c0,np.full(m,prev[1].mean()+.2),'redrock' if red else MR,[hexc('d8c0b0' if red else 'b4b4a0')]*m,True)
            for i in range(10 if R>6 else 5): a=2.77+r.normal()*.8;q=R*(1.10+.45*r.random());b.rock((np.cos(a)*q*1.18,-.1,np.sin(a)*q*.84),tuple(R**.6*(.28+.42*r.random(3))),RK if red or i%2==0 else MR,'e0c8b8' if red else W[i%4],1,.3,.5,6)
        for i in range(0 if red else 12): a=r.random()*6.28;q=R*(1.02+.2*r.random());t=i*2.4;b.card((np.cos(a)*q*1.18,0,np.sin(a)*q*.84),(np.cos(t)*.4,1,np.sin(t)*.4),(-np.sin(t),0,np.cos(t)),.8,.9,'fern','7c8048',(0,1,0),.85,.3,.6,2)
        __import__('nature').wear(b,.17*R**.62,1.15*R**.52,sd,.62*R**.52);b.midv=b.farv;b.farv=coarse(b,.17*R+.6,'midv');b.save(nm,4.,14)
def rampart():
    """a bay of the king's causeway: battered retaining wall, buttress, blind arch, parapet. Top is road level; it goes down 34 m"""
    for nm,sd in(('rampart',220),('rampart_b',221)):
        b=B(sd);r=b.r;w=10.
        with b.collide():
            for k,(y0,y1,z0,z1) in enumerate(((-34,-22,-.2,-1.6),(-22,-11,-.9,-2.0),(-11,-.4,-1.4,-2.2))): # each stage steps back; +z faces out
                b.poly([(x,y,z) for x in(-w/2-.02,w/2+.02) for y,z in((y0,-6.),(y0,z0+2.4),(y1,z1+2.4),(y1,-6.))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,1,2,3),(4,5,6,7)],ST,W[(k+sd)%4]);b.box((0,y1,z1+1.9),(w+.04,.55,1.6),ST,'dcd6c8',.06)
            b.box((0,-.1,-1.6),(w+.04,.9,4.),ST,'d8d0c0',.05)
            if nm=='rampart':
                b.poly([(sx*x,y,z) for sx in(-1,1) for x,y,z in((1.25,-34,.5),(1.25,-34,4.6),(.95,-3.4,1.9),(.95,-3.4,-.5))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,1,2,3),(4,5,6,7)],ST,W[2]);b.box((0,-3.1,.9),(2.5,.6,2.9),ST,'dcd6c8',.06);b.box((0,-2.0,.7),(1.8,1.7,2.),ST,W[1],.08,taper=.6)
                for i in range(6): x=-4.6+i*1.85;b.box((x,.85,.15),(1.12,1.1,.62),ST,W[i%4],.06)
            else:
                [b.box((-4.5+i*1.8,.55+.25*r.random(),.15),(1.75,.5+.7*(r.random()>.4),.62),ST,W[i%4],.07) for i in range(6) if i!=3]
                archtrim(b,(0,-20,1.35),4.6,8.,.34);b.box((0,-16.6,.95),(4.0,6.6,.5),ST,'6c675e')
            for i in range(7): x=-4+i*1.3;b.card((x,-1.4-3*r.random(),1.0),(0,-1,.05),(1,0,0),1.5,2.5+3.5*r.random(),'vine',hexc('5c6434')*(.7+.5*r.random()),(0,.3,1),.9,.4,0,3)
        b.save(nm,3.,14,split=6.)
def ramparts():
    """more bays of the causeway, same size and the same job: a drain, a timber gallery, a breach, a watch turret"""
    for nm,sd in(('rampart_c',222),('rampart_d',223),('rampart_e',224),('rampart_f',225)):
        b=B(sd);r=b.r;w=10.;K=nm[-1];M=['rubble',ST,'rubble',ST][sd-222];T=['d8ccbc',W[1],'ccc0ae',W[2]][sd-222]
        with b.collide():
            for k,(y0,y1,z0,z1) in enumerate(((-34,-22,-.2,-1.6),(-22,-11,-.9,-2.0),(-11,-.4,-1.4,-2.2))):
                b.poly([(x,y,z) for x in(-w/2-.02,w/2+.02) for y,z in((y0,-6.),(y0,z0+2.4),(y1,z1+2.4),(y1,-6.))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,1,2,3),(4,5,6,7)],M if k else ST,T);b.box((0,y1,z1+1.9),(w+.04,.55,1.6),ST,'dcd6c8',.06)
            b.box((0,-.1,-1.6),(w+.04,.9,4.),ST,'d8d0c0',.05)
            if K=='c': # a drain: arch, iron bars, and centuries of what has run out of it
                b.box((0,-5.6,.55),(3.0,3.4,.5),'glassdark','14120f');b.loft([((np.cos(a)*1.75,-5.3+np.sin(a)*1.9,.72),.32,.34) for a in np.linspace(0,np.pi,10)],ST,'e0d8c8',4,smooth=False,phase=.785);[b.box((s*1.75,-6.4,.72),(.6,2.2,.7),ST,'e0d8c8',.05) for s in(-1,1)];b.box((0,-7.5,1.),(4.6,.5,1.6),ST,'d0c8b8',.06);[b.box((-1.2+.4*i,-5.6,.86),(.09,3.2,.09),'brushed','5a4438') for i in range(7)];b.box((0,-14.5,1.02),(1.9,13.,.10),MR,'8a8a70')
                [b.box((-4.6+i*1.85,.85,.15),(1.12,1.1,.62),ST,W[i%4],.06) for i in range(6)]
            if K=='d': # the masons never finished this one; carpenters did
                TM='6a4630';[b.box((x,.9,.35),(.24,2.6,.24),WD_,TM) for x in(-4.8,-2.4,0,2.4,4.8)];b.box((0,.5,.42),(w,1.1,.12),WD_,'8a6446');b.box((0,2.2,.35),(w,.2,.24),WD_,TM);b.box((0,-.05,.9),(w,.16,2.2),WD_,'8a6446');[b.loft([((x,-3.6,.4),.15,.15),((x,-.2,1.8),.15,.15)],WD_,TM,4,smooth=False) for x in(-4.,-1.4,1.4,4.)]
                b.poly([(x,y,z) for x in(-w/2-.1,w/2+.1) for y,z in((2.3,1.2),(2.9,-1.4),(2.45,1.2),(3.05,-1.4))],[(0,1,5,4),(2,3,7,6),(0,4,6,2),(1,3,7,5)],'shingle','b0a08c');[b.box((x,1.4,-1.2),(.22,3.,.22),WD_,TM) for x in(-4.8,0,4.8)]
            if K=='e': # the parapet went, and took a bite of the wall with it
                b.box((-3.9,.8,.15),(2.1,1.1,.62),ST,W[0],.07);b.box((4.2,.6,.15),(1.5,.7,.62),ST,W[1],.07);b.box((0,-2.4,.55),(4.8,3.6,.4),'dirt','a08c74');[b.box((-2.6+r.random()*5.2,-.6-3.4*r.random(),.55+.3*r.random()),(.8+.5*r.random(),.55,.6),ST,W[r.integers(4)],.05) for i in range(10)];b.box((0,-4.6,.75),(6.4,.9,.5),BRK,'c8a898');[b.loft([((x,-9.,1.9),.13,.13),((x*.9,.4,.7),.13,.13)],WD_,'6a4630',4,smooth=False) for x in(-2.4,0,2.4)];b.box((0,.35,.5),(7.6,.16,.14),WD_,'a07048');b.box((0,.95,.5),(7.6,.16,.14),WD_,'a07048');[b.box((x,.5,.45),(.16,1.5,.16),WD_,'6a4630') for x in(-3.4,0,3.4)]
            if K=='f': # a round turret with a lamp on it
                b.lathe([(3.1,-34),(2.5,-11),(2.35,-3.4),(2.9,-2.),(2.9,.35)],ST,W[2],12,(0,0,.4),smooth=False);[b.box((np.cos(a)*2.65,.85,.4+np.sin(a)*2.65),(.95,1.1,.95),ST,W[i%4],.06) for i,a in enumerate(np.linspace(-.1,np.pi+.1,6))];b.lathe([(.5,.3),(.36,.7),(.30,2.0),(.6,2.3),(.6,2.5)],ST,'dcd6c8',8,(0,0,1.),smooth=False);b.flame((0,2.5,1.),.6,1.1);b.mark('warm',(0,3.,1.));[b.box((s*4.2,.85,.15),(1.12,1.1,.62),ST,W[1],.06) for s in(-1,1)];[b.box((0,y,3.0),(.34,1.6,.2),'glassdark','201c20') for y in(-5,-13)]
        for i in range(9 if K!='d' else 4): x=-4.4+i*1.05;b.card((x,(-1.4 if K!='c' else -8)-4*r.random(),1.05),(0,-1,.05),(1,0,0),1.5,2.5+4.*r.random(),'vine',hexc('5c6434')*(.7+.5*r.random()),(0,.3,1),.9,.4,0,3)
        b.save(nm,3.,14,split=6.)
def battlefield():
    b=B(216);r=b.r
    for i in range(15):
        a=i*2.4;q=.7*i**.62;p=np.array([np.cos(a)*q,-.2,np.sin(a)*q]);d=norm(np.array([r.normal()*.28,1,r.normal()*.28]));t=i%5
        if t<3: L_=2.3+.9*r.random();b.cyl(p,p+d*L_,.03,.025,'planks','6a5846',5);b.loft([(p+d*L_,.05,.05),(p+d*(L_+.18),.085,.02),(p+d*(L_+.55),.004,.004)],'brushed','8a8278',4)
        elif t==3: b.loft([(p+d*.0,.055,.018),(p+d*.95,.06,.018)],'brushed','908880',4);b.cyl(p+d*.95+[-.22,0,0],p+d*.95+[.22,0,0],.03,.03,'gold','80705a',5);b.cyl(p+d*.95,p+d*1.22,.026,.03,'leather','4a3a2c',5)
        else:
            with b.at((p[0],.25,p[2]),(58+r.random()*30,r.random()*360,0)): b.lathe([(.52,0),(.46,.07),(.12,.12),(.02,.2)],'planks','7a3a30',9);b.lathe([(.56,-.01),(.56,.04),(.5,.05)],'brushed','8a8278',9,cap=False)
    for x,z,h,c in((.4,.2,5.2,'5a2a28'),(-3.1,1.6,4.1,'5a2a28')):
        b.cyl((x,-.3,z),(x+.35,h,z+.2),.055,.045,'planks','5a4a3a',6);P=[(x+.35,h-.2,z+.2),(x+.35,h-1.5,z+.2)];n=6;V=[];F=[]
        for i in range(n+1):
            u=i/n;zz=.22*np.sin(u*5);V+=[(x+.35+u*1.7,h-.25-.12*u+.05*np.sin(u*7),z+.2+zz),(x+.33+u*1.7,h-1.75+(.0 if i%2 else .45)+.25*u,z+.2+zz*1.4)]
        for s in(0,1): b.poly(V,[(2*i,2*i+2,2*i+3,2*i+1)[::(1,-1)[s]] for i in range(n)],'fabric',c,orient=False)
    b.save('battlefield',1.,14)
def greatsword():
    b=B(217)
    with b.at((0,-1.4,0),(5,0,9)),b.collide():
        b.loft([((0,0,0),1.15,.26),((0,9.6,0),1.05,.24)],'cliff','b8b0a4',4,smooth=False);b.loft([((0,1.4,.0),.22,.33),((0,9.3,0),.20,.31)],'ring','e8c888',4,smooth=False)
        b.box((0,10.1,0),(6.2,.9,.9),'cliff','a89c8c',.12);[b.box((s*3.1,10.1,0),(.9,1.5,1.2),'gold','8a7a58',.12) for s in(-1,1)];b.lathe([(.36,10.5),(.42,11.6),(.32,12.6),(.40,13.8)],'leather','5a4638',9);b.rock((0,14.5,0),(.75,.75,.75),'gold','8a7a58',2,.05,3,4)
    with b.collide(): b.rock((0,-.2,0),(3.2,1.5,2.8),MR,'c0bcb0',2,.25,.4,7);rubble(b,(1,0,1),4,12,.5,1.4,'cliff')
    b.save('greatsword',3.,16,split=2.5)
def colossus():
    """a kneeling king, thirty metres of him, both hands on a sunken sword; one shoulder has slid into the grass"""
    b=B(218);r=b.r;C='castle';K='d2c8b6';Ln=lambda *q,n=12,t=K,l=C,sm=True: b.loft([((x,y,z),a,c) for x,y,z,a,c in q],l,t,n,smooth=sm)
    with b.collide():
        b.box((0,-2.2,0),(21,6,18),ST,'b8b0a0',.4);b.box((0,1.4,-.4),(17.5,1.6,15),ST,'ccc4b4',.25)
        Ln((0,2,-2.6,6.6,5.6),(0,5,-2.8,5.8,5.0),(0,9,-2.4,4.6,4.0),(0,12.5,-1.7,4.0,3.2),(0,15.5,-1.0,4.3,3.0),(0,18.2,-.5,4.7,2.7),(0,19.8,-.2,3.0,2.1),(0,20.8,.2,1.5,1.4),n=16)
        for s,kn in((-1,1),(1,0)): # one knee raised, one down
            if kn: Ln((s*2.4,6.0,0,2.2,2.1),(s*3.1,8.2,3.6,2.0,1.9),(s*3.2,8.6,6.2,1.8,1.9),(s*3.2,5.5,6.9,1.5,1.5),(s*3.2,2.4,6.7,1.45,1.6),n=10);b.box((s*3.2,2.7,8.0),(2.6,1.3,4.4),C,K,.3)
            else: Ln((s*2.4,5.6,0,2.2,2.2),(s*3.6,3.9,3.6,2.1,1.9),(s*3.8,3.2,6.6,1.9,1.5),n=10)
        for i in range(15): # cloak folds
            a=np.pi*(.06+.88*i/14)+np.pi;c,s=np.cos(a),np.sin(a);Ln((c*3.4,18.0,s*2.2-.4,.55,.55),(c*4.6,12,s*3.8-1.6,.62,.62),(c*6.4,6,s*5.6-2.4,.8,.8),(c*(7.6+.5*(i%2)),2.0,s*7.0-2.6,.95,.95),n=6,t='b0a692')
        Ln((-4.6,18.4,-.2,1.7,1.7),(-5.8,15.4,1.6,1.45,1.45),(-5.2,12.8,4.2,1.25,1.25),(-2.2,12.9,7.2,1.0,1.0),(-.5,13.3,8.2,.95,.95),n=9);Ln((3.6,18.2,.2,1.5,1.5),(4.9,16.0,2.6,1.3,1.3),(3.6,14.3,5.8,1.1,1.1),(1.0,14.0,7.8,.95,.95),n=9)
        for k in range(4): b.lathe([(2.2-.3*k,0),(2.35-.3*k,.55)],C,'c8beac',12,(-4.7,18.2+.5*k,-.2),smooth=False)
        # bowed head: hood of mail, closed helm, broken crown
        Ln((0,20.2,.2,1.6,1.6),(0,21.4,.8,1.75,1.9),(0,22.8,1.4,1.75,1.95),(0,24.2,1.3,1.35,1.5),(0,24.9,1.0,.5,.6),n=12,t='c8beac');b.box((0,22.3,2.75),(1.9,2.2,1.1),C,'b8ae9c',.3,taper=.85);b.box((0,22.75,3.32),(1.5,.24,.16),'glassdark','080808');b.box((0,22.0,3.34),(.22,1.5,.2),C,'d0c6b4',.05)
        for i in range(9):
            a=i*.698
            if i in(2,3): continue
            with b.at((np.cos(a)*1.72,24.1,1.2+np.sin(a)*1.85),(0,-np.degrees(a),-9)): b.box((0,.5,0),(.3,1.7+.7*(i%2),.75),'ring','e8d8b0',.05,taper=.45)
        # sword
        b.loft([((0,-1,8.6),1.0,.30),((0,11.8,8.6),1.0,.30)],'cliff','b4aca0',4,smooth=False);b.loft([((0,2,8.6),.2,.36),((0,11.5,8.6),.2,.36)],'ring','e8c888',4,smooth=False);b.box((0,12.1,8.6),(6.6,.8,.95),'cliff','a89c8c',.12);b.cyl((0,12.4,8.6),(0,15.4,8.6),.36,.36,'leather','5a4638',9);b.rock((0,16.1,8.6),(.8,.8,.8),'gold','8a7a58',2,.05,3,4)
        # what has fallen
        with b.at((10.5,.6,5.5),(20,40,62)): b.loft([((0,0,0),1.8,1.8),((0,2.6,0),1.7,1.7),((0,5.2,.6),1.2,1.2)],C,K,9)
        rubble(b,(10,-.6,3),6,26,.7,2.4,C);rubble(b,(-9,-.6,7),5,14,.6,1.8,C)
    for i in range(12): a=.2+i*.24;q=9.2;candle(b,(np.cos(a)*q*.72,2.22,np.sin(a)*q*.75),.3)
    for i in range(44):
        a=r.random()*6.28;y=2+r.random()*15;q=(6.8 if y<6 else 4.9 if y<14 else 4.4);p=np.array([np.cos(a)*q,y,np.sin(a)*q*.82-1.6])
        if p[2]>1: continue
        b.card(p,(0,-1,0),(-np.sin(a),0,np.cos(a)),1.3,2.2+3*r.random(),'vine',hexc('70783c')*(.7+.5*r.random()),(np.cos(a),.3,np.sin(a)),.9,.4,0,3)
    b.mark('fire',(0,2.9,10.4));b.lathe([(.5,1.4),(.4,2.0),(.9,2.5),(1.0,2.8)],'brushed','4a4238',10,(0,0,10.4));b.rock((0,2.72,10.4),(.8,.15,.8),'paint','ff6a20',1,.3,3,3,emit=1.4);b.flame((0,2.62,10.4),1.4,2.4)
    b.save('colossus',5.,16,split=3.4)
def sleeper():
    """a drowned colossus standing asleep in the lake, water to his lower lip, one hand still reaching for the ring. Water is y=0; he faces +z"""
    b=B(311);r=b.r;K=11.;MT='bcbcaa'
    def stain(T,col): # x across, y chin to crown, z out. Wet and dark at the waterline, green where rain sits, two dark tracks under the eyes
        c=T.mean(1);n=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]));fl=smooth(.30,.80,n[:,1])*.7;wl=smooth(13.6,9.8,c[:,1]);tr=np.exp(-((np.abs(c[:,0])-4.7-.35*np.sin(c[:,1]*.9))/.75)**2)*smooth(22.6,21.2,c[:,1])*smooth(11,15,c[:,1])
        return (col*(1-.58*wl-.38*tr*(1-wl))[:,None])*(1-fl[:,None])+fl[:,None]*np.array(hexc('7c8c58'))*(1-.45*wl)[:,None]
    with b.collide():
        with b.at((0,-9.6,0),(-17,0,0)):
            visage(b,K,3,MR,MT,2,.8,stain,1.36)
            b.loft([((0,-8,-6),7.5,7),((0,1,-4.5),10.4,9.4),((0,8,-3.2),14.8,12.6),((0,20,-2.8),16.4,14.6),((0,31,-2.8),16.1,14.2),((0,37.4,-2.8),15.,13.4),((0,40.2,-2.4),13.6,11.8),((0,40.5,-2.4),2,2)],MR,'9c9c86',22,smooth=False)
            for i in range(11): # a circlet of blades, most of them snapped
                a=(-200+22*i)*np.pi/180 if 0 else (12+i*15.6)*np.pi/180;L_=[3.,7.5,2.6,9.,10.5,13.,3.4,9.8,2.6,6.8,2.4][i];q=np.array([np.cos(a)*12.6,35.6,np.sin(a)*13.-1.]);d=norm(np.array([np.cos(a)*.30,1.,np.sin(a)*.22]))
                b.loft([(q-d*2.4,1.35,.95),(q+d*L_*.35,1.2,.75),(q+d*L_*.8,.72,.45)]+([(q+d*L_,.10,.10)] if L_>5 else [(q+d*(L_*.8+.3)+r.normal(size=3)*.2,.5,.3)]),MR,'b0b098',6,smooth=False)
            Rh=33.;CY=26. # the halo he was carved with, broken high on his right
            for a0,a1 in((-62,112),(133,150),(156,242)):
                n=max(3,int((a1-a0)/7));A=np.radians(np.linspace(a0,a1,n));b.loft([((np.cos(a)*Rh,CY+np.sin(a)*Rh,-12.),1.7,2.0) for a in A],MR,'c0bca6',6,smooth=False);b.loft([((np.cos(a)*(Rh-2.5),CY+np.sin(a)*(Rh-2.5),-11.3),.45,.5) for a in A],'gold','94845a',5,smooth=False)
            for q in range(-1,13):
                a=np.radians(q*16-6);g=Rh+5.5+(q%2)*3.4
                if q not in(8,): b.loft([((np.cos(a)*(Rh+1.4),CY+np.sin(a)*(Rh+1.4),-12.),1.15,1.35),((np.cos(a)*g,CY+np.sin(a)*g,-12.),.10,.12)],MR,'aca892',4,smooth=False)
            for q in(-1,0,1): b.loft([((q*11,CY+(1-abs(q))*11+q*q*2,-9),1.3,1.3),((q*Rh*.98,CY+(1-abs(q))*Rh*.98+q*q*4,-12),1.1,1.1)],MR,'94947e',6,smooth=False) # struts from the skull
            for i in range(26): # what has seeded itself along the band of the crown
                u=-.92+1.84*(i+r.random()*.8)/26;x=u*14.2;z=14.2*np.sqrt(max(0,1-abs(u*.97)**2.6))+1.;b.card((x,31.4+.3*r.random(),z),(0,1 if i%3 else -1,.35),(1,0,-u),1.5+.9*r.random(),1.3+1.2*r.random(),'broad' if i%3 else 'vine',hexc('88985c')*(.7+.4*r.random()),None,.8,.6)
        b.loft([((-37,-3.4,34),1.9,1.4),((-32,.1,38.5),1.9,1.4),((-26,.7,41),1.8,1.3),((-20,-2.2,42.5),1.6,1.2)],MR,'9c9c84',6,smooth=False);b.loft([((-32.4,.2,37.4),.36,.42),((-26,.8,39.8),.36,.42)],'gold','94845a',5,smooth=False) # the missing piece, where it fell
        for c,z,t in(((25,-8.6,1),(12,10.2,11),'98a07c'),((31,-9.2,13),(10,9.9,10),'a0a484'),((15,-9.3,27),(6,10.2,6),'98a07c'),((-14,-9.3,28),(6,10.2,6),'90987a'),((-26,-9.4,-3),(12,10.1,11),'90987a')): b.rock(c,z,MR,t,3,.10,.6,5,smooth=False) # shoulders, just awash
        with b.at((-41,0,17),(0,14,0)): # the hand
            b.loft([((5,-17,-5),3.8,3.4),((2.6,-8,-2.4),3.3,3.),((.6,0,-.4),2.75,2.4),((0,4.2,0),2.4,1.9)],MR,'8c9078',11,smooth=False)
            for q in(0,1): b.loft([((0,2.2+q*1.3-.12,0),2.95-q*.2,2.5-q*.2),((0,2.2+q*1.3+.5,0),2.95-q*.2,2.5-q*.2)],MR,'a8a48c',11,smooth=False)
            b.loft([((0,3.6,0),2.4,1.8),((.1,6.,.05),3.2,1.75),((.2,8.4,.2),4.0,1.7),((.2,10.6,.55),4.1,1.45),((.1,11.5,.75),3.8,1.2)],MR,'a4a68c',12,smooth=False,sq=.8)
            for i,(x,L_,cu) in enumerate(((-2.95,5.6,.50),(-1.0,7.2,.32),(1.05,7.6,.22),(3.0,6.4,.42))): # fingers, each curling a little less than the last
                p=np.array([x,11.,.7]);t=.10+cu*.3;fan=(x/3.)*.13;g=[(p,1.02,.98)]
                for j,f in enumerate((.42,.32,.26) if i!=3 else (.42,.20)):
                    d=norm(np.array([np.sin(fan),np.cos(t),np.sin(t)]));p=p+d*L_*f;w=(.92,.80,.55)[j];g+=[(p-d*.35,w*1.02,w*.96),(p,w*1.08,w*1.04)];t+=cu
                if i!=3: g.append((p+d*.35,.22,.22))
                b.loft(g,MR,['a8aa90','b0b098','a4a88c','9ca088'][i],8,smooth=False)
            b.loft([((3.0,5.6,.5),1.35,1.2),((5.0,7.4,1.5),1.25,1.15),((5.9,9.4,2.5),1.05,1.0),((5.9,11.2,3.1),.75,.75),((5.8,11.7,3.2),.2,.2)],MR,'a0a288',8,smooth=False)
    for q in(-14,15): # two bowls that nobody admits to lighting
        z=27.5;b.cyl((q,.5,z),(q,1.6,z),.75,.45,MR,'a8a890',8);b.lathe([(.4,0),(1.15,.35),(1.5,.95),(1.35,.95),(1.0,.5),(.05,.45)],'brushed','4a4640',10,(q,1.6,z),smooth=False);b.flame((q,2.1,z),1.9,3.);b.mark('beacon',(q*.8,5.,z+4.))
    for i in range(44): # sedge on the shoulders
        c=((25,1),(31,13),(-26,-3))[i%3];a=r.random()*6.28;q=3.9*r.random()**.6;b.card((c[0]+np.cos(a)*q,1.35-q*.10+.1*r.random(),c[1]+np.sin(a)*q),(r.normal()*.3,1,r.normal()*.3),(np.cos(a*3),0,np.sin(a*3)),.9+.7*r.random(),.7+.6*r.random(),['flower','broad','flower'][i%5%3],hexc('98a868')*(.7+.4*r.random()),None,.8,.6)
    # someone still rows out here: a skiff drawn up on his shoulder
    with b.at((33.5,.25,20.4),(5,28,-6)):
        S_=[(-2.3,.10,.62),(-1.5,.62,.22),(0,.80,.10),(1.4,.66,.20),(2.4,.06,.70)]
        for sg in(-1,1):
            for (z0,w0,y0),(z1,w1,y1) in zip(S_[:-1],S_[1:]): b.poly([(sg*w0*.55,y0-.05,z0),(sg*w1*.55,y1-.05,z1),(sg*w1,.78+y1*.4,z1),(sg*w0,.78+y0*.4,z0)],[(0,1,2,3),(3,2,1,0)],'planks','8a7258',orient=False);b.poly([(0,y0-.05,z0),(0,y1-.05,z1),(sg*w1*.55,y1-.05,z1),(sg*w0*.55,y0-.05,z0)],[(0,1,2,3),(3,2,1,0)],'planks','74604a',orient=False)
        for z in(-.9,.6): b.box((0,.58,z),(1.35,.06,.28),'planks','9a8060',.01)
        b.cyl((-.5,.75,-1.9),(.35,.85,1.9),.035,.035,'planks','a08a68',5);b.cyl((0,.3,2.1),(0,1.9,2.3),.03,.03,'planks','5a4a38',5);b.box((0,1.75,2.55),(.20,.28,.20),'paint','ffc878',.02,emit=2.4);b.mark('lantern',(0,1.75,2.6))
    b.save('sleeper',6.,14,split=8.)
def watch():
    """the Frozen Vigil: knights in plate, twice the height of a man, who were told to stand here and were never told to stop. a: sword grounded, b: spear and tower shield, c: on one knee, d: a plinth whose knight has gone"""
    AR=['8c98a6','a2adb8','76828f'];IC=['a8dcf4','c4ecff','8cc8ec'];ME='brushed'
    ice=lambda c:np.r_[hexc(c)[:2]*.8,1.]
    for nm,sd in(('watch_a',341),('watch_b',342),('watch_c',343),('watch_d',344)):
        b=B(sd);r=b.r
        with b.collide():
            b.lathe([(1.75,-2.6),(1.62,-.05),(1.62,.18),(1.42,.20),(1.42,.52),(.01,.54)],ST,'c8d0dc',10,smooth=False)
            for i in range(5 if nm!='watch_d' else 8): # ice has climbed them from the feet
                a=i*2.4+r.random();q=1.0+.5*r.random();d=norm(np.array([np.cos(a)*.42,1,np.sin(a)*.42]));L_=(.9+1.5*r.random())*(1.35 if nm=='watch_c' else 1.);p=np.array([np.cos(a)*q,.3,np.sin(a)*q]);b.loft([(p-d*.4,.24,.20),(p+d*L_*.45,.20,.17),(p+d*L_,.01,.01)],'glassdark',ice(IC[i%3]),6,smooth=False,emit=.10,phase=a)
            if nm=='watch_d':
                for q in(-1,1): b.loft([((q*.34,.55,-.24),.15,.17),((q*.34,.57,.30),.15,.13)],'cliff','5c6470',7);b.box((q*.34,.50,.02),(.34,.10,.72),'cliff','4c5460',.03) # two dark prints where the stone never took the frost
                b.cyl((.95,.62,.2),(1.9,.05,1.5),.05,.05,'planks','6c6458',6);b.loft([((1.9,.05,1.5),.10,.03),((2.02,-.01,1.67),.12,.03),((2.25,-.12,1.98),.005,.005)],ME,AR[1],4,smooth=False)
                b.save(nm,1.4,14);continue
            kn=nm=='watch_c';k=1.62
            with b.at((0,.54,0),(0,0,0),k):
                P=(lambda *a:tuple(a));lift=-.52 if kn else 0.
                if not kn:
                    for q in(-1,1): b.loft([((q*.20,0,.16),.09,.07),((q*.20,.05,.02),.12,.15),((q*.20,.14,-.03),.09,.10),((q*.19,.44,-.02),.115,.13),((q*.17,.56,.01),.10,.11),((q*.15,.95,0),.15,.16)],ME,AR[0],8);b.rock((q*.19,.56,.09),(.10,.09,.07),ME,AR[1],1,0,.6,2)
                else:
                    b.loft([((-.20,0,.44),.10,.13),((-.20,.10,.36),.10,.11),((-.19,.44,.32),.12,.12),((-.17,.52,.24),.13,.13),((-.12,.46,-.05),.17,.17)],ME,AR[0],8);b.loft([((.22,.06,-.52),.08,.10),((.21,.09,-.15),.11,.10),((.20,.12,.10),.13,.12),((.14,.44,-.02),.17,.17)],ME,AR[0],8);b.rock((-.19,.53,.38),(.11,.10,.08),ME,AR[1],1,0,.6,2)
                with b.at((0,lift,0),(16 if kn else 0,0,0)):
                    for i in range(9): a=i*.7+.35;b.box((np.sin(a)*.29,.86,np.cos(a)*.25),(.19,.34,.05),ME,AR[i%3],.01,taper=.9) if 0 else b.loft([((np.sin(a)*.24,1.06,np.cos(a)*.20),.09,.03),((np.sin(a)*.33,.70,np.cos(a)*.29),.11,.03)],ME,AR[i%3],4,smooth=False)
                    b.loft([((0,1.02,0),.24,.19),((0,1.14,0),.22,.17),((0,1.32,.02),.30,.22),((0,1.52,.03),.34,.24),((0,1.66,0),.26,.18),((0,1.76,0),.13,.12)],ME,AR[1],12);b.cyl((0,1.04,0),(0,1.10,0),.26,.25,'leather','4a3c30',10)
                    for q in(-1,1):
                        for j in range(3): b.loft([((q*(.33+.05*j),1.66-.09*j,-.0),.20-.02*j,.18-.015*j),((q*(.42+.05*j),1.54-.10*j,0),.17-.02*j,.17-.015*j)],ME,AR[(j+1)%3],8,smooth=False)
                    bow=np.radians(20 if kn else 10) # great helm, bowed; something still faintly lit behind the slit
                    with b.at((0,1.78,.02),(np.degrees(bow),0,0)):
                        b.loft([((0,-.04,0),.17,.18),((0,.10,.01),.175,.19),((0,.26,0),.165,.175),((0,.36,-.01),.10,.11),((0,.39,-.01),.01,.01)],ME,AR[2],10,smooth=False);b.box((0,.17,.165),(.25,.035,.06),'paint','80d8ff',emit=.8);b.box((0,.08,.19),(.035,.26,.05),ME,AR[1],.01);b.loft([((0,.10,-.20),.02,.03),((0,.34,-.17),.02,.07),((0,.50,-.02),.02,.08),((0,.45,.14),.02,.04)],ME,AR[1],4,smooth=False)
                    n=9;C=[] # the cloak, frozen stiff in the last wind
                    for j in range(6):
                        v=j/5;y=1.66-(1.52+lift*.72)*v;w=.30+.34*v;C.append([np.array([(u*2-1)*w+.22*v*v,y+.05*np.sin(u*9)*v,-.21-.40*v*(1-.35*abs(u*2-1))-.07*np.sin(u*15+1)*v]) for u in np.linspace(0,1,n)])
                    for j in range(5):
                        for i in range(n-1):
                            if j==4 and (i*7+sd)%3==0: continue
                            q=[C[j][i],C[j][i+1],C[j+1][i+1],C[j+1][i]];b.poly(q,[(0,1,2,3),(3,2,1,0)],'fabric',hexc(['4a5a74','5a4650','4c5866'][sd%3])*(.8+.25*((i*3+j)%4)/3),orient=False)
                    arm=lambda pts,t=AR[0]:b.loft([(np.array(p),w,w) for p,w in pts],ME,t,7)
                    if nm=='watch_a': # both hands on the pommel
                        for q in(-1,1): arm([((q*.42,1.52,0),.10),((q*.44,1.24,.12),.085),((q*.40,1.16,.17),.10),((q*.16,1.14,.40),.075),((q*.05,1.16,.44),.085),((0,1.17,.45),.05)])
                        b.loft([((0,1.05,.46),.09,.026),((0,.20,.47),.075,.022),((0,-.02,.47),.01,.005)],ME,AR[1],4,smooth=False);b.box((0,1.06,.46),(.46,.05,.06),ME,'a09468',.01);b.cyl((0,1.06,.46),(0,1.30,.455),.026,.026,'leather','4a3c30',6);b.rock((0,1.33,.455),(.05,.05,.05),ME,'a09468',1,0,2,0)
                    elif nm=='watch_b':
                        arm([((.42,1.52,0),.10),((.50,1.28,.10),.085),((.52,1.22,.16),.10),((.54,1.30,.38),.075),((.54,1.32,.42),.085)]);b.cyl((.55,.0,.40),(.53,2.62,.44),.026,.022,'planks','6c6458',6);b.loft([((.53,2.60,.44),.03,.02),((.53,2.70,.44),.09,.025),((.53,3.05,.445),.005,.005)],ME,AR[1],4,smooth=False)
                        arm([((-.42,1.52,0),.10),((-.50,1.22,.08),.085),((-.44,1.06,.24),.08)])
                        S_=[(-.30,.10),(.30,.10),(.33,.75),(.30,1.38),(0,1.56),(-.30,1.38),(-.33,.75)];b.poly([(x-.42,y,.40-.12*abs(x)) for x,y in S_]+[(x-.42,y,.34-.12*abs(x)) for x,y in S_],[(0,1,2),(0,2,6),(6,2,3),(6,3,5),(5,3,4),(9,8,7),(13,9,7),(10,9,13),(12,10,13),(11,10,12)]+[(i,(i+1)%7,(i+1)%7+7,i+7) for i in range(7)],ME,AR[2]);b.loft([((np.cos(a)*.17-.42,.92+np.sin(a)*.17,.40),.022,.022) for a in np.linspace(.6,5.7,12)],'gold','a09468',4)
                    else: # sword driven into the ice, weight on it
                        for q in(-1,1): arm([((q*.42,1.52,0),.10),((q*.42,1.22,.24),.085),((q*.34,1.16,.34),.10),((q*.10,1.20,.58),.075),((0,1.22,.62),.06)])
                        with b.at((0,0,0),(-16,0,0)): b.loft([((0,1.42,.24),.09,.026),((0,.62,.26),.075,.022)],ME,AR[1],4,smooth=False);b.box((0,1.42,.24),(.46,.05,.06),ME,'a09468',.01);b.cyl((0,1.42,.24),(0,1.66,.235),.026,.026,'leather','4a3c30',6)
                    for q in(-1,1):
                        for j in range(4): x=q*(.36+.05*j);L_=.12+.22*r.random();b.loft([((x,1.36-.03*j,-.12+.08*j),.022,.022),((x,1.36-.03*j-L_,-.12+.08*j),.002,.002)],'glassdark',ice(IC[1]),4,emit=.10)
        b.save(nm,2.,14)
def seagate():
    """a gate on the lip of the deep: its arch clears the waves, its sill is nine metres down. The ring shard hung in it still burns. Sea floor is y=0"""
    b=B(331);r=b.r;MT=['b4bcb0','a4b0a4','c0c4b4']
    with b.collide():
        for s in(-1,1):
            for y0,y1,w in((-2,1.6,7.2),(1.6,2.4,6.4),(2.4,9.6,5.),(9.6,10.4,5.8),(10.4,17.2,4.3),(17.2,18.,5.)): b.box((s*8.6,(y0+y1)/2,0),(w,y1-y0,w*.92),ST if y0>9 else MR,MT[int(y0)%3],.14)
            top=[27.,21.4][s>0];b.loft([((s*8.6,18,0),2.1,2.1),((s*8.6,19.6,0),2.2,2.2),((s*8.6,top-3 if s<0 else top-1.2,0),1.0,1.0)]+([((s*8.6,top,0),.08,.08)] if s<0 else [((s*8.5,top-.4,.2),.5,.4)]),ST,'c4c0b0',4,smooth=False,phase=.785)
            for q in(-1,1): b.loft([((s*8.6+q*2.9,-1,2.9),.9,.9),((s*8.6+q*2.7,7.4,2.6),.7,.7),((s*8.6+q*2.4,9.2,2.2),.1,.1)],MR,MT[1],4,smooth=False,phase=.785)
            with b.at((s*8.6,3.6,2.5),(0,0,0)): visage(b,1.35,20+s,MR,'b4bcb0')
            P=[(s*6.4,8.2),(s*6.2,11.),(s*5.,13.8),(s*3.,16.),(s*.0,17.7)] # pointed arch, three orders deep
            for k,(o,t,z) in enumerate(((0,.95,0),(.95,.75,1.3),(.95,.75,-1.3))): b.loft([((x+s*o*.75,y+o*.9,z),t,t+.25) for x,y in P],ST,['c8c8b8','d4d0c0','d4d0c0'][k],4,smooth=False,phase=.785)
            broken(b,(s*11,0),(s*27,-2.*s),lambda u,s=s:(13. if s<0 else 9.)*(1-u)**.7+1.4*np.sin(u*15)*.5+.6,1.8,[(5.,2.,4.,5.)],layer=MR,y0=-1.5)
        b.box((0,.1,0),(12.6,.7,6.4),MR,'a4b0a4',.12);b.box((0,-.2,4.6),(14.6,.6,3.4),MR,'98a498',.12)
        # one bronze leaf still hung, thrown open; the other lies where it dropped
        for p,ro,sg in(((-6.2,.5,-.6),(0,68,0),1),((3.4,.9,9.6),(-84,24,3),1)):
            with b.at(p,ro):
                b.box((2.9,4.6,0),(5.8,9.2,.42),'brushed','4c6a60',.06);[b.box((2.9,1.1+q*2.3,.26),(5.2,.34,.16),'brushed','6c8a74',.04) for q in range(4)];[b.lathe([(.05,.0),(.8,.0),(.62,.18),(.1,.26)],'gold','6a7858',8,(2.9,0,0)) if 0 else b.cyl((1.4+(q%2)*3.,2.2+(q//2)*2.3,.2),(1.4+(q%2)*3.,2.2+(q//2)*2.3,.5),.62,.40,'brushed','7c9a80',8) for q in range(6)]
        rubble(b,(9,0,7),6,34,.4,1.7,MR);rubble(b,(-12,0,5),5,18,.4,1.3,MR)
    with b.at((0,8.4,0),(0,0,16)): # the shard: a hoop of the ring itself, hung on chains
        b.loft([((np.cos(a)*2.7,np.sin(a)*2.7,0),.34,.50) for a in np.linspace(.5,5.9,22)],'ring','e8b060',5,smooth=False,emit=.55);b.loft([((np.cos(a)*2.32,np.sin(a)*2.32,0),.08,.16) for a in np.linspace(.55,5.85,22)],'paint','ff9a38',4,emit=5.)
    for s in(-1,1): b.cyl((s*1.6,10.6,0),(s*2.9,15.8,0),.09,.09,'brushed','3c4a44',4)
    b.mark('deep',(0,8.4,3.2));b.mark('deep',(0,7.4,-4))
    for i in range(70): # weed on every ledge below the tide
        s=(-1)**i;y=[1.7,2.5,.3][i%3];b.card((s*(5.4+6.*r.random()),y,2.4+1.2*r.random()),(r.normal()*.2,1,r.normal()*.2),(1,0,.3*r.normal()),.8+.7*r.random(),.9+1.1*r.random(),['fern','vine'][i%2],hexc('587c50')*(.7+.5*r.random()),None,.8,.9)
    b.save('seagate',5.,14,split=6.)
def wreck():
    """a pilgrim ship on her side on the sea floor, back broken, mast still clear of the waves. Floor is y=0, bow at +z"""
    b=B(332);r=b.r;L_=15.;st=np.linspace(-1,1,21);W_='7c6c54'
    hw=lambda t:3.7*max(0.,1-abs(t)**2.6)**.62+.10;ky=lambda t:3.0*max(0,abs(t)-.45)**2*2.2;dy=lambda t:4.3+1.7*t*t+(.5 if t<-.6 else 0)
    P=lambda t,s,sg:np.array([sg*hw(t)*np.sin(s*np.pi/2)**.75,ky(t)+(dy(t)-ky(t))*(1-np.cos(s*np.pi/2)),t*L_])
    hole=lambda t,s,sg:(sg>0 and np.hypot((t-.12)/.24,(s-.62)/.42)<1+.25*np.sin(t*40+s*9)) or (abs(t+.33)<.055+.03*np.sin(s*17)) or (s>.78+.12*np.sin(t*13+sg) and sg<0 and t>.1)
    def half(t0,t1):
        for sg in(-1,1):
            for i in range(20):
                a,c=st[i],st[i+1];m=(a+c)/2
                if not(t0<=m<=t1): continue
                for j in range(9):
                    u,v=j/9,(j+1)/9
                    if hole(m,(u+v)/2,sg) or r.random()<.05: continue
                    o=np.array([sg*.05*(j%2),0,0]);q=[P(a,u,sg)+o,P(c,u,sg)+o,P(c,v,sg)+o,P(a,v,sg)+o];b.poly(q,[(0,1,2,3),(3,2,1,0)],'planks',hexc(W_)*(.72+.45*r.random())*np.array([.86,1.02,.92]),orient=False)
            for i in range(0,21): # frames stand on where the planking has gone
                if t0-.02<=st[i]<=t1+.02 and abs(st[i])<.97: b.loft([(P(st[i],s,sg)*np.array([.965,1,1])+np.array([0,.06,0]),.15,.20) for s in(0,.25,.5,.72,.88,1.0+.05*r.random())],'planks','5c5444',4,smooth=False)
            b.loft([(P(t,1.0,sg)+np.array([0,.1,0]),.17,.14) for t in st if t0<=t<=t1 and not(sg<0 and t>.1)],'planks','6c6450',4,smooth=False) if any(t0<=t<=t1 and not(sg<0 and t>.1) for t in st) else None
        b.loft([((0,ky(t)-.12,t*L_),.24,.32) for t in st if t0-.02<=t<=t1+.02],'planks','50483a',4,smooth=False)
        for i in range(1,20):
            t=st[i]
            if t0<=t<=t1 and i%2 and abs(t)<.8 and not .0<t<.3: b.box((0,dy(t)-.55,t*L_),(hw(t)*1.94,.24,.28),'planks','5c5444',.03);r.random()<.8 and b.box((hw(t)*.35*(-1)**i,dy(t)-.40,t*L_+.75),(hw(t)*1.1,.08,1.45),'planks',hexc(W_)*(.8+.3*r.random()))
    with b.collide():
        with b.at((0,.2,0),(0,0,-24)):
            half(-.30,1.)
            b.loft([((0,3.2,1.6),.42,.42),((.1,12.,1.9),.36,.36),((.3,21.5,2.6),.22,.22)],'planks','6c6048',8);b.cyl((-5.2,15.6,1.7),(5.4,17.0,2.7),.17,.13,'planks','5c5444',6)
            b.loft([((0,5.9,14.6),.24,.24),((0,8.6,19.2),.13,.13)],'planks','5c5444',6);b.loft([((0,5.2,15.2),.5,.6),((0,6.6,16.2),.42,.5),((0,7.6,16.0),.36,.44),((0,8.1,16.8),.12,.16)],'planks','74684e',6,smooth=False) # bowsprit, and a hooded figurehead
        with b.at((1.6,.1,-1.6),(5,13,16)): half(-1.,-.36);b.box((0,5.9,-12.6),(3.6,.16,3.6),'planks','6c6048',.03);[b.box((s*1.9,6.4,-12.4),(.12,1.0,4.),'planks','5c5444',.02) for s in(-1,1)]
        for x,z,k,a in((5.6,2.4,.9,20),(6.8,4.0,.7,50),(5.0,5.2,.8,-10),(7.4,.4,.6,5),(-4.8,-7,.8,35)): b.box((x,k*.42,z),(k*1.2,k,k),'planks','74684e',.04) if 0 else None;[None]
        for i,(x,z,k,a) in enumerate(((5.6,2.4,.95,20),(6.9,4.2,.75,50),(4.9,5.6,.85,-12),(7.7,.2,.65,5),(-5.,-7,.85,35))):
            with b.at((x,k*.38,z),(r.normal()*14,a,r.normal()*12)): b.box((0,0,0),(k*1.25,k,k),'planks','74684e',.03);[b.box((q*k*.42,0,0),(.08,k*1.05,k*1.05),'brushed','4c5a50',.01) for q in(-1,1)]
        for i in range(9): a=r.random()*6.28;c=(6.2+r.normal()*1.6,.22,-1.5+r.normal()*2.4);d=np.array([np.cos(a),.15,np.sin(a)]);b.loft([(np.array(c)-d*.55,.08,.08),(np.array(c)-d*.3,.26,.26),(np.array(c)+d*.15,.30,.30),(np.array(c)+d*.42,.13,.13),(np.array(c)+d*.62,.16,.16)],'plaster','b07c58',8)
    with b.at((0,.2,0),(0,0,-24)): # what the tide has left of the sail
        for i in range(7):
            x0=-4.6+i*1.4;n=[5,3,6,2,4,1,3][i];b_=lambda x,k:np.array([x,15.7+(x+5.2)*.132-k*1.35-(.3 if k else 0),1.75+(x+5)*.09+.28*np.sin(k*.9+x)*k*.5])
            for k in range(n): t=.12*k if k==n-1 else 0;q=[b_(x0,k),b_(x0+1.36,k),b_(x0+1.36-t*3,k+1),b_(x0+t*2,k+1)];b.poly(q,[(0,1,2,3),(3,2,1,0)],'fabric',hexc('a89c84')*(.75+.3*r.random()),orient=False)
        for s in(-1,1): b.cyl((s*3.4,4.4,1.5),(.25,20.4,2.5),.03,.03,'planks','6c6450',3)
        b.cyl((0,8.4,19),(.3,21,2.6),.03,.03,'planks','6c6450',3)
    for i in range(46): t=-.9+1.8*r.random();sg=(-1)**i;q=P(t,.75+.25*r.random(),sg);c,s_=np.cos(np.radians(-24)),np.sin(np.radians(-24));t>-.3 and b.card((q[0]*c-q[1]*s_,q[0]*s_+q[1]*c+.2,q[2]),(r.normal()*.2,1,r.normal()*.2),(0,0,1),.7+.6*r.random(),.8+.9*r.random(),['fern','vine'][i%2],hexc('587c50')*(.7+.5*r.random()),None,.8,.9)
    b.mark('lantern',(5.8,1.6,3.2));b.save('wreck',4.,14,split=6.)
def kingtomb():
    """rock-cut tomb at the end of the red road: a sleeping face inside a broken sun, two colossal mourners, and a hall you can walk into. Origin on the facade line, front is +z."""
    b=B(260);r=b.r;RR='redrock';C='f2d8bc';D='d8b494';F=1.2;box=lambda x0,x1,y0,y1,z0,z1,l=RR,t=D,bv=0.:b.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),l,t,bv)
    def ruinedcol(x,z,y0,h,R,brk=0.,t=C):
        b.box((x,y0+.35,z),(R*2.7,.7,R*2.7),RR,t,.08);b.lathe([(R*1.25,.7),(R*1.3,1.0),(R*1.05,1.35),(R,1.5)],RR,t,14,(x,y0,z));top=h if not brk else h*brk
        for k in range(12): a=k*np.pi/6;b.loft([((x+np.cos(a)*R*.93,y0+1.5,z+np.sin(a)*R*.93),R*.17,R*.17),((x+np.cos(a)*R*.80,y0+top-(1.6 if not brk else r.random()*.8),z+np.sin(a)*R*.80),R*.14,R*.14)],RR,t,4,cap=bool(brk))
        b.lathe([(R*.93,1.5),(R*.80,top-(1.6 if not brk else 0)),(.02,top-(1.6 if not brk else .3))],RR,t,14,(x,y0,z))
        if not brk: b.lathe([(R*.80,h-1.7),(R*.95,h-1.6),(R*.86,h-1.4),(R*1.25,h-.6),(R*1.35,h-.55)],RR,t,14,(x,y0,z));b.box((x,y0+h-.28,z),(R*2.9,.56,R*2.9),RR,t,.08)
    def pillar(x,z,h,w,seed): # raw canyon rock, stacked and leaning, to marry the cut face to the cliff
        q=np.random.default_rng(seed);P=[];y=-7.
        while y<h: P.append(((x+q.normal()*.5,y,z+q.normal()*.5),w*(1.1-.25*max(y,0)/h)*(.88+.24*q.random()),w*(1.0-.2*max(y,0)/h)*(.85+.25*q.random())));y+=2.5+5*q.random()
        P.append(((x,h,z),w*.55,w*.5));b.loft(P,RR,hexc('f0dcc8')*(.86+.2*q.random()),7,smooth=False,phase=q.random()*6)
    with b.collide():
        # the living rock, hollowed
        box(-38,-24,-6,50,-42,-1);box(24,38,-6,50,-42,-1);box(-24,24,43,48,-42,-7);box(-24,-9,-6,43,-42,-8);box(9,24,-6,43,-42,-8);box(-9,9,16,43,-42,-8);box(-9,9,-6,16,-42,-38)
        box(-24,-3.3,-6,43,-8,-6.2,t=C);box(3.3,24,-6,43,-8,-6.2,t=C);box(-3.3,3.3,12.4,43,-8,-6.2,t=C)
        for k,(x,z,h,w) in enumerate(((-26,-2,47,4.2),(-31,1,41,5.),(-36,-4,46,5.5),(-41,-12,38,6),(-40,-26,49,7),(-30,-9,56,6),(-20,-6,55,5),(-9,-8,58,5.5),(3,-7,55,5),(13,-9,59,6),(22,-5,54,5),(31,-10,57,6.5),(26.5,-2,49,4.),(32,1.,38,5.2),(37,-4,48,5.6),(42,-13,40,6.2),(41,-28,47,7),(-15,-24,58,9),(8,-26,60,9),(24,-24,57,8))):
            if h>50 and abs(x)<24: # crown of the cliff only
                q=np.random.default_rng(700+k);P=[((x+q.normal()*.6,y,z+q.normal()*.6),w*s_*(.9+.2*q.random()),w*.8*s_*(.9+.2*q.random())) for y,s_ in((43.5,1.),(47,1.1),(h-4,.95),(h-1,.7),(h,.4))];b.loft(P,RR,hexc('f0dcc8')*(.86+.2*q.random()),7,smooth=False,phase=q.random()*6)
            else: pillar(x,z,h,w,700+k)
        for k in range(9): # the brow of the cliff, left rough where the masons stopped
            q=np.random.default_rng(900+k);x=-25+k*6.2;w=4.4+2.2*q.random();y0=42.0+1.6*q.random();h=4+9*q.random()+2.5*np.sin(k*1.9);b.loft([((x,y0,-4.6),w*.72,2.6),((x+q.normal()*.4,y0+1.5,-3.6),w*1.02,3.7),((x+q.normal()*.5,y0+h*.6,-4.4),w*.95,3.9),((x+q.normal()*.6,y0+h,-6.5),w*.55,2.6)],RR,hexc('f0dcc8')*(.84+.22*q.random()),7,smooth=False,phase=q.random()*6)
        # stylobate and stairs
        box(-24,24,-3,F,-8,1.0,RR,'e8ccb0');[box(-13+.0*k,13,-3,F-.24*(k+1),1.0+.55*k,1.55+.55*k,RR,'f2d8bc') for k in range(4)]
        for s in(-1,1): box(min(s*13,s*15.6),max(s*13,s*15.6),-3,F+1.5,1.0,4.2,RR,C,.12);box(min(s*12.8,s*15.8),max(s*12.8,s*15.8),F+1.5,F+1.9,.8,4.4,RR,C,.06)
        # lower order
        for x in(-20.4,-14.2,-7.6,7.6,14.2,20.4): ruinedcol(x,-2.6,F,18.6,1.3,.42 if x==14.2 else 0.)
        E_=F+18.6
        box(-22.6,12.6,E_,E_+1.5,-6.4,-.9,t=C,bv=.08);box(17.2,22.6,E_,E_+1.5,-6.4,-.9,t=C,bv=.08);box(-22.9,11.2,E_+1.5,E_+2.9,-6.4,-1.2,t=D);box(17.8,22.9,E_+1.5,E_+2.9,-6.4,-1.2,t=D);box(12.2,18.,E_+.3,E_+2.6,-6.4,-4.6,t=D)
        box(-23.6,10.2,E_+2.9,E_+3.6,-6.4,-.3,t=C,bv=.1);box(18.5,23.6,E_+2.9,E_+3.6,-6.4,-.3,t=C,bv=.1)
        for k in range(38): x=-22.4+k*1.21;(x<10 or x>18.8) and box(x-.32,x+.32,E_+2.35,E_+2.9,-1.2,-.62,t=C)
        for z_,sc in((2.2,1.),(5.6,.7)): # the piece that came down
            with b.at((14.6+z_*.4,1.0 if sc==1. else .5,z_+3.2),(18,34+z_*20,12)): b.box((0,0,0),(5.2*sc,1.6*sc,3.2*sc),RR,C,.15)
        with b.at((10.4,1.0,8.2),(0,58,0)): b.cyl((-1.4,0,0),(1.4,0,0),1.15,1.12,RR,C,14);b.cyl((2.3,-.1,.5),(4.6,-.1,.9),1.1,1.06,RR,C,14)
        # the door: four frames, each a hand further in
        for k in range(4):
            w=3.3+.55*(3-k);h=11.2+.62*(3-k);z=-6.2+.42*(k==0)+.0;z1=-5.0-.36*k
            for s in(-1,1): box(min(s*w,s*(w+.6)),max(s*w,s*(w+.6)),F,F+h+.6,-6.4,z1,t=C if k%2 else D,bv=.03)
            box(-w-.6,w+.6,F+h,F+h+.62,-6.4,z1,t=C if k%2 else D,bv=.03)
        # niches with the household dead
        for x in(-17.3,-10.9,10.9,17.3):
            box(x-1.5,x+1.5,F,F+3.0,-6.4,-4.9,t=C,bv=.08);box(x-1.75,x+1.75,F+3.,F+3.35,-6.4,-4.7,t=D,bv=.05);mourner(b,(x,F+3.35,-5.7),0,1.3,lantern=False,rk=RR,st=RR)
            for s in(-1,1): box(min(x+s*1.8,x+s*2.25),max(x+s*1.8,x+s*2.25),F+3.35,F+12.,-6.4,-5.4,t=D)
            b.loft([((x+np.cos(a)*2.02,F+12.+np.sin(a)*2.02,-5.9),.26,.42) for a in np.linspace(0,np.pi,11)],RR,D,4,smooth=False,phase=.785)
        # upper order: the sleeper in the broken sun
        U=E_+3.6;cy=U+9.6
        for s in(-1,1):
            for x in(12.6,19.6): ruinedcol(s*x,-4.0,U,11.,.85,.55 if s>0 and x>15 else 0.)
            if s<0: box(-21.6,-10.6,U+11,U+12.4,-6.4,-2.6,t=C,bv=.08);b.poly([(x,y,z) for z in(-6.3,-2.4) for x,y in((-22.2,U+12.4),(-10.2,U+12.4),(-10.2,U+17.4))],[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(0,2,5,3)],RR,D)
            else: box(10.6,16.4,U+11,U+12.4,-6.4,-2.6,t=C,bv=.08);b.poly([(x,y,z) for z in(-6.3,-2.4) for x,y in((16.8,U+12.4),(10.2,U+12.4),(10.2,U+17.4),(13.2,U+16.2))],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(0,3,7,4)],RR,D)
            box(min(s*14.4,s*17.8),max(s*14.4,s*17.8),U+1,U+8.6,-6.4,-5.9,'glassdark','241a16');box(min(s*14.,s*18.2),max(s*14.,s*18.2),U+8.6,U+9.2,-6.4,-5.3,t=C)
        with b.at((0,U+3.4,-6.3)): visage(b,3.05,41,RR,'f0d2b4')
        b.box((0,U+1.4,-5.0),(7.2,2.8,3.0),RR,C,.2,taper=.86)
        b.loft([((np.cos(a)*8.7,cy+np.sin(a)*8.7,-5.3),.75,1.1) for a in np.linspace(-1.05,4.05,44)],RR,C,4,smooth=False,phase=.785)
        for a in np.arange(26)*.19-.95: # rays, some fallen
            if r.random()<.14: continue
            L_=[2.0,3.4][int(round((a+.95)/.19))%2]
            with b.at((np.cos(a)*(9.5+L_/2),cy+np.sin(a)*(9.5+L_/2),-5.9),(0,0,np.degrees(a))): b.box((0,0,0),(L_,.55,.7),RR,D,.05,taper=1.)
    b.loft([((np.cos(a)*8.7,cy+np.sin(a)*8.7,-4.5),.16,.12) for a in np.linspace(-1.0,4.0,44)],'gold','e0b060',4,emit=.55)
    for k in range(9): a=-.7+k*.52;b.box((np.cos(a)*7.6,cy+np.sin(a)*7.6,-5.95),(.5,.5,.3),'gold','c89850',.05)
    # colossal mourners: they have been waiting longest
    with b.collide():
        for s in(-1,1): mourner(b,(s*28.5,-.4,9.5),-s*24,3.5,lantern=False,rk=RR,st=RR)
    for s in(-1,1): # the light they hold still burns
        a=np.radians(-s*24);p=np.array([s*28.5+np.sin(a)*.86*3.5,2.62*3.5-.4,9.5+np.cos(a)*.86*3.5]);b.lathe([(.05,-.5),(.8,-.3),(1.05,.15),(.95,.05)],'brushed','4a3c34',12,tuple(p),cap=False);b.flame((p[0],p[1]+.05,p[2]),1.5,2.4);b.mark('fire',(p[0],p[1]+1.4,p[2]+.6))
    for s in(-1,1): # fires under the portico, and one that keeps the sleeper company
        b.lathe([(.05,.0),(.55,.12),(.72,.5),(.62,.42)],'brushed','4a3c34',12,(s*17.3,F,-.2));b.flame((s*17.3,F+.4,-.2),.9,1.5);b.mark('fire',(s*16.6,F+4.2,.6));b.mark('warm',(s*7.6,U+2.2,-1.2))
    # processional way
    with b.collide():
        for k in range(17):
            z=5.6+k*3.1
            for j in range(4):
                if r.random()<.05+.012*k: continue
                with b.at((-4.2+j*2.8+r.normal()*.06,-.02-.05*r.random(),z+r.normal()*.08),(r.normal()*1.1,r.normal()*1.6,r.normal()*1.1)): b.box((0,0,0),(2.68-.2*r.random(),.36,2.96-.2*r.random()),RR,hexc('e8d0b8')*(.72+.3*r.random()),.04)
        for k,z in enumerate((15,27,39,51)):
            for s in(-1,1):
                st_=(k*2+(s>0))
                if st_ in(2,5): ruinedcol(s*8.6,z,-.2,9.,.72,.28+.2*(st_==5));b.cyl((s*8.6+1.6,.45,z+1.),(s*8.6+3.6,.42,z+2.2),.62,.60,RR,C,12)
                else: b.box((s*8.6,.5,z),(1.9,1.6,1.9),RR,C,.12);b.lathe([(.62,1.3),(.45,1.7),(.40,2.6),(.62,2.9),(1.0,3.25),(1.04,3.45),(.8,3.32)],'brushed','5a463a',12,(s*8.6,0,z));b.flame((s*8.6,3.3,z),1.15,1.9);k in(0,2) and b.mark('fire',(s*8.6,4.6,z))
        for s in(-1,1): # needles at the head of the road, one snapped
            h=17. if s<0 else 8.4;b.box((s*10.4,.7,61),(3.4,2.0,3.4),RR,C,.12);b.loft([((s*10.4,1.6,61),1.25,1.25),((s*10.4,h,61),.92 if s<0 else 1.08,.92 if s<0 else 1.05)]+([((s*10.4,h+1.7,61),.02,.02)] if s<0 else []),RR,C,4,smooth=False,phase=.785)
            for q in range(5 if s<0 else 2):
                y=3.6+q*2.4;[b.box((s*10.4+dx,y+dy,61.86+ (0 if 1 else 0)),(w,h_,.1),'gold','a88048') for dx,dy,w,h_ in [((0,0,.7,.12),(0,.5,.12,.8)),((-.2,0,.12,.8),(.2,.2,.12,.5)),((0,.3,.7,.12),(0,-.2,.4,.12)),((0,0,.36,.36),),((.2,0,.12,.8),(-.1,.3,.4,.12))][q]]
        with b.at((13.8,.8,57.5),(4,40,86)): b.loft([((0,0,0),1.05,1.02),((0,7.4,0),.92,.92),((0,9.,0),.02,.02)],RR,C,4,smooth=False,phase=.785)
    # sand the wind has been bringing for a thousand years
    def dune(x,z,rx,rz,h,yaw=0.):
        n=18;V=[(x,h,z)];F=[]
        for q,k in((.45,.78),(.8,.25),(1.12,-.12)): V+=[(x+np.cos(t+yaw)*rx*q*(1+.1*np.sin(t*3+x)),h*k,z+np.sin(t+yaw)*rz*q*(1+.1*np.cos(t*2+z))) for t in np.arange(n)*2*np.pi/n]
        F=[(0,1+(k+1)%n,1+k) for k in range(n)]
        for j in range(2): F+=[(1+j*n+k,1+j*n+(k+1)%n,1+(j+1)*n+(k+1)%n,1+(j+1)*n+k) for k in range(n)]
        b.poly(V,F,'sand','e0a878',orient=False);b.poly(V,[f[::-1] for f in F],'sand','e0a878',orient=False) if 0 else None
    for q in((-20,2.5,7,5,2.6),(21,3.5,6,5,1.9),(-34,16,10,6,1.8),(35,17,9,7,2.0),(-7.5,46,3.5,6,.9),(8.6,33,3,5,.8)): dune(*q[:4],q[4])
    with b.collide(): rubble(b,(17,0,7),7,18,.3,1.1,RR);rubble(b,(-30,0,20),9,14,.3,1.0,RR)
    # ---- the hall
    with b.indoor():
        with b.collide():
            box(-9,9,F-.4,F,-38,-6.2,FL,'f0c8a0')
            for s in(-1,1):
                box(min(s*8.7,s*9.1),max(s*8.7,s*9.1),F,16,-38,-8,t='c8a284')
                for z in(-13.5,-20,-26.5): ruinedcol(s*5.2,z,F,14.2,.95,t='e0c0a0')
            box(-9,9,15.4,16.2,-38,-8,t='8a6450');[box(-9,9,14.7,15.5,z-.7,z+.7,t='b08c70') for z in(-13.5,-20,-26.5,-33)];[box(s*5.2-.6,s*5.2+.6,14.7,15.45,-38,-8,t='b08c70') for s in(-1,1)]
            box(-9,9,F,16,-38.2,-37.6,t='c8a284')
            for k in range(3): box(-6.4+.8*k,6.4-.8*k,F+.32*k,F+.32*(k+1),-37.6,-30.4-1.0*k,FL,'d8b494',.03)
            # the king who would not lie down
            Y=F+.96;box(-2.5,2.5,Y,Y+3.4,-37.4,-33.8,t='d8b494',bv=.12);box(-2.9,2.9,Y,Y+10.4,-37.6,-36.4,t='c09878',bv=.15)
            for s in(-1,1):
                box(min(s*2.0,s*3.1),max(s*2.0,s*3.1),Y,Y+5.0,-37.2,-33.4,t='c8a284',bv=.15)
                b.loft([((s*.95,Y+4.1,-35.4),.85,.80),((s*1.05,Y+3.9,-33.4),.72,.72),((s*1.05,Y+3.0,-33.0),.66,.66),((s*1.05,Y+.5,-32.9),.52,.55),((s*1.05,Y+.0,-32.7),.62,.95)],RR,'e0c0a0',9)
                b.loft([((s*1.75,Y+7.8,-35.6),.62,.62),((s*2.25,Y+6.4,-35.3),.50,.52),((s*2.35,Y+5.3,-34.6),.44,.44),((s*2.0,Y+5.2,-33.5),.36,.34)],RR,'e0c0a0',9)
            b.loft([((0,Y+3.4,-35.6),1.7,1.15),((0,Y+5.6,-35.7),1.45,1.0),((0,Y+7.6,-35.7),2.0,1.05),((0,Y+8.4,-35.7),1.2,.8),((0,Y+8.9,-35.7),.55,.55)],RR,'e0c0a0',12)
            with b.at((0,Y+8.55,-35.5)): visage(b,.78,42,RR,'e8c8a8')
            b.box((0,Y+10.0,-35.9),(1.9,2.6,1.1),RR,'d8b494',.25)
            # the sarcophagus, lid pushed aside from within
            b.box((0,F+.35,-22),(3.6,.7,6.6),RR,'c8a284',.08);b.box((0,F+1.3,-22),(2.9,1.3,5.8),RR,'e0c0a0',.08);b.box((0,F+1.96,-22),(2.3,.06,5.1),'glassdark','1a1210')
            with b.at((1.3,F+2.0,-21.3),(0,9,-16)): b.box((0,0,0),(2.9,.42,5.9),RR,'e8ccb0',.10);b.box((0,.25,0),(1.0,.12,4.4),RR,'d8b494',.05)
        b.loft([((np.cos(a)*1.5,Y+10.2+np.sin(a)*1.5,-36.2),.10,.08) for a in np.linspace(-.9,3.9,26)],'gold','f0c068',5,emit=.9)
        b.box((0,Y+5.0,-33.3),(.42,.14,.1),'gold','c89850');b.box((0,Y+4.6,-32.9),(8.2,.30,.16),'brushed','8a8078',.05,taper=1.);b.box((-1.9,Y+4.6,-32.9),(.22,1.5,.34),'gold','a88048',.04)
        for s in(-1,1):
            for i,z in enumerate((-10.4,-16.8,-23.3,-29.8)): # painted reliefs: the ring rising, breaking, falling, sleeping
                b.box((s*8.62,F+5.2,z),(.14,5.4,4.6),'sand','b07a50',.03);b.box((s*8.5,F+2.3,z),(.3,.3,5.0),RR,'e0c0a0');b.box((s*8.5,F+8.1,z),(.3,.3,5.0),RR,'e0c0a0');yy=F+[3.6,5.4,5.0,3.4][i]
                b.loft([((s*8.5,yy+np.sin(a)*1.25,z+np.cos(a)*1.25),.10,.07) for a in np.linspace([0,0,.5,2.7][i],[3.14,6.2,5.2,5.9][i],20)],'gold','e8b060',4,emit=.55);[b.box((s*8.5,F+3.1+.35*(j%3),z-1.8+.45*j),(.08,.9+.25*(j%2),.26),'paint',['2c5a6a','7a2a1c','2a2220'][j%3]) for j in range(9)];[b.rock((s*8.45,F+3.75+.35*(j%3)+.12*(j%2),z-1.8+.45*j),(.06,.13,.12),'paint','c88a58',1,0,1,0) for j in range(9)]
            b.box((s*4.6,F+.5,-30.6),(1.3,1.0,1.3),RR,'d8b494',.08);b.lathe([(.3,1.0),(.42,1.3),(.85,1.75),(.88,1.95),(.68,1.82)],'brushed','4a3c34',12,(s*4.6,F,-30.6));b.flame((s*4.6,F+1.8,-30.6),1.0,1.7);b.mark('fire',(s*4.6,F+3.0,-30.2))
            for i in range(26): z=-9-28*r.random();x=s*(8.3-r.random()*.9);candle(b,(x,F,z),.12+.4*r.random())
            for i in range(9): z=-12-24*r.random();q=.28+.2*r.random();b.lathe([(q*.5,0),(q,.35*q*3),(q*.9,q*2.4),(q*.45,q*3.0),(q*.6,q*3.3)],['gold','ring',RR][i%3],['c89850','d8ccb0','c88058'][i%3],10,(s*(7.2+.6*r.random()),F,z))
            for i in range(60): a=r.random()*6.28;q=r.random()**.6*1.5;b.rock((s*6.6+np.cos(a)*q,F+.42*(1-q/1.5)+.03,-34.6+np.sin(a)*q*1.3),(.12,.05,.12),'gold','e8b860',1,0,i,0)
        b.lathe([(.9,0),(.85,.12),(.02,.44)],'gold','c89850',10,(6.6,F,-34.6));b.lathe([(.9,0),(.85,.12),(.02,.44)],'gold','c89850',10,(-6.6,F,-34.6))
        dune(-4.5,-10.5,4.2,3.4,F+1.0);b.mark('warm',(0,F+5,-11));b.mark('cool',(0,F+9,-21));b.mark('warm',(0,F+8.5,-31.))
    b.save('kingtomb',4.,14,split=5.)
def oldpave():
    """the king's road: slabs laid two carts wide, sunk, heaved and robbed out. a = mostly whole, b = broken, c = a last few stones"""
    for nm,sd,keep in(('oldpave_a',231,.93),('oldpave_b',232,.66),('oldpave_c',233,.30)):
        b=B(sd);r=b.r;z=-2.2
        while z<2.1:
            dz=.72+.42*r.random();x=-2.35+.5*r.random()
            while x<2.2:
                w=.75+.75*r.random();edge=abs(x+w/2)/2.5
                if r.random()<keep*(1.12-.5*edge**3):
                    y=-.050+.028*r.random()-.040*edge-(.018 if .55<abs(x+w/2)<1.25 else 0)
                    with b.at((x+w/2,y,z+dz/2),(r.normal()*1.0,r.normal()*3.,r.normal()*1.0)):
                        c=.07+.10*r.random();q=[(-w/2+c*r.random(),-dz/2+c*r.random()),(w/2-c*r.random(),-dz/2+c*r.random()),(w/2-c*r.random()*.6,dz/2-c),(w/2-c-.05,dz/2-c*.4),(-w/2+c*r.random(),dz/2-c*r.random())];k=.93;t=hexc(W[r.integers(4)])*(.62+.22*r.random());n=5
                        b.poly([(X,-.14,Z) for X,Z in q]+[(X,.045,Z) for X,Z in q]+[(X*k,.075,Z*k) for X,Z in q],[tuple(range(10,15))]+[(a,(a+1)%n,(a+1)%n+5,a+5) for a in range(n)]+[(a+5,(a+1)%n+5,(a+1)%n+10,a+10) for a in range(n)],'flagstone',t)
                x+=w+.05
            z+=dz+.045
        for i in range(7 if nm[-1]!='a' else 3): a=(r.random()-.5)*4.4;c_=(r.random()-.5)*4.2;b.rock((a,.0,c_),(.10+.12*r.random(),.07,.09+.10*r.random()),'flagstone',hexc(W[r.integers(4)])*.7,1,.15,.8,3)
        b.save(nm,.6,10)
def waking():
    """where you wake: a roundel of worn slabs with the broken ring let into it in gold, candles burnt low around the edge"""
    b=B(251);r=b.r;s_=b.solid
    with b.collide(): A=np.arange(20)/20*2*np.pi;b.poly([(np.cos(a)*q,y,np.sin(a)*q) for q,y in((4.05,-.30),(3.7,.03)) for a in A]+[(0,.05,0)],[(k,(k+1)%20,(k+1)%20+20,k+20) for k in range(20)]+[(k+20,(k+1)%20+20,40) for k in range(20)],'dirt','8a7a64')
    def slab(r0,r1,a0,a1,y,t):
        g=.022;n=max(2,int((a1-a0)/.22)+1);A=np.linspace(a0+g/max(r0,.4),a1-g/r1,n);P=[(np.cos(a)*r0,np.sin(a)*r0) for a in A]+[(np.cos(a)*(r1-g*2),np.sin(a)*(r1-g*2)) for a in A[::-1]];m=len(P);c=np.mean(P,0);Q=[c+(np.array(p)-c)*.965 for p in P]
        with b.at((c[0],y,c[1]),(r.normal()*.8,0,r.normal()*.8)): b.poly([(x-c[0],-.12,z-c[1]) for x,z in P]+[(x-c[0],.075,z-c[1]) for x,z in P]+[(x-c[0],.095,z-c[1]) for x,z in Q],[tuple(range(2*m,3*m))]+[(k,(k+1)%m,(k+1)%m+m,k+m) for k in range(m)]+[(k+m,(k+1)%m+m,(k+1)%m+2*m,k+2*m) for k in range(m)],'flagstone',t)
    b.lathe([(.78,-.1),(.78,.13),(.74,.15),(.01,.155)],'flagstone','a8a090',14,smooth=False)
    for j,(r0,r1,n) in enumerate(((.80,1.72,7),(1.74,2.02,18),(2.04,3.0,13),(3.02,3.72,19))):
        o=r.random()
        for k in range(n):
            if j==3 and r.random()<.34 or j==2 and r.random()<.07: continue
            slab(r0,r1,(k+o)*2*np.pi/n,(k+1+o)*2*np.pi/n,.03-.05*(j==3)*r.random()+.012*r.normal(),hexc('c9b27a' if j==1 else W[r.integers(4)])*((.50 if j==1 else .60)+.2*r.random()))
    for k in range(30): # the ring, broken where the real one is
        a0=k*2*np.pi/36+.4;a1=a0+2*np.pi/36*.94;b.poly([(np.cos(a)*q,y,np.sin(a)*q) for y in(.10,.148) for q,a in((1.80,a0),(1.97,a0),(1.97,a1),(1.80,a1))],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'gold','c8a050',emit=.55)
    for k,(a,q,h) in enumerate(((.35,3.25,.30),(.52,3.38,.18),(.44,3.02,.10),(2.5,3.3,.24),(2.66,3.12,.13),(4.1,3.35,.20),(5.3,3.2,.27),(5.42,3.42,.12))):
        x,z=np.cos(a)*q,np.sin(a)*q;b.lathe([(.075,0),(.055,.02),(.048,h),(.0,h-.012)],'plaster','d8c8a0',7,(x,.10,z));b.loft([((x,.10+h,z),.004,.004),((x,.135+h,z),.017,.017),((x,.20+h,z),.002,.002)],'paint','ffb050',5,emit=3.2)
    b.mark('candle',(np.cos(.44)*3.2,.5,np.sin(.44)*3.2));b.mark('candle',(np.cos(4.1)*3.3,.5,np.sin(4.1)*3.3))
    b.save('waking',.8,14)
def crown():
    """the strip of grass between two wheel ruts, with whatever the carts kicked aside"""
    for nm,sd,cols in(('crown_a',241,['a89a5c','8a8a4c','c0a868']),('crown_b',242,['8a8a4c','7a8448','b0a060'])):
        b=B(sd);r=b.r
        for i in range(26):
            z=-2.+4.*(i+r.random())/26;x=r.normal()*.20;a=r.random()*6.28;h=.16+.20*r.random();c=hexc(cols[i%3])
            for q in range(3): s=np.array([np.cos(a+q*2.1),0,np.sin(a+q*2.1)]);p=np.array([x,-.02,z])+s*.05;t=p+[s[0]*.12+r.normal()*.05,h,s[2]*.12+r.normal()*.05];w=np.array([-s[2],0,s[0]])*.022;T=[[p-w,p+w,t],[p+w,p-w,t]];b.tri(T,np.tile([0,1.,0],(2,3,1)),None,'fabric',np.array([[c*.35,c*.35,c]]*2))
        for i in range(9): sd_=(-1)**i;b.rock((sd_*(1.35+.35*r.random()),.0,-2+4*r.random()),(.05+.07*r.random(),.045,.05+.06*r.random()),'cliff',hexc('b8b0a0')*(.6+.4*r.random()),1,.15,.8,3)
        b.save(nm,0)
if __name__=='__main__': run([statues,wayshrines,ramparts,watch,seagate,wreck,sleeper,kingtomb,waking,oldpave,crown,chapel,tower,arcade,aqueduct,gateruin,graves,statue,wayshrine,drywall,bluff,rampart,battlefield,greatsword,colossus])
