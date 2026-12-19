# Rolling 12-Month Max-Sharpe Sector Allocation (12-for-1) (`maxsharpe-sector-12for1-rohuma-2021`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Application of Tactical Sector Allocation to Develop Optimal Forward-looking Sector Allocation Strategies for a Conventional Portfolio in Bursa Malaysia (Hani Nuri Rohuma, 2021). https://doi.org/10.30845/ijbss.v12n6p5
- Found by: openalex (`doi:10.30845/ijbss.v12n6p5`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. It describes a monthly rolling max-Sharpe sector allocation, which can be computed from daily sector ETF prices. Bursa Malaysia sector indices are not available, so US Select Sector SPDRs stand in.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use a deterministic optimiser (no random seeds). With a 0.40 cap and 9 assets the feasible set is non-empty. Skip the decision until 252 returns are available. If the optimiser fails to converge, fall back to equal weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review maxsharpe-sector-12for1-rohuma-2021 --match yes` (or `--match no --note "..."`)
