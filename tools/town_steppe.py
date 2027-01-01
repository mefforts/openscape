"""Winter quarters of the riders. Y up. Run in background Blender.
Optional arguments after -- : short names, draft, eye, reverse, dusk, distant, street.
"""
import os, sys
from math import sin, cos, pi, tan, atan2, degrees, radians, hypot, sqrt
from contextlib import nullcontext
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
from kit import B, hexc, norm, frame, GAME
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
W='planks'
F='fabric'
M='brushed'
L='leather'
R='lightrock'
oak='694536'
heart='442e29'
coal='292128'
iron='393438'
bronze='a47a50'
horn='d3b98c'
red='8b3b39'
ink='38374c'
oat='cbb99d'
ash='978b7d'
smoke='645961'
rocks=['72675f','8e8072','756f6a','5f5855','88786b','75675c']
wood=['754b34','82583e','57392f','624134','956a48']
both=(-1,1)
def tone(t,f):
    return np.minimum(1,hexc(t)*f)
def pos(a,r,y):
    return np.array([sin(a)*r,y,cos(a)*r])
def far(b):
    return b.cur is b.farv
def col(b,p,size):
    if not far(b): b.colbox(p,size)
def small(b,on=True):
    return b.detail() if on else nullcontext()
def tube(b,points,r,t=heart,l=L,n=5,cap=True):
    if np.isscalar(r): r=[r]*len(points)
    if far(b): n=min(n,7 if max(r)>.6 else 4)
    with small(b,max(r)<.076):
        b.loft([(p,w,w,None) for p,w in zip(points,r)],l,t,n,cap=cap)
def skin(b,grid,layer,t,wrap=False,smooth=True,uv=None):
    # u runs along a hem, v up the weave. Share normals only within a cut piece.
    g=np.asarray(grid)
    h,w=g.shape[:2]
    k=np.arange(h*w).reshape(h,w)
    u=k[:-1] if wrap else k[:-1,:-1]
    v=np.roll(k[:-1],-1,axis=1)[:,:u.shape[1]]
    ix=np.stack((u,v,v+w,u,v+w,u+w),-1).reshape(-1,3)
    p=g.reshape(-1,3)[ix]
    nn=None
    if smooth:
        a=np.zeros((h*w,3))
        q=norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        for i in range(3): np.add.at(a,ix[:,i],q)
        nn=norm(a)[ix]
    if np.ndim(t)==3: t=np.asarray(t).reshape(-1,3)[ix]
    if uv is not None: uv=np.asarray(uv).reshape(-1,2)[ix]
    b.tri(p,nn,uv,layer,t)
def fan(b,ring,layer,t,flip=False):
    p=np.array(ring[::-1] if flip else ring)
    b.tri([[p[0],p[i],p[i+1]] for i in range(1,len(p)-1)],None,None,layer,t)
def beam(b,p,q,w,d=None,t=oak,l=W,cut=.13):
    # Long adzed corners and unsmoothed end grain
    d=d or w
    x,y,z=frame(np.subtract(q,p))
    if abs(z[1])>.9: x,y=y,-x
    a=w*.5; c=d*.5; e=min(a,c)*cut*2
    pts=[(-a+e,-c),(a-e,-c),(a,-c+e),(a,c-e),(a-e,c),(-a+e,c),(-a,c-e),(-a,-c+e)] if cut and not far(b) else [(-a,-c),(a,-c),(a,c),(-a,c)]
    # cross section for a horizontal beam along X has width in Z
    s=np.array([x*u+y*v for u,v in pts])
    with small(b,max(w,d)<.15):
        skin(b,[s+p,s+q],l,t,True,False)
        fan(b,s+p,l,t,True)
        fan(b,s+q,l,t)
def box(b,p,size,t=oak,l=W,e=.024):
    with small(b,sorted(size)[1]<.15):
        b.box(p,size,l,t,e if not far(b) else 0)
def stone(b,p,size,t=None,l=R,n=7):
    a,h,c=np.array(size)*.5
    r=b.r
    pts=[pos(i*2*pi/n+r.uniform(-.13,.13),r.uniform(.94,1.11),0)*[a,0,c] for i in range(n)]
    grid=[np.array([p+v*k+[0,h*(y+r.uniform(-.11,.11)),0] for v in pts]) for y,k in [(-1,.83),(-.53,1),(.59,.97),(1,.77)]]
    if t is None: t=r.choice(rocks)
    skin(b,grid,l,t,True,False)
    fan(b,grid[-1],l,t)
    fan(b,grid[0],l,t,True)
def disk(b,y0,y1,r,t,l=W,n=14,rt=None):
    b.cyl((0,y0,0),(0,y1,0),r,rt,l,t,n,smooth=False)
def lamp(b,p,k=1,compact=False):
    with b.at(p,k=k):
        if far(b):
            b.box((0,0,0),(.29,.44,.28),'paint','ffb45d',emit=1.5)
            return
        b.mark('warm',(0,0,0))
        b.lathe([(.121,-.23),(.197,.06),(.15,.225)],'paint','ffae52',7,emit=1.65)
        disk(b,-.29,-.20,.16,iron,M,8)
        disk(b,.18,.31,.235,iron,M,8,.08)
        with b.detail():
            tube(b,[(0,.28,0),(0,.53,0)],.028,coal,M)
            for i in range(3 if compact else 6):
                a=i*pi/(1.5 if compact else 3)
                tube(b,[pos(a,.14,-.24),pos(a,.204,.055),pos(a,.17,.21)],.018,bronze,M,4)
            disk(b,-.39,-.28,.04,bronze,M,6,.1)
def hornbow(b,x,y,z,k=1,t=horn):
    for s in both:
        with b.at((s*x,y,z),k=(s*k,k,k)):
            tube(b,[(0,0,0),(.33,.035,0),(.6,.16,0),(.79,.38,-.04),(.84,.65,-.13)],
                 [.16,.155,.12,.074,.012],t,'palebark',8)
def braid(b,w,h,num):
    # Single woven band with hooked lozenges
    box(b,(0,0,0),(w,h,.08),red,F)
    with b.detail():
        for i in range(num):
            x=w*((i+.5)/num-.5)
            for u,z,t in ((.46,.039,ink),(.31,.051,horn),(.16,.063,red)):
                with b.at((x,0,z)):
                    rim=[(-w/num*u,0,0),(0,-u*h,0),(w/num*u,0,0),(0,u*h,0)]
                    b.tri([[rim[i-1],rim[i],(0,0,.028)] for i in range(4)],None,None,F,t)
def door(b,z,lamps=(-1,),k=1,crest=True,plain=False):
    with b.at((0,0,z),k=k):
        col(b,(0,1.28,-.235),(2.02,2.75,.86))
        col(b,(0,.03,.41),(2,.26,.81))
        if far(b):
            box(b,(0,1.35,-.17),(2.12,2.7,.79),heart)
            box(b,(0,1.22,.26),(1.32,2.27,.12),oak)
            box(b,(0,2.55,.26),(2.62,.34,.42),heart if plain else red,F)
            for s in lamps: lamp(b,(s*1.19,2,.55))
            return
        stone(b,(0,-.06,.28),(2.34,.47,1.23),'897b69',n=9)
        stone(b,(-.18,-.055,.89),(1.79,.24,.66),'786c5e')
        box(b,(0,1.25,-.38),(1.64,2.56,.62),coal)
        for i in range(6):
            box(b,((i-2.5)*.22,1.247,-.04),(.218,2.21,.135),wood[(i+1)%5])
        for s in both:
            x=s*.846
            box(b,(x,1.32,-.12),(.39,2.59,.92),heart,e=.05)
            box(b,(x,1.36,.345),(.259,2.25,.11),wood[1])
            for y in (.38,2.21):
                box(b,(x,y,.04),(.486,.29,.83),oak)
            with b.detail():
                for y in (.69,1.86):
                    box(b,(s*.39,y,.069),(.61,.128,.089),iron,M)
                    for dx in (.19,.5): tube(b,[(s*dx,y,.10),(s*dx,y,.142)],.039,bronze,M,6)
                for y in (.81,1.32,1.83):
                    with b.at((x,y,.41),k=(.24,.45,1)): b.extr([(-.5,0),(0,.5),(.5,0),(0,-.5)],.07,W,bronze)
                box(b,(s*.747,1.3,.405),(.039,1.86,.054),horn)
            beam(b,(x,2.04,.18),(s*1.29,2.57,.18),.25,.22,oak)
        with b.detail():
            tube(b,[(.219,1.33,.01),(.219,1.33,.145)],.093,iron,M,8)
            tube(b,[(.22+sin(i*pi/5)*.095,1.24+.105*cos(i*pi/5),.161) for i in range(11)],.022,bronze,M)
        box(b,(0,2.51,-.064),(2.62,.353,1.09),heart,e=.046)
        if not plain:
            with b.at((0,2.51,.49)): braid(b,2.25,.27,7)
        for s in both:
            beam(b,(0,2.74,0),(s*1.52,2.86,.02),1.15,.19,wood[1])
        if crest: hornbow(b,0,2.821,.48,.72)
        for s in lamps:
            box(b,(s*1.19,2.51,.45),(.16,.16,.66),iron,M)
            lamp(b,(s*1.19,1.98,.69))
