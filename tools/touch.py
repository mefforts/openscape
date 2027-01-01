"""python touch.py NAME... : changes nothing in a model but a number in its header, so that Godot imports it again (needed when only game/tools/import_model.gd has changed)"""
import json,os,struct,sys
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','game','models')
for n in sys.argv[1:]:
    p=os.path.join(D,n+'.glb');b=open(p,'rb').read();L=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+L]);e=j['asset'].setdefault('extras',{});e['cut']=e.get('cut',0)+1
    s=json.dumps(j,separators=(',',':')).encode();s+=b' '*(-len(s)%4);rest=b[20+L:]
    open(p,'wb').write(b[:8]+struct.pack('<II',20+len(s)+len(rest),len(s))+b'JSON'+s+rest)
