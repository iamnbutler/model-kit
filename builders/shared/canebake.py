"""Project a near cane assembly onto a simpler room silhouette.
No camera light, scenery, studio highlights or vignette. The small scale
means individual spaces are resolved into the colour of the neighbouring cane.
"""
from mesh import *
from finish import Pixels
from projectors import tolinear,tosRGB
from scipy.ndimage import map_coordinates
class Source:
    def __init__(self,m):
        self.p,self.n,self.c,self.u,self.f=m.arrays()
        self.c=self.c.astype(float)[:,:3]/255.
        rgba=np.asarray(m.paint.image().convert('RGBA'),float)
        self.image=tolinear(rgba[:,:,:3])*(.47+.53*rgba[:,:,3:]/255.)
        self.source=EmbreeScene()
        self.owner=TriangleMesh(self.source,np.ascontiguousarray(self.p[self.f],dtype='f'))
    def frame(self,base,u,v,z,near,extents,size,n=4):
        # Project in quadrature. near is the front clip in local coordinates.
        # Clip out the arms for the projections on the flat seat and back.
        w,h=size
        a,b,c,d=extents
        def uv(q):
            rel=q-base
            return np.column_stack(((rel@u-a)*(w/(c-a)),(d-rel@v)*(h/(d-b))))
        y,x=np.mgrid[:h*n,:w*n].reshape(2,-1)+.5
        pts=base+(a+(c-a)*x[:,None]/(w*n))*u+(d-(d-b)*y[:,None]/(h*n))*v+z*near
        ray=np.ascontiguousarray(np.broadcast_to(-z,pts.shape),dtype='f')
        orig=np.ascontiguousarray(pts,dtype='f')
        hidx=self.source.run(orig,ray,query='INTERSECT')
        t=self.source.run(orig,ray,query='DISTANCE')
        use=(hidx>=0)&(t<near+.102)
        idx=self.f[hidx[use]]
        q=(orig[use]+ray[use]*t[use,None]).astype(float)
        a0,b0,c0=self.p[idx].astype(float).transpose(1,0,2)
        # Robust 3D barycentric coordinates on curved rails and turned ends.
        x=b0-a0;y=c0-a0;r=q-a0
        dot=lambda a,b:np.einsum('ij,ij->i',a,b)
        cross=np.cross(x,y)
        length=dot(cross,cross)
        assert length.min()>1e-26
        b1=dot(cross,np.cross(r,y))/length
        c1=dot(cross,np.cross(x,r))/length
        weight=np.column_stack((1.-b1-c1,b1,c1))[:,:,None]
        val=lambda a:(a[idx]*weight).sum(axis=1)
        st=val(self.u)
        col=np.stack([map_coordinates(f,(st-.5)[:,::-1].T,order=1,mode='grid-wrap') for f in self.image.transpose(2,0,1)],1)
        color=np.tile(tolinear(rgb('71432b')),(len(pts),1))
        normal=val(self.n)
        fold=.721+.279*np.abs(normal@z)
        color[use]=val(self.c)*col*fold[:,None]
        img=tosRGB(color.reshape(h,n,w,n,3).mean((1,3)))
        return img,uv
def finish(lo,hi):
    from lounging import HIP,KNEE,DECK,TOE,EDGE,SKY,BASE,ARM,BACK,PAD,UP
    field=Source(hi)
    blank=np.tile(rgb('794724'),(262,248,1))
    slots={}
    def sheet(name,at,size,*args):
        img,project=field.frame(*args,size)
        x,y=at;w,h=size
        slots[name]=lambda q:project(q)+V(x,y)
        blank[y-3:y+h+3,x-3:x+w+3]=np.pad(img,((3,3),(3,3),(0,0)),mode='edge')
    sheet('side',(4,4),(205,100),O,X,Y,Z, .49,[-.92,0,.92,.9])
    sheet('seat',(4,111),(154,92),DECK*Y,X,-Z,Y,.051,[KNEE,-.41,.914,.41])
    sheet('slope',(165,111),(79,92),HIP,UP,Z,PAD,.058,[-.011,-.412,.764,.412])
    sheet('toe',(4,210),(96,48),TOE*X,-Z,Y,X,.091,[-.41,0,.41,.413])
    sheet('back',(107,210),(92,48),BACK*X,Z,Y,-X,.162,[-.412,0,.412,.77])
    m=Mesh(paint=Pixels(Image.fromarray(blank.round().clip(0,255).astype('uint8')).quantize(136,dither=Image.Dither.NONE)),rough=.557,both=True)
    for p,c,uv,norm,n,group in lo.faces:
        x,y,z=p.mean(0)
        # Re-use bilateral rails. Side projection also supplies every foot.
        if y<.145:key='side'
        elif abs(n[2])>.62:key='side'
        elif n[0]>.81 and x>.76:key='toe'
        elif n[0]<-.6 and x<-.7:key='back'
        elif np.max(p[:,1])>.53 and abs(n@PAD)>.811 and abs(z)<.31:key='slope'
        elif n[1]>.966 and y<.327 and abs(z)<.33:key='seat'
        elif n[1]>.702 and abs(z)>.35:
            key='side'
            p0=p.copy()
            p0[:,1]-=np.clip((.398-abs(p0[:,2]))*.624,0,.036)
            m.face(p,'fffaf2',uv=slots[key](p0))
            continue
        else:key='side'
        tinting=1.0 if y>.16 or abs(n[2])>.5 else .9
        m.face(p,tint('ffffff',tinting),uv=slots[key](p))
    return m
