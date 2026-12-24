"""Soft wound balls for shelves and workbaskets. Lay bundles of twisted
wool on the unit sphere, then filter onto the UVs of a small oblate mesh.
All colours share the same winding. No separate geometry per strand.
"""
from closework import *
from metalpress import pressing

A=.05755
B=.0551
H=.10826
def mapy(x):return np.arccos(np.clip((x-B)/B,-1,1))/pi

@lru_cache
def wind():
    w,h=384,192
    y,x=np.mgrid[0:h,0:w]+.5
    theta=x*tau/w
    phi=y*pi/h
    p=np.stack([np.sin(phi)*np.sin(theta),np.cos(phi),np.sin(phi)*np.cos(theta)],axis=-1)
    rw=np.random.default_rng(6214)
    # Each bundle is wound in a slightly different plane through the
    # heart of the ball, with its last loose turns crossing the layer below.
    fuzz=rw.normal(size=x.shape)
    depth=np.zeros_like(x)
    dye=np.ones_like(x)
    cavity=np.zeros_like(x)
    # Order is part of the design. The last return is oblique to the
    # tighter bundle crossing the front of the roll.
    planes=[
        ([.32,.95,.06],.881,-.02,.127),
        ([-.9,.17,.383],.731,-.05,.121),
        ([.63,.312,-.78],.566,-.06,.107),
        ([-.397,.498,.852],.417,.268,.114),
        ([.348,-.854,-.143],.437,.15,.112),
        ([.855,.603,.292],.419,-.211,.097),
        ([.52,.45,.72],.38,.034,.081),
        ([.26,-.79,.573],.316,-.117,.08),
        ([-.527,.796,.154],.276,-.156,.079),
        ([.443,.167,.887],.257,.184,.076),
        ([.882,.48,-.36],.234,.017,.073)]
    for i,(nor,width,offset,dx) in enumerate(planes):
        mat=basis(nor)
        u,v,n=(p@mat).transpose(2,0,1)
        lon=np.arctan2(v,u)
        latitude=np.arcsin(np.clip(n,-1.,1.))
        f=latitude+np.sin(lon*3.+.881*i)*.0051+np.sin(lon+1.22*i)*.025-offset
        f+=np.sin(lon*2+.385*i)*f*.064
        stripe=f/dx
        count=int(width/dx+.5)
        j=np.rint(stripe).astype(int)
        shape=stripe-j
        crown=np.sqrt(np.maximum(1.-4.*shape**2,0.))
        ply=.5+.5*np.cos(4*pi*shape+23.*lon+.414*i)
        high=.44+.49*crown+.077*ply
        live=np.abs(j)<=count
        lift=1.-ramp(abs(stripe),count-.34,count+.437)
        edge=1.-ramp(abs(abs(stripe)-(count+.49)),.264,.966)
        # Bury the loose ends where the next spindle crosses.
        value=rw.uniform(.907,1.056,2*count+1)[(j+count)%(2*count+1)]
        intensity=(.626+.377*high)*value*(.936+.062*np.sin(lon*6.+f*43.)+.032*np.sin(lon*14.-f*16.))
        z=.0021*i+.00028*ply+.00168*crown
        alpha=np.where(live, lift,0.)
        # Cap the virtual height jump at crossings to avoid an
        # over-steep tangent at low mip levels.
        low=depth+.000422
        depth=np.where(live,np.minimum(z,low+.0018*crown+.000226*ply),depth)
        dye=dye*(1.-alpha)+alpha*intensity
        dye*=1.-.19*edge
        cavity=cavity*(1.-alpha)+(1.-high)*alpha+.22*edge
    # Lay a short soft nap across the 2-ply cords.
    speck=gaussian_filter(fuzz,.49,mode='wrap')
    dye=(dye+.034*speck+.017*fuzz)*1.094
    d=depth+.000064*speck
    dx=tau*A/w
    nmap=normals(d,pixel=dx,sigma=.64,wrap=True)
    ao=1.-.473*cavity
    albedo=quantise(rgb('f4f0ed')*dye[...,None])
    return albedo,nmap,fabric_orm(.78+.062*speck,ao)

def ball(blue=False,level=0):
    if level<2:
        a,b,c=wind()
        if level:
            a=a.convert('RGB').resize((144,72),Image.Resampling.LANCZOS).quantize(64,dither=Image.Dither.NONE)
            b=c=None
        m=Ground(paint=Pixels(a),normal=b,orm=c,occlusion=True,rough=.78,relief=.689,ao=.009)
        w,h=a.size
    else:m=Mesh(rough=.84);w=h=1.
    col=('2d5a74' if blue else 'fff0d2') if level<2 else ('28506a' if blue else 'e5d1ad')
    n,k=[(16,10),(11,7),(8,5)][level]
    # The flat seat replaces the last few degrees of curvature. It is a
    # real bearing area, independent of the number of gores in the mesh.
    r=np.linspace(pi-.314,.259,k)
    rows=[(0.,0.,tint(col,.84),float(h))]
    for i,angle in enumerate(r):
        z=0 if i==0 else B*(1.+cos(angle))
        radius=A*sin(angle)
        shade=1.-.031*np.cos(angle*4.08)
        if z==0:shade=.88
        rows.append((radius*1000.,z*1000.,tint(col,shade),h*angle/pi))
    rows.append((0.,H*1000.,col,0.))
    pressing(m,rows,n,ref=Z,u=(0,w),crease=.323)
    return m
def make(add):
    add('wound-wool','Wound worsted','Textiles',
        'cream indigo blue yarn ball thread wool knitting sewing basket hank skein worsted needlework',
        'A hand-wound ball, about 11 cm across, with room for a flat bearing underneath. Centre of the seat at zero. Keep the same pivot for either colour.',
        ball,(34,32),base=('cream','Cream'),states=[
          ('blue','Blue','Indigo wool.',lambda:ball(True)),
          ('cream-room','Cream in a room','Baked pale bundles.',lambda:ball(False,1)),
          ('blue-room','Blue in a room','Baked indigo bundles.',lambda:ball(True,1)),
          ('cream-far','Cream at a distance','Simplified pale silhouette.',lambda:ball(False,2)),
          ('blue-far','Blue at a distance','Simplified blue silhouette.',lambda:ball(True,2))],
        summary='Crossing bundles of two-ply wool in one texture. Each layer changes the direction of the strand highlights. Single material, no geometry for individual threads.')
