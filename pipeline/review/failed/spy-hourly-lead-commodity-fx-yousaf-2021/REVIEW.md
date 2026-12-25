# Hourly S&P 500 Lead into Oil, Copper and the Australian Dollar (`spy-hourly-lead-commodity-fx-yousaf-2021`)

- Outcome: **failed** on 2026-12-25 (AI-generated, unverified)
- Paper: LINKAGES BETWEEN STOCK AND CRYPTOCURRENCY MARKETS DURING THE COVID-19 OUTBREAK: AN INTRADAY ANALYSIS (Imran Yousaf, Shoaib Ali, 2021). https://doi.org/10.1142/s0217590821470019
- Found by: openalex (`doi:10.1142/s0217590821470019#hourly-s-p-500-lead-into-commodity-and-currency-etfs`); text used: abstract only (no open full text)
- One of several strategies in this paper: Hourly S&P 500 lead into commodity and currency ETFs: Apply the same hourly lead-lag rule with SPY's last-hour return as the signal to USO (oil), CPER (copper) and FXA (Australian dollar), equally weighted, long or short by the sign of the signal and flat overnight. SPY is signal-only; decisions are hourly on 60-minute bars.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The hourly lead-lag rule can be tested with intraday bars of SPY (signal only) and the USO, CPER and FXA ETFs. It trades different markets from the main entry, although applying it to these markets is our extension and not something the paper tested.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Decision times: "10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "close-1". Use only SPY bars from the current session for the signal. CPER and FXA trade thinly and may have minutes or hours without trades; this does not affect the signal, which uses SPY only. If the current hour's SPY bar is missing or stale (for example after an early close), target zero weights. Always return weight 0 for SPY. The 15:30 position is held only until the close.

## Validation
- Code attempts: 2 (passed on the first try: no)
- Attempt 1 failed: data_coverage: CPER: no trades on 7 session(s), first 2018-02-22; FXA: no trades on 1 session(s), first 2024-06-26

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review spy-hourly-lead-commodity-fx-yousaf-2021 --match yes` (or `--match no --note "..."`)
