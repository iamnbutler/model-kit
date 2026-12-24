"""Lay the wet end of a heavy towel on the boards. Draw the two
corners back toward the chair by different amounts and loosen again."""
from steamer_folds import *
from dataclasses import replace
def pull(a,k,gap=.0084,drag=.19,gravity=9.81):
    a.relax(k,chair(0),step=.00268,sub=10,drag=.872,depth=.0069,floor=.00321,
            selfgap=gap,skip=.0192,maximum=.00262,friction=drag,gravity=-gravity*Y)
def press(a,dx=-.083,dz=-.293,oblique=.125,side=.11,amount=1.,lock=.381,show=True,hand=.132):
    u,_,v=a.ref.T
    v=v+LENGTH*.5
    onfloor=v>1.257
    lead=v>1.393
    initial=a.p.copy()
    a.pin(v<lock)
    # The hand first compresses over the roll. Pull on the leading
    # hem alone. The narrow end is free to turn and spread.
    for j in range(1,17):
        fraction=j/16.
        q=initial.copy()
        q[:,0]+=fraction*(dx+side*u)
        q[:,1]=.005+.011*(1+np.sin(12.344*u+4.7*v-.716))*(1.-.9*fraction)
        q[:,2]+=fraction*(dz-.027*np.cos(8.2*u+.76)+oblique*u)
        a.pin(onfloor,q[onfloor],k=.0021)
        a.pin(lead,q[lead],k=.0671)
        mid=(v>.47)&(v<.762)
        o=initial[mid].copy()
        o[:,0]=mix(o[:,0],-.177+u[mid]*.476,fraction*hand)
        a.pin(mid,o,k=.0114)
        h=(v>.844)&(v<1.136)
        o=initial[h].copy()
        o[:,0]+=fraction*(dx*.419-.017*np.sin(v[h]*6.74+u[h]*5.1))
        o[:,1]+=.051*np.sin(fraction*pi)*(.51+.512*np.sin(36.*v[h]-7.*u[h]))
        o[:,2]+=fraction*dz*.378
        a.pin(h,o,k=.00076)
        pull(a,11,drag=.429)
        if j in (4,10,16)and show:inspect(a)
    a.pull[:]=0.
    pull(a,91,drag=1.13)
    return a
def takein(tag,src,**kw):
    a=take(src)
    assert not entry(tag).exists()
    b=press(a,**kw)
    inspect(b)
    b.save(entry(tag))
    return b
