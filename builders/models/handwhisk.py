"""A hand broom tied in the round, then combed and sewn into a fan.
The original stalks turn into a relief map over the broad faces. Only
the broken outer ends and the loops of cord get individual silhouettes."""
from mesh import *
from colors import *
from closework import plane_field,cloud,ramp,stock,normals,quantise,matte
from metalpress import pressing
from build import part
from scipy.ndimage import map_coordinates
import random
HONEY='daa258';STEM='b37435';REED='e9be68';THREAD='27615a';FLAX='f6cb7a';RED='a23526';OAK='905131'
GRIP=V(.0,.246,.0)
@lru_cache(None)
def broomfinish():
    n=256
    v,u=np.mgrid[:n,:n]+.5
    a=cloud(n,421,[(.28,.53),(.261,1.73),(.33,18.)])
    twist=plane_field(n,512,[(.45,2.,29.),(.54,7.,11.)])
    hair=plane_field(n,344,[(.34,.56,7.),(.732,.57,32.),(.36,1.7,65.)])
    wood=plane_field(n,454,[(.73,.54,13.),(.37,3.,42.),(.53,1.6,8.)])
    # Irregular lanes, a narrow bright edge on each stalk, a dark split
    # down the centre, and a little displaced height beside that line.
    x=u+.52*twist+.07*a
    def follow(f):return map_coordinates(f,[v,x],order=1,mode='grid-wrap')
    fibre=follow(hair)
    sides=abs(np.sin(tau*(u/6.41+.024*twist+.047*fibre)))
    trough=ramp(sides,0.,.6)
    bark=follow(wood)
    raw=.899+.09*fibre+.052*a-.287*(1.-trough)+.093*sides-.061*bark
    colour=raw[:,:,None]*rgb('fff4e2')+np.maximum(fibre,0.)[:,:,None]*V(0,5,12)
    depth=.000442*trough+.00012*fibre+.000095*sides+.000059*a
    rough=.77+.064*a+.055*fibre
    ao=.976-.193*(1.-trough)
    # Two rush stitches. The strand pair runs in opposite directions
    # across each brush face with tiny punched holes at the crosses.
    for j,centre in enumerate([129.,154.]):
        y=v-centre+1.2*twist
        cx=abs((u+8*j)%16-8)
        cord=abs(abs(y)-(cx-4)*.67)
        cord2=abs(abs(y)+(cx-4)*.67)
        knot=ramp(cx,5.9,7.4)*ramp(abs(y),4.39,2.74)
        thread=1-ramp(np.minimum(cord,cord2),.8,1.63)
        ink=rgb('814632' if not j else '36594d')
        c=(ink+.38*rgb('d6b677')*np.sin((u+y)*1.44)[:,:,None])*(.91+.07*a)[:,:,None]
        colour=colour*(1.-.58*knot[:,:,None])
        colour+=thread[:,:,None]*(c-colour)
        depth+=.000683*thread-.000664*knot
        ao-=.2*knot
    # Wood and a band of wound cord occupy separate columns.
    mask=u>182
    colour[mask]=(rgb('fff4ed')*(.884+.064*bark+.053*fibre+.041*a)[:,:,None])[mask]
    depth[mask]=(.000085*bark+.000033*fibre+.000059*a)[mask]
    rough[mask]=(.546-.055*bark)[mask]
    ao[mask]=1.
    mask=u>219
    h=np.abs(np.cos((v+.066*u+.211*a)*pi/4.73))
    colour[mask]=(rgb('fff7f1')*(.821+.208*h+.061*a+.04*bark)[:,:,None])[mask]
    depth[mask]=(.000612*h+.000087*a)[mask]
    rough[mask]=.817
    for z in [colour,depth,rough,ao]:z[:15,:15]=255. if z is colour else 0. if z is depth else .751 if z is rough else 1.
    def half(a):return np.round(a.reshape(128,2,128,2).mean((1,3))*27)/27
    return quantise(colour),normals(depth,.00097,.65,False),matte(half(rough),half(ao))
