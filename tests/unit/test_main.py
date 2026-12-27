# Test methods from apple_tart.main
from datetime import datetime

import pytest

from apple_tart.core.Clock import FakeClock
from apple_tart.core.IDs import SequentialIdGen
from apple_tart.main import main


def test_main(capsys: pytest.CaptureFixture[str]) -> None:
    date: str = "2027-01-01T00:00:00"

    fakeClock = FakeClock(datetime.fromisoformat(date))
    idGen = SequentialIdGen()
    # verify we don't get erroneous returns
    main(clock=fakeClock, id_gen=idGen)
    captured = capsys.readouterr()
    assert captured.out == "Starting apple-tart...\n"
