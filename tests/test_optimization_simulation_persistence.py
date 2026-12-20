import os, tempfile, unittest
from supply_chain import optimization as opt, simulation as sim, reporting
from supply_chain.persistence import JsonStore, SqliteStore
from supply_chain.exceptions import InfeasibleError

class TestOptimization(unittest.TestCase):
    def test_transportation(self):
        r=opt.greedy_min_cost_allocation({"S1":100,"S2":100},{"D1":80,"D2":80},
            {("S1","D1"):1,("S1","D2"):5,("S2","D1"):4,("S2","D2"):2})
        self.assertTrue(r["feasible"]); self.assertEqual(r["total_cost"],80*1+80*2)
    def test_transportation_unmet(self):
        r=opt.greedy_min_cost_allocation({"S1":10},{"D1":50},{("S1","D1"):1})
        self.assertFalse(r["feasible"]); self.assertEqual(r["unmet_demand"],{"D1":40})
    def test_knapsack(self):
        r=opt.knapsack([("a",10,60),("b",20,100),("c",30,120)],50)
        self.assertEqual(r["value"],220); self.assertEqual(r["chosen"],["b","c"])
    def test_fractional_knapsack(self):
        r=opt.fractional_knapsack([("a",10,60),("b",20,100)],15)
        self.assertAlmostEqual(r["value"],85)
    def test_allocate_budget(self):
        r=opt.allocate_budget([{"id":"x","cost":60,"benefit":120},{"id":"y","cost":60,"benefit":60}],100)
        self.assertEqual(r["chosen"],["x"]); self.assertEqual(r["remaining"],40)
    def test_multi_period(self):
        r=opt.multi_period_production([50,50],60,0.1)
        self.assertEqual(len(r["plan"]),2)
        with self.assertRaises(InfeasibleError): opt.multi_period_production([100],60,0.1)
    def test_service_level_stock(self):
        r=opt.service_level_stock(100,20,0.95); self.assertGreater(r["stock"],100)

class TestSimulation(unittest.TestCase):
    def test_demand_seeded_reproducible(self):
        self.assertEqual(sim.simulate_demand(10,20,5,seed=3),sim.simulate_demand(10,20,5,seed=3))
    def test_demand_non_negative(self):
        self.assertTrue(all(d>=0 for d in sim.simulate_demand(100,5,20,seed=1)))
    def test_policy_perfect_stock(self):
        r=sim.simulate_policy([10]*10,initial_stock=1000,reorder_point_value=0,order_qty=100,lead_days=2)
        self.assertEqual(r["fill_rate"],1.0); self.assertEqual(r["stockout_days"],0)
    def test_policy_stockouts(self):
        r=sim.simulate_policy([50]*10,initial_stock=10,reorder_point_value=10,order_qty=10,lead_days=5)
        self.assertLess(r["fill_rate"],1.0); self.assertGreater(r["units_short"],0)
    def test_compare_policies_sorted(self):
        demands=sim.simulate_demand(60,20,5,seed=2)
        pols=[{"name":"lean","initial_stock":50,"reorder_point_value":50,"order_qty":100,"lead_days":7},
              {"name":"safe","initial_stock":400,"reorder_point_value":300,"order_qty":400,"lead_days":7}]
        r=sim.compare_policies(demands,pols)
        self.assertLessEqual(r[0]["total_cost"],r[1]["total_cost"])
    def test_monte_carlo_service(self):
        hi=sim.monte_carlo_service(10,2,3,stock=100,trials=200)
        lo=sim.monte_carlo_service(10,2,3,stock=5,trials=200)
        self.assertGreater(hi,lo); self.assertEqual(hi,1.0)

class TestPersistenceReporting(unittest.TestCase):
    def test_json_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"sub","state.json"); store=JsonStore(path)
            store.save({"a":[1,2]}); self.assertTrue(store.exists()); self.assertEqual(store.load(),{"a":[1,2]})
    def test_json_missing_default(self):
        self.assertEqual(JsonStore("/nonexistent-dir-xyz/state.json").load(),{})
    def test_sqlite_crud(self):
        db=SqliteStore(); db.put("product","SKU-1",{"name":"Widget"})
        self.assertEqual(db.get("product","SKU-1")["name"],"Widget")
        self.assertEqual(db.count("product"),1); self.assertEqual(len(db.list_kind("product")),1)
        self.assertTrue(db.delete("product","SKU-1")); self.assertIsNone(db.get("product","SKU-1")); db.close()
    def test_markdown_and_csv(self):
        rows=[{"a":1,"b":2},{"a":3,"b":4}]
        self.assertIn("| a | b |",reporting.to_markdown_table(rows))
        self.assertIn("a,b",reporting.to_csv(rows))
    def test_cost_breakdown_shares(self):
        r=reporting.cost_breakdown(100,100,200)
        self.assertEqual(r["total"],400); self.assertAlmostEqual(sum(r["shares"].values()),1.0)
if __name__=="__main__": unittest.main()
