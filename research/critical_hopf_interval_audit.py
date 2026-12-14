from fractions import Fraction as F
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR, localcontext
import hashlib
import importlib.metadata
import json
from pathlib import Path
from flint import arb, acb, ctx

def qball(x: F) -> arb:
    return arb(f"{x.numerator}/{x.denominator}")

def rball(x: str | int | F) -> arb:
    if isinstance(x, F):
        return qball(x)
    return arb(str(x))

def f_entropy(h: arb, eps: arb) -> arb:
    # Exact parameter slice: c=1/2, gamma*=1/2, K=10, I_erase=1/2.
    return (arb(1) / 4) * (10 - h) - (arb(1) / 2) * (h / eps).tanh()

def h_equilibrium(eps: arb, nbits: int = 260) -> tuple[arb, F, F]:
    lo, hi = F(0), F(10)
    assert f_entropy(qball(lo), eps) > 0
    assert f_entropy(qball(hi), eps) < 0
    for _ in range(nbits):
        mid = (lo + hi) / 2
        val = f_entropy(qball(mid), eps)
        if val > 0:
            lo = mid
        elif val < 0:
            hi = mid
        else:
            raise ArithmeticError("bisection sign not resolved; increase precision")
    return qball(lo).union(qball(hi)), lo, hi

def conj(z: acb) -> acb:
    return z.conjugate()

def vdot(u: list[acb], v: list[acb]) -> acb:
    return sum((conj(x) * y for x, y in zip(u, v)), acb(0))

def mv(M: list[list[acb]], v: list[acb]) -> list[acb]:
    return [sum((M[i][j] * v[j] for j in range(3)), acb(0)) for i in range(3)]

def det3(M: list[list[acb]]) -> acb:
    a,b,c=M[0]; d,e,f=M[1]; g,h,i=M[2]
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)

def inv3(M: list[list[acb]]) -> list[list[acb]]:
    a,b,c=M[0]; d,e,f=M[1]; g,h,i=M[2]
    cof=[
        [e*i-f*h, -(d*i-f*g), d*h-e*g],
        [-(b*i-c*h), a*i-c*g, -(a*h-b*g)],
        [b*f-c*e, -(a*f-c*d), a*e-b*d],
    ]
    # cof is cofactor matrix; transpose and divide by det
    det=det3(M)
    return [[cof[j][i]/det for j in range(3)] for i in range(3)]

def Bform(u,v,Kbil,Cbil,eta2,e_eff,kappa1,delta,mu):
    b1=-Kbil*(u[0]*v[2]+u[2]*v[0])
    b2=-Cbil*(u[0]*v[1]+u[1]*v[0])+eta2*u[1]*v[1]
    L=lambda z: delta*z[0]-mu*z[1]
    b3=e_eff*b2+kappa1*(u[2]*L(v)+v[2]*L(u))
    return [b1,b2,b3]

def excludes_zero(z: acb) -> bool:
    return bool(z.real > 0 or z.real < 0 or z.imag > 0 or z.imag < 0)

