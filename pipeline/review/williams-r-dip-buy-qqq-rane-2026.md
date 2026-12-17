# Williams %R(10) Oversold Dip Buy on QQQ (`williams-r-dip-buy-qqq-rane-2026`)

- Outcome: **published** on 2026-12-17 (AI-generated, unverified)
- Paper: Legends Versus the Index: A Preregistered Backtest of Famous Traders' Published Rules (Sharven Rane, 2026). https://doi.org/10.5281/zenodo.24966072
- Found by: openalex (`doi:10.5281/zenodo.24966072`); text used: open-access PDF (https://zenodo.org/records/24966073/files/legends-vs-index.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper tests many famous-trader rules. The Williams %R dip buy on QQQ is a clear daily-close rule that sits out of the market about 85% of the time, so it can be tested with Yahoo adjusted closes. The other distinct rules go in other_strategies.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: 0.91, annual return: None, annual vol: None
- Where: Table 2, Williams %R row: discovery Sharpe 0.91 at 1x costs on QQQ (2000-2016); validation Sharpe 0.53 (Table 3).

## Notes from extraction to coding
Keep state from the engine's position info: if currently long, the entry date is known, so apply the 20-session time stop. Return 'no change' while holding. Warm-up needs 10 sessions only.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review williams-r-dip-buy-qqq-rane-2026 --match yes` (or `--match no --note "..."`)
