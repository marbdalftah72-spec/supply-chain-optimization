"""API-like facade aggregating every subsystem behind one object."""
from __future__ import annotations
from .models import Product, Supplier, Warehouse, Order, Location, BomLine
from .validation import validate_product, validate_supplier, validate_warehouse, validate_order
from .exceptions import NotFoundError, ValidationError
from . import inventory, forecasting, suppliers as sup_mod, routing, warehouse as wh_mod
from . import procurement, production, risk, optimization, simulation, reporting
from .persistence import JsonStore

class SupplyChainAPI:
    def __init__(self):
        self.products={}; self.suppliers={}; self.warehouses={}; self.orders={}; self.bom=[]
    # --- registration ---
    def add_product(self, sku, name, unit_cost, **kw):
        p=validate_product(Product(sku,name,unit_cost,**kw)); self.products[sku]=p; return p.to_dict()
    def add_supplier(self, supplier_id, name, lead_time_days, **kw):
        if isinstance(kw.get("location"),dict): kw["location"]=Location(**kw["location"])
        s=validate_supplier(Supplier(supplier_id,name,lead_time_days,**kw)); self.suppliers[supplier_id]=s; return s.to_dict()
    def add_warehouse(self, warehouse_id, name, capacity_units, **kw):
        if isinstance(kw.get("location"),dict): kw["location"]=Location(**kw["location"])
        w=validate_warehouse(Warehouse(warehouse_id,name,capacity_units,**kw)); self.warehouses[warehouse_id]=w; return w.to_dict()
    def add_order(self, order_id, sku, quantity, **kw):
        o=validate_order(Order(order_id,sku,quantity,**kw)); self.orders[order_id]=o; return o.to_dict()
    def add_bom_line(self, parent_sku, component_sku, qty_per, scrap_rate=0.0):
        line=BomLine(parent_sku,component_sku,qty_per,scrap_rate); self.bom.append(line); return line.to_dict()
    def _product(self, sku):
        if sku not in self.products: raise NotFoundError(f"product {sku}")
        return self.products[sku]
    # --- inventory / forecasting ---
    def eoq(self, sku, annual_demand, order_cost):
        p=self._product(sku); return inventory.eoq_total_cost(annual_demand,order_cost,p.holding_cost_per_unit_year)
    def reorder_policy(self, sku, avg_daily_demand, demand_std, lead_days, service=0.95, order_cost=75, annual_demand=None):
        p=self._product(sku); annual=annual_demand or avg_daily_demand*365
        ss=inventory.safety_stock(demand_std,lead_days,service,avg_daily_demand=avg_daily_demand)
        return {"sku":sku,"eoq":inventory.eoq(annual,order_cost,p.holding_cost_per_unit_year),
                "safety_stock":ss,"reorder_point":inventory.reorder_point(avg_daily_demand,lead_days,ss)}
    def forecast(self, history, method="sma", horizon=1, **kw):
        return {"method":method,"forecast":forecasting.forecast(history,method,horizon,**kw)}
    def forecast_backtest(self, history, method="sma", holdout=3, **kw):
        return forecasting.backtest(history,method,holdout,**kw)
    # --- suppliers / procurement ---
    def rank_suppliers(self, weights=None): return sup_mod.rank_suppliers(list(self.suppliers.values()),weights)
    def purchase_plan(self, requirements, budget=None):
        by_sku={}
        for sku in requirements:
            by_sku[sku]=[s for s in self.suppliers.values() if not s.skus or sku in s.skus]
        prices={sku:self._product(sku).unit_cost for sku in requirements}
        return procurement.purchase_plan(requirements,by_sku,prices,budget)
    # --- warehouse / routing ---
    def stock_warehouse(self, warehouse_id, sku, qty):
        if warehouse_id not in self.warehouses: raise NotFoundError(warehouse_id)
        return wh_mod.allocate(self.warehouses[warehouse_id],sku,qty)
    def assign_orders(self):
        return wh_mod.assign_orders_greedy(list(self.warehouses.values()),list(self.orders.values()))
    def plan_route(self, points, **kw): return routing.plan_route(points,**kw)
    # --- production / risk / optimization / simulation ---
    def mrp(self, demand, **kw): return production.mrp_plan(self.bom,demand,**kw)
    def risk_register(self): return risk.risk_register(list(self.suppliers.values()),list(self.warehouses.values()))
    def allocate_transport(self, supplies, demands, costs):
        return optimization.greedy_min_cost_allocation(supplies,demands,costs)
    def simulate_policy(self, demands, **kw): return simulation.simulate_policy(demands,**kw)
    # --- reporting / persistence ---
    def kpi_report(self):
        return reporting.kpi_dashboard(self.products,list(self.warehouses.values()),
                                       list(self.orders.values()),list(self.suppliers.values()))
    def markdown_report(self, title="Supply Chain Report"):
        return reporting.markdown_report(title,self.kpi_report(),
            {"Suppliers ranked":self.rank_suppliers(),"Warehouses":wh_mod.utilization_report(list(self.warehouses.values()))})
    def export_state(self):
        return {"products":{k:v.to_dict() for k,v in self.products.items()},
                "suppliers":{k:v.to_dict() for k,v in self.suppliers.items()},
                "warehouses":{k:v.to_dict() for k,v in self.warehouses.items()},
                "orders":{k:v.to_dict() for k,v in self.orders.items()},
                "bom":[b.to_dict() for b in self.bom]}
    def import_state(self, state):
        self.products={k:Product.from_dict(v) for k,v in state.get("products",{}).items()}
        self.suppliers={k:Supplier.from_dict(v) for k,v in state.get("suppliers",{}).items()}
        self.warehouses={k:Warehouse.from_dict(v) for k,v in state.get("warehouses",{}).items()}
        self.orders={k:Order.from_dict(v) for k,v in state.get("orders",{}).items()}
        self.bom=[BomLine.from_dict(b) for b in state.get("bom",[])]
        return self.kpi_report()
    def save(self, path): JsonStore(path).save(self.export_state()); return path
    def load(self, path): return self.import_state(JsonStore(path).load())
    def handle(self, action, **params):
        """Dict-style dispatch, like a JSON API endpoint router."""
        routes={"add_product":self.add_product,"add_supplier":self.add_supplier,
                "add_warehouse":self.add_warehouse,"add_order":self.add_order,
                "eoq":self.eoq,"forecast":self.forecast,"rank_suppliers":self.rank_suppliers,
                "purchase_plan":self.purchase_plan,"kpi_report":self.kpi_report,
                "risk_register":self.risk_register,"assign_orders":self.assign_orders}
        if action not in routes: raise ValidationError(f"unknown action {action}; choose {sorted(routes)}")
        return routes[action](**params)

def demo_api():
    api=SupplyChainAPI()
    api.add_product("SKU-1","Widget",10.0); api.add_product("SKU-2","Gadget",25.0)
    api.add_product("COMP-1","Circuit board",6.0)
    api.add_supplier("SUP-1","Acme Components",7,reliability=0.96,quality_score=0.94,unit_price_factor=1.0,skus=["SKU-1","COMP-1"])
    api.add_supplier("SUP-2","Global Parts",14,reliability=0.90,quality_score=0.88,unit_price_factor=0.85,skus=["SKU-1","SKU-2"])
    api.add_warehouse("WH-1","Central DC",10000,location={"name":"Central","lat":30.0,"lon":31.0})
    api.stock_warehouse("WH-1","SKU-1",500); api.stock_warehouse("WH-1","SKU-2",200)
    api.add_order("ORD-1","SKU-1",120,due_day=3,unit_price=18)
    api.add_bom_line("SKU-1","COMP-1",2)
    return api
