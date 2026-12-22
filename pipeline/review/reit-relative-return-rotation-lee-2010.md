# REIT vs Mixed-Asset Relative Return Rotation (`reit-relative-return-rotation-lee-2010`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The Changing Benefit of REITs to the Mixed-Asset Portfolio (Stephen Lee, 2010). https://doi.org/10.1080/10835547.2010.12089876
- Found by: openalex (`doi:10.1080/10835547.2010.12089876`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper is a portfolio-benefit decomposition, not a trading rule. Its conclusion is that REIT value depends on REIT returns relative to the other asset classes, so we test a relative-performance rotation between REITs and a stock/bond mix, implemented from the abstract only.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decisions. Use the month-end close 252 sessions earlier for the 12-month return. VNQ has traded since 2004, so history is sufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review reit-relative-return-rotation-lee-2010 --match yes` (or `--match no --note "..."`)
