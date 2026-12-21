from datetime import datetime, timedelta

from .Clock import Clock
from .Host import Host


class Lease:
    def __init__(self, host: Host, clock: Clock, ttl: timedelta):
        self.host = host
        self.clock = clock if clock is not None else Clock()
        self.ttl = ttl
        self.expiration = self.clock.now + ttl

    @property
    def host(self) -> Host:
        return self._host

    @host.setter
    def host(self, value: Host):
        self._host = value

    @property
    def clock(self) -> Clock:
        return self._clock

    @clock.setter
    def clock(self, value: Clock):
        self._clock = value

    @property
    def ttl(self) -> timedelta:
        return self._ttl

    @ttl.setter
    def ttl(self, value: timedelta):
        self._ttl = value
        self._expiration = self._clock.now + self._ttl

    @property
    def expiration(self) -> datetime:
        return self._expiration

    @expiration.setter
    def expiration(self, value: datetime):
        self._expiration = value
