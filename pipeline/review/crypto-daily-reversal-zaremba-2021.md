# Daily Momentum in the Largest Cryptocurrencies (`crypto-daily-reversal-zaremba-2021`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets (Adam Zaremba, Mehmet Hüseyin Bilgin, Huaigang Long, Aleksander R. Mercik, Jan Jakub Szczygielski, 2021). https://doi.org/10.1016/j.irfa.2021.101908
- Found by: openalex (`doi:10.1016/j.irfa.2021.101908#daily-momentum-in-the-largest-cryptocurrencies`); text used: full text (https://earsiv.medeniyet.edu.tr/bitstreams/3e37aa89-3fde-4d77-9ec8-605e846962e6/download), read in memory, references and proofs removed (12,739 characters)
- One of several strategies in this paper: Daily momentum in the largest cryptocurrencies: Each day, among only the largest 2% of coins by market value (about 23 on average), buy the quintile with the highest previous-day return and short the quintile with the lowest, value-weighted and held for one day (Table 7, Panel B; Table 8 repeats it for the most liquid 2%).
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper does form this long-short portfolio, but it picks the largest 2% of over 3,600 coins by market value each day and, in its first-listed version, weights them by market value. We have only prices, and a hand-picked list of today's large coins would replace the size filter that produces the momentum result.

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
      `python -m pipeline review crypto-daily-reversal-zaremba-2021 --match yes` (or `--match no --note "..."`)
