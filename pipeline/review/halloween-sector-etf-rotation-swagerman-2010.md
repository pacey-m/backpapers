# Halloween Sector ETF Rotation (Nov-Apr in, May-Oct cash) (`halloween-sector-etf-rotation-swagerman-2010`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Multi-National Evidence On Calendar Patterns In Stock Returns: An Empirical Case Study On Investment Strategy And The Halloween Effect (Dirk M. Swagerman, Ivan Novakovic, 2010). https://EconPapers.repec.org/RePEc:ibf:ijbfre:v:4:y:2010:i:4:p:23-42
- Found by: openalex (`title:multi national evidence on calendar patterns in stock returns an empirical case study on investment strategy and the halloween effect#halloween-sector-etf-rotation`); text used: abstract only (no open full text)
- One of several strategies in this paper: Halloween sector ETF rotation: Hold the nine Select Sector SPDR ETFs (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY) equal-weighted from the end of October to the end of April and hold cash otherwise, following the paper's industry-level test. Rebalanced monthly.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The industry-level Halloween test can be implemented with the nine Select Sector SPDR ETFs, held from the end of October to the end of April and in cash otherwise. It differs from the main entry because it uses US sector ETFs rather than country indices, so it stays distinct.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision: invested (1/9 each) if the month is Oct, Nov, Dec, Jan, Feb or Mar; flat if Apr to Sep. The April month-end decision goes to cash, with the trade executed at the next session's close.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review halloween-sector-etf-rotation-swagerman-2010 --match yes` (or `--match no --note "..."`)
