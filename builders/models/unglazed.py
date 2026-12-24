"""Dry bodies on the workroom shelves. Real cavities on the table.
The shared slip carries fine ridges. Large turns are in the profiles.
Dish dimensions in mm. The origin is common to all variants.
"""
from metalpress import *
from closework import plane_field,fabric_orm,quantise,normals,stock
from pavers import cloud,ramp
from build import part
from scipy.ndimage import map_coordinates
from shapely.geometry import Polygon

@lru_cache
def fireclay():
    n=256
    y,x=np.mgrid[:n,:n]+.5
    wheel=plane_field(n,244,[(.74,44,2.32),(.46,15,.48),(.58,9,3.5)])
    slip=plane_field(n,573,[(.52,7,12.6),(.72,4.23,7.13),(.31,1.39,1.08)])
    sand=cloud(n,422,[(.726,.33),(.49,.89),(.37,1.84)])
    haze=cloud(n,39,[(.47,7.33),(.518,18.31),(.32,28)])
    t=cloud(n,515,[(.65,31),(.363,18.73),(.067,1.7)])
    g=t+y
    flat=map_coordinates(wheel,[g,x],order=1,mode='grid-wrap')
    scores=1-ramp(abs(np.sin(g*19*pi/n))+.094*sand,.114,.265)
    turn=.72*flat+.459*np.cos(g*54*pi/n)
    grog=ramp(-sand-turn*.177+.091*slip,2.116,2.746)
    iron=ramp(sand-.2*slip+.2*haze,2.578,3.37)
    salt=ramp(slip+.34*turn+.49*sand,1.246,2.747)
    col=rgb('f7e8d8')+(rgb('e6dccf')-rgb('f7e8d8'))*ramp(.63*haze+slip,-.85,1.4)[:,:,None]
    tone=.943+.043*turn+.028*sand+.037*slip-.136*grog-.344*iron+.066*salt-.046*scores+.017*haze
    z=.000162*flat+.000034*sand-.00016*grog+.000073*turn-.000121*scores+.000065*salt
    return quantise(col*tone[:,:,None]),normals(z,pixel=.283/n,sigma=.48),fabric_orm(
        .753+.032*sand+.046*turn-.09*salt,np.clip(1-.17*grog-.06*scores,0,1))

# Each body has a full turning and two edited profiles. The economical
# version uses a shallow throat for the high shelf, and the same foot print.
class Form:
    def __init__(self,key,title,desc,tags,colors,near,counter,shelf):
        self.key=key;self.title=title;self.desc=desc;self.tags=tags
        self.colors=colors
        self.levels=(near,counter,shelf)
        self.r=max(x for x,y in near)
        self.h=max(y for x,y in near)
        for path in self.levels:
            assert Polygon(path).is_valid
            assert max(x for x,y in path)==self.r and max(y for x,y in path)==self.h
    def build(self,level=0):
        dark,dry,light,lip=self.colors
        profile=self.levels[level]
        if level==2:
            shade=Mesh(rough=.804)
        else:
            shade=stock(fireclay(),bool(level),.78)
            shade.ao=.025 if not level else .014
        arc=0
        last=None
        data=[]
        inside=False
        for i,(r,y) in enumerate(profile):
            if last is not None: arc+=np.linalg.norm(V(r,y)-last)
            last=V(r,y)
            v=y/self.h
            ground=blend(dark,dry,min(1.,y/19))
            tone=blend(ground,light,min(1.,max(0.,v*.86+.124*sin(y*.083))))
            if i==0 or i==1:tone=tint(tone,.92)
            if inside:
                d=min(1.,(1.-v)*4.265)
                tone=tint(blend(lip,dark,d),1-.453*d)
            elif y>self.h-4.7:
                tone=blend(tone,lip,min(1.,(4.7+y-self.h)/4.7))
            elif y>self.h-9.72:tone=tint(tone,.895)
            if y==self.h:inside=True
            data.append((r,y,tint(tone,.897 if level==2 else 1),0 if level==2 else -arc/248*shade.tile))
        # Longitudinal seam under the pot, met exactly on each side. Two
        # repeats around the larger bodies to keep the flecks almost square.
        pressing(shade,data,[20,12,8][level],axis=Y,ref=-Z,phase=0,u=None if level==2 else (0,2*shade.tile),crease=.572)
        return shade

round_jar=Form('sienna-jar','Red clay water jar','Broad shoulders narrow into a short neck. A flared rim and a recessed foot.','stoneware water jar orange unglazed earthenware vase red terracotta',
    ('9d5736','c87240','df975c','f2b875'),
    [(0,3.67),(40,3.67),(42,0),(49,0),(51,1.81),(51.1,6.35),(49.7,9.12),
      (59.85,23.4),(72.83,43.6),(80.92,62.16),(84,80.25),(83.5,92.87),(79,108.1),(71.4,121.6),
      (60.8,134.6),(52.21,143.19),(47.1,151.8),(46,160.46),(48,167.3),
      (56.4,179.2),(62.73,182.43),(64.3,185.9),(63.16,188.8),(60.1,190),(57,189.7),
      (54.38,188.6),(52.11,185.57),(43.3,171.21),(39.25,162),(40.36,150.16),
      (45.13,140.25),(55.82,129.54),(66.4,116.77),(73.3,103.8),(77,88.66),
      (76.1,69.48),(69.7,51.9),(60.44,34.69),(45.62,15.56),(36.68,12.8),(0,11.42)],
    [(0,0),(50,0),(51,9.4),(72.4,43.1),(84,76.3),(81,103),(67,129),(46,152),
     (48,168),(64,185),(61,190),(55,190),(39,161),(40,149),(59,126),(76,98),(76,69),(46,14),(0,11.42)],
    [(0,0),(50,0),(84,65),(80,109),(44,151),(62,190),(0,166)])
