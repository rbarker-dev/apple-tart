# Test methods from apple_tart.main
from apple_tart.main import main


def test_main(capsys):
    # verify we don't get erroneous returns
    assert main() is None
    captured = capsys.readouterr()
    assert captured.out == "Starting apple-tart...\n"
