"""Generate TPC-H parquet files into the shared cache: python gen_data.py <sf>."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import pytond_repro as R

print(R.generate(float(sys.argv[1]) if "." in sys.argv[1] else int(sys.argv[1])))
