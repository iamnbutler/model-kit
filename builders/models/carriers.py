"""Bakers' stackable returnable tray. Nominal footprint 72 × 46 cm.
All upper slats sit at the same datum as the opposite stack's two feet.
"""
from joinery import *
from build import part
from shapely import Polygon,constrained_delaunay_triangles

def tray(far=False):
    # Two feet cross under the floor at the ends, directly beneath the handles.
    m=Mesh(rough=.831,ao=.051,paint=grain() if not far else None)
    def wood(at,size,c,strip=0,**kwargs):
        if far:m.box(at,size,c,skip=kwargs.get('skip',''))
        else:timber(m,at,size,c,strip,**kwargs)
    for s in [-1,1]:
        wood((s*.33,.009,0),(.06,.018,.46),'a16039',2,skip='Y' if far else '')
    if far:wood((0,.025,0),(.68,.014,.426),'ba814d')
    else:
        for i in range(6):
            wood((0,.025,(i-2.5)*.072),(.68,.014,.066),['d89e58','c38546','d49653'][i%3],i,skip='Xx')
    # End grain, relieved grip openings and a green return stripe on the top rail.
    for s in [-1,1]:
        wood((s*.35,.061,0),(.02,.086,.426),'c0874a',1,skip='Y')
        def face(ps,d,sg):
            c='d5a060' if sg==s else 'ba814d'
            m.face([V(s*.35+d*.01,y,z) for z,y in ps],c,X*sg,uv=[(136+z*509,59+(y-.105)*204) for z,y in ps])
        hole=[(-.076,.134),(-.067,.124),(.067,.124),(.076,.134),(.076,.156),(.066,.168),(-.066,.168),(-.076,.156)]
        if far:hole=[(-.071,.124),(.071,.124),(.071,.168),(-.071,.168)]
        outside=[(-.213,.104),(.213,.104),(.213,.198),(-.213,.198)]
        for f in constrained_delaunay_triangles(Polygon(outside,holes=[hole])).geoms:
            ps=list(f.exterior.coords)[:3]
            for k in [-1,1]:face(ps,k,k)
        for pts,reverse in [(outside,1),(hole,-1)]:
            for i,(z,y) in enumerate(pts):
                t,h=pts[i-1]
                if reverse==1 and y==h==.104:continue
                ps=[V(x*.01+s*.35,b,a) for x,a,b in [(-1,t,h),(1,t,h),(1,z,y),(-1,z,y)]]
                m.face(ps,'dfaf73' if reverse==1 else 'a06138',reverse*V(0,t-z,y-h),uv=uvbox(25,32,35,22))
        for j,y in enumerate([.0555,.1525]):
            wood((0,y,s*.2215),(.72,.075 if j==0 else .091,.017),
                  'c18244' if j==0 else bottle,3+j,trim=('Z' if s>0 else 'z') if j else '')
        if far:continue
        for sx in [-1,1]:
            for y in (.038,.078):
                p=V(.35*sx,y,.23024*s)
                m.face([p+.00326*(X*dx+Y*dy) for dx,dy in circle(6)],'584537',Z*s)
    return m

def load(far=False):
    state='distant' if far else None
    return [part('bread-flat',state=state)]+[
        part('flour-bloomer',x,.032,z,yaw,scale,state=state)
        for x,z,yaw,scale in [(-.22,.004,-87,1),(.001,-.014,92,.972),(.222,-.004,88.5,.991)]]
def make(add):
    add('bread-flat','Bread delivery tray','Containers','slatted wood bakery transport bread box crate stack produce handle returnable delivery',
        '72 × 46 cm. Lift through the two hand holes. Load at Y 0.032 m and stack at 0.198 m intervals. The feet run underneath the ends.',
        tray,(37,27),states=[('distant','Distant','Single floor under the packing. Keeps both grips open.',lambda:tray(True))])
    add('three-bloomers','Three oven bloomers','Food','bakery loaf delivery returnable bread crate loaves cooling',
        'Three fresh loaves on a slatted tray. Clear hand grips at both ends.',load(),(33,42))
    add('bread-round','Stack for a bread round','Transport','bakery van cart transport goods shipping carried stack crates loaves distant',
        'Nine display loaves in three light delivery trays. Load the bottom tray at the van floor.',
        [{**k,'translation':(np.array(k.get('translation',O))+i*.198*Y).round(6).tolist()} for i in range(3) for k in load(True)],(34,25))
