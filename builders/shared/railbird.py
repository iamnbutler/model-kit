"""Closed teapot for the rear of a dresser.

Draw both sides on one small sheet. At this scale remove the lining,
lid seam and vent, keeping the dome and the hole through the grip.
Carry a flat panel across each pole of the belly, draw the grip out
of two of these panels and the spout from the panel opposite.
"""
from boughform import *
from branchglaze import sheet,Image,Surface,Pixels,TILE
from math import radians
from functools import lru_cache

CLOSED=['dresser','street']
@lru_cache
def porcelain(small):
    # Build separate tree, band and dome swatches before reducing.
    # Leave the surround pearl white to keep adjacent mips quiet.
    w,h=(88,44) if small else(216,104)
    fields=dict(side=(2,2,84,19),dome=(2,24,39,8),gold=(48,25,9,7),blue=(64,25,15,7),
       cream=(3,36,11,5),inside=(22,36,12,5),grip=(44,36,14,5),bill=(70,36,9,5)) if small else dict(
       side=(4,4,208,45),dome=(4,55,111,22),gold=(5,85,20,12),blue=(36,85,30,12),
       cream=(75,85,19,12),inside=(108,85,21,12),grip=(143,57,29,38),bill=(181,57,30,38))
    im=Image.new('RGB',(w,h),(248,243,232))
    data=[Image.fromarray(np.rint(sheet(j)[0]).astype('u1'))for j in (False,True)]
    for k,(x,y,u,v) in fields.items():
        color={'gold':(223,171,96),'blue':(22,53,99),'cream':(248,243,232),'inside':(49,41,40)}.get(k)
        if small and k in ('grip','bill'):color=(230,228,219)
        if color:
            im.paste(color,(x-1,y-1,x+u+1,y+v+1))
        else:
            j=int(k=='dome')
            a,b,c,d=TILE[j]['lid'if j else k]
            piece=data[j].crop((a,b,a+c,b+d))
            reduced=piece.resize((u,v),Image.Resampling.LANCZOS)
            if small:
                # A narrow stroke can occupy less than half a texel.
                # Retain a little of the darkest fleck at this size.
                from PIL import ImageEnhance
                reduced=ImageEnhance.Contrast(reduced).enhance(1.269)
            im.paste(reduced,(x,y))
    pic=im.quantize(36 if small else 83,dither=Image.Dither.NONE)
    return Pixels(pic),fields

# Bottom and shoulder use the silhouette radius. The poles are
# bevelled into a plane. Equal-angle arcs preserve the painted lines.
def rail(n,r,y):
    if not r:return turn(0,.0,y)
    t=np.arange(n)
    phi=(t+.5)*tau/n
    v=r*(1.+.29*(1./cos(pi/n)-1.))
    q=np.column_stack([v*np.cos(phi),y+0.*t,v*np.sin(phi)])
    u=(t+.5)/n
    u[0]=.0
    return ring(q,u)
def wall(small,d):
    n=8 if small else 10
    a=n//2-1
    ringplan=[(.0,.0,'cream'),(36.836,.0,'cream'),(39.,7.,'gold'),
      (54.,17.,'side'),(65.762,41.125,'side'),(64.872,57.,'side'),(51.,81.,'side'),
      (39.,89.,'side'),(41.,99.1,'blue'),(40.619,104.873,'gold'),(10.1,116.917,'dome'),
      (10.239,131.648,'blue'),(.0,133.592,'gold')]
    stations=[0,1,3,4,5,6,8,10,11,12] if small else list(range(len(ringplan)))
    rows={i:rail(n,*ringplan[i][:2])for i in stations}
    # Pull the mouth of the spout out of a narrower patch. The
    # cut sits higher than the heel of the handle on the other side.
    # Each displaced corner stays on the thrown surface.
    for j,y,run,w in ((3,24.21,59.051,13.577),(4,52.516,65.241,13.917)):
        for g in [a,a+1]:
            z=w if g==a else -w
            rows[j].xyz[g]=V(-sqrt(run*run-z*z),y,z)
            rows[j].u[g]=.5-atan2(z,sqrt(run*run-z*z))/tau
    gaps={4:[n-1,a],6:[n-1]}
    ports={}
    for i,j in zip(stations,stations[1:]):
        tile=ringplan[j][2]
        if tile=='side':
            v,w=[min(1.,max(.0,(ringplan[k][1]-7.)/82.))for k in [i,j]]
        else:v,w=.0,1.
        g='belly' if 1<j<=7 else 'neck' if j in [8,9]else 'dome' if j==10 else 'button' if j==11 else 'end'
        d.band(rows[i],rows[j],tile,g,v,w,gaps.get(j,()))
        for k in gaps.get(j,()):
            s=1 if k==n-1 else -1
            left,right=[k+1,k] if s==1 else [k,k+1]
            p=[rows[j].at(left),rows[j].at(right),rows[i].at(right),rows[i].at(left)]
            ports[j*s]=ring(p,np.arange(4)*.25)
    return ports
