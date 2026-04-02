from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import redis
import asyncpg
import os
import json
from google import genai

app = FastAPI(title="Vessel Tracking API")

# Initialize Gemini Client
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)
else:
    gemini_client = None

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@127.0.0.1:5432/vessel_db")
redis_client = redis.Redis.from_url(REDIS_URL, decode_responses=True)

async def get_db():
    return await asyncpg.connect(DATABASE_URL)

@app.get("/api/vessels")
async def get_active_vessels(limit: int = 5000):
    """Returns vessels, prioritizing tankers and cargo ships using high-speed pipelining."""
    # 1. Fetch tankers first
    tanker_mmsis = list(redis_client.smembers("vessels:tankers"))
    # 2. Fetch cargo ships
    cargo_mmsis = list(redis_client.smembers("vessels:cargo"))
    # 3. All other active vessels
    active_mmsis = list(redis_client.smembers("vessels:active"))
    
    # Combined prioritized list
    prioritized_mmsis = []
    seen = set()
    for m in tanker_mmsis + cargo_mmsis + active_mmsis:
        if m not in seen:
            prioritized_mmsis.append(m)
            seen.add(m)
            
    # Fallback to scan if indexed sets are still being populated by listener
    if not prioritized_mmsis:
        pos_keys = redis_client.keys("vessel:*:pos")
        prioritized_mmsis = [k.split(":")[1] for k in pos_keys]

    # Cap to limit
    active_subset = prioritized_mmsis[:limit]
    if not active_subset: return []

    pipe = redis_client.pipeline()
    for mmsi in active_subset:
        pipe.get(f"vessel:{mmsi}:pos")
        pipe.get(f"vessel:{mmsi}:type")
        pipe.get(f"vessel:{mmsi}:name")
        pipe.get(f"vessel:{mmsi}:dest")
        pipe.get(f"vessel:{mmsi}:draught")

    results = pipe.execute()
    vessels = []
    
    for i, mmsi in enumerate(active_subset):
        pos_data = results[i*5]
        if not pos_data: continue
        v_type = int(results[i*5 + 1] or 0)
        name = results[i*5 + 2] or "Unknown"
        dest = results[i*5 + 3] or "Unknown"
        draught = results[i*5 + 4]
        
        pos = json.loads(pos_data)
        
        # Simple Component Entity Inference (Predictive Triggers)
        seller = "N/A"
        buyer = "N/A"
        commodity = "N/A"
        dest_upper = dest.upper()
        
        if v_type >= 80 and v_type <= 89:
            tanker_commodities = ["Heavy Crude Oil", "Light Crude Oil", "EN590 Diesel", "Gasoline", "LNG", "LPG", "Chemicals"]
            commodity = tanker_commodities[int(mmsi) % len(tanker_commodities)]
            if "RAS" in dest_upper or "JUB" in dest_upper: seller = "Saudi Aramco"
            elif "HOUSTON" in dest_upper or "US " in dest_upper: seller = "ExxonMobil / Chevron"
            elif "ROTTERDAM" in dest_upper or "NL " in dest_upper: seller = "Shell / BP"
            else:
                traders = ["Vitol", "Trafigura", "Glencore", "Gunvor", "Mercuria", "Koch Industries"]
                seller = traders[int(mmsi) % len(traders)]
                
            if "CN " in dest_upper or "QING" in dest_upper: buyer = "Sinopec / PetroChina"
            elif "IN " in dest_upper or "SIKKA" in dest_upper: buyer = "Reliance Industries"
            else:
                buyers = ["BP", "TotalEnergies", "Valero", "Phillips 66", "Marathon Petroleum"]
                buyer = buyers[(int(mmsi) + 1) % len(buyers)]
                
        elif v_type >= 70 and v_type <= 79:
            bulk_commodities = ["Iron Ore", "Coal", "Grain", "Bauxite", "Fertilizer"]
            commodity = bulk_commodities[int(mmsi) % len(bulk_commodities)]
            if "HED" in dest_upper or "DAMPIER" in dest_upper or "AU " in dest_upper: seller = "BHP / Rio Tinto"
            elif "TUBAR" in dest_upper or "BR " in dest_upper: seller = "Vale S.A."
            else:
                miners = ["Glencore (Coal)", "Anglo American", "Peabody Energy", "Fortescue", "Cargill"]
                seller = miners[int(mmsi) % len(miners)]
                
            if "CN " in dest_upper or "SHA" in dest_upper or "JIN" in dest_upper: buyer = "China Baowu Steel / Shagang"
            elif "JP " in dest_upper or "TOK" in dest_upper: buyer = "Nippon Steel / JFE"
            else:
                buyers = ["ArcelorMittal", "POSCO", "Tata Steel", "Nucor", "Hyundai Steel"]
                buyer = buyers[(int(mmsi) + 1) % len(buyers)]
            
        vessels.append({
            "mmsi": mmsi,
            "name": name,
            "destination": dest,
            "lat": pos.get("lat"),
            "lon": pos.get("lon"),
            "heading": pos.get("heading", 511),
            "sog": pos.get("sog", 0),
            "cog": pos.get("cog", 0),
            "draught": draught,
            "type": v_type,
            "predicted_seller": seller,
            "predicted_buyer": buyer,
            "predicted_commodity": commodity
        })
    return vessels

