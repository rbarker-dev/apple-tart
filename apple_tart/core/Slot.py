# Slot is a class representing a virtual slot in the system
# Each host has exactly TWO slots.
from dataclasses import dataclass

from apple_tart.core.SlotData import SlotID, SlotState


@dataclass
class Slot:
    def __init__(self, slot_id: SlotID, state: SlotState, host_id: str):
        self.slot_id = f"{host_id}_{slot_id.value}"
        self.state = state
        self.host_id = host_id
        self.token = 0

    def increment_token(self) -> None:
        """
        Increments the fencing token for the slot.

        Args:
            None

        Returns:
            None
        """
        self.token += 1

    def free(self) -> None:
        """
        Frees the slot by setting its state to AVAILABLE.

        Args:
            None

        Returns:
            None
        """
        self.state = SlotState.AVAILABLE

    def confirm_deleted(self) -> None:
        """
        Confirms the slot's VM has been deleted and sets its state to AVAILABLE.

        Args:
            None

        Returns:
            None
        """
        # TODO: Implement logic to confirm the deletion of this slots VM
        self.free()
