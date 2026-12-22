# Rolling Autocorrelation Adaptive Rule on Finland ETF (`rolling-autocorr-finland-etf-ronkko-2024`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: The adaptive markets hypothesis: Insights into small stock market efficiency (Mikael Rönkkö, Joonas Holmi, Mervi Niskanen, Markus Mättö, 2024). https://doi.org/10.1080/00036846.2024.2326039
- Found by: openalex (`doi:10.1080/00036846.2024.2326039`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes time-varying return predictability (autocorrelation) in the Finnish index, which can be turned into a rolling-autocorrelation sign rule on the iShares Finland ETF. All details are our assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 252 sessions of history are available, hold weight 0. Compute the autocorrelation with pandas Series.autocorr(lag=1) on the 250 most recent returns.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rolling-autocorr-finland-etf-ronkko-2024 --match yes` (or `--match no --note "..."`)
