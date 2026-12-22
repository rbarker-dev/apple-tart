from datetime import datetime, timedelta
from time import sleep

from apple_tart.core.Clock import FakeClock, SystemClock


def test_fake_clock_initializes() -> None:
    """
    test_fake_clock_initializes: verifies that the FakeClock initializes
    with the correct datetime.
    """
    date: str = "2027-01-01T00:00:00"
    fakeClock = FakeClock(datetime.fromisoformat(date))
    assert fakeClock.now().isoformat() == date


def test_fake_clock_advances() -> None:
    """
    test_fake_clock_advances: verifies that the FakeClock advances correctly.
    """
    date: str = "2027-01-01T00:00:00"
    fakeClock = FakeClock(datetime.fromisoformat(date))
    fakeClock.advance(timedelta(minutes=5))
    assert fakeClock.now().isoformat() == "2027-01-01T00:05:00"


def test_fake_clock_idles() -> None:
    """
    test_fake_clock_idles: verifies that the FakeClock does not advance with real time.
    """
    date: str = "2027-01-01T00:00:00"
    fakeClock = FakeClock(datetime.fromisoformat(date))
    systemClock = SystemClock()
    now = systemClock.now()
    sleep_duration = timedelta(seconds=2)
    sleep(sleep_duration.total_seconds())
    assert fakeClock.now().isoformat() == date
    assert systemClock.now() > now
