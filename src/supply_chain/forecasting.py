"""Demand forecasting methods and accuracy metrics."""
from __future__ import annotations
import math
from .validation import validate_history, require_positive
from .exceptions import ValidationError
from .utils import mean

def simple_moving_average(history, window=3, horizon=1):
    h=validate_history(history); require_positive("window",window); require_positive("horizon",horizon)
    w=min(window,len(h)); val=mean(h[-w:]); return [val]*horizon
def weighted_moving_average(history, weights, horizon=1):
    h=validate_history(history)
    if len(weights)>len(h): raise ValidationError("weights longer than history")
    s=sum(weights); val=sum(x*w for x,w in zip(h[-len(weights):],weights))/s
    return [val]*horizon
def exponential_smoothing(history, alpha=0.3, horizon=1):
    h=validate_history(history)
    if not 0<alpha<=1: raise ValidationError("alpha in (0,1]")
    level=h[0]
    for x in h[1:]: level=alpha*x+(1-alpha)*level
    return [level]*horizon
def holt_trend(history, alpha=0.5, beta=0.3, horizon=1):
    h=validate_history(history,2)
    level, trend = h[0], h[1]-h[0]
    for x in h[1:]:
        prev=level; level=alpha*x+(1-alpha)*(level+trend); trend=beta*(level-prev)+(1-beta)*trend
    return [max(0.0, level+trend*(i+1)) for i in range(horizon)]
def seasonal_naive(history, season=7, horizon=1):
    h=validate_history(history); require_positive("season",season)
    if len(h)<season: return [h[-1]]*horizon
    base=h[-season:]; return [base[i%season] for i in range(horizon)]
def linear_trend_forecast(history, horizon=1):
    h=validate_history(history,2); n=len(h); xs=list(range(n))
    mx,my=mean(xs),mean(h); denom=sum((x-mx)**2 for x in xs)
    slope=sum((x-mx)*(y-my) for x,y in zip(xs,h))/denom if denom else 0.0
    intercept=my-slope*mx
    return [max(0.0, intercept+slope*(n+i)) for i in range(horizon)]
def forecast(history, method="sma", horizon=1, **kw):
    methods={"sma":lambda:simple_moving_average(history,kw.get("window",3),horizon),
      "wma":lambda:weighted_moving_average(history,kw.get("weights",[1,2,3]),horizon),
      "es":lambda:exponential_smoothing(history,kw.get("alpha",0.3),horizon),
      "holt":lambda:holt_trend(history,kw.get("alpha",0.5),kw.get("beta",0.3),horizon),
      "seasonal":lambda:seasonal_naive(history,kw.get("season",7),horizon),
      "trend":lambda:linear_trend_forecast(history,horizon)}
    if method not in methods: raise ValidationError(f"unknown method {method}; choose {sorted(methods)}")
    return methods[method]()
def _paired(actual,predicted):
    if len(actual)!=len(predicted) or not actual: raise ValidationError("actual/predicted must be equal non-empty")
    return list(zip(actual,predicted))
def mae(a,p): return mean([abs(x-y) for x,y in _paired(a,p)])
def rmse(a,p): return math.sqrt(mean([(x-y)**2 for x,y in _paired(a,p)]))
def mape(a,p):
    pairs=[(x,y) for x,y in _paired(a,p) if x!=0]
    return mean([abs(x-y)/abs(x) for x,y in pairs])*100 if pairs else 0.0
def bias(a,p): return mean([y-x for x,y in _paired(a,p)])
def backtest(history, method="sma", holdout=3, **kw):
    h=validate_history(history,holdout+2); train,test=h[:-holdout],h[-holdout:]
    pred=forecast(train,method,horizon=holdout,**kw)
    return {"method":method,"actual":test,"predicted":pred,"mae":mae(test,pred),
            "rmse":rmse(test,pred),"mape":mape(test,pred),"bias":bias(test,pred)}
def best_method(history, holdout=3):
    results=[]
    for m in ["sma","es","holt","trend","seasonal"]:
        try: results.append(backtest(history,m,holdout))
        except Exception: pass
    return min(results,key=lambda r:r["rmse"]) if results else None
