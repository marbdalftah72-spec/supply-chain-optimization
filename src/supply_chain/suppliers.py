"""Supplier scoring, ranking and landed-cost analysis."""
from __future__ import annotations
from .validation import validate_supplier, validate_weights, require_non_negative
from .utils import clamp

DEFAULT_WEIGHTS={"price":0.35,"reliability":0.25,"quality":0.20,"lead_time":0.20}
def supplier_score(s, weights=None, max_lead_time=30.0, base_price=100.0):
    validate_supplier(s); w=dict(DEFAULT_WEIGHTS); 
    if weights: w.update(weights)
    keys=list(w); norm=validate_weights([w[k] for k in keys]); w=dict(zip(keys,norm))
    price_score=clamp(1.0-(s.unit_price_factor-0.5),0,1)  # factor 0.5->1, 1.5->0
    lead_score=clamp(1.0-s.lead_time_days/max_lead_time,0,1) if max_lead_time else 0
    parts={"price":price_score,"reliability":s.reliability,"quality":s.quality_score,"lead_time":lead_score}
    score=sum(parts[k]*w.get(k,0) for k in parts)
    return {"supplier_id":s.supplier_id,"name":s.name,"score":round(score,6),"components":parts,"weights":w}
def rank_suppliers(suppliers, weights=None, **kw):
    scored=[supplier_score(s,weights,**kw) for s in suppliers]
    return sorted(scored,key=lambda r:r["score"],reverse=True)
def landed_cost(unit_price, qty, freight_per_unit=0.0, duty_rate=0.0, handling_per_unit=0.0):
    require_non_negative("unit_price",unit_price); require_non_negative("qty",qty)
    per=unit_price*(1+duty_rate)+freight_per_unit+handling_per_unit
    return {"per_unit":per,"total":per*qty,"qty":qty}
def compare_landed_cost(suppliers, sku_price, qty, freight=None):
    freight=freight or {}; rows=[]
    for s in suppliers:
        lc=landed_cost(sku_price*s.unit_price_factor,qty,freight.get(s.supplier_id,0))
        rows.append({"supplier_id":s.supplier_id,**lc,"lead_time_days":s.lead_time_days,"reliability":s.reliability})
    return sorted(rows,key=lambda r:r["total"])
def lead_time_risk(s): return round(clamp((1-s.reliability)*0.6+min(s.lead_time_days/60,1)*0.4,0,1),6)
def dual_source_split(primary, secondary, total_qty, primary_share=0.7):
    if not 0<=primary_share<=1: raise ValueError("share in [0,1]")
    p=int(round(total_qty*primary_share))
    return {primary.supplier_id:p, secondary.supplier_id:total_qty-p}
def feasible_suppliers(suppliers, sku, qty):
    return [s for s in suppliers if (not s.skus or sku in s.skus) and qty>=s.min_order_qty and qty<=s.capacity_per_period]
def cheapest_feasible(suppliers, sku, qty, base_price):
    feas=feasible_suppliers(suppliers,sku,qty)
    if not feas: return None
    return min(feas,key=lambda s:base_price*s.unit_price_factor)
