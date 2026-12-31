"""Modular roads. Run from Blender in background, optionally -- down north ..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, np, norm, hexc, SC, L
from math import pi, sin, cos, atan2, degrees

W,M,P,S,F='planks','brushed','paint','flagstone','fabric'
gold,oak,ink,cream='ffc462','e8ae74','343045','fff0bf'
signs=(-1,1)

def sides(b):
    for s in signs:
        with b.at(k=(s,1,1)):
            yield s

def ends(b):
    for s in signs:
        with b.at(k=(1,1,s)):
            yield s

def beam(b,a,c,w,t,l=W,h=None):
    a,c=np.array(a),np.array(c)
    d=c-a
    with b.at((a+c)*.5,(-degrees(atan2(d[1],np.hypot(d[0],d[2]))),degrees(atan2(d[0],d[2])),0)):
        b.box((0,0,0),(w,h or w,np.linalg.norm(d)),l,t)

def ring(b,x,z,prof,t,l=M,n=8,e=0,cap=True):
    b.lathe(prof,l,t,n,(x,0,z),smooth=False,phase=pi/n,emit=e,cap=cap)

def face(b,q,t,l=P,e=0,two=False):
    b.poly(q,[tuple(range(len(q)))],l,t,orient=False,emit=e)
    if two: b.poly(q,[tuple(reversed(range(len(q))))],l,t,orient=False,emit=e)

def run(b,profile,l,t,a=-16,c=16,e=0):
    # Open ends. Profiles are convex cross sections, shared by both LODs.
    n=len(profile)
    v=[(x,y,z) for z in (a,c) for x,y in profile]
    b.poly(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],l,t,emit=e)

def rail(b,x,y,w,h,t,l=W,k=0,e=0):
    a,c=x-w/2,x+w/2
    lo,hi=y-h/2,y+h/2
    run(b,[(a,lo),(c,lo),(c,hi-k),(c-k,hi),(a+k,hi),(a,hi-k)] if k else
          [(a,lo),(c,lo),(c,hi),(a,hi)],l,t,e=e)

def deck(b,w,h,l,t,plank=False):
    if not b.lod:
        b.colbox((0,-.19,0),(w*2,.38,32))
        for s in signs:
            b.colbox((s*3.76,.56,0),(.52,1.22,32))
    # Split walk surface for the AO along the curbs.
    rail(b,0,-h/2,w*2,h,t,l)
    if not b.lod:
        d=b.k['s'][-1]
        mask=d['n'][:,0,1]<.9
        for key in d: d[key]=d[key][mask]
        count=32 if plank or l=='cobble' else 8
        for i in range(count):
            z=-16+32*i/count
            z1=-16+32*(i+1)/count
            shade=1 if not plank else (.83,.99,.73,.91,.86,.95,.79)[i%7]
            if plank and i in (0,count-1): shade=.91
            for a,c in ((-w,-2.92),(-2.92,2.92),(2.92,w)):
                edge=a==-w or c==w
                border={'pavers':'e98f53','clinker':'635963','junglebark':'885676'}.get(l,t)
                face(b,[(a,0,z),(a,0,z1),(c,0,z1),(c,0,z)],hexc(border if edge else t)*shade,l)
                if l=='cobble':
                    # Taper the moss into the cobbles without putting extra
                    # surfaces on the road or raising the deck at the joint.
                    d=b.k['s'][-1]
                    x=d['p'][...,0]
                    u=d['p'][...,2]*(pi/16)
                    band=np.isclose(abs(x),2.92)
                    x[band]+= (.24*np.sin(5*u)+.29*np.sin(8*u+np.sign(x)))[band]
                    d['uv']=d['uv'].copy()
                    d['uv'][...,0]=x/SC[l]
                    if edge:
                        d['c'][~band,:3]=hexc('66813b')
                        d['c'][band,:3]=hexc('b4af72')

def pier(b,z,w,d,y,t,l=S,k=.38):
    # Octagonal cutwater with a long taper
    a,c=w/2,d/2
    q=[(-a,-c+k),(-a+k,-c),(a-k,-c),(a,-c+k),(a,c-k),(a-k,c),(-a+k,c),(-a,c-k)]
    v=[(x*f,h,z+u*f) for h,f in ((-34,1.24),(y,1)) for x,u in q]
    b.poly(v,[tuple(range(8)),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)],l,t)

def arch(b,z,r,rise,point=False):
    # Half an arch on each side of the crown, from crown to spring.
    sand=point
    clay='e58b56' if sand else 'c99469'
    l='plaster' if sand else 'castle'
    y=-1.72
    N=(3 if b.lod else 7) if sand else (4 if b.lod else 9)
    def path(u,offset):
        a=u*pi*.5
        return (z+(r+offset)*sin(a),y-rise+(rise+offset)*cos(a)*(1-.34*u if point else 1))
    for i in range(N):
        a,c=path(i/N,0),path((i+1)/N,0)
        with b.at(r=(0,-90,0)):
            b.poly([(u,v,x) for x in (-3.84,3.84) for u,v in (a,c,(c[0],-.48),(a[0],-.48))],
                   [(0,1,2,3),(4,5,6,7),(0,1,5,4)],l,clay)
        if b.lod: continue
        for s in sides(b):
            with b.at((3.93,0,0),(0,-90,0)):
                q=[a,c,path((i+1)/N,.72),path(i/N,.72)]
                # Exposed wedge faces, soffit and raised lip.
                def strip(q,x0,x1,t,layer):
                    b.poly([(u,v,x) for x in (x0,x1) for u,v in q],
                           [(0,1,2,3),(0,1,5,4),(2,3,7,6)]+([(0,3,7,4)] if i==0 and b.M[2,3]!=0 else []),layer,t)
                if sand:
                    strip(q,-.075,.12,'ffe1a2','plaster')
                    strip([path(i/N,.28),path((i+1)/N,.28),path((i+1)/N,.6),path(i/N,.6)],-.105,-.06,'208dc6' if i%2 else '1758ae','tile')
                else:
                    strip(q,-.17,.12,['ffdda0','e6bc8a','f5cf93','dcad7d'][i%4],S)

def masonry(b,sand):
    deck(b,4.09,.52,'pavers' if sand else 'cobble','f6c38a' if sand else 'c2b88b')
    z=11 if sand else 8
    clay='e58b56' if sand else 'c99469'
    l='plaster' if sand else 'castle'
    for f in ends(b):
        arch(b,0,z-1.35,6.1 if sand else 5.45,sand)
        with b.at((0,0,16),k=(1,1,-1)):
            arch(b,0,16-z-1.35,6.1 if sand else 5.45,sand)
        b.box((0,-4,z),(7.68,7.02,2.7),l,clay)
        if b.lod:
            b.box((0,-20,z),(9,28,3.3),l,clay)
        else:
            pier(b,z,8.5,3.14,-6.94,clay,l)
            b.box((0,-6.94,z),(9.36,.6,3.75),S,'ffda99',.13)
            for s in sides(b):
                b.box((4.29,-20.85,z),(2.46,26.3,1.58),l,'cd784d' if sand else 'b38360',taper=.31)
            b.box((0,-7.43,z),(8.88,.42,3.45),l,'a55741' if sand else '99664c')
            for s in sides(b):
                b.box((4.13,-3.17,z),(.95,7.01,1.7),l,'f8ae68' if sand else 'd8ae83',.12,taper=.78)
                b.box((4.12,-.46,z),(1.33,.46,2.05),S,'ffe0aa')
    for s in sides(b):
        rail(b,3.87,.45,.61,1.06,clay,l)
        rail(b,3.91,1.035,.82,.27,'ffe0ab' if sand else 'eed3a7',S,.07)
        rail(b,4.14,-.34,.28,.26,'1777bc' if sand else '9e694d','tile' if sand else S)
        if sand:
            rail(b,3.88,.59,.69,.36,'126bb2','tile')
        else:
            rail(b,3.91,1.175,.58,.048,'869446','mossrock')
        if b.lod: continue
        for u in range(-14,16,4):
            b.box((3.93,.46,u),(.82,1.16,.48),l,'f3bf83' if sand else 'b88560')
            b.box((3.96,1.14,u),(.91,.21,.69),S,'ffe1ab')
        for f in ends(b):
            if sand:
                for i in range(8):
                    with b.at((3.88,.59,i*2+1),(45,0,0)):
                        for k in signs:
                            with b.at(k=(k,1,1)):
                                face(b,[(.352,y,u) for y,u in ((-.114,-.114),(.114,-.114),(.114,.114),(-.114,.114))],'75e6e9','tile')
            else:
                for i in range(11):
                    u=8+b.r.uniform(-.69,.69)
                    h=b.r.uniform(.79,2.6)
                    x=4.56+.08*cos(i)
                    face(b,[(4.52,-.22,u-.35),(x+.1,-h*.54,u-.27),(x,-h,u),(x+.1,-h*.54,u+.31),(4.52,-.22,u+.38)][::-1],['74953e','a3bb55','577b42'][i%3],'mossrock')

def down(b):
    masonry(b,False)
    for s in sides(b):
        for f in ends(b):
            x=4.21
            if b.lod:
                b.box((x,1.66,8),(.65,3.32,.78),M,'654439')
                b.box((x,3.44,8),(.85,.9,.85),P,'ffbd4b',emit=.86)
                continue
            ring(b,x,8,[(.75,0),(.62,1.32),(.31,1.64)],'f3cf98',S)
            ring(b,x,8,[(.34,1.49),(.15,1.98),(.13,2.88),(.55,3.03)],'3d4543')
            ring(b,x,8,[(.36,3.03),(.47,3.84)],'ffbf53',P,6,.87)
            ring(b,x,8,[(.64,3.8),(.47,3.99),(.16,4.28),(.08,4.56)],'497269',M)
            ring(b,x,8,[(.56,3.77),(.56,3.88)],gold,M,8,cap=False)
            for a in range(0,360,90):
                with b.at((x,0,8),(0,a,0)):
                    beam(b,(.357,3,0),(.462,3.86,0),.11,'4b3936',M)
            b.mark('warm',(3.31,3.4,8))

def sand(b):
    masonry(b,True)
    for s in sides(b):
        for f in ends(b):
            x=4.61
            if b.lod:
                b.box((x,1.63,11),(1.82,3.5,1.82),'plaster','ffe0a3')
                ribbon(b,x+.919,(1.43,11),(2.47,11),.55,'ffa73e',P,.63)
                ring(b,x,11,[(1.23,3.38),(.08,5.29)],'197bcd','tile',5)
                continue
            ring(b,x,11,[(1.12,-.23),(.91,2.74),(1.16,3.07)],'ffcf87','plaster')
            ring(b,x,11,[(1.07,3.03),(1.07,3.41)],'194993','tile')
            ring(b,x,11,[(1.22,3.33),(1.22,3.53)],'ffe298',M)
            ring(b,x,11,[(1.04,3.5),(1.12,3.89),(.94,4.39),(.54,4.77),(.11,5.08)],'198dde','tile',10)
            ring(b,x,11,[(.09,4.94),(.23,5.24),(.024,5.81)],gold,'gold',6)
            with b.at((x,0,11)):
                for a in range(0,360,90):
                    with b.at(r=(0,a,0)):
                        face(b,[(.92,2.25,-.26),(.92,2.58,0),(.92,2.25,.26),(.92,1.45,.26),(.92,1.45,-.26)],'ffa73e',e=.63)
                        face(b,[(.934,1.45,-.035),(.934,2.57,-.035),(.934,2.57,.035),(.934,1.45,.035)],'6a4130',M)
                        b.box((.95,1.49,0),(.28,.15,.78),'tile','1985c8')


def end(b):
    with b.collide(not b.lod):
        b.box((0,-.22,0),(8,.54,6),S,'b3a592')
    if not b.lod:
        with b.at((0,.043,0),(0,45,0)):
            for i,(w,t) in enumerate(((2.01,'887869'),(1.71,'c8bba1'),(1.36,'8f827a'),(.72,'c89558'))):
                b.box((0,i*.011,0),(w,.047,w),S if i<3 else M,t)
    for s in sides(b):
        x=4.54
        if not b.lod:
            for i in range(6):
                b.box((3.43,.043,i-2.5),(1.1,.122,.985),S,'998c7c' if i%2 else 'c0b09a',.034)
            for z in (-2.65,2.65):
                b.box((1.45,.047,z),(2.9,.069,.28),S,'756965')
            b.box((2.79,.053,0),(.103,.066,5.57),M,'d09052')
            b.colbox((x,2.21,0),(2.08,5.58,2.08))
        b.box((x,.36,0),(2.04,1.63,2.14),'castle','afa393',.13 if not b.lod else 0)
        b.box((x,2.63,0),(1.66,3.04,1.69),W,'714b38',taper=.84)
        b.box((x,4.27,0),(2.02,.53,2.05),S,'d1c6ad',.12 if not b.lod else 0)
        b.box((x,4.74,0),(1.72,.52,1.74),'slate','504e50',taper=.48)
        if b.lod:
            for a in (0,90,180,270):
                with b.at((x,2.65,0),(0,a,45)):
                    b.box((0,0,.87),(.66,.66,.17),M,'c49055')
                    b.box((0,0,.98),(.32,.32,.09),P,'ffbd61',emit=.7)
            continue
        b.box((x,1.29,0),(2.02,.39,2.14),S,'ded0b8',.075)
        b.box((x,3.91,0),(1.83,.34,1.9),W,'553835',.06)
        for u in (1.61,3.63):
            b.box((x,u,0),(1.76,.17,1.78),M,'49434a',.038)
        for a in (0,90,180,270):
            with b.at((x,0,0),(0,a,0)):
                for i in signs:
                    b.box((.57*i,2.6,.723),(.23,2.02,.31),W,'996646')
                b.box((0,2.61,.801),(.6,1.99,.2),'slate','413943',.04)
                with b.at((0,2.65,.922),(0,0,45)):
                    b.box((0,0,0),(.74,.74,.17),M,'c49055',.052)
                    b.box((0,0,.098),(.51,.51,.12),M,'51444a',.036)
                    b.box((0,0,.17),(.279,.279,.11),P,'ffbd61',emit=.7)
                for y in (1.61,3.63):
                    b.box((.57,y,.892),(.154,.14,.08),M,'c99455')


def ribbon(b,x,p,q,w,t,l=W,e=0):
    # Two-sided distant diagonal, seen broadside
    y,z=p
    v,u=q
    d=norm(np.array([u-z,y-v]))*w*.5
    a,c=d
    for i in signs:
        X=x+i*.023
        face(b,[(X,y+i*a,z+i*c),(X,v+i*a,u+i*c),(X,v-i*a,u-i*c),(X,y-i*a,z-i*c)],t,l,e)

def beast(b):
    pine='b27045'
    teal='248999'
    b.box((0,2.42,0),(.93,6.16,.94),W,'774232',taper=.76)
    if b.lod:
        ribbon(b,0,(5.47,-.22),(5.45,2.02),.93,pine)
        ribbon(b,.084,(5.52,0),(6.92,-1.42),.6,gold)
        return
    b.box((0,.23,0),(1.12,1.63,1.13),W,'9a593b')
    for y,w,t,h in ((1.17,1.12,ink,.29),(1.49,.98,gold,.15),(3.08,.9,teal,.82),(3.54,.94,gold,.13),(4.16,.94,ink,.26)):
        b.box((0,y,0),(w,h,w),M,t)
    # Crooked dragon neck, jutting chin and overhanging muzzle
    with b.at(r=(0,-90,0)):
        b.extr([(-.68,5.54),(-.35,4.19),(.32,4.21),(1.08,5.32),(.64,5.97),(-.04,6.1)],.93,W,pine)
        b.extr([(.26,4.91),(1.69,4.56),(1.9,4.94),(.61,5.21)],.6,W,'d89a58')
        b.extr([(.63,5.2),(2.08,5.19),(2.18,5.8),(.46,5.81)],.76,W,'bd7341')
        b.box((1.91,5.81,0),(.48,.21,.82),W,'6d3831',taper=.78)
        b.extr([(-.39,5.2),(-1.45,6.9),(.27,5.91)],.57,W,'e9b862')
        b.extr([(-.38,4.22),(-1.08,5.36),(-.18,5.05)],.64,W,teal)
    for s in sides(b):
        beam(b,(.5,5.85,-.27),(.5,5.58,1.05),.17,'613734')
        with b.at((.499,5.5,.55),(45,0,0)):
            b.box((0,0,0),(.13,.26,.26),P,'63fff0',emit=.9)
        b.cyl((.28,5.27,1.67),(.28,4.98,1.58),.14,.014,S,cream,4,False,cap=False)

def north(b):
    pine='804930'
    deck(b,4.1,.5,W,'d8a270',True)
    for s in sides(b):
        rail(b,3.85,-.73,.81,.74,pine)
        rail(b,3.78,.27,.45,.41,'995331')
        rail(b,3.78,.95,.54,.33,'743a2c')
        rail(b,3.78,1.21,.56,.24,'f4ffff','snow',.09)
        if not b.lod:
            for z in (-14,-11,-5,-2,2,5,11,14):
                b.box((3.8,.43,z),(.43,1.57,.43),W,'a36445')
                b.box((3.80,.96,z),(.59,.44,.59),P,'298093')
                b.box((3.82,1.24,z),(.64,.22,.64),'snow','f3ffff',taper=.7)
        for f in ends(b):
            with b.at((4.1,0,8)):
                beast(b)
                if not b.lod:
                    for i in signs:
                        with b.at((0,3.1,.465*i),(0,0,45)):
                            b.box((0,0,0),(.42,.42,.12),M,gold)
            for i in signs:
                z=8+2*i
                b.box((3.21,-17.16,z),(1.03,33.68,1.05),W,'654039',taper=.76)
                p,q=(-7.45,z),(-.74,8+7.1*i)
                if b.lod:
                    ribbon(b,3.26,p,q,.92,pine)
                else:
                    beam(b,(3.24,*p),(3.24,*q),.78,'995532')
                    for j in range(4):
                        y=-1-j*8
                        beam(b,(3.78+i*.055,y,z),(3.78+i*.055,y-8,16-z),.37,'af7249')
                        if s==1:
                            beam(b,(-3.21*i,y,z),(3.21*i,y-8,z),.43,'995e40')
                    for j in range(1,5):
                        y=-1-8*j
                        b.box((3.24,y,z),(1.22,.69,1.32),M,'53454a')
            if not b.lod:
                for j in range(5):
                    y=-1-8*j
                    b.box((3.21,y,8),(.92,.52,5.53),W,pine)
                    if s==1:
                        for z in (6,10):
                            b.box((0,y+.33,z),(8.86,.56,.71),W,'9a5a35')
    if b.lod:
        for z in (-8,8):
            for y in (-10,-26):
                b.box((0,y,z),(7.4,.67,4.5),W,pine)

def paper(b,x,y,z,t,large):
    with b.at((x,y,z),k=1 if large else .72):
        ring(b,0,0,[(.28,-1.12),(.53,-.68),(.31,-.14)],t,P,6,.97,False)
        for h in (-1.21,-.21):
            ring(b,0,0,[(.364,h),(.364,h+.21)],'652b39',M,4,cap=False)
        for h,sg in ((-1.21,1), (0,-1)):
            face(b,[(a,h,sg*u) for a,u in ((-.257,-.257),(.257,-.257),(.257,.257),(-.257,.257))],'652b39',M)
        if large:
            b.cyl((0,-1.21,0),(0,-1.52,0),.055,.116,F,'f34127',4,False,cap=False)

def lamp(b):
    red,dark='be4732','632939'
    deck(b,4.03,.44,W,'e59461',True)
    for f in ends(b):
        if b.lod:
            b.box((0,-17.25,12),(7.8,33.5,2.2),W,dark)
        else:
            for s in sides(b):
                b.box((3.13,-17.38,12),(1.4,33.24,1.6),W,'803639',taper=.83)
                b.box((3.13,-4,12),(1.86,1.33,2.2),M,'462e41')
                for y in (-5,-13,-21,-29):
                    if s==1: b.box((0,y,12),(8.31,.4,.74),W,'b75639')
                    if y>-29: beam(b,(3.1,y,12+s*.25),(-3.1,y-7.9,12+s*.25),.41,'a04737')
            b.box((0,-3.33,12),(8.8,.69,2.3),W,red)
    for s in sides(b):
        rail(b,3.82,-.54,.68,.58,dark)
        rail(b,3.83,.28,.49,.31,red)
        rail(b,3.775,1,.55,.29,red,W,.06)
        if b.lod:
            face(b,[(4.215,-.47,-16),(4.215,-.35,-16),(4.215,-.35,16),(4.215,-.47,16)],'f9ae58',M)
        if not b.lod:
            rail(b,3.83,-.41,.77,.117,'f9ae58',M)
            for z in range(-14,16,2):
                if abs(z) in (4,12): continue
                b.box((3.86,.39,z),(.31,1.48,.29),W,dark)
        for f in ends(b):
            # Twin curved lower chords and scissor braces
            for i in range(0,12,6 if b.lod else 3):
                j=i+(6 if b.lod else 3)
                p,q=(-1.48-2.2*(i/12)**2,i),(-1.48-2.2*(j/12)**2,j)
                if b.lod:
                    ribbon(b,3.61,p,q,.69,red)
                    ribbon(b,3.68,p,(-.5,j),.47,dark)
                else:
                    beam(b,(3.61,*p),(3.61,*q),.54,red)
                    beam(b,(3.77,*p),(3.77,-.63,j),.28,'d76537')
                    beam(b,(3.46,*q),(3.46,-.63,i),.28,'9f3532')
                    b.box((3.61,q[0],j),(.67,.65,.49),M,'693445')
            if not b.lod:
                beam(b,(3.62,-3.68,12),(3.62,-.5,15.75),.58,red)
            for z in (4,12):
                if b.lod:
                    ribbon(b,4,(-.49,z),(4,z),.55,red)
                    for u in signs:
                        face(b,[(4,3.51,z),(4,3.65,z),(4,3.06,z+4*u),(4,2.92,z+4*u)],ink,W,two=True)
                    continue
                b.box((4,1.65,z),(.44,4.48,.44),W,red)
                b.box((4,3.84,z),(.99,.34,.98),'slate',dark,taper=.51)
                b.box((4,3.62,z),(.79,.14,.78),M,gold)
                b.box((4,.84,z),(.55,.82,.56),W,dark)
                if z==4: b.mark('warm',(3.15,2,8))
            for i in range(0,16,2):
                y=lambda u:2.98+.59*((u+4)%8/4-1)**2
                if not b.lod:
                    v=[(a,y(u)+d,u) for u in (i,i+2) for a,d in ((3.95,-.05),(4.05,-.05),(4.05,.05),(3.95,.05))]
                    b.poly(v,[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)],W,ink)
                if i%8==4: continue
                t='ffac36' if i%8==0 else 'ff4526'
                if b.lod:
                    if i>0: ribbon(b,4,(y(i)+.08,i),(y(i)-1.17,i),.85,t,P,.91)
                elif i>0:
                    paper(b,4,y(i),i,t,i==8 or i==14)
        if not b.lod:
            paper(b,4,2.98,0,'ffb740',True)
        else:
            ribbon(b,4,(3,0),(1.85,0),.88,'ffb740',P,.91)


def kiln(b):
    coal,brass,heat='544e5f','ce783c','ff5b13'
    deck(b,4.25,.66,'clinker','a39793')
    if b.lod:
        b.box((0,-17.2,0),(9.85,33.6,4.83),'basalt',coal)
    else:
        pier(b,0,9.6,5.52,-2,coal,'basalt',1.08)
        b.box((0,-1.4,0),(10.43,1.82,6.47),'basalt','756575',.24)
        b.box((0,-2.49,0),(10,.45,6.12),M,brass,.085)
        for f in ends(b):
            for x in (-3,0,3):
                b.box((x,-18.31,2.91),(.88,31.38,1.08),'basalt','453e51',taper=.66)
            for y in range(-6,-34,-6):
                b.box((0,y,3.24),(8.04,.35,.5),M,'865044')
    for s in sides(b):
        rail(b,4.01,-.82,1,.67,brass,M)
        rail(b,3.89,.47,.72,1.04,coal,'basalt')
        rail(b,3.92,1.05,.84,.26,'e99a52',M,.05)
        rail(b,3.97,.54,.94,.157,heat,P,e=.89)
        x=4.34
        b.box((x,1.91,0),(1.57,8.99,3.84),'basalt',coal,taper=.83)
        b.box((x,6.38,0),(1.62,.7,3.62),M,brass)
        for j in signs:
            b.box((x,6.77,j*1.23),(1.16,1.03,.81),'basalt','403a4c',taper=.7)
            if not b.lod:
                b.box((x,7.26,j*1.23),(1.12,.3,.78),M,brass)
                b.box((x,7.43,j*1.23),(.81,.1,.52),P,heat,emit=1)
        if b.lod:
            for j in (-1,0,1):
                ribbon(b,5.16,(2.27,.88*j),(4.97,.88*j),.37,heat,P,1)
        if not b.lod:
            for j in (-1,0,1):
                z=j*.88
                b.box((x,3.68,z),(1.53,3.12,.57),M,'34293b',.073)
                b.box((x,3.61,z),(1.58,2.66,.29),P,heat,emit=1)
                b.box((x,4.22,z),(1.61,.76,.31),P,'ffbc38',emit=1.13)
            for y in (1.48,5.55):
                b.box((x,y,0),(1.66,.39,4.05),M,'f19243',.06)
            for y in range(-4,-34,-6):
                b.box((4.91-(y+4)*.04,y,0),(.77,2.5,3.3),'basalt','352f40',taper=.86)
                for j in (-1,0,1):
                    b.box((5.31-(y+4)*.04,y,.84*j),(.08,1.63,.39),P,heat,emit=.71)
        for f in ends(b):
            def girder(p,q,w,t,x=x):
                if b.lod: ribbon(b,x,p,q,w,t,M)
                else: beam(b,(x,*p),(x,*q),w,t,M)
            girder((5.71,1.58),(1.09,14),.64,'eda051')
            girder((-1,1.6),(-1,14),.74,'874533')
            for i in range(3):
                a,c=2+4*i,6+4*i
                h=5.5-1.48*i
                girder((h,a),(-.94,c),.4,brass,4.47)
                girder((-.94,a),(h-1.48,c),.4,'995039',4.08)
                if not b.lod:
                    b.box((4.46,(h-1.48-.91)/2,c),(.52,h-.42,.41),M,'6b4140')
                    for y in (-.84,h-1.48):
                        with b.at((4.77,y,c),(45,0,0)):
                            b.box((0,0,0),(.34,.89,.89),M,brass)
                            b.box((.19,0,0),(.16,.44,.44),M,'443440')
            if not b.lod:
                b.box((4.39,.9,1.73),(1.14,10.32,.58),M,'a66037',.078)
                b.box((4.43,1.49,1.81),(1.29,.62,.78),M,'e59445',.1)

def tendril(b,path,t,n=6,l='bark',e=0):
    b.loft([((x,y,z),r,r) for x,y,z,r in path],l,t,n,smooth=False,cap=False,emit=e)

def fungus(b,p,r,tilt,t):
    with b.at(p,r=(0,0,tilt),k=r):
        if b.lod:
            ring(b,0,0,[(1,0),(.24,.86)],t,F,5)
            ribbon(b,.68,(-.04,-.93),(-.04,.93),.28,'b0a884',P,.1)
            return
        ring(b,0,0,[(.18,-.22),(.87,-.14),(1,.02)],'b0a884',P,14,.10,False)
        ring(b,0,0,[(1,.02),(.99,.20),(.86,.45),(.62,.66),(.32,.77),(.03,.80)],t,F,14)
        for j in range(3 if r>1.2 else 1):
            with b.at(r=(0,120*j,0)):
                with b.at((.68,.604,0),(0,0,-39)):
                    b.cyl((0,-.04,0),(0,.034,0),.113,.076,P,'c8bc98',7,False)

def glow(b):
    bark,wood,teal='4a3e36','6e5c4a','6ec8b8'
    deck(b,3.96,.47,'junglebark','94887c')
    for s in sides(b):
        rail(b,3.91,-.54,.95,.88,bark,'bark',.19)
        rail(b,3.795,.89,.59,.51,wood,'bark',.16)
        rail(b,4.36,-.47,.08,.136,teal,P,e=1.12)
        for f in ends(b):
            if b.lod:
                b.box((3.16,-17.51,10),(2.35,32.98,3.33),'bark',bark)
                for i in signs:
                    z=10+(5.55 if i==1 else -9.8)
                    ribbon(b,3.23,(-9,10),(-2,(10+z)*.5),2.21,wood)
                    ribbon(b,3.32,(-2,(10+z)*.5),(-.81,z),1.5,bark)
                b.box((4.2,1,10),(1.14,4.6,1.34),'bark',wood)
            else:
                trunk=[(3.06,-34,10,1.56),(3.28,-26,9.1,1.32),(2.34,-18,10.4,1.8),(3.49,-10,10.52,1.43),(3.4,-5,9.6,1.68),(3.19,-.35,10,1.12)]
                tendril(b,trunk,bark,7,'junglebark')
                # Seat the angled trunks precisely on the cut plane.
                p=b.k['s'][-1]['p']
                p[...,1][p[...,1]<-33]=-34
                tendril(b,[(3.94,-33,10,.32),(3.99,-26,8,.51),(1.33,-18,9,.69),(3.25,-12,11.98,.58),(4.87,-8,10.64,.67),(4.58,-4,9,.83),(4.21,.71,10,.64),(4.56,3.41,9.74,.33)],wood)
                for i in signs:
                    z=10+(5.41 if i==1 else -9.65)
                    p=[(3.05,-12,10,1.04),(3.65,-7,10+i,1.32),(3.25,-3.68,10+i*2.54,1.18),(3.51,-1.93,z*.60+4,.94),(3.42,-1.12,z*.78+2.2,.71),(3.39,-.51,z,.53)]
                    tendril(b,p,wood,6)
                    tendril(b,[(x+r*.92,y,u,.135) for x,y,u,r in p],teal,4,P,1.3)
                for j in range(4):
                    z=j*4
                    if j%2==0:
                        ring(b,4.12,z+1.68,[(.14,1.18),(.32,1.41),(.018,1.87)],teal,P,4,.72,False)
                    tendril(b,[(3.86,-.5,z+.34,.24),(4.12,.81,z+.85,.25),(4.11,1.11,z+1.68,.29),(3.88,.46,z+2.8,.24),(4.1,-.36,z+3.75,.18)],'5e4e40',5)
            fungus(b,(4.62,3.13,9.72),1.58,-12,'6a4a36')
            if not b.lod:
                tendril(b,[(4.15,-.51,9.9,.43),(4.54,.21,10.87,.31),(4.73,1.35,10.82,.25)],'8a7862',5)
                fungus(b,(4.73,1.33,10.82),1.08,-24,'7c5a3c')

def pennant(b,x,y,z,L,H,t,dx):
    # Forked silk with a windward gold panel
    def pt(u,v):
        return (x+dx*u+.32*sin(u*6),y+H*(v-.45+.29*sin(u*7)-.13*u),z+L*u)
    if b.lod:
        face(b,[pt(0,1),pt(0,0),pt(1,.28)],t,F,two=True)
        return
    for a,c in zip((0,.18,.28,.56),(.18,.28,.56,.78)):
        face(b,[pt(a,1),pt(a,0),pt(c,0),pt(c,1)],gold if a==.18 else t,F,two=True)
    for v in (0,1):
        face(b,[pt(.78,v),pt(.78,.5),pt(1,v)],t,F,two=True)

def steppe(b):
    blue,sun,red,rope='186ece','ffb51d','ee3921','e8bf80'
    deck(b,3.86,.29,W,'efbb82',True)
    if b.lod:
        for y in (-5,-15,-25,-33):
            b.box((0,y,0),(8.8,.61,.82),W,oak)
    else:
        for y in range(-5,-34,-7):
            b.box((0,y,0),(9,.45,.73),W,'995638')
            if y==-33: continue
            for i in signs:
                beam(b,(3.65*i,y,.4*i),(-3.65*i,y-6.95,.4*i),.28,oak)
    for s in sides(b):
        rail(b,3.7,-.43,.61,.53,'985337')
        rail(b,3.66,.52,.16,.18,rope,'leather')
        rail(b,3.635,1.11,.27,.22,rope,'leather')
        x=4.07
        b.box((x,-17,0),(1.03,34,1.03),W,'95523c',taper=.75)
        b.box((x,5,0),(.79,10.19,.78),W,'b8733e',taper=.5)
        pennant(b,x,9.23,0,6.52,1.47,red,1.35)
        if not b.lod:
            pennant(b,x,8.11,0,4.3,.77,sun,1.78)
            for y,h,t in ((.23,1.91,blue),(1.34,.33,sun),(6.48,1.28,blue),(7.28,.41,sun),(7.72,.4,red),(9.93,.29,sun)):
                ring(b,x,0,[(.55,y-h/2),(.55,y+h/2)],t,F,7)
            ring(b,x,0,[(.22,10),(.36,10.43),(.04,11.43)],sun,M,6)
            for z in range(-15,16,2):
                b.box((3.7,.32,z),(.26,2.07,.25),W,'ba753f')
                b.box((3.7,1.09,z),(.358,.32,.38),F,red if z%4==1 else blue)
                if s==1: b.box((0,-.41,z),(8.59,.3,.36),W,'97583d')
        if not b.lod:
            for y in (-5,-12,-19,-26,-33):
                ring(b,x,0,[(.79,y-.42),(.79,y+.43)],blue,F,6,cap=False)
        for f in ends(b):
            if not b.lod:
                beam(b,(x,-5,0),(3.64,-.47,4.02),.49,'ac6639')
            for i in range(0,16,4 if b.lod else 2):
                y=lambda u:1.54+5.76*(1-u/16)**2
                j=i+(4 if b.lod else 2)
                # Square cable section, perpendicular to the road at the join
                v=[(a,y(u)+d,u) for u in (i,j) for a,d in ((3.69,-.12),(3.92,-.12),(3.92,.12),(3.69,.12))]
                b.poly(v,[(k,(k+1)%4,4+(k+1)%4,4+k) for k in range(4)],'leather',rope)
                if i>0:
                    if b.lod: ribbon(b,3.79,(-.18,i),(y(i),i),.2,oak)
                    else:
                        b.box((3.77,y(i)*.5-.14,i),(.112,y(i)+.39,.112),'leather',rope)
                        if i<12:
                            pennant(b,3.82,y(i)-.24,i,1.65,.72,[red,blue,sun][(i//2)%3],1.25)


class Span(B):
    def bake_ao(self,k,*args):
        super().bake_ao(k,*args)
        # Kit bakes each tile alone. Average the shading of mating vertices.
        seam={}
        for d in k.get('s',[]):
            pts=d['p']
            for i,j in np.argwhere(np.isclose(abs(pts[...,2]),16)):
                key=(*pts[i,j,:2].round(4),*d['n'][i,j,:2].round(3))
                seam.setdefault(key,[]).append(d['c'][i,j])
        for group in seam.values():
            a=sum(v[3] for v in group)/len(group)
            for v in group: v[3]=a

# Fit the automatically projected UVs to whole repeats across a span.
scales={L[name]:scale for name,scale in SC.items() if name in L}
def periodic(k):
    for d in k['s']:
        scale=scales.get(d['u2'][0,0,0],2)
        axes=np.argmax(abs(d['n'][:,0])*[1,1.02,1.01],axis=1)
        factor=round(32/scale)*scale/32
        if factor==1: continue
        d['uv']=d['uv'].copy()
        for i in (0,1):
            m=(axes==i)&np.all(np.isclose(d['uv'][...,i]*scale,d['p'][...,2]),axis=1)
            d['uv'][m,:,i]*=factor

def verify(k,limit,span):
    p=np.concatenate([d['p'] for d in k['s']])
    assert len(p)<=limit, (len(p),limit)
    print('  ',len(p),'triangles',p.min((0,1)).round(3),p.max((0,1)).round(3))
    assert np.isfinite(p).all()
    if not span: return
    v=p.reshape(-1,3)
    assert abs(v[:,2]).max()<=16.00001 and np.isclose(v[:,1].min(),-34)
    road=v[(v[:,1]>.012)&(v[:,1]<2.5)]
    assert min(abs(road[:,0]))>=3.49999,road[np.argmin(abs(road[:,0]))]
    def section(z):
        return set(map(tuple,v[np.isclose(v[:,2],z),:2].round(5)))
    assert section(16)==section(-16),section(16)^section(-16)
    assert any(y==0 for x,y in section(16))
    top=p[np.all(np.isclose(p[...,1],0),axis=1)]
    assert top[...,2].min()==-16 and top[...,2].max()==16
    assert np.ptp(top[...,0])>=7
    periodic(k)

def build(fn):
    b=Span(17)
    b.lod=False
    fn(b)
    b.lod=True
    with b.far(): fn(b)
    print(fn.__name__, 'near / far',flush=True)
    verify(b.k,4800,fn!=end)
    verify(b.farv,350,fn!=end)
    if fn!=end:
        assert len(b.col)==3
        assert np.isclose(b.col[0][...,1].max(),0)
        assert all(np.isclose(abs(c[...,0]).min(),3.5) for c in b.col[1:])
    b.save('br_'+fn.__name__,3.5,20,ground=False)

if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for fn in (down,north,sand,lamp,kiln,glow,steppe,end):
        if not args or fn.__name__ in args: build(fn)

