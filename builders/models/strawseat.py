"""Static replacement for the five-part dressed steamer in distant
terraces. One opaque primitive and one small page of colour. Two open
arms, four feet, shaped back, loose pillow, folded hem and pooled towel.
All coordinates below are measured from the frame pivot in mm."""
from veranda_swatch import *
from functools import lru_cache
from mesh import rgb
import math
TIMBER='a6663d'
VARNISH='875233'
CREAM='ffffff'
NAME='terrace-steamer'
class Seat(Mesh):
    def __init__(self,s):
        super().__init__(paint=s.paint(),rough=.73,both=True)
        self.chart=s
    def putfield(self,tag,p,n,col=CREAM,uv=None,smooth=None,axis=None):
        t=np.asarray(p,float)
        if uv is None:uv=self.chart.uv(tag,t)
        self.face(t*.001,col,np.asarray(n),uv=uv,smooth=smooth,norm=axis)
    def grain(self,p,n,c=TIMBER):self.putfield('blank',p,n,c)
    def stool(self):
        # Keep clear sky between the kick of the front foot and the
        # hem. Each of the four little shoes has a visible return.
        for s in (-1,1):
            z=s*332
            for a,b,d,e in [(-655,-385,534,176),(-385,385,176,149)]:
                self.putfield('side',[(a,49,z),(b,49,z),(b,e,z),(a,d,z)],Z*s)
            for x,g in [(-655,-1),(385,1)]:
                a=V(x+g*6,0.,z+s*6)
                b=V(x,49.,z)
                self.grain([a,b,b-X*g*39,a-X*g*35],s*Z,VARNISH)
                self.grain([a,b,b-Z*s*39,a-Z*s*34],X*g,VARNISH)
        for x,height,sign in [(-655,534,-1),(385,149,1)]:
            if sign>0:self.grain([(x,49,-332),(x,49,332),(x,height,332),(x,height,-332)],X,VARNISH)
            else:self.putfield('back',[(x,49,-332),(x,49,332),(x,height,332),(x,height,-332)],-X,col='ebd9bc')
        self.grain([(-655,49,-332),(-655,49,332),(385,49,332),(385,49,-332)],-Y,'70462c')
    def arms(self,level):
        path=np.array([[-739,631,325,22],[-577,501,333,25],[-307,445,339,26],
            [-88,444,339,28],[47,465,339,32],[99,448,339,33],[117,402,339,26],
            [55,239,338,23],[44,153,326,19]],float)
        keep=[0,1,2,4,6,8] if level else [0,1,2,4,5,6,8]
        x,y,z,r=path[keep].T
        for s in [-1,1]:
            line=np.c_[x,y,s*z]
            tangent=normal(np.gradient(line,axis=0))
            axis=normal(np.cross(Z*s,tangent))
            c=np.array([math.pi*.19+i*math.tau/3 for i in range(3)])
            r0=np.cos(c)[None,:,None]*s*Z+np.sin(c)[None,:,None]*axis[:,None]
            arc=line[:,None]+r[:,None,None]*1.202*r0
            lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
            u=4.5+lengths*(185./lengths[-1])
            for i in range(len(line)-1):
                for j in range(3):
                    d=np.array([i,i+1,i+1,i])
                    k=np.array([j,j,j-1,j-1])
                    uv=np.c_[u[d],np.array([234.8,234.8,247.2,247.2])]
                    self.putfield('blank',arc[d,k],r0[d,k].mean(0),axis=r0[d,k],uv=uv)
            # The inside bow can be open under the arm. The broad
            # side reads clearly when the rail is one or two pixels.
            for u,v,w in [((-268,168),(-39,316),(15,465)),((-516,334),(-475,389),(-430,462))]:
                if level and u[0]<-300:continue
                p=np.array([u,v,w])
                q=normal(np.gradient(p,axis=0))@np.array([[0,-1],[1,0]])
                points=p[:,None]+q[:,None]*np.array([[-13],[13]])
                for i in range(2):
                    self.grain(np.c_[points[i,:].tolist()+points[i+1,::-1].tolist(),np.full(4,s*331.)],s*Z,TIMBER)
    def bed(self):
        # Section centres at the crest, break, knee and foot. Keep the
        # leading silhouette slightly asymmetrical like the steamed cloth.
        stations=[
         ((-849,746,276),(-835,697,303)),
         ((-745,811,282),(-759,652,332)),
         ((-362,327,280),(-386,177,317)),
         ((-263,282,280),(-289,173,307)),
         ((125,286,293),(125,173,300)),
         ((307,273,323),(329,154,296)),
         ((557,181,354),(484,90,304))]
        cross=np.array([[[x,y,-w],[x,y,w],[a,b,d],[a,b,-d]]for (x,y,w),(a,b,d)in stations],float)
        cross[-1,1,0]=534
        cross[-1,0,0]=556
        group=object()
        for i,(v,w)in enumerate(zip(cross,cross[1:])):
            self.putfield('top',[v[0],v[1],w[1],w[0]],Y,smooth=group)
            for j,k,s in [(0,3,-1),(1,2,1)]:
                if i>3:continue
                self.putfield('drape',[v[j],v[k],w[k],w[j]],Z*s)
        for i,j in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,6)]:
            a,b,c,d=cross[i,2],cross[i,3],cross[j,3],cross[j,2]
            if i==1:
                self.putfield('back',[a,b,c,d],-Y,col='fbe0c7',uv=[[177.4,7.],[115.6,7.],[115.6,40.],[177.4,40.]])
            else:self.grain([a,b,c,d],-Y,VARNISH)
        # The back fold continues over this edge.
        # A return over the headrest. The middle falls against the back.
        a,b=cross[0,:2]
        q=V(-858.,636.,-278.)
        self.putfield('top',[a,b,q+556*Z,q],-X,col='eee2d9',uv=[[15.,71.],[15.,123.],[40.,123.],[40.,71.]])
        # The low end of the sheet rolls over the top of the squab.
        a,b,c,d=cross[-1]
        self.putfield('top',[a,b,c,d],X,col='f2e6db',uv=[[139.,64.],[139.,133.],[129.,131.],[129.,67.]])
        # Each return drops to the floor separately. Lift the end
        # between them so the open underside can still be seen.
        for j,s in [(0,-1),(1,1)]:
            v,w,u=cross[4:,j]
            tip=V(580 if s<0 else 544,10.,s*404)
            z=V(111,2.,s*378)
            k=V(339,1.,s*(377 if s<0 else 413))
            self.putfield('drape',[v,w,k,z],Z*s,smooth=group)
            self.putfield('drape',[w,u,tip,k],Z*s,smooth=group)
            # Leave the hem open beneath.
    def cushion(self,level):
        a=V(-359.,442.,-12.)
        h=unit(V(-.565,.824,.0))
        n=np.cross(h,Z)
        profile=[(-185,-62,-191,176),(-147,36,-244,219),(107,49,-241,212),(183,-58,-230,199)]
        q=np.array([[a+h*t+n*z+Z*y for y in [i,j]]for t,z,i,j in profile])
        g=object()
        for v,w in zip(q,q[1:]):
            self.putfield('quilt',[*v,*w[::-1]],n,smooth=g)
        for k,s in [(0,-1),(1,1)]:
            self.putfield('quilt',q[:,k],Z*s,col='ead8bc')
        self.putfield('quilt',[*q[0],*q[-1,::-1]],-n,col='dbc2a2')
    def towel(self):
        # A gathered fan over the rail, with a long fall into a
        # spreading, skewed footprint. Both sides share the print.
        rows=np.array([[-280,-35,232,314],[-302,-51,333,519],[-293,-35,437,448],
            [-321,-12,536,103],[-368,-53,593,86],[-629,-34,734,68],[-614,-101,817,39]])
        bars=np.array([[[x,y+3,z],[a,y-2,z+5]]for x,a,z,y in rows],float)
        bars[-1,1]+=[-7,-10,14]
        bars[-1,0]+=[-13,-27,-17]
        bars[-2,1]+=[28,4,-52]
        bars[-2,0]+=[-24,-29,0]
        bars[0,1]+=V(-16.,-28.,35.)
        bars[1,0]+=V(0.,10.,-17.)
        bars[1,1]+=V(9.,8.,-8.)
        bars[4,0]+=V(-13.,13.,-45.)
        bars[5,1]+=V(3.,-21.,-10.)
        bars[3,0]+=[1,64,-5]
        depth=normal(np.cross(np.gradient(bars.mean(1),axis=0),X))
        depth[1]=unit(V(.0,1.,.041))
        depth[2]=unit(V(.0,.315,1.))
        # Underturn at the rail and floor. Never project a silhouette
        # below the datum, even at the low points of the pooled hem.
        back=bars-depth[:,None]*np.array([28.,38.,42.,44.,92.,96.,47.])[:,None,None]
        back[3,:,1]=[7.,2.]
        back[4:,0,1]=.0
        back[4:,1,1]=.0
        back[:,:,1]=np.maximum(0.,back[:,:,1])
        back[3,:,2]-=21.
        smooth=object()
        for i,(a,b) in enumerate(zip(bars,bars[1:])):
            c,d=back[i:i+2]
            uv='pool' if i>=4 else 'curl'
            self.putfield(uv,[*a,*b[::-1]],depth[i],smooth=smooth)
            if i<4:self.putfield(uv,[*c,*d[::-1]],-depth[i],col='e5decc')
            for s,j in [(-1,0),(1,1)]:
                self.putfield('depth',[a[j],b[j],d[j],c[j]],X*s,col='f7f4ee',smooth=smooth)
        for i,s in [(0,-1),(-1,1)]:
            self.putfield('pool' if s==1 else 'curl',[*bars[i],*back[i,::-1]],s*Z,col='eee0c6')
def weave(level=0,reduced=True):
    m=Seat(design())
    m.stool()
    m.arms(level)
    m.bed()
    m.cushion(level)
    m.towel()
    if reduced:
        # A mip of the page intended for placements under 90 pixels.
        rgb=Image.fromarray(m.chart.page)
        img=rgb.resize((128,128),resample=Image.Resampling.LANCZOS)
        m.paint=Pixels(img.quantize(164,dither=Image.Dither.NONE))
        for p,c,u,*_ in m.faces:u[:]*=.5
    return m
def make(add):
    add(NAME,'Distant steamer with a blue towel','Furniture',
        'chair summer terrace distant proxy steamer cushion cane wicker towel static seating instance',
        'A low wicker chair with two open arms, a quilted pillow and a sprigged towel. An opaque 230-triangle substitute for the five pieces of the dressed steamer. The print and cane share one small page.',
        weave,(28.,21.),
        summary='For repeating terrace seats. Use below about 90 pixels wide in place of distant lb-flower-deck-set. Same floor mark and +X foot end. One indexed draw with a single 128-pixel atlas.')
