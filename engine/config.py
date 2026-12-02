"""Global engine settings. Change these here, never inside individual strategies."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STRATEGIES_DIR = ROOT / "strategies"
RESULTS_DIR = ROOT / "results"
LEDGER_DIR = ROOT / "ledger"
CACHE_DIR = ROOT / "data" / "cache"
SCHEMA_DIR = ROOT / "schemas"

# Performance is only ever measured from this date onward. Warm-up data before
# it may be used for signals, but no return before OOS_START is ever reported.
# (Despite the name, this is the start of the reported backtest. Within it, "in
# sample" vs "out of sample" is split at each paper's publication: see
# metrics.publication_cutoff.)
OOS_START = "2018-01-01"

# Sharpe, CAGR and volatility of an in-sample / out-of-sample period are reported
# only once it has this many sessions (about three months); before that only the
# total return and drawdown are shown.
OOS_MIN_DAYS = 63

# Decision at the close of session t, trade at the close of session t + EXEC_LAG.
EXEC_LAG = 1

# Cost charged per unit of traded notional, in basis points (one way).
# A strategy's meta.json "cost_bps" overrides this.
DEFAULT_COST_BPS = 5.0

# Annual rate paid on borrowed cash (negative cash = leverage), in bps, on top of
# the cash rate below (so with no cash rate, borrowing costs exactly this).
BORROW_SPREAD_BPS = 50.0

# Hard limits every strategy must respect (enforced by engine/validate.py).
MAX_GROSS_LEVERAGE = 2.0

# Cash rate. None (the default): a strategy's idle cash earns nothing, because interest
# on idle cash is the investor's own choice, not part of a strategy. Returns are then the
# strategy's positions only, and Sharpe ratios are mean / volatility of those returns
# (no risk-free rate subtracted). Set to "^IRX" (13-week T-bill yield from Yahoo) to credit
# idle cash with the T-bill rate and subtract it in Sharpe ratios instead.
# The factor regression always uses the Fama-French RF column (see metrics.factor_regression).
RISK_FREE_TICKER: str | None = None

# Default benchmark that every strategy is compared against.
BENCHMARK_ID = "spy-buy-hold"

TRADING_DAYS = 252

# ---------------------------------------------------------------------------
# Additions (Milestone 1 engine). Everything below is read by data.py,
# calendar.py, metrics.py and report.py.
# ---------------------------------------------------------------------------

# First date of downloaded history. Only used for warm-up (signals); with ~3
# years before OOS_START a strategy can use a lookback of up to ~700 sessions.
DATA_START = "2015-01-01"

# A session counts as completed only this many minutes after its official
# close, so a partial intraday bar from Yahoo is never used.
SESSION_SETTLE_MINUTES = 30

# Fama-French daily factor files (Ken French data library) and refresh period.
FF_BASE_URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FF_FILES = {
    "ff5": "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",
    "mom": "F-F_Momentum_Factor_daily_CSV.zip",
}
FF_REFRESH_DAYS = 7
FACTOR_MODEL = "FF5+MOM"
FACTOR_NAMES = ["Mkt-RF", "SMB", "HML", "RMW", "CMA", "MOM"]
NEWEY_WEST_LAGS = 5
FACTOR_MIN_OBS = 250          # fewer overlapping days -> factors block is null

# Correlation clustering: average linkage on (1 - corr), cut at 1 - threshold.
CLUSTER_THRESHOLD = 0.5

# Live stats (results live.stats) are only computed once the ledger has this many rows.
LIVE_MIN_DAYS_FOR_STATS = 20

# Number of sample decision dates engine/validate.py calls weights() on.
VALIDATION_SAMPLES = 24

# ---------------------------------------------------------------------------
# Intraday strategies (rebalance "I"): US stocks and ETFs, regular trading hours
# (engine/intraday.py, data from engine/alpaca.py).
# ---------------------------------------------------------------------------
# A decision at time t (e.g. 10:00 ET) trades at the price of minute t + INTRADAY_EXEC_LAG_MIN.
# A decision at the close trades at the next session's opening price.
INTRADAY_EXEC_LAG_MIN = 1
# First date of downloaded 1-minute history (Alpaca's free history starts in 2016).
INTRADAY_DATA_START = "2016-01-04"
INTRADAY_CACHE_DIR = CACHE_DIR / "intraday"
# Alpaca market data (free plan: historical SIP data, all US exchanges, except the latest
# 15 minutes). Keys come from the environment or a local .env file (never committed):
# APCA_API_KEY_ID and APCA_API_SECRET_KEY. Paper-trading keys are enough.
ALPACA_DATA_URL = "https://data.alpaca.markets/v2/stocks"
ALPACA_FEED = "sip"
# Bar sizes a strategy may ask for, in minutes ("1Day" = one bar per session).
INTRADAY_BARS = {"1Min": 1, "5Min": 5, "15Min": 15, "30Min": 30, "60Min": 60, "1Day": None}
INTRADAY_FIELDS = ("open", "high", "low", "close", "volume")
