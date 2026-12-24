"""Burred old brass, rubbed at the handle and dark at the neck. Gives
small hand fittings one tile for polish, roughness and the copper bloom.
"""
from finish import *
from closework import plane_field,quantise
from pavers import cloud,ramp
@lru_cache
def casting():
    n=128
    patina=cloud(n,691,[(.71,5.13),(.28,2.16),(.431,.724),(.541,14.7)])
    dots=cloud(n,394,[(.591,.251),(.352,.976),(.574,2.07)])
    mark=plane_field(n,147,[(.731,6.,.56),(.428,3.641,.464),(.331,13.624,.468)])
    rub=ramp(dots+mark*.75,.84,2.761)
    tarnish=ramp(-patina+mark*.18+.43*dots,1.316,2.06)
    spot=ramp(-dots*1.17+patina*.55,1.344,3.136)
    pits=ramp(dots-.509*mark,1.641,3.2)
    sheen=np.clip(.916+.042*mark+.089*patina+.024*dots-.089*pits+.089*rub,.78,.993)
    colour=rgb('fffcf5')*sheen[:,:,None]
    colour+=(rgb('95bdba')-colour)*(.363*tarnish)[:,:,None]
    colour*=1-.188*spot[:,:,None]
    field=.0000097*mark+.000018*patina-.000032*pits+.0000156*dots
    return quantise(colour),normals(field*.654,.046/n,sigma=.564),matte(.328+.062*dots+.174*tarnish-.17*rub+.106*pits,
             1-.14*pits-.198*spot,.881-.374*tarnish)
class Antique(Surface):
    def __init__(self):
        c,n,o=casting()
        super().__init__(paint=Pixels(c),normal=n,orm=o,rough=.406,metal=.739,ao=.019,occlusion=True)
    def face(self,p,c,side=None,uv=None,norm=None,smooth=None):
        if uv is None:
            q=np.asarray(p)
            normal=unit(np.cross(q[1]-q[0],q[-1]-q[0]))
            d=np.argmax(abs(normal))
            uv=q[:,[(d+1)%3,(d+2)%3]]*128/.046
        super().face(p,c,side,uv,norm,smooth)
def slotted(m,pt,out,r):
    # A slightly irregular slot. Nail orientation follows the casting.
    angle=(pt@V(511.,371.,827.))%pi-.37
    R=basis(out)
    a,b=R[:,0]*cos(angle)+R[:,1]*sin(angle),R[:,0]*sin(angle)-R[:,1]*cos(angle)
    h=r*.331
    m.cylinder(pt,pt+h*out,(r,r*.891),'be823e',6,caps=(False,True),smooth=True)
    o=pt+(h+.000011)*out
    m.face([o+r*(a*u+b*v) for u,v in [(-.756,-.149),(.752,-.106),(.74,.127),(-.742,.093)]],'402819',out)
