"""A single glTF node can turn about its own local origin.
Keep the static and rolling versions identical apart from the root track.
"""
from mesh import *

def split(data):
    n=struct.unpack_from('<I',data,12)[0]
    doc=json.loads(data[20:20+n])
    return doc,bytearray(data[28+n:])
def join(doc,body):
    doc['buffers'][0]['byteLength']=len(body)
    manifest=json.dumps(doc,separators=(',',':')).encode()
    manifest+=b' '*(-len(manifest)%4)
    header=struct.pack('<4s4I',b'glTF',2,len(manifest)+len(body)+28,len(manifest),0x4e4f534a)
    return header+manifest+struct.pack('<II',len(body),0x004e4942)+body
def accessor(doc,body,array,kind,**kw):
    assert len(body)%4==0
    x=np.asarray(array,dtype='<f')
    view=len(doc['bufferViews'])
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(body),byteLength=x.nbytes))
    body.extend(x.tobytes())
    doc['accessors'].append(dict(bufferView=view,componentType=5126,type=kind,count=len(x),**kw))
    return len(doc['accessors'])-1
def spin(data,axis,period,name):
    doc,b=split(data)
    assert len(doc['nodes'])==1 and 'animations' not in doc
    steps=np.linspace(0,1,5)
    q=Rotation.from_rotvec((steps*tau)[:,None]*unit(axis)).as_quat()
    t=accessor(doc,b,steps*period,'SCALAR',min=[0.],max=[float(np.float32(period))])
    a=accessor(doc,b,q,'VEC4')
    doc['animations']=[dict(name=name,channels=[dict(sampler=0,target=dict(node=0,path='rotation'))],samplers=[
        dict(input=t,output=a,interpolation='LINEAR')])]
    return join(doc,b)
