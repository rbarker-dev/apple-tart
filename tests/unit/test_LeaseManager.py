### Unit tests for LeaseManager class

from datetime import datetime

from apple_tart.core.Clock import Clock, FakeClock
from apple_tart.core.Host import Host
from apple_tart.core.IDs import IdGen, SequentialIdGen


def configure_host_and_clock(host_name: str) -> tuple[Host, Clock, IdGen]:
    """
    Configures and returns a Host and a FakeClock instance for testing.

    Args:
        host_name (str): The name of the host to create.

    Returns:
        tuple[Host, Clock, IdGen]: A tuple containing the created Host,
        FakeClock, and IdGen instances.
    """
    host = Host(name=host_name)
    clock = FakeClock(initial_time=datetime.fromisoformat("2027-01-01T00:00:00"))
    seq_id_gen = SequentialIdGen()
    return host, clock, seq_id_gen
