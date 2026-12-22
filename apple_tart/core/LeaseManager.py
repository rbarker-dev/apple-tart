# LeaseManager handles the management (acquisition, release, expiration)
# of leases for apple-tart resources.
from datetime import timedelta

from apple_tart.core.Clock import Clock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import IdGen, LeaseID
from apple_tart.core.Lease import Lease
from apple_tart.core.LeaseRequest import LeaseRequest
from apple_tart.core.LeaseState import LeaseState


class LeaseManager:
    def __init__(self, hosts: list[Host], clock: Clock, ids: IdGen, ttl: timedelta):
        # Initialize the lease manager
        self.leases = {}
        self.hosts = hosts
        self.clock = clock
        self.ttl = ttl
        self._id_gen = ids

    def acquire(self, request: LeaseRequest, idempotency_key: str) -> Lease:
        id = self._id_gen.lease_id()
        self.ids = id
        return Lease.grant(
            id=id,
            slot_id=request.host.slot_id,
            token=request.host.slots[request.host.slot_id].token,
            idempotency_key=idempotency_key,
            state=LeaseState.ACTIVE,
            create_time=self.clock.now(),
            ttl=self.ttl,
        )

    def renew(self, lease_id: str, ttl: timedelta) -> Lease:
        if lease_id not in self.leases:
            raise ValueError("Lease not found")
        lease = self.leases[lease_id]
        lease.renew(now=self.clock.now(), ttl=ttl)
        return lease

    def release(self, lease_id: str) -> Lease:
        if lease_id not in self.leases:
            raise ValueError("Lease not found")
        lease = self.leases[lease_id]
        lease.release()
        return lease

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