buff_jar=Form('buff-jar','Cream slip storage jar','An egg-shaped profile with a turned collar, streaked with pale slip.','stoneware storage vessel white clay ceramic container rounded slip china studio',
    ('b88d67','e6cdac','f6e3c4','ffe3be'),
    [(0,3.3),(45,3.3),(46.42,0),(53.82,0),(54.58,2.4),(54,6.14),(57.3,9.27),
     (68.7,28.2),(77.58,52.6),(82.32,77.22),(84,101.7),(82.7,118.92),(77.3,137.64),
     (66.75,151.37),(54.8,160.93),(49.67,166.1),(49.25,174.5),
     (54.45,184.28),(60.2,187.1),(61.8,189),(61.72,191.52),(60.91,192.73),(59.73,193.76),
     (61.75,195),(62,199.78),(60.75,202.34),(58.63,203),(54.82,202.8),
     (53.28,201.53),(53,193.2),(48.28,186.48),(42.18,176),(42.53,163.3),(48.3,156.42),
     (62.37,146),(70.61,134.22),(75.4,118.17),(77,98.35),(74.1,63.13),
     (64.45,33.6),(51.2,13.44),(45.7,11.72),(0,11.21)],
    [(0,0),(54,0),(57,9),(77.5,51),(84,104),(78.1,135),(65,153.6),(49,165),(50,177),
     (62,191),(62,201),(59,203),(54,203),(42.7,175),(43,161),(69,137),(77,108),(71,51),(51,13),(0,11.21)],
    [(0,0),(54,0),(80,57),(84,120),(49,168),(62,203),(0,177)])
onion=Form('onion-bottle','Onion bottle','Low round belly and a long throat, finished with a thumb-rolled bead.','bottle water neck long flower vase ceramic narrow stoneware clay brown round bulb flask',
    ('6a4231','90583b','bb7851','d89469'),
    [(0,3),(30,3),(31,0),(37,0),(39,2.7),(38.21,6.12),(40,8.12),(55,21.31),
     (62.84,33.79),(67.2,47.62),(68,60.86),(65.47,75.12),(57.14,89.31),(41,106.34),(28,121.36),
     (21.2,134.38),(18.67,147.43),(17.2,181.04),(18.32,198.15),
     (22.95,204.85),(25.24,206.55),(26.5,209.24),(25.5,212.34),(23.67,214.1),(21.72,215),
     (17.36,214.65),(15.56,212.88),(12.51,199.81),(11.52,180.4),(13,145.93),(15.84,132),
     (23,118),(37,102),(55,82),(60,70),(61.6,49),(54,28),(37,12),(29,10),(0,10)],
    [(0,0),(38,0),(39,7),(60,27),(68,55),(63,80),(21,131),(17,187),
      (18,200),(26,207),(24,215),(17,215),(12,194),(14,131),(58,78),(60,43),(37,11),(0,10)],
    [(0,0),(38,0),(68,49),(63,82),(18,140),(19,199),(26,215),(0,196)])
wide_pot=Form('turned-crock','Wide ochre crock','A low open mouth, flat clay bead and broad bottom. Space for utensils or a small plant.','crock biscuit clay brown yellow earth low container cup open utensil kitchen plant pot',
    ('995c36','c98e4d','edb975','fed188'),
    [(0,2.7),(44,2.7),(48,0),(56,0),(57,2.4),(57.23,6.93),(60,11.81),(67.26,23.95),(71.24,42.17),
     (72,58.21),(71.8,82.09),(70.4,94.25),(68.23,105.38),(69.73,110.21),(73.17,113.51),
     (75,117.11),(75,121.35),(73.89,124.33),(71.98,125),(66,124.72),(64,123),
     (62.47,105.88),(64.61,85.89),(65.54,65.47),(63.85,37.25),(59.06,22.83),(52.19,12.91),(43,11.2),(0,10.52)],
    [(0,0),(56,0),(70,33),(72,75),(68,106),(75,116),(75,123),(71,125),(64,124),
     (62,106),(66,65),(61,26),(49,11),(0,10.52)],
    [(0,0),(55,0),(73,48),(69,106),(75,125),(64,124),(0,89)])
FORMS=(round_jar,buff_jar,onion,wide_pot)
def make(add):
    for form in FORMS:
        add(form.key,form.title,'Containers',form.tags+' pottery fired clay pot throwing wheel',
            form.desc+f' {form.h:g} mm tall. Centre of the foot at zero.',
            lambda f=form:f.build(),(38,19),
            states=[('table','Table','Open interior. Reduced profile with a shared slip texture.',lambda f=form:f.build(1)),
                    ('distant','Distant','Eight sides and a shallow throat for high shelves.',lambda f=form:f.build(2))],
            summary='One indexed surface. Four shapes share an iron-speckled clay with ridges from a turning wheel. Use the table state at arm’s length and the distant state for shelves.')
