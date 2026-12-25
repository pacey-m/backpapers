# April-May Small-Cap India Seasonal Spread (SMIN minus INDA) (`apr-may-smallcap-spread-india-harshita-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Unique Calendar Effects in the Indian Stock Market: Evidence and Explanations (Harshita Harshita, Shveta Singh, Surendra S. Yadav, 2019). https://doi.org/10.1177/0972652719831549
- Found by: openalex (`doi:10.1177/0972652719831549#april-may-seasonal-long-in-small-cap-india`); text used: abstract only (no open full text)
- One of several strategies in this paper: April-May seasonal long in small-cap India: Hold SMIN (iShares MSCI India Small-Cap ETF) minus INDA as a long-short spread during April and May, the months the abstract says are strong for small firms; monthly rebalance, flat otherwise.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says small Indian firms earn higher returns in April and May. This can be tested as a seasonal long-short spread between the small-cap and broad India ETFs, which is a different signal and instrument pair from the index-level Nov/Dec rule.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On decision dates in March and April (last session of month), return SMIN +0.5, INDA -0.5. On all other month-end dates return zeros. Both ETFs need history from before 2018 for the warm-up, but no lookback is needed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review apr-may-smallcap-spread-india-harshita-2019 --match yes` (or `--match no --note "..."`)
