"""Run the complete offline suite, including tests in each owning skill directory."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch


def main():
    root = Path(__file__).resolve().parents[2]
    paths = [root / "shared" / "tests", *sorted((root / "skills").glob("*/tests"))]
    suite = unittest.TestSuite(unittest.TestLoader().discover(str(path)) for path in paths)
    verbosity = 2 if "-v" in sys.argv else 0
    def blocked(*args, **kwargs):
        raise AssertionError("Offline suite must mock network access.")
    with patch("socket.socket.connect", blocked), patch("socket.create_connection", blocked):
        result = unittest.TextTestRunner(verbosity=verbosity).run(suite)
    raise SystemExit(not result.wasSuccessful())


if __name__ == "__main__":
    main()

