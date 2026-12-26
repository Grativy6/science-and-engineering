"""Exact binary32 arithmetic for a deterministic, untrained input row."""
from pathlib import Path
from fractions import Fraction as F
HERE=Path(__file__).resolve().parent
N=136


def need(test,message):
    if not test:raise ArithmeticError(message)


def value(bits):
    if bits & 0x7fffffff==0:return F(0)
    exponent=(bits>>23)&255
    need(0<exponent<255,"normal finite")
    return (-1 if bits>>31 else 1)*((bits&0x7fffff)+(1<<23))*F(2)**(exponent-150)


def rounded(x):
    if not x:return 0
    a=abs(x)
    power=a.numerator.bit_length()-a.denominator.bit_length()
    if a<F(2)**power:power-=1
    mant=round(a*F(2)**(23-power))  # exact rational ties to even
    if mant==1<<24:mant>>=1;power+=1
    need(0<power+127<255,"normal output")
    return ((x<0)<<31) | ((power+127)<<23) | (mant-(1<<23))


def read():
    # Positive normal operands with varying low mantissa bits.
    return [(0x3e000000+((i*149123+5244)&0x7fffff),
             0x3e000000+((i*82711+123409)&0x7fffff)) for i in range(N)]


def program(n,fused):
    # 0 halt, 1 MOVI, 2 LD, 3 ST, 4 ADDI, 5 BNE, 6 MUL, 7 ADD, 8 FMA
    def op(code,d,a=0,b=0,k=0):
        return (code<<12)|(d<<9)|(a<<6)|(b<<3)|k
    words=[op(1,1,k=0),op(1,2,k=n),op(1,3,k=n),op(1,4,k=0)]
    loop=len(words)
    words.extend([op(2,5,1),op(2,6,2)])
    if fused:words.append(op(8,4,5,6))
    else:words.extend([op(6,7,5,6),op(7,4,4,7)])
    words.extend([op(4,1,1,k=1),op(4,2,2,k=1)])
    words.extend([op(5,1,3,k=(loop-len(words)-1)&63),op(3,4,2),0])
    return words


def trace(pairs):
    out=[];split=fused=0
    for left,right in pairs:
        prod=value(left)*value(right)
        mult=rounded(prod)
        split=rounded(value(split)+value(mult))
        fused=rounded(value(fused)+prod)
        for x in (left,right,mult,split,fused):
            need((x&0x7fffffff)==0 or 111<=((x>>23)&255)<=133,"fixture outside hardware range")
        out.append([mult,split,fused])
    return out


def run():
    pairs=read()
    result=trace(pairs)
    need(len(pairs)==N and any(s!=f for _,s,f in result),"rounding exercise")
    for k in (8,N):
        rev=trace(pairs[:k][::-1])[-1]
        print(k,"forward",*[f"{z:08X}" for z in result[k-1][1:]],"reverse",*[f"{z:08X}" for z in rev[1:]])
    print("First difference at term",next(i for i,(_,s,f) in enumerate(result,1) if s!=f))
    print("Unequal forward prefixes",sum(s!=f for _,s,f in result))
    return pairs,result


if __name__=="__main__":run()
