"""Vehicle routing: distances, TSP heuristics, savings, costing."""
from __future__ import annotations
import math, itertools
from .validation import require_lat_lon, require_positive
from .exceptions import ValidationError

def haversine_km(a,b):
    """a,b are (lat,lon) tuples."""
    require_lat_lon(*a); require_lat_lon(*b)
    R=6371.0; p1,p2=math.radians(a[0]),math.radians(b[0])
    dp=math.radians(b[0]-a[0]); dl=math.radians(b[1]-a[1])
    h=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2*R*math.asin(math.sqrt(h))
def euclidean(a,b): return math.hypot(a[0]-b[0],a[1]-b[1])
def distance_matrix(points, metric=euclidean):
    return [[0.0 if i==j else metric(points[i],points[j]) for j in range(len(points))] for i in range(len(points))]
def route_distance(route, points, metric=euclidean, return_to_start=True):
    if len(route)<2: return 0.0
    d=sum(metric(points[route[i]],points[route[i+1]]) for i in range(len(route)-1))
    if return_to_start: d+=metric(points[route[-1]],points[route[0]])
    return d
def nearest_neighbour(points, start=0, metric=euclidean):
    if not points: return []
    unvisited=set(range(len(points)))-{start}; route=[start]; cur=start
    while unvisited:
        nxt=min(unvisited,key=lambda j:metric(points[cur],points[j])); route.append(nxt); unvisited.remove(nxt); cur=nxt
    return route
def two_opt(route, points, metric=euclidean):
    best=list(route); improved=True
    while improved:
        improved=False
        for i in range(1,len(best)-1):
            for j in range(i+1,len(best)):
                cand=best[:i]+list(reversed(best[i:j+1]))+best[j+1:]
                if route_distance(cand,points,metric)<route_distance(best,points,metric)-1e-9:
                    best=cand; improved=True
    return best
def optimal_tsp_bruteforce(points, start=0, metric=euclidean):
    if len(points)>10: raise ValidationError("brute force limited to 10 points")
    others=[i for i in range(len(points)) if i!=start]
    best=min(itertools.permutations(others),key=lambda p:route_distance([start]+list(p),points,metric),default=())
    route=[start]+list(best); return route, route_distance(route,points,metric)
def savings_list(depot, customers, metric=euclidean):
    """Clarke-Wright savings for merging customer pairs."""
    out=[]
    for i,j in itertools.combinations(range(len(customers)),2):
        s=metric(depot,customers[i])+metric(depot,customers[j])-metric(customers[i],customers[j])
        out.append((i,j,s))
    return sorted(out,key=lambda x:x[2],reverse=True)
def plan_route(points, cost_per_km=1.0, speed_kmh=60.0, fixed_cost=0.0, metric=euclidean):
    require_positive("speed_kmh",speed_kmh)
    route=two_opt(nearest_neighbour(points,0,metric),points,metric) if len(points)>2 else list(range(len(points)))
    dist=route_distance(route,points,metric)
    return {"route":route,"distance":dist,"cost":fixed_cost+dist*cost_per_km,
            "duration_hours":dist/speed_kmh,"stops":len(points)}
def capacity_feasible(loads, capacity): return sum(loads)<=capacity
def split_by_capacity(items, capacity):
    """items: list of (id, qty). First-fit decreasing bin packing."""
    bins=[]
    for item_id,qty in sorted(items,key=lambda x:x[1],reverse=True):
        if qty>capacity: raise ValidationError(f"item {item_id} exceeds vehicle capacity")
        for b in bins:
            if b["load"]+qty<=capacity: b["items"].append(item_id); b["load"]+=qty; break
        else: bins.append({"items":[item_id],"load":qty})
    return bins
def delivery_cost(distance_km, qty, base=0.0, per_km=1.0, per_unit=0.0):
    return base+distance_km*per_km+qty*per_unit
