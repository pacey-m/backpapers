# Opening Range Breakout with Compression Gate and Relative-Volume Filter (`orb-compression-gate-hashimoto-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: SMT Formal Verification of Quantitative Execution Invariants and the Friday Afternoon Cross-Asset Exit Divergence: Microsoft Z3 Theorem Proving, Opening Range Compression Gates, and Pre-Weekend Equity vs. Safe-Haven Gold Asymmetry (Katsutoshi Hashimoto, 2026). https://doi.org/10.2139/ssrn.7684999
- Found by: ssrn (`doi:10.2139/ssrn.7684999#opening-range-breakout-with-compression-gate`); text used: abstract only (no open full text)
- One of several strategies in this paper: Opening-range breakout with compression gate: Trade a 30-minute opening-range breakout on liquid US stocks or ETFs only on days when the cross-sectional median 30-minute opening range is below 0.75% of price, and only for names whose opening relative volume (vs their recent average for the same window) is at least 1.5; enter in the breakout direction after 10:00 ET and exit at the close, using intraday bars.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract gives enough to build a gated 30-minute opening-range breakout on liquid US ETFs with intraday bars, held to the close. Details such as the universe, relative-volume window and entry times are filled in with standard choices and listed as deviations.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Compute the opening-range statistics only from bars with timestamps 09:30-09:55 (5-minute bars). Skip an ETF on days when its bars or its 20-day volume history are missing. Evaluate the gate once at 10:00 and keep it fixed for the day. Allow only one entry per ETF per day, and flatten everything at close-1.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review orb-compression-gate-hashimoto-2026 --match yes` (or `--match no --note "..."`)
