"""Plain far shapes for models that were made without one: points closer together than can be told apart from where the change is made become one, and what has no extent left goes. Edges, colours and materials stay.
    python tools/thin.py [names]     after one of these models has been built again. Writes the node "far" into the .glb and the distance into world/world.json (layout.py asks FAR below, so that it stays)"""
import json,struct,sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));GAME=os.path.join(HERE,'..','game')
FAR=dict(ice_shrine=260,ice_a=150,ice_b=150,ck_sign_a=120,ck_sign_b=120,ck_sign_c=120,ck_sign_d=120,rk_island=90,giantroot=95,cw_tower=420,cw_a=420,cw_b=420,cw_c=420,cw_gate=420,cw_sluice=420,vl_thorn_0=150,vl_thorn_1=150,vl_thorn_2=150,vl_tree_0=170,vl_tree_1=170,vl_tree_2=170,
 kn_tree_0=180,kn_tree_1=180,kn_tree_2=180,kn_shard_0=170,kn_shard_1=170,kn_shard_2=170,cactus=90,span_gate=420)
# a shape between the full one and the far one, for the heaviest (not the castle's, which world.gd draws in blocks): from .38 of the distance at which the far one takes over
MID='bluff_a bluff_b bluff_c bluff_red bluff_red_b aq_full colossus sleeper'.split()
CT={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4);DT={5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}
def thin(name,d,far='far'):
    p=f'{GAME}/models/{name}.glb'
    if not os.path.exists(p): return None
    raw=open(p,'rb').read();L=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+L]);o=20+L;BL=struct.unpack('<I',raw[o:o+4])[0];B=bytearray(raw[o+8:o+8+BL])
    nodes={q.get('name'):i for i,q in enumerate(g['nodes'])}
    if far in nodes and not g['nodes'][nodes[far]].get('extras',{}).get('thin'): return None # it has one made by hand
    def get(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];n=NC[a['type']];s=CT[a['componentType']]*n;st=v.get('byteStride',s);at=v.get('byteOffset',0)+a.get('byteOffset',0)
        u=np.frombuffer(bytes(B[at:at+st*(a['count']-1)+s]),'u1');return np.stack([u[k*st:k*st+s] for k in range(a['count'])]) if st!=s else u.reshape(-1,s)
    M=g['meshes'][g['nodes'][nodes['mesh']]['mesh']];P=[];full=0
    for q in M['primitives']:
        R={k:get(v) for k,v in q['attributes'].items()};ia=g['accessors'][q['indices']];ix=get(q['indices']).tobytes();ix=np.frombuffer(ix,'<'+DT[ia['componentType']]).astype(np.int64).reshape(-1,3);full+=len(ix);P.append((q,R,ix))
    V=[np.frombuffer(R['POSITION'].tobytes(),'<f4').reshape(-1,3) for q,R,ix in P];cell=d*.0021;best=None
    for _ in range(7): # coarser until a fifth is left, and never coarser than four dots
        out=[]
        for (q,R,ix),X in zip(P,V):
            K=np.round(X/cell).astype(np.int64);_u,c=np.unique(K,axis=0,return_inverse=True);c=c.ravel();n=np.bincount(c);mean=np.stack([np.bincount(c,X[:,k])/n for k in range(3)],1);e=((X-mean[c])**2).sum(1);order=np.lexsort((e,c));first=order[np.r_[0,np.cumsum(n)[:-1]]];rep=X[first]*.5+mean*.5
            t=c[ix];ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]);t,i2=t[ok],ix[ok];_s,w=np.unique(np.sort(t,1),axis=0,return_index=True)
            # both sides of a sheet are two triangles with the same corners; only those that also look the same way are one too many
            a,b_,c_=rep[t[:,0]],rep[t[:,1]],rep[t[:,2]];nn=np.cross(b_-a,c_-a);side=np.sign(nn@np.array([.37,.61,.70]));_s,w=np.unique(np.c_[np.sort(t,1),side.astype(np.int64)],axis=0,return_index=True);i2=i2[np.sort(w)]
            N=np.frombuffer(R['NORMAL'].tobytes(),'<f4').reshape(-1,3) if R['NORMAL'].shape[1]==12 else None;key=np.c_[c,np.round(N*1.5).astype(np.int64)] if N is not None else np.c_[c,np.arange(len(c))]
            if 'TEXCOORD_1' in R: key=np.c_[key,np.floor(np.frombuffer(R['TEXCOORD_1'].tobytes(),'<f4').reshape(-1,2)[:,0]+.5).astype(np.int64)]
            _k,f,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();use,j=np.unique(inv[i2],return_inverse=True);pick=f[use];A={k:v[pick] for k,v in R.items()};A['POSITION']=np.frombuffer(rep[c[pick]].astype('<f4').tobytes(),'u1').reshape(-1,12);out.append((q,A,j.reshape(-1,3)))
        n=sum(len(o[2]) for o in out);best=out,n
        if n<full*(.2 if far=='far' else .4) or cell>d*.0042: break
        cell*=1.14
    out,n=best
    if n>full*.72: return full,n,cell,False
    def put(b): # a new view at the end
        while len(B)%4: B.append(0)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b)));B.extend(b);return len(g['bufferViews'])-1
    prim=[]
    for q,A,j in out:
        if not len(j): continue
        at={}
        for k,v in A.items():
            s=g['accessors'][q['attributes'][k]];a=dict(bufferView=put(v.tobytes()),componentType=s['componentType'],count=len(v),type=s['type'])
            if s.get('normalized'): a['normalized']=True
            if k=='POSITION': X=np.frombuffer(v.tobytes(),'<f4').reshape(-1,3);a['min']=X.min(0).tolist();a['max']=X.max(0).tolist()
            g['accessors'].append(a);at[k]=len(g['accessors'])-1
        g['accessors'].append(dict(bufferView=put(j.astype('<u4').tobytes()),componentType=5125,count=j.size,type='SCALAR'));e={k:v for k,v in q.items() if k not in('attributes','indices')};prim.append({**e,'attributes':at,'indices':len(g['accessors'])-1})
    g['meshes'].append(dict(name=far,primitives=prim));nd=dict(name=far,mesh=len(g['meshes'])-1,extras=dict(thin=1))
    if far in nodes: g['nodes'][nodes[far]]=nd
    else: g['nodes'].append(nd);S=g['scenes'][g.get('scene',0)];S['nodes'].append(len(g['nodes'])-1)
    g['buffers'][0]['byteLength']=len(B)
    while len(B)%4: B.append(0)
    J=json.dumps(g,separators=(',',':')).encode();J+=b' '*(-len(J)%4);open(p,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(J)+len(B))+struct.pack('<I4s',len(J),b'JSON')+J+struct.pack('<I4s',len(B),b'BIN\0')+bytes(B));return full,n,cell,True
