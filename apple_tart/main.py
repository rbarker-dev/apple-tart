from datetime import timedelta

from apple_tart.core.Clock import Clock, SystemClock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import IdGen, UuidIdGen
from apple_tart.core.LeaseManager import LeaseManager


def main(clock: Clock, id_gen: IdGen) -> None:
    print("Starting apple-tart...")
    hosts = [Host(name="Mac1")]
    _ = LeaseManager(hosts, clock, id_gen, timedelta(minutes=60))


if __name__ == "__main__":
    CLOCK = SystemClock()
    ID_GEN = UuidIdGen()
    main(clock=CLOCK, id_gen=ID_GEN)
