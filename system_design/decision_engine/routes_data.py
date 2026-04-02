"""
Shipping Routes & Chokepoints Knowledge Base.
Contains real-world maritime chokepoints, shipping routes, and alternative pathway data.
This acts as a seed database for the Decision Engine's routing logic.
"""
from models import (
    Chokepoint, ChokepointStatus, RiskLevel, ShippingRoute, Waypoint,
    TransportMode, ReroutingPlan, RouteLeg
)


# ═══════════════════════════════════════════════════════════════════════════════
# CHOKEPOINTS — Major maritime bottlenecks
# ═══════════════════════════════════════════════════════════════════════════════

CHOKEPOINTS = {
    "hormuz": Chokepoint(
        id="hormuz",
        name="Strait of Hormuz",
        lat=26.5667,
        lon=56.2500,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.HIGH,
        current_threat="Iran-US tensions, drone/missile attacks on tankers",
        daily_volume_barrels=21_000_000,
        alternatives=["cape_good_hope_persian_gulf", "pipeline_iraq_turkey", "pipeline_uae_fujairah"],
    ),
    "bab_el_mandeb": Chokepoint(
        id="bab_el_mandeb",
        name="Bab el-Mandeb Strait",
        lat=12.5833,
        lon=43.3333,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.HIGH,
        current_threat="Houthi attacks on commercial shipping",
        daily_volume_barrels=6_200_000,
        alternatives=["cape_good_hope_red_sea", "sumed_pipeline"],
    ),
    "suez": Chokepoint(
        id="suez",
        name="Suez Canal",
        lat=30.4550,
        lon=32.3500,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.MODERATE,
        current_threat="Blockage risk, dependent on Bab el-Mandeb access",
        daily_volume_barrels=5_500_000,
        alternatives=["cape_good_hope_suez", "sumed_pipeline"],
    ),
    "malacca": Chokepoint(
        id="malacca",
        name="Strait of Malacca",
        lat=2.5000,
        lon=101.2000,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.LOW,
        current_threat="Piracy, congestion",
        daily_volume_barrels=16_000_000,
        alternatives=["lombok_strait", "sunda_strait"],
    ),
    "panama": Chokepoint(
        id="panama",
        name="Panama Canal",
        lat=9.0800,
        lon=-79.6800,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.MODERATE,
        current_threat="Drought-related transit restrictions",
        daily_volume_barrels=900_000,
        alternatives=["cape_horn", "us_rail_bridge"],
    ),
    "turkish_straits": Chokepoint(
        id="turkish_straits",
        name="Turkish Straits (Bosporus / Dardanelles)",
        lat=41.0100,
        lon=29.0000,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.LOW,
        current_threat="High traffic density, Russian oil embargo enforcement",
        daily_volume_barrels=3_000_000,
        alternatives=["druzhba_pipeline", "baltic_route"],
    ),
    "gibraltar": Chokepoint(
        id="gibraltar",
        name="Strait of Gibraltar",
        lat=35.9600,
        lon=-5.3450,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.LOW,
        current_threat="Minimal — NATO controlled",
        daily_volume_barrels=5_000_000,
        alternatives=[],
    ),
    "cape_good_hope": Chokepoint(
        id="cape_good_hope",
        name="Cape of Good Hope",
        lat=-34.3568,
        lon=18.4740,
        status=ChokepointStatus.OPEN,
        risk_level=RiskLevel.LOW,
        current_threat="Rough seas, longer transit time",
        daily_volume_barrels=None,
        alternatives=[],
    ),
}


# ═══════════════════════════════════════════════════════════════════════════════
# PRIMARY SHIPPING ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

