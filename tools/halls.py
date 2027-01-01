"""Furnishes the great buildings of the first towns: finds their walls and floors from the models themselves, and stands the pieces of tools/roomkit.py against them.
Output: game/world/halls.json, building -> rows of [model, x, y, z, turned], read by game/scripts/towns.gd. Run after halls2.py and roomkit.py:  python tools/halls.py"""
import json,struct,os,sys
import numpy as np
M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game')
def tris(name,nodes=('mesh','det')):
    f=open(f'{M}/models/{name}.glb','rb').read();l=struct.unpack('<I',f[12:16])[0];j=json.loads(f[20:20+l]);b=f[28+l:];out=[]
    def acc(i):
        a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']];s=np.dtype(t).itemsize*n;o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',s)
        return np.ndarray((a['count'],n),t,b,o,(st,np.dtype(t).itemsize)).copy()
    for q in j['nodes']:
        if q['name'] in nodes and 'mesh' in q:
            for p in j['meshes'][q['mesh']]['primitives']: v=acc(p['attributes']['POSITION']);out.append(v[acc(p['indices'])[:,0].reshape(-1,3)])
    return np.concatenate(out).astype(float) if out else np.zeros((0,3,3))
class Room:
    def __init__(s,n): s.t=tris(n);a,b,c=s.t[:,0],s.t[:,1],s.t[:,2];s.a,s.e,s.f=a,b-a,c-a;s.n=np.cross(s.e,s.f);s.n/=np.maximum(np.linalg.norm(s.n,axis=1),1e-9)[:,None]
    def ray(s,o,d,far=60.): # distance and normal of the nearest thing
        o,d=np.array(o,float),np.array(d,float);h=np.cross(d,s.f);det=(s.e*h).sum(1);ok=np.abs(det)>1e-9;i=np.where(ok,1/np.where(ok,det,1),0);q=o-s.a;u=(q*h).sum(1)*i;r=np.cross(q,s.e);v=(r*d).sum(1)*i;t=(s.f*r).sum(1)*i;ok&=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1+1e-6)&(t>1e-3)&(t<far)
        if not ok.any(): return far,np.zeros(3)
        k=np.where(ok,t,1e9).argmin();return t[k],s.n[k]*-np.sign((s.n[k]*d).sum())
SIZE={}
def size(n):
    if n not in SIZE: t=tris(n).reshape(-1,3);SIZE[n]=(t.min(0),t.max(0))
    return SIZE[n]
WALL=dict( # what stands round the walls, the important things first
 down='rm_postbox rm_hearth rm_scales rm_shelf_books rm_clock rm_desk rm_shelf_books rm_wardrobe rm_plant rm_plant rm_shelf_goods'.split(),
 north='rm_bar rm_harp rm_barrels rm_chest_open rm_barrels rm_shelf_goods rm_loom rm_armchair rm_lantern_floor rm_lantern_floor'.split(),
 sand='rm_shelf_books rm_shelf_books rm_desk rm_shelf_books rm_shelf_books rm_globe rm_shelf_books rm_shelf_jars rm_plant rm_plant rm_shelf_books rm_armchair'.split(),
 lamp='rm_screen rm_shelf_jars rm_bath rm_lantern_floor rm_plant rm_lantern_floor rm_desk rm_screen rm_plant rm_harp'.split(),
 kiln='rm_anvil rm_workbench rm_shelf_goods rm_barrels rm_workbench rm_hearth rm_anvil rm_shelf_jars rm_scales rm_lantern_floor'.split(),
 glow='rm_shelf_jars rm_plant rm_armchair rm_shelf_jars rm_bed rm_plant rm_lantern_floor rm_shelf_books rm_plant rm_bath'.split(),
 steppe='rm_loom rm_chest_open rm_harp rm_barrels rm_shelf_goods rm_bed rm_lantern_floor rm_lantern_floor rm_wardrobe rm_scales'.split())
