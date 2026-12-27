# Slot is a class representing a virtual slot in the system
# Each host has exactly TWO slots.
from dataclasses import dataclass, field
from typing import Self

from apple_tart.core.errors import SlotError
from apple_tart.core.SlotData import SlotState


@dataclass
class Slot:
    slot_id: str
    state: SlotState
    host_id: str
    token: int = field(default=0)

    @classmethod
    def assign(cls, *, host_id: str, slot_id: str) -> Self:
        """
        Assigns the slot to a specific host and slot ID.

        Args:
            host_id (str): The ID of the host.
            slot_id (str): The ID of the slot.

        Returns:
            Self
        """
        slot = cls(
            slot_id=f"{host_id}_{slot_id}", state=SlotState.AVAILABLE, host_id=host_id
        )

        return slot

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

    def confirm_deleted(self, token: int) -> None:
        """
        Confirms the slot's VM has been deleted and sets its state to AVAILABLE.

        Args:
            token: The fencing token associated with the slot.

        Returns:
            None
        """
        # TODO: Real logic to confirm deletion of VM.
        if self.token == token:
            self.free()
        else:
            raise SlotError("Token mismatch: cannot confirm deletion")
