# Custom error classes for apple-tart core modules

# Lease-related errors for apple-tart
class LeaseError(Exception):
    """Base class for lease-related errors."""

    def __init__(self, message: str = "") -> None:
        super().__init__(message)


# Slot-related errors
class SlotError(Exception):
    """Base class for slot-related errors."""

    def __init__(self, message: str = "") -> None:
        super().__init__(message)


# Host related errors
class HostError(Exception):
    """Base class for host-related errors."""

    def __init__(self, message: str = "") -> None:
        super().__init__(message)


# LeaseManager-Related Errors
class LeaseManagerError(Exception):
    """Base class for lease manager-related errors."""

    def __init__(self, message: str = "") -> None:
        super().__init__(message)
