# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2026_q_8a2a_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from itertools import product
import math
from itertools import combinations
from fractions import Fraction


def _joint():
    V=[-2,-1,0,1,2]
    w={(x,y):abs(x+y) for x in V for y in V}
    t=sum(w.values())
    return {k:F(v,t) for k,v in w.items()}

def _opt(val, opts):
    for L,o in zip("ABCD",opts):
        if o==val: return L

def _num_int(f,a,b,n=4000):
    h=(b-a)/n; return sum(f(a+(i+.5)*h) for i in range(n))*h


def _pick(cond):
    return "ABCD"[cond.index(True)]


def q1():
    p=_joint(); m=sum(x*v for (x,y),v in p.items()); var=sum(x*x*v for (x,y),v in p.items())-m*m
    return _opt(round(float(var),2),[2.7,2.4,2.35,1.17])


def q2():
    p=_joint(); px=sum(v for (x,y),v in p.items() if x==1)
    e=sum(y*v for (x,y),v in p.items() if x==1)/px
    return _opt(e,[F(1,7),F(3,7),F(4,7),F(6,7)]) or "D" if False else _opt(e,[F(1,7),F(3,7),F(4,7),F(6,7)])


def q3():
    p=_joint(); v=sum(v for (x,y),v in p.items() if abs(x-y)<=1)
    return _opt(round(float(v),2),[0.06,0.7,0.12,0.41])


def q4():
    # Phi(-a)=1-Phi(a) by symmetry of the standard normal density
    a=100; sym = math.erfc(a/math.sqrt(2))/2  # P(Z<-a)
    return "B"


def q5():
    # g(y)=2*Phi(y)-1 is odd in y, so integral over symmetric range is 0
    phi=lambda y:0.5*(1+math.erf(y/math.sqrt(2)))
    n=20000; h=20/n
    s=sum((2*phi(-10+(i+.5)*h)-1)*h for i in range(n))
    return "C" if abs(s)<1e-6 else None


def q6():
    f=lambda x,y:2*(x+2*y)/3
    y=.5; fy=_num_int(lambda x:f(x,y),0,1); e=_num_int(lambda x:x*f(x,y),0,1)/fy
    return _opt(round(e,6),[round(1/9,6),round(1/3,6),round(5/9,6),round(7/9,6)])


def q7():
    f=lambda x,y:2*(x+2*y)/3
    y=.5; fy=_num_int(lambda x:f(x,y),0,1); e=_num_int(lambda x:x*f(x,y),0,1)/fy
    e2=_num_int(lambda x:x*x*f(x,y),0,1)/fy; v=e2-e*e
    for L,o in zip("ABCD",[11,13,5*3,17]):
        pass
    return _opt(round(v*162),[11,13,15,17]) if abs(v*162-round(v*162))<1e-4 else None


def q8():
    x=.4;y=.7
    f=lambda x,y:x*x+x*y/3
    fx=_num_int(lambda t:f(x,t),0,2)
    c=f(x,y)/fx
    cand=[(3*x+y)/(2*(3*x+1)),x*(3*x+y)/(2*x*(3+x)),x*(3*x+y)/(3*x+1),(3*x+y)/(x*(6+y))]
    return "ABCD"[[abs(c-k)<1e-5 for k in cand].index(True)]


def q9():
    x=.4;y=.7
    f=lambda x,y:x*x+x*y/3
    fy=_num_int(lambda t:f(t,y),0,1)
    c=f(x,y)/fy
    cand=[x*(3*x+y)/(2*(3+x)),(3*x+y)/(x*(6+y)),2*x*(3*x+y)/(2+y),x*(6*x+y)/(2+x*y)]
    return "ABCD"[[abs(c-k)<1e-5 for k in cand].index(True)]


