"""Six velvet puffs gathered to a little felt rosette. Fine cord
embroidery runs up the bottom of the valley between each pair.
"""
from closework import *
from metalpress import pressing

# radius, height, fraction gathered in radius, depression, crown colour, v
ROWS=[
 (0,0,.0,0,'f9e5cd',233),(17.4,0,.06,0,'efe4d3',216),
 (26.22,1.21,.092,-.62,'f0ded2',191),(32.,4.49,.117,-1.53,'f5e2ce',169),
 (35.11,10.01,.138,-1.73,'fff5ea',146),(36.407,17.11,.131,-.17,'fee9db',128),
 (35.11,25.046,.126,2.17,'fff7f1',104),(31.042,31.56,.12,3.161,'fef3ed',81),
 (25.211,35.274,.111,3.817,'ffffff',60),(19.89,36.711,.092,3.71,'fff4ea',43),
 (14.431,36.708,.045,3.282,'fff9ed',29),(9.033,34.81,.033,2.711,'e8d4c6',17),
 (4.72,32.64,.013,.28,'cba69e',10),(0.,32.,0,0,'ad8988',6)]
@lru_cache
def nap():
    h,w=256,96
    y,x=np.mgrid[:h,:w]+.5
    q=np.random.default_rng(226)
    fleck=q.normal(size=x.shape)
    pile=gaussian_filter(fleck,(3.5,.68),mode='wrap')*5.67
    # A velvet sheen, two plies falling towards the trough between
    # the lobes. The seam is centred exactly on the texture repeat.
    key=np.minimum(x,w-x)
    cord=1.-ramp(key,1.232,2.233)
    twist=.711+.316*np.sin(y*tau*.226-x*tau*.25)
    centre=1.-ramp(key,3.,15.)
    z=.000023*pile+.000042*fleck+.00046*twist*cord-.00031*centre
    punct=gaussian_filter(fleck,(11.33,8.56),mode='wrap')*23.104
    c=rgb('b82530')+(rgb('8e1625')-rgb('b82530'))*ramp(punct,-1.6,1.93)[:,:,None]
    c*=((.837+.159*np.sin(x*pi/w))*(1.-.394*centre)+.057*fleck+.061*pile)[:,:,None]
    col=c+(rgb('ffcd80')-c)*((.84+.17*twist)*cord)[:,:,None]
    ao=1.-.27*centre+.14*cord
    r=.764-.193*cord+.061*fleck
    return quantise(col),normals(z,pixel=.000421,sigma=.61),fabric_orm(r,ao)
def cushion(level=0):
    if not level:
        a,b,c=nap()
        m=Ground(paint=Pixels(a),normal=b,orm=c,occlusion=True,ao=.009,relief=.822)
    else:m=Mesh(rough=.75,ao=.011)
    keep=[list(range(len(ROWS))),[0,1,3,5,7,9,10,12,13],[0,1,5,8,10,13]][level]
    tooth=[6,4,2][level]
    n=6*tooth
    t=np.arange(n)*tau/n
    seam=(.5+.5*np.cos(6*t))**3.28
    tilt=1.+.018*np.sin(t+1.11)+.013*np.sin(4*t+.21)
    last=None
    for i in keep:
        r,y,dr,dh,col,v=ROWS[i]
        h=y-seam*dh+.822*ramp(y,3.,29.)*np.sin(3*t-.7)
        if not r:h[:]=y
        u=r*(1-dr*seam)*tilt
        p=np.c_[np.sin(t)*u,h,np.cos(t)*u]*.001
        c=rgb(col if not level else 'ac1f28')*(1.-.24*seam[:,None])
        if not r:c[:]=np.mean(c,axis=0)
        if last is not None:
            a,b,q=last
            for j in range(n):
                k=(j+1)%n
                pts=[a[j],a[k],p[k],p[j]]
                tone=[b[j],b[k],c[k],c[j]]
                uv=uvbox(j*96./tooth,v,96./tooth,q-v)
                if not r or i==1:
                    pos=2 if i!=1 else 1
                    for obj in [pts,tone,uv]:obj.pop(pos)
                m.face(pts,tone,uv=uv,smooth=1 if i==1 else 2)
        last=p,c,v
    # A little green felt ruff squeezed into the gathered centre.
    if level<2:
        start=len(m.faces)
        k=6*(6 if not level else 3)
        a=np.arange(k)*tau/k
        sts=1-(np.sin(3*a)**2)**.76
        def ring(r,y):return np.c_[np.sin(a)*r,y+0.*a,np.cos(a)*r]*.001
        rows=[ring(4.,32.16),ring(6.25,35.87+.72*sts),ring(8.77+7.72*sts,36.47-.111*sts+.44*np.cos(3*a-.74)),
              ring(8.43+7.81*sts,37.02-.14*sts+.48*np.cos(3*a-.74)),ring(5.46,37.49),ring(2.24,36.321)]
        tones=['3a3620','495529','526831','828e48','566a34','384423']
        for h,(v,w) in enumerate(zip(rows,rows[1:])):
            for j in range(k):
                e=(j+1)%k
                m.face([v[j],v[e],w[e],w[j]],[tones[h]]*2+[tones[h+1]]*2,smooth=4 if h<2 else 5 if h==2 else 6)
        # The knot is compressed beneath the last loop.
        pressing(m,[(1.2,32.31,'965332'),(2.787,36.57,'bc7b42'),(3.287,37.947,'e1b468'),(1.8,39.,'f6cf85'),(0.,38.81,'a45729')],8)
        for p,c,uv,*_ in m.faces[start:]:
            uv[:]=V(49.,111.)+p[:,[0,2]]*1721
            if not level:
                # Sample a white swatch on the extra band of the texture.
                uv[:]=V(43.,250.)
        if not level:
            # Small reserved spot at the centre of the underside.
            a,b,c=nap()
            u=a.convert('RGB')
            u.paste('white',(34,244,57,256))
            m.paint=Pixels(u.quantize(195,dither=Image.Dither.NONE))
    return m
def make(add):
    add('velvet-pincushion','Tomato pincushion','Textiles',
     'pins mending sewing velvet calyx felt red tomato pincushion embroidered knot needlework tools',
     'Six gathered puffs in red velvet under a green felt rosette. A flat base for setting it down. Insert pins on the red lobes.',
     cushion,(23,38),base=('close','Close'),states=[
      ('room','Room','The felt star and velvet folds without embroidery.',lambda:cushion(1)),
      ('distant','Distant','The six lobes and a dimple in the top.',lambda:cushion(2))],
     summary='A gold thread in the trough of each gather and a knot at the centre. One repeating texture and one draw.')
