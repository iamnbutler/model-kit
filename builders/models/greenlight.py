"""Cased enamel, opal glass, braided flex and a porcelain ceiling rose.
The lamp drops 655 mm from its ceiling datum. One draw either on or off."""
from metalpress import *
from closework import plane_field,cloud,ramp,matte,normals,quantise
from finish import Surface,Pixels
from colors import *
CEL='dfd9bb'; IVORY='f9e7c2';WHITE='fffbee'; BONE='c4b596'; GEM='184a45';RUB='31635b'
COP='9d6334'; DULL='5a3c30'; HOT='dda45a'; BULB='fff0d8';BLACK='25242e'
@lru_cache(None)
def sheet():
    n=192
    v,u=np.mgrid[:n,:n]+.5
    p=cloud(n,309,[(.54,.426),(.35,1.271),(.47,4.17)])
    f=cloud(n,739,[(.512,.67),(.44,4.52),(.319,14.32)])
    turn=plane_field(n,362,[(.6,6.2,.7),(.37,19.,1.9)])
    wear=ramp(p+.523*turn+.873*f+.36*np.exp(-((v-40.)/4.52)**2),2.11,2.76)
    verdigris=ramp(.762*p-.934*f+.348*turn-.31,1.077,1.83)
    # The baked enamel is glazed, with a dark metal substrate showing
    # at the turned edge. Other finishes occupy independent strips.
    value=.954+.017*p+.016*f+.028*turn-.461*wear
    base=rgb('fffdf5')*value[:,:,None]-wear[:,:,None]*V(23,58,81)
    depth=.000137*p+.000148*f+.000061*turn-.000657*wear
    rough=.249+.072*p+.037*turn+.199*wear
    metal=.043+wear*.783
    light=np.zeros_like(base)
    for selection,weak,bright,r,m in [
        ((v>91)&(v<130),.19,.041,.325,.839),((v>=130)&(v<162),.09,.031,.751,0.),(v>=162,.0,.009,.365,0.)]:
        fade=.947+bright*p-weak*verdigris
        base[selection]=(rgb('ffffff')*fade[:,:,None])[selection]
        rough[selection]=(r+bright*turn+.534*weak*verdigris)[selection]
        metal[selection]=m
        depth[selection]=(.00003*p-.000231*weak*verdigris)[selection]
    flex=(v>=130)&(v<162)
    wrap=(np.sin((u*.73+v)*.91)**2+np.sin((u*.53-v)*1.1)**2)*.5
    base[flex]*=.691+.296*wrap[flex,None]
    depth[flex]+=.0004*wrap[flex]
    light[v>162]=255
    def low(x):return np.rint(x.reshape(96,2,96,2).mean((1,3))*24)/24
    return quantise(base),normals(depth,.00356,.516,False),matte(low(rough),metal=low(metal)),Image.fromarray(light.astype('uint8')).convert('L')
