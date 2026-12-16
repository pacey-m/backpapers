# Rolling Johansen VECM Spread Trading on XLE Constituents (`vecm-xle-spread-overlay-koshal-2026`)

- Outcome: **published** on 2026-12-16 (AI-generated, unverified)
- Paper: Enhancing Buy-and-Hold Returns via Multivariate Cointegration: A Daily-Rolling VECM Strategy (Ankush Koshal, 2026). https://doi.org/10.2139/ssrn.7791058
- Found by: ssrn (`doi:10.2139/ssrn.7791058`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract is available, but it describes a rule that can be built from daily closes: a rolling Johansen cointegration test on 9 energy stocks, with a long-short spread traded only when the rank gate passes. I implemented the market-neutral VECM overlay with standard assumptions for every unstated detail.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: Abstract reports Sharpe 0.89 to 1.10 for the layered strategy (buy-and-hold plus overlay), not for the overlay alone, so no figure is entered.

## Notes from extraction to coding
Johansen: with Z0 = diff of log prices, Z1 = lagged level (plus constant restricted into the level regression), Z2 = lagged differences. Regress Z0 and Z1 on Z2 to get residuals R0 and R1, then S_ij = R_i'R_j/T. Solve the eigenproblem of S11^-1 S10 S00^-1 S01. Trace_r = -T * sum_{i>r} ln(1 - lambda_i). Wrap the code in try/except for singular matrices and treat a failure as the gate being closed. Normalise beta so that its largest absolute entry is 1 before scaling the weights. If the long and short parts of beta are not both non-empty, skip the trade. The first decision needs 250 sessions of history. Hold the previous weights on days with no signal.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review vecm-xle-spread-overlay-koshal-2026 --match yes` (or `--match no --note "..."`)
