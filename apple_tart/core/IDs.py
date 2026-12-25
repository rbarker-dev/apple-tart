import uuid
from typing import NewType, Protocol

LeaseID = NewType("LeaseID", str)
HostID = NewType("HostID", str)
SlotID = NewType("SlotID", str)


class IdGen(Protocol):
    def lease_id(self) -> LeaseID: ...


class UuidIdGen:
    def lease_id(self) -> LeaseID:
        return LeaseID(f"at_{uuid.uuid7().hex}==")


class SequentialIdGen:
    def __init__(self) -> None:
        self._counter = 0

    def lease_id(self) -> LeaseID:
        self._counter += 1
        return LeaseID(f"at_{self._counter}==")