ROUTES = {
    # Persian Gulf → East Asia via Hormuz + Malacca
    "gulf_to_asia_primary": ShippingRoute(
        id="gulf_to_asia_primary",
        name="Persian Gulf → East Asia (Primary)",
        origin_region="Persian Gulf",
        destination_region="East Asia",
        waypoints=[
            Waypoint(name="Ras Tanura", lat=26.6333, lon=50.1667),
            Waypoint(name="Strait of Hormuz", lat=26.5667, lon=56.2500),
            Waypoint(name="Arabian Sea", lat=15.0, lon=65.0),
            Waypoint(name="Strait of Malacca", lat=2.5, lon=101.2),
            Waypoint(name="South China Sea", lat=10.0, lon=115.0),
            Waypoint(name="Qingdao", lat=36.0667, lon=120.3833),
        ],
        chokepoints_traversed=["hormuz", "malacca"],
        distance_nm=6500,
        estimated_days=22,
        risk_level=RiskLevel.MODERATE,
        cost_factor=1.0,
    ),

    # Persian Gulf → Europe via Suez
    "gulf_to_europe_suez": ShippingRoute(
        id="gulf_to_europe_suez",
        name="Persian Gulf → Europe (via Suez)",
        origin_region="Persian Gulf",
        destination_region="Northwest Europe",
        waypoints=[
            Waypoint(name="Ras Tanura", lat=26.6333, lon=50.1667),
            Waypoint(name="Strait of Hormuz", lat=26.5667, lon=56.2500),
            Waypoint(name="Gulf of Aden", lat=12.5, lon=45.0),
            Waypoint(name="Bab el-Mandeb", lat=12.5833, lon=43.3333),
            Waypoint(name="Red Sea", lat=22.0, lon=37.0),
            Waypoint(name="Suez Canal", lat=30.455, lon=32.35),
            Waypoint(name="Mediterranean", lat=35.0, lon=18.0),
            Waypoint(name="Strait of Gibraltar", lat=35.96, lon=-5.345),
            Waypoint(name="Rotterdam", lat=51.9244, lon=4.4777),
        ],
        chokepoints_traversed=["hormuz", "bab_el_mandeb", "suez", "gibraltar"],
        distance_nm=6400,
        estimated_days=21,
        risk_level=RiskLevel.HIGH,
        cost_factor=1.0,
    ),

    # Cape of Good Hope alternative (Gulf → Europe)
    "gulf_to_europe_cape": ShippingRoute(
        id="gulf_to_europe_cape",
        name="Persian Gulf → Europe (Cape of Good Hope)",
        origin_region="Persian Gulf",
        destination_region="Northwest Europe",
        waypoints=[
            Waypoint(name="Ras Tanura", lat=26.6333, lon=50.1667),
            Waypoint(name="Strait of Hormuz", lat=26.5667, lon=56.2500),
            Waypoint(name="Arabian Sea", lat=15.0, lon=65.0),
            Waypoint(name="Mozambique Channel", lat=-15.0, lon=42.0),
            Waypoint(name="Cape of Good Hope", lat=-34.3568, lon=18.474),
            Waypoint(name="West Africa", lat=5.0, lon=-5.0),
            Waypoint(name="Rotterdam", lat=51.9244, lon=4.4777),
        ],
        chokepoints_traversed=["hormuz", "cape_good_hope"],
        distance_nm=11200,
        estimated_days=35,
        risk_level=RiskLevel.LOW,
        cost_factor=1.6,
        notes="Avoids Suez/Red Sea but +14 days transit, +60% cost",
    ),

    # Persian Gulf → East Asia via Cape
    "gulf_to_asia_cape": ShippingRoute(
        id="gulf_to_asia_cape",
        name="Persian Gulf → East Asia (Cape of Good Hope)",
        origin_region="Persian Gulf",
        destination_region="East Asia",
        waypoints=[
            Waypoint(name="Ras Tanura", lat=26.6333, lon=50.1667),
            Waypoint(name="Strait of Hormuz", lat=26.5667, lon=56.2500),
            Waypoint(name="Arabian Sea", lat=15.0, lon=65.0),
            Waypoint(name="Cape of Good Hope", lat=-34.3568, lon=18.474),
            Waypoint(name="South Atlantic", lat=-10.0, lon=5.0),
            Waypoint(name="South China Sea", lat=10.0, lon=115.0),
            Waypoint(name="Qingdao", lat=36.0667, lon=120.3833),
        ],
        chokepoints_traversed=["hormuz", "cape_good_hope"],
        distance_nm=12500,
        estimated_days=40,
        risk_level=RiskLevel.LOW,
        cost_factor=1.8,
        notes="Extreme detour, only for Malacca blockade scenarios",
    ),

    # West Africa → East Asia
    "west_africa_to_asia": ShippingRoute(
        id="west_africa_to_asia",
        name="West Africa → East Asia",
        origin_region="West Africa",
        destination_region="East Asia",
        waypoints=[
            Waypoint(name="Lagos", lat=6.4541, lon=3.3947),
            Waypoint(name="Cape of Good Hope", lat=-34.3568, lon=18.474),
            Waypoint(name="Indian Ocean", lat=-10.0, lon=70.0),
            Waypoint(name="Strait of Malacca", lat=2.5, lon=101.2),
            Waypoint(name="Shanghai", lat=31.2304, lon=121.4737),
        ],
        chokepoints_traversed=["cape_good_hope", "malacca"],
        distance_nm=11000,
        estimated_days=34,
        risk_level=RiskLevel.LOW,
        cost_factor=1.3,
    ),

    # Brazil → Europe
    "brazil_to_europe": ShippingRoute(
        id="brazil_to_europe",
        name="Brazil → Europe (Atlantic Direct)",
        origin_region="South America",
        destination_region="Northwest Europe",
        waypoints=[
            Waypoint(name="Santos", lat=-23.9608, lon=-46.3336),
            Waypoint(name="Mid-Atlantic", lat=10.0, lon=-25.0),
            Waypoint(name="Rotterdam", lat=51.9244, lon=4.4777),
        ],
        chokepoints_traversed=[],
        distance_nm=5800,
        estimated_days=18,
        risk_level=RiskLevel.LOW,
        cost_factor=1.0,
    ),

    # Russia → India (sanctions-era alternative)
    "russia_to_india": ShippingRoute(
        id="russia_to_india",
        name="Russia → India (via Suez)",
        origin_region="Black Sea / Baltic",
        destination_region="South Asia",
        waypoints=[
            Waypoint(name="Novorossiysk", lat=44.7237, lon=37.7687),
            Waypoint(name="Turkish Straits", lat=41.01, lon=29.0),
            Waypoint(name="Mediterranean", lat=35.0, lon=18.0),
            Waypoint(name="Suez Canal", lat=30.455, lon=32.35),
            Waypoint(name="Gulf of Aden", lat=12.5, lon=45.0),
            Waypoint(name="Sikka/Jamnagar", lat=22.45, lon=69.85),
        ],
        chokepoints_traversed=["turkish_straits", "suez", "bab_el_mandeb"],
        distance_nm=5200,
        estimated_days=18,
        risk_level=RiskLevel.MODERATE,
        cost_factor=1.2,
    ),
}


