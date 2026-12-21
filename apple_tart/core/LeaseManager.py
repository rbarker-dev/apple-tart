# LeaseManager handles the management (acquisition, release, expiration)
# of leases for apple-tart resources.
from datetime import timedelta

from apple_tart.core import Clock, Host, Lease, LeaseRequest


class LeaseManager:
    def __init__(self, hosts: list[Host], clock: Clock, ttl: timedelta):  # type: ignore
        # Initialize the lease manager
        self.leases = {}
        self.hosts = hosts
        self.clock = clock
        self.ttl = ttl

    def acquire(self, request: LeaseRequest, idempotency_key: str) -> Lease:
        return Lease(request.host, self.clock, self.ttl)

    def renew(self, lease_id: str, token: int) -> Lease:
        return Lease(self.leases[lease_id].host, self.clock, self.ttl)

    def release(self, lease_id: str) -> Lease:
        return Lease(self.leases[lease_id].host, self.clock, self.ttl)

    def expire_due(self) -> list[Lease]:  # type: ignore
        return []

    def confirm_deleted(self, slot_id: str, token: int) -> None:
        pass

    #### Properties
    @property
    def leases(self) -> dict:
        return self._leases

    @leases.setter
    def leases(self, value: dict):
        self._leases = value

    @property
    def hosts(self) -> list[Host]:  # type: ignore
        return self._hosts

    @hosts.setter
    def hosts(self, value: list[Host]):  # type: ignore
        self._hosts = value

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
