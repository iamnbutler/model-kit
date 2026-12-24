// Offline pattern solver for a small sewn prop. SI units, doubles and one
// thread. Mesh edges, bias links, relaxed folds and unilateral contact planes.
// The output is an ordinary indexed mesh with hand-packed UVs.
#include <vector>
#include <array>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <numeric>
#include <unordered_map>
using std::max;
using std::min;
using std::vector;
struct V {
    double x,y,z;
    V operator+(const V& b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(const V& b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(double b)const{return {x*b,y*b,z*b};}
    void operator+=(V b){*this=*this+b;}
    void operator-=(V b){*this=*this-b;}
    double dot(const V& b)const{return x*b.x+y*b.y+z*b.z;}
    V cross(const V& b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
    double n2()const{return dot(*this);}
    V unit()const{return *this*(1./sqrt(max(1.e-26,n2())));}
    double get(int k) const{return k==0?x:(k==1?y:z);}
};
V high(V a,V b){return {max(a.x,b.x),max(a.y,b.y),max(a.z,b.z)};}
V low(V a,V b){return {min(a.x,b.x),min(a.y,b.y),min(a.z,b.z)};}

struct Face{int i,j,k;};
struct Link { int a,b; };
struct Rest { double length, tension,compression; };
struct Tri {
    V a,b,c;
    V interpolate(V w) const{return a*w.x+b*w.y+c*w.z;}
    // Barycentric coordinates of the closest point on this triangle,
    // including its edges. Test the seven Voronoi regions in turn.
    V weights(V p)const{
        V e=b-a,f=c-a,ap=p-a;
        double d1=e.dot(ap),d2=f.dot(ap);
        if(d1<=0 && d2<=0)return {1,0,0};
        V bp=p-b;
        double d3=e.dot(bp),d4=f.dot(bp);
        if(d3>=0 && d4<=d3)return {0,1,0};
        double z=d1*d4-d2*d3;
        if(z<=0&&d1>=0&&d3<=0){
            double t=d1/max(1e-21,d1-d3);
            return {1-t,t,0};
        }
        V cp=p-c;
        double d5=e.dot(cp),d6=f.dot(cp);
        if(d6>=0 && d5<=d6)return {0,0,1};
        double y=d5*d2-d1*d6;
        if(y<=0&&d2>=0&&d6<=0){
            double t=d2/max(1e-21,d2-d6);
            return {1-t,0,t};
        }
        double x=d3*d6-d5*d4;
        if(x<=0&&d4>=d3&&d5>=d6){
            double t=(d4-d3)/max(1e-21,d4-d3+d5-d6);
            return {0,1-t,t};
        }
        return V{x,y,z}*(1./max(1.e-27,x+y+z));
    }
};
struct Box {
    V lower{1.e5,1.e5,1.e5},upper{-1.e5,-1.e5,-1.e5};
    void include(V p){lower=low(lower,p);upper=high(upper,p);}
    void include(const Box& b){include(b.lower);include(b.upper);}
    void include(const Tri& t){include(t.a);include(t.b);include(t.c);}
    double gap(V p)const{
        V d=high(lower-p,p-upper);
        return high(d,V{0.,0.,0.}).n2();
    }
};
struct C { int i; V q,n; };
struct Branch {Box b; int l=-1,r=-1,begin=0,end=0;};
struct BVH {
    vector<Branch> nodes;
    vector<int> order;
    const Tri* t;
    int make(int a,int b){
        int key=nodes.size();
        nodes.emplace_back();
        Branch n;
        Box centers;
        for(int j=a;j<b;++j){
            const Tri& u=t[order[j]];
            n.b.include(u);
            centers.include(u.a+u.b+u.c);
        }
        if(b-a<=6){n.begin=a;n.end=b;}
        else {
            V dims=centers.upper-centers.lower;
            int k=dims.x>=dims.y?(dims.x>dims.z?0:2):(dims.y>dims.z?1:2);
            int mid=(a+b)/2;
            std::nth_element(order.begin()+a,order.begin()+mid,order.begin()+b,[&](int x,int y){
                const Tri& u=t[x]; const Tri& v=t[y];
                auto a=(u.a+u.b+u.c).get(k),b=(v.a+v.b+v.c).get(k);
                return a<b||(a==b&&x<y);
            });
            n.l=make(a,mid);n.r=make(mid,b);
        }
        nodes[key]=n;
        return key;
    }
    BVH(int size,const Tri* f):order(size),t(f){
        std::iota(order.begin(),order.end(),0);
        if(size)make(0,size);
    }
    void search(int key,V p,double& rad,V& q,int& face)const{
        const Branch& v=nodes[key];
        if(v.b.gap(p)>=rad)return;
        if(v.l<0){
            for(int j=v.begin;j<v.end;++j){
                const Tri& h=t[order[j]];
                V at=h.interpolate(h.weights(p));
                double d=(at-p).n2();
                if(d<rad){face=order[j];q=at;rad=d;}
            }
        }else{
            bool left=nodes[v.l].b.gap(p)<nodes[v.r].b.gap(p);
            search(left?v.l:v.r,p,rad,q,face);
            search(left?v.r:v.l,p,rad,q,face);
        }
    }
    void contact(int i,V p,V old,double radius,vector<C>& planes)const{
        if(nodes.empty())return;
        V q; int face=-1;
        double d=radius*radius;
        search(0,p,d,q,face);
        if(face<0)return;
        const Tri& g=t[face];
        V n=(p-q).unit();
        if(d<1.e-18)n=(g.b-g.a).cross(g.c-g.a).unit();
        if(n.dot(old-q)<-1.e-6)n=n*(-1.);
        planes.push_back({i,q,n});
    }
};
struct Touch{ int i;Face f;V w,n; };
// Hash only the particles. Each moving triangle visits exactly those
// cells intersecting the swept distance to the thin textile.
using Hash=std::unordered_map<long long,vector<int>>;
long long cell(int x,int y,int z){
    return (x+8192LL)*1073741824LL+(y+8192LL)*32768LL+z+8192;
}
void contacts(int count,const V* p,const V* prev,const V* rest,int nf,const Face* fs,double gap,double skip,vector<Touch>& out){
    const double scale=.48/gap,range=gap*gap;
    V margin{gap,gap,gap};
    Hash h;
    h.reserve(count);
    for(int i=0;i<count;++i){
        V a=p[i]*scale;
        h[cell(floor(a.x),floor(a.y),floor(a.z))].push_back(i);
    }
    vector<double> dmin(count,range);
    vector<int> slot(count,-1);
    for(int k=0;k<nf;++k){
        Face f=fs[k];
        Tri t{p[f.i],p[f.j],p[f.k]};
        Box b;
        b.include(t);
        V l=(b.lower-margin)*scale;
        V r=(b.upper+margin)*scale;
        for(int x=floor(l.x);x<=r.x;x++)for(int y=floor(l.y);y<=r.y;y++)for(int z=floor(l.z);z<=r.z;z++){
            auto it=h.find(cell(x,y,z));
            if(it==h.end())continue;
            for(int i:it->second){
                if(i==f.i||i==f.j||i==f.k||b.gap(p[i])>=dmin[i])continue;
                V w=t.weights(p[i]);
                Tri material{rest[f.i],rest[f.j],rest[f.k]};
                if((material.interpolate(w)-rest[i]).n2()<skip*skip)continue;
                V n=p[i]-t.interpolate(w);
                double d=n.n2();
                if(d>=dmin[i])continue;
                dmin[i]=d;
                n=n.unit();
                Tri prior{prev[f.i],prev[f.j],prev[f.k]};
                if(n.dot(prev[i]-prior.interpolate(w))<0)n=n*(-1.);
                if(slot[i]<0){slot[i]=out.size();out.emplace_back();}
                out[slot[i]]={i,f,w,n};
            }
        }
    }
}
// Coulomb bound. Resolve the normal first and then resist relative slip.
inline V project(V d,V n,double depth,double mu){
    V slip=d-n*d.dot(n);
    return n*depth-slip*min(1.,depth*mu/sqrt(max(1.e-27,slip.n2())));
}
extern "C" void relax(
    int count,V* p,V* v,const V* ref,const double* mass,
    int nf,const Face* fs,int nl,const Link* links,const Rest* rst,
    int nt,const Tri* triangles,int frames,int sub,double dt,double drag,
    const V* gravity,double floor,double depth,double friction,
    double selfgap,double skip,const V* attract,const double* spring,double maxStep){
    BVH staticScene(nt,triangles);
    vector<V> old(count);
    vector<C> planes;
    vector<Touch> self;
    planes.reserve(count); self.reserve(count);
    int stride=max(1,sub/2);
    for(int step=0;step<frames;step++){
        for(int i=0;i<count;i++){
            old[i]=p[i];
            if(mass[i]==0.){v[i]={};continue;}
            V d=v[i]*(dt*drag)+(*gravity)*(dt*dt);
            d=d*min(1.,maxStep/sqrt(max(1e-26,d.n2())));
            p[i]+=d;
        }
        for(int k=0;k<sub;k++){
            bool reverse=(step+k)%2;
            for(int t=0;t<nl;t++){
                const int j=reverse?(nl-1-t):t;
                auto l=links[j];auto q=rst[j];
                const double w=mass[l.a]+mass[l.b];
                if(w<=0.)continue;
                V d=p[l.a]-p[l.b];
                double inv=1./sqrt(max(1.e-25,d.n2()));
                double r=1.-q.length*inv;
                V c=d*(r*(r>0?q.tension:q.compression)/w);
                p[l.a]-=c*mass[l.a];
                p[l.b]+=c*mass[l.b];
            }
            if(k%stride==0){
                planes.clear();
                if(depth>0&&nt){
                    for(int i=0;i<count;++i)if(mass[i]>0.)staticScene.contact(i,p[i],old[i],depth*1.4,planes);
                }
                self.clear();
                if(selfgap>0)contacts(count,p,old.data(),ref,nf,fs,selfgap*1.25,skip,self);
            }
            for(auto& t:self){
                int i=t.i,a=t.f.i,b=t.f.j,c=t.f.k;
                V n=t.n,w=t.w;
                V delta=p[i]-Tri{p[a],p[b],p[c]}.interpolate(w);
                double v=selfgap-delta.dot(n);
                double sum=mass[i]+mass[a]*w.x*w.x+mass[b]*w.y*w.y+mass[c]*w.z*w.z;
                if(v<=0||sum<=0.)continue;
                V prev=old[i]-Tri{old[a],old[b],old[c]}.interpolate(w);
                V d=project(delta-prev,n,v,friction*.6)*(.71/sum);
                p[i]+=d*mass[i];p[a]-=d*(mass[a]*w.x);p[b]-=d*(mass[b]*w.y);p[c]-=d*(mass[c]*w.z);
            }
            for(auto& f:planes){
                double gap=depth-(p[f.i]-f.q).dot(f.n);
                if(gap<=0)continue;
                p[f.i]+=project(p[f.i]-old[f.i],f.n,gap,friction);
            }
            for(int i=0;i<count;++i)if(mass[i]>0.){
                if(spring[i]>0)p[i]+=(attract[i]-p[i])*spring[i];
                double g=floor-p[i].y;
                if(g>0)p[i]+=project(p[i]-old[i],V{0,1,0},g,friction);
            }
        }
        for(int i=0;i<count;i++)v[i]=(p[i]-old[i])*(1./dt);
    }
}
