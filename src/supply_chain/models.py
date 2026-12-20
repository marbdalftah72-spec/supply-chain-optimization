"""Domain models as dataclasses with dict (de)serialisation."""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional

@dataclass
class Location:
    name: str; lat: float; lon: float
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**d)

@dataclass
class Product:
    sku: str; name: str; unit_cost: float; holding_rate: float = 0.25
    weight_kg: float = 1.0; volume_m3: float = 0.01
    shelf_life_days: Optional[int] = None; category: str = "general"
    @property
    def holding_cost_per_unit_year(self): return self.unit_cost * self.holding_rate
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**d)

@dataclass
class Supplier:
    supplier_id: str; name: str; lead_time_days: float; reliability: float = 0.9
    quality_score: float = 0.9; unit_price_factor: float = 1.0
    min_order_qty: int = 1; capacity_per_period: int = 10**9
    location: Optional[Location] = None; skus: List[str] = field(default_factory=list)
    def to_dict(self):
        d = asdict(self); return d
    @classmethod
    def from_dict(cls, d):
        d = dict(d)
        if d.get("location"): d["location"] = Location.from_dict(d["location"])
        return cls(**d)

@dataclass
class Warehouse:
    warehouse_id: str; name: str; capacity_units: int
    location: Optional[Location] = None; fixed_cost: float = 0.0
    handling_cost_per_unit: float = 0.0; inventory: Dict[str, int] = field(default_factory=dict)
    @property
    def used_units(self): return sum(self.inventory.values())
    @property
    def free_units(self): return self.capacity_units - self.used_units
    @property
    def utilization(self): return self.used_units / self.capacity_units if self.capacity_units else 0.0
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d):
        d = dict(d)
        if d.get("location"): d["location"] = Location.from_dict(d["location"])
        return cls(**d)

@dataclass
class Order:
    order_id: str; sku: str; quantity: int; due_day: int = 0
    customer: str = ""; priority: int = 1; unit_price: float = 0.0
    @property
    def value(self): return self.quantity * self.unit_price
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**d)

@dataclass
class Shipment:
    shipment_id: str; origin: str; destination: str; sku: str; quantity: int
    ship_day: int = 0; transit_days: float = 1.0; cost: float = 0.0; status: str = "planned"
    @property
    def arrival_day(self): return self.ship_day + self.transit_days
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**d)

@dataclass
class Vehicle:
    vehicle_id: str; capacity_units: int; cost_per_km: float = 1.0
    speed_kmh: float = 60.0; fixed_cost: float = 0.0
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**d)

@dataclass
class BomLine:
    parent_sku: str; component_sku: str; qty_per: float; scrap_rate: float = 0.0
    @property
    def effective_qty(self): return self.qty_per * (1 + self.scrap_rate)
    def to_dict(self): return asdict(self)
    @classmethod
    def from_dict(cls, d): return cls(**d)
