"""A small English pear-shaped porcelain pot, thrown in sections.

The belly and the lining have separate generating profiles. The
drawing path starts at the open hole in the lining and emerges at
the lower edge of the lip on -X. The grip is one continuous loop of
the outside wall. A vent runs through the small finial of the lid.
"""
from pearlclay import *
from functools import lru_cache
BODY='lb-bough-teapot'
COVER='lb-bough-lid'
N=[28,18,12]
# Spend detail where the long blue line, the two birds and the
# thumbnail touch the silhouette. Reduce hidden and short rings.
FOOT=[18,13,9]
REGISTER=[22,16,12]
INTERIOR=[18,14,12]
RIM=99.2
SILL=94.8
TIP=V(-130.,104.,.0)
OUTER=[
    (39.,7.),(48.3,12.2),(55.2,19.),(61.61,28.3),(64.82,38.2),
    (65.79,49.1),(64.534,59.7),(61.13,69.24),(56.24,76.4),
    (49.056,83.11),(39.,89.)]
INNER=[
    (19.,8.36),(33.,10.212),(43.78,14.77),(50.229,20.71),
    (56.26,29.219),(59.923,38.147),(61.142,48.772),(60.018,57.921),
    (56.633,66.817),(51.146,74.221),(43.92,80.632),(32.714,86.816)]
def subset(v,j):return [v[k]for k in j]
def edge(d,base,plan,n):
    for x in plan:
        r,y,tile,group=x[:4]
        v,w=x[4:6]if len(x)>=6 else(.0,1.)
        active=turn(n,r,y)
        d.band(base,active,tile,group,v,w)
        base=active
    return base
def wall(l):
    d=Clay()
    n=N[l]
    low=Belly(n,subset(OUTER,[
        list(range(11)),[0,2,3,4,5,6,7,8,9,10],[0,2,3,4,5,6,7,8,10]][l]))
    # The flat chords of the small belly pass closer to the liner.
    # Pull in three broad inner rings to keep a full wall at the grip.
    section=[(r-(2.071 if l==2 and 16.<y<77. else .0),y)for r,y in INNER]
    lining=Belly(INTERIOR[l],subset(section,[
        [0,2,3,4,5,6,7,8,9,11],[0,2,3,5,7,9,11],[0,2,3,5,7,9,11]][l]))
    i=2 if not l else 1
    spout=low.hole(-1,i,i+4,[2,1,1][l],39.8,21.836,20.1)
    lo=low.hole(1,i,i+2,1,28.29,9.734,8.111)
    j=7 if not l else 6
    hi=low.hole(1,j,j+2,1,76.83,10.73,8.16)
    j=2
    inner=lining.hole(-1,j,j+(4 if not l else 2),1,39.466,16.948,15.867)
    low.join(d,'side','bowl')
    lining.join(d,'wash','inside')
    foot=[
        (36.83,4.693,'cream','bowl'),(37.77,1.683,'line','foot'),
        (37.24,.0,'biscuit','foot'),(34.585,.0,'biscuit','sole'),
        (33.174,2.67,'biscuit','underside'),(32.,3.281,'cream','underside'),
        (.0,3.515,'cream','underside')]
    edge(d,low.loops[0],subset(foot,[[0,1,2,3,5,6],[0,2,3,6],[2,3,6]][l]),FOOT[l])
    d.band(lining.loops[0],turn(n,.0,7.98),'cream','inside')
    neck=[
        (37.417,90.548,'blue','bowl'),(37.817,91.724,'gold','neck'),
        (40.546,93.965,'blue','neck'),(40.911,96.931,'cream','neck'),
        (40.716,98.531,'line','neck'),(39.49,RIM,'gold','edge'),
        (33.207,RIM,'cream','rim'),(32.548,RIM-.716,'gold','inset'),
        (32.087,95.874,'cream','inset'),(32.156,89.448,'cream','throat')]
    lip=edge(d,low.loops[-1],subset(neck,[[0,1,2,4,5,6,7,9],[0,2,5,6,9],[2,5,6,9]][l]),REGISTER[l])
    d.band(lip,lining.loops[-1],'cream','inside')
    return d,spout,inner,hi,lo
# x to left, height, rising angle, width, height across, wall
NECK=[
 (71.56,41.,12.,18.318,17.4,3.67),
 (80.12,43.91,26.4,15.16,14.451,3.65),
 (87.71,49.84,47.36,12.824,12.473,3.41),
 (92.44,58.38,69.63,11.363,10.906,3.14),
 (96.893,71.69,69.961,9.453,9.487,3.12),
 (100.213,80.917,65.1,8.48,8.814,3.),
 (104.614,89.393,53.4,8.123,8.38,2.84),
 (110.211,95.367,39.4,8.378,8.466,2.78),
 (117.327,99.612,24.34,8.854,8.871,2.76),
 (126.614,103.317,21.614,9.442,9.713,2.714),
 (129.148,103.92,24.4,9.841,10.116,2.88)]
def section(item,n,inside=False):
    r,h,a,w,b,depth=item
    k=depth if inside else .0
    return oval(-r,h,-a,w-k,b-k,n)
