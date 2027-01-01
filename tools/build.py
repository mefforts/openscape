#!/usr/bin/env python3
"""build.py : the one way to build Openscape's models, and only the ones that need it.

  /opt/blender/bin/python build.py            rebuild every model whose generator changed
  (Windows: run it with Blender's own python.exe and it finds the blender.exe beside it, or set BLENDER)
  /opt/blender/bin/python build.py house oak  only jobs whose name contains one of these
  ... --list    what would be built, and why     ... --force   build even if nothing changed
  ... --adopt   accept the models on disk as current without building (after a refactor that cannot change them)

A job is one generator function, or one numbered member of a @family. Each job's fingerprint covers the source of that
function and of everything it reaches, across modules, comments excluded; so touching one house rebuilds houses and nothing else.
Results go in catalogue.json: triangles per level of detail, size, materials, lights. layout.py casts from it, audit.py judges by it."""
import ast,hashlib,json,os,sys,time,importlib
from concurrent.futures import ProcessPoolExecutor,as_completed
HERE=os.path.dirname(os.path.abspath(__file__));CAT=HERE+'/catalogue.json';sys.path.insert(0,HERE)
MODULES=['nature','trees','rocks','castle','ruins','monuments','city','towers','edge','suburb','street','rooms','span','legion','kiln','creatures','fiends','wader','notes','leviathan','wide','roadkit'];MODULES=[m for m in MODULES if os.path.exists(f'{HERE}/{m}.py')]
LIBS=['kit','common','textures','visage']
# ---- fingerprints
class Src:
    def __init__(s):
        s.d={};s.star={};s.jobs={};s.mods=set(MODULES+LIBS)
        for m in MODULES+LIBS:
            t=ast.parse(open(f'{HERE}/{m}.py',encoding='utf-8-sig').read());D={};S=[];J=[]
            for n in t.body:
                if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
                    D.setdefault(n.name,[]).append(n)
                    for c in getattr(n,'decorator_list',[]):
                        if isinstance(c,ast.Call) and getattr(c.func,'id','')=='family': J+=[(n.name,ast.literal_eval(c.args[0]),i) for i in range(ast.literal_eval(c.args[1]))]
                elif isinstance(n,(ast.Assign,ast.AugAssign,ast.AnnAssign)):
                    for q in(n.targets if isinstance(n,ast.Assign) else [n.target]):
                        for x in ast.walk(q):
                            if isinstance(x,ast.Name): D.setdefault(x.id,[]).append(n)
                elif isinstance(n,ast.ImportFrom): S.append((n.module,[a.name for a in n.names]))
                elif isinstance(n,ast.If):
                    for c in ast.walk(n):
                        if isinstance(c,ast.Call) and getattr(c.func,'id','')=='run': J+=[(e.id,None,0) for e in ast.walk(c.args[0]) if isinstance(e,ast.Name) and e.id in D]
            s.d[m]=D;s.star[m]=S;s.jobs[m]=J
    def find(s,m,n,seen=()):
        if n in s.d.get(m,{}): return m
        for q,names in s.star.get(m,[]):
            if q in s.mods and q not in seen and('*' in names or n in names):
                r=s.find(q,n,(*seen,m))
                if r: return r
    def finger(s,m,fn,extra=''):
        seen=set();todo=[(m,fn)];h=[]
        while todo:
            m_,n=todo.pop();o=s.find(m_,n)
            if not o or (o,n) in seen: continue
            seen.add((o,n))
            for node in s.d[o][n]:
                for c in ast.walk(node): # docstrings do not make a model
                    if isinstance(c,(ast.FunctionDef,ast.ClassDef)) and c.body and isinstance(c.body[0],ast.Expr) and isinstance(getattr(c.body[0],'value',None),ast.Constant): c.body[0].value.value=''
                h.append((o,n,hashlib.sha1(ast.dump(node).encode()).hexdigest()))
                for c in ast.walk(node):
                    if isinstance(c,ast.Name): todo.append((o,c.id))
                    elif isinstance(c,ast.Attribute):
                        v=c.value
                        if isinstance(v,ast.Name) and v.id in s.mods: todo.append((v.id,c.attr))
                        elif isinstance(v,ast.Call) and getattr(v.func,'id','')=='__import__' and v.args[0].value in s.mods: todo.append((v.args[0].value,c.attr))
                    elif isinstance(c,ast.ImportFrom) and c.module in s.mods: todo+=[(c.module,a.name) for a in c.names]
        return hashlib.sha1((json.dumps(sorted(h))+extra).encode()).hexdigest()[:16]
def jobs():
    S=Src();out=[]
    for m in MODULES:
        for fn,fam,i in S.jobs[m]: out.append(dict(id=f'{m}:{fn}' if fam is None else f'{m}:{fam}_{i:02d}',mod=m,fn=fn,fam=fam,i=i,hash=S.finger(m,fn,str(i) if fam else '')))
    return out
# ---- work
def stats(name,b):
    import numpy as np
    def tri(k): return int(sum(len(d['p']) for ds in k.values() for d in ds))
    P=np.concatenate([d['p'].reshape(-1,3) for k in(b.k,b.detv) for ds in k.values() for d in ds] or [np.zeros((1,3))]);lo,hi=P.min(0),P.max(0)
    return dict(tris=dict(mesh=tri(b.k),det=tri(b.detv),mid=tri(b.midv),far=tri(b.farv),imp=tri(b.impv),col=int(sum(len(np.asarray(c).reshape(-1,3,3)) for c in b.col))),lo=[round(float(x),2) for x in lo],hi=[round(float(x),2) for x in hi],kinds=''.join(sorted(b.k)),marks=sorted({k.split('#')[0] for k in b.anchor}))
