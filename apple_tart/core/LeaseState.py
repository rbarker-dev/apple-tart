# LeaseState is an string-based enum class
from enum import StrEnum


class LeaseState(StrEnum):
    ACTIVE = "active"
    RELEASED = "released"
    EXPIRED = "expired"
    PENDING = "pending"
    PROVISIONING = "provisioning"
    RESERVED = "reserved"
    FAILED = "failed"


TERMINAL = frozenset({LeaseState.RELEASED, LeaseState.EXPIRED})
