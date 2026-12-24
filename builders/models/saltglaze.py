"""Pieces fired high in a salt kiln. Crazing stays very fine at the neck,
the foot is bare, and the rim looks worn where slip has thinned. Heights
in mm. The working profiles have a complete inner return. Shoulder forms
save an entire row of triangles with each profile station we can remove.
"""
from unglazed import Form
from mesh import *
from metalpress import pressing
from closework import plane_field,fabric_orm,quantise,normals,stock,cloud,ramp
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

@lru_cache(None)
def salt():
    n=256
    g=np.random.default_rng(4117)
    y,x=np.mgrid[:n,:n]+.5
    # A fine crackle in translucent slip, broken by grit and boiling salt.
    silt=cloud(n,775,[(.428,.13),(.74,.914),(.51,2.6),(.197,10)])
    haze=cloud(n,352,[(.52,12),(.42,5.5),(.464,2.3),(.18,.57)])
    melt=plane_field(n,682,[(.44,8.96,12.78),(.29,4,8.3),(.5,.75,.82),(.21,1.,1.73)])
    throwing=plane_field(n,213,[(.79,45,.59),(.28,70,6.143),(.475,12,1.)])
    drag=plane_field(n,391,[(.94,.63,5.61),(.28,4.5,11.92),(.512,1.02,1.31)])
    grit=cloud(n,781,[(.69,.27),(.577,.695),(.46,1.2)])
    g1=.42*cloud(n,504,[(1.,1.57),(.884,8.82)])
    g2=.54*cloud(n,69,[(1.,1.17),(.671,5.94)])
    centres=g.uniform(0,n,(127,2))
    points=np.stack([(x+g1)%n,(y+g2)%n],-1)
    dist,_=cKDTree(centres,boxsize=n).query(points,k=2)
    line=1-ramp(np.diff(dist,axis=2)[:,:,0],.047,1.08)
    line*=ramp(.39*grit+.61*haze+.54*melt,-1,.723)
    rings=map_coordinates(throwing,[y+g1,x+g2],order=1,mode='grid-wrap')
    pool=ramp(.778*haze+.489*melt+.27*silt,-1.347,.743)
    b=ramp(.863*grit+.517*silt,2.416,2.88)
    dry=ramp(.733*melt+.547*haze+.5*grit+.237*drag,.88,1.982)
    glaze=rgb('dfc6ad')+(rgb('e9e8de')-rgb('dfc6ad'))*pool[:,:,None]
    tone=1+.039*silt-.05*haze-.089*line+.047*grit+.03*drag+.033*rings+.03*melt+.082*dry-.54*b
    z=.000057*rings+.000036*silt+.000049*pool+.000038*grit-.000176*b-.000024*line+.00006*dry
    rough=.433+.085*grit-.022*silt-.018*drag-.074*pool+.063*rings+.24*dry+.083*line
    return quantise(glaze*tone[:,:,None]),normals(z,.219/n,sigma=.437),fabric_orm(
        np.clip(rough,.213,.831),1-.127*b-.024*line)
class Crockery(Form):
    def build(self,level=0):
        dark,body,light,rim=self.colors
        p=self.levels[level]
        m=stock(salt(),bool(level),.421) if level<2 else Mesh(rough=.529)
        m.ao=[.025,.017,.009][level]
        rows=[]
        sweep=0.
        peak=next(j for j,(r,y) in enumerate(p) if y==self.h)
        for j,(r,y) in enumerate(p):
            a=np.clip(y/self.h,0,1)
            if j:
                pr,h=p[j-1]
                sweep+=np.hypot(pr-r,h-y)
            if j<=peak:
                c=blend(dark,body,float(ramp(y,5.,15.)))
                c=blend(c,light,.474*a+.157*ramp(r/self.r,.82,1.))
                c=blend(c,rim,ramp(y,self.h-3.59,self.h))
                c=tint(c,1.-.156*np.exp(-((self.h-8.1-y)/2.861)**2))
            else:
                # Warm slip at the upper turn, darker only in the throat.
                deep=ramp(1-a,0.,min(.593,.6*self.r/self.h))
                c=blend(rim,body,deep)
                c=tint(c,1.-(.371 if level==2 else .18)*deep)
            if level==2:c=tint(c,V(.893,.836,.783)*(.582 if j==len(p)-1 else 1.))
            rows.append((r,y,c,-sweep*m.tile/219. if level<2 else 0))
        n=([20,12,8] if self.r>97 else [20,12,8])[level]
        turns=round(self.r*tau*.8/219.)
        pressing(m,rows,n,axis=Y,ref=-Z,u=(0,m.tile*turns) if level<2 else None,crease=.676)
        return m

