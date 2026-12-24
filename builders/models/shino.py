"""An iron-bearing slip for a group of dark pantry pots.
A single set of maps for the entire shelf. The profiles carry the larger
flashes, fired edge colour and interruptions in the throwing.
"""
from closework import plane_field,quantise,normals,cloud,ramp,fabric_orm,stock
from mesh import *
from functools import lru_cache
from scipy.ndimage import gaussian_filter,map_coordinates
from shapely.geometry import Polygon
from dataclasses import dataclass
@lru_cache
def iron():
    # Slip is dragged sideways on the wheel, then the glaze flows vertically.
    n=256
    x,y=np.meshgrid(np.arange(n)+.5,np.arange(n)+.5)
    sway=cloud(n,763,[(1.38,33.14),(.641,21),(.324,9.3),(.097,1.27)])
    pour=plane_field(n,993,[(.42,9.3,43.7),(.31,2.61,18.52),(.4,2.31,4.63)])
    scum=cloud(n,318,[(.38,15.1),(.56,5.13),(.57,2.92),(.32,1.327),(.225,.64)])
    flour=cloud(n,17,[(.649,.31),(.583,.814),(.292,1.44),(.397,2.13)])
    ground=cloud(n,622,[(.49,.36),(.55,.714),(.4,1.25),(.279,4.68)])
    # The overlapping octaves in each field are positively correlated.
    # Normalize before thresholding so iron stays an inclusion in clay.
    def sd(a):return (a-a.mean())/a.std()
    scum=sd(scum)
    flour=sd(flour)
    ground=sd(ground)
    wheel=plane_field(n,704,[(.74,39.,.884),(.44,51,2.673),(.427,13,1.521)])
    wheel=map_coordinates(wheel,[y+sway,x],order=1,mode='grid-wrap')
    # Specks can nucleate a dark bleed, a burnt rim and a pinhole. Fine
    # rushes of pale feldspar spread between them. Colour and slope agree.
    bleed=ramp(-flour-.34*scum-.195*ground,2.236,2.872)
    pore=ramp(-ground-.11*scum-.354*wheel,2.32,2.829)
    oxide=gaussian_filter(3.21*bleed+.52*pore,.98,mode='wrap')
    ox=ramp(oxide,.028,.445)
    base=.731*scum+.477*ground+.54*pour+.23*wheel
    crystal=ramp(base,.963,1.976)
    lip=ramp(base,.51,.857)-ramp(base,.842,1.267)
    tinting=ramp(.716*base+.348*flour+.37*ground,-1.053,1.42)
    chalk=ramp(ground+.141*flour+.52*scum,1.941,2.65)
    bed=rgb('e6e4e6')+(rgb('f4ead6')-rgb('e6e4e6'))*tinting[...,None]
    bed=bed+(rgb('c8a193')-bed)*ox[...,None]*.66
    light=.946+.026*ground+.018*flour+.033*scum+.022*wheel+.026*crystal-.041*lip-.368*bleed-.244*pore+.091*chalk
    z=.000073*wheel+.000057*scum+.000049*ground+.000036*flour-.000287*pore-.000119*bleed+.000113*chalk+.00006*crystal
    coarse=.661+.064*ground+.062*flour+.095*lip+.251*pore-.083*pour+.138*crystal
    return (quantise(bed*np.clip(light,.30,1.11)[...,None]),normals(z,.197/n,.412),
            fabric_orm(np.clip(coarse,.339,.97),np.clip(1-.32*pore-.103*bleed,0,1)))
