from apple_tart.core.Slot import Slot
from apple_tart.core.SlotData import SlotID, SlotState


class Host:
    def __init__(self, name: str):
        self.id: str = name
        self.slots: tuple[Slot, Slot] = tuple(
            Slot(slot_id=SlotID(i), state=SlotState.AVAILABLE, host_id=self.id)
            for i in SlotID
        )

    @property
    def id(self) -> str:
        return self._id

    @id.setter
    def id(self, value: str) -> None:
        self._id = value