def port(x,y,r,a,w,h):
    # A controlled four-corner profile, with the first corner at
    # +Z and above the centre. The same phase goes round each turn.
    t=radians(a)
    u=V(-sin(t),cos(t),.0)*h
    b=Z*w
    c=V(x,y,.0)+r*V(cos(t),sin(t),.0)
    return ring(c+np.stack([b+u,-b+u,-b-u,b-u]),np.arange(4)*.25)
def pull(d,openings,small):
    a=openings[-4]
    path=[(-69.347,39.,.0,-9.,12.61,12.273),
          (-87.18,48.26,.0,-46.,10.714,10.73),
          (-98.164,77.,.0,-66.237,6.67,7.241),
          (-112.183,96.531,.0,-35.,6.846,6.951),
          (-129.42,103.416,.0,-24.4,7.52,7.638)]
    seq=[1,2,4]if small else range(len(path))
    t=.0
    for index in seq:
        b=port(*path[index])
        f=(index+1.)/len(path)
        d.band(a,b,'bill','spout foot'if not t else'neck',t,f)
        t=f;a=b
    if not small:
        b=port(-129.42,103.416,-1.,-24.4,4.827,5.287)
        d.band(a,b,'gold','bead')
        a=b
    # The only shadow colour in the proxy is the bore itself.
    d.band(a,ring([V(-126.426,102.776,.0)]),'inside','hole')
    p=openings[6]
    arch=[(65.,81.,.0,23.,6.71,5.081),(91.,93.7,.0,-1.,7.31,5.036),
      (105.374,87.,.0,-48.,6.631,4.661),(109.,69.,.0,-99.1,5.534,4.894),
      (98.,50.317,.0,-135.,5.234,4.327),(68.,31.,.0,-152.,6.531,4.743)]
    seq=[0,1,3,4,5]if small else range(len(arch))
    t=.0
    for j in seq:
        b=port(*arch[j])
        f=(j+1.)/(len(arch)+1.)
        d.band(p,b,'grip','top root' if not t else 'grip',t,f)
        t=f;p=b
    end=openings[4]
    q=ring(end.xyz[[3,2,1,0]],end.u)
    d.band(p,q,'grip','heel root',t,1.)
class Crockery(Clay):
    def normals(self):
        # A low-sided port has adjacent facets at conspicuously
        # different angles. Preserve shared shading through the
        # bend. Constrain the average to face all incident facets.
        p,uv,g,_=self.arrays()
        a=unit0(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
        n=super().normals()
        ids=np.argwhere((n*a[:,None]).sum(2)<.32)
        for i,k in ids:
            mask=(g[:,None]==g[i])&np.all(abs(p-p[i,k])<1.e-6,axis=2)
            incident=a[mask.any(1)]
            v=n[i,k].copy()
            for _ in range(155):
                diff=.343-incident@v
                if diff.max()<1.e-7:break
                v=unit0(v+np.maximum(.0,diff)@incident/max(1,(diff>.0).sum()))
            n[mask]=v
        return n
@lru_cache
def skin(small):
    d=Crockery()
    pull(d,wall(small,d),small)
    return d.close()
def model(small):
    source,fields=porcelain(small)
    return skin(small).into(Surface(rough=.256,paint=source,repeat=False),fields)
