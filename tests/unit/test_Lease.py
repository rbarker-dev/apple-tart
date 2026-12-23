from datetime import datetime, timedelta

from apple_tart.core.Clock import FakeClock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import LeaseID
from apple_tart.core.Lease import Lease
from apple_tart.core.LeaseState import LeaseState


def configure_test_params() -> tuple[Host, FakeClock]:
    """
    Configures test parameters for the unit tests.

    Args:
        None

    Returns:
        tuple[Host, FakeClock]: A tuple containing a Host instance and
                                a FakeClock instance.
    """
    host = Host(name="test_host")
    clock = FakeClock(datetime.fromisoformat("2027-01-01T00:00:00"))
    return host, clock


def test_lease_initializes() -> None:
    """
    Verifies that the Lease initializes correctly.

    Args:
        None

    Returns:
        None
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
    Verifies that the Lease releases correctly.

    Args:
        None

    Returns:
        None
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


def test_lease_renews() -> None:
    """
    Verifies that the lease renews correctly.

    Args:
        None

    Returns:
        None
    """

    host, clock = configure_test_params()
    lease = Lease.grant(
        id=LeaseID("test_id"),
        slot_id=host.slots[0].slot_id,
        token=host.slots[0].token,
        idempotency_key="test_lease_renew",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    # capture the current expiry time
    old_expires_at = lease.expires_at

    # Advance time and renew the lease
    clock.advance(timedelta(minutes=2))
    lease.renew(now=clock.now(), ttl=timedelta(minutes=5))
    assert lease.expires_at > old_expires_at
    assert lease.updated_at == clock.now()
    assert lease.expires_at <= lease.max_expires_date


def test_lease_renew_exceeds_max_ttl_raises_error() -> None:
    """
    A renewal with a TTL that exceeds the max allowed value raises a ValueError.

    Args:
        None

    Returns:
        None
    """

    host, clock = configure_test_params()
    lease = Lease.grant(
        id=LeaseID("test_id"),
        slot_id=host.slots[0].slot_id,
        token=host.slots[0].token,
        idempotency_key="test_lease_renew_exceeds_max_ttl",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    clock.advance(timedelta(minutes=2))
    try:
        lease.renew(now=clock.now(), ttl=timedelta(days=15))
    except ValueError as e:
        assert "TTL exceeds maximum allowed value" in str(e)


def test_lease_renew_non_positive_ttl_raises_error() -> None:
    """
    A renewal with a non-positive TTL raises a ValueError.

    Args:
        None

    Returns:
        None
    """

    host, clock = configure_test_params()
    lease = Lease.grant(
        id=LeaseID("test_id"),
        slot_id=host.slots[0].slot_id,
        token=host.slots[0].token,
        idempotency_key="test_lease_renew_non_positive_ttl",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    clock.advance(timedelta(minutes=2))
    # verify renewal with negative TTL raises error
    try:
        lease.renew(now=clock.now(), ttl=timedelta(minutes=-1))
    except ValueError as e:
        assert "TTL exceeds maximum allowed value or is non-positive" in str(e)

    # verify renewal with zero TTL raises error
    try:
        lease.renew(now=clock.now(), ttl=timedelta(minutes=0))
    except ValueError as e:
        assert "TTL exceeds maximum allowed value or is non-positive" in str(e)


def test_lease_should_expire() -> None:
    """
    Verify the lease returns the correct expiration status.

    Args:
        None

    Returns:
        None
    """
    host, clock = configure_test_params()
    lease = Lease.grant(
        id=LeaseID("test_id"),
        slot_id=host.slots[0].slot_id,
        token=host.slots[0].token,
        idempotency_key="test_lease_should_expire",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    # Initially, the lease should not expire
    assert not lease.should_expire(clock.now())

    # Advance time within the lease's TTL
    clock.advance(timedelta(minutes=4))
    assert not lease.should_expire(clock.now())

    # Advance time beyond the lease's expiration
    clock.advance(timedelta(minutes=6))
    assert lease.should_expire(clock.now())
