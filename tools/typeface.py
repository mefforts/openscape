"""Hollow Roman: an original inscriptional typeface drawn from strokes, for titles and labels.
Capitals with flared, chisel-cut terminals; lowercase is small capitals. Written straight to TrueType, no font library."""
import numpy as np,struct,time
CAP=700;T=92.;t=36.
def off(P,w0,w1=None,cut=None):
    """outline of a polyline with per-point widths; cut=(start,end) forces horizontal/vertical terminals"""
    P=np.array(P,float);d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;n=np.stack([-d[:,1],d[:,0]],1);w=np.asarray(w0,float)[:,None]/2;L=P+n*w;R=P-n*w
    return np.vstack([L,R[::-1]])
def flare(s,L,w,a=1,b=1,am=1.):
    e=min(150,L*.42);f=lambda u:np.clip(1-u/e,0,1)**3.2
    return w+(a*f(s)+b*f(L-s))*(30+w*.42)*am
class G:
    def __init__(s,adv): s.a=adv;s.c=[]
    def line(s,x0,y0,x1,y1,w,a=1,b=1,flat=True):
        P=np.linspace((x0,y0),(x1,y1),15);u=np.linspace(0,1,15);k=np.sort(np.r_[u,u[1]*.25,1-u[1]*.25,u[1]*.6,1-u[1]*.6]);P=np.array([(x0,y0)])+(k[:,None])*np.array([(x1-x0,y1-y0)]);L=np.hypot(x1-x0,y1-y0);W=flare(k*L,L,w,a,b);o=off(P,W);n=len(P)
        if flat and abs(y1-y0)>abs(x1-x0)*.5: # shear the ends level with the baseline and the cap line, and dish them very slightly
            dx=(x1-x0)/(y1-y0)
            for i,y in((0,y0),(n-1,y1),(n,y1),(2*n-1,y0)): o[i]=[o[i,0]+(y-o[i,1])*dx,y]
        if flat: o[:,1]=np.clip(o[:,1],min(y0,y1),max(y0,y1))
        s.c.append(o);return s
    def arc(s,cx,cy,rx,ry,a0,a1,hv=T,th=t,a=0,b=0,n=30,sk=0.):
        A=np.radians(np.linspace(a0,a1,n));P=np.stack([cx+rx*np.cos(A),cy+ry*np.sin(A)],1);d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None];q=np.abs(d@np.array([np.sin(sk),np.cos(sk)]))**1.5;W=th+(hv-th)*q;seg=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=seg[-1];f=lambda u:np.clip(1-u/95,0,1)**2.2;W=W+(a*f(seg)+b*f(L-seg))*46;s.c.append(off(P,W));return s
    def ring(s,cx,cy,rx,ry,hv=T,th=t,sk=.16):
        A=np.linspace(0,2*np.pi,49)[:-1];o=np.stack([cx+rx*np.cos(A),cy+ry*np.sin(A)],1);i=np.stack([cx+(rx-hv)*np.cos(A-sk),cy+(ry-th)*np.sin(A-sk*.4)],1);s.c+=[o,i[::-1]];return s
    def curve(s,pts,hv=T,th=t,a=1,b=1,n=60):
        p=np.array(pts,float);p=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]);P=[]
        for i in range(1,len(p)-2):
            for u in np.linspace(0,1,9)[:-1]: q,r,v,w=p[i-1:i+3];P.append(.5*(2*r+(v-q)*u+(2*q-5*r+4*v-w)*u*u+(3*r-q-3*v+w)*u**3))
        P=np.array(P+[p[-2]]);d=np.gradient(P,axis=0);d/=np.hypot(*d.T)[:,None];W=th+(hv-th)*np.abs(d@np.array([-.55,.83]))**1.4 if hv==T else th+(hv-th)*np.abs(d[:,1])**1.5
        seg=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=seg[-1];f=lambda u:np.clip(1-u/90,0,1)**2.2;s.c.append(off(P,W+(a*f(seg)+b*f(L-seg))*44));return s
    def dot(s,x,y,r=52): s.c.append(np.array([(x,y-r),(x-r,y),(x,y+r),(x+r,y)],float));return s
