"""Supply risk scoring and disruption analysis."""
from __future__ import annotations
from .utils import clamp
from .suppliers import lead_time_risk

def supplier_risk(supplier): return lead_time_risk(supplier)
def concentration_risk(shares):
    """Herfindahl index of supply shares; 1 = single source."""
    total=sum(shares.values())
    if not total: return 0.0
    return sum((v/total)**2 for v in shares.values())
def inventory_risk(days_of_supply_value, lead_time_days):
    if lead_time_days<=0: return 0.0
    return round(clamp(1-days_of_supply_value/(lead_time_days*2),0,1),6)
def lane_risk(distance_km, transit_days, reliability=0.95):
    return round(clamp(min(distance_km/10000,1)*0.3+min(transit_days/30,1)*0.3+(1-reliability)*0.4,0,1),6)
def disruption_impact(daily_demand, disruption_days, on_hand, penalty_per_unit=0.0):
    demand= daily_demand*disruption_days; short=max(0.0,demand-on_hand)
    return {"demand_during_disruption":demand,"units_short":short,
            "covered_days":on_hand/daily_demand if daily_demand else float("inf"),
            "estimated_penalty":short*penalty_per_unit}
def risk_register(suppliers, warehouses):
    rows=[]
    for s in suppliers:
        r=supplier_risk(s); rows.append({"entity":s.supplier_id,"type":"supplier","risk":r,
            "level":"high" if r>0.6 else "medium" if r>0.3 else "low"})
    for w in warehouses:
        r=round(clamp(w.utilization,0,1)*0.5,6)
        rows.append({"entity":w.warehouse_id,"type":"warehouse","risk":r,
            "level":"high" if r>0.6 else "medium" if r>0.3 else "low"})
    return sorted(rows,key=lambda x:x["risk"],reverse=True)
def mitigation_ranking(actions):
    """actions: list of dicts name,cost,risk_reduction. Rank by reduction per cost."""
    return sorted(actions,key=lambda a:a["risk_reduction"]/a["cost"] if a["cost"] else float("inf"),reverse=True)
def overall_risk(scores, weights=None):
    if not scores: return 0.0
    w=weights or [1]*len(scores)
    return sum(s*wi for s,wi in zip(scores,w))/sum(w)
