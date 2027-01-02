# Indirect Coin Conversions Through an Intermediary on Binance (`indirect-conversion-grimberg-2020`)

- Outcome: **not_replicable** on 2027-01-02 (AI-generated, unverified)
- Paper: Empirical Analysis of Indirect Internal Conversions in Cryptocurrency Exchanges (Paz Grimberg, Tobias Lauinger, Damon McCoy, 2020). https://arxiv.org/abs/2002.12274
- Found by: arxiv (`arxiv:2002.12274`); text used: full text (https://arxiv.org/html/2002.12274), read in memory
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper identifies a two-leg conversion strategy (and full triangular arbitrage) from Binance trade records and measures what it earned. The rule depends on millisecond trade and order book data across hundreds of pairs, which we do not have.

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
      `python -m pipeline review indirect-conversion-grimberg-2020 --match yes` (or `--match no --note "..."`)
