"""Procurement lot-sizing and purchase planning."""
from __future__ import annotations
import math
from .exceptions import ValidationError
from .validation import require_non_negative

def lot_for_lot(net_requirements): return list(net_requirements)
def fixed_order_quantity(net_requirements, fixed_qty):
    if fixed_qty<=0: raise ValidationError("fixed_qty > 0")
    out=[]; carry=0
    for req in net_requirements:
        need=req-carry
        if need<=0: out.append(0); carry-=req
        else:
            lots=math.ceil(need/fixed_qty); out.append(lots*fixed_qty); carry=lots*fixed_qty-need
    return out
def period_order_quantity(net_requirements, periods=2):
    if periods<=0: raise ValidationError("periods > 0")
    out=[0]*len(net_requirements)
    for i in range(0,len(net_requirements),periods): out[i]=sum(net_requirements[i:i+periods])
    return out
def min_order_adjust(qty, min_order_qty, pack_size=1):
    if qty<=0: return 0
    q=max(qty,min_order_qty)
    return math.ceil(q/pack_size)*pack_size
def purchase_plan(requirements, suppliers_by_sku, base_prices, budget=None):
    """requirements: {sku: qty}. Picks cheapest feasible supplier per SKU."""
    from .suppliers import cheapest_feasible
    lines=[]; total=0.0
    for sku,qty in sorted(requirements.items()):
        if qty<=0: continue
        sup=cheapest_feasible(suppliers_by_sku.get(sku,[]),sku,qty,base_prices.get(sku,0))
        if sup is None:
            lines.append({"sku":sku,"quantity":qty,"supplier_id":None,"status":"no_feasible_supplier","line_cost":0.0}); continue
        order_qty=min_order_adjust(qty,sup.min_order_qty)
        unit=base_prices.get(sku,0)*sup.unit_price_factor; cost=unit*order_qty; total+=cost
        lines.append({"sku":sku,"quantity":order_qty,"supplier_id":sup.supplier_id,"unit_price":unit,
                      "line_cost":cost,"lead_time_days":sup.lead_time_days,"status":"planned"})
    return {"lines":lines,"total_cost":total,"budget":budget,
            "within_budget":(budget is None or total<=budget),
            "over_by":max(0.0,total-budget) if budget is not None else 0.0}
def reorder_schedule(on_hand, daily_demand, lead_days, order_qty, horizon_days=90):
    """Simulate reorder-point ordering; returns order events."""
    if daily_demand<=0: return []
    rop=daily_demand*lead_days; stock=on_hand; pipeline=[]; events=[]
    for day in range(horizon_days):
        arrivals=sum(q for d,q in pipeline if d==day); stock+=arrivals
        pipeline=[(d,q) for d,q in pipeline if d!=day]
        stock-=daily_demand
        if stock+sum(q for _,q in pipeline)<=rop:
            events.append({"day":day,"quantity":order_qty,"stock_at_order":stock})
            pipeline.append((day+int(math.ceil(lead_days)),order_qty))
    return events
def total_cost_of_ownership(unit_price,qty,freight=0,quality_failure_rate=0,failure_cost=0,holding=0):
    return qty*unit_price+freight+qty*quality_failure_rate*failure_cost+holding
