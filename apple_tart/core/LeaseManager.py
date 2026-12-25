# LeaseManager handles the management (acquisition, release, expiration)
# of leases for apple-tart resources.
from datetime import timedelta

from apple_tart.core.Clock import Clock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import IdGen, LeaseID
from apple_tart.core.Lease import Lease
from apple_tart.core.LeaseRequest import LeaseRequest
from apple_tart.core.LeaseState import LeaseState
from apple_tart.core.SlotData import SlotState


class LeaseManager:
    def __init__(self, hosts: list[Host], clock: Clock, ids: IdGen, ttl: timedelta):
        # Initialize the lease manager
        self._leases: dict[LeaseID, Lease] = {}
        self._ids: list[LeaseID] = []
        self.hosts = hosts
        self.clock = clock
        self.ttl = ttl
        self.idemp_keys: list[str] = []
        self._id_gen = ids

    def acquire(self, request: LeaseRequest, idempotency_key: str) -> Lease:
        # Check the idempotency key to prevent duplicate lease acquisitions
        if idempotency_key in self.idemp_keys:
            # Return the existing lease associated with this idempotency key
            for lease in self._leases.values():
                if lease.idempotency_key == idempotency_key:
                    return lease

        # If the idempotency key is new, proceed to acquire a new lease
        self.idemp_keys.append(idempotency_key)

        # Grab an ID
        id = self._id_gen.lease_id()
        self.ids.append(id)

        # Reserve the slot in the host
        host_slots = request.host.slots
        slot_idx: int = -1
        token: int = 0
        for slot in host_slots:
            if slot.state is SlotState.AVAILABLE:
                slot.state = SlotState.OCCUPIED
                slot_idx = host_slots.index(slot)
                token = slot.token
                break
            else:
                print(f"Slot {slot.slot_id} is not available for reservation")
        if slot_idx == -1:
            raise ValueError("No available slots found")

        # check the ttl from the request, if it is negative,
        # use the manager's default ttl
        if request.ttl.total_seconds() < 0:
            request.ttl = self.ttl

        host_idx = self.hosts.index(request.host)

        # Create the lease
        lease = Lease.grant(
            id=id,
            host_id=host_idx,
            slot_id=slot_idx,
            token=token,
            idempotency_key=idempotency_key,
            state=LeaseState.ACTIVE,
            create_time=self.clock.now(),
            ttl=request.ttl if request.ttl is not None else self.ttl,
        )

        # Store the lease in the manager's lease dictionary
        self.leases[id] = lease
        return lease

    def renew(self, lease_id: LeaseID, ttl: timedelta) -> Lease:
        if lease_id not in self.leases:
            raise ValueError("Lease not found")
        lease: Lease = self.leases[lease_id]
        lease.renew(now=self.clock.now(), ttl=ttl)
        return lease

    def release(self, lease_id: LeaseID, expired: bool = False) -> Lease:
        if lease_id not in self.leases:
            raise ValueError("Lease not found")
        lease = self.leases[lease_id]
        if expired:
            lease.expire(self.clock.now())
        else:
            lease.release(self.clock.now())
        # Mark the slot as TEARDOWN in the host
        self.hosts[lease.host_id].slots[lease.slot_id].state = SlotState.TEARDOWN
        return lease

    def expire_due(self) -> list[Lease]:
        now = self.clock.now()
        expired_leases = []
        for lease in self.leases.values():
            if lease.expires_at <= now and lease.state not in LeaseState.EXPIRED:
                self.release(lease.id)
                expired_leases.append(lease)
        return expired_leases

    def confirm_deleted(self, slot_id: str, token: int) -> None:
        pass

    #### Properties
    @property
    def leases(self) -> dict[LeaseID, Lease]:
        return self._leases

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

    def add_lease(self, lease_id: LeaseID, lease: Lease) -> None:
        if lease_id in self._leases:
            raise ValueError("Lease ID already exists")
        self._leases[lease_id] = lease

    @property
    def id_gen(self) -> IdGen:
        return self._id_gen
