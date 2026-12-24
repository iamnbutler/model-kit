"""Drawn glass. The two faces have continuous vertical ripples. A small
loop of entrained air interrupts the pull in a few places. Internal and
external bearing faces remain flat for accurate mounting and reflections.
"""
from finish import *
from closework import plane_field
from finishset import clear
from revolving import split,join
from pavers import cloud,ramp
@lru_cache
def pulls():
    n=256
    y,x=np.mgrid[:n,:n]+.5
    ripples=plane_field(n,264,[(.81,4.7,42.4),(.291,14.,65.1),(.051,.971,15.3)])
    ripple2=plane_field(n,373,[(.53,7.,27.),(.074,1.793,15.1)])
    grit=cloud(n,176,[(.61,.531),(.48,1.441),(.21,7.724)])
    waves=.000061*ripples+.000046*ripple2
    dust=1.2+.781*grit
    for a,b,r in [(196,188,1.77),(194,184,.75),(51,77,1.072),(78,145,.635)]:
        d=np.hypot(x-a,(y-b)/1.632)
        g=np.exp(-((d-r)/.54)**2)
        waves+=.000205*g
        dust+=12*g
    maps=normals(waves,.372/n,sigma=.716)
    ink=np.clip(rgb('fffefa')+V(-1.98,.16,.32)-dust[:,:,None],0,255)
    img=Image.fromarray(np.rint(ink).astype('uint8')).quantize(12,dither=Image.Dither.NONE)
    return img,maps

class Light(Surface):
    def __init__(self,thin=False,width=.0037,tone=.986):
        self.thin=thin
        self.tone=tone
        self.width=width
        im,n=pulls() if not thin else (Image.new('RGB',(4,4),'#ffffff'),None)
        super().__init__(paint=Pixels(im),normal=n,rough=.041,repeat=True,relief=.866,both=thin)
    def sheet(self,at,w,h,uv=(0,0),scale=.372):
        if self.thin:
            self.plane(at,w,h,'ffffff')
            return
        t=256./scale
        u,v=uv
        qr=uvbox(u*t,v*t,w*t,h*t)
        self.box(at,V(w,h,self.width),'ffffff',uvs={'Z':qr,'z':np.array(qr)[[1,0,3,2]]})
    def glb(self,name):
        g,b=split(super().glb(name))
        info=clear('Mouth-blown glass',ior=1.505,polish=.048,amount=self.tone,thickness=0. if self.thin else self.width,
           colour=(.864,.979,.896),depth=.068)
        p=g['materials'][0]
        p['pbrMetallicRoughness'].update(info['pbrMetallicRoughness'])
        p['extensions']=info['extensions']
        g['extensionsUsed']=sorted(p['extensions'])
        return join(g,b)
