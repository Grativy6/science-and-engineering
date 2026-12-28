"""Apply the last arithmetic specializations to the same harness."""
import sys
import scaled
from replay import test
if __name__=="__main__":
    if sys.argv.pop(1)!="scaled":raise ValueError("version")
    name=sys.argv.pop(1)
    if name not in ("bench","order","witness","damage","control"):raise ValueError(name)
    test(name,scaled)
