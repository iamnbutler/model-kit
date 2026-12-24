"""Single-draw silhouettes for repeated shop fittings. Read the 76
real placements from the pantry display recipe. The closest substitute
keeps every pot in the round, followed by a shallow layer on the back,
and finally a full colour return with four pots above the crown. There
are no shadow, camera, probe or lighting inputs to any colour lookup."""
from porch_colour import Plane,crop,display,normal,Pixels
from mesh import *
from build import KIT
from pinrack import LEVELS,THICK,DEPTHS,W,STILE,BACK,POST,TOP
from dataclasses import dataclass
from functools import cached_property
NAME='shop-dresser'
SRC='lb-pantry-display'
def placed_items(key=SRC):
    return json.loads((KIT/'recipes'/key/'recipe.json').read_bytes())['parts']

@dataclass
class Item:
    parts:list
    @property
    def key(self):return self.parts[0]['id'][3:]
    @property
    def at(self):return np.array(self.parts[0].get('translation',[0.,0.,0.]))
    @cached_property
    def models(self):return [Plane(p)for p in self.parts]
    @cached_property
    def geometry(self):return np.vstack([q.t.reshape(-1,3)for q in self.models])
    @cached_property
    def width(self):
        p=self.models[0].t.reshape(-1,3)-self.at
        return np.linalg.norm(p[:,[0,2]],axis=1).max()
    @cached_property
    def body(self):return (max(v for v in self.models[0].t[:,:,1].ravel())-self.at[1])
    @cached_property
    def height(self):return self.geometry[:,1].max()-self.at[1]
    @cached_property
    def mean(self):
        m=self.models[0]
        a,b,c=m.t.transpose(1,0,2)
        n=np.cross(b-a,c-a)
        # Area weighted mean of the outward faces between the heel and lip.
        weight=np.clip(np.einsum('ij,ij->i',n,(a+b+c)/3-self.at),0,None)
        x=np.average(m.c.mean(1),weights=weight,axis=0)
        if m.tex is not None:x=x*m.tex[:,:,:3].mean((0,1))
        return display(x)
    def bake(self,l):
        if self.key in ('pin-rack','rubbed-ledge','ware-step')or self.at[1]>2.1:return False
        if l==0:return False
        if l==2:return not self.wing
        return self.at[2]<.303 and abs(self.at[0])<.64
    @cached_property
    def wing(self):
        x,y,z=self.at
        if y>2.1:return False
        return (abs(x)>.57 and self.height>.158 or (x>.74 and self.key=='kitchen-pan')or (x<-.60 and self.key=='kitchen-pan'))
@lru_cache
def items():
    rows=placed_items()
    assert len(rows)==76
    a=[]
    for q in rows:
        name=q['id'][3:]
        if name in ('pickle-cover','sable-mop','sable-point'):
            a[-1].parts.append(q)
        elif name=='supper-basin'and a[-1].key==name and np.array_equal(a[-1].at[[0,2]],np.array(q['translation'])[[0,2]]):
            a[-1].parts.append(q)
        else:a.append(Item([q]))
    assert len(a)==56
    return a
# A quiet page behind the shelves. Four-pixel guard band round each edge
# and a clean white patch for vertex-coloured posts and pottery.
def page(l):
    if not l:return None
    atlas=np.ones((128,128,3),'u1')*255
    atlas[:]=[86,60,44]
    aa=3
    back=Plane(items()[0].parts[0],lambda a:a[:,:,2].max(1)<BACK+.0001)
    for i in range(5):
        y0=LEVELS[i]
        y1=LEVELS[i+1]-THICK[i+1]
        models=[q for v in items()if v.bake(l)and y0<v.at[1]<y1 for q in v.models]
        if not models:continue
        # Select only the actual back boards, keeping the other shelves
        # and the rails out of the colour projection.
        start=V(-W,y1,.785)
        # Orthogonal albedo. A mild slope term retains rolled rims.
        pix,mask=crop([back,*models],start,X*(W*2),-Y*(y1-y0),Z,114,19,aa=aa,soften=.235)
        grid=display(pix)
        x,y=13,4+24*i
        atlas[y-2:y+21,x-2:x+115]=np.pad(grid,((2,2),(2,1),(0,0)),mode='edge')
    atlas[:12,:11]=255
    return Pixels(Image.fromarray(atlas).quantize(150,dither=Image.Dither.NONE))
