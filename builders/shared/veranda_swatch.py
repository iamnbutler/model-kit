"""One 256 square atlas for the cane seat under its blue throw.
Project only from the five original pieces. Isolate
occluded upholstery where a visible fold would otherwise repeat."""
from porch_colour import *
from cooltowel import full
from functools import lru_cache
from scipy.ndimage import gaussian_filter

@lru_cache(maxsize=2)
def bank():
    pieces=full(0)
    def color(i,select=None):
        return Plane(pieces[i],select)
    return dict(wood=color(0),brim=color(0,lambda t:t[:,:,2].mean(1)>.279),
        bed=color(1),linen=color(2),pillow=color(3),blue=color(4))
class Chart:
    def __init__(self,samples=4):
        self.page=np.zeros((256,256,3),'u1')
        self.page[:]=[172,131,88]
        self.mask=np.zeros((256,256),bool)
        self.axes={}
        self.samples=samples
        self.bank=bank()
    def rect(self,label,source,xy,wh,base,horizontal,down,axis,depth=1.2,relief=.24,gain=1.,contrast=1.,fill=False):
        x,y=xy
        w,h=wh
        p,q,r=[np.array(k)*.001 for k in [base,horizontal,down]]
        n=normal(np.array(axis))
        m=[self.bank[k]for k in source.split()]
        pic,alpha=crop(m,p+n*depth,q,r,n,w,h,aa=self.samples,soften=relief,fill=fill)
        raw=pic*gain
        if contrast!=1.:
            raw=np.maximum(.0,raw+(contrast-1.)*(raw-gaussian_filter(raw,(1.6,1.6,0.))))
        rgb=display(raw)
        u=np.array([x,y],float)
        self.axes[label]=lambda a:u+np.stack([np.clip((a*.001-p)@v*s/(v@v),.6,s-.6) for v,s in [(q,w),(r,h)]],1)
        self.place(rgb,x,y)
    def place(self,img,x,y,border=4):
        h,w=img.shape[:2]
        u=np.s_[y-border:y+h+border,x-border:x+w+border]
        assert not np.any(self.mask[u]),(x,y)
        self.mask[u]=True
        self.page[u]=np.pad(img,((border,border),(border,border),(0,0)),mode='edge')
    def uv(self,key,p):return self.axes[key](np.asarray(p))
    def assemble(self):
        self.rect('side','brim',(4,4),(103,48),[-679,544,0],X*1072,-Y*549,Z,relief=.33,fill=True,gain=1.09)
        self.rect('back','wood',(115,4),(63,48),[0,544,-360],Z*720,-Y*549,-X,relief=.28,fill=True,gain=1.05)
        self.rect('quilt','pillow',(186,4),(66,48),[-517,632,-273],Z*532,[286,-374,0],np.array([374.,286.,.0]),
                  relief=.29,gain=1.016,contrast=1.15)
        self.rect('top','bed linen',(4,60),(142,78),[-861,0,-430],X*1492,Z*888,Y,contrast=1.36,relief=.19,gain=1.027)
        self.rect('drape','bed linen',(4,146),(142,80),[-861,824,0],X*1492,-Y*835,Z,contrast=1.24)
        self.rect('pool','blue',(154,154),(98,72),[-656,0,366],X*703,Z*495,Y,contrast=1.58,relief=.47,gain=1.14)
        self.rect('curl','blue',(154,60),(98,51),[-385,550,0],X*412,-Y*562,Z,contrast=1.52,relief=.43,gain=1.091)
        self.rect('depth','blue',(154,119),(98,27),[0,571,187],Z*675,-Y*577,X,contrast=1.56,relief=.38,gain=1.13)
        # The arms are too narrow to take an orthographic bake. Sample
        # the stock and the bindings separately along their lengths.
        x,y=np.mgrid[.0:14.,.0:187.]
        z=.87+.15*np.cos((x-6.)*.334)+.064*np.sin(y*1.71+x*.09)+.021*np.cos(x*5.2+y*.92)
        z*=np.where((y%43.<8.),np.where(y%2,.71,1.08),1.)
        rgb=(z[:,:,None]*np.array([155,92,53]))+.815*np.sin(y[:,:,None])
        self.place(rgb.clip(0,255).astype('u1'),4,234)
        self.place(np.full((14,53,3),255,'u1'),199,234)
        self.axes['blank']=lambda a:np.broadcast_to([225.,241.],(len(a),2))
        return self
    def paint(self):
        a=Image.fromarray(self.page)
        return Pixels(a.quantize(172,dither=Image.Dither.NONE))
@lru_cache(maxsize=2)
def design():return Chart().assemble()
