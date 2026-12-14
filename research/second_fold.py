"""Independent numerical replication only. No imports from the proof code."""
from flint import arb as B, arb_mat as Mat, ctx
ctx.prec=300
def col(xs): return Mat([[x] for x in xs])
def conv(a,b,k): return sum(a[i]*b[k-i] for i in range(k+1))
def evalpoly(a,h):
    s=B(0)
    for c in reversed(a): s=(s*h+c).mid()
    return s
def residual(p):
    y,z,T,g=p.entries()
    x=B(1)/2
    h=T/224
    b=B(200)/43
    for _ in range(224):
        # Gate = 1 - 2/(1+exp(2u/width)); quotient by series division.
        X,Y,Z=[x],[y],[z]
        U,V=[(b*y).exp()],[(b*z).exp()]
        A,D=[],[]
        for k in range(46):
            for w,a in ((U,A),(V,D)):
                a.append(((2*int(k==0)-sum(w[j]*a[k-j] for j in range(1,k+1)))/(1+w[0])).mid())
            X.append(((Z[k]-conv(X,Z,k)-X[k])/(k+1)).mid())
            Y.append(((10*X[k]-conv(X,Y,k)-int(k==0)+A[k])/(2*k+2)).mid())
            Z.append(((g*((k+1)*Y[k+1]-sum(D[j]*(k+1-j)*Y[k+1-j] for j in range(k+1)))+int(k==0)-Z[k])/(k+1)).mid())
            for w,a in ((U,Y),(V,Z)):
                w.append((b*sum(j*a[j]*w[k+1-j] for j in range(1,k+2))/(k+1)).mid())
        x,y,z=[evalpoly(a,h) for a in (X,Y,Z)]
    return col([x-B(1)/2,y-p[0,0],z-p[1,0]]).mid()
p=col(list(map(B,['7.96543831600854272845017731923724','1.01489760628111536503803122813057','16.0351264198235705086133587105914','5.29242459657590115242906477118647']))).mid()
def diff(p,d):
    h=B('1e-17')
    a,b=residual(p+d*h),residual(p-d*h)
    return (a-b)/(2*h),(a+b-2*f)/(h*h)
f=residual(p)
print('residual',f,flush=True)
J=Mat([diff(p,col([int(i==j) for j in range(4)]))[0].entries() for i in range(4)]).transpose()
A=Mat([row[1:] for row in J.tolist()])
v=-A.solve(col([row[0] for row in J.tolist()]))
curvature=-A.solve(diff(p,col([1]+v.entries()))[1])[2,0]
print('slope',v[2,0],'curvature',curvature)
if not (all(abs(t)<B('1e-30') for t in f.entries()) and abs(v[2,0])<B('1e-26') and B('.105')<curvature<B('.107')): raise ArithmeticError()
print('NUMERICAL_MATCH')
