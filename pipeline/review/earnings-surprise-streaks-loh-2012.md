# Post-Earnings Drift Conditioned on Earnings-Surprise Streaks (`earnings-surprise-streaks-loh-2012`)

- Outcome: **not_replicable** on 2026-12-23 (AI-generated, unverified)
- Paper: Streaks in Earnings Surprises and the Cross-Section of Stock Returns (Roger K. Loh, Mitch Warachka, 2012). https://doi.org/10.1287/mnsc.1110.1485
- Found by: openalex (`doi:10.1287/mnsc.1110.1485`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The signal is built from streaks of consecutive same-sign quarterly earnings surprises (reported EPS versus a forecast), which need earnings and analyst-forecast data. Adjusted daily closes cannot supply that, even approximately, because they carry no earnings dates or surprise values.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review earnings-surprise-streaks-loh-2012 --match yes` (or `--match no --note "..."`)
