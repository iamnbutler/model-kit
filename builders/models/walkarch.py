"""A single-bay arbour. Rear and front can both take a cane.
Cut the two curved knees from one pattern. Bolt both feet onto the
same tread. Positive Z is towards the street. No changes of scale."""
from mesh import *
from pinework import plank
from archforge import blank,dress
from build import part

NAME='step-arbour'
POST=.581
FACE=.089
OPEN=.512
BED=2.116
CROWN=2.289
BEAM=.107
CAP=CROWN+.032

PECAN='b59786'
HONEY='cbb196'
DARK='90726b'
PLUG='cead82'
STRAP='565457'
EDGE='83796e'
HEAT='99624b'

def block(m,p,dim,dye=PECAN,axis=0,bevel=.0,skip='',phase=0.):
    u=phase+.23453*p[0]+.79*p[1]-.18*p[2]
    v=.8831*phase+.441*p[0]+.03447*p[1]+1.47*p[2]
    start=len(m.faces)
    plank(m,np.asarray(p),tuple(dim),axis=axis,color=dye,radius=bevel,
          skip=skip,phase=(u,v))
    for pts,c,uv,n,normal,_ in m.faces[start:]:
        # Use more of the length, less of the soft end grain.
        uv[:,0]*=.482
        uv[:,1]*=.956
def profile(m,s,l):
    w=.069
    x=s*POST
    if l==2:
        block(m,(x,(BED+.133)*.5,0.),(w*2,BED-.133,2*FACE),PECAN,1,skip='xX')
        return
    path=([(0.133,.0012,DARK),(.198,.0012,PECAN),(.232,.0141,HONEY),(.373,.0141,PECAN),
           (1.703,.0141,PECAN),(1.804,.0141,HONEY),(1.838,.0012,PECAN),(BED,.0012,DARK)]
          if l==0 else [(.133,.0063,DARK),(.336,.0063,PECAN),(BED,.0063,PECAN)])
    def section(y,b,c):
        return np.array([V(x+dx,y,dz)for dx,dz in [
             (-w,-FACE+b),(-w+b,-FACE),(w-b,-FACE),(w,-FACE+b),
             (w,FACE-b),(w-b,FACE),(-w+b,FACE),(-w,FACE-b)]])
    rings=[section(*q)for q in path]
    for j,(low,high)in enumerate(zip(rings,rings[1:])):
        a,_,c=path[j];b,_,d=path[j+1]
        v=.5337*s
        for k in range(8):
            h=(k+1)%8
            p=[low[k],low[h],high[h],high[k]]
            shades=[c,c,d,d]
            if k%2==0:shades=[tint(q,1.108 if k==4 or k==2 else .889)for q in shades]
            u0,u1=a*.978+.184*s,b*.978+.184*s
            w0,w1=[np.linalg.norm(r[k]-r[h])for r in (low,high)]
            uv=np.array([(u0,v),(u0,v+w0),(u1,v+w1),(u1,v)])*m.tile/V(.483,.317)
            m.face(p,shades,side=(p[0]+p[2])*.5-V(x,(a+b)*.5,0),uv=uv)
            v+=.019 if not k%2 else (.14 if k in [1,5]else .178)
def rail(m,l):
    # A shallow weathered hood. Open space on either face for the
    # supports of a vine cane. No nails on the two mounting pads.
    block(m,(0.,(BED+CROWN)/2,0.),(1.658,CROWN-BED,2*BEAM),
          PECAN,bevel=.0047 if not l else 0.)
    if l==2:
        block(m,(0.,CROWN+.016,0.),(1.724,.032,.283),HONEY)
        for j in range(-2,3):
            block(m,(j*.299,CAP+.042,0.),(.076,.084,.631),HONEY,axis=2)
        return
    block(m,(0.,CROWN+.016,.0),(1.724,.032,.283),HONEY,
          bevel=.003 if not l else 0.)
    for s in [-1.,1.]:
        block(m,(s*.744,BED-.029,.0),(.115,.058,.181),DARK,skip='Y')
        if not l:
            block(m,(s*.744,BED-.064,.0),(.129,.012,.195),HONEY)
            block(m,(s*.744,BED-.078,.0),(.084,.016,.152),PECAN,skip='Y')
    for i in range(-2,3):
        # The bearers receive a short taper at each end.
        x=i*.299
        if l==1:
            block(m,(x,CAP+.042,0.),(.076,.084,.631),HONEY,axis=2)
            continue
        for side in (-1.,1.):
            # A single rafter through both halves with the underside
            # notched up at the ends. End grain is quieter and darker.
            limit=.3155
            b=.038
            sections=[(0.,.0),(.183,.0),(.192,.012),(.218,.016),
                      (.242,.0183),(.301,.043),(.3155,.044)]
            rows=[]
            for z,v in sections:
                rows.append(np.array([V(x-b,CAP+v,z*side),V(x+b,CAP+v,z*side),
                           V(x+b,CAP+.084,z*side),V(x-b,CAP+.084,z*side)]))
            def add(p,out,col):
                t=np.array(p)
                # Grain on the long face of the cantilever.
                if abs(out[2])>.5:u,v=t[:,0],t[:,1]
                else:u=t[:,2];v=t[:,1] if abs(out[0])>.5 else t[:,0]
                uv=np.column_stack([u+.13631*i,v+.7531*i])*m.tile/V(.357,.256)
                m.face(t,col,side=out,uv=uv)
            for k,(lo,hi)in enumerate(zip(rows,rows[1:])):
                for j,axis in enumerate([-Y,X,Y,-X]):
                    if j==2 or j==0 and k==0:continue
                    h=(j+1)%4
                    add([lo[j],lo[h],hi[h],hi[j]],axis,[DARK,HONEY,HONEY,PECAN][j])
            add([*rows[0][2:],*rows[-1][[3,2]]],Y,HONEY)
            # The inner portion overhangs the rim of the hood.
            a,b0=rows[0][:2]+.1415*side*Z
            add([a,b0,*rows[1][[1,0]]],-Y,DARK)
            add(rows[-1],Z*side,DARK)
