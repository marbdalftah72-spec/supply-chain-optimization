"""End-to-end demo: PYTHONPATH=src python3 examples/demo.py"""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from supply_chain import demo_api
from supply_chain import forecasting, simulation

def main():
    api = demo_api()
    print(api.markdown_report())
    print("EOQ SKU-1:", json.dumps(api.eoq("SKU-1", 12000, 75), indent=2))
    print("Reorder policy:", api.reorder_policy("SKU-1", 33, 8, 7, service=0.95))
    history = [30, 34, 31, 38, 42, 39, 45, 48]
    print("Best forecast method:", forecasting.best_method(history, holdout=2)["method"])
    print("Forecast next 3:", api.forecast(history, "holt", horizon=3))
    print("Purchase plan:", json.dumps(api.purchase_plan({"SKU-1": 1000, "SKU-2": 300}, budget=20000), indent=2))
    print("MRP for 100x SKU-1:", api.mrp({"SKU-1": 100}, on_hand={"COMP-1": 50}))
    print("Route:", api.plan_route([(0, 0), (1, 2), (3, 1), (2, 4), (5, 3)]))
    demands = simulation.simulate_demand(90, 33, 8, seed=1)
    print("Policy simulation:", api.simulate_policy(demands, initial_stock=400,
          reorder_point_value=280, order_qty=600, lead_days=7))
    print("Risk register:", api.risk_register())

if __name__ == "__main__":
    main()
