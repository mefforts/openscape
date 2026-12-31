"""Makes the colours of finished models darker or greyer without building them again:  python tools/dye.py PREFIX gain [grey]   (gain 1 = as it is, grey 0..1). Works on the vertex colours in game/models/PREFIX*.glb."""
import sys,json,struct,glob,os
import numpy as np
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','models');T={5126:'<f4',5123:'<u2',5121:'u1'}
def dye(f,gain,grey):
    b=bytearray(open(f,'rb').read());l=struct.unpack('<I',b[12:16])[0];j=json.loads(bytes(b[20:20+l]));o0=28+l;seen=set()
    for m in j['meshes']:
        for p in m['primitives']:
            i=p['attributes'].get('COLOR_0')
            if i is None or i in seen: continue
            seen.add(i);a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];n={'VEC3':3,'VEC4':4}[a['type']];t=np.dtype(T[a['componentType']]);st=v.get('byteStride',t.itemsize*n)
            c=np.ndarray((a['count'],n),t,b,o0+v.get('byteOffset',0)+a.get('byteOffset',0),(st,t.itemsize));x=c[:,:3].astype(float);g=(x*[.21,.72,.07]).sum(1,keepdims=True);x=(x*(1-grey)+g*grey)*gain
            c[:,:3]=np.clip(x,0,1e9 if t.kind=='f' else np.iinfo(t).max).astype(t)
    open(f,'wb').write(b)
if __name__=='__main__':
    F=glob.glob(os.path.join(M,sys.argv[1]+'*.glb'));[dye(f,float(sys.argv[2]),float(sys.argv[3]) if len(sys.argv)>3 else 0.) for f in F];print(len(F),'dyed')
