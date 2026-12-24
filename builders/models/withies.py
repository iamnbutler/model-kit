"""Low oval basket in split willow. Two little wrapped handles lie
above the end stakes. The combed floor and the outside turn under a
single ring of darker willow. All dimensions here are millimetres.
"""
from closework import *

W,H=384,224
@lru_cache
def join_willow(level=0):
    y,x=np.mgrid[0:H,0:W]+.5
    # The basket is around 900mm at the rim. Each repeat is one third
    # of this, or 22 stakes crossed by 19 rounds of flattened willow.
    q=np.random.default_rng(994)
    rand=q.normal(size=x.shape)
    def grain(*spread):
        c=gaussian_filter(q.normal(size=x.shape),spread,mode='wrap')
        return c/c.std()
    wave=grain(9,25)
    wave2=grain(15,19)
    filaments=grain(.46,11)
    fib=grain(8,.56)
    # Warp and weft pass over one another. Each strand has a rounded
    # crown and is darker at the turn where it tucks behind a stake.
    u=22*x/W+.067*wave+.027*grain(14,4)
    v=(y-1)/8+.089*wave2+.032*grain(1.5,21.)
    j=np.floor(v).astype(int)
    i=np.floor(u).astype(int)
    a=abs(u-i-.5)
    b=abs(v-j-.5)
    across=(i+j)%2==0
    s=np.where(across,1.,-1.)*np.cos(a*pi)
    up=1.-ramp(a,.178,.263)
    flat=1.-ramp(b,.363,.483)
    # Raised middle of stake, raised crossing bands on every other row.
    down=(1.+np.cos(a*np.pi*1.67))*.5
    crown=np.sqrt((1.-np.minimum(1.,b*2.)**2))
    dx=(.00175+.00045*down-.000885*s)*up
    dy=(.00255+.000691*crown+.00106*s)*flat
    chosen=dy+.000044*filaments>dx
    power=np.maximum(dx,dy)
    d=np.where(chosen,filaments,fib)
    h=power+.000056*d+.000123*wave+.000021*rand
    light=ramp(power,0,.00301)
    shade=.335+.661*light+.046*s*chosen+.05*d+.033*wave+.028*rand
    crease=1.-ramp(power,.00083,.002312)
    stripes=np.array([1.363 if n==2 else .885 if n==3 else 1 if n%6 else .93 for n in range(38)])
    choice=stripes[j%len(stripes)]
    base=np.where(chosen[:,:,None],rgb('d8a369'),rgb('b37a43'))
    # A few alternating rows take the darker bark from the base of
    # the rod. Three reddish wales below the topmost round.
    tintA=rgb('7d3a22')
    dark=(j==2)|(j==4)|(j==15)
    base[dark]=tintA
    base[j==3]=rgb('efc075')
    wtones=q.uniform(.899,1.084,43)[j%43]+q.uniform(-.046,.046,22)[i%22]
    shade*=np.where(dark,1.021,choice)*wtones
    # Raised turns in crossing spiral bindings, continued on each handle.
    lay=(x/W*66.+.088*y+.011*wave)
    r=abs(lay-np.round(lay))
    braid=((y-156.188)/4.8)
    lace=abs(np.mod(braid+.461,1)-.5)
    edge=np.sin(pi*braid)
    grainy=np.cos(tau*(16*x/W+.132*y))
    binding=.88+.103*edge+.051*grainy+.038*rand+.039*wave
    hits=y>154
    cord=1.-ramp(r,.245,.507)
    cord*=.812+.192*np.cos(2*lace*pi)
    h[hits]=(.00139+.00164*cord+.00008*rand+.000091*wave)[hits]
    base[hits]=rgb('d4a263')
    shade[hits]=(binding*(.722+.432*cord))[hits]
    crease[hits]=(.62-.48*cord)[hits]
    col=base*shade[:,:,None]
    normal=normals(h,pixel=.000719,sigma=.71,wrap=True)
    rough=.557-.063*s+.053*rand+.073*crease
    ao=.984-.34*crease
    if level:
        out=Image.fromarray(col.clip(0,255).astype('uint8')).resize((144,84),Image.Resampling.LANCZOS)
        return out.quantize(128,dither=Image.Dither.NONE),None,None
    return quantise(col),normal,fabric_orm(rough,ao)

