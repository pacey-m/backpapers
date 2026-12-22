# Bitcoin HAR Volatility Forecast Timing (`har-vol-timing-btc-aradi-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: From noise to macro fear: the emergence of predictability in bitcoin volatility (Bernadett Aradi, Gábor Petneházi, 2026). https://doi.org/10.1108/cfri-02-2026-0091
- Found by: openalex (`doi:10.1108/cfri-02-2026-0091`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's real signal (Wikipedia 'Inflation' page views) is not available. The HAR-RV volatility forecast it builds on can be computed from BTC closes, so I test a risk-timing rule on that forecast, from the abstract only and at low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only target rows whose 5-day forward window ends on or before the decision date (no lookahead). Before enough history exists (fewer than about 150 usable rows), hold cash. Weights are 0 or 1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review har-vol-timing-btc-aradi-2026 --match yes` (or `--match no --note "..."`)
