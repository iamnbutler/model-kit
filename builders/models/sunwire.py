"""Small goldsmith work in millimetres. Hoops are one gradual forging
from the rounded chin up to the light post. At the top the thin section
is straight to leave a predictable attachment at the origin.
"""
from mesh import *
from metalpress import pressing
from build import part
HIGH='ffe39a'
EDGE='ffffd9'
GOLD='ecb654'
WARM='d88432'
ROOT='a55a27'

def link(level=0):
    m=Mesh(rough=.252,metal=.879,ao=.0022)
    profile=[(8.41,0,WARM),(9.54,0,GOLD),(10.13,.374,HIGH),(10.391,1.18,GOLD),
             (10.17,2.026,HIGH),(9.54,2.628,EDGE),(8.704,2.745,HIGH),
             (7.982,2.318,GOLD),(7.605,1.199,WARM),(7.732,.418,HIGH),(8.41,0,WARM)]
    keep=[list(range(11)),[0,2,4,6,8,10],[0,3,6,8,10]][level]
    pressing(m,[profile[i] for i in keep],[20,12,8][level],ref=-Z,crease=.372)
    return m

def hoop(level=0):
    m=Mesh(rough=.241,metal=.882,ao=.00174)
    # Gap between the drawn sections, before adding the hinged post.
    n,k=[(22,8),(14,5),(9,4)][level]
    a0=.439
    hx,hy=12.31,16.613
    t=np.linspace(a0,tau-a0,n+1)
    path=np.c_[hx*np.sin(t),hy*(np.cos(t)-cos(a0)),np.zeros_like(t)]*.001
    radius=(1.+(1.-np.cos(t))*.317)*.001
    col=[blend(WARM,HIGH,.68+.183*cos(a*2.08)+.12*cos(a*7.1)) for a in t]
    # Close all the way around using additional rings on the post,
    # leaving no end discs inside the casting.
    if level<2:
        clasp=[(-4.61,0.,1.316,GOLD),(-4.48,0.,.933,HIGH),(-4.468,0.,.461,ROOT),
               (-3.96,0.,.442,HIGH),(3.817,0.,.439,GOLD),(4.121,0.,.562,WARM),(4.121,0.,1.119,GOLD),
               (4.504,0.,1.497,EDGE),(5.012,0.,1.368,GOLD)]
        if level==1:clasp=[clasp[i] for i in [0,2,4,6,7]]
    else:clasp=[(-4.22,0.,.623,WARM),(4.34,0.,.679,GOLD)]
    a=np.vstack((path, np.array([[x,y,0.] for x,y,r,c in clasp])*.001))
    c=col+[x[3] for x in clasp]
    h=np.r_[radius,np.array([x[2] for x in clasp])*.001]
    # Tangents are exact in the oval and along the drawn pin. Short
    # collars at either end of the post have hard normal breaks.
    tangent=np.c_[hx*np.cos(t),-hy*np.sin(t),np.zeros_like(t)]
    tangent[[0,-1]]=[1.,0.,0.]
    tangent=np.vstack([tangent,np.tile(X,(len(clasp),1))])
    rows=[]
    for p,r,v in zip(a,h,tangent):
        b=basis(v,Z)
        rows.append(p+r*circle(k)@b[:,:2].T)
    for i in range(len(a)):
        j=(i+1)%len(a)
        for u in range(k):
            s=(u+1)%k
            pts=[rows[i][u],rows[i][s],rows[j][s],rows[j][u]]
            m.face(pts,[c[i],c[i],c[j],c[j]],smooth=1 if i<n else (i+9))
    return m
def make(add):
    add('gold-link','Round gilt strap link','Objects',
     'strap ring link gilt gold fastening bag costume swimwear waist sash brass loop trim fitting',
     'A small rounded link, just over 20 mm across. Lies flat. Origin below the 15 mm opening with the polished edge up.',
     link,(24,48),base=('close','Close'),states=[
      ('room','Room','Twelve sides and a rolled highlight.',lambda:link(1)),
      ('distant','Distant','Light ring for a distant costume.',lambda:link(2))],
     summary='Thinner at the mounting face than the domed side. Single metal finish with colour along the inside lip.')
    add('gold-hoop','Oval gold hoop','Objects',
     'hoop earring jewellery jewelry oval costume fashion gold post wire accessory pierce ear pair dressing',
     'One small gold hoop with a tapered lower curve and a 0.9 mm post. The midpoint of the post is at zero along X. Hang it along −Y.',
     hoop,(34,8),base=('close','Close'),states=[
      ('room','Room','A shorter arc and a narrow post.',lambda:hoop(1)),
      ('distant','Distant','A slim oval for a moving figure.',lambda:hoop(2))],
     summary='One continuous loop, heavier at the bottom. The post provides the pivot for swinging the hoop.')
