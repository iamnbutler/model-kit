"""Freestone for steps and low walls. The light bed follows the tooling,
darker sand picks out flaws and unfilled pockets. A single repeating
texture for both horizontal and vertical cuts, with independent anchors.
"""
from closework import *
from pavers import cloud,ramp
@lru_cache
def bedding():
    n=512
    y,x=np.mgrid[:n,:n]+.5
    cream=cloud(n,392,[(.35,44.),(.64,23.),(.32,9.),(.42,1.7),(.17,.922)])
    shale=plane_field(n,642,[(.531,17.59,3.456),(.377,28.,6.),(.64,5.173,3.2),(.41,.56,.39)])
    powder=cloud(n,5182,[(.48,9.6),(.68,2.1),(.32,.78),(.49,.33)])
    grains=cloud(n,57,[(.74,.429),(.47,1.131),(.32,6.24)])
    rind=cloud(n,49,[(.56,4.04),(.39,2.),(.48,.86),(.4,.24)])
    drops=cloud(n,946,[(.35,41),(.65,23.8),(.51,8.83),(.561,3.73)])
    # Vertical float of the sediment seams. Keep their widths independent
    # of the carved arrises on each slab.
    tide=plane_field(n,636,[(6.5,42,16.1),(2.53,19.4,6.31),(.58,4.53,1.)])
    folds=.41*shale+.32*cream
    f=plane_field(n,639,[(.724,16.,.87),(.45,21.86,.611),(.44,3.1,.532)])
    grain=map_coordinates(f,[y+tide,x],mode='grid-wrap',order=1)
    # Walkers rub soft grains away. A chip caught in the mortar stays
    # crisper than the worn crown on the noses.
    seam=ramp(grain+.261*shale+.381*rind+.128*grains,1.62,2.47)
    pits=ramp(-rind-.32*cream-.327*grains,1.732,2.218)
    chalk=ramp(.641*powder-.32*shale+.54*grains,1.18,1.888)
    iron=ramp(.416*powder+.812*grains-.26*shale,1.792,2.11)
    rust=ramp(.457*powder+.5*shale+.267*grains+.384*rind,.967,1.626)
    # Isolated shell beds and pale wavy lines lie in the stone itself.
    shell=np.zeros_like(x);inside=np.zeros_like(x)
    rng=np.random.default_rng(4407)
    for _ in range(57):
        px,py=rng.uniform(0,n,2)
        r=rng.uniform(2.72,11.77)
        v=rng.uniform(-pi,pi)
        dx=((x-px+.5*n)%n-.5*n);dy=((y-py+.5*n)%n-.5*n)
        k=1.38+rng.uniform(0.,1.817)
        u=(cos(v)*dx+sin(v)*dy)
        w=(cos(v)*dy-sin(v)*dx)*k
        a=np.arctan2(w,u);t=np.hypot(u,w)+.57*rind
        edge=(1-ramp(abs(t-r),.36,1.196))
        segment=ramp(np.cos(a+.752)+.137*powder,-.52,-.302)
        shell+=edge*segment
        inside+=segment*(1.-ramp(t-r,-1.16,.81))
    a=rgb('a68561')
    b=rgb('dec8a7')
    q=ramp(.31*grain+.61*cream-.284*shale+.2*rind-.21*drops,-1.49,1.37)
    albedo=a+(b-a)*q[:,:,None]
    albedo+=(rgb('ad7544')-albedo)*rust[:,:,None]*.487
    t=1.+.052*powder+.049*grains+.031*grain+.033*drops-.18*pits-.057*seam+.049*chalk-.24*iron+.17*shell-.093*inside
    h=.0013*cream+.00083*shale+.000309*grain+.000256*powder+.000163*grains+.000178*rind
    h+=.00034*chalk-.00162*pits-.000539*seam-.00015*iron+.00023*shell
    rough=np.clip(.694+.043*grains-.07*rind-.016*grain+.064*powder+.06*pits-.109*shell,.482,.914)
    return quantise(albedo*t[:,:,None]),normals(h,.788/n,sigma=.487),fabric_orm(rough,1.-.24*pits-.048*seam-.082*iron)
def stone(lev):
    if lev==2:return Mesh(rough=.779,ao=.14)
    m=stock(bedding(),lev==1,.753)
    m.ao=.114
    m.tile/=.788
    return m
