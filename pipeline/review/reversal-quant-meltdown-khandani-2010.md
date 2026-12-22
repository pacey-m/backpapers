# Dollar-Neutral Weekly Contrarian Equity Portfolio (Quant Meltdown Factor) (`reversal-quant-meltdown-khandani-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: What happened to the quants in August 2007? Evidence from factors and transactions data (Amir E. Khandani, Andrew W. Lo, 2010). https://doi.org/10.1016/j.finmar.2010.07.005
- Found by: openalex (`doi:10.1016/j.finmar.2010.07.005`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1386418110000261)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes dollar-neutral long/short equity portfolios sorted on factors. The price-only member of that family is the contrarian (short-term reversal) factor, which can be run on point-in-time S&P 500 members.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the last session of each week. Compute returns over the closes 5 sessions apart. Cap at 2% per name, then rescale each side to sum to 1.0; if the cap makes this impossible, iterate the cap and rescale a few times. If fewer than 50 stocks are valid, return all zeros.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review reversal-quant-meltdown-khandani-2010 --match yes` (or `--match no --note "..."`)
