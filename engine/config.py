"""Global engine settings. Change these here, never inside individual strategies."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STRATEGIES_DIR = ROOT / "strategies"
RESULTS_DIR = ROOT / "results"
LEDGER_DIR = ROOT / "ledger"
# Market data (engine/store.py). The private data vault (repo backpapers-data) holds every series
# the library uses, updated daily by engine/collect.py; CACHE_DIR (gitignored) holds the same
# files for series the vault does not have yet. By default the vault is the folder next to this one.
VAULT_DIR = Path(os.environ.get("BACKPAPERS_VAULT_DIR") or ROOT.parent / "backpapers-data")
CACHE_DIR = ROOT / "data" / "cache"
RUNS_CACHE_DIR = ROOT / "data" / "runs-cache"        # finished backtests, reused by the next run (library.py)
LEDGER_PARTS_DIR = ROOT / "data" / "ledger-parts"    # new records of each machine of the daily run (track.py)
# Processes that backtest the library side by side (library.run_library; GitHub's runners
# have 4 cores). Environment variable BACKPAPERS_WORKERS overrides it (1 = one at a time).
RUN_WORKERS = int(os.environ.get("BACKPAPERS_WORKERS") or min(4, os.cpu_count() or 1))
# A finished backtest is kept with its state this many sessions before its end. The next run goes on
# from there (bt.extend_backtest), so a price corrected within these sessions costs nothing extra.
RESUME_SESSIONS = 10
# A strategy still running after this long is stopped and fails (Linux), so that one endless loop
# never holds up the daily run.
STRATEGY_TIMEOUT_S = 40 * 60
# A stored backtest carried on over new sessions (bt.extend_backtest) is still run again in
# full every this many days to twice that (spread by strategy): extensions ignore dividends
# rescaling older adjusted prices, so this keeps any rule on price levels in step.
EXTEND_FULL_DAYS = 28
SCHEMA_DIR = ROOT / "schemas"

# Performance is only ever measured from this date onward. Warm-up data before
# it may be used for signals, but no return before OOS_START is ever reported.
# (Despite the name, this is the start of the reported backtest. Within it, "in
# sample" vs "out of sample" is split at each paper's publication: see
# metrics.publication_cutoff.)
OOS_START = "2018-01-01"

# Late start: a strategy whose prices start too late for its lookback (a coin launched
# in 2020, an ETF launched in 2019, a signal on five years of prices) begins its reported backtest once
# every instrument has a full warm-up window (engine/backtest.py: report_start), not
# on OOS_START. That later start must still leave this many years of backtest.
MIN_BACKTEST_YEARS = 3

# Sharpe, CAGR and volatility of an in-sample / out-of-sample period are reported
# only once it has this many sessions (about three months); before that only the
# total return and drawdown are shown.
OOS_MIN_DAYS = 63

# Decision at the close of session t, trade at the close of session t + EXEC_LAG.
EXEC_LAG = 1

# --- Costs of stocks and ETFs (engine/costs.py; the other markets' are in their sections below) ---
# Commission and slippage of a small account per unit traded (one way), in basis points. It comes
# on top of half the instrument's own bid-ask spread.
COST_BPS = 1.0
# Half the bid-ask spread is measured for every stock and ETF from real quotes (engine/download.py:
# spreads): the median over SPREAD_SECONDS from each of these times (US Eastern), which are spread
# over the years, quiet and busy days, and the trading day. Measured once per ticker and then kept,
# so a live record never changes its terms.
SPREAD_TIMES = ("2019-03-13 11:00", "2020-09-16 15:30", "2021-11-10 13:00", "2023-04-19 15:45",
                "2024-10-09 11:00", "2025-08-13 15:30", "2026-05-13 13:00", "2026-11-11 15:45")
SPREAD_SECONDS = 4
# Used where no quote was found (the median is about 2, 90% of the ETFs used are under 10).
HALF_SPREAD_BPS = 5.0
# Annual fee on short positions: what a broker charges for stocks and ETFs that are easy to borrow ...
SHORT_BORROW_BPS = 50.0
# ... and for the funds that are not: leveraged, inverse, volatility and single-commodity ones.
HARD_TO_BORROW_BPS = 500.0
HARD_TO_BORROW = frozenset((
    "BOIL", "DRIP", "DUST", "ERX", "FAS", "FAZ", "GUSH", "JDST", "JNUG", "KOLD", "LABD", "LABU", "NUGT", "PSQ",
    "QID", "QLD", "SCO", "SDOW", "SDS", "SH", "SOXL", "SOXS", "SPXL", "SPXS", "SPXU", "SQQQ", "SRTY", "SSO", "SVIX",
    "SVXY", "TBT", "TMF", "TMV", "TNA", "TQQQ", "TZA", "UCO", "UDOW", "UNG", "UPRO", "URTY", "USO", "UVIX", "UVXY",
    "VIXM", "VIXY", "VXX", "VXZ", "YANG", "YINN"))
# Annual rate on borrowed cash (weights above 100%), on top of the cash rate: the effective federal
# funds rate, known the day before (engine/forex.py: cash_rate). Idle cash earns nothing, because
# interest on it is the investor's own choice, not part of a strategy.
BORROW_SPREAD_BPS = 150.0

# Hard limits every strategy must respect (enforced by engine/validate.py).
MAX_GROSS_LEVERAGE = 2.0

# Default benchmark that every strategy is compared against.
BENCHMARK_ID = "spy-buy-hold"

TRADING_DAYS = 252

# ---------------------------------------------------------------------------
# Additions (Milestone 1 engine). Everything below is read by data.py,
# calendar.py, metrics.py and report.py.
# ---------------------------------------------------------------------------

# First date of downloaded history. Only used for warm-up (signals): a lookback of up to
# ~750 sessions is filled before OOS_START, a longer one starts the backtest later.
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
FF_REFRESH_DAYS = 7           # the library publishes once a month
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
# Alpaca market data (free plan: historical SIP data, all US exchanges, except the latest
# 15 minutes). Keys come from the environment or a local .env file (never committed):
# APCA_API_KEY_ID and APCA_API_SECRET_KEY. Paper-trading keys are enough.
ALPACA_DATA_URL = "https://data.alpaca.markets/v2/stocks"
ALPACA_FEED = "sip"
# Bar sizes a strategy may ask for, in minutes ("1Day" = one bar per session).
INTRADAY_BARS = {"1Min": 1, "5Min": 5, "15Min": 15, "30Min": 30, "60Min": 60, "1Day": None}
INTRADAY_FIELDS = ("open", "high", "low", "close", "volume")

# ---------------------------------------------------------------------------
# Crypto (24/7 calendar). A strategy whose tickers are all crypto pairs (names
# ending in CRYPTO_SUFFIX, e.g. "BTC-USD", the same names on Yahoo and Coinbase)
# runs on the crypto calendar: every UTC calendar day is a session that closes at
# 24:00 UTC. A universe may not mix crypto pairs and exchange-listed tickers.
# Daily closes come from Yahoo; intraday strategies get Coinbase 1-minute candles
# (engine/coinbase.py, free, no keys).
# ---------------------------------------------------------------------------
CRYPTO_SUFFIX = "-USD"
CRYPTO_DAYS_PER_YEAR = 365
# Taker fee of a small account on a major exchange, per unit traded (one way).
CRYPTO_COST_BPS = 25.0
# Crypto borrowing is expensive (margin interest, perpetual funding): this annual rate is
# paid on leverage (negative cash) AND on short positions.
CRYPTO_BORROW_SPREAD_BPS = 1000.0
CRYPTO_BENCHMARK_ID = "btc-buy-hold"
# Coins with Coinbase 1-minute history from before CRYPTO_INTRADAY_DATA_START (the only
# ones an intraday crypto strategy can use with reporting from OOS_START).
CRYPTO_INTRADAY_TICKERS = ("BTC-USD", "ETH-USD", "LTC-USD")
CRYPTO_INTRADAY_DATA_START = "2017-12-01"
COINBASE_URL = "https://api.exchange.coinbase.com"
COINBASE_REQUESTS_PER_SECOND = 8      # Coinbase allows 10 a second per IP for public data

# ---------------------------------------------------------------------------
# Forex (24/5 calendar, engine/forex.py). A strategy whose tickers are all currency
# pairs written BASE_QUOTE (e.g. "EUR_USD": US dollars per euro, the OANDA style) runs
# on the forex calendar: every weekday is a session. Yahoo FX rates such as "EURUSD=X"
# are NOT forex pairs here: they stay NYSE-calendar signals, as before.
# ---------------------------------------------------------------------------
FOREX_SEPARATOR = "_"
# The G10 currencies. Every pair of two of them in market convention (FOREX_PAIRS) can be traded.
FOREX_CURRENCIES = ("USD", "EUR", "JPY", "GBP", "CHF", "CAD", "AUD", "NZD", "NOK", "SEK")
# Market-convention order: the currency that comes first is the base (EUR_USD, not USD_EUR).
FOREX_PRIORITY = ("EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "NOK", "SEK", "JPY")
FOREX_PAIRS = tuple(f"{a}{FOREX_SEPARATOR}{b}" for i, a in enumerate(FOREX_PRIORITY)
                    for b in FOREX_PRIORITY[i + 1:])
FOREX_DAYS_PER_YEAR = 260
# Commission and slippage of a small account, on top of half the pair's bid-ask spread.
FOREX_COST_BPS = 1.0
# Half the bid-ask spread of each currency against the dollar in bps (an estimate from typical
# quotes, not measured). A cross such as EUR_JPY pays both of its currencies' halves.
FOREX_HALF_SPREAD_BPS = {"USD": 0.0, "EUR": 0.3, "JPY": 0.4, "GBP": 0.5, "CAD": 0.6, "CHF": 0.7, "AUD": 0.7,
                         "NZD": 1.0, "NOK": 3.0, "SEK": 3.0}
# Holding a pair overnight earns (or pays) the interest-rate difference between its two
# currencies (the rollover, computed from the rates below). Brokers keep a markup on it:
# this annual rate is paid on every open position, long or short (gross exposure).
FOREX_FINANCING_SPREAD_BPS = 100.0
FOREX_BENCHMARK_ID = "fx-dollar-basket"
# Daily prices: the ECB's euro foreign exchange reference rates (official, free, one file,
# published around 16:00 Frankfurt time on TARGET business days). A pair's price is the
# cross of two euro rates. A missing day (a TARGET holiday) repeats the last rate.
ECB_RATES_URL = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"
ECB_TIMEZONE = "Europe/Berlin"
ECB_PUBLISHED = "16:00"
# Short-term interest rates for the rollover, from FRED (free, no key), in percent a
# year: (series id, "D" daily or "M" monthly). A daily value is used from the next
# day; a monthly average from the first day of the month after next (when it is
# certainly published), so neither returns nor signals ever use a rate before it was known.
FRED_CSV_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
FOREX_RATE_SERIES = {
    "USD": ("DFF", "D"),                  # effective federal funds rate
    "EUR": ("ECBDFR", "D"),               # ECB deposit facility rate
    "GBP": ("IUDSOIA", "D"),              # SONIA
    "JPY": ("IRSTCI01JPM156N", "M"),      # call money rate (OECD)
    "CHF": ("IRSTCI01CHM156N", "M"),
    "CAD": ("IRSTCI01CAM156N", "M"),
    "AUD": ("IRSTCI01AUM156N", "M"),
    "NZD": ("IR3TIB01NZM156N", "M"),      # 3-month interbank (the call-money series stopped in 2024)
    "NOK": ("IRSTCI01NOM156N", "M"),
    "SEK": ("IR3TIB01SEM156N", "M"),      # 3-month interbank (the call-money series stopped in 2020)
}
# Intraday forex (rebalance "I"): Dukascopy's free 1-minute bid candles (engine/dukascopy.py,
# no keys). A session is the FX trading day, 17:00 to 17:00 New York time; decision times
# are New York clock times. The first download of a pair takes 10-20 minutes.
FOREX_INTRADAY_DATA_START = "2017-12-01"
DUKASCOPY_URL = "https://datafeed.dukascopy.com/datafeed"
DUKASCOPY_SECONDS_BETWEEN_REQUESTS = 0.05

# ---------------------------------------------------------------------------
# Index universes (engine/universe.py): a daily strategy may put an index name such as
# "SP500" in its universe instead of tickers. On each decision date it then sees, and may
# trade, the stocks that were in the index on that date (point in time), including those
# later removed or delisted, so the backtest has no survivorship bias. Prices are Alpaca's
# split- and dividend-adjusted daily closes (free, from 2016; keys needed to download).
# ---------------------------------------------------------------------------
UNIVERSES = {
    "SP500": {
        "name": "S&P 500",
        # Membership 1996 to its last update, one row per change, tickers as traded that day
        # (hand-checked, MIT licence). Renamed 2026-12 (the old "... & Changes (Updated).csv"
        # link gives 404; the cached copy stopped at 2026-08-18) ...
        "history_url": ("https://raw.githubusercontent.com/fja05680/sp500/master/"
                        "S%26P%20500%20Historical%20Components.csv"),
        # ... then the dated changes since, and today's list, from Wikipedia.
        "changes_url": "https://en.wikipedia.org/w/index.php?title=Historical_components_of_the_S%26P_500&action=raw",
        "current_url": "https://en.wikipedia.org/w/index.php?title=List_of_S%26P_500_companies&action=raw",
    },
}
# The same index, with the members' company accounts (engine/accounts.py): strategies that read
# reported figures use this name, so a new filing concerns no other strategy.
UNIVERSES["SP500_ACCOUNTS"] = UNIVERSES["SP500"] | {"name": "S&P 500 with company accounts", "same_as": "SP500",
                                                    "accounts": True}
# How many fiscal years and quarters back ctx.accounts reaches (0 = the latest reported).
ACCOUNT_YEARS = 6
ACCOUNT_QUARTERS = 13
UNIVERSE_DATA_START = "2016-01-04"     # Alpaca's free daily history starts here
# A removed stock's prices are still refreshed for this many sessions after it left the
# index, so a strategy holding it can sell it at real prices.
UNIVERSE_EXIT_SESSIONS = 30
# Wikipedia's list of today's members is edited by hand and lags the dated changes by a
# few days (2026-12-21's changes were still missing from it the next day): a dated change
# at most this many days old wins over the list where the two disagree.
UNIVERSE_LIST_LAG_DAYS = 14
# A ticker without the latest close (Yahoo late, a foreign holiday) holds back only the strategies
# that use it, to its last real close, for at most this many sessions; after that it counts as
# dead. Index members get less time: a stock without a price is usually a finished takeover.
LATE_SESSIONS = 10
LATE_MEMBER_SESSIONS = 2
# data_coverage fails if fewer index members than this have a price on some session.
UNIVERSE_MIN_COVERAGE = 0.97

# ---------------------------------------------------------------------------
# Futures (engine/futures.py). A strategy whose tickers are all futures, written like
# Yahoo's continuous tickers ("ES=F": the E-mini S&P 500's front contract; "ES2=F": the
# contract after it), runs on the futures calendar: NYSE sessions with futures settings.
# Prices are CME's daily settlement prices from Databento (bought 2026-12-07), kept in the
# owner's PRIVATE data vault (the backpapers-data repo), never in this repo: the engine
# reads them from FUTURES_DATA_DIR. Without that folder futures strategies cannot run.
# ---------------------------------------------------------------------------
FUTURES_SUFFIX = "=F"
# Root symbol -> (name, sector): the 41 CME Globex markets whose history was bought.
FUTURES_ROOTS: dict[str, tuple[str, str]] = {
    "ES": ("E-mini S&P 500", "equity"), "NQ": ("E-mini Nasdaq-100", "equity"),
    "RTY": ("E-mini Russell 2000", "equity"), "YM": ("E-mini Dow", "equity"),
    "ZT": ("2-year T-note", "rates"), "ZF": ("5-year T-note", "rates"), "ZN": ("10-year T-note", "rates"),
    "ZB": ("30-year T-bond", "rates"), "UB": ("Ultra T-bond", "rates"), "SR3": ("3-month SOFR", "rates"),
    "CL": ("WTI crude oil", "energy"), "BZ": ("Brent crude oil", "energy"),
    "NG": ("Henry Hub natural gas", "energy"), "RB": ("RBOB gasoline", "energy"),
    "HO": ("NY Harbor ULSD (heating oil)", "energy"),
    "GC": ("Gold", "metals"), "SI": ("Silver", "metals"), "HG": ("Copper", "metals"),
    "PL": ("Platinum", "metals"), "PA": ("Palladium", "metals"),
    "ZC": ("Corn", "grains"), "ZS": ("Soybeans", "grains"), "ZW": ("Chicago SRW wheat", "grains"),
    "KE": ("KC HRW wheat", "grains"), "ZM": ("Soybean meal", "grains"), "ZL": ("Soybean oil", "grains"),
    "LE": ("Live cattle", "livestock"), "HE": ("Lean hogs", "livestock"), "GF": ("Feeder cattle", "livestock"),
    "KT": ("Coffee (CME look-alike)", "softs"), "YO": ("Sugar No. 11 (CME look-alike)", "softs"),
    "CJ": ("Cocoa (CME look-alike)", "softs"), "TT": ("Cotton (CME look-alike)", "softs"),
    "6E": ("Euro", "currencies"), "6J": ("Japanese yen", "currencies"), "6B": ("British pound", "currencies"),
    "6A": ("Australian dollar", "currencies"), "6C": ("Canadian dollar", "currencies"),
    "6S": ("Swiss franc", "currencies"), "6M": ("Mexican peso", "currencies"),
    "6N": ("New Zealand dollar", "currencies"),
}
# "ES=F" is contract 1 (the front), "ES2=F" contract 2, up to this many.
FUTURES_MAX_RANK = 3
# Contract 1 is the one with the most open interest among this many nearest months that have
# real open interest (so short-rate futures, whose open interest peaks a year or more out,
# stay near the front; engine/futures.py).
FUTURES_ROLL_CANDIDATES = 4
# Where the vault's futures files are.
FUTURES_DATA_DIR = VAULT_DIR / "data" / "futures"
# Commission and slippage of a small account per unit traded (one way), on top of half the market's
# bid-ask spread below. Rolling to the next contract trades twice (engine/costs.py).
FUTURES_COST_BPS = 1.0
# Half the bid-ask spread in bps: half a tick at the median price of 2012-2026 where the market is
# usually one tick wide, more for the thinner ones (an estimate: the vault has no quotes).
FUTURES_HALF_SPREAD_BPS = {
    "ES": 0.3, "NQ": 0.2, "RTY": 0.5, "YM": 0.4, "ZT": 0.2, "ZF": 0.35, "ZN": 0.6, "ZB": 1.1, "UB": 1, "SR3": 0.3,
    "CL": 0.8, "BZ": 1, "NG": 2.0, "RB": 2.0, "HO": 2.0, "GC": 0.5, "SI": 1.5, "HG": 1.0, "PL": 3.0, "PA": 10.0,
    "ZC": 2.8, "ZS": 1.2, "ZW": 2.0, "KE": 3.0, "ZM": 1.5, "ZL": 2.0, "LE": 2.0, "HE": 3.0, "GF": 4.0, "KT": 10.0,
    "YO": 10.0, "CJ": 10.0, "TT": 10.0, "6E": 0.2, "6J": 0.3, "6B": 0.4, "6A": 0.4, "6C": 0.4, "6S": 0.4, "6M": 1.0,
    "6N": 0.6}
# A futures position needs no cash (only margin, which stays in the account and earns
# nothing, like all idle cash here), so futures returns are excess returns, weights are
# notional exposure and leverage or shorts pay no borrow rate. Compared with the S&P 500
# (same sessions).
FUTURES_BENCHMARK_ID = BENCHMARK_ID

# Per-calendar settings. "nyse" is everything listed on a US exchange (stocks, ETFs, indices, Yahoo
# FX rates used as signals); "crypto", "forex" and "futures" are the calendars above. engine/costs.py
# explains the costs. half_spread_bps is for instruments without their own. needs_cash: positions
# are paid for in cash. credit_carry: the market's carry (forex rollover) is part of the return;
# futures carry (roll yield) is already in the futures prices, so it is a signal only.
CALENDARS = {
    "nyse": {"periods_per_year": TRADING_DAYS, "cost_bps": COST_BPS, "half_spread_bps": HALF_SPREAD_BPS,
             "short_borrow_bps": SHORT_BORROW_BPS, "borrow_spread_bps": BORROW_SPREAD_BPS, "borrow_at_cash_rate": True,
             "financing_spread_bps": 0.0, "needs_cash": True, "credit_carry": False, "benchmark_id": BENCHMARK_ID},
    "crypto": {"periods_per_year": CRYPTO_DAYS_PER_YEAR, "cost_bps": CRYPTO_COST_BPS, "half_spread_bps": 0.0,
               "short_borrow_bps": CRYPTO_BORROW_SPREAD_BPS, "borrow_spread_bps": CRYPTO_BORROW_SPREAD_BPS,
               "borrow_at_cash_rate": False, "financing_spread_bps": 0.0, "needs_cash": True, "credit_carry": False,
               "benchmark_id": CRYPTO_BENCHMARK_ID},
    "forex": {"periods_per_year": FOREX_DAYS_PER_YEAR, "cost_bps": FOREX_COST_BPS, "half_spread_bps": 2.0,
              "short_borrow_bps": 0.0, "borrow_spread_bps": 0.0, "borrow_at_cash_rate": False,
              "financing_spread_bps": FOREX_FINANCING_SPREAD_BPS, "needs_cash": False, "credit_carry": True,
              "benchmark_id": FOREX_BENCHMARK_ID},
    "futures": {"periods_per_year": TRADING_DAYS, "cost_bps": FUTURES_COST_BPS, "half_spread_bps": 3.0,
                "short_borrow_bps": 0.0, "borrow_spread_bps": 0.0, "borrow_at_cash_rate": False,
                "financing_spread_bps": 0.0, "needs_cash": False, "credit_carry": False,
                "benchmark_id": FUTURES_BENCHMARK_ID},
}
