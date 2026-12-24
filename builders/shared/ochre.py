"""A sunlit lime finish for a masonry reveal. Trowel ridges, a thin
honey wash and the darker bed below it. All fields repeat in both axes.
"""
from closework import *
from pavers import cloud,ramp,Ground
from scipy.ndimage import map_coordinates
PITCH=1.464
@lru_cache
def mineral():
    n=512
    y,x=np.mgrid[:n,:n]+.5
    rind=cloud(n,1213,[(.371,.394),(.51,1.35),(.43,5.681),(.361,11.1),(.42,29.94),(.55,73.81)])
    sand=cloud(n,137,[(.571,.4),(.71,1.293),(.45,3.85)])
    chalk=cloud(n,3591,[(.42,3.11),(.56,13.954),(.46,47.41),(.56,116.4)])
    salt=cloud(n,16031,[(.472,.612),(.571,2.436),(.46,7.72),(.352,26.26)])
    freckles=cloud(n,2073,[(.672,.36),(.34,1.222),(.5,2.139)])
    paint=cloud(n,3691,[(.42,2.3),(.463,8.13),(.55,14.8),(.31,63.5)])
    # Bend the dragged plaster, allowing ridges of different character
    # to appear where the float was turned over. The line at each step
    # remains fine enough to hold its shape at a window corner.
    floatmark=plane_field(n,293,[(.561,43.,2.1),(.462,18.48,.768),(.671,36.,6.26),(.48,87.,17.1)])
    curl=cloud(n,2324,[(18.647,46.),(3.67,14.6),(.513,4.62)])
    sweep=map_coordinates(floatmark,[y+curl,x],order=1,mode='grid-wrap')
    grip=ramp(paint-.22*sand,-.692,.733)
    edge=sweep+.294*salt+.117*freckles
    shelf=ramp(edge,.263,.732)
    lift=(ramp(edge,.326,.649)-ramp(edge,.673,.924))
    wrack=ramp(-salt-.56*sand-.611*rind-.296*grip,1.211,2.43)
    area=rind+.451*salt-.321*sand+.284*freckles
    bed=ramp(-area+.391*chalk+.211*sweep,1.775,2.414)
    welt=ramp(area,-1.262,-.762)-ramp(area,-.774,-.583)
    saltline=ramp(chalk+.421*paint-.351*area+.231*grip,1.366,2.23)
    grits=ramp(sand-freckles*.63+salt*.57,1.87,2.71)
    smallpit=ramp(-sand+.45*freckles-.312*salt,1.497,2.795)
    # Broad areas of colour are kept deliberately quiet. Small independent
    # variation over the geometry can then break up the repeat.
    col=rgb('dec197')+(rgb('efd9bd')-rgb('dec197'))*ramp(chalk-.16*area,-1.446,1.794)[:,:,None]
    col+=(rgb('bf9566')-col)*bed[:,:,None]*.516
    col+=(rgb('ffe4bf')-col)*saltline[:,:,None]*.814
    tinting=1.+.014*rind+.017*freckles+.022*sand-.017*sweep+.017*grip+.011*lift*grip+.026*welt
    tinting+=.028*grits-.101*smallpit-.023*wrack
    col=quantise(col*tinting[:,:,None])
    z=.00191*chalk+.00099*rind+.000228*sand+.000238*freckles-.00184*bed+.000293*welt
    z+=grip*(.000514*shelf+.000322*lift)-.00109*wrack-.00131*smallpit+.00056*grits
    field=normals(z,PITCH/n,sigma=.538)
    rough=fabric_orm(.806+.052*salt+.056*sand+.053*bed-.092*shelf,
                   np.clip(1-.083*smallpit-.034*wrack-.061*bed,0,1))
    return (col,field,rough)
@lru_cache
def layer(level):
    ink,depth,finish=mineral()
    if level:
        s=[0,220,82][level]
        def low(im,c=98):return im.convert('RGB').resize((s,s),Image.Resampling.LANCZOS).quantize(c,dither=Image.Dither.NONE)
        return low(ink,58),low(depth,77) if level==1 else None,None
    return ink,depth,finish
def sandstone(level):
    c,n,r=layer(level)
    m=Ground(paint=Pixels(c),rough=.84,normal=n,orm=r,occlusion=bool(r),relief=.512)
    m.tile=c.width/PITCH
    return m
