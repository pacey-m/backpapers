# Daily Reversal Across Thousands of Cryptocurrencies (`crypto-daily-reversal-zaremba-2021`)

- Outcome: **not_replicable** on 2027-01-01 (AI-generated, unverified)
- Paper: Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets (Adam Zaremba, Mehmet Hüseyin Bilgin, Huaigang Long, Aleksander R. Mercik, Jan Jakub Szczygielski, 2021). https://doi.org/10.1016/j.irfa.2021.101908
- Found by: openalex (`doi:10.1016/j.irfa.2021.101908`); text used: full text (https://earsiv.medeniyet.edu.tr/bitstreams/3e37aa89-3fde-4d77-9ec8-605e846962e6/download), read in memory, references and proofs removed (12,739 characters)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The authors' main strategy is a daily long-short reversal sort over more than 3,600 coins, and they show the effect comes from the small, illiquid ones, while the largest 2% do not reverse. Our data has only large surviving coins and no market values, so running the reversal on them would move the rule to the segment where the authors say it does not hold.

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
