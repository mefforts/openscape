# view.py NAME '{json}' ... : set entries in tools/views.json, one per line, always valid (repairs a stray last comma first). Written beside it and moved into place, because Windows sometimes holds the file
import json,re,sys,os,time
f='tools/views.json';v=json.loads(re.sub(r',\s*\}\s*$','\n}\n',open(f,encoding='utf8').read()));a=sys.argv[1:]
for k,q in zip(a[::2],a[1::2]): v[k]=json.loads(q)
s='{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(q) for k,q in v.items())+'\n}\n'
open(f+'.new','w',encoding='utf8',newline='\n').write(s)
for i in range(40):
    try: os.replace(f+'.new',f);break
    except OSError as e:
        if i==39: raise
        time.sleep(.25)
