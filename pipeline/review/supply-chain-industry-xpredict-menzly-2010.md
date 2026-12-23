# Customer-Supplier Industry Cross-Predictability (Sector ETF Proxy) (`supply-chain-industry-xpredict-menzly-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Market Segmentation and Cross‐predictability of Returns (Lior Menzly, Oguzhan Ozbas, 2010). https://doi.org/10.1111/j.1540-6261.2010.01578.x
- Found by: openalex (`doi:10.1111/j.1540-6261.2010.01578.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core idea is that returns of economically linked supplier and customer industries predict each other with a lag. Sector ETFs and a hand-specified link map can approximate this with daily prices, but the paper's input-output tables are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes. Skip a month if any needed price is missing. Weights: +1/6 for each of the 3 highest-signal sectors and -1/6 for each of the 3 lowest. Break ties by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review supply-chain-industry-xpredict-menzly-2010 --match yes` (or `--match no --note "..."`)
