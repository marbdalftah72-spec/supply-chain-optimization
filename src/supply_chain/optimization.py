"""Optimization heuristics: allocation, knapsack, transportation."""
from __future__ import annotations
from .exceptions import InfeasibleError, ValidationError

def greedy_min_cost_allocation(supplies, demands, costs):
    """supplies/demands: {node:qty}; costs: {(supply,demand):unit_cost}.
    Returns allocation list and total cost (classic transportation heuristic)."""
    sup=dict(supplies); dem=dict(demands); alloc=[]; total=0.0
    lanes=sorted(costs.items(),key=lambda kv:kv[1])
    for (s,d),c in lanes:
        qty=min(sup.get(s,0),dem.get(d,0))
        if qty>0:
            alloc.append({"from":s,"to":d,"quantity":qty,"unit_cost":c,"cost":qty*c})
            total+=qty*c; sup[s]-=qty; dem[d]-=qty
    unmet={k:v for k,v in dem.items() if v>0}
    return {"allocations":alloc,"total_cost":total,"unmet_demand":unmet,"feasible":not unmet}
def knapsack(items, capacity):
    """0/1 knapsack DP. items: list of (id, weight, value). Weights/capacity ints."""
    if capacity<0: raise ValidationError("capacity >= 0")
    n=len(items); dp=[[0.0]*(capacity+1) for _ in range(n+1)]
    for i in range(1,n+1):
        _,w,v=items[i-1]
        for cap in range(capacity+1):
            dp[i][cap]=dp[i-1][cap] if w>cap else max(dp[i-1][cap],dp[i-1][cap-w]+v)
    chosen=[]; cap=capacity
    for i in range(n,0,-1):
        if dp[i][cap]!=dp[i-1][cap]:
            chosen.append(items[i-1][0]); cap-=items[i-1][1]
    return {"value":dp[n][capacity],"chosen":list(reversed(chosen)),"weight_used":capacity-cap}
def fractional_knapsack(items, capacity):
    ranked=sorted(items,key=lambda x:x[2]/x[1] if x[1] else float("inf"),reverse=True)
    total=0.0; taken=[]; remaining=capacity
    for item_id,w,v in ranked:
        if remaining<=0: break
        take=min(w,remaining); frac=take/w if w else 1; total+=v*frac; taken.append((item_id,frac)); remaining-=take
    return {"value":total,"taken":taken}
def service_level_stock(mean_lead_demand, std_lead_demand, target_service):
    from .inventory import safety_stock
    # safety_stock expects daily std & lead days; here pass combined via lead=1
    ss=safety_stock(std_lead_demand,1,target_service)
    return {"stock":mean_lead_demand+ss,"safety_stock":ss}
def allocate_budget(candidates, budget):
    """candidates: dicts id,cost,benefit. Greedy by benefit/cost within budget."""
    ranked=sorted(candidates,key=lambda c:c["benefit"]/c["cost"] if c["cost"] else float("inf"),reverse=True)
    chosen=[]; spent=0.0
    for c in ranked:
        if spent+c["cost"]<=budget: chosen.append(c["id"]); spent+=c["cost"]
    return {"chosen":chosen,"spent":spent,"remaining":budget-spent}
def multi_period_production(demands, prod_capacity, holding_cost, initial=0):
    """Greedy produce-ahead plan; raises if total capacity insufficient."""
    stock=initial; plan=[]; holding=0.0
    for i,d in enumerate(demands):
        need=max(0,d-stock); future=sum(demands[i+1:])
        produce=min(prod_capacity,need+max(0,future-prod_capacity*max(0,len(demands)-i-1)))
        if stock+produce<d: raise InfeasibleError(f"period {i}: capacity insufficient")
        stock=stock+produce-d; holding+=stock*holding_cost
        plan.append({"period":i,"produce":produce,"demand":d,"ending_stock":stock})
    return {"plan":plan,"holding_cost":holding}
