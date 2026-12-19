# SMA Timing Rule on Diversified ETFs (`sma-timing-diversified-scholz-2011`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The trend is not your friend! Why empirical timing success is determined by the underlying's price characteristics and market efficiency is irrelevant (Peter Scholz, Ursula Walther, 2011). https://www.econstor.eu/bitstream/10419/55525/1/665568843.pdf
- Found by: openalex (`title:the trend is not your friend why empirical timing success is determined by the underlying s price characteristics and market efficiency is irrelevant`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes SMA-based trend-following timing rules; the core signal is computable from daily closes. Implemented from the abstract only, as a long/flat SMA timing rule on a diversified set of ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return target weights each day: 0.125 for each ETF with close > SMA200, else 0. Handle NaN for short histories as 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma-timing-diversified-scholz-2011 --match yes` (or `--match no --note "..."`)
