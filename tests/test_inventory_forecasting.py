import math, unittest
from supply_chain import inventory as inv, forecasting as fc
from supply_chain.utils import z_for_service_level, percentile
from supply_chain.exceptions import ValidationError

class TestInventory(unittest.TestCase):
    def test_eoq_known(self): self.assertAlmostEqual(inv.eoq(12000,75,2.5), math.sqrt(720000))
    def test_eoq_cost_balanced(self):
        r=inv.eoq_total_cost(12000,75,2.5); self.assertAlmostEqual(r["ordering_cost"],r["holding_cost"],places=6)
    def test_eoq_invalid(self):
        with self.assertRaises(Exception): inv.eoq(0,75,2.5)
    def test_safety_stock_increases_with_service(self):
        self.assertLess(inv.safety_stock(5,7,0.90), inv.safety_stock(5,7,0.99))
    def test_safety_stock_zero_std(self): self.assertEqual(inv.safety_stock(0,7,0.95),0)
    def test_reorder_point(self): self.assertEqual(inv.reorder_point(20,7,30),170)
    def test_fill_rate(self): self.assertEqual(inv.fill_rate(100,80),0.8); self.assertEqual(inv.fill_rate(0,0),1.0)
    def test_turns_and_days(self):
        self.assertEqual(inv.inventory_turns(1000,250),4); self.assertEqual(inv.days_of_supply(100,20),5)
    def test_abc(self):
        r=inv.abc_classification([("A",800),("B",150),("C",50)])
        self.assertEqual(r["A"],"A"); self.assertEqual(r["C"],"C")
    def test_newsvendor(self):
        q,crit=inv.newsvendor_optimal_qty(100,20,9,1); self.assertAlmostEqual(crit,0.9); self.assertGreater(q,100)
    def test_periodic_review(self):
        r=inv.periodic_review_order_up_to(20,7,7,5,0.95,on_hand=100)
        self.assertGreater(r["order_up_to"],280); self.assertAlmostEqual(r["order_qty"],r["order_up_to"]-100)
    def test_ledger(self):
        led=inv.InventoryLedger(); led.receive("X",100); led.reserve("X",30)
        self.assertEqual(led.available("X"),70); led.issue("X",70)
        with self.assertRaises(ValueError): led.issue("X",1)
        self.assertEqual(led.valuation({"X":2}),60)
    def test_z_values(self):
        self.assertAlmostEqual(z_for_service_level(0.95),1.6449,places=3)
        self.assertAlmostEqual(z_for_service_level(0.5),0.0,places=6)
    def test_percentile(self): self.assertEqual(percentile([1,2,3,4],50),2.5)

class TestForecasting(unittest.TestCase):
    def test_sma(self): self.assertEqual(fc.simple_moving_average([10,20,30],3),[20.0])
    def test_wma(self): self.assertAlmostEqual(fc.weighted_moving_average([10,20],[1,3])[0],17.5)
    def test_es_constant(self): self.assertEqual(fc.exponential_smoothing([5,5,5],0.3),[5.0])
    def test_holt_trend_up(self): self.assertGreater(fc.holt_trend([10,12,14,16],horizon=1)[0],16)
    def test_seasonal(self): self.assertEqual(fc.seasonal_naive([1,2,3,4,5,6,7],7,3),[1,2,3])
    def test_linear_trend(self): self.assertAlmostEqual(fc.linear_trend_forecast([2,4,6,8])[0],10.0)
    def test_forecast_dispatch_and_bad_method(self):
        self.assertEqual(len(fc.forecast([1,2,3],"sma",horizon=2)),2)
        with self.assertRaises(ValidationError): fc.forecast([1,2,3],"nope")
    def test_metrics(self):
        self.assertEqual(fc.mae([10,10],[12,8]),2); self.assertAlmostEqual(fc.rmse([10],[13]),3)
        self.assertAlmostEqual(fc.mape([100],[110]),10); self.assertEqual(fc.bias([10],[12]),2)
    def test_backtest(self):
        r=fc.backtest([10,11,12,13,14,15],"trend",holdout=2)
        self.assertEqual(r["actual"],[14,15]); self.assertLess(r["mae"],1)
    def test_best_method(self): self.assertIn(fc.best_method([10,12,14,16,18,20],2)["method"],
                                               ["sma","es","holt","trend","seasonal"])
if __name__=="__main__": unittest.main()
