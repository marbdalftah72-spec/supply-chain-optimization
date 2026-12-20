import unittest
from supply_chain.models import Supplier, BomLine
from supply_chain import procurement as proc, production as prod, risk
from supply_chain.exceptions import ValidationError

class TestProcurement(unittest.TestCase):
    def test_lot_for_lot(self): self.assertEqual(proc.lot_for_lot([5,0,7]),[5,0,7])
    def test_fixed_order_quantity(self): self.assertEqual(proc.fixed_order_quantity([30,30],50),[50,50])
    def test_period_order_quantity(self): self.assertEqual(proc.period_order_quantity([10,20,30,40],2),[30,0,70,0])
    def test_min_order_adjust(self):
        self.assertEqual(proc.min_order_adjust(10,50),50); self.assertEqual(proc.min_order_adjust(53,50,10),60)
        self.assertEqual(proc.min_order_adjust(0,50),0)
    def test_purchase_plan_budget(self):
        s=Supplier("S1","One",5,unit_price_factor=1.0,skus=["X"])
        plan=proc.purchase_plan({"X":100},{"X":[s]},{"X":10},budget=500)
        self.assertEqual(plan["total_cost"],1000); self.assertFalse(plan["within_budget"])
        self.assertEqual(plan["over_by"],500)
    def test_purchase_plan_no_supplier(self):
        plan=proc.purchase_plan({"X":10},{"X":[]},{"X":10})
        self.assertEqual(plan["lines"][0]["status"],"no_feasible_supplier")
    def test_reorder_schedule(self):
        events=proc.reorder_schedule(on_hand=100,daily_demand=10,lead_days=3,order_qty=200,horizon_days=30)
        self.assertTrue(events); self.assertEqual(events[0]["quantity"],200)
    def test_tco(self): self.assertEqual(proc.total_cost_of_ownership(10,100,freight=50),1050)

class TestProduction(unittest.TestCase):
    BOM=[BomLine("A","B",2),BomLine("B","C",3,scrap_rate=0.1)]
    def test_explode(self):
        r=prod.explode_bom(self.BOM,"A",10)
        self.assertEqual(r["B"],20); self.assertAlmostEqual(r["C"],66)
    def test_explode_cycle(self):
        with self.assertRaises(ValidationError):
            prod.explode_bom([BomLine("A","B",1),BomLine("B","A",1)],"A",1)
    def test_net_requirements(self):
        self.assertEqual(prod.net_requirements({"X":100},{"X":30},{"X":20},{"X":10}),{"X":60})
    def test_mrp_plan(self):
        r=prod.mrp_plan(self.BOM,{"A":10},on_hand={"B":5},lot_sizes={"C":10})
        self.assertEqual(r["net"]["B"],15); self.assertEqual(r["planned_orders"]["C"],70)
    def test_capacity_load(self):
        r=prod.capacity_load([("j1",30),("j2",30)],50)
        self.assertTrue(r["overloaded"]); self.assertAlmostEqual(r["utilization"],1.2)
    def test_schedule_jobs(self):
        r=prod.schedule_jobs([{"id":"a","hours":8,"due_day":0},{"id":"b","hours":8,"due_day":0}],8)
        self.assertEqual(r["makespan_days"],2); self.assertEqual(r["late_jobs"],["b"])
    def test_bottleneck(self):
        self.assertEqual(prod.bottleneck({"cut":(90,100),"pack":(10,100)}),"cut")

class TestRisk(unittest.TestCase):
    def test_concentration(self):
        self.assertEqual(risk.concentration_risk({"A":100}),1.0)
        self.assertAlmostEqual(risk.concentration_risk({"A":50,"B":50}),0.5)
    def test_inventory_risk(self):
        self.assertGreater(risk.inventory_risk(2,7),risk.inventory_risk(30,7))
    def test_lane_risk_range(self): self.assertTrue(0<=risk.lane_risk(5000,10,0.9)<=1)
    def test_disruption(self):
        r=risk.disruption_impact(daily_demand=10,disruption_days=10,on_hand=40,penalty_per_unit=2)
        self.assertEqual(r["units_short"],60); self.assertEqual(r["estimated_penalty"],120)
    def test_mitigation_ranking(self):
        acts=[{"name":"cheap","cost":10,"risk_reduction":0.5},{"name":"pricey","cost":100,"risk_reduction":0.6}]
        self.assertEqual(risk.mitigation_ranking(acts)[0]["name"],"cheap")
    def test_overall_risk(self): self.assertAlmostEqual(risk.overall_risk([0.2,0.4]),0.3)
if __name__=="__main__": unittest.main()
