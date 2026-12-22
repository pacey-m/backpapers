# Global Momentum Factor via Country ETFs (2-12 month winners minus losers) (`global-momentum-factor-country-etf-hou-2011`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: What Factors Drive Global Stock Returns? (Kewei Hou, George Andrew Karolyi, Bong‐Chan Kho, 2011). https://doi.org/10.1093/rfs/hhr013
- Found by: openalex (`doi:10.1093/rfs/hhr013`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the momentum factor of the paper's global model can be built from free daily prices; the cash-flow-to-price factor needs accounting data and is dropped. I implemented a global momentum long-short portfolio with country ETFs from the abstract alone.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end closes: signal = close[t-1m] / close[t-12m] - 1. If fewer than 10 ETFs have valid data, hold no positions. Take n = round(0.3 * valid count) per side.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review global-momentum-factor-country-etf-hou-2011 --match yes` (or `--match no --note "..."`)
