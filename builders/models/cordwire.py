"""Two oak posts and four wires, rising from the ground plane.

The angle of the roof on each cap sheds water. The same shoulders
take the strained wires at every reduction. The iron end ferrules
disappear first. There is no separate material for the wire.
"""
from mesh import Mesh,V,X,Y,Z,unit,rgb,tint,rect
from pearframe import WIRE
from ruckwood import weather
from finish import Surface,Pixels,matte,normals
from functools import lru_cache
from shapely import Polygon,constrained_delaunay_triangles
from mesh import circle
from PIL import Image
import numpy as np
from math import cos,sin,pi,tau
D=.057
POST=1.34
EDGE=POST-D*.5
HEIGHT=2.306
RADIUS=.00271
NAME='lb-orchard-wires'
@lru_cache
def blank(l):
    if l==2:return None
    a,h,m=weather()
    def resize(pic,w,n):
        return pic.convert('RGB').resize((w,w*2),Image.Resampling.LANCZOS).quantize(n,dither=Image.Dither.NONE)
    def column(pic,width):
        # grain chart occupies almost the entire height. A strip
        # of the lower margin is for the metal oxide on the wire.
        cut=pic.convert('RGB').crop((0,0,256,391)).resize((width,round(1.847*width)),Image.Resampling.LANCZOS)
        trim=pic.convert('RGB').crop((266,485,508,505)).resize((width,2*width-cut.height),Image.Resampling.LANCZOS)
        sheet=Image.new('RGB',(width,width*2))
        sheet.paste(cut)
        sheet.paste(trim,(0,cut.height))
        return sheet
    img=Image.fromarray(np.clip(a,0.,255.).round().astype('u1'))
    alb=column(img,[224,64][l]).quantize([108,51][l],dither=Image.Dither.NONE)
    if l:return alb,None,None
    bump=column(normals(h,.00149,.64,False),112).quantize(51,dither=Image.Dither.NONE)
    orm=column(matte(m[:,:,1],m[:,:,0],m[:,:,2]),64).quantize(33,dither=Image.Dither.NONE)
    return alb,bump,orm
def build(l=0):
    if l==2:
        m=Mesh(rough=.713)
        a=None
    else:
        a,b,c=blank(l)
        m=Surface(paint=Pixels(a),normal=b,orm=c,occlusion=c is not None,rough=.722,repeat=False,relief=.806)
    def uv(points):return np.array(points)*V(*a.size)if a else None
    def oak(k):return tint('f0e4d0'if a else '87776b',k)
    for sign in [-1.,1.]:
        def ring(d,y):
            return np.asarray([V(POST*sign+x,y,z)for x,z in rect(d,d)])
        shoulder=[(D,.0,.631),(D,.091,.889),(D,.407,1.),(D,HEIGHT-.067,1.02),
             (D*.963,HEIGHT-.061,.957),(D*.951,HEIGHT-.058,.913),
             (D*.951,HEIGHT-.052,1.032),(D,HEIGHT-.048,1.04),
             (D,HEIGHT-.027,1.031),(D*.187,HEIGHT,.894)]
        if l==1:shoulder=[shoulder[i]for i in (0,2,-2,-1)]
        if l==2:shoulder=[(D,.0,.71),(D,HEIGHT,1.)]
        for k,(d,y,q)in enumerate(shoulder):
            layer=ring(d,y)
            u=oak(q)
            if k==0 or k+1==len(shoulder):
                m.face(layer,oak(q*.826),Y if k else -Y,uv=uv([(.139,.041),(.211,.041),(.211,.076),(.139,.076)]))
            if k:
                for j,n in enumerate([-Z,X,Z,-X]):
                    t=(j+1)%4
                    d0=4 if sign<0. else 0
                    def v(index,y):return (.021+.121*(j+d0)+.087*index,.879-.866*y/HEIGHT)
                    if n[0]!=-sign or prev>.58 or y<2.2:
                        m.face([last[j],last[t],layer[t],layer[j]],[c,c,u,u],n,
                             uv=uv([v(0.,prev),v(1.,prev),v(1.,y),v(0.,y)]))
                        continue
                    # The bearing face is an uninterrupted piece of
                    # timber with four actual punched seats. Match
                    # the exact polar samples at both wire terminals.
                    seats=circle([6,4,3][l],.819)
                    yz=np.column_stack([-seats[:,1],seats[:,0]])*(.0109 if l==0 else RADIUS)
                    holes=[yz+V(k*.001,.0)for k in WIRE]
                    poly=Polygon([p[1:]for p in [last[j],last[t],layer[t],layer[j]]],holes=holes)
                    assert poly.is_valid
                    for piece in constrained_delaunay_triangles(poly).geoms:
                        coords=np.asarray(piece.exterior.coords)[:3]
                        points=[V(sign*EDGE,r,s)for r,s in coords]
                        colors=[c+(u-c)*((r-prev)/(y-prev)) for r,s in coords]
                        mapping=uv([v((s-last[j][2])/(last[t][2]-last[j][2]),r)for r,s in coords])
                        m.face(points,colors,n,uv=mapping)
            c=u
            last=layer
            prev=y
    for j,y in enumerate(WIRE):
        # Draw shoulders, ferrules and line as one strip. The two
        # terminal rings share vertices with the punched seats.
        if not l:
            grades=[(.0109,.0,'796548'),(.0101,.008,'a18f71'),(.0071,.011,'ccaa81'),
                    (.0057,.019,'907965'),(RADIUS,.021,'897967')]
        else:grades=[(RADIUS,.0,['948773','71685d'][l-1])]
        ribbon=[(r,step-EDGE,c,1.957-step)for r,step,c in grades]
        profile=ribbon+[(r,-x,c,3.857-w)for r,x,c,w in reversed(ribbon)]
        if a:profile=[(r,x,c,t*a.width)for r,x,c,t in profile]
        m.lathe(Y*y*.001,profile,[6,4,3][l],'888581',axis=X,smooth=False,caps=False,phase=.819,
                uv=(a.width*.014,a.width*.931)if a else None)
    return m
def make(add):
    add('orchard-wires','Four training wires','Architecture',
       'garden posts trellis wire support espalier taut training orchard vineyard wooden fence',
       'Two oak posts with four runs of strained wire. Plant from the mid point at soil level. Wire heights 0.608, 1.128, 1.648 and 2.168 m along the X axis.',
       build,(21.,10.),summary='Sloping tips and four aligned courses. The wire is in the centre plane, leaving the whole front of the frame for a trained fruit tree.',
       states=[('room','Softened caps','Keep the sloping heads and all four wires.',lambda:build(1)),
               ('distant','At the garden end','Two square posts and four strands in vertex colour.',lambda:build(2))])