DIST=0.009
def willow(level=0):
    if level<2:
        alb,n,orm=join_willow(level)
        m=Ground(paint=Pixels(alb),normal=n,orm=orm,relief=.817,occlusion=True,rough=.631,ao=.042)
        # Sampler repeat matters for the room-scale version as well.
        ca,shadow,highlight,rim,red,deep=('fffaf4','eedac3','fffdf9','fffaf1','a4604c','c9ae94')
    else:
        m=Mesh(rough=.601,ao=.03)
        ca,shadow,highlight,rim,red,deep=('c58c50','8e5933','eab86a','d4a363','81442f','775238')
    # half width, half depth, height, tone, wall tile V, edge form
    shell=[
    (134.,81.,0.,shadow,203.,1),(137.,84.,.8,red,199.,2),
    (140.,87.,3.7,red,194.,2),(139.,86.,7.5,rim,186.,2),
    (138.7,85.8,8.7,shadow,183.,3),(142.1,89.,17.,ca,140.,3),
    (153.,98.4,46.,ca,104.,3),(161.1,106.8,83.,ca,57.,3),
    (164.6,110.1,107.4,highlight,24.,3),(164.6,110.1,111.1,shadow,12.,3),
    (167.1,112.7,112.9,red,210.,4),(168.6,114.3,116.,rim,204.,4),
    (168.2,113.7,119.7,highlight,197.,4),(165.3,111.1,122.7,rim,192.,4),
    (160.2,106.1,123.1,highlight,184.,4),(156.7,102.5,121.1,rim,178.,4),
    (155.7,101.9,117.3,rim,172.,4),(156.2,102.,112.4,red,165.,4),
    (156.7,102.7,110.,shadow,13.,5),(153.,99.,83.,ca,56.,5),
    (145.1,90.4,46.,shadow,104.,5),(134.2,81.2,17.,shadow,140.,5),
    (131.9,78.6,11.7,deep,144.,5),(129.7,76.3,9.,shadow,149.,6)]
    keep=[list(range(24)),[0,2,4,6,9,10,12,14,16,18,20,23],
          [0,6,9,12,14,17,20,23]][level]
    n=[28,20,12][level]
    a=np.arange(n)*tau/n
    uv=np.r_[0,np.cumsum(np.sqrt(np.sum(np.diff(np.c_[np.sin(np.r_[a,tau])*1.545,np.cos(np.r_[a,tau])],axis=0)**2,axis=1)))]
    # Perimeter-based U coordinates rather than equal angular increments,
    # so the weave keeps its pitch around the tight ends.
    uv=uv/uv[-1]*alb.width*3 if level<2 else uv
    sy=H/(alb.height if level<2 else H)
    weather=np.sin(5*a+.472)+.747*np.cos(a*8+.93)+.321*np.sin(a*3+.65)
    def oval(row):
        x,z,y,c,v,g=row
        wiggle=weather*ramp(y,11.7,65.)
        pts=np.c_[np.sin(a)*(x+.52*wiggle),y+wiggle*.631,np.cos(a)*(z+.41*wiggle)]*.001
        return pts,c,v/sy,g
    allrows=[oval(s) for s in shell]
    last=keep[0]
    for k in keep[1:]:
        lo,c,v,g=allrows[last]
        hi,d,w,h=allrows[k]
        mode=3 if 4<=last and k<=9 else 5 if last>=18 else 4 if k>=10 and k<=18 else 2
        if mode==3:
            v=(150. if last==4 else shell[last][4])/sy
        if mode==4:
            if last<=9:v=213./sy
            if k==18:w=161./sy
        for i in range(n):
            j=(i+1)%n
            m.face([lo[i],lo[j],hi[j],hi[i]],[c,c,d,d],
                uv=uvbox(uv[i],w,uv[i+1]-uv[i],v-w),smooth=mode)
        last=k
    for k,side in [(0,-Y),(23,Y)]:
        p=allrows[k][0]
        uv=(p[:,[0,2]]*V(891.,677.)+V(175.,80.))/sy
        m.face(p,shadow if k==0 else ca,side,uv)
    # Opposed handles with rolled backs tucked behind the wrapped lip.
    for sign in [-1,1]:
        steps=[13,9,5][level]
        v=np.linspace(0.,pi,steps)
        root=[148.94,147.79,145.43][level]
        path=np.c_[sign*(root+(173.49-root)*np.sin(v)),115.94+43.23*np.sin(v),40.8*np.cos(v)]*.001
        r=np.full(steps,[.00447,.00466,.00439][level])
        r[[0,-1]]=[.00379,.003541,.00272][level]
        t=len(m.faces)
        edges=[7,5,4][level]
        m.pipe(path,r,rim,n=edges,ref=X,caps=False)
        for i,(p,cc,us,*_) in enumerate(m.faces[t:]):
            along,j=divmod(i,edges)
            U=alb.width*.51 if level<2 else 1.
            du=U/(steps-1);dv=40./(sy*edges)
            us[:]=np.array([[along*du,171./sy+j*dv],[along*du,171./sy+(j+1)*dv],[(along+1)*du,171./sy+(j+1)*dv],[(along+1)*du,171./sy+j*dv]])
            if along==1 or along==steps-3:cc[:]=rgb(red)
    return m
def make(add):
    add('willow-workbasket','Oval sewing basket','Textiles',
      'tailoring sewing basket open wicker willow loop handle straw workbasket woven oval mending needlework yarn market',
      'An open basket with two loop handles, a dark band below the rim and a flat woven bed 9 mm above the base. The long axis runs along X.',
      willow,(32,34),base=('close','Close'),states=[
          ('room','Room','Baked basket weave and a shallow rolled edge.',lambda:willow(1)),
          ('distant','Distant','The same hollow bowl and handles in flat colours.',lambda:willow(2))],
      summary='The weave follows the distance round the oval. The wrapped rim and the loops share the same texture as the outer wall. The inside clears a 250 × 145 mm ellipse at the bottom.')
