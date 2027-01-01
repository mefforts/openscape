"""The open ground of the second island: small compositions of what already grows and stands there, set wherever a walker would otherwise cross a hundred metres of nothing.
Run last (after nooks.py, thin.py and nookfolk.py). It takes its own earlier work out first (world.json keeps where that begins), so it can be run again and again. fill.py --off takes it out and adds nothing."""
import sys,json,zlib,math
from common import *
SPACE=92.;rng=np.random.default_rng(2027);u=rng.uniform
# name: (how often, flattest ground needed, how wide, [(models, how many, ring from..to, size from..to, sunk, lean toward the middle)])
FEL={
 'thicket':(3,.45,15,[(['vl_tree_0','vl_tree_1'],1,0,1,1.,1.5,.1),(['vl_thorn_0','vl_thorn_1','vl_thorn_2'],6,4,13,.9,1.9,.1),(['vl_spikes_3'],4,3,14,.7,1.5,.2)]),
 'ridge':(3,.6,17,[(['vl_spikes_0','vl_spikes_2'],0,0,0,1.,2.3,.2),(['vl_spikes_3','vl_spikes_1'],5,4,15,.6,1.3,.2),(['vl_crystal_2'],2,3,9,.8,1.6,.1)]),
 'seam':(2,.5,14,[(['vl_crystal_0'],1,0,2,1.1,1.9,.1),(['vl_crystal_2','vl_crystal_0'],5,4,12,.6,1.5,.1),(['vl_thorn_2','vl_spikes_3'],3,7,14,.7,1.3,.1)]),
 'grove':(2,.3,20,[(['vl_tree_0','vl_tree_1'],6,3,19,.8,1.5,.1),(['vl_thorn_2','vl_thorn_1'],5,5,18,.7,1.3,.1),(['vl_bones_2'],1,2,8,.8,1.2,.9)]),
 'remains':(1,.25,18,[(['vl_bones_0','vl_bones_1'],1,0,1,.8,1.3,.4),(['vl_bones_2','vl_bones_3'],2,7,14,.8,1.3,.6),(['vl_spikes_3','vl_thorn_0'],5,8,17,.7,1.4,.2)]),
}
FIRE={
 'pipes':(4,.7,16,[(['kn_column_0','kn_column_1'],0,0,0,.6,1.5,.3),(['kn_shard_2','kn_shard_0'],4,6,15,.5,1.1,.2)]),
 'grove':(3,.45,19,[(['kn_tree_0','kn_tree_1','kn_tree_2'],6,2,17,.9,1.5,.1),(['kn_shard_0','kn_shard_2'],3,5,18,.5,1.1,.2)]),
 'vents':(2,.3,15,[(['kn_vent'],3,2,9,.8,1.5,.1),(['kn_shard_0','kn_shard_2'],4,6,15,.6,1.3,.2)]),
 'fallen':(2,.5,18,[(['kn_column_2','kn_column_3'],3,3,13,.9,1.6,.4),(['kn_shard_0','kn_shard_1','kn_shard_2'],6,4,18,.5,1.3,.2)]),
}
def main():
    rd=lambda n,t='<f4': np.frombuffer(zlib.decompress(open(f'{GAME}/world/{n}.bin','rb').read()),t)
    W=json.load(open(GAME+'/world/world.json'));I=rd('instances').reshape(-1,8);NM=[a['name'] for a in W['assets']]
    if 'fill' in W: g,c=W.pop('fill');W['groups']=W['groups'][:g];W['count']=c;I=I[:c]
    V=dict(np.load(CACHE+'/vile.npz'));H=rd('height2').reshape(N,N)
    def smp(a,x,z):
        i=np.clip((np.asarray(x)+SIZE/2)/CELL-.5,0,N-1.01);j=np.clip((np.asarray(z)+SIZE/2)/CELL-.5,0,N-1.01);a0=i.astype(int);b0=j.astype(int);f=i-a0;g=j-b0
        return (a[b0,a0]*(1-f)+a[b0,a0+1]*f)*(1-g)+(a[b0+1,a0]*(1-f)+a[b0+1,a0+1]*f)*g
    out={};kinds={}
    if '--off' not in sys.argv:
        gz,gx=np.gradient(H,CELL);SL=np.hypot(gx,gz);LV=np.maximum(V['B'][...,3],V['B'][...,2]);road=V['road'].copy()
        fell=np.maximum(V['B'][...,0],V['B'][...,1]) if V['B'].shape[-1]>3 else LV
        # everything already standing keeps its room: the larger the thing the more of it
        P=[];small=('vl_spikes','vl_thorn','vl_crystal','vl_tree','kn_shard','kn_tree','kn_vent','kn_column','ore_')
        for a,o,n in W['groups']:
            q=I[o:o+n];q=q[q[:,0]<X2+2100]
            if len(q): P.append(np.c_[q[:,0]-X2,q[:,2],np.full(len(q),24. if NM[a].startswith(small) else 46.)])
        P=np.vstack(P);T=[]
        for k in json.load(open(GAME+'/world/nooks.json',encoding='utf8')):
            if k['x']<X2+2100: T+=[(x-X2,z,20.) for x,z in k['track']]+([(k['x']-X2,k['z'],k['r']+24.)] if k['name'] else [])
        T+=[(x,z,(R or 30)*1.3+30.) for x,z,_,R,_ in SITES2.values()]+[(*THRONE,210.)] # the great places keep their forecourts
        P=np.vstack([P,np.array(T)]);done=[]
        for x,z in rng.uniform(-1900,1900,(60000,2)):
            if done and min((x-a)**2+(z-b)**2 for a,b in done)<SPACE**2: continue
            h=float(smp(H,x,z))
            if h<2.2 or (np.hypot(P[:,0]-x,P[:,1]-z)<P[:,2]).any(): continue
            a=np.arange(8)*.785;X,Z=x+np.cos(a)*13,z+np.sin(a)*13
            if smp(road,X,Z).max()>.02 or max(smp(LV,X,Z).max(),smp(fell,X,Z).max())>.25: continue
            s=float(smp(SL,np.r_[x,X],np.r_[z,Z]).mean());K=float(smp(V['kiln'],x,z));S_=FEL if K+u(-.12,.12)<.5 else FIRE
            ok=[k for k in S_ if s<S_[k][1]]
            if not ok: continue
            p=np.array([S_[k][0] for k in ok],float);k=ok[int(rng.choice(len(ok),p=p/p.sum()))];done.append((x,z));kinds[k]=kinds.get(k,0)+1;big=u(.85,1.25)
            def put(m,a,b,s_,sink,yaw=None):
                y=min(float(smp(H,a+np.cos(t)*1.3*s_,b+np.sin(t)*1.3*s_)) for t in (0,1.57,3.14,4.71))-sink*s_;w=u(0,6.283) if yaw is None else yaw
                if y<1.2 or smp(road,a,b)>.02 or smp(LV,a,b)>.3: return
                out.setdefault(m,[]).append([a+X2,y,b,0,math.sin(w/2),0,math.cos(w/2),s_])
            for M,n,r0,r1,s0,s1,sink in S_[k][3]:
                if n: # a ring with a gap in it, thicker on one side
                    t0=u(0,6.28)
                    for i in range(n): t=t0+(i+u(-.3,.3))*5.0/max(n,1);r=u(r0,r1)*big;put(M[int(rng.integers(len(M)))],x+np.cos(t)*r,z+np.sin(t)*r,u(s0,s1)*big,sink)
                else: # a bent row, tallest a little off the middle
                    t=u(0,6.28);bend=u(-.05,.05);m=int(rng.integers(5,8));top=u(.3,.7)
                    for i in range(m):
                        f=i/(m-1);d=(f-.5)*26*big;t_=t+bend*d;e=1-abs(f-top)/max(top,1-top);put(M[int(rng.integers(len(M)))],x+np.cos(t_)*d+u(-1.5,1.5),z+np.sin(t_)*d+u(-1.5,1.5),(s0+(s1-s0)*e*e)*big,sink)
        W['fill']=[len(W['groups']),len(I)];st=len(I);rows=[I]
        for m,v in out.items():
            k=NM.index(m);a=np.array(v,'<f4');c=W['assets'][k]['cell'];ix=(np.floor(a[:,0]/c)*4096+np.floor(a[:,2]/c)).astype(int);o=np.argsort(ix,kind='stable');a=a[o];ix=ix[o];b=np.r_[np.flatnonzero(np.r_[True,np.diff(ix)!=0]),len(a)]
            for i in range(len(b)-1): W['groups'].append([k,st+int(b[i]),int(b[i+1]-b[i])])
            rows.append(a);st+=len(a)
        W['count']=st;I=np.vstack(rows)
        print(len(done),'compositions,',sum(map(len,out.values())),'pieces',kinds)
    open(GAME+'/world/instances.bin','wb').write(zlib.compress(I.astype('<f4').tobytes(),9));json.dump(W,open(GAME+'/world/world.json','w'))
if __name__=='__main__': main()
