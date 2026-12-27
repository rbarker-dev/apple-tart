### Unit tests for LeaseManager class
from datetime import datetime, timedelta

import pytest

from apple_tart.core.Clock import Clock, FakeClock
from apple_tart.core.errors import LeaseManagerError
from apple_tart.core.Host import Host
from apple_tart.core.IDs import IdGen, SequentialIdGen
from apple_tart.core.LeaseManager import LeaseManager
from apple_tart.core.LeaseRequest import LeaseRequest
from apple_tart.core.LeaseState import LeaseState
from apple_tart.core.SlotData import SlotState


def configure_host_and_clock(host_name: str) -> tuple[Host, Clock, IdGen, timedelta]:
    """
    Configures and returns a Host and a FakeClock instance for testing.

    Args:
        host_name (str): The name of the host to create.

    Returns:
        tuple[Host, Clock, IdGen, timedelta]: A tuple containing the created Host,
        FakeClock, IdGen instances, and the TTL.
    """
    host = Host(name=host_name)
    clock = FakeClock(initial_time=datetime.fromisoformat("2027-01-01T00:00:00"))
    seq_id_gen = SequentialIdGen()
    ttl = timedelta(minutes=5)
    return host, clock, seq_id_gen, ttl


def configure_lease_manager(host_name: str) -> LeaseManager:
    """
    Configures and returns a LeaseManager instance for testing.

    Args:
        host_name (str): The name of the host to create.

    Returns:
        LeaseManager: The configured LeaseManager instance.
    """
    host, clock, id_gen, ttl = configure_host_and_clock(host_name)
    return LeaseManager(hosts=[host], clock=clock, ids=id_gen, ttl=ttl)


def configure_lease_manager_with_clock(host_name: str, clock: Clock) -> LeaseManager:
    host, _, id_gen, ttl = configure_host_and_clock(host_name)
    return LeaseManager(hosts=[host], clock=clock, ids=id_gen, ttl=ttl)


def test_initialize_leaseManager() -> None:
    """
    Tests the initialization of the LeaseManager class.

    Summary:
      Ensures that the LeaseManager can be created with a host, clock, and ID generator.

    Args:
        None

    Returns:
        None
    """
    host, clock, id_gen, ttl = configure_host_and_clock("initial_host")
    lease_manager = LeaseManager(hosts=[host], clock=clock, ids=id_gen, ttl=ttl)
    assert lease_manager is not None
    assert lease_manager.hosts[0] == host
    assert lease_manager.clock == clock
    assert lease_manager.id_gen == id_gen
    assert lease_manager.ttl == ttl


def test_leaseManager_acquires_lease() -> None:
    """
    Tests that the LeaseManager can acquire a lease for a host's slot.

    Summary:
      Ensures that the LeaseManager correctly acquires a lease and assigns it to a slot.

    Args:
        None

    Returns:
        None
    """
    lease_manager = configure_lease_manager("test_host")

    # Configure the request with host and non-default request TTL.
    request = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    idemp_key = "test_leastManager_acquires"

    # generate the lease using the lease manager
    lease = lease_manager.acquire(request=request, idempotency_key=idemp_key)

    # Check assertions for the acquired lease
    assert lease is not None
    assert lease.slot_id == 0  # the first slot's idndex
    assert lease.expires_at == lease_manager.clock.now() + timedelta(hours=1)
    assert lease.created_at == lease_manager.clock.now()
    assert lease.updated_at == lease_manager.clock.now()
    assert lease.state is LeaseState.ACTIVE
    assert lease.idempotency_key == idemp_key
    assert lease.id == "at_1=="


