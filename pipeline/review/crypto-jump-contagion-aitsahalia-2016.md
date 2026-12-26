# Crypto Jump Contagion Timing (`crypto-jump-contagion-aitsahalia-2016`)

- Outcome: **published** on 2026-12-26 (AI-generated, unverified)
- Paper: Portfolio Choice in Markets with Contagion (Yacine Aït-Sahalia, T. R. Hurd, 2016). https://doi.org/10.1093/jjfinec/nbv024
- Found by: openalex (`doi:10.1093/jjfinec/nbv024#jump-contagion-timing-in-crypto`); text used: abstract only (no open full text)
- One of several strategies in this paper: Jump contagion timing in crypto: The same self- and mutually-exciting down-jump intensity rule applied to BTC-USD, ETH-USD and LTC-USD with daily rebalancing, going long in calm periods and reducing or shorting each coin when jumps cluster across them.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract's core idea, that down jumps raise the chance of further jumps in the same and other assets and the investor should cut exposure in response, can be tested with daily prices of three coins. It trades a different asset class from the main entry, so its returns should differ.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute returns per coin on its own non-missing closes. ETH-USD history starts on 2017-11-09, so it needs 61 closes before its first jump indicator and 30 indicators before it gets a weight. BTC and LTC can trade earlier if the engine allows. A coin's weight is always s_i/3, even when another coin is not yet eligible. The decision day's return is used in J(t); the engine trades at the next close. Recompute everything from the price window on each call, with no stored state. If the 60-day standard deviation is zero or NaN, set J = 0.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-jump-contagion-aitsahalia-2016 --match yes` (or `--match no --note "..."`)
