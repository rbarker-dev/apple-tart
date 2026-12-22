# Slot is a class representing a virtual slot in the system
# Each host has exactly TWO slots.
from apple_tart.core.SlotData import SlotID, SlotState


class Slot:
    def __init__(self, slot_id: SlotID, state: SlotState, host_id: str):
        self.slot_id = f"{host_id}_{slot_id.value}"
        self.state = state
        self.host_id = host_id
        self.token = 0

    # Properties
    @property
    def token(self) -> int:
        return self._token

    @token.setter
    def token(self, value: int) -> None:
        self._token = value

    @property
    def host_id(self) -> str:
        return self._host_id

    @host_id.setter
    def host_id(self, value: str) -> None:
        self._host_id = value

    @property
    def slot_id(self) -> str:
        return self._slot_id

    @slot_id.setter
    def slot_id(self, value: str) -> None:
        self._slot_id = value

    @property
    def state(self) -> SlotState:
        return self._state

    @state.setter
    def state(self, value: SlotState) -> None:
        self._state = value

    @property
    def is_available(self) -> bool:
        return self.state == SlotState.AVAILABLE

    @is_available.setter
    def is_available(self, value: bool) -> None:
        if value:
            self.state = SlotState.AVAILABLE

    @property
    def is_occupied(self) -> bool:
        return self.state == SlotState.OCCUPIED

    @is_occupied.setter
    def is_occupied(self, value: bool) -> None:
        if value:
            self.state = SlotState.OCCUPIED

    @property
    def is_maintenance(self) -> bool:
        return self.state == SlotState.MAINTENANCE

    @is_maintenance.setter
    def is_maintenance(self, value: bool) -> None:
        if value:
            self.state = SlotState.MAINTENANCE

    @property
    def is_reserved(self) -> bool:
        return self.state == SlotState.RESERVED

    @is_reserved.setter
    def is_reserved(self, value: bool) -> None:
        if value:
            self.state = SlotState.RESERVED

    @property
    def is_tear_down(self) -> bool:
        return self.state == SlotState.TEAR_DOWN

    @is_tear_down.setter
    def is_tear_down(self, value: bool) -> None:
        if value:
            self.state = SlotState.TEAR_DOWN

    # Increment the token for the slot
    def increment_token(self) -> None:
        self._token += 1