def knee(m,s,l):
    # Mill the two boundaries from separate radii for a tapered foot.
    # End caps buried in the joints are never drawn.
    n=(8,5,3)[l]
    D=(.046,.046,.045)[l]
    t=np.linspace(0,1,n+1)*np.pi*.5
    xy0=np.stack([.209*(1.-np.cos(t)),.231*(1.-np.sin(t))],axis=1)
    xy1=np.stack([.301*(1.-np.cos(t))+.021*np.sin(2*t),.334*(1.-np.sin(t))+.021*np.sin(2*t)],axis=1)
    def band(a,z):return np.stack([s*(OPEN-a[:,0]),BED-a[:,1],np.full(n+1,z)],1)
    sides=[band(xy0,-D),band(xy0,D),band(xy1,D),band(xy1,-D)]
    phases=np.r_[.0,np.cumsum(np.linalg.norm(np.diff((xy0+xy1)*.5,axis=0),axis=1))]
    for j in range(4):
        v0=sides[j];v1=sides[(j+1)%4]
        for k in range(n):
            ab=[v0[k],v1[k],v1[k+1],v0[k+1]]
            vec=[s*X+Y,Z,-s*X-Y,-Z][j]
            factor=m.tile/.289
            uv=uvbox((phases[k]+s*.057)*factor,.168*j*factor,(phases[k+1]-phases[k])*factor,.096*factor)
            m.face(ab,[PECAN,HONEY,PECAN,DARK][j],side=vec,uv=uv)
def iron(m,s,l):
    x=s*POST
    if l==2:
        block(m,(x,.0665,0.),(.207,.133,.288),STRAP)
        return
    block(m,(x,.007,0.),(.207,.014,.288),STRAP,bevel=.002 if not l else 0.)
    block(m,(x,.0635,0.),(.156,.099,.19),'48474b',axis=1,skip='xX')
    block(m,(x,.123,0.),(.162,.02,.198),EDGE)
    if l:return
    for d in (-1,1):
        for k in (-1,1):
            pos=V(x+k*.065,.014,d*.12)
            m.cylinder(pos,pos+.002*Y,.0159,HEAT,n=7,caps=(False,True))
            m.lathe(pos,[(.0114,.002,STRAP),(.0114,.012,STRAP),(.0097,.013,EDGE)],6,STRAP,caps=(False,True))
        for y in [.071,2.175,2.242]:
            z=(.095 if y<.1 else BEAM)*d
            pos=V(x,y,z)
            c=EDGE if y<.1 else PLUG
            m.cylinder(pos,pos+d*Z*.005,.012 if y>.1 else .0092,c,n=7,caps=(False,True))
def portal(l=0):
    m=blank(l)
    for s in [-1.,1.]:
        iron(m,s,l)
        profile(m,s,l)
        knee(m,s,l)
    rail(m,l)
    return dress(m,l)
def make(add):
    add(NAME,'Through the arbour','Architecture',
        'oak timber frame arch garden gateway vine grape pergola porch steps canopy iron bolts trellis street shade',
        'Two braced oak uprights in iron shoes, with a pair of carved drops under the projecting lintel. The origin sits on the tread between the feet. Both faces take a vine cane.',
        portal,(-33.,13.),states=[
            ('room','Verandah','Maintains the two mounting planes and clear opening.',lambda:portal(1)),
            ('distant','From the street','Untextured oak and dark shoes, with the same clear span.',lambda:portal(2))],
        summary='Clear width 1.024 m between timber posts, 955 mm at the iron shoes. Centre headroom 2.116 m. Seat on a level stone tread at least 1.37 m wide and 288 mm deep.')