def test_leaseManager_picks_available_slot() -> None:
    """
    Tests that the LeaseManager picks an available slot for a lease request.

    Summary:
      Ensures that the LeaseManager assigns the lease to an available slot
      rather than an occupied one.

    Args:
        None

    Returns:
        None
    """
    lease_manager = configure_lease_manager("test_host")

    # Acquire a lease for the first slot to mark it as occupied
    request1 = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    lease1 = lease_manager.acquire(request=request1, idempotency_key="first_lease")
    assert lease1 is not None
    assert lease1.slot_id == 0  # the first slot's idx
    assert lease1.state is LeaseState.ACTIVE
    assert lease_manager.hosts[0].slots[0].state is not SlotState.AVAILABLE
    assert lease_manager.hosts[0].slots[1].state is SlotState.AVAILABLE

    # Acquire a lease for the next available slot
    request2 = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    lease2 = lease_manager.acquire(request=request2, idempotency_key="second_lease")

    # Check that the lease is assigned to the second slot
    assert lease2 is not None
    assert lease2.slot_id == 1  # the second slot's index
    assert lease2.state is LeaseState.ACTIVE
    assert lease_manager.hosts[0].slots[1].state is not SlotState.AVAILABLE
    assert lease_manager.hosts[0].slots[0].state is not SlotState.AVAILABLE


def test_leaseManager_raises_when_no_slots_available() -> None:
    """
    Tests that the LeaseManager raises an error when no slots are available.

    Summary:
      Ensures that attempting to acquire a lease when all slots are occupied
      results in a LeaseManagerError.

    Args:
        None

    Returns:
        None
    """
    lease_manager = configure_lease_manager("test_host")

    # Acquire leases for all available slots
    request1 = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    lease_manager.acquire(request=request1, idempotency_key="first_lease")
    request2 = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    lease_manager.acquire(request=request2, idempotency_key="second_lease")

    # Attempt to acquire a lease when no slots are available
    request3 = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    pytest.raises(
        LeaseManagerError,
        lambda: lease_manager.acquire(request=request3, idempotency_key="third_lease"),
    )


def test_leaseManager_idempotency_key_prevents_duplicate_acquisition() -> None:
    """
    LeaseManager should return existing lease when the same idempotency key is used.

    Args:
        None

    Returns:
        None
    """
    lease_manager = configure_lease_manager("test_host")

    # Acquire a lease with a specific idempotency key
    request = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    lease1 = lease_manager.acquire(request=request, idempotency_key="unique_key")

    # Attempt to acquire another lease with the same idempotency key
    lease2 = lease_manager.acquire(request=request, idempotency_key="unique_key")

    # Verify that the same lease is returned
    assert lease1 is lease2


def test_leaseManager_releases_slot_on_release() -> None:
    """
    LeaseManager should mark the slot as TEARDOWN when a lease is released.

    Args:
        None

    Returns:
        None
    """
    clock = FakeClock(initial_time=datetime.fromisoformat("2027-01-01T00:00:00"))
    lease_manager = configure_lease_manager_with_clock("test_host", clock)
    request = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(hours=1))
    lease = lease_manager.acquire(request=request, idempotency_key="unique_key")
    clock.advance(timedelta(minutes=30))

    # Release the lease
    lease_manager.release(lease_id=lease.id)

    # Verify that the slot is marked as TEARDOWN
    assert lease_manager.hosts[0].slots[lease.slot_id].state is SlotState.TEARDOWN
    assert lease.state is LeaseState.RELEASED


def test_leaseManager_expires_due_leases() -> None:
    """
    LeaseManager should expire leases that are due.

    Args:
        None

    Returns:
        None
    """
    clock = FakeClock(initial_time=datetime.fromisoformat("2027-01-01T00:00:00"))
    lease_manager = configure_lease_manager_with_clock("test_host", clock)

    request = LeaseRequest(host=lease_manager.hosts[0], ttl=timedelta(minutes=1))
    lease = lease_manager.acquire(request=request, idempotency_key="unique_key")

    # Advance the clock beyond the lease TTL
    clock.advance(timedelta(minutes=2))

    # Expire due leases
    expired_leases = lease_manager.expire_due()

    # Verify that the lease is expired
    assert lease in expired_leases
    assert lease.state is LeaseState.EXPIRED
    assert lease_manager.hosts[0].slots[lease.slot_id].state is SlotState.TEARDOWN
