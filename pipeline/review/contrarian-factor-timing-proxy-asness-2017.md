# Contrarian Factor Timing via Long-Horizon Relative Reversal of Style ETF Spreads (`contrarian-factor-timing-proxy-asness-2017`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Contrarian Factor Timing is Deceptively Difficult (Clifford S. Asness, Swati Chandra, Antti S. Ilmanen, Ronen Israel, 2017). https://doi.org/10.3905/jpm.2017.43.5.072
- Found by: openalex (`doi:10.3905/jpm.2017.43.5.072`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's contrarian value timing of factors needs valuation spreads, which free price data cannot supply, but it can be proxied with a long-horizon relative-price reversal on factor ETF spreads. This is a low-confidence implementation from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Spread signal uses relative simple return over 600 sessions (adjusted closes). Aggregate weights by ticker. Skip spreads lacking history. The first backtest date is when 601 sessions are available for all instruments.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review contrarian-factor-timing-proxy-asness-2017 --match yes` (or `--match no --note "..."`)
