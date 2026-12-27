from dataclasses import dataclass, field
from datetime import timedelta

from apple_tart.core.Host import Host


@dataclass
class LeaseRequest:
    host: Host
    ttl: timedelta = field(default=timedelta(seconds=-1))
