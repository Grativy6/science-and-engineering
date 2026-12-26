"""Small-coefficient version of the 22+23 decoder. See split-ticks.md."""
from fractions import Fraction as F
from pathlib import Path
import sys
# Run inside the checked-out experiment tree and reuse the arithmetic.
sys.path[:0] = [str(Path(__file__).resolve().parent),
                str(Path(__file__).resolve().parents[1]/"one-clock")]
from check_one_clock import c, f, q, h, L, digits, require, response
from check_split_ticks import A, B, e, l, r, N, Q, I0, lo, pair, round_code, certify_decoder

OFFSET = 3701521


def threshold(i):
    if type(i) is not int or not 0 <= i < N:
        raise ValueError("invalid first code")
    return 0 if i < I0 else min(A, i+B, i+((i+1)>>1)+OFFSET)


def verify():
    # A, B and the lower bound I >= I0 on all E codes were proved earlier.
    certify_decoder()
    require(N*2==Q and I0%2==0, "ratio and parity")
    require(2*(B-OFFSET)-1==1500041 and A-B==1947357,"crossover indices")
    require(0 < threshold(I0) < threshold(N-1) == A < Q,"threshold width")
    # For M on branch C, its noisy first sample is at least (I-1/2)/N.
    half=F(1,2)
    low=(I0-half)/N
    m=Q*(3*c-h*(2*c-low+e)/l-e)-half
    require(2*h/l>F(3,2),"M slope")
    # For E, the 5/8 support line through the low-clock high-delay endpoint
    # bounds all records. Convexity in delay reduces this to endpoints.
    t=F(5,8)
    x0=3*c*(1-L/l)-e
    y0=2*c-q*L/(l*l)+e
    require(2*f>t*q*r and 2*q<3*c*t*l, "E endpoint slopes")
    require(3*c-f/(r*r)+e-t*(2*c-q/r-e)<y0-t*x0, "E endpoint")
    cap=Q*(y0+t*((I0+half)/N-x0))+half
    intercept=I0+(I0>>1)+OFFSET
    require(intercept==5432410 and intercept==threshold(I0),"first C value")
    # M needs ceil(1.5*delta). The upward correction is at most one half.
    require(m>intercept-half,"M rounding margin")
    # E at delta=0 is checked by the tight single-column bound in
    # certify_decoder. For all delta >= 1 the linear support suffices.
    R=(I0+half)/N+e
    require(Q*(2*c-q*(1-R/(3*c))**2/L+e)+half<intercept,"first column")
    require(cap+2*t<intercept+F(3,2) and 2*t<F(3,2),"E after first column")
    dm=F(".078836241")
    i=round_code(response(lo,dm,2*c)+e,22)
    j=round_code(response(2*lo,dm,2*c)-e,23)
    require((i,j)==(I0,5432410) and j==threshold(i),"old cutoff regression")
    print("Strict interior M regression",i,j,"is now accepted.")
    print("C branch at I0. M lower begins",digits(m.lo,7),
          "E upper begins",digits(cap.lo,7),"threshold",intercept)
    for k in range(6):
        (i1,i2),(j1,j2)=pair(k)
        require(round_code(j1,23)>=threshold(round_code(i1,22)),("wrong M",k))
        require(round_code(j2,23)<threshold(round_code(i2,22)),("wrong E",k))
    print("PASS. Shift, add and compare thresholds. No C multiply.")


if __name__=="__main__":
    verify()
