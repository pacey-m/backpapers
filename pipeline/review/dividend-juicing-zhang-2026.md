# Dividend Juicing by Chinese Mutual Funds (`dividend-juicing-zhang-2026`)

- Outcome: **not_replicable** on 2026-12-25 (AI-generated, unverified)
- Paper: Dividend Juicing in Mutual Funds: Catering to Retail Investors in China (Ping Zhang, Zhibing Zhang, Zi-Xu Lv, Shi Biao, 2026). https://doi.org/10.1080/1540496x.2026.2756505
- Found by: openalex (`doi:10.1080/1540496x.2026.2756505`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: not_replicable. The paper's trade, buying stocks shortly before their dividends and holding them to collect the payout, depends on a calendar of upcoming dividend dates for Chinese A-shares. Adjusted daily closes contain neither dividend dates nor dividend amounts, and Chinese stocks are not among the available universes.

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
      `python -m pipeline review dividend-juicing-zhang-2026 --match yes` (or `--match no --note "..."`)