@dataclass(frozen=True)
class Body:
    key:str
    title:str
    about:str
    tags:str
    palette:tuple
    rings:tuple
    # Number of samples on the shoulder, then which rings keep a
    # straight centre line to fit a lid, tools or the next bowl.
    belt:tuple=(20,12,8)
    true:float=1.0
    ease:float=.772
    category:str='Containers'
    polish:float=.774
    def __post_init__(self):
        for row in self.rings:
            assert max(p[0]for p in row)==self.r and max(p[1]for p in row)==self.h
            assert min(p[1]for p in row)==0 and row[0][0]==row[-1][0]==0
            assert Polygon([p[:2]for p in row]).is_valid,self.key
    @property
    def h(self):return max(p[1]for p in self.rings[0])
    @property
    def r(self):return max(p[0]for p in self.rings[0])
    def build(self,lev=0):
        m=stock(iron(),lev==1,self.polish if not lev else self.polish*.708)if lev<2 else Mesh(rough=.611*self.polish+.183)
        m.ao=[.022,.013,0][lev]
        # Keep the 197 mm texture pitch roughly constant. Only wheel
        # length is unrolled exactly. Full turns close at the UV seam.
        tile=getattr(m,'tile',1)
        circumference=max(1,round(.835*self.r*tau/197))
        contour=self.rings[lev]
        peak=max(range(len(contour)),key=lambda j:contour[j][1])
        section=[v[:2]for v in contour]
        angles=[unit(V(yb-ya,ra-rb))for (ra,ya),(rb,yb)in zip(section,section[1:])]
        base,shade,pale,rim=self.palette
        vp=np.cumsum([0.]+[np.linalg.norm(x)*tile/197. for x in np.diff(section,axis=0)])
        rows=[]
        seed=sum((i+31)*ord(k)for i,k in enumerate(self.key))%241
        def count(r,y):
            w=self.belt[lev]
            if r==0:return 1
            # Keep full rings at the lip. Reduce the unseen inside of
            # a tall hollow, and the narrow turns round a small foot.
            buried=(j>peak and self.h>1.29*self.r and y<.734*self.h)
            if w>=12 and (r/self.r<(.48 if lev==0 else .395)or buried):return w//2
            return w
        for j,(r,y,*mark) in enumerate(contour):
            t=y/self.h
            if j<=peak:
                c=blend(base,shade,ramp(y,1.,min(.112*self.h,18.)))
                c=blend(c,pale,.259*t+.284*ramp(r/self.r,.772,1.))
                c=blend(c,rim,ramp(y,self.h-min(6.1,.043*self.h),self.h))
            else:
                lower=ramp(1-t,0,min(.689,.577*self.r/self.h))
                c=tint(blend(rim,shade,lower),1-(.437 if lev==2 else .22)*lower)
            if mark:
                k=mark[0]
                c=tint(c,k)if isinstance(k,(int,float))else rgb(k)
            if lev==2:c=tint(c,V(.876,.844,.817))
            n=count(r,y)
            rows.append([])
            a=circle(n)
            # Gentle deviation from wheel centre between foot and lid.
            # Heights are exact for cross-detail contacts.
            for k,(x,z)in enumerate(a):
                w=self.ease*ramp(y,1,13)*max(0.,1.-ramp(t,self.true-.18,self.true))if r else 0.
                phi=k*tau/n
                rad=r+w*self.r*(.00541*sin(phi*2+t*1.291+seed)+.00373*cos(phi*3-.927*t))
                dx=w*self.r*.00421*sin(t*3.51+seed)
                dz=w*self.r*.00327*cos(t*6.82+seed)
                point=V(rad*x+dx,y,-rad*z+dz)*.001
                value=1.+.044*sin(phi*2+t*.91+seed)+.029*cos(phi*4+t*4.6+seed)+.026*sin(phi+t*7.13)
                rows[j].append((point,tint(c,value if r else 1),V(x,0,-z)))
        for j,normal in enumerate(angles):
            def slope(other):
                if not 0<=other<len(angles):return normal
                q=angles[other]
                if abs(normal[1])>.998 or abs(q[1])>.998 or q@normal<.617:return normal
                return unit(q+normal)
            sa,sb=slope(j-1),slope(j+1)
            def emit(band):
                pts=[];cs=[];ns=[];uv=[]
                for side,k,t in band:
                    line=rows[j+side]
                    p,c,v=line[k%len(line)]
                    s=(sa,sb)[side]
                    pts.append(p);cs.append(c)
                    ns.append(v*s[0]+Y*s[1] if len(line)>1 else np.sign(s[1])*Y)
                    if lev<2:uv.append((tile*(seed*.017+circumference*t),-vp[j+side]+seed*.034*tile))
                m.face(pts,cs,uv=uv or None,norm=ns)
            a=len(rows[j]);b=len(rows[j+1]);s=min(a,b)if min(a,b)>1 else max(a,b)
            for k in range(s):
                # One vertex on the axis, or one transition for each
                # short edge. No unwelded T-junctions at a reduction.
                lo=(0,k*a//s,k/s);hi=(1,k*b//s,k/s)
                u=(0,(k+1)*a//s,(k+1)/s);v=(1,(k+1)*b//s,(k+1)/s)
                if a==1:emit([(0,0,(k+.5)/s),v,hi])
                elif b==1:emit([lo,u,(1,0,(k+.5)/s)])
                elif a>b:
                    mid=(0,2*k+1,(k+.5)/s)
                    emit([lo,mid,hi]);emit([mid,v,hi]);emit([mid,u,v])
                elif b>a:
                    mid=(1,2*k+1,(k+.5)/s)
                    emit([lo,mid,hi]);emit([lo,u,mid]);emit([u,v,mid])
                else:emit([lo,u,v,hi])
        return m
def apply(add,series):
    for q in series:
        add(q.key,q.title,q.category,q.tags+' iron glaze stoneware hearth thrown pottery shop ceramic',
            q.about+f' Height {q.h:g} mm. Centre the base on the work surface.',
            lambda q=q:q.build(),(26,22),base=('near','At hand'),states=[
                ('table','Table','Reduced profile with a real hollow and the same seating planes.',lambda q=q:q.build(1)),
                ('distant','Distant','Reduced silhouette and a short return inside the mouth.',lambda q=q:q.build(2))],
            summary='One surface. Shared iron-speckled slip with aligned relief and glaze response. Three levels share the origin and top height.')


MALT=('64412e','ad8863','c9b497','daa875')
FOG=('735342','937f6f','bcaf9a','c5b299')
PEPPER=('573a30','755644','a87350','cb9264')
SLATE=('584436','6e5e54','a09486','a08a73')
RUST=('783f2b','995637','c48250','cc8c56')
# Cast off the lowest ring and parallel inside wall only once it is
# smaller than a half pixel at the intended shelf scale.
COWL=Body('florist-baluster','Baluster for tall flowers',
    'Broad mouth on a narrow scrolled waist. A round reed closes the foot. The waist carries two fine lines of iron.',
    'flowers vase belly jar bell rolled rim olive buff warm',MALT,(
    [(0,5.4),(60,5.4),(61.8,0),(77,0),(80,3),(80,12),(78.4,14,.86),(81.6,17),
     (103,32),(118.6,52.2),(125,76.3),(124.7,97.3),(118.2,119),(102,141),(77.7,157),
     (68.8,166.2),(66.9,174.8),(67.36,177,.74),(66.6,179.4,.88),(68.36,183.5,1.11),
     (70.57,201.4),(78.96,222.87),(90.66,242.9),(97.79,247),(100,250.3,1.07),
     (99.1,254.62),(95,256),(88.6,254.11),(77.57,236.3),(63,202),(59.2,173.61),
     (62.1,162.35),(73.3,150),(96,134.4),(113,111.3),(116.74,78.8),(110.58,56),
     (91,35),(66,21.76),(34,19.96),(0,19.64)],
    [(0,0),(77,0),(81.6,17),(114,45.2),(125,76.3),(119.8,117),(76,158),
     (66.8,174.6,.794),(73.77,212.11),(100,250),(95,256),(88,253),(59.2,177),
     (62.1,162),(111,111),(116.3,73),(94,37),(51,20),(0,19.64)],
    [(0,0),(77,0),(125,63),(119,119),(66,170,.87),(72,212),(100,256),(84,253),(0,137)]))
BALM=Body('balm-store','Store jar with folded collar',
    'A deep rust-coloured jar. The thrown collar turns back on itself over a short fluted neck. A low pad steadies the full belly.',
    'large jar chestnut storage pickles cask urn round umber brown',PEPPER,(
    [(0,8),(72,8),(74,0),(89,0),(95.2,5),(96,12),(95.6,20),
     (115,38),(138,71.25),(151,104.33),(157,144.5),(154.2,176.86),(145.71,202.69),
     (132.31,223.87),(112,242.19),(86.7,256),(68.1,263.7),(62,269.7),
     (62.3,276,.724),(64.3,277.5,1.18),(66,286.89),(69.3,291,.68),(74.67,292.32,.82),
     (77.31,295.19),(76.5,300.4,1.12),(72.6,302),(60.9,301.6),(57.6,298),
     (53.43,276.81),(54.2,265),(61.26,256.1),(101.2,237),(122,220),(139,190),
     (146.46,150.2),(142.2,111.3),(128.4,75.8),(109.1,48.1),(82.1,27.2),(55.1,22.6),(0,22.6)],
    [(0,0),(89,0),(96,19),(132,60),(152,107),(157,144.5),(150,196),
     (122,235),(62,269.7),(66.4,289.3,.78),(77,295),(72.6,302),(58,299),(53.5,262),
     (122,220),(144,173),(144,118),(119.4,60),(76,25),(0,22.6)],
    [(0,0),(96,0),(135,61),(157,131),(146,202),(124,236),(60,267),(76,302),(58,300),(0,222)]),
    polish=.929)
# A generous opening for a ladle or tight bundle of twigs.
PANTRY=Body('round-brewing-pot','Low brewing pot',
    'A deep, nearly spherical brewing pot with a broad level foot and a black line at the rolled rim. Open down to the heel.',
    'crock brew pantry wide mouth tea pot round grey charcoal stone',SLATE,(
    [(0,6.4),(70,6.4),(73.7,0),(89.3,0),(93.9,3.62),(95.1,9.16),
     (116.7,19.15),(135.4,39.88),(144.9,63.51),(147,89.68),(142.85,112.89),
     (131.6,133.1),(109.47,152.02),(84.14,168.71),(78.2,178.98),(78.4,190.5),
     (81.37,199.7),(85.4,202.91,.785),(86.22,205.81,.68),(92.33,208.2,1.08),
     (95.5,212.42),(93.2,216.48),(87.41,218),(82.2,217.34),(74.4,204.99),
     (69.32,188.42),(70.81,171.4),(77.6,161.26),(123.1,127.66),(136.45,99.23),
     (134.7,65.6),(119.1,34),(95,20),(62,16),(0,16)],
    [(0,0),(89.3,0),(116.7,19.15),(142.2,51),(147,89.68),(136,125),(81,170),
     (78.4,190.5),(84,204,.82),(95.5,212.42),(90,218),(82,215),(69.32,188),(71,165),
     (128,122),(136,72),(116.4,33),(70,16),(0,16)],
    [(0,0),(90,0),(136,41),(147,87),(132,133),(76,174),(95,218),(82,214),(0,131)]),polish=.831)
PILOT=42.7
STEP=9.6
LIP=170
POT=Body('pickle-caddy','Stepped pickle caddy',
    'Orchard ash slip on a planed taper. The dark bead below the neck lines up with the narrow return of the matching cover. Clear opening 98 mm.',
    'caddy socket lid pantry roomy grey glazed jar storage ginger',FOG,(
    [(0,4.9),(48,4.9),(49.8,0),(62,0),(65.6,3.9),(68.3,12.3),(80.5,36.68),
     (94.91,74.4),(97,97),(93.4,116.49),(86.41,129.1),(79.12,135.92,.77),
     (79.43,139.1,1.12),(78.51,141.2,.73),(63.11,150.9),(59.92,155.66),
     (59.81,166.81),(58,170),(50.1,170),(49,168.96),(49,151.23),(53,145.3),(74.21,132.73),
     (87.41,112.41),(88.61,86.91),(78.31,54.07),(58.02,17.53),(41.4,13.4),(0,13.4)],
    [(0,0),(62,0),(92.7,63.6),(97,97),(88,127),(79,135.92,.78),(78.51,141.2),
     (60,155),(58,170),(49,170),(49,148),(86,119),(88,80),(59,19),(0,13.4)],
    [(0,0),(62,0),(97,78),(91,126),(60,153),(58,170),(49,170),(49,146),(0,94)]),
    true=.868,polish=.602)
COVER=Body('pickle-cover','Button lid for a pickle caddy',
    'Recessed button and a foot ring that seats in the pickle caddy. Put the base at 160.4 mm in the matching jar or on a flat shelf.',
    'cover lidded jar ginger pantry ash pilot grey knob button',FOG,(
    [(0,6.9),(33.3,6.9),(36,0),(41.5,0),(PILOT,2),(PILOT,STEP),(57.1,STEP),
     (60.41,10.51,.69),(61.6,13.77,1.15),(60.6,16.89),(55.3,19.64),(27.11,23.97),
     (23,25.2,.716),(20.1,29),(20.27,34.8),(23,37.91),(21.41,40.32),(18.64,41),
     (15.8,40.4),(13.69,38.41),(0,38.2)],
    [(0,0),(PILOT,0),(PILOT,STEP),(58,STEP,.75),(61.6,14),(55.3,19.64),(21,25.4),
     (23,38),(19,41),(0,39)],
    [(0,0),(PILOT,0),(PILOT,STEP),(61.6,STEP,.79),(57.5,18),(21,25),(23,41),(0,40)]),
    belt=(20,12,8),ease=0.,polish=.602)
WATER=Body('dew-vial','Little dew vial',
    'A thin cylindrical neck and tiny raised rim on a small seed-shaped water bottle. The opening is 9.8 mm wide.',
    'bud water flower bottle accent seed diffuser vase brown copper red oil',RUST,(
    [(0,3),(17.5,3),(19,0),(24.1,0),(26,2.3),(34.3,7.7),(40.4,17.9),
     (42,27.2),(40.1,38.1),(33,48.12),(24,53.71),(10.57,58.74),(8.9,62.2),
     (8.73,87.2),(10.16,88.7,.838),(10.17,91.2),(9.23,92),(5.63,92),(4.9,90),
     (4.9,60.3),(7.83,55.3),(29,46.9),(36.8,35.04),(36.46,18.31),(29.1,10.2),
     (17.8,6.3),(0,6.3)],
    [(0,0),(25,0),(39,12.61),(42,28.14),(35.1,46.23),(9,60.4),(10.1,92),
     (4.9,92),(4.9,56),(34,43),(37,20),(22,6.9),(0,6.3)],
    [(0,0),(26,0),(42,23),(37,44),(9,61),(10,92),(5,92),(0,83,.56)]),
    belt=(16,10,6),polish=.667)
POTS=(COWL,BALM,PANTRY,POT,COVER,WATER)


# The seating ring just under the rim line is preserved in all three.
# A second bowl rests at exactly +21.30 mm. Align or turn by quadrants.
RISE=21.3
STACK=Body('supper-basin','Stacking supper bowl',
    'A noticeably flat heel under a shallow bowl. The black line is tucked just under the rim. Turn by quarters and raise 21.3 mm to nest another matching bowl.',
    'bowl rice soup dip dish shallow round grey stack kitchen',FOG,(
    [(0,3.91),(36.2,3.91),(37.82,0),(44.04,0),(46.41,2.71),(46.23,5.61),
     (60.96,12.18),(70,19.165),(77.66,27.56),(81.65,36.52),
     (85.633,44.72,.76),(86.71,45.8,.623),(87.41,48.44,1.08),(88,53.1),(86.7,55.3),
     (83.61,56),(81.4,55.6),(79.6,52.9),(77.66,48.86),(74.3,39.36),
     (68.47,30.45),(55.42,20.92),(36.34,13.93),(21.81,12.2),(0,11.96)],
    [(0,0),(44.04,0),(46.23,5.61),(65.51,15.89),(77.66,27.56),(85.633,44.72,.76),
     (88,53.1),(85.1,56),(81.4,55.6),(77.66,48.86),(74.3,39.36),(68.47,30.45),
     (55.42,20.92),(31,13.63),(0,11.96)],
    [(0,0),(44.04,0),(68.3,19.8),(77.66,27.56),(88,56),(81,56),(77.66,48.86),
     (74.3,39.36),(67,30),(32,13.3),(0,11.96)]),ease=0.,category='Kitchen',polish=.698)
WARM=Body('ember-cup','Ember cup',
    'A small, round-sided cup for mulled fruit or rice. Red hot foot and iron rim on a thin grey slip.',
    'tea wine small hand cup bowl round rice fruit',('844a2a','8a725f','baa889','bcb197'),(
    [(0,4.1),(23,4.1),(25,0),(30.4,0),(31.6,1.8),(31.14,4.5,.83),(32.54,7.54),
     (44.17,14.79),(54.2,25.82),(59.74,38.43),(61.58,48.61),(62,56.3),
     (61.7,59.51,'715141'),(60.6,61),(56.9,60.94),(55.3,58.21),(54.41,44.44),
     (49.48,30.38),(42,21.6),(31.7,16.62),(17,12.95),(0,12.8)],
    [(0,0),(30.4,0),(32.54,7.54),(50.3,21.89),(60,38.43),(62,58.4,.736),
     (60,61),(55.91,60.11),(54.41,44.4),(46.72,26.49),(32.4,16.56),(0,12.8)],
    [(0,0),(29,0),(54,22.3),(62,61),(55.91,60.11),(47,27),(0,12.8)]),
    belt=(16,12,8),category='Kitchen',polish=.742)
MIX=Body('kitchen-pan','Straight mixing pan',
    'A deep mixing pan with a flat inside base and a heavy bead under the rim. A pair of fine turning lines show above the foot.',
    'mixing bowl kitchen deep glaze pan bowl cream beige straight dough',('71503a','927762','ad9984','c9b59c'),(
    [(0,5.2),(58,5.2),(62,0),(71,0),(73.8,2.7),(73,8.4),
     (82.16,12.3),(87.41,16.87,.716),(88.42,19.2),(89.41,20.76,.729),
     (93.13,28.52),(95,40.44),(95.12,66.63),(93.2,87.53),(93.4,91.61,.737),
     (97,93.71),(100,96.51),(99.8,99.7),(98,101.2),(90.7,102),(87.23,100.43),
     (85.34,98.61),(87.52,61.36),(85.6,35.74),(81.54,25.92),(72.09,18.87),
     (55.12,15.13),(0,15.13)],
    [(0,0),(71,0),(86.22,15.7,.733),(95,34),(93.2,89),(100,96.51),(97,102),(86.1,101),
     (87.52,61.36),(85.6,35.74),(76,19.81),(55,15.13),(0,15.13)],
    [(0,0),(71,0),(95,29),(93,87),(100,102),(86,101),(79,22),(0,15.13)]),category='Kitchen')
# That broad flat floor also lets the painter plant a tight bunch of brushes.
FLOOR=12.2
QUILL=Body('quill-keeper','Round quill keeper',
    'Round shop pot with a thick foot and a grey-green neck ring. The flat inside floor is 12.2 mm above its base. Open at all three levels.',
    'brush artist pen pencil stand tools kitchen vase holder ceramic round olive',('785643','8b806a','bca693','b7a580'),(
    [(0,6.1),(42.2,6.1),(45,0),(55.1,0),(58.7,3.8),(59.4,7.92),
     (69.1,18.15),(76.27,30.81),(80.46,47.8),(81,60.6),(78,74.19),(70.38,88.13),
     (61.88,96.69),(51.42,104.91),(49.16,109.19),(50.1,113.56,.783),
     (53.88,114.85,.778),(54.27,118),(52.19,120.65),(49.02,121),(43.55,120.88),
     (41.94,118.52),(42.76,104.63),(54.78,93.6),(67.1,80.7),(73.2,66.56),
     (71.1,40.24),(62.3,24.66),(48.7,13.91),(39.55,FLOOR),(0,FLOOR)],
    [(0,0),(55.1,0),(75.56,30.3),(81,60.6),(74.12,84),(49,109.22),(54.27,118),
     (50.32,121),(43.55,120.88),(41.94,118.52),(42.76,104.63),(68,80.2),(71.1,40.24),(39.55,FLOOR),(0,FLOOR)],
    [(0,0),(55.1,0),(81,45.1),(76.11,82.29),(52,121),(41.94,118.52),
     (42.76,104.63),(69,62),(39.55,FLOOR),(0,FLOOR)]),true=.839,polish=.752)
BOWLS=(STACK,WARM,MIX,QUILL)
ALL=(*POTS,*BOWLS)
def make(add):apply(add,ALL)