# Reduced radial paths. Flaring, rolling, rising or in-turning silhouettes.
# x=radius, y=height. Each profile is rescaled by the fitted glTF bounds.
SHAPES={
 'florist-baluster':[(.60,0),(1,.295),(.89,.504),(.52,.651),(.76,1)],
 'trumpet-jar':[(.61,0),(1,.33),(.55,.67),(.856,1)],
 'round-brewing-pot':[(.61,0),(1,.316),(.93,.586),(.51,.798),(.63,1)],
 'pickle-caddy':[(.655,0),(1,.476),(.93,.658),(.538,.859),(.283,1)],
 'balm-store':[(.56,0),(.91,.217),(1,.503),(.83,.762),(.395,.89),(.486,1)],
 'chestnut-urn':[(.56,0),(1,.457),(.89,.748),(.414,.89),(.49,1)],
 'buff-jar':[(.7,0),(1,.5),(.54,.856),(.59,1)],
 'onion-bottle':[(.67,0),(1,.23),(.94,.412),(.268,.677),(.264,1)],
 'dew-vial':[(.59,0),(1,.288),(.92,.49),(.217,.652),(.219,1)],
 'ember-cup':[(.49,0),(.89,.421),(1,1)],
 'supper-basin':[(.51,0),(.9,.555),(1,1)],
 'quill-keeper':[(.66,0),(1,.426),(.88,.72),(.641,1)],
 'ash-brush-pot':[(.63,0),(1,.452),(.63,1)],
 'turned-crock':[(.77,0),(1,.508),(.94,1)],
 'kitchen-pan':[(.726,0),(.97,.31),(1,1)]}
BASIN=('supper-basin','ember-cup','turned-crock','kitchen-pan')
WOOD='503420'
LIGHT='755034'
SHADE='2d1a10'
DARK='43291a'
def rim(item,l):
    name=item.key
    profile=list(SHAPES[name])
    if len(item.parts)>1 and name=='supper-basin':
        profile=[(.5,0),(.929,.25),(1,1)]
    if len(item.parts)==1 and name=='pickle-caddy':profile=[(.69,0),(1,.559),(.55,1)]
    if l==1 and item.at[1]>2.1:return profile
    if l and name in BASIN:profile=[profile[0],(1.,1.)]
    elif l and len(profile)>3 and name not in ['florist-baluster','onion-bottle','dew-vial']:
        profile=[profile[0],max(profile),profile[-1]]
    elif l and len(profile)>4:profile.pop(2)
    return profile
def turn(m,o,r,h,col,path,n,cup=False,cheap=False,phase=0.):
    v=circle(n,phase)@V([1,0,0],[0,0,-1])
    turns=[o+r*a*v+Y*h*b for a,b in path]
    shades=[tint(col,.71 if i==0 else (1.135 if i==len(path)-1 else 1.031))for i in range(len(path))]
    tangent=[]
    for i,((a,b),(c,d)) in enumerate(zip(path,path[1:])):
        slope=unit(V((d-b)*h,(a-c)*r))
        tangent.append(v*slope[0]+Y*slope[1])
    for i,(lo,hi)in enumerate(zip(turns,turns[1:])):
        a,b=shades[i],shades[i+1]
        n0=normal(tangent[max(0,i-1)]+tangent[i])
        n1=normal(tangent[min(len(tangent)-1,i+1)]+tangent[i])
        for j in range(n):
            k=(j+1)%n
            m.face([lo[j],lo[k],hi[k],hi[j]],[a,a,b,b],norm=[n0[j],n0[k],n1[k],n1[j]])
    # The dark mouth reads at the top of the crown and along the counter.
    if cup and not cheap and path[-1][0]*r>.069 and len(path)<=3:
        a=turns[-1];b=o+Y*h+v*r*path[-1][0]*.833
        lip=tint(col,1.187)
        for j in range(n):
            k=(j+1)%n
            m.face([a[j],a[k],b[k],b[j]],lip,Y)
        m.face(b,tint(col,.582),Y)
    else:m.face(turns[-1],tint(col,.63 if cup else .864),Y)
def pot(m,item,l):
    x,y,z=item.at
    w=item.width
    h=item.body if item.key=='quill-keeper'else item.height
    isTall=w>.115
    n=([6 if w>.073 else 5,5 if isTall else 4,4][l])
    n+=int(l==0 and y>2.1)
    phase=(.654 if n==4 else .138)
    path=rim(item,l)
    if l==2 and item.wing:
        # Three swept sides and a cap. The long chord faces the aisle
        # to keep useful depth along the short end of the case.
        path=[(path[0][0],0.),(min(1.,path[-1][0]*.476+.49),1.)]
        n=3;phase=0. if x>0 else pi
    cap=item.key=='pickle-caddy'and len(item.parts)>1
    turn(m,item.at,w,h,item.mean,path,n,not cap and (item.key in BASIN or path[-1][0]>.38),bool(l),phase)
    if len(item.parts)>1 and item.key=='quill-keeper':
        base=item.at+Y*h
        for j in range(5 if not l else 3):
            phi=j*2.381
            axis=V(cos(phi),0.,-sin(phi))
            heel=base+axis*.02386
            toe=base+axis*(.039+.011*cos(j*2.1))+Y*(item.height-h)*(.927+.073*cos(j*1.87))
            d=np.cross(axis,Y)*(.0074 if not l else .0106)
            # Folded strips give the bunch depth from the side.
            for t in (-1,1):
                g=axis*.006
                m.face([heel,heel+d*t+.003*axis,toe+d*t+g+.003*axis,toe+g],['603627','70402b','b18454','553427'],axis)
