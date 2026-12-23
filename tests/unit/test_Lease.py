from datetime import datetime, timedelta

from apple_tart.core.Clock import FakeClock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import LeaseID
from apple_tart.core.Lease import Lease
from apple_tart.core.LeaseState import LeaseState


def configure_test_params() -> tuple[Host, FakeClock]:
    host = Host(name="test_host")
    clock = FakeClock(datetime.fromisoformat("2027-01-01T00:00:00"))
    return host, clock


def test_lease_initializes() -> None:
    """
    test_lease_initializes: verifies that the Lease initializes correctly.
    """
    host, clock = configure_test_params()
    assert len(host.slots) == 2
    lease = Lease.grant(
        id=LeaseID("test_id"),
        slot_id=host.slots[0].slot_id,
        token=host.slots[0].token,
        idempotency_key="test_lease_initialization",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    assert lease is not None


def test_lease_releases() -> None:
    """
    test_lease_releases: verifies that the Lease releases correctly.
    """
    host, clock = configure_test_params()
    lease = Lease.grant(
        id=LeaseID("test_id"),
        slot_id=host.slots[0].slot_id,
        token=host.slots[0].token,
        idempotency_key="test_lease_release",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )
    clock.advance(timedelta(minutes=4))
    assert lease.expires_at > clock.now()
    tmp_expires_at = lease.expires_at
    lease.release(clock.now())
    assert lease.state == LeaseState.RELEASED
    assert lease.expires_at == clock.now()
    assert tmp_expires_at > lease.expires_at
    assert lease.updated_at == clock.now()
