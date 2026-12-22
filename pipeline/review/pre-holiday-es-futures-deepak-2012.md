# Pre-Holiday Long in E-mini S&P 500 Futures (`pre-holiday-es-futures-deepak-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: SEASONALITY AND SENSITIVITY OF NSE NIFTY - AN ECONOMETRIC ANALYSIS (Raj S. N. Deepak, N. S. M. Viswanath, 2012). https://eprints.manipal.edu/146460/
- Found by: openalex (`title:seasonality and sensitivity of nse nifty an econometric analysis#pre-holiday-effect-in-us-index-futures`); text used: abstract only (no open full text)
- One of several strategies in this paper: Pre-holiday effect in US index futures: Long ES=F from the close before each NYSE holiday through the close of the holiday-following session, flat otherwise, daily rebalancing.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The pre-holiday effect can be tested on E-mini S&P 500 futures using only daily closes and the NYSE calendar. Only the abstract is available, so the holiday definition and holding window are assumptions.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Derive holidays from gaps in the NYSE session index (missing Mon-Fri dates). Check that the position's realised return window is close(P) to close(Q), accounting for the engine's next-session fill. Consecutive-holiday blocks, such as Good Friday and adjacent days, form one window. An unscheduled closure is also a gap and is treated as a holiday. If the first decision date falls inside a window, just begin flat.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review pre-holiday-es-futures-deepak-2012 --match yes` (or `--match no --note "..."`)
