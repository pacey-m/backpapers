# November-December Seasonal Long in Indian Equities (`nov-dec-seasonal-inda-harshita-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Unique Calendar Effects in the Indian Stock Market: Evidence and Explanations (Harshita Harshita, Shveta Singh, Surendra S. Yadav, 2019). https://doi.org/10.1177/0972652719831549
- Found by: openalex (`doi:10.1177/0972652719831549`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract reports higher Indian index returns in November and December. This can be tested with an Indian equity ETF on daily prices as a long-only seasonal rule that is invested only two months of the year.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
INDA has traded since 2012. At each month-end, compute the weight from the month of the decision date: 1.0 if the month is 10 or 11, else 0. Cash earns nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review nov-dec-seasonal-inda-harshita-2019 --match yes` (or `--match no --note "..."`)