def bell(l=0,on=False):
    c,n,o,lite=sheet()
    k=[1.,.5,.25][l]
    if l:
        c=c.convert('RGB').resize((int(192*k),)*2,Image.Resampling.LANCZOS).quantize(67,dither=Image.Dither.NONE)
        n=None
        if l==2:o=None
    p=Pixels(c)
    if on:p.light=Pixels(lite.resize(c.size))
    m=Surface(paint=p,ao=.028 if not l else .013,rough=.416,normal=n,orm=o,
        repeat=False,glow=(1.,.72,.369) if on else None)
    def turning(rows,sides,top,bottom,divide=.716):
        arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.array([q[:2]for q in rows]),axis=0),axis=1))]
        v=top+arc/arc[-1]*(bottom-top)
        pressing(m,[(*q,k*b) for q,b in zip(rows,v)],sides,u=(0.,k*192),crease=divide)
    rose=[(0,-59,BONE),(16,-59,BONE),(18,-54,WHITE),(19,-37,CEL),(29,-31,WHITE),
          (33,-28,BONE),(36,-25,CEL),(36,-22,CEL),(55,-16,IVORY),(58,-10,WHITE),(58,0,CEL),(0,0,BONE)]
    if l:rose=[rose[i]for i in [0,1,3,8,10,11]]
    turning(rose,[14,10,7][l],87,64)
    # Flex ends are both inset in a metal cord grip.
    turning([(4.65,-452,BLACK),(4.65,-58,'433331')],[7,6,4][l],134,158)
    if l==0:turning([(0,-73,DULL),(10,-73,COP),(11,-69,HOT),(11,-59,COP),(0,-59,DULL)],9,97,123)
    # Back of the shade, rolled edge, then the cream enamel inside.
    shade=[(44,-512,CEL),(44,-532,CEL),(68,-546,IVORY),(131,-569,IVORY),(202,-588,WHITE),
        (217,-591,WHITE),(220,-596,BLACK),(225,-597,BLACK),(228,-594,GEM),(228,-589,RUB),
        (224,-584,GEM),(218,-584,GEM),(167,-572,'194340'),(104,-552,'205b52'),
        (83,-544,'32695f'),(68,-526,'296055'),(64,-499,GEM),(58,-494,RUB),(30,-494,GEM),
        (25,-498,GEM),(25,-514,BLACK),(44,-512,CEL)]
    if l==1:shade=[shade[i] for i in [0,2,4,6,8,10,11,13,14,16,17,18,20,21]]
    if l==2:shade=[shade[i] for i in [0,4,8,13,17,18,20,21]]
    turning(shade,[20,15,10][l],86,7,.822)
    fitting=[(0,-595,DULL),(21,-595,'845537'),(23,-587,COP),(23,-579,HOT),(19,-568,DULL),(23,-557,HOT),
      (26,-538,COP),(29,-536,HOT),(29,-517,COP),(38,-516,HOT),(38,-510,DULL),(26,-509,'825533'),
      (26,-491,'bf7d3c'),(31,-489,COP),(32,-482,HOT),(27,-477,COP),(22,-462,DULL),(15,-460,HOT),
      (14,-443,HOT),(0,-443,COP)]
    if l:fitting=[fitting[i]for i in [0,1,6,7,10,12,14,18,19]]
    if l==2:fitting=[fitting[i]for i in [0,1,4,6,7,8]]
    turning(fitting,[12,9,6][l],96,122)
    # Light source stays inside the one material. Emission ends at the
    # socket. Scene lighting and actual lights are the caller's choice.
    glass=[(0,-655,WHITE),(14,-653,WHITE),(25,-645,BULB),(32,-632,BULB),(32,-619,BULB),
        (29,-611,'f9e6cd'),(21,-602,CEL),(18,-594,CEL),(0,-594,BONE)]
    if l:glass=[glass[i]for i in [0,2,3,5,7,8]]
    turning(glass,[14,9,7][l],186,169,.341)
    return m
def make(add):
    add('enamel-drop','Green enamel pendant','Lighting','pendant workshop industrial hanging light shade lamp ceiling enamel flex bulb brass ceramic',
        'A spun green shade with a pale liner, hung from a porcelain rose. Pivot at the ceiling, 655 mm to the tip. Centre of the opal globe 624 mm down.',bell,(26,-12),
        base=('off','Unlit'),states=[
          ('lit','Lit','Warm emissive globe. No scene light in the file.',lambda:bell(on=True)),
          ('room','Room','Fewer rings, unlit.',lambda:bell(1)),
          ('room-lit','Room, lit','Fewer rings with a glowing bulb.',lambda:bell(1,True)),
          ('distant','Distant','Simple silhouette, unlit.',lambda:bell(2))],
        summary='One draw. A packed metallic and roughness sheet separates cord, glazed metal, opal glass, porcelain and the rubbed brass fittings.')
