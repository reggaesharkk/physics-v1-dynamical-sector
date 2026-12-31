from flint import arb as R, arb_mat as M, ctx
ctx.prec=192
E=R(43)/100
gain=R(5292434)/1000000
P=M([[1,0,1],[R('1.156'),R('-1.813'),R('-0.333')],[4,R('.784'),R('-2.5')]])
Q=P.inv()
Id=M([[int(i==j) for j in range(3)] for i in range(3)])
N=30
steps=320

def need(b,*msg):
    if not b: raise ArithmeticError(*msg)

def col(x): return M([[v] for v in x])
def field(X,e):
    x,y,z=X.entries()
    H=(x*(10-y)-(y/E).tanh())/2
    return col([z*(1-x)-x,H,e*(z/E).tanh()*H+1-z])

def dot(a,b,n):
    return sum(a[i]*b[n-i] for i in range(n+1))

def jet(X,e,n,variation):
    x,y,z=([v] for v in X.entries())
    a,b=[(y[0]/E).tanh()],[(z[0]/E).tanh()]
    c,d,H,J=[],[],[],[]
    for k in range(n):
        c.append((int(k==0)-dot(a,a,k))/E)
        d.append((int(k==0)-dot(b,b,k))/E)
        H.append((10*x[k]-dot(x,y,k)-a[k])/2)
        if variation:
            t=int(k==0)
            u,v=(10*t-y[k])/2,-(x[k]+c[k])/2
            J.append(M([[-t-z[k],0,t-x[k]],[u,v,0],
                        [e*(10*b[k]-dot(b,y,k))/2,-e*(dot(b,x,k)+dot(b,c,k))/2,e*dot(d,H,k)-t]]))
        x.append((z[k]-dot(z,x,k)-x[k])/(k+1))
        y.append(H[k]/(k+1))
        z.append((e*dot(b,H,k)+int(k==0)-z[k])/(k+1))
        a.append(dot(c,H,k)/(k+1))
        b.append(sum(d[k-i]*(i+1)*z[i+1] for i in range(k+1))/(k+1))
    return [col(r) for r in zip(x,y,z)],J

def var(J,V):
    vs=[V]
    for k in range(len(J)):
        vs.append(sum((J[i]*vs[k-i] for i in range(k+1)),M(3,3))* (R(1)/(k+1)))
    return vs

def horner(A,h):
    r=A[-1]
    for v in reversed(A[:-1]): r=v+r*h
    return r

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
        W=step*W
        end=horner(A,h)
        center=end.mid()
        if validate:
            dx=step*dx+Q*(end-center)
        else: W=W.mid()
    return center+P*dx,P*W*Q,returns

seeds=[('7.9825335144698174344478300473727908668','1.0075430913449718231528290083883346904','16.023373545604183207007906457938727849'),
       ('7.9537338741283738286059042836473375246','1.0199168363467480703400508733044677400','16.046853228079555276360227102448895215')]

def certify(i,width):
    y,z,t=seeds[i]
    Y=col([R('.5'),R(y),R(z)]).mid()
    T=R(t).mid()
    r=R('1e-14').mid()
    er=R(0,width)
    X,U,K=flow(Y,T,r,er,True)
    print('seed',i,'gain offset',er,'section',Y,'time',T,'crossings',K,flush=True)
    pos=[k for k,b in K if b]
    need(pos==list(range(max(k for k in pos if k<160)+1))+list(range(min(k for k in pos if k>=160),320)))
    need(pos[0]==0 and pos[-1]==319 and any(not b for k,b in K))
    B=col([0,R(0,r),R(0,r)])
    Z=X+U*B
    dt=R('1e-11')
    tube=Z+col([R(0,dt)]*3)
    f=field(tube,gain+er)
    need(all(abs(v)<1 for v in f.entries()) and f[0,0]>0)
    need(0<tube[0,0]<1 and 0<tube[1,0]<10 and tube[2,0]>0)
    need(all(sum(abs(v) for v in row)<12 for row in jet(tube,gain+er,1,True)[1][0].tolist()))
    tau=(Y[0,0]-Z[0,0])/f[0,0]
    need(abs(tau)<dt)
    V=(Id+M([[R(0,(12*dt).exp()-1)]*3]*3))*U
    D=M([[V[a,b]-f[a,0]*V[0,b]/f[0,0] for b in (1,2)] for a in (1,2)])
    residual=X-Y+f*((Y[0,0]-X[0,0])/f[0,0])
    I=M([[1,0],[0,1]])
    J=D-I
    C=J.mid().inv()
    L=I-C*J
    box=col([R(0,r)]*2)
    image=-C*col(residual.entries()[1:])+L*box
    print('time',T+tau,'speed',f[0,0],'return displacement from center',Z-Y+f*tau,'DP',D,'Krawczyk',image,flush=True)
    need(all(abs(v)<r for v in image.entries()) and all(sum(abs(v) for v in row)<1 for row in L.tolist()))
    tr=D[0,0]+D[1,1]
    large=(tr+(tr*tr-4*D.det()).sqrt())/2
    print('large',large,'small positive by Liouville; upper bound',(-T-tau).exp())
    need(large>R('1.000016') if i==0 else 0<large<R('.999894'))
    need((-T-tau).exp()<R('0.00000012'))
    need(16<T+tau<17 and (T+tau<R('16.03') if i==0 else T+tau>R('16.04')))
    print('PASS',flush=True)

if __name__=='__main__':
    for width in [0,R('1e-21')]:
        for i in range(2):
            certify(i,width)
