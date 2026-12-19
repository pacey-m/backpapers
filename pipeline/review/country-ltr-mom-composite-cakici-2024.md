# Country ETF Long-Term Reversal plus Momentum Composite (`country-ltr-mom-composite-cakici-2024`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: What drives stock returns across countries? Insights from machine learning models (Nusret Cakici, Adam Zaremba, 2024). https://doi.org/10.1016/j.irfa.2024.103569
- Found by: openalex (`doi:10.1016/j.irfa.2024.103569`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract names long-term reversal and momentum as the dominant predictors of country equity returns. Both can be computed from country ETF prices, so I built a price-only long-short composite of the two. Earnings yield and market size are not available and are dropped.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop ETFs lacking 630+ sessions of history on a given date. If fewer than 10 ETFs remain, hold no positions. Rank with pandas rank(pct=True). Break ties by order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review country-ltr-mom-composite-cakici-2024 --match yes` (or `--match no --note "..."`)
