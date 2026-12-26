# Downside Beta Premium: Long High, Short Low (`downside-beta-rashid-2015`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Downside risk analysis of returns on the Karachi Stock Exchange (Abdul Rashid, Faiza Hamid, 2015). https://doi.org/10.1108/mf-09-2014-0245
- Found by: openalex (`doi:10.1108/mf-09-2014-0245`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper tests whether downside beta earns a cross-sectional return premium, which needs only stock and market prices. It can be tested as a long-short downside-beta sort on S&P 500 members, though only as a loose proxy for the Karachi study.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns only from the last 253 rows of the price frame. Exclude SPY from the ranking universe. Require no NaNs in a stock's 253 closes, and do not forward-fill. Means mu_i and mu_m are taken over the same 252 days. Break ties deterministically, for example by sorting on (beta, ticker). SPY is signal-only and must always have weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review downside-beta-rashid-2015 --match yes` (or `--match no --note "..."`)
