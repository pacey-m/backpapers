# Crypto Basket Rebalancing Gated by Dominance Momentum (`crypto-dominance-gated-rebal-andreev-2026`)

- Outcome: **published** on 2026-12-12 (AI-generated, unverified)
- Paper: Non-Extractability of the Rebalancing Premium (Maksim Aleksandrovich Andreev, Joseph Howden, 2026). https://doi.org/10.2139/ssrn.7718659
- Found by: ssrn (`doi:10.2139/ssrn.7718659#crypto-dominance-momentum-gated-rebalancing`); text used: abstract only (no open full text)
- One of several strategies in this paper: Crypto dominance-momentum gated rebalancing: Rebalance a basket of crypto majors back to fixed weights only when the concentration of market weights (dominance) is not rising, and otherwise let the weights drift. The result is compared with buy-and-hold of the same starting weights.
- Model: claude-opus-5-5
- Decision: replicate. The crypto dominance-momentum gate can be built from daily crypto closes. Rebalance a fixed-weight basket of crypto majors back to equal weights only when the concentration of drifted weights is not rising; otherwise let the weights drift. It uses its own instruments and signal, so it is distinct from the equity main entry. Only the abstract is available, so every detail is an assumption.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Lookbacks count calendar days, because every UTC day is a session. History needed is at least 91 sessions for all five coins. Until then, return no position, or return equal weights once the 90-day anchor exists. When the gate is closed, return 'no change' (not the current drifted weights recomputed), so the engine does not trade. Use P_i at exact session offsets t-90 and t-30 by position in the price index. Missing prices should not occur after the start; if one does, forward-fill.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review crypto-dominance-gated-rebal-andreev-2026 --match yes` (or `--match no --note "..."`)
