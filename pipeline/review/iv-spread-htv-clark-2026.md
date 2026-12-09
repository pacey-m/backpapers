# Implied-Volatility Spread Sorts Conditioned on Hard-to-Value Firms (`iv-spread-htv-clark-2026`)

- Outcome: **not_replicable** on 2026-12-09 (AI-generated, unverified)
- Paper: Option-Implied Information and the Pricing of Hard-to-Value Firms (Steven P. Clark, Min Park, 2026). https://doi.org/10.2139/ssrn.7682270
- Found by: ssrn (`doi:10.2139/ssrn.7682270`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The core signal is the call-put implied-volatility spread from OptionMetrics, interacted with a hard-to-value index built partly from accounting data (market-to-book, R&D intensity). Free daily prices cannot reproduce either input.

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
      `python -m pipeline review iv-spread-htv-clark-2026 --match yes` (or `--match no --note "..."`)
