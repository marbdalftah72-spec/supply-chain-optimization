"""Input validation helpers shared by every subsystem."""
from __future__ import annotations
from .exceptions import ValidationError

def require_positive(name, value):
    if value is None or value <= 0: raise ValidationError(f"{name} must be > 0, got {value!r}")
    return value
def require_non_negative(name, value):
    if value is None or value < 0: raise ValidationError(f"{name} must be >= 0, got {value!r}")
    return value
def require_probability(name, value):
    if value is None or not 0 <= value <= 1: raise ValidationError(f"{name} must be in [0,1], got {value!r}")
    return value
def require_non_empty(name, value):
    if not value or (isinstance(value, str) and not value.strip()):
        raise ValidationError(f"{name} must not be empty")
    return value
def require_lat_lon(lat, lon):
    if not -90 <= lat <= 90: raise ValidationError(f"lat out of range: {lat}")
    if not -180 <= lon <= 180: raise ValidationError(f"lon out of range: {lon}")
def validate_product(p):
    require_non_empty("sku", p.sku); require_non_empty("name", p.name)
    require_non_negative("unit_cost", p.unit_cost); require_non_negative("holding_rate", p.holding_rate)
    require_positive("weight_kg", p.weight_kg); return p
def validate_supplier(s):
    require_non_empty("supplier_id", s.supplier_id)
    require_non_negative("lead_time_days", s.lead_time_days)
    require_probability("reliability", s.reliability); require_probability("quality_score", s.quality_score)
    require_positive("min_order_qty", s.min_order_qty); return s
def validate_warehouse(w):
    require_non_empty("warehouse_id", w.warehouse_id); require_positive("capacity_units", w.capacity_units)
    for sku, qty in w.inventory.items(): require_non_negative(f"inventory[{sku}]", qty)
    return w
def validate_order(o):
    require_non_empty("order_id", o.order_id); require_non_empty("sku", o.sku)
    require_positive("quantity", o.quantity); return o
def validate_history(history, min_len=1):
    if history is None or len(history) < min_len:
        raise ValidationError(f"history needs at least {min_len} points")
    for x in history: require_non_negative("history value", x)
    return list(history)
def validate_weights(weights):
    if not weights: raise ValidationError("weights must not be empty")
    for w in weights: require_non_negative("weight", w)
    if sum(weights) <= 0: raise ValidationError("weights must sum to > 0")
    return [w/sum(weights) for w in weights]
