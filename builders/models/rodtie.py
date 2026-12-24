"""The tie is a separate casting. It sits just shy of the underside
of the rib, so either piece can be replaced without shifting the
supports of the lights. The centre boss is free to take a pendant.
"""
from lanternarc import *
from shapely.geometry import box
from shapely.affinity import scale
from shapely import set_precision
NAME='lb-crown-tie'
WIRE=113.
BOTTOM=27.
XSTAY=2318.
EYE=V(3690.,458.)
def ring(c,r,w,n):
    a=tau*(np.arange(n)+.5)/n
    p=np.column_stack([np.sin(a),np.cos(a)])
    return Polygon(c+p*(r+w),[c+p*(r-w)])
def line(points,w):
    return LineString(points).buffer(w,cap_style='flat',join_style='mitre')
def prism(x,y,w,d):return box(x-w,y-d,x+w,y+d)
def solidframe(l):
    outline=Polygon(vault(DEPTH)).buffer(-.074,join_style='mitre')
    sides=[box(-4600.,WIRE-22.,4600.,WIRE+22.)]
    for j in [-1.,0.,1.]:
        x=XSTAY*j
        half=15. if j else 22.
        top=track(x)
        sides.append(box(x-half,70.,x+half,top+20.))
        sides.append(prism(x,119.,43. if j else 87.,59. if j else 92.))
        if not l:
            sides.extend([prism(x,246.,half+12.,24.),prism(x,top-82.,half+14.,38.)])
            length=231. if j else 321.
            centre=V(x,top-48.)
            for s in (-1.,1.):
                sides.append(line([centre-V(0.,length),centre+V(s*length,length*.376)],11.))
    # Cast a complementary pair of shoulders under the outside bays.
    # A wide wheel begins at the tie and touches the upper stay.
    one=[]
    a=EYE
    n=[24,16,8][l]
    one+=[prism(3260.,139.,1170.,11.),
          ring(a,317.,[21.,24.,31.][l],n),line([(2670.,119.),(3562.,track(3562.)+60.)],23.),
          line([(3813.,136.),(4347.,track(4347.)-52.)],18.)]
    if l!=2:
        one.append(line([(2842.,171.),(3164.,232.),(3331.,422.),(3456.,713.),(3499.,track(3499.)+33.)],12.))
        one.append(ring(a,91.,13.,16 if not l else 8))
        for j in range(8 if not l else 4):
            t=tau*(j+.5)/(8 if not l else 4)
            d=V(sin(t),cos(t))
            one.append(line([a+d*95.,a+d*313.],10.621))
        if not l:
            # A little returning spiral on either side of the wheel.
            for origin,turn,s in [(V(3119.,261.),.741,1.),(V(4101.,215.),-.871,-1.)]:
                theta=np.linspace(1.35,7.691,17)
                tip=np.column_stack([s*np.cos(theta+turn),np.sin(theta+turn)])
                pts=origin+tip*(np.linspace(148.,24.,len(theta)))[:,None]
                one.append(line(pts,10.9))
    else:one.append(line([a-302.*np.array([.0,1.]),a+301.*np.array([.0,1.])],18.6))
    half=unary_union(one)
    frame=unary_union([*sides,half,scale(half,xfact=-1.,origin=(.0,.0))]).intersection(outline)
    if frame.geom_type!='Polygon':
        pieces=sorted(solid(frame),key=lambda p:p.area,reverse=True)
        print('ties',l,'pieces',[(round(p.area,2),np.rint(p.bounds).tolist())for p in pieces],flush=True)
        frame=pieces[0]
    frame=set_precision(frame,.031)
    assert frame.geom_type=='Polygon' and frame.is_valid
    return frame
def build(l=0):
    m=shell()
    frame=solidframe(l)
    dz=16.
    course(m,frame,-dz,dz,IRON,DEEP,COPPER)
    if l!=2:
        for sign in (-1.,1.):
            z=sign*dz
            def casting(poly,c):
                start,end=sorted((z,z+sign*3.42))
                course(m,poly,start,end,c,BRONZE,LEAD)
            for s in [-1.,.0,1.]:
                x=s*XSTAY
                bead(m,x,120.,z,26.47 if s else 62.,z+sign*13.,(BAND,GOLD,GILT),8 if not l else 6)
                if not l:
                    for y in [219.,273.]:
                        w=(15. if s else 22.)-3.
                        casting(box(x-w,y-4.,x+w,y+4.),GOLD)
            for side in (-1.,1.):
                a=EYE*V(side,1.)
                casting(ring(a,317.,6.73,24 if l==0 else 16),GOLD)
                if not l:
                    casting(ring(a,91.,5.,16),BAND)
                    for left,right in [(112.,2226.),(2411.,4287.)]:
                        x=side*(left+right)*.5
                        casting(prism(x,112.,(right-left)*.5,3.1),BAND)
    return m
def make(add):
    add(NAME[3:],'Crown tie','Architecture',
        'beam gallery iron bracket span roof tie tension arch wheel truss conservatory wrought metal openwork',
        'Place at the same origin as an intermediate gallery rib. The three vertical stays take the shape of the underside of the arch. The lowest point of the centre boss is 27 mm above the wall heads.',
        build,(9.,11.),summary='A separate tie bar with two cast wheels. A line of brass on the wheel rims follows the raised edge of the arch.',
        base=('near','Close'),states=[('room','Room','Four spokes on each wheel.',lambda:build(1)),
            ('distant','Distance','Low openwork under a distant rib.',lambda:build(2))])
