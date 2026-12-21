from datetime import datetime, timedelta

from apple_tart.core.Clock import Clock
from apple_tart.core.Lease import Lease


# Test cases for the Lease class in apple_tart.core.Lease
def test_lease_initialization():
    lease = Lease("host1", None, timedelta(seconds=10))
    assert lease.host == "host1"
    assert lease.ttl == timedelta(seconds=10)
    assert isinstance(lease.ttl, timedelta)
    assert lease.host == "host1"
    assert isinstance(lease.clock, Clock)
    nowTime = datetime.now()
    assert nowTime <= lease.expiration


def test_lease_with_clock():
    clock = Clock()
    lease = Lease("host2", clock, timedelta(seconds=20))
    assert lease.host == "host2"
    assert lease.ttl == timedelta(seconds=20)
    assert isinstance(lease.ttl, timedelta)
    assert lease.clock == clock
    nowTime = clock.now
    assert nowTime <= lease.expiration
