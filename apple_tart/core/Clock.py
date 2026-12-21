from datetime import datetime, timedelta
from typing import Protocol


# the Clock protocol defines an interface for obtaining current time
class Clock(Protocol):
    def now(self) -> datetime: ...


# class SystemClock implements the Clock protocol using the system time
class SystemClock(Clock):
    def now(self) -> datetime:
        return datetime.now()


# FakeClock implements the Clock protocol using manually controlled time
class FakeClock(Clock):
    def __init__(self, initial_time: datetime):
        self._current_time = initial_time

    def advance(self, delta: timedelta) -> None:
        self._current_time += delta

    def now(self) -> datetime:
        return self._current_time
