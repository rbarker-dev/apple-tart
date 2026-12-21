from dataclasses import dataclass
from datetime import datetime

from apple_tart.core.LeaseState import LeaseState


@dataclass
class Lease:
    id: str
    slot_id: str
    token: int
    state: LeaseState
    created_at: datetime
    updated_at: datetime
