"""A writing surface in oxblood morocco. Two wheels and a leaf tool.
Press a pair of warm metal lines and the small corner ornaments into
one leather field. The tooling affects relief, colour and reflectance.
No lettering or proprietary design. Dimensions in millimetres.
"""
from mesh import *
from finish import Pixels,Surface,normals,matte
from scipy.ndimage import gaussian_filter
from PIL import Image,ImageDraw
from functools import lru_cache
NAME='lb-oxblood-writing-pad'
SIZE=V(341.2,256.141)
H=8.17
RAD=26.
W=512
B=388
S=V(W,B)
CENTRE=V(W*.5,B*.5)
PITCH=1.396
EDGE='642d27'
INK='7a3229'
CRUMB='835c32'
TAN='e9b273'
OLD='53231b'
GRAIN='382619'
def t(v):return CENTRE+v/PITCH
def stamp():
    n=6
    im=Image.new('L',(W*n,B*n))
    d=ImageDraw.Draw(im)
    def stroke(line,c=255,width=1.48):
        xy=[tuple(np.rint(t(p)*n).astype(int).tolist())for p in line]
        d.line(xy,fill=c,width=round(n*width/PITCH),joint='curve')
    for x,w,r in [(10.33,1.477,247),(15.731,.914,197),(21.7,.714,141)]:
        a,b=t(-SIZE+x),t(SIZE-x)
        d.rounded_rectangle((*np.rint(n*a).astype(int),*np.rint(n*b).astype(int)),max(1.,(RAD-x)*n/PITCH),
                 outline=r,width=round(w*n/PITCH))
    def bloom(x,y):
        def trace(pts,w=1.43,c=211):
            def pivot(u,z):return (SIZE-V(u,z))*V(x,y)
            stroke([pivot(*p)for p in pts],c,w)
        def curve(a,r,u,v,count=29):
            return [a+r*V(cos(i),sin(i))for i in np.linspace(u,v,count)]
        # One ornamental curl is mirrored across the corner mitre.
        for sign in (1,-1):
            def run(pts,w=1.4,c=211):
                trace([p[::sign]for p in pts],w,c)
            a=np.array([V(22.,123.),V(26.,97.),V(31.,86.),V(39.,76.),V(51.,67.)])
            run(a,1.061,214)
            run(curve(V(49.,53.),13.841,1.422,-4.28),1.653)
            for j,u in enumerate([.0,.471,1.]):
                b=V(44.-10.*j,77.+j*15.)
                end=b+V(15.58,6.72)
                left=[b,V(b[0]+7.,b[1]+6.74),end,V(b[0]+6.31,b[1]-.072),b]
                run(left,2.37,237)
            run([V(25.,35.),V(32.,41.),V(37.,54.)],1.969,167)
            run([V(21.,127.),V(28.,136.),V(21.,146.)],1.7,193)
        for r,c in [(7.,189),(3.3,234)]:
            trace(curve(V(34.,34.),r,.0,tau),1.577,c)
        for b in [V(64.,66.),V(26.,163.),V(163.,26.)]:
            trace(curve(b,2.657,.0,tau),2.18,244)
    for x in (-1.,1.):
        for y in (-1.,1.):bloom(x,y)
    return np.asarray(im.resize((W,B),Image.Resampling.LANCZOS),float)/255.
@lru_cache(None)
def maps():
    rng=np.random.default_rng(8217089)
    sh=(B,W)
    def field(a):return gaussian_filter(rng.normal(size=sh),a)*a
    y,x=np.mgrid[:B,:W]+.5
    edge=np.abs((np.dstack([x,y])-CENTRE)*PITCH)-(SIZE-RAD)
    sdf=RAD-np.linalg.norm(np.maximum(edge,.0),axis=2)-np.minimum(.0,np.maximum(*edge.transpose(2,0,1)))
    relief=field(.687)
    dirt=field(19.)
    patch=field(5.3)
    grain=field(1.3)
    mark=stamp()
    # Wear runs over the two high points of each outer margin.
    shine=np.exp(-np.maximum(sdf,.0)/4.64)
    red=rgb(INK)*(1.+.093*dirt+.122*relief+.16*grain+.133*patch-.147*shine)[:,:,None]
    foil=mark*np.clip(.971+patch*.43+relief*.69,.0,1.)
    brass=rgb(TAN)*(.917+.157*grain+.054*dirt)[:,:,None]
    col=red+(brass-red)*foil[:,:,None]
    rough=.556-.333*foil-.187*shine+.071*relief
    orm=matte(rough,metal=np.clip(.017+foil*.791,.0,.882)).convert('RGB')
    grainheight=relief*.174+grain*.142+patch*.081-mark*.385
    bump=normals(grainheight,.93,.473,False).convert('RGB')
    base=Image.fromarray(np.rint(col).clip(0,255).astype('u1')).quantize(136,dither=Image.Dither.NONE).convert('RGB')
    return base,bump,orm
def contour(n,y,d):
    pts=[]
    for j,(x,z) in enumerate([(1.,1.),(1.,-1.),(-1.,-1.),(-1.,1.)]):
        for a in np.linspace(.0,pi*.5,n+1)+pi*.5*j:
            p=(SIZE-RAD)*V(x,z)+V(sin(a),cos(a))*(RAD-d)
            pts.append(V(p[0],y,p[1]))
    return np.array(pts)
def build(l=0):
    s=[1.,.375,.125][l]
    rgbmap,bump,orm=maps()
    image=rgbmap if l==0 else rgbmap.resize((round(W*s),round(B*s)),Image.Resampling.LANCZOS)
    m=Surface(rough=.487,paint=Pixels(image),normal=bump if l==0 else None,
          orm=orm if l==0 else None,repeat=False,relief=.512)
    levels=[[(.0,2.7,OLD),(1.26,.58,CRUMB),(2.43,.0,TAN),(3.47,.0,OLD),
           (5.71,.0,EDGE),(6.341,.6,GRAIN),(H,2.64,'ffffff')],
            [(.0,2.7,OLD),(1.97,.0,CRUMB),(6.41,.0,INK),(H,2.64,'ffffff')],
            [(.0,.0,GRAIN),(H,.0,'ffffff')]][l]
    unit=np.array(image.size)/S
    previous=None
    for h,d,k in levels:
        q=contour([5,3,1][l],h,d)*.001
        if previous is None:m.face(q,'886655',-Y,uv=(CENTRE+q[:,::2]*29.)*unit)
        else:
            for j in range(len(q)):
                i=(j+1)%len(q)
                pt=[previous[j],previous[i],q[i],q[j]]
                line=q[i]-q[j]
                n=V(-line[2],.0,line[0])
                col=blend(k,'ffffff',.637)
                tile=np.array([V(77.,87.),V(263.,87.),V(263.,91.),V(77.,91.)])*unit
                m.face(pt,col,n,uv=tile)
        previous=q
    m.face(q,'ffffff',Y,uv=t(q[:,::2]*1.e3)*unit)
    return m
def make(add):
    add(NAME[3:],'Oxblood writing pad','Stationery',
      'tooled gilt border leather red desk letter blotter writing pad mat stationery office',
      'A dark red leather desk pad with four pressed corners. Origin at bottom centre. Place paper at Y 8.17 mm. The long edges lie parallel to X.',
      build,(12.,44.),summary='Two narrow gilded rules, a bevelled edge and four pairs of leaves tooled into the leather.',
      base=('near','Close'),states=[('room','Room','Simple bevel and smaller print.',lambda:build(1)),
      ('distant','Distance','Low outline and a small leather map.',lambda:build(2))])
