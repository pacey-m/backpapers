# Global REIT Trend Following and Country Momentum (`reit-trend-momentum-moss-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Trend Following and Momentum Strategies for Global REITs (Alex Moss, Andrew Clare, Steve Thomas, James Seaton, 2015). https://doi.org/10.1080/10835547.2015.12089969
- Found by: openalex (`doi:10.1080/10835547.2015.12089969`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes a global REIT trend-following (absolute momentum) rule combined with country relative momentum, which can be approximated with daily prices of REIT ETFs. Details are filled with standard choices and the confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe in code should be exactly VNQ, IYR, VNQI, RWX (drop REM from instruments; set meta instruments to match). VNQI started in 2010 and RWX in 2006, so history is sufficient. Use month-end closes of adjusted prices. Need at least 13 month-ends of history before trading.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review reit-trend-momentum-moss-2015 --match yes` (or `--match no --note "..."`)
