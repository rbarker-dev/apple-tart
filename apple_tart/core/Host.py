from apple_tart.core.Slot import Slot
from apple_tart.core.SlotData import SlotID


class Host:
    def __init__(self, name: str):
        """
        Initializes a Host instance with a given name and assigns two slots.

        Args:
            name (str): The name of the host.

        Returns:
            None
        """
        self._host_id_set: bool = False
        self.id: str = name
        self.slots: tuple[Slot, ...] = tuple(
            Slot.assign(host_id=self.id, slot_id=str(SlotID(i).value))
            for i in range(SlotID.COUNT.value)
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
