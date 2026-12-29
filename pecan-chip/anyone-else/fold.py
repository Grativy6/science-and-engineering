"""A smaller family of public serials. No secret and no assertion of physical origin."""
MASK=(1<<64)-1
def encode(n):
    if not 0<=n<1<<63:raise ValueError("ordinal out of range")
    left=(n<<1)|(n.bit_count()&1)
    return (left<<64)|(MASK^left)
def decode(w):
    left=w>>64
    if not 0<=w<1<<128 or (w&MASK)!=MASK^left or left.bit_count()%2:
        return None
    return left>>1
if __name__=='__main__':
    import sys
    print(f'{encode(int(sys.argv[1]) if len(sys.argv)>1 else 3000000000000000000):032X}')
