"""A paper knife. Narrow, blunt-edged blade with a raised back,
a slim line on the other edge and a green polished handle. Two low
shoulders give the handle a positive stance when it is laid flat.
"""
from inkgrain import *
NAME='lb-correspondence-knife'
END=101.5
BASE_H=5.613
def guide(l):
    # x, centre of section, maximum thickness, half-width, notch.
    yield -98.4,5.55,1.424,5.173,.0,RIM
    if not l:
        yield -96.41,5.636,3.163,7.833,.0,BRIGHT
        yield -92.31,5.631,4.821,9.621,.0,JADE
    yield -89.81,BASE_H,BASE_H,10.257,.0,RIM
    yield -86.68,BASE_H,BASE_H,10.012,.0,BRIGHT
    if l<2:
        yield -81.41,5.518,4.392,8.524,.0,GUN
        yield -76.802,5.43,4.121,8.011,.0,JADE
    yield -44.16,5.597,5.351,10.119,.0,JADE
    yield -21.265,5.511,4.223,8.632,.0,JADE
    if l<2:yield -18.36,5.566,4.422,9.111,.0,GUN
    yield -15.614,BASE_H,BASE_H,11.661,.0,RIM
    yield -12.72,BASE_H,BASE_H,11.642,.0,BRIGHT
    if not l:
        yield -11.714,5.581,4.731,10.174,.0,GUN
        yield -10.171,5.587,4.853,10.147,.0,RIM
    yield -8.46,5.594,2.189,9.62,.0,RIM
    if l<2:
        yield -5.492,5.47,2.024,8.908,.0,BRIGHT
        yield 1.516,5.24,1.93,7.714,.0,GUN
    yield 57.,4.298,1.43,7.161,-.643,GUN
    if not l:yield 72.,4.036,1.218,6.23,-1.527,GUN
    yield 86.,3.749,.882,4.796,-2.939,GUN
    yield 96.,3.569,.712,2.821,-4.779,GUN
    if l<2:yield 100.09,3.472,.417,1.439,-5.843,GUN
    yield END,3.38,.291,.31,-6.447,GUN
def section(q,l):
    x,y,a,b,z,k=q
    if x<-8.8:
        v=[(-.648,-.817),(-.912,-.516),(-1.,.0),(-.852,.51),(-.616,.893),(.0,1.)]
    else:
        v=[(-.71,-.432),(-1.,-.234),(-.914,.0),(-.438,.713),(-.186,.96),(.0,1.)]
    if l==2:v=[v[1],v[-1]]
    elif l==1:v=[v[1],v[3],v[-1]]
    tab=v+[(-u,p)for u,p in v[-2::-1]]+[(.0,-1.)]
    # Use the thickness as the vertical dimension. Side angles
    # turn gradually from the grip to a low ridge along the blade.
    xz=np.array([(u,h)for u,h in tab])
    v=xz[:,1]*a
    if x<-8.8 and y==a:
        # A shallow flat crosses the whole centre of the ferrule.
        v[v<-.79*a]=-a
    return np.column_stack([np.full(len(v),x),y+v,z+xz[:,0]*b])
def cap(m,l,p,t,side):
    # Triangulate around the interior. A corner fan would cross the
    # bevel and turn back through itself on the last millimetre.
    ctr=p.mean(0)
    uv=map_face(p)
    mid=uv.mean(0)
    for j in range(len(p)):
        face(m,l,[p[j-1],p[j],ctr],t,side,np.array([uv[j-1],uv[j],mid]))
def build(l=0):
    m=chart(l)
    old=None
    for row in guide(l):
        p=section(row,l)
        if old is not None:
            for j in range(len(p)):
                i=(j+1)%len(p)
                t=[old[j],old[i],p[i],p[j]]
                u=row[-1]
                c=BRIGHT if u==GUN and (l<2 and j in [0,len(p)-3])and row[0]>.0 else u
                # Walk the circumference from the lower edge of
                # the blade up the back and turn towards the tip.
                a,b=j/len(p),(j+1)/len(p)
                uv=np.array([(.0,a),(.0,b),(1.,b),(1.,a)])
                # Triangulate nonplanar facets at the shoulder and the
                # bent point on the flatter diagonal. Preserve hard
                # edges where a face crosses the bevel of the blade.
                def score(q):
                    f,g,h,r=np.asarray(q)
                    return float(unit(np.cross(g-f,h-f))@unit(np.cross(h-f,r-f)))
                v=score(t)
                if v<.977:
                    if score(t[1:]+t[:1])>v:
                        t=t[1:]+t[:1]
                        uv=uv[[1,2,3,0]]
                    for ids in ([0,1,2],[0,2,3]):face(m,l,np.array(t)[ids],c,None,uv[ids])
                else:face(m,l,t,c,None,uv)
        else:cap(m,l,p,BRIGHT,-X)
        old=p
    cap(m,l,p,GUN,X)
    return m
def make(add):
    add3(add,NAME,'Marbled paper knife','Stationery',
       'desk paper letter mail post office envelope cutter opener steel brass marble pen tool',
       'A dull letter opener with a narrow bevel on each side. The handle lies against negative X. The origin rests on the writing surface.',
       'A low spine runs along the paper knife toward the swept point.',build,(21.,33.))