g={}
g[' ']=G(250)
g['A']=G(690).line(50,0,335,712,t+6,1,0).line(318,712,625,0,T,0,1).line(150,232,500,232,t,0,0,False)
g['B']=G(570).line(105,0,105,700,T).line(105,682,270,682,t,0,0,False).arc(270,531,165,151,90,-90).line(105,380,300,380,t,0,0,False).arc(300,199,190,181,90,-90).line(105,18,300,18,t,0,0,False)
g['C']=G(690).arc(385,350,315,346,48,312,a=1,b=1)
g['D']=G(730).line(105,0,105,700,T).line(105,682,310,682,t,0,0,False).arc(310,350,335,332,90,-90).line(105,18,310,18,t,0,0,False)
g['E']=G(530).line(105,0,105,700,T).line(105,682,455,682,t,0,1,False).line(105,362,400,362,t,0,1,False).line(105,18,470,18,t,0,1,False)
g['F']=G(505).line(105,0,105,700,T).line(105,682,455,682,t,0,1,False).line(105,352,400,352,t,0,1,False)
g['G']=G(740).arc(385,350,315,346,48,300,a=1).line(612,8,612,318,T,1,1)
g['H']=G(740).line(110,0,110,700,T).line(630,0,630,700,T).line(110,362,630,362,t,0,0,False)
g['I']=G(320).line(160,0,160,700,T)
g['J']=G(330).line(170,60,170,700,T,0,1).arc(40,64,131,190,0,-75,b=1)
g['K']=G(650).line(105,0,105,700,T).line(130,318,540,700,t+6,0,1).line(235,418,600,0,T,0,1)
g['L']=G(510).line(105,0,105,700,T).line(105,18,460,18,t,0,1,False)
g['M']=G(860).line(80,0,140,700,t+8,1,0).line(150,700,440,20,T,1,0).line(425,20,705,700,t+6,0,0).line(715,700,775,0,T,0,1)
g['N']=G(750).line(110,0,110,700,t+10).line(110,700,640,0,T,1,0).line(640,0,640,700,t+10,0,1)
g['O']=G(770).ring(385,350,325,360)
g['P']=G(550).line(105,0,105,700,T).line(105,682,275,682,t,0,0,False).arc(275,505,195,177,90,-90).line(105,328,275,328,t,0,0,False)
g['Q']=G(770).ring(385,350,325,360).curve([(380,60),(520,-40),(680,-120),(790,-130)],a=0,b=0)
g['R']=G(620).line(105,0,105,700,T).line(105,682,275,682,t,0,0,False).arc(275,517,180,165,90,-90).line(105,352,275,352,t,0,0,False).line(285,362,575,0,T,0,1)
g['S']=G(530).curve([(430,610),(350,672),(250,684),(150,640),(112,548),(152,452),(262,384),(382,312),(434,206),(396,88),(282,16),(170,24),(75,96)])
g['T']=G(610).line(305,0,305,700,T,1,0).line(35,682,575,682,t,1,1,False)
g['U']=G(720).line(110,250,110,700,T,0,1).arc(365,252,255,246,180,360,th=t).line(620,250,620,700,t+10,0,1)
g['V']=G(670).line(45,700,345,-8,T,1,0).line(330,-8,620,700,t+6,0,1)
g['W']=G(980).line(45,700,300,-8,T,1,0).line(285,-8,490,640,t+6,0,0).line(480,690,705,-8,T,1,0).line(690,-8,935,700,t+6,0,1)
g['X']=G(650).line(50,700,590,0,T).line(560,700,65,0,t+6)
g['Y']=G(610).line(40,700,300,330,T,1,0).line(320,340,570,700,t+6,0,1).line(306,0,306,350,T,1,0)
g['Z']=G(600).line(60,682,535,682,t,1,0,False).line(520,690,80,10,T,0,0).line(70,18,550,18,t,0,1,False)
g['0']=G(580).ring(290,350,232,356);g['1']=G(380).line(210,0,210,700,T,1,0).line(80,575,215,700,t,0,0,False)
g['2']=G(540).curve([(80,560),(140,660),(255,690),(375,630),(400,500),(320,350),(190,180),(75,20)],b=0).line(70,20,490,20,t+8,0,1,False)
g['3']=G(520).curve([(90,610),(180,680),(300,670),(375,580),(340,450),(210,388)],b=0).curve([(210,388),(360,350),(425,220),(360,70),(220,8),(70,60)],a=0)
g['4']=G(580).line(380,0,380,700,T,1,0).line(385,695,50,215,t+4,0,0,False).line(50,205,540,205,t+4,0,1,False)
g['5']=G(530).line(140,682,440,682,t+8,0,1,False).line(140,690,120,395,t+8,0,0,False).curve([(118,395),(250,430),(380,370),(430,220),(360,70),(220,8),(75,60)],a=0)
g['6']=G(560).ring(285,215,215,223).curve([(420,680),(260,610),(130,440),(88,230)],b=0);g['7']=G(500).line(45,682,455,682,t+6,1,0,False).line(450,690,170,0,T*.85,0,1)
g['8']=G(550).ring(275,522,170,178).ring(275,186,215,196);g['9']=G(560).ring(275,485,215,223).curve([(140,20),(300,90),(430,260),(472,470)],b=0)
g['.']=G(240).dot(120,45);g[',']=G(240).dot(120,45).curve([(140,40),(130,-40),(80,-110)],a=0,b=0);g[':']=G(260).dot(130,70).dot(130,420);g[';']=G(260).dot(130,420).dot(120,60).curve([(140,55),(130,-30),(80,-100)],a=0,b=0)
g["'"]=G(200).line(100,720,85,500,T*.7,0,-1.);g['\u2019']=g["'"];g['-']=G(360).line(60,290,300,290,t+12,.4,.4,False);g['\u2013']=G(520).line(50,290,470,290,t+6,.4,.4,False);g['!']=G(270).line(135,700,135,190,T,1,-1.2).dot(135,45)
g['?']=G(470).curve([(70,590),(150,680),(280,680),(360,570),(310,430),(210,320),(205,200)],b=0).dot(205,45);g['(']=G(320).arc(330,300,210,480,140,220,hv=70,th=20);g[')']=G(320).arc(-10,300,210,480,40,-40,hv=70,th=20)
g['/']=G(420).line(50,-60,370,760,t+6,0,0);g['&']=G(740).curve([(690,330),(560,130),(400,20),(230,10),(100,90),(110,230),(260,350),(390,460),(410,590),(320,680),(210,640),(200,520),(320,350),(500,150),(690,0)],a=0,b=1)
g['%']=G(760).ring(200,520,150,175,60,24).ring(560,175,150,175,60,24).line(170,-10,590,710,t,0,0);g['+']=G(540).line(270,110,270,510,t+10,0,0).line(70,310,470,310,t+10,0,0,False);g['"']=G(330).line(100,720,90,500,T*.65,0,-1.).line(230,720,220,500,T*.65,0,-1.)
g['\u25c6']=G(620).dot(310,330,230);g['\u25b2']=G(640);g['\u25b2'].c=[np.array([(40,0),(320,700),(600,0)],float)]
SC=.77 # small capitals, with the stems thickened back up to match
def small(G_):
    n=G(int(G_.a*SC+16));
    for c in G_.c: n.c.append(c*SC+np.array([8,0]))
    return n
