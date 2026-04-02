# Global Commodity Tracking System: Architecture & Integration Map

## 1. System Integration Map

The pipeline connects free tools and public data sources to output probabilistic commodity bounds.

```mermaid
graph TD;
    %% Data Sources
    AIS[AISStream.io WebSocket] -->|Live Telemetry| Listener[Python Async Listener]
    Equasis[Equasis/VesselFinder Scraping] -->|Static DWT/IMO| DB[(PostgreSQL/PostGIS)]
    OSM[OpenStreetMap Data] -->|Terminal Polygons| DB
    News[Commodity News RSS] -->|Name Entity Recognition| Matcher[Entity Matching Service]
    Comtrade[UN Comtrade API] -->|Historical Weights| Matcher
    DE[Decision Engine] -->|Route Optimization| DB
    DE -->|Logistics Control| Front

    %% Internal Services
    Listener -->|Cache Pos/Draught| Redis[(Redis In-Memory)]
    Listener <-->|Spatial Queries| DB
    Listener -->|Pub/Sub Event| Redis

    Redis -->|Consume Event| Matcher
    Matcher -->|Write Prediction| DB

    %% Frontend
    DB -->|Read Only| API[FastAPI Backend]
    API -->|JSON/GeoJSON| Front[React-Leaflet Frontend]
```

## 2. The Data Pipeline
* **Ingestion:** A Python script connects to `AISStream.io` via WebSockets. It acts as an asynchronous listener.
* **Buffering (Redis):** Because AIS produces high-frequency, noisy `PositionReport` data, our listener saves the current lat/lon caching it in **Redis** (e.g., `SET vessel:123:pos '{"lat": X, "lon": Y}'`). We only write positions to PostGIS periodically (e.g., every 5 mins) to save disk I/O, or immediately upon a significant event.
* **Geofencing (PostGIS):** OpenStreetMap (OSM) terminal polygons are ingested into PostGIS as `GEOMETRY` fields. 

## 3. The "Load/Unload" Heuristic
1. A vessel's `ShipStaticData` message enters the stream with the `MaximumStaticDraught` field.
2. The Python listener compares the new draught to the last known draught in Redis.
3. If `|new - old| / old > 10%`, the listener fetches the vessel's last known coordinate (from Redis) and executes a lightweight `ST_Contains` spatial query against PostGIS.
4. If the vessel is sitting inside a known OSM `terminal` polygon, a `LOAD` (draught increased) or `UNLOAD` (draught decreased) event is registered.

## 4. Entity Matching Logic (Predicted Seller/Buyer)

When a `LOAD` event is generated, we need to infer the **Predicted Seller**. We use a scoring algorithm that fuses our distinct datasets:

**Input Variables:**
* `V_imo`: Vessel IMO Number (joins to Vessel DB to get Type e.g., 'Oil Tanker')
* `T_owner`: Terminal Owner (from OSM/WPI, e.g., 'Saudi Aramco')
* `C_valid`: UN Comtrade route validation (e.g., Does Saudi Arabia historically export Crude to China?)
* `N_mention`: Mentions from RSS feeds associating `V_imo` with a trading house.

**Algorithm Example (Bayesian/Weighted Scoring):**
```python
probability = 0.0

# 1. Physical Constraints (Terminal matches vessel type)
if vessel_type == "Crude Oil Tanker" and terminal_type == "oil":
    probability += 30.0

# 2. Terminal Owner Assertion
if terminal_owner == "Saudi Aramco":
    probability += 40.0
    predicted_seller = "Saudi Aramco"

# 3. Macro Trade Route Validation (UN Comtrade)
if comtrade_export_volume(origin='SA', dest=predicted_dest_country) > Threshold:
    probability += 15.0

# 4. News/Sentiment (RSS feed scraper)
if "Saudi Aramco" mentioned near vessel_name in RSS feeds (last 7 days):
    probability += 15.0
```
*If `probability > 80%`, the system asserts the trade and displays it on the frontend map.*

## 5. Scalability on a Free-Tier VPS (1GB / 2GB RAM)
Handling thousands of concurrent WebSocket strings will crash a small VPS if every message writes to disk.
**Optimization Strategies:**
1. **Redis caching for Positions:** `PositionReport` messages make up 90% of AIS traffic. By updating Redis instead of inserting into PostgreSQL on every tick, we drop DB I/O from 100s of writes per second to a scheduled batch or "on-demand" pull.
2. **`asyncio` + `asyncpg`:** The listener must not block. Using Python's `asyncio` lets a single thread handle thousands of WebSocket TCP streams concurrently.
3. **Bounding Boxes:** We configure AISStream to only stream data within specific key global bounding boxes (e.g., Strait of Hormuz, Port of Rotterdam) rather than the entire open ocean.
4. **FastAPI & React-Leaflet:** FastAPI asynchronously serves API requests directly from Redis or indexed PostGIS queries. React-Leaflet renders vector tile data natively in the browser without server-side rendering overloads.
