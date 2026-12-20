# Architecture

Layered, dependency-free design. Lower layers never import upper layers.

```
cli.py ─┐
        ├─> api.py (SupplyChainAPI facade / dict dispatch)
examples┘        │
                 ├─ inventory, forecasting, suppliers, routing, warehouse
                 ├─ procurement, production, risk, optimization, simulation
                 ├─ reporting, persistence
                 └─ models, validation, utils, exceptions
```

- **models**: dataclasses (`Product`, `Supplier`, `Warehouse`, `Order`,
  `Shipment`, `Vehicle`, `Location`, `BomLine`) with `to_dict`/`from_dict`.
- **validation / exceptions / utils**: shared guards, typed errors, numeric
  helpers including a normal-quantile approximation for service levels.
- **Domain subsystems**: pure functions where possible (easy to test);
  stateful objects only for the inventory ledger and the API facade.
- **persistence**: atomic JSON store (tmp-file + rename) and SQLite entity store.
- **reporting**: KPI dict, Markdown tables/reports, CSV, JSON.
- **api**: one facade aggregating all subsystems plus `handle(action, **params)`
  dict dispatch resembling a JSON API router.
- **cli**: argparse front-end; every command prints JSON (except `report`).

No network, no third-party packages: Python 3.9+ stdlib only.