# A pot small enough to close around a bunch of sables. The floor inside
# is flat over the first 24 mm so the rounded ends can rest against it.
HANDLE=Crockery('ash-brush-pot','Ash glaze brush jar',
    'A small grey-green globe, with a rolled lip and an open 58 mm mouth. The base inside is flat and 8.5 mm above the foot.',
    'brush pot round artist ink container grey ash globe tools',
    ('a57153','bea687','d5c8a9','dec7ae'),
    [(0,3.2),(26,3.2),(28,0),(33.3,0),(35,1.7),(35.6,4.9),(38.3,7.19),
     (45.8,14.5),(51.5,24.5),(54.68,37.6),(55,45.26),(52.93,57.2),(47.87,68.9),
     (41.37,76.57),(35.89,80.54),(34.75,83.58),(35.81,86.15),(37.46,86.63),
     (38.16,88.12),(37.58,89.48),(35.76,90),(31.51,89.52),(29.86,87.57),
     (29.11,82.84),(30.38,78.77),(37.81,72.64),(44.17,64.02),(48.54,52.1),
     (49.,39.63),(46.77,28.86),(41.64,19.74),(31.2,10.56),(24.,8.5),(0,8.5)],
    [(0,0),(33.3,0),(48.3,16.6),(55,35.6),(53.74,55.9),(46.1,71.1),(34.75,83.58),
     (38.16,88.12),(35.76,90),(30.4,89.48),(29.11,82.84),(44.17,64.02),(49,39.63),(43,19.74),(24,8.5),(0,8.5)],
    [(0,0),(33.3,0),(51,15.26),(55,46.2),(46.1,71.1),(35.76,90),(30.4,89.48),(0,63)])
LOTUS=Crockery('trumpet-jar','Flared flower jar',
    'Wide shouldered, with a splayed, bell-like throat and a thick lip. Salt falls in pale freckles over olive slip.',
    'trumpet vase urn flower splay olive broad stoneware',
    ('986344','ac8457','ddbe88','f2ca86'),
    [(0,4.8),(57,4.8),(61,0),(72,0),(74.11,2.1),(74,9.4),(72.9,11.2),(74,15.24),
     (94.36,32.46),(110,56.11),(115,71.6),(116,88.2),(111,107.5),(99.44,125.3),
     (82.16,140.25),(66,148.9),(62.43,154.8),(61.23,163.5),(64.4,176.58),
     (72.92,195.34),(84.17,214.45),(90.2,222.07),(95.56,224.9),(96.84,228.2),(94.21,231.48),
     (89.76,232),(86.4,229.27),(74,210.9),(62,188.6),(54.44,169.71),(53.25,155.62),
     (57.08,146.78),(65.44,141.42),(85.52,129.26),(102.31,107.9),(107.06,85.16),(104.8,65.93),
     (95.81,48.54),(75.5,27.81),(57.36,19.28),(43.3,16.92),(0,16.94)],
    [(0,0),(73,0),(74,15.24),(98,36),(116,70.6),(114,100),(99.44,126),(65.53,151),
     (62,164),(72.92,195.34),(91,222),(96,228),(91,232),(84,228),(55,171),(54,151),
     (85.52,129),(107.,94),(103.,58),(69,22),(0,16.94)],
    [(0,0),(73,0),(106,43),(116,88),(97,126),(57,155),(68,191),(96,232),(84,230),(0,135)])
