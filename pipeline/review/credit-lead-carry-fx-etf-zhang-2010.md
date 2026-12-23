# Credit Market Signal Leading AUD/JPY Carry Currencies (`credit-lead-carry-fx-etf-zhang-2010`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Do credit default swaps predict currency values? (Gaiyan Zhang, Jot Yau, Hung‐Gay Fung, 2010). https://doi.org/10.1080/09603100903459774
- Found by: openalex (`doi:10.1080/09603100903459774`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes credit-market changes leading currency moves, with carry-trade information concentrated in JPY and AUD. This can be tested with a credit-spread proxy (HYG against IEF) driving AUD and JPY ETFs, though CDS indices are not available as free data.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights are computed from data up to the decision date, and execution is at the next close (handled by the engine). If fewer than 6 sessions of history are available, return zero weights. Treat a ratio change of exactly 0 as no change (keep the previous weights).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review credit-lead-carry-fx-etf-zhang-2010 --match yes` (or `--match no --note "..."`)
