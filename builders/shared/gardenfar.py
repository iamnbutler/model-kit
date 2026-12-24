"""Distant flowering plants. Keep the real location and orientation of
the outside leaves, spread the remaining budget evenly over the canopy.
Project each flower head onto two crossing planes centred on the calyx.
All heads use a tiny shared atlas. Pigment only, no shadows or highlights.
"""
from farfoliage import *
from copy import copy
def flowers(m,n=2):
    atlas=[]
    for tip,axis,seed,lo,hi in m.buds[:n]:
        u=unit(np.cross(Y,axis));v=np.cross(axis,u)
        for R in (np.stack([u,v,axis],-1),np.stack([axis,v,-u],-1)):
            q=copy(m);q.faces=[]
            a=Mesh();a.faces=m.faces[lo:hi]
            q.put(a,at=-R.T@tip,R=R.T)
            origin,ppu,ink,norm,z,alpha=bake_mask(Layers.raw(q),ppu=275,ss=4,extra=.255)
            # Fit around all visible pigment. Keep a border of 3 pixels.
            y,x=np.where(alpha>.122)
            left=x.min()-3;top=y.min()-3
            right=x.max()+4;bottom=y.max()+4
            im=ink.crop((left,top,right,bottom))
            atlas.append(im.resize((34,34),Image.Resampling.LANCZOS))
    return atlas

def representatives(m,n):
    a=[]
    for lo,foot,u,v,normal,size,slot,col,seed in m.fronds:
        center=foot+v*.16*size
        a.append(np.r_[center,normal*.071])
    p=np.array(a)
    # Measure support of each leaf in a sphere of evenly spaced directions.
    # Include the width and reach of tilted leaves at the silhouette.
    j=np.arange(160)
    up=2.*(j+.5)/len(j)-1.
    side=np.sqrt(1-up**2)
    direction=np.stack([np.cos(2.4*j)*side,up,np.sin(2.4*j)*side],axis=1)
    points=p[:,:3]@direction.T
    length=np.array([q[5] for q in m.fronds])
    projected=1.-np.square((p[:,3:]/.071)@direction.T)
    extreme=points+length[:,None]*.44*np.sqrt(np.maximum(0.,projected))
    score=np.bincount(extreme.argmax(0),minlength=len(a))
    chosen=list(np.where(score>0)[0])
    d=np.linalg.norm(p[:,None]-p[None,:],axis=2)
    while len(chosen)<n:
        spread=np.min(d[chosen],axis=0)*(length/.10)**.43
        chosen.append(int(np.argmax(spread)))
    return sorted(chosen)
def rollup(m,leafcount=56):
    from geraniumprint import plants,START
    if hasattr(m,'carrier'):del m.carrier
    atlas=flowers(m)
    sprigs,_,cell,edge=plants(2)
    sheet=Image.new('RGBA',(edge+cell*2,cell+2*34),(0,0,0,0))
    sheet.paste((255,255,255,255),(0,0,edge-2,sheet.height))
    sheet.paste(sprigs.crop((0,0,sprigs.width,cell)),(0,0))
    for i,im in enumerate(atlas):sheet.paste(im,(edge+i%2*cell,cell+34*(i//2)))
    sheet=bleed(np.array(sheet),n=112)
    result=Surface(rough=.759,both=True,cut=True,paint=Pixels(sheet),repeat=False)
    chosen=representatives(m,leafcount)
    axes=[]
    for lo,hi,phase in m.shoots:
        tip=next((p for p,axis,seed,j,k in m.buds if lo<j<hi),None)
        if tip is None:
            tip=max([elem[1] for elem in m.fronds if lo<=elem[0]<hi],key=lambda a:a[1])
        u=V(-sin(phase),0,cos(phase))
        foot=V(.021*cos(phase),-.0015,.021*sin(phase))
        axes.append((lo,hi,foot,tip))
        result.face([foot-.0064*u,foot+.0064*u,tip+.0025*u,tip-.0025*u],'78713d')
    for i in chosen:
        lo,foot,u,v,normal,size,slot,col,seed=m.fronds[i]
        grow=1.121 if foot[1]<.293 else 1.057
        uv=np.asarray(uvbox(0,0,1,1))
        corners=(uv-START)*size*grow
        points=foot+np.outer(corners[:,0],u)+np.outer(corners[:,1],v)
        c=[tint(col,.82 if y<.15 else 1.) for x,y in uv]
        result.face(points,c,side=normal,uv=V(edge+cell*slot,0)+cell*uv,norm=normal)
        # The isolated leaves above the dome keep a visible stalk.
        if foot[1]>.229:
            a,b=next((a,b) for start,end,a,b in axes if start<=lo<end)
            if np.linalg.norm(foot-b)<.0001:continue
            q=mix(a,b,np.clip((foot[1]-.035)/b[1],0,1))
            across=.00363*unit(np.cross(foot-q,Z))
            result.face([foot+.003*unit(foot-q),q-across,q+across],'857b42')
    for i,(tip,axis,seed,lo,hi) in enumerate(m.buds):
        u=unit(np.cross(Y,axis));v=np.cross(axis,u)
        dims=np.vstack([f[0] for f in m.faces[lo:hi]])
        for j,R in enumerate((np.stack([u,v,axis],-1),np.stack([axis,v,-u],-1))):
            p=dims@R
            w,h,d=np.ptp(p,0)
            centre=R@((p.max(0)+p.min(0))*.5)
            dim=V(w,h)*(1.036 if not j else 1.011)
            uv=np.array(uvbox(0,0,1,1))
            points=centre+((uv-.5)*V(1,-1)*dim)@R[:,:2].T
            result.face(points,'ffffff',side=R[:,2],uv=34*uv+V(edge+j*cell,cell+34*(i%2)),norm=R[:,2])
    return result
