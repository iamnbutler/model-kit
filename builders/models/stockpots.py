"""The stall at a distance. Opaque geometry all round. Each vessel
retains a turned silhouette and a dark well, even when about six pixels
across. No bottom faces where the wood seals the bearing foot.
"""
from standbake import *
from eightboards import SLOTS,LEVELS,rack
from tallpins import frame

BAKED='glaze-display'
# In order from the foot to the lip. Pick the silhouette vertices by
# hand on each type of clay body. The firing ring disappears under 5 px.
shape={
    S:[(49.,0),(70.,40.),(83.4,78.),(78.,112.),(46.,155.),(63.,190.)],
    F:[(54.,0),(78.,54.),(83.,110.),(69.,151.),(49.,169.),(62.,203.)],
    A:[(38.,0),(65.,33.),(67.,63.),(60.,86.),(18.,140.),(18.,196.),(26.,215.)],
    C:[(46.,0),(57.,12.3),(81.,43.),(88.,64.)],
    B:[(34.,0),(55.,29.),(58.6,65.),(52.,95.),(43.,113.),(20.,151.),(20.,195.),(26.,212.)],
    J:[(48.,0),(73.,32.),(81.,71.),(74.,115.),(59.,134.),(34.,148.),(35.6,166.)],
    P:[(46.,0),(64.,21.),(69.,52.),(61.,86.),(47.,110.),(54.,127.)],
    L:[(29.,0),(51.,25.),(54.,57.),(41.,91.),(25.,128.),(35.,176.)],
    U:[(26.,0),(33.,11.),(42.,46.),(48.,79.2)]}
pruned={
    S:[(49.,0),(83.,69.),(79.,110.),(46.,155.),(62.,190.)],
    F:[(54.,0),(79.,62.),(83.,117.),(49.,169.),(62.,203.)],
    A:[(38.,0),(67.,46.),(62.,81.),(18.,136.),(23.,215.)],
    C:[(45.,0),(76.,36.),(88.,64.)],
    B:[(34.,0),(58.,45.),(55.,91.),(20.,149.),(24.,212.)],
    J:[(48.,0),(79.,49.),(78.,102.),(38.,146.),(35.6,166.)],
    P:[(46.,0),(69.,44.),(61.,90.),(54.,127.)],
    L:[(29.,0),(54.,41.),(42.,86.),(25.,128.),(35.,176.)],
    U:[(26.,0),(37.,28.),(48.,79.2)]}
tiny={
    S:[(51.,0),(83.,79.),(45.,157.),(61.,190.)],
    F:[(54.,0),(84.,85.),(51.,170.),(62.,203.)],
    A:[(38.,0),(68.,53.),(18.,136.),(23.,215.)],
    C:[(46.,0),(88.,64.)],
    B:[(35.,0),(58.,64.),(19.,148.),(24.,212.)],
    J:[(48.,0),(81.,73.),(38.,146.),(35.,166.)],
    P:[(46.,0),(69.,57.),(52.,127.)],
    L:[(30.,0),(54.,47.),(24.,127.),(35.,176.)],
    U:[(26.,0),(48.,79.2)]}
