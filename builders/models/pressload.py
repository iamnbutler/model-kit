"""The five levels in Dry pots on shelves, in one opaque draw.

Keep all twenty-four turned bodies and the recess under the counter.
Switch to a stepped, painted back near the far end of the street. All
three use the original centre of the back at floor level. The camera
may circle the press. No transparent surfaces or camera-facing planes.
"""
from shop_distance import placed_items
from porch_colour import crop,display,Pixels,normal,Plane
from mesh import Mesh,V,X,Y,Z,unit,tint,uvbox,circle
from dataclasses import dataclass
from functools import cached_property,lru_cache
from PIL import Image
import numpy as np
NAME='drying-press'
SOURCE='lb-clay-stock'
BACK=.021
HEIGHT=2.043
COUNTER=.765
STEP=.246
THICK=.022
TIERS=np.round(COUNTER+STEP*np.arange(5),6)
TOP=1.995
DARK='502b1c'
BEAM='4b281a'
EDGE='a56539'
WARM='92522d'
METAL='ce994d'
PAPER='ffffff'
@lru_cache(None)
def clay():
    q=placed_items(SOURCE)
    assert len(q)==25 and q[0]==dict(id='lb-pot-press')
    return tuple(q)
@dataclass
class Load:
    rows:tuple
    @cached_property
    def models(self):return [Plane(q)for q in self.rows]
    @cached_property
    def levels(self):
        a=np.array([q['translation']for q in self.rows[1:]],float)
        return np.abs(a[:,1,None]-TIERS).argmin(1)
    @cached_property
    def items(self):
        pieces=[]
        for q,m,j in zip(self.rows[1:],self.models[1:],self.levels):
            p=np.array(q['translation'])
            v=m.t.reshape(-1,3)
            assert abs(TIERS[j]-v[:,1].min())<.000008
            o=V(p[0],TIERS[j],p[2])
            d=v-o
            h=d[:,1].max()
            r=np.linalg.norm(d[:,[0,2]],axis=1).max()
            pieces.append((q['id'][3:],j,m,o,h,r))
        return pieces
    def __call__(self,j):return [item for item in self.items if item[1]==j]
@lru_cache(None)
def original():return Load(clay())
class Sheet:
    def __init__(self,load,l):
        # A warm edge on each field remains in the sampled albedo.
        # One shared white texel region carries all the vertex colours.
        size=256 if l==0 else 128
        height=256 if l==2 else size
        self.uv={}
        field=np.full((height,size,3),255.,float)
        base=load.models[0]
        def panel(key,models,x,y,w,h,lo,hi,z,a,b,amount=.0,aa=3):
            image,alpha=crop(models,V(a,hi,z),X*(b-a),-Y*(hi-lo),Z,w,h,aa=aa,soften=amount)
            ink=display(image)
            self.uv[key]=uvbox(x+.41,y+.41,w-.82,h-.82)
            # Four full pixels beyond the mapped rectangle for mipmaps.
            field[y-4:y+h+4,x-4:x+w+4]=np.pad(ink,((4,4),(4,4),(0,0)),mode='edge')
        width=size-12
        high=round(width*.577)
        panel('doors',[base],6,17,width,high,.051,.726,.518,-.586,.586,.276)
        if l==2:
            # Keep the front nosing and upper lip out of the colour.
            # Both have their own shapes at this distance.
            boards=Plane(dict(id='lb-pot-press'),
                         lambda p:p[:,:,2].max(1)<.022)
            # Project each course on its own. No painted rim sits
            # behind a wooden edge or on a different shelf.
            for j,lo in enumerate(TIERS):
                hi=lo+STEP-(.001 if j==4 else THICK)
                rows=[boards,*[v[2]for v in load(j)]]
                panel(j,rows,6,94+32*j,116,23,lo+.0007,hi,.523,-.534,.534,.473,aa=4)
        else:
            # Shallow plank joints on the inside of a single bay.
            panel('planks',[base],6,27+high,width,round(width*.193),.766,.975,.23,-.533,.533,.114)
        if not l:
            # Pack end grain into the unused strip below the shelves.
            # Put the long grain along the width to retain the joints
            # where a peg crosses the outside of each upright.
            def strip(label,x,w,at,u,v,n):
                y=225;h=26
                c,_=crop([base],at,u,v,n,w,h,aa=4)
                field[y-4:y+h+4,x-4:x+w+4]=np.pad(display(c),((4,4),(4,4),(0,0)),mode='edge')
                self.uv[label]=uvbox(x+.43,y+.43,w-.86,h-.86)
            strip('case',6,101,V(.659,COUNTER,.0036),1.23*Y,.349*Z,X)
            strip('base',116,45,V(.659,.051,.0002),.676*Y,.409*Z,X)
            strip('top',170,79,V(-.606,2.071,.0011),1.212*X,.386*Z,Y)
        self.image=Image.fromarray(field.clip(0.,255.).astype('u1')).quantize(183 if not l else 95,dither=Image.Dither.NONE)
        assert self.image.convert('RGB').getpixel((6,6))==(255,255,255)
        self.paint=Pixels(self.image)
        self.l=l
    def __getitem__(self,key):return self.uv[key]