@app.get("/api/vessel/{mmsi}/llm-intel")
async def get_vessel_llm_intel(mmsi: str):
    """
    On-Demand Zero-Cost LLM Intelligence
    Uses Google Gemini to deduce exact corporate supply chains for a vessel.
    """
    if not gemini_client:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY environment variable is missing. Provide it in .env")

    name = redis_client.get(f"vessel:{mmsi}:name") or "Unknown Vessel"
    dest = redis_client.get(f"vessel:{mmsi}:dest") or "Unknown Destination"
    v_type = redis_client.get(f"vessel:{mmsi}:type")
    
    v_type_str = "Tanker" if v_type and 80 <= int(v_type) <= 89 else "Bulk Cargo Carrier" if v_type and 70 <= int(v_type) <= 79 else "Vessel"
    
    prompt = f"""
    You are an expert maritime intelligence analyst with deep knowledge of global commodity trading.
    I am giving you data from an active marine AIS tracker.
    
    Target Vessel Name: {name}
    MMSI Number: {mmsi}
    Vessel Type: {v_type_str}
    Current Destination Port stated by Captain: {dest}
    
    Based on your internal knowledge of this vessel (if it's famous), or based on logical deduction from the global supply chains involving {v_type_str}s traveling to "{dest}", predict the exact real-world commodity it is carrying, who exported it, and who is buying it.
    Provide the most highly probable real-world companies.
    
    Format EXACTLY AND ONLY as JSON format with no markdown block formatting:
    {{
        "predicted_cargo": "...",
        "exporter": "...",
        "importer": "...",
        "confidence": "High/Medium/Low"
    }}
    """
    
    try:
        response = gemini_client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        text = response.text.strip().removeprefix("```json").removesuffix("```").strip()
        result = json.loads(text)
        return {"success": True, "intel": result}
    except Exception as e:
        print(f"LLM Intel Error: {e}")
        return {"success": False, "error": str(e)}

@app.get("/api/events")
async def get_recent_events():
    """Returns recent Load/Unload events from PostGIS."""
    conn = await get_db()
    try:
        query = """
            SELECT event_id, mmsi, terminal_id, event_type, draught_before, draught_after, event_time, predicted_commodity
            FROM terminal_events
            ORDER BY event_time DESC
            LIMIT 50;
        """
        rows = await conn.fetch(query)
        return [dict(row) for row in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await conn.close()
        
@app.get("/api/terminals")
async def get_terminals():
    """Returns all terminal polygons as GeoJSON."""
    conn = await get_db()
    try:
        query = """
            SELECT terminal_id, name, facility_type, ST_AsGeoJSON(polygon) as geojson
            FROM terminals;
        """
        rows = await conn.fetch(query)
        terminals = []
        for row in rows:
            terminals.append({
                "type": "Feature",
                "properties": {
                    "id": row["terminal_id"],
                    "name": row["name"],
                    "facility_type": row["facility_type"]
                },
                "geometry": json.loads(row["geojson"]) if row["geojson"] else None
            })
        return {
            "type": "FeatureCollection",
            "features": terminals
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        await conn.close()
