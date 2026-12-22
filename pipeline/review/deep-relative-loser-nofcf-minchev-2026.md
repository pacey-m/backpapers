# Deep Relative Losers vs SPY (price leg of Cash Flow Recovery) (`deep-relative-loser-nofcf-minchev-2026`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Cash Flow Recovery Strategy: Exploiting Investment Asymmetry Through Deep Relative Price Dislocations and Positive Free Cash Flow (Teodor Minchev, 2026). https://doi.org/10.5281/zenodo.25447973
- Found by: openalex (`doi:10.5281/zenodo.25447973`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the price-dislocation half of the two-condition rule can be computed from free daily prices. The free-cash-flow screen cannot, so I test the deep relative-loser leg on point-in-time S&P 500 members and mark confidence low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the 252-session return on adjusted closes. Drop any column with NaN in the window. If no stock qualifies, return all-zero weights. SPY weight is always 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review deep-relative-loser-nofcf-minchev-2026 --match yes` (or `--match no --note "..."`)
