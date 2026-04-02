from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import uvicorn
import uuid

# Import local data and models
from models import (
    Supplier, Buyer, Chokepoint, ShippingRoute, ReroutingRequest, 
    ReroutingResponse, ReroutingPlan, RouteLeg, RiskLevel, 
    ChokepointStatus, CommodityType
)
from routes_data import (
    CHOKEPOINTS, ROUTES, OVERLAND_ALTERNATIVES, DISTRIBUTION_HUBS,
    get_all_chokepoints, get_all_routes, get_alternative_routes
)
from suppliers_data import (
    get_all_suppliers, get_all_buyers, get_suppliers_by_commodity,
    get_buyers_by_commodity, get_supplier_by_id, get_buyer_by_id
)

app = FastAPI(title="Commodity Decision Engine — Kubernetes for Logistics")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Network Layer Endpoints ──────────────────────────────────────────────────

@app.get("/network/suppliers", response_model=List[Supplier])
async def list_suppliers(commodity: Optional[str] = None):
    """List all verified suppliers, optionally filtered by commodity."""
    if commodity:
        return get_suppliers_by_commodity(commodity)
    return get_all_suppliers()

@app.get("/network/suppliers/{supplier_id}", response_model=Supplier)
async def get_supplier(supplier_id: str):
    supplier = get_supplier_by_id(supplier_id)
    if not supplier:
        raise HTTPException(status_code=44, detail="Supplier not found")
    return supplier

@app.get("/network/buyers", response_model=List[Buyer])
async def list_buyers(commodity: Optional[str] = None):
    """List all verified buyers, optionally filtered by commodity."""
    if commodity:
        return get_buyers_by_commodity(commodity)
    return get_all_buyers()

# ─── Route & Chokepoint Endpoints ─────────────────────────────────────────────

@app.get("/routes/chokepoints", response_model=List[Chokepoint])
async def list_chokepoints():
    """Get status of all global maritime chokepoints."""
    return get_all_chokepoints()

@app.post("/routes/chokepoints/{cp_id}/status")
async def update_chokepoint_status(cp_id: str, status: ChokepointStatus):
    """Admin: Update chokepoint status (simulation tool)."""
    if cp_id not in CHOKEPOINTS:
        raise HTTPException(status_code=404, detail="Chokepoint not found")
    CHOKEPOINTS[cp_id].status = status
    if status == ChokepointStatus.CLOSED:
        CHOKEPOINTS[cp_id].risk_level = RiskLevel.CRITICAL
    return {"status": "success", "chokepoint": CHOKEPOINTS[cp_id]}

@app.get("/routes/all", response_model=List[ShippingRoute])
async def list_all_routes():
    """List all known sea and overland routes."""
    return get_all_routes()

@app.get("/network/hubs")
async def list_hubs():
    """List micro-distribution and transshipment hubs."""
    return DISTRIBUTION_HUBS

# ─── Decision Engine Logic ────────────────────────────────────────────────────

@app.post("/decision/reroute", response_model=ReroutingResponse)
async def calculate_rerouting(request: ReroutingRequest):
    """
    Core Rerouting Algorithm.
    Identity blocked paths and calculate optimal alternatives.
    """
    # 1. Identify current status of relevant chokepoints
    blocked_cps = []
    for cp_id in request.blocked_chokepoints:
        if cp_id in CHOKEPOINTS:
            blocked_cps.append(CHOKEPOINTS[cp_id])

    # 2. Find original route (simplified matching for prototype)
    original = None
    for r in ROUTES.values():
        if r.origin_region == request.origin_region and r.destination_region == request.destination_region:
            original = r
            break
    
    # 3. Algorithm: "Kubernetes for Logistics"
    # Find routes that don't use blocked chokepoints
    alts = get_alternative_routes(request.blocked_chokepoints)
    
    plans = []
    for route_data in alts:
        # Filter for relevant origin/destination
        if route_data["origin_region"] == request.origin_region and route_data["destination_region"] == request.destination_region:
            # Create a plan from the route
            plan = ReroutingPlan(
                plan_id=str(uuid.uuid4()),
                route_name=route_data["name"],
                legs=[
                    RouteLeg(
                        mode=m,
                        from_point=route_data["waypoints"][0].name,
                        to_point=route_data["waypoints"][-1].name,
                        estimated_days=route_data["estimated_days"]
                    ) for m in route_data.get("transport_modes", ["sea"])
                ],
                total_distance_nm=route_data["distance_nm"],
                total_estimated_days=route_data["estimated_days"],
                total_cost_factor=route_data["cost_factor"],
                risk_level=route_data["risk_level"],
                strategy=route_data.get("notes", "Alternative sea route"),
                advantages=["Avoids blocked zones", "Low risk"],
                disadvantages=["Increased transit time" if route_data["cost_factor"] > 1 else "None"]
            )
            plans.append(plan)

    # 4. Generate recommendation
    rec = "Stay on original route"
    if blocked_cps:
        if plans:
            best = min(plans, key=lambda x: x.total_estimated_days)
            rec = f"Reroute via {best.route_name} to ensure delivery continuity. Risk level: {best.risk_level}."
        else:
            rec = "CRITICAL: No viable sea routes found. Consider overland/pipeline alternatives or strategic storage."

    return ReroutingResponse(
        status="completed",
        original_route=original,
        blocked_chokepoints=blocked_cps,
        alternative_plans=plans,
        recommendation=rec
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
