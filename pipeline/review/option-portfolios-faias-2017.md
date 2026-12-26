# Optimal Index Option Portfolios Held to Expiry (`option-portfolios-faias-2017`)

- Outcome: **not_replicable** on 2026-12-26 (AI-generated, unverified)
- Paper: Optimal Option Portfolio Strategies: Deepening the Puzzle of Index Option Mispricing (José Afonso Faias, Pedro Santa-Clara, 2017). https://doi.org/10.1017/s0022109016000831
- Found by: openalex (`doi:10.1017/s0022109016000831`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The strategy builds portfolios of European index options held to expiry, and its edge comes from relative mispricing between those options. This needs historical option quotes with bid and ask prices, and a VIX or Black-Scholes approximation would assume away the effect being tested.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 0.82, annual return: None, annual vol: None
- Where: Abstract: out-of-sample Sharpe ratio of the optimised option portfolio strategy, including realistic transaction costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review option-portfolios-faias-2017 --match yes` (or `--match no --note "..."`)
