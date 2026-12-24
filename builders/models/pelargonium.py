"""Garden geranium. Eight sprays break out of the old wood, their
rounded leaves alternate along the nodes. One mask atlas for stem, leaf
and flower at every distance. Roots start exactly at the soil line."""
from geraniumprint import *
from viticulture import wire,sprue
from scipy.interpolate import CubicSpline
from breeze import Breeze
from build import part
import random
from gardenfar import rollup

def horizontal(phase):return V(cos(phase),0.,sin(phase))
class Fern(Surface):
    def __init__(self,lev=0):
        c,n,self.cell,self.edge=plants(lev)
        super().__init__(paint=Pixels(c),normal=n,rough=.776,cut=True,both=True,repeat=False,relief=.886)
        self.lod=lev
        self.segments=[]
        self.buds=[]
        self.fronds=[]
    def face(self,p,c,side=None,uv=None,norm=None,smooth=None):
        if uv is None:
            q=self.edge*.378
            uv=[(q,q)]*len(p)
        super().face(p,c,side,uv,norm,smooth)
    def bloom(self,root,u,v,size,slot,color,seed):
        # Oriented radius, midrib and upper normal. The texture's stem
        # point is a real vertex for the two folded leaves and corollas.
        q=random.Random(seed)
        u=unit(u)
        v=unit(v-(v@u)*u)
        normal=unit(np.cross(u,v))
        flower=slot>=2
        if not flower:self.fronds.append((len(self.faces),root,u,v,normal,size,slot,color,seed))
        origin=V(.5,.5) if flower else START
        tex=self.cell*V(slot%2,slot//2)+V(self.edge,0)
        ring=[(.017,.013),(.981,.013),(.981,.986),(.017,.986)]
        if self.lod==0 and not flower:
            ring=[(.188,.032),(.793,.032),(.991,.278),(.991,.733),(.768,.974),
                   (.314,.974),(.061,.82),(.018,.609),(.028,.347)]
        elif self.lod==0:
            ring=[(.101,.016),(.927,.016),(.984,.511),(.983,.976),(.021,.976),(.018,.415)]
        outer=q.uniform(-.112,.113)
        bow=q.uniform(.112,.196) if flower else q.uniform(-.156,-.083)
        edge=q.uniform(.041,.141)
        def vertex(d):
            a,b=d-origin
            z=(a*a+b*b)*bow
            z+=outer*a*b+.087*(a*a-b*b)
            z+=edge*abs(a)*(.38+.61*b)+.015*q.uniform(-1.,1.)
            if self.lod:z*=.762 if self.lod==1 else 0.
            level=(.853+.16*b+.197*abs(a) if not flower else .981)
            return root+size*(a*u+b*v+z*normal),tint(color,level),tex+d*self.cell
        vals=[vertex(np.array(x)) for x in ring]
        g=object()
        if self.lod>=2 or (self.lod==1 and flower):
            a,b,c=zip(*vals)
            self.face(a,b,normal,uv=c,smooth=g)
        else:
            self.segments.append((len(self.faces),len(vals),np.array(root),u,v,normal,seed))
            c=(root,tint(color,.77 if not flower else .83),tex+origin*self.cell)
            for i in range(len(vals)):
                points,col,uv=zip(c,vals[i-1],vals[i])
                self.face(points,col,normal,uv=uv,smooth=g)
    def shoot(self,base,axis,length,turn,seed):
        q=random.Random(seed)
        # Lift the rim of the uppermost leaves. Older ones sag below
        # their petioles and bear a broken purple horseshoe.
        radial=unit(axis*V(1,0,1))
        angle=q.uniform(-.25,.884)+turn - (.193 if base[1]>.256 else 0.)
        # The first leaves turn outward and then flatten over the lip.
        # Hold a clear 30 mm below them as a seat for a rolled rim.
        space=(base[1]-.031)/length
        angle=min(angle,max(.012,1.27*(space-.186)))
        roll=q.uniform(-.37,.37)*np.clip((space-.107)*2.89,.121,1.)
        v=cos(angle)*radial-sin(angle)*Y
        u=unit(np.cross(v,Y))
        u=Rotation.from_rotvec(v*roll).apply(u)
        shades=['d4c074','c8c98f','ccd3b7','e0e1bc','eff3c9','fdfee1','f7eba5']
        bias=q.choice([1,2,3,3,4,5,6])
        tone=shades[bias]
        if base[1]<.099:tone=tint(tone,.822)
        elif base[1]>.221:tone='ffefb7' if seed%2 else 'f7f9d2'
        if seed%4==0:tone='faded3' if bias>4 else 'dddeb8'
        self.bloom(base,u,v,length,int(seed%3==0),tone,seed)
    def head(self,tip,axis,seed,scale=1):
        q=random.Random(seed)
        r=basis(axis,horizontal(q.uniform(0,tau)))
        index=len(self.faces)
        for i in range(12):
            alpha=i*2.401+seed*.319
            theta=.173+1.484*(i/11)**.78+q.uniform(-.062,.061)
            spread=unit(r@V(cos(alpha)*sin(theta),sin(alpha)*sin(theta),cos(theta)))
            stem=q.uniform(.023,.032)*scale
            foot=tip+stem*spread
            size=q.uniform(.0301,.0392)*scale
            if i<3:size*=1.076
            u=unit(np.cross(spread,horizontal(q.uniform(0,tau))))
            v=np.cross(spread,u)
            n=seed*471+i*8+3592
            if self.lod==2 and i in (5,8,10):continue
            hue=q.choice(['ffe4bd','ffe0b4','f78754','ffa98a','f6afac','fff7db','fcc7a6','eda282'])
            sprue(self,tip,foot,.00137 if self.lod<2 else .0023,'937342')
            self.bloom(foot,u,v,size*(1.149 if self.lod==2 else 1.0),2+(n//5)%2,hue,n)
        self.buds.append((tip.copy(),axis.copy(),seed,index,len(self.faces)))
def branch(m,j,end,n,phase,seed,umbel,top):
    q=random.Random(seed)
    shoot=horizontal(phase)
    bend=horizontal(phase+pi*.5)
    foot=.026*shoot
    # Older section with short internodes, a fork, then a green cane.
    path=np.array([foot,.64*foot+.028*Y,
         .291*end+.011*bend+.014*shoot,
         .586*end-.009*shoot+.021*bend,
         .801*end+.015*shoot-.003*bend,end])
    radius=np.array([.0063,.0056,.00521,.00421,.0033,.0022])
    wire(m,path,radius,'787339',True)
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    at=lambda u:np.array([np.interp(u*t[-1],t,path[:,i]) for i in range(3)])
    for i in range(n):
        r=(i+.59)/n
        a=phase+2.391*i+.483+j*.181
        length=(.108-.016*r)*q.uniform(.845,1.213)
        if top:length*=.915
        if i>n-3:length*=.852 if top else .927
        root=at(.217+.769*r)
        spread=horizontal(a)
        stem=q.uniform(.034,.071)*(.976+.187*top)
        tip=root+stem*spread+Y*(.024+.024*q.random()+min(0.,.071-root[1])*.021)
        bark=q.choice(['8d8642','9a8b3a','718339'])
        if m.lod==2 and i%5==1:continue
        if m.lod==0:
            mid=mix(root,tip,.62)-.006*Y
            wire(m,[root,mid,tip],np.array([.00195,.00173,.00143]),bark)
        else:
            sprue(m,root,tip,.00191,'829049')
        m.shoot(tip,spread,length*(1.11 if m.lod==2 else 1.),.223-.289*r,seed*452+i)
    if umbel is not None:
        direction,k=umbel
        high=end+.017*Y+.01*bend+.029*shoot
        tip=high+.036*unit(.46*shoot+Y)
        wire(m,[end,high,tip],[.0026,.0024,.0021],'87823c')
        m.head(tip,unit(np.asarray(direction)),seed,k)
def plant(lev=0):
    m=Fern(lev)
    m.shoots=[]
    # Ignoring the nearest flowers, the bush is deliberately asymmetric.
    # Keep a narrow channel for a label in front of the main root.
    for j,(phase,h,r,n,head) in enumerate([
        (-2.47,.164,.105,10,((-.8,.91,-.21),1.)),
        (-1.68,.310,.072,13,None),
        (-1.07,.17,.116,10,((.79,.824,-.927),1.118)),
        (-.36,.215,.095,10,((.732,1.231,.148),.926)),
        (.19,.145,.107,9,((.862,.838,.642),1.056)),
        (.907,.108,.111,8,((.244,.763,1.11),.88)),
        (2.43,.161,.083,9,((-.443,.684,1.361),1.153)),
        (3.02,.105,.127,8,((-.942,.811,.415),1.041)),
        (2.59,.329,.063,13,None),
        (.007,.197,.008,9,((.203,1.245,.573),.981))]):
        end=horizontal(phase)*r+Y*h
        start=len(m.faces)
        branch(m,j,end,n,phase,698+j*37,head,h>.215)
        m.shoots.append((start,len(m.faces),phase))
    return m
def make(add):
    add('scarlet-geranium','Scarlet geranium','Nature',
        'geranium summer pelargonium plant scarlet red bloom flower leaves garden window shop houseplant terrace',
        'A sprawling geranium with scalloped leaves and eight scarlet flower heads. Set the pivot at the soil level in a pot or a border.',
        plant,(34,13),base=('close','Close'),states=[
            ('breeze','Stirring','A light breeze turns the edges of the leaves and flutters the petals.',lambda:Breeze(plant())),
            ('room','Room','Fewer sides on the stems and a simplified fold in each leaf.',lambda:plant(1)),
            ('light','Light','Simple cutouts and open growth, retaining depth. For a row of pots.',lambda:plant(2)),
            ('distant','Distant','Selected outer leaves and crossed sprays. Use when the plant stands under 56 pixels tall.',lambda:rollup(plant()))],
        summary='One cutout material. Two distinct rounded leaves and two floret patterns with shallow normals. Use the static choices for rows and borders.')
