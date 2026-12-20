# Short-Maturity Minus Long-Maturity Treasury Futures Spread (`maturity-sharpe-bond-spread-duffee-2011`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Sharpe ratios in term structure models (Gregory R. Duffee, 2011). http://www.econ2.jhu.edu/REPEC/papers/wp575.pdf
- Found by: openalex (`title:sharpe ratios in term structure models`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. Its robust finding is that a bond's Sharpe ratio falls as its maturity rises, which can be tested as a duration-neutral long-short in Treasury futures. Low confidence: the abstract does not describe a trading rule.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights: w_ZT = +1.5 * (1/vol_ZT) / (1/vol_ZT + 1/vol_ZB), w_ZB = -1.5 * (1/vol_ZB) / (1/vol_ZT + 1/vol_ZB). Use log or simple daily returns on the back-adjusted series.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review maturity-sharpe-bond-spread-duffee-2011 --match yes` (or `--match no --note "..."`)
