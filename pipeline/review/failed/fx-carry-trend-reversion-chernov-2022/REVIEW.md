# G10 Currency Portfolio on Carry, Trend and Mean-Reversion Signals (`fx-carry-trend-reversion-chernov-2022`)

- Outcome: **failed** on 2026-12-18 (AI-generated, unverified)
- Paper: Pricing Currency Risks (Mikhail Chernov, Magnus Dahlquist, Lars A. Lochstoer, 2022). https://doi.org/10.1111/jofi.13190
- Found by: openalex (`doi:10.1111/jofi.13190`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jofi.13190)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says conditional expected returns of G10 currencies depend on interest differential, trend and mean reversion. A simplified signal-based currency portfolio built from those three signals can be tested with the engine's FX pairs and rates, using only the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weights in the pair space: for pair BASE_USD, weight = currency weight; for USD_QUOTE pairs, weight = -currency weight. If a pair's interest-rate difference is quoted as base minus quote, flip its sign for USD_xxx pairs so carry is always foreign minus USD. If fewer than 700 weekdays of history are available, use the longest available up to 650 for the mean-reversion lookback, else skip the signal. If the sum of absolute scores is zero, hold no positions.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns
- Attempt 2 failed: validation: validation did not finish within 900 s; weights() is too slow or never returns

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review fx-carry-trend-reversion-chernov-2022 --match yes` (or `--match no --note "..."`)
