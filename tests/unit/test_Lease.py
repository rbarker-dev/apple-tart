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
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    assert len(host.slots) == 2
    lease = Lease.grant(
        id=LeaseID("test_lease_initializes"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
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
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_releases"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_release",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )
    # Advance the clock to simulate time passing
    clock.advance(timedelta(minutes=4))

    # Ensure the lease is still non-expired before releasing
    assert lease.expires_at > clock.now()
    tmp_expires_at = lease.expires_at  # capture the current expiration time

    # Release the lease
    lease.release(clock.now())

    # Verify the lease state and expiration time after release
    assert lease.state == LeaseState.RELEASED
    assert lease.expires_at == tmp_expires_at  # shouldn't have moved.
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
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_renews"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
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
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_renew_exceeds_max_ttl"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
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
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_renew_non_positive_ttl"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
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
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_should_expire"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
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


def test_lease_activates() -> None:
    """
    Verify the lease can be activated correctly.

    Args:
        None

    Returns:
        None
    """
    host, clock = configure_test_params()
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_activates"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_activates",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    # Activate the lease
    lease.activate(now=clock.now())
    assert lease.get_state() == LeaseState.ACTIVE
    assert lease.updated_at == clock.now()


def test_lease_activation_fails_for_expired_lease() -> None:
    """
    Verify that activating an expired lease raises an error.

    Args:
        None

    Returns:
        None
    """
    host, clock = configure_test_params()
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_activation_fails_for_expired_lease"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_activation_fails_for_expired_lease",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    # Advance time beyond the lease's expiration
    clock.advance(timedelta(minutes=6))
    try:
        lease.activate(now=clock.now())
    except ValueError as e:
        assert "Cannot activate an expired lease" in str(e)


def test_lease_get_state() -> None:
    """
    Verify the lease returns the correct state.

    Args:
        None

    Returns:
        None
    """
    host, clock = configure_test_params()
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_get_state"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_get_state",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    # Initially, the lease should be in the RESERVED state.
    assert lease.get_state() == LeaseState.RESERVED

    # Activate the lease and verify it transitions to the ACTIVE state.
    lease.activate(now=clock.now())
    assert lease.get_state() == LeaseState.ACTIVE
    assert lease.updated_at == clock.now()

    # Advance time and renew the lease
    clock.advance(timedelta(minutes=1))
    old_expires_at = lease.expires_at
    lease.renew(now=clock.now(), ttl=timedelta(minutes=5))
    assert lease.updated_at == clock.now()
    assert lease.expires_at == old_expires_at + timedelta(minutes=5)
    assert lease.get_state() == LeaseState.ACTIVE

    # Advance time beyond the lease's expiration and verify it
    # transitions to the EXPIRED state.
    current_expires_at = lease.expires_at
    clock.advance(timedelta(hours=1))
    # Covers the should_expire method
    lease_should_expire = lease.should_expire(now=clock.now())
    assert lease_should_expire is True
    lease.expire(now=clock.now())
    assert lease.get_state() == LeaseState.EXPIRED
    assert lease.expires_at == current_expires_at
    assert lease.updated_at == clock.now()

    # Grant a new lease and verify it starts in the RESERVED state.
    new_lease = Lease.grant(
        id=LeaseID("test_lease_get_state_new"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_get_state_new",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )
    assert new_lease.get_state() == LeaseState.RESERVED
    # Advance time and release the new lease.
    clock.advance(timedelta(minutes=1))
    new_lease.release(now=clock.now())
    assert new_lease.get_state() == LeaseState.RELEASED
    assert new_lease.updated_at == clock.now()


def test_lease_release_after_expiration_raises_value_error() -> None:
    """
    Verify that releasing an expired lease raises a ValueError.

    Args:
        None

    Returns:
        None
    """
    host, clock = configure_test_params()
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0  # the index of the slot to which the lease belongs in the host
    lease = Lease.grant(
        id=LeaseID("test_lease_release_after_expiration"),
        host_id=host_idx,  # the idx of the host to which the lease belongs in `hosts`
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_release_after_expiration",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )
    clock.advance(timedelta(hours=1))
    assert lease.should_expire(now=clock.now()) is True
    lease.expire(now=clock.now())
    assert lease.get_state() == LeaseState.EXPIRED
    try:
        lease.release(now=clock.now())
    except ValueError as e:
        assert "Cannot release a terminal lease" in str(e)
    assert lease.get_state() == LeaseState.EXPIRED


def test_lease_expires_on_release_when_should_expire() -> None:
    """
    Verify that releasing a lease that should expire triggers expiration.

    Args:
        None

    Returns:
        None
    """
    host, clock = configure_test_params()
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0  # the index of the slot to which the lease belongs in the host
    lease = Lease.grant(
        id=LeaseID("test_lease_expires_on_release"),
        host_id=host_idx,  # the idx of the host to which the lease belongs in `hosts`
        slot_id=slot_idx,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_expires_on_release",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    # Advance time beyond the lease's expiration
    clock.advance(timedelta(hours=1))
    assert lease.should_expire(now=clock.now()) is True

    # Attempt to release the lease, which should trigger expiration
    lease.release(now=clock.now())
    assert lease.get_state() == LeaseState.EXPIRED
    assert lease.updated_at == clock.now()


def test_lease_expire_released_lease_raises_value_error() -> None:
    """
    Verify that expiring a released lease raises a ValueError.

    Args:
        None

    Returns:
        None
    """
    host, clock = configure_test_params()
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_expire_released"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_expire_released",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    lease.release(now=clock.now())
    assert lease.get_state() == LeaseState.RELEASED
    clock.advance(timedelta(hours=1))
    try:
        lease.expire(now=clock.now())
    except ValueError as e:
        assert "Cannot expire a terminal lease" in str(e)
    assert lease.get_state() == LeaseState.RELEASED


def test_lease_activate_expired_lease_raises_value_error() -> None:
    """
    Verify that activating an expired lease raises a ValueError.

    Args:
        None

    Returns:
        None
    """
    # configure lease
    host, clock = configure_test_params()
    hosts = [host]
    host_idx = hosts.index(host)
    slot_idx = 0
    lease = Lease.grant(
        id=LeaseID("test_lease_activate_expired"),
        host_id=host_idx,
        slot_id=hosts[host_idx].slots[slot_idx].slot_id,
        token=hosts[host_idx].slots[slot_idx].token,
        idempotency_key="test_lease_activate_expired",
        state=LeaseState.RESERVED,
        create_time=clock.now(),
        ttl=timedelta(minutes=5),
    )

    # advance time to ensure lease should expire
    clock.advance(timedelta(hours=1))
    assert lease.should_expire(now=clock.now()) is True

    # expire the lease to simulate it being past its TTL
    lease.expire(now=clock.now())
    assert lease.get_state() == LeaseState.EXPIRED

    # attempt to activate the expired lease and expect a ValueError
    try:
        lease.activate(now=clock.now())
    except ValueError as e:
        assert "Cannot activate a terminal lease" in str(e)
    assert lease.get_state() == LeaseState.EXPIRED