def shelf(m,l,a,b,depth,w,stamp=0):
    # One double-sided work surface, a return at the lip and two ends.
    top=[V(x,b,z)for x,z in ((-w,BACK),(-w,depth),(w,depth),(w,BACK))]
    low=[v-Y*(b-a)for v in top]
    m.face(top,[DARK,LIGHT,LIGHT,DARK],Y)
    if l!=2 or stamp in (0,1,5):m.face(low,SHADE,-Y)
    m.face([top[1],top[2],low[2],low[1]],['845d3b','805737',WOOD,WOOD],Z)
    if not l or stamp in (0,1,5):
        for i,s in [(0,-1),(2,1)]:m.face([top[i],top[i+1],low[i+1],low[i]],WOOD,X*s)
def furniture(m,l):
    # Posts stay three-dimensional. Retain space between each pair.
    for s in (-1,1):
        x=s*(W+.5*POST)
        for i,z in enumerate((BACK+POST*.5,STILE)):
            m.box(V(x,TOP*.5,z),V(POST,TOP,POST),DARK if not i else WOOD,
                skip='Y'+('z'if not i else '')+('X'if l==2 and s<0 else 'x'if l==2 else ''))
        for i in ([0,1,3,5]if l==0 else [0,5]):
            y=min(LEVELS[i],TOP)
            m.face([V(x,y-h,d)for h,d in [(0,BACK+POST),(.076,BACK+POST),(.076,STILE-POST*.5),(0,STILE-POST*.5)]],DARK,X*s)
    for i,(y,t,d)in enumerate(zip(LEVELS,THICK,DEPTHS)):
        shelf(m,l,y-t,y,d,W+POST+.02 if i==5 else W,i)
    lower=LEVELS[0]-THICK[0]
    for i in (range(5)if l else [0]):
        lo=LEVELS[i]if l else lower
        hi=LEVELS[i+1]-THICK[i+1]if l else TOP
        uv=uvbox(13,4+i*24,114,19)if l else None
        m.face([V(x,y,BACK)for x,y in [(-W,lo),(W,lo),(W,hi),(-W,hi)]],'ffffff' if l else SHADE,Z,uv)
    # Rear carcass spans the entire height. The inside back is omitted
    # from the ends and other walls to avoid any coincident faces.
    m.box(V(0,(TOP+lower)/2,BACK*.5),V(2*(W+POST),TOP-lower,BACK),DARK,skip='Zy')
def step(m,item,l):
    lo=item.geometry.min(0);hi=item.geometry.max(0)
    if l>1 and item.key=='rubbed-ledge' and item.at[1]>.3:return
    if item.key=='ware-step':
        for s in (-1,1):
            a=item.at+V(s*.373,.036,.198)
            m.box(a,V(.038,.072,.357),DARK,skip='yY')
        lo=lo+Y*.072
    m.box(.5*(lo+hi),hi-lo,WOOD,skip='zy'+('Xx'if l==2 else''))
def display_rack(l=0):
    m=Mesh(rough=.723,paint=page(l),both=True)
    furniture(m,l)
    for item in items()[1:]:
        if item.key in ('ware-step','rubbed-ledge'):step(m,item,l)
        elif not item.bake(l):pot(m,item,l)
    return m
def make(add):
    add(NAME,'Distant stoneware dresser','Furniture','shelf office kitchen crockery pottery display craft shop furniture background store distant proxy',
        'Single-piece substitute for the full pantry display. Place its back at the same floor mark. Switch to the 76 editable parts before a visitor reaches for a tool.',
        display_rack,(21,17),base=('window','Window'),states=[
            ('street','Street','Three-dimensional foreground, quieter back row.',lambda:display_rack(1)),
            ('lane','Lane','The crown, shelves, posts and sides keep their depth. Stock below the crown shares one 128 pixel page.',lambda:display_rack(2))],
        summary='One opaque draw. No light, shadows or views in the colour sheet. Three cuts preserve the crown, foot and side openings.')
