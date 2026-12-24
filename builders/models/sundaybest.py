"""Sunday linen drying out of the sun. Sew the panels in four pieces.
Take the straps all the way round the wood. The pivot matches the hook
on the notched beech hanger. +Z is the front of each garment.
No part of the hanger or wall belongs to the dress."""
from mesh import *
from build import part
from finish import Surface,Pixels,normals
from scipy.ndimage import gaussian_filter

# Width, length down the grain, depth, drift, fold strength and V in the swatch.
# Same UV rows on both garments at the waist and the hem.
FROCK=[(178.,214.,34.,0.,.152,12.),(180.,226.,33.,-.2,.145,20.),
 (183.,268.,37.,-.6,.221,43.),(184.,321.,45.,-1.7,.368,69.),
 (178.,371.,41.,-.9,.522,96.),(168.,426.,35.,2.8,.692,116.),
 (161.,448.,33.,3.9,.391,124.),(163.,451.,34.,4.1,.184,128.),
 (164.,475.,34.,5.5,.127,140.),(163.,479.,31.,5.3,.28,142.),
 (176.,505.,34.,6.3,.686,155.),(194.,569.,41.,6.6,.921,184.),
 (207.,657.,42.,4.1,1.123,228.),(221.,784.,42.,-3.,1.217,288.),
 (237.,922.,41.,-16.,1.197,361.),(258.,1087.,42.,-19.,1.214,449.),
 (271.,1194.,47.,-24.,1.459,491.),(272.,1206.,48.,-24.,1.163,500.)]
COLUMN=[(166.,236.,23.,0.,.182,124.),(166.,242.,24.,-.5,.201,128.),
 (167.,268.,24.,-1.,.212,140.),(166.,271.,23.,-1.4,.212,142.),
 (178.,299.,25.,-4.,.612,155.),(195.,371.,32.,-4.,.795,184.),
 (213.,424.,34.,-.5,.924,213.),(219.,531.,36.,2.8,.985,262.),
 (226.,639.,41.,3.7,1.012,312.),(221.,777.,44.,4.,1.132,374.),
 (219.,882.,44.,1.5,1.273,432.),(221.,981.,46.,-4.1,1.204,491.),
 (221.,996.,45.,-4.1,1.189,500.)]
ROWS=[[[0,1,3,5,6,7,8,9,10,11,13,15,16,17],[0,2,3,5,7,8,10,12,14,16,17],[0,3,7,8,11,14,17]],
      [[0,2,3,4,5,6,7,8,10,11,12],[0,2,4,5,6,8,10,11,12],[0,2,5,8,10,12]]]
TAPE=[.762,.812]
US=[[.0,.063,.153,.257,.363,.479,.582,.663,*TAPE,.864,.953,.99,1.],
    [.0,.157,.313,.474,.631,*TAPE,.905,.977,1.],
    [.0,.259,.522,*TAPE,.948,1.]]
# Heights of the first threads to touch the shoulder. The room hanger
# is missing one corner of the notch. The distant one is unnotched.
SLOT=[116.029,112.502,107.465]
DIP=[.005060,.005060,.004739]

@lru_cache(None)
def swatch(skirt):
    # Running stitches, a short row of diagonal pad stitches, and a
    # darker line where the bias binding turns over the neckline.
    h,w=512,160
    rng=np.random.default_rng(1966+int(skirt))
    y,x=np.mgrid[:h,:w]+.5
    def noise(ry,rx):
        a=gaussian_filter(rng.normal(size=(h,w)),(ry,rx),mode='wrap')
        return (a-a.mean())/a.std()
    nap=noise(.54,.52)
    thread=noise(7.54,.49)
    weft=noise(.52,6.37)
    crimp=noise(17.1,2.6)
    warp=np.cos(pi*x*.5+pi*y*.5)
    tooth=.48*nap+.461*thread+.25*weft+.26*crimp+.47*warp
    def bar(v,r):return np.clip(1.-np.abs(y-v)/r,0.,1.)
    value=.826+.026*tooth+.017*crimp
    depth=.000032*tooth+.000087*crimp
    for v in (125.,141.,494.5,499.5) if skirt else (12.,19.,125.,141.,494.5,499.5):
        value-=.261*bar(v,1.83)
        value+=.085*bar(v+1.64,1.23)
        depth-=.000614*bar(v,1.95)
    value-=.066*((y>125.5)&(y<141.5))
    for v in ((128.,138.,496.5)if skirt else(16.,128.,138.,496.5)):
        run=(np.cos(tau*x/5.)>-.184).astype(float)
        dash=bar(v,.968)*run
        value+=.291*dash
        depth+=.000382*dash
    # Little ivory shell button with two pierced holes and a thread bridge.
    bx=49.7 if skirt else 82.6
    radius=np.hypot(x-bx,y-133.)
    if skirt:
        value-=.32*bar(134.,6.4)*np.clip((8.16-radius)*.5,0.,1.)
        value=np.where(radius<4.21,1.,value)
        value=np.where(radius<3.39,.828,value)
        holes=((np.abs(x-bx)-1.44)**2+(y-133.)**2)<.837
        value[holes]=.24
        depth+=np.clip((4.63-radius)*.9,0.,1.)*.0028-.00121*holes
    a=np.clip(value[:,:,None]*V(255.,253.,248.),0.,255.)
    if skirt:
        a*=np.clip(1.-.2*np.exp(-.5*((x-50)/4.76)**2)*bar(137.7,2.4),.72,1.)[:,:,None]
    im=Image.fromarray(np.round(a).astype('uint8')).quantize(29,dither=Image.Dither.NONE)
    n=normals(depth,.00177,.47,wrap=False)
    return im,n
