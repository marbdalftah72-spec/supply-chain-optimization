import io, json, os, tempfile, unittest
from contextlib import redirect_stdout
from supply_chain import SupplyChainAPI, demo_api
from supply_chain.cli import main as cli_main
from supply_chain.exceptions import NotFoundError, ValidationError
from supply_chain.validation import validate_product
from supply_chain.models import Product

class TestAPI(unittest.TestCase):
    def setUp(self): self.api=demo_api()
    def test_demo_kpis(self):
        k=self.api.kpi_report()
        self.assertEqual(k["products"],3); self.assertEqual(k["total_stock_units"],700)
        self.assertEqual(k["stock_value"],500*10+200*25)
    def test_eoq_via_api(self): self.assertGreater(self.api.eoq("SKU-1",12000,75)["order_qty"],0)
    def test_eoq_unknown_sku(self):
        with self.assertRaises(NotFoundError): self.api.eoq("NOPE",100,10)
    def test_reorder_policy(self):
        r=self.api.reorder_policy("SKU-1",33,8,7)
        self.assertGreater(r["reorder_point"],33*7)
    def test_rank_suppliers(self):
        self.assertEqual(len(self.api.rank_suppliers()),2)
    def test_purchase_plan(self):
        plan=self.api.purchase_plan({"SKU-1":1000},budget=100000)
        self.assertTrue(plan["within_budget"]); self.assertEqual(plan["lines"][0]["supplier_id"],"SUP-2")
    def test_assign_orders(self):
        r=self.api.assign_orders(); self.assertEqual(len(r["assignments"]),1)
    def test_mrp_via_api(self):
        r=self.api.mrp({"SKU-1":100},on_hand={"COMP-1":50})
        self.assertEqual(r["gross"]["COMP-1"],200); self.assertEqual(r["net"]["COMP-1"],150)
    def test_markdown_report(self):
        md=self.api.markdown_report(); self.assertIn("# Supply Chain Report",md); self.assertIn("KPIs",md)
    def test_state_roundtrip_and_file(self):
        state=self.api.export_state(); other=SupplyChainAPI(); other.import_state(state)
        self.assertEqual(other.kpi_report(),self.api.kpi_report())
        with tempfile.TemporaryDirectory() as d:
            path=os.path.join(d,"s.json"); self.api.save(path)
            third=SupplyChainAPI(); third.load(path)
            self.assertEqual(third.kpi_report()["products"],3)
    def test_handle_dispatch(self):
        self.assertEqual(self.api.handle("kpi_report")["products"],3)
        with self.assertRaises(ValidationError): self.api.handle("bogus")
    def test_validation_rejects_bad_product(self):
        with self.assertRaises(ValidationError): validate_product(Product("","x",-1))
    def test_forecast_and_route_via_api(self):
        self.assertEqual(len(self.api.forecast([10,12,14],"holt",horizon=2)["forecast"]),2)
        self.assertGreater(self.api.plan_route([(0,0),(3,4)])["distance"],0)
    def test_risk_register(self): self.assertTrue(self.api.risk_register())

class TestCLI(unittest.TestCase):
    def run_cli(self,argv):
        buf=io.StringIO()
        with redirect_stdout(buf): code=cli_main(argv)
        return code,buf.getvalue()
    def test_cli_demo(self):
        code,out=self.run_cli(["demo"]); self.assertEqual(code,0)
        self.assertIn("kpis",json.loads(out))
    def test_cli_eoq(self):
        code,out=self.run_cli(["eoq","--demand","12000","--holding-cost","2.5"])
        self.assertEqual(code,0); self.assertGreater(json.loads(out)["order_qty"],0)
    def test_cli_forecast_route_safety_simulate(self):
        for argv in [["forecast","--history","10,12,14,13"],
                     ["route","--stops","0,0;1,2;3,1"],
                     ["safety-stock","--std","4","--lead-days","7","--avg-daily","20"],
                     ["simulate","--days","30"],
                     ["suppliers"]]:
            code,out=self.run_cli(argv); self.assertEqual(code,0,argv); json.loads(out)
    def test_cli_report_markdown(self):
        code,out=self.run_cli(["report"]); self.assertEqual(code,0); self.assertIn("#",out)
    def test_cli_error_code(self):
        code,_=self.run_cli(["eoq","--demand","-5","--holding-cost","2"])
        self.assertEqual(code,2)
if __name__=="__main__": unittest.main()