def embolden(G_,w):
    for c in G_.c:
        d=np.roll(c,-1,0)-np.roll(c,1,0);n=np.stack([d[:,1],-d[:,0]],1);L=np.hypot(*n.T)[:,None]+1e-6;c+=n/L*w*(1 if G_.ccw else 1)
def area(c): x,y=c.T;return .5*(x@np.roll(y,-1)-y@np.roll(x,-1))
rings=set()
for k,q in g.items():
    out=[];i=0
    while i<len(q.c):
        c=q.c[i]
        if i+1<len(q.c) and len(c)==48 and len(q.c[i+1])==48: # outer and counter of a ring
            o,h=c,q.c[i+1];out+=[o if area(o)<0 else o[::-1],h if area(h)>0 else h[::-1]];i+=2
        else: out.append(c if area(c)<0 else c[::-1]);i+=1
    q.c=out
for ch in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
    q=small(g[ch])
    for j,c in enumerate(q.c): d=np.roll(c,-1,0)-np.roll(c,1,0);n=np.stack([-d[:,1],d[:,0]],1);q.c[j]=c+n/(np.hypot(*n.T)[:,None]+1e-6)*np.array([5.5,2.5])
    g[ch.lower()]=q
KERN={('A','V'):-90,('V','A'):-90,('A','T'):-70,('T','A'):-80,('A','Y'):-80,('Y','A'):-80,('L','T'):-80,('L','Y'):-70,('L','V'):-70,('P','A'):-80,('F','A'):-70,('W','A'):-60,('A','W'):-60,('R','V'):-20,('T','O'):-30,('O','A'):-20}
def lower():
    """a true lowercase for running text: x-height 440, same chisel"""
    S,h=80.,31.;l={}
    l['a']=G(450).curve([(80,345),(160,430),(270,425),(322,330),(325,260)],S,h,b=0).line(325,0,325,300,S,1,0).curve([(325,262),(200,232),(98,175),(88,85),(165,12),(262,40),(325,110)],S,h,a=0,b=0)
    l['b']=G(510).line(100,0,100,720,S,0,1).arc(235,220,205,216,146,-146,S,h);l['c']=G(445).arc(268,220,208,218,50,312,S,h,a=1,b=1);l['d']=G(515).arc(275,220,205,216,34,326,S,h).line(410,0,410,720,S,1,1)
    l['e']=G(470).arc(258,220,204,218,2,312,S,h,b=1).line(80,232,458,232,h,0,0,False);l['f']=G(310).line(140,0,140,570,S,1,0).curve([(140,540),(160,650),(235,708),(330,690)],S,h,a=0).line(40,425,290,425,h,.6,.6,False)
    l['g']=G(505).arc(270,220,200,216,34,326,S,h).line(400,-70,400,440,S,0,1).curve([(400,-50),(355,-170),(235,-212),(90,-165)],S,h,a=0);l['h']=G(530).line(100,0,100,720,S).curve([(100,290),(170,395),(280,432),(385,385),(420,280)],S,h,a=0,b=0).line(420,0,420,300,S,1,0)
    l['i']=G(230).line(115,0,115,440,S).dot(115,610,54);l['j']=G(240).line(125,-70,125,440,S,0,1).curve([(125,-50),(95,-160),(10,-205),(-50,-190)],S,h,a=0).dot(125,610,54)
    l['k']=G(490).line(100,0,100,720,S).line(112,190,400,440,h+8,0,1).line(200,265,455,0,S,0,1);l['l']=G(220).line(110,0,110,720,S)
    l['m']=G(800).line(100,0,100,440,S).curve([(100,290),(170,395),(270,432),(362,385),(395,280)],S,h,a=0,b=0).line(395,0,395,300,S,1,0).curve([(395,290),(465,395),(565,432),(657,385),(690,280)],S,h,a=0,b=0).line(690,0,690,300,S,1,0)
    l['n']=G(530).line(100,0,100,440,S).curve([(100,290),(170,395),(280,432),(385,385),(420,280)],S,h,a=0,b=0).line(420,0,420,300,S,1,0);l['o']=G(520).ring(260,220,212,228,S,h)
    l['p']=G(515).line(100,-220,100,440,S).arc(235,220,205,216,146,-146,S,h);l['q']=G(515).arc(275,220,205,216,34,326,S,h).line(410,-220,410,440,S)
    l['r']=G(365).line(100,0,100,440,S).curve([(100,280),(165,390),(255,432),(345,405)],S,h,a=0);l['s']=G(390).curve([(318,372),(258,424),(175,424),(105,378),(108,300),(190,242),(280,190),(300,105),(235,18),(145,14),(62,66)],S,h)
    l['t']=G(320).line(140,60,140,580,S,0,.2).curve([(140,110),(158,25),(225,5),(310,35)],S,h,a=0).line(40,425,290,425,h,.6,.6,False);l['u']=G(530).line(100,120,100,440,S,0,1).curve([(100,160),(135,45),(245,6),(350,50),(420,150)],S,h,a=0,b=0).line(420,0,420,440,S)
    l['v']=G(480).line(35,440,250,-6,S,1,0).line(238,-6,445,440,h+6,0,1);l['w']=G(710).line(35,440,215,-6,S,1,0).line(203,-6,355,420,h+6,0,0).line(345,440,512,-6,S,1,0).line(500,-6,678,440,h+6,0,1);l['x']=G(480).line(40,440,430,0,S).line(410,440,50,0,h+6)
    l['y']=G(480).line(35,440,255,-6,S,1,0).line(120,-220,445,440,h+6,0,1);l['z']=G(440).line(50,424,390,424,h,1,0,False).line(376,430,68,10,S*.9,0,0).line(55,16,398,16,h,0,1,False)
    for k,q in l.items():
        out=[];i=0
        while i<len(q.c):
            c=q.c[i]
            if i+1<len(q.c) and len(c)==48 and len(q.c[i+1])==48: o,h_=c,q.c[i+1];out+=[o if area(o)<0 else o[::-1],h_ if area(h_)>0 else h_[::-1]];i+=2
            else: out.append(c if area(c)<0 else c[::-1]);i+=1
        q.c=out;q.a+=14
    return l
