"""Removable lining for a small display. A short, dark nap, crushed
where the border was pressed under the binding. No transparency.
The repeat is independent of the board and works on the return."""
from build import part
from mesh import Mesh,V,X,Y,Z,rgb,rect
from finish import Pixels
from closework import plane_field,Ground
from PIL import Image
import numpy as np
from functools import lru_cache
W,D,H=.547,.373,.0024
WELT=.0048
DYE=np.array([10.1,26.8,58.7])
@lru_cache
def fabric(l=0):
    n=192
    y,x=np.mgrid[:n,:n]
    nap=plane_field(n,7803,[(.118,.31,.39),(.057,.57,.94),(.041,1.23,4.19),(.026,6.2,14.2)])
    rub=plane_field(n,372,[(.028,.54,.31),(.02,2.17,1.61),(.011,17.34,8.79)])
    twist=2.*np.sin(.5*np.pi*(x+.26*np.cos(y*np.pi/6.)))*np.sin(y*np.pi*.5)
    c=DYE[None,None,:]*(1.+nap[:,:,None])+rub[:,:,None]*np.array([87.,63.,-49.])
    fleck=np.maximum(.0,nap-.182)*26.
    pix=Image.fromarray(np.uint8(np.rint(c+(twist+fleck)[:,:,None]).clip(4,137)))
    out=pix if not l else pix.resize((48,48),Image.Resampling.LANCZOS)
    return out.quantize([76,29][min(l,1)],dither=Image.Dither.NONE)
def blank(l=0):
    if l==2:m=Mesh(ao=.0,rough=.963)
    else:m=Ground(paint=Pixels(fabric(l)),ao=.0,rough=.947)
    n=[192.,48.,1.][l]
    colour=rgb('ffffff')if l<2 else rgb('0a1b3b')
    def face(p,c,side,top=True):
        a=np.array(p)
        if top:uv=a[:,[0,2]]*n/.172
        else:
            along=np.cross(Y,side)
            uv=np.stack([a@along,a[:,1]+.117],axis=1)*n/.172
        m.face(p,np.clip(c*colour,0.,255.),side,uv=uv)
    def course(i,h):
        # Small clipped corners leave room for the join at the rails.
        row=rect(W-2*i,D-2*i,(.0057-.38*i)if l<2 else .0)
        return np.array([[x,h,z]for x,z in row],float)
    lines=[(.0,.0,.24),(.0,H-.00046,.551),(.00068,H,1.088),
           (WELT-.00064,H,.826),(WELT,H-.00039,.279),(WELT+.00067,H,.757)]
    if l==1:lines=lines[:3]
    if l==2:lines=[lines[0],(.0,H,.47)]
    sections=[course(i,h)for i,h,c in lines]
    face(sections[0],.29,-Y)
    for row,(a,b)in enumerate(zip(sections,sections[1:])):
        for j in range(len(a)):
            t=(j+1)%len(a)
            direction=np.cross(Y,a[t]-a[j])
            direction/=np.linalg.norm(direction)
            face([a[j],a[t],b[t],b[j]],lines[row+1][-1],direction if not row else Y,bool(row))
    face(sections[-1],1.,Y)
    return m
def make(add):
    add('night-liner','Indigo velvet liner','Furniture','display tray cloth mat velvet gold gallery cabinet fabric felt jewellery',
        'A replaceable slip of deep indigo velvet. Place the underside at zero and rest objects on the nap at 2.4 mm. It fits within the brass bead of lb-velvet-dais.',
        blank,(-23.,55.),states=[('room','Counter','Short border and filtered cloth.',lambda:blank(1)),
                ('distant','Case','Plain nap at the same height.',lambda:blank(2))],
        summary='Opaque, with one repeating colour swatch. Short clipped corners and a pressed binding sit below the bearing surface.')
