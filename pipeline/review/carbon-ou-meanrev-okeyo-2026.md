# Carbon Allowance Mean Reversion to a 12-Month Average (`carbon-ou-meanrev-okeyo-2026`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: A Diagnostic Evaluation of Seasonal Ornstein–Uhlenbeck Jump Models for Carbon Prices: In-Sample Fit vs. Out-of-Sample Performance (Johnson Otieno Okeyo, Philip Odhiambo Ngare, Patrick Guge Oloo Weke, Cynthia Mwende Mwau, 2026). https://doi.org/10.3390/econometrics14040056
- Found by: openalex (`doi:10.3390/econometrics14040056`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The abstract's core idea is that carbon prices mean-revert to a trailing 12-month average plus a seasonal term. That can be traded on a carbon-allowance ETF with monthly closes, using a simplified long/short reversion rule. The details are assumed, so confidence is low.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
KRBN starts in July 2020. Use month-end closes, taking the last session of each month. Return a weight of exactly +1 or -1 once 12 month-ends exist; return 0 before that.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review carbon-ou-meanrev-okeyo-2026 --match yes` (or `--match no --note "..."`)
