# Commodity Carry plus Momentum Long-Short Factors (`carry-momentum-commodity-bakshi-2017`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Understanding the Sources of Risk Underlying the Cross Section of Commodity Returns (Gurdip Bakshi, Xiaohui Gao, Alberto G. P. Rossi, 2017). https://doi.org/10.1287/mnsc.2017.2840
- Found by: openalex (`doi:10.1287/mnsc.2017.2840`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's core idea is a commodity carry factor plus a momentum factor, both computable from CME futures prices and roll yields. Only the abstract was available, so I implemented an equal-weight combined long-short carry and momentum book on commodity futures and recorded the assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the roll-yield field supplied for each future. Momentum is the product of (1+daily returns) over the last 252 sessions, computed from the back-adjusted front series. With n valid markets, take k = max(1, round(n/3)) per leg. Rebalance only at month-end.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-momentum-commodity-bakshi-2017 --match yes` (or `--match no --note "..."`)
