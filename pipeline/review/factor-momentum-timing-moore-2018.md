# Long-Short Factor Momentum across Style ETFs (`factor-momentum-timing-moore-2018`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Practical Applications of Factors Timing FactorsFactors Timing Factors Wai Lee (Howard Moore, 2018). https://doi.org/10.3905/pa.2018.5.3.245
- Found by: openalex (`doi:10.3905/pa.2018.5.3.245#factor-momentum-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Factor momentum timing: Monthly, rank USMV, QUAL, MTUM, VLUE and IWM by their past 12-month return; go long the top two and short the bottom two with equal weights (+/-50% each), timing factors with the momentum factor instead of value.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. Ranking five factor ETFs on trailing 12-month returns needs only daily adjusted closes. It uses a momentum signal in a long-short form, so it is distinct from valuation-based factor timing.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Build month-end closes from the daily history by taking the last close of each calendar month; the decision date is the last one. The signal is m[-1] / m[-13] - 1, so it needs at least 13 monthly points, all non-missing for all five ETFs, otherwise return all zeros. Use a stable sort on the listed ticker order for ties. Weights are exactly +0.5, +0.5, 0, -0.5, -0.5, so gross exposure is exactly 2.0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review factor-momentum-timing-moore-2018 --match yes` (or `--match no --note "..."`)
