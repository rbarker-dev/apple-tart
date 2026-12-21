from apple_tart.core.Slot import Slot
from apple_tart.core.SlotData import SlotID, SlotState


class Host:
    def __init__(self, name: str):
        self.id = name
        self.slots = [
            Slot(slot_id=SlotID(i), state=SlotState.AVAILABLE, host_id=self.id)
            for i in SlotID
        ]

    @property
    def id(self) -> str:
        return self._id

    @id.setter
    def id(self, value: str) -> None:
        self._id = value

    @property
    def slots(self) -> list[Slot]:
        return self._slots

    @slots.setter
    def slots(self, value: list[Slot]) -> None:
        self._slots = value
