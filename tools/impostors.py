#!/usr/bin/env python3
"""impostors.py : pictures of trees for the far distance. Renders every model that asks for one in the engine itself (64 views over the upper
hemisphere), shrinks and bleeds the edges, and packs them into game/textures/impostor_alb.png (colour, coverage) and impostor_nrm.png
(object normal, occlusion), one layer per tree, with game/world/impostors.json saying which layer is whose. Only re-shoots models that changed."""
import json,os,subprocess,sys,hashlib,shutil
import numpy as np
from PIL import Image
from common import GAME,CACHE
N,F,PX=8,128,4096;S=N*F;D=CACHE+'/imp';os.makedirs(D,exist_ok=True)
def want():
    C=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/catalogue.json'))['assets'];return [n for n,a in sorted(C.items()) if a.get('impostor')]
def shrink(a): k=PX//S;return a.reshape(S,k,S,k,-1).mean((1,3))
def bleed(c,w): # carry colour outwards into empty texels so that mipmaps never fetch black
    c=c*w[...,None];w=w.copy()
    for _ in range(7):
        h=np.pad(c,((1,1),(1,1),(0,0)));g=np.pad(w,1);cs=sum(h[1+y:S+1+y,1+x:S+1+x] for x in(-1,0,1) for y in(-1,0,1));ws=sum(g[1+y:S+1+y,1+x:S+1+x] for x in(-1,0,1) for y in(-1,0,1));e=(w<1e-3)&(ws>1e-3);c[e]=cs[e]/ws[e][:,None]*1.;w[e]=1.
    return c/np.maximum(w,1e-3)[...,None]
def pack(n):
    r=[np.fromfile(f'{D}/{n}_{m}.raw','<f4').reshape(PX,PX,4) for m in range(3)];w=(r[0][...,3]>.5).astype('f4');cov=shrink(w[...,None])[...,0]
    a=shrink(r[0][...,:3]*w[...,None])/np.maximum(cov,1e-4)[...,None];m=shrink((r[1][...,:3]*2-1)*w[...,None]);ao=shrink(r[2][...,:1]*w[...,None])[...,0]/np.maximum(cov,1e-4);m=m/(np.linalg.norm(m,axis=-1,keepdims=True)+1e-6)
    srgb=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-8)**(1/2.4)-.055);A=bleed(np.concatenate([a,m*.5+.5,ao[...,None]],-1),(cov>.02).astype('f4'));u=lambda x:(np.clip(x,0,1)*255+.5).astype('u1')
    np.savez_compressed(f'{D}/{n}.npz',a=np.dstack([u(srgb(A[...,:3])),u(np.clip(cov*1.25,0,1))]),n=u(np.concatenate([A[...,3:6],A[...,6:]],-1)));[os.remove(f'{D}/{n}_{q}.raw') for q in range(3)]
def main():
    L=want();H=json.load(open(D+'/hash.json')) if os.path.exists(D+'/hash.json') else {};I=json.load(open(D+'/all.json')) if os.path.exists(D+'/all.json') else {}
    tool=open(GAME+'/tools/bake_impostors.gd').read()+open(GAME+'/textures/cards.png','rb').read().hex()[:4000];h={n:hashlib.sha1(open(f'{GAME}/models/{n}.glb','rb').read()+tool.encode()).hexdigest() for n in L}
    todo=[n for n in L if H.get(n)!=h[n] or not os.path.exists(f'{D}/{n}.npz') or n not in I]
    if todo:
        P=[]
        for k in range(3): # three renderers side by side
            t=todo[k::3]
            if not t: continue
            o=f'{D}/w{k}';shutil.rmtree(o,ignore_errors=True);os.makedirs(o);P.append((o,t,subprocess.Popen(['xvfb-run','-a','godot','--path',GAME,'--audio-driver','Dummy','--script','res://tools/bake_impostors.gd','--',o,*t],env=dict(os.environ,VK_ICD_FILENAMES='/usr/share/vulkan/icd.d/lvp_icd.json'),stdout=subprocess.DEVNULL,stderr=open(o+'/err','w'))))
        for o,t,p in P:
            p.wait(timeout=600);I.update(json.load(open(o+'/info.json')))
            for n in t: [os.replace(f'{o}/{n}_{m}.raw',f'{D}/{n}_{m}.raw') for m in range(3)];pack(n);H[n]=h[n]
        json.dump(H,open(D+'/hash.json','w'));json.dump(I,open(D+'/all.json','w'))
    Z=[np.load(f'{D}/{n}.npz') for n in L];Image.fromarray(np.vstack([z['a'] for z in Z])).save(GAME+'/textures/impostor_alb.png');Image.fromarray(np.vstack([z['n'] for z in Z])).save(GAME+'/textures/impostor_nrm.png')
    src=open(GAME+'/textures/atlas_albedo.png.import').read()
    for q in('alb','nrm'):
        p=f'{GAME}/textures/impostor_{q}.png.import';old=open(p).read() if os.path.exists(p) else ''
        if f'slices/vertical={len(L)}\n' not in old: open(p,'w').write('[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=true\ncompress/lossy_quality=0.7\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=4\nslices/horizontal=1\nslices/vertical=%d\n'%len(L))
    json.dump({n:[i]+I[n] for i,n in enumerate(L)},open(GAME+'/world/impostors.json','w'));print(len(L),'impostors,',len(todo),'re-shot')
if __name__=='__main__': main()