# ═══════════════════════════════════════════════════════════════════════════════
# OVERLAND / PIPELINE ALTERNATIVES  
# ═══════════════════════════════════════════════════════════════════════════════

OVERLAND_ALTERNATIVES = {
    "pipeline_iraq_turkey": ShippingRoute(
        id="pipeline_iraq_turkey",
        name="Iraq → Turkey (Kirkuk-Ceyhan Pipeline)",
        origin_region="Persian Gulf",
        destination_region="Mediterranean",
        waypoints=[
            Waypoint(name="Kirkuk, Iraq", lat=35.4681, lon=44.3922),
            Waypoint(name="Ceyhan, Turkey", lat=36.6834, lon=35.8118),
        ],
        chokepoints_traversed=[],
        distance_nm=600,
        estimated_days=2,
        transport_modes=[TransportMode.PIPELINE],
        risk_level=RiskLevel.MODERATE,
        cost_factor=0.8,
        notes="Bypasses Hormuz entirely. 1.65M bbl/day capacity.",
    ),

    "pipeline_uae_fujairah": ShippingRoute(
        id="pipeline_uae_fujairah",
        name="UAE Abu Dhabi → Fujairah Pipeline (ADCOP)",
        origin_region="Persian Gulf",
        destination_region="Indian Ocean",
        waypoints=[
            Waypoint(name="Habshan, Abu Dhabi", lat=23.85, lon=54.05),
            Waypoint(name="Fujairah Terminal", lat=25.1164, lon=56.3414),
        ],
        chokepoints_traversed=[],
        distance_nm=200,
        estimated_days=1,
        transport_modes=[TransportMode.PIPELINE],
        risk_level=RiskLevel.LOW,
        cost_factor=0.7,
        notes="Bypasses Hormuz. 1.5M bbl/day capacity. Already operational.",
    ),

    "sumed_pipeline": ShippingRoute(
        id="sumed_pipeline",
        name="SUMED Pipeline (Ain Sukhna → Sidi Kerir)",
        origin_region="Red Sea",
        destination_region="Mediterranean",
        waypoints=[
            Waypoint(name="Ain Sukhna", lat=29.5928, lon=32.3208),
            Waypoint(name="Sidi Kerir", lat=31.1125, lon=29.6472),
        ],
        chokepoints_traversed=[],
        distance_nm=200,
        estimated_days=1,
        transport_modes=[TransportMode.PIPELINE],
        risk_level=RiskLevel.LOW,
        cost_factor=0.9,
        notes="Bypasses Suez Canal. 2.5M bbl/day. Requires ship-to-pipeline transfer.",
    ),

    "druzhba_pipeline": ShippingRoute(
        id="druzhba_pipeline",
        name="Druzhba Pipeline (Russia → Central Europe)",
        origin_region="Russia",
        destination_region="Central Europe",
        waypoints=[
            Waypoint(name="Samara, Russia", lat=53.1959, lon=50.1002),
            Waypoint(name="Mozyr, Belarus", lat=52.0453, lon=29.2441),
            Waypoint(name="Schwedt, Germany", lat=53.0595, lon=14.2837),
        ],
        chokepoints_traversed=[],
        distance_nm=0,
        estimated_days=3,
        transport_modes=[TransportMode.PIPELINE],
        risk_level=RiskLevel.HIGH,
        cost_factor=0.6,
        notes="Subject to EU sanctions bypass restrictions",
    ),
}


