"""Run a child using the same local, user-supplied open-source toolchain."""
import os,sys
if __name__=="__main__":os.execvp(sys.argv[1],sys.argv[1:])
