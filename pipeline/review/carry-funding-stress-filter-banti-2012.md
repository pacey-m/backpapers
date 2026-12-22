# G10 FX Carry with a Funding-Stress Filter (`carry-funding-stress-filter-banti-2012`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: FX market illiquidity and funding liquidity constraints (Chiara Banti, Kate Phylaktis, 2012). https://www.bankofcanada.ca/wp-content/uploads/2012/11/Kate_Phylaktis.pdf
- Found by: openalex (`title:fx market illiquidity and funding liquidity constraints`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, and it is an empirical liquidity study with no explicit trading rule. Its finding is that FX liquidity dries up when funding is tight, which hits illiquid currencies hardest. I implemented a tradable proxy: G10 carry that goes flat during FX funding-stress regimes.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than ~250 sessions of history are available for the stress percentile, trade without the filter. Use the percentile of the 20-day mean absolute return computed on a rolling basis over the available history. Ties in carry are broken by alphabetical order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carry-funding-stress-filter-banti-2012 --match yes` (or `--match no --note "..."`)
