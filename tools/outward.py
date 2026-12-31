"""Collision seen from inside lets everything fall through. Finds `col` meshes made of blocks that are inside out, and with --fix turns those blocks round.
Run (from tools): python outward.py [--fix] [NAME ...]   (every model when no name is given)"""
import json,struct,sys,os,glob,numpy as np
G=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','models');fix='--fix' in sys.argv;names=[a for a in sys.argv[1:] if a!='--fix'] or [os.path.basename(p)[:-4] for p in sorted(glob.glob(G+'/*.glb'))];bad=0;mixed=0
for fn in names:
    raw=bytearray(open(f'{G}/{fn}.glb','rb').read());n=struct.unpack('<I',raw[12:16])[0];j=json.loads(raw[20:20+n]);base=28+n;ch=False
    for q in j.get('nodes',[]):
        if 'mesh' not in q or not q.get('name','').startswith('col'):continue
        for p in j['meshes'][q['mesh']]['primitives']:
            def at(i):
                a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];return base+v.get('byteOffset',0)+a.get('byteOffset',0),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],a['count'],v.get('byteStride')
            o,t,c,s=at(p['attributes']['POSITION'])
            if s and s!=12:print(fn,'interleaved, skipped');continue
            P=np.frombuffer(raw,t,c*3,o).reshape(-1,3).astype(float);o,t,c,s=at(p['indices']);I=np.frombuffer(raw,t,c,o).reshape(-1,3).copy()
            # blocks: triangles joined by shared corners
            key={};lab=np.unique(np.round(P,4),axis=0,return_inverse=True)[1].reshape(-1);par=list(range(lab.max()+1))
            def f(x):
                while par[x]!=x:par[x]=par[par[x]];x=par[x]
                return x
            L=lab[I]
            blocks=[np.arange(k,min(k+12,len(I))) for k in range(0,len(I),12)] if fn.startswith('fl1_') else None
            if blocks is None:
                for a,b,d in L:par[f(a)]=f(b);par[f(b)]=f(d)
                r=np.array([f(a) for a in L[:,0]]);blocks=[np.nonzero(r==u)[0] for u in np.unique(r)]
            w=0
            for b in blocks: # a block whose own faces disagree: when it is convex, each is turned from its middle
                if len(b)<4 or len(b)>60:continue
                T=P[I[b]];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(N,axis=1);X=T.reshape(-1,3);m=X.mean(0);s=np.sign(np.einsum('ij,ij->i',N,T.mean(1)-m));n=N*s[:,None]/np.maximum(l,1e-12)[:,None];g=l>1e-7
                if not g.any() or np.ptp(X,axis=0).min()<1e-3:continue
                out=(np.einsum('ik,jk->ij',n[g],X)-np.einsum('ij,ij->i',n[g],T[g].mean(1))[:,None]).max();turn=g&(s<0)
                if out<.01*np.ptp(X,axis=0).max() and turn.any():mixed+=1;w+=1;I[b[turn]]=I[b[turn]][:,::-1]
            for b in blocks:
                T=P[I[b]];m=T.reshape(-1,3).mean(0);T=T-m;v=np.einsum('ij,ij->i',T[:,0],np.cross(T[:,1],T[:,2]))
                if v.sum()<-.5*np.abs(v).sum()-1e-6:w+=1;I[b]=I[b][:,::-1]
            if w:
                bad+=1;print(f'{fn}: {w} of {len(blocks)} blocks inside out or mixed');ch=True
                if fix:raw[o:o+I.nbytes]=I.tobytes()
    if ch and fix:open(f'{G}/{fn}.glb','wb').write(raw)
print(len(names),'models looked at,',bad,'with blocks inside out'+(' (turned)' if fix else ''))
