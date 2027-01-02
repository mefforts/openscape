"""Deeper footings for the houses, so that they can stand on a slope with the door at the level of the street: whatever in a model lies at the bottom of its foundation goes down to DEEP, and the
pattern of the stones runs on with it. Does nothing twice. Run after any of the houses has been built again:  python tools/deepen.py [patterns]"""
import glob,json,os,struct,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));DEEP=-4.8
def deepen(f):
    b=bytearray(open(f,'rb').read());n=struct.unpack('<I',b[12:16])[0];j=json.loads(bytes(b[20:20+n]));o=28+n;done=0
    def acc(i,c,t='<f4'):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];st=v.get('byteStride') or c*np.dtype(t).itemsize;k=o+v.get('byteOffset',0)+a.get('byteOffset',0);return np.ndarray((a['count'],c),t,b,k,(st,np.dtype(t).itemsize))
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        for p in j['meshes'][nd['mesh']]['primitives']:
            A=p['attributes'];a=j['accessors'][A['POSITION']];lo=a['min'][1]
            if a['componentType']!=5126 or not -2.<lo<-1.3: continue
            P=acc(A['POSITION'],3);low=P[:,1]<lo+.06;old=P.copy().astype(float)
            if 'TEXCOORD_0' in A and j['accessors'][A['TEXCOORD_0']]['componentType']==5126:
                U=acc(A['TEXCOORD_0'],2);ia=j['accessors'][p['indices']];I=acc(p['indices'],1,{5123:'<u2',5125:'<u4'}[ia['componentType']])[:,0].astype(int).reshape(-1,3) if 'indices' in p else np.arange(len(P)).reshape(-1,3);T=I[low[I].any(1)]
                q=old[T];u=U[T].astype(float);e1,e2=q[:,1]-q[:,0],q[:,2]-q[:,0];g11,g12,g22=(e1*e1).sum(1),(e1*e2).sum(1),(e2*e2).sum(1);det=g11*g22-g12*g12;ok=det>1e-8;d=DEEP-lo;r1,r2=e1[:,1]*d,e2[:,1]*d;det=np.where(ok,det,1)
                s=(r1*g22-r2*g12)/det;t=(r2*g11-r1*g12)/det;du=(u[:,1]-u[:,0])*s[:,None]+(u[:,2]-u[:,0])*t[:,None]
                N=np.cross(e1,e2);up=np.abs(N[:,1])/(np.linalg.norm(N,axis=1)+1e-9);ok&=up<.5;new=U.copy()
                for k in range(3): m=ok&low[T[:,k]];new[T[m,k]]=U[T[m,k]]+du[m]
                U[:]=new
            P[low,1]=DEEP;a['min'][1]=DEEP;done+=int(low.sum())
    if not done: return 0
    js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4);body=bytes(b[20+n:]);out=b'glTF'+struct.pack('<II',2,20+len(js)+len(body))+struct.pack('<II',len(js),0x4E4F534A)+js+body;open(f,'wb').write(out);return done
if __name__=='__main__':
    k=0
    for p in sys.argv[1:] or ['hs_*_[abcde]','hm_*_0[01]','cy_*_t[ab]']:
        for f in sorted(glob.glob(HERE+'/../game/models/'+p+'.glb')): k+=deepen(f)>0
    print(k,'houses given deeper footings')
