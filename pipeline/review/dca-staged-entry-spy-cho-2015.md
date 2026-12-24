# Dollar-Cost Averaging Staged Entry into SPY (`dca-staged-entry-spy-cho-2015`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Dollar-Cost Averaging: The Trade-Off Between Risk and Return (David D. Cho, Emre Kuvvet, 2015). https://nsuworks.nova.edu/hcbe_facarticles/769
- Found by: openalex (`title:dollar cost averaging the trade off between risk and return`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract describes dollar-cost averaging into a risky asset over a fixed period. That can be coded as a staged-entry exposure schedule on SPY, though the paper gives no trading signal and only a mean-variance argument.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Weight = month_number/12 on SPY at each month-end; no history needed beyond the decision date. The January reset sells about 11/12 of the position each year; this is intended.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review dca-staged-entry-spy-cho-2015 --match yes` (or `--match no --note "..."`)