def cloth(skirt,l):
    if l==0:
        im,n=swatch(int(skirt))
        m=Surface(both=True,rough=.819,paint=Pixels(im),normal=n,relief=.774,repeat=False,ao=.022)
    else:m=Mesh(rough=.821,both=True,ao=.019 if l==1 else 0.)
    m.l=l
    m.skirt=skirt
    return m
def vtx(skirt,index,u,s):
    w,d,z,x,g,v=(COLUMN if skirt else FROCK)[index]
    # At the side seam the two sheets are a single, shared edge.
    a=abs(u)
    hem=np.clip((v-158.)/339.,0.,1.)
    seam=(max(0.,1.-a**3.39))**.525
    phase=1.8 if skirt else -.62
    fall=.53*math.sin(.01171*d+phase)-.46*hem
    fold=u*14.21+phase+.518*math.sin(3.241*u+.011*d)+.294*s+fall
    draw=math.cos(fold)
    tall=math.cos(1.792*fold+.967*u-1.388)
    billow=math.sin(7.54*u+phase+1.612*hem-.53*s)
    wave=9.4*draw+4.13*tall+6.411*billow
    # Give the lower hem more swing than the waist. The fall is
    # shallower toward the back to leave clearance at the wall.
    bulge=z+wave*g+(6. if s>0 else -4.)*hem*hem
    zc=3.4*math.sin(d*.021+u*7.4)*g+2.44*u*math.sin(.007*d)
    drift=x+.041*w*math.sin(u*pi)*hem
    lift=1.56*math.sin(6.2*u+2.47)*g
    if not skirt and index<=3:
        # Project the arm openings and the two curved necklines
        # into one row. Rear curve is higher at the centre.
        reach=max(.0,(.762-a)/.762)
        arm=max(.0,(a-.812)/.188)
        trim=(1. if index<2 else [.414,.074][index-2])
        lift+=trim*((85.2 if s>0 else 58.)*reach**1.784+47.24*arm**1.1)
    elif skirt:
        lift+=22.038*(1.-u*u)*max(.0,1.-.47*hem)+3.9*u
    lift+=hem**1.726*(7.11*math.sin(7.73*u+phase)+14.54*u*u+5.2*math.cos(11.75*u)+4.2*draw*seam)
    # A tiny bias at the seam prevents a mechanical, mirrored edge.
    point=V(drift+u*w,-d-lift,zc+seam*bulge*s)
    if skirt:
        col=rgb('4d4147'if index<4 else '493d44')
    else:
        col=rgb('9e5e44' if index<7 else '84462f'if index<=9 else '935238')
    gain=1. if (v<120. or v>153.)else .89 if index in ((3,)if skirt else(6,9))else 1.
    gain*=1.+.025*billow+.031*g*draw+.019*g*tall-.057*a**14
    return point*.001,col*gain,V(80.+77.1*u,v)
