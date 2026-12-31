import json,struct,sys,glob,collections,numpy as np,os
def load(f):
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);B=d[28+n:];return J,B
def acc(J,B,i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']];c={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',0);s=np.dtype(t).itemsize*c
    if st and st!=s: x=np.stack([np.frombuffer(B,t,c,o+k*st) for k in range(a['count'])])
    else: x=np.frombuffer(B,t,c*a['count'],o).reshape(-1,c)
    return x.astype(float)/({'u1':255,'<u2':65535,'<i2':32767,'i1':127}.get(t,1) if a.get('normalized') else 1)
if __name__=='__main__':
    H=collections.defaultdict(lambda:[0,set(),collections.Counter()])
    for pat in sys.argv[1:]:
        for f in sorted(glob.glob('game/models/'+pat+'.glb')):
            J,B=load(f)
            for nd in J['nodes']:
                if nd.get('name') not in('mesh',) or 'mesh' not in nd: continue
                for p in J['meshes'][nd['mesh']]['primitives']:
                    A=p['attributes'];u=acc(J,B,A['TEXCOORD_1']);c=acc(J,B,A['COLOR_0']);P=acc(J,B,A['POSITION']);ix=acc(J,B,p['indices']).astype(int).ravel().reshape(-1,3) if 'indices' in p else np.arange(len(P)).reshape(-1,3)
                    m=u[ix[:,0],1]>0
                    for t in ix[m]:
                        ar=np.linalg.norm(np.cross(P[t[1]]-P[t[0]],P[t[2]]-P[t[0]]))/2;k=(round(u[t[0],1],2),int(u[t[0],0]+.5));H[k][0]+=ar;H[k][1].add(os.path.basename(f)[:-4]);H[k][2]['%02x%02x%02x'%tuple(int(q*255) for q in c[t[0],:3])]+=ar
    for k,(a,s,c) in sorted(H.items(),key=lambda q:-q[1][0])[:16]: print(k,'%.0f m2'%a,len(s),sorted(s)[:3],[(q,round(w)) for q,w in c.most_common(5)])
