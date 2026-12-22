# Short-Horizon Low-Momentum Continuation Long-Short (institutional short-term trade losses) (`lowmom-short-horizon-ls-chakrabarty-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Performance of Short-Term Institutional Trades (Bidisha Chakrabarty, Pamela C. Moulton, CHARLES A. TRZCINKA, 2017). https://doi.org/10.1017/s0022109017000400
- Found by: openalex (`doi:10.1017/s0022109017000400`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It reports no direct trading rule, but its finding that short-term buys of low-momentum stocks lose over about 3 months implies continuation in losers. I implement that as a long-short 3-month intermediate-momentum strategy on point-in-time S&P 500 members, with low confidence.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 63/21 session offsets on the available price window. Require at least 64 sessions of history per stock. Quintile size is floor(N*0.2) with a minimum of 1. Weights are equal inside each leg.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review lowmom-short-horizon-ls-chakrabarty-2017 --match yes` (or `--match no --note "..."`)
