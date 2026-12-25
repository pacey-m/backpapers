# Default Premium: Long Corporate Bonds, Short Treasuries (`default-premium-fama-1993`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Common risk factors in the returns on stocks and bonds (Eugene F. Fama, Kenneth R. French, 1993). https://doi.org/10.1016/0304-405x(93)90023-5
- Found by: openalex (`doi:10.1016/0304-405x(93)90023-5#default-premium-factor-def`); text used: abstract only (no open full text)
- One of several strategies in this paper: Default premium factor (DEF): Long investment-grade corporate bonds (LQD, 100%) and short long-term Treasuries (TLT, 100%), reset monthly, following the paper's default-risk factor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The default-risk factor is a corporate-minus-government bond return spread, which can be traded with two long-history, liquid ETFs (LQD long, TLT short) on daily prices.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return {"LQD": 1.0, "TLT": -1.0} at every month-end decision, including the first; no warm-up is needed. Gross exposure is exactly 2, the engine's limit, so do not scale it up. Do not adjust for duration.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review default-premium-fama-1993 --match yes` (or `--match no --note "..."`)
