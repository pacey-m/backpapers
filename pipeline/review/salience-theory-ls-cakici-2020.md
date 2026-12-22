# Salience Theory Long-Short on S&P 500 Stocks (`salience-theory-ls-cakici-2020`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Salience Theory and the Cross-Section of Stock Returns: International and Further Evidence (Nusret Cakici, Adam Zaremba, 2021). https://doi.org/10.1016/j.jfineco.2021.10.010
- Found by: openalex (`doi:10.1016/j.jfineco.2021.10.010`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The salience theory (ST) measure can be computed from past monthly returns, so a long-short ST sort can be tested on point-in-time S&P 500 members. Only the abstract was available, so the details are assumed.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Ranking within stock: most salient month gets k=1. Use ddof=1 for the covariance, or any consistent choice. Require at least 100 stocks with full data. The portfolio is skipped (flat) if the quintile cannot be formed.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review salience-theory-ls-cakici-2020 --match yes` (or `--match no --note "..."`)
