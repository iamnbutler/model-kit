"""Finish a moving part with the same repeating tangent map as its frame.
One embedded set of images belongs to the material. The moving blocks
have their own bounds, vertex buffers and keys in parent-local space.
"""
from mesh import *
from finish import Surface,tangent_vectors
from revolving import split,join,accessor

def maps(g,b,normal=None,orm=None,relief=1.,repeat=True,occlusion=False):
    def texture(image):
        f=BytesIO()
        image.save(f,format='PNG',optimize=True)
        g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png'))
        g['textures'].append(dict(sampler=0,source=len(g['images'])-1))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=f.tell()))
        b.extend(f.getvalue())
        b.extend(b'\0'*(-len(b)%4))
        return dict(index=len(g['textures'])-1)
    def values(i,size=3,dtype='<f'):
        a=g['accessors'][i]
        v=g['bufferViews'][a['bufferView']]
        return np.frombuffer(b,dtype=dtype,count=a['count']*size,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,size).astype(float)
    material=g['materials'][0]
    if repeat:g['samplers'][0].update(wrapS=10497,wrapT=10497)
    if normal is not None:
        material.update(normalTexture=dict(**texture(normal),scale=relief))
        for mesh in g['meshes']:
            for p in mesh['primitives']:
                a=p['attributes']
                v=values(a['POSITION']);n=values(a['NORMAL']);uv=values(a['TEXCOORD_0'],2)
                f=values(p['indices'],1,'<u2').reshape(-1,3).astype(int)
                a['TANGENT']=accessor(g,b,tangent_vectors(v,n,uv,f),'VEC4')
                g['bufferViews'][-1]['target']=34962
    if orm is not None:
        tex=texture(orm)
        material['pbrMetallicRoughness'].update(metallicRoughnessTexture=tex,metallicFactor=1,roughnessFactor=1)
        if occlusion:material['occlusionTexture']=tex
class Finish(Surface):
    def glb(self,name):
        data=Mesh.glb(self,name)
        if self.paint is None:return data
        g,b=split(data)
        maps(g,b,self.normal,self.orm,self.relief,self.repeat,self.occlusion)
        return join(g,b)
