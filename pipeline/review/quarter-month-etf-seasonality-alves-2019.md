# Month-within-Quarter ETF Seasonality (long first month, short third month) (`quarter-month-etf-seasonality-alves-2019`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Exposition of evidence for idiosyncratic versus induced seasonality in ETF performance (Carlos Francisco Ferreira Alves, Duarte André de Castro Reis, 2019). https://doi.org/10.1080/13504851.2019.1606397
- Found by: openalex (`doi:10.1080/13504851.2019.1606397`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a calendar pattern across ETFs (month-within-quarter effect: strong first month, weak third month). It can be traded long-short on daily ETF prices, with the details filled in by assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decide on the last session of each month using the next calendar month (month of the decision date + 1, with December rolling to January). Return the weight vector directly; there is no signal warm-up. Use whichever of the 12 tickers have prices (all have since 2016).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review quarter-month-etf-seasonality-alves-2019 --match yes` (or `--match no --note "..."`)