# ═══════════════════════════════════════════════════════════════════════════════
# MICRO-DISTRIBUTION HUBS
# ═══════════════════════════════════════════════════════════════════════════════

DISTRIBUTION_HUBS = [
    {
        "id": "fujairah",
        "name": "Fujairah Oil Hub",
        "lat": 25.1164,
        "lon": 56.3414,
        "country": "UAE",
        "type": "oil_terminal",
        "storage_capacity_mbbls": 14,
        "capabilities": ["storage", "blending", "bunkering", "ship-to-ship-transfer"],
        "notes": "Largest oil storage hub outside Hormuz. Critical bypass point.",
    },
    {
        "id": "singapore",
        "name": "Singapore Trading Hub",
        "lat": 1.2644,
        "lon": 103.8200,
        "country": "Singapore",
        "type": "trading_hub",
        "storage_capacity_mbbls": 65,
        "capabilities": ["storage", "refining", "trading", "bunkering", "ship-to-ship-transfer"],
        "notes": "World's largest bunkering port & commodity trading hub.",
    },
    {
        "id": "rotterdam",
        "name": "Rotterdam / ARA Hub",
        "lat": 51.9244,
        "lon": 4.4777,
        "country": "Netherlands",
        "type": "refining_hub",
        "storage_capacity_mbbls": 40,
        "capabilities": ["storage", "refining", "pipeline-distribution", "inland-waterway"],
        "notes": "Europe's largest port, gateway to Northwest European market.",
    },
    {
        "id": "houston",
        "name": "Houston / USGC Hub",
        "lat": 29.7604,
        "lon": -95.3698,
        "country": "United States",
        "type": "refining_hub",
        "storage_capacity_mbbls": 55,
        "capabilities": ["storage", "refining", "pipeline-distribution", "export-terminal"],
        "notes": "Largest refining complex globally. Cushing pipeline nexus.",
    },
    {
        "id": "saldanha_bay",
        "name": "Saldanha Bay VLCC Terminal",
        "lat": -33.0094,
        "lon": 17.9290,
        "country": "South Africa",
        "type": "transfer_hub",
        "storage_capacity_mbbls": 7,
        "capabilities": ["floating-storage", "ship-to-ship-transfer", "VLCC-offloading"],
        "notes": "Key STS transfer point for Cape of Good Hope rerouting.",
    },
    {
        "id": "jebel_ali",
        "name": "Jebel Ali Free Zone",
        "lat": 25.0074,
        "lon": 55.0826,
        "country": "UAE",
        "type": "multimodal_hub",
        "storage_capacity_mbbls": 5,
        "capabilities": ["general-cargo", "container", "bulk", "re-export"],
        "notes": "Largest free trade zone in the Middle East. Sugar/grain re-export.",
    },
    {
        "id": "colombo",
        "name": "Colombo Transshipment Hub",
        "lat": 6.9271,
        "lon": 79.8612,
        "country": "Sri Lanka",
        "type": "transshipment_hub",
        "storage_capacity_mbbls": 2,
        "capabilities": ["transshipment", "bunkering", "general-cargo"],
        "notes": "Indian Ocean crossroads for alternative Malacca bypass.",
    },
    {
        "id": "tanjung_pelepas",
        "name": "Tanjung Pelepas (Malaysia)",
        "lat": 1.3659,
        "lon": 103.5457,
        "country": "Malaysia",
        "type": "container_hub",
        "storage_capacity_mbbls": 3,
        "capabilities": ["container", "transshipment", "split-cargo"],
        "notes": "Alternative to Singapore for split cargo strategies.",
    },
]


# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def get_all_chokepoints() -> list:
    """Return all chokepoints as a list of dicts."""
    return [cp.model_dump() for cp in CHOKEPOINTS.values()]


def get_all_routes() -> list:
    """Return all sea routes + overland alternatives."""
    all_routes = {**ROUTES, **OVERLAND_ALTERNATIVES}
    return [r.model_dump() for r in all_routes.values()]


def get_routes_through_chokepoint(chokepoint_id: str) -> list:
    """Return all routes that traverse a specific chokepoint."""
    affected = []
    all_routes = {**ROUTES, **OVERLAND_ALTERNATIVES}
    for route in all_routes.values():
        if chokepoint_id in route.chokepoints_traversed:
            affected.append(route.model_dump())
    return affected


def get_alternative_routes(blocked_chokepoints: list) -> list:
    """Return routes that do NOT traverse any of the blocked chokepoints."""
    blocked_set = set(blocked_chokepoints)
    alternatives = []
    all_routes = {**ROUTES, **OVERLAND_ALTERNATIVES}
    for route in all_routes.values():
        if not blocked_set.intersection(set(route.chokepoints_traversed)):
            alternatives.append(route.model_dump())
    return alternatives
