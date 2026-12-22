# US Market Lead on Emerging Asian Country ETFs (`us-lead-asian-etf-lin-2012`)

- Outcome: **published** on 2026-12-22 (AI-generated, unverified)
- Paper: DYNAMIC STOCK RETURN–VOLUME RELATION: EVIDENCE FROM EMERGING ASIAN MARKETS (Hsin‐Yi Lin, 2012). https://doi.org/10.1111/j.1467-8586.2011.00428.x
- Found by: openalex (`doi:10.1111/j.1467-8586.2011.00428.x`); text used: abstract only (no open full text)
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. From the abstract only, the part testable with daily prices is the finding that US returns help predict emerging Asian market returns. Volume is not available, so I implemented a US-lead signal on Asian country ETFs.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
SPY weight must always be 0. On the first decision date, with no previous weights, hold cash if r == 0. Daily turnover can be high: the basket flips sign whenever SPY's daily return changes sign.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review us-lead-asian-etf-lin-2012 --match yes` (or `--match no --note "..."`)
