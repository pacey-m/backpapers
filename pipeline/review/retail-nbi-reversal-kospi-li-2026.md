# KOSPI Next-Day Reversal after Retail Net Buying (`retail-nbi-reversal-kospi-li-2026`)

- Outcome: **not_replicable** on 2026-12-11 (AI-generated, unverified)
- Paper: Investor Sentiment, Heterogeneous Trading Volume, and Stock Returns: Evidence from KOSPI under Short-Selling Constraints (Jiasheng Li, 2026). https://doi.org/10.2139/ssrn.7773041
- Found by: ssrn (`doi:10.2139/ssrn.7773041`); text used: abstract only (no open full text)
- Model: claude-opus-5-5
- Decision: not_replicable. The only tradable implication is a next-day KOSPI reversal after heavy retail net buying, and it needs daily net buying by investor class (retail, institutions, foreigners) from KRX records plus a sentiment measure. No free daily price series carries that data, and price-only proxies cannot reproduce it.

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
      `python -m pipeline review retail-nbi-reversal-kospi-li-2026 --match yes` (or `--match no --note "..."`)
