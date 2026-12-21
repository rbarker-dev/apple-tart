from datetime import datetime, timedelta

from Clock import Clock
from Host import Host


class Lease:
    def __init__(self, host: Host, clock: Clock, ttl: timedelta):
        self._host = host
        self._clock = clock
        self._ttl = ttl
        self._expiration = clock.now() + ttl

    @property
    def host(self):
        return self._host

    @host.setter
    def host(self, value: Host):
        self._host = value

    @property
    def clock(self):
        return self._clock

    @clock.setter
    def clock(self, value: Clock):
        self._clock = value

    @property
    def ttl(self):
        return self._ttl

    @ttl.setter
    def ttl(self, value: timedelta):
        self._ttl = value
        self._expiration = self._clock.now() + self._ttl

    @property
    def expiration(self):
        return self._expiration

    @expiration.setter
    def expiration(self, value: datetime):
        self._expiration = value
