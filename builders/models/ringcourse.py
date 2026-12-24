"""A course between two storeys. Match the 244 mm structural depth.
No beam or plate projects into a stairwell, door or fitted furniture."""
from reveals import core,THICK,SPAN
def course(l=0,corner=False):
    m=core(w=THICK if corner else SPAN,h=THICK,deep=THICK,lev=l)
    for p,c,uv,*_ in m.faces:
        if p[:,2].max()<-.24399:c[:]*=[.91,.832,.72]
        elif p[:,2].min()>-.00001:c[:]*=[1,.97,.958]
        else:c[:]*=[.943,.879,.762]
    return m
def make(add):
    for k,n,edge in [('floor-course','Lime floor band',False),('course-end','Corner of a floor band',True)]:
        add(k,n,'Architecture','masonry wall lime stucco floor storey plaster horizontal band cornice modular',
            ('A 244 mm cube at a return.' if edge else 'A 2.928 m strip, 244 mm high and deep.')+
            ' Fill the space between limewashed storeys. The lower inside edge is on Z = 0, the warmer tint faces out.',
            lambda:course(0,edge),(24,22),base=('near','Close'),states=[
              ('room','Room','A shallow wash.',lambda:course(1,edge)),('distant','Distant','A simple colour block.',lambda:course(2,edge))])
