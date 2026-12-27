# LeaseManager handles the management (acquisition, release, expiration)
# of leases for apple-tart resources.
from datetime import timedelta
from threading import Lock

from apple_tart.core.Clock import Clock
from apple_tart.core.errors import LeaseManagerError
from apple_tart.core.Host import Host
from apple_tart.core.IDs import IdGen, LeaseID
from apple_tart.core.Lease import Lease
from apple_tart.core.LeaseRequest import LeaseRequest
from apple_tart.core.LeaseState import TERMINAL, LeaseState
from apple_tart.core.SlotData import SlotState


class LeaseManager:
    def __init__(self, hosts: list[Host], clock: Clock, ids: IdGen, ttl: timedelta):
        # Initialize the lease manager
        self._leases: dict[LeaseID, Lease] = {}
        self._ids: list[LeaseID] = []
        self.hosts = hosts
        self.clock = clock
        self.ttl = ttl
        self._lock: Lock = Lock()
        # idemp_keys is a map of utf-8 hex encoded idempotency keys to LeaseID
        self.idemp_keys: dict[str, tuple[str, LeaseID]] = {}
        self._id_gen = ids

    def acquire(self, request: LeaseRequest, idempotency_key: str) -> Lease:
        """
        Acquire a lease for the given request, using the provided idempotency key.

        Summary:
        This method attempts to acquire a lease for the specified request.
        If an idempotency key is provided and has been used before with the same
        request fingerprint, the existing lease is returned. Otherwise, a new
        lease is created, the corresponding slot is reserved, and the lease is
        stored in the manager's internal structures.

        Args:
            request (LeaseRequest): The lease request containing host and TTL
            information.
            idempotency_key (str): The idempotency key to ensure idempotent lease
            acquisition.

        Returns:
            Lease: The acquired lease object.

        Raises:
            LeaseManagerError: If there is an error acquiring the lease, such as
            an idempotency key fingerprint mismatch.
        """
        # check the ttl from the request, if it is negative,
        # use the manager's default ttl
        if request.ttl.total_seconds() < 0:
            request.ttl = self.ttl

        # grab the fingerprint
        fingerprint: str = f"{request.host.id}|{request.ttl.total_seconds()}"

        # Check the idempotency key to prevent duplicate lease acquisitions
        if idempotency_key in self.idemp_keys.keys():
            fp, lease_id = self.idemp_keys[idempotency_key]
            if fp != fingerprint:
                raise LeaseManagerError("Idempotency key fingerprint mismatch")
            return self.leases[lease_id]

        # Grab an ID
        id = self._id_gen.lease_id()

        # Reserve the slot in the host
        host_slots = request.host.slots
        slot_idx: int = -1
        token: int = 0
        with self._lock:
            for slot in host_slots:
                if slot.state is SlotState.AVAILABLE:
                    slot.state = SlotState.OCCUPIED
                    slot_idx = host_slots.index(slot)
                    slot.increment_token()
                    token = slot.token
                    break
                else:
                    raise LeaseManagerError(
                        f"Slot {slot.slot_id} is not available for reservation"
                    )
            if slot_idx == -1:
                raise LeaseManagerError("No available slots found")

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
        self.ids.append(id)
        self.idemp_keys[idempotency_key] = (fingerprint, id)
        return lease

    def renew(self, lease_id: LeaseID, ttl: timedelta) -> Lease:
        with self._lock:
            if lease_id not in self.leases:
                raise LeaseManagerError("Lease not found")
            lease: Lease = self.leases[lease_id]

            # Verify the token matches the slot's token
            host = self.hosts[lease.host_id]
            slot = host.slots[lease.slot_id]

            # Verify that the slot's token matches the lease's token before renewing
            if slot.token != lease.token:
                raise LeaseManagerError("Invalid token for the slot")

            # Renew the lease with the new TTL and current time
            lease.renew(now=self.clock.now(), ttl=ttl)
            return lease

    def release(
        self, lease_id: LeaseID, expired: bool = False, lock_held: bool = False
    ) -> Lease:
        if lease_id not in self.leases:
            raise LeaseManagerError("Lease not found")
        lease = self.leases[lease_id]

        if not lock_held:
            self._lock.acquire()
        try:
            # host and slot corresponding to the lease
            host = self.hosts[lease.host_id]
            slot = host.slots[lease.slot_id]
            if slot.token != lease.token:
                raise LeaseManagerError("Invalid token for the slot")

            # Check if the lease is expired or being released normally
            if expired:
                lease.expire(self.clock.now())
            else:
                lease.release(self.clock.now())

            # Mark the slot as TEARDOWN in the host
            self.hosts[lease.host_id].slots[lease.slot_id].state = SlotState.TEARDOWN
            return lease
        finally:
            if not lock_held:
                self._lock.release()

    def expire_due(self) -> list[Lease]:
        now = self.clock.now()
        expired_leases = []
        with self._lock:
            for lease in self.leases.values():
                if lease.expires_at <= now and lease.state not in TERMINAL:
                    self.release(lease.id, expired=True, lock_held=True)
                    expired_leases.append(lease)
            return expired_leases

    def confirm_deleted(self, slot_id: str, token: int) -> None:
        """
        Confirm that a slot has been deleted by matching the slot ID and token.

        Args:
            slot_id (str): The ID of the slot to confirm deletion for.
            token (int): The token associated with the lease for the slot.

        Raises:
            LeaseManagerError: If no matching slot is found for the given
            slot ID and token.
        """
        # look up host and slot by slot_id
        with self._lock:
            for host in self.hosts:
                if slot_id in host.slot_map:
                    slot = host.slot_map[slot_id]
                    if slot.token == token:
                        if slot.state == SlotState.TEARDOWN:
                            slot.confirm_deleted(token)
                            return
                        else:
                            raise LeaseManagerError("Slot is not in TEARDOWN state")
                    else:
                        raise LeaseManagerError("Slot token mismatch")
            raise LeaseManagerError(
                "No matching slot found for the given slot ID and token"
            )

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
