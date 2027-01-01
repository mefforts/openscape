"""The Keepers of the Last Light. Game space, Y up."""
import sys, os, json, struct, math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import B, hexc, norm, np, GAME, L
from math import sin, cos, pi
from PIL import Image
A=np.array

def mesh_data(name,part='mesh'):
    with open(os.path.join(GAME,'models',name+'.glb'),'rb') as f:
        f.seek(12)
        jlen=struct.unpack('<I',f.read(4))[0]
        f.seek(20)
        j=json.loads(f.read(jlen))
        f.read(8)
        raw=f.read()
    def read(i):
        a=j['accessors'][i]
        v=j['bufferViews'][a['bufferView']]
        t={5126:'<f4',5121:'u1',5125:'<u4',5123:'<u2'}[a['componentType']]
        return np.frombuffer(raw,t,-1,v['byteOffset'])[:v['byteLength']//np.dtype(t).itemsize].reshape(a['count'],-1)
    for node in j['nodes']:
        if node['name']!=part: continue
        for pr in j['meshes'][node['mesh']]['primitives']:
            ix=read(pr['indices']).reshape(-1,3)
            yield {k:read(i)[ix] for k,i in pr['attributes'].items()}



ST='cliff'
MO='mossrock'
BR='brushed'
WOOD='planks'
PALE='dfd6c3'
LIME='b9b2a1'
ASH='888676'
SL='54595a'
IRON='433e36'
COP='886645'
RUST='864936'
MOSS='63653b'
GILT='be9357'
SIDES=(-1,1)
ref=next(mesh_data('mourner'))

def cast(b,start,end):
    # Transfer the original sculpt, including its worn edge tags, rebaking shade in pose.
    d=ref
    s=slice(start,end)
    b.tri(d['POSITION'][s],d['NORMAL'][s],d['TEXCOORD_0'][s],ST,d['COLOR_0'][s,:,:3]/255.)
    b.k['s'][-1]['u2']=d['TEXCOORD_1'][s].astype(float)

def skin(b,P,c,mat=ST,smooth=.85,caps=True,emit=0):
    """Sweep: ring vertices run from local +x towards +z. End cuts stay hard."""
    P=A(P,float)
    m,n=P.shape[:2]
    idx=np.arange(m*n).reshape(m,n)
    a=idx[:-1].flatten()
    d=np.roll(idx[:-1],-1,1).flatten()
    F=np.vstack([np.stack([a,a+n,d+n],1),np.stack([a,d+n,d],1)])
    V=P.reshape(-1,3)
    Q=V[F]
    fn=norm(np.cross(Q[:,1]-Q[:,0],Q[:,2]-Q[:,0]))
    vn=np.zeros_like(V)
    np.add.at(vn,F,fn[:,None])
    N=norm(norm(vn)[F]*smooth+(1-smooth)*fn[:,None])
    if caps:
        E=A([[0,i,i+1] for i in range(1,n-1)])
        E=np.vstack([E,E[:,::-1]+(m-1)*n])
        T=V[E]
        K=norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]))
        N=np.vstack([N,np.repeat(K[:,None],3,1)])
        F=np.vstack([F,E])
    col=c if isinstance(c,str) or np.ndim(c)==1 else A(c).reshape(-1,3)[F]
    b.tri(V[F],N,None,mat,col,emit=emit)
    return b.cur['s'][-1] if not b.det else None

def profile(b,pr,c,mat=ST,n=24,s=.92,emit=0):
    t=np.arange(n)*2*pi/n
    return skin(b,[np.stack([np.cos(t)*r,t*0+y,np.sin(t)*r],1) for y,r in pr],c,mat,s,emit=emit)

def cord(b,points,r,c,mat=ST,n=7,s=.87):
    P=A(points,float)
    D=norm(np.gradient(P,axis=0))
    x=np.eye(3)[np.argmin(abs(D[0]))]
    t=np.arange(n)*2*pi/n
    rings=[]
    for p,d,w in zip(P,D,np.broadcast_to(r,len(P))):
        x=norm(x-d*(d@x))
        rings.append(p+w*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*np.cross(x,d)))
    return skin(b,rings,c,mat,s)

def gem(b,p,r,c,mat=ST,n=10):
    with b.at(p,k=r):
        profile(b,[(-.98,.21),(-.6,.83),(.08,1),(.76,.68),(.99,.18)],c,mat,n)

def box(b,p,size,c=LIME,mat=ST,bev=.03,t=1):
    b.box(p,size,mat,c,bev,taper=t)

def flutes(b,rows,c=PALE,n=56,f=10,breakage=False):
    # y, centre depth, horizontal radii, pleat depth and bias
    a=np.arange(n)*2*pi/n
    P=[];C=[]
    for i,(y,z,w,h,g,u) in enumerate(rows):
        v=a*f+u+.65*np.sin(3*a+u)+.21*np.sin(5*a-2*u)
        q=.75*np.cos(v)-.33*np.cos(2*v+.7)+.17*np.sin(4*a)
        Y=y+g*.48*np.sin(4*a+u)
        if breakage and i==len(rows)-1: Y+=.12*np.sin(3*a)+.07*np.cos(7*a)+.08*np.sin(15*a)
        P.append(np.stack([(w+g*q)*np.cos(a),Y,z+(h+g*q)*np.sin(a)],1))
        C.append(hexc(c)*((.89+.14*q)*(.68 if i==0 else 1))[:,None])
    skin(b,P,C,smooth=.82)

def base(b,w):
    with b.at(k=(w,1,w)):
        cast(b,0,88);cast(b,6484,6828)
        b.colbox((0,.3,0),(2.18,.60,2.18))
        b.colbox((0,.85,0),(1.93,.54,1.93))
        with b.far():
            box(b,(0,.3,0),(2.2,.6,2.2),ASH,bev=0)
            box(b,(0,.84,0),(1.8,.56,1.8),LIME,bev=0)
        # Lift the first course flush to local ground
        for st in b.k['s'][:1]: st['p'][...,1]=np.maximum(st['p'][...,1],0)

def hood(b,y,z,pitch=0,yaw=0):
    with b.at((0,y,z),(pitch,yaw,0)):
        with b.at((0,-4.04,0)): cast(b,2688,3300)
        with b.far():
            b.loft([((0,y,z),r,r) for y,z,r in [(0,0,.24),(.35,.17,.47),(.8,.16,.38),(1.09,.18,.1)]],ST,PALE,7)
            gem_far(b,(0,.51,.52),(.28,.39,.17),'211f1c')

def gem_far(b,p,r,c):
    with b.at(p,k=r): profile(b,[(-.95,.36),(0,1),(.95,.36)],c,n=5)

def mantle(b,y,z,scale=1):
    with b.at((0,y,z),k=scale):
        with b.at((0,-4,0)):
            cast(b,4916,5780)
            cast(b,6212,6484)
        cord(b,[(.318,-.244,.223),(.344,-.25,.565)],.071,COP,BR,12)
        with b.far(): profile(b,[(-.62,.8),(-.17,.7),(.28,.3)],LIME,n=7)