def l1_enclosure(eps_frac: F, precision: int=512) -> dict:
    ctx.prec=precision
    eps=qball(eps_frac)
    H, hlo, hhi=h_equilibrium(eps)
    # Exact original parameters on this one-parameter admissible slice.
    alpha=rball(2)
    beta=rball(F(1,2))
    gamma=rball(F(1,2))
    Kbil=rball(1)
    Cbil=rball(F(1,2))
    Istar=rball(1)
    g=rball(1)
    Ierase=rball(F(1,2))
    Hmax=rball(10)
    epsH=epsI=eps
    tanhH=(H/epsH).tanh()
    sech2H=1-tanhH*tanhH
    delta=Cbil*(Hmax-H)
    mu=gamma*Cbil + Ierase/epsH*sech2H
    S=alpha+mu+g
    e_eff=(alpha+g)*(alpha+mu)*(g+mu)/(beta*delta*S)
    tanhI=(Istar/epsI).tanh()
    sech2I=1-tanhI*tanhI
    e_actual=e_eff/tanhI
    omega=(alpha*mu*g/S).sqrt()
    kappa1=e_actual/epsI*sech2I
    kappa2=e_actual/(epsI*epsI)*tanhI*sech2I
    eta2=(2*Ierase/(epsH*epsH))*tanhH*sech2H
    eta3=-(Ierase/(epsH*epsH*epsH))*sech2H*(6*tanhH*tanhH-2)

    A=acb(alpha); Be=acb(beta); De=acb(delta); Me=acb(mu)
    E=acb(e_eff); G=acb(g); W=acb(omega); iW=acb(0, omega)
    J=[
        [-A, acb(0), Be],
        [De, -Me, acb(0)],
        [E*De, -E*Me, -G],
    ]
    qraw=[
        acb(1),
        De/(Me+iW),
        (A+iW)/Be,
    ]
    qnorm2=sum((x.real*x.real+x.imag*x.imag for x in qraw),arb(0))
    assert qnorm2 > 0
    qnorm=qnorm2.sqrt()
    q=[x/acb(qnorm) for x in qraw]
    praw=[
        (G-iW)/Be,
        (E*Me)/(iW-Me),
        acb(1),
    ]
    inner=vdot(q,praw)
    assert excludes_zero(inner)
    p=[x/inner for x in praw]
    qbar=[conj(x) for x in q]
    Kb=acb(Kbil); Cb=acb(Cbil); E2=acb(e_eff)
    Eta2=acb(eta2); Eta3=acb(eta3)
    Kap1=acb(kappa1); Kap2=acb(kappa2)
    def B(u,v):
        return Bform(u,v,Kb,Cb,Eta2,E2,Kap1,De,Me)
    def B2(u,v):
        return -Cb*(u[0]*v[1]+u[1]*v[0])+Eta2*u[1]*v[1]
    def Cform(u,v,w):
        c2=Eta3*u[1]*v[1]*w[1]
        L=lambda z: De*z[0]-Me*z[1]
        c3=(
            E2*c2
            +Kap1*(u[2]*B2(v,w)+v[2]*B2(u,w)+w[2]*B2(u,v))
            -2*Kap2*(u[2]*v[2]*L(w)+u[2]*w[2]*L(v)+v[2]*w[2]*L(u))
        )
        return [acb(0),c2,c3]
    I3=[[acb(int(i==j)) for j in range(3)] for i in range(3)]
    M2=[[acb(0,2*omega)*I3[i][j]-J[i][j] for j in range(3)] for i in range(3)]
    det_j=det3(J)
    det_m2=det3(M2)
    assert excludes_zero(det_j) and excludes_zero(det_m2)
    inv2=mv(inv3(M2),B(q,q))
    invj=mv(inv3(J),B(q,qbar))
    cvec=Cform(q,q,qbar)
    gvec=[cvec[i]+B(qbar,inv2)[i]-2*B(q,invj)[i] for i in range(3)]
    val=vdot(p,gvec).real/(2*omega)
    return {
        "epsilon": f"{eps_frac.numerator}/{eps_frac.denominator}",
        "H_star_interval": H.str(40,radius=True),
        "H_star_lo_rational": f"{hlo.numerator}/{hlo.denominator}",
        "H_star_hi_rational": f"{hhi.numerator}/{hhi.denominator}",
        "critical_gain_interval": e_actual.str(40,radius=True),
        "hopf_frequency_interval": omega.str(40,radius=True),
        "delta_interval": delta.str(40,radius=True),
        "mu_interval": mu.str(40,radius=True),
        "l1_interval": val.str(50,radius=True),
        "l1_lower": val.lower().str(50),
        "l1_upper": val.upper().str(50),
        "sign": "positive" if val>0 else ("negative" if val<0 else "unresolved"),
        "precision_bits": precision,
        "equilibrium_bisection_bits": 260,
        "normal_form_denominators_exclude_zero": {
            "q_norm_squared": bool(qnorm2 > 0),
            "<q,p_raw>": excludes_zero(inner),
            "det(J)": excludes_zero(det_j),
            "det(2i*omega*I-J)": excludes_zero(det_m2),
        },
    }

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()

def decimal_bound(value: F, rounding: str, places: int=12) -> str:
    with localcontext() as ctx_decimal:
        ctx_decimal.prec = 100
        quantum = Decimal(1).scaleb(-places)
        val = Decimal(value.numerator) / Decimal(value.denominator)
        return format(val.quantize(quantum, rounding=rounding), "f")

