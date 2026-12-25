"""Local hip-height refinement for reachable two-link limbs. See references/hip-fit.md."""
import numpy as np
from scipy.sparse import diags, eye, vstack
from scipy.sparse.linalg import spsolve


def fit(hip, foot, lengths, rate, *, up, follow, budget, scale, steps=6):
    """Return a common height offset in metres and accepted residual norms.

    Inputs share world coordinates and equally spaced samples. Lengths and
    joints address the actual limb endpoints, e.g. hip, knee and ankle.
    No skinning, pose writing or force estimate. Name inputs explicitly.
    """
    h, a, l, axis, f, cap, weights = [np.asarray(x, float) for x in
                                      (hip, foot, lengths, up, follow, budget, scale)]
    if any(not np.isfinite(x).all() for x in (h,a,l,axis,f,cap,weights,rate)):
        raise ValueError("Nonfinite values")
    if h.shape != a.shape or h.ndim != 3 or h.shape[2] != 3:
        raise ValueError("Give matched [time,limb,xyz] arrays")
    T, K, _ = h.shape
    if (T<5 or K<1 or l.shape!=(K,2) or min(l.ravel())<=0 or
        axis.shape!=(3,) or abs(np.linalg.norm(axis)-1)>1e-6 or
        f.shape!=(T,K) or np.any((f<0)|(f>1)) or cap.shape!=(T,) or min(cap)<0 or
        rate<=0 or weights.shape!=(4,) or min(weights)<=0 or steps<1):
        raise ValueError("Check limb lengths, up, follow, budget, rate, scales and steps")
    def diff(coeff):
        order=len(coeff)-1
        return diags(coeff, range(order+1), shape=(T-order,T),format="csr") * rate**order
    acc=diff([1.,-2.,1.])
    jerk=diff([-1.,3.,-3.,1.])
    M=vstack((eye(T)/weights[0],jerk/weights[1]),format='csr')
    F=vstack((acc/weights[2],jerk/weights[3]),format='csr')
    w=1.-f
    U,V=l.T
    def state(z):
        r=h-a+(w*z[:,None])[:,:,None]*axis
        c=((r*r).sum(axis=2)-U*U-V*V)/(2*U*V)
        if (np.abs(c)>1.+1e-11).any():
            return None
        theta=np.arccos(np.clip(c,-1,1))
        jac=-w*(r@axis)/(U*V*np.maximum(.05,np.sin(theta)))
        residual=np.concatenate([M@z]+[F@t for t in theta.T])
        return jac,residual
    z=np.zeros(T)
    st=state(z)
    if st is None:
        raise ValueError("Infeasible chains at input. Fix reach and units before fitting.")
    score=[float(np.linalg.norm(st[1]))]
    active=cap>0
    if not active.any():
        return z,score
    for _ in range(steps):
        jac,residual=st
        B=vstack([M]+[F@diags(j) for j in jac.T],format="csr")[:,active]
        step=np.zeros(T)
        step[active]=spsolve((B.T@B).tocsc(),-B.T@residual)
        for k in range(16):
            y=np.clip(z+step*(.5**k),-cap,cap)
            candidate=state(y)
            if candidate is None: continue
            norm=float(np.linalg.norm(candidate[1]))
            if norm<score[-1] and np.isfinite(norm):
                score.append(norm)
                z,st=y,candidate
                break
        else:
            break
    return z,score


def selftest():
    t=np.arange(121)/60.
    h=np.zeros((121,2,3))
    h[:,:,2]=(.86+.007*np.sin(t*55))[:,None]
    h[:,1,1]=.3
    a=np.zeros_like(h)
    a[:,1,1]=.3
    fixed=a.copy()
    w=np.zeros((121,2))
    caps=np.full(len(t),.013)
    caps[0]=caps[-1]=0.
    lens=[[.43,.47],[.51,.395]]
    def trial():
        return fit(h,a,lens,60,up=(0,0,1),follow=w,budget=caps,scale=(.015,750.,24.,180.))
    z,r=trial()
    assert np.array_equal(a,fixed)
    assert (abs(z)<=caps).all() and r[-1]<.25*r[0] and np.all(np.diff(r)<0)
    w[:]=1.
    assert not trial()[0].any()
    h[4,0,2]=1.5
    try:
        trial()
    except ValueError:pass
    else:raise AssertionError("Reach failure went undetected")
    print("Test passed. Synthetic objective ratio",r[-1]/r[0])


if __name__=="__main__":
    selftest()
