# India Value Spread: Earnings-Weighted minus Cap-Weighted India ETF (`india-value-spread-epi-inda-bhaskar-2025`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: A Study of Anomalies on Indian Stock Market (Bhaskar A V, Parul Tandan, 2025). https://doi.org/10.63680/g0plkjhhf86554s49
- Found by: openalex (`doi:10.63680/g0plkjhhf86554s49#india-value-spread`); text used: abstract only (no open full text)
- One of several strategies in this paper: India value spread: Monthly: long EPI (earnings-weighted India) and short INDA (cap-weighted India) at equal weights, as a proxy for the value effect.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's value effect can be proxied with a monthly long EPI (earnings-weighted India) and short INDA (cap-weighted India) spread. It uses different instruments and a different signal from the main momentum entry, so it is not a near-copy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Static spread: return +0.5 EPI, -0.5 INDA at every monthly rebalance. Both ETFs have history from 2012 or earlier (INDA launched Feb 2012, EPI Feb 2008), so the full backtest is available.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review india-value-spread-epi-inda-bhaskar-2025 --match yes` (or `--match no --note "..."`)
