# Test methods from apple_tart.main
import pytest

from apple_tart.main import main


def test_main(capsys: pytest.CaptureFixture[str]) -> None:
    # verify we don't get erroneous returns
    main()
    captured = capsys.readouterr()
    assert captured.out == "Starting apple-tart...\n"
