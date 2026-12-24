"""Read geometry from existing kit models to fit and position other parts."""
from mesh import *
from build import KIT, ident
from collections import defaultdict
from scipy.spatial.transform import Slerp


def path_for(slug):
    name, _, state = slug.partition(":")
    root = KIT / "originals" / ident(name)
    if state and state != json.loads((root / "metadata.json").read_bytes()).get("defaultState"):
        return root / "states" / (state + ".glb")
    return root / "model.glb"


class Model:
    def __init__(self,path):
        data=path_for(path).read_bytes()
        size=struct.unpack_from('<I',data,12)[0]
        self.doc=g=json.loads(data[20:20+size])
        b=memoryview(data)[28+size:]
        self.attrs=[]
        for a in g['accessors']:
            view=g['bufferViews'][a['bufferView']]
            dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f'}[a['componentType']])
            off=view.get('byteOffset',0)+a.get('byteOffset',0)
            n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
            self.attrs.append(np.ndarray((a['count'],n),dtype=dt,buffer=b,offset=off,strides=(view.get('byteStride',n*dt.itemsize),dt.itemsize)))
        self.tracks=defaultdict(dict)
        for clip in g.get('animations',[]):
            for c in clip['channels']:
                s=clip['samplers'][c['sampler']]
                times=self.attrs[s['input']].ravel()
                values=self.attrs[s['output']]
                t=c['target']
                prop=t['path']
                if prop=='rotation':
                    def play(x,rot=Slerp(times,Rotation.from_quat(values)),end=times[-1]):
                        return rot(max(0,min(x,end))).as_quat()
                else:
                    def play(x,ts=times,v=values):
                        return np.array([np.interp(x,ts,vs) for vs in v.T])
                self.tracks[t['node']][prop]=play
    def nodes(self,time=None):
        g=self.doc
        def place(idx,parent):
            node=g['nodes'][idx]
            d=dict(node)
            if time!=None:
                for p,f in self.tracks[idx].items():d[p]=f(time)
            t=np.eye(4)
            t[:3,:3]=Rotation.from_quat(d.get('rotation',[0,0,0,1])).as_matrix()*d.get('scale',1)
            t[:3,3]=d.get('translation',0)
            t=parent@t
            if 'mesh' in d:
                yield d['name'],d['mesh'],t
            for k in d.get('children',[]):yield from place(k,t)
        for n in g['scenes'][g.get('scene',0)]['nodes']:yield from place(n,np.eye(4))
    def geometry(self,time=None):
        for name,i,t in self.nodes(time):
            for prim in self.doc['meshes'][i]['primitives']:
                a=prim['attributes']
                p=self.attrs[a['POSITION']]@t[:3,:3].T+t[:3,3]
                yield name,p,self.attrs[prim['indices']].reshape(-1,3)

def intersections(tris,other,tol=2e-5):
    # Trace the edges of one triangle set against another.
    sc=EmbreeScene()
    tri=TriangleMesh(sc,np.ascontiguousarray(other,dtype='f'))
    start=tris.reshape(-1,3)
    rays=np.roll(tris,1,axis=1).reshape(-1,3)-start
    length=np.linalg.norm(rays,axis=1)
    rays/=length[:,None]
    dist=sc.run(np.ascontiguousarray(start+rays*tol,dtype='f'),np.ascontiguousarray(rays,dtype='f'),query='DISTANCE')
    ok=(dist>0)&(dist<length-2*tol)
    return start[ok]+rays[ok]*(dist[ok]+tol)[:,None]
def collide(a,b):
    return np.vstack((intersections(a,b),intersections(b,a)))
