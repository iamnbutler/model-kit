"""A left last in millimetres. Origin on the floor below the ankle.
Forefoot along +Z, outside to +X. Ring functions share consistent
sections so two complete soles are joined without interior discs.
"""
from shoegrain import *
from scipy.interpolate import PchipInterpolator
from build import part
CREPE='493734'
BASE='322423'
CORK='a5663b'
WAX='c98a54'
HIDE='eed4ab'
LINING='d99e68'
CHERRY='8e4737'
WINE='63312c'
SEAM='ce935e'
RUSSET='b96336'
BRONZE='ba773b'
HONEY='f3c178'
# heel, seat, waist, joint, tip. Asymmetry is most pronounced along
# the inner arch and next to the big toe. The toe is softly rounded.
ZP=[-64,-62,-58,-51,-41,-25,-5,18,25,47,68,91,114,134,150,161,174,185,193,198,200]
RADIUS=[0.,12,22.23,31,36.9,40.97,41.1,40.5,40.,39.74,42.3,50.4,54.3,55.47,54,51.,44.,34.,23.,11.91,0.]
MID=[0.,0.,0.,.28,.36,.86,1.15,2.46,3.13,5.46,7.33,9.47,10.36,11.22,10.34,8.97,5.32,1.06,-1.09,-1.676,-2.]
rad=PchipInterpolator(ZP,RADIUS);axis=PchipInterpolator(ZP,MID)
low=PchipInterpolator([-64,-19,17,21,26,43,58,77,102,142,156,173,190,200],
        [0,0,0,.66,7.8,5.9,3.,.32,0,0,0,1.,5.11,9.31])
bed=PchipInterpolator([-64,-34,-9,46,87,119,151,161,184,200],
        [20.,19.72,19.5,17.98,12.5,11.69,12.13,12.873,16.56,20.5])
def shape(level):
    return [
        ZP,
        [-64,-58,-41,-8,18,25,58,97,134,161,185,198,200],
        [-64,-51,-18,18,34,84,142,185,200]][level]
class Last:
    def __init__(self,level=0):
        self.level=level
        z=np.array(shape(level),float)
        t=np.concatenate((z,z[-2:0:-1]))
        s=np.r_[np.ones_like(z),-np.ones_like(z[1:-1])]
        self.n=len(t);self.half=len(z)-1
        self.side=s
        self.step=t;self.k=np.arange(self.n)
        self.xyz=np.c_[axis(t)+rad(t)*s,0.*t,t]
        self.xz=self.xyz[:,[0,2]]
        self.heel=low(t);self.bed=bed(t)
        self.v1=np.roll(self.xyz,-1,axis=0)-self.xyz
        self.v1/=np.linalg.norm(self.v1,axis=-1,keepdims=True)
        self.normal=np.cross(Y,self.v1+np.roll(self.v1,1,axis=0))
        self.normal/=np.linalg.norm(self.normal,axis=-1,keepdims=True)
        self.circ=np.linalg.norm(np.roll(self.xyz,-1,axis=0)-self.xyz,axis=1)
        self.u=np.r_[0.,np.cumsum(self.circ)]/np.sum(self.circ)*SHW*2.
    def edge(self,h,trim=0):
        return self.xyz+np.expand_dims(h,-1)*Y-np.expand_dims(trim,-1)*self.normal
    def lid(self,m,r,c,up=True):
        # Only adjacent stations are connected. This keeps both the
        # longitudinal toe spring and the recess under the arch.
        for i in range(self.half):
            j=i+1
            ids=[i,j,-j,-i]
            if i==0:ids=ids[:-1]
            if j==self.half:ids.pop(2)
            p=r[ids]
            m.face(p,c,side=Y if up else -Y,uv=V(143.,223.)+p[:,[2,0]]*V(1.219,.216))
    def sideband(self,m,rings,invert=False,soft=False,whole=False):
        uid=object() if soft else None
        us=np.interp(self.u,[0,self.u[self.half],self.u[-1]],[0,SHW*.5,SHW]) if whole else self.u
        for j,((rr,c,a),(qq,d,b)) in enumerate(zip(rings,rings[1:])):
            if not soft:uid=object()
            c=colors(c,self.n);d=colors(d,self.n)
            for i in range(self.n):
                k=(i+1)%self.n
                pts=np.array([rr[i],rr[k],qq[k],qq[i]])
                cc=np.array([c[i],c[k],d[k],d[i]])
                uv=uvbox(us[i],b,us[i+1]-us[i],a-b)
                # The outline travels from the rear seam towards the
                # outside toes first. Positive vertical rise faces out.
                if not invert:
                    pts=pts[::-1];cc=cc[::-1];uv=uv[::-1]
                m.face(pts,cc,uv=uv,smooth=uid)
    def sole(self,m,light=False,exposed=False):
        l=self.level
        h=self.heel
        top=self.bed
        welt=self.edge(top,2.15)
        foot=self.edge(h,1.16)
        if light:
            a,b,c,d='694526','aa6635','eaa359','d78c43'
        else:a,b,c,d=CREPE,BASE,'a96843','7c4026'
        self.lid(m,foot,a,False)
        if l==0:
            rows=[(foot,a,196.),(self.edge(h+1.81),b,193.),(self.edge(h+4.11),a,187.),
                  (self.edge(h+4.23,.91),c,186.),(self.edge(top-3.8,.71),b,173.),
                  (self.edge(top-3.13),d,171.),(self.edge(top-.84,.31),c,166.),(welt,d,164.)]
        elif l==1:rows=[(foot,b,195.),(self.edge(h+3.876),a,190.),(self.edge(top-2.93),d,170.),(welt,c,165.)]
        else:rows=[(foot,b,195.),(welt,d,165.)]
        self.sideband(m,rows)
        weltin=self.edge(top+(1.27 if not l else .922),4.47)
        if l<2:self.sideband(m,[(welt,c,204),(weltin,HIDE,213)])
        else:weltin=welt
        if exposed:
            self.lid(m,weltin,'deb17a')
        return weltin

