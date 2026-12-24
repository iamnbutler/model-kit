"""Three open vessels for salt and cobalt glaze. A single spun skin per
piece. Radius and height pairs in millimetres, from the centre of the
foot to the well, with arc-length coordinates on the curved shoulder.
"""
from mesh import *
from finish import Surface
from brambleprint import glass
from flaxforms import outline

GINGER='bramble-jar'
BOTTLE='bramble-bottle'
BRUSH='bramble-pot'
SHAPES=(GINGER,BOTTLE,BRUSH)
RINGS={GINGER:(20,12,9),BOTTLE:(18,12,8),BRUSH:(20,14,10)}

def ginger(l):
    foot=[[(0,3.4),(43,2.3),(44,0),(48,0),(49.8,6)],
          [(0,0),(47,0),(49.8,6)],[(0,0),(49,0)]][l]
    body=[[(58.5,13),(72.7,31),(79.5,51),(81.7,71.3),(80.3,93.4),(75.7,111.2),
           (66.6,128),(53,139.9),(40.7,145.2),(35.4,148.)],
          [(71.5,29),(81.7,65.3),(78.1,101.7),(66.6,128),(35.4,148)],
          [(72.,30.),(81.7,72.),(73.,117.),(35.4,148.)]][l]
    neck=[[(34.22,150.8),(34.3,161),(35.85,163.4)],[(34.64,162.2)],[(35.2,162.6)]][l]
    lip=[[(35.7,164.9),(34.7,166.),(31.34,166.),(30.3,164.6)],[(35.32,166),(30.3,165)],[(30.7,166.)]][l]
    well=[[(30.,151.9),(32.2,146.),(51.,135.9),(63.,125.),(72.2,106.),(76.9,79.),
           (75.1,53.),(68.3,33.9),(52.,13.5),(43.,8.8),(0,8.8)],
          [(30.,146.),(67.,120.),(75.,82.),(69.1,42.9),(44.,9.),(0.,9.)],
          [(29.,145.),(48.,114.),(0.,74.)]][l]
    return foot,body,neck,lip,well

def flask(l):
    foot=[[(0.,4.3),(31.,2.82),(32.5,0.),(36.,0.),(38.,7.)],
          [(0.,0.),(35.,0.),(38.,7.)],[(0.,0.),(34.,0.)]][l]
    body=[[(45.7,14.),(53.1,26.4),(58.,46.7),(58.74,65.4),(57.69,79.8),
           (54.6,94.1),(50.1,106.),(42.7,117.8),(26.1,137.3),(21.2,146.),(19.61,156.)],
          [(54.1,30.4),(58.69,64.),(54.88,95.),(42.7,117.8),(24.3,140.4),(19.61,156.)],
          [(57.,36.),(58.3,78.),(47.,110.),(22.,143.),(19.61,156.)]][l]
    # Slender bottle with a collared neck and a flared pouring edge.
    neck=[[(19.42,171.5),(20.28,177.9),(23.1,181.4),(23.43,183.7),(21.21,186.4),
           (20.91,195.3),(23.5,203.76),(27.,208.)],
          [(20.2,178.),(22.8,182.4),(20.71,193.),(26.91,208.)],
          [(20.7,194.),(26.,209.4)]][l]
    lip=[[(27.15,210.38),(26.4,212.),(23.8,212.),(22.45,210.9)],
         [(26.,212.),(22.4,211.)],[(22.,212.)]][l]
    well=[[(18.52,202.),(16.81,194.),(16.61,177.),(15.46,163.),(16.5,144.),
           (39.8,113.),(48.25,93.2),(53.,65.6),(51.,43.1),(42.6,20.),(32.,9.8),(0.,9.8)],
          [(16.,195.),(15.32,149.),(37.,113.),(47.,81.),(47.,37.),(30.,9.),(0.,9.)],
          [(13.,148.),(0.,103.)]][l]
    return foot,body,neck,lip,well

def vase(l):
    foot=[[(0.,3.35),(41.,2.47),(42.85,0.),(46.,0.),(47.6,6.)],
          [(0.,0.),(45.,0.),(47.6,6.)],[(0.,0.),(46.,0.)]][l]
    body=[[(53.2,10.3),(61.3,17.8),(67.2,29.3),(69.3,43.3),(68.6,61.8),
           (65.6,77.5),(59.83,91.6),(51.,102.),(47.58,109.)],
          [(63.9,21.6),(69.1,44.3),(66.1,74.5),(59.83,91.6),(47.58,109.)],
          [(65.,24.),(69.,50.),(63.,86.),(47.58,109.)]][l]
    neck=[[(47.72,113.),(50.3,119.),(54.67,123.1)],[(48.,116.),(54.67,123.1)],[(54.,124.)]][l]
    lip=[[(55.64,125.),(54.71,127.),(52.38,127.),(51.54,126.14)],[(55.,127.),(51.,126.)],[(49.,127.)]][l]
    well=[[(47.2,122.),(43.4,114.),(43.46,108.7),(46.,101.4),(55.81,89.4),(61.36,73.),
           (64.,49.5),(62.,31.2),(54.,16.),(47.8,10.42),(42.,9.4),(0.,9.4)],
          [(43.4,114.),(43.9,106.),(58.,81.),(61.,38.),(49.,14.),(42.,9.4),(0.,9.4)],
          [(42.,106.),(55.,46.),(42.,9.4),(0.,9.4)]][l]
    return foot,body,neck,lip,well
