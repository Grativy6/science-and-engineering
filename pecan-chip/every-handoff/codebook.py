"""Every Handoff. The reader receives a word alone. No cuts or candidate list."""
from functools import reduce, lru_cache
from operator import xor

M = (1 << 64) - 1
COUNT = 1 << 63
H = COUNT + 1
# The two ends of the tight 24-sample prefix.
ROWAN, ALDER = 3000000000000000008, 3682844677805682113
A, B, T = 3000191143224541992, 4519964891252295681, 3000000000000000001

def upper(s):
    if not 0 <= s < COUNT:
        raise ValueError('serial outside the fold')
    return s * 2 + s.bit_count() % 2

def stored(s):
    u = upper(s)
    return u << 64 | (M ^ u)

def unpack(word, width, n):
    return [(word >> (width*i)) & ((1 << width)-1) for i in reversed(range(n))]

def pack(parts, width):
    word = 0
    for x in parts:
        word = word << width | x
    return word

class Field:
    def __init__(self, poly):
        self.poly = poly
        self.size = 1 << (poly.bit_length() - 1)
        self.points = [1]
        for _ in range(self.size - 2):
            self.points.append(self.mul(self.points[-1], 2))
        # All nonzero residues are powers of x. In particular each has an inverse.
        assert set(self.points) == set(range(1, self.size)) and self.mul(self.points[-1], 2) == 1
        self.inv = {a:self.points[-i] for i,a in enumerate(self.points)}

    @lru_cache(None)
    def mul(self, a, b):
        c = 0
        while b:
            if b & 1:
                c ^= a
            b >>= 1
            a <<= 1
            if a >= self.size:
                a ^= self.poly
        return c

    def product(self, terms):
        return reduce(self.mul, terms, 1)

    @lru_cache(None)
    def weights(self, k, i):
        xs = self.points[:k]
        x = self.points[i]
        return tuple(self.product(self.mul(x ^ b, self.inv[a ^ b]) for b in xs if b != a) for a in xs)

    def extend(self, data, length):
        k = len(data)
        return list(data) + [reduce(xor, map(self.mul, data, self.weights(k, i))) for i in range(k, length)]

FIVE, BYTE = Field(0x25), Field(0x11d)

def encode(s):
    return FIVE.extend(unpack(upper(s), 5, 13), 25)

def narrow(s):
    result = []
    for n in BYTE.extend(unpack(upper(s), 8, 8), 15):
        a, b = divmod(n, 16)
        result.extend((a, b, a ^ b))
    return result

def read(parts, small=False):
    n, w = (45,4) if small else (25,5)
    if len(parts) != n or any(type(x) is not int or x < 0 or x >= 1<<w for x in parts):
        return None
    x = pack([16*parts[i]+parts[i+1] for i in range(0,24,3)], 8) if small else pack(parts[:13], 5)
    s = x >> 1
    if s >= COUNT or upper(s) != x:
        return None
    return s if list(parts) == (narrow if small else encode)(s) else None

def wire(s):
    return pack(encode(s), 5)

def imitate(target, slots):
    """Choose a different valid speaker agreeing with the target at specified slots."""
    assert len(set(slots)) == len(slots) <= 12
    roots = [FIVE.points[j] for j in slots]
    base = encode(target)
    delta = [FIVE.product(x ^ y for y in roots) for x in FIVE.points[:25]]
    for c in range(1, 32):
        alt = [v ^ FIVE.mul(c, z) for v,z in zip(base, delta)]
        s = read(alt)
        if s is not None:
            assert s != target
            assert [i for i in range(25) if base[i] == alt[i]] == sorted(slots)
            return s
    raise AssertionError("two check bits cannot exclude every nonzero scalar")

def mix(a, b, bits):
    if len(a) != len(b) or len(a) != len(bits):
        raise ValueError('unaligned frame')
    return [y if z else x for x,y,z in zip(a,b,bits)]

if __name__ == '__main__':
    print('taps', FIVE.weights(13,13), BYTE.weights(8,8))
    for v in [A, B, T, imitate(T,range(12)), imitate(T,range(12,24)), imitate(T,[24])]:
        print(v, encode(v), read(encode(v)), read(narrow(v),True))
    print('all gaps', divmod(H+1,25))
