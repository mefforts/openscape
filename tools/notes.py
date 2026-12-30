"""The five tuning forks of the ring's makers. The same metal as the ring, taller than a house door, on a pillar that goes down as far as it has to."""
from kit import *
def body(b,deep):
    r=b.r;RI='ring';GO='gold';C='castle'
    if deep:
        b.lathe([(1.5,-20),(1.7,-8),(1.55,-1.2),(1.9,-.9),(1.9,-.1),(2.3,.0),(2.3,.35),(1.9,.45),(1.9,.75),(1.25,.95)],'mossrock','cfcab4',12,smooth=False)
        for i in range(7): a=i*.9+r.random()*.5;b.rock((np.cos(a)*2.1,-.6-.8*r.random(),np.sin(a)*2.1),(.9,.7,.8),'mossrock',hexc('bdb9a4')*(.8+.3*r.random()),2,.2,.6,7)
    else: b.lathe([(1.9,0),(1.9,.35),(1.6,.45),(1.25,.95)],C,'d8d0bc',12,smooth=False)
    b.lathe([(1.25,.95),(.0,.96)],C,'c8c0ac',12,smooth=False)
    for i in range(12): a=i*np.pi/6;b.box((np.cos(a)*1.55,.62,np.sin(a)*1.55),(.12,.22,.12),GO,'c89c50',.02)
    b.lathe([(.55,.9),(.50,1.15),(.26,1.35),(.22,1.9),(.34,2.05),(.22,2.2)],GO,'c89c50',12)
    P=[(0,2.1),(-.05,2.35),(-.30,2.62),(-.62,2.9),(-.78,3.3),(-.80,4.2),(-.80,5.4),(-.80,6.3)]
    for s in(-1,1): b.loft([((s*x if i else 0,y,0),.20+.03*(i>3),.26+.04*(i>3)) for i,(x,y) in enumerate(P)],RI,'f0e6d0',4,smooth=False);b.box((s*.80,6.36,0),(.50,.10,.66),GO,'d8ac60',.02);[b.box((s*.80,3.6+.62*k,0),(.50,.05,.66),GO,'d8ac60',.01) for k in range(4)];[b.box((s*.80,3.9+.62*k,q*.31),(.10,.34,.03),'paint','7fd8ff',emit=1.2) for k in range(3) for q in(-1,1)]
def note_fork(): b=B(701);body(b,True);b.colbox((0,.2,0),(3.2,1.6,3.2));b.save('note_fork',2.5,20)
def note_fork_s(): b=B(702);body(b,False);b.save('note_fork_s',2.5,20)
if __name__=='__main__': run([note_fork,note_fork_s])
