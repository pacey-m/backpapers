# VIX ETN Allocation from a Mean-Reverting VIX Signal (`vix-etn-meanrev-allocation-mencia-2017`)

- Outcome: **published** on 2026-12-19 (AI-generated, unverified)
- Paper: Volatility-Related Exchange Traded Assets: An Econometric Investigation (Javier Mencía, Enrique Sentana, 2017). https://doi.org/10.1080/07350015.2016.1216852
- Found by: openalex (`doi:10.1080/07350015.2016.1216852`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available. It describes a dynamic allocation to short- and mid-term VIX futures ETNs driven by a mean-reverting forecast of VIX. We implement a simple mean-reversion rule on VIX that trades VIXY and VIXM.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
On weeks with insufficient VIX history (<250 sessions), hold cash. Weights are set directly each week; no 'no change' handling is needed. VIXY and VIXM must have prices on the decision date; if either is missing, hold cash.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vix-etn-meanrev-allocation-mencia-2017 --match yes` (or `--match no --note "..."`)