def front(m,z,a,b,lo,hi,c,uv):
    q=V(*[(x,y,z)for x,y in [(a,lo),(b,lo),(b,hi),(a,hi)]])
    m.face(q,c,Z,uv)
def timber(m,sheet,l):
    def rail(w,y,t,z,end,color,skip='',edges=None,chart=None):
        d=V(w*2,t-y,end-z)
        m.box(V(0.,.5*(t+y),.5*(end+z)),d,color,skip=skip,tones=edges,uvs=chart)
    # Coffer. The door panels are projected from the actual closed
    # pair of doors, including their separate joinery and brass knobs.
    def board(label,side):
        bl,br,tr,tl=sheet[label]
        return [bl,tl,tr,br]if side=='X'else [tl,bl,br,tr]
    feet=.05 if l<2 else .0
    if feet:
        for x in [-.53,.53]:
            for z in [.046,.375]:m.box(V(x,.025,z),(.067,.05,.067),BEAM,skip='Yy')
    chart={'Z':sheet['doors']}
    tones={'Z':PAPER,'z':DARK}
    if not l:
        for side in 'xX':
            tones[side]=PAPER
            chart[side]=board('base',side)
    rail(.586,feet,.729,.0,.422,BEAM,skip='Y'+(''if feet else 'y'),edges=tones,chart=chart)
    if not l:
        for x in (-.037,.037):
            stem=V(x,.575,.422)
            m.cylinder(stem,stem+.016*Z,(.008,.0156),METAL,6,caps=False)
            m.cylinder(stem+.016*Z,stem+.025*Z,(.0156,.011),tint(METAL,1.115),6,caps=(False,True))
    # Counter, stiles, plinth and outside back keep real depth. The
    # shelf ends are omitted where they meet the uprights.
    rail(.602,.729,COUNTER,.0,.449,WARM,edges={'Z':EDGE,'y':DARK,'z':BEAM})
    for s in [-1,1]:
        side='x'if s<0 else 'X'
        m.box(V(.563*s,(COUNTER+TOP)*.5,.178),(.046,TOP-COUNTER,.350),BEAM,skip='yY',
              tones={'Z':WARM,side:PAPER if not l else BEAM,'X'if s<0 else'x':DARK},
              uvs={side:board('case',side)} if not l else None)
    rail(.54,COUNTER,TOP,.003,BACK,DARK,skip='xXyYZ')
    for j,lo in enumerate(TIERS):
        if j:rail(.54,lo-THICK,lo,BACK,.345,BEAM,skip='xXz',edges={'Z':EDGE,'y':DARK,'Y':WARM})
        high=TOP if j==4 else lo+STEP-THICK
        depth=BACK if l<2 else [.207,.181,.174,.183,.16][j]
        front(m,depth,-.54,.54,lo,high,PAPER if l==2 else 'c2baae',sheet[j if l==2 else 'planks'])
    rail(.607,TOP,HEIGHT,.0,.389,BEAM,edges={'Z':EDGE,'Y':PAPER if not l else EDGE},
        chart={'Y':sheet['top']}if not l else None)
    if not l:
        # Lip on the upper cornice. Its rear side is carried entirely
        # by the header. Neither of the two fields is doubled.
        m.box(V(0.,TOP+.037,.392),V(1.193,.018,.006),EDGE,skip='z')
    return m

# Profile stations as fractions of each original radius and height.
# The large change at the shoulder and the return of the lip are more
# useful than more segments around the almost circular belly.
TURN={
 'sienna-jar':((.598,0),(.888,.233),(1.,.456),(.901,.621),(.551,.826),(.748,1.)),
 'buff-jar':((.649,0),(.926,.251),(1.,.516),(.892,.704),(.588,.837),(.723,1.)),
 'onion-bottle':((.574,0),(.96,.175),(1.,.308),(.859,.416),(.293,.631),(.264,.896),(.372,1.)),
 'turned-crock':((.751,0),(.946,.297),(.971,.549),(.915,.839),(1.,1.))}
