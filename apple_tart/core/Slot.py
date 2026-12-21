# Slot is a class representing a virtual slot in the system
# Each host has exactly TWO slots.

from apple_tart.core.Host import Host
from apple_tart.core.SlotData import SlotID, SlotState


class slot:
    def __init__(self, slot_id: SlotID, state: SlotState, host: Host):
        self.slot_id = f"{host.id}_{slot_id.value}"
        self.state = state
        self.host_id = host.id

    @property
    def host_id(self):
        return self._host_id

    @host_id.setter
    def host_id(self, value):
        self._host_id = value

    @property
    def slot_id(self):
        return self._slot_id

    @slot_id.setter
    def slot_id(self, value):
        self._slot_id = value

    @property
    def state(self):
        return self._state

    @state.setter
    def state(self, value):
        self._state = value

    @property
    def is_available(self):
        return self.state == SlotState.AVAILABLE

    @is_available.setter
    def is_available(self, value):
        if value:
            self.state = SlotState.AVAILABLE

    @property
    def is_occupied(self):
        return self.state == SlotState.OCCUPIED

    @is_occupied.setter
    def is_occupied(self, value):
        if value:
            self.state = SlotState.OCCUPIED

    @property
    def is_maintenance(self):
        return self.state == SlotState.MAINTENANCE

    @is_maintenance.setter
    def is_maintenance(self, value):
        if value:
            self.state = SlotState.MAINTENANCE

    @property
    def is_reserved(self):
        return self.state == SlotState.RESERVED

    @is_reserved.setter
    def is_reserved(self, value):
        if value:
            self.state = SlotState.RESERVED

    @property
    def is_tear_down(self):
        return self.state == SlotState.TEAR_DOWN

    @is_tear_down.setter
    def is_tear_down(self, value):
        if value:
            self.state = SlotState.TEAR_DOWN
