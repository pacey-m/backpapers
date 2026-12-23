# S&P 500 Stock 3-Sigma Overreaction Fade (`sp500-overreaction-fade-3sigma-caporale-2018`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: On stock price overreactions: frequency, seasonality and information content (Guglielmo Maria Caporale, Alex Plastun, 2018). https://doi.org/10.2139/ssrn.3198485
- Found by: openalex (`doi:10.2139/ssrn.3198485#sp500-stock-overreaction-fade`); text used: abstract only (open-access PDF: HTTP 403 for https://www.tandfonline.com/doi/pdf/10.1080/15140326.2019.1692509?needAccess=true)
- One of several strategies in this paper: SP500 stock overreaction fade: Using S&P 500 members, buy the stocks whose daily return fell below their trailing-250-day mean minus 3 standard deviations and short those above mean plus 3 standard deviations, equal-weighted, hold 2 sessions, daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes overreaction detection by a mean plus-or-minus k standard deviations rule on daily returns; applying it to individual S&P 500 stocks as a two-day fade is implementable with daily prices. It is distinct from the existing Dow index entries because it trades individual stocks long-short.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track each position's entry date; exit when 2 sessions have passed. Drop stocks that leave the universe or have NaN prices. Rolling mean/std use the 250 returns before today (exclude today's return). Target weights are recomputed daily from held positions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sp500-overreaction-fade-3sigma-caporale-2018 --match yes` (or `--match no --note "..."`)
