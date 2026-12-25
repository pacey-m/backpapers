# Treasury Term Premium: Long Long-Term, Short Short-Term (`term-premium-fama-1993`)

- Outcome: **published** on 2026-12-25 (AI-generated, unverified)
- Paper: Common risk factors in the returns on stocks and bonds (Eugene F. Fama, Kenneth R. French, 1993). https://doi.org/10.1016/0304-405x(93)90023-5
- Found by: openalex (`doi:10.1016/0304-405x(93)90023-5#term-premium-factor-term`); text used: abstract only (no open full text)
- One of several strategies in this paper: Term premium factor (TERM): Long long-term US Treasuries (TLT, 100%) and short short-term Treasuries (SHY, 100%), reset monthly, following the paper's bond maturity factor.
- Model: screen claude-haiku-5-5, extract claude-sonnet-5-6, code claude-sonnet-5-6
- Decision: replicate. The bond maturity (term) factor is a long-short Treasury position that can be tested directly with TLT and SHY daily prices. It is distinct from the main entry on stock size and value.

## Figures the AI says the paper reports
Shown on the site as not checked (`paper.noted`). Check them in the paper before copying them to `paper.reported`.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return {TLT: 1.0, SHY: -1.0} on every monthly rebalance date, including the first. No lookback or warm-up is needed. If either ticker has no price on the decision date, return no position.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true` and record the verdict:
      `python -m pipeline review term-premium-fama-1993 --match yes` (or `--match no --note "..."`)
