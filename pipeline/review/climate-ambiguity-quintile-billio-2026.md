# Climate-Related Return Ambiguity Quintile Spread (`climate-ambiguity-quintile-billio-2026`)

- Outcome: **published** on 2026-12-14 (AI-generated, unverified)
- Paper: Pricing Climate-Related Return Ambiguity (Monica Billio, Massimo Guidolin, Yud Izhakian, Francesco Rocciolo, 2026). https://doi.org/10.2139/ssrn.7803798
- Found by: ssrn (`doi:10.2139/ssrn.7803798`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a High-Low quintile sort on a return-based climate-ambiguity characteristic. A price-only proxy for that characteristic can be built from S&P 500 members and a clean-energy ETF.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing data in the window. ICLN and SPY have weight 0 always. Use simple returns from adjusted closes. Score = |beta_c| * std(c).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review climate-ambiguity-quintile-billio-2026 --match yes` (or `--match no --note "..."`)
