"""Baked forms for static shots. All share the pin at the origin with the
performance version. As the fan gets smaller retain the negative spaces and
the bright brass disc. The stack as seen closed can be a single carved body.
"""
from concertina import *
from damask import SIZE,DENSITY,ROW,panel_plane,Pixels
from floors import quantise

def cheaper(m,quality,fold=False):
    d=m.paint.image().convert('RGB')
    if fold:
        a=np.array(d,float)
        x,y=panel_plane()
        k=np.sin(tau*np.arctan2(x,y)/STEP)
        h=np.where(k>0,1.03,.86)
        a[:2*ROW]*=np.vstack([h,2.-h-.14])[:,:,None]
        d=Image.fromarray(np.rint(a).clip(0,255).astype('uint8'))
    image=d.resize(tuple(k//quality for k in SIZE),Image.Resampling.LANCZOS)
    m.paint=Pixels(image.quantize(128,dither=Image.Dither.NONE))
    m.orm=None
    for p,c,uv,*_ in m.faces:
        uv[:]/=quality
    return m

def pin(m):
    m.cylinder(-SEAT*Z,SEAT*Z,.00252,DARK,6,caps=False)
    for s in [-1,1]:
        axis=s*Z
        pressing(m,[(4.56,11.37,ANTIQUE),(4.27,13.02,'f9c974'),(0,13.81,'ffdd90')],7,axis=axis)
    for p,c,uv,*_ in m.faces:uv[:]=BRASS

def post(m,s,angle):
    g=Mesh()
    # Keep the broad flat faces and edge returns of one tapered batten.
    pts=[(-.0041,-.0086),(.0045,-.0086),(.00578,.019),(.00089,.105),(-.0016,.24355),(-.0176,.24355),(-.008,.107),(-.00576,.018)]
    x=np.array([[a,b,SEAT*s] for a,b in pts])
    uv=np.array([(41+715*(b+.0086)/.25215,744+44*(1 if 1<=j<=4 else 0)) for j,(a,b) in enumerate(pts)])
    top=x+.00118*Z
    bot=x-.00118*Z
    for c,q,n in [(WHITE,top,Z),(WHITE,bot,-Z)]:
        for j in range(3):
            i=[j,7-j,6-j,1+j]
            g.face(q[i],c,n,uv=uv[i])
    for j in range(len(x)):
        g.face([bot[j-1],bot[j],top[j],top[j-1]],'ba7543',uv=[WOOD]*4)
    m.put(g,R=rot(-np.degrees(angle),Z))
def distant(design=russet):
    m=Alloy(*design(),rough=.56)
    pin(m)
    # All fifteen reed shadows are readable in profile against sky.
    for j in range(N+1):
        a=radial(j,1.)
        p=np.array([[x,r,axial(j)*np.interp(r,[.015,INNER],[1,INNER/OUTER])]
              for x,r in [(-.00429,-.004),(.00429,-.004),(.00247,INNER+.00051),(-.00247,INNER+.00051)]])
        for s in (-1,1):
            verts=p@rot(-np.degrees(a),Z).T
            m.face(verts,WHITE,Z*s,uv=[(43,801),(43,836),(750,836),(750,801)])
    binding(m,-1,radial(0,1));binding(m,1,radial(N,1))
    post(m,1,guard(1));post(m,-1,radial(0,1))
    rows=np.mean(shape(1,1),0)[:,::2]
    for s in (-1,1):
        for j in range(N):
            q=np.array([rows[0,j],rows[0,j+1],rows[1,j+1],rows[1,j]])
            m.face(q,WHITE,s*Z,uv=panel_uv(q,s<0))
    return cheaper(m,4,True)

def packed(design=russet):
    m=Alloy(*design(),rough=.588)
    pin(m)
    # Outside the turned guards the gauze is visible as a compressed
    # wedge of the face colour. Its ribs are too close to separate here.
    for s in [-1,1]:post(m,s,0.)
    t=Mesh()
    def edges(a,b,y,z):
        return np.array([[a,y,-z],[b,y,-z],[b,y,z],[a,y,z]])
    rows=[edges(-.0048,.0048,-.0057,.00893),edges(-.00355,.00355,.031,.00874),
          edges(-.0036,.00294,.1048,.00437),edges(-.00734,.000013,.1057,.00402),
          edges(-.01622,.00028,.23747,.00886)]
    tone=rgb(np.array(design()[0].image().convert('RGB'))[161,388])
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(4):
            color=['ab7752','c49361','98663d','834c2e'][i] if j<2 else tint(tone,(1.47,.982,1.316,.756)[i])
            if j==2:color='d09c5d'
            t.face([a[i-1],b[i-1],b[i],a[i]],color)
    t.face(rows[0],DARK,-Y)
    t.face(rows[-1],'deac74',Y)
    m.put(t)
    return cheaper(m,4)
def middle(design=russet,t=1.):
    return cheaper(Fan(t,design,level=1),2)

def make(add):
    add('lacquer-fan','Gilt leaf fan','Objects','silk folding fan summer lacquer hand reed pin leaves brass hinge animated',
        'Paired folds of russet silk and a darker reverse. Fifteen tapered reeds behind two inlaid guards. Attach at the pin with the cloth along +Y, painted face toward +Z.',lambda:Fan(1),(14,21),
        base=('open','Spread'),states=[
            ('closed','Folded','The silk concertinas between the two lacquered guards.',lambda:Fan(0)),
            ('action','Fold and open','A slip stop above the pin leads the paired folds. The mesh closes and returns to the open position over one loop.',Spread),
            ('table','On a table','Open with a simpler frame and a smaller weave map.',middle),
            ('distant','Across the room','A thin open fan with the contrasting finish on the reverse.',distant),
            ('packed','In a pocket','Closed with a single wedge in place of the packed reeds and silk.',packed)])
