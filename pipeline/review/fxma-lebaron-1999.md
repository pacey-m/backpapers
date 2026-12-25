# Moving-Average Trading Rule on the Euro and Yen (`fxma-lebaron-1999`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Technical trading rule profitability and foreign exchange intervention (Blake D. LeBaron, 1999). https://doi.org/10.1016/s0022-1996(98)00061-0
- Found by: openalex (`doi:10.1016/s0022-1996(98)00061-0`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper studies a simple moving-average rule on major exchange rates, which can be tested directly on daily currency pairs. Only the citation was available, so the parameters come from the widely documented version of the study.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
USD_JPY must be inverted before averaging: take the mean of 1/close over 150 sessions, not 1 over the mean close. Its weight sign is opposite to the yen position. Drop missing values per pair before taking the last 150 observations. If a pair has fewer than 150 observations, give it zero weight.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review fxma-lebaron-1999 --match yes` (or `--match no --note "..."`)
