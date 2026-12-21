from datetime import timedelta

from apple_tart.core.Host import Host


class LeaseRequest:
    def __init__(self, host: Host, ttl: timedelta):
        self.host = host
        self.ttl = ttl

    @property
    def host(self) -> Host:
        return self._host

    @host.setter
    def host(self, value: Host) -> None:
        self._host = value

    @property
    def ttl(self) -> timedelta:
        return self._ttl

    @ttl.setter
    def ttl(self, value: timedelta) -> None:
        self._ttl = value
