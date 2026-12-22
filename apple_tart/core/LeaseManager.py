# LeaseManager handles the management (acquisition, release, expiration)
# of leases for apple-tart resources.
from datetime import timedelta

from apple_tart.core.Clock import Clock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import IdGen, LeaseID
from apple_tart.core.Lease import Lease, LeaseState
from apple_tart.core.LeaseRequest import LeaseRequest


class LeaseManager:
    def __init__(self, hosts: list[Host], clock: Clock, ids: IdGen, ttl: timedelta):
        # Initialize the lease manager
        self.leases = {}
        self.hosts = hosts
        self.clock = clock
        self.ids = ids
        self.ttl = ttl

    def acquire(self, request: LeaseRequest, idempotency_key: str) -> Lease:
        return Lease(
            id=self.ids.lease_id(),
            slot_id=request.host.slot_id,
            token=0,
            idempotency_key=idempotency_key,
            state=LeaseState.ACTIVE,
            created_at=self.clock.now(),
            updated_at=self.clock.now(),
            expires_at=self.clock.now() + self.ttl,
        )

    def renew(self, lease_id: str, ttl: timedelta) -> Lease:
        if lease_id not in self.leases:
            raise ValueError("Lease not found")
        lease = self.leases[lease_id]
        lease.expires_at = self.clock.now() + ttl
        lease.updated_at = self.clock.now()
        return lease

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

    @property
    def ids(self) -> list[LeaseID]:
        return self._ids

    @ids.setter
    def ids(self, value: LeaseID) -> None:
        if not hasattr(self, "_ids"):
            self._ids = []
        if value not in self._ids:
            self._ids.append(value)
        else:
            raise ValueError("ID already added")