LATE={
 'sienna-jar':((.59,0),(1.,.449),(.584,.84),(.753,1.)),
 'buff-jar':((.65,0),(1.,.487),(.631,.842),(.736,1.)),
 'onion-bottle':((.548,0),(1.,.29),(.304,.644),(.325,1.)),
 'turned-crock':((.748,0),(.959,.366),(.983,1.))}
def slip(m,o,h,r,profile,phase):
    # Cast against the actual iron slip at a small band around each
    # station. Keep variation from heel to lip. No light or viewing
    # direction enters this calculation.
    v=circle(57,phase)@V([1,0,0],[0,0,-1])
    stations=np.asarray(profile)[:,1]
    a=np.clip(stations[:,None]+np.linspace(-.054,.054,5),.028,.972)
    p=o+Y*h*a[:,:,None,None]+r*1.06*v
    ray=np.broadcast_to(-v,p.shape).reshape(-1,3)
    ids,d,col,n,alpha=m.cast(p.reshape(-1,3),ray)
    assert np.all(d>0.) and np.all(alpha>.99)
    overall=np.median(col,axis=0)
    out=[]
    for j,t in enumerate(stations):
        group=col[ids//(5*len(v))==j]
        c=.18*overall+.82*np.median(group,axis=0)if len(group)else overall
        out.append(tint(display(c),.813 if j==0 else 1.082 if j==len(stations)-1 else 1.015))
    return np.array(out)
def wheel(m,item,profile,count,phase,broad=False):
    k,j,source,o,h,r=item
    assert profile[0][1]==0 and profile[-1][1]==1
    col=slip(source,o,h,r,profile,phase)
    v=circle(count,phase)@V([1,0,0],[0,0,-1])
    rings=[o+r*a*v+Y*h*b for a,b in profile]
    tangent=[]
    for (a,b),(c,d)in zip(profile,profile[1:]):
        t=unit(V((d-b)*h,(a-c)*r))
        tangent.append(v*t[0]+Y*t[1])
    for i,(lo,hi)in enumerate(zip(rings,rings[1:])):
        a,b=col[i:i+2]
        n0=normal(tangent[max(i-1,0)]+tangent[i])
        n1=normal(tangent[min(i+1,len(tangent)-1)]+tangent[i])
        for j in range(count):
            z=(j+1)%count
            m.face([lo[j],lo[z],hi[z],hi[j]],[a,a,b,b],norm=[n0[j],n0[z],n1[z],n1[j]])
    top=rings[-1]
    # A narrow bevel catches the light at the broadest mouths.
    if broad:
        r0=r*profile[-1][0]
        a=o+Y*h+v*max(.73*r0,r0-.0095)
        lip=tint(col[-1],1.107)
        for j in range(count):
            z=(j+1)%count
            m.face([top[j],top[z],a[z],a[j]],lip,Y)
        top=a
    m.face(top,tint(col[-2],.497),Y)
def pottery(m,item,l,i):
    k,j,_,o,h,r=item
    profile=(TURN,LATE)[l][k]
    count=(7 if r>.071 else 6) if not l else 5
    phase=.078+.19*(i%3)
    wheel(m,item,profile,count,phase,not l and r*profile[-1][0]>.041)
def cabinet(load,l,turn=pottery,spans=None):
    s=Sheet(load,l)
    m=Mesh(rough=.719,paint=s.paint)
    timber(m,s,l)
    if spans is not None:spans.append(sum(len(c[0])-2 for c in m.faces))
    if l<2:
        for i,item in enumerate(load.items):
            start=len(m.faces)
            turn(m,item,l,i)
            if spans is not None:spans.append(sum(len(c[0])-2 for c in m.faces[start:]))
    return m
def display_press(l=0):return cabinet(original(),l)
def make(add):
    add(NAME,'Cupboard of drying pots','Furniture',
        'shelf cupboard clay cabinet oak pot display studio terracotta jar storage craft shelves kitchen shop pottery distant press',
        'Twenty-four unglazed pots on five shelves. A single piece for the middle and far distance. Place the centre of the back on the floor. For movable pieces use Dry pots on shelves.',
        display_press,(23,12),base=('aisle','Aisle'),states=[
            ('room','Room','Five sides to each of the twenty-four vessels. The bottles retain their narrow necks.',lambda:display_press(1)),
            ('distant','Distant','Recessed shelf panels carry the colours of the pots. The case, counter and four shelf fronts retain depth.',lambda:display_press(2))],
        summary='Single opaque draw. Same floor mark and extent as lb-clay-stock. Use the original assembly to open the doors or pick up a pot.')
