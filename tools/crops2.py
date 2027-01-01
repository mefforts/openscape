"""Late summer. Run with the bundled Blender, optionally -- wheat corn ..."""
import os
import sys
from math import sin, cos, pi, tau, sqrt, hypot
from functools import lru_cache

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import B, hexc, np, norm

Y = np.array([0., 1., 0.])
X = np.array([1., 0., 0.])
Z = np.array([0., 0., 1.])
rgb = lru_cache(None)(hexc)


def ray(a):
    return X*cos(a) + Z*sin(a)


def color(c):
    return rgb(c) if isinstance(c, str) else c


def grid(m, n, wrap=False):
    f = []
    for i in range(m-1):
        for j in range(n if wrap else n-1):
            a = i*n+j
            d = i*n+(j+1)%n
            f.extend([(a, a+n, d+n), (a, d+n, d)])
    return f


class Field(B):
    def u(self, r=1):
        return self.r.uniform(-r, r)

    def pick(self, seq):
        return seq[self.r.integers(len(seq))]

    def patch(self, v, f, t, layer='paint', back=False, normals=None):
        """Linear colour at each control point. Real backs for folded leaves."""
        p = np.asarray(v)[f]
        c = np.array([color(q) for q in t])[f]
        n = None if normals is None else np.asarray(normals)[f]
        if back:
            p = np.concatenate((p, p[:, ::-1]))
            c = np.concatenate((c, c[:, ::-1]*.91))
            if n is not None:
                n = np.concatenate((n, -n[:, ::-1]))
        self.tri(p, n, None, layer, c)

    def blade(self, points, side, widths, t):
        v, c = [], []
        for p, w, tint in zip(points[:-1], widths, t):
            v.extend([p-side*w, p+side*w])
            c.extend([tint, tint])
        k = len(v)
        self.patch(v+[points[-1]], grid(k//2, 2)+[(k-2,k,k-1)], c+[t[-1]], back=True)

    def branch(self, path, t, n=6, layer='bark', cap=False):
        self.loft([(p, r, r) for p, r in path], layer, t, n, cap=cap)

    def crown(self, p, size, rings, n, wobble=.08, layer='paint', phase=0, flutes=0):
        """Rings from root to crown, including a top centre. Radial folds for squash."""
        rx, h, rz = size
        v, t, ns = [], [], []
        for r, y, tint in rings:
            for i in range(n):
                a = phase+tau*i/n
                w = (1-flutes if i%3==0 else 1)
                d = ray(a)
                v.append(p+d*[rx,0,rz]*r*w*(1+self.u(wobble))+Y*h*(y+self.u(wobble*.6)))
                t.append(color(tint)*w**2*(1+self.u(wobble)))
                tilt = (y-.46)*2.3
                ns.append(d+Y*tilt+ray(a+pi/2)*flutes*(0,-2,2)[i%3])
        f = grid(len(rings),n,True)
        if flutes:
            f.extend((0,i,i+1) for i in range(1,n-1))
        k = len(v)
        f.extend((k-n+i,k,k-n+(i+1)%n) for i in range(n))
        v.append(p+Y*h*(1-flutes*.8))
        t.append(color(rings[-1][2])*(1-flutes*2))
        ns.append(Y)
        self.patch(v,f,t,layer,normals=ns)

    def beds(self, rows, width, high=.115, steps=19):
        for z in rows:
            v, t = [], []
            for i in range(steps+1):
                x = -6+12*i/steps
                drift = width*(.06*sin(1.3*x+z)+self.u(.055))
                for j in range(-2,3):
                    edge = i in (0,steps) or abs(j)==2
                    h = -.30 if edge else high*((1 if j==0 else .28)+self.u(.41))
                    v.append([x if edge else x+self.u(.12), h, z+drift+width*(j*.423+self.u(.114))])
                    t.append(self.pick(['49332a','594135','644833']) if not edge else '352824')
            self.patch(v,[f[::-1] for f in grid(steps+1,5)],t,'dirt')


def out(b,name):
    b.crisp()
    for tag, groups in [('near',[b.k,b.detv]), ('far',[b.farv])]:
        parts = [d for g in groups for ds in g.values() for d in ds]
        v = np.concatenate([d['p'] for d in parts])
        print(name,tag,len(v),v.min((0,1)).round(3),v.max((0,1)).round(3),flush=True)
        assert np.isfinite(v).all()
        lo,hi=v.min((0,1)),v.max((0,1))
        depth=.5 if name=='vines' else 2
        if name=='orchard':
            assert lo[0]>=-2.5 and hi[0]<=2.6 and lo[2]>=-2.2 and hi[2]<=2.5
        else:
            assert lo[0]>=-6 and hi[0]<=6 and lo[2]>=-depth and hi[2]<=depth
        assert hi[1] <= dict(wheat=1.7,corn=2.1,cabbage=.6,pumpkin=1,
                             lavender=1,vines=2.2,orchard=5.1)[name]
        limit=400 if tag=='far' else 14000 if name=='orchard' else 9000
        assert len(v)<=limit, (name,tag,len(v))
    b.even();b.save('fa_'+name, .48 if name!='orchard' else .85, 16)


def stand(b, corn=False):
    # Folded core below a fringe of individual stalks. The normal field tilts
    # upward through the canopy to keep the whole sunlit crown a related value.
    v,t,ns=[],[],[]
    foot='66522d' if corn else '825727'
    tops=['82913e','899b45','6f803a','a49b4d'] if corn else ['deb057','ebbf6b','ecc772','c79346']
    height=1.81 if corn else 1.035
    for i in range(25):
        for j in range(4):
            end=i in (0,24)
            edge=j in (0,3)
            x=(i-12)*.478+b.u(.154)
            z=(j-1.5)*.966+b.u(.33)
            h=-.07 if edge or end else height*(.69+.132*sin(i*2.71+j*2)+b.u(.109))
            if not corn and h>0: h*=1-.71*beaten(x,z)
            v.append([x,h,z])
            t.append(foot if h<0 else color(b.pick(tops))*(.75+b.u(.22)))
            ns.append([b.u(.32),.27 if h<0 else 1,b.u(.42)])
    b.patch(v,[f[::-1] for f in grid(25,4)],t,normals=ns)
    for i in range(128):
        x=(i%32-15.5)*.357+b.u(.126)
        z=(1 if i%2 else -1)*(.739+(i//32)*.285+b.u(.158))
        p=x*X+z*Z-Y*.045
        side=ray(b.u(pi))
        h=height*(1+b.u(.133))
        if not corn: h*=1-.64*beaten(x,z)
        lean=X*(b.u(.29) if corn else .174+b.u(.108))+Z*b.u(.121)
        w=.174+b.u(.05)
        n=norm(np.cross(side,Y))
        v=[p-side*w,p+side*w,p+lean+Y*h]
        c=color(b.pick(tops))*1.14
        b.patch(v,[(0,1,2)],[foot,foot,c],normals=[n+Y*1.73,n+Y*1.73,n*.26+Y])
        b.patch(v,[(2,1,0)],[foot,foot,c],normals=[-n+Y*1.73,-n+Y*1.73,-n*.26+Y])


def beaten(x,z):
    return max(0,1-((x+2.4)/1.4)**2-((z-.9)/.61)**2,
               1-((x-3.1)/1.05)**2-((z+1.1)/.67)**2)


def wheat():
    b=Field(231)
    b.beds([-.99,.99],.99,.076,14)
    for row in range(11):
        for i in range(50):
            x = -5.58+(i+.3)*.222+b.u(.092)
            z = (row-5)*.313+.061*sin(x*2+row)+b.u(.062)
            if b.u()>.92 or hypot(x-.65,z-.3)<.41: continue
            down = min(1,beaten(x,z)*1.65)
            a = b.u(pi)
            side = ray(a)
            p = X*x+Z*z-Y*.02
            h = (1.01+b.u(.09)+.032*sin(x*2+z*3))*(1-.79*down)
            drift = X*(.025+b.u(.115)+.74*down)+Z*b.u(.093)
            neck = p+drift+Y*(h-.158+.09*down)
            ear = X*(.10+b.u(.04)+.067*down)+Y*(.16-.09*down)+Z*b.u(.038)
            straw=b.pick(['c8903f','c7a447','ab7a36','d4aa58'])
            gold=b.pick(['e9bc60','edca7a','d9a349','f4d789'])
            # The stem flares at the collar. The heavy ear hooks over to the east.
            b.blade([p,neck,neck+ear*.58+Y*.025,neck+ear],side,
                    [.026,.012,.036],['634022',straw,gold,'ffe7a4'])

            # Offset blades fill the bottom of the stand without broadening the stalk.
            for k in [-1,1,2]:
                q=p+(neck-p)*(.105 if k<2 else .04)
                direction=ray(a+2*k)
                tip=q+(neck-p)*(.67+b.u(.16))+direction*.236
                if k==1 and (row+i)%8==0:
                    b.blade([q,(q+tip)*.5+Y*.034,tip],ray(a+2*k+1.57),[.047,.029],
                            ['826031',straw,gold])
                else:
                    b.blade([q,tip],ray(a+2*k+1.57),[.051],['80602b',straw if k<2 else gold])
    for x,z in [(-4.3,.7),(-4.1,.85),(-1,1.38),(-.84,1.26),(.6,.31),(.74,.27),
                (2.5,-.25),(2.61,-.36),(4.1,1.42),(4.27,1.4),(4.45,1.32)]:
        p=X*x+Z*z
        q=p+Y*(1.03+b.u(.115))+X*b.u(.096)
        b.blade([p,q+Y*.035],X,[.018],['485028','63642e'])
        for i in range(5):
            d=ray(i*tau/5)
            s=ray(i*tau/5+1.57)
            m=q+d*.066+Y*(.048+b.u(.018))
            b.patch([q,m-s*.046,m+s*.046],[(0,1,2)],['270e19','7e1923','a32a28'],back=True)
        b.crown(q,(.024,.035,.024),[(1,.5,'261620')],5)
    with b.far():
        stand(b)
    out(b,'wheat')


def corn():
    b=Field(72)
    b.beds([-1.36,-.45,.45,1.36],.55,steps=15)
    for row in range(4):
        for i in range(16):
            x=(i-7.5)*.706+b.u(.09)
            z=(row-1.5)*.88+b.u(.087)
            p=x*X+z*Z
            a=b.u(pi)
            h=1.82+b.u(.105)
            lean=Y*h+X*b.u(.12)+Z*b.u(.075)
            b.branch([(p,.045),(p+lean,.016)],'999443',4,'paint',False)
            for j in range(9):
                u=.143+j*.091+b.u(.026)
                q=p+u*lean
                angle=a+j*2.83+b.u(.54)
                d,s=ray(angle),ray(angle+pi/2)
                l=(.66+b.u(.077))*(1-.44*(j/9)**4)
                limit=min((1.91-abs(q[2]))/(abs(d[2])+.001),(5.94-abs(q[0]))/(abs(d[0])+.001))
                l=min(l,limit)
                w=.084+b.u(.022)
                rise=.20+.019*j
                end=.04*j-.168+b.u(.09)
                if j==0: end=-.19
                t=b.pick(['a78041','b59a58','927034']) if j<2 else b.pick(['82933e','73873b','93a349','637b36'])
                b.blade([q,q+d*.29*l+Y*rise*.71,q+d*.65*l+Y*rise*.94,q+d*l+Y*end],
                        s+Y*b.u(.46),[w*.48,w,w*.64],['59592b',t,color(t)*1.32,color(t)*.81])
            d=ray(a)
            q=p+.46*lean
            b.branch([(q,.045),(q+d*.125+Y*.24,.088),(q+d*.18+Y*.37,.012)],
                     'd2a044',5,'paint')
            b.blade([q,q+d*.21+Y*.225,q+d*.264+Y*.392],ray(a+1.57),[.064,.078],
                    ['767231','a5a244','b5ad54'])
            for j in range(4):
                q=p+lean
                d=ray(a+2*j)
                b.blade([q-Y*.058,q+d*(.028 if not j else .12)+Y*(.17 if not j else .10)],
                        ray(a+2*j+1.57),[.046],['968334','e4c882'])
    with b.far():
        stand(b, True)
    out(b,'corn')


def cabbage():
    b=Field(651)
    b.beds([-1.41,-.47,.47,1.41],.55,.139,25)
    for row in range(4):
        for i in range(12):
            x=(i-5.5)*.954+b.u(.118)
            z=(row-1.5)*.92+b.u(.058)
            p=X*x+Z*z+Y*.046
            r=.438+b.u(.047)
            a=b.u(pi)
            tint=b.pick(['87ac81','91b792','a1bd89','88a97f'])
            b.crown(p,(r*.54,r*.94,r*.54),[(.59,-.14,'385743'),(1,.52,'6d9573'),
                    (.78,.86,tint)],9,.105,phase=a)
            for j in range(5):
                a+=2.4+b.u(.16)
                d,s=ray(a)*r,ray(a+pi/2)*r
                h=.47+j*.074+b.u(.11)
                base=p+d*.104
                m=p+d*.639+Y*r*(h-.15)
                tip=p+d*(1.11-j*.059)+Y*r*(h+b.u(.15))
                green=b.pick(['497664','527969','507f6a','56856c'])
                v=[base,m,tip]
                t=['354938','86a27a','9ab390']
                f=[]
                for sign in [-1,1]:
                    l=len(v)
                    v.extend([p+d*.32+s*sign*.40+Y*r*(h-.24),
                              p+d*.62+s*sign*.53+Y*r*(h+b.u(.124)),
                              tip-d*.086+s*sign*.32+Y*r*b.u(.174)])
                    t.extend(['365944',green,'689175'])
                    f.extend([(1,0,l),(1,l,l+1),(1,l+1,l+2),(1,l+2,2)])
                    if b.u()>.78:
                        # Beetle damage punched right through the outside of the leaf.
                        face=f.pop(-2)
                        center=np.mean([v[k] for k in face],axis=0)
                        for k in face:
                            v.append(.63*center+.37*v[k])
                            t.append('97a469')
                        for k in range(3):
                            n=(k+1)%3
                            f.extend([(face[k],face[n],l+3+n),(face[k],l+3+n,l+3+k)])
                b.patch(v,f,t,back=True)
                # The rib follows both folds of the blade.
                b.blade([base+Y*.004,m+Y*.006,tip],s,[.034,.018],['557856','abc395','91ae82'])
            with b.far():
                b.crown(p-Y*.13,(r*1.12,r*1.14,r*1.03),[(1,.04,'386052'),(.71,.77,tint)],3,.118,phase=a)
                last=b.farv['s'][-1]
                last['c'][-3:,1,:3]=color(tint)
                if i==row*3+1: b.farv['s'].pop()
    out(b,'cabbage')


def squash(b,p,r,h,c,rot=False):
    base,skin,cap=c
    n=24 if r>.31 else 15
    b.crown(p,(r,h,r*.94),[(.46,.04,base),(.92,.175,skin),(1,.55,skin),
            (.839,.863,cap),(.43,.993,cap)],n,.033,'paint',b.u(.54),.164)
    q=p+Y*h*.85
    b.branch([(q,r*.145),(q+Y*.26*r+X*.04*r,r*.082),
              (q+Y*.45*r+X*.17*r,r*.067)],'686036',5,'bark',True)
    if rot:
        # Bruised, collapsed cheek with a few dry spots in the hollow.
        shell=b.k['s'][-2]
        offset=shell['p']-p
        d=ray(1.37)
        spread=(offset@ray(1.37+pi/2)/r)**2+((offset[...,1]/h-.6)*1.55)**2
        spot=np.clip(1.43-3.1*spread,0,1)*(offset@d>0)
        shell['p']-=spot[...,None]*(d*.112+Y*.043)
        shell['c'][...,:3]*=(1-.86*spot[...,None])
        for i in range(10):
            d=ray(1.37+b.u(.45))
            m=p+d*r*.584+Y*h*(.435+b.u(.131))
            b.rock(m,[.051,.041,.048],'loam',b.pick(['493725','65412a','777145']),1,.19,cuts=2)
    if r>.315:
        b.colbox(p+Y*h*.45,(r*1.6,h*.84,r*1.55))


def pumpkin():
    b=Field(873)
    b.beds([-1.16,0,1.16],.77,.091,18)
    colors=[('793f21','b96129','d48a41'),('6f4325','a85324','bf6829'),
            ('414f3e','77816a','9caa88'),('8a4927','c97937','da9748')]
    for row in range(3):
        points=[]
        for i in range(24):
            x=(i-11.5)*.472
            z=(row-1)*1.15+.223*sin(x*1.65+row)+b.u(.065)
            p=X*x+Z*z+Y*.085
            points.append((p,.022+b.u(.006)))
            if i%3==1:
                r=b.pick([.185,.215,.27,.335,.38,.42])+b.u(.034)
                rot=row==2 and i==13
                if rot: r=.36
                h=r*(1.43+b.u(.265))*(.66 if rot else 1)
                c=colors[1] if rot else b.pick(colors)
                q=p-Y*.09
                squash(b,q,r,h,c,rot)
                with b.far():
                    b.crown(q,(r,h,r),[(1,.035,c[0]),(.91,.78,c[1])],3,.062)
                    b.farv['s'][-1]['c'][-3:,1,:3]=color(c[2])
                continue
            for j in range(2):
                a=b.u(1.17)+(j-.5)*pi
                d,s=ray(a),ray(a+pi/2)
                l=b.r.uniform(.224,.319)
                if abs(z+d[2]*l*1.99)>1.96: d[2]*=.61
                q=p+Y*(.164+b.u(.068))+d*l*.61
                b.branch([(p,.018),(q,.011)],'697439',3,'paint')
                v=[q+d*l*.38+Y*.07]
                t=['9caa55']
                tint=b.pick(['536835','697b3b','465d32','788742'])
                for u,w in [(0,0),(-.19,.56),(.41,.45),(.66,.81),(.81,.35),(1.36,0),
                            (.81,-.35),(.66,-.81),(.41,-.45),(-.19,-.56)]:
                    v.append(q+d*l*u+s*l*w+Y*(b.u(.065)-u*.037))
                    t.append(tint if u>.1 else '40502c')
                b.patch(v,[(0,k+1,(k+1)%10+1) for k in range(10)],t,back=True)
                if not j:
                    with b.far():
                        b.crown(p-Y*.159,(.428,.323,.434),[(1,.19,'4c6035')],4,.2)
                        b.farv['s'][-1]['c'][:,1,:3]=rgb('85934b')
                        if i==row*6: b.farv['s'].pop()
        b.branch(points,'6b733c',4,'paint')
    out(b,'pumpkin')


def lavender():
    b=Field(77)
    b.beds([-1.25,0,1.25],.676,.073,16)
    for row in range(3):
        for i in range(12):
            x=(i-5.5)*.966+b.u(.064)
            z=(row-1)*1.24+b.u(.071)
            p=X*x+Z*z
            h=.51+b.u(.065)
            tint=b.pick(['796790','9380a1','857697','79698c'])
            b.crown(p,(.456,h*.48,.345),[(1,-.08,'314033'),(.81,.69,'566a4e')],7,.182,phase=b.u(pi))
            for j in range(12):
                a=j*2.4+i*1.92
                d=ray(a)
                b.blade([p+d*.166,p+d*.549+Y*(.313+.126*cos(i+j*1.569))],ray(a+1.57),
                        [.088],['414c35','889267'])
            for j in range(32):
                a=j*2.4+b.u(.274)
                d=ray(a)
                s=ray(a+pi/2)+ray(a)*b.u(.55)
                u=sqrt((j+.5)/32)
                stem=p+Y*.041+d*u*.248
                top=p+d*.625*u+Y*(h+.29-.31*u**3+b.u(.091))
                bud=stem*.276+top*.724+Y*.018
                bloom=b.pick(['9680a6','82739b','ad96ba','8f7da9'])
                b.blade([stem,bud,top],s,[.055,.036],['394b36',color(tint)*1.18,color(bloom)*1.52])
            with b.far():
                b.blade([p+Y*.14,p+X*(.17*sin(i*2.21))+Y*(h+.286+.072*sin(i*8))],X,[.152],
                        ['56614d','a490b6'])
                b.crown(p-Y*.06,(.563,h+.227,.542),[(.81,.023,'41563f'),
                        (.94,.738,tint)],3,.193,phase=b.u(pi))
    out(b,'lavender')


def berry(b,p,r,t,n=5):
    # Closed, smooth-shaded fruit with the bloom lightening at the crown.
    a=b.u(pi)
    d=[ray(a+i*tau/n) for i in range(n)]
    v=[p+r*q for q in d]+[p+r*Y,p-r*Y]
    f=[]
    for i in range(n):
        j=(i+1)%n
        f.extend([(i,n,j),(j,n+1,i)])
    b.patch(v,f,[t]*n+[color(t)*1.35,color(t)*.58],normals=d+[Y,-Y])


def grapes(b,q,side):
    p=q+side*Z*.164-Y*.12
    b.branch([(q,.014),(p,.009)],'756732',3)
    for j,n in enumerate([5,4,3,1]):
        for i in range(n):
            m=p+ray(tau*i/n+j*2.4)*(.021*(n-1))+Y*(-.079*j+b.u(.013))
            berry(b,m,.065+b.u(.006),b.pick(['362738','3e3047','473750','302534']))


def vines():
    b=Field(513)
    for i in range(5):
        x=(i-2)*2.9
        with b.at([x,0,0],(0,b.u(6),b.u(1.35))):
            b.box((0,.53,0),(.155,3.06,.139),'planks','8b694b',.012,taper=.79)
            b.box((0,1.92,0),(.142,.068,.134),'brushed','50463e',.005)
        b.colbox((x,.535,0),(.145,3.07,.144))
        with b.far():
            b.box((x,.96,0),(.143,2.17,.146),'planks','796047')
    for y in [.91,1.36,1.81]:
        for x in [-5.8,-2.9,0,2.9]:
            b.branch([((x,y,.057),.012),((x+1.45,y-.06,.074),.012),
                      ((x+2.9,y,.057),.012)],'4e493f',3,'brushed')
    for i in range(8):
        x=(i-3.5)*1.423
        p=X*x
        neck=p+X*b.u(.117)+Y*.919
        b.branch([(p-Y*.15,.112),(p+Y*.195-X*(.036+.066*sin(i*1.32)),.08),(p+Y*.37+X*.081*cos(i*2.31),.072),
                  (p+Y*.615-X*.086*sin(i*1.87)+Z*.04,.065),(neck,.072)],'61452f',7)
        b.colbox((x,.46,0),(.126,1.04,.139))
        with b.far():
            b.branch([(p-Y*.08,.092),(neck,.059)],'674832',3)
        for sign in [-1,1]:
            arm=neck+X*sign*.26+Y*.165
            end=p+X*sign*.689+Y*(1.01+b.u(.065))
            b.branch([(neck,.067),(arm,.042),(end,.024)],'765036',5)
            grapes(b,arm*.55+end*.45,sign if i%3 else -sign)
            for k in range(2):
                foot=arm if k==0 else end
                tip=foot+X*b.u(.172)+Y*(.797+b.u(.185))
                mid=(foot+tip)*.5+Z*b.u(.141)
                b.branch([(foot,.022),(mid,.016),(tip,.006)],'846539',3)
                for j in range(7):
                    u=(j+.22)/7
                    q=foot+(mid-foot)*(2*u) if u<.5 else mid+(tip-mid)*(2*u-1)
                    s=1 if j%2 else -1
                    fall=.18+b.u(.11)
                    d=Z*s*(.199+b.u(.044))+X*b.u(.184)-Y*fall
                    w=X*(.224+b.u(.051))+Y*b.u(.09)
                    col=b.pick(['526234','718038','8b8c3c','a1903e','a15c32'] if k else
                               ['667339','8a8d40','897b34','ac6b34'])
                    v=[q+d*.49+Y*.069,q]
                    for a,h in [(-.78,-.07),(-1,.46),(-.55,.43),(-.72,.92),(0,1.21),
                                (.72,.92),(.55,.43),(1,.46),(.78,-.07)]:
                        v.append(q+w*a+d*h)
                    # Fan from the cupped centre, wrapping the notch around its petiole.
                    b.patch(v,[(0,m,m+1) for m in range(1,10)]+[(0,10,1)],
                            [color(col)*1.42,'4b5629']+[col]*9,back=True)
        with b.far():
            for side in [-1,1]:
                tint=b.pick(['99793a','747f38','869245','7b7135'])
                q=p+X*side*.318+Y*(.795+b.u(.097))
                b.crown(q,(.462,1.045+b.u(.182),.364),[(.784,.056,'53542c'),
                        (1,.772,tint)],5,.22)
                if side==1: berry(b,q+Y*.036,.168,'422f44',3)
    out(b,'vines')


def apple(b,p,r,stem=True):
    t=b.pick(['993722','aa4629','b85534','9e3828','bd8036'])
    b.crown(p-Y*r,(r,r*1.91,r),[(.62,.051,'73301d'),(1,.53,t),(.76,.911,color(t)*1.28)],
            8,.043,phase=b.u(pi),flutes=.048)
    if stem:
        b.branch([(p+Y*.68*r,.008),(p+Y*1.36*r+X*.021,.006)],'56381f',3)


def basket(b):
    with b.at((-.96,0,1.31),(0,-22,0)):
        b.lathe([(.245,0),(.309,.319),(.294,.334),(.282,.29),(.205,.03)],
                'thatch','ae7741',24,cap=False)
        for h,r in [(.026,.249),(.161,.277),(.314,.312)]:
            b.lathe([(r-.008,h-.02),(r+.007,h),(r-.007,h+.019)],'planks','80502f',24,cap=False)
        for i in range(14):
            d=ray(tau*i/14)
            b.branch([(d*.244,.011),(d*.304+Y*.317,.011)],'c19052',4,'planks')
        b.branch([((.3*cos(i*pi/12),.293+.35*sin(i*pi/12),0),.021)
                  for i in range(13)],'946537',7,'planks')
        for i in range(8):
            apple(b,ray(i*tau/8)*.203+Y*(.309+b.u(.021)),.084,False)
        for i in range(3):
            apple(b,ray(i*tau/3)*.085+Y*.365,.092)
        b.colbox((0,.16,0),(.494,.32,.494))


def orchard():
    b=Field(4812)
    wood='68432e'
    b.branch([((0,-.11,0),.531),((.04,.26,0),.391),((-.18,.81,0),.307),
              ((-.14,1.36,-.073),.279),((.24,2.19,0),.231),
              ((.09,2.74,-.13),.185),((-.27,3.48,0),.113),
              ((.04,4.44,-.07),.067)],wood,13)
    b.colbox((-.068,1.43,0),(.501,3.04,.517))
    for j in range(7):
        d=ray(tau*j/7+b.u(.21))
        b.branch([(d*.166+Y*.463,.202),(d*.51+Y*.12,.151),
                  (d*(.954+b.u(.145))-Y*.038,.054)],wood,8)
    # A spreading old scaffold, one very low, overburdened arm to the west.
    limbs=[
        [(-.14,1.25,0),(-.66,1.81,.19),(-1.23,1.94,.345),(-1.79,2.14,.29),(-1.9,2.86,.31)],
        [(.14,1.87,0),(.61,2.22,.39),(1.12,2.48,.93),(1.66,2.52,.89),(1.92,3.06,.66)],
        [(.13,2.28,-.1),(.81,2.7,-.27),(1.21,3.38,-.58),(1.61,3.67,-.77)],
        [(-.11,1.53,-.08),(-.35,2.27,-.66),(-.93,2.87,-.96),(-1.46,3.53,-1.13)],
        [(-.12,3.07,-.01),(-.33,3.19,.67),(-.4,3.39,1.37),(-.17,3.63,1.79)],
        [(-1.16,1.94,.35),(-1.36,2.58,.87),(-1.12,3.27,1.37)],
        [(.25,2.19,0),(.17,2.74,-.81),(.37,3.43,-1.5)]]
    for i,pts in enumerate(limbs):
        b.branch([(p,(.185 if i<5 else .125)*(1-.79*j/(len(pts)-1)))
                  for j,p in enumerate(pts)],wood,9)
        q=np.array(pts[-2])
        d=ray(i*2.4)
        b.branch([(q,.079),(q+d*.257+Y*.28,.047),(q+d*.36+Y*.69,.019)],wood)
        if i<2:
            b.colbox(pts[2],(1.05,.19,.263))
    # Pollard scar and raised bark around a healed cut.
    b.branch([((-.12,.88,.16),.139),((-.079,1.08,.321),.109)],wood,10)
    b.branch([((-.079,1.075,.31),.094),((-.074,1.101,.34),.085)],'b68452',10,'planks',True)
    # Forked prop and lashings under the low bough.
    b.branch([((-1.53,-1,.51),.073),((-1.47,.22,.44),.066),
              ((-1.32,1.72,.36),.051),((-1.29,2,.152),.032)],'997146',8,'planks',True)
    b.branch([((-1.32,1.72,.36),.045),((-1.33,2.03,.545),.03)],'94613a',7,'planks',True)
    b.colbox((-1.411,.5,.39),(.121,3,.119))
    for j in range(3):
        b.cyl((-1.34,1.602+j*.031,.37),(-1.34,1.634+j*.031,.37),.067,
              layer='thatch',tint='bc9757',n=9,cap=False)
    with b.at((1.035,0,2.008),(-23,0,0)):
        for s in [-1,1]:
            b.box((s*.307,1.46,0),(.079,3.09,.098),'planks','ae7c47',.011,taper=.83)
        for j in range(9):
            h=.208+j*.313
            b.box((0,h,.009),(.72,.062,.082),'planks','c29559' if j!=3 else '80543a',.008)
            for s in [-1,1]:
                b.cyl((s*.302,h,.044),(s*.302,h,.061),.017,layer='brushed',tint='514336',n=3)
        b.colbox((0,1.462,0),(.674,3.028,.09))
        with b.far():
            for i in range(7):
                h=.24+i*.387
                b.patch([X*x+Y*(h+y)+Z*.044 for x in (-.32,.32) for y in (0,.076)],grid(2,2),['ad8353']*4,back=True)
            for s in [-1,1]:
                b.box((s*.307,1.46,0),(.091,3.09,.096),'planks','aa814d')
    basket(b)
    for x,z in [(-1.41,1.51),(-.62,1.76),(-1.38,.99),(.51,1.46),(-1.92,.69),
                (1.72,.05),(-.93,-.77),(-.61,1.92),(.34,-1.31)]:
        apple(b,X*x+Z*z+Y*.069,.084)
    clusters=[
        (-1.68,2.23,.262,.719,1.24),(-1.26,2.42,1.03,.81,1.32),
        (-.59,2.94,1.51,.804,1.272),(.36,2.994,1.39,.87,1.399),
        (1.53,2.56,.863,.85,1.18),(1.81,2.71,-.03,.676,1.25),
        (1.31,3.17,-.89,.809,1.181),(.41,2.98,-1.31,.848,1.366),
        (-.83,2.96,-1.22,.863,1.36),(-1.46,2.753,-.51,.848,1.377),
        (-.62,3.33,.178,1.01,1.393),(.736,3.338,.19,.997,1.337),
        (.069,3.61,-.346,.963,1.25)]
    for i,(x,y,z,r,h) in enumerate(clusters):
        p=X*x+Y*y+Z*z
        t=b.pick(['627534','718035','637635','7c883c','7e8736'])
        b.crown(p,(r,h,r*.91),[(.34,.076,'374a27'),(.83,.197,'4a622c'),
                (1,.54,t),(.756,.864,color(t)*1.17)],13,.221,'grass',phase=b.u(pi))
        shell=b.k['s'][-1]['p']
        rim=shell[:26:2,0]
        b.patch([p,*rim],[(0,j+1,(j+1)%13+1) for j in range(13)],['374a27']*14)
        for j in range(40):
            q=shell[(j*7)%78,1]
            d=norm(q-p-Y*h*.5)
            s=norm(np.cross(d,Y))
            a=q-.055*d
            for k in (-1,1):
                m=q+d*b.r.uniform(.161,.278)+s*k*.16-Y*.064
                leaf=b.pick(['637636','819140','99a048','54672c'])
                b.blade([a,(m+a)*.5+Y*.077,m],s+Y*b.u(.84),
                        [.027,.117],[color(leaf)*.64,leaf,color(leaf)*1.08])
        for j in range(4):
            q=shell[(j*3+i)%13*2,1]
            apple(b,q-Y*.057,.099+b.u(.014),False)
        with b.far():
            b.crown(p,(r*1.04,h,r*.955),[(.65,.09,'455729'),(1,.53,t),(.65,.89,'86953f')],4,.114)
    with b.far():
        b.branch([((0,-.08,0),.41),((-.12,1.42,0),.265),((.17,3.78,0),.124)],wood,4)
        for pts in limbs[:4]:
            b.branch([(pts[0],.159),(pts[2],.098),(pts[-1],.055)],wood,3)
        b.branch([((-1.49,0,.46),.07),((-1.33,1.99,.34),.045)],'936637',3)
    # Horizontal compression keeps the spreading boughs inside the orchard spacing.
    b.crisp()
    for group in (b.k,b.farv):
        for part in group['s']:
            part['p'] *= [.866,1,.866]
            part['n'] = norm(part['n']/[.866,1,.866])
    # colbox stores references to its own arrays.
    b.col=[p*[.866,1,.866] for p in b.col]
    out(b,'orchard')


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for make in (wheat,corn,cabbage,pumpkin,lavender,vines,orchard):
        if not args or make.__name__ in args:
            make()
