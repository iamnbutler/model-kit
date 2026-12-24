"""Folded, corded steamer squab. Make the two tapers and the rounded
break at the lower back part of the solid. The low mattress has five
light channels lengthwise, picked out with amber-coloured thread."""
from steamer import *
from mesh import tint,blend
from pavers import ramp
from flax import cloth
from math import atan2
import shapely
PAD_ID='channel-squab'
HEAD=-.712
TOE=.891
FOLD=.105
SIDE_SEAM=.286
def path(s):
    if s<=-FOLD:return ANCHOR-s*UP,-UP,PAD
    if s<FOLD:
        t=(s+FOLD)/(2.*FOLD)
        p=ANCHOR+UP*(FOLD*(1-t)**2)+X*(FOLD*t*t)
        u=unit(t*X-(1.-t)*UP)
        return p,u,unit(np.cross(Z,u))
    x=s+KNUCKLE
    # Tangent to the lower bow, filleted at the end of the keel.
    if x<.191:return ANCHOR+X*s,X,Y
    theta=np.interp(x,[.191,.231,.277,.343,.395,.448,.48],[0.,.044,.112,.231,.369,.505,.541])
    p=point(min(x,FOOT))
    axis=X*cos(theta)-Y*sin(theta)
    p+=axis*max(x-FOOT,0.)
    return p,axis,unit(np.cross(Z,axis))
def offsets(l):
    ss=[HEAD,-.705,-.691,-.676,-.631,-.544,-.402,-.293,-.188,-.128,
             -.105,-.073,-.041,-.017,.0,.024,.051,.078,.105,.175,.308,
             .454,.566,.635,.704,.761,.805,.842,.866,.882,TOE]
    if l==0:ss=[ss[i]for i in (0,2,3,4,5,6,8,10,11,12,14,16,17,18,20,21,22,23,24,25,26,27,28,30)]
    if l==1:ss=[ss[i]for i in (0,2,4,6,8,10,12,14,16,18,20,22,24,26,28,30)]
    if l==1:ss=sorted(ss+[.59])
    if l==2:ss=[ss[i]for i in (0,3,9,14,18,21,23,26,30)]
    return np.array(ss)
def support(s,l):
    # Leave room for the transverse rods and allow the bottom to
    # settle over the raised end battens, well below the main bulge.
    if s<0:
        return [.0007365,.000003,.000004][l]+ramp(-s,.474,.64)*[.01761,.01755,.0179][l]
    return [.000004,.000006,.000005][l]+ramp(s,.572,.814)*[.0173,.0176,.01792][l]
def section(s,l=0):
    p,t,n=path(s)
    fold=1.-ramp(abs(s),.0,.153)
    slip=ramp(s,.582,.858)
    end=1.-ramp(min(s-HEAD,TOE-s),.0,.039)
    bulk=.0985-.017*fold-.014*slip+.0068*ramp(-s,.052,.363)
    high=bulk-.0176*end
    low=support(s,l)
    w=SIDE_SEAM-.004*fold-.007*slip-.009*end+.00141*sin(14.*s)-.00121*cos(9.*s)
    h=high-.0235+.00124*sin(22.*s)-.0026*end
    k=low+.0049
    # Stations in one half. Keep the small piping continuous and
    # undercut it slightly before turning into the bottom field.
    profile=[(0.,high,1.),(.033,high-.00075,.998),(.055,high-.0052,.902),
         (.061,high-.0057,.93),(.091,high-.0012,1.),(.129,high+.0005,.989),
         (.162,high-.0061,.918),(.17,high-.0056,.941),(.199,high-.0018,.996),
         (.228,high-.0027,.966),(w-.029,high-.006,.964),(w-.012,h+.010,.953),
         (w-.0065,h+.0036,.868),(w-.002,h+.0026,.979),(w,h-.0001,.991),
         (w-.0023,h-.0031,.76),(w-.0045,h-.0039,.712),
         (w-.001,(h-.0039+k)*.5,.909),(w-.01,k+.0047,.921),(w-.025,k,.851),
         (w-.056,low,.753),(.0,low,.735)]
    index=[[0,2,4,6,8,10,11,12,13,14,15,16,17,18,19,20,21],[0,2,5,6,9,13,15,18,20,21],[0,9,14,19,21]][l]
    q,c=[],[]
    for sg,j in [(1,i)for i in index]+[(-1,i)for i in list(index)[-2:0:-1]]:
        z,y,b=profile[j]
        drift=sin(53.*z*sg+18.*s)*.00126+sin(8.*z*sg-14.*s)*.00135
        y+=drift*ramp(y,low+.014,low+.063)
        q.append(p+y*n+(sg*z+.00137*sin(17*s))*Z)
        colour=rgb('f2bf80'if j in (13,14,15) else 'ffffff')*b
        c.append(colour)
    return np.array(q),np.array(c)