def window(b,z,y=1.58,w=.81,h=.94,shutter=False):
    with b.at((0,y,z)):
        if far(b):
            box(b,(0,0,.08),(w+.36,h+.35,.25),coal)
            b.tri([[(-w/2,-h/2,.216),(w/2,-h/2,.216),(w/2,h/2,.216)],[(-w/2,-h/2,.216),(w/2,h/2,.216),(-w/2,h/2,.216)]],None,None,'paint','f9a04b',emit=.8)
            return
        # The wall is cut away. Only the upright outward face is tagged.
        box(b,(0,0,-.41),(w+.22,h+.22,.18),coal)
        b.tri([[(-w/2,-h/2,-.303),(w/2,-h/2,-.303),(w/2,h/2,-.303)],
               [(-w/2,-h/2,-.303),(w/2,h/2,-.303),(-w/2,h/2,-.303)]],None,None,'paint','ffa853',emit=.8)
        for s in both:
            beam(b,(s*(w/2+.084),-h/2-.14,-.17),(s*(w/2+.084),h/2+.11,-.17),.185,.58,oak)
            box(b,(0,s*(h/2+.084),-.111),(w+.56,.186,.76),heart if s<0 else wood[1])
        with b.detail():
            box(b,(0,0,-.25),(.052,h,.086),heart)
            box(b,(0,.13,-.25),(w,.045,.073),heart)
        if shutter:
            with b.at((w/2+.36,0,.089),(0,18,3)):
                box(b,(0,0,0),(.435,h+.13,.115),wood[0])
                for s in both: beam(b,(-.2,s*.28,.07),(.2,s*.28,.07),.074,.11,iron,M)
def chimney(b,x,z,y,h):
    with b.at((x,y,z)):
        col(b,(0,h/2,0),(.64,h,.64))
        box(b,(0,h/2,0),(.55,h,.55),'504543','basalt')
        if far(b):
            box(b,(0,h,0),(.89,.28,.89),iron)
            return
        n=max(3,round(h/.32))
        for i in range(n):
            stone(b,(.065*i/n,(i+.5)*h/n,0),(.94-i/n*.21,h/n*1.23,.89-i/n*.2),tone(b.r.choice(rocks),1-i/n*.58))
        stone(b,(.06,h,0),(.96,.23,.91),iron)
        disk(b,h,h+.23,.27,coal,M,9,.236)
        disk(b,h+.21,h+.28,.29,iron,M,9)

