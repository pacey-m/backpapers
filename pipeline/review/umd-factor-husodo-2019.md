# Momentum Factor (Winners minus Losers) from the Four-Factor Model (`umd-factor-husodo-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The Extended Fama-French Three Factor Model : Revisited (Zaäfri A. Husodo, Intan Nurul Awwaliyah, 2019). https://doi.org/10.21002/icmr.v10i2.11181
- Found by: openalex (`doi:10.21002/icmr.v10i2.11181`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper is an asset-pricing model test rather than a trading study, but its added momentum factor (MOM) is a tradable long-short portfolio that can be built from daily prices of S&P 500 members. The size and book-to-market factors need market capitalisation and accounting data.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end close means the close on the last session of each calendar month in the history window; the decision date is month-end t. The score is P(t-1)/P(t-12) - 1. Break ties by ticker name so the result is deterministic. If fewer than 50 stocks are eligible, return all zeros. Make sure the sum of absolute weights does not exceed 2 through floating-point rounding, for example by scaling by 0.999999.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review umd-factor-husodo-2019 --match yes` (or `--match no --note "..."`)