def sleeve(b,pts,rr,armor=False):
    P=A(pts)
    D=norm(np.gradient(P,axis=0))
    a=np.arange(24)*2*pi/24
    x=A([0.,0,1])
    rings=[]
    for j,(p,d,r) in enumerate(zip(P,D,rr)):
        x=norm(x-d*(d@x))
        q=r*(1+(.025 if armor else .12)*np.cos(6*a+j*.33))
        rings.append(p+q[:,None]*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*np.cross(x,d)))
    skin(b,rings,'cdc6b6' if armor else PALE)
    cord(b,P[-2:],A(rr[-2:])*1.07,'aca38c',n=18)
    with b.far():cord(b,P[[0,len(P)//2,-1]],A(rr)[[0,len(P)//2,-1]],LIME,n=6)

def hand(b,p,angle=0,glove=False):
    # wrist on +x, fingers folding down towards the palm
    with b.at(p,(0,0,angle)):
        gem(b,(.14,0,0),(.205,.112,.135),PALE,n=12)
        for i in range(4):
            x=.029+.056*i
            r=.035 if i<3 else .03
            y=.035-.012*abs(i-1)
            cord(b,[(x+.025,y,.042),(x,y+.005,.124),(x-.012,y-.043,.165),(x-.023,y-.138+.015*i,.15),(x-.036,y-.20+.018*i,.086)],
                [r*1.1,r*1.13,r,r*.9,r*.59],PALE,n=7)
            if glove: gem(b,(x,y+.015,.126),(.038,.038,.047),LIME,n=6)
        cord(b,[(.19,.01,-.063),(.105,.073,-.073),(.002,.075,-.052),(-.04,.048,.006)],[.071,.064,.049,.037],PALE,n=9)
        with b.far(): gem_far(b,(.123,-.03,.035),(.24,.15,.16),PALE)

def lamp(b,x,y,z,tall=False):
    with b.at((x,y,z)):
        h=.368 if tall else .19
        r=.219 if tall else .157
        a=.182 if tall else .09
        profile(b,[(-h-a,r*1.25),(-h-a+.039,r*1.32),(-h-.03,r*1.12),(-h,r*1.21),(-h+.03,r)],COP,BR)
        profile(b,[(h-.035,r*1.3),(h+.023,r*1.34),(h+.06,r*1.09),(h+.139,.061),(h+.175,.058)],COP,BR)
        profile(b,[(-h,r*.9),(.02,r),(h,r*.91)],'ffac50','paint',12,emit=.98)
        for i in range(6):
            t=i*pi/3
            cord(b,[(cos(t)*r*1.03,v,sin(t)*r*1.03) for v in (-h,h)],.022,IRON,BR,5)
        with b.far():
            profile(b,[(-h-a,r*1.25),(-h,r)],COP,BR,6)
            profile(b,[(-h-.022,r),(h,r)],'ffac50','paint',6,emit=.98)
            profile(b,[(h-.02,r*1.25),(h+.16,.05)],COP,BR,6)

def kneel():
    b=B(231);base(b,1.18)
    flutes(b,[(1.08,-.09,.83,.94,.08,0),(1.21,-.09,.85,.93,.088,.14),(1.51,-.09,.79,.87,.1,.26),(1.82,-.12,.73,.72,.093,.77),(2.03,-.19,.61,.54,.081,1.4),(2.35,-.24,.48,.43,.061,1.7),(2.74,-.17,.48,.4,.045,1.2),(3.11,-.055,.59,.43,.065,.5),(3.42,.065,.32,.34,.05,.15)])
    for s in SIDES:
        with b.at(k=(s,1,1)):
            with b.at((.449,0,.34),(0,12,0)):
                flutes(b,[(1.1,0,.33,.59,.023,.1),(1.32,.03,.354,.612,.03,0),(1.66,.07,.338,.565,.03,.22),(1.88,.06,.30,.52,.026,1.4),(2.03,-.07,.23,.35,.01,2),(2.12,-.27,.12,.18,.02,3)],n=32,f=6)
            sleeve(b,[(.43,3.18,0),(.56,3,.1),(.656,2.74,.25),(.66,2.39,.51),(.568,2.32,.71),(.395,2.42,.912),(.237,2.486,.977)],[.25,.27,.247,.245,.254,.208,.135])
            hand(b,(.008,2.51,1.024),-6)
    mantle(b,3.19,.013)
    # Cut back the neckline so the tilted hood keeps its deep recess.
    origin=A([0,3.27,.06])
    R=kit.rot(22,5,0)
    for piece in b.k['s']:
        if len(piece['p']) not in (1004,864):continue
        local=(piece['p']-origin)@R
        x,y,z=local.transpose(2,0,1)
        w=np.clip((.325-abs(x))/.148,0,1)*np.clip((z-.025)/.141,0,1)
        local[...,1]-=np.maximum(0,y+.064)*w
        piece['p']=local@R.T+origin
    hood(b,3.27,.06,22,5)
    lamp(b,0,1.675,1.015,True)
    cord(b,[(-.2,2,1.015),(-.235,2.32,1.015),(-.168,2.458,1.015),(.168,2.458,1.015),(.235,2.32,1.015),(.2,2,1.015)],.028,IRON,BR)
    with b.far():cord(b,[(-.2,2,1.015),(0,2.493,1.015),(.2,2,1.015)],.044,IRON,BR,5)
    b.mark('lantern',(0,2.4,1.4))
    b.colbox((0,1.55,-.02),(1.63,.9,1.83))
    b.colbox((0,2.59,0),(1.22,1.24,1.12))
    b.colbox((0,3.67,.32),(.755,1.07,.89))
    with b.far():
        profile(b,[(1.1,.93),(1.72,.89),(2.3,.53),(3.34,.49)],PALE,n=9)
    out(b,'mourner_b')


def standing(b,broken=False):
    rows=[(1.08,0,.724,.67,.104,0),(1.18,0,.75,.68,.109,.1),(1.45,-.018,.68,.639,.105,.25),(1.9,-.04,.62,.566,.101,.65),(2.44,-.046,.555,.502,.095,1.26),(2.78,-.022,.53,.46,.091,1.57),(3.,0,.48,.442,.059,1.36)]
    if not broken:rows += [(3.18,.02,.426,.39,.05,1.17),(3.46,.021,.453,.399,.07,1.08),(3.94,.03,.56,.424,.06,.65),(4.3,.02,.59,.357,.037,0),(4.56,.04,.29,.26,.02,0)]
    flutes(b,rows,breakage=broken)
    b.colbox((0,2,0),(1.18,1.8,1.12))
    with b.far():profile(b,[(1.1,.77),(2.68,.55),(3 if broken else 4.46,.49)],PALE,n=9)

def raised():
    b=B(234);base(b,1)
    standing(b)
    mantle(b,4.34,0)
    hood(b,4.38,.02,-9,22)
    sleeve(b,[(.445,4.149,.0),(.665,4.189,.11),(.824,4.285,.25),(.864,4.457,.355),(.834,4.68,.436),(.801,4.915,.54),(.765,5.173,.595)],[.244,.303,.264,.248,.228,.171,.127])
    hand(b,(.578,5.2,.591),-9)
    lamp(b,.62,5.516,.589)
    b.mark('lantern',(.62,5.6,.8))
    with b.at(k=(-1,1,1)):
        sleeve(b,[(.49,4.21,0),(.65,3.925,.12),(.71,3.43,.25),(.691,3.19,.41),(.635,3.134,.6),(.575,3.294,.729),(.518,3.416,.783)],[.22,.27,.29,.286,.26,.225,.151])
        hand(b,(.313,3.492,.804),-22)
        with b.at((.376,0,.803)):
            profile(b,[(1.12,.09),(1.21,.08),(1.24,.058),(3.82,.06),(3.84,.1),(3.91,.1),(3.95,.069),(4.12,.069)],'918673',n=16)
            cord(b,[(.15*cos(t),4.229+.202*sin(t),0) for t in np.linspace(0,2*pi,25)],.045,COP,BR)
            gem(b,(0,4.19,0),(.058,.11,.055),GILT,BR)
            with b.far(): profile(b,[(1.1,.077),(4.32,.077)],ASH,n=5)
    b.colbox((0,3.65,.073),(1.44,1.52,1.07))
    b.colbox((.259,4.87,.26),(1.28,1.03,.831))
    out(b,'mourner_e')

def ivy(b,points,w=.12):
    cord(b,points,np.linspace(.022,.008,len(points)),'50422a',WOOD,5)
    for j,p in enumerate(points[1:]):
        s=(-1)**j
        with b.at(p,(-14+b.r.uniform(-25,25),b.r.uniform(-35,35),s*b.r.uniform(25,65)),w*b.r.uniform(.6,1.24)):
            c=b.r.choice(['4e5935','71713c','767f47','424d32'])
            V=[(0,0,0),(-.54,0,.12),(-.44,-.42,.19),(0,-1,.27),(.44,-.42,.19),(.54,0,.12),(0,-.4,.32),(0,-.39,-.01)]
            b.poly(V,[(i,(i+1)%6,k) for k in (6,7) for i in range(6)],MO,c)

def fallen():
    b=B(233);base(b,1)
    standing(b,True)
    with b.at((1.55,.497,.248),(88,1,-1)):
        flutes(b,[(0,0,.49,.423,.044,.3),(.24,0,.52,.48,.061,1),(.7,0,.57,.387,.058,1.3),(1.19,0,.61,.333,.054,1.7),(1.51,0,.28,.23,.03,2)],n=40)
        mantle(b,1.273,0,.93)
        hood(b,1.367,0,1,-14)
        for s in SIDES:
            with b.at(k=(s,1,1)):
                sleeve(b,[(.437,1.08,0),(.601,.955,.05),(.59,.61,.15),(.55,.46,.19),(.48,.241,.27),(.45,.075,.31)],[.175,.225,.211,.235,.19,.16])
                hand(b,(.4,-.115,.29),60)
        b.colbox((0,1.11,0),(1.14,2.42,.987))
        with b.far():profile(b,[(0,.49),(1.16,.662)],LIME,n=7)
    # Fit creepers to the fractured surface.
    P=np.concatenate([d['p'] for d in b.k['s']]).reshape(-1,3)
    tree=kit.BVHTree.FromPolygons(P.tolist(),np.arange(len(P)).reshape(-1,3).tolist())
    for j in range(3):
        path=[]
        for i in range(11):
            x=1.183+.102*i+.043*cos(2*i+j)
            z=.648+j*.649+.106*sin(i+j)
            hit=tree.ray_cast(kit.Vector((x,2,z)),kit.Vector((0,-1,0)))[0]
            if hit is not None:path.append((x,hit.y+.024,z))
        if len(path)>2:ivy(b,path,.239)
    for j in range(3):
        ivy(b,[(.59+.09*sin(i*.54+j*2)+.07*j,1.123-.105*i,.93+.126*cos(.6*i)) for i in range(8+j)],.16)
    for i in range(16):
        p=(b.r.uniform(-1.245,1.),.02,b.r.uniform(1.21,2.36))
        b.rock(p,A([.25,.24,.31])*b.r.uniform(.27,1.11),MO,b.r.choice([LIME,ASH,MOSS]),1)
    b.rock((-1.19,-.052,-1.14),(.36,.41,.43),MO,ASH,2)
    out(b,'mourner_d')

def knight():
    b=B(232);base(b,1)
    for s in SIDES:
        with b.at(k=(s,1,1)):
            for m in range(2):
                cord(b,[(0,3.749+.117*m,.469),(.23,3.853+.133*m,.491),(.452,4.071+.11*m,.359),(.52,4.203+.105*m,.207)],[.035,.033,.046,.031],ASH if m==0 else LIME,n=7)
    gem(b,(0,3.927,.499),(.109,.134,.047),COP,BR,12)
    gem(b,(0,3.94,.531),(.057,.082,.034),GILT,BR,10)
    # Cloak fans out behind the greaves.
    flutes(b,[(1.08,-.31,.823,.453,.105,0),(1.24,-.364,.83,.493,.115,.15),(1.94,-.421,.731,.442,.088,.44),(2.834,-.411,.67,.34,.086,1.164),(3.54,-.358,.644,.296,.06,1.83),(4.18,-.19,.755,.296,.072,2.1),(4.474,-.073,.385,.264,.062,2.53)],'b6af9c',48)
    for s in SIDES:
        with b.at(k=(s,1,1)):
            with b.at((.324,0,.17),(0,12,0)):
                gem(b,(0,1.22,.183),(.227,.164,.466),LIME,n=16)
                profile(b,[(1.204,.211),(1.32,.174),(1.488,.154),(2.018,.212),(2.128,.178),(2.254,.212),(2.86,.244),(3.1,.184)],LIME,n=18)
                gem(b,(0,2.218,.116),(.239,.228,.193),PALE,n=14)
                cord(b,[(0,1.3,.16),(0,2,.206),(0,2.141,.155)],[.026,.055,.017],PALE,n=5)
                with b.far():profile(b,[(1.1,.25),(2.8,.237)],LIME,n=6)
            sleeve(b,[(.58,4.212,.017),(.688,3.949,.117),(.773,3.59,.27),(.746,3.397,.389),(.593,3.41,.55),(.411,3.467,.675),(.213,3.491,.779)],[.194,.206,.18,.198,.183,.15,.148],True)
            hand(b,(.001,3.524,.79),-7,True)
            with b.at((.628,4.22,0),(0,0,-16),(.91,1,1.19)):
                profile(b,[(-.293,.31),(-.234,.342),(-.214,.301),(-.118,.318),(-.092,.369),(-.018,.378),(.196,.287),(.276,.121)],PALE,n=20,s=.67)
                with b.far():gem_far(b,(0,0,0),(.36,.335,.34),PALE)
    flutes(b,[(2.264,.03,.621,.424,.042,0),(2.369,.03,.631,.434,.031,0),(2.937,0,.46,.361,.02,.47),(3.285,0,.465,.353,.02,.9)],'b0a58d',36)
    with b.at(k=(1.26,1,1)):
        profile(b,[(3.014,.382),(3.15,.358),(3.274,.396),(3.332,.37),(3.741,.44),(4,.516),(4.24,.477),(4.418,.29),(4.49,.239)],PALE,n=24)
        profile(b,[(3.008,.397),(3.171,.38)],'766a56',n=24)
    profile(b,[(4.296,.321),(4.469,.435),(4.531,.449),(4.546,.351),(4.644,.324)],LIME)
    with b.at((0,4.508,.116),(13,0,0)):
        profile(b,[(0,.237),(.111,.349),(.373,.404),(.583,.411),(.75,.334),(.861,.21),(.921,.041)],PALE,n=28)
        for s in SIDES:
            with b.at(k=(s,1,1)):
                for j in range(3):
                    with b.at((.079+.078*j,.243+.025*j,.55-.056*j-.014*j*j),(0,31+9*j,0)):
                        gem(b,(0,0,0),(.021,.075,.023),IRON,n=6)
        # Beaked bevor and deeply shadowed sight slit
        a=np.arange(24)*pi/12
        Q=[]
        for y,r,d in [(.026,.248,.187),(.248,.394,.195),(.456,.415,.19),(.486,.408,.18),(.512,.389,.056),(.589,.38,.058),(.607,.412,.132),(.654,.419,.109),(.718,.359,.069)]:
            t=np.maximum(0,np.sin(a))**6
            Q.append(np.stack([np.cos(a)*r,y-t*(.135 if y<.42 else .062),np.sin(a)*r+t*d],1))
        skin(b,Q,np.repeat(A([hexc(i) for i in [LIME,LIME,PALE,LIME,'302e29','242522',LIME,PALE,PALE]])[:,None],24,1),smooth=.51)
        for s in SIDES:
            gem(b,(s*.411,.49,.015),(.042,.085,.085),COP,BR)
        cord(b,[(0,.688,.009),(0,.986,-.04),(0,1.13,-.239),(0,1.118,-.54),(0,.932,-.782),(0,.553,-.897),(0,.257,-.931)],[.074,.147,.176,.162,.137,.087,.023],ASH,n=14)
        with b.far():
            profile(b,[(-.24,.279),(.52,.459),(.9,.23)],PALE,n=8)
            cord(b,[(0,.76,0),(0,1.119,-.384),(0,.614,-.87)],[.14,.182,.058],ASH,n=5)
    with b.at((0,0,.809)):
        with b.at(k=(1,1,.51)):
            profile(b,[(1.105,.089),(1.443,.157),(2.768,.199),(2.89,.215)],PALE,n=4,s=.1)
            with b.far():profile(b,[(1.1,.123),(2.89,.205)],PALE,n=4)
        cord(b,[(0,1.193,.044),(0,2.75,.102),(0,2.88,.107)],[.013,.035,.051],ASH,n=5)
        cord(b,[(-.604,2.659,0),(-.475,2.833,0),(0,2.966,0),(.475,2.833,0),(.604,2.659,0)],[.052,.085,.127,.085,.052],LIME,n=12)
        profile(b,[(2.887,.107),(3.36,.079),(3.533,.14),(3.612,.114),(3.668,.038)],ASH,n=16)
        gem(b,(0,2.94,.085),(.138,.167,.076),COP,BR)
        with b.far():
            box(b,(0,2.863,0),(1.2,.151,.156),LIME,bev=0)
            profile(b,[(2.89,.087),(3.554,.113)],ASH,n=5)
    with b.far():
        cord(b,[(0,1.1,-.341),(0,4.312,-.283)],[.63,.48],LIME)
        profile(b,[(2.28,.619),(3.15,.434),(4.49,.582)],PALE,n=9)
    b.colbox((0,2.12,.043),(1.16,2.04,1.24))
    b.colbox((0,3.804,.112),(1.62,1.28,1.22))
    b.colbox((0,4.896,.12),(.774,.954,.75))
    out(b,'mourner_c')


def weather(b):
    for d in b.k['s']:
        p=d['p'];x,y,z=p.transpose(2,0,1)
        n=d['n'][...,1]
        u=d['u2'][...,0].astype(int)
        stone=np.isin(u,[L[ST],L[MO],L['castle']])
        noise=np.sin(x*6+z*4+y*2)+.5*np.cos(z*13-x*17+y*7)+.33*np.sin(41*x+25*y)
        wet=np.clip(.28+.57*noise-.206*z+.41*n-.281*np.minimum(y,.95),0,.84)*stone
        lime=np.clip(-noise+.13+.45*n,0,.66)*stone
        rgb=d['c'][...,:3]
        rgb*=1-wet[...,None]*A([.62,.54,.72])
        rgb*=1-lime[...,None]*A([.075,.163,.29])

def out(b,name):
    b.crisp()
    weather(b)
    count=lambda st:sum(len(d['p']) for ds in st.values() for d in ds)
    v=np.concatenate([d['p'] for st in [b.k,b.detv] for ds in st.values() for d in ds]).reshape(-1,3)
    lo=v.min(0);hi=v.max(0)
    print('RESULT',name,count(b.k)+count(b.detv),count(b.farv),lo.round(3),hi.round(3),(hi-lo).round(3),b.anchor,flush=True)
    b.even();b.save(name,min(1.2,max(hi-lo)*.138),14)
    made.append(name)

made=[]


def proofs(names,iteration=1,W=360,gallery=False):
    """Contact proofs. Each row uses one eye-level, one night, and two distant cameras."""
    import bpy, mathutils
    V=mathutils.Vector
    folder=os.path.join(os.path.dirname(GAME),'pictures')
    S=bpy.context.scene
    S.render.engine='CYCLES'
    S.cycles.samples=10 if gallery else 7
    S.cycles.use_denoising=gallery
    S.cycles.max_bounces=1
    S.render.resolution_percentage=100
    S.view_settings.view_transform='AgX'
    for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
    def link(name,data):
        o=bpy.data.objects.new(name,data)
        S.collection.objects.link(o)
        return o
    def visual(nm,parts):
        ds=[d for part in parts for d in mesh_data(nm,part)]
        array=lambda key:np.concatenate([d[key] for d in ds])
        m=bpy.data.meshes.new(nm)
        P=array('POSITION').reshape(-1,3).copy()
        P[:,1:]=P[:,[2,1]];P[:,1]*=-1
        N=array('NORMAL').reshape(-1,3).copy()
        N[:,1:]=N[:,[2,1]];N[:,1]*=-1
        m.from_pydata(P.tolist(),[],np.arange(len(P)).reshape(-1,3).tolist(),shade_flat=False)
        m.normals_split_custom_set_from_vertices(N.tolist())
        C=array('COLOR_0').reshape(-1,4)/255.
        C[:,:3]*=.2+.8*C[:,3:]
        C[:,3]=np.clip(array('TEXCOORD_1').reshape(-1,2)[:,1],0,1)
        a=m.color_attributes.new('surface','FLOAT_COLOR','POINT')
        a.data.foreach_set('color',C.astype('f4').flatten())
        m.materials.append(mat)
        return link(nm,m),P
    mat=bpy.data.materials.new('Proof');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    col=nodes.new('ShaderNodeVertexColor');col.layer_name='surface'
    bs=nodes['Principled BSDF']
    for k in ('Base Color','Emission Color'):
        mat.node_tree.links.new(col.outputs[0],bs.inputs[k])
    mat.node_tree.links.new(col.outputs[1],bs.inputs['Emission Strength'])
    bs.inputs['Roughness'].default_value=.73
    S.world.use_nodes=True
    sky=S.world.node_tree.nodes['Background'].inputs[0]
    sun=link('Sun',bpy.data.lights.new('Sun','SUN'));sun.rotation_euler=(.8,0,-.74);sun.data.angle=.09
    cam=link('Eye',bpy.data.cameras.new('Eye'));S.camera=cam
    cam.data.clip_end=350
    bpy.ops.mesh.primitive_plane_add(size=510)
    ground=bpy.context.object
    gm=bpy.data.materials.new('ground');gm.use_nodes=True;gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.107,.128,.095,1)
    ground.data.materials.append(gm)
    if gallery:
        board=Image.new('RGB',(4*W+18,5*W+24),(35,34,34))
        fill=link('Flame',bpy.data.lights.new('Flame','POINT'))
        fill.data.color=(1,.423,.109)
        fill.data.shadow_soft_size=.354
        order=NAMES[:7]+['greatsword']+NAMES[7:11]+['battlefield']
        tile=W
    for name in (NAMES if gallery else names):
        near,P=visual(name,['mesh','det'])
        far,_=visual(name,['far'])
        centre=V((P.max(0)+P.min(0))*.5)
        centre.z=P[:,2].max()*(.333 if name=='greatsword' else .49)
        wide=name.startswith(('graves','drywall','battle'))
        h=round(W*(.62 if wide else 1.22))
        sheet=Image.new('RGB',(W*2+W//2,h))
        angles=[(21,-34),(-58,158),(-9,42)][iteration-1]
        if gallery:
            j=order.index(name)
            W=tile if j<8 else 2*tile+6
            h=round(tile*1.24) if j<8 else round(tile*.722)
            if j>=8:
                base_y=2*(round(tile*1.24)+6)
                bottom=5*tile+24-base_y-tile-6
                split=(bottom-6)//2
                h=[tile,tile,split,bottom-6-split,bottom][j-8]
            angles=([18,24,45,-21,22,16,-14,7,-38,27,16,-21,17][j],)
            fill.data.energy=0
            if name in MARKS:
                x,y,z=MARKS[name]
                fill.location=(x,-z,y)
                fill.data.energy=19 if j!=5 else 31
        for i in range(1 if gallery else 4):
            distant=i>=2; night=i%2
            near.hide_render=distant;far.hide_render=not distant
            sky.default_value=(.046,.077,.173,1) if night else (.31,.415,.57,1)
            sun.data.energy=.49 if night else 3.72
            sun.data.color=(.58,.74,1) if night else (1,.9,.75)
            if gallery:
                sky.default_value=(.235,.314,.452,1)
                sun.data.color=(1,.824,.615)
                sun.data.energy=3.61
                sun.rotation_euler=(.921,0,-.84)
                sun.data.angle=.18
            w0,h0=(W//2,h//2) if distant else (W,h)
            S.render.resolution_x=w0;S.render.resolution_y=h0
            ang=math.radians(angles[night])
            cam.location=centre+V((sin(ang),-cos(ang),0))*(120 if distant else 8)
            cam.location.z=1.65 if not gallery else (5.6 if name.startswith('graves') else 2.58 if wide else 1.91)
            cam.rotation_euler=(centre-cam.location).to_track_quat('-Z','Y').to_euler()
            R=A(cam.rotation_euler.to_matrix())
            q=(P-A(cam.location))@R
            B0=np.max(abs(q[:,:2]/q[:,2:])*[1,w0/h0])
            cam.data.lens=15.8*min(1,w0/h0)/B0
            S.render.filepath=os.path.join(folder,name+'_day.png' if gallery else 'proof_frame.png')
            if not gallery or name in names:bpy.ops.render.render(write_still=True)
            with Image.open(S.render.filepath) as im:
                if gallery:
                    if j<8:xy=((j%4)*(tile+6),(j//4)*(h+6))
                    elif j<10:xy=((j-8)*(2*tile+12),base_y)
                    else:xy=((j==12)*(2*tile+12),base_y+tile+6+(j==11)*(split+6))
                    board.paste(im,xy)
                else:sheet.paste(im,(min(i,2)*W,(i==3)*(h//2)))
        if not gallery:sheet.save(os.path.join(folder,name+'_'+str(iteration)+'.png'))
        for obj in (near,far):bpy.data.objects.remove(obj,do_unlink=True)
    if gallery:board.save(os.path.join(folder,'Old_Kingdom.jpg'),quality=94)


# Split fieldstones and the sign of the sleeping eye
ROCK=['978e7b','aaa18e','868471','79796a','bcb29d','928d7e','746f63']
def slab(b,p,size,c=None,mat=MO,rough=1):
    w,h,d=A(size)*.5
    r=b.r
    q=A([(1,.62),(.68,1),(-.69,1),(-1,.71),(-1,-.63),(-.68,-1),(.72,-1),(1,-.72)])
    q+=r.uniform(-.167,.167,q.shape)*rough
    j=r.uniform(-.142,.142,8)*rough
    P=[]
    for y,g in [(-1,.795),(-.58,1),(.55,.97),(1,.79)]:
        t=(q+r.uniform(-.084,.084,q.shape)*rough)*g
        P.append(np.stack([t[:,0]*w,(y+j)*h,t[:,1]*d],1)+p)
    skin(b,P,c or r.choice(ROCK),mat,.294)

def hoop(b,p,r,w,c,mat=BR,n=24,sides=6):
    with b.at(p):
        cord(b,[(r*cos(t),r*sin(t),0) for t in np.linspace(0,2*pi,n+1)],w,c,mat,sides)

def eye(b,p,k=1,c=ASH):
    with b.at(p,k=k):
        for s in SIDES:
            with b.at(k=(s,1,1)):
                cord(b,[(0,-.16,0),(.31,-.108,0),(.54,.013,0),(.806,.216,0)],[.081,.076,.066,.017],c,n=6)
                for a in (.162,.45):
                    cord(b,[(a,-.201+.275*a,0),(1.35*a,-.493+.412*a,0)],[.057,.012],c,n=5)
        cord(b,[(0,-.158,0),(0,-.544,0)],[.067,.015],c,n=5)

def wax(b,p,h=.21,r=.057,lit=False):
    with b.at(p):
        profile(b,[(0,r*1.34),(.023,r*1.23),(.037,r),(h-.01,r),(h,r*.72)],'e6c78c','paint',12)
        with b.detail():
            for i in range(3):
                a=i*2.086+.52
                x,z=r*cos(a),r*sin(a)
                cord(b,[(x,h-.004,z),(x,h*.81,z),(x,h*b.r.uniform(.34,.72),z)],[.013,.008,.012],'d9b980','paint',5)
            cord(b,[(0,h-.01,0),(0,h+.041,0)],.007,'342521',WOOD,5)
        if lit:profile(b,[(h+.009,.013),(h+.052,.032),(h+.121,.004)],'ffb452','paint',8,emit=1.)

def tower():
    b=B(210)
    for x in SIDES:
        for z in SIDES:
            slab(b,(x*.437,-.017,z*.426),(.914,.51,.913))
    eye(b,(0,.665,.643),.197,'534c38')
    box(b,(0,.341,0),(1.794,.315,1.794),LIME,'castle',.064)
    box(b,(0,.651,0),(1.306,.333,1.306),ASH,'castle',.045,.924)
    box(b,(0,.868,0),(1.224,.163,1.224),LIME,bev=.039,t=.79)
    profile(b,[(.92,.491),(.994,.463),(1.055,.366),(1.15,.347),(1.227,.401),(1.28,.387),(1.328,.349),(2.273,.302),(2.329,.364),(2.417,.365),(2.5,.45),(2.548,.471)],'c7bda7',n=24,s=.52)
    for i in range(8):
        with b.at(r=(0,i*45,0)):
            cord(b,[(0,1.275,.34),(0,1.523,.328),(0,2.115,.303),(0,2.319,.321)],[.024,.042,.03,.016],ASH,n=6)
    box(b,(0,2.559,0),(1.01,.139,1.01),ASH,t=1.14)
    box(b,(0,2.692,0),(1.239,.137,1.239),LIME,bev=.027)
    for i in range(4):
        with b.at(r=(0,i*90,0)):
            with b.at((.401,0,.401)):
                profile(b,[(2.75,.133),(2.817,.133),(2.863,.092),(3.345,.081),(3.411,.144),(3.466,.154)],LIME,n=16,s=.54)
            with b.at((0,0,.412)):
                for s in SIDES:
                    with b.at(k=(s,1,1)):
                        b.extr([(.098,3.453),(.368,3.226),(.368,3.46)],.148,ST,ASH,bev=.013)
    box(b,(0,3.486,0),(1.133,.133,1.133),ASH)
    box(b,(0,3.588,0),(1.37,.107,1.37),LIME,bev=.021)
    for i in range(3):
        w=1.379-.361*i
        box(b,(0,3.688+.105*i,0),(w,.144,w),['494e4d','606261','565659'][i],'slate',.023,1-.464/w)
    profile(b,[(3.944,.161),(4.011,.16),(4.046,.103),(4.181,.04)],COP,BR)
    lamp(b,0,3.032,0)
    for j in range(4):
        with b.at(r=(0,90*j,0)):eye(b,(0,2.652,.609),.166,'645541')
    b.mark('lantern',(0,3.1,.6))
    for i in range(5):wax(b,(-.396+.17*i,.495,.758+.049*sin(i)),.132+.044*(i%3))
    ivy(b,[(-.6-.05*cos(i),.949-i*.094,.51+.064*min(i,6)) for i in range(10)])
    b.colbox((0,.095,0),(1.79,.784,1.79))
    b.colbox((0,.727,0),(1.216,.48,1.216))
    b.colbox((0,1.748,0),(.635,1.62,.635))
    b.colbox((0,3.09,0),(1.063,1.114,1.063))
    with b.far():
        for y,h,w,c in [(.1,.8,1.81,LIME),(.7,.44,1.273,ASH),(2.607,.292,1.197,LIME),(3.541,.227,1.314,ASH)]:
            box(b,(0,y,0),(w,h,w),c,bev=0)
        profile(b,[(.9,.471),(1.29,.362),(2.346,.307),(2.583,.499)],LIME,n=8)
        box(b,(0,3.811,0),(1.38,.414,1.38),SL,bev=0,t=.11)
        for x in SIDES:
            for z in SIDES:box(b,(x*.4,3.12,z*.4),(.197,.81,.197),LIME,bev=0)
    out(b,'wayshrine')

def niche():
    b=B(235)
    for i in SIDES:slab(b,(.5*i,.04,0),(1.116,.47,1.406))
    box(b,(0,.354,0),(2.19,.239,1.541),LIME,'castle',.042)
    box(b,(0,.515,0),(1.979,.127,1.409),'958e7b',bev=.021)
    for i in range(5):
        slab(b,(0,.806+.43*i,-.341),(1.764,.498,.611),b.r.choice(ROCK),ST,.32)
    box(b,(0,1.565,-.054),(1.24,2.054,.186),'575248',MO)
    for s in SIDES:
        with b.at(k=(s,1,1)):
            box(b,(.755,.68,.159),(.47,.239,.769),ASH)
            for j in range(3):box(b,(.756,.99+.409*j,.128),(.361,.423,.718),b.r.choice(ROCK),'castle')
            box(b,(.756,2.026,.159),(.495,.174,.864),LIME,t=1.15)
            with b.at((.65,0,.491)):
                profile(b,[(.773,.091),(.849,.109),(.907,.078),(1.81,.069),(1.931,.125),(2.012,.12)],LIME,n=14)
            box(b,(.798,2.362,.027),(.318,.569,.744),ASH,'castle')
    for j in range(11):
        a=(j+.02)*pi/11;h=(j+.98)*pi/11
        with b.at((0,2.075,.271)):
            b.extr([(r*cos(t),r*sin(t)) for t,r in [(a,.544),(a,.837),(h,.837),(h,.544)]],.665,ST,'d4c5a8' if j==5 else b.r.choice(ROCK),bev=.016)
    b.extr([(-1.021,2.544),(1.021,2.544),(0,3.382)],1.018,ST,ASH)
    for s in SIDES:
        with b.at(k=(s,1,1)):
            with b.at((0,3.471,0),(0,0,-37)):
                box(b,(.762,-.087,0),(1.557,.181,1.481),'564435',WOOD,.035)
                for j in range(4):
                    for k in range(3):
                        box(b,(.207+.387*j,.058-.012*j,(k-1)*.538),(.455,.132,.536),b.r.choice(['474f54','555655','65645e','50535a']),'slate',.02)
    with b.at((0,3.516,0),(90,0,0)):
        profile(b,[(-.807,.135),(.807,.135)],'62635c','slate',16)
    with b.at((0,.574,.259),k=.34):
        flutes(b,[(0,0,.927,.624,.083,0),(.29,0,.843,.573,.112,.34),(1.61,0,.536,.483,.076,1.47),(2.627,0,.643,.482,.084,2.12),(3.214,0,.783,.468,.055,2.414),(3.787,0,.352,.324,.041,2.8)],'c7bda9',32,7)
        hoop(b,(0,4.04,-.489),.964,.085,GILT)
        with b.at((0,3.511,0),(9,0,0),1.24):
            with b.at((0,-4.04,0)):cast(b,2688,3300)
        gem(b,(0,3.991,.477),(.282,.431,.248),LIME,n=14)
        for s in SIDES:
            with b.at(k=(s,1,1)):
                cord(b,[(.571,3.25,.061),(.745,2.813,.19),(.646,2.259,.39),(.302,2.606,.561),(.088,2.914,.675)],[.237,.213,.236,.184,.096],PALE,n=12)
                gem(b,(.083,3.019,.668),(.091,.251,.114),PALE)
        eye(b,(0,2.188,.449),.468,COP)
    for i in range(6):
        wax(b,(-.402+.148*i,.576,.579+.049*sin(4*i)),[.26,.107,.154,.41,.246,.177][i],.056,i in [1,3,4])
    for i in range(7):
        p=(-.47+.065*cos(i*2),.918+.122*sin(i*4),.548+.102*sin(i))
        cord(b,[(-.34,.579,.571),(-.414,.734,.56),p],.007,'766340',WOOD,4)
        b.rock(p,(.052,.064,.047),WOOD,b.r.choice(['814c31','b08647','8f6548']),1)
    ivy(b,[(-.91+.037*sin(i),2.542-.123*i,.461+.106*sin(.412*i)) for i in range(12)],.145)
    b.mark('lantern',(0,1.5,.8))
    b.colbox((0,.185,0),(2.086,.774,1.458))
    b.colbox((0,1.636,-.038),(1.801,2.127,1.057))
    b.colbox((0,2.861,0),(1.968,.408,1.383))
    b.colbox((0,3.23,0),(.994,.494,1.383))
    with b.far():
        box(b,(0,.177,0),(2.15,.785,1.5),LIME,bev=0)
        box(b,(0,1.641,-.3),(1.76,2.212,.698),ASH,bev=0)
        for s in SIDES:
            box(b,(s*.749,1.61,.233),(.442,2.144,.631),LIME,bev=0)
            with b.at((s*.606,3.031,0),(0,0,-s*37)):box(b,(0,0,0),(1.631,.261,1.58),SL,bev=0)
        box(b,(0,3.436,0),(.33,.345,1.58),SL,bev=0)
        b.extr([(-1,2.48),(1,2.48),(0,3.4)],1.042,ST,ASH)
        with b.at((0,.55,.256)):profile(b,[(0,.292),(.623,.194),(1.097,.264),(1.394,.13),(1.613,.154)],PALE,n=9)
        for i in range(3):
            with b.at((.16*i-.12,.553,.596)):
                profile(b,[(0,.056),(.259,.052)],'e6c78c',n=6)
                profile(b,[(.248,.032),(.331,.007)],'ffb452','paint',5,emit=.97)
    out(b,'wayshrine_b')


def strip(b,rows,c,th=.016):
    # Paired selvages in space with a raised fold along the middle
    rings=[]
    for l,r in rows:
        l=A(l);r=A(r)
        m=(l+r)*.5+[0,0,.13*np.linalg.norm(l-r)]
        rings.append([l,m,r,r+[0,0,-th],m+[0,0,-th],l+[0,0,-th]])
    skin(b,rings,c,'fabric',.48)

def cairn():
    b=B(236)
    for i in range(7):
        w=1.515-.18*i
        x=-.02+.071*sin(4*i)
        with b.at((x,.017+i*.278,.024*cos(i)),(0,9*cos(i),3*sin(2*i))):
            slab(b,(0,0,0),(w,.432-.014*i,w*.929),b.r.choice(ROCK))
            with b.far():profile(b,[(-.171,w*.39),(.015,w*.527),(.173,w*.362)],ASH if i%2 else LIME,n=6,s=.35)
    for i in range(13):
        a=i*2.4
        r=.66 if i<9 else .49
        b.rock((cos(a)*r,.071 if i<9 else .394,r*sin(a)),(.236,.212,.214),MO,b.r.choice(ROCK),1)
    post=[(.68,-.168,-.039),(.819,.856,.061),(.941,1.639,.122),(.902,2.404,.133),(1.016,3.147,.16)]
    arm=[(1.139,2.894,.153),(.842,2.931,.165),(.464,3.077,.2),(.097,3.146,.195)]
    for pts,r in [(post,[.153,.126,.118,.114,.085]),(arm,[.083,.094,.08,.064])]:
        cord(b,pts,r,'67503a',WOOD,12,.48)
        with b.far():cord(b,pts,r,'67503a',WOOD,5)
    cord(b,[(.934,2.55,.161),(.584,3.012,.176)],[.052,.065],IRON,BR)
    cord(b,[(.365,3.104,.196),(.365,2.773,.196)],.023,COP,BR,8)
    for x,y,z in [(.919,2.791,.143),(.921,1.664,.121),(.797,.82,.056)]:
        with b.at((x,y,z)):
            for j in range(4):
                y0=j*.037
                profile(b,[(y0,.132),(y0+.02,.148),(y0+.039,.132)],'9a7952',WOOD,12)
    with b.at((.36,2.247,.2)):
        profile(b,[(0,.321),(.048,.332),(.078,.291),(.123,.263),(.256,.221),(.398,.213),(.472,.178),(.526,.073),(.595,.058)],'887048',BR,28)
        for y,r in [(.112,.277),(.353,.234),(.393,.228)]:
            profile(b,[(y-.015,r-.015),(y,r),(y+.022,r-.014)],GILT,BR)
        gem(b,(0,-.036,0),(.092,.112,.092),IRON,BR)
        for i in range(8):
            with b.at(r=(0,i*45,0)):
                gem(b,(0,.239,.222),(.043,.073,.028),IRON,BR,7)
        with b.far():profile(b,[(0,.329),(.28,.224),(.545,.138)],COP,BR,8)
    cord(b,[(.905,1.814,.096),(.897,1.81,.228),(.904,1.74,.256),(.912,1.652,.153)],.043,'846244',WOOD,9)
    for j in range(5):
        x0=.927-j*.018;y0=1.813-j*.019
        rows=[]
        for k in range(8):
            t=k/7
            x=x0-t*(.26+j*.321)+.117*sin(7*t+j)*t
            y=y0-t*(1.294-.079*j)
            z=.168+.428*t+.196*sin(t*3.14)+.087*cos(8*t+j)*t
            w=.055+.015*sin(j+9*t)
            rows.append(((x-w,y,z),(x+w,y+(.104 if k==7 else 0),z+.037*sin(k))))
        strip(b,rows,['745044','948974','535e62','875046','96815d'][j])
    # A night light is tied beneath the bell, in front of the cairn.
    with b.at((.36,1.966,.421),k=.534):
        lamp(b,0,0,0)
    cord(b,[(.36,2.293,.415),(.36,2.087,.421)],.016,IRON,BR)
    with b.far():
        cord(b,[(.36,3.114,.2),(.36,2.72,.2)],.047,IRON,BR,5)
        cord(b,[(.36,2.31,.393),(.36,2.111,.42)],.042,IRON,BR,5)
        strip(b,[((.826,1.74,.18),(.973,1.81,.181)),((.27,1.2,.566),(.51,1.33,.538)),((-.282,.702,.594),(.12,.748,.584))],'755045',.042)
    b.mark('lantern',(.36,2.5,.6))
    b.colbox((0,.317,0),(1.345,.92,1.304))
    b.colbox((0,1.18,0),(.758,.931,.744))
    with b.at((.858,1.467,.109),(4,0,-6)):b.colbox((0,0,0),(.211,3.21,.213))
    out(b,'wayshrine_c')


# The old seeded plots, including the omitted lots and individual tilts.
PLOTS=[
[(-4.55,-3.36,-6,4,-6),(-4.31,.63,11,5,-2),(-1.50,-3.94,5,-3,-4),(-1.16,.1,14,-1,3),(1.18,-3.25,-8,1,1),(1.33,.27,2,-4,-6),(.85,3.46,3,6,3),(3.61,-3.57,1,7,6),(3.89,-.5,-8,-2,-4),(3.72,3.33,-5,4,2)],
[(-4.53,-3.75,5,-3,5),(-4.15,-.16,13,-4,17),(-3.91,3.15,-6,8,-2),(-1.45,-3.1,16,-9,-4),(-1.47,-.16,5,-3,8),(-1.55,2.94,8,-10,-6),(.84,-3.28,-2,-2,1),(1.08,.13,-5,1,-5),(1.04,3.97,-1,1,-3),(4.14,-3.22,5,-6,-16),(4.12,-.27,-7,7,-2),(3.87,3.18,15,-7,-8)]]

def stone_eye(b,h,k):
    # Low relief on the dressed face
    with b.at((0,h-.433,.162)):
        hoop(b,(0,0,0),.247,.025,'776c58',ST,24,5)
        if k:
            eye(b,(0,.026,.006),.255,'514b3f')
            gem(b,(0,.116,.003),(.034,.06,.023),'7e6747',n=6)
        else:
            for s in SIDES:
                cord(b,[(.084*s,-.108,0),(.106*s,.069,0),(0,.149,0)],.021,'5a513e',n=5)
            cord(b,[(-.118,-.122,0),(.118,-.122,0)],.024,'514b3f',n=5)
            gem(b,(0,-.018,0),(.046,.074,.025),'d1b37a',n=6)
        for j in range(3):
            y=-.354-.083*j;w=[.198,.155,.081][j]
            cord(b,[(-w,y,0),(w,y,0)],.013,'746954',n=4)
def marker(b,i,h):
    c=b.r.choice(['c4bca8','a09b8d','938979','b2ad9d','b4a586'])
    edge=[(-.377,-.23),(.368,-.23),(.435,h-.438)]
    if i%3==0:edge += [(.389,h-.24),(.286,h-.109),(.155,h-.028),(.008,h),(-.166,h-.024),(-.31,h-.129),(-.402,h-.29)]
    elif i%3==1:edge += [(.386,h-.212),(.047,h),(-.072,h-.021),(-.422,h-.258)]
    else:edge += [(.431,h-.113),(.296,h),(-.193,h-.026),(-.409,h-.243)]
    edge+=[(-.432,h-.424)]
    b.extr(edge,.32,ST,c,bev=.034)
    stone_eye(b,h,i%2)
    slab(b,(0,.037,0),(1.012,.369,.692),ASH)
    b.colbox((0,(h-.307)*.5,0),(.757,h+.121,.32))
    with b.far():
        b.extr([(-.39,-.167),(.39,-.167),(.427,h-.214),(0,h),(-.427,h-.214)],.327,ST,c)
        box(b,(0,.057,0),(.957,.27,.569),ASH,bev=0)
    if i%3==2:
        ivy(b,[(.349+.045*sin(j),h-.235-j*.11,.166) for j in range(8)],.129)

def broken_column(b):
    box(b,(0,.135,0),(1.159,.631,1.125),ASH,'castle',.065)
    box(b,(0,.466,0),(1.193,.156,1.19),LIME,bev=.043,t=.89)
    profile(b,[(.52,.531),(.58,.53),(.657,.419),(.743,.489),(.812,.464),(.836,.397),(.962,.39),(.997,.429),(1.072,.433),(1.101,.368)],LIME,n=24,s=.55)
    t=np.arange(48)*2*pi/48
    r=.342+.031*np.cos(t*12)
    p=[]
    for y,k in [(1.071,1.07),(1.78,.97),(2.407,.881)]:
        u=y+t*0
        if y>2:u+=.216*np.cos(t+.71)+.087*np.sin(t*5)+.071*np.cos(9*t)
        p.append(np.stack([np.cos(t)*r*k,u,np.sin(t)*r*k],1))
    skin(b,p,'c3bca8',smooth=.54)
    for i in range(2):
        ivy(b,[(.31*cos(.718+.093*j+i),2.392-.124*j,.305*sin(.718+.093*j+i)) for j in range(11)],.13)
    b.colbox((0,.34,0),(1.09,.874,1.09))
    b.colbox((0,1.591,0),(.628,1.716,.628))
    with b.far():
        box(b,(0,.225,0),(1.18,.63,1.18),ASH,bev=0)
        profile(b,[(.52,.49),(.977,.416),(2.543,.297)],LIME,n=7)

def chest(b):
    box(b,(0,-.069,.613),(1.274,.425,2.193),ASH,MO,.055)
    box(b,(0,.174,.613),(.937,.192,1.92),'49483c',ST)
    for s in SIDES:
        box(b,(s*.496,.309,.612),(.189,.437,1.764),LIME,'castle',.039)
        box(b,(0,.309,.612+s*.906),(1.176,.437,.177),LIME,'castle',.031)
        for f in SIDES:
            box(b,(s*.514,.341,.613+.824*f),(.214,.478,.252),ASH)
        for j in range(3):
            with b.at((s*.591,.294,.613+(j-1)*.533),(0,90*s,0)):
                eye(b,(0,0,0),.236)
    with b.at((.197,.636,.437),(0,13,0)):
        box(b,(0,0,0),(1.263,.217,2.206),'b6ae9d',ST,.05)
        box(b,(0,.136,0),(1.097,.133,2.015),LIME,bev=.035,t=.887)
        with b.at((0,.205,0),(-90,0,0)):
            hoop(b,(0,0,0),.307,.037,ASH,ST)
            eye(b,(0,0,.01),.33)
        wax(b,(-.239,.202,.687),.315,.072)
        b.colbox((0,.061,0),(1.236,.331,2.17))
        with b.far():box(b,(0,.024,0),(1.255,.334,2.172),LIME,bev=0)
    b.colbox((0,.18,.612),(1.2,.692,2.089))
    with b.far():box(b,(0,.18,.612),(1.2,.692,2.089),ASH,bev=0)
    ivy(b,[(-.558+.044*cos(j),.539-j*.043,1.051+.089*j) for j in range(8)],.137)

def boat(b):
    for s in SIDES:
        for j in range(8):
            a=pi*(j+.5)/8
            x=s*.647*sin(a);z=.958-1.25*cos(a)
            with b.at((x,.037,z),(0,s*math.degrees(math.atan2(.647*cos(a),1.25*sin(a))),0)):
                slab(b,(0,0,0),(.312,.29+.145*abs(cos(a)),.293+.205*sin(a)))
                if j%2==0:
                    with b.far():box(b,(0,.015,.139),(.283,.286,.78),ASH,bev=0)
    for j in range(7):
        b.rock((.126*sin(j),-.038,.455+.191*j),(.441,.156,.53),MO,'686749',1)

def graves(alt):
    b=B(207+alt)
    for i,(x,z,yaw,pitch,roll) in enumerate(PLOTS[alt]):
        with b.at((x,0,z),(0,yaw,0)):
            if i==3+alt:
                with b.at(r=(pitch,0,roll)):broken_column(b)
                with b.at((.67,.142,.791),(76,31,3)):
                    profile(b,[(-.59,.301),(-.094,.312),(.003,.4),(.179,.392)],ASH,n=24)
                b.colbox((.584,.144,.703),(.581,.54,.66))
            elif i==(2 if alt else 5):
                with b.at((0,-.033,-.123),(-3,0,3)):chest(b)
            else:
                with b.at(r=(pitch,0,roll)):
                    marker(b,i+alt,[1.73,1.361,1.571,1.879,1.234,1.664][(i+alt)%6])
                if i in ([0,7] if alt else [1,4]):boat(b)
            for j in range(4):
                p=(b.r.uniform(-.544,.544),-.023,b.r.uniform(.153,.713))
                b.rock(p,A([.194,.143,.183])*b.r.uniform(.52,1.21),MO,b.r.choice(ROCK+[MOSS]),1)
    for d in b.k['s']:
        y=d['p'][...,1]
        d['p'][...,1]=np.maximum(y,-.384 if alt else -.304)
    out(b,'graves_b' if alt else 'graves_a')

def fieldwall(alt):
    b=B(211+alt);r=b.r
    end=2.892 if alt else 2.977
    for j in range(5):
        # Alternate bonds. At the breach each bed stops one stone short.
        spans=[(-2.547,end)] if not alt else [(-2.547,[.04,-.125,-.337,-.671,-.873][j]),([1.13,1.292,1.514,1.671,1.922][j],end)]
        for a,t in spans:
            n=max(2,round((t-a)/[.688,.517,.589,.487,.253][j]))
            ws=r.uniform(.68,1.33,n);ws*=(t-a)/ws.sum()
            x=a
            for i,w in enumerate(ws):
                top=j==4
                y=.811 if top else -.029+.197*j
                h=r.uniform(.317,.47) if top else r.uniform(.22,.273)
                dep=(.793-.075*j)*r.uniform(.938,1.132)
                with b.at((x+w/2,y+r.uniform(-.022,.022),r.normal()*.028),(r.uniform(-7,7),r.uniform(-6,6),r.uniform(-13,13) if top else r.uniform(-4,4))):
                    slab(b,(0,0,0),(w*1.051,h,dep),r.choice(ROCK+([MOSS] if j<2 else [])),rough=.89)
                    if top:
                        with b.far():box(b,(0,-.037,0),(w*1.105,h,.427),ASH,bev=0)
                x+=w
            if j in (1,3):
                with b.far():
                    box(b,((a+t)/2,.067 if j==1 else .482,0),(t-a,.44,.717 if j==1 else .57),ASH if j==1 else 'a39c8a',bev=0)
    if alt:
        for x,z,k in [(.044,.649,.7),(.249,1.39,.45),(1.226,.644,.51),(-.473,1.051,.58),(1.658,.742,.62),(-.11,1.702,.46),(.961,1.244,.376)]:
            with b.at((x,.028,z),(9,r.uniform(-54,54),11)):
                slab(b,(0,0,0),(k,.279,.449))
                if k>=.51:
                    with b.far():box(b,(0,0,0),(k,.253,.429),ASH,bev=0)
        for a,t,y in [(-2.54,-.697,.928),(-.697,-.113,.366),(1.204,1.759,.414),(1.759,end,.938)]:
            b.colbox(((a+t)/2,y*.5,0),(t-a,y,.656))
    else:b.colbox((.202,.427,0),(5.51,.982,.666))
    for j in range(19):
        x=r.uniform(-2.4,2.83)
        if alt and .05<x<1.15:continue
        b.rock((x,.044,r.choice(SIDES)*.352),(.201,.113,.146),MO,r.choice(ROCK+[MOSS]),1)
    for st in (b.k,b.farv):
        for d in st['s']:
            y=d['p'][...,1]
            d['p'][...,1]=np.where(y>0,y*.944,y*(.9 if alt else .49))
    out(b,'drywall_b' if alt else 'drywall')


# Remains of the levy
def standard(b,x,z,h,k):
    with b.at((x,-.266,z),(3,0,-4)):
        cord(b,[(0,0,0),(0,h+.146,0)],[.079,.052],'543c2b',WOOD,9)
        cord(b,[(-.162,h-.084,0),(1.63,h-.084,0)],[.044,.031],COP,WOOD,8)
        with b.far():
            cord(b,[(0,0,0),(0,h+.261,0)],.071,IRON,WOOD,4)
        with b.at((0,h,0)):
            profile(b,[(-.32,.082),(.033,.082),(.091,.139),(.179,.083),(.343,.009)],COP,BR,10)
            for i in range(3):
                hoop(b,(.073+.451*i,-.102,0),.07,.019,IRON,BR,10,4)
            # Tears start from the free edge. Adjacent gores share the same fold.
            def point(u,v):
                return (.048+1.469*u+.267*v,-.092-1.68*v-.062*v*sin(9*u),.264*v*sin(6.7*u+1.88*v)+.091*v*sin(7*u))
            for i in range(9):
                u=i/9;v=(i+1)/9
                m=[.99,.826,.748,.983,.614,.777,.419,.585,.319][(i+k*2)%9]
                rows=[]
                for j in range(6):
                    a=min(.145*j,m)
                    q=[point(u,a),point(v,a)]
                    if j==5:q=[point(u+.014,m),point(v-.024,m*.89)]
                    rows.append(q)
                    if a>=m:break
                strip(b,rows,('6c2f2b' if k==0 else '64332e') if i not in [1,7] else '986044',.024)
            with b.far():
                strip(b,[(point(0,0),point(1,0)),(point(.1,.857),point(.95,.411))],'6c3229',.051)
    with b.at((x,0,z),(3,0,-4)):b.colbox((0,h*.48,0),(.126,h,.126))

def shield(b,p,r,k):
    with b.at(p,r):
        with b.at(r=(90,0,0)):
            profile(b,[(-.087,.46),(-.067,.581),(.011,.582),(.061,.51),(.139,.248),(.139,.025)],['743530','384b4b','7f5435'][k],WOOD,n=24)
            
            profile(b,[(.113,.209),(.148,.226),(.167,.194),(.175,.151),(.26,.113),(.298,.047)],'947048',BR,n=20)
            with b.far():profile(b,[(-.059,.56),(.104,.56)],RUST,WOOD,8)
        hoop(b,(0,0,.022),.555,.047,'78634a',BR,24)
        for i in range(8):
            with b.at(r=(0,0,i*45)):
                if not i%2:
                    cord(b,[(.171,0,.136),(.43,0,.094),(.538,0,.042)],[.049,.026,.039],GILT,BR,6)
                b.rock((.468,0,.086),(.029,.029,.03),BR,IRON,1)
        b.colbox((0,0,0),(.937,.921,.158))

def wheel(b):
    with b.at((-1.817,.669,-.481),(19,26,-12),1.173):
        # One missing felloe, two splintered spokes
        for i in range(10):
            a=(i+1.27)*pi/5
            with b.at(r=(0,0,math.degrees(a))):
                cord(b,[(0,0,0),(.327 if i in (0,1) else .811,0,0)],[.071,.021 if i in (0,1) else .046],'674532',WOOD,7)
                if i in (0,1):continue
                with b.at(r=(0,0,18)):
                    box(b,(.759,0,0),(.156,.522,.175),'76523a',WOOD,.026)
                    box(b,(.835,0,0),(.048,.558,.184),'684636',BR,.012)
                    with b.far():
                        box(b,(.762,0,0),(.17,.551,.19),COP,WOOD,0)
                        if i%2==0:box(b,(.399,0,0),(.767,.081,.066),IRON,WOOD,0)
        with b.at(r=(90,0,0)):
            profile(b,[(-.445,.099),(-.297,.189),(.188,.187),(.251,.164),(.314,.084)],'68503a',WOOD,n=16)
            profile(b,[(.139,.196),(.197,.204),(.211,.192)],IRON,BR,n=16)
        b.colbox((0,-.157,0),(1.51,1.271,.201))

def battle():
    b=B(216)
    standard(b,.4,.2,5.131,0);standard(b,-3.1,1.6,4.041,1)
    wheel(b)
    # A broken axle beside the rim. A snapped lance lies across the foot of the standard.
    cord(b,[(-2.63,.084,-.31),(-2.23,.295,-.522),(-1.79,.585,-.61)],[.105,.147,.127],'533c2c',WOOD,10)
    cord(b,[(.429,.091,1.32),(.977,.057,.859),(2.981,.065,-.697)],[.057,.065,.048],'6c5038',WOOD,7)
    for s in SIDES:
        with b.at((-.108+.063*s,.105,1.824+.184*s),(2,28*s,-6)):
            box(b,(0,0,0),(1.441,.087,.174),COP,WOOD,.014)
    with b.far():
        cord(b,[(-2.71,.11,-.31),(-1.73,.69,-.59)],.166,IRON,WOOD,6)
    for i,(x,z,h,p,yaw,lean) in enumerate([(-3.69,-1.44,2.73,11,31,13),(-2.995,-1.72,3.264,-12,13,-12),(-2.12,1.726,2.36,16,25,-21),(-.79,3.204,2.88,10,17,-12),(.083,-1.712,3.365,-9,8,19),(1.51,-1.36,2.8,15,-21,-27),(2.667,.05,3.43,12,31,9),(2.102,1.589,2.394,-12,-21,-12),(-.712,.154,3.186,13,30,9)]):
        with b.at((x,-.237,z),(p,yaw,lean)):
            cord(b,[(0,0,0),(0,h,0)],[.052,.033],'624532',WOOD,8)
            with b.at((0,h-.103,0)):
                profile(b,[(-.109,.047),(-.045,.057),(.107,.052),(.146,.04)],RUST,BR,8)
                with b.at(k=(1,1,.374)):
                    profile(b,[(.111,.08),(.223,.111),(.607,.006)],'957458',BR,4,s=.06)
                if i%3==1:
                    strip(b,[((-.031,0,0),(.077,-.005,0)),((.204,-.203,.081),(.356,-.159,.087)),((.64,-.472,.115),(.643,-.317,.149))],'783c30')
            with b.far():cord(b,[(0,0,0),(0,h+.328,0)],.048,IRON,WOOD,4)
            b.colbox((0,h*.5,0),(.065,h,.065))
    for k,(p,r) in enumerate([((-.743,.227,2.165),(61,15,-28)),((2.59,.411,.362),(28,12,9)),((-3.61,.131,-.98),(73,42,74))]):
        shield(b,p,r,k)
    for x,z,t in [(-2.63,1.423,-23),(.683,-2.083,42),(1.531,2.551,21)]:
        with b.at((x,.042,z),(4,t,0)):
            cord(b,[(-.987,.03,0),(.894,-.047,0)],[.058,.031],COP,WOOD)
    for i in range(13):
        b.rock((b.r.uniform(-3.25,2.848),-.043,b.r.uniform(-2.19,3.13)),(.332,.174,.227),MO,b.r.choice([ASH,IRON,'684936']),1)
    # A stub of the old spear socket remains in the split rim.
    with b.at((-2.633,.116,-.273),(71,0,0)):
        profile(b,[(-.178,.114),(-.097,.129),(.039,.127),(.128,.104)],RUST,BR,n=16)
    out(b,'battlefield')


def ironblade(b):
    # A raised spine and two fullers, with impact damage cut out of each edge.
    rings=[];colors=[]
    for y,l,r in [(0,0,0),(2.7,0,0),(3.25,0,0),(3.4,.157,0),(3.47,.038,0),(3.58,0,0),(4.97,0,0),(5.06,0,.142),(5.296,0,.298),(5.414,0,.118),(5.451,0,.158),(5.61,0,0),(6.828,0,0),(6.922,.176,0),(7.085,.32,0),(7.317,.043,0),(7.42,0,0),(8.268,0,0),(8.841,0,0),(9.184,0,0),(9.894,0,0)]:
        w=.936+.024*y+(.104 if y>8.42 else 0)
        edge=[(w-r,.043),(w-r-.164,.184),(.472,.256),(.389,.213),(.207,.215),(.118,.307),(0,.341),(-.118,.307),(-.207,.215),(-.389,.213),(-.472,.256),(-w+l+.164,.184),(-w+l,.043)]
        pts=[(x,y,z) for x,z in edge]+[(x,y,-z) for x,z in edge[::-1]]
        rings.append(pts)
        c=['cec9b3','98978e','888b89','4e5154','494847','b38a52','d0ad6f','b38a52','494847','4e5154','888b89','98978e','cec9b3']
        colors.append([hexc(i)*(.72 if r+l>.12 else 1) for i in c+c[::-1]])
    skin(b,rings,colors,BR,.109)
    b.colbox((0,5.532,0),(2.103,8.795,.524))
    for s in SIDES:
        with b.at(k=(1,1,s)):
            for j in range(4):
                y=3.642+1.051*j
                for x in SIDES:
                    cord(b,[(0,y-.222,.342),(x*.317,y,.251),(0,y+.284,.342)],.033,'b4905d',BR,5)
    with b.far():
        with b.at(k=(1,1,.293)):profile(b,[(0,.919),(9.91,1.238)],'a2a299',BR,4,.12)

def relic(b):
    # A pair of swept, ribbed quillons. Tarnished bronze at contact points.
    for s in SIDES:
        with b.at(k=(s,1,1)):
            for j in range(3):
                with b.at((0,-j*.241,-j*.006),k=(1-.109*j,1,1-.173*j)):
                    b.extr([(.161,10.035),(2.739,9.471),(3.195,9.497),(3.305,9.793),(2.641,10.127),(.68,10.606)],.786-j*.064,BR,['807663','514d46','8a7656'][j],bev=.065)
            with b.at((3.043,9.711,0),(0,0,-19)):
                with b.at(k=(.81,1,1)):
                    profile(b,[(-.963,.068),(-.353,.479),(-.309,.562),(-.187,.566),(-.128,.511),(.218,.501),(.331,.541),(.689,.161),(.808,.051)],COP,BR,12,.37)
                    profile(b,[(.174,.52),(.245,.55),(.297,.545)],GILT,BR,12)
                gem(b,(0,0,.468),(.199,.209,.093),GILT,BR)
            cord(b,[(.817,10.372,.396),(2.475,9.969,.397),(2.889,9.776,.375)],[.081,.063,.039],GILT,BR)
            for j in range(4):
                b.rock((1.147+.408*j,10.068-.097*j,.397),(.085,.092,.065),BR,'aea184',1)
            with b.at((1.735,9.95,0),(0,0,-14)):
                b.colbox((0,0,0),(3.288,.965,.811))
                with b.far():
                    box(b,(0,0,0),(3.311,.897,.888),COP,BR,0)
                    gem_far(b,(1.368,0,0),(.451,.902,.58),COP)
    with b.at((0,9.904,0),(0,0,45)):
        box(b,(0,0,0),(1.659,1.659,1.043),IRON,BR,.16)
    for s in SIDES:
        with b.at((0,9.952,.521*s),k=(1,1,s)):
            with b.at(r=(90,0,0)):
                profile(b,[(-.161,.858),(-.016,.958),(.098,.918),(.186,.743),(.194,.574)],COP,BR,n=24)
                profile(b,[(.168,.68),(.217,.645),(.228,.595)],'41454a',BR,n=20)
            hoop(b,(0,0,.19),.712,.071,'c6a56b',BR,24,5)
            eye(b,(0,.038,.239),.69,GILT)
            gem(b,(0,.244,.236),(.091,.139,.063),GILT,BR,n=6)
    profile(b,[(10.259,.647),(10.706,.617),(10.864,.497),(10.962,.529),(11.09,.459),(12.27,.393),(13.372,.438),(13.604,.554),(13.751,.494),(14.19,.307)],'483633','leather',24)
    for j in range(11):
        y=10.987+j*.225
        with b.at((0,y,0),(9*sin(j*.43),0,(-1)**(j//3)*9)):
            r=.473+.031*cos(j*.62)
            profile(b,[(-.139,r-.024),(-.088,r+.021),(.143,r)],['6e5545','93694e','846249','764935'][j%4],'fabric',12)
    for y in [10.753,13.537]:
        with b.at((0,y,0)):profile(b,[(-.127,.507),(-.079,.597),(.07,.591),(.117,.518)],GILT,BR)
    with b.at((0,14.35,0)):
        hoop(b,(0,0,0),.608,.217,COP,BR,24,7)
        hoop(b,(0,0,.166),.597,.061,GILT,BR,24,4)
        gem(b,(0,-.08,0),(.224,.476,.225),GILT,BR,n=10)
    b.colbox((0,12.268,0),(.902,4.399,.918))
    with b.far():
        gem_far(b,(0,9.914,0),(1.223,1.245,.849),COP)
        profile(b,[(10.35,.593),(13.831,.496)],'725241',WOOD,8)
        hoop(b,(0,14.35,0),.612,.241,COP,BR,12,5)

def swathe(b):
    for j in range(4):
        with b.at((0,7.94+.292*j,0),(0,0,[12,9,-13,-8][j]),(1,1,.303)):
            profile(b,[(-.225,1.331),(-.191,1.378),(.167,1.395),(.218,1.311)],['714138','8a4f3b','69372e','804636'][j],'fabric',12,.661)
    for j in range(3):
        rows=[]
        for i in range(13):
            t=i/12
            x=1.193+(.41+1.441*t+.624*j)*sin(1.642*t)+.207*sin(8*t+j)*t+(.556 if j==1 else -.254 if j==0 else .081)*t*t
            y=8.433-t*(3.38+j*.856)+.25*sin(t*6+j*.66)
            z=.061+.329*sin(t*5+j)*t+(.64-j*.42)*t
            w=.244-.086*t+.053*sin(t*9+j)
            rows.append(((x-w,y+.119*sin(t*10),z-.107),(x+w,y+.211*cos(t*11+j),z+.107)))
        strip(b,rows,['7d392f','8b513b','693b32'][j],.052)
        if j==1:
            with b.far():strip(b,rows[::4],RUST,.086)
    with b.far():
        with b.at(k=(1,1,.33)):profile(b,[(7.82,1.36),(9.01,1.43)],RUST,'fabric',7)

def sword():
    b=B(217)
    with b.at((0,-1.417,0),(5,0,9)):
        ironblade(b);relic(b);swathe(b)
    stones=[(0,-.211,.21,3.017,1.45,2.482),(-2.576,-.059,.824,1.695,1.147,1.477),(2.51,-.112,.826,1.651,1.137,1.282),(.855,.124,2.06,1.464,1.017,1.114),(-.724,.27,-1.266,1.592,1.126,1.423),(-3.892,-.166,-.079,1.48,.83,1.307),(4.173,-.131,-.703,1.17,.704,1.03),(-1.757,-.183,3.075,1.349,.989,1.077),(1.784,-.197,3.986,1.066,.656,1.037)]
    for i,(x,y,z,w,h,d) in enumerate(stones):
        c=b.r.choice(['645f59','797462','77766a','88816d','535555'])
        b.rock((x,y,z),(w,h,d),MO,c,2 if i<5 else 1,.47,.58,6)
        b.colbox((x,.39*(y+h),z),(w*1.43,.985*(y+h),d*1.37))
        with b.far():b.rock((x,y,z),(w,h,d),MO,c,1)
    for i in range(20):
        a=i*2.34
        b.rock((3.888*cos(a),.021,1+2.994*sin(a)),(.35,.418,.48),ST,b.r.choice(ROCK),1)
    out(b,'greatsword')


NAMES='mourner_b mourner_c mourner_d mourner_e wayshrine wayshrine_b wayshrine_c graves_a graves_b drywall drywall_b battlefield greatsword'.split()
LIMITS=dict(zip(NAMES,[9000]*4+[7000]*3+[14000]*2+[5000]*2+[9000]*2))
MARKS=dict(mourner_b=[0,2.4,1.4],mourner_e=[.62,5.6,.8],wayshrine=[0,3.1,.6],wayshrine_b=[0,1.5,.8],wayshrine_c=[.36,2.5,.6])

def audit(names):
    """Read back the GLBs and check engine data, including each separate collision box."""
    for nm in names:
        def get(parts):
            ds=[d for part in parts for d in mesh_data(nm,part)]
            assert all(np.isfinite(x).all() for d in ds for x in d.values())
            return np.concatenate([d['POSITION'] for d in ds])
        q=get(['mesh','det'])
        far=get(['far'])
        collision=get(['col'])
        p=q.reshape(-1,3)
        print(nm,len(q),len(far),len(collision)//12,p.min(0).round(3),p.max(0).round(3),np.ptp(p,0).round(3),flush=True)
        assert len(q)<=LIMITS[nm] and 200<=len(far)<=600,nm
        for box_tri in collision.reshape(-1,12,3,3):
            verts,idx=np.unique(box_tri.reshape(-1,3),axis=0,return_inverse=True)
            assert len(verts)==8
            idx=idx.reshape(-1,3)
            edges=sorted(zip(idx.flatten(),np.roll(idx,1,1).flatten()))
            assert sorted((v,u) for u,v in edges)==edges
        with open(os.path.join(GAME,'models',nm+'.glb'),'rb') as f:
            f.seek(12)
            size=int.from_bytes(f.read(4),'little')
            f.seek(20)
            nodes=json.loads(f.read(size))['nodes']
        marks={d['name']:d['translation'] for d in nodes if d['name'].startswith('at_')}
        assert marks==({'at_lantern':MARKS[nm]} if nm in MARKS else {})
        for part in ('mesh','det','far'):
            for d in mesh_data(nm,part):
                if (d['TEXCOORD_1'][...,1]>0).any():assert nm in MARKS

def contacts(names):
    """Report disconnected groups above the terrain to help inspect prop attachments."""
    for nm in names:
        for st in (['mesh','det'],['far']):
            T=np.concatenate([d['POSITION'] for part in st for d in mesh_data(nm,part)])
            _,idx=np.unique(T.reshape(-1,3).round(4),axis=0,return_inverse=True)
            idx=idx.reshape(-1,3)
            ids=np.arange(idx.max()+1)
            while True:
                m=ids[idx].min(axis=1)
                if (m[:,None]==ids[idx]).all():break
                np.minimum.at(ids,idx,m[:,None])
                ids=ids[ids]
            chunks=[T[ids[idx[:,0]]==i] for i in np.unique(ids)]
            lo=A([x.min((0,1)) for x in chunks]);hi=A([x.max((0,1)) for x in chunks])
            test=[kit.BVHTree.FromPolygons(x.reshape(-1,3).tolist(),np.arange(x.size//3).reshape(-1,3).tolist(),epsilon=.002) for x in chunks]
            grounded=set(np.where(lo[:,1]<.003)[0])
            queue=list(grounded)
            while queue:
                i=queue.pop()
                for k in np.where(((hi[i]+.005>=lo)&(lo[i]-.005<=hi)).all(1))[0]:
                    if k not in grounded and test[i].overlap(test[k]):
                        grounded.add(k);queue.append(k)
            loose=[(len(x),((hi[k]+lo[k])/2).round(3).tolist()) for k,x in enumerate(chunks) if k not in grounded]
            if loose:print(nm,st[0],len(loose),' '.join('%s:%s'%(n,','.join(str(round(q,2)) for q in p)) for n,p in loose[:22]),flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    names=[a for a in args if a in NAMES] or NAMES
    if 'proof' in args:proofs(names,int(args[args.index('proof')+1]),440)
    elif 'gallery' in args:proofs(NAMES,3,392,True)
    elif 'audit' in args:audit(names);contacts(names)
    else:
        for nm,make in zip(NAMES,(kneel,knight,fallen,raised,tower,niche,cairn,lambda:graves(0),lambda:graves(1),lambda:fieldwall(0),lambda:fieldwall(1),battle,sword)):
            if nm in names:make()
        audit(made)
