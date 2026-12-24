from datetime import datetime, timedelta
from time import sleep

from apple_tart.core.Clock import FakeClock, SystemClock


def test_fake_clock_initializes() -> None:
    """
    Verifies that the FakeClock initializes with correct datetime.

    Args:
        None

    Returns:
        None
    """
    date: str = "2027-01-01T00:00:00"
    fakeClock = FakeClock(datetime.fromisoformat(date))
    assert fakeClock.now().isoformat() == date


def test_fake_clock_advances() -> None:
    """
    Verifies that the FakeClock advances correctly.

    Args:
        None

    Returns:
        None
    """
    date: str = "2027-01-01T00:00:00"
    fakeClock = FakeClock(datetime.fromisoformat(date))
    fakeClock.advance(timedelta(minutes=5))
    assert fakeClock.now().isoformat() == "2027-01-01T00:05:00"


def test_fake_clock_idles() -> None:
    """
    Verifies that the FakeClock does not advance with real time.

    Args:
        None

    Returns:
        None
    """
    date: str = "2027-01-01T00:00:00"
    fakeClock = FakeClock(datetime.fromisoformat(date))
    systemClock = SystemClock()
    now = systemClock.now()
    sleep_duration = timedelta(seconds=2)
    sleep(sleep_duration.total_seconds())
    assert fakeClock.now().isoformat() == date
    assert systemClock.now() > now


def test_system_clock_advances() -> None:
    """
    Verifies that the SystemClock advances with real time.

    Args:
        None

    Returns:
        None
    """
    systemClock = SystemClock()
    now = systemClock.now()
    sleep_duration = timedelta(seconds=2)
    sleep(sleep_duration.total_seconds())
    assert systemClock.now() > now
