# Market Illiquidity and the Small-versus-Large Spread (`illiquidity-timing-amihud-2002`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: Illiquidity and stock returns: cross-section and time-series effects (Yakov Amihud, 2002). https://doi.org/10.1016/s1386-4181(01)00024-6
- Found by: openalex (`doi:10.1016/s1386-4181(01)00024-6`); text used: abstract only (open-access PDF: GET https://archive.nyu.edu/bitstream/2451/26706/2/FIN-00-041.pdf failed: HTTP Error 503: Service Temporarily Unavailable)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The time-series result (expected market illiquidity predicts higher returns, especially for small firms) can be tested with daily price and volume bars of US ETFs, traded as a small-minus-large spread. The stock-level cross-section cannot, because the survivorship-free stock universe has no volume.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use one-bar-per-day intraday data with decision time "close". Detect the first session of a month by comparing the current session's month with the previous session's month, so no future calendar is needed. Price and volume must be on the same split-adjustment basis (several sector SPDRs split 2-for-1 in late 2025). If they are not, dollar volume jumps at the split, so check for it. Compute returns only between consecutive sessions. The history window must cover up to 30 completed months (about 630 sessions). Data starts in 2016, so the first decision in early 2018 has about 23-24 monthly values. If the regression is degenerate (zero variance in x), hold no position.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 660 1Day bars needs 157 more bars before 2016-01-04 (intraday data starts 2016-01-04)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review illiquidity-timing-amihud-2002 --match yes` (or `--match no --note "..."`)
