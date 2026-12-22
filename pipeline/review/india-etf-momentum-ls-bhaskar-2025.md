# India ETF Cross-Sectional Momentum (Long-Short) (`india-etf-momentum-ls-bhaskar-2025`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A Study of Anomalies on Indian Stock Market (Bhaskar A V, Parul Tandan, 2025). https://doi.org/10.63680/g0plkjhhf86554s49
- Found by: openalex (`doi:10.63680/g0plkjhhf86554s49`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It names size, momentum and value anomalies in Indian stocks. Momentum is tested approximately with a long-short rank across India-listed ETFs. PIN is replaced with FLIN, which has Yahoo price data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
All five ETFs have traded since 2015 or earlier (FLIN since early 2015), so there is enough history for the 126-session lookback before 2018. Use month-end closes on NYSE sessions. Skip any ETF with NaN in the lookback window. If fewer than 5 ETFs are valid, hold no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-etf-momentum-ls-bhaskar-2025 --match yes` (or `--match no --note "..."`)
