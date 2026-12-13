"""Independent labelled derivatives of the center manifold. python-flint 0.9.0."""
from flint import arb, acb, acb_series as D, acb_mat, ctx
from math import comb, prod
from functools import lru_cache
ctx.prec=384
ctx.cap=2
A=arb("723275863/1677721600")
B=arb("90409483/209715200")

def require(ok):
    if not ok:
        raise ArithmeticError("enclosure failure")

def conj(x):
    return D([x[k].conjugate() for k in range(2)])

def solve(M,v):
    def mat(k):
        return acb_mat([[D(x)[k] if not isinstance(x,D) else x[k] for x in row] for row in M])
    def col(k):
        return acb_mat([[x[k]] for x in v])
    a=mat(0)
    require(0 not in a.det())
    x=a.solve(col(0))
    y=a.solve(col(1)-mat(1)*x)
    return [D([x[i,0],y[i,0]]) for i in range(len(v))]

@lru_cache(None)
def partitions(n):
    if not n:
        return [()]
    out=[]
    for blocks in partitions(n-1):
        out.append(blocks+((n-1,),))
        for k,b in enumerate(blocks):
            out.append(blocks[:k]+(b+(n-1,),)+blocks[k+1:])
    return out

def check(E):
    # Direct sign bracket, independent of the old entropy bisection.
    def f(h):
        return 10-h-2*(h/E).tanh()
    left,right=arb(8),arb(8)+arb("1e-15")
    require(f(left)>0 and f(right)<0)
    H=left.union(right)
    t=(H/E).tanh()
    hp=2*H*(1-t*t)/(E*(E+2*(1-t*t)))
    eps=D([E,1])
    def derivatives(x):
        a=x/eps
        v=[D([a[0].real.tanh(),(1-a[0].real.tanh()**2)*a[1]])]
        for n in range(5):
            v.append((int(n==0)-sum(comb(n,k)*v[k]*v[n-k] for k in range(n+1)))/eps)
        return v
    T=derivatives(D([H,hp]))
    U=derivatives(D([1]))
    d=(10-D([H,hp]))/2
    m=(1+2*T[1])/4
    S=3+m
    w=(2*m/S).sqrt()
    gain=2*(2+3*m-w*w)/(U[0]*d)
    crossing=U[0]*d*S/(4*(S*S+w*w))
    for x in [d,m,S,w,U[0],gain,crossing]:
        require(x[0].real>0)
    def entropy(V):
        n=len(V)
        if n==1:
            return d*V[0][0]-m*V[0][1]
        return -(T[n]*prod(v[1] for v in V)+
                 (V[0][0]*V[1][1]+V[1][0]*V[0][1] if n==2 else 0))/2
    def tensor(V):
        n=len(V)
        first=-(V[0][0]*V[1][2]+V[1][0]*V[0][2]) if n==2 else D([0])
        third=D([0])
        for mask in range(1,1<<n):
            W=[v for k,v in enumerate(V) if mask>>k&1]
            third+=entropy(W)*U[n-len(W)]*prod(v[2] for k,v in enumerate(V) if not mask>>k&1)
        return [first,entropy(V),gain*third]

    zero=D([0])
    I=w*acb(0,1)
    q=[D([1]),d/(m+I),4+2*I]
    norm=sum(conj(x)*x for x in q).sqrt()
    require(norm[0].real>0)
    q=[x/norm for x in q]
    h={(1,0):q,(0,1):list(map(conj,q))}
    G={}
    for n in range(2,6):
        for j in range(n//2+1):
            i=n-j
            if n==5 and j!=2:
                continue
            rhs=[zero]*3
            for blocks in partitions(n):
                if len(blocks)==1:
                    continue
                V=[h[sum(k<i for k in b),sum(k>=i for k in b)] for b in blocks]
                rhs=[a+b for a,b in zip(rhs,tensor(V))]
            for r,g in G.items():
                if j>=r:
                    factor=comb(i,r+1)*comb(j,r)*g+comb(i,r)*comb(j,r+1)*conj(g)
                    rhs=[a-factor*b for a,b in zip(rhs,h[i-r,j-r])]
            L=(i-j)*I
            M=[[2+L,zero,D([-1])/2],[-d,m+L,zero],[-gain*U[0]*d,gain*U[0]*m,1+L]]
            if i-j==1:
                M=[row+[x] for row,x in zip(M,q)]+[list(map(conj,q))+[zero]]
                rhs.append(zero)
            sol=solve(M,rhs)
            if len(sol)==4:
                G[j]=sol.pop()
            h[i,j]=sol
            if i!=j:
                h[j,i]=list(map(conj,sol))
    return [(G[1]/(2*w))[0].real,(G[1]/(2*w))[1].real,(G[2]/(12*w))[0].real,crossing[0].real,gain[0].real]

if __name__=='__main__':
    for E,sign in [(A,1),(B,-1),(A.union(B),0)]:
        vals=check(E)
        print("width, l1, slope, l2, crossing, gain:",E.str(16),*(x.str(18) for x in vals))
        l,s,q,c,_=vals
        require((not sign or sign*l>0) and -4<s<-3 and -2<q<-1 and c>0)
    print("PASS")
    threshold=check(arb("43/100"))[-1]
    require(threshold>arb("5292434/1000000"))
    print("Hopf threshold at 43/100",threshold.str(18))
