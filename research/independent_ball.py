from flint import arb as B, arb_mat as Mat, ctx
ctx.prec=320
def need(ok):
    if not ok: raise ArithmeticError()
def col(xs): return Mat([[x] for x in xs])
def conv(a,b,k): return sum(a[i]*b[k-i] for i in range(k+1))
def poly(a,h):
    s=B(0)
    for c in reversed(a): s=s*h+c
    return s
b=B(200)/43
def series(state,g,n):
    x,y,z=state.entries()
    X,Y,Z=[x],[y],[z]
    U,V=[(b*y).exp()],[(b*z).exp()]
    A,D=[],[]
    for k in range(n):
        for w,a in ((U,A),(V,D)):
            a.append((2*int(k==0)-sum(w[j]*a[k-j] for j in range(1,k+1)))/(1+w[0]))
        X.append((Z[k]-conv(X,Z,k)-X[k])/(k+1))
        Y.append(((10-Y[0])*X[k]-sum(X[k-j]*Y[j] for j in range(1,k+1))-int(k==0)+A[k])/(2*k+2))
        Z.append((g*((k+1)*Y[k+1]-sum(D[j]*(k+1-j)*Y[k+1-j] for j in range(k+1)))+int(k==0)-Z[k])/(k+1))
        if k+1<n:
            for w,a in ((U,Y),(V,Z)):
                w.append(b*sum(j*a[j]*w[k+1-j] for j in range(1,k+2))/(k+1))
    return X,Y,Z
P=Mat([[1,0,1],[B('1.156'),B('-1.813'),B('-.333')],[4,B('.784'),B('-2.5')]])
Q=P.inv()
def norm(A): return max(sum(abs(t).upper() for t in row) for row in A.tolist())
def residual(p):
    y,z,T,g=p.entries()
    start=col([B(1)/2,y,z])
    state=start.mid()
    err=norm(Q*(start-state))
    h=T/320
    rate=B(0)
    for i in range(320):
        tube=state+col([B(0,'.012')]*3)
        x,u,w=tube.entries()
        need(norm(P)*err<B('1e-12'))
        X,Y,Z=series(tube,g,64)
        need(all(abs(h*a[1])<B('.0119') for a in (X,Y,Z)))
        d=-(x+b/2*(1-(u*b/2).tanh()**2))/2
        c=(10-u)/2
        s=(w*b/2).tanh()
        J=Mat([[-1-w,0,1-x],[c,d,0],[g*s*c,g*s*d,g*b/2*(1-s*s)*Y[1]-1]])
        L=Q*J*P
        m=max((L[j,j]+sum(abs(L[j,k]) for k in range(3) if k!=j)).upper() for j in range(3))
        rate+=h*m
        end=col([poly(a+[t[-1]],h) for a,t in zip(series(state,g,63),(X,Y,Z))])
        state=end.mid()
        err=(err*(h*m).exp()+norm(Q*(end-state))).upper()
    print('error',err,'rate',rate,flush=True)
    return state-start+P*col([B(0,err)]*3)
p=col(list(map(B,['7.96543831600854272845017731923724','1.01489760628111536503803122813057','16.0351264198235705086133587105914','5.29242459657590115242906477118647']))).mid()
h=B('1e-21')
dirs=[col([int(i==j) for j in range(4)]) for i in range(4)]
f=residual(p)
def pad(x,r): return x+col([B(0,r)]*3)
J=[]
H={}
for i,d in enumerate(dirs):
    a,c=residual(p+h*d),residual(p-h*d)
    l,r=residual(p+2*h*d),residual(p-2*h*d)
    J.append(pad((8*(a-c)-(l-r))/(12*h),'1e-41'))
    H[i,i]=pad((a+c-2*f)/(h*h),'1e-10')
    for j in range(i):
        t=h*dirs[j]
        H[i,j]=H[j,i]=pad((residual(p+h*d+t)-residual(p+h*d-t)-residual(p-h*d+t)+residual(p-h*d-t))/(4*h*h),'1e-10')
def det(v): return Mat([x.entries() for x in v]).det()
G=col(f.entries()+[det(J[:3])])
W=[pad(x,'3e-17') for x in J]
def deriv(i):
    return sum(det([W[k] if k!=j else pad(H[i,j],'5e-8') for k in range(3)]) for j in range(3))
D=Mat([W[i].entries()+[deriv(i)] for i in range(4)]).transpose()
C=D.mid().inv()
L=Mat([d.entries() for d in dirs])-C*D
image=-C*G+L*col([B(0,'1e-30')]*4)
m=det(W[1:])
curv=D.det()/m**2
print('G',G,'image',image,'norm',norm(L),'curvature',curv)
need(norm(L)<1 and norm(image)<B('1e-30') and m>0 and curv>B('.10') and curv<B('.11'))
print('BALL_PASS')
