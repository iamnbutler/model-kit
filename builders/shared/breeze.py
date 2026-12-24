"""Turn the individual leaf blades about their stalks. Weighted poses
and shading frames are stored in glTF, without changing the stem topology.
Use only on growth near the camera. All other choices are static.
"""
from revolving import *
from scipy.ndimage import gaussian_filter
import random
WIND_TIME=6.8125
def add_targets(raw,shapes,times,weights,name):
    g,b=split(raw)
    assert not g.get('animations')
    assert len(g['nodes'])==1 and len(g['meshes'])==1
    mesh=g['meshes'][0]
    prim,=mesh['primitives']
    dest=prim.setdefault('targets',[])
    for frame in shapes:
        item={}
        for key,x in frame.items():
            a=np.array(x,dtype='<f')
            opt=dict(min=a.min(0).tolist(),max=a.max(0).tolist()) if key=='POSITION' else {}
            v=accessor(g,b,a,'VEC3',**opt)
            item[key]=v
            g['bufferViews'][g['accessors'][v]['bufferView']]['target']=34962
        dest.append(item)
    assert weights.shape==(len(times),len(shapes))
    mesh['weights']=weights[0].tolist()
    a=accessor(g,b,np.array(times),'SCALAR',min=[float(np.float32(times[0]))],max=[float(np.float32(times[-1]))])
    w=accessor(g,b,weights.reshape(-1),'SCALAR')
    g['animations']=[dict(name=name,channels=[dict(sampler=0,target=dict(node=0,path='weights'))],
        samplers=[dict(input=a,output=w,interpolation='LINEAR')])]
    return join(g,b)
def wind_weights():
    phase=np.linspace(0,tau,142)
    t=phase*WIND_TIME/tau
    # Two passing gusts and a gentler murmur that precedes the second.
    wave=.462+.285*np.sin(2*phase-.48)+.065*np.sin(7*phase+.42)+.084*np.sin(4*phase-.17)
    gate=(1.-np.exp(-(np.sin(.5*phase)/.181)**2))
    signal=wave*gate
    w=[]
    for phi in [0.,tau/3.,2*tau/3.]:
        turn=phase*6+.331*np.sin(phase*4)+.683*np.sin(2*phase)
        activity=np.maximum(0.,.414+.564*np.cos(turn-phi)+.149*np.sin(11*phase-phi))
        w.append(signal*activity)
    w=np.stack(w,1).clip(0.,1.)
    w=w/np.maximum(1.,w.sum(1)[:,None])
    w[0]=0;w[-1]=0
    return t,w
class Breeze:
    def __init__(self,m):self.m=m
    def glb(self,name):
        m=self.m
        raw=m.glb(name)
        g,b=split(raw)
        prim=g['meshes'][0]['primitives'][0]
        attrs=prim['attributes']
        def acc(k,dim,dt='<f'):
            a=g['accessors'][k];v=g['bufferViews'][a['bufferView']]
            return np.frombuffer(b,dtype=dt,count=a['count']*dim,offset=v.get('byteOffset',0)).reshape(-1,dim)
        f=acc(prim['indices'],1,'<u2').reshape(-1,3)
        data={k:acc(attrs[k],4 if k=='TANGENT' else 3)[:,:3].astype(float) for k in ['POSITION','NORMAL','TANGENT'] if k in attrs}
        starts=np.r_[0,np.cumsum([len(row[0])-2 for row in m.faces])]
        shapes=[{k:np.zeros_like(x) for k,x in data.items()} for j in range(3)]
        used=set()
        for j,(index,n,root,u,v,out,seed) in enumerate(m.segments):
            sel=np.unique(f[starts[index]:starts[index+n]])
            assert not (used&set(sel))
            used.update(sel)
            # Shift the peak towards the far end of a shoot. Taller and
            # younger leaves have a little more freedom than tucked ones.
            phase=root@V(3.4,-5.81,1.4)+seed*.173
            q=random.Random(seed*32)
            k=q.uniform(.7,1.18)
            e=unit(u+.364*v+out*q.uniform(-.41,.46))
            for i,angle in enumerate([0.,tau/3.,tau*2/3]):
                bend=.091+.149*np.cos(phase-angle)
                twist=.086*np.sin(phase-angle)
                a=Rotation.from_rotvec(k*(e*bend+v*twist)).as_matrix()
                for tag,arr in data.items():
                    pts=arr[sel]-(root if tag=='POSITION' else 0)
                    shapes[i][tag][sel]=pts@(a-np.eye(3)).T
        return add_targets(raw,shapes,*wind_weights(),'A little air')
