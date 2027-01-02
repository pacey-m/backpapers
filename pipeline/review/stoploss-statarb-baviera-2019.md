# Optimal Mean-Reversion Bands with Stop-Loss on the Heating Oil / Gas Oil Spread (`stoploss-statarb-baviera-2019`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Stop-loss and Leverage in optimal Statistical Arbitrage with an application to Energy market (Roberto Baviera, Tommaso Santagostino Baldi, 2019). https://arxiv.org/abs/1706.07021
- Found by: arxiv (`arxiv:1706.07021`); text used: full text (https://arxiv.org/html/1706.07021), read in memory, references and proofs removed (3,011 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's one strategy trades the half-hourly price ratio of a NYMEX Heating Oil future to an ICE Gas Oil future. We have no ICE Gas Oil prices and no intraday futures data, so the signal cannot be computed.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review stoploss-statarb-baviera-2019 --match yes` (or `--match no --note "..."`)
