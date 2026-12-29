"""Illustrative Gaussian inputs in code steps. No device characterization."""
from margins import *
from random import Random
import math
def cutoff(pass_fraction,n):
    lo,hi=0.,8.
    for _ in range(75):
        sigma=(lo+hi)/2
        pass_now=normal_interval(0,sigma)**n
        if pass_now>pass_fraction:lo=sigma
        else:hi=sigma
    return (lo+hi)/2

def model():
    data=summary()
    assert data['search']['frontier']==[[4,11],[5,9],[6,7],[15,6],[16,5],[17,4]]
    for r in data['profiles']:
        for row in r['noise']:
            assert abs(row['pass_iid']+row['refuse_iid']-1)<2e-15
            assert row['pass_iid']<=row['pass_common']+1e-14
            assert 0<=row['hidden_frame']<=row['hidden_one']<=1
    data['targets']=[[p,cutoff(p,165),cutoff(p,1)] for p in (.5,.9,.99,.999)]
    return data

def sample(n=20000):
    # A coherent 33-slot, five-lane reading succeeds precisely when all
    # disturbances round to at most two steps from the emitted level.
    # Draw once and use the same paths to compare different noise strengths.
    rng=Random(290165)
    sigmas=(0.5,0.65,0.75,1.0,1.5)
    counts=[[0,0] for _ in sigmas]
    for _ in range(n):
        first=abs(rng.gauss(0,1))
        peak=first
        for j in range(164):
            peak=max(peak,abs(rng.gauss(0,1)))
        for z,sigma in zip(counts,sigmas):
            z[0]+=int(peak*sigma<2.5)
            z[1]+=int(first*sigma<2.5)
    for (ind,common),sigma in zip(counts,sigmas):
        stats=stochastic(PROFILES[0],sigma)
        for observed,p in [(ind,stats['pass_iid']),(common,stats['pass_common'])]:
            assert abs(observed-n*p)<6*math.sqrt(n*p*(1-p))+3
        print('sigma',sigma,'of',n,'independent',ind,'common',common,
              'analytic',format(stats['pass_iid'],'.9g'),format(stats['pass_common'],'.9g'))
if __name__=='__main__':
    print('target clean pass, independent sigma, common sigma')
    for row in model()['targets']:print(*row)
    sample()