def foundation(b,a,n,skip=(),floor=-1.5,rich=True):
    r=a/cos(pi/n)
    b.lathe([(r+.055,floor),(r,.49)],'rubble','554d49',n,phase=pi/2-pi/n,smooth=False)
    if far(b): return
    for i in range(n):
        if i in skip: continue
        with b.at(r=(0,i*360/n,0)):
            w=2*a*tan(pi/n)
            for j in range(2 if rich else 1):
                count=max(2,round(w/(1 if not j else 1.35)))
                for m in range(count):
                    x=w*((m+.5)/count-.5)+b.r.uniform(-.06,.06)
                    stone(b,(x,.088+j*.289,a+.036),(w/count*1.23,.43-j*.083,.54),l='mossrock' if i in (n//2,n//2+1) and not j else R,n=6)
            if rich:
                stone(b,(b.r.uniform(-w*.4,w*.4),-.079,a+.23),(w*.61,.4,.69),'605543','lightearth',6)
def walls(b,a,h,n,windows,entry=True,base=.37,t=oat,l=F,rail=True,hide=(),lattice=()):
    w=2*a*tan(pi/n)
    for i in range(n):
        ang=360*i/n
        with b.at(r=(0,ang,0)):
            wi=i in windows
            doorbay=entry and i==0
            if i%(max(1,n//8))==0 or n<16:
                col(b,(0,(base+h)/2,a*.69),(w*1.03,h-base,.65*a))
            if far(b):
                if wi: window(b,a,(base+h)*.5)
                continue
            if i in hide: continue
            y=(base+h)*.5
            xhole=.468 if wi else .905
            edges=[(-w/2-.04,w/2+.04,base,h)]
            if wi or doorbay:
                edges=[(-w/2-.04,-xhole,base,h),(xhole,w/2+.04,base,h)]
                if wi: edges.extend([(-xhole,xhole,base,y-.52),(-xhole,xhole,y+.52,h)])
                elif h>2.56: edges.append((-xhole,xhole,2.56,h))
            c=tone(t,b.r.uniform(.82,1.06))
            for x0,x1,y0,y1 in edges:
                if x1<=x0 or y1<=y0: continue
                if l==W:
                    count=max(1,round((x1-x0)/.36))
                    for j in range(count):
                        box(b,(x0+(x1-x0)*(j+.5)/count,(y0+y1)*.5,a-.113),((x1-x0)/count,y1-y0,.23),b.r.choice(wood))
                    continue
                # Pulled in at pegs, bellied at the hem. Return edges close onto neighbouring bays.
                grid=[]; colors=[]
                for v,d,f in [(0,-.128,.38),(0,.044,.52),(.12,.101,.74),(.38,.023,.96),(.69,.065,1),(.96,-.02,.74),(1,-.13,.55)]:
                    line=[]; cc=[]
                    for j in range(6):
                        u=j/5
                        line.append((x0+(x1-x0)*u,y0+(y1-y0)*v-.066*sin(pi*u)*sin(v*pi),a+d+.044*sin(9*u+.8*v+i)*sin(pi*u)))
                        cc.append(tone(c,f*(.92+.08*sin(9*u+i))))
                    grid.append(line);colors.append(cc)
                skin(b,grid,l,colors)
                for j in (0,-1): fan(b,[row[j] for row in grid],l,c,j==0)
            if wi: window(b,a,y,shutter=(i%3==1))
            if not doorbay and rail:
                for yy in [base+.25,h-.29]:
                    tube(b,[(-w/2-.075,yy,a+.08),(0,yy-.065,a+.125),(w/2+.075,yy,a+.08)],.047,heart,'thatch')
            if i in lattice:
                for s in both:
                    beam(b,(-w*.46,base+.12 if s==1 else h-.21,a+.155),(w*.46,h-.21 if s==1 else base+.12,a+.155),.15,.135,wood[0])
            beam(b,(w*.5,base-.09,a),(w*.5-.034,h+.055,a),.186,.198,heart)
    if far(b):
        b.lathe([(a/cos(pi/n),base-.07),(a/cos(pi/n),h)],l,t,n,phase=pi/2-pi/n,smooth=False)
    col(b,(0,(h-1.5)/2,0),(a*1.39,h+1.5,a*1.39))
    if base<.6:
        for i in range(3):
            with b.at(r=(0,60*i,0)): col(b,(0,-.58,0),(2*a,.0+1.84,a*.78))
def roof(b,r,y,rise,cap,n,t=oat,lean=.23,ties=(),thin=False,foot=.23,top=True):
    # y is the eave line. The crown is pulled downwind by lean metres.
    def at(a,v,u=.0,dy=0,dr=0):
        f=sin(pi*u)
        rr=r+(cap-r)*v+dr
        sag=(.15+.05*cos(a*3))*f*(1-v)+.13*sin(v*pi)
        irregular=(.115*sin(3*a+.2)+.06*sin(5*a))*(1-v)
        return pos(a,rr+.035*sin(11*a)*(1-v),y+v*rise+dy+irregular-sag)+[lean*v*v,0,0]
    if far(b):
        count=min(n,12)
        grid=[[at(2*pi*i/count,v,.43,dy,dr) for i in range(count)] for v,dy,dr in [(0,-.24,-.12),(0,.16,0),(.57,.06,0),(1,.045,0)]]
        skin(b,grid,F,[[tone(t,f)]*count for f in (.32,.86,1,.31)],True)
        fan(b,grid[0],W,heart,True)
    else:
        disk(b,y-.295,y-.18,r-.284,heart,W,n)
        for i in range(n):
            cloth=tone(t,b.r.uniform(.83,1.07))
            grid=[];cc=[];uv=[]
            sections=[(0,-.23,-.28,.36),(0,-.22,-.01,.45),(0,-.14,.06,.69),(0,.109,.068,.86),(.055,.172,.021,.99),(.32,.105,0,1),(.67,.05,0,.82),(.89,.04,.0,.51),(1,.04,0,.29)]
            if thin: sections=sections[:2]+sections[3:5]+sections[6::2]
            for v,dy,dr,f in sections:
                row=[];colors=[];tex=[]
                count=3 if thin else 5
                for j in range(count):
                    u=j/(count-1)
                    a=(i+u*1.034-.017)*2*pi/n
                    g=sin(u*pi)
                    row.append(at(a,v,u,dy+.056*cos(u*4*pi+i)*g*(1-v)+.017*(i%2),dr+.065*(u-.5)*(1-v)))
                    colors.append(tone(cloth,f*(.82 if j==0 else 1)))
                    tex.append((u*2*pi*r/n*1.8,(v*(r-cap)+dy)*-2))
                grid.append(row);cc.append(colors);uv.append(tex)
            skin(b,grid,F,cc,uv=uv)
            for j in (0,-1):
                seq=[row[j] for row in grid]
                # small rolled return on the underside of each lap
                skin(b,[seq,[p-[0,.109,0] for p in seq]][::1 if j==0 else -1],F,tone(cloth,.61),smooth=False)
        for i in range(1,n,2 if not thin or ties else 4):
            if i in (1,n-1) and not top and y<4: continue
            a=2*pi*i/n
            path=[at(a,v,0,dy,dr) for v,dy,dr in [(1,.097,0),(.69,.12,0),(.3,.17,0),(.05,.224,.04),(0,.13,.108),(0,-.18,.116)]]
            if i-1 in ties and i!=n-1:
                end=pos(a,r+.179,foot)
                path.extend([(path[-1]*.42+end*.58)+pos(a,.04,-.065),end])
                stone(b,end,(.53,.54,.49),n=6)
                with b.at(end,(0,degrees(a),0)):
                    tube(b,[(-.18,.17,.01),(-.21,.06,.136),(0,-.07,.23),(.224,.07,.1),(.19,.13,0)],.042,heart)
            else: path.append(at(a,0,0,-.24,-.19))
            tube(b,path,.055 if r<5 else .073,heart,L,5)
    div=6 if r<2.5 else 8 if r<5 else 12
    for i in range(div):
        a=2*pi*i/div
        with b.at(r=(0,360*i/div,0)):
            with b.at((sin(pi/2-a)*lean*.25,y+rise*.5-.25,(r+cap)/2),(degrees(atan2(rise,r-cap)),0,0)):
                col(b,(0,0,0),(2*r*tan(pi/div)*.86,.56,hypot(r-cap,rise)+.22))
    with b.at((lean,y+rise,0)):
        col(b,(0,0,0),(cap*1.82,.59,cap*1.82))
        disk(b,-.16,.24,cap*1.08 if top else cap*.91,coal,W,8 if far(b) else 12,cap if top else cap*.89)
        if not top: return
        disk(b,.222,.41,cap*1.1,heart,W,8 if far(b) else 12,cap*.94)
        if not far(b):
            disk(b,.11,.38,.87*cap,'241f22','basalt',12)
            for i in range(10):
                with b.at(r=(0,i*36,0)):
                    beam(b,(0,.05,cap),(0,.37,cap*.98),.138,.151,wood[1])
                    beam(b,(0,.44,cap),(0,.51,.005),.117,.134,oak)
def body(b,a,h,n,wi,r,rise,cap,t=oat,lean=.19,rich=True):
    foundation(b,a,n,[0],rich=rich)
    walls(b,a,h,n,wi,t=t,lattice=[i for i in (2,n-2,n//2) if i not in wi])
    roof(b,r,h,rise,cap,n*2,t,lean,[i for i in (2,6,n*2-2,n*2-6) if i not in (0,n*2)])
def patina(b):
    # Dark splash line, rain runs in the warp and lichen in north-facing stone.
    # The alpha channel is left to the kit's occlusion bake.
    from kit import L as layers
    for group in (b.k,b.detv,b.farv):
        for d in group.get('s',[]):
            if d['u2'][0,0,1]: continue
            x,y,z=d['p'].transpose(2,0,1)
            coat=np.clip((.81-y)*.58,0,.46)
            f=.979-.055*np.sin(x*6+z*3+y*1.8)-coat
            kind=int(d['u2'][0,0,0])
            if kind in (layers[F],layers[W]):
                f-=.17*np.maximum(0,np.sin(8*x+11*z+.33*y))**6
            d['c'][...,:3]*=f[...,None]
            if kind in (layers[R],layers['mossrock']):
                moss=np.clip(-d['n'][...,2]*.98-y*.52,0,1)*.39
                d['c'][...,:3]*=1-moss[...,None]*[.81,.196,.94]

def out(b,name):
    b.even();b.save(name,0 if 'draft' in args else 1.45,18)
    ds=b.k['s']+b.detv.get('s',[])
    v=np.concatenate([d['p'] for d in ds]).reshape(-1,3)
    print('CHECK',name,len(v)//3,sum(len(d['p']) for d in b.farv['s']),len(b.col),v.min(0).round(2),v.max(0).round(2),flush=True)

def build(key,fn):
    b=B(369+ord(key[-1]))
    fn(b)
    with b.far(): fn(b)
    patina(b)
    out(b,fullname(key))
def fullname(key):
    return 'tk_gate_steppe' if key=='gate' else ('hm' if key.isdigit() else 'hs')+'_steppe_'+key



def proof(keys,view):
    """Use preview's shader on the exported files, with the road surface at zero."""
    import bpy
    from mathutils import Vector
    old=sys.argv
    sys.argv=['--']
    import preview as pv
    sys.argv=old
    sc=pv.S
    sc.render.threads_mode='FIXED'
    sc.render.threads=10
    sc.cycles.max_bounces=2
    night=view in ('dusk','night')
    street=view in ('street','night')
    distant=view=='distant'
    sc.cycles.samples=5 if street else (3 if 'draft' in args else 5)
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=94
    sc.view_settings.look='AgX - Medium High Contrast'
    world=bpy.data.worlds.new('high plain')
    world.use_nodes=True
    bg=world.node_tree.nodes['Background']
    bg.inputs[0].default_value=(.042,.072,.17,1) if night else (.42,.56,.79,1)
    bg.inputs[1].default_value=.93 if night else .83
    sc.world=world
    def light(where,kind,power,color):
        d=bpy.data.lights.new(kind,kind)
        d.energy=power
        d.color=color
        ob=bpy.data.objects.new(kind,d)
        sc.collection.objects.link(ob)
        ob.location=where
        if kind=='SUN':
            ob.rotation_euler=(1.03,0,-.77)
            d.angle=.091
        else: d.shadow_soft_size=.26
    def init():
        for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
        bpy.ops.mesh.primitive_plane_add(size=600,location=(0,0,0))
        g=bpy.context.object
        if street:
            g.scale.y=.16
            g.location.y=-25
        mat=bpy.data.materials.new('earth')
        mat.use_nodes=True
        mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.139,.108,.088,1)
        g.data.materials.append(mat)
        light((0,0,24),'SUN',.87 if night else 4.2,(.55,.69,1) if night else (1,.82,.64))
    def load(key,dx=0,dz=0):
        bpy.ops.import_scene.gltf(filepath=os.path.join(GAME,'models',fullname(key)+'.glb'))
        obs=list(bpy.context.selected_objects)
        keep=[]
        for o in obs:
            base=o.name.split('.')[0]
            o.location+=Vector((dx,dz,0))
            if base.startswith('at_warm') and night:
                light(o.location,'POINT',145,(1,.38,.102))
            if o.type!='MESH': continue
            if base not in (('far',) if distant else ('mesh','det')):
                o.hide_render=True
                continue
            keep.append(o)
            pv.opt.update(_col=o.data.color_attributes[0].name,_uv=o.data.uv_layers[1].name)
            for s in o.material_slots:
                s.material=pv.material('s')
                if not night:
                    for node in s.material.node_tree.nodes:
                        if node.type=='MATH' and node.operation=='MULTIPLY': node.inputs[1].default_value=-.32
        bpy.context.view_layer.update()
        p=np.array([o.matrix_world@Vector(c) for o in keep for c in o.bound_box])
        return p.min(0),p.max(0)
    def shot(name,eye,target,width,height,span):
        cam=bpy.data.cameras.new('lens')
        co=bpy.data.objects.new('camera',cam)
        sc.collection.objects.link(co)
        sc.camera=co
        co.location=eye
        v=Vector(target)-co.location
        co.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
        cam.lens=36*v.length/span
        if street:
            cam.type='ORTHO'
            cam.ortho_scale=span
            cam.shift_y=8.1/span
        cam.clip_end=500
        sc.render.resolution_x=width
        sc.render.resolution_y=height
        path=os.path.join(pv.OUT,name+'.jpg')
        sc.render.filepath=path
        bpy.ops.render.render(write_still=True)
        return path
    if street:
        init()
        x=0
        centres=[]
        for key in keys:
            lo,hi=load(key)
            dx=x-lo[0]
            for o in list(bpy.context.selected_objects):
                o.location+=Vector((dx,-lo[1],0))
            # move the point lights attached to this house too
            for o in sc.objects:
                if o.type=='LIGHT' and o.data.type=='POINT' and not o.get('placed'):
                    o.location+=Vector((dx,-lo[1],0));o['placed']=True
            x+=hi[0]-lo[0]+1.6
        return shot("street_night" if night else "street",(x/2,-12,1.7),(x/2,0,-.22),3840,556,x+3)
    for key in keys:
        init()
        lo,hi=load(key)
        x,z,y=(lo+hi)*.5
        h=hi[2]
        width=hi[0]-lo[0]
        span=max(width*1.29,h*1.21)
        a={'eye':.28,'reverse':-2.38,'dusk':-.23,'distant':.42,'front':0,'detail':-.42}[view]
        dist=80 if distant else 10+(hi[1]-lo[1])*.5
        if view=='detail': dist=6+(hi[1]-lo[1])*.5;span=7
        eye=(x+sin(a)*dist,z-cos(a)*dist,1.7 if view!='reverse' else .9*h)
        side=480 if 'draft' in args else (620 if view in ("distant","dusk","reverse") else 800)
        shot(key+'_'+view,eye,(x,z,h*.46 if view!='detail' else 1.85),side,side,span)


def collar(b,r,y,rise,cap,lean,t=smoke,n=24):
    # Short outer felt cape, smoke-stained at the smoke hole
    grid=[];cc=[]
    for v,dy,f in ((.53,-.097,.42),(.528,.073,.79),(.58,.125,1),(.84,.143,.68),(1,.12,.35)):
        row=[]
        for i in range(n):
            a=i*2*pi/n
            u=v+(.056*sin(a*5)+.022*sin(11*a))*(1-v)*2
            row.append(pos(a,r+(cap-r)*u,y+rise*u+dy+.04*sin(3*a))+[lean*u*u,0,0])
        grid.append(row);cc.append([tone(t,f)]*n)
    skin(b,grid,F,cc,True)
def jar(b,p,h=.72,t='985d44'):
    with b.at(p,k=h):
        if far(b): disk(b,0,.89,.34,t,'plaster',5); return
        b.lathe([(.25,0),(.38,.28),(.398,.61),(.29,.78),(.208,.84),(.23,.94),(.163,.96),(.14,.79)],'plaster',t,10,sq=.94)
        disk(b,.74,.82,.151,coal,'paint',8)
        with b.detail(): disk(b,.886,.937,.239,heart,L,10)
def bench(b,x,z,w=1.65,y=.6):
    with b.at((x,0,z)):
        col(b,(0,y*.5,0),(w,y,.67))
        box(b,(0,y-.075,0),(w,.16,.64),wood[1])
        for s in both: box(b,(s*w*.354,(y-1.62)*.5,0),(.22,y+1.36,.52),heart)
        if far(b):return
        beam(b,(-w*.44,y*.52,0),(w*.44,y*.52,0),.185,.185)
        for s in both: beam(b,(s*w*.36,y*.27,0),(s*w*.13,y-.14,0),.13,.13,wood[1])
def pile(b,p,count=5):
    with b.at(p):
        col(b,(0,.53,0),(count*.303,1.18,1.08))
        if far(b):
            box(b,(0,.52,0),(count*.29,1.04,1),heart)
            return
        for j in range(4):
            for i in range(count-j):
                x=(i-(count-1-j)*.5)*.31
                y=.14+.264*j
                tip=.526+b.r.uniform(-.088,.095)
                tube(b,[(x,y,-.62),(x,y,tip)],.16,b.r.choice(wood),'bark',7)
                with b.detail(): tube(b,[(x,y,tip-.015),(x,y,tip+.014)],.127,'b9895b','palebark',7)
        for s in both: beam(b,(s*count*.158,-.34,.22),(s*count*.164,.75,.22),.126,.142,oak)
def pennon(b,p,w,h,t=red):
    # split swallow tail in the prevailing wind
    with b.at(p):
        count=4 if far(b) else 9
        rows=[]
        for k in range(3):
            u=k/2
            rows.append([(w*v*(1-.32*u*(1-u)*v**4*3),-h*(u+.22*v+.11*sin(5*v)*v)-v*.17,.17*sin(8*v+u)*v) for v in np.linspace(0,1,count)])
        for s in both:
            skin(b,np.array(rows)[::s]+[0,0,s*.013],F,t)
        if not far(b):
            for j in (0,-1): tube(b,rows[j],.023,t,F,4)
def standard(b,x,z,y,h,k=1,flag=0):
    with b.at((x,y,z)):
        tube(b,[(0,0,0),(0,h,0)],[.123*k,.081*k],heart,W,7)
        col(b,(0,h*.5,0),(.22*k,h,.22*k))
        with b.at((0,h,0),k=k):
            tube(b,[(0,-.09,0),(0,.25,0),(0,.76,0)],[.085,.169,.009],bronze,M,6)
            if flag:pennon(b,(0,-.08,0),flag,.54)
            if far(b):
                disk(b,-1.59,-.31,.35,coal,'fur',6,.16)
                return
            disk(b,-.4,-.09,.25,bronze,M,8,.129)
            for j in range(7):
                a=j*2*pi/7
                tube(b,[pos(a,.114,-.34),pos(a,.242,-.63),pos(a,.31,-1.15)+[.19,0,0],pos(a,.372,-b.r.uniform(1.43,1.94))+[.38,0,0]],[.081,.148,.101,.015],b.r.choice([coal,heart,'51413a']),'fur',6)
            for j in range(2):
                disk(b,-.42-j*.21,-.37-j*.21,.26+j*.044,bronze,M,9)
def canopy(b,x,z,w,d,y,fall,t=ash,legs=True):
    # rear spar at z, front edge at z+d
    with b.at((x,0,z)):
        count=max(4,round(w/.49))
        for s in both:
            a=s*(w/2-.2)
            if legs:
                beam(b,(a,-1.5,d-.22),(a-.08,y-fall+.18,d-.22),.212,.24,heart)
                col(b,(a,(y-fall-1.5)/2,d-.22),(.23,y-fall+1.5,.23))
                if not far(b):
                    beam(b,(a,y-fall-.89,d-.22),(a-s*.81,y-fall-.081,d-.22),.15,.175,wood[1])
                    stone(b,(a,.085,d-.22),(.52,.58,.5))
            beam(b,(a,y-.11,0),(a,y-fall-.1,d+.09),.175,.164,oak)
        beam(b,(-w*.5-.06,y-fall-.278,d-.21),(w*.5+.06,y-fall-.278,d-.21),.2,.2,heart)
        with b.at((0,y-fall*.5-.094,d*.5),(degrees(atan2(fall,d)),0,0)): col(b,(0,0,0),(w,.23,hypot(d,fall)))
        grid=[]
        seg=4 if far(b) else min(28,count*2)
        for u,dy in [(0,.13),(.54,-.028),(.972,.117),(1.01,.026),(1.015,-.19),(.965,-.252),(.54,-.31),(0,-.17),(-.02,0),(0,.13)]:
            row=[]
            for j in range(seg+1):
                v=j/seg
                row.append(((v-.5)*w,y-u*fall+dy-.058*(j%2)-.147*sin(pi*v)+.069*sin(v*8)*u,u*d))
            grid.append(row)
        skin(b,grid[::-1],F,t)
        for j in (0,-1):
            fan(b,[row[j] for row in grid[:-1]],F,t,j==-1)
        if not far(b):
            for j in range(2,seg,6):
                tube(b,[row[j] for row in grid[:6]],.046,heart,L,4)
            tube(b,grid[4],.048,heart,L,5)

def shop(b):
    with b.at((.22,0,.63)):
        foundation(b,2.94,8,[0])
        walls(b,2.94,3.18,8,[1,6,4],t=ash,lattice=[3,7])
        roof(b,3.61,3.14,.98,2.26,16,smoke,0,(2,6,10,14),thin=True,top=False)
        walls(b,2.2,5.83,8,[0,2,5,7],False,3.93,oat)
        roof(b,2.92,5.83,2.02,.65,16,oat,-.31,thin=True)
        collar(b,2.92,5.83,2.02,.65,-.31)
        door(b,3.12)
        chimney(b,-1.63,-.53,5.62,2.42)
    with b.at((4.68,0,.45)):
        box(b,(0,.547,-.36),(3.96,4.094,4.76),heart,W)
        col(b,(0,.547,-.36),(3.96,4.094,4.76))
        canopy(b,0,-2.89,4.31,5.26,3.74,.54,ash,False)
        for s in both:
            beam(b,(s*1.86,-1.5,2.04),(s*1.86,3.29,2.04),.26,.26,wood[1])
        with b.at((0,2.858,-.36),(6.16,0,0)):
            box(b,(0,0,0),(3.97,.914,4.755),heart,W)
        if not far(b):
            for i in range(10):
                box(b,((i-4.5)*.374,.67,2.07),(.369,3.92,.157),b.r.choice(wood))
            for j in range(3):
                beam(b,(-2,.42+j*1.38,-2.76),(2,.51+j*1.38,-2.76),.18,.197,wood[1])
                beam(b,(1.999,.42+j*1.16,-2.76),(1.999,.4+j*.98,2.1),.172,.203,wood[1])
            for j in (-1,0,1):
                beam(b,(j*1.84,-.61,-2.79),(j*1.84,3.57,-2.79),.283,.254,oak)
                beam(b,(2.014,-.61,j*2-.41),(2.014,2.91-j*.23,j*2-.41),.228,.235,oak)
            beam(b,(2.023,.45,-2.46),(2.023,2.47,-.35),.14,.155,oak)
            beam(b,(2.023,.45,1.59),(2.023,2.47,-.35),.14,.155,oak)
        canopy(b,0,1.91,4.59,2.94,3.17,.82,'826356')
        bench(b,0,4.03,3.26,.955)
        for i in range(5):jar(b,(-1.19+i*.49,.95,4.01),[.73,.58,.34][i%3],['9f6a4e',smoke][i%2])
        jar(b,(-1.58,0,3.33),1.21)
        standard(b,-1.97,2.23,-1.5,7.06,.88,2.31)
def tower(b):
    foundation(b,2.57,8,[0])
    walls(b,2.57,3.41,8,[2,6,4],t='8e7d6b',lattice=[1,7,3,5])
    door(b,2.61,(1,))
    roof(b,3.21,3.42,.69,2.28,16,ash,0,(2,6,14,10),thin=True,top=False)
    walls(b,2.21,6.42,8,[1,7],False,3.94,oat,lattice=[2,6])
    roof(b,2.99,6.4,3.64,.49,16,ash,.46)
    collar(b,2.99,6.4,3.64,.49,.46,'544953')
    standard(b,.46,0,10.27,2.36,.92,2.37)
    chimney(b,-1.91,.32,6.18,2.32)
    window(b,2.64,5.12,.85,1.37)
    with b.at((0,0,2.38)):
        box(b,(0,3.98,0),(3.23,.28,1.44),heart)
        col(b,(0,3.98,0),(3.23,.28,1.44))
        for s in both:
            beam(b,(s*1.44,2.11,-.3),(s*1.44,3.89,.56),.222,.224,oak)
            beam(b,(s*1.44,3.87,.58),(s*1.44,5.26,.58),.207,.21,oak)
            beam(b,(s*1.44,4.99,.58),(s*1.44,4.99,-.63),.15,.144,oak)
        for y in (4.38,5.03): beam(b,(-1.53,y,.58),(1.53,y,.58),.144,.156,wood[1])
        if not far(b):
            for i in range(-3,4):
                beam(b,(i*.36,4.11,.58),(i*.36,5.06,.58),.12,.146,heart)
    patch(b,180,-.26,5.32,2.32)
    jar(b,(-1.66,0,2.49),1.09,smoke)
    jar(b,(-2.12,0,2.81),.646)
def row(b):
    for j,(x,z,a,h,rise,t) in enumerate([(-3.38,-.44,1.42,3.31,1.55,ash),(0,.52,1.73,5.31,2.4,oat),(3.32,-.18,1.49,3.71,1.91,'ae9680')]):
        with b.at((x,0,z)):
            foundation(b,a,6,[0,1,5],rich=False)
            walls(b,a,h,6,([2,4] if j==1 else [2 if j else 4,3]),t=t,lattice=[5] if not j else [1] if j==2 else [])
            r=a+.468
            roof(b,r,h,rise,.52,12,t,[-.17,.3,.12][j],(2,10) if j==1 else (),thin=True)
            if j==1:
                with b.at((0,2.67,0)): window(b,a+.405,1.28,.78,.86)
                door(b,a+.08,(1,))
                collar(b,r,h,rise,.52,.3)
                chimney(b,-.96,-.45,5.37,2.63)
            else:
                door(b,a+.055,(),.96,False,True)
                if not far(b):
                    with b.at((0,0,a+.055),k=.96):
                        if j==2:
                            for s in both:
                                beam(b,(s*.56,.73,.128),(s*.202,1.17,.128),.086,.117,bronze,M)
                                tube(b,[(s*.56,2.51,.469),(s*.56,2.51,.54)],.106,bronze,M,7)
                            beam(b,(-.494,2.51,.49),(.494,2.51,.49),.097,.099,wood[1])
                        else:
                            for s in both:
                                beam(b,(s*.54,1.1,.13),(s*.54,2.25,.13),.096,.101,heart)
                                beam(b,(s*.72,2.313,.48),(s*1.19,2.694,.48),.138,.14,wood[1])
                            for v in range(-2,3):
                                tube(b,[(v*.217,2.507,.46),(v*.217,2.507,.54)],.063,bronze,M,7)
                patch(b,180,.31,1.74,a+.11)
                jar(b,((-1 if not j else 1)*1.19,0,a+.14),.85)

def main():
    jobs={'01':shop,'a':tower,'c':row,'00':lodge,'e':yard,'b':workshop,'d':wagon,'02':hall,'03':shrine,'gate':gate,'04':stall}
    keys=[k for k in jobs if k in args] or list(jobs)
    if 'show' not in args:
        for key in keys: build(key,jobs[key])
    for view in ('street','night','eye','reverse','front','detail','distant','dusk'):
        if view in args: proof(list(jobs) if view in ("street","night") else keys,view)


def saddle(b,x,z):
    # a sheepskin-lined saddle left out on a crossed trestle
    with b.at((x,0,z)):
        col(b,(0,.67,0),(1.43,1.32,.91))
        for s in both:
            for v in both:
                beam(b,(.51*s,-.15,.49*v),(.51*s,1.12,-.24*v),.118,.16,wood[1])
        beam(b,(-.795,.948,0),(.795,.948,0),.27,.24,heart)
        if far(b):
            box(b,(0,1,0),(1.19,.44,.67),oak,L)
            return
        for s in both:
            with b.at((0,0,0),k=(1,1,s)):
                grid=[]
                for y,a in [(.49,.51),(.81,.405),(1.09,.242),(1.19,-.02)]:
                    grid.append([(u*.655,y+.064*cos(5*u),a+.057*cos(7*u)) for u in np.linspace(-1,1,9)])
                skin(b,grid,'fur','ae9070')
                skin(b,np.array(grid)[::-1]-[0,0,.053],'fur',ash)
                tube(b,grid[0],.051,'927758','fur',6)
                with b.detail():
                    tube(b,[(-.18,1.18,.24),(-.14,.42,.559),(0,.316,.582),(.149,.42,.558),(.195,1.17,.21)],.034,iron,M)
        tube(b,[(-.536,1.51,0),(-.38,1.266,0),(.07,1.21,0),(.347,1.31,0),(.446,1.599,0)],[.11,.24,.22,.204,.107],oak,L,9)
def screen(b,p,q,h=1.7):
    x,z=p;u,v=q
    w=hypot(u-x,v-z)
    with b.at((x,0,z),(0,degrees(atan2(z-v,u-x)),0)):
        col(b,(w/2,(h-1.5)*.5,0),(w,h+1.5,.234))
        for xx in (0,w): beam(b,(xx,-1.5,0),(xx+.06,h+.19,0),.238,.258,heart)
        if far(b):
            box(b,(w/2,h/2-.53,0),(w,h+1,.15),oak)
            return
        num=round(w/.266)
        for j in range(num):
            a=(j+.5)*w/num
            beam(b,(a,-.67,.012),(a+b.r.uniform(-.084,.076),h+b.r.uniform(-.29,.18),0),w/num*.93,.17,b.r.choice(wood))
        for y in (.33,h-.38): beam(b,(-.08,y,.114),(w+.115,y-.061,.114),.15,.163,heart)
        beam(b,(0,.25,-.14),(w,h-.33,-.14),.169,.18,heart)
def patch(b,a,x,y,z,w=.68):
    if far(b): return
    with b.at(r=(0,a,0)):
        with b.at((x,y,z),(0,0,-11)):
            box(b,(0,0,0),(w,.648,.115),'80695a',L)
            with b.detail():
                for s in both:
                    for i in range(5):
                        p=(i-2)*w*.184
                        tube(b,[(p,s*.248,.058),(p+.041,s*.359,.043)],.014,ash,'thatch',4)
def landing(b):
    # The firewood gives a first step up to the drying shelf.
    with b.at((0,0,0),(0,79,0)):
        canopy(b,0,2.954,2.22,1.357,2.636,.36,'775844',False)
        for s in both:
            beam(b,(s*.92,.19,3.039),(s*.92,2.065,4.045),.184,.211,wood[1])
            beam(b,(s*.92,-1.5,4.024),(s*.92,2.21,4.024),.166,.175,heart)
            col(b,(s*.92,.336,4.024),(.193,3.7,.186))
def lodge(b):
    with b.at((.09,0,.29)):
        body(b,3.04,3.17,8,[1,3,4,6],3.72,1.52,.87,'b5a48d',-.285)
        collar(b,3.72,3.17,1.52,.87,-.285,'76655e')
        door(b,3.19,crest=False)
        chimney(b,1.91,-.49,3.36,1.75)
        patch(b,-45,.3,1.99,3.14)
        saddle(b,-2.04,3.12)
        pile(b,(2.39,0,2.97),6)
        jar(b,(1.34,0,3.46),.64,smoke)
        landing(b)
        with b.at(r=(0,90,0)): bench(b,0,3.57)
def yard(b):
    with b.at((-1.58,0,-.19)):
        body(b,2.771,3.245,8,[1,3,5,7],3.343,1.28,1.13,ash,-.27)
        collar(b,3.343,3.245,1.28,1.13,-.27,'87796b')
        door(b,2.89,(1,),1,False)
        chimney(b,-1.49,.55,3.86,2.16)
        patch(b,-90,.33,1.91,2.88,.92)
        if not far(b):
            for s in both:
                beam(b,(s*1.34,.36,2.74),(s*1.3,2.89,2.99),.14,.16,heart)
    screen(b,(1.27,-3.18),(5.21,-3.18),2.13)
    screen(b,(5.21,-3.18),(5.21,2.89))
    screen(b,(5.21,2.89),(3.87,2.89),1.39)
    pile(b,(3.48,0,-2.31),7)
    saddle(b,3.88,.29)
    bench(b,1.09,2.729,1.52)
    jar(b,(1.45,.6,2.67),.49)
    jar(b,(2.29,0,2.55),.94,smoke)
def workshop(b):
    with b.at((-1.59,0,.05)):
        body(b,2.473,3.37,8,[1,3,5,7],3.01,2.29,.68,'b6a38c',-.34)
        door(b,2.61)
        chimney(b,-1.22,-.36,4.31,2.54)
        collar(b,3.01,3.37,2.29,.68,-.34)
        pile(b,(-1.96,0,2.88))
    canopy(b,2.805,-2.94,4.31,5.9,4.55,1.41,'796761')
    screen(b,(.83,-2.84),(4.67,-2.84),3.91)
    for x in (1.04,4.68):
        beam(b,(x,-1.5,-2.74),(x,4.69,-2.74),.237,.26)
        beam(b,(x,1.98,2.69),(x,3.51,1.02),.215,.192)
    bench(b,2.97,-2.14,3.28,.97)
    jar(b,(3.92,.97,-2.13),.79)
    saddle(b,2.05,1.52)
    with b.at((3.88,0,.74),(0,41,0)): wheel(b,0,1.027,0,1)
    beam(b,(3.73,-.13,.57),(3.73,1.86,.57),.18,.19)
def wheel(b,x,y,z,r):
    with b.at((x,y,z),k=r):
        col(b,(0,0,0),(1.732,1.78,.37))
        tube(b,[(0,0,-.212),(0,0,.16)],.962,heart,W,14)
        if far(b):
            tube(b,[(0,0,.16),(0,0,.45)],.334,bronze,M,7)
            return
        for i in range(-3,4):
            left=(i-.48)*.268;right=(i+.48)*.268
            a=sqrt(.94**2-left**2);c=sqrt(.94**2-right**2)
            with b.at((0,0,.159)): b.extr([(left,a),(right,c),(right,-c),(left,-a)],.119,W,wood[i%5])
        for s in both:
            beam(b,(-.76,s*.42,.226),(.76,s*.42,.226),.088,.169,heart)
        with b.at(r=(90,0,0)):
            b.lathe([(.93,-.22),(1,-.184),(1,.208),(.96,.243),(.884,.236),(.88,.154)],M,iron,18,cap=False)
        tube(b,[(0,0,.202),(0,0,.409)],[.343,.277],heart,W,9)
        tube(b,[(0,0,.38),(0,0,.49)],[.196,.158],bronze,M,8)
        with b.detail():
            for i in range(8):
                a=i*pi/4;u=.916*sin(a);v=.916*cos(a)
                tube(b,[(u,v,.202),(u,v,.262)],.042,bronze,M,5)
def wagon(b):
    box(b,(0,.21,0),(4.78,3.42,5.09),heart)
    col(b,(0,.21,0),(4.78,3.42,5.09))
    for s in both:
        beam(b,(s*2.47,.53,-2.55),(s*2.47,.53,2.68),.32,.39)
        beam(b,(s*2.47,1.61,-2.66),(s*2.47,1.61,2.68),.35,.41,wood[1])
        if not far(b):
            for j in range(-3,4):
                box(b,(j*.63,.39,s*2.56),(.624,3.49,.2),wood[j%5])
        for j in both:
            with b.at((s*2.99,1.385,j*1.531),(0,s*90,0)):
                wheel(b,0,0,0,1.39)
                beam(b,(0,0,-1.14),(0,0,.26),.362,.382)
    box(b,(0,2.06,0),(6.31,.59,5.86),oak)
    col(b,(0,2.06,0),(6.31,.59,5.86))
    for s in both:
        beam(b,(-3.4,2.16,2.85*s),(3.4,2.16,2.85*s),.32,.27,heart)
        standard(b,s*2.94,2.66,2.16,5.89-.88*s,.94,1.74 if s<0 else 0)
    door(b,2.788,(1,),1,False,True)
    walls(b,2.66,5.27,8,[1,3,5,7],False,2.23,ash,lattice=[2,6])
    roof(b,3.53,5.26,1.46,1.805,16,'a39581',.04,(),thin=True,top=False)
    with b.at((.04,0,0)):
        walls(b,1.81,8.93,8,[0,2,6],False,6.48,oat)
        roof(b,2.57,8.93,2.76,.577,16,oat,-.39,thin=True)
        collar(b,2.57,8.93,2.76,.577,-.39)
        standard(b,-.39,0,11.86,1.94,.8,1.83)
    if not far(b):
        for s in both:
            beam(b,(s*1.42,.055,2.649),(s*2.26,2.12,2.692),.228,.219,wood[1])
            beam(b,(s*1.19,1.64,2.66),(s*1.96,1.64,3.41),.2,.186,heart)
            tube(b,[(s*1.96,1.64,3.41),(s*1.96,1.84,3.41)],.134,bronze,M)
            beam(b,(s*1.38,2.14,2.81),(s*2.956,3.76,2.73),.196,.219,oak)
            beam(b,(s*2.438,3.52,2.726),(s*3.167,3.52,2.726),.236,.203,heart)
        patch(b,0,.086,3.98,2.757,1.14)
        with b.at((0,4.622,2.805)):
            braid(b,2.036,.266,5)
    jar(b,(-1.58,0,3.014),.92)
    jar(b,(-2.14,0,3.263),.53,smoke)




def hall(b):
    # Round moot floor with a second, raised smoke tent over the hearth
    foundation(b,7.04,12,[0],rich=False)
    walls(b,7.04,4.79,12,[1,3,5,7,9,11],t='978574',lattice=[2,4,6,8,10])
    roof(b,8.52,4.77,3.47,3.59,24,'baa98f',-.16,(2,6,10,14,18,20),thin=True,top=False)
    with b.at((-.16,0,0)):
        walls(b,3.45,9.39,8,[0],False,8.02,'785f52')
        roof(b,4.38,9.35,2.58,1.38,16,oat,-.41,thin=True)
        collar(b,4.38,9.35,2.58,1.38,-.41,smoke)
        hornbow(b,.21,12.27,.18,2.32)
        standard(b,-.41,0,12.13,2.09,1.26,2.72)
    chimney(b,-4.225,-2.27,6.31,3.98)
    for s in both:
        x=s*2.31
        beam(b,(x,-1.5,7.21),(x,4.72,7.21),.51,.55,heart)
        if not far(b): beam(b,(x,2.56,7.22),(x,4.03,9.53),.316,.33,wood[1])
        beam(b,(x,-1.5,9.47),(x,4.69,9.47),.453,.452,heart)
        col(b,(x,1.54,9.47),(.51,6.08,.51))
        standard(b,x,9.47,3.91,4.64,1.24,1.89 if s<0 else 0)
        if not far(b):
            for i in range(3): stone(b,(x,.167+.34*i,9.47),(1.18-i*.14,.452,1.04-.12*i))
            for y in (1.27,3.71,4.34):
                box(b,(x,y,9.47),(.57,.19,.57),bronze,M)
            beam(b,(x,2.83,9.47),(s*1.26,4.09,9.47),.36,.31,oak)
            beam(b,(x,3.27,9.52),(x,3.27,10.19),.187,.196,iron,M)
        lamp(b,(x,2.597,10.05),1.36)
        bench(b,s*3.97,7.17,2.536)
    box(b,(0,1.29,7.35),(3.57,5.59,1.24),heart)
    col(b,(0,1.29,7.35),(3.57,5.59,1.24))
    door(b,8.06,(),1.105,False,True)
    canopy(b,0,7.12,5.63,3.45,5.18,1.01,ink,False)
    beam(b,(-2.83,3.98,9.51),(2.83,3.98,9.51),.53,.55,oak)
    if not far(b):
        with b.at((0,3.97,9.81)): braid(b,4.26,.422,9)
    hornbow(b,0,4.45,10.16,1.85)
    jar(b,(-1.49,0,8.314),1.19)
def steed(b,k=1):
    # Carved mare. The profile is swept in the YZ plane, with a broad cheek,
    # tapered poll, separate jaw and a rough notched mane.
    def sculpt(rows,t,l='palebark',n=12):
        b.loft([((0,y,z),rx,rz,None) for y,z,rx,rz in rows],l,t,7 if far(b) else n,sq=.83)
    with b.at(k=k):
        sculpt([(0,0,1.2,1.37),(.68,.057,1.19,1.34),(1.44,.086,.94,1.19),(2.66,.18,.692,.96),(3.37,.48,.599,.89),(3.73,.86,.51,.64)],'916547')
        sculpt([(3.52,.51,.464,.635),(3.64,.96,.643,.888),(3.36,1.61,.637,.741),(2.71,2.17,.394,.532),(2.19,2.6,.431,.476),(1.973,2.729,.368,.346)],'ac7950')
        sculpt([(3.154,1.13,.53,.68),(2.733,1.613,.551,.539),(2.156,2.234,.358,.366),(1.798,2.585,.301,.197)],'795038')
        for s in both:
            tube(b,[(.33*s,3.99,.91),(.46*s,4.448,.817),(.533*s,4.967,.607)],[.19,.21,.021],wood[1],W,7)
            if far(b): continue
            with b.at((s*.61,3.52,1.588),(0,0,-13)):
                tube(b,[(0,0,0),(s*.115,0,0)],[.222,.161],heart,W,9)
                tube(b,[(s*.08,0,0),(s*.167,0,0)],[.121,.074],bronze,M,9)
            tube(b,[(s*.482,3.807,1.168),(s*.724,3.706,1.56),(s*.676,3.557,1.937)],[.126,.156,.028],heart,W,7)
            tube(b,[(s*.482,2.259+.226*cos(j*pi/7),2.324+.18*sin(j*pi/7)) for j in range(15)],.042,bronze,M,6)
            tube(b,[(s*.343,2.312,2.75),(s*.449,2.381,2.76)],[.157,.081],heart,W,8)
            tube(b,[(s*.485,4.21,.937),(s*.729,3.29,1.16),(s*.64,2.896,1.682),(s*.453,2.34,2.399)],.079,coal,L,7)
            tube(b,[(s*.465,2.17,2.398),(s*.929,1.037,.58),(s*1.18,.91,-.052)],.057,heart,L)
            tube(b,[(s*.488,2.21,2.416),(s*.44,2.717,2.504),(0,2.826,2.607)],.096,bronze,M,7)
            tube(b,[(0,4.185,1.625),(s*.453,3.882,1.744),(s*.64,3.653,1.808)],[.171,.148,.037],'785239',W,7)
        for i in range(5 if far(b) else 13):
            u=i/(4 if far(b) else 12)
            y=.82+3.38*u
            z=-1.016+1.71*u**3
            tube(b,[(0,y-.31,z+.26),(0,y+.11,z-.16),(.108,y-.39,z-.94+.163*sin(i*3))],[.387,.34,.037],coal,'bark',7)
def shrine(b):
    disk(b,-1.5,.42,3.34,'58504a','rubble',12,2.98)
    disk(b,.36,1.73,2.58,'706153','rubble',11,1.58)
    if not far(b):
        for j,(r,h,count) in enumerate([(3.163,.297,21),(2.46,.776,16),(1.964,1.28,14),(1.47,1.81,11)]):
            for i in range(count):
                a=i*2*pi/count+j
                stone(b,pos(a,r+b.r.uniform(-.12,.12),h),(1.31,.91,1.22),l=R if j else 'mossrock',n=8)
                if not j:
                    stone(b,pos(a,3.927,.055),(.92,.56,.885),n=7)
                    stone(b,pos(a+.16,4.209,-.062),(.746,.41,.646),'705b49','lightearth',6)
    for j in range(4):
        with b.at(r=(0,45*j,0)):
            col(b,(0,-.46,0),(7.39,2.18,3.09))
            col(b,(0,.894,0),(5.12,1.48,2.66))
    disk(b,1.63,2.22,1.98,heart,W,12,1.78)
    with b.at((0,2.12,-.62),(0,-31,0)):
        steed(b,1.337)
        col(b,(0,2.03,0),(2.55,4.03,2.81))
        col(b,(0,4.05,1.98),(1.49,2.54,2.18))
        col(b,(0,3.26,3.15),(1.13,1.55,1.29))
    if not far(b):
        with b.at((0,2.12,-.62),(0,-31,0),k=1.337):
            for y,r in ((.29,1.265),(.556,1.234)):
                tube(b,[(r*sin(j*pi/12),y-.12*cos(j*pi/12),1.417*cos(j*pi/12)) for j in range(25)],.084,heart,L,6)
            for i in range(-3,4):
                with b.at(r=(0,i*20,0)):
                    tube(b,[(0,.164,1.36),(0,.164,1.53)],[.166,.104],bronze,M,7)
    standard(b,1.33,-1.28,.5,9.76,1.68,2.18)
    standard(b,-1.84,-1.86,.14,6.76,1.04)
    col(b,(0,1.881,0),(3.29,.618,3.29))
    for i in range(6):
        with b.at(r=(0,60*i+18,0)):
            beam(b,(0,-1.5,4.532),(0,2.63,4.349),.253,.264,oak)
            col(b,(0,.47,4.47),(.36,4.17,.362))
            tube(b,[(0,2.23,4.396),(0,2.65,4.349),(0,2.93,4.32)],[.2,.201,.044],bronze,M,6)
            if not far(b):
                for j in range(3):
                    stone(b,pos(j*.12-.12,4.53,.11),(.66,.561,.82),n=6)
                path=[(0,2.41+u*1.64-2.2*u*(1-u),4.36-u*3.877) for u in np.linspace(0,1,11)]
                tube(b,path,.042,heart,'thatch')
                for j in (1,2,4,5,6):
                    with b.at(path[j],(0,-60*i-18,0)):
                        pennon(b,(0,0,0),b.r.uniform(.38,.71),.231,[red,smoke,ash,heart,red,ink,ash][j])
    if not far(b):
        for i in range(8):
            a=i*pi/4
            jar(b,pos(a,3.879,.088),.47+i%3*.14,oak)

def gate(b):
    beam(b,(-8.011,5.674,0),(8.011,5.674,0),2.49,.818,heart)
    col(b,(0,5.67,0),(16.22,.837,2.51))
    canopy(b,0,-1.754,16.68,3.49,7.22,.34,'756458',False)
    for s in both:
        x=s*5.483
        with b.at((x,0,0)):
            box(b,(0,.372,0),(3.05,3.745,2.75),'60554a','rubble')
            col(b,(0,.372,0),(3.05,3.745,2.75))
            if not far(b):
                for i in range(3):
                    for v in both:
                        stone(b,(.739*v,.357+.714*i,1.113),(1.877,.848,1.115),n=6)
                        stone(b,(.739*v,.357+.714*i,-1.113),(1.878,.848,1.115),n=6)
            if not far(b):
                for sign in both:
                    for j in range(3):
                        stone(b,(sign*1.43,.35+.721*j,0),(.79,.82,1.81),n=6)
            for v in both:
                beam(b,(v*1.071,1.79,0),(v*.883,8.37,0),.632,2.124,oak)
                col(b,(v*.974,4.84,0),(.682,5.92,2.138))
                beam(b,(-1.369,2.34,v*1.136),(1.369,2.34,v*1.136),.41,.38,heart)
                beam(b,(-.975,2.38,v*1.18),(.953,5.559,v*1.18),.241,.266,wood[1])
                beam(b,(.975,2.38,v*1.18),(-.953,5.559,v*1.18),.241,.266,wood[1])
                if not far(b):
                    tube(b,[(0,3.966,v*1.196),(0,3.966,v*1.389)],.269,iron,M,8)
                    tube(b,[(0,3.966,v*1.374),(0,3.966,v*1.486)],[.147,.083],bronze,M,8)
                beam(b,(-s*1.71,5.96,v*1.05),(-s*1.71,5.96,v*1.91),.188,.189,iron,M)
                box(b,(-s*1.43,5.93,v*1.18),(.93,.24,.37),heart)
                lamp(b,(-s*1.71,5.431,v*1.76),1.047,True)
            box(b,(0,5.27,0),(1.55,6.13,1.61),heart)
            col(b,(0,5.27,0),(1.55,6.13,1.61))
            roof(b,2.02,8.15,1.65,.488,8,ash,-.09,thin=True,top=False)
            standard(b,-.09,0,9.994,2.344,.956,1.626 if s<0 else 0)
        beam(b,(s*6.34,2.12,0),(s*8.29,-.55,0),.534,.695,oak)
        col(b,(s*7.476,.27,0),(1.39,2.11,.845))
    for v in both:
        beam(b,(-7.83,6.32,v*1.376),(7.83,6.32,v*1.376),.378,.553,oak)
        if not far(b):
            with b.at((0,6.297,v*1.568),(0,90-v*90,0)): braid(b,5.85,.504,9)
    hornbow(b,0,7.217,.284,3.48)
    with b.at((0,6.96,0)): disk(b,0,.701,.56,heart,W,8,.466)
def stall(b):
    if not far(b): b.mark('stall',(0,2.4,1.7))
    canopy(b,.062,-1.335,6.05,2.957,3.746,.743,'ae9c85')
    for s in both:
        x=s*2.596
        beam(b,(x,-1.5,-1.15),(x,3.914,-1.15),.221,.247,oak)
        col(b,(x,1.21,-1.15),(.23,5.42,.233))
        beam(b,(x,1.43,-1.14),(x,3.161,.56),.172,.19,oak)
        beam(b,(x,.82,-1.14),(x,.79,1.344),.183,.209,heart)
    beam(b,(-2.99,3.449,-1.16),(3.038,3.449,-1.16),.214,.241,heart)
    standard(b,-2.718,1.356,2.87,2.69,.945,2.21)
    bench(b,.061,.945,4.912,.996)
    if not far(b):
        with b.at((0,.736,1.301)): braid(b,3.891,.374,9)
    saddle(b,1.561,.192)
    for i in range(5):
        jar(b,(-1.94+i*.512,1,.923),[.742,.44,.555][i%3],[oak,smoke,'9d664b'][i%3])
    jar(b,(-2.388,0,.087),1.25,heart)
    if far(b):
        for s in both: tube(b,[(s*2.53,2.88,1.328),(s*2.41,1.54,1.36)],.092,heart,L,5)
        with b.at((0,.736,1.301)): box(b,(0,0,0),(3.891,.374,.08),red,F)
        hornbow(b,0,3.493,-1.169,1.19)
    else:
        hornbow(b,0,3.493,-1.169,1.19)
        for s in both:
            tube(b,[(s*2.53,2.848,1.328),(s*2.46,2.48,1.348),(s*2.41,2.11,1.36)],[.051,.092,.045],heart,L,6)
            for j in range(4):
                tube(b,[(s*2.41,2.12,1.36),(s*2.41+j*.041,1.79,1.36),(s*2.28+j*.057,1.49+.05*j,1.34)],[.058,.046,.01],ash if j==2 else coal,'fur',6)
    with b.at((1.603,1.023,.963)):
        for i in range(3):
            tube(b,[(-.559,.175+i*.305,.031),(.58-i*.093,.175+i*.305,.031)],.178,[ink,red,ash][i],F,9)
            if not far(b):
                for x in (-.27,.269):
                    tube(b,[(x-.062,.175+i*.305,.031),(x+.062,.175+i*.305,.031)],.187,heart,L,8)
if __name__=='__main__': main()









