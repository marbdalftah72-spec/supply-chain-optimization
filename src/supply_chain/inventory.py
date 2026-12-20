"""Inventory policy: EOQ, safety stock, reorder point, ABC, costs."""
from __future__ import annotations
import math
from .validation import require_positive, require_non_negative, require_probability
from .utils import z_for_service_level, safe_div

def eoq(annual_demand, order_cost, holding_cost_per_unit_year):
    require_positive("annual_demand", annual_demand); require_positive("order_cost", order_cost)
    require_positive("holding_cost", holding_cost_per_unit_year)
    return math.sqrt(2 * annual_demand * order_cost / holding_cost_per_unit_year)
def eoq_total_cost(annual_demand, order_cost, holding_cost, order_qty=None):
    q = order_qty or eoq(annual_demand, order_cost, holding_cost)
    require_positive("order_qty", q)
    ordering = annual_demand / q * order_cost; holding = q / 2 * holding_cost
    return {"order_qty": q, "ordering_cost": ordering, "holding_cost": holding,
            "total_cost": ordering + holding, "orders_per_year": annual_demand / q,
            "cycle_days": 365 * q / annual_demand}
def safety_stock(demand_std_daily, lead_time_days, service_level=0.95, lead_time_std=0.0, avg_daily_demand=0.0):
    require_non_negative("demand_std_daily", demand_std_daily); require_non_negative("lead_time_days", lead_time_days)
    if not 0 < service_level < 1: raise ValueError("service_level in (0,1)")
    var = lead_time_days * demand_std_daily**2 + (avg_daily_demand**2) * (lead_time_std**2)
    return z_for_service_level(service_level) * math.sqrt(var)
def reorder_point(avg_daily_demand, lead_time_days, safety=0.0):
    require_non_negative("avg_daily_demand", avg_daily_demand); require_non_negative("lead_time_days", lead_time_days)
    return avg_daily_demand * lead_time_days + safety
def max_stock(order_qty, safety=0.0): return order_qty + safety
def average_inventory(order_qty, safety=0.0): return order_qty/2 + safety
def inventory_turns(cogs, avg_inventory_value): return safe_div(cogs, avg_inventory_value)
def days_of_supply(on_hand, avg_daily_demand): return safe_div(on_hand, avg_daily_demand, float("inf") if on_hand else 0)
def fill_rate(demand, fulfilled):
    require_non_negative("demand", demand); require_non_negative("fulfilled", fulfilled)
    return 1.0 if demand == 0 else min(1.0, fulfilled/demand)
def stockout_cost(units_short, penalty_per_unit): return require_non_negative("units_short", units_short)*require_non_negative("penalty", penalty_per_unit)
def abc_classification(items, a_share=0.8, b_share=0.95):
    """items: iterable of (sku, annual_usage_value). Returns {sku: 'A'|'B'|'C'}."""
    require_probability("a_share", a_share); require_probability("b_share", b_share)
    ranked = sorted(items, key=lambda x: x[1], reverse=True); total = sum(v for _, v in ranked)
    out, cum = {}, 0.0
    for sku, v in ranked:
        cum += v; share = safe_div(cum, total)
        out[sku] = "A" if share <= a_share or cum == v else ("B" if share <= b_share else "C")
    return out
def newsvendor_optimal_qty(mean_demand, std_demand, underage_cost, overage_cost):
    require_positive("underage_cost", underage_cost); require_positive("overage_cost", overage_cost)
    crit = underage_cost/(underage_cost+overage_cost)
    return max(0.0, mean_demand + z_for_service_level(crit)*std_demand), crit
def periodic_review_order_up_to(avg_daily, review_days, lead_days, demand_std, service=0.95, on_hand=0, pipeline=0):
    ss = safety_stock(demand_std, review_days+lead_days, service)
    target = avg_daily*(review_days+lead_days)+ss
    return {"order_up_to": target, "safety_stock": ss, "order_qty": max(0.0, target-on_hand-pipeline)}
class InventoryLedger:
    """On-hand ledger with receipts, issues, reservations."""
    def __init__(self): self.on_hand={}; self.reserved={}
    def receive(self, sku, qty):
        require_positive("qty", qty); self.on_hand[sku]=self.on_hand.get(sku,0)+qty; return self.on_hand[sku]
    def issue(self, sku, qty):
        require_positive("qty", qty)
        avail=self.available(sku)
        if qty>avail: raise ValueError(f"insufficient stock for {sku}: {avail} < {qty}")
        self.on_hand[sku]-=qty; return self.on_hand[sku]
    def reserve(self, sku, qty):
        require_positive("qty", qty)
        if qty>self.available(sku): raise ValueError("insufficient available to reserve")
        self.reserved[sku]=self.reserved.get(sku,0)+qty; return self.reserved[sku]
    def release(self, sku, qty):
        self.reserved[sku]=max(0,self.reserved.get(sku,0)-qty); return self.reserved[sku]
    def available(self, sku): return self.on_hand.get(sku,0)-self.reserved.get(sku,0)
    def total_units(self): return sum(self.on_hand.values())
    def valuation(self, prices): return sum(q*prices.get(sku,0) for sku,q in self.on_hand.items())
    def snapshot(self): return {"on_hand":dict(self.on_hand),"reserved":dict(self.reserved)}
