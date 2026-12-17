# Linear-Regression Factor Forecast Long/Short on S&P 500 (`linreg-factor-ls-gorefalt-2026`)

- Outcome: **not_replicable** on 2026-12-17 (AI-generated, unverified)
- Paper: Predicting Future Stock Returns Using Linear Regression (Olle Görefält, Gabriella Hogmalm, Ella Jansson, Elizabeth Nguyên, Vilgot Parsmo, Mingyuan Tom Xu, 2026). https://hdl.handle.net/2077/93820
- Found by: openalex (`title:predicting future stock returns using linear regression`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The model regresses future returns on 22 company financial factors (accounting data) interacted with nine macro/sentiment variables, and a free daily-price engine cannot supply those inputs. Only the abstract is available, and the strategy is a long/short decile portfolio over S&P 500 stocks.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review linreg-factor-ls-gorefalt-2026 --match yes` (or `--match no --note "..."`)
