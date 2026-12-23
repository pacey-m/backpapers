# Country Low-Volatility Long-Short on Country ETFs (`country-lowvol-ls-etf-zaremba-2019`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: The Cross Section of Country Equity Returns: A Review of Empirical Literature (Adam Zaremba, 2019). https://doi.org/10.3390/jrfm12040165
- Found by: openalex (`doi:10.3390/jrfm12040165`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a review of country-level equity anomalies, and the abstract says they can be turned into country allocation strategies. I implemented one price-only anomaly it covers, country volatility, as a long-short rule on country ETFs. It is not among the library's existing country strategies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop ETFs with NaN prices in the window. Skip the month if fewer than 9 ETFs are eligible. Return all weights, with 0 for names not held.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-lowvol-ls-etf-zaremba-2019 --match yes` (or `--match no --note "..."`)