def court(level=0,left=True):
    # Walking pumps with a rounded toe cap and an open throat.
    p=Last(level);m=Tack(level)
    foot=p.sole(m)
    z=p.step
    # Spread the rim around the heel. The closed counter lies behind the
    # ankle, the cut vamp sweeps into the hollow of the instep.
    u=(z+64.)/264.
    t=np.arccos(np.clip(1.-2.*u,-1.,1.))*p.side
    a=1.-np.cos(t)
    x=6.3*u+39.71*np.sin(t)*(1.04+.088*np.cos(t*2)+.071*u)
    throat=-57.+89.75*a
    x+=np.sin(t)*.8
    height=52.+24.*(1-u)**2.63+14.75*u**3.72
    height+=3.21*np.cos(2*t)+1.7*np.sin(t+.36)*np.sin(t)**2
    ring=np.c_[x,height,throat]
    hi=np.stack((np.sin(t),0.*t,-np.cos(t)),1)
    edge=ring+hi*1.38-Y*1.26
    lip=ring+hi*.84+Y*.79
    line=ring-hi*1.44+Y*.3
    def upper(v):
        # Heel stays nearly vertical. The forepart balloons out over the
        # toes before it turns sharply inwards at the cut of the vamp.
        f=ramp(z,83.,181.)
        fall=v**2.11*(1.-f)+v**1.57*f
        cur=mix(foot,edge,fall[:,None])
        up=v**.79*(1.-f)+(v**.913)*f
        cur[:,1]=foot[:,1]*(1.-up)+edge[:,1]*up
        cur+=np.sin(v*pi)*p.normal*(2.41-.44*ramp(z,53.,122.)[:,None])
        # The front of the leather stays full below the toe but avoids a
        # sharp ridge along the centre seam.
        cur[:,1]-=np.sin(v*pi)*f*2.17
        return cur
    rows=[(foot,WINE,130.)]
    for j,v in enumerate([[.148,.331,.593,.791,.948],[.26,.526,.797],[.532]][level]):
        q=upper(v)
        shade=blend(WINE,CHERRY,.523+.463*np.sin(v*pi))
        rows.append((q,shade,130-v*102))
    rows.append((edge,'79372c',28.))
    p.sideband(m,rows,soft=True,whole=True)
    liner=p.edge(p.bed+2.24,6.61)
    lining=ring-hi*1.67-Y*2.14
    if level==0:
        p.sideband(m,[(edge,'632c20',156),(lip,'c67043',151),(line,'b67041',144),(lining,'cb8348',139)],soft=True)
        inside=[(lining,'ab7044',205.),(upper(.731)-hi*2.76-Y*1.37,'b98352',214.),(upper(.374)-hi*2.71-Y*1.34,'b47249',229.),(liner,'734129',244.)]
    elif level==1:
        p.sideband(m,[(edge,'a95835',155.),(lining,'d79154',138.)])
        liner=np.c_[x*.68,height*.172+16.,throat*.91+.2]
        inside=[(lining,'b97b42',205.),(liner,'73432c',244.)]
    else:
        liner=np.c_[x*.817,height*.202+21.,throat*.932+1.2]
        inside=[(edge,'955f41',206.),(liner,'4e3028',241.)]
    p.sideband(m,inside,soft=True)
    p.lid(m,liner,HIDE if not level else ('ae7045' if level==1 else '75402b'))
    return m.finish(left)
def make(add):
    add('walking-pump','Oxblood walking shoe','Objects',
        'shoe leather low heel clothing foot slip on flats welt pump left right walking oxblood burgundy',
        'A round-toed walking shoe in dark red leather, with a low heel, welt and lined interior. Place the pivot on the floor below the ankle, toe pointing along +Z.',
        court,(49,31),base=('left','Left'),states=[
            ('right','Right','The mate, retaining the curve of the arch.',lambda:court(0,False)),
            ('left-room','Left in a room','Simplified lining and a small colour sheet.',lambda:court(1)),
            ('right-room','Right in a room','Matching right shoe.',lambda:court(1,False)),
            ('left-far','Distant left','Reduced silhouette, no texture.',lambda:court(2)),
            ('right-far','Distant right','Matching outline.',lambda:court(2,False))],
        summary='Stitched welt, piping on the turned edge and separate heel and ball bearing areas on the floor. A single opaque material.')
