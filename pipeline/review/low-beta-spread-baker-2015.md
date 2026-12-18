# Low-Beta Minus High-Beta Stock Spread (Low Risk Anomaly) (`low-beta-spread-baker-2015`)

- Outcome: **published** on 2026-12-18 (AI-generated, unverified)
- Paper: Do Strict Capital Requirements Raise the Cost of Capital? Bank Regulation, Capital Structure, and the Low-Risk Anomaly (Malcolm P. Baker, Jeffrey A. Wurgler, 2015). https://doi.org/10.1257/aer.p20151092
- Found by: openalex (`doi:10.1257/aer.p20151092`); text used: open-access PDF (http://archive.nyu.edu/bitstream/2451/31748/2/SSRN-id2233906.pdf), read in memory
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's tradable finding is the low-risk anomaly: low-beta stocks outperform high-beta stocks, within banks and across all CRSP stocks. Bank membership can't be identified from prices alone without hand-picking survivors, so I test it as a beta-sorted long-short on point-in-time S&P 500 members, hedged with SPY.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Use simple daily returns. Drop stocks with NaN histories below the minimum observation count. If the long or short leg has fewer than 10 names, hold no change or flat. SPY must not appear in the beta ranking.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review low-beta-spread-baker-2015 --match yes` (or `--match no --note "..."`)
