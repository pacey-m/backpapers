# StockTwits Message Density Attention Trading Framework (`message-density-attention-manika-2026`)

- Outcome: **not_replicable** on 2026-12-18 (AI-generated, unverified)
- Paper: Message Density as a Measure of Investor Attention: A Rule-Based Trading Framework Across Market Capitalizations (Avani Manika, Harshitha Sundar, Mridini Deshetti, Aman Agrawal, Kaamran Raahemifar, 2026). https://doi.org/10.26207/tjg7-y078
- Found by: openalex (`doi:10.26207/tjg7-y078`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The core signal is message density, a count of StockTwits messages per rolling window, plus normalized message sentiment. No free daily price series carries this data, and the strategy trades on one-minute bars.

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
      `python -m pipeline review message-density-attention-manika-2026 --match yes` (or `--match no --note "..."`)