def brush(l=0):
    m=stock(broomfinish(),bool(l),.734) if l<2 else Mesh(rough=.745)
    m.ao=[.024,.016,.016][l]
    k=1. if not l else .5
    q=random.Random(947)
    n=[16,10,5][l]
    # Both front and back share the profile. An uneven comb cut reaches
    # the floor in several patches across the whole width.
    ends=np.array([0. if i%3 else q.uniform(.7,1.7) for i in range(n+1)])
    arc=[(0.,97,14,'a66b42'),(24,91,18,'e5b368'),(75,71,16,'f4cb76'),(116,60,15,'ffd886'),
         (143,43,17,'df9d42'),(160,24,20,'cc883a'),(174,19,19,'a56835')]
    if l==1:arc=[arc[j]for j in [0,1,3,4,6]]
    if l==2:arc=[arc[j]for j in [0,3,6]]
    side=[]
    for s in [1,-1]:
        rows=[]
        for j,(y,w,d,c) in enumerate(arc):
            row=[]
            for i,t in enumerate(np.linspace(-1.,1.,n+1)):
                u=.5*t+.5
                a=abs(t)
                z=(1.-a**5)**.54
                r=y+(.012*y+4.6)*t*t*(1.-y/178.)-3.61*t*(1.-y/172.)
                if not j:r=ends[i]+a**5*2.97 if a>.71 else ends[i]
                wobble=q.uniform(-1.32,1.32)*(1.-y/178.)
                if not i or i==n:wobble=0.
                pos=.001*V(w*t+(1.-a)*wobble,r,s*(z*d+wobble*.63))
                col=tint(c,(1.-.162*a**3)*q.uniform(.943,1.031))
                v=244.-y*1.339
                uv=[(16.+u*158.)*k,v*k]
                if i and j:
                    a0,b0,c0=rows[j-1][i-1],rows[j-1][i],row[i-1]
                    m.face([a0[0],b0[0],pos,c0[0]],[a0[1],b0[1],col,c0[1]],s*Z,
                       uv=[a0[2],b0[2],uv,c0[2]],smooth='culm')
                row.append((pos,col,uv))
            rows.append(row)
        side.append(rows)
    for j in [0,-1]:
        for i in range(n):
            ids=[side[0][j][i],side[0][j][i+1],side[1][j][i+1],side[1][j][i]]
            if not i:ids.pop(3)
            if i==n-1:ids.pop(2)
            m.face([x[0] for x in ids],STEM if j==-1 else 'ac7041',Y if j else -Y,uv=[x[2] for x in ids])
    # Broken ends are individual triangular locks, kept on the surface
    # of the parent brush at the root. No transparency or draw-order cost.
    if l<2:
        for s in [-1,1]:
            for j in range(29 if not l else 9):
                t=q.uniform(-.988,.988)
                z=max(0.,1.-abs(t)**5)**.54
                top=V(t*89,q.uniform(21.,34.),s*(z*13.1))
                a=V(t*99,q.uniform(.18,2.71),s*(z*15.1+q.uniform(.66,5.26)))
                r=q.uniform(1.38,3.33)
                f=[a+V(-r,0,-.57*s),a+V(.88*r,1.08,0),a+V(.279*r,.253,-2.17*s)]
                for p,b,hint in [(0,1,s*Z),(1,2,X),(2,0,-X)]:
                    m.face(MM([f[p],f[b],top]),q.choice([HONEY,'be7a41','e9c178',STEM]),hint,uv=[(6*k,6*k)]*3)
                m.face(MM(f),STEM,-Y,uv=[(6*k,6*k)]*3)
    # Trapped wooden dowel with a dark red tip. Flat hand grip region is
    # a constant thirty millimetres in diameter at all three distances.
    def radial(rows,n,a,b):
        arc=0;data=[]
        for i,(x,y,c) in enumerate(rows):
            if i:arc+=np.linalg.norm(V(x,y)-V(*rows[i-1][:2]))
            data.append((x,y,c,k*(242.-1.18*arc)))
        pressing(m,data,n,ref=-Z,u=(k*a,k*b),crease=.793)
    wood=[(0,166,STEM),(15,166,OAK),(15,208,OAK),(15,272,'cc894c'),(15,292,'a65729'),(16.4,297,'72281e'),(16.1,309,RED),(13.8,313,'bb5732'),(0,313,RED)]
    if l:wood=[wood[i]for i in [0,1,3,4,7,8]]
    if l==2:wood=[(0,165,STEM),(15,165,OAK),(15,313,RED),(0,313,RED)]
    radial(wood,[12,8,6][l],189,213)
    if l<2:
        tie=[(13.,158,THREAD),(26.6,160,THREAD),(26.3,164,'558572'),(24,172,'315949'),(22,174,'c93d26'),
             (21,181,RED),(20.7,182,'ffdaa2'),(20.4,185,'fed891'),(19.5,186,'355645'),(18.9,192,'478478'),
             (18.9,195,'236055'),(14.2,196,THREAD)]
        if l:tie=[tie[i] for i in [0,1,3,4,5,8,10,11]]
        radial(tie,[12,8][l],224,249)
    else:
        radial([(12.,158,THREAD),(25.,160,THREAD),(18.,194,THREAD),(14.,194,THREAD)],6,224,249)
    # A bent leather loop is stitched across the tip of the wooden grip.
    if l<2:
        p=MM([(-8,308,0),(-13,328,-2),(-17,347,-1),(-14,357,2),(-5,363,4),
              (7,363,4.1),(15,356,2.1),(16,342,-1.1),(9,309,0)])
        if l:p=p[[0,2,4,5,6,-1]]
        start=len(m.faces)
        m.pipe(p,.00247,'683a2a',5 if not l else 3,caps=False,ref=Z)
        for _,_,uv,*_ in m.faces[start:]:uv[:]=6*k
    else:
        m.pipe(MM([(-9,308,0),(-16,353,1),(0,363,3),(16,352,1),(9,308,0)]),.003,'683a2a',3,caps=False,ref=Z)
    return m
def MM(v):return .001*np.asarray(v,dtype=float)
def make(add):
    add('rush-whisk','Bound rush hand broom','Tools','broom hand brush rush grain sweep whisk straw workshop cleaning kitchen housework household',
        'A combed fan of rushes with crossed stitching, a turned grip and a hide loop. Pivot on the middle of the cut edge. Hold at y = 246 mm, handle diameter 30 mm.',brush,(34,16),
        states=[('room','Room','Ten divisions across the fan, fewer loose rushes.',lambda:brush(1)),
                ('distant','Distant','A flat-cut bundle for a shelf or doorway.',lambda:brush(2))],
        summary='One indexed material. Long fibres run with the flare, die away inside the cord and break the silhouette below the stitching.')
