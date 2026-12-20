# Smart-Beta Factor Timing Rotation, Hedged with SPY (`smartbeta-factor-timing-rotation-kahn-2015`)

- Outcome: **published** on 2026-12-20 (AI-generated, unverified)
- Paper: Smart Beta: The Owner’s Manual (Ronald N. Kahn, Michael L. Lemmon, 2015). https://doi.org/10.3905/jpm.2015.41.2.076
- Found by: openalex (`doi:10.3905/jpm.2015.41.2.076#smart-beta-factor-timing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Smart-beta factor timing: At each month-end, hold long the single factor ETF among MTUM, QUAL, USMV and VLUE with the best trailing 12-month return in excess of SPY, hedged with a short SPY position. Monthly rebalance.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The factor-timing idea can be tested with free ETF closes: rotate monthly into the smart-beta ETF with the best trailing 12-month excess return over SPY, hedged with a short SPY. The signal is distinct from the static-tilt main entry, though only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use month-end sessions only. Return a full target weight vector on each rebalance date. Total gross exposure is 2, which is the allowed limit. Use the adjusted close 252 sessions earlier as the 12-month reference.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review smartbeta-factor-timing-rotation-kahn-2015 --match yes` (or `--match no --note "..."`)
