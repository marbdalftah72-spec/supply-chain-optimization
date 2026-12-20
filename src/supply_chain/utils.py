"""Numeric and collection helpers (stdlib only)."""
from __future__ import annotations
import math, statistics
from .exceptions import ValidationError

def clamp(v, lo, hi): return max(lo, min(hi, v))
def safe_div(a, b, default=0.0): return a / b if b else default
def mean(xs): return statistics.fmean(xs) if xs else 0.0
def stdev(xs): return statistics.pstdev(xs) if len(xs) > 1 else 0.0
def variance(xs): return statistics.pvariance(xs) if len(xs) > 1 else 0.0
def percentile(xs, p):
    if not xs: raise ValidationError("percentile of empty sequence")
    if not 0 <= p <= 100: raise ValidationError("p must be in [0,100]")
    s = sorted(xs); k = (len(s) - 1) * p / 100; f = math.floor(k); c = math.ceil(k)
    return s[int(k)] if f == c else s[f] * (c - k) + s[c] * (k - f)
def median(xs): return statistics.median(xs) if xs else 0.0
def normalize(xs):
    lo, hi = min(xs), max(xs)
    return [0.5]*len(xs) if hi == lo else [(x-lo)/(hi-lo) for x in xs]
def weighted_sum(values, weights):
    if len(values) != len(weights): raise ValidationError("values/weights length mismatch")
    return sum(v*w for v, w in zip(values, weights))
def round_money(v): return round(float(v) + 1e-9, 2)
def chunked(seq, n):
    if n <= 0: raise ValidationError("chunk size must be positive")
    return [list(seq[i:i+n]) for i in range(0, len(seq), n)]
def z_for_service_level(level):
    """Approximate standard-normal quantile (Acklam's approximation)."""
    if not 0 < level < 1: raise ValidationError("service level must be in (0,1)")
    a=[-3.969683028665376e+01,2.209460984245205e+02,-2.759285984469534e+02,1.383577518672690e+02,-3.066479806614716e+01,2.506628277459239e+00]
    b=[-5.447609879822406e+01,1.615858368580409e+02,-1.556989798598866e+02,6.680131188771972e+01,-1.328068155288572e+01]
    c=[-7.784894002430293e-03,-3.223964580411365e-01,-2.400758277161838e+00,-2.549732539343734e+00,4.374664141464968e+00,2.938163982698783e+00]
    d=[7.784695709041462e-03,3.224671290700398e-01,2.445134137142996e+00,3.754408661907416e+00]
    plow, phigh = 0.02425, 1-0.02425
    if level < plow:
        q=math.sqrt(-2*math.log(level)); return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    if level > phigh:
        q=math.sqrt(-2*math.log(1-level)); return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5])/((((d[0]*q+d[1])*q+d[2])*q+d[3])*q+1)
    q=level-0.5; r=q*q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q/(((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)
def cumulative(xs):
    out, total = [], 0.0
    for x in xs: total += x; out.append(total)
    return out
def moving_window(xs, window):
    if window <= 0: raise ValidationError("window must be positive")
    return [list(xs[i:i+window]) for i in range(len(xs)-window+1)] if len(xs) >= window else []
