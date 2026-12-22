# Principal Portfolio (Cross-Predictability) on Country ETFs (`principal-portfolios-country-etf-kelly-2022`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Principal Portfolios (Bryan Kelly, Semyon Malamud, Lasse Heje Pedersen, 2022). https://doi.org/10.1111/jofi.13199
- Found by: openalex (`doi:10.1111/jofi.13199`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a closed-form strategy built from the singular vectors of a signal-to-return prediction matrix. That can be estimated from daily-price ETF returns, so I implemented it on country ETFs from the abstract alone, with every unstated detail assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy.linalg.svd. Build weekly closes from the last session of each week within the provided history (about 700 sessions gives about 140 weeks; the 120-week window plus 4-week signal needs about 125 weeks, so the first decision may come late; skip if insufficient). Signal at week t is close_t/close_{t-4}-1. Pair s_t with r_{t+1} only for t+1 <= current week. Fix SVD sign ambiguity by checking u1' P v1 > 0 (if negative flip u1). Return zero weights if insufficient data.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review principal-portfolios-country-etf-kelly-2022 --match yes` (or `--match no --note "..."`)
