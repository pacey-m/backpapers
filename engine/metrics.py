"""Performance statistics. Every function takes daily return Series (fractions).

Definitions (they are also shown on the site's Methodology page)
-----------------------------------------------------------------
* excess return   = daily net return - daily cash return (rf). rf is zero by default
                    (config.RISK_FREE_TICKER is None: cash earns nothing), so "excess" is then
                    the net return itself and the Sharpe ratio is mean / volatility.
* sharpe          = mean(excess) / std(excess, ddof=1) * sqrt(252)
* sortino         = mean(excess) * 252 / (sqrt(mean(min(excess, 0)^2)) * sqrt(252))
* vol             = std(daily return, ddof=1) * sqrt(252)
* total_return    = prod(1 + r) - 1
* cagr            = (1 + total_return) ** (1 / years) - 1, years = (last date - first date) / 365.25 days
* max_drawdown    = min(NAV / running peak - 1), with NAV starting at 1.0 before the
                    first day; start = date of the peak, end = date of the trough
* calmar          = cagr / |max_drawdown|
* skew, kurtosis  = sample skewness and EXCESS kurtosis of daily returns (pandas, bias-corrected)
* monthly stats   = from compounded calendar-month returns (the last month may be partial)
* avg_gross_exposure = mean over days of sum |end-of-day holdings|
* turnover        = sum of daily traded notional (two-sided, sum |w_target - w_drifted|) / years
* breakeven_bps   = annual GROSS excess return (mean daily gross excess * 252, before any
                    costs) / annual turnover * 1e4: the one-way cost per unit traded that would
                    reduce the excess return to zero. null if gross excess <= 0 or turnover == 0.
* psr             = Probabilistic Sharpe Ratio (Bailey & Lopez de Prado 2012) vs SR* = 0:
                    Phi((SR - SR*) * sqrt(T - 1) / sqrt(1 - skew * SR + (kurt_excess + 2) / 4 * SR^2)),
                    with SR the NON-annualised daily Sharpe and T the number of days.
* deflated_sharpe = PSR with SR* = SR0 (Bailey & Lopez de Prado 2014), where
                    SR0 = sqrt(V) * ((1 - g) * Phi^-1(1 - 1/N) + g * Phi^-1(1 - 1/(N e))),
                    N = number of trials (active non-benchmark strategies), V = variance of
                    the trials' daily Sharpe ratios, g = Euler-Mascheroni. null if N < 2.
* beta / correlation_to_benchmark: on overlapping daily excess returns.
Anything not computable (too few points, zero variance, NaN, inf) is None.

252 above is the number of sessions a year, P. Crypto strategies trade every day,
so their stats use P = 365 (config.CRYPTO_DAYS_PER_YEAR) wherever 252 appears
(the ``periods`` argument). PSR / deflated Sharpe compare daily Sharpe ratios of
all trials, so :func:`daily_sharpe` reports them per NYSE session (a crypto daily
Sharpe is scaled by sqrt(365 / 252)).
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy.stats import norm

from engine import config

TD = config.TRADING_DAYS
EULER_GAMMA = 0.5772156649015329

STAT_KEYS = [
    "total_return", "cagr", "vol", "sharpe", "sortino", "max_drawdown", "max_drawdown_start",
    "max_drawdown_end", "calmar", "skew", "kurtosis", "best_month", "worst_month",
    "pct_positive_months", "avg_gross_exposure", "turnover", "breakeven_bps", "psr",
    "deflated_sharpe", "beta_to_benchmark", "correlation_to_benchmark",
]


def clean(x):
    """Convert to a plain float, or None if NaN/inf/None. Leaves strings alone."""
    if x is None or isinstance(x, str):
        return x
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def _std(x: pd.Series) -> float:
    return float(x.std(ddof=1)) if len(x) > 1 else float("nan")


def years_between(index: pd.DatetimeIndex) -> float:
    """Calendar years spanned by a date index: (last - first) / 365.25 days."""
    if len(index) < 2:
        return float("nan")
    return (index[-1] - index[0]).days / 365.25


def nav(returns: pd.Series) -> pd.Series:
    """Growth of $1: cumulative product of (1 + r)."""
    return (1.0 + returns).cumprod()


def drawdown(returns: pd.Series) -> pd.Series:
    """Drawdown from the running peak (the starting NAV of 1.0 counts as a peak)."""
    v = nav(returns)
    peak = v.cummax().clip(lower=1.0)
    return v / peak - 1.0


def max_drawdown(returns: pd.Series) -> tuple[float | None, str | None, str | None]:
    """(max drawdown, peak date, trough date). Dates are YYYY-MM-DD strings."""
    if len(returns) == 0:
        return None, None, None
    dd = drawdown(returns)
    trough = dd.idxmin()
    if dd.loc[trough] >= 0:
        return 0.0, None, None
    v = nav(returns).loc[:trough]
    peak_val = max(1.0, float(v.max()))
    at_peak = v[v >= peak_val - 1e-15]
    peak = at_peak.index[-1] if len(at_peak) else returns.index[0]
    return float(dd.loc[trough]), f"{peak:%Y-%m-%d}", f"{trough:%Y-%m-%d}"


def sharpe(excess: pd.Series, periods: int = TD) -> float | None:
    """Annualised Sharpe ratio of daily excess returns (``periods`` sessions a year)."""
    s = _std(excess)
    return clean(excess.mean() / s * math.sqrt(periods)) if s and s > 0 else None


def sortino(excess: pd.Series, periods: int = TD) -> float | None:
    """Annualised Sortino ratio (downside deviation around zero)."""
    if len(excess) < 2:
        return None
    dd = math.sqrt(float((np.minimum(excess, 0.0) ** 2).mean()))
    return clean(excess.mean() * periods / (dd * math.sqrt(periods))) if dd > 0 else None


def psr(sr_daily: float, skew: float, kurt_excess: float, n: int, sr_star: float = 0.0) -> float | None:
    """Probabilistic Sharpe Ratio: P(true SR > sr_star) given the sample (daily, non-annualised SRs)."""
    vals = [sr_daily, skew, kurt_excess, sr_star]
    if n < 3 or any(clean(v) is None for v in vals):
        return None
    denom = 1.0 - skew * sr_daily + (kurt_excess + 2.0) / 4.0 * sr_daily ** 2
    if denom <= 0:
        return None
    return clean(norm.cdf((sr_daily - sr_star) * math.sqrt(n - 1) / math.sqrt(denom)))


def dsr_threshold(trial_daily_sharpes: list[float]) -> float | None:
    """SR0, the expected maximum daily Sharpe of N unskilled trials (None if N < 2)."""
    srs = [s for s in trial_daily_sharpes if clean(s) is not None]
    n = len(srs)
    if n < 2:
        return None
    # The spread of the trials, from the middle half of them (quartiles / 1.349 = the standard
    # deviation of a normal distribution). A few strategies that lose everything to trading costs
    # (Sharpe -58) would otherwise set the bar for the whole library (7.9 a year instead of 1.5).
    # All of them still count in N.
    q1, q3 = np.percentile(srs, [25, 75])
    sd = float(q3 - q1) / 1.349 or float(np.std(srs, ddof=1))
    z1 = norm.ppf(1.0 - 1.0 / n)
    z2 = norm.ppf(1.0 - 1.0 / (n * math.e))
    return sd * ((1.0 - EULER_GAMMA) * z1 + EULER_GAMMA * z2)


def daily_sharpe(returns: pd.Series, rf: pd.Series, periods: int = TD) -> float | None:
    """Non-annualised Sharpe of daily excess returns, per NYSE session (input to the deflated Sharpe).

    With ``periods`` != 252 (crypto) the per-day Sharpe is scaled to a per-session
    one, sqrt(periods / 252), so every trial is on the same footing.
    """
    ex = returns - rf.reindex(returns.index).fillna(0.0)
    s = _std(ex)
    return clean(ex.mean() / s * math.sqrt(periods / TD)) if s and s > 0 else None


def to_sessions(returns: pd.Series, sessions: pd.DatetimeIndex) -> pd.Series:
    """Compound daily returns into ``sessions``: each day goes to the first session on or after it.

    Used to put crypto (every day) on NYSE sessions for correlations, the factor
    regression and returns.json: Saturday and Sunday are folded into Monday.
    Days after the last session are dropped; a session with no days gets NaN.
    """
    r = returns.dropna()
    sessions = pd.DatetimeIndex(sessions)
    if not len(r) or not len(sessions):
        return pd.Series(np.nan, index=sessions, name=returns.name)
    pos = sessions.searchsorted(r.index, side="left")
    ok = pos < len(sessions)
    grouped = (1.0 + r[ok]).groupby(sessions[pos[ok]]).prod() - 1.0
    return grouped.reindex(sessions).rename(returns.name)


def monthly_returns(returns: pd.Series) -> pd.Series:
    """Compounded calendar-month returns, indexed by month Period."""
    return (1.0 + returns).groupby(returns.index.to_period("M")).prod() - 1.0


def annual_returns(returns: pd.Series) -> pd.Series:
    """Compounded calendar-year returns, indexed by int year (last year is year-to-date)."""
    return (1.0 + returns).groupby(returns.index.year).prod() - 1.0


def compute_stats(returns: pd.Series, rf: pd.Series, holdings: pd.DataFrame | None = None,
                  trades: pd.Series | None = None, gross: pd.Series | None = None,
                  benchmark: pd.Series | None = None,
                  trial_daily_sharpes: list[float] | None = None, periods: int = TD) -> dict:
    """All ``backtest.stats`` fields of docs/RESULTS_FORMAT.md for one return series.

    Args:
        returns: daily net returns.
        rf: daily cash returns (reindexed to ``returns``; zero by default).
        holdings: end-of-day weights, for avg_gross_exposure (optional).
        trades: daily traded notional, for turnover and breakeven (optional).
        gross: daily returns before costs, for breakeven (defaults to ``returns``).
        benchmark: benchmark daily returns, for beta/correlation (optional).
        trial_daily_sharpes: per-session daily Sharpe of every trial (:func:`daily_sharpe`),
            for the deflated Sharpe (optional).
        periods: sessions a year (252 NYSE, 365 crypto).
    """
    out: dict = {k: None for k in STAT_KEYS}
    r = returns.dropna()
    if len(r) < 2:
        return out
    rf = rf.reindex(r.index).fillna(0.0)
    ex = r - rf
    yrs = years_between(r.index)
    total = float((1.0 + r).prod() - 1.0)
    out["total_return"] = clean(total)
    out["cagr"] = clean((1.0 + total) ** (1.0 / yrs) - 1.0) if yrs and yrs > 0 and total > -1 else None
    out["vol"] = clean(_std(r) * math.sqrt(periods))
    out["sharpe"] = sharpe(ex, periods)
    out["sortino"] = sortino(ex, periods)
    mdd, mdd_s, mdd_e = max_drawdown(r)
    out["max_drawdown"], out["max_drawdown_start"], out["max_drawdown_end"] = clean(mdd), mdd_s, mdd_e
    out["calmar"] = clean(out["cagr"] / abs(mdd)) if out["cagr"] is not None and mdd else None
    skew, kurt = float(r.skew()), float(r.kurt())
    out["skew"], out["kurtosis"] = clean(skew), clean(kurt)
    m = monthly_returns(r)
    out["best_month"], out["worst_month"] = clean(m.max()), clean(m.min())
    out["pct_positive_months"] = clean((m > 0).mean())
    if holdings is not None and len(holdings):
        out["avg_gross_exposure"] = clean(holdings.reindex(r.index).abs().sum(axis=1).mean())
    if trades is not None and yrs and yrs > 0:
        turnover = float(trades.reindex(r.index).fillna(0.0).sum() / yrs)
        out["turnover"] = clean(turnover)
        g = (gross if gross is not None else r).reindex(r.index).fillna(0.0)
        gross_excess = float((g - rf).mean() * periods)
        if turnover > 0 and gross_excess > 0:
            out["breakeven_bps"] = clean(gross_excess / turnover * 1e4)
    s_ex = _std(ex)
    sr_d = clean(ex.mean() / s_ex) if s_ex and s_ex > 0 else None   # per day of this calendar
    if sr_d is not None:
        out["psr"] = psr(sr_d, skew, kurt, len(r))
        if trial_daily_sharpes is not None:
            sr0 = dsr_threshold(trial_daily_sharpes)
            if sr0 is not None:   # sr0 is per NYSE session; convert to this calendar's days
                out["deflated_sharpe"] = psr(sr_d, skew, kurt, len(r), sr_star=sr0 * math.sqrt(TD / periods))
    if benchmark is not None:
        b = benchmark.reindex(r.index)
        ok = b.notna()
        if ok.sum() > 2:
            ex_s, ex_b = ex[ok], (b - rf)[ok]
            var_b = float(ex_b.var(ddof=1))
            out["beta_to_benchmark"] = clean(ex_s.cov(ex_b) / var_b) if var_b > 0 else None
            out["correlation_to_benchmark"] = clean(ex_s.corr(ex_b))
    return out


def factor_regression(returns: pd.Series, factors: pd.DataFrame | None) -> dict | None:
    """OLS of daily excess return on FF5 + MOM with Newey-West HAC standard errors.

    The excess return uses the Fama-French RF column (same rate as Mkt-RF).
    alpha_annual = daily intercept * 252. Returns None if fewer than
    config.FACTOR_MIN_OBS overlapping days or no factor data.
    """
    if factors is None or len(returns) == 0:
        return None
    import statsmodels.api as sm  # heavy import, only when needed

    cols = config.FACTOR_NAMES
    df = factors[cols + ["RF"]].join(returns.rename("ret"), how="inner").dropna()
    if len(df) < config.FACTOR_MIN_OBS:
        return None
    y = df["ret"] - df["RF"]
    x = sm.add_constant(df[cols])
    fit = sm.OLS(y, x).fit(cov_type="HAC", cov_kwds={"maxlags": config.NEWEY_WEST_LAGS})
    return {
        "model": config.FACTOR_MODEL,
        "start": f"{df.index[0]:%Y-%m-%d}",
        "end": f"{df.index[-1]:%Y-%m-%d}",
        "n_obs": int(len(df)),
        "alpha_annual": clean(fit.params["const"] * TD),
        "alpha_t": clean(fit.tvalues["const"]),
        "r2": clean(fit.rsquared),
        "betas": {c: {"beta": clean(fit.params[c]), "t": clean(fit.tvalues[c])} for c in cols},
    }


def publication_cutoff(meta: dict) -> pd.Timestamp | None:
    """First day counted as out of sample: 1 January of the year after ``paper.year``.

    ``paper.year`` is the year of journal publication (or of the first public version
    if the paper was never published). Only the year is known, so the whole
    publication year is treated as in sample: nothing published later than the data
    is ever credited as out of sample. None if there is no paper or year (benchmarks),
    in which case the whole backtest counts as out of sample.
    """
    year = (meta.get("paper") or {}).get("year")
    try:
        return pd.Timestamp(year=int(year) + 1, month=1, day=1)
    except (TypeError, ValueError):
        return None


def period_block(returns: pd.Series, rf: pd.Series, benchmark: pd.Series | None = None,
                 periods: int = TD) -> dict | None:
    """Summary of one part of the backtest (in sample or out of sample); None if it is empty.

    Sharpe, CAGR, volatility and the benchmark's Sharpe are None until the period has
    config.OOS_MIN_DAYS sessions (a few weeks of returns say nothing about a ratio).
    """
    r = returns.dropna()
    if not len(r):
        return None
    enough = len(r) >= config.OOS_MIN_DAYS
    st = compute_stats(r, rf, periods=periods)
    out = {
        "start": f"{r.index[0]:%Y-%m-%d}",
        "end": f"{r.index[-1]:%Y-%m-%d}",
        "days": int(len(r)),
        "total_return": clean(float((1.0 + r).prod() - 1.0)),
        "cagr": st["cagr"] if enough else None,
        "vol": st["vol"] if enough else None,
        "sharpe": st["sharpe"] if enough else None,
        "max_drawdown": clean(float(drawdown(r).min())),
        "benchmark_total_return": None,
        "benchmark_sharpe": None,
    }
    if benchmark is not None:
        b = benchmark.reindex(r.index).dropna()
        if len(b):
            out["benchmark_total_return"] = clean(float((1.0 + b).prod() - 1.0))
            if enough:
                out["benchmark_sharpe"] = sharpe(b - rf.reindex(b.index).fillna(0.0), periods)
    return out


def decay_block(meta: dict, returns: pd.Series | None, rf: pd.Series | None,
                benchmark: pd.Series | None = None, periods: int = TD) -> dict:
    """The ``decay`` block: in sample vs out of sample, and paper Sharpe vs out-of-sample Sharpe.

    The reported backtest (from OOS_START) is split at the paper's publication
    (:func:`publication_cutoff`): sessions before it are ``in_sample`` (the authors
    could have seen them), sessions from it on are ``out_of_sample``. ``oos_sharpe``,
    ``delta`` and ``ratio`` use the out-of-sample part only. ``post_sample_*`` is a
    secondary figure: the Sharpe after the end of the paper's own data sample.
    """
    paper = meta.get("paper") or {}
    reported = paper.get("reported") or {}
    paper_sharpe = clean(reported.get("sharpe"))
    checked = paper_sharpe is not None
    if not checked and not reported.get("source_note"):      # not checked by a person: what the AI noted
        paper_sharpe = clean((paper.get("noted") or {}).get("sharpe"))
    sample_end = paper.get("sample_end")
    out = {
        "paper_sharpe": paper_sharpe,
        "paper_sharpe_checked": checked,
        "paper_sample_end": sample_end,
        "publication_year": paper.get("year"),
        "oos_start": None,
        "oos_sharpe": None,
        "in_sample": None,
        "out_of_sample": None,
        "post_sample_start": None,
        "post_sample_sharpe": None,
        "delta": None,
        "ratio": None,
    }
    if returns is not None and len(returns):
        r = returns.dropna()
        cut = publication_cutoff(meta)
        out["in_sample"] = period_block(r[r.index < cut] if cut is not None else r.iloc[:0], rf, benchmark, periods)
        out["out_of_sample"] = period_block(r[r.index >= cut] if cut is not None else r, rf, benchmark, periods)
        if out["out_of_sample"]:
            out["oos_start"] = out["out_of_sample"]["start"]
            out["oos_sharpe"] = out["out_of_sample"]["sharpe"]
        post_cut = pd.Timestamp(config.OOS_START)
        if sample_end:
            post_cut = max(post_cut, pd.Timestamp(f"{int(sample_end)}-12-31") + pd.Timedelta(days=1))
        post = r[r.index >= post_cut]
        if len(post):
            out["post_sample_start"] = f"{post.index[0]:%Y-%m-%d}"
            out["post_sample_sharpe"] = sharpe(post - rf.reindex(post.index).fillna(0.0), periods)
    if paper_sharpe is not None and out["oos_sharpe"] is not None:
        out["delta"] = clean(out["oos_sharpe"] - paper_sharpe)
        out["ratio"] = clean(out["oos_sharpe"] / paper_sharpe) if paper_sharpe != 0 else None
    return out
