import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

"""`python tests/run_all.py` - discover and run everything, print a summary."""
import os
import sys
import unittest


def main():
    start = os.path.dirname(os.path.abspath(__file__))
    suite = unittest.defaultTestLoader.discover(start, pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    print("\n%d tests, %d failures, %d errors" % (
        result.testsRun, len(result.failures), len(result.errors)))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
