"""Shared model IDs and recipe placements in metres."""
from pathlib import Path
from scipy.spatial.transform import Rotation

KIT = Path(__file__).resolve().parents[2] / "kit"


def ident(k):
    return 'lb-'+k

def part(k,x=0,y=0,z=0,yaw=0,scale=1,*,angles=None,state=None):
    p=dict(id=ident(k))
    if state:p["state"]=state
    if x or y or z:p['translation']=[round(float(v),7) for v in [x,y,z]]
    if yaw or angles is not None:
        p['rotation']=Rotation.from_euler('YXZ',angles if angles is not None else (yaw,0,0),degrees=True).as_quat().round(8).tolist()
    if scale!=1:
        p['scale']=list(scale) if isinstance(scale,(list,tuple)) else [scale]*3
    return p
