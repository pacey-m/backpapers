# UK Small-Minus-Large ETF Spread (SMB proxy) (`uk-small-minus-large-etf-gregory-2013`)

- Outcome: **published** on 2026-12-24 (AI-generated, unverified)
- Paper: Constructing and Testing Alternative Versions of the Fama–French and Carhart Models in the UK (Alan Gregory, Rajesh Tharyan, Angela Christidis, 2013). https://doi.org/10.1111/jbfa.12006
- Found by: openalex (`doi:10.1111/jbfa.12006#uk-small-minus-large`); text used: abstract only (open-access PDF: HTTP 403 for https://onlinelibrary.wiley.com/doi/pdfdirect/10.1111/jbfa.12006)
- One of several strategies in this paper: UK small minus large: A size-factor spread (SMB) in UK ETFs: long EWUS (iShares MSCI UK Small-Cap) and short EWU (iShares MSCI UK) at 0.5 each, rebalanced monthly. This is a static spread with no signal, and EWUS is thinly traded.
- Model: extract claude-sonnet-5-5, code claude-opus-5-5
- Decision: replicate. The paper's UK size factor (SMB) can be approximated with a monthly rebalanced long EWUS / short EWU ETF spread using free daily prices. It uses UK ETFs rather than US stocks, so it is not a near-copy of the main momentum entry.

## Figures the AI says the paper reports
Not copied into meta.json (CLAUDE.md rule 6). Check them in the paper first.

- Sharpe: None, annual return: None, annual vol: None
- Where: not given

## Notes from extraction to coding
Return fixed weights {EWUS: 0.5, EWU: -0.5} on each month-end decision. If either series is missing on a date, return zero weights.

## Validation
- Code attempts: 1 (passed on the first try: yes)

## Human review checklist

- [ ] `rules` in meta.json match the paper's strategy, and every difference is in `replication.deviations`
- [ ] strategy.py does exactly what `rules` say
- [ ] citation checked (title, authors, year, journal, DOI); then set `paper.citation_verified: true`
- [ ] reported figures checked in the paper; then copy them into `paper.reported` with a `source_note`
- [ ] then set `verified: true`, run `cd site; npm run fixtures`, and record the verdict:
      `python -m pipeline review uk-small-minus-large-etf-gregory-2013 --match yes` (or `--match no --note "..."`)
