"""KPI computation and Markdown/CSV/JSON reporting."""
from __future__ import annotations
import csv, io, json
from .utils import safe_div, round_money

def kpi_dashboard(products, warehouses, orders, suppliers):
    total_stock=sum(w.used_units for w in warehouses)
    stock_value=sum(q*products[sku].unit_cost for w in warehouses for sku,q in w.inventory.items() if sku in products)
    order_value=sum(o.value for o in orders)
    return {"products":len(products),"suppliers":len(suppliers),"warehouses":len(warehouses),
            "orders":len(orders),"total_stock_units":total_stock,
            "stock_value":round_money(stock_value),"open_order_value":round_money(order_value),
            "avg_warehouse_utilization":round(safe_div(sum(w.utilization for w in warehouses),len(warehouses)),4),
            "avg_supplier_reliability":round(safe_div(sum(s.reliability for s in suppliers),len(suppliers)),4),
            "avg_lead_time_days":round(safe_div(sum(s.lead_time_days for s in suppliers),len(suppliers)),2)}
def to_markdown_table(rows, columns=None):
    if not rows: return "_(no rows)_\n"
    cols=columns or list(rows[0].keys())
    lines=["| "+" | ".join(cols)+" |","| "+" | ".join("---" for _ in cols)+" |"]
    for r in rows: lines.append("| "+" | ".join(str(r.get(c,"")) for c in cols)+" |")
    return "\n".join(lines)+"\n"
def to_csv(rows, columns=None):
    if not rows: return ""
    cols=columns or list(rows[0].keys()); buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=cols,extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    return buf.getvalue()
def to_json(data, indent=2): return json.dumps(data,indent=indent,sort_keys=True,default=str)
def markdown_report(title, kpis, sections=None):
    out=[f"# {title}\n","## KPIs\n",to_markdown_table([{"metric":k,"value":v} for k,v in kpis.items()])]
    for name,rows in (sections or {}).items():
        out.append(f"## {name}\n"); out.append(to_markdown_table(rows) if isinstance(rows,list) else str(rows)+"\n")
    return "\n".join(out)
def cost_breakdown(ordering, holding, transport, shortage=0.0, purchase=0.0):
    parts={"ordering":ordering,"holding":holding,"transport":transport,"shortage":shortage,"purchase":purchase}
    total=sum(parts.values())
    return {"components":parts,"total":round_money(total),
            "shares":{k:round(safe_div(v,total),4) for k,v in parts.items()}}
