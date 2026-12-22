# Quality-Controlled Size: Profitable Small Caps vs Large Caps (`quality-controlled-size-ijr-spy-asness-2018`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Size matters, if you control your junk (Clifford S. Asness, Andrea Frazzini, Ronen Israel, Tobias J. Moskowitz, Lasse Heje Pedersen, 2018). https://doi.org/10.1016/j.jfineco.2018.05.006
- Found by: openalex (`doi:10.1016/j.jfineco.2018.05.006`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0304405X18301326/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. The core idea, a size premium that appears once quality is controlled, can be approximated with a beta-hedged long of the quality-screened small-cap ETF IJR against SPY.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Returns are simple daily returns. Weights sum to |0.5| + |0.5*beta| <= 1.25, within the limit of 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review quality-controlled-size-ijr-spy-asness-2018 --match yes` (or `--match no --note "..."`)
