from datetime import timedelta

from apple_tart.core.Clock import SystemClock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import UuidIdGen
from apple_tart.core.LeaseManager import LeaseManager


def main() -> None:
    hosts = [Host(name="Mac1")]
    clock = SystemClock()
    idGen = UuidIdGen()
    leases = LeaseManager(hosts, clock, idGen, timedelta(minutes=60))
    print(leases)


if __name__ == "__main__":
    main()
