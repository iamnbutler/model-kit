"""Bone china blanks, with the same point of contact in both levels of detail.
A quarter-turn composite grip, flat on the cheek for a gilding pen. Millimetres.
All colour islands share one material. The centre of the well accepts a stamp.
"""
from mesh import *
from finish import Surface,Pixels
from build import part

BONE='fff9ef'
BISQUE='edd9bd'
GLINT='e0b970'
SLIP='ffffff'
HEIGHT=79.2
FOOT=22.95
SEAT=6.
REVERSE=1.24
SAUCER=25.8
# Each interval has a surface name. Profiles go from the underside outwards,
# up over the lip and back down to the bottom of the bowl.
def bowl(level=0,tea=False):
    if level==0:
        lower=[(0,2.5),(19.9,2.5),(20.55,.47),(21.,0),(22.24,0),(22.95,.8),(22.88,4.3),(23.7,5.7)]
        paint=[(29,9.1),(34,14),(37.5,20),(40.05,28.5),(42.18,42),(43.52,56),(45.27,70.7),(46.65,75.4),(48.,77.63)]
        rim=[(48.12,78.58),(47.06,HEIGHT)]
        inside=[(46.14,78.6),(45.36,76.52),(43.53,71.12)]
        fill=[(43.08,67.3)]
        cellar=[(41.43,56),(39.92,42),(37.71,28.8),(35.31,21.39),(32.19,15.65),(27.46,11.36),(21.75,8.6),(13.,7.33),(0,7.04)]
    elif level==1:
        lower=[(0,2.5),(20,2.5),(21,0),(22.6,0),(23.35,5.5)]
        paint=[(32.7,12.88),(37.65,20.8),(40.24,29.),(42.7,47.6),(45.3,70.8),(48.08,77.65)]
        rim=[(47.25,HEIGHT)]
        inside=[(45.97,78.74),(43.7,71.4)]
        fill=[(43.08,67.3)]
        cellar=[(39.28,39.),(36.93,26.2),(31.,14.6),(21.3,8.8),(0,7.04)]
    else:
        lower=[(0,0),(22.95,0),(23.4,5.7)]
        paint=[(35,15.25),(40.05,28.5),(45.27,70.7),(48.12,77.63)]
        rim=[(46.54,HEIGHT)]
        inside=[(43.51,71)]
        fill=[(43.08,67.3)]
        cellar=[(41.54,56),(36.87,27),(24,10),(0,8.3)]
    l=lower+paint+rim+inside
    zones=['base']*(len(lower)-1)+['body']*len(paint)+['gold']*len(rim)+['inner']*len(inside)
    if tea:
        l+=fill
        zones+=['inner']
        if level==0:
            l+=[(42.21,66.82),(38.83,66.82)]
            zones+=['brim','diffuse']
        else:
            l+=[(41.24,66.82)]
            zones+=['brim']
        l+=[(0,66.82)]
        zones+=['tea']
    else:
        l+=cellar
        zones+=['inner']*len(cellar)
    return l,zones

def footdish(level=0):
    if level==0:
        bottom=[(0,REVERSE),(24.7,REVERSE),(26.7,2.18),(32.7,2.61),(37.8,2.29),(40.2,1.8),(40.75,.81),(41.6,0),(42.65,0),(43.53,.56),(44.55,3.02)]
        flower=[(45.82,4.79),(50,7.69),(54.6,12.25),(57.7,17.14),(59.6,21.21),(61.03,23.11),(61.39,23.92)]
        rim=[(61.31,25.1),(60.65,SAUCER)]
        inside=[(59.72,25.59),(58.4,24.02),(56.87,20.76),(54.52,16.72),(51.13,12.61),(47.37,9.7),(43.62,8.17),(38.42,7.35),(30.31,7.53),(26.82,7.32),(25.5,6.78),(24.17,SEAT)]
    elif level==1:
        bottom=[(0,REVERSE),(25.,REVERSE),(37.,2.33),(40.6,1.78),(41.97,0),(43.2,0),(44.9,3.48)]
        flower=[(52.85,10.12),(57.7,17.14),(61.35,23.98)]
        rim=[(60.65,SAUCER)]
        inside=[(59.07,25.17),(54.52,16.72),(48.3,10.5),(42.51,8.03),(27.,7.38),(24.17,SEAT)]
    else:
        bottom=[(0,REVERSE),(35.3,REVERSE),(42.,0),(45.,3.55)]
        flower=[(54.78,12.2),(61.35,23.98)]
        rim=[(60.65,SAUCER)]
        inside=[(50.1,11.8),(38.42,7.4),(24.17,SEAT)]
    l=bottom+flower+rim+inside+[(0,SEAT)]
    return l,['sole' if a[0]<24.7 or b[0]>41.6 else 'foot' for a,b in zip(bottom,bottom[1:])]+['back']*len(flower)+['gold']*len(rim)+['leaves']*len(inside)+['heart']

