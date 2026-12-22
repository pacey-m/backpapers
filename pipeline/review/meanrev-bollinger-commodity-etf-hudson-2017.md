# Bollinger Mean-Reversion on Commodity ETFs (`meanrev-bollinger-commodity-etf-hudson-2017`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: Sampling frequency and the performance of different types of technical trading rules (Robert S. Hudson, Frank McGroarty, Andrew Urquhart, 2017). https://doi.org/10.1016/j.frl.2016.12.015
- Found by: openalex (`doi:10.1016/j.frl.2016.12.015`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S1544612316303026)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes mean-reversion technical rules on commodity ETFs, which can be implemented as a daily Bollinger-band reversion rule on commodity ETFs. The paper's higher-frequency data is not used, and this is recorded as a deviation.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track per-ticker position state and entry date from the engine's position info. Skip tickers with fewer than 20 valid closes or zero std. Return the previous weights unchanged when no signal fires.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review meanrev-bollinger-commodity-etf-hudson-2017 --match yes` (or `--match no --note "..."`)
