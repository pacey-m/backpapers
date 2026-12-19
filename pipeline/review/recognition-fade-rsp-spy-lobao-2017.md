# Recognition Heuristic Fade: Equal-Weight minus Cap-Weight S&P 500 (`recognition-fade-rsp-spy-lobao-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: The use of the recognition heuristic as an investment strategy in European stock markets (Júlio Lob�ão, Luís Pacheco, Carlos Pereira, 2017). https://doi.org/10.1108/jefas-01-2017-0013
- Found by: openalex (`doi:10.1108/jefas-01-2017-0013`); text used: abstract only (open-access PDF: HTTP 403 for https://www.emerald.com/insight/content/doi/10.1108/JEFAS-01-2017-0013/full/pdf?title=the-use-of-the-recognition-heuristic-as-an-investment-strategy-in-european-stock-markets)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's signals (survey and Google Trends recognition) are not available as free price data. Its main finding, that the most recognized large stocks underperform the broad market, can be tested with a market-neutral ETF spread, so I implemented that as a low-confidence proxy from the abstract.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Both weights are constant at +1 and -1 on every month-end rebalance. There is no warm-up requirement.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review recognition-fade-rsp-spy-lobao-2017 --match yes` (or `--match no --note "..."`)
