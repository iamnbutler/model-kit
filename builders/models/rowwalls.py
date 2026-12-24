"""Street openings for houses on the same plot as the shops. The two
flanking walls share one insertion point. Central entrance 1.48 m wide.
"""
from mesh import *
from colors import *
from mortar import yardstone,facade,white
from terraces import ground,upper,W,D
from build import part
from finish import Pixels

def shrink(m,side=128):
    m.paint=Pixels(m.paint.image().convert('RGB').resize((side,side),Image.Resampling.LANCZOS).quantize(160,dither=Image.Dither.NONE))
    for f in m.faces:f[2][:]*=side/512
    return m

def returns(style='render',far=False):
    m=Mesh(paint=yardstone(),ao=.108,rough=.829)
    h=2.8
    for j,x in enumerate([-2.92,.74]):
        a=V(x,0,0)
        b=V(x+2.18,0,-.24)
        facade(m,a,X,2.18,h,'fff9eb',style,1,flip=bool(j))
        if far:continue
        facade(m,b,-X,2.18,h,'f4e7d8','render',1)
        for q,s in [(a,1),(b,-1)]:
            v=q-Z*.24*s
            m.face([q,v,v+Y*h,q+Y*h],'bd996d',-s*X,uvbox(16,14,33,235))
    if style=='brick':
        im=m.paint.image()
        crop=im.crop((0,0,512,256))
        crop.paste(im.crop((256,256,512,512)),(256,0))
        m.paint=Pixels(crop)
        for f in m.faces:
            if f[2].min(axis=0)[1]>257:f[2][:,1]-=256
    # The wall below a sill needs only part of the masonry sheet.
    x,y,w,h={'render':(0,0,256,256),'brick':(0,0,512,256),'sandstone':(0,0,512,256)}[style]
    if h<512:m.paint=Pixels(m.paint.image().crop((x,y,w,h)))
    if far:
        m.paint=Pixels(m.paint.image().convert('RGB').resize((w//3,h//3),Image.Resampling.LANCZOS).quantize(128,dither=Image.Dither.NONE))
        for f in m.faces:f[2][:]*=(w//3/w,h//3/h)
    return m

def shell(right=False,brick=False):
    src=ground('reverse' if right else 'middle','brick' if brick else 'render')
    m=Mesh(rough=.863,paint=yardstone())
    for face in src.faces:
        p,c,uv,norm,n,sm=face
        if np.allclose(p[:,2],0) and n@Z>.999 or np.allclose(p[:,2],-D) and n@Z<-.999 or any(
             np.allclose(p[:,0],k*W) and k*n@X>.999 for k in [-1,1]):
            m.faces.append(face)
    return shrink(m)

def make(add):
    add('paired-walls','Front room walls','Architecture','wall plaster brick ashlar sandstone residential facade infill terrace street house apartment threshold',
        'Convert a 5.84 m shopfront opening into two blank house walls with a 1.48 m door in the centre. Set at the floor. Place sills at X ±1.931 and Y 0.48.',
        returns,(24,13),base=('lime','Limewash'),states=[
            ('brick','Brick','Running bond and interior limewash.',lambda:returns('brick')),
            ('sandstone','Stone','Mottled ashlar.',lambda:returns('sandstone')),
            ('distant','Distant limewash','Omit the inside of the room.',lambda:returns(far=True)),
            ('distant-brick','Distant brick','Brick facing for an exterior.',lambda:returns('brick',True))])
    add('far-parlour','Distant ground storey','Architecture','terrace house distant wall shop opening street right passage bay mid house middle outside facade store ground floor shell lod',
        'A distant shell for mid-terrace houses or an end unit with a right-hand lane. Keep the same doors, shopfronts and placement as the full ground floor.',
        shell,(36,16),base=('middle','Mid terrace'),states=[
             ('right','Right return','Two 2 m openings face +X.',lambda:shell(True)),
             ('brick','Brick','Red brick party and yard walls.',lambda:shell(False,True))])
