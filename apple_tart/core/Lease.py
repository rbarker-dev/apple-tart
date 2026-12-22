from dataclasses import dataclass
from datetime import datetime, timedelta

from apple_tart.core.LeaseState import LeaseState

MAX_TTL: timedelta = timedelta(days=14)


@dataclass
class Lease:
    _id: str
    _slot_id: str
    _token: int
    _idempotency_key: str
    _state: LeaseState
    _created_at: datetime
    _updated_at: datetime
    _expires_at: datetime
    _max_expires_date: datetime

    # Properties and Setters
    @property
    def id(self) -> str:
        return self._id

    @id.setter
    def id(self, value: str) -> None:
        self._id = value

    @property
    def slot_id(self) -> str:
        return self._slot_id

    @slot_id.setter
    def slot_id(self, value: str) -> None:
        self._slot_id = value

    @property
    def token(self) -> int:
        return self._token

    @token.setter
    def token(self, value: int) -> None:
        self._token = value

    @property
    def idempotency_key(self) -> str:
        return self._idempotency_key

    @idempotency_key.setter
    def idempotency_key(self, value: str) -> None:
        self._idempotency_key = value

    @property
    def state(self) -> LeaseState:
        return self._state

    @state.setter
    def state(self, value: LeaseState) -> None:
        self._state = value

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @created_at.setter
    def created_at(self, value: datetime) -> None:
        self._created_at = value
        self._max_expires_date = self._created_at + MAX_TTL

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    @updated_at.setter
    def updated_at(self, value: datetime) -> None:
        self._updated_at = value

    @property
    def expires_at(self) -> datetime:
        return self._expires_at

    @expires_at.setter
    def expires_at(self, value: timedelta) -> None:
        if (self.expires_at + value) > self.max_expires_date:
            raise ValueError("Expires at cannot exceed max expires date.")
        self._expires_at = self.exires_at + value

    @property
    def max_expires_date(self) -> datetime:
        return self._max_expires_date
