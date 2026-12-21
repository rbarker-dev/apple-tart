from datetime import timedelta

from apple_tart.core.Clock import SystemClock
from apple_tart.core.Host import Host
from apple_tart.core.LeaseManager import LeaseManager


def main() -> None:
    hosts = [Host(name="Mac1")]
    clock = SystemClock()
    leases = LeaseManager(hosts, clock, timedelta(minutes=60))
    print(leases)


if __name__ == "__main__":
    main()