def pillow(l=0):
    m=cloth(l,'damask','e7ceab')
    ss=offsets(l)
    rows=[section(s,l)for s in ss]
    scale=rgb(m.base)/255.
    # Repeat the weave at physical scale. The two end bands wrap
    # back across the seam. Closure by constrained triangulation.
    ps=rows[len(rows)//3][0]
    across=np.r_[0.,np.cumsum(np.linalg.norm(np.roll(ps,-1,axis=0)-ps,axis=1))]*m.density
    group=object()
    for i,s in enumerate(ss[:-1]):
        x,y=m.density*ss[i:i+2]
        a,c=rows[i];b,d=rows[i+1]
        for j in range(len(a)):
            u,v=across[j:j+2]
            k=(j+1)%len(a)
            m.face([a[j],a[k],b[k],b[j]],np.array([c[j],c[k],d[k],d[j]])*scale,
                   uv=[[x,u],[x,v],[y,v],[y,u]],smooth=group)
    for i,sign in [(0,-1),(-1,1)]:
        top,c=rows[i];p,t,n=path(ss[i])
        uv=(top-p)@np.stack([n,Z],axis=1)
        at={tuple(v):i for i,v in enumerate(uv)}
        rim=shapely.Polygon(uv)
        assert rim.is_valid,shapely.is_valid_reason(rim)
        for face in shapely.constrained_delaunay_triangles(rim).geoms:
            ids=[at[k] for k in list(face.exterior.coords)[:3]]
            m.face(top[ids],c[ids]*scale*.964,sign*t,uv=uv[ids]*m.density)
    return m
def make(add):
    add(PAD_ID,'Corded steamer cushion','Textiles',
        'linen mattress pad squab shipboard recliner chair chaise folded cushion damask piped',
        'A low five-channel mattress in honey damask with narrow ochre piping. Folds at the lower back and follows the curved deck of the steamer chair. Shares its floor pivot.',
        pillow,(36.,21.),base=('near','Corded'),states=[
           ('room','Room','Narrow amber edging and five channels.',lambda:pillow(1)),
           ('distant','Distant','A short rounded diamond section with colour at the cord.',lambda:pillow(2))],
        summary='One closed mesh with creased seams and thread relief. Each size has a fitted underside.')
    add('cane-deck-set', 'Upholstered steamer', 'Furniture',
        'steamer chair curved cane deck recliner seat veranda upholstery low-poly',
        'A low bent cane frame with its matching corded mattress in place. Keep the two floor pivots together.',
        [part(k, state=LEVEL[0]) for k in [ID, PAD_ID]], (29.0, 18.0),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='GPT-6',
        states=[
            ('near', 'Near', 'A low bent cane frame with its matching corded mattress in place. Keep the two floor pivots together.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', [part(k, state=LEVEL[1]) for k in [ID, PAD_ID]]),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', [part(k, state=LEVEL[2]) for k in [ID, PAD_ID]]),
        ])
