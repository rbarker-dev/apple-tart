from datetime import datetime

from apple_tart.core.Clock import Clock
from apple_tart.core.Lease import Lease


# Test cases for the Lease class in apple_tart.core.Lease
def test_lease_initialization():
    lease = Lease("host1", None, 10)
    assert lease.host == "host1"
    assert lease.ttl == 10
    assert isinstance(lease.ttl, int)
    assert lease.host == "host1"
    assert lease.clock is None
    assert lease.expired is False
    nowTime = datetime.now()
    assert nowTime <= lease.expiration_time


def test_lease_with_clock():
    clock = Clock()
    lease = Lease("host2", clock, 20)
    assert lease.host == "host2"
    assert lease.ttl == 20
    assert isinstance(lease.ttl, int)
    assert lease.clock == clock
    assert lease.expired is False
    nowTime = clock.now()
    assert nowTime <= lease.expiration_time
