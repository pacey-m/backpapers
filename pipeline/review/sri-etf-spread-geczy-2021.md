# SRI Equity ETF minus Market Beta-Hedged Spread (`sri-etf-spread-geczy-2021`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Investing in Socially Responsible Mutual Funds (Christopher Charles Geczy, Robert F. Stambaugh, David Levin, 2021). https://doi.org/10.1093/rapstu/raab004
- Found by: openalex (`doi:10.1093/rapstu/raab004`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available and it describes no explicit trading rule. The nearest testable idea is the SRI-versus-broad-market comparison, implemented as a beta-hedged long-short spread between an SRI ETF and the S&P 500. Confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
If fewer than 252 sessions of history exist, hold no position. Weights are DSI +0.5 and SPY -0.5*beta, with beta clipped to [0.5, 1.5].

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review sri-etf-spread-geczy-2021 --match yes` (or `--match no --note "..."`)