def trim(im,gilt=True,clay=BONE,polish=65):
    """Top eighth of any transfer sheet carries metallic trims and plain patches.
    The 1/8..1/4 patch is body. 3/8 is solid gold. 5/8 is the chased line.
    """
    im=im.convert('RGB')
    w,h=im.size
    draw=ImageDraw.Draw(im)
    band=int(h*.125)
    gold='#'+(GLINT if gilt else clay)
    draw.rectangle((0,0,w,band-1),'#'+clay)
    draw.rectangle((0,0,w//12-1,band-1),'white')
    draw.rectangle((int(.3*w),0,int(.45*w),band-1),gold)
    draw.rectangle((int(.611*w),0,int(.639*w)-1,band-1),gold)
    # Mask stays small even on larger transfers. Keep the glaze low contrast.
    orm=Image.new('RGB',(256,64),(255,polish,0))
    d=ImageDraw.Draw(orm)
    if gilt:
        d.rectangle((77,0,114,7),(255,71,211))
        d.rectangle((156,0,163,7),(255,76,197))
    d.rectangle((211,0,244,7),(255,34,0))
    return im.quantize(216,dither=Image.Dither.NONE),orm

def paper(ratio=3,gilt=True,unglazed=False):
    return trim(Image.new('RGB',(192,192//ratio),'#'+(BISQUE if unglazed else BONE)),gilt=gilt and not unglazed,clay=BISQUE if unglazed else BONE,polish=196 if unglazed else 65)

def surface(sheet):
    im,orm=sheet
    m=Surface(ao=.007,paint=Pixels(im),orm=orm,repeat=False)
    m.sheet=V(*im.size)
    return m

def china_uv(zone,theta,r,y):
    """theta -pi..pi, zero along +Z. Positive goes to the right."""
    if zone=='gold':return (.375,.0625)
    if zone=='body':return (.5+.5*theta/pi, .155+.82*(77.63-y)/(77.63-5.7))
    if zone in {'heart','leaves','back'}:
        rho=np.interp(r,[0.,24.17,38.42,61.4],[0.,.293,.316,.422])
        if zone=='back':rho=np.interp(r,[44.5,61.4],[.314,.423])
        return (.5+sin(theta)*rho,.559+cos(theta)*rho)
    if zone in {'tea','diffuse','brim'}:return (.89,.0625)
    return (.17,.0625)

def turning(m,profile,zones,n,*,uvmap=china_uv,paint=None):
    """Analytic normals at the axis and at the seam. Separate flat foot and well."""
    assert len(zones)==len(profile)-1
    angles=np.linspace(-pi,pi,n+1)
    radials=np.sin(angles)[:,None]*X+np.cos(angles)[:,None]*Z
    edges=np.diff(profile,axis=0)
    tangents=np.column_stack((edges[:,1],-edges[:,0]))
    tangents=tangents/np.linalg.norm(tangents,axis=1,keepdims=True)
    hard={'tea','brim','diffuse'}
    for j,((r,y),(R,H),zone) in enumerate(zip(profile,profile[1:],zones)):
        def norm(k):
            q=tangents[j]
            if 0<=k<len(tangents):
                p=tangents[k]
                if p@q>.25 and ((zone in hard)==(zones[k] in hard)):
                    if abs(q[1])<.99999 or abs(p[1])<.99999:
                        if zone not in ('heart','tea') and (abs(p[1])<.99999 or p[1]>0 or q@p>.88):
                            q=unit(q+p)
            return radials*q[0]+Y*q[1]
        low=(r*radials+y*Y)*.001
        high=(R*radials+H*Y)*.001
        bottom,top=norm(j-1),norm(j+1)
        def vertex(rr,h):
            color=SLIP
            if zone=='tea':color='7d3d18'
            if zone=='brim':color='b76420' if h>67 else 'a05319'
            if zone=='diffuse':color='a05319' if rr>41 else '7d3d18'
            if paint:color=paint(zone,rr,h,color)
            return color,m.sheet*np.array([uvmap(zone,a,rr,h) for a in angles])
        c,u=vertex(r,y)
        C,U=vertex(R,H)
        for i in range(n):
            pos=[low[i],low[i+1],high[i+1],high[i]]
            col=[c,c,C,C]
            tc=[u[i],u[i+1],U[i+1],U[i]]
            ns=[bottom[i],bottom[i+1],top[i+1],top[i]]
            if not r or not R:
                drop=1 if not r else 2
                for seq in (pos,col,tc,ns):seq.pop(drop)
            m.face(pos,col,uv=tc,norm=ns)

# The grip gets a wider section front-to-back. The last few rows are the thumb
# spur, upper return and the two curls at the foot. Ends roll over the gilding.
MAIN=[
 (56.4,60.4,.24),(56.8,59.7,1.47),(55.81,59.81,2.08),(53.88,60.78,2.36),
 (52.9,63.1,2.44),(53.6,66.42,2.5),(55.8,69.33,2.68),(59.08,71.19,2.7),
 (63.03,71.7,2.78),(67.,70.75,2.75),(70.5,68.13,2.71),
 (73.07,64.35,2.58),(74.46,59.85,2.45),(74.6,54.88,2.37),
 (73.65,49.9,2.37),(71.82,45.5,2.42),(69.5,41.97,2.51),(66.22,38.65,2.72),
 (62.65,36.18,2.94),(59.25,35.01,3.05),(57.96,35.19,2.51),(56.34,35.7,1.75),(56.41,36.61,.41)]
STEM=[
 (56.75,25.73,.53),(57.94,26.01,1.68),(58.68,27.65,2.25),(58.98,29.0,2.47),
 (57.77,31.1,2.5),(55.28,32.,2.78),(52.05,31.51,2.62),(48.1,30.15,2.7),
 (44.56,27.7,2.93),(42.61,24.79,3.04),(41.62,21.56,3.24),(41.55,18.55,3.3),
 (42.37,15.94,2.59),(44.41,14.85,1.86),(45.54,15.72,.51)]
BRIDGE=[
 (43.15,61.2,4.36),(46.73,60.85,3.7),(48.67,60.93,3.27),(51.29,59.72,3.05),
 (53.52,58.06,2.83),(55.41,58.,1.91),(55.95,58.5,.7)]
THUMB=[
 (51.25,60.6,2.57),(51.4,64.6,2.84),(52.3,68.5,2.98),(54.37,71.77,2.86),
 (57.71,73.54,2.37),(61.1,74.23,2.07),(63.38,74.76,1.71),(64.7,75.65,.52)]
WELD=[
 (43.31,61.4,3.96),(46.72,60.97,3.57),(46.91,56.42,3.05),(45.43,53.9,2.48),
 (45.82,51.69,1.63),(46.66,51.31,.45)]
TOE=[(37.55,23.3,4.18),(40.1,22.59,3.91),(41.2,20.17,3.54),(41.44,18.0,3.05)]

def scroll(m,path,n=8,hand=1,width=1.3,line=True):
    # End the hand-modelled curve where there is still enough length for
    # two cross sections. A tangential round-off avoids a pinch at the tip.
    def rolled(pts):
        if pts[0][2]>=1 or n!=8:return pts
        reach=2 if pts[2][2]>=2 and pts[1][2]>=1.68 and len(pts)>=6 else 1
        a=V(*pts[reach][:2])
        r=pts[reach][2]
        t=unit(a-V(*pts[reach+1][:2]))
        return [(*tuple(a+r*cos(alpha)*t),r*sin(alpha)) for alpha in map(radians,(8,33,62))]+list(pts[reach:])
    path=rolled(rolled(path)[::-1])[::-1]
    pos=np.array([V(hand*x,y,0)*.001 for x,y,r in path])
    radii=np.array([r*.001 for x,y,r in path])
    v=np.diff(pos,axis=0)
    v=v/np.linalg.norm(v,axis=1,keepdims=True)
    # Cut a cross section normal to each smoothed segment tangent. Map the
    # hand-painted line symmetrically about the midrib of *both* faces.
    angles=np.linspace(0,tau,n+1)
    cs=np.cos(angles)[:,None]
    ss=np.sin(angles)[:,None]
    coords=m.sheet*np.column_stack((.625+ss[:,0]*.15 if line else np.full(n+1,.17),np.full(n+1,.0625)))
    rows=[];norms=[]
    for i,(p,r) in enumerate(zip(pos,radii)):
        f=unit(v[max(i-1,0)]+v[min(len(v)-1,i)])
        cross=np.cross(f,Z)
        rows.append(p+(ss*cross+cs*Z*width)*r)
        if i==0:slant=-.95 if r<.001 else 0
        elif i==len(pos)-1:slant=.95 if r<.001 else 0
        else:slant=(radii[i-1]-radii[i+1])/np.linalg.norm(pos[i-1]-pos[i+1])
        norms.append(ss*cross+cs*Z/width+f*slant)
    for i in range(1,len(rows)):
        for k in range(n):
            corners=[(i-1,k),(i-1,k+1),(i,k+1),(i,k)]
            p=[rows[j][a] for j,a in corners]
            nm=[norms[j][a] for j,a in corners]
            m.face(p,SLIP,side=np.mean(nm,axis=0),uv=[coords[a] for j,a in corners],norm=nm)
    for i,sign in [(0,-1),(-1,1)]:
        m.face(rows[i][:-1],SLIP,v[i]*sign,uv=coords[:-1])

def grip(m,level=0,hand=1):
    if level==2:
        pts=[(43.22,60,4.1),(53,60.1,3.82),(58.3,71.6,4.35),(67.91,71.55,3.7),(74.12,63.,3.45),
             (74.19,51.8,3.33),(68.,41.,3.7),(58.,33.44,4.03),(47.,25.2,4.2),(38.22,22.,4.27)]
        scroll(m,pts,4,hand,1.08,False)
        return
    for seq in (MAIN,STEM,BRIDGE,THUMB,WELD,TOE):
        rows=seq
        if level==1:
            if seq is MAIN:rows=[seq[i] for i in [0,2,3,4,6,8,10,12,14,16,18,19,21,22]]
            if seq is STEM:rows=[seq[i] for i in [0,2,4,6,8,10,12,14]]
            if seq is THUMB:rows=[seq[i] for i in [0,2,3,5,7]]
            if seq is WELD:continue
        scroll(m,rows,6 if level else 8,hand)

def cup(level=0,tea=False,sheet=None,hand=1,unglazed=False,handle=True,uvmap=china_uv):
    m=surface(sheet or paper(unglazed=unglazed))
    turning(m,*bowl(level,tea),[28,20,12][level],uvmap=uvmap)
    if handle:grip(m,level,hand)
    return m

def saucer(level=0,sheet=None,unglazed=False,uvmap=china_uv):
    m=surface(sheet or paper(1,unglazed=unglazed))
    turning(m,*footdish(level),[36,24,12][level],uvmap=uvmap)
    return m

def make(add):
    add('scroll-cup','Gilt scroll cup','Kitchen','tea coffee bone china porcelain gilding gold scroll handle fancy teacup pottery blank',
        'Flared lip and a double scroll drawn out into a thumb rest. A line of gold follows the grip on both sides. Origin on the centre of the foot.',
        cup,(12,21),base=('empty','Empty'),states=[
            ('tea','With tea','Amber tea, a shallow meniscus and 12 mm of headroom.',lambda:cup(tea=True)),
            ('bisque','Biscuit fired','Matte unpainted body for a pottery bench.',lambda:cup(unglazed=True)),
            ('turned','Before fitting the handle','Unglazed and waiting for a handle.',lambda:cup(unglazed=True,handle=False,level=1)),
            ('table','At table','Reduced section count with the full scroll outline.',lambda:cup(level=1)),
            ('table-tea','Tea at table','Reduced bowl filled to the same level as the close view.',lambda:cup(level=1,tea=True)),
            ('distant','Distant','A single grip and a twelve-sided bowl for a dresser or shop window.',lambda:cup(level=2))],
        summary='One draw. Interior, exterior and grip share a metallic trim sheet. The foot fits the gilt footed saucer.')
    add('footed-saucer','Gilt footed saucer','Kitchen','tea coffee bone china porcelain gilding gold teacup saucer pottery plate well blank',
        'A high foot ring, shallow well and rolled gold edge. Place a cup at 6 mm above the table. Invert at 25.8 mm for a display stand and put the cup at 24.56 mm.',
        saucer,(7,42),base=('glazed','Glazed'),states=[
            ('bisque','Biscuit fired','An unpainted saucer ready for decoration.',lambda:saucer(unglazed=True)),
            ('table','At table','Fewer sections with the same rolled edge.',lambda:saucer(level=1)),
            ('distant','Distant','Broad planes for table settings across a room.',lambda:saucer(level=2))],
        summary='One draw. Usable on either face. Fits the gilt scroll cup.')
    add('gold-rim-tea','Tea on gilt china','Kitchen','tea coffee porcelain tea-time pair breakfast service saucer table setting gilding','Two cups of tea set for opposite hands. Each handle points out across its saucer.',
        [k for i in (-1,1) for k in (part('footed-saucer',.082*i,state='table'),part('scroll-cup',.082*i,SEAT*.001,0,(90-90*i)+i*11,state='table-tea'))],(11,32))
