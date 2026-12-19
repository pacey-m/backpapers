# Short Short-Term Variance, Long Mid-Term Variance, Short Index (`variance-term-structure-short-long-egloff-2010`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: The Term Structure of Variance Swap Rates and Optimal Variance Swap Investments (Daniel Egloff, Markus Leippold, Liuren Wu, 2010). https://doi.org/10.1017/s0022109010000463
- Found by: openalex (`doi:10.1017/s0022109010000463`); text used: abstract only (open-access PDF unreadable or too short)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a position structure (short short-term variance, long long-term variance, short the index) that can be approximated with VIX futures ETNs/ETFs and SPY. Variance swaps themselves are unavailable, so this is a loose proxy.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return fixed weights {VXX:-0.4, VIXM:0.4, SPY:-0.2} on each weekly decision, but only when both VXX and VIXM have valid prices on the decision date. Otherwise return all zeros. Backtest starts around 2018 as normal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review variance-term-structure-short-long-egloff-2010 --match yes` (or `--match no --note "..."`)