def lip(n,r,shift=.0):
    ang=radians(24.4)
    c=TIP+shift*V(-cos(ang),sin(ang),.0)
    return oval(*c[:2],-24.4,r,r+.197,n)
def bill(l,d,source,dest):
    n=[12,8,6][l]
    chosen=[[0,1,2,3,4,6,7,8,10],[0,1,2,4,6,8,10],[0,2,4,6,8,10]][l]
    tube=source
    prev=.0
    for j in chosen:
        t=(j+1)/11.
        q=section(NECK[j],n)
        d.band(tube,q,'bill','pipe',prev,t)
        prev=t
        tube=q
    t0=lip(n,9.053,.261)
    t1=lip(n,7.596,.13)
    if not l:
        d.band(tube,t0,'gold','bead')
        tube=t0
    d.band(tube,t1,'gold','tip')
    tube=t1
    n=[9,7,6][l]
    for j in chosen[::-1]:
        q=section(NECK[j],n,True)
        d.band(tube,q,'cream','liner')
        tube=q
    d.band(tube,dest,'cream','liner')
# Start on the shoulder, turn downwards and return to the lower half.
HANDLE=[
     (64.83,81.55,22.54,8.256,6.84),
     (74.33,86.6,29.03,6.99,5.329),
     (82.142,91.03,23.041,7.438,5.443),
     (90.64,93.268,4.3,9.163,5.82),
     (98.392,92.176,-23.241,9.377,6.05),
     (104.812,87.572,-52.58,8.58,6.192),
     (108.047,80.007,-77.341,7.315,5.82),
     (108.653,70.138,-96.947,6.726,5.343),
     (105.782,60.721,-114.117,6.536,5.167),
     (100.847,52.579,-129.162,6.494,5.011),
     (92.318,45.237,-142.193,6.5,4.746),
     (81.182,38.911,-151.29,6.126,4.438),
     (73.639,34.372,-147.71,6.48,4.727),
     (68.307,30.968,-155.371,7.612,5.34)]
def loop(l,d,top,bottom):
    n=[8,6,5][l]
    choice=[list(range(14)),[0,2,3,4,6,7,9,11,13],[0,3,5,7,9,11,13]][l]
    rev=ring(np.concatenate((bottom.xyz[:1],bottom.xyz[:0:-1])),np.r_[.0,1.-bottom.u[:0:-1]])
    p=top;v=.0
    for j in choice:
        q=oval(*HANDLE[j],n)
        w=(j+1)/15.
        d.band(p,q,'grip','grip',v,w)
        p=q;v=w
    d.band(p,rev,'grip','grip',v,1.)
@lru_cache
def body(l=0):
    d,source,dest,top,bottom=wall(l)
    bill(l,d,source,dest)
    loop(l,d,top,bottom)
    return d.close()

# A low dome carried on a short flange. The daylight hole in the
# middle of the acorn continues into the space under the lid.
BONNET=[
  (1.74,34.37,'gold','button'),(4.525,34.232,'blue','button'),
  (9.766,32.715,'gold','button'),(11.218,30.88,'line','button'),
  (11.466,28.827,'blue','knop'),(9.628,25.851,'blue','knop'),
  (6.413,22.163,'cream','knop'),(6.537,20.11,'gold','stem'),
  (10.713,18.37,'blue','stem'),(13.3,17.41,'line','stem'),
  (20.847,15.872,'lid','dome',1.,.758),(29.177,12.388,'lid','dome',.758,.487),
  (36.851,7.603,'lid','dome',.487,.091),(39.355,5.414,'lid','dome',.091,.0),
  (40.89,4.844,'blue','dome'),(41.66,3.106,'gold','band'),
  (41.582,1.578,'cream','band'),(39.408,.0,'gold','band'),
  (34.316,.0,'cream','bed'),(30.651,.958,'cream','underside'),
  (30.367,-6.27,'cream','tongue'),(29.415,-7.381,'biscuit','tongue'),
  (27.764,-7.358,'biscuit','under'),(27.12,-6.432,'cream','bore'),
  (27.172,6.743,'cream','bore'),(21.162,11.331,'cream','soffit'),
  (12.741,13.893,'cream','soffit'),(1.457,15.914,'cream','soffit'),
  (1.448,30.55,'cream','bore')]
@lru_cache
def cover(l=0):
    q=Clay()
    indices=[[0,1,2,3,4,5,6,7,9,10,11,12,13,15,16,17,18,19,21,22,24,25,27],
       [0,2,4,6,7,9,11,13,15,17,18,19,21,22,24,27],
       [0,3,5,7,9,11,13,15,17,18,19,20,22,24,27]][l]
    def section(j):
        n=[10,8,6][l]if j<=9 or j>=25 else REGISTER[l]
        if j in (0,27,28):n=[8,6,5][l]
        return turn(n,*BONNET[j][:2])
    m=0
    for j in indices[1:]+[0]:
        a=BONNET[j]
        v,w=a[4:]if len(a)==6 else(.0,1.)
        if a[2]=='lid'and j>m+1:v=1. if m==9 else BONNET[m][-1]
        q.band(section(m),section(j),a[2],'vent' if j==0 else a[3],v,w)
        m=j
    return q.close()
