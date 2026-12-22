# Rolling Autocorrelation Sign Rule on Equity Index Futures (`rolling-autocorr-equity-futures-ronkko-2024`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: The adaptive markets hypothesis: Insights into small stock market efficiency (Mikael Rönkkö, Joonas Holmi, Mervi Niskanen, Markus Mättö, 2024). https://doi.org/10.1080/00036846.2024.2326039
- Found by: openalex (`doi:10.1080/00036846.2024.2326039#rolling-autocorrelation-rule-on-equity-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Rolling autocorrelation rule on equity index futures: Apply the same 250-day lag-1 autocorrelation sign rule (follow the last return if rho > 0, fade it if rho < 0) to ES=F, NQ=F, RTY=F and YM=F, one equal-weight sleeve each, rebalanced daily.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's rolling lag-1 autocorrelation predictability idea can be turned into a sign rule and applied to US equity index futures, a different market from the main Finnish ETF entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple returns from adjusted closes. Compute rho with np.corrcoef over the last 250 (r_t, r_{t-1}) pairs. Return NaN-safe zero weights when history is insufficient.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review rolling-autocorr-equity-futures-ronkko-2024 --match yes` (or `--match no --note "..."`)
