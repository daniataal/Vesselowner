"""
Supplier & Buyer directory — real-world commodity trading companies.
This data represents the "Network Layer" of the platform.
 
NOTE: Contact details are placeholder/representative. In production,
these would be populated via real KYC verification processes.
"""
from models import (
    Supplier, Buyer, ContactInfo, CommodityType,
    VerificationStatus, PaymentMethod
)


# ═══════════════════════════════════════════════════════════════════════════════
# SUPPLIERS (Exporters)
# ═══════════════════════════════════════════════════════════════════════════════

SUPPLIERS = [
    # ─── Middle East (Oil) ────────────────────────────────────────────────
    Supplier(
        id="aramco",
        company_name="Saudi Aramco",
        country="Saudi Arabia",
        country_iso="SAU",
        region="Middle East",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.LNG],
        contact=ContactInfo(
            email="commercial@aramco.com",
            phone="+966-13-880-0000",
            website="https://www.aramco.com",
            address="Dhahran, Saudi Arabia",
        ),
        verification_status=VerificationStatus.TRUSTED,
        accepted_payment_methods=[PaymentMethod.LC_SWIFT, PaymentMethod.TRADE_FINANCE],
        annual_capacity_mt=500_000_000,
        min_order_mt=100_000,
        notes="World's largest oil exporter. Government-owned. OSP pricing.",
        risk_score=10.0,
        third_party_inspectors=["SGS", "Bureau Veritas", "Intertek"],
    ),
    Supplier(
        id="adnoc",
        company_name="ADNOC (Abu Dhabi National Oil Co.)",
        country="United Arab Emirates",
        country_iso="ARE",
        region="Middle East",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.LNG, CommodityType.LPG],
        contact=ContactInfo(
            email="commercial@adnoc.ae",
            phone="+971-2-602-0000",
            website="https://www.adnoc.ae",
            address="Abu Dhabi, UAE",
        ),
        verification_status=VerificationStatus.TRUSTED,
        accepted_payment_methods=[PaymentMethod.LC_SWIFT, PaymentMethod.TRADE_FINANCE],
        annual_capacity_mt=160_000_000,
        min_order_mt=50_000,
        notes="UAE state oil company. Fujairah bypass pipeline operator.",
        risk_score=12.0,
        third_party_inspectors=["SGS", "Bureau Veritas"],
    ),
    Supplier(
        id="knpc",
        company_name="Kuwait National Petroleum Company",
        country="Kuwait",
        country_iso="KWT",
        region="Middle East",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM],
        contact=ContactInfo(
            email="commercial@knpc.com.kw",
            phone="+965-2398-9111",
            website="https://www.knpc.com",
            address="Kuwait City, Kuwait",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_capacity_mt=135_000_000,
        risk_score=15.0,
        third_party_inspectors=["SGS"],
    ),
    Supplier(
        id="nioc",
        company_name="National Iranian Oil Company (NIOC)",
        country="Iran",
        country_iso="IRN",
        region="Middle East",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.LNG],
        contact=ContactInfo(
            website="https://www.nioc.ir",
            address="Tehran, Iran",
        ),
        verification_status=VerificationStatus.UNVERIFIED,
        annual_capacity_mt=120_000_000,
        notes="SANCTIONED in many jurisdictions. Extreme compliance risk.",
        risk_score=95.0,
    ),
    Supplier(
        id="iraq_somo",
        company_name="SOMO (State Oil Marketing Org.)",
        country="Iraq",
        country_iso="IRQ",
        region="Middle East",
        commodities=[CommodityType.CRUDE_OIL],
        contact=ContactInfo(
            email="info@somo.gov.iq",
            phone="+964-1-718-0091",
            website="https://www.somooil.gov.iq",
            address="Baghdad, Iraq",
        ),
        verification_status=VerificationStatus.VERIFIED,
        annual_capacity_mt=200_000_000,
        min_order_mt=100_000,
        notes="Basra Light grade. Kirkuk-Ceyhan pipeline access.",
        risk_score=35.0,
        third_party_inspectors=["SGS", "Saybolt"],
    ),

    # ─── Trading Houses (Global) ─────────────────────────────────────────
    Supplier(
        id="vitol",
        company_name="Vitol Group",
        country="Netherlands",
        country_iso="NLD",
        region="Global Trader",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.LNG, CommodityType.SUGAR],
        contact=ContactInfo(
            email="trading@vitol.com",
            phone="+41-22-322-1111",
            website="https://www.vitol.com",
            address="Geneva, Switzerland / Rotterdam, Netherlands",
        ),
        verification_status=VerificationStatus.TRUSTED,
        accepted_payment_methods=[PaymentMethod.LC_SWIFT, PaymentMethod.TRADE_FINANCE, PaymentMethod.WIRE_TRANSFER],
        annual_capacity_mt=300_000_000,
        min_order_mt=5_000,
        notes="World's largest independent oil trader. Flexible on lot sizes.",
        risk_score=8.0,
        third_party_inspectors=["SGS", "Bureau Veritas", "Intertek", "Saybolt"],
    ),
    Supplier(
        id="trafigura",
        company_name="Trafigura Group",
        country="Singapore",
        country_iso="SGP",
        region="Global Trader",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.CHEMICALS, CommodityType.IRON_ORE, CommodityType.COAL],
        contact=ContactInfo(
            email="enquiries@trafigura.com",
            phone="+65-6319-2960",
            website="https://www.trafigura.com",
            address="Singapore",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_capacity_mt=250_000_000,
        min_order_mt=5_000,
        notes="Second-largest independent oil trader. Strong African operations.",
        risk_score=10.0,
        third_party_inspectors=["SGS", "Bureau Veritas", "Intertek"],
    ),
    Supplier(
        id="glencore",
        company_name="Glencore International AG",
        country="Switzerland",
        country_iso="CHE",
        region="Global Trader",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.COAL, CommodityType.GRAIN, CommodityType.SUGAR, CommodityType.CHEMICALS],
        contact=ContactInfo(
            email="info@glencore.com",
            phone="+41-41-709-2000",
            website="https://www.glencore.com",
            address="Baar, Switzerland",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_capacity_mt=220_000_000,
        notes="Largest commodity trading firm. Mining + trading integrated.",
        risk_score=12.0,
        third_party_inspectors=["SGS", "Bureau Veritas", "Intertek"],
    ),
    Supplier(
        id="gunvor",
        company_name="Gunvor Group",
        country="Switzerland",
        country_iso="CHE",
        region="Global Trader",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.LNG],
        contact=ContactInfo(
            email="info@gunvorgroup.com",
            website="https://www.gunvorgroup.com",
            address="Geneva, Switzerland",
        ),
        verification_status=VerificationStatus.VERIFIED,
        annual_capacity_mt=100_000_000,
        risk_score=18.0,
        third_party_inspectors=["SGS", "Bureau Veritas"],
    ),
    Supplier(
        id="mercuria",
        company_name="Mercuria Energy Group",
        country="Switzerland",
        country_iso="CHE",
        region="Global Trader",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.LNG, CommodityType.COAL],
        contact=ContactInfo(
            email="info@mercuria.com",
            website="https://www.mercuria.com",
            address="Geneva, Switzerland",
        ),
        verification_status=VerificationStatus.VERIFIED,
        annual_capacity_mt=80_000_000,
        risk_score=15.0,
        third_party_inspectors=["SGS"],
    ),

    # ─── Americas (Oil) ──────────────────────────────────────────────────
    Supplier(
        id="exxonmobil",
        company_name="ExxonMobil",
        country="United States",
        country_iso="USA",
        region="Americas",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.LNG, CommodityType.CHEMICALS],
        contact=ContactInfo(
            email="investor.relations@exxonmobil.com",
            website="https://corporate.exxonmobil.com",
            address="Spring, Texas, USA",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_capacity_mt=200_000_000,
        risk_score=5.0,
        third_party_inspectors=["SGS", "Bureau Veritas", "Intertek"],
    ),
    Supplier(
        id="petrobras",
        company_name="Petrobras (Petróleo Brasileiro S.A.)",
        country="Brazil",
        country_iso="BRA",
        region="Americas",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM],
        contact=ContactInfo(
            email="comercializacao@petrobras.com.br",
            website="https://petrobras.com.br",
            address="Rio de Janeiro, Brazil",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_capacity_mt=140_000_000,
        notes="Pre-salt deep-water crude. Santos-basin heavy grades.",
        risk_score=15.0,
        third_party_inspectors=["SGS", "Bureau Veritas"],
    ),

    # ─── Africa ───────────────────────────────────────────────────────────
    Supplier(
        id="nnpc",
        company_name="NNPC (Nigerian National Petroleum Corp.)",
        country="Nigeria",
        country_iso="NGA",
        region="West Africa",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.LNG],
        contact=ContactInfo(
            email="info@nnpcgroup.com",
            website="https://www.nnpcgroup.com",
            address="Abuja, Nigeria",
        ),
        verification_status=VerificationStatus.VERIFIED,
        annual_capacity_mt=90_000_000,
        notes="Bonny Light grade. High piracy risk in Gulf of Guinea.",
        risk_score=45.0,
        third_party_inspectors=["SGS", "Bureau Veritas"],
    ),

    # ─── Russia ───────────────────────────────────────────────────────────
    Supplier(
        id="rosneft",
        company_name="Rosneft Oil Company",
        country="Russia",
        country_iso="RUS",
        region="Russia/CIS",
        commodities=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM],
        contact=ContactInfo(
            website="https://www.rosneft.com",
            address="Moscow, Russia",
        ),
        verification_status=VerificationStatus.UNVERIFIED,
        annual_capacity_mt=230_000_000,
        notes="SANCTIONS APPLY in EU/US/UK. Price cap compliance required.",
        risk_score=85.0,
    ),

    # ─── Sugar Suppliers ──────────────────────────────────────────────────
    Supplier(
        id="copersucar",
        company_name="Copersucar S.A.",
        country="Brazil",
        country_iso="BRA",
        region="Americas",
        commodities=[CommodityType.SUGAR],
        contact=ContactInfo(
            email="comercial@copersucar.com.br",
            website="https://www.copersucar.com.br",
            address="São Paulo, Brazil",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_capacity_mt=10_000_000,
        min_order_mt=1_000,
        notes="World's largest sugar trader. Both raw and refined.",
        risk_score=8.0,
        third_party_inspectors=["SGS", "Bureau Veritas", "Control Union"],
    ),
    Supplier(
        id="czarnikow",
        company_name="Czarnikow Group",
        country="United Kingdom",
        country_iso="GBR",
        region="Global Trader",
        commodities=[CommodityType.SUGAR],
        contact=ContactInfo(
            email="sugar@czarnikow.com",
            website="https://www.czarnikow.com",
            address="London, United Kingdom",
        ),
        verification_status=VerificationStatus.VERIFIED,
        annual_capacity_mt=5_000_000,
        min_order_mt=500,
        notes="One of the oldest sugar trading houses. Since 1861.",
        risk_score=8.0,
    ),

    # ─── Grain / Bulk ─────────────────────────────────────────────────────
    Supplier(
        id="cargill",
        company_name="Cargill, Incorporated",
        country="United States",
        country_iso="USA",
        region="Global Trader",
        commodities=[CommodityType.GRAIN, CommodityType.SUGAR],
        contact=ContactInfo(
            email="info@cargill.com",
            website="https://www.cargill.com",
            address="Wayzata, Minnesota, USA",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_capacity_mt=100_000_000,
        risk_score=5.0,
        third_party_inspectors=["SGS", "Bureau Veritas", "Intertek"],
    ),
]


# ═══════════════════════════════════════════════════════════════════════════════
# BUYERS (Importers)
# ═══════════════════════════════════════════════════════════════════════════════

BUYERS = [
    # ─── East Asia ────────────────────────────────────────────────────────
    Buyer(
        id="sinopec",
        company_name="Sinopec Group (China Petrochemical Corp.)",
        country="China",
        country_iso="CHN",
        region="East Asia",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.LNG],
        contact=ContactInfo(
            email="ir@sinopec.com",
            website="http://www.sinopecgroup.com",
            address="Beijing, China",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=300_000_000,
        risk_score=12.0,
    ),
    Buyer(
        id="petrochina",
        company_name="PetroChina / CNPC",
        country="China",
        country_iso="CHN",
        region="East Asia",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.LNG],
        contact=ContactInfo(
            website="http://www.cnpc.com.cn",
            address="Beijing, China",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=200_000_000,
        risk_score=12.0,
    ),
    Buyer(
        id="jxtg",
        company_name="ENEOS Holdings (Japan)",
        country="Japan",
        country_iso="JPN",
        region="East Asia",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.LNG, CommodityType.REFINED_PETROLEUM],
        contact=ContactInfo(
            website="https://www.hd.eneos.co.jp/english/",
            address="Tokyo, Japan",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=100_000_000,
        risk_score=5.0,
    ),
    Buyer(
        id="sk_energy",
        company_name="SK Innovation / SK Energy",
        country="South Korea",
        country_iso="KOR",
        region="East Asia",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.CHEMICALS],
        contact=ContactInfo(
            website="https://eng.skinnovation.com",
            address="Seoul, South Korea",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=60_000_000,
        risk_score=8.0,
    ),

    # ─── South Asia ───────────────────────────────────────────────────────
    Buyer(
        id="reliance",
        company_name="Reliance Industries Limited",
        country="India",
        country_iso="IND",
        region="South Asia",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM, CommodityType.CHEMICALS],
        contact=ContactInfo(
            email="investor.relations@ril.com",
            website="https://www.ril.com",
            address="Mumbai, India",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=70_000_000,
        notes="Jamnagar refinery — world's largest single-site refinery.",
        risk_score=10.0,
    ),
    Buyer(
        id="iocl",
        company_name="Indian Oil Corporation Limited (IOCL)",
        country="India",
        country_iso="IND",
        region="South Asia",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.LNG],
        contact=ContactInfo(
            website="https://iocl.com",
            address="New Delhi, India",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=80_000_000,
        risk_score=12.0,
    ),

    # ─── Europe ───────────────────────────────────────────────────────────
    Buyer(
        id="bp",
        company_name="BP plc",
        country="United Kingdom",
        country_iso="GBR",
        region="Europe",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.LNG, CommodityType.REFINED_PETROLEUM],
        contact=ContactInfo(
            website="https://www.bp.com",
            address="London, United Kingdom",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=120_000_000,
        risk_score=5.0,
    ),
    Buyer(
        id="total",
        company_name="TotalEnergies SE",
        country="France",
        country_iso="FRA",
        region="Europe",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.LNG, CommodityType.REFINED_PETROLEUM],
        contact=ContactInfo(
            website="https://totalenergies.com",
            address="Paris, France",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=100_000_000,
        risk_score=5.0,
    ),

    # ─── Americas ─────────────────────────────────────────────────────────
    Buyer(
        id="valero",
        company_name="Valero Energy Corporation",
        country="United States",
        country_iso="USA",
        region="Americas",
        commodities_needed=[CommodityType.CRUDE_OIL, CommodityType.REFINED_PETROLEUM],
        contact=ContactInfo(
            website="https://www.valero.com",
            address="San Antonio, Texas, USA",
        ),
        verification_status=VerificationStatus.TRUSTED,
        annual_demand_mt=90_000_000,
        notes="Largest independent refiner in the world.",
        risk_score=5.0,
    ),

    # ─── Sugar Buyers ─────────────────────────────────────────────────────
    Buyer(
        id="al_khaleej_sugar",
        company_name="Al Khaleej Sugar Co. (Al Ghurair)",
        country="United Arab Emirates",
        country_iso="ARE",
        region="Middle East",
        commodities_needed=[CommodityType.SUGAR],
        contact=ContactInfo(
            email="info@alkhaleejsugar.com",
            website="https://www.alkhaleejsugar.com",
            address="Dubai, UAE",
        ),
        verification_status=VerificationStatus.VERIFIED,
        annual_demand_mt=3_000_000,
        notes="World's largest standalone sugar refinery. Jebel Ali based.",
        risk_score=10.0,
    ),
    Buyer(
        id="wilmar",
        company_name="Wilmar International",
        country="Singapore",
        country_iso="SGP",
        region="Southeast Asia",
        commodities_needed=[CommodityType.SUGAR, CommodityType.GRAIN],
        contact=ContactInfo(
            website="https://www.wilmar-international.com",
            address="Singapore",
        ),
        verification_status=VerificationStatus.VERIFIED,
        annual_demand_mt=5_000_000,
        risk_score=8.0,
    ),
]


# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def get_all_suppliers() -> list:
    return [s.model_dump() for s in SUPPLIERS]

def get_all_buyers() -> list:
    return [b.model_dump() for b in BUYERS]

def get_suppliers_by_commodity(commodity: str) -> list:
    return [s.model_dump() for s in SUPPLIERS if commodity in [c.value for c in s.commodities]]

def get_buyers_by_commodity(commodity: str) -> list:
    return [b.model_dump() for b in BUYERS if commodity in [c.value for c in b.commodities_needed]]

def get_supplier_by_id(supplier_id: str):
    for s in SUPPLIERS:
        if s.id == supplier_id:
            return s.model_dump()
    return None

def get_buyer_by_id(buyer_id: str):
    for b in BUYERS:
        if b.id == buyer_id:
            return b.model_dump()
    return None
