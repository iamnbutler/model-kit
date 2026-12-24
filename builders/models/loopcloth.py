"""Loop-fringed linen. Place the centre of the mat at the
underside, short distance along Z, with the frayed edge towards +Z.
The centre is level. Only the two narrow hems and fringe rise.
"""
import loopweave as loom
from mesh import V,X,Y,Z,tint
from finish import Surface,Pixels
from PIL import Image
from math import sin,cos
from functools import lru_cache
import numpy as np
WIDTH=438.
TOP=3.81
LENGTH=332.
DEEP=166.
NAME='lb-looped-linen'
@lru_cache
def sheet(l):
    colour,tangent=loom.maps()
    if l==0:return colour,tangent
    n=224 if l==1 else 64
    a=colour.convert('RGBA').resize((n,n),Image.Resampling.LANCZOS)
    b=np.float32(a)
    if l==1:
        return loom.index(b[:,:,:3],26,b[:,:,3]>103.),None
    return loom.index(b[:,:,:3],21),None
def surface(l):
    c,t=sheet(l)
    return Surface(rough=.881,paint=Pixels(c),normal=t,relief=.846,repeat=True,cut=l<2,both=True)
def edge(x,seed):
    # Bounding every sinusoid keeps the back within a millimetre
    # and avoids a loose loop dipping into the surface below.
    s=np.sin
    phase=.247*s(.096*x)+.88
    turn=.5+.5*s(x*.1382+phase)
    drift=.47*s(.11*x+seed)+.41*s(.236*x+phase)
    b=.852*drift+.483*s(.128*x)
    end=.19+.533*turn+.188*(.5+.5*s(.392*x))
    return b,end
def row(x,section,l):
    # Normalised U and V on the same sheet as the far versions.
    lo=loom.LOW
    hi=loom.HIGH
    b,e=edge(x,.77)
    v=.4*sin(x*.693)+.3*cos(x*.128)-.11*sin(x*1.237)
    # A compact rolled fold under the end of the sheet. The last
    # four rows are mapped onto negative space between the loops.
    a=loom.LOOPS
    profile=[
       (-166.,.0,lo+7.),
       (-165.52,.87,lo+3.),
       (-164.5,TOP+.184*b,lo),
       (-159.,TOP,lo+14.),
       (117.,TOP,hi-65.),
       (138.,TOP+.712*b,hi),
       (142.+b,TOP+1.22*e,loom.BIND),
       (144.+.7*b,2.57+2.73*e,loom.BIND+11.),
       (146.+b,1.17+3.51*e,a),
       (149.1+1.21*b,.32+3.11*e,a+38.),
       (153.2+1.78*b,.164+1.27*e,a+71.),
       (158.5+2.33*b,.214+2.29*e+.15*v,a+121.),
       (164.+1.474*b,.187+2.19*e,a+162.)]
    if l==2:
        profile[8]=(147.1+.87*b,1.571,a-1.)
        profile[11]=(159.5+2.26*b,.21,a+11.)
    z,y,w=(128.,TOP,hi-31.) if section==4.5 else profile[section]
    tip=max(.0,(w-a+7.)/(loom.LIMIT-a+7.))
    s=x+tip*(1.487*sin(.176*x)+.336*cos(.612*x))
    # Reduce the variation in U inside the front fold to keep
    # the warp nearly straight across it.
    return V(s,y,z),V(x/loom.R+.5,w/loom.H)
def textile(l=0):
    m=surface(l)
    scale=V(*m.paint.image().size)
    sections=[list(range(13)),[0,2,3,4,5,6,8,10,12],[0,3,4,8,11]][l]
    if l==0:sections.insert(5,4.5)
    nx=[56,20,6][l]
    rows=[]
    for k in sections:
        a=[];u=[]
        count=nx if k>=5 else ([8,4,1][l] if k<3 else 11 if k==4.5 else 1)
        for j in range(count+1):
            p,v=row((j/count-.5)*WIDTH,k,l)
            a.append(p*.001)
            u.append(v*scale)
        rows.append((np.array(a),np.array(u)))
    for k,((p,u),(q,v))in enumerate(zip(rows,rows[1:])):
        # Join differing stitch counts, using all shared points.
        # Two triangles cover the level field. Keep the narrow
        # folded edge in the same primitive as the long plains.
        group='rim' if k==0 else 'plain' if sections[k]==3 else 'cloth'
        i=j=0
        n=len(p)-1
        r=len(q)-1
        while i<n or j<r:
            a=[p[i],q[j]]
            t=[u[i],v[j]]
            if (2*i+1)*r<(2*j+1)*n:
                i+=1
                a.append(p[i]);t.append(u[i])
            else:
                j+=1
                a.append(q[j]);t.append(v[j])
            m.face(a,'fffdf9',uv=t,smooth=group)
    for j in (0,-1):
        for i,((p,u),(q,v))in enumerate(zip(rows,rows[1:])):
            if sections[i]<2 or sections[i]>5:continue
            a,b=p[j],q[j]
            c,d=a-a[1]*Y,b-b[1]*Y
            # Tuck the side under without covering the looped end.
            m.face([a,b,d,c],'e2c9ac',X*(1. if j else -1.),
                [u[j],v[j],v[j]+V(1.,0.),u[j]+V(1.,0.)])
    return m
def make(add):
    add('looped-linen','Loop-fringed linen','Textiles',
        'tablecloth mat flax linen shelf loop fringe tuck threads ivory dresser tea table runner textile place setting',
        'A long rectangle of plain weave with a rolled back edge and loose loops at the front. Bottom centre pivot. Set objects at 3.81 mm. The level field spans 438 mm along X and 276 mm along Z.',
        textile,(11.,31.),summary='One draw for the weave and loose warp ends. The front edge faces +Z. Keep objects between 159 mm behind the centre and 117 mm in front.',
        states=[('room','On a sideboard','Lighter hems. The same cloth and open loops on a smaller sheet.',lambda:textile(1)),
           ('distant','Across the room','A continuous hem and a flat centre for small settings. One opaque draw.',lambda:textile(2))])
