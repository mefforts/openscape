"""Ways that the builder of the models and the planner of the places must agree on: the stair of the violet tree (realm_elf.py) and the true edge of the floating fields (realm_void.py). Used by both and by realms.py."""
import numpy as np
from math import sin,cos,pi,tau
SHARD=dict(a=(46,3,.16),b=(36,8,.16),c=(22,15,.24),d=(7.5,21,.14)) # radius, seed, how far the edge wanders
def rim(seed,lobes,a): # how far the edge lies out at these angles, in radii
    ph=np.random.default_rng(seed).uniform(0,tau,9);a=np.asarray(a,float);return 1+lobes*np.sin(2*a+ph[0])+lobes*.7*np.sin(3*a+ph[1])+lobes*.45*np.sin(5*a+ph[2])+.04*np.sin(11*a+ph[3])
def edge(k,a): R,s,l=SHARD[k];return float(R*min(rim(s,l,a+t) for t in(-.12,0,.12)))
trunk=lambda y: float(np.interp(y,[0,20,60,120,190],[78,72,62,54,48]))
def stair(rise=.34): # up the back of the longest root, over to the trunk, and round it: [(angle, radius, height), ...], a step apart
    a=.84;K=[(a-.045,186,-.3),(a-.095,154,13.1),(a-.03,122,20.6),(a+.02,92,28.),(a+.16,84,34.),(a+.36,76,42.),(a+.62,66,52.)];n=int((188-52)/.9)
    K+=[(a+.62+tau*2.35*i/n,trunk(52+136*i/n)+(66-trunk(52))*max(0,1-i/12),52+136*i/n) for i in range(1,n+1)];P=[np.array([r*sin(t),y,r*cos(t)]) for t,r,y in K];O=[]
    for p,q in zip(P[:-1],P[1:]):
        m=max(1,int(np.ceil((q[1]-p[1])/rise)));O+=[p+(q-p)*i/m for i in range(m)]
    return O+[P[-1]]
