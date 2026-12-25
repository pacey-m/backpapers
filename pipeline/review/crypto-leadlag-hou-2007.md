# Crypto Lead-Lag: Small Coins Follow Bitcoin and Ether (`crypto-leadlag-hou-2007`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Industry Information Diffusion and the Lead-lag Effect in Stock Returns (Kewei Hou, 2007). https://doi.org/10.1093/revfin/hhm003
- Found by: openalex (`doi:10.1093/revfin/hhm003#crypto-big-to-small-lead-lag`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto big-to-small lead-lag: Weekly: use the past week's average return of BTC-USD and ETH-USD as the leader signal, going long an equal-weight basket of smaller coins (LTC-USD, XRP-USD, BCH-USD, ADA-USD, XLM-USD, TRX-USD, ETC-USD, DASH-USD) when it is positive and short when it is negative.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The paper's idea that large firms' news reaches smaller peers with a delay can be tested on daily crypto prices, treating BTC and ETH as leaders and smaller coins as followers. It is a different asset class from the main equity entry, although it is only a loose transfer of the paper.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Universe is all ten pairs; BTC-USD and ETH-USD always get weight 0. The 7-session return needs at least 8 rows of closes. Do not forward-fill a missing follower close to make it eligible; spread the +/-100% over the eligible followers only. If no follower is eligible, return all zeros. Always return fresh target weights on each weekly date, even if the sign is unchanged.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review crypto-leadlag-hou-2007 --match yes` (or `--match no --note "..."`)
