# Nearness to Running High Long-Short (IPO anchoring proxy) (`post-high-nearness-ls-sojitra-2026`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Anchoring on the Post-Listing High: Evidence from Indian IPOs, 2016-2026 (Romil Sojitra, 2026). https://doi.org/10.2139/ssrn.7799599
- Found by: ssrn (`doi:10.2139/ssrn.7799599`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The Indian IPO sample is not available from free daily data, but the underlying anchoring signal (nearness to the highest close) can be tested on point-in-time S&P 500 stocks as a loose proxy. Implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 252-session window ending at the decision date from the provided history. Drop stocks with NaN closes in the window. Quintile size = floor(n/5). Weights: +0.5/k for longs, -0.5/k for shorts.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review post-high-nearness-ls-sojitra-2026 --match yes` (or `--match no --note "..."`)
