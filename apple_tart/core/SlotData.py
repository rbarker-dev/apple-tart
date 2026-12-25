# SlotState is an string-based enum class
from enum import Enum, StrEnum


class SlotState(StrEnum):
    AVAILABLE = "available"  # Slot is available for use
    OCCUPIED = "occupied"  # Slot is currently in use
    MAINTENANCE = "maintenance"  # Slot is under maintenance
    RESERVED = "reserved"  # Slot is reserved for future use
    TEAR_DOWN = "tear_down"  # Slot is being torn down


class SlotID(Enum):
    SLOT_1 = 1
    SLOT_2 = 2
    COUNT = 2
