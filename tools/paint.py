"""Models made elsewhere come with vertex colours and no texture layer, which this game would read as layer 0: grass. Puts them on `paint`, and what is the colour of brass on `brushed` metal when --brass is given.
Run (from tools): python paint.py [--brass] PREFIX ...   Only touches models whose layer is 0 all over, so it can be run again."""
import json,struct,sys,os,glob,numpy as np
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','models');brass='--brass' in sys.argv;n_=0
for pre in [a for a in sys.argv[1:] if a!='--brass']:
    for path in sorted(glob.glob(f'{G}/{pre}*.glb')):
        raw=bytearray(open(path,'rb').read());n=struct.unpack('<I',raw[12:16])[0];j=json.loads(raw[20:20+n]);base=28+n;todo=[]
        for q in j.get('nodes',[]):
            if 'mesh' not in q:continue
            for p in j['meshes'][q['mesh']]['primitives']:
                A=p['attributes']
                if 'TEXCOORD_1' not in A or 'COLOR_0' not in A:continue
                def view(k):
                    a=j['accessors'][A[k]];v=j['bufferViews'][a['bufferView']];w={'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']];assert v.get('byteStride') in(None,w*np.dtype(t).itemsize),path
                    return np.frombuffer(raw,t,a['count']*w,base+v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,w)
                todo.append((view('TEXCOORD_1'),view('COLOR_0')))
        if not todo:continue
        done=False
        for u,c in todo: # nothing painted may be whiter than plaster in the sun
            if c.dtype.kind=='f' and u[:,1].max()<.05:
                hi=c[:,:3].max(1)
                if hi.max()>.64:c[:,:3]*=np.where(hi>.40,(.40+(hi-.40)*.33)/np.maximum(hi,1e-6),1.)[:,None];done=True
        if any(u[:,0].max()>.5 for u,c in todo):
            if done:open(path,'wb').write(raw);n_+=1
            continue
        for u,c in todo:
            c=c[:,:3].astype(float)/(1 if c.dtype.kind=='f' else np.iinfo(c.dtype).max);u[:,0]=20.
            if brass: r,g,b=c.T;u[(r>.30)&(g/np.maximum(r,1e-6)>.32)&(g/np.maximum(r,1e-6)<.66)&(b/np.maximum(r,1e-6)<.30)&(u[:,1]<.05),0]=21.
        open(path,'wb').write(raw);n_+=1
print(n_,'models painted')
