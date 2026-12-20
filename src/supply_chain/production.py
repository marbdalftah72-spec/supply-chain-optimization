"""Production planning and MRP explosion."""
from __future__ import annotations
import math
from collections import defaultdict
from .exceptions import ValidationError

def explode_bom(bom_lines, parent_sku, qty, level=0, _seen=None):
    """Recursive gross requirements {sku: qty} including scrap. Detects cycles."""
    _seen=_seen or set()
    if parent_sku in _seen: raise ValidationError(f"BOM cycle at {parent_sku}")
    _seen=_seen|{parent_sku}; out=defaultdict(float)
    for line in bom_lines:
        if line.parent_sku==parent_sku:
            need=qty*line.effective_qty; out[line.component_sku]+=need
            for k,v in explode_bom(bom_lines,line.component_sku,need,level+1,_seen).items(): out[k]+=v
    return dict(out)
def net_requirements(gross, on_hand, pipeline=None, safety=None):
    pipeline=pipeline or {}; safety=safety or {}; out={}
    for sku,req in gross.items():
        net=req+safety.get(sku,0)-on_hand.get(sku,0)-pipeline.get(sku,0)
        out[sku]=max(0.0,net)
    return out
def mrp_plan(bom_lines, demand, on_hand=None, pipeline=None, safety=None, lot_sizes=None):
    on_hand=on_hand or {}; gross={}
    for sku,qty in demand.items():
        gross[sku]=gross.get(sku,0)+qty
        for k,v in explode_bom(bom_lines,sku,qty).items(): gross[k]=gross.get(k,0)+v
    net=net_requirements(gross,on_hand,pipeline,safety)
    planned={}
    for sku,q in net.items():
        lot=(lot_sizes or {}).get(sku,1)
        planned[sku]=math.ceil(q/lot)*lot if q>0 else 0
    return {"gross":gross,"net":net,"planned_orders":planned}
def capacity_load(jobs, capacity_per_period):
    """jobs: list of (id, hours). Returns utilization and overload flag."""
    total=sum(h for _,h in jobs)
    return {"total_hours":total,"capacity":capacity_per_period,
            "utilization":total/capacity_per_period if capacity_per_period else 0,
            "overloaded":total>capacity_per_period,"jobs":len(jobs)}
def schedule_jobs(jobs, capacity_per_day):
    """Greedy earliest-due-date scheduling across days. jobs: dicts id,hours,due_day."""
    ordered=sorted(jobs,key=lambda j:(j["due_day"],-j["hours"])); days=defaultdict(float); plan=[]; late=[]
    for job in ordered:
        day=0
        while days[day]+job["hours"]>capacity_per_day: day+=1
        days[day]+=job["hours"]; plan.append({"job_id":job["id"],"day":day,"hours":job["hours"]})
        if day>job["due_day"]: late.append(job["id"])
    return {"plan":plan,"late_jobs":late,"makespan_days":(max(days)+1 if days else 0),"load_by_day":dict(days)}
def bottleneck(work_centers):
    """work_centers: {name: (load, capacity)} -> highest utilization."""
    if not work_centers: return None
    return max(work_centers.items(),key=lambda kv:kv[1][0]/kv[1][1] if kv[1][1] else 0)[0]
def throughput(units, hours): return units/hours if hours else 0.0