if __name__=='__main__':
    W=open(f'{GAME}/world/world.json',encoding='utf8').read();J=json.loads(W);by={a['name']:a for a in J['assets']}
    for n in [q for q in sys.argv[1:] if q in FAR] or (FAR if not sys.argv[1:] else []):
        r=thin(n,FAR[n])
        if r is None and n in by and not by[n]['far']: by[n]['far']=FAR[n];print('%-16s has its own, and now it is used'%n);continue
        if r is None: print('%-16s has its own, or is not there'%n,by.get(n,{}).get('far'));continue
        if r[3] and n in by: by[n]['far']=FAR[n]
        print('%-16s %6d -> %5d  from %d m, points within %.2f m%s'%(n,r[0],r[1],FAR[n],r[2],'' if r[3] else '  NOT WORTH IT'))
    for n in MID:
        if sys.argv[1:] and n not in sys.argv[1:] or n not in by: continue
        f=by[n]['far'] or 330;r=thin(n,f*.38,'mid')
        if r: print('%-16s %6d -> %5d  from %d m, points within %.2f m%s'%(n,r[0],r[1],f*.38,r[2],'' if r[3] else '  NOT WORTH IT'))
        else: print('%-16s has one of its own'%n)
    open(f'{GAME}/world/world.json','w',encoding='utf8').write(json.dumps(J,separators=(',',':'),ensure_ascii=': "' in W and False))
