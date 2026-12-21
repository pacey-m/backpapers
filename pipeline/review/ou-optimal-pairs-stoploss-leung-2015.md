# OU-Optimal Entry/Exit Pairs Trading with Stop-Loss (GLD vs SLV) (`ou-optimal-pairs-stoploss-leung-2015`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: OPTIMAL MEAN REVERSION TRADING WITH TRANSACTION COSTS AND STOP-LOSS EXIT (Tim Leung, XIN LI, 2015). https://doi.org/10.1142/s021902491550020x
- Found by: openalex (`doi:10.1142/s021902491550020x`); text used: open-access PDF (https://arxiv.org/pdf/1411.5062), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's mean-reversion pairs strategy (an OU spread between ETFs such as GLD and SLV, with optimal entry, take-profit and stop-loss levels) can be run on free daily ETF closes. The thresholds are numerical solutions of the paper's equations given rolling OU estimates.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use numpy only. F and G can be computed with a fixed-grid trapezoid integral over u (e.g. 0 to 40, 4000 points; r/mu-1 may be negative, so start the grid at a small epsilon or use substitution). Cache nothing across days beyond the position state. If any solve fails or yields NaN, return no change (flat if flat). Stored position state: entry date, B, L, b_L, normalisation constants (first closes of the window at entry). Weights are +1/(1+B) GLD and -B/(1+B) SLV.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review ou-optimal-pairs-stoploss-leung-2015 --match yes` (or `--match no --note "..."`)
