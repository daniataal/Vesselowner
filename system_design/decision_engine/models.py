"""
Data models for the Decision Engine.
Defines Pydantic schemas for suppliers, buyers, routes, chokepoints, and rerouting plans.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum
from datetime import datetime


# ─── Enums ────────────────────────────────────────────────────────────────────

class CommodityType(str, Enum):
    CRUDE_OIL = "crude_oil"
    REFINED_PETROLEUM = "refined_petroleum"
    LNG = "lng"
    LPG = "lpg"
    SUGAR = "sugar"
    GRAIN = "grain"
    IRON_ORE = "iron_ore"
    COAL = "coal"
    CHEMICALS = "chemicals"
    GENERAL_CARGO = "general_cargo"


class RiskLevel(str, Enum):
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class ChokepointStatus(str, Enum):
    OPEN = "open"
    RESTRICTED = "restricted"
    CLOSED = "closed"


class TransportMode(str, Enum):
    SEA = "sea"
    PIPELINE = "pipeline"
    RAIL = "rail"
    TRUCK = "truck"
    MULTIMODAL = "multimodal"


class VerificationStatus(str, Enum):
    UNVERIFIED = "unverified"
    KYC_PENDING = "kyc_pending"
    VERIFIED = "verified"
    TRUSTED = "trusted"


class PaymentMethod(str, Enum):
    LC_SWIFT = "letter_of_credit_swift"
    WIRE_TRANSFER = "wire_transfer"
    ESCROW = "escrow"
    TRADE_FINANCE = "trade_finance"


# ─── Supplier / Buyer Models ──────────────────────────────────────────────────

class ContactInfo(BaseModel):
    email: Optional[str] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None


class Supplier(BaseModel):
    id: str
    company_name: str
    country: str
    country_iso: str
    region: str
    commodities: List[CommodityType]
    contact: ContactInfo
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    accepted_payment_methods: List[PaymentMethod] = [PaymentMethod.LC_SWIFT]
    annual_capacity_mt: Optional[float] = None  # Metric tons
    min_order_mt: Optional[float] = None
    notes: Optional[str] = None
    risk_score: float = Field(default=50.0, ge=0, le=100)
    third_party_inspectors: List[str] = []  # e.g. "SGS", "Bureau Veritas"


class Buyer(BaseModel):
    id: str
    company_name: str
    country: str
    country_iso: str
    region: str
    commodities_needed: List[CommodityType]
    contact: ContactInfo
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    preferred_payment_methods: List[PaymentMethod] = [PaymentMethod.LC_SWIFT]
    annual_demand_mt: Optional[float] = None
    notes: Optional[str] = None
    risk_score: float = Field(default=50.0, ge=0, le=100)


# ─── Route & Chokepoint Models ────────────────────────────────────────────────

class Waypoint(BaseModel):
    name: str
    lat: float
    lon: float


class Chokepoint(BaseModel):
    id: str
    name: str
    lat: float
    lon: float
    status: ChokepointStatus = ChokepointStatus.OPEN
    risk_level: RiskLevel = RiskLevel.LOW
    current_threat: Optional[str] = None
    daily_volume_barrels: Optional[float] = None
    alternatives: List[str] = []  # IDs of alternative routes
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class ShippingRoute(BaseModel):
    id: str
    name: str
    origin_region: str
    destination_region: str
    waypoints: List[Waypoint]
    chokepoints_traversed: List[str] = []  # Chokepoint IDs
    distance_nm: float
    estimated_days: float
    transport_modes: List[TransportMode] = [TransportMode.SEA]
    risk_level: RiskLevel = RiskLevel.LOW
    cost_factor: float = 1.0  # Multiplier relative to cheapest route
    notes: Optional[str] = None


# ─── Rerouting Models ────────────────────────────────────────────────────────

class ReroutingRequest(BaseModel):
    origin_region: str
    destination_region: str
    commodity: CommodityType
    volume_mt: float = 50000
    blocked_chokepoints: List[str] = []  # Chokepoint IDs that are closed


class RouteLeg(BaseModel):
    mode: TransportMode
    from_point: str
    to_point: str
    distance_nm: Optional[float] = None
    estimated_days: float
    cost_factor: float = 1.0
    notes: Optional[str] = None


class ReroutingPlan(BaseModel):
    plan_id: str
    route_name: str
    legs: List[RouteLeg]
    total_distance_nm: float
    total_estimated_days: float
    total_cost_factor: float
    risk_level: RiskLevel
    strategy: str  # e.g. "Cape of Good Hope bypass", "Split cargo via rail + sea"
    advantages: List[str]
    disadvantages: List[str]


class ReroutingResponse(BaseModel):
    status: str
    original_route: Optional[ShippingRoute] = None
    blocked_chokepoints: List[Chokepoint] = []
    alternative_plans: List[ReroutingPlan] = []
    recommendation: Optional[str] = None


# ─── Fraud Prevention Models ─────────────────────────────────────────────────

class FraudCheck(BaseModel):
    entity_name: str
    entity_type: str  # "supplier" or "buyer"
    checks_performed: List[str]
    red_flags: List[str]
    risk_assessment: RiskLevel
    recommendation: str


class DealVerification(BaseModel):
    deal_id: str
    supplier_id: str
    buyer_id: str
    commodity: CommodityType
    volume_mt: float
    payment_method: PaymentMethod
    inspection_company: Optional[str] = None
    lc_reference: Optional[str] = None
    storage_verified: bool = False
    kyc_supplier: bool = False
    kyc_buyer: bool = False
    fraud_check: Optional[FraudCheck] = None
