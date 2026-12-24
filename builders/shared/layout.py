"""Expand a recipe into individual placements inside a larger arrangement."""
from build import KIT,part,ident
from mesh import *

def cluster(parts,x=0,y=0,z=0,yaw=0,scale=1,*,angles=None):
    T=V(x,y,z)
    Q=Rotation.from_euler('YXZ',(yaw,0,0) if angles is None else angles,degrees=True)
    for p in parts:
        q=dict(p)
        a=T+Q.apply(p.get('translation',[0,0,0]))*scale
        r=Q*Rotation.from_quat(p.get('rotation',[0,0,0,1]))
        s=np.array(p.get('scale',[1,1,1]))*scale
        if np.abs(a).max()>1e-7:q['translation']=a.round(7).tolist()
        else:q.pop('translation',None)
        if r.magnitude()>1e-7:q['rotation']=r.as_quat().round(8).tolist()
        else:q.pop('rotation',None)
        if np.abs(s-1).max()>1e-7:q['scale']=s.round(7).tolist()
        else:q.pop('scale',None)
        yield q

def placed(slug,*args,state=None,**kw):
    path=KIT/'recipes'/ident(slug)/'recipe.json'
    recipe=json.loads(path.read_bytes())
    parts=recipe['parts']
    if state is not None:
        selected, = (s for s in recipe['states'] if s['id'] == state)
        parts=selected.get('parts',parts)
    return list(cluster(parts,*args,**kw))
