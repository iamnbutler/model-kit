"""Vegetable-tanned uppers, a double row of thread, leather insoles,
stacked heel and metal furniture share the same small strip. Finished
parts use one material and one draw even when the clasp catches light.
"""
from closework import *
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
from smallpress import rim
SHW,SHH=384,256
MET=V(28,11)
@lru_cache(None)
def cobbler():
    # Twice resolution to allow for the very fine cream stitching.
    y,x=(np.mgrid[:SHH*2,:SHW*2]+.5)*.5
    g=np.random.default_rng(66413)
    def noise(sy,sx=None):
        q=gaussian_filter(g.normal(size=y.shape),(sy,sy if sx is None else sx),mode='wrap')
        return q/q.std()
    grain=.651*noise(.53)+.417*noise(1.21)+.281*noise(2.54)
    stain=.566*noise(4.7)+.522*noise(14.)+.412*noise(35.4)
    crack=.85*noise(3.41,1.7)+.25*noise(.51)
    fleck=noise(.45)
    # Hair cell impressions from an irregular set of follicle triplets.
    dots=g.uniform((0.,0.),(SHW,SHH),(4316,2))
    points=np.vstack([dots,dots+(.891,.372),dots+(.511,1.03)])
    dist=cKDTree(points%(SHW,SHH),boxsize=(SHW,SHH)).query(np.stack([x,y],2))[0]
    hide=ramp(dist,.491,.013)
    line=map_coordinates(noise(.943,47.),[y*2.+1.44*noise(23,34)+.366*noise(4),x*2.],mode='grid-wrap',order=1)
    cut=map_coordinates(noise(2.5,48.),[y*2.+1.1*noise(7,49),x*2.],mode='grid-wrap',order=1)
    colour=np.clip(218+grain*10.-hide*45.+13.*stain+5.*fleck,126.,251.)
    texture=np.repeat(colour[:,:,None],3,axis=-1)*V(1.,.949,.892)
    z=.000039*grain+.000061*stain-.000062*hide+.000084*crack
    rough=.469+.033*stain+.031*grain+.04*hide
    metal=np.zeros_like(rough)
    area=np.logical_and(y>=160.,y<=201.)
    # Separate thin plies of the welt and laminated heel.
    groove=ramp(np.cos((y+.22*stain)*tau/5.13),.81,1.)
    z[area]=(.000068*line+.000032*cut+.000026*grain-.00015*groove)[area]
    texture[area]=np.clip((198+line*12.4+14.1*cut+8.41*grain-61*groove)[area,None],85,253)*V(1.,.893,.815)
    rough[area]=(.571-.031*line+.114*groove)[area]
    area=y>=202.
    texture[area]=np.clip((210+6.6*grain+3.2*stain)[area,None],110.,249)*V(1.,.937,.829)
    rough[area]=(.708+.047*grain)[area]
    # Pale waxed stitches in the welt and the turned edge of the vamp.
    for i,v in enumerate([32.,126.,140.,153.,208.,244.]):
        offset=y-v-.134*stain
        step=6. if i<2 else 4.8
        u=(x+i*2.136+.061*grain)%step
        seam=1.-ramp(abs(offset),.912,1.497)
        dot=1.-ramp(np.hypot(u-step*.141,offset),.432,1.12)
        thread=1.-ramp(np.hypot(np.maximum(abs(u-step*.5)-step*.248,0),offset+.121*np.sin(u)),.293,.616)
        z+=thread*.000493-seam*.00015-dot*.00017
        rough+=.043*seam+.092*thread
        texture*=(1.-.263*seam-.221*dot)[:,:,None]
        texture+=(rgb('fff5d6')-texture)*thread[:,:,None]
    # An embossed toe cap with a fan of blind punch marks, a fine
    # stepped seam and a pair of rivets at the counter. Locate the
    # pattern on the vamp in material space, not in the world.
    u=x-SHW*.5
    v=y-28.
    line=34.7+.0221*u*u+.822*np.cos(u*.62)
    band=(v>=0)&(v<=102.)
    on=band&(v>line)
    texture[on]*=V(.831,.789,.75)
    z[on]+=.000342
    rough[on]-=.058
    trim=1.-ramp(abs(v-line),.14,.973)
    st=1.-ramp(np.hypot((u+1.9)%3.8-1.9,v-line-3.27),.551,1.371)
    texture*=(1.-.49*trim*band+.281*st*band)[:,:,None]
    z+=(-.000477*trim+.000432*st)*band
    pits=[]
    for i in range(-7,8):
        t=i*.2673
        x0=14.1*sin(t)
        pits.extend([[x0,65.9-11.8*cos(t),1.24],[x0*1.31,65.-14.78*cos(t),.765]])
    for i in range(6):
        t=i*tau/6.
        pits.append([5.32*sin(t),63.+4.6*cos(t),1.43])
    pits.append([0,63.2,1.861])
    for s in (-1,1):
        for a in range(4):pits.append([(16+2.66*a)*s,70.3+3.25*a,1.364-.119*a])
        for a in range(3):pits.append([(23.+a*2.2)*s,67.7+1.28*a,.957])
    y0,x0=np.s_[140:246],np.s_[307:462]
    for a,b,r in pits:
        d=np.hypot(u[y0,x0]-a,v[y0,x0]-b)
        dot=1.-ramp(d,r*.484,r*1.13)
        z[y0,x0]-=.00092*dot
        texture[y0,x0]*=(1.-.711*dot+.144*(1.-ramp(abs(d-r*1.12),0.,.55)))[:,:,None]
        rough[y0,x0]+=.18*dot
    mask=y<23.
    z[mask]=0.
    texture[mask]=255.
    rough[mask]=.552
    metal[mask&(x>16.)]=.87
    rough[mask&(x>16.)]=.326
    def smaller(a):
        h,w=a.shape
        return np.mean(a.reshape(h//2,2,w//2,2),axis=(1,3))
    srgb=np.stack([smaller(q) for q in np.moveaxis(texture,2,0)],2)
    palette=quantise(srgb)
    normal=normals(smaller(z),pixel=.214/SHW,sigma=.41,wrap=False)
    orm=matte(np.round(37*smaller(smaller(rough)))/37,metal=smaller(smaller(metal)))
    return palette,normal,orm
class Tack(Surface):
    def __init__(self,level=0):
        if level==2:img=n=orm=None
        else:
            img,n,orm=cobbler()
            if level:
                img=img.convert('RGB').resize((144,96),Image.Resampling.LANCZOS).quantize(80,dither=Image.Dither.NONE)
                n=orm=None
        super().__init__(paint=Pixels(img) if img else None,normal=n,orm=orm,rough=.536,
           ao=(.0171 if not level else .009 if level==1 else .006),relief=.861)
        self.level=level
    def finish(self,left=True):
        factor=[1.,.375,0][self.level]
        if not left:
            a=Mesh()
            a.faces=self.faces;self.faces=[]
            self.put(a,scale=[-1,1,1])
        for p,c,uv,*_ in self.faces:
            p*=.001
            uv*=factor
        return self
    def glb(self,name):
        if self.paint is None:return Mesh.glb(self,name)
        return super().glb(name)
