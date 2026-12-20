# User Guide

1. **Model your network** — register products, suppliers, warehouses, orders
   and BOM lines through `SupplyChainAPI` (or start from `demo_api()`).
2. **Set inventory policy** — `reorder_policy(...)` combines EOQ, safety stock
   at a target service level, and the reorder point.
3. **Forecast demand** — compare methods with `forecast_backtest`, pick the
   lowest-RMSE method (`forecasting.best_method`), forecast the horizon.
4. **Choose suppliers** — `rank_suppliers()` for balanced scoring, or
   `purchase_plan()` for cheapest-feasible sourcing within a budget.
5. **Plan production** — `mrp(demand, on_hand=...)` explodes the BOM (with
   scrap) into net requirements and lot-sized planned orders.
6. **Route deliveries** — `plan_route(points)` returns an improved tour with
   distance, cost and duration; `split_by_capacity` packs vehicles.
7. **Check risk & simulate** — `risk_register()`, disruption impact, and
   seeded policy simulation before committing to a policy.
8. **Report & persist** — `kpi_report()`, `markdown_report()`, `save(path)`.

All quantities are plain numbers; units are documented per function
(days, km, units, currency units). Invalid inputs raise `ValidationError`.
