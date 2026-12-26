"""Optional numerical replay of the Heat sharing view. Requires NumPy.

Heat is dimensionless. One pulse interval is the unit of time. A uniform
300 degree window moves by step degrees per interval. sigma is the Gaussian
spread in degrees in that time. The field starts cold and is periodic.
"""
from pathlib import Path
import json
import math

import numpy as np

profiles=np.array([[.2,.3,.3,.2],[.25]*4,[.3,.2,.2,.3]])
loss=math.log(2)/3
duration=.35
dt=duration/4

def spectral(step,sigma,n,sub,all_pulses=False):
    # Each positive Fourier mode is in the rotating frame. The real part of
    # the exponent combines cooling and angular diffusion.
    k=np.arange(n//2+1)
    c=(5/6)*np.sinc((5/6)*k)
    c[-1]=0 # omit Nyquist
    z=loss+0.5*(sigma*np.pi/180*k)**2-1j*np.radians(step)*k
    H=np.zeros((3,len(k)),complex)
    interval=np.exp(-z*(1-duration))
    result=np.zeros(3)
    times=np.zeros(3)
    def pair(step):
        return np.exp(-z*step),-np.expm1(-z*step)*c/z
    small,forced=pair(dt/sub)
    whole,full=pair(dt)
    for j in range(12):
        for block in range(4):
            u=profiles[:,block,None]/(10*dt)
            if j<11 and not all_pulses:
                H=H*whole+u*full
            else:
                for ii in range(sub):
                    H*=small
                    H+=u*forced
                    high=np.fft.irfft(H,n=n,axis=1).max(axis=1)*n
                    times[high>result]=j+(block+(ii+1)/sub)*dt
                    result=np.maximum(result,high)
        if j<11:H*=interval
    means=H[:,0].real
    return result,means,times

def cells(step,sigma,n,rate):
    # Independent finite volumes. One flux per face, physical coordinates.
    pitch=360/n
    r=.5*(sigma/pitch)**2/rate
    if not (0 <= r <= .45 and rate % 80 == 0):
        raise ValueError('time step incompatible with grid')
    width=round(rate*dt)
    theta=np.arange(n)*pitch
    hot=np.zeros((3,n))
    mass=np.zeros_like(hot)
    peak=np.zeros(3)
    q=math.exp(-loss/rate)
    scale=-math.expm1(-loss/rate)/(loss/rate)
    amounts=profiles/(10*width)
    # Precompute the first pulse and shift by an integer cell count thereafter.
    shift=n*step//360
    if shift*360 != n*step:
        raise ValueError('nonintegral pulse shift')
    shapes=[]
    for i in range(4*width):
        dist=np.abs((theta-step*(i+.5)/rate+180)%360-180)
        shapes.append(np.clip(.5+(150-dist)/pitch,0,1))
    # Exponentiate the exact *discrete step stencil* over the unlit gap.
    # The nonnegative update cannot increase the maximum in those steps.
    rem=rate-4*width
    dark=(q*(1-4*r*np.sin(np.arange(n//2+1)*np.pi/n)**2))**rem
    for j in range(12):
        if j:hot=np.fft.irfft(np.fft.rfft(hot)*dark,n=n)
        for i,p in enumerate(shapes):
            dose=amounts[:,i//width,None]*np.roll(p,j*shift)
            mass+=dose
            temp=hot*q+(.5*scale)*dose
            hot=(1-2*r)*temp+r*(np.roll(temp,1,axis=1)+np.roll(temp,-1,axis=1))+(.5*scale)*dose
            peak=np.maximum(peak,hot.max(axis=1))
    return peak,hot.mean(axis=1),float(np.abs(mass-1).max())


def peaks(method, sigma, *grid):
    a, b = [method(v, sigma, *grid) for v in (60, 150)]
    np.testing.assert_allclose(a[1], b[1], rtol=0, atol=1e-11)
    if method is cells and max(a[2], b[2]) > 1e-10:
        raise ArithmeticError("unequal total dose")
    return np.stack([a[0], b[0]])


def check(row, key, method, *grid):
    low, high = peaks(method, row["sigma"], *grid)
    gap = high-low
    np.testing.assert_allclose(gap, row[key], rtol=0, atol=1e-9, err_msg=key)
    return gap


def main():
    source = Path(__file__).with_name("Through-the-Detector.html").read_text(encoding="utf-8")
    rows = json.loads(source.split('id="case-data">', 1)[1].split("</script>", 1)[0])["heat"]
    spreads = [0, .0625, .125, .25, .5, .75, 1, 1.5, 2, 5, 10]
    if [r["sigma"] for r in rows] != spreads:
        raise ValueError("unexpected spreads")
    print("Spread in degrees, peak at 150 minus peak at 60 (middle, flat, ends), cooler advance")
    for row in rows:
        # In the continuous problem each pulse at equal phase adds to a
        # translated, nonnegative history. Sample the final lit interval.
        previous = check(row, "previous", spectral, 11520, 48)
        fine = check(row, "gaps", spectral, 23040, 96)
        signs = [int(np.sign(x)) if x*y > 0 and abs(x-y) < min(abs(x), abs(y))
                 else None for x, y in zip(previous, fine)]
        if signs != row["signs"]:
            raise ArithmeticError("the refinement decision changed")
        if row["sigma"] in (0, 2, 5, 10):
            check(row, "coarse", cells, 720, 720)
            check(row, "cells", cells, 1440, 1920)
        print(row["sigma"], fine, [{1:"60", -1:"150", None:"Hold"}[s] for s in signs])

    # A truncated Fourier series need not preserve positivity. Measure the
    # discrepancy in two separate runs, even though the continuum has none.
    every = peaks(spectral, 0, 720, 12, True)
    final = peaks(spectral, 0, 720, 12, False)
    print("Coarse zero-spread all-pulse vs last-pulse discrepancy:", np.max(abs(every-final)))
    print("All 11 spectral comparisons and 8 cell comparisons match the embedded table.")
    print("For zero spread the lab uses the point solution. See check_detector.py.")


if __name__ == "__main__":
    main()
