"""Small local mechanisms. Each fixed or moving body can have several
finishes. Components that do not move relative to one another are joined
before export. A single set of textures is retained for the whole model.
"""
from mesh import *
from revolving import split,join,accessor
import assembly
class Mechanism:
    def __init__(self,bases):
        self.bases=bases
        self.bodies=[]
        self.body('Fixed')
    def body(self,name,pivot=O,rotations=None,translations=None,parent=0,angle=None):
        entry={}
        targets={}
        for path,step in [('rotation',rotations),('translation',translations)]:
            if step:
                data=np.array(step)
                t=data[:,0]
                assert t[0]==0 and (np.diff(t)>0).all()
                a=data[:,1:]
                if path=='rotation' and a.shape[1]==3:
                    a=Rotation.from_euler('YXZ',a,degrees=True).as_quat()
                targets[path]=(t,a)
        if angle is not None:entry['rotation']=Rotation.from_euler('YXZ',angle,degrees=True).as_quat().tolist()
        row={k:f() for k,f in self.bases.items()}
        self.bodies.append((dict(name=name,**entry),np.array(pivot),targets,parent,row))
        return row
    @property
    def fixed(self):return self.bodies[0][-1]
    def mount(self,parts,axis,at=O,onto=None):
        if onto is None:onto=self.fixed
        for k,group in parts.items():
            if group.faces:onto[k].put(group,at,axis)
    def blank(self):
        return {k:f() for k,f in self.bases.items()}
    def glb(self,name):
        header={k:[] for k in assembly.ARRAYS}
        header.update(asset=dict(version='2.0',generator='Model Kit / Lower Brindle',copyright='CC0-1.0'),
                      scenes=[dict(nodes=[0])],scene=0)
        dest=bytearray()
        images={}
        materials=[]
        geom=[]
        nodes=[]
        clip=dict(name='Movement',samplers=[],channels=[])
        for idx,(node,pivot,tracks,up,groups) in enumerate(self.bodies):
            node=node.copy()
            if idx:
                at=pivot-self.bodies[up][1]
                node['translation']=at.round(9).tolist()
                nodes[up].setdefault('children',[]).append(idx)
            else:
                node['name']=name if len(self.bodies)==1 else node['name']
                at=pivot
                assert np.linalg.norm(pivot)<1e-9
            for path,(t,a) in tracks.items():
                if path=='translation':a=a+at
                assert path in ['translation','rotation']
                node[path]=a[0].round(9).tolist()
                si=accessor(header,dest,t,'SCALAR',min=[0],max=[float(np.float32(t[-1]))])
                va=accessor(header,dest,a,'VEC4' if path=='rotation' else 'VEC3')
                clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=idx,path=path)))
                clip['samplers'].append(dict(input=si,output=va,interpolation='LINEAR'))
            primitives=[]
            for key,m in groups.items():
                if not m.faces:continue
                # The builder measures its components in one frame and
                # supplies pivots in that same rest space.
                if np.any(pivot):
                    n=self.bases[key]()
                    n.put(m,-pivot)
                    m=n
                g,b=split(m.glb(key))
                assert len(g['meshes'])==1 and 'animations' not in g
                g['materials'][0]['name']=key
                assembly.join(header,dest,g,memoryview(b),images)
                for prim in header['meshes'][-1]['primitives']:
                    mat=header['materials'][prim['material']]
                    if mat not in materials:materials.append(mat)
                    prim['material']=materials.index(mat)
                    primitives.append(prim)
            if primitives:
                node['mesh']=len(geom)
                geom.append(dict(name=node['name'],primitives=primitives))
            nodes.append(node)
        if clip['channels']:header['animations']=[clip]
        header.update(nodes=nodes,materials=materials,meshes=geom,buffers=[{}])
        return join({k:v for k,v in header.items() if v!=[]},dest)
