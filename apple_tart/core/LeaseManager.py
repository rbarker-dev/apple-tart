# LeaseManager handles the management (acquisition, release, expiration)
# of leases for apple-tart resources.
from datetime import timedelta

from apple_tart.core.Clock import Clock
from apple_tart.core.Host import Host
from apple_tart.core.Lease import Lease
from apple_tart.core.LeaseRequest import LeaseRequest


class LeaseManager:
    def __init__(self, hosts: list[Host], clock: Clock, ttl: timedelta):  # type: ignore
        # Initialize the lease manager
        self.leases = {}
        self.hosts = hosts
        self.clock = clock
        self.ttl = ttl

    def acquire(self, request: LeaseRequest, idempotency_key: str) -> Lease:
        return Lease(
            slot_id=request.host.slot_id,
            host=request.host,
            clock=self.clock,
            ttl=self.ttl,
        )

    def renew(self, lease_id: str, token: int) -> Lease:
        return Lease(
            slot_id=self.leases[lease_id].host.slot_id,
            host=self.leases[lease_id].host,
            clock=self.clock,
            ttl=self.ttl,
        )

    def release(self, lease_id: str) -> Lease:
        return Lease(
            slot_id=self.leases[lease_id].host.slot_id,
            host=self.leases[lease_id].host,
            clock=self.clock,
            ttl=self.ttl,
        )

    def expire_due(self) -> list[Lease]:  # type: ignore
        return []

    def confirm_deleted(self, slot_id: str, token: int) -> None:
        pass

    #### Properties
    @property
    def leases(self) -> dict:
        return self._leases

    @leases.setter
    def leases(self, value: dict) -> None:
        self._leases = value

    @property
    def hosts(self) -> list[Host]:
        return self._hosts

    @hosts.setter
    def hosts(self, value: list[Host]) -> None:
        self._hosts = value

    @property
    def clock(self) -> Clock:
        return self._clock

    @clock.setter
    def clock(self, value: Clock) -> None:
        self._clock = value

    @property
    def ttl(self) -> timedelta:
        return self._ttl

    @ttl.setter
    def ttl(self, value: timedelta) -> None:
        self._ttl = value
