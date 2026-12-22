# Post-Crisis Equity Re-Risking (Endowment Countercyclical Behaviour) (`post-crisis-rerisk-spy-chambers-2020`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Seventy-Five Years of Investing for Future Generations (David Chambers, Elroy Dimson, Charikleia Kaffe, 2020). https://doi.org/10.1080/0015198x.2020.1802984
- Found by: openalex (`doi:10.1080/0015198x.2020.1802984`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/0015198X.2020.1802984?needAccess=true&role=button)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is mostly descriptive, but its finding that endowments raise risky-asset allocations after crises can be turned into a post-crisis equity re-risking rule using daily prices. Only the abstract was available, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use the rolling max of the last 500 closes (or fewer if history is shorter, but require at least 250). Keep state through the entry date: if in position and 252 sessions have elapsed since the last trigger, go to 0; otherwise return no change. The first backtest day may already be inside a trigger window, so compute the last trigger date from history.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: lookback 760 needs 6 more sessions before 2015-01-02; reduce lookback or move config.DATA_START earlier

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review post-crisis-rerisk-spy-chambers-2020 --match yes` (or `--match no --note "..."`)
