"""Small, serrated leaves for a climbing vine. The camera can look through
the notches between lobes. A second, low-contrast channel catches raking light.
"""
from finish import *
from pavers import cloud,ramp
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt,map_coordinates
import random
CELL=224
BASE=V(128.,57.)
def blade(q,index):
    # Draw in a 256 square. Local +y points from the petiole to the tip.
    w=CELL;ss=4
    m=Image.new('L',(w*ss,)*2)
    c=Image.new('L',m.size);b=Image.new('L',m.size)
    shape=ImageDraw.Draw(m)
    hair=ImageDraw.Draw(c)
    vein=ImageDraw.Draw(b)
    u=w*ss/256
    def pts(values):return [tuple(np.rint(v*u).astype(int)) for v in np.array(values)]
    def point(r):
        a=(q.uniform(-2.,3.)+index*3.1)
        return r+V(a,q.uniform(-1,2.))
    # The sinuses differ on either side. A second shape has a shorter
    # base lobe and a longer taper into the two outer points.
    def line(stem,tip,d,g):
        a=stem;b=tip
        v=b-a;r=unit(V(-v[1],v[0]))
        xy=[mix(a,b,t)+r*(sin(pi*t)*g+sin(t*tau)*.33*g) for t in np.linspace(0.,1.,7)]
        for k in range(6):
            vein.line(pts(xy[k:k+2]),fill=254 if d>.57 else 158,width=max(1,round(d*u*(1-.124*k))))
    for sg in [-1,1]:
        # Offsets refer to the top half of the silhouette when climbing,
        # in the order in which the petiole feeds the supporting veins.
        bank=[(0,57),(13,40),(32,36),(48,23),(53,37),(68,33),(65,51),
              (92,58),(81,71),(94,74),(82,88),(63,93),
              (86,101),(93,116),(106,118),(114,157),(91,150),(89,164),
              (74,164),(66,176),(47,166),(38,152),
              (42,182),(29,198),(24,215),(14,217),(0,244)]
        main=[0,3,7,11,15,19,21,26]
        if index:
            bank=[(0,57),(17,42),(39,38),(52,27),(54,43),(73,33),(69,52),
                  (94,58),(87,68),(97,77),(90,89),(79,95),
                  (95,107),(101,119),(111,118),(118,146),(99,144),(96,161),
                  (74,156),(71,167),(55,156),(49,143),
                  (48,170),(31,183),(29,195),(17,202),(0,239)]
        apex=V(129+q.uniform(-6,4),244-7*index) if sg==-1 else last
        last=apex
        edge=[BASE]+[point(V(128+sg*x,y)) for x,y in bank[1:-1]]+[apex]
        path=[BASE]
        for k,(a,z) in enumerate(zip(edge,edge[1:])):
            # One or two short teeth on the shoulder between each pair
            # of veins. The light line on each tooth dies at its point.
            n=max(1,int(np.linalg.norm(a-z)/9))
            for i in range(n):
                t=(i+.52)/n
                mid=mix(a,z,t)
                r=unit(mid-BASE)
                extra=q.uniform(.78,3.51)
                path.extend([mid+r*extra,mix(a,z,min(1,t+.25/n))-r*(extra*.437)])
            path.append(z)
        if sg<0:contour=path
        else:contour+=path[-2:0:-1]
        for j,k in enumerate([3,7,15,26]):
            foot=BASE
            v=edge[k]-foot
            length=np.linalg.norm(v)
            side=unit(V(-v[1],v[0]))
            if k!=26 or sg==-1:
                line(foot,edge[k],1.19 if j<2 else 2.03 if j==2 else 2.54,-sg*.026*length)
            elif sg==1:continue
            for side_sign in [-1,1]:
                count=[2,3,5,7][j]
                for h in range(1,count+1):
                    t=(h-.311)/(count+1.)
                    pt=mix(foot,edge[k],t)+side*(-sg*.026*length*sin(pi*t))
                    total=[16.39,23.1,39.65,46.72][j]*q.uniform(.694,1.17)
                    d=total*(.43+.801*sin(pi*.939*t))
                    off=d*(side*side_sign+v*(.826/length))
                    tip=pt+off
                    line(pt,tip,.806 if j>=2 else .601,side_sign*q.uniform(-1.,2.))
                    for u0 in [.39,.607,.812]:
                        a=pt+u0*off
                        r=a+unit(off+side*side_sign*4.)*10
                        r+=v/length*q.uniform(-8.,9.)
                        hair.line(pts([a,r]),fill=187,width=2)
    shape.polygon(pts(contour),fill=255)
    # Pigment is rubbed off at the margin and catches in the hollows
    # beside each large vein.
    def channel(o):return np.array(o.resize((w,w),Image.Resampling.LANCZOS),float)/255.
    alpha=channel(m)
    minor=channel(c);major=channel(b)
    v,u=np.mgrid[:w,:w]+.5
    x=u*256./w-128
    y=v*256./w-57
    r=np.hypot(x,y)
    angle=np.arctan2(x,y)
    grit=cloud(w,7821+index,[(.43,.21),(.31,.94),(.521,2.96)])
    tint=cloud(w,611+index,[(.481,22.8),(.36,4.1),(.69,12.),(.34,35.32)])
    scale=cloud(w,234+index,[(.69,.615),(.547,1.914),(.18,5.711)])
    vein=major+.58*minor
    central=np.exp(-(r/23.)**2)
    br=gaussian_filter(major,2.373)
    trough=br-2.3*gaussian_filter(major,.6)
    d=distance_transform_edt(alpha>.5)
    edge=1.-ramp(d,.13,3.57)
    web=np.sin(angle*11-.17*tint+r*.011)
    warm=ramp(1.4*tint+.56*grit,-1.56,2.916)
    stain=ramp(grit+tint*.21+.416*scale,1.241,2.781)
    hue=rgb('77924b')+warm[:,:,None]*(rgb('c9bb4a')-rgb('77924b'))
    pale=rgb('fbe07c')
    hue+=(pale-hue)*(.7*major+.296*minor+.12*edge+.255*central)[:,:,None]
    hue*=np.maximum(.45,.969+.038*grit+.058*scale+.046*tint+.061*web-.212*trough-.391*stain)[:,:,None]
    thick=.00023*major+.000072*minor+.000131*br+.000042*grit+.00009*scale+.000238*web+.00025*tint
    thick+=.000151*edge
    thick*=ramp(d,-1.,2.7)
    # Pull one side of the blade toward the tip. Faint S-curves in
    # both axes keep the smaller branches off a perfect mirrored grid.
    i,j=np.mgrid[:w,:w]
    weight=np.clip(r/83.,0,1)
    dx=(4.63*np.sin(y*.0396-x*.0141+index)+2.47*np.sin(y*.089+x*.0581))*weight
    dy=(3.843*np.cos(x*.03622-y*.053+1.4*index)+2.265*np.sin(x*.079-y*.039))*weight
    bend=lambda a:map_coordinates(a,[i-dy,j-dx],mode='nearest',order=1)
    ink=np.dstack([bend(v) for v in [*np.moveaxis(hue,2,0),255.*alpha]])
    return ink,bend(thick)

