# Supply Chain Optimization Platform

A runnable, dependency-free Python platform for supply-chain planning:
inventory policy, demand forecasting, supplier scoring, vehicle routing,
warehouse allocation, procurement, production/MRP planning, risk analysis,
cost optimization, discrete-event style simulation, persistence, reporting,
a programmatic API facade, and a command-line interface.

Python standard library only. No external services, no network.

## Features

- **Inventory**: EOQ, reorder point, safety stock, ABC classification, fill rate,
  inventory turns, holding / ordering / shortage cost.
- **Forecasting**: simple & weighted moving average, exponential smoothing,
  Holt trend, seasonal-naive, MAE / RMSE / MAPE evaluation.
- **Suppliers**: weighted multi-criteria scoring, ranking, lead-time risk,
  landed-cost comparison.
- **Routing**: haversine distance, nearest-neighbour TSP, 2-opt improvement,
  Clarke-Wright style savings, route cost / duration, capacity checks.
- **Warehouse**: capacity allocation, slotting by velocity, utilization,
  nearest-warehouse assignment.
- **Procurement**: lot-for-lot, fixed-order-quantity, period-order-quantity,
  purchase-plan generation with budgets.
- **Production / MRP**: bill-of-materials explosion, net requirements,
  capacity load, schedule feasibility.
- **Risk**: supplier / lane / inventory risk scores, disruption impact,
  mitigation ranking.
- **Optimization**: greedy min-cost allocation, 0/1 knapsack (DP),
  transportation heuristic, service-level constrained stocking.
- **Simulation**: seeded demand simulation, stockout counting, policy comparison.
- **Persistence**: JSON document store and SQLite store (stdlib `sqlite3`).
- **Reporting**: KPI dashboard data, Markdown / CSV / JSON reports.
- **Interfaces**: `SupplyChainAPI` facade and a CLI.

## Quick start

```bash
cd project33-supply-chain-optimization
PYTHONPATH=src python3 -m supply_chain.cli --help
PYTHONPATH=src python3 -m supply_chain.cli demo
PYTHONPATH=src python3 -m supply_chain.cli eoq --demand 12000 --order-cost 75 --holding-cost 2.5
PYTHONPATH=src python3 -m supply_chain.cli forecast --history 10,12,14,13,15 --method sma --window 3
PYTHONPATH=src python3 -m supply_chain.cli route --stops "0,0;1,2;3,1;2,4"
PYTHONPATH=src python3 examples/demo.py
```

## Python API

```python
from supply_chain import SupplyChainAPI
api = SupplyChainAPI()
api.add_product("SKU-1", "Widget", unit_cost=10, holding_rate=0.25)
api.add_supplier("SUP-1", "Acme Components", lead_time_days=7, reliability=0.95)
print(api.eoq("SKU-1", annual_demand=12000, order_cost=75))
print(api.kpi_report())
```

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Layout

```
src/supply_chain/   18 modules: models, validation, inventory, forecasting,
                    suppliers, routing, warehouse, procurement, production,
                    risk, optimization, simulation, persistence, reporting,
                    api, cli, utils, exceptions
tests/              unittest suite (50+ tests)
docs/               architecture, API reference, user guide, algorithms
examples/demo.py    end-to-end runnable demo
```

## Author

Ammar, AI Engineer.

## License

MIT — see `LICENSE`.


## 📸 Project Snapshot

![Supply Chain Optimization project cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Supply%20Chain%20Optimization&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Supply Chain Optimization repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=supply-chain-optimization&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
