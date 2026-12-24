"""A two-fold bath sheet on the forearm. One closed strip. From the two
free hems in front, follow it up and over the arm and around the bottom
return at the back. The two thicknesses travel separately across the crown.
"""
from bathprint import *
from build import part
from pavers import ramp

INNER=.0474
OUTER=.0598
LOOP=.0062
BACK=.27
BOTTOM=.246
SECOND=LENGTH-(INNER+OUTER+LOOP)*pi-BOTTOM-2*BACK
CUT=.313
STOCK=.00267

def section(level):
    # y,z, outward normal, development along the long edge.
    rows=[]
    n=[7,5,4][level]
    times=np.array([[1.,.939,.746,.424,.19,0.],[1.,.858,.47,0.],[1.,.37,0.]][level])
    def add(y,z,ny,nz,s):
        if rows and abs(s-rows[-1][-1])<1e-8:return
        rows.append((y,z,ny,nz,s))
    for t in times:add(-t*BOTTOM,OUTER,0,1,(1.-t)*BOTTOM)
    start=BOTTOM
    for a in np.linspace(0,pi,n+1):
        add(sin(a)*OUTER,cos(a)*OUTER,sin(a),cos(a),start+a*OUTER)
    start+=pi*OUTER
    if level==2:
        for t in times[::-1]:add(-t*SECOND,-OUTER,0,-1,start+t*SECOND)
        return np.array(rows)
    for t in times[::-1]:add(-t*BACK,-OUTER,0,-1,start+t*BACK)
    start+=BACK
    for a in np.linspace(0,pi,5 if not level else 4):
        add(-BACK-LOOP*sin(a),-OUTER+LOOP*(1.-cos(a)),-sin(a),-cos(a),start+LOOP*a)
    start+=pi*LOOP
    for t in times:add(-t*BACK,-INNER,0,1,start+BACK*(1.-t))
    start+=BACK
    for a in np.linspace(0,pi,n+1):
        add(INNER*sin(a),-INNER*cos(a),-sin(a),cos(a),start+INNER*a)
    start+=pi*INNER
    for t in times[::-1]:add(-t*SECOND,INNER,0,-1,start+t*SECOND)
    assert abs(rows[-1][-1]-LENGTH)<1e-10
    return np.array(rows)

def carried(level=0,printed=False):
    img,scale,lo=weave(printed,level)
    # Only the exposed half of the bolt is needed in this pose.
    span=min(img.width,int((-lo[0]+.009)*scale[0]+1))
    img=img.crop((0,0,span,img.height))
    m=Fabric(img,1/scale[0],level,scale=1.168,rough=.831,ao=.033)
    m.both=False
    # Across the doubled width, the edge away from the wrist is folded.
    # Give it a narrow round return and let one end sit low on the right.
    rows=section(level)
    half=.5*CUT
    x=np.linspace(-half,half,[12,7,4][level])
    if not level:x=np.r_[-half-.004,x,half+.004]
    u=x/half
    p=[]
    for sign in [1,-1]:
        frames=[]
        for y,z,ny,nz,start in rows:
            ease=ramp(-y,.005,.267)
            advance=sin(12*y+z*8.06)
            r=STOCK*sign*(1-.37*(abs(u)>1)) if level<2 else .0082*sign
            curl=(np.sin(9.442*u+advance)*.00652+np.cos(6.421*u-.51*y)*.00586+.0175)*ease
            # Fold the suspended edges in the direction of gravity, then
            # add a little torsion away from the receiver's wrist.
            b=z+nz*r+np.sign(z)*curl
            b+=.015*ease*u+.007*ease*np.sin(6.3*u+y*11)
            h=y+ny*r+ease*(.0081*np.sin(3.48*u+1.54*z)+.0066*u+.00444*np.cos(8*u+16*z))
            h+=.0186*np.abs(u)**3*ease*np.sign(z)+(.00085 if level else .00194)*np.sin(6*u)
            a=x+.009*ease*np.cos(2.51*u+6.23*y)+.002*advance
            a+=.005*u*ease
            xyz=np.column_stack((a,h,b))
            # Use the full end border along the free hem and the lengthwise
            # border along the open edge. The opposite edge is doubled under.
            v=np.column_stack([x+half-WIDTH*.5,np.full(len(x),start-LENGTH*.5)])
            frames.append((xyz,(v-lo)*scale))
        p.append(frames)
    for s,frames in enumerate(p):
        group=object()
        for j in range(len(frames)-1):
            (a,t),(b,h)=frames[j:j+2]
            for i in range(len(x)-1):
                pts=np.array([a[i],a[i+1],b[i+1],b[i]])
                uv=np.array([t[i],t[i+1],h[i+1],h[i]])
                if j>len(frames)//2-1:
                    pts=np.roll(pts,-1,0);uv=np.roll(uv,-1,0)
                if s:pts=pts[[0,3,2,1]];uv=uv[[0,3,2,1]]
                m.face(pts,'ffffff',uv=uv,smooth=group)
    for i in [0,-1]:
        k=object()
        for j in range(len(rows)-1):
            a,b,c,d=p[0][j],p[0][j+1],p[1][j+1],p[1][j]
            points=np.array([r[0][i] for r in [a,b,c,d]])
            uv=np.array([r[1][i] for r in [a,b,c,d]])
            uv[2:,0]+=2
            m.face(points,'eae8e8',-X if i==0 else X,uv=uv,smooth=k)
    for j in [0,-1]:
        a,b=p[0][j],p[1][j]
        k=object()
        for i in range(len(x)-1):
            pts=[a[0][i],b[0][i],b[0][i+1],a[0][i+1]]
            uv=[a[1][i],b[1][i]+V(0,2),b[1][i+1]+V(0,2),a[1][i+1]]
            m.face(pts,'dedddc',-Y,uv=uv,smooth=k)
    return m

def make(add):
    add('arm-towel','Bath sheet on an arm','Textiles','blue towel cotton folded bath terry swim cloth drape arm carrying',
        'A bath sheet folded in two and doubled over a forearm. Thread the arm along X through the hole centred on the origin. The open ends face +Z.',
        carried,(34,10),base=('blue','Plain reverse'),states=[
           ('sprigs','Flowered side','Turn the print out. Both blue edges remain visible under the flowers.',lambda:carried(0,True)),
           ('room','Room','Lighter model with the full folded return still intact.',lambda:carried(1)),
           ('distant','Distant','The two layers merge at this size into a single hanging fold.',lambda:carried(2))])
