"""Pure-Python Unitree G1/R1/Go2/B2 actuator, footpad, LiDAR, battery & TCO calculator."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any, Dict, List, Optional


PLATFORMS = {"g1", "r1", "go2", "b2"}
HUMANOID_PLATFORMS = {"g1", "r1"}
SURFACE_FACTORS = {"indoor_mat": 0.70, "concrete": 1.00, "gravel_outdoor": 1.45}
DUST_FACTORS = {"clean_lab": 1.00, "venue_stage": 1.15, "industrial_dust": 1.40}
LIDAR_MODELS = {"l1_uart", "l1_eth", "mid360_eth", "none"}

DEFAULT_DEMO_FLEET: Dict[str, Any] = {
    "fleet_id": "b2_industrial_patrol_fleet_demo",
    "platform": "b2",
    "fleet_size": 4,
    "annual_operating_hours_per_unit": 900.0,
    "annual_cycles_per_unit": 360.0,
    "rated_battery_cycles": 500.0,
    "battery_wh": 2250.0,
    "surface_type": "concrete",
    "dust_tier": "industrial_dust",
    "torque_duty_factor": 1.15,
    "lidar_model": "mid360_eth",
    "strict_uptime": True,
    "spares_on_hand": {
        "footpads": 4,
        "actuators": 1,
        "lidar_modules": 1,
        "batteries": 4,
    },
    "part_quotes": {
        "footpads": {
            "pricing_mode": "user_quote",
            "unit_price_usd": 100.0,
            "quote_source": "synthetic_tco_draft_replace_with_rfq",
            "preowned_eligible": False,
        },
        "actuators": {
            "pricing_mode": "custom_quote_only",
            "unit_price_usd": None,
        },
        "lidar_modules": {
            "pricing_mode": "user_quote",
            "unit_price_usd": 1200.0,
            "quote_source": "synthetic_tco_draft_replace_with_rfq",
            "preowned_eligible": True,
            "preowned_unit_price_usd": 900.0,
        },
        "batteries": {
            "pricing_mode": "user_quote",
            "unit_price_usd": 2000.0,
            "quote_source": "synthetic_tco_draft_replace_with_rfq",
            "preowned_eligible": True,
            "preowned_unit_price_usd": 1500.0,
        },
    },
}


@dataclass(frozen=True)
class SubsystemDemand:
    """Computed annual demand, minimum shelf buffer, and stock gap for one subsystem."""

    subsystem: str
    projected_annual_replacements: int
    recommended_shelf_buffer: int
    on_hand: int
    deficit: int
    pricing_mode: str
    quoted_annual_usd: Optional[float]
    preowned_alt_annual_usd: Optional[float]


@dataclass(frozen=True)
class SparesFinding:
    """Single deterministic spares readiness or TCO compliance finding."""

    code: str
    severity: str
    message: str
    remediation: str


@dataclass(frozen=True)
class SparesLifecycleReport:
    """Structured annual wear, shelf buffer, and optional TCO report."""

    fleet_id: str
    platform: str
    fleet_size: int
    status: str
    custom_quote_only_lines: int
    quoted_annual_spares_usd: float
    preowned_alt_spares_usd: float
    preowned_savings_usd: float
    subsystems: List[SubsystemDemand]
    findings: List[SparesFinding]

    def to_dict(self) -> Dict[str, Any]:
        payload = asdict(self)
        payload["subsystems"] = [asdict(item) for item in self.subsystems]
        payload["findings"] = [asdict(item) for item in self.findings]
        return payload


def _finite_num(value: Any, name: str, allow_zero: bool = True) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite number")
    num = float(value)
    if not math.isfinite(num):
        raise ValueError(f"{name} must be finite (got {value!r})")
    if allow_zero and num < 0.0:
        raise ValueError(f"{name} must be >= 0")
    if not allow_zero and num <= 0.0:
        raise ValueError(f"{name} must be > 0")
    return num


def _resolve_quote(
    quotes: Dict[str, Any],
    key: str,
    qty_needed: int,
) -> tuple[str, Optional[float], Optional[float]]:
    raw = quotes.get(key)
    if not isinstance(raw, dict):
        return "custom_quote_only", None, None
    mode = str(raw.get("pricing_mode") or "custom_quote_only").strip().lower()
    if mode not in {"user_quote", "custom_quote_only"}:
        raise ValueError(f"part_quotes.{key}.pricing_mode must be 'user_quote' or 'custom_quote_only'")
    price_raw = raw.get("unit_price_usd")
    if mode == "custom_quote_only" and price_raw is None:
        return "custom_quote_only", None, None
    if price_raw is None:
        raise ValueError(f"part_quotes.{key} with pricing_mode='user_quote' requires unit_price_usd")
    unit_price = _finite_num(price_raw, f"part_quotes.{key}.unit_price_usd", allow_zero=False)
    quoted = round(unit_price * qty_needed, 2)
    if bool(raw.get("preowned_eligible", False)):
        alt_raw = raw.get("preowned_unit_price_usd")
        if alt_raw is None:
            raise ValueError(f"part_quotes.{key}.preowned_unit_price_usd required when preowned_eligible=True")
        alt_price = _finite_num(alt_raw, f"part_quotes.{key}.preowned_unit_price_usd", allow_zero=False)
        alt_total = round(alt_price * qty_needed, 2)
    else:
        alt_total = quoted
    return mode, quoted, alt_total


def calculate_spares_lifecycle(manifest: Dict[str, Any]) -> SparesLifecycleReport:
    """Compute annual wear replacements, shelf buffer deficits, and user-quoted TCO."""
    if not isinstance(manifest, dict):
        raise ValueError("manifest must be a JSON object")

    fleet_id = str(manifest.get("fleet_id") or "unnamed_fleet").strip()
    platform = str(manifest.get("platform") or "").strip().lower()
    if platform not in PLATFORMS:
        raise ValueError(f"unsupported platform {platform!r}; expected one of {sorted(PLATFORMS)}")

    fleet_num = _finite_num(manifest.get("fleet_size"), "fleet_size", allow_zero=False)
    if int(fleet_num) != fleet_num:
        raise ValueError("fleet_size must be an integer")
    fleet_size = int(fleet_num)

    annual_hours = _finite_num(manifest.get("annual_operating_hours_per_unit", 600.0), "annual_operating_hours_per_unit")
    annual_cycles = _finite_num(manifest.get("annual_cycles_per_unit", 200.0), "annual_cycles_per_unit")
    rated_cycles = _finite_num(manifest.get("rated_battery_cycles", 500.0), "rated_battery_cycles", allow_zero=False)
    battery_wh = _finite_num(manifest.get("battery_wh", 295.0), "battery_wh", allow_zero=False)
    torque_duty = _finite_num(manifest.get("torque_duty_factor", 1.0), "torque_duty_factor", allow_zero=False)

    surface = str(manifest.get("surface_type") or "concrete").strip().lower()
    dust = str(manifest.get("dust_tier") or "clean_lab").strip().lower()
    lidar_model = str(manifest.get("lidar_model") or "l1_uart").strip().lower()
    if surface not in SURFACE_FACTORS:
        raise ValueError(f"unsupported surface_type {surface!r}")
    if dust not in DUST_FACTORS:
        raise ValueError(f"unsupported dust_tier {dust!r}")
    if lidar_model not in LIDAR_MODELS:
        raise ValueError(f"unsupported lidar_model {lidar_model!r}")

    strict_uptime = bool(manifest.get("strict_uptime", True))
    on_hand_raw = manifest.get("spares_on_hand") or {}
    if not isinstance(on_hand_raw, dict):
        raise ValueError("spares_on_hand must be an object")
    quotes_raw = manifest.get("part_quotes") or {}
    if not isinstance(quotes_raw, dict):
        raise ValueError("part_quotes must be an object")

    surface_k = SURFACE_FACTORS[surface]
    dust_k = DUST_FACTORS[dust]

    # 1. Footpads (pair for humanoids, 4-pad set for quadrupeds)
    footpad_base_hr = 500.0 if platform in HUMANOID_PLATFORMS else 600.0
    footpad_eff_hr = footpad_base_hr / surface_k
    footpad_annual = int(math.ceil((fleet_size * annual_hours) / footpad_eff_hr)) if annual_hours > 0 else 0
    footpad_buf = max(1, int(math.ceil(fleet_size / 2.0)))

    # 2. Actuators / Reducers
    act_base_hr = 2600.0 if platform in HUMANOID_PLATFORMS else 3000.0
    act_eff_hr = act_base_hr / (dust_k * torque_duty)
    act_annual = int(math.ceil((fleet_size * annual_hours) / act_eff_hr)) if annual_hours > 0 else 0
    act_buf = 2 if fleet_size >= 5 else (1 if fleet_size >= 2 else 0)

    # 3. LiDAR module
    if lidar_model == "none":
        lidar_annual = 0
        lidar_buf = 0
    else:
        lidar_eff_hr = 4500.0 / dust_k
        lidar_annual = int(math.ceil((fleet_size * annual_hours) / lidar_eff_hr)) if annual_hours > 0 else 0
        lidar_buf = 1 if fleet_size >= 3 else 0

    # 4. Battery packs
    bat_annual = int(math.ceil((fleet_size * annual_cycles) / rated_cycles)) if annual_cycles > 0 else 0
    bat_buf = fleet_size

    plan = [
        ("footpads", footpad_annual, footpad_buf),
        ("actuators", act_annual, act_buf),
        ("lidar_modules", lidar_annual, lidar_buf),
        ("batteries", bat_annual, bat_buf),
    ]

    subsystems: List[SubsystemDemand] = []
    findings: List[SparesFinding] = []
    custom_quote_lines = 0
    quoted_total = 0.0
    preowned_total = 0.0

    for name, ann, buf in plan:
        oh = int(_finite_num(on_hand_raw.get(name, 0), f"spares_on_hand.{name}"))
        deficit = max(0, buf - oh)
        qty_for_budget = max(ann, deficit)
        mode, q_usd, alt_usd = _resolve_quote(quotes_raw, name, qty_for_budget)
        if q_usd is None and qty_for_budget > 0:
            custom_quote_lines += 1
        elif q_usd is not None:
            quoted_total += q_usd
            preowned_total += alt_usd if alt_usd is not None else q_usd

        subsystems.append(
            SubsystemDemand(
                subsystem=name,
                projected_annual_replacements=ann,
                recommended_shelf_buffer=buf,
                on_hand=oh,
                deficit=deficit,
                pricing_mode=mode,
                quoted_annual_usd=q_usd,
                preowned_alt_annual_usd=alt_usd,
            )
        )

        if deficit > 0:
            sev = "REJECT" if (strict_uptime and name in {"actuators", "batteries"}) else "WARN"
            findings.append(
                SparesFinding(
                    code=f"SPARES_BUFFER_DEFICIT_{name.upper()}",
                    severity=sev,
                    message=f"On-hand '{name}'={oh} is below recommended shelf buffer {buf} (deficit={deficit}).",
                    remediation=f"Stock at least {deficit} additional '{name}' spare(s) for uninterrupted fleet operation.",
                )
            )

    if custom_quote_lines > 0:
        findings.append(
            SparesFinding(
                code="CUSTOM_QUOTE_SPARES_PRESENT",
                severity="WARN",
                message=f"{custom_quote_lines} spare subsystem(s) use 'custom_quote_only' without user RFQ price.",
                remediation="Obtain formal spare-parts proforma quote via lllrobots.com or 48-pt inspected units via robotandpet.com.",
            )
        )

    if dust == "industrial_dust" and lidar_model != "none":
        findings.append(
            SparesFinding(
                code="INDUSTRIAL_DUST_LIDAR_LENS_CARE",
                severity="WARN",
                message="Industrial dust tier accelerates optical window abrasion and bearing dust ingress.",
                remediation="Add replaceable optical guards and shorten seal inspection intervals; confirm IP67 vs B2-Ex separately.",
            )
        )

    if battery_wh > 300.0 and (bat_annual > 0 or bat_buf > 0):
        findings.append(
            SparesFinding(
                code="HIGH_WH_SPARE_BATTERY_UN383_CAO",
                severity="WARN",
                message=f"Spare packs at {battery_wh:.0f} Wh (>300 Wh) ship under Class 9 UN38.3 PI965 <=30% SoC CAO.",
                remediation="Consolidate spare pack air-freight under UN38.3 DG booking instead of last-minute courier dispatch.",
            )
        )

    severities = {item.severity for item in findings}
    if "REJECT" in severities:
        status = "REJECT"
    elif "WARN" in severities:
        status = "WARN"
    else:
        status = "PASS"

    return SparesLifecycleReport(
        fleet_id=fleet_id,
        platform=platform,
        fleet_size=fleet_size,
        status=status,
        custom_quote_only_lines=custom_quote_lines,
        quoted_annual_spares_usd=round(quoted_total, 2),
        preowned_alt_spares_usd=round(preowned_total, 2),
        preowned_savings_usd=round(max(0.0, quoted_total - preowned_total), 2),
        subsystems=subsystems,
        findings=findings,
    )
