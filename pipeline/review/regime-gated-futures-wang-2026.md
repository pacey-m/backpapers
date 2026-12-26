# Volatility-Regime-Gated Momentum, Reversal and Carry in Futures (`regime-gated-futures-wang-2026`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Multi-Agent Quantitative Investment Strategies (Yile Wang, Mingyu Fan, 2026). https://doi.org/10.20944/preprints202611.3057.v1
- Found by: openalex (`doi:10.20944/preprints202611.3057.v1#regime-gated-signals-on-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Regime-gated signals on futures: Monthly long-short across equity-index, Treasury, energy, metal, grain, livestock and currency futures (for example ES=F, NQ=F, ZN=F, ZB=F, CL=F, NG=F, GC=F, HG=F, ZC=F, ZS=F, LE=F, 6E=F, 6J=F), combining momentum, short-term reversal and carry (roll yield) signals. Signal weights depend on each signal's past performance in the current one of three volatility regimes.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's idea of gating signal weights by market regime can be tested on futures with daily prices and roll yields. It uses different signals and markets from the main stock entry, but the details are our own assumptions.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns only from price ratios (series are back-adjusted). Do not forward-fill across long gaps. A market lacking the needed history at s is left out of that signal's portfolio at s; a missing return over a holding month counts as 0. The 'next month-end' of the last past formation date is T itself. The window may start mid-month; its first partial month-end is still valid if enough history precedes it. In V(s), use only markets with 21 valid returns ending at s. Use sample standard deviations (ddof=1); if the standard deviation of a regime's returns is 0, the score is 0. Keep no state between calls.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review regime-gated-futures-wang-2026 --match yes` (or `--match no --note "..."`)
