# Country ETF Momentum Scaled Down by the Absorption Ratio (`absorption-ratio-country-mom-ge-2026`)

- Outcome: **published** on 2026-12-11 (AI-generated, unverified)
- Paper: Co-Movement and Momentum Crashes: Three Pre-Registered Discovery-Confirmation Tests across 24 Equity Markets (Zongyuan GE, 2026). https://doi.org/10.2139/ssrn.7739258
- Found by: ssrn (`doi:10.2139/ssrn.7739258#absorption-ratio-momentum-overlay-international`); text used: abstract only (no open full text)
- One of several strategies in this paper: Absorption-ratio momentum overlay (international): Measure the absorption ratio (variance share of the first principal component) of five equity factors in each country, and scale that country's momentum exposure down when the ratio is high. Monthly rebalancing across 24 equity markets.
- Model: claude-opus-5-5
- Decision: replicate. The signal, an absorption ratio measuring co-movement that scales momentum exposure down, can be computed from daily prices. Per-country factor portfolios and within-country stock momentum are not available, so we test the idea across countries: momentum on country ETFs, scaled down when the absorption ratio of those ETFs is high. This uses different instruments and a different signal construction from the US-based main entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end closes are taken from the last available session of each calendar month in the history window. A decision needs at least 13 month-ends of prices for momentum and 252 + about 12*21 sessions for the 13 AR values. If fewer AR values are available at the start, use those available (minimum 6); with fewer than 6, set z = 0. Drop rows with missing returns before computing the covariance. Use the population or sample standard deviation consistently (sample, ddof=1). Use numpy.linalg.eigvalsh on the symmetric covariance matrix. For tied momentum ranks, break ties by ticker order. If s = 0, return all-zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review absorption-ratio-country-mom-ge-2026 --match yes` (or `--match no --note "..."`)
