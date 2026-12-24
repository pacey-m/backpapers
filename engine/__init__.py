"""Backpapers backtest engine. See CLAUDE.md for the architecture overview."""
import os

# One thread per process for the linear algebra inside numpy. Backtests already run side by side
# (engine/library.py), and strategies that invert a 500-stock matrix would otherwise start a thread
# per core each and spend most of their time waiting for one another. Read by numpy when it loads.
for _name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")
