# Short Recent Run-Up Stocks, Hedged with SPY (Finfluencer Pick Profile) (`finfluencer-runup-short-hedged-gerritsen-2025`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Influencers and Consumer Financial Decision‐Making (Dirk F. Gerritsen, Anouk de Regt, 2025). https://doi.org/10.1111/ijcs.70037
- Found by: openalex (`doi:10.1111/ijcs.70037`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract says influencers recommend assets after strong recent returns and that post-recommendation returns are negative. That gives a tradable rule: short the recent winners among S&P 500 stocks and hedge with SPY. The details are our own assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Short leg: the top decile by 63-session return, with at least 10 shorted names. Skip the decision if fewer than 50 stocks have enough history. SPY is a separate hedge and is never ranked.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review finfluencer-runup-short-hedged-gerritsen-2025 --match yes` (or `--match no --note "..."`)
