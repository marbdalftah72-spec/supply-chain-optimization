"""Warehouse allocation, slotting and assignment."""
from __future__ import annotations
from .exceptions import CapacityError, ValidationError
from .routing import haversine_km, euclidean
from .validation import require_positive

def allocate(warehouse, sku, qty):
    require_positive("qty",qty)
    if qty>warehouse.free_units: raise CapacityError(f"{warehouse.warehouse_id} free {warehouse.free_units} < {qty}")
    warehouse.inventory[sku]=warehouse.inventory.get(sku,0)+qty; return warehouse.inventory[sku]
def deallocate(warehouse, sku, qty):
    cur=warehouse.inventory.get(sku,0)
    if qty>cur: raise ValidationError("cannot remove more than stored")
    warehouse.inventory[sku]=cur-qty
    if warehouse.inventory[sku]==0: del warehouse.inventory[sku]
    return warehouse.inventory.get(sku,0)
def utilization_report(warehouses):
    return [{"warehouse_id":w.warehouse_id,"used":w.used_units,"capacity":w.capacity_units,
             "free":w.free_units,"utilization":round(w.utilization,4)} for w in warehouses]
def nearest_warehouse(warehouses, point, metric=euclidean, require_stock_sku=None, qty=0):
    cands=[w for w in warehouses if w.location and (require_stock_sku is None or w.inventory.get(require_stock_sku,0)>=qty)]
    if not cands: return None
    return min(cands,key=lambda w:metric((w.location.lat,w.location.lon),point))
def assign_orders_greedy(warehouses, orders):
    """Assign each order to a warehouse holding stock; mutates a stock copy, not inputs."""
    stock={w.warehouse_id:dict(w.inventory) for w in warehouses}; assignments=[]; unfilled=[]
    for o in sorted(orders,key=lambda x:(-x.priority,x.due_day)):
        placed=False
        for wid in sorted(stock,key=lambda k:-stock[k].get(o.sku,0)):
            if stock[wid].get(o.sku,0)>=o.quantity:
                stock[wid][o.sku]-=o.quantity; assignments.append({"order_id":o.order_id,"warehouse_id":wid,"sku":o.sku,"quantity":o.quantity}); placed=True; break
        if not placed: unfilled.append(o.order_id)
    return {"assignments":assignments,"unfilled":unfilled,"remaining_stock":stock}
def slotting_by_velocity(sku_velocity, zones):
    """Fast movers to nearest zones. zones: list of (zone_id, capacity, distance)."""
    ranked=sorted(sku_velocity.items(),key=lambda x:x[1],reverse=True)
    zone_list=sorted(zones,key=lambda z:z[2]); out={}; zi=0; used=0
    for sku,vel in ranked:
        while zi<len(zone_list) and used>=zone_list[zi][1]: zi+=1; used=0
        if zi>=len(zone_list): out[sku]=None
        else: out[sku]=zone_list[zi][0]; used+=1
    return out
def rebalance_suggestions(warehouses, target_utilization=0.8):
    out=[]
    for w in warehouses:
        if w.utilization>target_utilization:
            excess=int(w.used_units-target_utilization*w.capacity_units)
            out.append({"warehouse_id":w.warehouse_id,"move_out_units":excess,"utilization":round(w.utilization,4)})
    return out
def storage_cost(warehouse, days=30):
    return warehouse.fixed_cost*days/30 + warehouse.used_units*warehouse.handling_cost_per_unit
