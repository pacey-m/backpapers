# Mirny Ruler Tension Index Reversal Rule (`mirny-tension-index-reversal-borodin-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Mirny's Notes (M-157): The Mirny Ruler — A Practical Investor's Guide to Reversal Point Diagnostics and Risk Geometry (Borodin Oleg BORODIN O.A., 2026). https://doi.org/10.5281/zenodo.25452961
- Found by: openalex (`doi:10.5281/zenodo.25452961`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract defines a computable Tension Index from price, a start price and a drift rate, plus a rule that treats a value above 1 as a likely reversal. I implemented it as a cross-asset long/flat/short rule built from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Need at least 501 closes of history per ticker; otherwise weight 0 for that ticker. Use the last 501 closes in the window (P0 = close[-501]). Weights are 1/7 times the sign defined by the thresholds; a flat ETF has weight 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review mirny-tension-index-reversal-borodin-2026 --match yes` (or `--match no --note "..."`)
