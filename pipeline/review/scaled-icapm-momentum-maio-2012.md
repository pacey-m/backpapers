# Winners-minus-Losers Momentum (Scaled ICAPM Motivation) (`scaled-icapm-momentum-maio-2012`)

- Outcome: **published** on 2026-12-23 (AI-generated, unverified)
- Paper: Intertemporal CAPM with Conditioning Variables (Paulo F. Maio, 2012). https://doi.org/10.1287/mnsc.1120.1557
- Found by: openalex (`doi:10.1287/mnsc.1120.1557`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. Only the abstract was available. Its tradable implication is the momentum anomaly (past winners vs losers), which can be tested as a long-short on point-in-time S&P 500 stocks using daily prices. The ICAPM factor itself needs dividend yield and cash-flow news, which are not available.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Month-end decision. Use the 252nd and 21st sessions back from the decision date. Require full price history in the window for each stock. If fewer than 50 stocks are eligible, hold nothing.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review scaled-icapm-momentum-maio-2012 --match yes` (or `--match no --note "..."`)
