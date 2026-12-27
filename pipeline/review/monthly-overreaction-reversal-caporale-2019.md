# Monthly Overreaction Reversal across Futures Markets (`monthly-overreaction-reversal-caporale-2019`)

- Outcome: **published** on 2026-12-27 (AI-generated, unverified)
- Paper: Long-term price overreactions: are markets inefficient? (Guglielmo Maria Caporale, Luis A. Gil‐Alana, Alex Plastun, 2019). https://doi.org/10.1007/s12197-018-9464-8
- Found by: openalex (`doi:10.1007/s12197-018-9464-8#monthly-overreaction-reversal`); text used: abstract only (open-access PDF: GET https://link.springer.com/content/pdf/10.1007/s12197-018-9464-8.pdf failed: HTTP Error 503: Backend is unhealthy)
- One of several strategies in this paper: Monthly overreaction reversal: On ES=F, GC=F, CL=F, 6E=F, 6J=F, 6B=F and 6A=F, at each month-end, go against any market whose monthly return is more than one standard deviation from its trailing mean, and hold for one month (rebalance M).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract describes a contrarian rule after unusually large price moves, which can be tested at the monthly horizon with daily futures settlement prices. The abstract gives no parameters, so standard choices fill the gaps.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Resample each column to calendar months, taking the last non-missing value up to and including the decision date; the current month counts as complete because the function is called on its last session. At least 26 month-end closes are needed (25 returns: 24 for the statistics plus the current one). Use returns, not price levels, since the prices are back-adjusted. Comparisons with the thresholds are strict. Return a full weight vector on every rebalance, with zeros for markets that did not trigger. If a back-adjusted previous close is zero or negative, treat that return as missing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review monthly-overreaction-reversal-caporale-2019 --match yes` (or `--match no --note "..."`)