def strap(m,side,ends):
    # Warp each strap across both corners of the wooden shoulder.
    # Seat all states within 7 microns of the wood without intersection.
    l=m.l
    d=SLOT[l]
    width=15.15 if l else 13.84
    route=[(-22.,169.),(-16.17,137.),(-width,d+3.5),(-width,d),
           (width,d),(width,d+3.5),(16.17,137.),(22.,169.)]
    if l==1:route=[route[i]for i in [1,2,3,4,5,6]]
    if l==2:route=[(-19.2,142.),(-15.69,d),(15.69,d),(19.2,142.)]
    cols=rgb('4b3e45' if m.skirt else '9b5841')*(1. if not l else .832)
    anchors=np.array([[el[0]for el in ends[s]]for s in (-1,1)])
    first,last=anchors
    points=[first]
    for z,y in route:
        center=V(158.23,163.82)
        if y>=135.:
            t=(y-121.)/(abs(first[0,1])*1e3-121.)
            center=mix(center,abs(first[:,0]*1e3),t)
        points.append(np.array([V(side*x,-y,z)*.001 for x in center]))
    points.append(last)
    par=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.array(points).mean(1),axis=0),axis=1))]
    for i,(a,b)in enumerate(zip(points,points[1:])):
        ids=[0,1,1,0] if side<0 else [1,0,0,1]
        r=np.vstack((a[ids[0]],a[ids[1]],b[ids[2]],b[ids[3]]))
        m.face(r,cols,uv=V(61,184)+np.c_[np.array(ids)*4.,par[[i,i,i+1,i+1]]*560.],smooth=('strap',side))
def garment(skirt=False,l=0):
    m=cloth(skirt,l)
    rows=ROWS[int(skirt)][l];u=np.array(US[l])
    use=np.r_[-u[:0:-1],u]
    handles={-1:{},1:{}}
    for s in [1,-1]:
        panels=[[vtx(skirt,i,t,s)for t in use]for i in rows]
        for side in [-1,1]:
            handles[side][s]=[panels[0][int(np.where(use==side*k)[0][0])]for k in TAPE]
        for i,(a,b)in enumerate(zip(panels,panels[1:])):
            for j in range(len(a)-1):
                line=[a[j],b[j],b[j+1],a[j+1]]
                if s<0:line.reverse()
                p,c,uv=[np.asarray(list(z))for z in zip(*line)]
                if skirt and not l and s>0 and max(uv[:,1])<=142.:
                    button=np.exp(-.5*((uv[:,0]-50.)/10.8)**2)
                    c+=np.outer(button,V(26.,21.,18.))
                m.face(p,c if not l else c*.83,uv=uv,smooth=('panel',s))
    for side in [-1,1]:strap(m,side,handles[side])
    return m
def pair(skirt=False,l=0):
    state=[None,'room','distant'][l]
    height=DIP[l]
    return [part('oak-peg',state=state),
            part('beech-hanger',.0,height,.07546,state=state),
            part('evening-column' if skirt else 'summer-frock',.0,height,.07546,state=state)]
def make(add):
    for skirt,key,title,desc in [(False,'summer-frock','Linen sundress','A brown linen frock with a deep curved neckline, narrow bias binding and a softly gathered hem.'),
                              (True,'evening-column','Walking skirt','A long charcoal skirt with hidden hanging tapes, a little button on the waistband and a double-turned hem.')]:
        kind='long hanging clothes garment skirt charcoal wool waistband dress wardrobe sewing' if skirt else 'dress frock russet brown linen clothing fashion hanging garment straps sundress wardrobe sewing'
        add(key,title,'Objects',kind,desc+' Centre the origin on the brass hook of the corresponding notched hanger.',
          lambda skirt=skirt:garment(skirt),(17.,6.),
          summary='Pivot is the 32 mm rail centre. The garment includes both straps. Use the matching distance on the notched coat hanger.',
          base=('near','Close'),states=[('room','Room','A plain weave with the same silhouette and contacts.',lambda sk=skirt:garment(sk,1)),
          ('distant','Distant','A short loop and a single break at the waist.',lambda sk=skirt:garment(sk,2))])
    add('summer-frock-at-rest', 'Linen sundress on a peg', 'Objects',
        'dress frock russet brown linen clothing fashion hanging garment straps sundress wardrobe sewing hook peg oak hanger low-poly',
        'One russet dress on a notched beech hanger. Put the socket against the wall, facing +Z.',
        pair(False, 0), (27.0, 5.0),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'One russet dress on a notched beech hanger. Put the socket against the wall, facing +Z.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', pair(False, 1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', pair(False, 2)),
        ])
    add('evening-column-at-rest', 'Walking skirt on a peg', 'Objects',
        'long hanging clothes garment skirt charcoal wool waistband dress wardrobe sewing hook peg oak hanger low-poly',
        'One long skirt on a notched beech hanger. Put the socket against the wall, facing +Z.',
        pair(True, 0), (27.0, 5.0),
        summary='Editable arrangement. Repeated parts share geometry.',
        creatorModel='6.3 Astra',
        states=[
            ('near', 'Near', 'One long skirt on a notched beech hanger. Put the socket against the wall, facing +Z.'),
            ('room', 'Room', 'Lighter parts at the same placements, for the far side of a room.', pair(True, 1)),
            ('distant', 'Distant', 'Distant parts at the same placements, for views across a street.', pair(True, 2)),
        ])
