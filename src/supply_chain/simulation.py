"""Seeded demand / inventory policy simulation."""
from __future__ import annotations
import random, math
from .validation import require_positive, require_non_negative

def simulate_demand(days, mean_daily, std_daily, seed=42):
    require_positive("days",days); require_non_negative("mean_daily",mean_daily)
    rng=random.Random(seed)
    return [max(0.0,rng.gauss(mean_daily,std_daily)) for _ in range(days)]
def simulate_policy(demands, initial_stock, reorder_point_value, order_qty, lead_days,
                    holding_per_unit_day=0.01, shortage_per_unit=5.0, order_cost=50.0):
    stock=initial_stock; pipeline=[]; stockouts=0; units_short=0.0; orders=0
    holding=0.0; fulfilled=0.0; total_demand=sum(demands)
    for day,d in enumerate(demands):
        stock+=sum(q for arr,q in pipeline if arr==day)
        pipeline=[(a,q) for a,q in pipeline if a!=day]
        fill=min(stock,d); fulfilled+=fill; short=d-fill
        if short>0: stockouts+=1; units_short+=short
        stock-=fill; holding+=stock*holding_per_unit_day
        if stock+sum(q for _,q in pipeline)<=reorder_point_value:
            pipeline.append((day+int(math.ceil(lead_days)),order_qty)); orders+=1
    return {"fill_rate":fulfilled/total_demand if total_demand else 1.0,"stockout_days":stockouts,
            "units_short":units_short,"orders_placed":orders,"ending_stock":stock,
            "holding_cost":holding,"shortage_cost":units_short*shortage_per_unit,
            "ordering_cost":orders*order_cost,
            "total_cost":holding+units_short*shortage_per_unit+orders*order_cost}
def compare_policies(demands, policies):
    """policies: list of dicts with name + simulate_policy kwargs."""
    results=[]
    for p in policies:
        p=dict(p); name=p.pop("name"); r=simulate_policy(demands,**p); r["name"]=name; results.append(r)
    return sorted(results,key=lambda r:r["total_cost"])
def monte_carlo_service(mean_daily,std_daily,lead_days,stock, trials=500, seed=7):
    rng=random.Random(seed); ok=0
    for _ in range(trials):
        lead_demand=sum(max(0.0,rng.gauss(mean_daily,std_daily)) for _ in range(int(math.ceil(lead_days))))
        if lead_demand<=stock: ok+=1
    return ok/trials
