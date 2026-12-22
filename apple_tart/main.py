from datetime import timedelta

from apple_tart.core.Clock import SystemClock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import UuidIdGen
from apple_tart.core.LeaseManager import LeaseManager


def main() -> None:
    print("Starting apple-tart...")
    hosts = [Host(name="Mac1")]
    clock = SystemClock()
    idGen = UuidIdGen()

    # Initialize the lease manager
    # TODO: Initially create as a throw-away while developing the lease
    # management core. Eventually use this instance for actual
    # lease management operations
    _ = LeaseManager(hosts, clock, idGen, timedelta(minutes=60))


if __name__ == "__main__":
    main()
