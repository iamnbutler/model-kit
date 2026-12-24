"""Reusable kiln furniture. Everything stands on a planar ring or foot.
A 224 mm prop and a 23 mm bat give a 247 mm shelf pitch. Circular boxes
nest on a 152 mm pitch. All variants retain the functional end faces."""
from metalpress import *
from closework import ramp,plane_field,cloud,Pixels,quantise,matte,normals,stock
from build import part
from colors import *

@lru_cache(None)
def grog():
    n=192
    d=cloud(n,172,[(.841,.41),(.46,1.3)])
    e=cloud(n,744,[(.531,2.47),(.493,4.99),(.31,14.56)])
    f=plane_field(n,577,[(.46,7.3,.59),(.29,15.6,1.7),(.23,4.,.51)])
    dust=cloud(n,511,[(.319,.29),(.624,1.68),(.53,5.82),(.442,19.)])
    pyrite=ramp(-d-.14*e+.096*dust,1.77,2.64)
    salt=ramp(d+.471*dust,1.44,2.15)
    coal=ramp(dust+e*.57,.42,2.24)
    milky=ramp(e+.436*d-.36*f,1.12,1.78)
    bleach=.946+.044*e+.033*d+.036*f-.116*coal-.218*pyrite+.18*salt+.043*milky
    c=bleach[:,:,None]*rgb('faf6eb')-coal[:,:,None]*V(0,9,21)-pyrite[:,:,None]*V(0,9,22)
    h=.000116*e+.000073*d+.000061*f+.000173*salt-.00024*pyrite
    def low(x):return np.rint(x.reshape(n//2,2,n//2,2).mean((1,3))*23.)/23
    orm=matte(low(.847+.039*e-.091*salt-.062*milky),low(.985-.18*pyrite-.036*d))
    return quantise(c),normals(h,.247/n,.64),orm
def earthen(l):
    m=stock(grog(),bool(l),.827) if l<2 else Mesh(rough=.808)
    m.ao=.028 if not l else .017
    if l==2:m.tile=1
    m.level=l
    return m
BASE='764639'; BROWN='946144';IRON='bc7952';SUN='f5c088';BIS='ebbd87';WASH='f8e5c0';WH='fff1cc'
def spin(m,row,n,repeat,crease=.714):
    l=m.level
    data=[]
    arc=0
    for j,(r,y,c) in enumerate(row):
        if j:arc+=np.linalg.norm(V(r,y)-V(*row[j-1][:2]))
        data.append((r,y,tint(c,.916 if l==2 else 1),-arc*m.tile/.247*.001))
    pressing(m,data,n,ref=-Z,u=(0,m.tile*repeat) if l<2 else None,crease=crease)
def prop(l=0):
    m=earthen(l)
    if l:
        row=[(18,0,BROWN),(31,0,IRON),(31,224,WASH),(18,224,WASH)]
    else:
        row=[(17,0,BASE),(29,0,BROWN),(31,3,IRON),(31,23,BIS),(31,202,WASH),
             (31,221,BIS),(29,224,WASH),(18,224,WH),(17,222,BIS),(17,205,BROWN),(17,19,BASE)]
    spin(m,row+[row[0]],[10,7,5][l],1)
    return m
def shelf(l=0):
    m=earthen(l)
    # A wash on the contact face and an uncoated lower edge. Breaking
    # just the corners keeps adjacent batt rows from sharing a needle.
    pts=rect(.688,.768,.026 if l<2 else 0)
    def corners(h,bevel):
        return np.array([(x*(1.-bevel/.344),h,z*(1.-bevel/.384)) for x,z in pts])
    def put(row,c,v):
        xs=np.array(row)
        ax=np.argsort(np.ptp(xs,axis=0))[-2:]
        if abs(v[1])>.97:uv=xs[:,[0,2]]
        else:uv=np.column_stack([xs[:,0]+xs[:,2]*.911,xs[:,1]])
        m.face(row,c,v,uv=m.tile*uv/.247)
    layers=[(0.,.002,BROWN),(.004,0.,IRON),(.020,.0,BIS),(.023,.0022,'eed9b3')] if not l else [(0.,0.,'925c43'),(.023,0.,BIS)]
    R=[corners(h,b)for h,b,_ in layers]
    for j,(bot,top) in enumerate(zip(R,R[1:])):
        ca,cb=[r[2]for r in layers[j:j+2]]
        for i in range(len(bot)):
            v=bot[i-1]+bot[i]
            v[1]=0.
            put([bot[i-1],bot[i],top[i],top[i-1]],[ca,ca,cb,cb],unit(v))
    put(R[-1],WASH,Y);put(R[0],BROWN,-Y)
    return m
def tray(l=0):
    # Shallow foot recessed 3 mm under a wide annulus. The interior
    # floor (radius 113 mm) is level and 14 mm above the datum.
    m=earthen(l)
    row=[(0,3,BROWN),(109,3,BROWN),(115,0,BASE),(132,0,BROWN),
         (136,3.8,IRON),(137,13.4,IRON),(138,29,'c28a61'),(139,60,BIS),
         (140,129,'eabb80'),(140,140,'d09157'),(139,145,BROWN),(139,149,IRON),
         (137,152,BIS),(122,152,WH),(120,149,WASH),(120,142,WASH),(121,131,BIS),
         (120,28,'c18d5c'),(118,17,BIS),(113,14,BIS),(0,14,WASH)]
    if l:row=[(0,0,BROWN),(132,0,BROWN),(137,12,IRON),(140,137,SUN),
                (137,152,BROWN),(122,152,WASH),(120,21,BIS),(113,14,BIS),(0,14,WASH)]
    if l==2:row=[(0,0,BASE),(132,0,BROWN),(137,152,SUN),(122,152,WH),(113,14,BROWN),(0,14,BROWN)]
    spin(m,row,[22,14,10][l],3)
    return m
def cover(l=0):
    m=earthen(l)
    row=[(0,0,BROWN),(138,0,BROWN),(142,2.1,IRON),(142,14,BIS),(139,18,WASH),
         (132,20,WASH),(126,20,BIS),(122,18,WASH),(112,18,BIS),(0,18,'e7c298')]
    if l:row=[(0,0,BROWN),(142,0,IRON),(142,16,BIS),(132,20,WASH),(126,20,BIS),(110,18,WASH),(0,18,BIS)]
    if l==2:row=[(0,0,BROWN),(142,0,IRON),(132,20,WASH),(0,20,BIS)]
    spin(m,row,[22,14,10][l],3)
    return m
def make(add):
    for slug,name,desc,builder,tags in [
        ('propping-tube','Hollow kiln prop','A 224 mm tube of coarse fired clay. The ends are flat, with open bores at every distance.',prop,'tube prop shelf column furniture support'),
        ('clay-batt','Washed kiln shelf','An oblong shelf with four clipped corners and a pale top. 688 by 768 mm, 23 mm thick. Pivot on the underside.',shelf,'shelf ceramic slab batt bat furniture rack'),
        ('saggar','Stacking saggar','An open pottery box, used to protect pieces in a kiln. Level inside at 14 mm above its foot. Stack at 152 mm.',tray,'saggar box round refractory buff open firing stack'),
        ('saggar-cover','Saggar cover','A slightly projecting lid, with an oxide-darkened edge. Seat on a saggar at 152 mm.',cover,'saggar lid round firing cover')]:
        add(slug,name,'Containers' if builder in [tray,cover] else 'Tools',
            'ceramic fireclay kiln workshop grog pottery '+tags,desc,
            builder,(32,31),states=[
                ('room','Room','Fewer rings, same bearing surfaces.',lambda b=builder:b(1)),
                ('distant','Distant','Vertex colours for stacks and high shelves.',lambda b=builder:b(2))],
            summary='Four workshop forms share one coarse fireclay surface. Raised grains, iron flecks and a pale kiln wash.')
