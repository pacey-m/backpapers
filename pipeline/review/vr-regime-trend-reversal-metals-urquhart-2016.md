# Rolling Variance-Ratio Regime Trading in Precious Metal Futures (`vr-regime-trend-reversal-metals-urquhart-2016`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: How predictable are precious metal returns? (Andrew Urquhart, 2016). https://doi.org/10.1080/1351847x.2016.1204334
- Found by: openalex (`doi:10.1080/1351847x.2016.1204334`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a predictability study, but its rolling variance-ratio test can be turned into a tradable rule: trend-follow when returns are positively autocorrelated, fade when negatively autocorrelated. This can be run on gold, silver and platinum futures. Only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use log returns of the back-adjusted prices (ratios, not levels). If fewer than 251 sessions of history are available, hold flat. If the variance is zero or theta is non-positive, treat the regime as neutral. Rolling window is the last 250 daily returns; overlapping 5-day sums are built from the same window.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vr-regime-trend-reversal-metals-urquhart-2016 --match yes` (or `--match no --note "..."`)