def blank(l):return np.array([.935,.906])*[256.,192.,128.][l]
def fired(k,l,opening=True):
    m=Mesh()
    q=[shape,pruned,tiny][l][k]
    n=[8,6,5][l]
    if k in [C,U]:n=[7,5,4][l]
    if k in [J,F,S] and l==0:n=9
    # The sides fit inside the source silhouettes. Their slight angular
    # offset hides the seam on the side opposite the main decoration.
    a=np.arange(n)*tau/n-pi
    rad=np.column_stack([np.sin(a),np.zeros(n),np.cos(a)])
    t=np.asarray(q,dtype=float)
    H=t[-1,1]
    p=(rad[None]*t[:,None,0,None]+Y*t[:,None,1,None])*.001
    N=np.array([unit(V(s,-r))for r,s in np.diff(t,axis=0)])
    N=np.array([N[0],*[unit(u+v)for u,v in zip(N,N[1:])],N[-1]])
    normal=rad[None]*N[:,None,0,None]+Y*N[:,None,1,None]
    for i,(r,h)in enumerate(q[:-1]):
        for j in range(n):
            z=(j+1)%n
            v=mark(k,l,j/n,1.-h/H)
            u=mark(k,l,(j+1)/n,1.-h/H)
            w=mark(k,l,(j+1)/n,1.-q[i+1][1]/H)
            x=mark(k,l,j/n,1.-q[i+1][1]/H)
            colour=[rgb('e4dacf'),rgb('e4dacf'),rgb('ffffff'),rgb('ffffff')]if i==0 else 'ffffff'
            m.face([p[i,j],p[i,z],p[i+1,z],p[i+1,j]],colour,uv=[v,u,w,x],
                   norm=[normal[i,j],normal[i,z],normal[i+1,z],normal[i+1,j]])
    if opening:
        mid=Y*(H-.484*min(q[-1][0],.56*H))*.001
        floor={C:'8a5631',A:'4c2e20',S:'612f19',F:'735336',B:'4a372c',
               J:'735c46',P:'877562',L:'8d7864',U:'a6937c'}[k]
        shade={C:'c79e5b',A:'975c36',S:'bd6f42',F:'b5966d',
               B:'5e7194',J:'aa8663',P:'a2abc1',L:'aab4c6',U:'c6c3bd'}[k]
        if l==2:
            m.face(p[-1],floor,Y,uv=np.broadcast_to(blank(l),(n,2)))
            return m
        for j in range(n):
            z=(j+1)%n
            m.face([p[-1,j],p[-1,z],mid],[rgb(shade),rgb(shade),rgb(floor)],Y,
                uv=np.broadcast_to(blank(l),(3,2)),smooth='well')
    return m
def wood(l):
    a=Mesh()
    value=[256.,192.,128.][l]
    for p,c,uv,norm,n,g in frame(1 if l==0 else 2).faces:
        q=p-p.mean(0)
        lane=np.ptp(p,axis=0)
        x,y=np.argsort(-lane)[:2]
        s=np.max(abs(q[:,x]))
        if s<.000001:s=.0005
        w=(.396+q[:,x]*min(.366/s,.581))*value
        z=(.872+np.clip(q[:,y]*1.21,-.095,.095))*value
        tone=c*.902 if l==0 else c*np.array([1.301,1.584,1.891])
        a.face(p,tone,n,uv=np.column_stack([w,z]),norm=norm,smooth=g)
    if l>0:
        for x in (-.172,.172):
            for y in LEVELS[1:]:
                # Four triangles reconstruct the saw-cut under the board.
                # The post seals the vertical side, the shelf seals the top.
                h=y-.0235
                u=V(x,h,.038)
                v=V(x,h-.105,.038)
                w=V(x,h,.191)
                wood=blank(l)
                r=X*.0145
                for s in (-1,1):
                    a.face([u+s*r,v+s*r,w+s*r],'77523d',X*s,uv=np.tile(wood,(3,1)))
                a.face([v+r,w+r,w-r,v-r],'6a4632',V(0.,-1.,.72),uv=np.tile(wood,(4,1)))
    return a
def parts(l):
    yield wood(l)
    for h,rows in zip(LEVELS,SLOTS):
        for k,x,z,turn,s in rows:
            a=Mesh()
            a.put(fired(k,l),V(x,h,z),rot(turn),s)
            yield a
def display(l=0):
    m=Mesh(paint=combined(l),rough=.462,ao=.013 if not l else .0)
    for item in parts(l):m.put(item)
    return m
def make(add):
    add(BAKED,'Pottery stand for a street','Furniture','street market pottery distant model grouped display batch cobalt jar mug jug shelf crock workshop pottery repeat shop game',
        'One mesh for the loaded stand in a shop window. Use Eight shelves of glaze for a close view or to move individual pots. Back centre at ground level.',
        display,(-17.,9.),states=[
          ('room','Across the shop','Six-sided vessels on simplified oak shelves. Same pitch and pivot.',lambda:display(1)),
          ('distant','Across the street','Small colour atlas with the same heights, rounded shapes and dark mouths.',lambda:display(2))],
        summary='One opaque draw for 26 vessels and the oak stand. All four sides visible. Unlit colours sampled directly from the original GLBs.')
