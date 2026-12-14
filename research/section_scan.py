"""Numerical continuation only. Use H on the ascending section as coordinate."""
import numpy as np
import scipy
from scipy.integrate import solve_ivp
from validate import seeds
print('numpy',np.__version__,'scipy',scipy.__version__)
def rhs(t,u,e):
    x,y,z=u[:3]
    a,b=np.tanh([y/.43,z/.43])
    h=(x*(10-y)-a)/2
    f=[z*(1-x)-x,h,e*b*h+1-z]
    J=np.array([[-1-z,0,1-x],[(10-y)/2,-x/2-(1-a*a)/.86,0],[0.,0.,0.]])
    J[2]=e*b*J[1]
    J[2,2]=e*(1-b*b)*h/.43-1
    V=J@u[3:].reshape(3,3)
    V[2,2]+=b*h
    return np.r_[f,V.ravel()]
def shot(y,q,method):
    z,T,e=q
    u=np.r_[.5,y,z,np.diag([0.,1.,1.])[:,[1,2,0]].ravel()]
    sol=solve_ivp(rhs,(0,T),u,args=(e,),method=method,rtol=4e-14,atol=1e-15)
    if not sol.success: raise ArithmeticError()
    w=sol.y[:,-1]
    V=w[3:].reshape(3,3)-u[3:].reshape(3,3)
    M=np.column_stack([V[:,1],rhs(T,w,e)[:3],V[:,2]])
    return w[:3]-u[:3],M,-np.linalg.solve(M,V[:,0])
center=np.array([7.965438316008543,1.0148976062811154,16.03512641982357,5.292424596575901])
print('side i H I T gain gain_slope minor residual_max correction_max')
for side in (0,1):
    end=np.array(list(map(float,seeds[side]))+[5.292434])
    q=center[1:].copy()
    y=center[0]
    for i,t in enumerate(np.linspace(y,end[0],17)):
        if i: q+=v*(t-y)
        y=t
        for j in range(6):
            f,M,v=shot(y,q,'DOP853')
            delta=np.linalg.solve(M,f)
            if np.linalg.norm(delta,np.inf)<1e-11: break
            q-=delta
        print(side,i,*map(lambda a:format(a,'.15g'),[y,*q,v[2],np.linalg.det(M),max(abs(f)),max(abs(delta))]),flush=True)
        if not (np.linalg.det(M)>0 and (not i or v[2]*(y-center[0])>0) and max(abs(delta))<1e-9): raise ArithmeticError()
    print('endpoint errors',q-end[1:])
    if max(abs(q-end[1:]))>1e-9: raise ArithmeticError()
print('NUMERICAL_TRACE_ONLY')
