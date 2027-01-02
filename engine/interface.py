"""The strategy contract.

Every strategy, whether hand-written or AI-generated, is a file
``strategies/<id>/strategy.py`` that defines exactly one class named
``Strategy`` subclassing :class:`BaseStrategy`.

How the engine calls a daily strategy (rebalance "D", "W" or "M")
-----------------------------------------------------------------
* On every *decision date* t (chosen by ``rebalance``), the engine calls
  ``weights(prices, ctx)``.
* ``prices`` holds adjusted daily closes for ``universe`` only: one column per
  ticker and one row per NYSE session, ending **at and including** t. It holds
  at most ``lookback`` rows, so later rows are never passed in. The engine
  itself holds the full history, which is why engine/validate.py forbids the
  introspection (frames, generators, tracebacks, pd.eval/query, file reads)
  that could reach it.
* The return value is the target portfolio as ``{ticker: weight}``. Weights are
  fractions of NAV: 0.25 means 25%, and negative means short. Tickers left out
  get weight 0. Whatever is not invested (1 - sum of weights) sits in cash, which
  earns nothing. Borrowed cash, short positions and trades cost what engine/costs.py says.
* "No change" (for entry/exit strategies): return ``None`` to keep every
  position as it is, or give a ticker the value ``None`` to keep just that one
  (``{"SPY": None, "TLT": 0.0}`` keeps SPY and closes TLT). A kept position is
  not traded and pays no cost; it keeps drifting with its price.
* The trade executes at the close of session t + EXEC_LAG (see engine/config.py).
  Between decision dates the holdings drift with prices; the engine does not
  re-normalise them.
* ``ctx.holdings``, ``ctx.entry_date`` and ``ctx.entry_price`` describe the
  positions held at the close of t, so rules like "exit 10 sessions after
  entry" or "stop out 5% below the entry price" need no bookkeeping of their own.

Daily open, high, low and volume (``fields``)
---------------------------------------------
* ``prices`` is always the closes. A daily strategy that also needs the day's range or its volume
  lists what it needs, e.g. ``fields = ["high", "low", "volume"]``, and finds each in ``ctx.bars``:
  ``ctx.bars["high"]`` is a DataFrame with the same rows and columns as ``prices``. Not for forex.
* ``open``, ``high`` and ``low`` are adjusted like ``prices``, so they compare directly with it (true
  range, stochastics, overnight and intraday returns). ``volume`` is the number of shares in today's
  terms: ``ctx.bars["volume"] * prices`` is the value traded in dollars (Amihud illiquidity, turnover
  = value traded / ``ctx.accounts.market_cap``). Crypto volume is what Yahoo adds up over all
  exchanges. Futures volume is the number of contracts of the month held, so it jumps at a roll.
* They are known at the close, like the closes, and a decision still trades at the next close. A rule that
  buys at the open or sells within the day needs an intraday strategy.
* An index's stock can have NaN there, as in ``prices``.

Intraday strategies (rebalance "I"; US stocks and ETFs, regular hours)
----------------------------------------------------------------------
* ``decision_times`` lists when ``weights`` is called on every session:
  ``"HH:MM"`` (US Eastern clock time; skipped on days that close earlier),
  ``"close"`` (the session's close, 16:00 or the early close) or ``"close-N"``
  (N minutes before the close, so ``"close-1"`` trades at the close every day,
  early closes included).
* ``prices`` holds bars of size ``bar`` ("1Min", "5Min", "15Min", "30Min",
  "60Min" or "1Day"), indexed by the bar's END time: the last ``lookback``
  bars completed by the decision time (a bar still in progress is left out,
  so at 15:59 the last 30-minute bar is the one ending 15:30). Bars
  never span two sessions (the last bar of a day ends at the close) and cover
  regular trading hours only. With ``fields = ["close"]`` (the default) it has
  one column per ticker; with more fields (from open, high, low, close,
  volume) the columns are ``(field, ticker)``, e.g. ``prices["high"]["SPY"]``.
  Prices are adjusted for splits and dividends; volume is adjusted for splits.
* A decision at time t trades at the price of the minute ending at
  t + INTRADAY_EXEC_LAG_MIN (one minute later), so "15:59" trades at the
  close. A decision at ``"close"`` trades at the next session's opening price.
* ``ctx.time`` is the decision time; ``ctx.entry_date`` holds the time each
  position was opened and ``ctx.entry_price`` the price it was opened at.
  ``ctx.sessions_held`` counts bars of ``prices`` since entry.
* Positions held at the close are carried overnight (no forced exit); return
  ``{}`` at a late decision time to be flat overnight.

Crypto (a universe of crypto pairs such as "BTC-USD", "ETH-USD")
------------------------------------------------------------------
* Crypto trades every day, so a crypto strategy runs on the 24/7 calendar:
  every UTC calendar day is a session that closes at 24:00 UTC, weekends
  included. ``prices`` has one row per day, ``lookback`` counts days, and the
  ``ctx`` flags follow calendar days (``is_week_end`` = Sunday, ``is_month_end``
  = the last day of the month). Annualise with 365 days, not 252.
* A universe is either all crypto pairs or none: no mixing with stocks or ETFs.
* Daily closes come from Yahoo (BTC-USD and LTC-USD from 2014; most large coins
  only from 2017-11-09, which allows a lookback of up to ~50 days before 2018).
  A longer lookback or a younger coin starts the backtest later (see "Late
  start" below).
* Intraday crypto (rebalance "I"): Coinbase 1-minute bars for BTC-USD, ETH-USD
  and LTC-USD only; ``decision_times`` are UTC clock times "HH:MM" from 00:01
  to 23:59, "close" (24:00 UTC) or "close-N". The market never closes, so a
  "close" decision fills one minute into the next day, like any other decision.
* Trading costs 25 bps per unit traded, and both leverage and short
  positions pay a borrow rate of 10% a year (crypto borrowing is expensive).

Forex (a universe of currency pairs such as "EUR_USD", "USD_JPY")
------------------------------------------------------------------
* A pair is written BASE_QUOTE in market order (config.FOREX_PAIRS: every pair
  of two G10 currencies, USD EUR JPY GBP CHF CAD AUD NZD NOK SEK). Its price is
  QUOTE per BASE: EUR_USD = 1.08 means one euro costs 1.08 dollars. A weight of
  +0.5 on EUR_USD is long euros worth 50% of NAV against dollars; -0.5 on USD_JPY
  is long yen against dollars. Weights are notional exposure; positions need no
  cash (they are financed by the rollover), so gross exposure is the leverage.
* Forex trades every weekday, so it runs on the 24/5 calendar: one session per
  weekday (holidays included), ``lookback`` counts weekdays, ``ctx.is_week_end``
  is Friday, and anything annualised uses 260, not 252. A universe is either all
  currency pairs or none. (Yahoo FX rates such as "EURUSD=X" are different: they
  are NYSE-calendar signals that cannot be traded.)
* Daily prices are the ECB's reference rates (about 14:15 Frankfurt time), from 1999.
* Carry: a position earns the interest rate of the currency it is long and pays
  the one it is short (the rollover), every session, so total return = price change
  + carry. ``ctx.carry[pair]`` is that annual rate difference r(base) - r(quote) as
  a fraction (0.03 = 3% a year), known at the decision date: the input for carry
  strategies. ``ctx.carry_history`` has every earlier session's rate (a row per session
  from config.DATA_START to the decision date, a column per pair), for signals on past
  rates and for excess returns (price change + rate / 260). The broker's markup (config.FOREX_FINANCING_SPREAD_BPS) is paid on
  every open position; trades pay half the pair's spread plus config.FOREX_COST_BPS.
* Intraday forex (rebalance "I"): Dukascopy 1-minute bid bars; a session runs
  from 17:00 New York time the day before to 17:00 on the day; ``decision_times``
  are New York clock times "HH:MM" (any minute; "17:00" is the "close"),
  "close" or "close-N". A "close" decision fills one minute into the next
  session (Friday's on Sunday at 17:01, after the weekend gap).

Futures (a universe of futures such as "ES=F", "CL=F", "ZN=F")
----------------------------------------------------------------
* A futures ticker is a CME market's root plus "=F" (config.FUTURES_ROOTS: equity
  indices ES NQ RTY YM; rates ZT ZF ZN ZB UB SR3; energy CL BZ NG RB HO; metals GC SI
  HG PL PA; grains ZC ZS ZW KE ZM ZL; livestock LE HE GF; softs KT YO CJ TT; currencies
  6E 6J 6B 6A 6C 6S 6M 6N). "ES=F" holds the front contract, "ES2=F" the contract
  after it, "ES3=F" the one after that. Daily rebalancing only (D, W or M).
* Each is a continuous series: it holds the contract with the most open interest and
  rolls to the next one before expiry. ``prices`` are CME's daily settlement prices,
  back-adjusted so every return is a real return of the contract held (no jump at a
  roll); the last price is a real price, earlier levels are scaled. Use returns,
  ratios and moving averages, not fixed price levels.
* A weight is notional exposure as a fraction of NAV: +1.0 on "ES=F" is long S&P 500
  futures worth 100% of NAV. Positions need no cash and pay no borrow rate (futures
  returns are excess returns), so gross exposure is the leverage. Mixed signs are fine
  (long CL=F, short ZN=F).
* Futures sessions are NYSE sessions (252 a year); compared with the S&P 500.
* Carry: ``ctx.carry[ticker]`` is the annualised roll yield of the contract held
  against the next listed month, ``(ln F_held - ln F_next) / years between them``
  (+0.05 = backwardation of 5% a year, which a long position earns as the contract
  converges; negative = contango). It is a signal: prices already include it. A
  ticker is missing from ``ctx.carry`` when no later month is priced. ``ctx.carry_history``
  has every earlier session's roll yield (a row per session from config.DATA_START to the
  decision date, a column per ticker, NaN while unknown), for averages and regressions.
* A universe is either all futures or none. Trades pay half the market's
  spread plus config.FUTURES_COST_BPS, and each roll trades the position twice (sell old, buy new).
* Contracts are large (one E-mini S&P is about $300k): note the capital a strategy
  needs. Prices come from the owner's private data vault and start in 2012.

Index universes ("SP500": stocks without survivorship bias)
-----------------------------------------------------------
* Put an index name from config.UNIVERSES in ``universe`` (and meta.instruments)
  instead of tickers: ``universe = ["SP500"]``, optionally with tickers outside
  the index such as ``["SP500", "SPY"]``. Daily rebalancing only (D, W or M).
* On each decision date ``prices`` has one column per stock that was in the
  index on that date (point in time, including companies later removed, acquired
  or bankrupt) and has a price that day, plus the extra tickers. The columns
  change from one decision to the next; never hard-code stock tickers.
* A stock's column can start with NaN (it listed within the window): handle
  NaN, e.g. skip stocks without enough history. Prices are Alpaca's adjusted
  daily closes from 2016: a ``lookback`` up to about 500 gives the full backtest, a
  longer one starts it later (see "Late start").
* Weights may only name today's columns. Stocks held but no longer in the index
  are sold at the next decision (whatever ``weights`` returns). A held stock
  whose prices stop (delisted) is closed at its last price.
* With hundreds of stocks, rank and pick a basket (top decile, top 20, ...);
  keep the number of holdings sensible for a small account.

Company accounts (an index universe "with accounts": "SP500_ACCOUNTS")
----------------------------------------------------------------------
* ``universe = ["SP500_ACCOUNTS"]`` is the S&P 500 exactly as above, and ``ctx.accounts`` (class
  Accounts) holds what the companies had reported to the SEC **before** the decision date: a figure
  appears the day after its filing, in the version known then. Columns are the day's members.
* ``ctx.accounts.annual(item)``: a DataFrame with rows 0 (the latest reported fiscal year), 1 (the
  year before) ... and one column per member. ``ctx.accounts.quarterly(item)``: the same for fiscal
  quarters, 0 = the latest reported, 4 = the same quarter a year earlier.
  ``ctx.accounts.trailing(item)``: the sum of the latest four quarters (flows only), a Series.
* ``item`` is one of ACCOUNT_ITEMS below, in dollars (share counts in shares), or ``"period_end"`` /
  ``"filed"``: the date the period ended and the day its figures were (last) filed. Academic studies
  often form portfolios at the end of June on fiscal years that ended in the calendar year before:
  compare ``period_end``.
* ``ctx.accounts.market_cap``: Series, shares outstanding x price at the decision date, in dollars,
  the whole company for each of its share classes. ``ctx.accounts.industry``: the SIC code.
* NaN = not reported, not tagged, or out of date. Banks and insurers often have no current assets,
  cost of goods or operating income. Skip a company without the figures the rule needs; treat a
  missing item as zero only where the paper does (research, advertising, preferred stock ...).
* Figures start about 2010, so at most a few years of history exist at the first decisions.

Late start
----------
* If the prices start too late to fill ``lookback`` before OOS_START (a young
  instrument, or a lookback longer than the history since config.DATA_START), the
  backtest starts on the first session whose initial decision has ``lookback``
  priced sessions for every instrument (engine/backtest.py: report_start). So a
  signal on 60 months of prices uses lookback 1300 and starts in 2020 (an index
  universe: 2021), one on 100 months starts in 2023. Use the length the rules ask
  for, never a shorter one to start earlier. At least config.MIN_BACKTEST_YEARS of
  backtest must remain, or the strategy fails data_coverage. ``weights`` never sees
  a missing price either way.
* Intraday strategies the same, counted in bars (engine/intraday.py: report_start).

All past data
-------------
* A daily rule that uses everything known so far (an expanding window, a model fitted on all past data, an
  indicator or position that is carried forward from the first price) sets ``expanding = True``: ``prices`` then
  starts on the first session on which every instrument is priced (config.DATA_START at the earliest; an index
  universe: 2016) and grows by a row a session. ``lookback`` is then how many sessions the first decision needs.

Rules (checked by engine/validate.py)
-------------------------------------
* Import only ``__future__``, ``dataclasses``, ``engine.interface``, ``math``,
  ``numpy``, ``pandas`` and ``typing`` (validate.ALLOWED_IMPORTS). No I/O,
  network, randomness, introspection or global state.
* Sum of absolute weights at most config.MAX_GROSS_LEVERAGE. No NaN or inf.
* Same input gives the same output, because strategies must be deterministic.
* Return a weight for tickers in ``universe`` only.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import ClassVar, Literal, Mapping

import numpy as np
import pandas as pd

Rebalance = Literal["D", "W", "M", "I"]

#: What ``ctx.accounts`` knows: balance sheet items at the end of the period, then flows during it
#: (spending is positive: capex, dividends, buybacks), then share counts.
ACCOUNT_ITEMS: tuple[str, ...] = (
    "assets", "current_assets", "cash", "short_investments", "receivables", "inventory", "ppe_net", "ppe_gross",
    "goodwill", "intangibles", "liabilities", "current_liabilities", "payables", "tax_payable", "debt_current",
    "debt_long", "deferred_tax", "equity", "minority_interest", "preferred", "retained_earnings",
    "revenue", "cogs", "gross_profit", "sga", "rnd", "advertising", "depreciation", "operating_income",
    "interest_expense", "pretax_income", "income_tax", "income_before_extraordinary", "net_income",
    "operating_cash_flow", "investing_cash_flow", "financing_cash_flow", "capex", "acquisitions", "dividends",
    "buybacks", "stock_issued", "debt_issued", "debt_repaid", "stock_compensation",
    "shares", "shares_basic", "shares_diluted")


@dataclass(frozen=True)
class Accounts:
    """Company accounts known before a decision date (see "Company accounts" above)."""

    tickers: tuple[str, ...]
    annual_values: np.ndarray        # (fiscal years back, items, tickers)
    quarterly_values: np.ndarray     # (fiscal quarters back, items, tickers)
    annual_dates: np.ndarray         # (period end and filing day, fiscal years back, tickers)
    quarterly_dates: np.ndarray
    market_cap: pd.Series
    industry: pd.Series

    def annual(self, item: str) -> pd.DataFrame:
        """``item`` by fiscal year: rows 0 (latest reported), 1, ...; columns = tickers."""
        return self._table(self.annual_values, self.annual_dates, item)

    def quarterly(self, item: str) -> pd.DataFrame:
        """``item`` by fiscal quarter: rows 0 (latest reported), 1, ...; columns = tickers."""
        return self._table(self.quarterly_values, self.quarterly_dates, item)

    def trailing(self, item: str) -> pd.Series:
        """Sum of the latest four reported quarters (NaN unless all four are known)."""
        return self.quarterly(item).iloc[:4].sum(min_count=4)

    def _table(self, values: np.ndarray, dates: np.ndarray, item: str) -> pd.DataFrame:
        if item in ("period_end", "filed"):
            return pd.DataFrame(dates[("period_end", "filed").index(item)].astype("datetime64[ns]"), columns=list(self.tickers))
        if item not in ACCOUNT_ITEMS:
            raise KeyError(f"no account item {item!r}; known: {', '.join(ACCOUNT_ITEMS)}")
        return pd.DataFrame(values[:, ACCOUNT_ITEMS.index(item), :].copy(), columns=list(self.tickers))


@dataclass(frozen=True)
class Context:
    """Facts about the decision date t, all knowable at the time of the decision.

    Calendar: the NYSE schedule is published in advance (and the crypto calendar
    is every day), so knowing how many sessions are left in the month is not
    look-ahead.

    Positions: what the strategy holds at the decision (the close of t for a
    daily strategy), after any trade that executed by then (an order still
    waiting to execute is not included). Only universe tickers with a non-zero
    weight appear. A position's entry is the session (intraday: the minute)
    that opened it; adding to it or trimming it keeps the entry, while closing
    it or flipping between long and short starts a new one. ``entry_price`` is
    the adjusted price it was opened at, on the same basis as ``prices``, so
    ``prices[t].iloc[-1] / ctx.entry_price[t] - 1`` is the position's price
    change since entry.
    """

    date: pd.Timestamp           # decision date t (a NYSE session; crypto: a UTC day; forex: a weekday)
    session_of_month: int        # 1 = first session of t's month
    sessions_left_in_month: int  # sessions after t in the same month; 0 = t is the last
    is_month_end: bool           # t is the last session of its month
    is_week_end: bool            # t is the last session of its week (crypto: Sunday; forex: Friday)
    holdings: Mapping[str, float] = field(default_factory=dict)            # {ticker: weight of NAV}
    entry_date: Mapping[str, pd.Timestamp] = field(default_factory=dict)   # {ticker: when it was opened}
    entry_price: Mapping[str, float] = field(default_factory=dict)         # {ticker: adjusted price then}
    time: pd.Timestamp | None = None   # intraday: the decision time (US Eastern / New York; crypto UTC); else None
    is_close: bool = True              # intraday: True at the "close" decision; daily: always True
    # forex: {pair: r(base) - r(quote) a year}; futures: {ticker: annual roll yield}; else {}
    carry: Mapping[str, float] = field(default_factory=dict)
    carry_history: pd.DataFrame | None = None   # the same for every session up to the decision date, a column per ticker
    accounts: Accounts | None = None   # an index universe with accounts: what was reported before the date
    bars: Mapping[str, pd.DataFrame] = field(default_factory=dict)   # daily: {field: table like prices} for ``fields``

    def sessions_held(self, ticker: str, prices: pd.DataFrame) -> int:
        """Rows of ``prices`` since ``ticker`` was entered (0 on entry; 0 if not held).

        Daily strategies: sessions. Intraday strategies: bars. ``prices`` is the
        window passed to ``weights``, so positions older than the window count
        as ``len(prices)``.
        """
        entered = self.entry_date.get(ticker)
        if entered is None:
            return 0
        return int((prices.index > entered).sum())


class BaseStrategy:
    """Subclass this as ``class Strategy(BaseStrategy)`` in strategy.py."""

    #: Tickers the strategy may trade, matching meta.json "instruments" exactly
    #: (or an index name such as "SP500" for that index's point-in-time members).
    universe: ClassVar[list[str]] = []
    #: "D" = call every session, "W" = last session of each week,
    #: "M" = last session of each month, "I" = intraday at ``decision_times``.
    rebalance: ClassVar[Rebalance] = "M"
    #: Rows of history passed to ``weights``: sessions (daily) or bars (intraday).
    #: There are about 750 sessions before OOS_START to fill it (an index universe: 500);
    #: a longer one, or a younger instrument, delays the start (see "Late start").
    lookback: ClassVar[int] = 260
    #: Daily only: True = ``prices`` and ``ctx.bars`` hold every session since the history begins (for a rule
    #: that uses all past data, e.g. an expanding window), and ``lookback`` is the least the first decision needs.
    expanding: ClassVar[bool] = False
    #: Intraday only: decision times ("HH:MM" US Eastern, or "close") and bar size.
    decision_times: ClassVar[list[str]] = []
    bar: ClassVar[str] = "1Min"
    #: Intraday: the columns of ``prices``. Daily: what the strategy needs beyond closes (``ctx.bars``).
    fields: ClassVar[list[str]] = ["close"]

    def weights(self, prices: pd.DataFrame, ctx: Context) -> dict[str, float | None] | None:
        raise NotImplementedError
