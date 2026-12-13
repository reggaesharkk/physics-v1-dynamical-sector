"""Exploratory shooting only. No validated integration."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
import scipy
print(np.__version__,scipy.__version__)
e=5292434/1000000
eps=43/100
def flow(t,Y):
    x,y,z=Y[:3]
    a,b=np.tanh(y/eps),np.tanh(z/eps)
    h=x*(10-y)/2-a/2
    J=np.array([[-1-z,0,1-x],[(10-y)/2,-x/2-(1-a*a)/(2*eps),0],[0,0,0]])
    J[2]=e*b*J[1]
    J[2,2]=e*(1-b*b)*h/eps-1
    return np.r_[z*(1-x)-x,h,e*b*h+1-z,(J@Y[3:].reshape(3,3)).ravel()]
def end(X):
    y,z,T=X
    return solve_ivp(flow,(0,T),np.r_[.5,y,z,np.eye(3).ravel()],method='DOP853',rtol=2e-13,atol=2e-15).y[:,-1]
def error(X):
    return end(X)[:3]-[.5,*X[:2]]
np.set_printoptions(precision=14)
for r in [.023,.056]:
    sol=root(error,[8-.74*r,1+.315*r,16.02],tol=1e-11)
    print(sol.success,sol.x,error(sol.x),np.linalg.eigvals(end(sol.x)[3:].reshape(3,3)))
