# Singapore Lead-Lag in Southeast Asian Markets (`singapore-leadlag-hsieh-2014`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: The causal relationships between stock returns, trading volume, and volatility: Empirical evidence from Asian listed real estate companies (Hui-Ching Hsieh, 2014). https://doi.org/10.1108/ijmf-10-2013-0103
- Found by: openalex (`doi:10.1108/ijmf-10-2013-0103`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract reports that Singapore's variables help predict other Southeast Asian listed real estate markets, which can be tested as a lead-lag rule with country ETFs. The volume-based findings cannot be tested, and the abstract says volume does not directly predict returns anyway.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use 5 sessions back (6 closes including the decision date). Return weights for all four tickers, with EWS always 0. No state is needed. The first decision only needs 6 sessions of history.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review singapore-leadlag-hsieh-2014 --match yes` (or `--match no --note "..."`)
