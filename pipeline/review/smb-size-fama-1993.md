# Small-Minus-Big Size Factor with Style ETFs (`smb-size-fama-1993`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Common risk factors in the returns on stocks and bonds (Eugene F. Fama, Kenneth R. French, 1993). https://doi.org/10.1016/0304-405x(93)90023-5
- Found by: openalex (`doi:10.1016/0304-405x(93)90023-5#size-factor-smb-with-style-etfs`); text used: abstract only (no open full text)
- One of several strategies in this paper: Size factor (SMB) with style ETFs: Long small caps (IWN and IWO, 50% each) and short large caps (IWD and IWF, 50% each), reset monthly, as a proxy for the paper's small-minus-big factor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The size factor is a long-small, short-large return spread that can be approximated with long-lived Russell style ETFs using only daily prices. It is a different exposure from a value-minus-growth spread, because value and growth are balanced on both sides.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return the constant weights {IWN: 0.5, IWO: 0.5, IWD: -0.5, IWF: -0.5} on every month-end call, including the first; no lookback is needed. If any of the four has no price on the decision date, return no change (or all zero if nothing is held yet). Gross exposure is exactly 2.0, the engine's limit, so do not scale it up or let rounding push it above 2.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review smb-size-fama-1993 --match yes` (or `--match no --note "..."`)
