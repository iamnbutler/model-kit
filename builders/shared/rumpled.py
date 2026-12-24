"""Let the remaining material pool at the base. Only the fixed section
over the arm is carried from the preceding drape."""
from armthrow import *
def pool(run='pool',earlier='loose-2',amount=.214):
    if not file(earlier).exists():droop()
    a=restore(earlier)
    u=a.ref[:,0];v=a.ref[:,2]+LENGTH*.5
    a.pin(v<.487)
    w=ramp(v,.697,1.355)
    b=ramp(v,.703,.972)
    a.p[:,2]-=w*(amount+.034*np.cos(u*13.27+.55)-.243*u)-.012*np.cos(47.*u+2*v)*b
    a.p[:,0]-=b*(.053*u+.106)+b*np.sin(24*v+1.5*u)*.0127
    a.p[:,1]+=b*(.044+.024*np.cos(24*v+2*u)+.031*np.sin(33*u-6*v+.962*np.sin(31*v+3*u))+.016*np.sin(56*u+19*v))
    a.p[:,1]=np.maximum(.0034,a.p[:,1])
    # Lay a little extra weight at the hem to stop it unrolling. The final
    # pass removes these constraints entirely.
    edge=(v>1.413)&(abs(u)<.298)
    target=a.p[edge].copy()
    target[:,1]=.0044+.013*ramp(u[edge],.019,.26)
    a.pin(edge,target,k=.154)
    test(a)
    for i,(n,dt,sub,damp) in enumerate([(74,.0031,9,.92),(123,.00283,9,.88),(68,.00212,13,.761)]):
        if i==2:a.pull[:]=0.
        a.relax(n,chair(),step=dt,sub=sub,drag=damp,depth=.00714,friction=1.16,
                selfgap=.0097,skip=.021,maximum=.00262,floor=.00365,verbose=True)
        a.save(file(run+'-'+str(i)))
        test(a)
    return a
