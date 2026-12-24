# Extension Headroom Top-10 Weekly Stock Selection (`extension-headroom-top10-singh-2026`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Boolean Confluence versus Continuous Feasibility Scoring: An Out-of-Sample Ablation of Multi-Horizon Trade-Selection Signals in Liquid U.S. Equities (Simranjit Singh, 2026). https://doi.org/10.2139/ssrn.7815360
- Found by: ssrn (`doi:10.2139/ssrn.7815360`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a weekly 10-slot portfolio ranked by an Extension Headroom score computed from daily prices, so a proxy of that score on S&P 500 members can be tested, with low confidence.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only the closes of the members on the decision date. Skip stocks with NaNs in the last 200 sessions. Weights are 0.10 each, so gross exposure is at most 1. Ties are broken by ticker order.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review extension-headroom-top10-singh-2026 --match yes` (or `--match no --note "..."`)
