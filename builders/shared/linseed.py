"""Two strokes for the leaf, three cupped petals and a yellow eye.
Paint a mirror pair, brushing in the grain direction of each upright.
The lower half of the atlas is the panel. Grain still repeats in U.
"""
from oldpaint import *
LEAD='355853'
LAKE='3e6661'
STORM='325955'
DEEP='244443'
OPAL='6f9a86'
LINE='d1a968'
CANDLE='f2cc7d'
CORN='dd9b51'
SORREL='af5439'
CAP='823739'
PINK='f19d69'
WOOD='a3673e'
DIAMOND='eac78c'

def arch(canvas,pivot,width,tall,color,pen):
    x,b=pivot
    path=[(x-width,b)]
    path.extend([(x+width*cos(a),b-tall+width+1.32*width*sin(a))for a in np.linspace(pi,2*pi,71)])
    path.extend([(x+width,b),path[0]])
    canvas.line(path,color,pen)

def tulips():
    q=Paint(320,640,ss=4,bg=LAKE)
    x=160.
    for z,col,w in [(0,LEAD,8.4),(5.5,LINE,2.1),(11.7,'527d68',3.1),(16.3,'91ab76',.917)]:
        arch(q,(x,613.-z),133-z,540.-1.95*z,col,w)
    def curve(a,b,c,d,n=32):
        t=np.linspace(0.,1.,n)[:,None]
        a,b,c,d=map(np.asarray,(a,b,c,d))
        return (1.-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
    def stroke(a,b,c,d,w,ink,accent=None):
        mid=curve(a,b,c,d)
        v=np.gradient(mid,axis=0)
        n=np.column_stack((-v[:,1],v[:,0]))
        n/=np.maximum(1.e-8,np.linalg.norm(n,axis=1)[:,None])
        thick=np.sin(np.linspace(0.,pi,len(n)))**.71*w*.5
        q.poly(np.vstack([mid+n*thick[:,None],(mid-n*thick[:,None])[::-1]]),ink)
        if accent:q.line((mid+n*(thick*.38)[:,None])[3:28],accent,1.5)
    def button(c,r,ink):
        u,v=c
        q.oval((u-r,v-r,u+r,v+r),ink)
    def bell(at,scale,ang):
        z=radians(ang);R=np.array([[cos(z),-sin(z)],[sin(z),cos(z)]])
        def pen(*p):return (np.asarray(p)@R.T)*scale+at
        for dx,sz,col in [(0.,-60.,CORN),(-5.,-51.,CAP),(5.,-51.,CAP)]:
            stroke(*pen((0,3),(-8+dx,-15),(dx,-43),(2*dx,sz)),22.*scale,col,CANDLE)
        for s in [-1.,1.]:
            stroke(*pen((0,2),(s*18,1),(s*26,-18),(s*29,-43)),22*scale,SORREL if s<0 else 'cd6544',PINK)
            stroke(*pen((0,9),(s*9,2),(s*19,-2),(s*28,-15)),6*scale,LINE,CANDLE)
            button(pen((s*28,-50))[0],2.48*scale,CANDLE)
        stroke(*pen((0,4),(6,-3),(14,-13),(11,-41)),16*scale,PINK,CANDLE)
        button(at,4.85*scale,CANDLE)
    stalk=curve((160,522),(132,440),(189,301),(152,209))
    q.line(stalk,DEEP,7.)
    q.line(stalk,LINE,4.3)
    q.line(stalk+np.array((1.,0)),CANDLE,1.03)
    bell((152,214),1.146,-9.)
    for side,dy in [(-1.,14.),(1.,-5.)]:
        def pts(*p):
            return np.asarray(p)*[side,1.]+[160,dy]
        def drawleaf(line,width,col):stroke(*pts(*line),width,col,'c4cc80')
        sprig=curve(*pts((-6,434),(35,391),(86,371),(66,304)))
        q.line(sprig,DEEP,6.4);q.line(sprig,LINE,3.47)
        bell(sprig[-1],.763,side*27.)
        drawleaf([(7,510),(6,472),(84,481),(92,395)],28.,'91ad72')
        drawleaf([(46,460),(67,447),(97,463),(102,415)],11.4,'778e5c')
        drawleaf([(2,412),(4,365),(96,336),(31,260)],24.,'a1b46d')
        drawleaf([(69,327),(69,314),(98,332),(98,291)],17.,'86a06e')
        drawleaf([(3,304),(4,264),(47,263),(55,196)],18.,'799e76')
        for pt,r in [((84,211),3.14),((73,235),2.13),((93,224),1.24),((90,477),2.84)]:
            button(pts(pt)[0],r,CANDLE)
        stroke(*pts((0,546),(29,543),(59,549),(88,530)),7.1,LINE,CANDLE)
        stroke(*pts((0,557),(19,566),(46,557),(63,579)),6.91,OPAL,CANDLE)
    # Painted half urn with a foot and two scribed strokes.
    q.poly([(128,484),(193,484),(170,543),(153,543)],CORN)
    q.poly([(137,495),(180,495),(168,539),(157,539)],SORREL)
    q.line([(130,489),(190,489)],CANDLE,3.3)
    q.line([(147,545),(174,545)],DIAMOND,5.7)
    button((160,567),5.2,LINE)
    q.poly([(160,574),(167,582),(160,592),(153,582)],CORN)
    return q.image().convert('RGB')
@lru_cache
def panel_maps(l):
    raw,normal,orm=milkpaint()
    size=raw.width
    substance=np.asarray(raw.convert('RGB'))
    art=np.asarray(tulips().resize((size,size),Image.Resampling.LANCZOS))
    strength=.948+.006*(substance.transpose(1,0,2).astype(float).mean(2)-210)
    a=art*np.clip(strength,.61,1.117)[:,:,None]
    color=Image.fromarray(np.clip(np.rint(np.vstack([substance,a])),0,255).astype('u1'))
    if l:
        n=176 if l==1 else 64
        return (color.resize((n,n*2),Image.Resampling.LANCZOS).quantize(94 if l==1 else 47,dither=Image.Dither.NONE),None,None)
    def stack(im,other):
        sheet=Image.new('RGB',(im.width,im.height*2))
        sheet.paste(im);sheet.paste(other,(0,im.height))
        return sheet.quantize(191,dither=Image.Dither.NONE)
    rear=np.asarray(normal.convert('RGB')).transpose(1,0,2)[:,:,[1,0,2]].astype(float)
    rear[:,:,:2]=127.5+.548*(rear[:,:,:2]-127.5)
    rear=Image.fromarray(rear.astype('u1'))
    return color.quantize(242,dither=Image.Dither.NONE),stack(normal,rear),stack(orm,Image.new('RGB',orm.size,(255,160,0)))
def enamel(l):
    tex,norm,orm=panel_maps(l)
    m=Finish(ao=[.083,.062,.044][l],rough=.625,paint=Pixels(tex),normal=norm,orm=orm,relief=.7,repeat=True)
    m.tile=tex.width
    m.lod=l
    return m
def front(m,at,w,h,s):
    t=m.tile
    uv=np.asarray(uvbox(t*.055,t*1.041,.89*t,.922*t))
    if s<0:uv[:,0]=t-uv[:,0]
    m.plane(at*.001,w*.001,h*.001,'ffffff',uv=uv)
