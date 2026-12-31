import json,struct,sys
for f in sys.argv[1:]:
    d=open(f,'rb').read();n=struct.unpack('<I',d[12:16])[0];J=json.loads(d[20:20+n]);A=J['accessors'];print(f.split('/')[-1],len(d),[m.get('name') for m in J.get('materials',[])],[i.get('name') for i in J.get('images',[])])
    for o in J['nodes']:
        if 'mesh' in o:
            for p in J['meshes'][o['mesh']]['primitives']: print('   ',o['name'],A[p['indices']]['count']//3 if 'indices' in p else None,'tris',A[p['attributes']['POSITION']]['count'],'v','mat',J['materials'][p['material']]['name'] if 'material' in p else None,list(p['attributes']))