def lathe(k,l=0):
    shape={GINGER:ginger,BOTTLE:flask,BRUSH:vase}[k]
    foot,body,neck,lip,well=shape(l)
    parts,zones=outline([('sole',foot),('paint',body),('border',neck),('lip',lip),('hollow',well)])
    rows=np.vstack(parts)
    n=RINGS[k][l]
    a=np.linspace(-pi,pi,n+1)
    base=np.stack([np.sin(a),np.zeros_like(a),np.cos(a)],axis=1)
    # Relative print density is a little lower on the narrow flask.
    u0={GINGER:.0,BOTTLE:.33203125,BRUSH:-.318359375}[k]
    points=np.stack([base*r+Y*h for r,h in parts])
    points[:,-1]=points[:,0]
    paint,orm=glass(l)
    m=Surface(paint=paint,orm=orm,rough=.277 if l!=2 else .314,repeat=True,ao=(.0091 if not l else .0))
    size=paint.image().width/512.
    dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(rows,axis=0),axis=1))]
    end=len(foot)+len(body)-1
    b=dist[len(foot)-1];q=dist[end];top=dist[end+len(neck)]
    height=parts[end+len(neck)][1]
    def uv(i,j,area):
        x=(j/n+u0)*512.
        if area=='paint':return V(x,187.94-182.*(dist[i]-b)/(q-b))
        if area=='border':
            if k==BOTTLE:
                # The collar splits the neck at a real ring of vertices.
                # Unroll the pinched part below the bead separately.
                return V(x,227.57-23.99*(parts[i][1]-182.)/(height-182.))
            return V(x,227.75-24.13*(dist[i]-q)/(top-q))
        if area=='throat':return V(x,240.+.4*(parts[i][1]-156.))
        if area=='sole':return V((j/n)*512.,238.+parts[i][0]*.18)
        if area=='hollow':
            well=dist[end+len(neck)+len(lip)]
            travel=(dist[i]-well)/(dist[-1]-well)
            return V(x,232.25+20.*travel**.613)
        return V(x,241.)
    def color(t,i,area):
        r,h=parts[i]
        if area=='sole':return 'c08a64'if h<3. else 'd8c4a3'
        if area=='lip':return ('976d3d'if k==GINGER else '475673'if k==BRUSH else '3c536c')
        if not r and area=='hollow':return 'c9b693'
        if area=='hollow':
            return tint('f8eedf'if l<2 else 'c2b5a5',.85+.145*h/parts[end][1])
        if area=='throat':
            return '8093ad' if h>177. else 'dfecf8'
        return 'fffdf6'if k==GINGER else 'ecf5fc'if k==BOTTLE else 'fff8ec'
    # Decimate the hidden shank and well radially. Keep a continuous
    # join between two sampling rates. The reduced body remains watertight.
    def trim(i):
        if n%2:return False
        r,h=parts[i]
        if h<4.4 and i<len(foot)-1:return True
        if i<=end+len(neck)+len(lip):return False
        if l==2:return False
        return h<({GINGER:151.,BOTTLE:204.,BRUSH:103.}[k])
    scale=[trim(i)for i in range(len(parts))]
    def at(i,j):return (i,j+int(bool(j%2) and scale[i]))
    for i,area in enumerate(zones):
        for j in range(n):
            poly=[at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)]
            if parts[i][0]==.0 or poly[0]==poly[1]:poly.pop(1)
            if parts[i+1][0]==.0 or poly[-1]==poly[-2]:poly.pop(-2)
            if len(poly)<3:continue
            q0=np.array([points[c]for c in poly])*.001
            if area=='sole':
                smooth='sole'+str(int(np.sign(parts[i+1][1]-parts[i][1])))
            elif area in ('paint','border'):smooth='body'
            else:smooth=area
            zone=area
            if k==BOTTLE and area=='border'and parts[i][1]<181.:
                zone='throat'
            uv0=np.array([uv(s,t,zone)for s,t in poly])*size
            hue=[color(t,s,zone)for s,t in poly]
            m.face(q0,hue,uv=uv0,smooth=smooth)
    return m
def make(add):
    for k,word,extra,info in [
      (GINGER,'Bramble jar','ginger bud tea caddy round shoulder',
       'A round-shouldered jar with a gold-brown lip, trailing blackberry canes and a recessed foot. The turned foot sits on Y zero.'),
      (BOTTLE,'Bramble bottle','long neck pour glaze bud vase slender',
       'A tall narrow bottle for one or two stems. Cobalt garland over a chalk-blue body and a raised collar just beneath the flared lip.'),
      (BRUSH,'Bramble brush pot','tools painter brushes handle well squat pot',
       'A bulbous brush pot with a flared lip and a broad flat well at 9.4 mm. The inner throat is 86 mm across.')]:
        add(k,word,'Kitchen','ceramics porcelain blue cobalt blackberry flower bramble china salt glaze firing vessel pot '+extra,info,
            lambda:lathe(k),(25.,14.2),states=[
              ('room','Room','Smaller transfer, reduced profile and full mouth.',lambda:lathe(k,1)),
              ('distant','Distant','Shaped silhouette and a small shared transfer.',lambda:lathe(k,2))],
            summary='A single shell. Shared salt-glaze transfer with a separate leaf band, a rounded rim and a hollow interior.')
