"""The line of the Forsworn Span for game/scripts/quarrel.gd: a point every 8 m with its right and its up, where it starts down into the coil and where it is out of it again, and the heart of the coil."""
from common import *
import json,os
S=np.arange(0,SPAN_L+1,8.);L=[]
for s in S: p=span(s);f=spanframe(s);L.append([round(float(v),3) for v in(*p[:3],*f[:,0],*f[:,1])])
json.dump(dict(line=L,down=int(S_DOWN/8),up=int(S_OUT/8),hub=[COIL[0],105.,COIL[1]]),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../game/world/quarrel.json'),'w'),separators=(',',':'))
