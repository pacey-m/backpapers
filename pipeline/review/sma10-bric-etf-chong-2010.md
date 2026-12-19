# 10-Day SMA Cross Long/Short on BRIC Country ETFs (`sma10-bric-etf-chong-2010`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: A Comparison of Stock Market Efficiency of the BRIC Countries (Terence Tai‐Leung Chong, Sam Ho-Sum Cheng, Elfreda Nga-Yee Wong, 2010). https://doi.org/10.4236/ti.2010.14029
- Found by: openalex (`doi:10.4236/ti.2010.14029`); text used: open-access PDF (http://www.scirp.org/journal/PaperDownload.aspx?paperID=3209), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's best-documented rule, a 10-day SMA cross that stays long or short until the opposite cross, can be run on daily closes of BRIC country ETFs. Russia has no tradable ETF after 2022, so it is dropped.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Keep per-ticker state: position in {+1,-1}. With D rebalancing, return the stored weights on days without a cross. Ties (close == SMA) count as no cross. Weights are position/3.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sma10-bric-etf-chong-2010 --match yes` (or `--match no --note "..."`)
