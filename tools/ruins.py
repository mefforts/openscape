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
def mourner(b,p,yaw,k=1.,lantern=True):
    """hooded stone figure, head bowed over a lantern"""
    with b.at(p,(0,yaw,0),k):
        b.box((0,.35,0),(2.2,.7,2.2),ST,'c6c0b2',.08);b.box((0,.95,0),(1.7,.55,1.7),ST,'d4cec0',.07);R=[(1.2,.72,.66),(1.5,.66,.60),(2.4,.52,.50),(3.3,.46,.42),(3.9,.52,.38),(4.25,.44,.34),(4.45,.24,.24)];b.loft([((0,y,.05*(y-1.2)*.2),x,z) for y,x,z in R],'concrete','ccc4b4',12)
        for i in range(9): a=i*.7+.2;b.loft([((np.cos(a)*x*1.0,y,np.sin(a)*z*1.0),.075,.075) for y,x,z in R[:4]],'concrete','b8b0a0',4)
        b.loft([((0,4.25,.02),.22,.22),((0,4.55,.08),.31,.34),((0,4.85,.12),.30,.36),((0,5.12,.08),.18,.24),((0,5.25,-.02),.02,.02)],'concrete','ccc4b4',9);b.box((0,4.62,.40),(.30,.36,.12),'glassdark','101010',.05)
        for s in(-1,1): b.loft([((s*.48,3.95,.05),.17,.17),((s*.62,3.35,.25),.20,.20),((s*.30,2.95,.62),.15,.17),((s*.08,2.95,.78),.09,.10)],'concrete','c4bcac',7)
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
    """tilted strata split by vertical joints; the joints run through every layer, only the ledges differ"""
    for nm,sd,R,n,hh in(('bluff_a',213,9.,6,1.7),('bluff_b',214,14.,8,2.4),('bluff_c',215,5.,4,1.25)):
        b=B(sd);r=b.r;m=30;ph=r.random(8)*6.28;T=np.arange(m)/m*2*np.pi+r.normal(size=m)*.05;f=lambda k,p:np.sin(T*k+ph[p])
        base=1+.24*f(2,0)+.15*f(3,1)+.09*f(5,2)+.10*np.where(np.arange(m)%4<2,1,-.6)*(.4+.6*r.random(m));ret=np.zeros(m);Y=np.full(m,-4.);tilt=lambda P:P[:,0]*.10+P[:,1]*.05;face=.5+.5*np.sin(T-1.2) # one side sheer, the other stepped
        def ring(ret): rad=R*np.maximum(base-ret,.06);return np.stack([np.cos(T)*rad*1.2,np.sin(T)*rad*.85],1)
        with b.collide():
            for k in range(n):
                h=(4.4 if k==0 else hh*(.55+.9*r.random()));lo=ring(ret);ret2=ret+.012+.02*r.random(m);hi=ring(ret2);y0,y1=Y.copy(),Y+h*(1+.05*r.normal(size=m)) if k<n-1 else Y+h*(1+.09*r.normal(size=m));tc=W[k%4];ti=.86+.2*(k%2)
                for i in range(m):
                    j=(i+1)%m;q=[(lo[i,0],y0[i]+tilt(lo)[i],lo[i,1]),(lo[j,0],y0[j]+tilt(lo)[j],lo[j,1]),(hi[j,0],y1[j]+tilt(hi)[j],hi[j,1]),(hi[i,0],y1[i]+tilt(hi)[i],hi[i,1])]
                    c=np.array(q);nn=np.cross(c[1]-c[0],c[2]-c[0]);q=q[::-1] if nn@(c.mean(0)*[1,0,1])<0 else q;b.tri([[q[0],q[1],q[2]],[q[0],q[2],q[3]]],None,None,'cliff',hexc(tc)*ti)
                step=np.clip((.03+.16*r.random()*(1-face)+.09*np.maximum(0,f(3,3+k%4)*r.random()))*(1.5 if k==n-2 else 1),0,.3);ret3=ret2+step;nx=ring(ret3);y2=y1+.08+.12*r.random(m)*step*4;last=k==n-1
                if last: nx=nx*0+hi.mean(0);y2=y2*0+np.percentile(y1,60)+.3
                for i in range(m):
                    j=(i+1)%m;t_=lambda P:tilt(P);q=[(hi[i,0],y1[i]+t_(hi)[i],hi[i,1]),(hi[j,0],y1[j]+t_(hi)[j],hi[j,1]),(nx[j,0],y2[j]+t_(nx)[j],nx[j,1]),(nx[i,0],y2[i]+t_(nx)[i],nx[i,1])];c=np.array(q);nn=np.cross(c[1]-c[0],c[2]-c[0]);q=q[::-1] if nn[1]<0 else q
                    b.tri([[q[0],q[1],q[2]],[q[0],q[2],q[3]]] if not last else [[q[0],q[1],q[2]]],None,None,MR,'b8b8a6')
                ret=ret3;Y=y2-.12
            for i in range(9 if R>6 else 5): a=1.2+np.pi+r.normal()*.9;q=R*(1.05+.35*r.random());b.rock((np.cos(a)*q*1.2,.1,np.sin(a)*q*.85),tuple(R*(.07+.13*r.random(3))),MR if i%2 else 'cliff',W[i%4],1,.3,.5,6)
        for i in range(14): a=r.random()*6.28;q=R*(.98+.22*r.random());t=i*2.4;b.card((np.cos(a)*q*1.2,0,np.sin(a)*q*.85),(np.cos(t)*.4,1,np.sin(t)*.4),(-np.sin(t),0,np.cos(t)),.8,.9,'fern','8a8c50',(0,1,0),.85,.3,.6,2)
        b.save(nm,4.,14,split=4.)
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
    b=B(218);r=b.r;C='concrete';K='c0b6a4';Ln=lambda *q,n=12,t=K,l=C,sm=True: b.loft([((x,y,z),a,c) for x,y,z,a,c in q],l,t,n,smooth=sm)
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
    b.mark('fire',(0,2.9,10.4));b.lathe([(.5,1.4),(.4,2.0),(.9,2.5),(1.0,2.8)],'brushed','4a4238',10,(0,0,10.4));[b.loft([((q*.2,2.6,10.4),.3,.3),((q*.15,3.2,10.4),.26,.26),((0,3.9,10.4),.01,.01)],'paint','ff9038',6,emit=2.6) for q in(-1,1)]
    b.save('colossus',5.,16,split=3.4)
if __name__=='__main__': run([chapel,tower,arcade,aqueduct,gateruin,graves,statue,wayshrine,drywall,bluff,battlefield,greatsword,colossus])
