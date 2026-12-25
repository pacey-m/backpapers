# External Financing Effect: Share Repurchasers minus New Issuers (ETF proxy) (`external-financing-bradshaw-2006`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The relation between corporate financing activities, analysts’ forecasts and stock returns (Mark T. Bradshaw, Scott Anthony Richardson, Richard G. Sloan, 2006). https://doi.org/10.1016/j.jacceco.2006.03.004
- Found by: openalex (`doi:10.1016/j.jacceco.2006.03.004`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The firm-level signal needs cash-flow statement data, but its equity-financing side can be loosely tested with two listed ETFs that already sort companies this way: share repurchasers against recent new issuers. This is a low-confidence proxy, not a reconstruction of the paper's sort.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Constant target weights PKW +0.5 and IPO -0.5 on every monthly decision date. No lookback is needed. If either price is NaN on the decision date, return zero weights for both.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review external-financing-bradshaw-2006 --match yes` (or `--match no --note "..."`)
