from apple_tart.core.Host import Host
from apple_tart.core.Slot import Slot


def test_host_initializes() -> None:
    """
    Verifies that the Host initializes correctly.

    Args:
        None

    Returns:
        None
    """
    host: Host = Host(name="test_host")
    assert host.id == "test_host"
    assert len(host.slots) == 2
    slot1: Slot = host.slots[0]
    slot2: Slot = host.slots[1]
    assert slot1.slot_id == "test_host_1"
    assert slot2.slot_id == "test_host_2"


def test_mutation_of_host_id_fails() -> None:
    """
    Verifies that attempting to mutate the Host ID after initialization fails.

    Args:
        None

    Returns:
        None
    """
    host: Host = Host(name="test_host")
    original_id: str = host.id
    try:
        host.id = "new_id"
    except AttributeError as e:
        assert "Host ID cannot be modified after initialization." in str(e)
    assert host.id == original_id
