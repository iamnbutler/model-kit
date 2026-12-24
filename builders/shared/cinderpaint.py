"""A small common sheet for a workshop. The bricks are lit in the scene.
Relief and roughness follow the same strikes, cavities and iron scale."""
from movable import *
from closework import ramp,plane_field,cloud,Pixels,quantise,matte,normals
from colors import *

@lru_cache(None)
def ash():
    n=512
    v,u=np.mgrid[:n,:n]+.5
    # One horizontal stretch covers the entire front. Keep mortar on the
    # same grid when a flat surface is split around a loading aperture.
    q=np.random.default_rng(4101)
    sand=cloud(n,441,[(.54,.41),(.33,1.23),(.19,2.17)])
    lump=cloud(n,182,[(.46,1.5),(.41,4.8),(.46,9.52),(.29,21.52)])
    rake=plane_field(n,616,[(.42,3.6,.58),(.22,9.3,1.3),(.33,12.,2.)])
    smoke=cloud(n,211,[(.49,2.),(.93,11.),(.73,39.)])
    # Distance to a softened brick boundary. One soldier breaks the bond
    # now and then, in a half-length pair.
    y=(v-9+.44*lump+.14*sand+.39*rake)/21.8
    x=(u-9-.32*lump-.38*sand)/48.+.5*(y//1%2)
    row=y.astype(int)+2;col=x.astype(int)+1
    pair=q.uniform(size=(32,18))[row,col]<.087
    a=(x*(1+pair))%1
    du=(abs(a-.5)-.5)*48./(1+pair)
    dv=(abs(y%1-.5)-.5)*21.8
    gouge=.56*ramp(sand*.71-lump,1.,1.9)
    edge=2.49+np.hypot(np.maximum(du+3.5,0),np.maximum(dv+3.5,0))-3.5+gouge
    skin=1.-ramp(edge,.41,1.76)
    lip=ramp(edge,-.97,.44)-ramp(edge,.44,1.21)
    pale=ramp(sand+smoke*.28,.89,2.2)
    rnd=q.random((32,18,3))[row,col,:]
    tile=(rgb('edd6b8')+rnd*V(9,17,9)-rnd[:,:,0:1]*V(41,47,45))
    drift=.992+.077*lump+.035*rake+.045*sand+.033*smoke-.121*gouge+.17*pale+.136*lip
    paste=rgb('927e66')*(1.+.085*lump+.133*sand)[:,:,None]
    base=paste+skin[:,:,None]*(tile*drift[:,:,None]-paste)
    height=skin*.0046+.00072*lip+.00049*sand+.00039*lump-.00178*gouge
    rough=.854+.034*sand+.042*lump-.076*lip
    ao=.724+.276*skin-.116*gouge
    metal=0.*v
    # A long strip of ferrous scale and a band of raw fired clay.
    pick=(u>400)
    scale=ramp(lump+.64*smoke+.47*sand+.24*rake,1.01,1.83)
    pits=ramp(-sand-.55*rake,.69,1.62)
    value=.862+.092*lump+.059*sand-.127*pits+.04*rake
    base[pick]=(value[:,:,None]*rgb('f7f8ff')-scale[:,:,None]*V(16,79,111))[pick]
    height[pick]=(.00039*sand-.00068*pits-.00037*scale+.00024*lump)[pick]
    metal[pick]=(.83-.676*scale-.14*pits)[pick]
    rough[pick]=(.462-.064*rake+.251*scale+.107*pits)[pick]
    ao[pick]=(.989-.13*pits)[pick]
    pick=(v>466)&(u<400)
    base[pick]=(rgb('fff8e9')*(.923+.062*lump+.085*sand-.168*gouge+.035*rake)[:,:,None])[pick]
    height[pick]=(.00061*lump+.00062*sand-.00096*gouge)[pick]
    rough[pick]=(.79+.069*lump)[pick]
    ao[pick]=(1.-.27*gouge)[pick]
    for pick,me,roughness in [((u>493)&(v<19),.81,.284),((u>493)&(v>492),.014,.749)]:
        base[pick]=255
        metal[pick]=me
        height[pick]=0.
        ao[pick]=1.
        rough[pick]=roughness
    def low(z,q=18):
        return np.rint(z.reshape(n//2,2,n//2,2).mean((1,3))*q)/q
    return quantise(base),normals(height,.0039,.531,False),matte(low(rough),low(ao,12),low(metal,10))

class Soot(Finish):
    def __init__(self,l=0):
        im,n,o=ash()
        if l:
            k=2 if l==1 else 4
            im=im.convert('RGB').resize((512//k,512//k),Image.Resampling.LANCZOS).quantize(97,dither=Image.Dither.NONE)
            n=None
            o=None if l>1 else o.convert('RGB').resize((96,96),Image.Resampling.BILINEAR).quantize(61,dither=Image.Dither.NONE)
        super().__init__(paint=Pixels(im),normal=n,orm=o,ao=.139,rough=.762,repeat=False,relief=.826,occlusion=o is not None)
        self.l=l
        self.k=im.width/512
    def wash(self,first,style):
        for p,c,uv,norm,N,k in self.faces[first:]:
            if style in ['stud','pale']:
                uv[:]=(503,9) if style=='stud' else (503,503)
            elif style in ['iron','clay']:
                # Planar cast across each face. Give straps, rails and
                # lintels the long side of the same atlas island.
                ax=np.argsort(np.ptp(p,axis=0))[-2:]
                pos=p[:,ax]
                if style=='clay':pos=pos[:,::-1]
                if style=='iron' and np.min(np.ptp(pos,axis=0))>.35:
                    pos=pos@np.array([[.966,.259],[-.259,.966]])
                a,b=pos.min(axis=0)
                cap=np.array([66.,489.] if style=='iron' else [373.,32.])
                size=np.minimum(np.ptp(pos,axis=0)*381.,cap)
                o=np.array([414.,11.] if style=='iron' else [12.,474.])
                phase=(p.mean(axis=0)[[2,0]]*5.12+a*3.27)%1
                uv[:]=o+(cap-size)*phase+(pos-(a,b))*size/np.maximum(.0001,np.ptp(pos,axis=0))
            elif style=='brick':
                if abs(N[1])>.85:a,b=p[:,0],p[:,2]+.75
                elif abs(N[2])>abs(N[0]):a,b=p[:,0],p[:,1]
                else:a,b=p[:,2],p[:,1]
                uv[:,0]=201+a*(384/1.52)
                uv[:,1]=445-b*(21.8/.094)
            else:raise ValueError(style)
            uv[:]*=self.k
    def stamp(self,material,method,*args,**kwargs):
        i=len(self.faces)
        getattr(self,method)(*args,**kwargs)
        self.wash(i,material)
