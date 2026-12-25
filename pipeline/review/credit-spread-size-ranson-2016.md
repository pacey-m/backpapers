# Credit-Spread Signal for Small versus Large Caps (`credit-spread-size-ranson-2016`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Some Empirical Foundations for Tactical Asset Allocation (R. David Ranson, 2016). https://doi.org/10.3905/jwm.2016.19.3.062
- Found by: openalex (`doi:10.3905/jwm.2016.19.3.062#credit-spread-signal-for-small-versus-large-caps`); text used: abstract only (no open full text)
- One of several strategies in this paper: Credit-spread signal for small versus large caps: Monthly: if HYG outperformed IEI over 12 months (narrowing spreads), go long IWM and short SPY in equal size; otherwise long SPY and short IWM.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The credit-spread signal can be proxied with HYG versus IEI returns and applied to a small-versus-large-cap spread (IWM against SPY) using daily prices. Only the abstract is available, so the exact rule is our assumption.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes by taking the last available session in each calendar month up to the decision date (the decision date is itself a month-end). Use 13 month-end observations: the latest and the one 12 months before it. Return weights for all four tickers, with HYG and IEI at 0. If any required price is NaN, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review credit-spread-size-ranson-2016 --match yes` (or `--match no --note "..."`)
