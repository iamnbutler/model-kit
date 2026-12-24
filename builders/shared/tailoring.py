"""Author a cut from a flat rectangular bolt. Keep selvages, all notches
and the folds that matter, decimating in the undeformed UV domain.
"""
from draping import *
import shapely
from scipy.spatial import cKDTree
from scipy.ndimage import binary_dilation
class Cut(Quilt):
    def layout(self,inside):
        self.full=self.f.copy()
        keep=np.all(inside[self.f],axis=1)
        # Remove both triangles at a notch so the boundary is orthogonal.
        use=np.repeat(keep.reshape(-1,2).all(1),2)
        self.f=self.f[use]
        self.mask=np.zeros(len(self.p),bool)
        self.mask[self.f]=True
        self.mass[~self.mask]=0
        links=[]
        for ij,r in self.links:
            ok=self.mask[ij].all(1)
            links.append((ij[ok],r[ok]))
        self.links=links
        self.boundary()
        return self
    def boundary(self):
        e=np.sort(np.vstack([self.f[:,[j-1,j]] for j in range(3)]),axis=1)
        ed,c=np.unique(e,axis=0,return_counts=True)
        self.edge=ed[c==1]
        self.hem=np.zeros(len(self.p),bool)
        self.hem[self.edge]=True
        xy=self.ref[:,[0,2]]
        around=np.zeros_like(xy)
        for e in self.edge:
            d=xy[e[0]]-xy[e[1]]
            d/=np.linalg.norm(d)
            around[e[0]]+=d
            around[e[1]]-=d
        # A step that affects the cutting line is retained at all levels.
        # Contiguous rows in the straight parts can be reduced.
        self.corner=np.flatnonzero(np.linalg.norm(around,axis=1)>.244)
        line=shapely.linestrings(xy[self.edge])
        outline=shapely.polygonize(line).geoms[0]
        self.rim=cKDTree(xy).query(np.array(outline.exterior.coords)[:-1])[1]
        self.border=outline.simplify(1.e-10)
        shapely.prepare(self.border)
    def normals(self):
        p=self.p[self.f]
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        N=np.zeros_like(self.p)
        for j in range(3):np.add.at(N,self.f[:,j],n)
        return N/np.maximum(1.e-16,np.linalg.norm(N,axis=1,keepdims=True))
    def fit(self,target,initial=None,crease=.004,hem=.8):
        # Greedy curvature selection in material space. Re-triangulate a
        # 2D domain only. Preserve the seam outline by retaining all corners.
        self.warp=self.ref[:,[0,2]]
        w=self.warp
        active=np.where(self.mask)[0]
        u=w[active]
        n=self.normals()
        chosen=np.zeros(len(w),bool)
        chosen[self.corner]=True
        if initial is not None:chosen[np.array(initial,dtype=int)]=True
        self.last=None
        valid=None
        for step in range(500):
            ids=np.flatnonzero(chosen)
            g=Delaunay(w[ids])
            f=ids[g.simplices]
            if not self.mask.all():
                # Block a Delaunay edge across a re-entrant notch. Insert
                # the midpoint of a missing selvage and re-triangulate.
                count=len(w)
                ring=np.flatnonzero(chosen[self.rim])
                loops=np.r_[ring,len(self.rim)+ring[0]]
                required=np.sort(np.column_stack([self.rim[loops[:-1]],self.rim[loops[1:]%len(self.rim)]]),axis=1)
                edges=np.sort(np.vstack([f[:,[j-1,j]] for j in range(3)]),axis=1)
                present=np.isin(required@np.array([count,1]),edges@np.array([count,1]))
                if not np.all(present):
                    assert np.all(np.diff(loops)[~present]>=2)
                    chosen[self.rim[((loops[:-1]+loops[1:])//2)[~present]%len(self.rim)]]=True
                    continue
            # Boundary vertices of this pattern fall on grid axes, making
            # rejected outside faces recognizable by their edge midpoints.
            if self.mask.all():
                valid=np.ones(len(f),bool)
            else:
                cp=w[f].mean(1)
                valid=shapely.contains_xy(self.border,cp[:,0],cp[:,1])
            self.last=f[valid,::-1]
            if len(self.last)>=target or len(ids)==len(active):break
            face=g.find_simplex(u)
            assert face.min()>=0
            transform=g.transform[face]
            a=np.einsum('ijk,ik->ij',transform[:,:2],u-transform[:,2])
            bary=np.column_stack((a,1-a.sum(axis=1)))
            def score(src):
                interp=np.einsum('ij,ijk->ik',bary,src[f[face]])
                return np.linalg.norm(src[active]-interp,axis=1)
            error=score(self.p)+crease*score(n)
            error*=1.+hem*self.hem[active]
            # Insert in small batches, at least one per wave. Do not
            # select two samples on the same triangle in a wave.
            wanted=max(1,min(round((target-len(self.last))*.55),max(3,len(ids)//4),75))
            score_idx=np.argsort(-error,kind='stable')
            order=score_idx[~chosen[active[score_idx]]]
            if not len(order):break
            selected=set();near=set()
            for i in order[:max(25,wanted*14)]:
                if face[i] in selected or int(active[i]) in near:continue
                chosen[active[i]]=True
                selected.add(face[i])
                if len(selected)>=wanted:break
                k=active[i]
                near.update(k+u+v*(self.cols+1) for u in [-1,0,1] for v in [-1,0,1])
        p=self.p[self.last]
        assert np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).min()>1e-10
        return self.last
    def render(self,m,faces,coord=None,color=None,normals=None):
        if coord is None:coord=self.ref[:,[0,2]]*m.density
        if normals is None:normals=self.normals()
        if color is None:color=np.tile(rgb(m.base),(len(self.p),1))
        for f in faces:m.face(self.p[f],color[f],norm=normals[f],uv=coord[f])
        return m