def work(j):
    import kit,io,contextlib
    out={};t=time.time();save=kit.B.save
    def cap(b,name,*a,**k): save(b,name,*a,**k);out[name]=stats(name,b)
    kit.B.save=cap
    try:
        with contextlib.redirect_stdout(io.StringIO()): m=importlib.import_module(j['mod']);f=getattr(m,j['fn']);f(j['i']) if j['fam'] else f()
    finally: kit.B.save=save
    return j,out,time.time()-t
def blender():
    b=os.environ.get('BLENDER') or os.path.abspath(os.path.join(os.path.dirname(sys.executable),'..','..','..','blender.exe'))
    if not os.path.exists(b): sys.exit('blender.exe not found: set BLENDER')
    return b
def windows(todo): # no fork and no bpy outside Blender: several quiet Blenders each take every n-th job, heaviest first
    import subprocess,tempfile
    n=min(len(todo),int(os.environ.get('JOBS','7')));d=tempfile.mkdtemp();P=[]
    for k in range(n):
        json.dump([j for _,j in todo[k::n]],open(f'{d}/{k}.in','w'));P.append(subprocess.Popen([blender(),'-b','--factory-startup','--python-exit-code','3','-P',os.path.abspath(__file__),'--','--worker',f'{d}/{k}'],env=dict(os.environ,PYTHONUTF8='1',PYTHONPATH=HERE),stdout=subprocess.DEVNULL,stderr=open(f'{d}/{k}.err','w')))
    for k,p in enumerate(P):
        p.wait();done=set()
        for l in open(f'{d}/{k}.out') if os.path.exists(f'{d}/{k}.out') else (): r=json.loads(l);done.add(r[0]['id']);yield r
        for _,j in todo[k::n]: # a worker that died took its remaining jobs with it: say so
            if j['id'] not in done: yield j,None,f'worker {k} ended early (exit {p.returncode}) '+open(f'{d}/{k}.err').read()[-300:]
def worker(d):
    with open(d+'.out','w') as f:
        for j in json.load(open(d+'.in')):
            try: r=work(j)
            except BaseException as e: import traceback;r=(j,None,repr(e)[:200]+traceback.format_exc()[-500:])
            f.write(json.dumps(r)+'\n');f.flush()
def main():
    a=[x for x in sys.argv[1:] if x[:2]!='--'];o={x for x in sys.argv[1:] if x[:2]=='--'}
    C=json.load(open(CAT)) if os.path.exists(CAT) else dict(jobs={},assets={});J=jobs();todo=[]
    for j in J:
        old=C['jobs'].get(j['id']);names=old and old['makes'];gone=names and any(not os.path.exists(f'{HERE}/../game/models/{n}.glb') for n in names)
        why='new' if not old else 'missing file' if gone else 'changed' if old['hash']!=j['hash'] else 'forced' if '--force' in o else ''
        if a and not any(x in j['id'] for x in a): why=''
        if why: todo.append((why,j))
    if '--list' in o:
        for w,j in todo: print(f"{w:13s}{j['id']}")
        print(len(todo),'of',len(J),'jobs would run');return
    if '--adopt' in o:
        for w,j in todo:
            if j['id'] in C['jobs']: C['jobs'][j['id']]['hash']=j['hash']
        print('adopted',len(todo));todo=[]
    t=time.time();bad=0;todo.sort(key=lambda q:-C['jobs'].get(q[1]['id'],{}).get('sec',5))
    def write():
        live={j['id'] for j in J};C['jobs']={k:v for k,v in sorted(C['jobs'].items()) if k in live};own={n for v in C['jobs'].values() for n in v['makes']};C['assets']={k:v for k,v in sorted(C['assets'].items()) if k in own}
        open(CAT+'.tmp','w').write('{"jobs":{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,separators=(',',':')) for k,v in C['jobs'].items())+'\n},"assets":{\n'+',\n'.join(json.dumps(k)+':'+json.dumps(v,separators=(',',':')) for k,v in C['assets'].items())+'\n}}\n');os.replace(CAT+'.tmp',CAT)
    if os.name=='nt':
        for j,out,sec in windows(todo) if todo else ():
            if out is None: bad+=1;print('FAILED',j['id'],sec);continue
            C['jobs'][j['id']]=dict(hash=j['hash'],makes=sorted(out),sec=round(sec,1));C['assets'].update({k:dict(v,job=j['id'],**({'family':j['fam']} if j['fam'] else {})) for k,v in out.items()})
    else:
      with ProcessPoolExecutor(int(os.environ.get('JOBS','4'))) as ex:
        F={ex.submit(work,j):j for _,j in todo}
        for n,f in enumerate(as_completed(F),1):
            try: j,out,sec=f.result()
            except Exception as e: bad+=1;print('FAILED',F[f]['id'],repr(e)[:300]);continue
            C['jobs'][j['id']]=dict(hash=j['hash'],makes=sorted(out),sec=round(sec,1));C['assets'].update({k:dict(v,job=j['id'],**({'family':j['fam']} if j['fam'] else {})) for k,v in out.items()})
            if n%20==0: write()
    write();print(f"{len(todo)-bad} built, {bad} failed, {len(J)-len(todo)} already current, {len(C['assets'])} models, {time.time()-t:.0f} s");sys.exit(bool(bad))
if __name__=='__main__': worker(sys.argv[sys.argv.index('--worker')+1]) if '--worker' in sys.argv else main()
