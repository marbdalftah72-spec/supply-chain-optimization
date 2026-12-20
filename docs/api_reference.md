# API Reference

## SupplyChainAPI

| Method | Purpose |
|---|---|
| `add_product(sku, name, unit_cost, **kw)` | register product |
| `add_supplier(id, name, lead_time_days, **kw)` | register supplier |
| `add_warehouse(id, name, capacity_units, **kw)` | register warehouse |
| `add_order(id, sku, quantity, **kw)` | register order |
| `add_bom_line(parent, component, qty_per)` | BOM entry |
| `eoq(sku, annual_demand, order_cost)` | EOQ + cost breakdown |
| `reorder_policy(sku, avg_daily, std, lead_days, service)` | EOQ, safety stock, ROP |
| `forecast(history, method, horizon)` | sma/wma/es/holt/seasonal/trend |
| `forecast_backtest(history, method, holdout)` | MAE/RMSE/MAPE/bias |
| `rank_suppliers(weights=None)` | weighted multi-criteria ranking |
| `purchase_plan(requirements, budget=None)` | cheapest feasible supplier per SKU |
| `stock_warehouse(id, sku, qty)` / `assign_orders()` | stocking / greedy assignment |
| `plan_route(points, **kw)` | NN + 2-opt route, distance, cost, duration |
| `mrp(demand, on_hand=..., pipeline=...)` | gross/net/planned orders |
| `risk_register()` | supplier + warehouse risk rows |
| `allocate_transport(supplies, demands, costs)` | min-cost greedy allocation |
| `simulate_policy(demands, **kw)` | fill rate, stockouts, total cost |
| `kpi_report()` / `markdown_report()` | KPI dict / Markdown document |
| `export_state()` / `import_state(state)` / `save(path)` / `load(path)` | persistence |
| `handle(action, **params)` | dict-style dispatch over the above |

## CLI

```
supply-chain demo | report | suppliers
supply-chain eoq --demand 12000 --order-cost 75 --holding-cost 2.5
supply-chain forecast --history 10,12,14,13,15 --method holt --horizon 3
supply-chain route --stops "0,0;1,2;3,1;2,4" --cost-per-km 1.2
supply-chain safety-stock --std 4 --lead-days 7 --service 0.95 --avg-daily 20
supply-chain simulate --days 90 --mean 20 --std 5 --seed 42
```