JAR=Crockery('chestnut-urn','Chestnut storage urn',
    'A tall storage urn with a short straight collar. Rust-red slip, incised double ring and bare foot.',
    'large vessel red brown urn jar storage flared shoulder',
    ('8d4f35','a54f26','d57c4d','da9256'),
    [(0,5),(71,5),(76,0),(89.4,0),(94.2,3.4),(94.1,9.65),(91.7,14),(93.75,20.6),
     (111.94,38.6),(132,65.6),(151,103.74),(160.42,139.85),(163,174.75),(159.19,202.8),
     (148.81,232.3),(133.6,253.7),(117.28,269.3),(96.88,282.1),(75.42,292.6),
     (70.62,300.44),(70.28,304),(68.7,305.64),(70.2,307.22),(70.69,320.14),
     (69.13,321.9),(70.86,323.45),(77.5,325.21),(80.42,329.48),(80.77,332.2),
     (78.31,336.08),(74.82,337),(66,336.8),(62.7,334.9),(61.84,331.5),(60,300.7),(65.,287.7),
     (110.69,262.71),(135.7,232.23),(148,204.35),(152.6,166.94),(147.3,121.16),
     (131.1,79.88),(110.2,51.72),(88.4,30.67),(67,22),(0,20.86)],
    [(0,0),(91,0),(93,20.6),(132,65.6),(156,116.9),(163,172.9),(159,203),
     (141,244),(109,276),(70,298),(70.86,323.45),(80.39,328),(75,337),(63,336),
     (61,296),(131.04,242),(152,181),(148,126),(115.,49),(80,26),(0,20.86)],
    [(0,0),(91,0),(142,73),(163,152),(153,223),(124,266),(66,295),(79,337),(0,288)])
EARTH=Crockery('barley-bowl','Barley bowl',
    'A small mixing bowl with a soft, rounded foot. Russet flecks on a golden slip. Nest another of the same size inside. Use 23.6729 mm between matching feet with their facets aligned.',
    'mixing bowl yellow honey cereal round serving small fruit',
    ('a36032','ba8754','e1b678','eac68c'),
    [(0,4),(33.4,4),(34.83,0),(42.,0),(43.8,1.6),(43.83,4.06),(44.94,4.91),(55.2,8.87),
     (65.95,15.22),(74.1,23.74),(81,35.7),(85.52,48.3),(88,60.28),(87.83,62.91),(86,64),
     (83.33,63.89),(82.,62.16),(81.,55.5),(76.37,40.9),(69.22,28.11),(58.41,18.97),
     (47.73,14.28),(36.2,11.94),(19.7,10.63),(0,10.6)],
    [(0,0),(42,0),(45,4.9),(65.95,15.22),(78,28.97),(81,35.7),(85.52,48.3),(88,61.5),(86,64),(82.,62.16),(76.37,40.9),
     (69.22,28.11),(54,16.77),(29,10.6),(0,10.6)],
    [(0,0),(44,0),(73,20),(81,35.7),(85.52,48.3),(88,64),(82,62.16),(72.6,29.32),(0,10.6)])
KILN=[HANDLE,LOTUS,JAR,EARTH]
def make(add):
    for form in KILN:
        add(form.key,form.title,'Containers' if form!=EARTH else 'Kitchen',
          form.tags+' ceramic clay pottery thrown salt glaze craft shop',
          form.desc+f' {form.h:g} mm tall. Origin centred on the foot.',
          lambda f=form:f.build(),(28,23),base=('near','At hand'),states=[
             ('table','Table','Open profile and reduced fleck pattern.',lambda f=form:f.build(1)),
             ('distant','Distant','Small silhouette and simple colour for a room. Use the full profile to fill the jar.',lambda f=form:f.build(2))],
          summary='One continuous shell. Original shared salt-glaze tile with relief, crackle and roughness. No baked highlights.')
