# Country ETF Net-Transmitter Tilt (Long Receivers, Short Transmitters) (`net-transmitter-tilt-guo-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Quantile–frequency connectedness of equity style factors across developed and emerging markets (Chuan GUO, Yiyun FENG, 2026). https://doi.org/10.1080/10293523.2026.2760133
- Found by: openalex (`doi:10.1080/10293523.2026.2760133`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports that developed markets are net transmitters and emerging markets are net receivers, and that tilting away from transmitters cuts risk. I turned that into a rule on country ETFs that ranks them by a lead-lag net-transmitter score and goes long receivers against short transmitters.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns, dropping NaNs per window. Each window needs at least 200 valid observations for an ETF, otherwise exclude that ETF for the month. Ties are broken alphabetically. Gross weights sum to 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review net-transmitter-tilt-guo-2026 --match yes` (or `--match no --note "..."`)
