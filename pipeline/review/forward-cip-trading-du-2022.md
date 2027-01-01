# Forward CIP Trading Strategy (Carry: Long AUD, Short JPY Forward Basis) (`forward-cip-trading-du-2022`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Are Intermediary Constraints Priced? (Wenxin Du, Benjamin M. Hebert, Amy Wang Huber, 2023). https://doi.org/10.1093/rfs/hhac050
- Found by: openalex (`doi:10.1093/rfs/hhac050`); text used: full text (https://conference.nber.org/conf_papers/f131216/f131216.pdf), read in memory, references and proofs removed (4,548 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors state and test a clear trading rule, but its profit is the gap between a forward-starting cross-currency basis and the basis realised a month later. That needs forward-starting OIS rates and FX forward quotes by tenor, which the engine does not have.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: 1.38, annual return: 0.001427, annual vol: None
- Where: Table 1, Panel B (August 2019 draft): Carry portfolio (AUD minus JPY), OIS 1-month-forward 3-month strategy, post-crisis sample 2010-07 to 2018-07. The annual return is 14.27 basis points per dollar of notional, before transaction costs.

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review forward-cip-trading-du-2022 --match yes` (or `--match no --note "..."`)
