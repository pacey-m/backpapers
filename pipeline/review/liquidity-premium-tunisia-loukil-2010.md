# Liquidity Premium in the Tunisian Stock Market (`liquidity-premium-tunisia-loukil-2010`)

- Outcome: **not_replicable** on 2026-12-22 (AI-generated, unverified)
- Paper: Impact of liquidity on stock returns: an empirical investigation of the Tunisian stock market (Nadia Loukil, Mohamed Béchir Zayani, Abdelwahed Omri, 2010). https://doi.org/10.1080/17520843.2010.498137
- Found by: openalex (`doi:10.1080/17520843.2010.498137`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: not_replicable. The paper's signals (price impact, turnover, bid-ask spread and potential execution delay) need volume and quote data on Tunisian stocks. Free daily adjusted closes cannot supply these, and the Tunisian stocks are not available on the engine.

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
      `python -m pipeline review liquidity-premium-tunisia-loukil-2010 --match yes` (or `--match no --note "..."`)
