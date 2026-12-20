import unittest
from supply_chain.models import Supplier, Warehouse, Order, Location
from supply_chain import suppliers as sup, routing, warehouse as wh
from supply_chain.exceptions import CapacityError

def mk_sup(**kw):
    base=dict(supplier_id="S1",name="One",lead_time_days=5,reliability=0.95,quality_score=0.9,unit_price_factor=1.0)
    base.update(kw); return Supplier(**base)

class TestSuppliers(unittest.TestCase):
    def test_score_range(self):
        r=sup.supplier_score(mk_sup()); self.assertTrue(0<=r["score"]<=1)
    def test_ranking_prefers_better(self):
        good=mk_sup(supplier_id="G",reliability=0.99,unit_price_factor=0.8,lead_time_days=2)
        bad=mk_sup(supplier_id="B",reliability=0.6,unit_price_factor=1.4,lead_time_days=25)
        self.assertEqual(sup.rank_suppliers([bad,good])[0]["supplier_id"],"G")
    def test_landed_cost(self):
        r=sup.landed_cost(100,10,freight_per_unit=5,duty_rate=0.1)
        self.assertAlmostEqual(r["per_unit"],115); self.assertAlmostEqual(r["total"],1150)
    def test_compare_landed_sorted(self):
        rows=sup.compare_landed_cost([mk_sup(supplier_id="A",unit_price_factor=1.2),
                                      mk_sup(supplier_id="B",unit_price_factor=0.9)],100,10)
        self.assertEqual(rows[0]["supplier_id"],"B")
    def test_lead_time_risk(self):
        self.assertLess(sup.lead_time_risk(mk_sup(reliability=0.99,lead_time_days=1)),
                        sup.lead_time_risk(mk_sup(reliability=0.5,lead_time_days=50)))
    def test_dual_source(self):
        r=sup.dual_source_split(mk_sup(supplier_id="A"),mk_sup(supplier_id="B"),100,0.7)
        self.assertEqual(r,{"A":70,"B":30})
    def test_feasible_and_cheapest(self):
        a=mk_sup(supplier_id="A",skus=["X"],min_order_qty=50,unit_price_factor=0.9)
        b=mk_sup(supplier_id="B",skus=["Y"])
        self.assertEqual([s.supplier_id for s in sup.feasible_suppliers([a,b],"X",100)],["A"])
        self.assertIsNone(sup.cheapest_feasible([a,b],"X",10,100))

class TestRouting(unittest.TestCase):
    PTS=[(0,0),(1,0),(1,1),(0,1)]
    def test_haversine_zero_and_positive(self):
        self.assertEqual(routing.haversine_km((30,31),(30,31)),0)
        self.assertGreater(routing.haversine_km((30,31),(31,32)),100)
    def test_euclidean(self): self.assertEqual(routing.euclidean((0,0),(3,4)),5)
    def test_route_distance_square(self):
        self.assertAlmostEqual(routing.route_distance([0,1,2,3],self.PTS),4)
    def test_nearest_neighbour_visits_all(self):
        self.assertEqual(sorted(routing.nearest_neighbour(self.PTS)),[0,1,2,3])
    def test_two_opt_not_worse(self):
        nn=routing.nearest_neighbour(self.PTS); opt=routing.two_opt(nn,self.PTS)
        self.assertLessEqual(routing.route_distance(opt,self.PTS),routing.route_distance(nn,self.PTS))
    def test_bruteforce_optimum_square(self):
        route,dist=routing.optimal_tsp_bruteforce(self.PTS); self.assertAlmostEqual(dist,4)
    def test_savings_sorted(self):
        s=routing.savings_list((0,0),[(1,0),(0,1),(5,5)])
        self.assertTrue(all(s[i][2]>=s[i+1][2] for i in range(len(s)-1)))
    def test_plan_route(self):
        r=routing.plan_route(self.PTS,cost_per_km=2,speed_kmh=40)
        self.assertAlmostEqual(r["distance"],4); self.assertAlmostEqual(r["cost"],8)
        self.assertAlmostEqual(r["duration_hours"],0.1)
    def test_split_by_capacity(self):
        bins=routing.split_by_capacity([("a",60),("b",50),("c",40)],100)
        self.assertEqual(len(bins),2); self.assertTrue(all(b["load"]<=100 for b in bins))
    def test_split_oversize_raises(self):
        with self.assertRaises(Exception): routing.split_by_capacity([("a",101)],100)

class TestWarehouse(unittest.TestCase):
    def test_allocate_and_capacity(self):
        w=Warehouse("W1","Main",100); wh.allocate(w,"X",60)
        self.assertEqual(w.free_units,40)
        with self.assertRaises(CapacityError): wh.allocate(w,"X",41)
        wh.deallocate(w,"X",60); self.assertEqual(w.used_units,0)
    def test_utilization_report(self):
        w=Warehouse("W1","Main",100,inventory={"X":25})
        self.assertEqual(wh.utilization_report([w])[0]["utilization"],0.25)
    def test_nearest_warehouse(self):
        a=Warehouse("A","A",100,location=Location("A",0,0),inventory={"X":10})
        b=Warehouse("B","B",100,location=Location("B",10,10),inventory={"X":10})
        self.assertEqual(wh.nearest_warehouse([a,b],(1,1),require_stock_sku="X",qty=5).warehouse_id,"A")
    def test_assign_orders(self):
        w=Warehouse("W1","Main",1000,inventory={"X":100})
        orders=[Order("O1","X",60),Order("O2","X",60)]
        r=wh.assign_orders_greedy([w],orders)
        self.assertEqual(len(r["assignments"]),1); self.assertEqual(r["unfilled"],["O2"])
        self.assertEqual(w.inventory["X"],100)  # inputs not mutated
    def test_slotting(self):
        r=wh.slotting_by_velocity({"fast":100,"slow":1},[("near",1,1),("far",10,50)])
        self.assertEqual(r["fast"],"near"); self.assertEqual(r["slow"],"far")
    def test_rebalance(self):
        w=Warehouse("W1","Main",100,inventory={"X":95})
        self.assertEqual(wh.rebalance_suggestions([w],0.8)[0]["move_out_units"],15)
if __name__=="__main__": unittest.main()