def bleed(raw,alpha=None,n=98):
    a=raw[:,:,3] if alpha is None else alpha
    _,(i,j)=distance_transform_edt(a<101,return_indices=True)
    col=raw[i,j,:3]
    col[a>=101]=raw[a>=101,:3]
    val=Image.fromarray(np.rint(col).clip(0,255).astype('uint8')).quantize(n,dither=Image.Dither.NONE).convert('RGB')
    val.putalpha(Image.fromarray(np.where(a<21,0,np.where(a<100,78,np.where(a<177,190,255))).astype('uint8')))
    return val
@lru_cache
def green(lev=0):
    q=random.Random(83219)
    tiles=[blade(q,i) for i in range(2)]
    im=np.hstack([t[0] for t in tiles])
    depth=np.hstack([t[1] for t in tiles])
    # One completely separate strip for opaque stems. Even tiny
    # filtered polygons keep their bark clear of all leaf masks.
    if lev==0:
        area=np.pad(im,((0,0),(32,0),(0,0)),mode='constant',constant_values=255.)
        area[:,30:32,3]=0.
        return bleed(area),normals(np.pad(depth,((0,0),(32,0))),pixel=.129/CELL,sigma=.775,wrap=False)
    r=Image.fromarray(im.round().clip(0,255).astype('uint8'))
    s=108 if lev==1 else 52
    d=np.asarray(r.resize((2*s,s),Image.Resampling.LANCZOS))
    a=np.clip(d[:,:,3].astype(float)*1.18,0,255)
    s=22 if lev==1 else 12
    d=np.pad(d,((0,0),(s,0),(0,0)),constant_values=255)
    a=np.pad(a,((0,0),(s,0)),constant_values=255)
    a[:,s-2:s]=0.
    return bleed(d,a,n=44),None
