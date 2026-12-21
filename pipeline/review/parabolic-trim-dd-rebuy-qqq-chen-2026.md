# Parabolic-Spike Trim with Drawdown Re-entry on a Tech ETF (`parabolic-trim-dd-rebuy-qqq-chen-2026`)

- Outcome: **published** on 2026-12-21 (AI-generated, unverified)
- Paper: Decoupling Take-Profit, Reset Rules, and Reinvestment Anchors in Long-Horizon ETF Dollar-Cost Averaging (Cheng-An Chen, 2026). https://doi.org/10.5281/zenodo.25409579
- Found by: openalex (`doi:10.5281/zenodo.25409579`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract, the paper's only rule that beat buy-and-hold is a rare parabolic-spike trim with a drawdown-based re-entry. This can be built from daily closes of a US equity ETF proxy, with low confidence because only the abstract was available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Track the cash fraction and the date of the last trim in the strategy state. On days with no trigger, return the current weights unchanged. The first decision needs 252 sessions of history for the rolling high; before then, stay at weight 1.0. Count the 10-session cooldown in sessions.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review parabolic-trim-dd-rebuy-qqq-chen-2026 --match yes` (or `--match no --note "..."`)
