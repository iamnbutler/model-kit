"""Bake six orthogonal glTF views onto one opaque box. Intended for filled
objects that keep the same contact rectangle. Project little bevels, string,
catches, etc. into a padded atlas rather than making these into separate parts.
"""
from projectors import *

def six(m,lo,hi,density=224,pad=5,q=3,fill='96654b',relief=.124):
    size=np.array(hi)-lo
    at=mix(lo,hi,.5)
    w,h,d=np.maximum(4,np.round(density*size).astype(int))
    sheet=Image.new('RGB',(max(w,d)*2+pad*4,d+2*h+pad*6),'#'+fill)
    uvs={}
    for j,(ax,k,wx,hy,ry) in enumerate([(1,'Y',w,d,0),(2,'Z',w,h,d),(0,'X',d,h,d+h)]):
        for i,s in enumerate((1,-1)):
            N=np.eye(3)[ax]*s
            U=X if ax==1 else s*X if ax==2 else -s*Z
            B=np.stack((U,np.cross(N,U),N))
            copy=Mesh(paint=m.paint,ao=m.ao)
            copy.put(m,at=-B@at,R=B)
            a,b,c=np.abs(B)@size/2
            img=project(copy,(-a,-b,a,b),(wx,hy),fill,q=q,relief=relief)
            if hasattr(img,'light'):raise ValueError('Cannot remove emissive colour')
            pixels=np.array(img.image().convert('RGB'))
            tile=np.pad(pixels,((pad,pad),(pad,pad),(0,0)),mode='edge')
            x=i*(max(w,d)+2*pad);y=ry+j*pad*2
            sheet.paste(Image.fromarray(tile),(x,y))
            uvs[k if not i else k.lower()]=uvbox(x+pad,y+pad,wx,hy)
    out=Mesh(paint=Pixels(sheet.quantize(176,dither=Image.Dither.NONE)),rough=m.rough,metal=m.metal)
    out.box(at,size,'ffffff',uvs=uvs)
    return out
