from apple_tart.core.errors import HostError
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
        self.slots: tuple[Slot, Slot] = (
            Slot.assign(host_id=self.id, slot_id=str(SlotID.SLOT_1.value)),
            Slot.assign(host_id=self.id, slot_id=str(SlotID.SLOT_2.value)),
        )

        self.slot_map: dict[str, Slot] = {
            self.slots[0].slot_id: self.slots[0],
            self.slots[1].slot_id: self.slots[1],
        }

    @property
    def id(self) -> str:
        return self._id

    @id.setter
    def id(self, value: str) -> None:
        """
        Sets the host ID if it has not been set before.

        Args:
            value (str): The host ID to set.

        Raises:
            AttributeError: If the host ID has already been set.
        """
        if not self._host_id_set:
            self._id = value
            self._host_id_set = True
        else:
            raise HostError("Host ID cannot be modified after initialization.")
