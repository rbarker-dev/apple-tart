from datetime import timedelta

from apple_tart.core.Clock import Clock
from apple_tart.core.Host import Host
from apple_tart.core.LeaseManager import LeaseManager


def main() -> None:
    print("Starting apple-tart...")
    SYSTEM_CLOCK = Clock()
    hosts: list[Host] = []
    ttl = timedelta(minutes=700)
    manager = LeaseManager(hosts, SYSTEM_CLOCK, ttl)
    manager.hosts.append(Host(id="host1"))


if __name__ == "__main__":
    main()
