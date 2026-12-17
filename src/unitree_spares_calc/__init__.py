"""Zero-dependency Unitree G1/R1/Go2/B2 spare-parts lifecycle & TCO buffer calculator."""

from .calculator import (
    DEFAULT_DEMO_FLEET,
    SparesFinding,
    SparesLifecycleReport,
    SubsystemDemand,
    calculate_spares_lifecycle,
)

__all__ = [
    "DEFAULT_DEMO_FLEET",
    "SparesFinding",
    "SparesLifecycleReport",
    "SubsystemDemand",
    "calculate_spares_lifecycle",
]
__version__ = "1.0.0"