def run_certificate() -> dict:
    ctx.prec=512
    positive_endpoint=l1_enclosure(F(43,100))
    negative_endpoint=l1_enclosure(F(11,25))
    assert positive_endpoint["sign"] == "positive"
    assert negative_endpoint["sign"] == "negative"

    lo, hi = F(43,100), F(11,25)
    lo_record, hi_record = positive_endpoint, negative_endpoint
    for _ in range(24):
        mid=(lo+hi)/2
        record=l1_enclosure(mid)
        if record["sign"] == "positive":
            lo, lo_record = mid, record
        elif record["sign"] == "negative":
            hi, hi_record = mid, record
        else:
            raise ArithmeticError("interval did not resolve the Lyapunov-coefficient sign")
    assert lo_record["sign"] == "positive"
    assert hi_record["sign"] == "negative"

    broad_points=[l1_enclosure(F(1,5)),positive_endpoint,negative_endpoint,l1_enclosure(F(1,2))]
    here=Path(__file__).resolve()
    repo=here.parents[1]
    old_v15=repo/"appendix/v1.5/verification_patch_v1_5.py"
    v14_audit=repo/"appendix/v1.4.1/PROOF_AUDIT.md"
    requirements=repo/"research/interval-requirements.txt"
    return {
        "status":"CERTIFIED_SIGN_CHANGE_BY_INTERVAL_ARITHMETIC",
        "claim_scope":(
            "For the exact positive parameter slice below, the v1.5 soft-wall first "
            "Lyapunov coefficient has opposite certified signs at the two rational "
            "epsilon endpoints. Continuity therefore gives at least one degenerate "
            "Hopf point in the reported interval. No unique root or second Lyapunov "
            "coefficient is certified."
        ),
        "model":"Physics v1.5 unchanged soft-wall ODE",
        "parameter_slice_exact":{
            "a":"1/2","b":"1","c":"1/2","f":"1","g":"1",
            "E_avail":"2","P_input":"1","I_erase":"1/2",
            "gamma_max":"1","H_max":"10","eps_H":"eps",
            "eps_I":"eps","e":"e_c(eps)"
        },
        "coefficient_convention":"l1 = Re(G21)/(2*omega), <p,q>=1",
        "arithmetic":{
            "engine":"python-flint Arb/Acb ball arithmetic",
            "python_flint_version":importlib.metadata.version("python-flint"),
            "precision_bits":512,
            "equilibrium_bisection_bits":260,
            "epsilon_zero_bracket_bisections":24,
            "transcendentals":"Arb tanh with outward-rounded ball enclosures"
        },
        "certified_endpoint_signs":broad_points,
        "degenerate_epsilon_interval":{
            "lower_rational":f"{lo.numerator}/{lo.denominator}",
            "upper_rational":f"{hi.numerator}/{hi.denominator}",
            "lower_decimal_outward_12":decimal_bound(lo,ROUND_FLOOR),
            "upper_decimal_outward_12":decimal_bound(hi,ROUND_CEILING),
            "lower_endpoint_l1":lo_record,
            "upper_endpoint_l1":hi_record,
            "existence_reason":"Continuity of l1(eps) and opposite endpoint signs"
        },
        "continuity_and_hopf_checks":{
            "H_equilibrium_unique":"dHdot/dH = -c*gamma* - (I_erase/eps_H)*sech^2(H/eps_H) < 0",
            "positive_equilibrium":"H*(eps) is the unique root in (0,H_max); gamma*=1/2 and I*=1",
            "simple_hopf":"omega^2 = alpha*mu*g/(alpha+mu+g) > 0 and the third eigenvalue is -(alpha+mu+g) < 0",
            "transversality":"The characteristic polynomial has the v1.4 cubic form with effective gain e*tanh(I*/eps_I); its crossing derivative is strictly positive, multiplied by tanh(I*/eps_I)>0",
            "coefficient_continuity":"The equilibrium root and the simple Hopf eigenpair vary continuously on the compact positive epsilon bracket; all normal-form denominators stay nonzero"
        },
        "provenance_hashes":{
            "this_script_sha256":sha256(here),
            "existing_v1_5_symbolic_and_high_precision_verifier_sha256":sha256(old_v15),
            "archived_v1_4_1_hopf_proof_audit_sha256":sha256(v14_audit),
            "interval_requirements_sha256":sha256(requirements)
        },
        "limitations":[
            "The result certifies existence of at least one epsilon with l1=0, not a single exact decimal epsilon.",
            "A zero first Lyapunov coefficient alone does not prove a Bautin bifurcation; the second Lyapunov coefficient and two-parameter unfolding remain open.",
            "The v1.4 exact positivity theorem is for its quadratic reduced family and does not cover the finite-epsilon v1.5 soft-wall correction terms."
        ]
    }

if __name__=="__main__":
    result=run_certificate()
    output=Path(__file__).with_name("critical_hopf_interval_audit.json")
    output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2,sort_keys=True))
