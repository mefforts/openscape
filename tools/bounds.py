import json,struct,glob,os,sys
def bounds(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);r={}
    for nd in j['nodes']:
        if 'mesh' in nd:
            lo=[1e9]*3;hi=[-1e9]*3
            for p in j['meshes'][nd['mesh']]['primitives']:
                a=j['accessors'][p['attributes']['POSITION']]
                lo=[min(x,y) for x,y in zip(lo,a['min'])];hi=[max(x,y) for x,y in zip(hi,a['max'])]
            r[nd['name']]=lo+hi
    return r
if __name__=='__main__':
    for p in sys.argv[1:]:
        for f in sorted(glob.glob('game/models/'+p+'.glb')):
            r=bounds(f);k=r.get('mesh') or r.get('det') or next(iter(r.values()));print(os.path.basename(f)[:-4],*('%.0f'%x for x in k),end='; ')
