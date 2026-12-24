from apple_tart.core.Slot import Slot
from apple_tart.core.SlotData import SlotID, SlotState


class Host:
    def __init__(self, name: str):
        self._host_id_set: bool = False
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
        if not self._host_id_set:
            self._id = value
            self._host_id_set = True
        else:
            raise AttributeError("Host ID cannot be modified after initialization.")
