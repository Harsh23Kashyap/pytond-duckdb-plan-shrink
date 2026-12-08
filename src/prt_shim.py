"""Import prt.integrity from the toolkit without installing it."""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "toolkit")))
from prt.integrity import check_seal, open_new, run_with_receipt  # noqa: E402,F401