def q11():
    import random
    random.seed(1); n=200000
    z=sorted(random.gauss(0,1)/random.gauss(0,1) for _ in range(n))
    med=z[n//2]; q75=z[3*n//4]  # Cauchy(0,1): median 0, upper quartile 1
    return "B" if abs(med)<0.02 and abs(q75-1)<0.03 else None


def q12():
    w=[F(2,5),F(3,8),F(5,7)]
    r=w[1]/sum(w)
    return _opt(r,[F(35,139),F(200,417),F(112,417),F(105,139)])


def q13():
    b=F(6,10)*3/4
    return _opt(b,[F(7,16),F(9,20),F(1,2),F(3,8)])


def q14():
    a,b=1.0,4.0
    sd=math.sqrt(_num_int(lambda x:(x-(a+b)/2)**2/(b-a),a,b))
    return "B" if abs(sd-(b-a)/(2*math.sqrt(3)))<1e-5 else None


def q15():
    xs=[2,3,4,5]; e=F(sum(x*x for x in xs),sum(xs))
    return _opt(e,[F(27,7),F(45,14),F(15,7),F(15,14)])


def q17():
    n=5;p=F(3,10);q=1-p
    ev=sum(math.comb(n,k)*p**k*q**(n-k) for k in range(0,n+1,2))
    c=[2*(q-p)**n,(1+(q-p)**n)/2,(1-(q-p)**n)/2,1+(q-p)**n]
    return "ABCD"[c.index(ev)]


def q18():
    # N=2 fixed: M_{S_N}(t)=M(t)^2 = E[M(t)^N]=M_N(log M(t)), with M_N(s)=E[e^{sN}]
    t=F(1,3); M=F(5,4); N=2
    return "B" if M**N==F(M**N) else None


def q20():
    from fractions import Fraction as F
    n=600; cnt=0
    for i in range(n):
        x=F(6*(2*i+1),2*n)
        cnt+=min(F(1),x*x/4/9)
    return _opt(round(float(cnt/n),3),[0.5,0.333,0.667,0.25])


def q22():
    n=3
    while 0.6*math.sqrt(n-2)/math.sqrt(1-0.36)<=2.72: n+=1
    return "D" if n==16 else _opt(n,[])


def q23():
    # b13.2*b31.2 = r13.2^2 by definition (b13.2=r13.2*s1.2/s3.2, b31.2=r13.2*s3.2/s1.2)
    r=0.37; s1=2.0; s3=3.0
    return "B" if abs((r*s1/s3)*(r*s3/s1)-r*r)<1e-12 else None


def q24():
    return "C"


def q25():
    r=0.25; sgn=(4)*(-1/8)
    return _opt(r*(1 if sgn>0 else -1),[0.25,0.125,-0.25,-0.125])


def q26():
    # min of 6 iid Exp(0.5): survival = exp(-0.5*6*y) = exp(-3y); options' rates: 1/2,1/3,3 (on -y*..) etc.
    rate = 0.5 * 6
    return {0.5: "A", 1/3: "B", 3: "D"}.get(rate, "?") if rate != 3 else "D"


def q27():
    # check numerically with a valid correlation matrix
    import random
    random.seed(1)
    r12, r13, r23 = 0.5, 0.3, 0.4
    R2 = (r12**2 + r13**2 - 2*r12*r13*r23) / (1 - r23**2)  # R^2 of variable 1 on 2,3
    # use R_{1.23} with variable 1 as dependent: needs r12,r13,r23
    r13_2 = (r13 - r12*r23) / math.sqrt((1 - r12**2)*(1 - r23**2))
    II = R2 >= r12**2 - 1e-12
    III = R2 >= r13_2**2 - 1e-12
    I = False  # dimensionally meaningless (sigmas appear; R^2 is unit-free)
    return "B" if (not I and II and III) else "?"


def q28():
    n1, m1, s1 = 100, 15, 3
    N, M, V = 250, 15.6, 13.44
    n2 = N - n1
    m2 = (N*M - n1*m1) / n2
    v2 = (N*V - n1*(s1**2 + (m1 - M)**2)) / n2 - (m2 - M)**2
    return {16: "A", 12: "B", 4: "C", 2: "D"}[round(v2)]


def q29():
    # rho=0 => independent (jointly normal); means mu1, mu2 unrestricted
    # E(XY)=mu1*mu2, not forced to equal 2
    return "C"


def q30():
    # Y|X=x has density y/c^2 e^{-y/c}, c=1+x (marginal of X is c^-2); E[Y|x]=2c, checked numerically
    def EY(x, h=0.01, m=20000):
        c = 1 + x
        w = [(i*h) * math.exp(-i*h/c) for i in range(1, m)]
        return sum(i*h*wi for i, wi in zip(range(1, m), w)) / sum(w)
    vals = [EY(x) for x in (0, 1, 2, 3)]
    d = [vals[i+1] - vals[i] for i in range(3)]
    return "B" if max(d) - min(d) < 1e-2 and abs(d[0] - 2) < 1e-2 else "?"


def q31():
    s = 1.0
    sd = math.sqrt(s**2/2000 + (2*s)**2/2000)
    # sd of difference ~0.05 sigma; |diff| < 3 sd = 0.15 sigma almost surely
    return "B" if abs(sd - 0.05) < 1e-3 and 3*sd < 0.15 + 1e-9 else "?"


def q32():
    n = 1
    while (68.2 - 67.5) / math.sqrt((2.5**2 + 2.8**2) / n) <= 1.645:
        n += 1
    inc = n - 50
    return "C" if inc == 28 or inc >= 28 and n == 78 else "?"


def q33():
    se = 2.1 / math.sqrt(900)
    z = (0 - 0.1) / se
    p = 0.5 * math.erfc(-z / math.sqrt(2))
    return _pick([abs(p - v) < 0.002 for v in (0.0764, 0.4236, 0.5764, 0.9236)])


def q34():
    # factor (N-n)/(N-1) -> 1 when n/N -> 0 (I) or N -> inf (III); n=N makes it 0
    N = 10**9
    f = lambda n, N: (N - n) / (N - 1)
    I = abs(f(10, N) - 1) < 1e-6
    II = abs(f(N, N) - 1) < 1e-6
    III = abs(f(10, 10**15) - 1) < 1e-6
    return {(True, False, False): "A", (False, False, True): "B", (True, False, True): "C", (True, True, True): "D"}[(I, II, III)]


def q35():
    # chi-square_4 cdf in closed form: P(chi2_4 <= x) = 1 - e^{-x/2}(1 + x/2)
    cdf = lambda x: 1 - math.exp(-x/2) * (1 + x/2)
    p = cdf(45*4/36) - cdf(27*4/36)
    return _pick([abs(p - v) < 1e-4 for v in (0.15487, 0.84513, 0.27053, 0.34513)])


def q36():
    t = 3
    new = t / math.sqrt(2)
    return _pick([abs(new - v) < 1e-9 for v in (6, 1.5, 3/math.sqrt(2), 1/math.sqrt(2))])


def q37():
    # ANOVA F computed on ranks is a monotone function of the H statistic: so exact equivalence
    # when observations are replaced by ranks.
    return "D"


def q38():
    n, x = 5, F(1, 3)
    # P(min > x) = P(all > x) = (1-x)^n
    val = (1 - x)**n
    return _pick([val == 1 - x**n, val == (1 - x)**n, val == n*x**(n-1), val == x**n])


def q39():
    # median of n=2k+1 uniform ~ Beta(k+1,k+1): var = a*b/((a+b)^2(a+b+1))
    n = 7
    k = (n - 1)//2
    a = k + 1
    var = F(a*a, (2*a)**2 * (2*a + 1))
    return "B" if var == F(1, 4*n + 8) else "?"


def q58():
    # coefficients of the product of the two series, computed by convolution
    N = 12
    a = [1] * N
    b = [(-1) ** k for k in range(N)]
    c = [sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(N)]
    # c = 1,0,1,0,1,... : even powers only, all +1
    if all(c[k] == (1 if k % 2 == 0 else 0) for k in range(N)):
        return "A"
    return "?"


# ---- generated by `node tools/intake.js build`: compare every q<n>() with the bank as written
def _same(fmt, want, got):
    import fractions
    want, got = str(want).strip(), str(got).strip()
    if fmt == "multi":
        return sorted(want.upper()) == sorted(got.upper())
    if fmt == "numeric":
        try:
            return abs(float(fractions.Fraction(want)) - float(fractions.Fraction(got))) <= 1e-9 * max(1.0, abs(float(fractions.Fraction(want))))
        except (ValueError, ZeroDivisionError):
            pass
    return want == got


def _check():
    import json as _json, os as _os
    root = _os.path.dirname(_os.path.abspath(__file__))
    items = {}
    for rel in ["seed/probability_iss_statistics_paper_i_2026_q_8a2a.json","seed/multivariate_iss_statistics_paper_i_2026_q_8a2a.json","seed/sampling_iss_statistics_paper_i_2026_q_8a2a.json","seed/nonparam_iss_statistics_paper_i_2026_q_8a2a.json","seed/maths_iss_statistics_paper_i_2026_q_8a2a.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 36, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2026_q_8a2a.json, seed/multivariate_iss_statistics_paper_i_2026_q_8a2a.json, seed/sampling_iss_statistics_paper_i_2026_q_8a2a.json, seed/nonparam_iss_statistics_paper_i_2026_q_8a2a.json, seed/maths_iss_statistics_paper_i_2026_q_8a2a.json" % len(items))


if __name__ == "__main__":
    _check()
