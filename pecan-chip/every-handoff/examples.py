"""Folded and malformed examples, preserving the earlier specimen order."""
from codebook import *
import json,random
from pathlib import Path
L=Path(__file__).resolve().parent
MAPLE=3000000000000000000
ASH=3576460752303423489
CEDAR=3216499925585494825
PINE=4155173304420532224
BIRCH=MAPLE+1
def otp(label):
    return int(f'{label:0128b}'[::-1],2)|((128-label.bit_count())<<128)|(255<<136)
def specimens():
    q=[A,B,T]
    ids=[CEDAR,PINE,MAPLE,*q[:2],BIRCH,ASH,3074457345618258602,2459565876494606882,0,(1<<63)-1]
    ids.extend(1<<k for k in range(63))
    r=random.Random(3517)
    ids.extend(r.randrange(1<<63) for _ in range(96))
    for val in ids:yield otp(stored(val)),wire(val)
    z=otp(stored(MAPLE))
    for i in range(144):yield z^(1<<i),None
    for i in range(144):yield z&((1<<i)-1),None
    # Enrollment error controls preserve overall weight but break either
    # parity or the relation between halves.
    for b in range(64):
        # Both halves change together. Complement still holds, parity fails.
        yield otp(stored(MAPLE)^(1<<b)^(1<<(64+b))),None
    for i in range(64):
        # Change one member of each complementary value in two different
        # pairs, leaving total weight and its stored check byte unchanged.
        x=stored(MAPLE); j=(i+1)%64
        if ((x>>i)^(x>>j))&1:yield otp(x^(1<<i)^(1<<j)),None
    yield otp(int("c45a97d0d3a6b17f83cf009ce4b92776",16)),None
    yield otp(int("445a97d0d3a6b17f83cf009ce4b92776",16)),None
