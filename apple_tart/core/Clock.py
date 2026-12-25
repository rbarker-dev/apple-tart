from datetime import datetime, timedelta
from typing import Protocol


# the Clock protocol defines an interface for obtaining current time
class Clock(Protocol):
    def now(self) -> datetime: ...
    def advance(self, delta: timedelta) -> None: ...


# class SystemClock implements the Clock protocol using the system time
class SystemClock(Clock):
    def now(self) -> datetime:
        """
        Get the current system time.

        Returns:
            datetime: The current system time.
        """
        return datetime.now()

    def advance(self, delta: timedelta) -> None:
        """
        For SystemClock, advancing time is not supported and has no effect.

        Args:
            delta: The time delta to advance, which will be ignored.

        Returns:
            datetime: The current system time.
        """
        print("SystemClock advance is a No-Op")
        _ = delta


# FakeClock implements the Clock protocol using manually controlled time
class FakeClock(Clock):
    def __init__(self, initial_time: datetime):
        """
        Initialize the FakeClock with the specified initial time.

        Args:
            initial_time: The starting time for the fake clock.
        """
        self._current_time = initial_time

    def advance(self, delta: timedelta) -> None:
        """
        Advance the fake clock by the specified time delta.

        Args:
            delta: The time delta to advance the clock by.
        """
        self._current_time += delta

    def now(self) -> datetime:
        """
        Get the current time of the fake clock.

        Returns:
            datetime: The current time of the fake clock.
        """
        return self._current_time
