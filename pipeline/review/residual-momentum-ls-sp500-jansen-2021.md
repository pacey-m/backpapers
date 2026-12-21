# Residual Momentum Long-Short (China A-share anomalies paper, tested on S&P 500) (`residual-momentum-ls-sp500-jansen-2021`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Anomalies in the China A-share market (Maarten Jansen, Laurens A. P. Swinkels, Weili Zhou, 2021). https://doi.org/10.1016/j.pacfin.2021.101607
- Found by: openalex (`doi:10.1016/j.pacfin.2021.101607`); text used: abstract only (open-access PDF: HTTP 403 for https://www.sciencedirect.com/science/article/pii/S0927538X21001141/pdf)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it names a strong residual momentum effect in China A-shares. That can be tested on point-in-time S&P 500 members using daily prices, as a long-short rule with the assumptions listed below.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Drop stocks with missing prices in the window. Use only stocks with complete 500-session history. If fewer than 50 stocks qualify, return no change. Decile size = floor(N/10).

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review residual-momentum-ls-sp500-jansen-2021 --match yes` (or `--match no --note "..."`)