def write(path,name):
    ch=sorted(g,key=ord);order=[None]+ch;gl=[];hm=[]
    nd=G(500);nd.c=[np.array([(60,0),(60,700),(440,700),(440,0)],float)]
    for k in order:
        q=nd if k is None else g[k]
        if not q.c: gl.append(b'');hm.append((q.a,0));continue
        P=[np.round(c).astype(int) for c in q.c];P=[c[np.r_[True,(np.diff(c,axis=0)!=0).any(1)]] for c in P];A=np.vstack(P);ends=np.cumsum([len(c) for c in P])-1;d=np.diff(np.vstack([[0,0],A]),axis=0)
        b=struct.pack('>hhhhh',len(P),*A.min(0),*A.max(0))+b''.join(struct.pack('>H',e) for e in ends)+struct.pack('>H',0)+bytes([0x01|(0x40 if i==0 else 0) for i in range(len(A))])+d[:,0].astype('>i2').tobytes()+d[:,1].astype('>i2').tobytes();gl.append(b+b'\0'*(-len(b)%4));hm.append((q.a,int(A[:,0].min())))
    loca=np.r_[0,np.cumsum([len(x) for x in gl])].astype('>u4').tobytes();gi={k:i+1 for i,k in enumerate(ch)}
    codes=[ord(k) for k in ch];segs=[(c,c,(gi[chr(c)]-c)&0xffff) for c in codes]+[(0xffff,0xffff,1)];n=len(segs);sr=2*2**int(np.log2(n));sub=struct.pack('>HHHHHHH',4,16+8*n,0,2*n,sr,int(np.log2(n)),2*n-sr)+b''.join(struct.pack('>H',s[1]) for s in segs)+b'\0\0'+b''.join(struct.pack('>H',s[0]) for s in segs)+b''.join(struct.pack('>H',s[2]) for s in segs)+b'\0\0'*n;cmap=struct.pack('>HHHHI',0,1,3,1,12)+sub
    allp=np.vstack([c for q in g.values() for c in q.c]);bb=[int(v) for v in(*np.floor(allp.min(0)),*np.ceil(allp.max(0)))];asc,desc=860,-240
    kp=[]
    for (a,b_),v in KERN.items(): 
        for x,y,f in((a,b_,1.),(a.lower(),b_.lower(),SC),(a,b_.lower(),.45 if a in 'TVWYPF' else .3)): kp.append((gi[x],gi[y],int(v*f)))
    kp.sort();m=len(kp);e=int(np.log2(m));kern=struct.pack('>HHHHHHHHH',0,1,0,14+6*m,1,m,6*2**e,e,6*(m-2**e))+b''.join(struct.pack('>HHh',*k) for k in kp)
    nm=[(1,name),(2,'Regular'),(3,name+' 1.0'),(4,name),(5,'Version 1.0'),(6,name.replace(' ',''))];st=b'';rec=b''
    for i,s in nm: e_=s.encode('utf-16-be');rec+=struct.pack('>HHHHHH',3,1,0x409,i,len(e_),len(st));st+=e_
    name_=struct.pack('>HHH',0,len(nm),6+12*len(nm))+rec+st
    tb={b'cmap':cmap,b'glyf':b''.join(gl),b'head':struct.pack('>IIIIHHqqhhhhHHhhh',0x10000,0x10000,0,0x5F0F3CF5,3,1000,3786912000,3786912000,*bb,0,8,2,1,0),b'hhea':struct.pack('>IhhhHhhhhhhhhhhhH',0x10000,asc,desc,0,max(h[0] for h in hm),0,0,bb[2],1,0,0,0,0,0,0,0,len(hm)),b'hmtx':b''.join(struct.pack('>Hh',*h) for h in hm),b'kern':kern,b'loca':loca,b'maxp':struct.pack('>IHHHHHHHHHHHHHH',0x10000,len(gl),max(sum(map(len,q.c)) for q in g.values()),max(len(q.c) for q in g.values()),0,0,1,0,0,0,0,0,0,0,0),b'name':name_,b'post':struct.pack('>IIhhIIIII',0x30000,0,-100,40,0,0,0,0,0),
        b'OS/2':struct.pack('>HhHHHhhhhhhhhhhh10sIIII4sHHHhhhHHII',3,560,400,5,0,650,600,0,75,650,600,0,350,40,300,0,b'\0'*10,1,0,0,0,b'HOLW',64,32,min(max(codes),0xffff),asc,desc,0,asc,-desc,1,0)+struct.pack('>hhHHH',540,700,0,32,1)}
    n=len(tb);sr=16*2**int(np.log2(n));out=struct.pack('>IHHHH',0x10000,n,sr,int(np.log2(n)),16*n-sr);o=12+16*n;body=b''
    ck=lambda b:int(np.frombuffer(b+b'\0'*(-len(b)%4),'>u4').sum(dtype='u8')&0xffffffff)
    for k in sorted(tb): out+=struct.pack('>4sIII',k,ck(tb[k]),o+len(body),len(tb[k]));body+=tb[k]+b'\0'*(-len(tb[k])%4)
    open(path,'wb').write(out+body);print(name,len(gl),'glyphs',len(out+body)//1024,'KB')
if __name__=='__main__':
    write('../game/fonts/hollow_caps.ttf','Hollow Caps');g.update(lower());KERN={k:int(v*.5) for k,v in KERN.items()};write('../game/fonts/hollow_text.ttf','Hollow Text')
