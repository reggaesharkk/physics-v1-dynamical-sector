import validate as v
from validate import R,M,col,field
# Local copy of the pinned step loop with tube/transition recording.
from validate import *
def flow(Y,T,r,er,validate):
    h=T/steps
    center=Y
    W=Id
    dx=M(3,1)
    B=col([0,R(0,r),R(0,r)])
    time=R(0).union(h)
    returns=[]
    for k in range(steps):
        X=center+P*(W*(Q*B)+dx)
        F=field(X,gain+er)
        rad=[3*h*abs(v)+R('0.00002') for v in F.entries()]
        for _ in range(12):
            tube=X+col([R(0,u) for u in rad])
            G=field(tube,gain+er)
            if all(h*abs(v)<u for v,u in zip(G.entries(),rad)): break
            rad=[u*2 if not h*abs(v)<u else u for v,u in zip(G.entries(),rad)]
        else: raise ArithmeticError('tube')
        x,y,z=tube.entries()
        need(0<x<1 and 0<y<10 and z>0)
        if not (x<R('.5') or x>R('.5')):
            need(0 not in G[0,0],k)
            returns.append((k,G[0,0]>0))
        A,J=jet(center,gain+er,N,not validate)
        if validate:
            D,L=jet(tube,gain+er,N,True)
            _,J=jet(X,gain+er,N-1,True)
            # row sum norm below 12, exp(12h)-1 < 1
            need(all(sum(abs(v) for v in row)<12 for row in L[0].tolist()) and (12*h).exp()<2)
            V=Id+M([[R(0,1)]*3]*3)
            Rema=var(L,V)[-1]
            U=horner(var(J,Id)+[Rema],h)
            A[-1]=D[-1]
        else:
            U=horner(var(J,Id),h).mid()
        step=Q*U*P
        v.bound.append((tube,step,h))
        W=step*W
        end=horner(A,h)
        center=end.mid()
        if validate:
            dx=step*dx+Q*(end-center)
        else: W=W.mid()
    return center+P*dx,P*W*Q,returns

def residual(X,proof=False):
    y,z,t,e=X.entries()
    global gain,N
    N=v.N
    gain=e
    Y=col([R('.5'),y,z])
    v.bound=[]
    A,U,K=flow(Y,t,0,0,proof)
    v.cross=K
    F=field(A,e)
    J=M([[U[i,1]-int(i==1),U[i,2]-int(i==2),F[i,0]] for i in range(3)])
    return col((A-Y).entries()+[J.det()])
if __name__=='__main__':
    v.N=17
    X=col(list(map(R,['7.965','1.015','16.035','5.292425'])))
    def newton(X):
        F=residual(X)
        print(X.transpose(),F.transpose(),flush=True)
        h=R('1e-13')
        J=M([((residual(X+col([h*int(i==j) for j in range(4)]))-F)/h).entries() for i in range(4)]).transpose().mid()
        return (X-J.solve(F.mid())).mid()
    for i in range(6): X=newton(X)
    print(X.transpose())
