# passes.py LOG LOG.. : average of every rendering pass in logs made with --gpu-profile, side by side, biggest first
import re,sys,collections
R=[]
for f in sys.argv[1:]:
    d=collections.defaultdict(float);n=0
    for l in open(f,encoding='utf8',errors='replace'):
        m=re.match(r'\s*-(.+): ([0-9.]+)ms',l)
        if m: d[m[1]]+=float(m[2]); n+=m[1]=='Tonemap'
    R.append({k:v/max(n,1) for k,v in d.items()})
ref=('Tonemap','Glow','SMAA','Resolve Color','Copy Screen Texture','Setup Sky Resolution Buffers','Copy Depth Texture')
S=[sum(r.get(k,0) for k in ref) for r in R];R=[{k:v*1.95/s for k,v in r.items()} for r,s in zip(R,S)] # as if the card had kept the same pace in all of them
print('%-50s'%'pace',' '.join('%6.2f'%(s/1.95) for s in S))
for k in sorted(set().union(*R),key=lambda k:-max(r.get(k,0) for r in R))[:26]: print('%-50s'%k,'  '.join('%6.2f'%r.get(k,0) for r in R))
print('%-50s'%'all',' '.join('%6.2f'%sum(r.values()) for r in R))
