# Momentum 50 (risk-adjusted) versus parent index, SPY-hedged (`momentum50-riskadj-spy-hedged-joshi-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Nifty500 Momentum 50 versus BSE 500 Momentum 50 – a comparative study (Joshi Ajay, 2026). https://doi.org/10.5281/zenodo.25487788
- Found by: openalex (`doi:10.5281/zenodo.25487788`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a momentum index (top 50 stocks by risk-adjusted momentum) compared with its broad parent index. That can be tested out of sample as a top-50 S&P 500 momentum basket hedged with a short SPY position.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use only stocks with full 252+21 sessions of history on the decision date. Drop NaN columns. Z-score each horizon cross-sectionally, average them, take the top 50. If fewer than 50 are eligible, hold what is available. SPY is traded only as the short hedge at -1.0. Cap each stock at 5% and renormalise iteratively.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review momentum50-riskadj-spy-hedged-joshi-2026 --match yes` (or `--match no --note "..."`)
