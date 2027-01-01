"""The one form people.bin and beasts.bin share, written and read only here (and by People.load_meshes in scripts/people.gd: change all three together).
header <II: length of the json, length of the meshes unpacked; json, one entry per mesh [name, points, indices, where it starts, ...]; then, deflated, per mesh one run after another:
position 3, normal 3, uv 2, layer and glow 2, colour 4, joints 4 (float32), indices (int32, wound the way Godot wants them)."""
import json,struct,zlib
import numpy as np
RUNS=((0,3,8192),(3,6,1024),(6,8,1024),(8,10,64),(10,14,256),(14,18,1024)) # columns, and the fineness they are rounded to
def write(path,head,meshes): # head: what follows the first four of each entry, with the name first: [name,*more]; meshes: (points x 18, indices as the generators wind them)
    H=[];blob=bytearray()
    for (n,*more),(u,i) in zip(head,meshes):
        H.append([n,len(u),int(np.size(i)),len(blob),*more])
        for a,b,k in RUNS: blob+=(np.round(u[:,a:b]*k)/k).astype('<f4').tobytes()
        blob+=np.asarray(i).reshape(-1,3)[:,::-1].astype('<i4').tobytes()
    h=json.dumps(H).encode();h+=b' '*(-len(h)%4);z=zlib.compress(bytes(blob),9);open(path,'wb').write(struct.pack('<II',len(h),len(blob))+h+z);print(path.replace('\\','/').split('/')[-1],len(z)//1024,'KB of',len(blob)//1024)
def read(path): # [(entry, points x 18, indices x 3 as the generators wind them)]
    b=open(path,'rb').read();n,_=struct.unpack('<II',b[:8]);H=json.loads(b[8:8+n]);d=zlib.decompress(b[8+n:]);R=[]
    for h in H:
        o=h[3];c=[]
        for a,e,_ in RUNS: c.append(np.frombuffer(d,'<f4',h[1]*(e-a),o).reshape(-1,e-a));o+=h[1]*(e-a)*4
        R.append((h,np.concatenate(c,1),np.frombuffer(d,'<i4',h[2],o).reshape(-1,3)[:,::-1]))
    return R
