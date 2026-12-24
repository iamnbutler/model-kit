"""Draw boundaries for the few solid assets that need a second material.
Keep primitive attributes local to each boundary. No duplicated outside shell.
"""
from revolving import split,join
from mesh import *
import copy
class Finishes(Mesh):
    def __init__(self,base,**kw):
        super().__init__(**kw)
        self.finishes=[base]
    def next_material(self,entry):
        self.joint(len(self.faces),entry['name'],O,[])
        self.finishes.append(entry)
    def glb(self,name):
        doc,b=split(super().glb(name))
        a=doc['materials'][0]
        assert len(self.finishes)==len(doc['meshes'])
        primitives=[]
        materials=[]
        used=set()
        for j,(entry,shape) in enumerate(zip(self.finishes,doc['meshes'])):
            m=copy.deepcopy(a)
            for k,v in entry.items():
                if k=='pbrMetallicRoughness':m[k].update(v)
                else:m[k]=v
            used.update(m.get('extensions',{}))
            materials.append(m)
            p,=shape['primitives']
            primitives.append(dict(p,material=j))
        doc.pop('animations',None)
        doc['materials']=materials
        doc['meshes']=[dict(name=name,primitives=primitives)]
        doc['nodes']=[dict(name=name,mesh=0)]
        if used:doc['extensionsUsed']=sorted(used)
        return join(doc,b)

def clear(name='Pressed glass',ior=1.507,polish=.074,amount=.975,thickness=.0032,
          colour=(.713,.926,.871),depth=.052):
    ext=dict(KHR_materials_ior=dict(ior=ior),
             KHR_materials_transmission=dict(transmissionFactor=amount))
    if thickness:
        ext['KHR_materials_volume']=dict(thicknessFactor=thickness,
              attenuationColor=list(colour),attenuationDistance=depth)
    return dict(name=name,pbrMetallicRoughness=dict(roughnessFactor=polish,metallicFactor=0),extensions=ext)
