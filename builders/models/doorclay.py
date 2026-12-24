"""Low-fired clay through many summers outside. Stains can run down
the pot but throwing rings run along the course. Both are continuous
through the final meridian. Filled and hollow profiles are independent
so the filled pot carries no buried walls. Dimensions in millimetres.
"""
from closework import *
from metalpress import pressing

EARTH=.257
@lru_cache(None)
def weathered():
    n=320
    y,x=np.mgrid[:n,:n]+.5
    frit=cloud(n,620,[(.477,.25),(.676,.68),(.152,1.76)])
    stone=cloud(n,343,[(.624,2.89),(.557,7.44),(.29,1.41)])
    manganese=cloud(n,660,[(.552,3.8),(.385,1.128),(.678,13.14),(.522,31.74)])
    rounder=plane_field(n,224,[(.923,83,.81),(.343,26,1.41),(.32,70,5.1)])
    slip=plane_field(n,496,[(.591,4.2,16.45),(.32,.81,4.678),(.533,1.38,8.45)])
    fog=plane_field(n,559,[(.527,19.,8.63),(.348,2.13,1.97),(.38,.775,.57),(.327,7,4.16)])
    c=cloud(n,387,[(1.113,19),(.6,5),(.381,2.)])
    ring=map_coordinates(rounder,[y+.883*c,x],mode='grid-wrap',order=1)
    tail=map_coordinates(slip,[y,x+.731*c+.31*stone],mode='grid-wrap',order=1)
    water=ramp(.83*slip+.39*manganese+.336*tail+.254*frit-.15*stone,.4,1.776)
    ash=ramp(manganese+.3*stone-.209*tail-.173*ring,-.313,1.65)
    edge=ramp(.681*fog+.651*c+.426*stone+.361*frit+.188*ring,.963,1.832)
    dry=ramp(.33*frit+1.04*manganese+.392*c+.429*stone+.073*ring+.204*fog,1.986,2.633)
    grain=ramp(frit*1.102+.37*ring,1.766,2.64)
    pit=ramp(.625*stone-.994*frit-.19*slip,1.67,2.51)
    red=rgb('ae6341')+ash[:,:,None]*(rgb('663e2b')-rgb('ae6341'))
    red+=edge[:,:,None]*(rgb('bd7953')-red)
    red+=(.773*dry)[:,:,None]*(rgb('e6cd9e')-red)
    tone=1.+.042*ring+.024*fog+.057*stone+.062*frit+.056*tail-.136*water-.339*pit+.124*grain
    height=.000203*stone+.000273*ring+.000274*fog+.000128*tail+.000216*frit
    height+=-.000683*pit+.000338*grain+.000189*edge+.000194*dry
    roughness=.69-.08*water-.022*stone-.043*ring-.122*edge+.051*grain+.131*dry+.088*pit
    occlusion=1.-.12*pit-.04*(1.-edge)-.02*water
    return quantise(red*tone[:,:,None]),normals(height,.294/n,sigma=.497),fabric_orm(roughness,occlusion)
# Full and hollow are identical from the street. The drain in the empty
# one returns through the underside. The foot has a level bearing ring.
POTS=[
 [(9,3.8),(72,3.8),(74.2,0),(86.6,0),(90.,4.1),
  (113.2,32.7),(130.4,61.4),(142.8,94.3),(148.2,123.7),
  (149.3,148.5),(147.7,169.6),(142.7,192.3),(134,213.3),(119.5,239.9),
  (118.5,245.8),(118.9,256.7),(122.3,261.3),(133.6,264.2),(135.1,269.7),
  (134.9,277.9),(132.7,282.6),(129.3,284),(116.3,284),(111.1,282.1),(109.2,278.5),(108.7,257)],
 [(0,0),(86.6,0),(128.3,54.3),(147.8,111.1),(148.1,165.6),(136.9,207.7),(118.7,244.3),
  (119.,259.6),(134.8,265.6),(134.6,279.2),(129.1,284),(109.3,284),(108.7,257)],
 [(0,0),(88.,0),(142.,79),(154.,163.),(121.,247.),(136.,284.),(109.,284.),(108.7,257)]]
RETURN=[(109.5,236.3),(126.1,206.1),(138.2,155.1),
        (132.7,98.5),(121.6,68.1),(104.3,39.),(85.,18.),(78.,15.),(10.5,15.),(8.4,5.4),(9,3.8)]
def body(level=0,hollow=False):
    m=stock(weathered(),level==1,.693) if level<2 else Mesh(rough=.714)
    m.ao=[.037,.022,.0][level]
    p=POTS[level][:]
    if hollow:
        assert not level
        p+=RETURN
    elif not level:
        p[0]=(0,3.8)
    k=next(i for i,(r,y) in enumerate(p) if y==284)
    rows=[]
    sweep=0
    for j,(r,y) in enumerate(p):
        if j:
            w,h=p[j-1];sweep+=np.hypot(w-r,y-h)
        if j<=k:
            c=blend('ffffff','c2bfb2',float(1.-ramp(y,1.,86.)))
            c=blend(c,'e6e4ce',.577*ramp(y,211.,252.))
            c=blend(c,'ffffff',ramp(y,264.,282.))
            c=tint(c,1.-.228*np.exp(-((y-257.)/6.441)**2))
        else:
            c=blend('fffafa','b5a994',.734*ramp(284.-y,0.,29.)+.203*ramp(284.-y,32.,105.))
        if level==2:c=c*rgb('a5603f')/255
        rows.append((r,y,c,-sweep*m.tile/294. if level<2 else 0.))
    n=[20,14,8][level]
    pressing(m,rows,n,ref=-Z,u=(0.,m.tile*3) if level<2 else None,crease=.615)
    if hollow:return m
    # Reuse the coarse grit for the soil with top-down UVs. Inner ring
    # breaks up the falloff from the shaded lip in close-up. Stay level
    # inside the first 87 mm, even at reduced detail.
    xz=circle(n)@basis(Y,-Z)[:,:2].T
    edge=.1087*xz+Y*EARTH
    free=.087*xz+Y*EARTH
    coords=[O+Y*EARTH]
    def soil(pts,col):
        if level==2:col=[v*rgb('a76642')/255 for v in [rgb(c) for c in col]]
        uv=None if level==2 else np.asarray(pts)[:,[0,2]]*m.tile/.109
        m.face(pts,col,side=Y,uv=uv,norm=Y)
    for j in range(n):
        if level==0:
            soil([edge[j-1],edge[j],free[j],free[j-1]],['554e45','554e45','867c71','867c71'])
            soil([free[j-1],free[j],*coords],['867c71','867c71','67594e'])
        else:
            soil([edge[j-1],edge[j],*coords],['645b55','645b55','88786c'])
    return m
def make(add):
    add('doorstep-urn','Terracotta doorstep urn','Objects',
        'clay red pot patio urn dirt plant flower outdoor pottery garden porch soil weathered terracotta',
        'A round terracotta planter with a broad rolled rim and a 217 mm mouth. Roots start at 257 mm. Turn it to vary the stains.',
        body,(23,24),base=('soil','Planted soil'),states=[
          ('empty','Empty','A hollow vessel. The drainage hole runs through to the foot.',lambda:body(0,True)),
          ('room','Room','A full pot with a simple profile and a small colour map.',lambda:body(1)),
          ('distant','Distant','A full pot with a shaded foot and warm rim. No images.',lambda:body(2))],
        summary='Fired clay with a fine throwing line, iron streaks and patches of mineral scale. The soil is level at 257 mm at every distance.')
