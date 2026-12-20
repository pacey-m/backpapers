# Absolute Momentum Timing of Individual Stocks vs Always-Invested (`abs-momentum-stock-timing-venkataramani-2021`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Systematic investment plans vs market-timed investments (Renuka Venkataramani, Parthajit Kayal, 2021). https://doi.org/10.1080/17520843.2021.1969086
- Found by: openalex (`doi:10.1080/17520843.2021.1969086`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes an absolute-momentum market-timing rule applied to individual stocks, which can be tested on point-in-time S&P 500 members using daily prices.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
N is the count of members with a valid 252-session return; weights are 1/N for qualifiers. Return no positions if there is too little history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review abs-momentum-stock-timing-venkataramani-2021 --match yes` (or `--match no --note "..."`)