MID=dict(down='rm_table_round rm_table_round rm_armchair',north='rm_table_long rm_table_long rm_table_round',sand='rm_table_round rm_armchair rm_globe',lamp='rm_table_round rm_table_round',kiln='rm_table_long rm_anvil rm_barrels',glow='rm_table_round rm_table_long',steppe='rm_table_long rm_table_round')
def furnish(way):
    R=Room('gt_'+way);C=np.array([0.,-12.]);out=[];used=[];fl=lambda x,z:R_floor(R,x,z);y0=fl(*C+np.array([0,6.5]));ceil=R.ray([4.,y0+2.4,-8.],[0,1,0])[0]+2.4
    def free(x,z,r,gap=.25): return all(np.hypot(x-a,z-b)>r+c+gap for a,b,c in used)
    def put(n,x,z,yaw,y): used.append((x,z,max(size(n)[1][0]-size(n)[0][0],size(n)[1][2]-size(n)[0][2])*.5*(.85 if 'rug' not in n else 0)));out.append([n,round(float(x),2),round(float(y),2),round(float(z),2),round(float(yaw),3)])
    A=np.deg2rad([90,-90,130,-130,60,-60,160,-160,110,-110,75,-75,145,-145,175,100,-100,45,-45,120,-120,-172,140,-140,68,-68,152,-152,83,-83]) # 0 = the door
    todo=list(WALL[way])
    for a in A:
        if not todo: break
        for n in list(todo):
            lo,hi=size(n);wd=(hi[0]-lo[0])*.5;d=np.array([np.sin(a),0,np.cos(a)]);o=np.array([C[0],y0+1.1,C[1]])+d*3.4;t,nm=R.ray(o,d)
            if t>14 or t<1.2: break
            p=o+d*t;nm=np.array([nm[0],0,nm[2]]);l=np.linalg.norm(nm)
            if l<.5: break
            nm/=l;side=np.array([nm[2],0,-nm[0]]);F=1.6;out_=0.;ok=True
            for sx in(-1,-.6,-.2,.2,.6,1): # skirting, pillars and slanting walls push it forward a little; too much and it goes elsewhere
                for h in(.12,.5,1.1,1.7,min(2.3,hi[1]-.1)):
                    s=p+side*sx*wd*1.03+nm*F;s[1]=y0+h;out_=max(out_,F-R.ray(s,-nm)[0])
            if out_>.8: continue
            q=p+nm*(-lo[2]+.05+max(out_,0));dep=0.
            for sx in(-1,0,1):
                e=q+side*sx*wd+nm*(hi[2]+.05)
                if R.ray([e[0],y0+.7,e[2]],nm)[0]<.9 or abs(fl(e[0],e[2])-y0)>.12: ok=False
            if not ok or not free(q[0],q[2],max(wd,.5)): continue
            put(n,q[0],q[2],np.arctan2(nm[0],nm[2]),y0);todo.remove(n);break
    for n,(sx,sz) in zip(MID[way].split(),[(-1,.12),(1,.12),(-1,-.6),(1,-.6)]):
        for r in(6.2,5.6,6.8,5.,7.4,4.6):
            x,z=C[0]+sx*r,C[1]+sz*r*.9;lo,hi=size(n);rad=max(hi[0]-lo[0],hi[2]-lo[2])*.5
            if abs(fl(x,z)-y0)>.05 or not free(x,z,rad*.8,.5) or min(R.ray([x,y0+.6,z],[np.sin(b),0,np.cos(b)])[0] for b in np.arange(12)*np.pi/6)<rad+.35: continue
            yaw=np.pi/2*sx if 'long' in n else np.arctan2(-sx,0) if 'chair' in n else .4*sx;put(n,x,z,yaw,y0)
            if 'table' in n:
                out.append(['rm_rug_round' if 'round' in n else 'rm_rug_long',round(x,2),round(float(y0)+.012,2),round(z,2),round(float(yaw+(np.pi/2 if 'long' in n else 0)),3)]);c=R.ray([x,y0+2.2,z],[0,1,0])[0]+2.2
                if 3.6<c<14: out.append(['rm_chandelier',round(x,2),round(float(y0+min(c-.05,4.4)),2),round(z,2),0.])
            break
    for a in np.deg2rad([20,-20,35,-35,125,-125,170,-170]): # cloth and antlers, high up
        d=np.array([np.sin(a),0,np.cos(a)]);o=np.array([C[0],y0+3.3,C[1]])+d*3.4;t,nm=R.ray(o,d)
        if t>14 or t<2 or np.hypot(nm[0],nm[2])<.9: continue
        n='rm_banner' if len(out)%2 or way in('sand','lamp','glow') else 'rm_trophy';p=o+d*t+nm*(.04-size(n)[0][2]);side=np.array([nm[2],0,-nm[0]])
        if any(abs(R.ray(p+nm*.9+side*s+np.array([0,h,0]),-nm)[0]-(.9+.04-size(n)[0][2]))>.12 for s in(-.8,.8) for h in(-.5,1.3)): continue
        out.append([n,round(float(p[0]),2),round(float(p[1]-.6),2),round(float(p[2]),2),round(float(np.arctan2(nm[0],nm[2])),3)])
    print('%-7s floor %.2f, ceiling %.1f, %2d pieces, left over: %s'%(way,y0,ceil,len(out),' '.join(todo)));return out
def R_floor(R,x,z):
    t,n=R.ray([x,2.6,z],[0,-1,0],4.);return 2.6-t
if __name__=='__main__': json.dump({'gt_'+w:furnish(w) for w in WALL},open(M+'/world/halls.json','w'),separators=(',',':'))
