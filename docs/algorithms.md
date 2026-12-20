# Algorithms

- **EOQ**: `sqrt(2·D·S/H)`; total cost = ordering + holding, equal at optimum.
- **Safety stock**: `z(service)·sqrt(L·σd² + d̄²·σL²)` with Acklam's rational
  approximation of the normal quantile.
- **ABC**: rank by annual usage value; A ≤ 80% cumulative, B ≤ 95%, else C.
- **Newsvendor**: critical fractile `Cu/(Cu+Co)` mapped through the quantile.
- **Forecasting**: SMA/WMA, exponential smoothing, Holt linear trend,
  seasonal-naive, OLS linear trend; MAE/RMSE/MAPE/bias; holdout backtesting.
- **Supplier scoring**: normalized weighted sum of price, reliability,
  quality, lead-time components.
- **Routing**: haversine/Euclidean distances, nearest-neighbour construction,
  2-opt improvement, brute-force optimum for ≤10 stops, Clarke-Wright
  savings list, first-fit-decreasing vehicle packing.
- **Lot sizing**: lot-for-lot, fixed order quantity, period order quantity,
  minimum-order/pack-size rounding.
- **MRP**: recursive BOM explosion with scrap and cycle detection, netting
  against on-hand/pipeline/safety, lot-size rounding; EDD job scheduling.
- **Optimization**: greedy min-cost transportation allocation, exact 0/1
  knapsack DP, fractional knapsack, benefit/cost budget allocation,
  produce-ahead multi-period planning.
- **Risk**: lead-time/reliability score, Herfindahl concentration, lane risk,
  disruption shortfall, mitigation benefit-per-cost ranking.
- **Simulation**: seeded Gaussian demand, reorder-point policy simulation
  (fill rate, stockouts, holding/shortage/ordering cost), Monte-Carlo
  service-level estimation.
