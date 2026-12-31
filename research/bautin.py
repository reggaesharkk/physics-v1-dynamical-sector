"""Ordinary bivariate coefficients; dual complex balls along the Hopf curve."""
from flint import arb, acb, acb_series as D, ctx
from critical_hopf_interval_audit import F, qball, h_equilibrium, l1_enclosure
ctx.prec=512
ctx.cap=2
lo,hi=map(F,("723275863/1677721600","90409483/209715200"))

def tanh(x):
    y=(2*x).exp()
    return (y-1)/(y+1)

def bar(x):
    return D([x[j].conjugate() for j in range(2)])

def audit(a,b,alternate=False):
    E=qball(a).union(qball(b))
    H=h_equilibrium(qball(a))[0].union(h_equilibrium(qball(b))[0])
    d=(1-(H/E).tanh()**2)/(2*E)
    h=D([H,d*H/E/(arb(1)/4+d)])
    eps=D([E,1])
    t,s=tanh(h/eps),tanh(1/eps)
    m=D([1])/4+(1-t*t)/(2*eps)
    delta=(10-h)/2
    S=3+m
    w=(2*m/S).sqrt()
    iw=w*acb(0,1)
    gain=6*(2+m)*(1+m)/(delta*S*s)
    eff=gain*s
    q=[D([1]),delta/(m+iw),2*(2+iw)]
    norm=sum(x*bar(x) for x in q).sqrt()
    q=[x/norm for x in q]
    X={(1,0):q,(0,1):list(map(bar,q))}
    def mul(u,v):
        out={}
        for (i,j),x in u.items():
            for (k,l),y in v.items():
                if i+j+k+l<=5:
                    key=i+k,j+l
                    out[key]=out.get(key,0)+x*y
        return out

    def gate(u,v):
        coeff=[v]
        out={}
        power={(0,0):D([1])}
        for n in range(1,6):
            coeff.append(((n==1)*1-sum(coeff[i]*coeff[n-1-i] for i in range(n)))/(n*eps))
            power=mul(power,u)
            for key,x in power.items():
                out[key]=out.get(key,0)+coeff[n]*x
        return out

    C={}
    for n in range(2,6):
        x,y,z=({k:v[i] for k,v in X.items()} for i in range(3))
        xy,xz=mul(x,y),mul(x,z)
        ty=gate(y,t)
        dy={k:delta*x[k]-y[k]/4-(xy.get(k,0)+ty[k])/2 for k in X}
        prod=mul(gate(z,s),dy)
        for j in range(n//2+1):
            i=n-j
            key=i,j
            B=-(xy.get(key,0)+ty[key])/2
            rhs=[-xz[key],B,eff*B+gain*prod[key]]
            for r,c in C.items():
                if j>=r and (i-r,j-r) in X:
                    factor=(i-r)*c+(j-r)*bar(c)
                    rhs=[u-factor*v for u,v in zip(rhs,X[i-r,j-r])]
            L=(i-j)*iw
            def residual(v):
                return v[2]+2*(1+L)*v[0]-eff*m*v[1]/(m+L)
            if i-j==1:
                c=residual(rhs)/residual(q)
                C[j]=c
                rhs=[u-c*v for u,v in zip(rhs,q)]
                u=D([0])
            else:
                u=residual(rhs)/(2*(1+L)*(2+L)-eff*delta*L/(m+L))
            vec=[u,(rhs[1]+delta*u)/(m+L),2*((2+L)*u-rhs[0])]
            if alternate and i-j==1:
                shift=vec[2]/q[2]
                vec=[v-shift*u0 for v,u0 in zip(vec,q)]
            X[key]=vec
            if i!=j:
                X[j,i]=list(map(bar,vec))
    return [(C[1]/w)[0].real,(C[1]/w)[1].real,(C[2]/w)[0].real,
            (s*delta*S/(4*(S*S+w*w)))[0].real]

if __name__=='__main__':
    for x,sign in [(lo,'positive'),(hi,'negative')]:
        val=audit(x,x)[0]
        old=l1_enclosure(x)
        if old['sign']!=sign or not val.overlaps(arb(old['l1_interval'])):
            raise ArithmeticError('endpoint mismatch')
        print(x,val.str(25))
    results=audit(lo,hi)
    for label,v in zip(['l1','dl1','quintic','crossing'],results):
        print(label,v.str(25))

    _,slope,second,cross=results
    other=audit(lo,hi,True)[2]
    print("alternate quintic",other.str(25))
    if not (slope < -3 and slope > -4 and second < -1 and second > -2
            and other < 0 and other.overlaps(second) and cross > 0):
        raise ArithmeticError("nondegeneracy checks failed")
    print("PASS")
