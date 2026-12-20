"""Command-line interface: python -m supply_chain.cli <command> ..."""
from __future__ import annotations
import argparse, json, sys
from . import inventory, forecasting, routing, simulation, reporting
from .api import SupplyChainAPI, demo_api

def _nums(s): return [float(x) for x in s.split(",") if x.strip()!=""]
def _points(s): return [tuple(float(v) for v in p.split(",")) for p in s.split(";") if p.strip()]

def build_parser():
    p=argparse.ArgumentParser(prog="supply-chain",description="Supply Chain Optimization Platform")
    sub=p.add_subparsers(dest="command",required=True)
    sub.add_parser("demo",help="run end-to-end demo and print KPI report")
    e=sub.add_parser("eoq"); e.add_argument("--demand",type=float,required=True)
    e.add_argument("--order-cost",type=float,default=75); e.add_argument("--holding-cost",type=float,required=True)
    f=sub.add_parser("forecast"); f.add_argument("--history",required=True)
    f.add_argument("--method",default="sma"); f.add_argument("--window",type=int,default=3)
    f.add_argument("--horizon",type=int,default=1); f.add_argument("--alpha",type=float,default=0.3)
    r=sub.add_parser("route"); r.add_argument("--stops",required=True,help="'x,y;x,y;...'")
    r.add_argument("--cost-per-km",type=float,default=1.0)
    s=sub.add_parser("safety-stock"); s.add_argument("--std",type=float,required=True)
    s.add_argument("--lead-days",type=float,required=True); s.add_argument("--service",type=float,default=0.95)
    s.add_argument("--avg-daily",type=float,default=0.0)
    sim=sub.add_parser("simulate"); sim.add_argument("--days",type=int,default=90)
    sim.add_argument("--mean",type=float,default=20); sim.add_argument("--std",type=float,default=5)
    sim.add_argument("--seed",type=int,default=42)
    sub.add_parser("report",help="print Markdown report for demo data")
    sub.add_parser("suppliers",help="rank demo suppliers")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        if args.command=="demo":
            api=demo_api(); print(reporting.to_json({"kpis":api.kpi_report(),
                "eoq_SKU-1":api.eoq("SKU-1",12000,75),"suppliers":api.rank_suppliers(),
                "purchase_plan":api.purchase_plan({"SKU-1":1000,"SKU-2":300},budget=20000)}))
        elif args.command=="eoq":
            print(reporting.to_json(inventory.eoq_total_cost(args.demand,args.order_cost,args.holding_cost)))
        elif args.command=="forecast":
            print(reporting.to_json({"forecast":forecasting.forecast(_nums(args.history),args.method,
                horizon=args.horizon,window=args.window,alpha=args.alpha)}))
        elif args.command=="route":
            print(reporting.to_json(routing.plan_route(_points(args.stops),cost_per_km=args.cost_per_km)))
        elif args.command=="safety-stock":
            ss=inventory.safety_stock(args.std,args.lead_days,args.service,avg_daily_demand=args.avg_daily)
            print(reporting.to_json({"safety_stock":ss,
                "reorder_point":inventory.reorder_point(args.avg_daily,args.lead_days,ss)}))
        elif args.command=="simulate":
            demands=simulation.simulate_demand(args.days,args.mean,args.std,args.seed)
            print(reporting.to_json(simulation.simulate_policy(demands,initial_stock=300,
                reorder_point_value=args.mean*7,order_qty=400,lead_days=7)))
        elif args.command=="report": print(demo_api().markdown_report())
        elif args.command=="suppliers": print(reporting.to_json(demo_api().rank_suppliers()))
    except Exception as exc:
        print(f"error: {exc}",file=sys.stderr); return 2
    return 0
if __name__=="__main__": raise SystemExit(main())
