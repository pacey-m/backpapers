# Bond-to-Bitcoin Return Spillover (`bond-lead-bitcoin-vardar-2019`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Return and volatility spillovers between Bitcoin and other asset classes in Turkey: Evidence from VAR-BEKK-GARCH approach (Gulin Vardar, Berna Aydoğan, 2019). https://doi.org/10.1108/emjb-10-2018-0066
- Found by: openalex (`doi:10.1108/emjb-10-2018-0066`); text used: abstract only (no open full text)
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The abstract reports a positive one-way return spillover from the bond market to Bitcoin, which can be tested as a lead-lag rule: trade Bitcoin in the direction of the latest bond return. This is a loose, abstract-only proxy, because the Turkish bond series is not available and an ETF has to stand in for it.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Find week-end closes from the price index: take the last row in the history for each calendar (ISO) week. The last row of the window is the current decision date, and the previous week's last row is the comparison point. EMLC is signal-only, so always return weight 0 for it. On the first decision, if the signal is zero or missing, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review bond-lead-bitcoin-vardar-2019 --match yes` (or `--match no --note "..."`)
